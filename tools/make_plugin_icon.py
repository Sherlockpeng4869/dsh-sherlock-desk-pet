# -*- coding: utf-8 -*-
"""Generate the DSH plugin icon from the current hand-drawn idle artwork."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "raw" / "idle.png"
OUT = ROOT / "plugin" / "icon.png"


def main():
    art = Image.open(SRC).convert("RGBA")
    # Deerstalker + face + cape collar: a square head-and-shoulders crop of the idle art.
    crop = art.crop((326, 30, 698, 402))
    crop = crop.resize((236, 236), Image.LANCZOS)

    icon = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    d.ellipse((8, 8, 248, 248), fill=(243, 232, 211, 255))
    d.ellipse((8, 8, 248, 248), outline=(60, 45, 34, 255), width=6)
    d.ellipse((16, 16, 240, 240), outline=(199, 154, 74, 255), width=2)
    icon.alpha_composite(crop, (10, 14))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    icon.save(OUT, optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
