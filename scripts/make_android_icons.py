"""Generate launcher icons for the Android app from icon-512.png."""
import os
from PIL import Image

ROOT = r"E:\大肥鱼\CETS"
SRC = os.path.join(ROOT, "icon-512.png")
RES = os.path.join(ROOT, "android-src", "res")
SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}

img = Image.open(SRC).convert("RGBA")
for dpi, px in SIZES.items():
    d = os.path.join(RES, "mipmap-" + dpi)
    os.makedirs(d, exist_ok=True)
    img.resize((px, px), Image.LANCZOS).save(os.path.join(d, "ic_launcher.png"))
    print(dpi, px)