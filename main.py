#!/usr/bin/env python3
"""THE WORLD TODAY -- Sunday, 29 November 2026.

Draws a one-page newspaper front page summing up the day's world news
and writes it to /output/entry.png (1024x1024, deterministic).

Everything is drawn in code with Pillow: masthead, lead story with a
ballot-box illustration, three supporting stories with small drawn
icons, and an in-brief column. No network, no randomness, no timestamps,
so two runs produce byte-identical output.
"""

import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 36

PAPER = (247, 241, 222)
INK = (25, 23, 19)
SOFT_INK = (74, 68, 58)
RULE = (25, 23, 19)
FLAG_RED = (163, 30, 34)
SKY_BLUE = (31, 78, 121)
GOLD = (200, 160, 40)
PANEL = (233, 226, 204)
PALE_SKY = (191, 217, 232)
LEAF = (46, 110, 69)
WAVE = (52, 110, 150)
ORANGE = (214, 110, 32)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load_typeface(path, size, fallback=None):
    """Load a TTF face; fall back to the built-in font if it is missing."""
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        if fallback:
            try:
                return ImageFont.truetype(fallback, size)
            except (OSError, IOError):
                pass
        return ImageFont.load_default(size)


class Faces:
    """All typefaces used on the page, loaded once."""

    def __init__(self):
        self.masthead = load_typeface(SERIF_BOLD, 84)
        self.dateline = load_typeface(SANS_BOLD, 19)
        self.kicker = load_typeface(SANS_BOLD, 18)
        self.headline = load_typeface(SERIF_BOLD, 45)
        self.standfirst = load_typeface(SANS, 20)
        self.body = load_typeface(SANS, 17)
        self.caption = load_typeface(SERIF_ITALIC, 15, SERIF)
        self.col_kicker = load_typeface(SANS_BOLD, 15)
        self.col_head = load_typeface(SERIF_BOLD, 21)
        self.col_body = load_typeface(SANS, 15)
        self.brief_head = load_typeface(SANS_BOLD, 19)
        self.brief = load_typeface(SANS, 15)
        self.brief_bold = load_typeface(SANS_BOLD, 15)
        self.footer = load_typeface(SANS, 13)


def wrap_words(text, face, width, pen):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if pen.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paint_paragraph(pen, x, y, width, text, face, fill, leading):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    for line in wrap_words(text, face, width, pen):
        pen.text((x, y), line, font=face, fill=fill)
        y += leading
    return y


def paint_rule(pen, x0, x1, y, weight=2, fill=RULE):
    pen.line([(x0, y), (x1, y)], fill=fill, width=weight)


def paint_masthead(pen, faces):
    """Nameplate, dateline and the thick rule under them."""
    title = "THE WORLD TODAY"
    tw = pen.textlength(title, font=faces.masthead)
    pen.text(((PAGE_W - tw) / 2, 22), title, font=faces.masthead, fill=INK)
    paint_rule(pen, MARGIN, PAGE_W - MARGIN, 132, 2)
    pen.text((MARGIN, 142), "SUNDAY, 29 NOVEMBER 2026",
             font=faces.dateline, fill=INK)
    right = "WORLD EDITION  •  No. 334"
    rw = pen.textlength(right, font=faces.dateline)
    pen.text((PAGE_W - MARGIN - rw, 142), right,
             font=faces.dateline, fill=INK)
    paint_rule(pen, MARGIN, PAGE_W - MARGIN, 172, 4)


