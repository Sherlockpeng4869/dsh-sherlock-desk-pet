# -*- coding: utf-8 -*-
"""Generate clean README / delivery preview images from the original art."""
from pathlib import Path
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets" / "raw"
OUT = ROOT / "preview"
OUT.mkdir(exist_ok=True)

FONT_CN = r"C:\Windows\Fonts\msyh.ttc"
FONT_CN_B = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_EN_B = r"C:\Windows\Fonts\georgiab.ttf"
FONT_EN_I = r"C:\Windows\Fonts\georgiai.ttf"
FONT_EN = r"C:\Windows\Fonts\georgia.ttf"

CREAM = (255, 249, 234)
GOLD = (233, 201, 139)
DARK = (31, 25, 32)


def f(path, size):
    return ImageFont.truetype(path, size)


def vertical_gradient(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None]
    top = np.array(top, dtype=float)
    bottom = np.array(bottom, dtype=float)
    arr = top[None, :] * (1 - t) + bottom[None, :] * t
    arr = np.repeat(arr[:, None, :], w, axis=1)
    return arr


def make_background(w, h):
    # deep teal → midnight blue
    top = (17, 39, 53)
    mid = (20, 52, 68)
    bot = (11, 17, 30)
    arr = np.zeros((h, w, 3), dtype=float)
    for y in range(h):
        t = y / (h - 1)
        if t < 0.58:
            k = t / 0.58
            c = np.array(top) * (1 - k) + np.array(mid) * k
        else:
            k = (t - 0.58) / 0.42
            c = np.array(mid) * (1 - k) + np.array(bot) * k
        arr[y, :, :] = c
    # radial warm glow behind hero
    gx, gy, gr = 1180, 520, 560
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2) / gr
    glow = np.clip(1 - d, 0, 1) ** 2
    glow_color = np.array((110, 185, 200), dtype=float)
    arr = arr * (1 - glow[..., None] * 0.45) + glow[..., None] * 0.45 * glow_color
    # soft golden glow near title
    d2 = np.sqrt((xx - 260) ** 2 + (yy - 560) ** 2) / 520
    glow2 = np.clip(1 - d2, 0, 1) ** 2
    arr = arr * (1 - glow2[..., None] * 0.14) + glow2[..., None] * 0.14 * np.array((230, 188, 110), dtype=float)
    # vignette
    dd = np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2) / (w * 0.68)
    v = np.clip(dd - 0.45, 0, 1) ** 1.6
    arr = arr * (1 - v[..., None] * 0.55)
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB").convert("RGBA")


def sparkles(draw, seed=7, count=90):
    rnd = random.Random(seed)
    for _ in range(count):
        x = rnd.randint(0, 1599)
        y = rnd.randint(0, 700)
        r = rnd.choice([1, 1, 1, 2])
        a = rnd.randint(40, 140)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 205, a))


def draw_spaced(draw, x, y, text, font, fill, spacing=4):
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing


