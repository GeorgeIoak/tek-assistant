import os
import sys
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "output"
RAW_DIR = os.path.join(OUTPUT_DIR, "raw")
META_DIR = os.path.join(OUTPUT_DIR, "metadata")
ANN_DIR = os.path.join(OUTPUT_DIR, "annotated")

BAND_COLOR = "#2A2A2A"
TEXT_COLOR = "white"
FONT_PATH = r"C:/Windows/Fonts/segoeui.ttf"
FONT_SIZE = 20
PADDING_X = 20
PADDING_Y = 20
LINE_SPACING = 6

def annotate(base_name: str):
    raw_path = os.path.join(RAW_DIR, f"{base_name}.png")
    meta_path = os.path.join(META_DIR, f"{base_name}.txt")
    out_path = os.path.join(ANN_DIR, f"{base_name}.png")

    if not os.path.exists(raw_path):
        print("Raw image not found:", raw_path)
        return
    if not os.path.exists(meta_path):
        print("Metadata file not found:", meta_path)
        return

    with open(meta_path, "r", encoding="utf-8") as f:
        text = f.read()

    img = Image.open(raw_path)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    draw = ImageDraw.Draw(img)

    lines = text.splitlines()
    if not lines:
        lines = [""]

    # Measure total height
    line_heights = []
    max_width = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        line_heights.append(h)
        max_width = max(max_width, w)

    text_block_height = sum(line_heights) + (len(lines) - 1) * LINE_SPACING
    band_height = text_block_height + 2 * PADDING_Y

    new_img = Image.new("RGB", (img.width, img.height + band_height), BAND_COLOR)
    new_img.paste(img, (0, 0))

    draw = ImageDraw.Draw(new_img)
    y = img.height + PADDING_Y

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        x = PADDING_X  # left aligned; could center if you prefer
        draw.text((x, y), line, fill=TEXT_COLOR, font=font)
        y += line_heights[i] + LINE_SPACING

    os.makedirs(ANN_DIR, exist_ok=True)
    new_img.save(out_path)
    print("Annotated image saved:", out_path)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python annotate_image.py <base_name>")
        sys.exit(1)
    annotate(sys.argv[1])