def paint_ballot_scene(pen, x0, y0, x1, y1):
    """Ballot box in Spanish colours, a voter and a waving flag.

    Drawn entirely from rectangles, ellipses and polygons inside the
    panel (x0, y0)-(x1, y1).
    """
    pen.rectangle([x0, y0, x1, y1], fill=PALE_SKY, outline=INK, width=2)
    # Sun with rays.
    sun_x, sun_y, sun_r = x0 + 52, y0 + 48, 26
    for ang in range(0, 360, 45):
        import math
        rad = math.radians(ang)
        pen.line([(sun_x + (sun_r + 6) * math.cos(rad),
                   sun_y + (sun_r + 6) * math.sin(rad)),
                  (sun_x + (sun_r + 16) * math.cos(rad),
                   sun_y + (sun_r + 16) * math.sin(rad))],
                 fill=GOLD, width=4)
    pen.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r],
                fill=GOLD, outline=(176, 132, 20), width=2)
    # Clouds.
    for cx, cy, cw in ((x0 + 210, y0 + 34, 96), (x0 + 268, y0 + 62, 70)):
        pen.ellipse([cx, cy, cx + cw, cy + 26], fill=(255, 255, 255))
        pen.ellipse([cx + 18, cy - 12, cx + cw - 14, cy + 16],
                    fill=(255, 255, 255))
    # Pavement.
    pen.rectangle([x0, y1 - 58, x1, y1], fill=(203, 196, 178))
    pen.line([(x0, y1 - 58), (x1, y1 - 58)], fill=INK, width=2)
    # Voter silhouette, left.
    vx = x0 + 44
    pen.ellipse([vx, y1 - 176, vx + 34, y1 - 142], fill=SKY_BLUE)
    pen.polygon([(vx - 6, y1 - 58), (vx + 2, y1 - 144),
                 (vx + 32, y1 - 144), (vx + 40, y1 - 58)],
                fill=SKY_BLUE)
    pen.polygon([(vx + 6, y1 - 138), (vx + 28, y1 - 138),
                 (vx + 34, y1 - 96), (vx, y1 - 96)], fill=(255, 255, 255))
    # Ballot box, centre-right, striped red-yellow-red.
    bx0, bx1 = x0 + 128, x1 - 118
    by0, by1 = y1 - 168, y1 - 58
    stripe = (by1 - by0) // 3
    pen.rectangle([bx0, by0, bx1, by0 + stripe], fill=FLAG_RED)
    pen.rectangle([bx0, by0 + stripe, bx1, by0 + 2 * stripe], fill=GOLD)
    pen.rectangle([bx0, by0 + 2 * stripe, bx1, by1], fill=FLAG_RED)
    pen.rectangle([bx0, by0, bx1, by1], outline=INK, width=3)
    # Lid slot and the ballot slip going in.
    pen.rectangle([bx0 + 34, by0 - 8, bx1 - 34, by0 + 4], fill=INK)
    pen.polygon([(bx0 + 62, by0 - 62), (bx0 + 118, by0 - 62),
                 (bx0 + 110, by0 - 6), (bx0 + 70, by0 - 6)],
                fill=(255, 255, 255), outline=INK)
    pen.line([(bx0 + 72, by0 - 46), (bx0 + 106, by0 - 46)], fill=INK, width=2)
    pen.line([(bx0 + 74, by0 - 34), (bx0 + 104, by0 - 34)], fill=INK, width=2)
    # Flag on a pole, right.
    fx = x1 - 62
    pen.line([(fx, y0 + 26), (fx, y1 - 58)], fill=INK, width=4)
    pen.polygon([(fx, y0 + 26), (fx + 74, y0 + 38), (fx, y0 + 52)],
                fill=FLAG_RED)
    pen.polygon([(fx, y0 + 38), (fx + 74, y0 + 38), (fx + 74, y0 + 46),
                 (fx, y0 + 46)], fill=GOLD)
    pen.polygon([(fx, y0 + 46), (fx + 74, y0 + 46), (fx, y0 + 52)],
                fill=FLAG_RED)


def paint_lead_story(pen, faces):
    """The Spain election lead: text left, ballot scene right."""
    text_x = MARGIN
    text_w = 548
    y = 190
    pen.text((text_x, y), "SPAIN DECIDES  •  SNAP ELECTION",
             font=faces.kicker, fill=FLAG_RED)
    y += 30
    headline = "Spain votes today as far right eyes first share of power"
    y = paint_paragraph(pen, text_x, y, text_w, headline,
                        faces.headline, INK, 52)
    y += 8
    standfirst = ("38.7 million Spaniards choose a new parliament today: "
                  "350 seats in play, 176 for a majority, in a race "
                  "watched across Europe.")
    y = paint_paragraph(pen, text_x, y, text_w, standfirst,
                        faces.standfirst, SOFT_INK, 26)
    y += 10
    body = ("Polls opened at 09:00 CET and close at 20:00. The vote was "
            "called early after months of deadlock, and a government "
            "including the far right would be a first since the Franco "
            "era. Results are expected late tonight.")
    paint_paragraph(pen, text_x, y, text_w, body, faces.body, INK, 23)
    # Illustration and its caption.
    pic_x0, pic_y0 = 612, 190
    pic_x1, pic_y1 = PAGE_W - MARGIN, 470
    paint_ballot_scene(pen, pic_x0, pic_y0, pic_x1, pic_y1)
    caption = ("A ballot box in Spanish colours: Spain holds a snap "
               "general election on Sunday.")
    paint_paragraph(pen, pic_x0, pic_y1 + 10, pic_x1 - pic_x0, caption,
                    faces.caption, SOFT_INK, 19)


