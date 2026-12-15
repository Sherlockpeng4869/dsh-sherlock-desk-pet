# -*- coding: utf-8 -*-
"""Side-view walk cycle for Sherlock (v3.4).

The idle and interaction poses stay front-facing.  While the pet walks left or
right, these twelve frames show him in a genuine right-facing side profile:
one visible eye, profile nose, ear, and pipe pointing forward.  The deerstalker
is lowered onto a fuller hair mass so hat and head read as one head shape.
One full gait cycle is 12 frames at 12 fps.

The module is imported lazily by build_art.py (walk branch) so it can reuse
the palette, gradients and tweed pattern from that file via DEFS.
"""
from __future__ import annotations

import math

LINE = "#121019"
BRASS = "#c79a4a"

# proportions (source pixels on the 1024 canvas)
HIP_Y = 600.0
BOB = 26.2
LEN_THIGH = 190.0
LEN_SHIN = 170.0
STRIDE = 22.0
KNEE = 34.0
NEAR_HIP_X = 515.0
FAR_HIP_X = 500.0


def _pt(origin, angle_deg, length):
    a = math.radians(angle_deg)
    return (origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length)


def _leg(hip, theta, bend, far=False):
    """One profile leg as two tapered capsules + an ankle-rotated boot."""
    knee = _pt(hip, theta, LEN_THIGH)
    shin_theta = theta - bend
    ankle = _pt(knee, shin_theta, LEN_SHIN)
    pants = "#1d1b1b" if far else "#2c2b2d"
    knee_col = pants
    foot_angle = -0.62 * theta - 0.25 * bend
    out = []
    out.append('<g fill="none" stroke-linecap="round" stroke-linejoin="round">')
    out.append(f'<path d="M {hip[0]:.1f} {hip[1]:.1f} L {knee[0]:.1f} {knee[1]:.1f} L {ankle[0]:.1f} {ankle[1]:.1f}" '
               f'stroke="{LINE}" stroke-width="48"/>')
    out.append(f'<path d="M {hip[0]:.1f} {hip[1]:.1f} L {knee[0]:.1f} {knee[1]:.1f}" '
               f'stroke="{pants}" stroke-width="39"/>')
    out.append(f'<path d="M {knee[0]:.1f} {knee[1]:.1f} L {ankle[0]:.1f} {ankle[1]:.1f}" '
               f'stroke="{pants}" stroke-width="37"/>')
    out.append(f'<path d="M {hip[0] + 6:.1f} {hip[1] + 24:.1f} L {knee[0] + 6:.1f} {knee[1] - 40:.1f}" '
               f'stroke="#514b44" stroke-width="4" opacity="0.45"/>')
    out.append(f'<path d="M {knee[0] + 4:.1f} {knee[1] + 30:.1f} L {ankle[0] + 4:.1f} {ankle[1] - 66:.1f}" '
               f'stroke="#514b44" stroke-width="3.4" opacity="0.4"/>')
    out.append('</g>')
    # boot in local coordinates: heel left, toe right, sole at y=+24
    boot = ("M -24 -4 C -24 -14 -14 -17 -2 -16 L 22 -15 C 40 -14 56 -6 63 6 "
            "C 67 14 61 22 48 23 L -12 23 C -22 23 -28 15 -26 5 Z")
    boot_fill = "url(#bootGrad)"
    out.append(f'<g transform="translate({ankle[0]:.1f} {ankle[1]:.1f}) rotate({foot_angle:.2f})">'
               f'<path d="{boot}" fill="{boot_fill}" stroke="{LINE}" stroke-width="5.5" stroke-linejoin="round"/>'
               '<path d="M -20 12 C 4 17 34 17 58 11" fill="none" stroke="#7c5c48" stroke-width="2.4" opacity="0.55" stroke-linecap="round"/>'
               '<path d="M 28 -5 C 42 -3 52 2 59 8" fill="none" stroke="#a07962" stroke-width="2" opacity="0.45" stroke-linecap="round"/>'
               '</g>')
    return "".join(out)


