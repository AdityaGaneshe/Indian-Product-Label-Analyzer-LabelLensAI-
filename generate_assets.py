import os
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

def create_text_image(filename, title, ingredients_text, bg_color=(255, 255, 255), text_color=(20, 20, 20)):
    width, height = 700, 450
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Border
    draw.rectangle([(15, 15), (width - 15, height - 15)], outline=(80, 80, 80), width=3)
    
    # Header Banner
    draw.rectangle([(15, 15), (width - 15, 75)], fill=(30, 41, 59))
    draw.text((35, 30), title.upper(), fill=(255, 255, 255))
    
    # Section title
    draw.text((35, 95), "INGREDIENTS / NUTRITION INFORMATION:", fill=(15, 23, 42))
    
    # Body text wrapped
    words = ingredients_text.split()
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        if len(" ".join(current_line)) > 55:
            lines.append(" ".join(current_line[:-1]))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
        
    y = 135
    for line in lines:
        draw.text((35, y), line, fill=text_color)
        y += 28

    # Footer note
    draw.rectangle([(15, height - 50), (width - 15, height - 15)], fill=(241, 245, 249))
    draw.text((35, height - 38), "Packaged Food Product - FSSAI Approved Label", fill=(100, 116, 139))
    
    img_path = os.path.join(ASSETS_DIR, filename)
    img.save(img_path, quality=95)
    print(f"Saved {img_path}")

create_text_image(
    "biscuit_label.png",
    "Choco Delight Biscuit Pack",
    "Ingredients: Refined Wheat Flour (Maida), Sugar, Palm Oil, Invert Sugar Syrup, Cocoa Solids (2%), Raising Agents (INS 500(ii)), Emulsifier (Soy Lecithin INS 322), Preservative Sodium Benzoate (INS 211), Iodised Salt, Artificial Flavoring Substances (Vanilla). Contains Protein 6g, Dietary Fiber 1.5g per 100g."
)

create_text_image(
    "oats_label.png",
    "Organic Rolled Oats",
    "Ingredients: 100% Whole Grain Rolled Oats, Almond Slices. High Dietary Fiber (11g), High Protein (13g). Zero Added Sugar. No Palm Oil. No Artificial Colors. No Preservatives."
)

create_text_image(
    "energy_drink_label.png",
    "Extreme Volt Energy Soda",
    "Ingredients: Carbonated Water, High Fructose Corn Syrup, Sugar, Acidity Regulator (INS 330 Citric Acid), Artificial Sweetener Sucralose (INS 955), Tartrazine Synthetic Colour (INS 102), Preservative INS 211, Monosodium Glutamate INS 621 MSG, Caffeine."
)