def paint_check_icon(pen, x0, y0, x1, y1):
    """A ballot paper with a green tick and a red stamp circle."""
    pen.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=INK, width=2)
    pen.line([(x0 + 10, y0 + 12), (x1 - 10, y0 + 12)], fill=(180, 172, 150),
             width=3)
    pen.line([(x0 + 10, y0 + 24), (x1 - 10, y0 + 24)], fill=(180, 172, 150),
             width=3)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 4
    pen.line([(cx - 16, cy), (cx - 4, cy + 12), (cx + 18, cy - 12)],
             fill=LEAF, width=6)
    pen.ellipse([x1 - 26, y1 - 26, x1 - 4, y1 - 4], outline=FLAG_RED, width=3)


def paint_ship_icon(pen, x0, y0, x1, y1):
    """A tanker on waves under an orange blast star."""
    mid_y = y0 + 34
    pen.polygon([(x0 + 8, mid_y), (x1 - 8, mid_y), (x1 - 22, y1 - 12),
                 (x0 + 22, y1 - 12)], fill=INK)
    pen.rectangle([x0 + 26, mid_y - 14, x0 + 52, mid_y], fill=FLAG_RED)
    pen.rectangle([x0 + 56, mid_y - 14, x0 + 82, mid_y], fill=GOLD)
    pen.rectangle([x0 + 86, mid_y - 14, x0 + 108, mid_y], fill=SKY_BLUE)
    pen.rectangle([x1 - 34, mid_y - 24, x1 - 22, mid_y], fill=INK)
    # Blast starburst above the funnel.
    sx, sy = x1 - 28, y0 + 12
    points = []
    import math
    for i in range(12):
        r = 16 if i % 2 == 0 else 7
        a = math.radians(i * 30)
        points.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    pen.polygon(points, fill=ORANGE)
    for wy in (y1 - 8, y1 - 2):
        pen.line([(x0 + 4, wy), (x1 - 4, wy)], fill=WAVE, width=2)