def _coat_tails():
    """Long tweed coat tail behind the legs (under the cape)."""
    shape = ("M 396 604 C 378 672 360 744 342 822 C 396 838 472 840 552 826 "
             "C 564 796 572 756 574 716 L 560 604 Z")
    return (f'<path d="{shape}" fill="url(#coatGrad)" stroke="{LINE}" stroke-width="6.2" stroke-linejoin="round"/>'
            f'<path d="{shape}" fill="url(#tweedPattern)" opacity="0.9"/>'
            '<g fill="none" stroke="#0e0c09" stroke-width="3" stroke-linecap="round" opacity="0.5">'
            '<path d="M 452 650 C 432 706 412 776 398 826"/>'
            '<path d="M 512 648 C 488 708 466 778 452 828"/></g>'
            '<g fill="none" stroke="#a6967b" stroke-width="2.4" opacity="0.32" stroke-linecap="round">'
            '<path d="M 404 622 C 388 678 371 742 356 806"/></g>')


def _side_cloak(sway):
    """Tweed Inverness cloak seen from the side, facing right."""
    shape = ("M 472 336 C 440 341 412 354 390 382 C 365 416 347 468 335 522 "
             "C 323 576 313 632 303 690 C 297 720 294 742 292 756 "
             "C 328 780 390 788 452 784 C 514 780 568 770 612 750 "
             "C 620 708 625 660 620 610 C 615 552 604 492 590 436 "
             "C 576 392 552 356 516 341 Z")
    out = []
    out.append(f'<path d="{shape}" fill="url(#coatGrad)" stroke="{LINE}" stroke-width="6.6" stroke-linejoin="round"/>')
    out.append(f'<path d="{shape}" fill="url(#tweedPattern)" opacity="0.95"/>')
    # back rim-light / fold shading
    out.append('<g fill="none" stroke="#b2a184" stroke-width="3" stroke-linecap="round" opacity="0.4">'
               '<path d="M 408 386 C 380 430 359 494 345 558 C 334 610 321 668 307 726"/>'
               '<path d="M 312 756 C 350 767 400 770 450 768"/></g>')
    out.append('<g fill="none" stroke="#0d0b09" stroke-width="4.6" stroke-linecap="round" opacity="0.55">'
               '<path d="M 454 438 C 430 492 415 570 404 650 C 399 688 395 718 393 746"/>'
               '<path d="M 520 454 C 504 520 496 604 496 696"/>'
               '<path d="M 566 430 C 574 480 582 536 586 584"/>'
               '<path d="M 311 758 C 350 776 405 783 458 780 C 520 777 575 764 608 748"/></g>')
    # cape-layer edge seam across the shoulder
    out.append('<path d="M 392 490 C 430 512 502 522 562 506 C 586 500 602 488 611 474" '
               'fill="none" stroke="#0d0b09" stroke-width="3.6" opacity="0.45" stroke-linecap="round"/>')
    out.append('<path d="M 402 484 C 440 504 506 512 560 498" fill="none" stroke="#b2a184" '
               'stroke-width="2.2" opacity="0.32" stroke-linecap="round"/>')
    # front closure seam + horn buttons
    seam = "M 536 350 C 552 402 570 464 582 526 C 595 598 601 682 603 746"
    out.append(f'<path d="{seam}" fill="none" stroke="#0d0b09" stroke-width="3.4" opacity="0.65" stroke-linecap="round"/>')
    for (bx, by) in ((561, 432), (574, 482), (584, 534), (593, 588), (599, 642), (602, 696)):
        out.append(f'<circle cx="{bx}" cy="{by}" r="8.2" fill="url(#hornGrad)" stroke="{LINE}" stroke-width="2.6"/>')
        out.append(f'<circle cx="{bx - 2.5}" cy="{by - 2.4}" r="2.1" fill="#d9c8a5" opacity="0.5"/>')
    return "".join(out)


def _back_collar():
    shape = ("M 466 332 C 440 318 414 302 389 288 C 398 326 410 358 434 384 "
             "C 448 396 466 388 475 370 Z")
    return (f'<path d="{shape}" fill="url(#coatLapel)" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="{shape}" fill="url(#tweedPattern)" opacity="0.8"/>'
            '<path d="M 410 316 C 418 344 428 366 444 382" fill="none" stroke="#b2a184" stroke-width="2.4" opacity="0.35" stroke-linecap="round"/>')


def _front_collar():
    shape = ("M 520 344 C 540 349 556 362 566 380 C 564 396 554 408 540 416 "
             "C 528 400 518 378 512 352 Z")
    return (f'<path d="{shape}" fill="url(#coatLapel)" stroke="{LINE}" stroke-width="5.5" stroke-linejoin="round"/>'
            f'<path d="{shape}" fill="url(#tweedPattern)" opacity="0.72"/>')


