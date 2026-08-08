# 🔍 LabelLensAI - Indian Product Label Analyzer

**LabelLensAI** is a smart food label analyzer designed specifically for Indian packaged food products. It uses **EasyOCR** and computer vision to extract ingredient text from food package labels, checks them against an Indian ingredient risk database, identifies palm oil, hidden sugars, artificial colors, and INS chemical preservatives, and calculates an objective **Health Score (0 - 100)**.

---

## ⭐ Key Features

- 📦 **Label Upload & OCR**: Upload image labels (JPG/PNG) or pick preset sample products. EasyOCR extracts text accurately.
- 🧮 **Transparent Health Score**: Starts at **100** points and applies standardized deductions:
  - 🍬 **High Sugar / Syrup**: -20 pts
  - 🛢️ **Palm Oil / Palmolein**: -10 pts
  - 🧪 **INS 211 (Sodium Benzoate)**: -15 pts
  - 🍭 **Artificial Sweeteners (Sucralose / Aspartame)**: -15 pts
  - 🎨 **Synthetic Colors (Tartrazine / Sunset Yellow)**: -10 pts
  - 🍲 **MSG / INS 621**: -10 pts
  - 🍟 **Trans Fats / Vanaspati**: -20 pts
  - 💪 **Protein & Fiber**: Positive nutrient highlights
- 📊 **Secret Sauce Breakdown**: Gives plain-English explanations for why an additive is risky (e.g. glycemic index, gut flora impact, hyperactivity, cholesterol).
- 🎨 **Modern Aesthetics**: Built with Streamlit, glassmorphic dark theme, badge indicators, and interactive result cards.
- 🔒 **Self-Contained**: All dependencies, virtual environments, cache, and OCR model weights are stored strictly within the project folder.

---

## 📁 Folder Structure

```
LabelLensAI/
├── app.py              # Main Streamlit web application
├── utils.py            # EasyOCR extraction, image preprocessing & scoring logic
├── ingredients.json    # Ingredient risk database & point deductions
├── generate_assets.py  # Asset helper script for creating sample label images
├── requirements.txt    # Python dependencies list
├── README.md           # Documentation
├── assets/             # Sample food label images for quick testing
├── .models/            # Local EasyOCR model directory (self-contained)
└── .venv/              # Self-contained Python virtual environment
```

---

## 🚀 Quick Setup & Installation

### 1. Clone or Open Project Directory
```bash
cd LabelLens
```

### 2. Create Virtual Environment (Local to folder)
```bash
python -m venv .venv
```

### 3. Activate Virtual Environment
- **Windows (PowerShell)**:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Linux / macOS**:
  ```bash
  source .venv/bin/activate
  ```

### 4. Install Dependencies
```bash
pip install -r requirements.txt --cache-dir ./.cache/pip
```

### 5. Generate Test Label Assets
```bash
python generate_assets.py
```

### 6. Run the Application
```bash
streamlit run app.py
```

Open the browser URL provided by Streamlit (usually `http://localhost:8501`).

---

## 🛠️ Tech Stack

- **Frontend / UI**: Streamlit
- **Backend & Logic**: Python 3.10+
- **OCR Engine**: EasyOCR & PyTorch
- **Image Preprocessing**: OpenCV & Pillow
- **Data & Tables**: Pandas & JSON

---

## 📜 License
MIT License. Created for health-conscious food label transparency in India.