def paint_school_icon(pen, x0, y0, x1, y1):
    """A schoolhouse with a yellow warning triangle."""
    pen.polygon([(x0 + 6, y0 + 30), ((x0 + x1) // 2, y0 + 6),
                 (x1 - 34, y0 + 30)], fill=FLAG_RED)
    pen.rectangle([x0 + 12, y0 + 30, x1 - 34, y1 - 4], fill=(214, 186, 138),
                  outline=INK, width=2)
    pen.rectangle([(x0 + x1) // 2 - 8, y1 - 22, (x0 + x1) // 2 + 8, y1 - 4],
                  fill=INK)
    pen.rectangle([x0 + 20, y0 + 40, x0 + 34, y0 + 52], fill=PALE_SKY,
                  outline=INK, width=1)
    pen.rectangle([x1 - 62, y0 + 40, x1 - 48, y0 + 52], fill=PALE_SKY,
                  outline=INK, width=1)
    tx, ty = x1 - 26, y0 + 8
    pen.polygon([(tx, ty + 26), (tx + 13, ty), (tx + 26, ty + 26)],
                fill=GOLD, outline=INK)
    pen.text((tx + 9, ty + 8), "!", font=load_typeface(SANS_BOLD, 16),
             fill=INK)


def paint_story_columns(pen, faces):
    """Three supporting stories, each with a drawn icon on top."""
    top = 588
    col_w = 300
    gap = 14
    stories = [
        ("TAIWAN", "KMT takes local polls; nuclear vote passes",
         "The opposition KMT won 11 of 22 mayor and county posts, "
         "against 10 for the DPP. A nuclear referendum passed, "
         "62% voting yes.",
         paint_check_icon),
        ("STRAIT OF HORMUZ", "Two more tankers hit mines, Iran says",
         "Iran's Revolutionary Guards say two tankers struck mines "
         "near the Strait of Hormuz. The claim is unconfirmed, and "
         "it adds to fears for shipping.",
         paint_ship_icon),
        ("AFGHANISTAN", "Blast beside school kills 10, wounds 110",
         "An explosion at a mining-explosives depot beside a school "
         "in Asadabad, Kunar, killed 10 and wounded 110, most of "
         "them children.",
         paint_school_icon),
    ]
    for i, (kicker, head, body, icon_fn) in enumerate(stories):
        x0 = MARGIN + i * (col_w + gap)
        x1 = x0 + col_w
        pen.rectangle([x0, top, x1, top + 62], fill=PANEL)
        icon_fn(pen, x0 + 108, top + 5, x0 + 192, top + 57)
        y = top + 72
        pen.text((x0, y), kicker, font=faces.col_kicker, fill=FLAG_RED)
        y += 22
        y = paint_paragraph(pen, x0, y, col_w, head,
                            faces.col_head, INK, 25)
        y += 4
        paint_paragraph(pen, x0, y, col_w, body,
                        faces.col_body, SOFT_INK, 18)


def paint_brief_item(pen, x, y, width, label, text, faces):
    """One in-brief line: bold label, then the news, wrapped to 2 lines."""
    pen.rectangle([x, y + 5, x + 9, y + 14], fill=FLAG_RED)
    lx = x + 16
    pen.text((lx, y), label, font=faces.brief_bold, fill=INK)
    lw = pen.textlength(label, font=faces.brief_bold)
    rest = " " + text
    lines = wrap_words(rest.strip(), faces.brief, width - 16 - lw, pen)
    first = True
    for line in lines[:2]:
        if first:
            pen.text((lx + lw, y), " " + line, font=faces.brief, fill=INK)
            first = False
        else:
            pen.text((lx, y + 20), line, font=faces.brief, fill=INK)
    return y + 44


def paint_brief_list(pen, faces):
    """The IN BRIEF strip: six short items in two columns."""
    top = 824
    pen.text((MARGIN, top), "IN BRIEF", font=faces.brief_head, fill=INK)
    paint_rule(pen, MARGIN + 110, PAGE_W - MARGIN, top + 12, 2)
    left_items = [
        ("CALIFORNIA —", "a 5.0-magnitude quake off the coast rattles Los Angeles."),
        ("ISRAEL —", "Netanyahu offers rival Eisenkot first turn as PM in a unity deal."),
        ("KUWAIT —", "two Italian technicians killed by debris from intercepted drones."),
    ]
    right_items = [
        ("DAVIS CUP —", "Spain beat Britain 2–0 to reach the final; Alcaraz stars."),
        ("U.S. AIR FORCE —", "hackers breach flagship Cloud One platform, Reuters reports."),
        ("NEW ZEALAND —", "election ends in deadlock; an outsider becomes kingmaker."),
    ]
    y = top + 32
    for label, text in left_items:
        y = paint_brief_item(pen, MARGIN, y, 470, label, text, faces)
    y = top + 32
    for label, text in right_items:
        y = paint_brief_item(pen, 524, y, 464, label, text, faces)


def paint_footer(pen, faces):
    line = ("THE WORLD TODAY  •  Sunday, 29 November 2026  •  "
            "The day's news, drawn from reports filed on 29 November 2026.")
    lw = pen.textlength(line, font=faces.footer)
    pen.text(((PAGE_W - lw) / 2, 996), line, font=faces.footer,
             fill=SOFT_INK)


def build_page():
    canvas = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    pen = ImageDraw.Draw(canvas)
    faces = Faces()
    # Double frame around the page.
    pen.rectangle([6, 6, PAGE_W - 7, PAGE_H - 7], outline=INK, width=2)
    pen.rectangle([12, 12, PAGE_W - 13, PAGE_H - 13], outline=INK, width=1)
    paint_masthead(pen, faces)
    paint_lead_story(pen, faces)
    paint_rule(pen, MARGIN, PAGE_W - MARGIN, 578, 2)
    paint_story_columns(pen, faces)
    paint_rule(pen, MARGIN, PAGE_W - MARGIN, 812, 2)
    paint_brief_list(pen, faces)
    paint_footer(pen, faces)
    return canvas


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = build_page()
    page.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