def make_showcase():
    W, H = 1600, 1000
    bg = make_background(W, H)
    star_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sparkles(ImageDraw.Draw(star_layer))
    bg.alpha_composite(star_layer)

    # ---- character (idle) on the right ----
    hero = Image.open(RAW / "idle.png").convert("RGBA")
    hero_w = 790
    hero = hero.resize((hero_w, hero_w), Image.LANCZOS)
    hx, hy = 840, 112
    # soft contact shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((hx + 260, hy + 752, hx + 620, hy + 800), fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg.alpha_composite(shadow)
    bg.alpha_composite(hero, (hx, hy))

    draw = ImageDraw.Draw(bg)

    # ---- top small label ----
    draw_spaced(draw, 92, 62, "SHERLOCK HOLMES", f(FONT_EN_B, 23), (222, 190, 132, 235), spacing=6)
    draw.text((92, 102), "DESKTOP PET  ·  221B", font=f(FONT_EN, 17), fill=(167, 197, 202, 230))

    # ---- speech bubble ----
    bx, by, bw, bh = 92, 238, 660, 250
    tail_tip = (bx + 560, by + bh + 40)
    bubble_mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(bubble_mask)
    md.rounded_rectangle((bx, by, bx + bw, by + bh), radius=30, fill=255)
    md.polygon([(bx + 500, by + bh - 3), (tail_tip[0] + 22, by + bh - 3), tail_tip], fill=255)
    # drop shadow
    bshadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bshadow.paste((0, 0, 0, 135), (0, 0), bubble_mask)
    bshadow = bshadow.filter(ImageFilter.GaussianBlur(16))
    bg.alpha_composite(bshadow, (0, 10))
    draw = ImageDraw.Draw(bg)
    # paper fill with light gradient
    paper = vertical_gradient(W, H, (255, 253, 246), (250, 240, 217))
    paper_im = Image.fromarray(paper.astype("uint8"), "RGB")
    bg.paste(paper_im, (0, 0), bubble_mask)
    draw = ImageDraw.Draw(bg)
    # outline
    outline = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(outline)
    for wdt, col in ((4, (55, 47, 51, 255)),):
        od.rounded_rectangle((bx, by, bx + bw, by + bh), radius=30, outline=col, width=wdt)
        od.line([(bx + 500, by + bh), tail_tip], fill=col, width=wdt)
        od.line([(tail_tip[0] + 22, by + bh), tail_tip], fill=col, width=wdt)
    # hide the base line of the tail under the outline using paper strip
    od.rectangle((bx + 505, by + bh - 4, tail_tip[0] + 18, by + bh + 4), fill=(250, 243, 224, 255))
    bg.alpha_composite(outline)
    draw = ImageDraw.Draw(bg)

    draw_spaced(draw, bx + 44, by + 34, "SHERLOCK HOLMES", f(FONT_EN_B, 20), (157, 121, 55), spacing=4)
    draw.line((bx + 44, by + 78, bx + bw - 44, by + 78), fill=(168, 137, 78), width=2)
    body_font = f(FONT_CN, 39)
    draw.text((bx + 44, by + 100), "你看了，但你没有观察。", font=body_font, fill=(44, 36, 46))
    draw.text((bx + 44, by + 162), "……没关系，我允许你多看几眼。", font=f(FONT_CN, 36), fill=(44, 36, 46))

    # ---- title block ----
    draw.text((92, 628), "夏洛克桌宠", font=f(FONT_CN_B, 82), fill=(255, 244, 218))
    draw.text((96, 742), "Sherlock Holmes  ·  Desktop Pet", font=f(FONT_EN_I, 33), fill=(233, 201, 139))
    # feature pills
    pills = ["深色粗花呢 · 猎鹿帽", "12 帧侧身步态", "Harness 插件"]
    px, py = 96, 828
    pill_font = f(FONT_CN, 24)
    for text in pills:
        tw = draw.textlength(text, font=pill_font)
        pw = int(tw) + 46
        draw.rounded_rectangle((px, py, px + pw, py + 50), radius=25, fill=(20, 42, 56, 180), outline=(128, 174, 186, 180), width=2)
        draw.text((px + 23, py + 8), text, font=pill_font, fill=(217, 236, 235))
        px += pw + 18

    draw.text((96, 922), "左键聊两句   ·   双击推理   ·   Ctrl+滚轮缩放   ·   右键还有更多", font=f(FONT_CN, 21), fill=(169, 191, 197))
    bg.convert("RGB").save(OUT / "showcase.png", optimize=True)
    print("wrote", OUT / "showcase.png")


