# -*- coding: utf-8 -*-
"""Sherlock desk pet v3.4 artwork - hand-authored anime-style vector illustration.

The face stays in the spirit of BBC's Sherlock (slim adult proportions,
sculpted cheekbones, narrow pale eyes, dark curls).  The outfit follows the
dark tweed Inverness look from the user's reference photos: matching
deerstalker, a single olive-charcoal tweed cape-coat worn over the sleeves,
white shirt, black tie, dark waistcoat and a curved calabash pipe.  Everything
is drawn from original SVG paths in this file (no external image sources).
Walking uses separate profile-view frames from side_walk.py (v3.4).

Run:  python tools/build_art.py [pose ...]
Outputs: assets/raw/<pose>.svg, assets/raw/<pose>.png (1024x1024 RGBA)
"""
from __future__ import annotations

import io
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor" / "pydeps"))
import resvg_py  # noqa: E402

RAW = ROOT / "assets" / "raw"
PREVIEW = ROOT / "preview"
RAW.mkdir(parents=True, exist_ok=True)
PREVIEW.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
LINE = "#121019"
DEEP = "#0c0a12"
SKIN = "#fbe9dc"
SKIN_SH = "#e6b7a1"
HAIR_HI = "#8e94c2"
IRIS_TOP = "#cfe7ed"
IRIS_MID = "#5f8fa6"
COAT_HI = "#4b5b7d"
BRASS = "#d2a552"

DEFS = """<defs>
  <linearGradient id="hairGrad" x1="0.1" y1="0" x2="0.8" y2="1">
    <stop offset="0" stop-color="#3b3349"/><stop offset="0.45" stop-color="#241f31"/><stop offset="1" stop-color="#14121d"/>
  </linearGradient>
  <linearGradient id="hairBackGrad" x1="0" y1="0" x2="0.2" y2="1">
    <stop offset="0" stop-color="#302a3d"/><stop offset="0.55" stop-color="#1d1928"/><stop offset="1" stop-color="#121019"/>
  </linearGradient>
  <linearGradient id="skinGrad" x1="0.25" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="#fff2e7"/><stop offset="0.55" stop-color="#f8ddcd"/><stop offset="1" stop-color="#e8bca7"/>
  </linearGradient>
  <radialGradient id="blushGrad" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#f49590" stop-opacity="0.48"/><stop offset="1" stop-color="#f49590" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="irisGrad" cx="45%" cy="25%" r="82%">
    <stop offset="0" stop-color="#e5f2f4"/><stop offset="0.36" stop-color="#9cc0cf"/><stop offset="0.78" stop-color="#557b93"/><stop offset="1" stop-color="#263e55"/>
  </radialGradient>
  <linearGradient id="coatGrad" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="#625746"/><stop offset="0.48" stop-color="#40372b"/><stop offset="1" stop-color="#201b15"/>
  </linearGradient>
  <linearGradient id="coatLapel" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#685c47"/><stop offset="1" stop-color="#2f2820"/>
  </linearGradient>
  <linearGradient id="scarfGrad" x1="0" y1="0" x2="0.45" y2="1">
    <stop offset="0" stop-color="#4c87a7"/><stop offset="0.5" stop-color="#356980"/><stop offset="1" stop-color="#23475b"/>
  </linearGradient>
  <linearGradient id="scarfTail" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#417c9c"/><stop offset="1" stop-color="#244b61"/>
  </linearGradient>
  <linearGradient id="pantsGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#2e2f31"/><stop offset="0.5" stop-color="#202123"/><stop offset="1" stop-color="#121315"/>
  </linearGradient>
  <linearGradient id="bootGrad" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#493d35"/><stop offset="0.45" stop-color="#2a211c"/><stop offset="1" stop-color="#110e0d"/>
  </linearGradient>
  <linearGradient id="shirtGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fffaf1"/><stop offset="1" stop-color="#e7dfce"/>
  </linearGradient>
  <linearGradient id="vestGrad" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#464334"/><stop offset="1" stop-color="#24231d"/>
  </linearGradient>
  <radialGradient id="hornGrad" cx="35%" cy="30%" r="75%">
    <stop offset="0" stop-color="#7f6f57"/><stop offset="0.5" stop-color="#443628"/><stop offset="1" stop-color="#1d1712"/>
  </radialGradient>
  <radialGradient id="brassGrad" cx="35%" cy="30%" r="75%">
    <stop offset="0" stop-color="#ffe9ac"/><stop offset="0.45" stop-color="#d8a445"/><stop offset="1" stop-color="#8d6423"/>
  </radialGradient>
  <radialGradient id="lensGrad" cx="35%" cy="30%" r="80%">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.62"/><stop offset="0.45" stop-color="#c4f2f7" stop-opacity="0.32"/><stop offset="1" stop-color="#7fd3e6" stop-opacity="0.28"/>
  </radialGradient>
  <linearGradient id="lidShade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#171225" stop-opacity="0.32"/><stop offset="1" stop-color="#171225" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="metalGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f6e3b2"/><stop offset="0.45" stop-color="#c19445"/><stop offset="1" stop-color="#7e5c25"/>
  </linearGradient>
  <!-- Classic Holmes tweed: warm brown herringbone for the deerstalker and cape -->
  <linearGradient id="tweedGrad" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0" stop-color="#6e654f"/><stop offset="0.5" stop-color="#4c4334"/><stop offset="1" stop-color="#28231c"/>
  </linearGradient>
  <linearGradient id="tweedDark" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#514738"/><stop offset="1" stop-color="#1e1a14"/>
  </linearGradient>
  <pattern id="tweedPattern" width="20" height="20" patternUnits="userSpaceOnUse" patternTransform="rotate(18)">
    <path d="M0 4 L20 4 M0 14 L20 14" stroke="#e2cda3" stroke-width="1.3" opacity="0.18"/>
    <path d="M4 0 L4 20 M14 0 L14 20" stroke="#120d0a" stroke-width="1.3" opacity="0.34"/>
    <path d="M0 0 L5 5 M10 0 L15 5 M5 10 L10 15 M15 10 L20 15 M10 0 L5 5 M15 10 L10 15" stroke="#0d0a07" stroke-width="0.9" opacity="0.28"/>
  </pattern>
  <clipPath id="eyeClip"><path d="M -20 -4 C -14 -11 -4 -13 4 -12 C 12 -11 18 -5 21 2 C 16 8 8 12 0 12 C -9 12 -15 6 -20 -4 Z"/></clipPath>
</defs>"""

# ---------------------------------------------------------------------------
# Hair (back) - a compact, tapered mass of dark curls (not a round cloud)
# ---------------------------------------------------------------------------
HAIR_BACK_BUMPS = [
    (468, 168, 22), (490, 154, 24), (516, 149, 25), (543, 155, 24), (566, 171, 22),
    (584, 191, 20), (590, 213, 18), (586, 234, 17), (572, 251, 16),
    (443, 191, 21), (432, 213, 19), (435, 235, 17), (448, 253, 16),
    (468, 268, 15), (558, 265, 15),
]