def _face():
    out = []
    face = ("M 532 184 C 550 190 563 208 565 228 C 566 238 563 245 559 250 "
            "C 565 255 573 262 581 271 C 586 278 586 285 581 288 "
            "C 577 291 572 292 568 294 C 571 298 577 301 579 306 "
            "C 575 310 569 311 567 314 C 571 318 568 324 561 327 "
            "C 550 332 534 333 518 331 C 497 328 478 314 468 293 "
            "C 458 270 462 240 474 216 C 486 196 508 184 532 184 Z")
    out.append(f'<path d="{face}" fill="url(#skinGrad)" stroke="{LINE}" stroke-width="4.8" stroke-linejoin="round"/>')
    # small, tidy ear on the side of the head
    out.append('<g transform="translate(487 262) scale(0.78) translate(-487 -262)">')
    out.append(f'<path d="M 486 240 C 473 234 463 244 465 260 C 467 279 482 290 496 282 C 505 276 506 262 500 251 Z" '
               f'fill="url(#skinGrad)" stroke="{LINE}" stroke-width="3.6"/>')
    out.append('<path d="M 484 248 C 477 252 477 262 482 270" fill="none" stroke="#b98372" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>')
    out.append('</g>')
    # sideburn shadow, cheekbone & jaw shading
    out.append('<path d="M 474 218 C 484 236 488 260 488 282 C 481 268 474 246 470 226 Z" fill="#d7a490" opacity="0.45"/>')
    out.append('<path d="M 471 278 C 480 300 498 319 521 329 C 500 327 482 311 470 292 Z" fill="#d9a48f" opacity="0.5"/>')
    out.append('<path d="M 506 274 C 523 286 541 289 556 283 C 543 296 520 294 506 274 Z" fill="#e2ad99" opacity="0.32"/>')
    # eye
    out.append('<g transform="translate(535 247) scale(1.15 0.92)">')
    out.append('<path d="M -16 -2 C -10 -8 -2 -10 5 -8 C 11 -6 15 -2 18 2 C 13 8 4 11 -3 10 C -9 9 -14 5 -16 -2 Z" fill="#fffaf4"/>')
    out.append('<g clip-path="url(#eyeClip)">')
    out.append('<ellipse cx="3" cy="1.4" rx="8.4" ry="10.4" fill="url(#irisGrad)" stroke="#18283a" stroke-width="2.2"/>')
    out.append('<ellipse cx="3" cy="2.4" rx="3.6" ry="6.2" fill="#0c1420"/>')
    out.append('<path d="M -3 8 C 0 10.8 6 10.8 9 8" fill="none" stroke="#d8fbff" stroke-width="1.8" opacity="0.55" stroke-linecap="round"/>')
    out.append('<circle cx="0" cy="-2" r="2.4" fill="#ffffff"/>')
    out.append('<circle cx="6" cy="6" r="1.2" fill="#ffffff" opacity="0.9"/>')
    out.append('<rect x="-20" y="-16" width="40" height="11" fill="url(#lidShade)"/>')
    out.append('</g>')
    out.append('<path d="M -21 -4 C -15 -12 -4 -14 4 -13 C 13 -12 19 -6 22 1" fill="none" stroke="#15121e" stroke-width="4.4" stroke-linecap="round"/>')
    out.append('<path d="M -21 -4 L -30 -8 L -20 -7 Z" fill="#15121e"/>')
    out.append('<path d="M -13 8 C -5 13 5 13 14 7" fill="none" stroke="#805b5e" stroke-width="1.5" stroke-linecap="round" opacity="0.4"/>')
    out.append('<path d="M -19 -13 C -8 -19 8 -17 18 -10" fill="none" stroke="#b88c80" stroke-width="1.6" stroke-linecap="round" opacity="0.38"/>')
    out.append('</g>')
    # eyebrow
    out.append('<path d="M 510 226 C 525 218 546 216 564 223 C 547 221 528 224 514 232 Z" fill="#14111c"/>')
    # nose nostril + mouth (slight confident smirk)
    out.append('<path d="M 560 286 C 565 291 571 292 576 289" fill="none" stroke="#a87365" stroke-width="1.8" stroke-linecap="round" opacity="0.6"/>')
    out.append('<path d="M 550 302 C 559 305 568 304 577 299" fill="none" stroke="#5d2d3a" stroke-width="3" stroke-linecap="round"/>')
    out.append('<path d="M 561 310 C 567 310 572 307 577 304" fill="none" stroke="#c88f86" stroke-width="1.6" stroke-linecap="round" opacity="0.42"/>')
    # forehead shadow from the hat brim
    out.append('<path d="M 480 214 C 502 208 531 206 552 215 C 560 219 564 224 566 228 C 552 214 530 210 510 211 C 497 212 488 215 480 220 Z" fill="#d7a490" opacity="0.55"/>')
    return "".join(out)