def make_pose_sheet():
    W, H = 1600, 1040
    bg = Image.new("RGBA", (W, H), (15, 24, 35, 255))
    # subtle gradient
    g = vertical_gradient(W, H, (21, 35, 49), (11, 18, 29))
    bg = Image.fromarray(g.astype("uint8"), "RGB").convert("RGBA")
    d = ImageDraw.Draw(bg)
    cells = [
        ("idle", "01  待机 · 目光都带着推理"),
        ("idle2", "02  侧目 · 又在打量什么"),
        ("blink", "03  眨眼 · 一切尽在观察"),
        ("talk", "04  开口 · 推理时间到了"),
        ("think", "05  思考 · 凶手究竟是谁"),
        ("magnify", "06  放大镜 · 线索可不能放过"),
        ("sleep", "07  小憩 · 天才也是要休息的"),
        ("happy", "08  开心 · 被夸的时候会这样"),
    ]
    cols, rows = 4, 2
    margin = 40
    gap = 22
    cw = (W - margin * 2 - gap * (cols - 1)) // cols
    ch = (H - margin * 2 - gap * (rows - 1)) // rows
    for i, (key, label) in enumerate(cells):
        r, c = divmod(i, cols)
        x = margin + c * (cw + gap)
        y = margin + r * (ch + gap)
        # card
        d.rounded_rectangle((x, y, x + cw, y + ch), radius=26, fill=(26, 43, 59), outline=(71, 104, 122), width=2)
        # halo
        d.ellipse((x + cw // 2 - 120, y + 100, x + cw // 2 + 120, y + 340), fill=(42, 84, 100))
        art = Image.open(RAW / f"{key}.png").convert("RGBA")
        aw = 330
        art = art.resize((aw, aw), Image.LANCZOS)
        bg.alpha_composite(art, (x + (cw - aw) // 2, y + 14))
        d = ImageDraw.Draw(bg)
        d.text((x + 24, y + ch - 72), label, font=f(FONT_CN_B, 21), fill=(248, 233, 195))
    # footer
    d.text((margin, H - 34), "Sherlock Desk Pet  ·  8 套表情姿态  +  12 帧行走循环", font=f(FONT_CN, 18), fill=(115, 143, 158))
    d.text((W - margin - 380, H - 34), "手工矢量绘制  /  WPF 桌面应用", font=f(FONT_CN, 18), fill=(115, 143, 158))
    bg.convert("RGB").save(OUT / "poses.png", optimize=True)
    print("wrote", OUT / "poses.png")


def make_walk_sheet():
    W, H = 1600, 1000
    g = vertical_gradient(W, H, (23, 37, 52), (11, 18, 29))
    bg = Image.fromarray(g.astype("uint8"), "RGB").convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.text((40, 22), "12 帧侧身行走循环  ·  12 fps", font=f(FONT_CN_B, 26), fill=(248, 233, 195))
    cols, rows = 6, 2
    margin, gap, top = 34, 12, 80
    cw = (W - margin * 2 - gap * (cols - 1)) // cols
    ch = (H - top - 46 - gap * (rows - 1)) // rows
    for i in range(12):
        r, c = divmod(i, cols)
        x = margin + c * (cw + gap)
        y = top + r * (ch + gap)
        d.rounded_rectangle((x, y, x + cw, y + ch), radius=20, fill=(26, 43, 59), outline=(71, 104, 122), width=2)
        art = Image.open(RAW / ("walk%d.png" % (i + 1))).convert("RGBA")
        aw = 230
        art = art.resize((aw, aw), Image.LANCZOS)
        bg.alpha_composite(art, (x + (cw - aw) // 2, y + 16))
        d = ImageDraw.Draw(bg)
        d.text((x + 16, y + ch - 30), "%02d" % (i + 1), font=f(FONT_CN_B, 18), fill=(233, 201, 139))
    d = ImageDraw.Draw(bg)
    d.text((40, H - 36), "侧身迈步 · 抬腿 · 屈膝 · 落脚  /  重心起伏 + 前倾 + 斗篷跟随", font=f(FONT_CN, 18), fill=(115, 143, 158))
    bg.convert("RGB").save(OUT / "walk.png", optimize=True)
    print("wrote", OUT / "walk.png")


if __name__ == "__main__":
    make_showcase()
    make_pose_sheet()
    make_walk_sheet()
