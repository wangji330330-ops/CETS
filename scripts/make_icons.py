"""Generate app icons (192/512) with Pillow."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"E:\大肥鱼\CETS"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"


def rounded(size):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 渐变底：teal -> cyan
    grad = Image.new("RGB", (1, s))
    gd = ImageDraw.Draw(grad)
    for y in range(s):
        t = y / s
        r = int(15 + (13 - 15) * t)
        g = int(118 + (148 - 118) * t)
        b = int(110 + (136 - 110) * t)
        gd.point((0, y), fill=(r, g, b))
    grad = grad.resize((s, s))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # 装饰圆
    d.ellipse([s * 0.62, -s * 0.18, s * 1.15, s * 0.35], fill=(255, 255, 255, 26))
    d.ellipse([-s * 0.2, s * 0.7, s * 0.45, s * 1.2], fill=(255, 255, 255, 18))
    # 文字 CET / 4
    f1 = ImageFont.truetype(FONT, int(s * 0.155))
    f2 = ImageFont.truetype(FONT, int(s * 0.40))
    tw = d.textlength("CET", font=f1)
    d.text(((s - tw) / 2, s * 0.215), "CET", font=f1, fill=(255, 255, 255, 220))
    tw2 = d.textlength("4", font=f2)
    d.text(((s - tw2) / 2 - s * 0.01, s * 0.36), "4", font=f2, fill=(255, 255, 255, 255))
    # 底部小横线
    d.rounded_rectangle([s * 0.40, s * 0.795, s * 0.60, s * 0.823], radius=s * 0.012, fill=(255, 255, 255, 190))
    return img.resize((size, size), Image.LANCZOS)


for size in (192, 512):
    p = os.path.join(ROOT, f"icon-{size}.png")
    rounded(size).save(p)
    print(p, os.path.getsize(p))