def _hair_back():
    # fuller crown: several overlapping round curls tuck right up under the hat
    blobs = [(499, 201, 28), (522, 197, 26), (544, 208, 20), (510, 181, 22), (482, 191, 24),
             (476, 220, 26), (456, 244, 27), (449, 272, 24), (458, 296, 21), (476, 310, 16), (444, 300, 13)]
    body = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for cx, cy, r in blobs)
    out = (f'<g fill="{LINE}" stroke="{LINE}" stroke-width="10">{body}</g>'
           f'<g fill="url(#hairBackGrad)">{body}</g>')
    out += ('<g fill="none" stroke="#8e94c2" stroke-width="3.2" stroke-linecap="round" opacity="0.42">'
            '<path d="M 449 222 C 438 236 437 252 444 266"/>'
            '<path d="M 458 250 C 447 264 448 280 456 290"/>'
            '<path d="M 432 284 C 431 294 436 300 442 304"/></g>')
    out += ('<g fill="none" stroke="#100e18" stroke-width="2.4" stroke-linecap="round" opacity="0.6">'
            '<path d="M 467 202 C 453 214 443 232 441 250"/>'
            '<path d="M 457 268 C 450 278 451 290 458 299"/></g>')
    return out


def _hair_front():
    out = []
    locks = [
        # forelock: comma curl over the forehead
        "M 536 180 C 523 186 516 199 520 211 C 524 221 535 227 545 225 C 552 223 553 216 547 211 C 540 204 541 195 550 184 Z",
        # a second bang in the gap between the centre and the temple
        "M 516 184 C 503 194 500 207 505 218 C 509 226 520 230 527 226 C 521 219 519 210 521 201 C 523 194 528 188 535 184 Z",
        # short curl at the front edge of the hat, softening the hairline
        "M 545 184 C 557 191 563 204 560 217 C 557 225 548 229 541 224 C 537 220 540 216 546 211 C 549 204 546 195 540 189 Z",
        # short fringe sweeping back from the temple
        "M 514 182 C 496 186 484 197 480 211 C 478 222 482 233 491 238 C 492 226 497 212 508 201 Z",
        # temple curl in front of the ear
        "M 497 214 C 488 230 488 248 495 262 C 500 250 501 232 508 218 Z",
        # little curl at the nape
        "M 450 278 C 438 288 437 304 448 313 C 459 322 472 315 474 302 C 476 292 464 288 458 296 C 455 288 454 282 457 275 Z",
    ]
    for d in locks:
        out.append(f'<path d="{d}" fill="url(#hairGrad)" stroke="{LINE}" stroke-width="4.6" stroke-linejoin="round"/>')
    out.append('<g fill="none" stroke="#8e94c2" stroke-width="3.2" stroke-linecap="round" opacity="0.55">'
               '<path d="M 528 189 C 522 199 521 209 525 218"/>'
               '<path d="M 495 194 C 488 204 486 216 489 228"/>'
               '<path d="M 541 216 C 545 221 546 223 543 225"/>'
               '<path d="M 512 193 C 507 203 506 212 510 221"/>'
               '<path d="M 552 194 C 556 202 556 210 552 217"/>'
               '<path d="M 495 224 C 492 237 493 248 496 257"/>'
               '<path d="M 452 285 C 444 293 446 305 454 311"/></g>')
    return "".join(out)


