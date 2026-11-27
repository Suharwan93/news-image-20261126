#!/usr/bin/env python3
"""Paint the front-page picture for the 26 November 2026 news bounty.

The frozen stories live in news.json; this script turns them into a
1024x1024 newspaper page: masthead, lead story, six more stories in a
grid, a ticker strip and a sources footer. The grader never runs this
file. It runs main.py instead, which copies the finished entry.png
into /output. This file is only the build-time painter.

Everything about the picture is fixed: the news never changes, the
fonts and the geometry never change, and nothing reads the clock or
rolls dice, so running the script twice writes the exact same bytes.
Run it with `python3 draw.py`, or `python3 draw.py --output out.png`
to pick another path. It needs Pillow, see requirements.txt.
"""

import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
EDGE = 36

CREAM = (251, 250, 247)
CARBON = (17, 17, 17)
DEEP = (16, 36, 62)
SCARLET = (185, 28, 28)
ASH = (90, 90, 90)
HAIR = (180, 180, 175)
BODY_GREY = (60, 60, 60)

# Colour for each story tag; anything unlisted falls back to scarlet.
TAG_PAINT = {
    "MIDDLE EAST": (185, 28, 28),
    "GAZA": (140, 20, 20),
    "UKRAINE": (30, 64, 175),
    "MARKETS": (21, 101, 52),
    "TECH": (107, 33, 168),
    "PACIFIC": (13, 116, 128),
}

# Where to look for each typeface, best first. DejaVu is on most Linux
# boxes; Liberation covers the rest.
TYPEFACES = {
    "serif_bold": (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ),
    "sans_bold": (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ),
    "sans": (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ),
}


def typeface(style, pts):
    """First usable font file for a style, or Pillow's built-in face."""
    for candidate in TYPEFACES[style]:
        if os.path.exists(candidate):
            return ImageFont.truetype(candidate, pts)
    return ImageFont.load_default(size=pts)


def fold(pen, text, face, limit):
    """Split text into lines that fit, greedily, word by word."""
    rows = []
    current = ""
    for piece in text.split():
        joined = (current + " " + piece).strip()
        if pen.textlength(joined, font=face) <= limit:
            current = joined
        else:
            if current:
                rows.append(current)
            current = piece
    if current:
        rows.append(current)
    return rows


def paint_paragraph(pen, left, top, rows, face, paint, lead=1.18):
    """Paint rows top to bottom and hand back the y below the block."""
    cursor = top
    for row in rows:
        pen.text((left, cursor), row, font=face, fill=paint)
        cursor += int(face.size * lead)
    return cursor


def paint_centred(pen, top, text, face, paint):
    """Paint one line centred across the page."""
    width = pen.textlength(text, font=face)
    pen.text(((PAGE - width) / 2, top), text, font=face, fill=paint)


def paint_page(stories):
    sheet = Image.new("RGB", (PAGE, PAGE), CREAM)
    pen = ImageDraw.Draw(sheet)

    masthead = typeface("serif_bold", 62)
    dateline_face = typeface("sans_bold", 21)
    lead_tag_face = typeface("sans_bold", 22)
    lead_head_face = typeface("sans_bold", 44)
    lead_body_face = typeface("sans", 24)
    tag_face = typeface("sans_bold", 18)
    head_face = typeface("sans_bold", 26)
    body_face = typeface("sans", 21)
    ticker_face = typeface("sans_bold", 19)
    source_face = typeface("sans", 15)

    inner = PAGE - 2 * EDGE
    left = EDGE
    top = 28

    # Masthead: title, dateline, then a heavy rule and a hairline.
    paint_centred(pen, top, stories["title"], masthead, DEEP)
    top += 78
    dateline = stories["date"].upper() + "  •  " + stories["subtitle"]
    paint_centred(pen, top, dateline, dateline_face, ASH)
    top += 34
    pen.rectangle([left, top, left + inner, top + 4], fill=DEEP)
    top += 10
    pen.rectangle([left, top, left + inner, top + 1], fill=HAIR)
    top += 22

    # Lead story: tag, headline, summary, hairline.
    first = stories["lead"]
    pen.text((left, top), first["tag"], font=lead_tag_face, fill=SCARLET)
    top += 32
    rows = fold(pen, first["headline"], lead_head_face, inner)
    top = paint_paragraph(pen, left, top, rows, lead_head_face, CARBON, 1.08)
    top += 8
    rows = fold(pen, first["summary"], lead_body_face, inner)
    top = paint_paragraph(pen, left, top, rows, lead_body_face, CARBON, 1.25)
    top += 18
    pen.rectangle([left, top, left + inner, top + 1], fill=HAIR)
    top += 20

    # Six stories in two columns and three rows.
    gutter = 28
    col_w = (inner - gutter) // 2
    row_h = 170
    for pos, item in enumerate(stories["stories"]):
        col, row = pos % 2, pos // 2
        cx = left + col * (col_w + gutter)
        cy = top + row * row_h
        paint = TAG_PAINT.get(item["tag"], SCARLET)
        pen.text((cx, cy), item["tag"], font=tag_face, fill=paint)
        cy += 26
        rows = fold(pen, item["headline"], head_face, col_w)
        cy = paint_paragraph(pen, cx, cy, rows[:2], head_face, CARBON, 1.08)
        cy += 4
        rows = fold(pen, item["summary"], body_face, col_w)
        paint_paragraph(pen, cx, cy, rows[:3], body_face, BODY_GREY, 1.22)
    # One vertical divider in the gutter between the two columns,
    # drawn once instead of once per left-hand story.
    mid = left + col_w + gutter // 2
    pen.rectangle([mid, top + 4, mid + 1, top + 3 * row_h - 12], fill=HAIR)
    top += 3 * row_h + 8

    # Ticker strip, full width, white text on navy.
    band = 52
    pen.rectangle([0, top, PAGE, top + band], fill=DEEP)
    tick = stories["ticker"]
    face = ticker_face
    wide = pen.textlength(tick, font=face)
    if wide > PAGE - 2 * EDGE:
        face = typeface("sans_bold", 17)
        wide = pen.textlength(tick, font=face)
    pen.text(
        ((PAGE - wide) / 2, top + (band - face.size) // 2 - 2),
        tick,
        font=face,
        fill=(255, 255, 255),
    )
    top += band + 14

    # Sources footer, centred.
    paint_centred(pen, top, stories["sources"], source_face, ASH)
    return sheet


def build(news_path, out_path):
    with open(news_path, encoding="utf-8") as handle:
        stories = json.load(handle)
    sheet = paint_page(stories)
    sheet.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"Wrote {out_path} ({sheet.size[0]}x{sheet.size[1]}, {size} bytes)")
    assert sheet.size == (PAGE, PAGE), "output must be 1024x1024"
    assert size <= 1024 * 1024, "output must be <= 1 MiB"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="entry.png")
    parser.add_argument("--news", default="news.json")
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    news_path = os.path.join(here, args.news)
    out_path = args.output
    if not os.path.isabs(out_path):
        out_path = os.path.join(here, out_path)
    folder = os.path.dirname(out_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    build(news_path, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
