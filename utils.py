import os
import re
import json
import numpy as np
import cv2
from PIL import Image

# Ensure EasyOCR and PyTorch cache stay within the project directory
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(PROJECT_DIR, ".models")
os.makedirs(MODELS_DIR, exist_ok=True)
os.environ["EASYOCR_MODULE_PATH"] = MODELS_DIR
os.environ["TORCH_HOME"] = os.path.join(PROJECT_DIR, ".cache", "torch")
os.environ["HF_HOME"] = os.path.join(PROJECT_DIR, ".cache", "huggingface")

_reader = None

def get_easyocr_reader():
    """Lazily load EasyOCR Reader with local model storage."""
    global _reader
    if _reader is None:
        import easyocr
        # Force easyocr to download and load models inside project directory
        _reader = easyocr.Reader(['en'], gpu=False, model_storage_directory=MODELS_DIR, download_enabled=True)
    return _reader

def load_ingredients_db():
    """Load ingredients database from ingredients.json."""
    db_path = os.path.join(PROJECT_DIR, "ingredients.json")
    if os.path.exists(db_path):
        with open(db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("ingredients", {})
    return {}

def preprocess_image(image_input):
    """
    Preprocess image for OCR using OpenCV.
    Accepts PIL Image, numpy array, or file path.
    """
    if isinstance(image_input, Image.Image):
        img = np.array(image_input.convert('RGB'))
    elif isinstance(image_input, str):
        img = cv2.imread(image_input)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    else:
        img = np.array(image_input)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    
    # Increase contrast / thresholding for label text
    # Resize if too small
    height, width = gray.shape[:2]
    if width < 800:
        scale = 800.0 / width
        gray = cv2.resize(gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # Contrast Stretching & Denoising
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    
    return enhanced, img

def extract_text_from_image(image_input):
    """
    Extract text lines from an image using EasyOCR.
    """
    processed_img, _ = preprocess_image(image_input)
    reader = get_easyocr_reader()
    results = reader.readtext(processed_img, detail=0)
    full_text = " ".join(results)
    return full_text

def normalize_ins_code(text):
    """Normalize variants like 'INS 211', 'INS-211', 'E 211', 'E-211' to 'ins211'."""
    pattern = re.compile(r'\b(ins|e)[\s\-]?(\d{3,4}[a-z]?)\b', re.IGNORECASE)
    return pattern.sub(r'ins\2', text)

def analyze_label_text(ocr_text):
    """
    Analyzes extracted text against ingredients database,
    calculates Health Score, detects specific risks, and generates recommendation.
    """
    db = load_ingredients_db()
    text_lower = ocr_text.lower()
    text_normalized = normalize_ins_code(text_lower)

    # Check for explicitly negative claims (e.g., "no added sugar", "zero sugar", "no palm oil")
    negation_patterns = [
        (r'\b(no|zero|without|0g?)\s+(added\s+)?sugar\b', 'sugar'),
        (r'\b(no|without)\s+palm\s+oil\b', 'palm oil'),
        (r'\b(no|without)\s+preservatives?\b', 'preservative'),
        (r'\b(no|without)\s+artificial\s+colou?rs?\b', 'color'),
        (r'\b(no|without)\s+trans\s+fats?\b', 'trans fat'),
    ]
    
    negated_concepts = set()
    for pattern, concept in negation_patterns:
        if re.search(pattern, text_normalized):
            negated_concepts.add(concept)

    detected_items = []
    detected_keys = set()
    category_counts = {
        "Sugar": 0,
        "Palm Oil": 0,
        "Preservative": 0,
        "Artificial Color": 0,
        "Sweetener": 0,
        "Flavor Enhancer": 0,
        "Trans Fat": 0,
        "Nutrient": 0,
        "Sodium": 0
    }

    total_deduction = 0

    # Match each ingredient in database
    for key, info in db.items():
        # Skip if this key is negated in context
        if 'sugar' in key and 'sugar' in negated_concepts:
            continue
        if 'palm' in key and 'palm oil' in negated_concepts:
            continue

        key_pattern = r'\b' + re.escape(key) + r'\b'
        if re.search(key_pattern, text_normalized) or key in text_normalized:
            if key not in detected_keys:
                detected_keys.add(key)
                detected_items.append({
                    "name": key.upper() if key.startswith("ins") else key.title(),
                    "key": key,
                    "risk": info.get("risk", "Low"),
                    "category": info.get("category", "General"),
                    "deduction": info.get("deduction", 0),
                    "reason": info.get("reason", "")
                })
                
                cat = info.get("category", "")
                if cat in category_counts:
                    category_counts[cat] += 1
                elif "Sugar" in cat:
                    category_counts["Sugar"] += 1
                elif "Saturated Fat" in cat:
                    category_counts["Palm Oil"] += 1

                total_deduction += info.get("deduction", 0)

    # Standard starting health score = 100
    health_score = 100 - total_deduction
    # Bound health score between 0 and 100
    health_score = max(0, min(100, health_score))

    # Health status & recommendation
    if health_score >= 80:
        status_label = "Good Choice"
        status_color = "#10B981"  # Emerald Green
        status_emoji = "🟢"
        recommendation = "Suitable for regular consumption. Healthy or minimal additive profile."
    elif health_score >= 50:
        status_label = "Consume in Moderation"
        status_color = "#F59E0B"  # Amber Orange
        status_emoji = "🟡"
        recommendation = "Contains added sugars, palm oil, or preservatives. Consume occasionally."
    else:
        status_label = "High Risk / Ultra Processed"
        status_color = "#EF4444"  # Coral Red
        status_emoji = "🔴"
        recommendation = "Contains high sugar, artificial additives, trans fats or high sodium. Limit consumption."

    # Summary Badges
    has_sugar = ('sugar' not in negated_concepts) and (category_counts["Sugar"] > 0 or ("sugar" in text_normalized and "no sugar" not in text_normalized and "zero added sugar" not in text_normalized))
    has_palm_oil = ('palm oil' not in negated_concepts) and (category_counts["Palm Oil"] > 0 or ("palm" in text_normalized and "no palm" not in text_normalized))
    has_colors = ('color' not in negated_concepts) and (category_counts["Artificial Color"] > 0 or ("artificial color" in text_normalized and "no artificial" not in text_normalized))
    preservative_count = category_counts["Preservative"]
    has_sweeteners = category_counts["Sweetener"] > 0
    has_msg = category_counts["Flavor Enhancer"] > 0 or "msg" in text_normalized or "ins621" in text_normalized
    has_protein = "protein" in text_normalized or category_counts["Nutrient"] > 0
    has_fiber = "fiber" in text_normalized or "fibre" in text_normalized or "whole wheat" in text_normalized

    summary = {
        "Sugar Level": "High Sugar Detected" if has_sugar else "Low / No Added Sugar",
        "Palm Oil": "Found" if has_palm_oil else "Not Found",
        "Artificial Colours": "Detected" if has_colors else "Not Found",
        "Preservatives": f"{preservative_count} Found" if preservative_count > 0 else "Not Found",
        "Sweeteners": "Found" if has_sweeteners else "Not Found",
        "MSG / Flavor Enhancer": "Found" if has_msg else "Not Found",
        "Protein": "High / Present" if has_protein else "Low",
        "Fiber": "Good / Present" if has_fiber else "Low"
    }

    return {
        "health_score": health_score,
        "status_label": status_label,
        "status_color": status_color,
        "status_emoji": status_emoji,
        "recommendation": recommendation,
        "detected_items": detected_items,
        "summary": summary,
        "raw_text": ocr_text
    }