def _deerstalker():
    out = []
    stroke = f'stroke="{LINE}" stroke-linejoin="round"'
    # back bill peeking out left
    out.append(f'<path d="M 445 157 C 420 159 395 167 372 181 C 396 189 420 187 448 179 Z" '
               f'fill="url(#tweedDark)" {stroke} stroke-width="5"/>')
    out.append('<path d="M 388 176 C 404 169 424 163 443 160" fill="none" stroke="#cfbb94" stroke-width="2" opacity="0.4" stroke-linecap="round"/>')
    # crown
    crown = ("M 436 177 C 431 126 458 86 508 72 C 561 82 591 118 587 163 "
             "C 579 181 558 190 536 190 L 456 190 C 444 188 438 185 436 177 Z")
    out.append(f'<path d="{crown}" fill="url(#tweedGrad)" {stroke} stroke-width="6"/>')
    out.append(f'<path d="{crown}" fill="url(#tweedPattern)"/>')
    # seams
    out.append('<g fill="none" stroke="#2e2218" stroke-width="2.6" stroke-linecap="round" opacity="0.6">'
               '<path d="M 505 73 C 498 103 492 138 490 172"/>'
               '<path d="M 548 87 C 559 107 568 135 573 162"/></g>')
    out.append('<g fill="none" stroke="#f0d9ab" stroke-width="2.2" stroke-linecap="round" opacity="0.32">'
               '<path d="M 453 122 C 469 99 490 84 512 78"/><path d="M 520 131 C 535 125 551 128 563 138"/></g>')
    # ear flap folded up on the side: subtle panel seams instead of a hard oval
    flap = "M 466 146 C 486 124 520 117 548 128 C 550 147 540 165 524 177 C 506 188 484 184 470 172 C 461 162 461 152 466 146 Z"
    out.append(f'<path d="{flap}" fill="#1e1a14" opacity="0.22"/>')
    out.append('<g fill="none" stroke="#2e2218" stroke-width="3" stroke-linecap="round" opacity="0.55">'
               '<path d="M 466 148 C 486 126 520 119 548 130"/>'
               '<path d="M 469 171 C 488 185 518 188 542 178"/></g>')
    out.append('<path d="M 476 150 C 492 134 518 128 540 135" fill="none" stroke="#cdb78e" stroke-width="2.4" opacity="0.36" stroke-linecap="round"/>')
    # strap + small knot at the crown (ear flaps tied up)
    out.append(f'<path d="M 469 90 C 486 80 522 74 548 82 C 548 88 546 94 542 98 C 520 88 494 90 474 99 Z" '
               f'fill="url(#tweedDark)" {stroke} stroke-width="4"/>')
    out.append(f'<circle cx="515" cy="82" r="7.5" fill="#3d2f22" {stroke} stroke-width="3.6"/>')
    # front bill (juts right over the brow)
    bill = "M 556 158 C 584 157 618 165 644 181 C 622 190 590 194 556 188 Z"
    out.append(f'<path d="{bill}" fill="url(#tweedDark)" {stroke} stroke-width="5.5"/>')
    out.append(f'<path d="{bill}" fill="url(#tweedPattern)" opacity="0.85"/>')
    out.append('<path d="M 570 163 C 592 164 613 170 632 179" fill="none" stroke="#f2ddb3" stroke-width="2.2" opacity="0.38" stroke-linecap="round"/>')
    out.append('<path d="M 436 177 C 470 194 540 194 587 176" fill="none" stroke="#241a12" stroke-width="3.2" opacity="0.65"/>')
    return "".join(out)


def _pipe():
    out = []
    # stem from the corner of the mouth forward and slightly down
    stem = "M 571 302 C 587 301 601 307 613 319 C 616 322 620 325 625 327"
    out.append(f'<path d="{stem}" fill="none" stroke="{LINE}" stroke-width="9.5" stroke-linecap="round"/>')
    out.append(f'<path d="{stem}" fill="none" stroke="#28221d" stroke-width="5.2" stroke-linecap="round"/>')
    out.append('<path d="M 580 302 C 592 304 603 310 612 318" fill="none" stroke="#8c7a61" stroke-width="1.8" stroke-linecap="round" opacity="0.6"/>')
    bowl = "M 609 318 C 625 312 643 318 650 333 C 660 352 655 374 640 384 C 621 395 598 387 591 368 C 584 349 590 328 609 318 Z"
    out.append(f'<path d="{bowl}" fill="#5a2d23" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>')
    out.append('<path d="M 599 345 C 599 362 607 378 621 384 C 607 384 594 371 592 356 Z" fill="#3a1b16" opacity="0.7"/>')
    out.append('<path d="M 635 327 C 645 337 650 351 649 363" fill="none" stroke="#a25f47" stroke-width="4.2" stroke-linecap="round" opacity="0.55"/>')
    out.append(f'<ellipse cx="621" cy="323" rx="18" ry="6" transform="rotate(18 621 323)" fill="#3c1e18" stroke="{LINE}" stroke-width="3.2"/>')
    out.append(f'<path d="M 606 339 C 617 345 633 345 644 338" fill="none" stroke="{BRASS}" stroke-width="4.8" stroke-linecap="round"/>')
    out.append('<path d="M 606 339 C 617 345 633 345 644 338" fill="none" stroke="#ffe3a0" stroke-width="1.4" stroke-linecap="round" opacity="0.7"/>')
    return "".join(out)


