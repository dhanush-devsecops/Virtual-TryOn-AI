"""
Generates simple placeholder product images for the catalogue so the repo
is runnable out-of-the-box without needing external image downloads.

Replace these with real product photos (plain background, well-lit,
single item) for better Gemini try-on results. Real photos will always
outperform these placeholders since Gemini uses them as the visual
reference for shape/material/colour.

Run: python generate_catalogue_images.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)

ITEMS = [
    ("catalogue/jewellery/ring_gold_band.png", "Gold Band\nRing", (255, 215, 90), "circle"),
    ("catalogue/jewellery/ring_diamond_solitaire.png", "Diamond\nSolitaire Ring", (220, 220, 230), "circle"),
    ("catalogue/jewellery/bracelet_silver_chain.png", "Silver Chain\nBracelet", (200, 200, 210), "oval"),
    ("catalogue/jewellery/necklace_pendant.png", "Gold Pendant\nNecklace", (255, 200, 60), "necklace"),
    ("catalogue/jewellery/earring_hoop.png", "Gold Hoop\nEarrings", (255, 205, 70), "hoop"),
    ("catalogue/jewellery/earring_studs.png", "Pearl Stud\nEarrings", (245, 245, 235), "stud"),
    ("catalogue/clothing/top_white_shirt.png", "White Shirt", (250, 250, 250), "shirt"),
    ("catalogue/clothing/dress_red_summer.png", "Red Summer\nDress", (200, 40, 40), "dress"),
    ("catalogue/clothing/trousers_black_formal.png", "Black Formal\nTrousers", (30, 30, 30), "trousers"),
    ("catalogue/clothing/top_denim_jacket.png", "Denim Jacket", (60, 90, 150), "shirt"),
    ("catalogue/clothing/dress_black_evening.png", "Black Evening\nDress", (25, 25, 25), "dress"),
]


def draw_shape(draw, shape, color, w, h):
    cx, cy = w // 2, h // 2
    if shape == "circle":
        r = min(w, h) // 4
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=14)
    elif shape == "oval":
        draw.ellipse([cx - w // 3, cy - h // 6, cx + w // 3, cy + h // 6], outline=color, width=12)
    elif shape == "necklace":
        draw.arc([cx - w // 3, cy - h // 3, cx + w // 3, cy + h // 2], start=20, end=160, fill=color, width=10)
        draw.ellipse([cx - 15, cy + h // 8, cx + 15, cy + h // 8 + 30], fill=color)
    elif shape == "hoop":
        r = min(w, h) // 5
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=10, end=350, fill=color, width=16)
    elif shape == "stud":
        r = min(w, h) // 10
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    elif shape == "shirt":
        draw.polygon([(cx - 120, cy - 100), (cx - 40, cy - 140), (cx + 40, cy - 140), (cx + 120, cy - 100),
                      (cx + 90, cy - 60), (cx + 60, cy - 80), (cx + 60, cy + 140), (cx - 60, cy + 140),
                      (cx - 60, cy - 80), (cx - 90, cy - 60)], outline=color, width=8)
    elif shape == "dress":
        draw.polygon([(cx - 60, cy - 140), (cx + 60, cy - 140), (cx + 100, cy + 140), (cx - 100, cy + 140)],
                      outline=color, width=8)
    elif shape == "trousers":
        draw.polygon([(cx - 70, cy - 140), (cx + 70, cy - 140), (cx + 70, cy + 20), (cx + 90, cy + 140),
                      (cx + 20, cy + 140), (cx, cy + 20), (cx - 20, cy + 140), (cx - 90, cy + 140),
                      (cx - 70, cy + 20)], outline=color, width=8)


def make_image(path, label, color, shape):
    w, h = 600, 600
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw_shape(draw, shape, color, w, h)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.multiline_textbbox((0, 0), label, font=font, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text(((w - tw) / 2, h - 80), label, fill=(40, 40, 40), font=font, align="center")
    full_path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    img.save(full_path)
    print("Wrote", full_path)


if __name__ == "__main__":
    for path, label, color, shape in ITEMS:
        make_image(path, label, color, shape)