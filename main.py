#!/usr/bin/env python3
"""news-image-20261205-lucy: draw Saturday 5 December 2026's world news
as one 1024x1024 front-page image.

The grader runs Python 3.13 with stdlib only and no Pillow installed, so
this program unpacks the vendored Pillow wheel (vendor/*.whl) into a temp
directory at run time and imports Pillow from there. If that import fails
(for example on a machine whose CPython does not match the wheel), it falls
back to a system-installed Pillow. The drawing itself is fully
deterministic: the same fonts, the same layout constants and no timestamps,
so repeated runs write byte-identical PNGs.
"""

import os
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _load_pillow():
    """Import Pillow, preferring the vendored wheel shipped in the repo."""
    wheel = next(ROOT.glob("vendor/pillow-*.whl"), None)
    if wheel is not None and wheel.is_file():
        tmp = tempfile.mkdtemp(prefix="pillow-wheel-")
        try:
            with zipfile.ZipFile(wheel) as zf:
                zf.extractall(tmp)
            sys.path.insert(0, tmp)
            from PIL import Image, ImageDraw, ImageFont

            return Image, ImageDraw, ImageFont
        except Exception:
            # Wheel cannot load here (wrong CPython, corrupt file, ...):
            # drop the extracted copy from the path and from the module
            # cache (a half-imported PIL would otherwise shadow the
            # system one), then try system Pillow.
            if tmp in sys.path:
                sys.path.remove(tmp)
            for name in [n for n in sys.modules
                         if n == "PIL" or n.startswith("PIL.")]:
                del sys.modules[name]
    from PIL import Image, ImageDraw, ImageFont

    return Image, ImageDraw, ImageFont


Image, ImageDraw, ImageFont = _load_pillow()

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)      # warm newsprint
INK = (28, 28, 28)           # near-black text
NAVY = (22, 35, 63)          # masthead
CRIMSON = (163, 22, 33)      # ribbon + lead accent
CARD = (255, 253, 248)       # story cards
GREY = (90, 90, 90)          # secondary text
HAIRLINE = (180, 172, 158)   # thin rules
WHITE = (255, 255, 255)

# Card accent colours, one per story.
ACCENTS = {
    "heat": (217, 93, 0),
    "vote": (29, 78, 216),
    "game": (124, 58, 237),
    "soil": (45, 122, 62),
    "chess": (51, 65, 85),
    "cricket": (14, 116, 144),
}

W, H = 1024, 1024


def font(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / name), size)