def _neck_and_shirt():
    out = []
    neck = "M 498 316 L 538 322 L 538 364 L 486 362 Z"
    out.append(f'<path d="{neck}" fill="#e6b7a1" stroke="{LINE}" stroke-width="4.2" stroke-linejoin="round"/>')
    out.append('<path d="M 498 322 C 512 333 527 332 537 326 L 537 341 C 522 348 507 346 492 337 Z" fill="#c89480" opacity="0.55"/>')
    # off-white shirt / collar
    out.append(f'<path d="M 505 356 L 548 352 L 562 375 L 548 392 L 527 376 Z" fill="#fffaf0" stroke="{LINE}" stroke-width="4.2" stroke-linejoin="round"/>')
    # black tie
    out.append(f'<path d="M 546 368 L 561 374 L 563 430 L 549 440 L 539 428 Z" fill="#17161a" stroke="{LINE}" stroke-width="3.4" stroke-linejoin="round"/>')
    out.append('<path d="M 553 378 L 556 424" fill="none" stroke="#58565f" stroke-width="1.8" opacity="0.7" stroke-linecap="round"/>')
    return "".join(out)


def _shirt_center():
    """White wing collar + black tie, centred on the reused front head."""
    out = ['<g transform="translate(-30 0)">']
    out.append(f'<path d="M 505 356 L 548 352 L 562 375 L 548 392 L 527 376 Z" fill="#fffaf0" stroke="{LINE}" stroke-width="4.2" stroke-linejoin="round"/>')
    out.append(f'<path d="M 546 368 L 561 374 L 563 430 L 549 440 L 539 428 Z" fill="#17161a" stroke="{LINE}" stroke-width="3.4" stroke-linejoin="round"/>')
    out.append('<path d="M 553 378 L 556 424" fill="none" stroke="#58565f" stroke-width="1.8" opacity="0.7" stroke-linecap="round"/>')
    out.append('</g>')
    return "".join(out)


def build_side_walk_svg(phase: float, defs: str) -> str:
    p = phase % 1.0
    cyc = 2.0 * math.pi * p
    bob = -BOB * (math.sin(cyc) ** 2)
    sway = math.sin(cyc)

    # two legs, opposite phase. Far leg starts at the back, near leg forward.
    far_theta = -STRIDE * math.cos(cyc)
    far_bend = KNEE * max(0.0, math.sin(cyc))
    near_theta = STRIDE * math.cos(cyc)
    near_bend = KNEE * max(0.0, -math.sin(cyc))

    hip_y = HIP_Y + bob
    far = _leg((FAR_HIP_X, hip_y), far_theta, far_bend, far=True)
    near = _leg((NEAR_HIP_X, hip_y), near_theta, near_bend, far=False)

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">',
        defs,
        f'<g transform="translate(0 {bob:.2f})">',
    ]
    # back hair sits behind the collar
    parts.append(_hair_back())
    parts.append(_coat_tails())
    parts.append(far)
    parts.append(near)
    # cloak: gentle pendulum around the shoulders follows the step
    parts.append(f'<g transform="rotate({1.35 * sway:.2f} 500 350)">' + _side_cloak(sway) + '</g>')
    parts.append(_neck_and_shirt())
    parts.append(_back_collar())
    parts.append(_front_collar())
    parts.append(_face())
    parts.append(_hair_front())
    # eyebrow on top of the fringe so it stays readable in profile
    parts.append('<path d="M 504 223 C 521 213 546 211 566 220 C 546 217 528 220 510 231 Z" fill="#14111c"/>')
    # The old hat sat visibly above the narrow profile skull.  Drop it onto
    # the new hair volume so the brim overlaps the fringe and top curls.
    parts.append('<g transform="translate(0 16)">' + _deerstalker() + '</g>')
    parts.append(_pipe())
    parts.append('</g></svg>')
    return "".join(parts)
