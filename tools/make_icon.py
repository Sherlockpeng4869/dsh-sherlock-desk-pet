# -*- coding: utf-8 -*-
"""Build a multi-resolution Windows icon from the idle sprite."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "raw" / "idle.png"
OUT = ROOT / "assets" / "sherlock.ico"

def gradient(size, top, bottom):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        t = y / max(1, size - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(size):
            px[x, y] = (r, g, b)
    return img

def build():
    S = 512
    bg = gradient(S, (233, 201, 139), (180, 137, 68)).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((8, 8, S - 9, S - 9), radius=110, fill=255)
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(bg, (0, 0), mask)

    d2 = ImageDraw.Draw(icon)
    # inner highlight outline and dark rim
    d2.rounded_rectangle((22, 22, S - 23, S - 23), radius=96, outline=(255, 241, 199, 160), width=7)
    d2.rounded_rectangle((8, 8, S - 9, S - 9), radius=110, outline=(38, 30, 36, 255), width=15)

    art = Image.open(SRC).convert("RGBA")
    head = art.crop((262, 52, 762, 552))  # 500 x 500 head / hair / scarf top
    head = head.resize((432, 432), Image.LANCZOS)
    icon.alpha_composite(head, ((S - 432) // 2, (S - 432) // 2 + 12))

    # rounded mask again to make sure art stays inside the badge
    inner = Image.new("L", (S, S), 0)
    ImageDraw.Draw(inner).rounded_rectangle((23, 23, S - 24, S - 24), radius=96, fill=255)
    clipped = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    clipped.paste(icon, (0, 0), inner)
    # reapply outer rim on top
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rim)
    dr.rounded_rectangle((8, 8, S - 9, S - 9), radius=110, outline=(38, 30, 36, 255), width=15)
    clipped.alpha_composite(rim)

    sizes = [256, 128, 64, 48, 32, 16]
    imgs = [clipped.resize((s, s), Image.LANCZOS) for s in sizes]
    imgs[0].save(OUT, format="ICO", sizes=[(s, s) for s in sizes], append_images=imgs[1:])
    clipped.resize((256, 256), Image.LANCZOS).save(ROOT / "preview" / "icon_preview.png")
    print("wrote", OUT)

if __name__ == "__main__":
    build()