def fit_font(draw, text, name, start, max_width):
    """Largest size <= start whose rendered width fits max_width."""
    size = start
    while size > 10:
        fnt = font(name, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 2
    return font(name, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text_block(draw, lines, fnt, x, y, fill, leading=None, align="left",
               max_width=None):
    """Draw lines top to bottom; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in lines:
        if align == "center" and max_width is not None:
            lx = x + (max_width - draw.textlength(line, font=fnt)) // 2
        else:
            lx = x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_sun(d, cx, cy, r, colour):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    for k in range(8):
        import math

        a = math.pi * k / 4
        x1 = cx + int((r + 3) * math.cos(a))
        y1 = cy + int((r + 3) * math.sin(a))
        x2 = cx + int((r + 9) * math.cos(a))
        y2 = cy + int((r + 9) * math.sin(a))
        d.line([x1, y1, x2, y2], fill=colour, width=3)


def icon_ballot(d, cx, cy, r, colour):
    d.rectangle([cx - 13, cy - 9, cx + 13, cy + 13], outline=colour, width=3)
    d.line([cx - 13, cy - 9, cx + 13, cy - 9], fill=colour, width=3)
    d.line([cx - 8, cy + 2, cx - 2, cy + 8, cx + 9, cy - 5], fill=colour,
           width=3)


def icon_gamepad(d, cx, cy, r, colour):
    d.rounded_rectangle([cx - 16, cy - 10, cx + 16, cy + 10], radius=8,
                        fill=colour)
    d.ellipse([cx - 10, cy - 3, cx - 4, cy + 3], fill=WHITE)
    d.ellipse([cx + 4, cy - 3, cx + 10, cy + 3], fill=WHITE)


def icon_sprout(d, cx, cy, r, colour):
    d.line([cx, cy + 12, cx, cy - 4], fill=colour, width=3)
    d.ellipse([cx - 14, cy - 12, cx - 1, cy - 1], fill=colour)
    d.ellipse([cx + 1, cy - 12, cx + 14, cy - 1], fill=colour)


def icon_pawn(d, cx, cy, r, colour):
    d.ellipse([cx - 7, cy - 13, cx + 7, cy + 1], fill=colour)
    d.polygon([(cx - 5, cy - 2), (cx + 5, cy - 2), (cx + 11, cy + 12),
               (cx - 11, cy + 12)], fill=colour)


def icon_ball(d, cx, cy, r, colour):
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=colour)
    d.arc([cx - 11, cy - 11, cx + 11, cy + 11], start=200, end=340,
          fill=WHITE, width=2)


ICONS = {
    "heat": icon_sun,
    "vote": icon_ballot,
    "game": icon_gamepad,
    "soil": icon_sprout,
    "chess": icon_pawn,
    "cricket": icon_ball,
}

# ---------------------------------------------------------------- content
LEAD_KICKER = "LEAD STORY  \u2022  UNITED STATES"
LEAD_HEADLINE = "FIRING SQUAD AT FORT HOOD"
LEAD_BODY = (
    "Nidal Hasan, the Fort Hood shooter, is to be executed at 1 p.m. CT "
    "today. The U.S. Supreme Court refused on Friday to halt it. It would "
    "be the first U.S. military execution since 1961 \u2014 and the first "
    "by firing squad since 1945. Hasan killed 13 people at the base in 2009."
)

GRID = [
    ("heat", "AUSTRALIA",
     "40\u00b0C HEAT SWEEPS THE EAST COAST",
     "Extreme heat grips the east coast today; millions sweltering."),
    ("vote", "VICTORIA, AUSTRALIA",
     "VICTORIANS GO TO THE POLLS TODAY",
     "State election today; Labor defends government after a dramatic final week."),
    ("game", "GAMING",
     "'OUT OF TIME' FINALE TODAY",
     "Fortnite Chapter 7 ends with the live event at 2 p.m. ET; Chapter 8 begins."),
    ("soil", "OBSERVANCES",
     "WORLD SOIL DAY",
     "Also International Volunteer Day \u2014 5 December."),
    ("chess", "CHESS \u2022 GENEVA",
     "CHESS RESTS; GAME 10 ON SUNDAY",
     "Rest day in the World Championship; Sindarov leads Gukesh 5\u00bd\u20133\u00bd."),
    ("cricket", "CRICKET \u2022 INDIA",
     "SMAT FINAL TOMORROW",
     "Baroda v Andhra in Nagpur on Sunday; Andhra's first-ever final."),
]

TICKER = (
    "Fort Hood execution 1pm CT  \u2022  40\u00b0C heat, eastern Australia  "
    "\u2022  Victorians vote today  \u2022  Fortnite 'Out of Time' 2pm ET  "
    "\u2022  World Soil Day  \u2022  Chess Game 10 Sunday  \u2022  SMAT final: "
    "Baroda v Andhra"
)

FOOTER = ("All stories happened or were first reported on "
          "Saturday 5 December 2026.")


# ---------------------------------------------------------------- drawing
def draw_masthead(d):
    d.rectangle([0, 0, W, 96], fill=NAVY)
    title = font("DejaVuSerif-Bold.ttf", 62)
    title = fit_font(d, "THE WORLD IN ONE DAY", "DejaVuSerif-Bold.ttf", 62, 960)
    tw = d.textlength("THE WORLD IN ONE DAY", font=title)
    d.text(((W - tw) / 2, 16), "THE WORLD IN ONE DAY", font=title, fill=WHITE)
    d.rectangle([0, 96, W, 134], fill=CRIMSON)
    ribbon = font("DejaVuSans-Bold.ttf", 28)
    label = "SATURDAY 5 DECEMBER 2026"
    rw = d.textlength(label, font=ribbon)
    d.text(((W - rw) / 2, 101), label, font=ribbon, fill=WHITE)


def draw_flag_strip(d, x0, y0, x1, y1):
    """A small Stars-and-Stripes band, the lead story's visual anchor."""
    stripes = 13
    sh = (y1 - y0) / stripes
    for i in range(stripes):
        colour = (178, 34, 52) if i % 2 == 0 else WHITE
        d.rectangle([x0, y0 + i * sh, x1, y0 + (i + 1) * sh], fill=colour)
    canton_w = (x1 - x0) * 0.4
    canton_h = sh * 7
    d.rectangle([x0, y0, x0 + canton_w, y0 + canton_h], fill=(60, 59, 110))
    for row in range(5):
        for col in range(6):
            px = x0 + 9 + col * (canton_w - 18) / 5
            py = y0 + 4 + row * (canton_h - 8) / 4
            d.ellipse([px - 2.2, py - 2.2, px + 2.2, py + 2.2], fill=WHITE)


def draw_lead(d):
    x0, y0, x1, y1 = 24, 148, 1000, 462
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=NAVY, width=2)
    d.rectangle([x0, y0, x0 + 10, y1], fill=CRIMSON)
    kicker = font("DejaVuSans-Bold.ttf", 21)
    d.text((x0 + 28, y0 + 16), LEAD_KICKER, font=kicker, fill=CRIMSON)
    head = fit_font(d, LEAD_HEADLINE, "DejaVuSerif-Bold.ttf", 56, x1 - x0 - 56)
    hw = d.textlength(LEAD_HEADLINE, font=head)
    d.text(((W - hw) / 2, y0 + 46), LEAD_HEADLINE, font=head, fill=INK)
    d.line([x0 + 28, y0 + 118, x1 - 28, y0 + 118], fill=HAIRLINE, width=2)
    body_font = font("DejaVuSans.ttf", 25)
    lines = wrap(d, LEAD_BODY, body_font, x1 - x0 - 56)
    text_block(d, lines, body_font, x0 + 28, y0 + 134, INK, leading=32)
    draw_flag_strip(d, x0 + 28, y1 - 44, x1 - 28, y1 - 14)


def draw_card(d, box, key, kicker_text, headline, detail):
    x0, y0, x1, y1 = box
    accent = ACCENTS[key]
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=HAIRLINE, width=1)
    d.rectangle([x0, y0, x1, y0 + 8], fill=accent)
    kick = font("DejaVuSans-Bold.ttf", 17)
    d.text((x0 + 14, y0 + 18), kicker_text, font=kick, fill=accent)
    ICONS[key](d, x1 - 26, y0 + 34, 11, accent)
    head_font = font("DejaVuSans-Bold.ttf", 24)
    lines = wrap(d, headline, head_font, x1 - x0 - 28)
    y = text_block(d, lines, head_font, x0 + 14, y0 + 48, INK, leading=29)
    det_font = font("DejaVuSans.ttf", 19)
    dlines = wrap(d, detail, det_font, x1 - x0 - 28)
    text_block(d, dlines, det_font, x0 + 14, y + 8, GREY, leading=24)


