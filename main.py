#!/usr/bin/env python3
"""Draw a newspaper front page summing up the world news of
Saturday 28 November 2026 as one 1024x1024 PNG.

Everything on the page is fixed text baked into this file, drawn with
Pillow. No network, no clock, no randomness: running it twice writes
byte-identical output to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

News verified against AP / Reuters / The Hindu / NDTV reporting of
28 November 2026 (see README.md for the story list).
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 38

PAPER = (248, 244, 234)
INK = (26, 26, 26)
SOFT_INK = (74, 74, 74)
RULE = (26, 26, 26)
RED = (178, 34, 28)
NAVY = (31, 60, 99)
CARD_BG = (255, 255, 255)
CARD_EDGE = (205, 198, 184)
TICKER_BG = (26, 26, 26)
TICKER_FG = (248, 244, 234)

# Font loading: the judging sandbox is a slim Python image with no system
# fonts installed, so no single font path may be assumed to exist. Each
# family lists candidate files in preference order (DejaVu first, then
# Noto); the first file that actually exists on disk wins. If no candidate
# exists anywhere, fall back to Pillow's built-in default font so the
# program still runs to completion instead of exiting with an error.
SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
]
SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]
SANS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def font(candidates, size):
    """Load the first available font from a candidate list.

    Each candidate is checked for existence before loading, and a file
    that fails to load is skipped. When no candidate is usable, return
    Pillow's built-in default font (with the requested size when the
    installed Pillow supports it).
    """
    for path in candidates:
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow older than 10.1 has no size argument
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, color):
    """Small caps section label with a short red rule above it."""
    fnt = font(SANS_BOLD, 15)
    draw.rectangle([x, y, x + 34, y + 4], fill=color)
    draw.text((x, y + 10), label, font=fnt, fill=color)
    return y + 32


# ---------------------------------------------------------------- stories

LEAD = {
    "kicker": "LEAD STORY  ·  TAIWAN",
    "headline": "Taiwan votes as 33 Chinese warplanes circle the island",
    "deck": (
        "Voters chose mayors and county chiefs across 22 cities and counties, "
        "and decided a referendum on reversing the nuclear-free energy policy. "
        "The opposition Kuomintang held Taipei and New Taipei, while the ruling "
        "DPP gained seats elsewhere."
    ),
}

CARDS = [
    {
        "kicker": "AFGHANISTAN",
        "color": (178, 34, 28),
        "headline": "Blast beside a school kills 10",
        "body": (
            "An explosives depot blew up next to a middle school in Kunar "
            "province; about 110 people were wounded, most of them pupils."
        ),
    },
    {
        "kicker": "UKRAINE",
        "color": (31, 60, 99),
        "headline": "A record night of drones",
        "body": (
            "Russia says it shot down 1,246 Ukrainian drones overnight — a "
            "record claim. Nine people were killed in Ukraine; Kyiv proposed "
            "a Black Sea ceasefire."
        ),
    },
    {
        "kicker": "AUSTRALIA",
        "color": (42, 110, 62),
        "headline": "Victoria turns conservative",
        "body": (
            "The Liberal–National Coalition won a landslide in Victoria, "
            "ending 12 years of Labor rule. Jess Wilson is set to become premier."
        ),
    },
    {
        "kicker": "SPAIN",
        "color": (146, 90, 12),
        "headline": "Spain votes tomorrow",
        "body": (
            "A snap general election on Sunday: final polls put the "
            "conservative People's Party ahead, with far-right Vox in third."
        ),
    },
    {
        "kicker": "GAZA",
        "color": (122, 44, 96),
        "headline": "Two more MSF staff killed",
        "body": (
            "An Israeli strike outside a Gaza City clinic killed two "
            "Médecins Sans Frontières staff — 17 of the charity's staff have "
            "now died in Gaza."
        ),
    },
    {
        "kicker": "KENYA",
        "color": (90, 60, 30),
        "headline": "Doomsday cult leader guilty",
        "body": (
            "Paul Mackenzie was convicted of the manslaughter of 123 followers "
            "he told to fast to death in the Shakahola forest."
        ),
    },
]

TICKER = (
    "ALSO  ·  Germany passes a record €556bn budget  ·  Myanmar wedding "
    "airstrike kills about 20  ·  US disables a ship defying its Iran "
    "blockade  ·  Peru helicopter crash kills 8  ·  Argentina bans printing "
    "money for the state  ·  Netanyahu offers rival a rotating premiership"
)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    y = 30
    draw.text(
        (W // 2, y),
        "THE WORLD IN ONE PICTURE",
        font=font(SERIF_BOLD, 54),
        fill=INK,
        anchor="ma",
    )
    y += 74
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)
    y += 12
    draw.text(
        (W // 2, y),
        "SATURDAY, 28 NOVEMBER 2026  —  SIX STORIES THAT DEFINED THE DAY",
        font=font(SANS_BOLD, 17),
        fill=RED,
        anchor="ma",
    )
    y += 30
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)

    # ---- lead story ----------------------------------------------------
    y += 18
    y = kicker(draw, MARGIN, y, LEAD["kicker"], RED)
    head_fnt = font(SERIF_BOLD, 40)
    head_lines = wrap(draw, LEAD["headline"], head_fnt, W - 2 * MARGIN)
    y = draw_lines(draw, head_lines, MARGIN, y, head_fnt, INK, 48)
    y += 8
    deck_fnt = font(SERIF, 20)
    deck_lines = wrap(draw, LEAD["deck"], deck_fnt, W - 2 * MARGIN)
    y = draw_lines(draw, deck_lines, MARGIN, y, deck_fnt, SOFT_INK, 28)
    y += 16
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)

    # ---- story cards: 2 rows x 3 columns ------------------------------
    grid_top = y + 16
    gap = 16
    card_w = (W - 2 * MARGIN - 2 * gap) // 3
    card_h = 208
    for row in range(2):
        for col in range(3):
            card = CARDS[row * 3 + col]
            x0 = MARGIN + col * (card_w + gap)
            y0 = grid_top + row * (card_h + gap)
            draw.rectangle(
                [x0, y0, x0 + card_w, y0 + card_h],
                fill=CARD_BG,
                outline=CARD_EDGE,
                width=1,
            )
            cx, cy = x0 + 16, y0 + 14
            cy = kicker(draw, cx, cy, card["kicker"], card["color"])
            h_fnt = font(SERIF_BOLD, 21)
            h_lines = wrap(draw, card["headline"], h_fnt, card_w - 32)
            cy = draw_lines(draw, h_lines, cx, cy, h_fnt, INK, 26)
            cy += 6
            b_fnt = font(SANS, 15)
            b_lines = wrap(draw, card["body"], b_fnt, card_w - 32)
            draw_lines(draw, b_lines, cx, cy, b_fnt, SOFT_INK, 21)

    # ---- ticker ---------------------------------------------------------
    ty = grid_top + 2 * card_h + gap + 16
    draw.rectangle([MARGIN, ty, W - MARGIN, ty + 84], fill=TICKER_BG)
    t_fnt = font(SANS, 16)
    t_lines = wrap(draw, TICKER, t_fnt, W - 2 * MARGIN - 32)
    draw_lines(draw, t_lines, MARGIN + 16, ty + 12, t_fnt, TICKER_FG, 23)

    # ---- footer ---------------------------------------------------------
    draw.text(
        (W // 2, H - 34),
        "Sources: AP · Reuters · The Hindu · NDTV  —  28 November 2026",
        font=font(SANS, 13),
        fill=SOFT_INK,
        anchor="ma",
    )
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img = build()
    img.save(path, format="PNG")
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
