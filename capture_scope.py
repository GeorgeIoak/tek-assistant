import pyvisa
import time
import os
import sys
from PIL import Image, ImageDraw, ImageFont
from presets import PRESETS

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

def open_scope():
    rm = pyvisa.ResourceManager()
    for r in rm.list_resources():
        if "USB" in r and "INSTR" in r:
            return rm.open_resource(r)
    return None

def get_settings(scope):
    ch1 = scope.query("CH1:SCALE?")
    ch2 = scope.query("CH2:SCALE?")
    hscale = scope.query("HORIZONTAL:SCALE?")
    trigsrc = scope.query("TRIGGER:A:EDGE:SOURCE?")
    triglvl = scope.query("TRIGGER:A:LEVEL?")
    return ch1.strip(), ch2.strip(), hscale.strip(), trigsrc.strip(), triglvl.strip()

def build_metadata(note, ch1, ch2, hscale, trigsrc, triglvl):
    lines = []
    if note:
        lines.append(note)
        lines.append("")  # blank line

    lines.append(f"Time: {time.ctime()}")
    lines.append(f"CH1: {ch1} V/div")
    lines.append(f"CH2: {ch2} V/div")
    lines.append(f"H Scale: {hscale} s/div")
    lines.append(f"Trigger: {trigsrc} @ {triglvl} V")
    return "\n".join(lines)

def annotate(raw_path, meta_path, out_path):
    with open(meta_path, "r", encoding="utf-8") as f:
        text = f.read()

    img = Image.open(raw_path)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    draw = ImageDraw.Draw(img)

    lines = text.splitlines()
    if not lines:
        lines = [""]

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
        draw.text((PADDING_X, y), line, fill=TEXT_COLOR, font=font)
        y += line_heights[i] + LINE_SPACING

    os.makedirs(ANN_DIR, exist_ok=True)
    new_img.save(out_path)
    print("Saved annotated image:", out_path)

def main():
    note = " ".join(sys.argv[1:])  # voice-dictated note

    scope = open_scope()
    if not scope:
        print("Scope not found")
        return

    timestamp = int(time.time())
    base = f"mso2012_{timestamp}"

    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    os.makedirs(ANN_DIR, exist_ok=True)

    raw_path = os.path.join(RAW_DIR, f"{base}.png")
    meta_path = os.path.join(META_DIR, f"{base}.txt")
    out_path = os.path.join(ANN_DIR, f"{base}.png")

    scope.write("HARDCOPY:FORMAT PNG")
    data = scope.query_binary_values("HARDCOPY:START", datatype='B')

    with open(raw_path, "wb") as f:
        f.write(bytearray(data))

    ch1, ch2, hscale, trigsrc, triglvl = get_settings(scope)
    meta_text = build_metadata(note, ch1, ch2, hscale, trigsrc, triglvl)

    with open(meta_path, "w", encoding="utf-8") as f:
        f.write(meta_text)

    annotate(raw_path, meta_path, out_path)

if __name__ == "__main__":
    main()