def draw_grid(d):
    cw, ch, gap = 312, 188, 16
    x_start, y_start = 28, 480
    for i, (key, kicker_text, headline, detail) in enumerate(GRID):
        col, row = i % 3, i // 3
        x0 = x_start + col * (cw + gap)
        y0 = y_start + row * (ch + gap)
        draw_card(d, (x0, y0, x0 + cw, y0 + ch), key, kicker_text,
                  headline, detail)


def draw_ticker(d):
    d.rectangle([0, 886, W, 966], fill=INK)
    label = font("DejaVuSans-Bold.ttf", 20)
    d.text((28, 894), "TODAY IN BRIEF", font=label, fill=(255, 196, 66))
    # Shrink until the ticker fits two lines inside the band, so no line
    # can ever spill past the band's bottom edge.
    size = 20
    while size > 14:
        tick_font = font("DejaVuSans.ttf", size)
        lines = wrap(d, TICKER, tick_font, W - 56)
        if len(lines) <= 2:
            break
        size -= 1
    text_block(d, lines, tick_font, 28, 922, WHITE, leading=size + 5)


def draw_footer(d):
    foot = font("DejaVuSans.ttf", 18)
    fw = d.textlength(FOOTER, font=foot)
    d.text(((W - fw) / 2, 980), FOOTER, font=foot, fill=GREY)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_lead(d)
    draw_grid(d)
    draw_ticker(d)
    draw_footer(d)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG",
             compress_level=6)


if __name__ == "__main__":
    main()