def hair_back() -> str:
    shapes = ['<ellipse cx="512" cy="208" rx="70" ry="56"/>']
    for cx, cy, r in HAIR_BACK_BUMPS:
        shapes.append(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>')
    body = "".join(shapes)
    out = (f'<g fill="{LINE}" stroke="{LINE}" stroke-width="10">{body}</g>'
           f'<g fill="url(#hairBackGrad)">{body}</g>')
    curls = [
        "M 462 158 C 450 170 446 182 448 194",
        "M 494 143 C 508 137 524 139 536 148",
        "M 570 164 C 583 173 590 186 590 198",
        "M 432 200 C 426 213 427 226 434 237",
        "M 583 226 C 585 238 579 250 570 258",
        "M 452 250 C 444 262 447 276 458 285",
        "M 480 262 C 474 270 474 280 480 286",
        "M 552 260 C 558 268 560 278 554 286",
    ]
    out += (f'<g fill="none" stroke="{HAIR_HI}" stroke-width="3.2" stroke-linecap="round" opacity="0.42">'
            + "".join(f'<path d="{d}"/>' for d in curls) + "</g>")
    return out


def hair_front() -> str:
    # A few pointed curls break the silhouette at the crown, giving the hair
    # a styled, windswept shape instead of a round "perm" outline.
    top_curls = [
        "M 456 168 C 448 152 454 136 470 126 C 474 138 484 142 496 140 C 478 144 466 154 462 170 Z",
        "M 488 148 C 490 132 506 120 524 122 C 516 130 514 140 518 150 Z",
        "M 540 148 C 552 134 570 130 584 138 C 570 142 560 152 556 164 Z",
        "M 570 160 C 586 154 602 158 612 168 C 598 170 586 176 578 186 Z",
        "M 448 168 C 434 166 420 170 412 180 C 426 180 436 186 444 196 Z",
    ]
    out = []
    for d in top_curls:
        out.append(f'<path d="{d}" fill="url(#hairGrad)" stroke="{LINE}" stroke-width="4.6" stroke-linejoin="round"/>')
    locks = [
        # big left sweep from the parting, curling over the temple
        "M 505 151 C 474 146 446 158 432 180 C 419 201 421 226 430 244 C 437 258 448 266 458 260 C 466 255 466 244 459 236 C 447 224 446 204 458 189 C 471 174 491 170 508 172 Z",
        # right sweep - a little higher and sharper
        "M 510 151 C 537 143 564 153 580 174 C 594 194 594 218 583 234 C 575 245 562 248 554 240 C 548 234 552 224 558 219 C 570 212 570 197 560 185 C 548 173 528 169 513 172 Z",
        # signature forelock: a short comma curl that stops above the brow
        "M 507 152 C 497 166 493 182 498 196 C 502 208 514 214 520 222 C 524 228 520 234 514 231 C 508 228 508 220 512 216 C 502 208 493 196 492 184 C 490 172 497 160 507 152 Z",
        # short flick to the right of the parting
        "M 520 155 C 537 167 546 182 544 196 C 542 206 532 212 525 205 C 519 199 523 192 528 188 C 534 178 530 166 520 155 Z",
        # left temple ringlet
        "M 436 246 C 427 259 432 276 444 286 C 454 294 467 288 467 277 C 467 268 457 264 451 270 C 447 262 446 252 442 244 Z",
        # right temple ringlet
        "M 588 246 C 597 259 592 276 580 286 C 570 294 557 288 557 277 C 557 268 567 264 573 270 C 577 262 578 252 582 244 Z",
        # rebellious tuft escaping at the crown
        "M 493 160 C 487 146 501 136 516 140 C 531 137 543 148 541 162 C 533 153 522 150 511 152 C 504 153 498 156 493 160 Z",
    ]
    for d in locks:
        out.append(f'<path d="{d}" fill="url(#hairGrad)" stroke="{LINE}" stroke-width="4.6" stroke-linejoin="round"/>')

    shine = [
        "M 470 163 C 450 172 437 188 431 208",
        "M 437 216 C 435 228 439 240 447 248",
        "M 536 156 C 556 161 573 174 583 192",
        "M 589 205 C 590 216 586 226 578 234",
        "M 503 172 C 496 184 494 198 498 209",
        "M 510 226 C 517 235 520 244 516 248",
        "M 528 168 C 540 180 543 193 540 202",
        "M 442 258 C 440 268 444 277 451 284",
        "M 582 258 C 584 268 580 277 573 284",
        "M 499 149 C 508 144 520 145 529 151",
    ]
    out.append(f'<g fill="none" stroke="{HAIR_HI}" stroke-width="3.6" stroke-linecap="round" opacity="0.58">'
               + "".join(f'<path d="{d}"/>' for d in shine) + "</g>")
    strands = [
        "M 502 172 C 492 190 491 205 498 219",
        "M 548 171 C 567 183 578 202 579 219",
        "M 442 214 C 441 228 448 242 460 252",
        "M 586 216 C 587 230 580 244 568 252",
        "M 477 180 C 463 189 452 201 446 216",
        "M 540 168 C 557 175 570 189 576 203",
        "M 512 240 C 515 245 517 249 514 252",
    ]
    out.append(f'<g fill="none" stroke="#100e18" stroke-width="2.4" stroke-linecap="round" opacity="0.6">'
               + "".join(f'<path d="{d}"/>' for d in strands) + "</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# Classic Holmes costume - brown tweed deerstalker (tied-up ear flaps)
# ---------------------------------------------------------------------------
def deerstalker() -> str:
    out = []
    stroke = f'stroke="{LINE}" stroke-linejoin="round"'
    # rear bill peeking out behind the crown
    out.append(f'<path d="M 436 132 C 414 134 394 144 384 158 C 406 156 430 150 450 140 Z" '
               f'fill="url(#tweedDark)" {stroke} stroke-width="5"/>')
    out.append(f'<path d="M 588 132 C 610 134 630 144 640 158 C 618 156 594 150 574 140 Z" '
               f'fill="url(#tweedDark)" {stroke} stroke-width="5"/>')
    out.append('<g fill="none" stroke="#c9ae82" stroke-width="2" stroke-linecap="round" opacity="0.45">'
               '<path d="M 398 151 C 412 146 424 141 438 136"/><path d="M 626 151 C 612 146 600 141 586 136"/></g>')

    # dome
    crown = ("M 418 154 C 410 116 444 82 512 72 C 580 82 614 116 606 154 "
             "C 588 172 436 172 418 154 Z")
    out.append(f'<path d="{crown}" fill="url(#tweedGrad)" {stroke} stroke-width="6"/>')
    out.append(f'<path d="{crown}" fill="url(#tweedPattern)"/>')
    # stitched panel seams
    out.append('<g fill="none" stroke="#2e2218" stroke-width="2.4" stroke-linecap="round" opacity="0.55">'
               '<path d="M 512 74 C 507 102 506 130 509 164"/>'
               '<path d="M 462 88 C 450 108 442 130 438 156"/>'
               '<path d="M 562 88 C 574 108 582 130 586 156"/></g>')
    out.append('<g fill="none" stroke="#f0d9ab" stroke-width="2.2" stroke-linecap="round" opacity="0.35">'
               '<path d="M 448 116 C 460 98 478 88 496 82"/>'
               '<path d="M 540 82 C 562 88 580 102 592 122"/></g>')

    # folded-up ear flaps tied on top
    left_flap = "M 426 152 C 410 124 430 96 468 78 C 478 94 470 114 452 130 C 442 140 434 148 426 152 Z"
    right_flap = "M 598 152 C 614 124 594 96 556 78 C 546 94 554 114 572 130 C 582 140 590 148 598 152 Z"
    for flap in (left_flap, right_flap):
        out.append(f'<path d="{flap}" fill="url(#tweedGrad)" {stroke} stroke-width="5.5"/>')
        out.append(f'<path d="{flap}" fill="url(#tweedPattern)"/>')
    out.append('<g fill="none" stroke="#2e2218" stroke-width="2.2" stroke-linecap="round" opacity="0.5">'
               '<path d="M 434 137 C 442 113 452 97 466 86"/><path d="M 590 137 C 582 113 572 97 558 86"/></g>')

    # front bill curving over the forehead
    bill = ("M 428 140 C 466 154 558 154 596 140 C 594 160 584 174 562 184 "
            "C 538 195 486 195 462 184 C 440 174 430 160 428 140 Z")
    out.append(f'<path d="{bill}" fill="url(#tweedDark)" {stroke} stroke-width="5.5"/>')
    out.append(f'<path d="{bill}" fill="url(#tweedPattern)" opacity="0.9"/>')
    out.append('<g fill="none" stroke="#f2ddb3" stroke-width="2.2" stroke-linecap="round" opacity="0.42">'
               '<path d="M 444 153 C 478 164 546 164 580 153"/>'
               '<path d="M 452 166 C 480 175 544 175 572 166"/></g>')
    out.append('<path d="M 428 140 C 466 154 558 154 596 140" fill="none" stroke="#241a12" stroke-width="3.2" opacity="0.65"/>')

    # bow where the ear flaps are tied at the crown
    out.append(f'<path d="M 512 90 C 494 76 470 68 464 80 C 460 92 488 98 512 94 Z" '
               f'fill="url(#tweedGrad)" {stroke} stroke-width="4.6"/>')
    out.append(f'<path d="M 512 90 C 530 76 554 68 560 80 C 564 92 536 98 512 94 Z" '
               f'fill="url(#tweedGrad)" {stroke} stroke-width="4.6"/>')
    out.append(f'<circle cx="512" cy="90" r="10" fill="url(#tweedDark)" {stroke} stroke-width="4.6"/>')
    out.append('<circle cx="509" cy="87" r="3" fill="#f3dcae" opacity="0.55"/>')
    return "".join(out)


def pipe() -> str:
    """A curved calabash pipe held at the corner of the mouth (after the photos)."""
    out = []
    stem = "M 529 304 C 540 304 546 310 551 318 C 554 324 558 329 562 332"
    out.append(f'<path d="{stem}" fill="none" stroke="{LINE}" stroke-width="9" stroke-linecap="round"/>')
    out.append(f'<path d="{stem}" fill="none" stroke="#28221d" stroke-width="5" stroke-linecap="round"/>')
    out.append('<path d="M 533 304 C 541 306 546 311 550 317" fill="none" stroke="#8c7a61" stroke-width="1.8" stroke-linecap="round" opacity="0.65"/>')
    bowl = "M 552 326 C 564 321 577 326 584 339 C 593 354 591 372 578 382 C 564 391 545 385 537 370 C 529 354 534 334 552 326 Z"
    out.append(f'<path d="{bowl}" fill="#5a2d23" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>')
    out.append('<path d="M 540 346 C 540 360 547 372 558 379 C 549 378 540 368 536 356 Z" fill="#3a1b16" opacity="0.7"/>')
    out.append('<path d="M 570 334 C 578 344 582 354 581 363" fill="none" stroke="#a25f47" stroke-width="4" stroke-linecap="round" opacity="0.55"/>')
    out.append(f'<ellipse cx="559" cy="330" rx="17" ry="5.5" transform="rotate(12 559 330)" fill="#3c1e18" stroke="{LINE}" stroke-width="3.2"/>')
    out.append(f'<path d="M 553 342 C 562 347 573 346 582 341" fill="none" stroke="{BRASS}" stroke-width="4.5" stroke-linecap="round"/>')
    out.append('<path d="M 553 342 C 562 347 573 346 582 341" fill="none" stroke="#ffe3a0" stroke-width="1.4" stroke-linecap="round" opacity="0.7"/>')
    return "".join(out)


# ---------------------------------------------------------------------------
# Face & expressions - sharp adult anime features
# ---------------------------------------------------------------------------
def eye_open(cx: int, cy: int, mirror: bool = False, look=(-0.8, 0.5), squint: float = 1.0, scale: float = 1.0) -> str:
    tf = f"translate({cx},{cy}) scale({-scale if mirror else scale},{scale * squint})"
    lx, ly = look
    return "".join([
        f'<g transform="{tf}">',
        '<path d="M -20 -4 C -14 -11 -4 -13 4 -12 C 12 -11 18 -5 21 2 C 16 8 8 12 0 12 C -9 12 -15 6 -20 -4 Z" fill="#fffaf4"/>',
        '<g clip-path="url(#eyeClip)">',
        f'<ellipse cx="{lx}" cy="{1+ly}" rx="8.6" ry="10.6" fill="url(#irisGrad)" stroke="#18283a" stroke-width="2.2"/>',
        f'<ellipse cx="{lx}" cy="{2.4+ly}" rx="3.6" ry="6.2" fill="#0c1420"/>',
        f'<path d="M {lx-6} {8+ly} C {lx-2.5} {10.8+ly} {lx+3.5} {10.8+ly} {lx+6} {8+ly}" fill="none" stroke="#d8fbff" stroke-width="1.8" opacity="0.55" stroke-linecap="round"/>',
        f'<circle cx="{lx-3.2}" cy="{-3.4+ly}" r="2.4" fill="#ffffff"/>',
        f'<circle cx="{lx+3.2}" cy="{6+ly}" r="1.2" fill="#ffffff" opacity="0.9"/>',
        '<rect x="-20" y="-16" width="40" height="11" fill="url(#lidShade)"/>',
        '</g>',
        # heavy, slightly hooded upper lid with a sharp outer flick
        '<path d="M -21 -4 C -15 -12 -4 -14 4 -13 C 13 -12 19 -6 22 1" fill="none" stroke="#15121e" stroke-width="4.4" stroke-linecap="round"/>',
        '<path d="M -21 -4 L -30 -8 L -20 -7 Z" fill="#15121e"/>',
        '<path d="M -13 8 C -5 13 5 13 14 7" fill="none" stroke="#805b5e" stroke-width="1.5" stroke-linecap="round" opacity="0.4"/>',
        '<path d="M -19 -13 C -8 -19 8 -17 18 -10" fill="none" stroke="#b88c80" stroke-width="1.6" stroke-linecap="round" opacity="0.38"/>',
        '</g>',
    ])


def eye_closed(cx: int, cy: int, happy: bool = False, mirror: bool = False) -> str:
    if happy:
        d = "M -18 5 C -9 -5 10 -6 19 4"
    else:
        d = "M -19 0 C -10 8 9 9 19 0"
    tf = f"translate({cx},{cy}) scale({-1 if mirror else 1},1)"
    out = (f'<g transform="{tf}"><path d="{d}" fill="none" stroke="#16131f" stroke-width="3.6" stroke-linecap="round"/>')
    if not happy:
        out += ('<path d="M -19 1 C -22 4 -25 6 -29 7" stroke="#16131f" stroke-width="2.6" stroke-linecap="round" opacity="0.85"/>')
    out += "</g>"
    return out


def brow(kind: str) -> str:
    # Thick, straight brows: inner ends press down for a focused look; the
    # viewer-right brow sits a touch higher, which gives the trademark smirk.
    if kind == "confident":
        l = "M 447 226 C 465 222 486 225 504 232 L 502 241 C 484 233 464 231 449 234 Z"
        r = "M 574 207 C 556 211 537 219 521 228 L 525 237 C 543 225 559 219 576 215 Z"
    elif kind == "raised":
        l = "M 447 226 C 465 222 486 225 504 232 L 502 241 C 484 233 464 231 449 234 Z"
        r = "M 576 200 C 556 205 536 215 520 227 L 524 236 C 544 221 561 214 578 209 Z"
    elif kind == "think":
        l = "M 448 229 C 466 225 486 228 503 235 L 501 243 C 484 236 464 234 450 237 Z"
        r = "M 573 210 C 556 213 538 221 522 231 L 526 239 C 544 228 559 222 575 218 Z"
    elif kind == "soft":
        l = "M 447 227 C 465 223 486 226 503 233 L 501 241 C 484 233 464 231 449 235 Z"
        r = "M 574 210 C 556 213 538 221 521 231 L 525 239 C 543 228 559 222 576 218 Z"
    else:
        l = "M 447 227 C 465 223 486 226 503 233 L 501 241 C 484 233 464 231 449 235 Z"
        r = "M 574 210 C 556 213 538 221 521 231 L 525 239 C 543 228 559 222 576 218 Z"
    return f'<g fill="#14111c">' + f'<path d="{l}"/><path d="{r}"/></g>'


def mouth(kind: str) -> str:
    if kind == "smirk":
        return ('<g fill="none" stroke-linecap="round">'
                '<path d="M 499 303 C 507 306 517 305 525 301 C 528 299 531 296 533 293" stroke="#5d2d3a" stroke-width="2.8"/>'
                '<path d="M 506 312 C 512 314 518 313 523 310" stroke="#c88f86" stroke-width="1.6" opacity="0.42"/>'
                '</g>')
    if kind == "open":
        return ('<g stroke="#4b2230">'
                '<path d="M 500 302 C 507 300 518 300 525 302 C 523 310 517 315 512 315 C 506 315 501 310 500 302 Z" fill="#481b29" stroke-width="2.8" stroke-linejoin="round"/>'
                '<path d="M 502 303 C 508 302 517 302 523 303 L 521 307 C 515 306 508 306 503 307 Z" fill="#fff6ea"/>'
                '<path d="M 506 310 C 510 308 515 308 519 310 C 516 314 509 314 506 310 Z" fill="#c97580"/>'
                '</g>')
    if kind == "open2":
        return ('<g stroke="#4b2230">'
                '<path d="M 501 301 C 507 299 518 299 524 301 C 524 312 518 318 512 318 C 506 318 501 312 501 301 Z" fill="#481b29" stroke-width="2.8" stroke-linejoin="round"/>'
                '<path d="M 503 302 C 509 301 517 301 522 302 L 521 306 C 516 305 509 305 504 306 Z" fill="#fff6ea"/>'
                '<path d="M 507 313 C 511 310 515 310 519 313 C 516 317 510 317 507 313 Z" fill="#c97580"/>'
                '</g>')
    if kind == "small":
        return ('<g fill="none" stroke-linecap="round">'
                '<path d="M 502 304 C 509 302 518 302 525 304" stroke="#5d2d3a" stroke-width="3"/>'
                '<path d="M 507 311 C 512 313 516 312 520 310" stroke="#c88f86" stroke-width="1.8" opacity="0.5"/>'
                '</g>')
    if kind == "soft":
        return ('<g fill="none" stroke-linecap="round">'
                '<path d="M 496 303 C 507 309 521 307 533 298" stroke="#5d2d3a" stroke-width="3"/>'
                '<path d="M 506 313 C 512 315 518 314 523 311" stroke="#c88f86" stroke-width="1.8" opacity="0.5"/>'
                '</g>')
    if kind == "grin":
        return ('<g stroke="#4b2230">'
                '<path d="M 493 300 C 504 297 523 297 534 300 C 531 311 523 318 512 318 C 501 318 494 311 493 300 Z" fill="#481b29" stroke-width="3" stroke-linejoin="round"/>'
                '<path d="M 495 301 C 505 299 522 299 532 301 L 529 308 C 518 305 508 305 497 308 Z" fill="#fff6ea"/>'
                '<path d="M 505 313 C 509 309 517 309 521 312 C 518 317 508 317 505 313 Z" fill="#c97580"/>'
                '</g>')
    return ('<g stroke="#4e2933"><ellipse cx="512" cy="306" rx="4" ry="3" fill="#5e2a36" stroke-width="1.8"/></g>')


def head(expression: str = "confident", tilt: float = 0.0) -> str:
    out = []
    tf = f' transform="rotate({tilt} 512 318)"' if tilt else ''
    out.append(f'<g{tf}>')
    # ears
    out.append(f'<ellipse cx="452" cy="252" rx="8.5" ry="15" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="3.6"/>')
    out.append(f'<ellipse cx="572" cy="252" rx="8.5" ry="15" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="3.6"/>')
    out.append('<g fill="none" stroke="#c08d7e" stroke-width="1.8" stroke-linecap="round" opacity="0.75">'
               '<path d="M 450 245 C 456 250 456 258 451 262"/><path d="M 574 245 C 568 250 568 258 573 262"/></g>')
    # long slim neck
    out.append(f'<path d="M 494 310 L 530 310 L 534 360 C 523 366 500 366 490 360 Z" fill="{SKIN_SH}" stroke="{LINE}" stroke-width="3.8"/>')
    out.append('<path d="M 495 316 C 505 323 520 323 530 316 L 530 331 C 519 337 505 336 494 329 Z" fill="#cf9887" opacity="0.5"/>')
    # face: narrow, angular, sharp jaw
    face = ("M 462 203 C 456 217 453 234 454 250 C 456 267 461 284 472 297 "
            "C 484 311 500 323 512 333 C 524 323 540 311 552 297 "
            "C 563 284 568 267 570 250 C 571 234 568 217 562 203 "
            "C 543 182 481 182 462 203 Z")
    out.append(f'<path d="{face}" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="4.6" stroke-linejoin="round"/>')
    # sculpted cheekbone and jaw shading
    out.append('<path d="M 461 253 C 468 266 477 278 488 288 C 477 283 466 272 459 259 Z" fill="#dfa691" opacity="0.38"/>')
    out.append('<path d="M 563 253 C 556 266 547 278 536 288 C 547 283 558 272 565 259 Z" fill="#dfa691" opacity="0.38"/>')
    out.append('<path d="M 474 300 C 487 313 501 322 512 329 C 523 322 537 313 550 300 C 537 308 524 317 512 321 C 500 317 487 308 474 300 Z" fill="#d8a18d" opacity="0.5"/>')
    # forehead shadow cast by the fringe
    out.append('<path d="M 458 216 C 478 203 505 200 527 204 C 547 207 560 212 568 218 C 552 208 532 205 512 205 C 487 205 470 209 458 216 Z" fill="#d7a490" opacity="0.55"/>')
    if expression == "happy":
        out.append('<ellipse cx="471" cy="278" rx="17" ry="8" fill="url(#blushGrad)" opacity="0.55"/><ellipse cx="553" cy="278" rx="17" ry="8" fill="url(#blushGrad)" opacity="0.55"/>')

    if expression in ("confident", "talk", "talk2", "idle2"):
        out.append(brow("confident"))
        if expression == "idle2":
            out.append(eye_open(484, 249, look=(2.4, 0.2), squint=0.78))
            out.append(eye_open(540, 249, mirror=True, look=(2.4, 0.2), squint=0.78))
        else:
            out.append(eye_open(484, 249, squint=0.78))
            out.append(eye_open(540, 249, mirror=True, squint=0.78))
        out.append(mouth("open2" if expression == "talk2" else ("open" if expression == "talk" else "smirk")))
    elif expression == "magnify":
        out.append(brow("raised"))
        out.append(eye_open(484, 249, look=(-2.6, 0.0), squint=0.82))
        out.append(eye_open(540, 249, mirror=True, look=(-2.6, 0.0), squint=0.82))
        out.append(mouth("smirk"))
    elif expression == "blink":
        out.append(brow("confident"))
        out.append(eye_closed(484, 249))
        out.append(eye_closed(540, 249, mirror=True))
        out.append(mouth("smirk"))
    elif expression == "think":
        out.append(brow("think"))
        out.append(eye_open(484, 249, look=(-3.0, -2.6), squint=0.72))
        out.append(eye_open(540, 249, mirror=True, look=(-3.0, -2.6), squint=0.72))
        out.append(mouth("small"))
    elif expression == "sleep":
        out.append(brow("soft"))
        out.append(eye_closed(484, 249))
        out.append(eye_closed(540, 249, mirror=True))
        out.append(mouth("tiny"))
    elif expression == "happy":
        out.append(brow("raised"))
        out.append(eye_closed(484, 249, happy=True))
        out.append(eye_closed(540, 249, happy=True, mirror=True))
        out.append(mouth("grin"))
    else:
        out.append(brow("confident"))
        out.append(eye_open(484, 249, squint=0.78))
        out.append(eye_open(540, 249, mirror=True, squint=0.78))
        out.append(mouth("smirk"))

    # straight, understated nose
    out.append('<path d="M 512 246 C 510 256 507 268 505 278 C 505 284 510 288 517 286" fill="none" stroke="#b17a6c" stroke-width="2" stroke-linecap="round"/>')
    out.append('<path d="M 513 249 C 512 258 511 266 510 273" fill="none" stroke="#fff4e9" stroke-width="1.4" stroke-linecap="round" opacity="0.65"/>')
    out.append('<path d="M 504 283 C 502 285 502 286 506 287" fill="none" stroke="#b88a7a" stroke-width="1.5" stroke-linecap="round" opacity="0.55"/>')
    out.append('</g>')
    return "".join(out)



# ---------------------------------------------------------------------------
# Outfit
# ---------------------------------------------------------------------------
def leg_shapes(angle_thigh: float = 0.0, angle_shin: float = 0.0, lift: float = 0.0) -> str:
    """One (viewer-left) leg group. Right leg is generated via a mirror wrapper."""
    # Coordinates are for the standing figure. thigh pivots at hip, shin at knee.
    hip = (483.0, 566.0)
    knee = (478.0, 752.0)
    upper = ("M 462 548 L 512 548 C 513 596 510 645 506 684 L 504 762 L 452 762 "
             "C 450 726 451 690 451 666 C 452 632 455 590 462 548 Z")
    lower = ("M 452 738 L 505 735 C 503 776 499 822 499 856 L 500 901 L 457 901 "
             "C 457 868 455 826 452 787 Z")
    boot = ("M 454 891 L 503 891 C 507 912 507 934 502 948 C 497 960 477 966 450 967 "
            "C 424 967 399 962 390 952 C 384 942 393 930 414 920 C 433 912 446 903 454 891 Z")
    return "".join([
        f'<g transform="translate(0 {-lift:.2f})">',
        f'<g transform="rotate({angle_thigh:.2f} {hip[0]} {hip[1]})">',
        f'<path d="{upper}" fill="url(#pantsGrad)" stroke="{LINE}" stroke-width="5.2" stroke-linejoin="round"/>',
        f'<g transform="rotate({angle_shin:.2f} {knee[0]} {knee[1]})">',
        f'<path d="{lower}" fill="url(#pantsGrad)" stroke="{LINE}" stroke-width="5.2" stroke-linejoin="round"/>',
        '<path d="M 469 760 C 468 800 467 845 469 888" fill="none" stroke="#87795f" stroke-width="2.6" stroke-linecap="round" opacity="0.45"/>',
        f'<path d="{boot}" fill="url(#bootGrad)" stroke="{LINE}" stroke-width="5.6" stroke-linejoin="round"/>',
        '<path d="M 452 902 C 466 909 486 909 499 901" fill="none" stroke="#2b1814" stroke-width="4.2" stroke-linecap="round"/>',
        '<path d="M 417 916 C 434 909 449 904 459 898" fill="none" stroke="#ad7851" stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>',
        '<path d="M 423 948 C 447 957 477 958 499 949" fill="none" stroke="#1a1111" stroke-width="4.8" stroke-linecap="round"/>',
        '<g fill="none" stroke="#1d1211" stroke-width="2.2" stroke-linecap="round" opacity="0.75">'
        '<path d="M 463 904 L 470 910 M 475 904 L 482 910 M 487 902 L 493 908"/></g>',
        '</g></g></g>',
    ])


def legs_walk(phase: float | None = None) -> str:
    """Both legs. phase in [0,1) drives a twelve-frame front-view step cycle.

    Each leg alternates: planted (straight) for half the cycle, then a swung
    phase where the whole leg lifts, the thigh abducts slightly and the shin
    folds in toward the knee.  The lifts are deliberately generous so the leg
    motion reads clearly even at the pet's small default size.
    """
    if phase is None:
        left = leg_shapes(0.0, 0.0, 0.0)
        right = '<g transform="translate(1024,0) scale(-1,1)">' + leg_shapes(0.0, 0.0, 0.0) + '</g>'
        return left + right

    def swing_for(q: float) -> float:
        q = q % 1.0
        if q < 0.5:
            return math.sin(math.pi * q / 0.5)
        return 0.0

    lq = swing_for(phase)
    rq = swing_for(phase + 0.5)
    # viewer-left leg: lifts, thigh draws in a little, shin folds up
    left = leg_shapes(2.0 * lq, 9.0 * lq, 30.0 * lq)
    # mirrored right leg uses the same local angles (the mirror flips them visually)
    right = '<g transform="translate(1024,0) scale(-1,1)">' + leg_shapes(2.0 * rq, 9.0 * rq, 30.0 * rq) + '</g>'
    return left + right


def torso() -> str:
    out = []
    # hip block to keep the two animated legs joined under the waistcoat
    out.append(f'<path d="M 462 548 L 562 548 L 568 604 L 456 604 Z" fill="#1d1e20" stroke="{LINE}" stroke-width="5.2" stroke-linejoin="round"/>')
    # shirt
    out.append(f'<path d="M 469 346 L 555 346 L 568 566 L 456 566 Z" fill="url(#shirtGrad)" stroke="{LINE}" stroke-width="5"/>')
    # collar tips
    out.append(f'<path d="M 485 350 L 512 382 L 498 407 L 470 360 Z" fill="#fffaf0" stroke="{LINE}" stroke-width="4.2" stroke-linejoin="round"/>')
    out.append(f'<path d="M 539 350 L 512 382 L 526 407 L 554 360 Z" fill="#fffaf0" stroke="{LINE}" stroke-width="4.2" stroke-linejoin="round"/>')
    # slim black tie
    out.append(f'<path d="M 509 386 L 515 386 L 522 452 L 512 466 L 502 452 Z" fill="#17161a" stroke="{LINE}" stroke-width="3.4" stroke-linejoin="round"/>')
    out.append('<path d="M 511 396 L 516 441" stroke="#5a5a60" stroke-width="1.8" opacity="0.7" stroke-linecap="round"/>')
    # waistcoat panels
    out.append(f'<path d="M 468 372 C 480 396 500 422 512 440 L 512 568 L 452 568 C 456 522 459 452 468 376 Z" fill="url(#vestGrad)" stroke="{LINE}" stroke-width="4.8" stroke-linejoin="round"/>')
    out.append(f'<path d="M 556 372 C 544 396 524 422 512 440 L 512 568 L 572 568 C 568 522 565 452 556 376 Z" fill="url(#vestGrad)" stroke="{LINE}" stroke-width="4.8" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#8a826d" stroke-width="2.2" opacity="0.4" stroke-linecap="round">'
               '<path d="M 474 392 C 484 416 498 434 507 447"/><path d="M 550 392 C 540 416 526 434 517 447"/></g>')
    # waistcoat buttons
    for y in (474, 510, 542):
        out.append(f'<circle cx="512" cy="{y}" r="5.8" fill="url(#hornGrad)" stroke="{LINE}" stroke-width="2.2"/>')
        out.append(f'<circle cx="{509.5}" cy="{y-1.8}" r="1.7" fill="#fff0bf" opacity="0.9"/>')
    # pocket watch chain
    out.append(f'<path d="M 520 478 C 532 494 543 492 550 480" fill="none" stroke="{BRASS}" stroke-width="2.4" stroke-linecap="round"/>')
    out.append(f'<path d="M 520 478 C 532 494 543 492 550 480" fill="none" stroke="#fff2c1" stroke-width="1" stroke-linecap="round" opacity="0.6"/>')
    # waistcoat points at the bottom
    out.append(f'<path d="M 470 568 L 486 582 L 500 568 M 554 568 L 538 582 L 524 568" fill="none" stroke="{LINE}" stroke-width="3.4" stroke-linejoin="round"/>')
    return "".join(out)


def coat(sway: float = 0.0) -> str:
    """Tailored charcoal coat with swept hem, popped collar and brass details."""
    out = []
    left = ("M 458 342 C 428 345 402 357 386 383 C 372 407 365 445 359 488 "
            "C 353 528 344 563 339 603 C 333 650 320 713 303 777 "
            "C 296 800 291 814 286 823 C 317 834 359 837 402 832 L 449 825 "
            "C 454 780 457 738 460 698 C 463 652 460 603 461 565 "
            "C 463 515 472 466 492 414 Z")
    for flip in (False, True):
        # tiny sway applied by shearing the lower panel is overkill; rotation around the chest reads naturally
        tf = f' transform="translate(1024,0) scale(-1,1)"' if flip else ''
        rot = f' rotate({(-sway if flip else sway):.2f} 512 380)'
        out.append(f'<g{tf}><g transform="{rot.strip()}">'
                   f'<path d="{left}" fill="url(#coatGrad)"/>'
                   f'<path d="{left}" fill="url(#tweedPattern)" opacity="0.9"/>'
                   f'<path d="{left}" fill="none" stroke="{LINE}" stroke-width="6.4" stroke-linejoin="round"/>'
                   f'</g></g>')
    # inner edge shadow / rim highlight
    out.append('<g fill="none" stroke="#120e0b" stroke-width="7" stroke-linecap="round" opacity="0.55">'
               '<path d="M 486 420 C 471 480 465 530 461 585 C 458 640 463 705 458 780 C 456 800 453 816 450 826"/>'
               '<path d="M 538 420 C 553 480 559 530 563 585 C 566 640 561 705 566 780 C 568 800 571 816 574 826"/></g>')
    out.append('<g fill="none" stroke="#a6967b" stroke-width="3.2" stroke-linecap="round" opacity="0.5">'
               '<path d="M 389 391 C 374 432 363 492 355 544"/><path d="M 635 391 C 650 432 661 492 669 544"/>'
               '<path d="M 345 627 C 333 691 318 756 300 806"/><path d="M 679 627 C 691 691 706 756 724 806"/></g>')
    # long tailored vertical seams
    out.append('<g fill="none" stroke="#14100d" stroke-width="3" stroke-linecap="round" opacity="0.45">'
               '<path d="M 426 384 C 407 482 399 620 380 808"/><path d="M 598 384 C 617 482 625 620 644 808"/></g>')
    # hem shadow
    out.append('<g fill="none" stroke="#0e0b08" stroke-width="5" stroke-linecap="round" opacity="0.55">'
               '<path d="M 292 824 C 328 834 371 837 411 831"/><path d="M 732 824 C 696 834 653 837 613 831"/></g>')

    # brass buttons down the open front
    for fx, y in ((435, 594), (426, 656), (416, 720), (405, 786)):
        for x in (fx, 1024 - fx):
            out.append(f'<circle cx="{x}" cy="{y}" r="8.3" fill="url(#hornGrad)" stroke="{LINE}" stroke-width="3"/>')
            out.append(f'<circle cx="{x-2.8}" cy="{y-2.6}" r="2.3" fill="#d9c8a5" opacity="0.65"/>')

    # welt pockets
    out.append('<g fill="none" stroke="#13100c" stroke-width="5" stroke-linecap="round">'
               '<path d="M 349 633 C 366 640 387 642 402 640"/><path d="M 622 640 C 637 642 658 640 675 633"/></g>')
    out.append('<g fill="none" stroke="#8f8168" stroke-width="2" stroke-linecap="round" opacity="0.45">'
               '<path d="M 350 629 C 367 635 386 637 401 635"/><path d="M 623 635 C 638 637 657 635 674 629"/></g>')

    # popped collar shapes around the scarf (drawn over the scarf later? kept here for structure)
    return "".join(out)


def collar() -> str:
    out = []
    l = ("M 469 333 C 446 330 424 320 410 303 C 399 328 401 358 414 386 "
         "C 431 401 452 397 467 384 C 474 368 472 350 469 333 Z")
    r = ("M 555 333 C 578 330 600 320 614 303 C 625 328 623 358 610 386 "
         "C 593 401 572 397 557 384 C 550 368 552 350 555 333 Z")
    for d in (l, r):
        out.append(f'<path d="{d}" fill="url(#coatLapel)" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#8a9bc2" stroke-width="2.8" stroke-linecap="round" opacity="0.5">'
               '<path d="M 416 330 C 417 352 425 372 442 386"/><path d="M 608 330 C 607 352 599 372 582 386"/></g>')
    # long notch lapels falling below the scarf
    out.append(f'<path d="M 451 386 L 486 452 L 469 514 L 447 464 L 437 481 L 424 430 Z" fill="url(#coatLapel)" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>')
    out.append(f'<path d="M 573 386 L 538 452 L 555 514 L 577 464 L 587 481 L 600 430 Z" fill="url(#coatLapel)" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#7e91b8" stroke-width="2.2" stroke-linecap="round" opacity="0.42">'
               '<path d="M 455 400 L 475 444"/><path d="M 569 400 L 549 444"/></g>')
    # 221B brass pin on the right lapel
    out.append('<g transform="translate(579,495)">'
               '<circle r="15" fill="url(#brassGrad)" stroke="#17131f" stroke-width="3.2"/>'
               '<circle r="11" fill="none" stroke="#7b581f" stroke-width="1.6" stroke-dasharray="2 3"/>'
               '<text x="0" y="4" text-anchor="middle" font-family="Georgia, Times New Roman, serif" font-weight="bold" font-size="9.2" fill="#3c2a12">221B</text>'
               '</g>')
    return "".join(out)


# ---------------------------------------------------------------------------
# Classic Holmes costume - tweed Inverness cape over the dark coat
# ---------------------------------------------------------------------------
def cape(sway: float = 0.0) -> str:
    out = []
    stroke = f'stroke="{LINE}" stroke-linejoin="round"'
    left = ("M 466 344 C 430 346 394 360 370 386 C 340 418 326 468 318 518 "
            "C 312 560 304 598 296 636 C 292 656 288 674 284 690 "
            "C 318 704 362 708 398 704 C 418 702 438 696 450 688 "
            "C 448 640 450 598 456 556 C 460 516 468 470 480 432 "
            "C 484 404 482 370 466 344 Z")
    for flip in (False, True):
        tf = '<g transform="translate(1024,0) scale(-1,1)">' if flip else '<g>'
        rot = (-sway if flip else sway)
        out.append(f'{tf}<g transform="rotate({rot:.2f} 512 380)">'
                   f'<path d="{left}" fill="url(#tweedGrad)" {stroke} stroke-width="6.2"/>'
                   f'<path d="{left}" fill="url(#tweedPattern)" opacity="0.95"/>'
                   f'</g></g>')
    # warm inner shading and rim light
    out.append('<g fill="none" stroke="#2c2118" stroke-width="6" stroke-linecap="round" opacity="0.42">'
               '<path d="M 456 556 C 450 598 448 640 450 688"/>'
               '<path d="M 568 556 C 574 598 576 640 574 688"/></g>')
    out.append('<g fill="none" stroke="#f3ddb0" stroke-width="2.6" stroke-linecap="round" opacity="0.38">'
               '<path d="M 383 390 C 354 426 339 479 328 531 C 320 577 310 626 296 674"/>'
               '<path d="M 641 390 C 670 426 685 479 696 531 C 704 577 714 626 728 674"/>'
               '<path d="M 300 697 C 336 706 378 707 410 700"/><path d="M 724 697 C 688 706 646 707 614 700"/></g>')
    # cape hem facing
    out.append('<g fill="none" stroke="#2c2118" stroke-width="4.2" stroke-linecap="round" opacity="0.6">'
               '<path d="M 288 688 C 320 700 362 704 398 700 C 416 698 436 692 450 685"/>'
               '<path d="M 736 688 C 704 700 662 704 626 700 C 608 698 588 692 574 685"/></g>')
    # shoulder seams + herringbone seam lines
    out.append('<g fill="none" stroke="#2c2118" stroke-width="2.6" stroke-linecap="round" opacity="0.46">'
               '<path d="M 402 372 C 438 390 457 420 466 460"/>'
               '<path d="M 622 372 C 586 390 567 420 558 460"/>'
               '<path d="M 360 450 C 380 444 404 444 428 450"/><path d="M 664 450 C 644 444 620 444 596 450"/></g>')
    return "".join(out)


def scarf(sway: float = 0.0) -> str:
    out = []
    # long tail falling over the left chest; optional sway around its anchor
    out.append(f'<g transform="rotate({sway:.2f} 438 392)">')
    tail = ("M 436 378 C 415 410 400 463 392 513 C 386 549 384 579 386 601 "
            "C 387 619 407 626 426 616 C 446 607 448 590 442 572 "
            "C 428 527 431 480 452 429 Z")
    out.append(f'<path d="{tail}" fill="url(#scarfTail)" stroke="{LINE}" stroke-width="5.6" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#8cc1db" stroke-width="3" stroke-linecap="round" opacity="0.38">'
               '<path d="M 434 408 C 418 452 408 510 405 565 C 403 588 406 603 414 612"/>'
               '<path d="M 444 420 C 431 465 420 518 416 571 C 414 591 418 604 425 611"/>'
               '<path d="M 425 393 C 410 432 398 477 392 520"/></g>')
    out.append('<g fill="none" stroke="#17364a" stroke-width="3.4" stroke-linecap="round" opacity="0.55">'
               '<path d="M 441 383 C 420 431 406 489 398 546"/><path d="M 419 608 C 424 613 430 616 437 615"/></g>')
    # knit ticks on tail
    out.append('<g fill="none" stroke="#a9d8ee" stroke-width="2.2" stroke-linecap="round" opacity="0.28">'
               '<path d="M 410 440 L 422 444 M 403 482 L 416 486 M 399 524 L 412 529 M 396 566 L 409 570 M 398 596 L 411 600"/></g>')
    # little tassels
    out.append('<g fill="none" stroke="#1f3e51" stroke-width="6" stroke-linecap="round">'
               '<path d="M 398 620 L 394 635"/><path d="M 410 623 L 407 639"/><path d="M 423 621 L 423 638"/><path d="M 435 614 L 437 630"/></g>')
    out.append('<g fill="none" stroke="#5e98b7" stroke-width="3" stroke-linecap="round">'
               '<path d="M 398 620 L 394 635"/><path d="M 410 623 L 407 639"/><path d="M 423 621 L 423 638"/><path d="M 435 614 L 437 630"/></g>')
    out.append('</g>')

    # shorter right tail tucked near the right arm
    out.append('<g transform="rotate(' + f'{-sway*0.6:.2f}' + ' 572 390)">')
    out.append(f'<path d="M 566 378 C 589 396 604 432 602 466 C 600 483 587 489 576 478 C 564 464 558 427 556 394 Z" fill="url(#scarfTail)" stroke="{LINE}" stroke-width="5.2" stroke-linejoin="round"/>')
    out.append('<path d="M 575 400 C 591 422 595 450 592 467" fill="none" stroke="#85bcd8" stroke-width="2.8" stroke-linecap="round" opacity="0.38"/>')
    out.append('</g>')

    # chunky wrap around the neck
    wrap = ("M 449 321 C 474 308 496 326 512 327 C 540 328 560 310 583 320 "
            "C 601 335 607 363 595 386 C 572 407 542 412 512 411 "
            "C 479 412 444 405 426 383 C 414 361 425 334 449 321 Z")
    out.append('<g transform="translate(0 5)">')
    out.append(f'<path d="{wrap}" fill="url(#scarfGrad)" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#173b50" stroke-width="4.4" stroke-linecap="round" opacity="0.68">'
               '<path d="M 432 360 C 472 383 553 384 595 357"/>'
               '<path d="M 434 383 C 471 402 549 403 590 380"/></g>')
    out.append('<g fill="none" stroke="#9bd1e8" stroke-width="3.6" stroke-linecap="round" opacity="0.5">'
               '<path d="M 442 340 C 472 354 497 357 518 356"/><path d="M 540 352 C 559 348 575 341 588 332"/>'
               '<path d="M 446 370 C 473 381 495 386 517 386"/><path d="M 541 384 C 561 380 578 373 589 364"/></g>')
    out.append('<g fill="none" stroke="#b0def0" stroke-width="2.2" stroke-linecap="round" opacity="0.32">'
               '<path d="M 470 323 L 468 330 M 492 326 L 492 334 M 532 326 L 533 334 M 554 322 L 557 330"/></g>')
    out.append('</g>')
    return "".join(out)


# ---------------------------------------------------------------------------
# Arms
# ---------------------------------------------------------------------------
def arm_pocket() -> str:
    """Viewer-left sleeve with a hand tucked into the coat pocket (mirror for the other arm)."""
    d = "M 411 367 C 377 390 357 434 350 484 C 344 527 348 564 363 597 C 372 618 384 632 399 640"
    out = [f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="45" stroke-linecap="round" stroke-linejoin="round"/>',
           f'<path d="{d}" fill="none" stroke="url(#tweedGrad)" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>',
           '<path d="M 398 387 C 372 421 357 464 353 505" fill="none" stroke="#9a8a6a" stroke-width="2.8" stroke-linecap="round" opacity="0.5"/>',
           '<path d="M 353 505 C 352 535 359 562 372 585" fill="none" stroke="#111521" stroke-width="3.6" stroke-linecap="round" opacity="0.5"/>',
           '<path d="M 357 610 C 369 623 384 632 399 637" fill="none" stroke="#141927" stroke-width="3" stroke-linecap="round" opacity="0.65"/>',
           '<path d="M 366 583 C 361 594 360 606 362 617" fill="none" stroke="#8f8166" stroke-width="2" stroke-linecap="round" opacity="0.45"/>']
    return "".join(out)


def arms_idle() -> str:
    return arm_pocket() + '<g transform="translate(1024,0) scale(-1,1)">' + arm_pocket() + '</g>'


def arms_walk(sway: float = 0.0) -> str:
    left = f'<g transform="rotate({sway:.2f} 411 371)">' + arm_pocket() + '</g>'
    right = '<g transform="translate(1024,0) scale(-1,1)"><g transform="rotate(' + f'{-sway:.2f}' + ' 411 371)">' + arm_pocket() + '</g></g>'
    return left + right


def arm_think_right() -> str:
    """Character's left arm raised; knuckles resting against the chin."""
    upper = "M 622 371 L 666 488"
    fore = "M 666 488 L 584 365"
    out = [
        f'<g fill="none" stroke="{LINE}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{upper}" stroke-width="46"/><path d="{fore}" stroke-width="43"/></g>',
        '<g fill="none" stroke="url(#tweedGrad)" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{upper}" stroke-width="35"/><path d="{fore}" stroke-width="32"/></g>',
        '<g fill="none" stroke-linecap="round">'
        '<path d="M 631 389 C 643 414 654 445 661 470" stroke="#9a8a6a" stroke-width="2.6" opacity="0.5"/>'
        '<path d="M 655 473 L 605 391" stroke="#87795f" stroke-width="2.4" opacity="0.42"/>'
        '<path d="M 667 493 C 652 503 637 502 624 488" stroke="#16120f" stroke-width="3.4" opacity="0.5"/>'
        '<path d="M 588 376 C 592 380 596 383 602 386" stroke="#16120f" stroke-width="3" opacity="0.65"/>'
        '</g>',
        f'<g transform="rotate(-20 558 323)">'
        f'<ellipse cx="558" cy="323" rx="27" ry="31" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="5.4"/>'
        '<path d="M 539 310 C 550 300 569 301 578 313" fill="none" stroke="#dca38e" stroke-width="3" stroke-linecap="round" opacity="0.75"/>'
        '<path d="M 540 322 C 547 327 554 327 560 323 M 542 333 C 550 338 558 337 565 332 M 549 344 C 557 347 566 344 571 338" fill="none" stroke="#c58b76" stroke-width="2.4" stroke-linecap="round"/>'
        '</g>',
    ]
    return "".join(out)


def arm_magnify_left() -> str:
    """Raised left arm with a brass magnifying glass and a lively lens glint."""
    upper = "M 414 371 L 350 488"
    fore = "M 350 488 L 380 379"
    out = [
        f'<g fill="none" stroke="{LINE}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{upper}" stroke-width="46"/><path d="{fore}" stroke-width="42"/></g>',
        '<g fill="none" stroke="url(#tweedGrad)" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{upper}" stroke-width="35"/><path d="{fore}" stroke-width="31"/></g>',
        '<g fill="none" stroke-linecap="round">'
        '<path d="M 403 386 L 362 467" stroke="#9a8a6a" stroke-width="2.6" opacity="0.5"/>'
        '<path d="M 360 468 L 374 413" stroke="#87795f" stroke-width="2.4" opacity="0.42"/>'
        '<path d="M 348 491 C 362 500 376 496 384 480" stroke="#16120f" stroke-width="3.2" opacity="0.5"/>'
        '<path d="M 361 405 C 368 397 375 389 383 383" stroke="#16120f" stroke-width="3" opacity="0.65"/>'
        '</g>',
        # wooden handle
        f'<path d="M 391 343 L 348 251" stroke="{LINE}" stroke-width="23" stroke-linecap="round"/>',
        '<path d="M 391 343 L 348 251" stroke="#5a3423" stroke-width="15" stroke-linecap="round"/>',
        '<path d="M 385 327 L 360 270" stroke="#a36e47" stroke-width="3.4" stroke-linecap="round" opacity="0.65"/>',
        f'<circle cx="350" cy="255" r="11" fill="url(#brassGrad)" stroke="{LINE}" stroke-width="3"/>',
        # gripping hand
        '<g transform="rotate(25 386 334)">'
        f'<ellipse cx="386" cy="334" rx="26" ry="30" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="5.4"/>'
        '<path d="M 364 326 C 374 319 392 320 403 330" fill="none" stroke="#dca38e" stroke-width="3" stroke-linecap="round" opacity="0.75"/>'
        '<path d="M 369 334 C 374 329 382 331 388 337 M 370 343 C 375 338 383 341 390 347 M 375 352 C 382 347 390 351 394 355" fill="none" stroke="#c58b76" stroke-width="2.4" stroke-linecap="round"/>'
        '</g>',
    ]
    # lens
    cx, cy, r = 316, 184, 76
    out += [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#lensGrad)" stroke="{LINE}" stroke-width="20"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#brassGrad)" stroke-width="12.5"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r-11}" fill="none" stroke="#6e5020" stroke-width="2.4" opacity="0.55"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r-13}" fill="none" stroke="#fff2bd" stroke-width="2.2" opacity="0.55"/>',
        f'<path d="M {cx-50} {cy-18} C {cx-45} {cy-45} {cx-24} {cy-58} {cx-2} {cy-59}" fill="none" stroke="#ffffff" stroke-width="6.5" stroke-linecap="round" opacity="0.9"/>',
        f'<circle cx="{cx+26}" cy="{cy-36}" r="5.5" fill="#ffffff" opacity="0.82"/>',
    ]
    for sx, sy, s in ((231, 119, 12), (396, 116, 10), (236, 249, 8), (416, 228, 7)):
        out.append(f'<path d="M {sx} {sy-s} Q {sx} {sy} {sx+s} {sy} Q {sx} {sy} {sx} {sy+s} Q {sx} {sy} {sx-s} {sy} Q {sx} {sy} {sx} {sy-s} Z" fill="#ffe4a2" stroke="#8f6a2b" stroke-width="2.2"/>')
    return "".join(out)


# ---------------------------------------------------------------------------
# Pose assembly
# ---------------------------------------------------------------------------
def build_svg(pose: str = "idle", phase: float | None = None) -> str:
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">',
        DEFS,
    ]

    def body(s: str) -> str:
        # A slimmer, taller silhouette: the body is narrowed around its axis.
        return '<g transform="translate(512 0) scale(0.87 1) translate(-512 0)">' + s + '</g>'

    def headgroup(s: str) -> str:
        # The head is drawn a touch larger to keep the face readable at pet size.
        return '<g transform="translate(512 335) scale(1.06) translate(-512 -335)">' + s + '</g>'

    def collar_group(s: str) -> str:
        return '<g transform="translate(512 0) scale(0.94 1) translate(-512 0)">' + s + '</g>'

    if pose == "walk":
        p = phase if phase is not None else 0.0
        # v3.4: walking uses dedicated side-view frames instead of the
        # front-facing body. The idle and interaction poses stay untouched.
        from side_walk import build_side_walk_svg
        return build_side_walk_svg(p, DEFS)

    parts.append(headgroup(hair_back()))
    parts.append(body(legs_walk(None)))
    parts.append(body(torso()))
    parts.append(body(coat()))
    # Pocket arms are painted before the cape so the dark tweed Inverness
    # silhouette is clean, exactly like the reference full-body photo.
    if pose == "think":
        parts.append(body(arm_pocket()))
    elif pose == "magnify":
        parts.append(body('<g transform="translate(1024,0) scale(-1,1)">' + arm_pocket() + '</g>'))
    else:
        parts.append(body(arms_idle()))
    parts.append(body(cape()))
    exp = "confident"
    if pose in ("idle", "idle2", "blink", "talk", "talk2", "think", "magnify", "sleep", "happy"):
        exp = pose
    parts.append(headgroup(head(exp)))
    parts.append(collar_group(collar()))
    parts.append(headgroup(hair_front()))
    parts.append(headgroup(deerstalker()))
    if pose != "sleep":
        parts.append(headgroup(pipe()))
    if pose == "think":
        parts.append(body(arm_think_right()))
    elif pose == "magnify":
        parts.append(body(arm_magnify_left()))
    if pose == "sleep":
        parts.append(zzz())
    parts.append('</svg>')
    return "".join(parts)


def zzz() -> str:
    out = []
    for x, y, sz, op in ((615, 150, 38, 0.95), (661, 100, 48, 0.9), (714, 46, 58, 0.85)):
        out.append(f'<g transform="translate({x},{y})" opacity="{op}">'
                   f'<path d="M 0 0 L {sz} 0 L 0 {sz} L {sz} {sz}" fill="none" stroke="#f6eeff" stroke-width="{max(7, sz*0.2):.0f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.5"/>'
                   f'<path d="M 0 0 L {sz} 0 L 0 {sz} L {sz} {sz}" fill="none" stroke="#7f6ba0" stroke-width="{max(3.5, sz*0.085):.0f}" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return "".join(out)


SIMPLE_POSES = ["idle", "idle2", "blink", "talk", "talk2", "think", "magnify", "sleep", "happy"]
WALK_FRAME_COUNT = 12
WALK_PHASES = [i / WALK_FRAME_COUNT for i in range(WALK_FRAME_COUNT)]


def pose_list():
    for i in range(WALK_FRAME_COUNT):
        yield ("walk%d" % (i + 1), "walk", WALK_PHASES[i])


def render(name: str, pose: str, phase: float | None = None) -> None:
    svg = build_svg(pose, phase)
    (RAW / f"{name}.svg").write_text(svg, encoding="utf-8")
    data = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=1024, height=1024))
    (RAW / f"{name}.png").write_bytes(data)
    print("rendered", name, len(data))


def preview_on(bg_color="#e8e1d5"):
    from PIL import Image
    for nm in ["idle"]:
        p = RAW / f"{nm}.png"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGBA")
        bg = Image.new("RGBA", im.size, bg_color)
        bg.alpha_composite(im)
        bg.convert("RGB").resize((900, 900), Image.LANCZOS).save(PREVIEW / f"{nm}.png")


if __name__ == "__main__":
    args = sys.argv[1:] or ["idle"]
    if args == ["all"]:
        for nm in SIMPLE_POSES:
            render(nm, nm)
        for nm, pose, ph in pose_list():
            render(nm, pose, ph)
    else:
        for nm in args:
            if nm.startswith("walk"):
                idx = int(nm[4:]) - 1
                render(nm, "walk", WALK_PHASES[idx])
            else:
                render(nm, nm)
    preview_on()
