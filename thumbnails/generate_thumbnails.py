#!/usr/bin/env python3
"""
Generate 10 high-converting Etsy thumbnails (2000x2000) for the
BrightPrintsNY Notion Templates Bundle.

Outputs SVG files (infinitely scalable, editable in Canva / Illustrator /
Figma / Inkscape) plus a `preview.html` that renders all 10 in-browser
and lets you download them as 2000x2000 PNGs with one click.

No external Python libraries required.
"""
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

SIZE = 2000
OUT = Path(__file__).parent

# ---------------------------------------------------------------------------
# Brand palette (consistent across all 10 thumbnails)
# ---------------------------------------------------------------------------
NAVY   = "#15284F"
NAVY_2 = "#0C1A38"
GOLD   = "#EEAF2D"
GOLD_2 = "#C98A14"
IVORY  = "#FBFAF7"
PAPER  = "#F4F0E6"
CORAL  = "#F46A5B"
MINT   = "#3DD598"
BLACK  = "#111418"
MID    = "#4F5968"
SHADOW = "rgba(0,0,0,0.18)"

# Fonts: rely on web-safe stacks (SVG files open in any browser / editor)
SERIF = "'Playfair Display','Didot','DM Serif Display','Georgia',serif"
SANS  = "'Inter','Helvetica Neue','Arial',sans-serif"
SCRIPT = "'Dancing Script','Brush Script MT',cursive"
MONO  = "'JetBrains Mono','Courier New',monospace"


# ---------------------------------------------------------------------------
# Small SVG helpers
# ---------------------------------------------------------------------------
def svg_open():
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}" '
        f'preserveAspectRatio="xMidYMid meet">'
    )


def svg_close():
    return "</svg>"


def defs(*items):
    return "<defs>" + "".join(items) + "</defs>"


def lin_grad(id_, stops, x1=0, y1=0, x2=0, y2=1):
    body = "".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>'
        for (o, c, op) in stops
    )
    return (
        f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        f'{body}</linearGradient>'
    )


def rad_grad(id_, cx, cy, r, stops):
    body = "".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>'
        for (o, c, op) in stops
    )
    return (
        f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}" '
        f'gradientUnits="userSpaceOnUse">{body}</radialGradient>'
    )


def drop_shadow_filter(id_="shadow", dx=0, dy=14, stdDev=20, opacity=0.3):
    return (
        f'<filter id="{id_}" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feGaussianBlur in="SourceAlpha" stdDeviation="{stdDev}"/>'
        f'<feOffset dx="{dx}" dy="{dy}" result="o"/>'
        f'<feComponentTransfer><feFuncA type="linear" slope="{opacity}"/>'
        f'</feComponentTransfer><feMerge><feMergeNode/>'
        f'<feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def text(x, y, s, size, family=SANS, weight=700, fill=BLACK, anchor="middle",
         letter=0, opacity=1, transform=""):
    tr = f' transform="{transform}"' if transform else ""
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'font-family="{family}" font-weight="{weight}" '
        f'font-size="{size}" fill="{fill}" letter-spacing="{letter}" '
        f'opacity="{opacity}"{tr}>{xml_escape(s)}</text>'
    )


def rect(x, y, w, h, fill, rx=0, opacity=1, stroke="none", sw=0):
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" opacity="{opacity}"{stroke_attr}/>'
    )


def circle(cx, cy, r, fill, opacity=1, stroke="none", sw=0):
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
        f'opacity="{opacity}"{stroke_attr}/>'
    )


def line(x1, y1, x2, y2, color, width, opacity=1, linecap="round"):
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{color}" stroke-width="{width}" stroke-linecap="{linecap}" '
        f'opacity="{opacity}"/>'
    )


def star(cx, cy, r, fill=GOLD):
    # 5-point star polygon
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr*math.cos(ang):.1f},{cy + rr*math.sin(ang):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def brand_mark(cx, cy, scale=1, color=GOLD, text_color=NAVY,
               small_text_color=MID, show_small=True):
    """Small BrightPrintsNY brand mark (circle + initials + wordmark)."""
    s = scale
    parts = []
    parts.append(circle(cx, cy, 40 * s, color))
    parts.append(text(cx, cy + 14 * s, "B", 46 * s, SERIF, 900, text_color))
    parts.append(text(cx + 70 * s, cy + 8 * s, "BrightPrintsNY",
                      30 * s, SANS, 800, text_color, anchor="start",
                      letter=2))
    if show_small:
        parts.append(text(cx + 70 * s, cy + 36 * s, "PREMIUM NOTION TEMPLATES",
                          14 * s, SANS, 600, small_text_color, anchor="start",
                          letter=4))
    return "".join(parts)


def badge(cx, cy, w, h, fill, txt, txt_color, txt_size=30, family=SANS,
          weight=800, rx=None, letter=2):
    if rx is None:
        rx = h / 2
    return (
        rect(cx - w / 2, cy - h / 2, w, h, fill, rx=rx)
        + text(cx, cy + txt_size * 0.34, txt, txt_size, family, weight,
               txt_color, letter=letter)
    )


# ---------------------------------------------------------------------------
# THUMBNAIL 1 - Hero "192 Templates" bundle
# ---------------------------------------------------------------------------
def thumb_01():
    parts = [svg_open()]
    # Defs
    parts.append(defs(
        lin_grad("bg1", [(0, NAVY, 1), (1, NAVY_2, 1)]),
        lin_grad("gold1", [(0, "#F7C962", 1), (1, GOLD_2, 1)]),
        drop_shadow_filter("sh1", 0, 20, 24, 0.35),
    ))
    # Background
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg1)"))
    # Decorative dots
    for (x, y, r, o) in [(120, 180, 9, 0.5), (1840, 340, 6, 0.6),
                          (1900, 1720, 11, 0.5), (160, 1780, 7, 0.6),
                          (1100, 120, 4, 0.7), (900, 1880, 6, 0.5)]:
        parts.append(circle(x, y, r, GOLD, o))
    # Top chip
    parts.append(badge(SIZE / 2, 230, 760, 78, GOLD, "PREMIUM NOTION BUNDLE 2026",
                       NAVY, 34, SANS, 800, letter=5))

    # Huge number block
    parts.append(text(SIZE / 2, 720, "192+", 520, SERIF, 900, "url(#gold1)",
                      letter=-20))
    parts.append(rect(SIZE / 2 - 240, 780, 480, 8, GOLD, rx=4))
    parts.append(text(SIZE / 2, 880, "NOTION TEMPLATES", 110, SANS, 900,
                      IVORY, letter=14))
    parts.append(text(SIZE / 2, 1010, "in one mega bundle", 72, SERIF, 400,
                      IVORY, letter=2))

    # Feature pills
    feats = ["LIFE OS", "FINANCE", "PLANNER", "HABITS", "GOALS", "JOURNAL"]
    pill_y = 1190
    x = 200
    gap = 20
    for f in feats:
        w = 70 + len(f) * 30
        parts.append(rect(x, pill_y, w, 90, "rgba(255,255,255,0.08)", rx=45,
                          stroke=GOLD, sw=3))
        parts.append(text(x + w / 2, pill_y + 60, f, 36, SANS, 800, IVORY,
                          letter=4))
        x += w + gap
    # Big CTA
    parts.append(rect(360, 1380, 1280, 200, GOLD, rx=100))
    parts.append(rect(360, 1390, 1280, 190, "url(#gold1)", rx=95))
    parts.append(text(SIZE / 2, 1510, "INSTANT DOWNLOAD", 88, SANS, 900,
                      NAVY, letter=6))
    # Price anchor
    parts.append(text(SIZE / 2, 1730, "reg. $497", 52, SANS, 600,
                      "rgba(251,250,247,0.55)", letter=2))
    parts.append(line(SIZE / 2 - 130, 1715, SIZE / 2 + 130, 1735, IVORY, 4, 0.7))
    parts.append(text(SIZE / 2, 1830, "TODAY ONLY $19", 100, SERIF, 900, GOLD,
                      letter=2))

    # Brand footer
    parts.append(brand_mark(180, 1930, 0.8, GOLD, IVORY, "rgba(251,250,247,0.65)"))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 2 - Before / After (messy -> organized)
# ---------------------------------------------------------------------------
def thumb_02():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg2", [(0, "#F9F3E6", 1), (1, IVORY, 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg2)"))

    # Top chip
    parts.append(badge(SIZE / 2, 180, 620, 76, NAVY, "YOUR LIFE, UPGRADED",
                       IVORY, 32, SANS, 800, letter=6))

    # BEFORE box (left) - messy
    parts.append(rect(100, 320, 850, 1000, "#FFFFFF", rx=36))
    parts.append(rect(100, 320, 850, 120, CORAL, rx=36))
    parts.append(rect(100, 400, 850, 40, CORAL))
    parts.append(text(525, 400, "BEFORE", 58, SANS, 900, IVORY, letter=10))
    # messy lines (crossed out)
    messy = [
        (160, 540, "todo list #3..."),
        (160, 620, "notes in notes app"),
        (160, 700, "budget in spreadsheet"),
        (160, 780, "random sticky notes"),
        (160, 860, "calendar chaos"),
        (160, 940, "forgotten goals"),
        (160, 1020, "lost passwords"),
    ]
    for (x, y, s) in messy:
        parts.append(text(x, y, s, 40, SANS, 500, "#8F6F5E", anchor="start"))
        parts.append(line(x, y - 12, x + 520, y - 12, CORAL, 4, 0.85))
    # sad emoji-ish circle
    parts.append(circle(525, 1200, 70, CORAL, 0.15))
    parts.append(text(525, 1220, "overwhelmed.", 40, SERIF, 400,
                      "#7A5243", letter=1))

    # Arrow
    parts.append(
        '<path d="M970 790 L1050 820 L970 850 L990 820 Z" fill="'
        + NAVY + '"/>'
    )
    # actually draw proper arrow
    parts.append(
        '<path d="M960 790 L1050 820 L960 850 L990 820 Z" fill="'
        + NAVY + '" stroke="'+NAVY+'" stroke-width="6" stroke-linejoin="round"/>'
    )
    parts.append(line(910, 820, 990, 820, NAVY, 10))

    # AFTER box (right) - organized
    parts.append(rect(1050, 320, 850, 1000, NAVY, rx=36))
    parts.append(rect(1050, 320, 850, 120, GOLD, rx=36))
    parts.append(rect(1050, 400, 850, 40, GOLD))
    parts.append(text(1475, 400, "AFTER", 58, SANS, 900, NAVY, letter=10))
    # organized grid (checklist)
    clean = ["Life OS", "Finance Tracker", "Habit System",
             "Goal Manager", "Weekly Planner", "Knowledge Hub",
             "Password Vault"]
    for i, s in enumerate(clean):
        y = 540 + i * 80
        parts.append(circle(1140, y - 12, 22, GOLD))
        parts.append(text(1134, y - 2, "+", 42, SANS, 900, NAVY))
        parts.append(text(1190, y, s, 42, SANS, 600, IVORY, anchor="start"))
    parts.append(circle(1475, 1200, 70, GOLD, 0.2))
    parts.append(text(1475, 1220, "in control.", 44, SERIF, 400, IVORY,
                      letter=1))

    # Bottom headline
    parts.append(text(SIZE / 2, 1450, "192 NOTION TEMPLATES", 110, SANS, 900,
                      NAVY, letter=8))
    parts.append(text(SIZE / 2, 1560, "to transform your chaos into clarity",
                      56, SERIF, 400, MID, letter=1))

    # CTA
    parts.append(rect(SIZE / 2 - 580, 1660, 1160, 170, GOLD, rx=85))
    parts.append(text(SIZE / 2, 1770, "INSTANT DIGITAL DOWNLOAD",
                      72, SANS, 900, NAVY, letter=5))

    # Footer
    parts.append(brand_mark(SIZE / 2, 1920, 0.7, NAVY, NAVY, MID))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 3 - Huge discount / Price anchor
# ---------------------------------------------------------------------------
def thumb_03():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg3", [(0, "#0C1A38", 1), (1, NAVY, 1)], 0, 0, 0, 1),
        lin_grad("gold3", [(0, "#FFD775", 1), (1, "#D18E0F", 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg3)"))

    # Diagonal gold band
    parts.append(
        f'<polygon points="0,1200 2000,700 2000,900 0,1400" fill="{GOLD}"/>'
    )
    parts.append(
        f'<polygon points="0,1180 2000,680 2000,700 0,1200" fill="{GOLD_2}" opacity="0.5"/>'
    )

    # Top chip
    parts.append(badge(SIZE / 2, 180, 560, 76, GOLD, "LIMITED TIME OFFER",
                       NAVY, 34, SANS, 900, letter=5))

    # Main headline
    parts.append(text(SIZE / 2, 400, "SAVE", 120, SANS, 900, IVORY, letter=18))
    # Gigantic percent
    parts.append(text(SIZE / 2, 800, "96%", 620, SERIF, 900, "url(#gold3)",
                      letter=-10))
    parts.append(text(SIZE / 2, 890, "OFF TODAY", 90, SANS, 900, IVORY,
                      letter=14))

    # Price anchor box
    parts.append(rect(SIZE / 2 - 720, 1280, 1440, 280, "rgba(255,255,255,0.05)",
                      rx=40, stroke="rgba(238,175,45,0.5)", sw=4))
    # Crossed-out old price
    parts.append(text(700, 1400, "$497", 110, SERIF, 700,
                      "rgba(251,250,247,0.55)", letter=2))
    parts.append(line(590, 1380, 830, 1400, CORAL, 10, 1))
    # Arrow
    parts.append(text(980, 1400, "only", 60, SERIF, 400, IVORY, letter=4))
    # New price
    parts.append(text(1360, 1430, "$19", 180, SERIF, 900, GOLD, letter=-2))

    # Sub-headline
    parts.append(text(SIZE / 2, 1530, "192 Premium Notion Templates - All in One Bundle",
                      34, SANS, 600, "rgba(251,250,247,0.75)", letter=3))

    # Feature ticks
    feats = ["LIFETIME ACCESS", "INSTANT DOWNLOAD", "FREE UPDATES"]
    y = 1680
    for i, f in enumerate(feats):
        x = 200 + i * 560
        parts.append(circle(x, y, 26, GOLD))
        parts.append(text(x - 9, y + 10, "+", 36, SANS, 900, NAVY))
        parts.append(text(x + 44, y + 12, f, 36, SANS, 800, IVORY,
                          anchor="start", letter=3))

    # Bottom CTA ribbon
    parts.append(rect(0, 1820, SIZE, 120, GOLD))
    parts.append(text(SIZE / 2, 1900, "BUY NOW BEFORE IT'S GONE",
                      60, SANS, 900, NAVY, letter=8))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 4 - Benefit-driven (Plan - Track - Thrive)
# ---------------------------------------------------------------------------
def thumb_04():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg4", [(0, IVORY, 1), (1, PAPER, 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg4)"))
    # decorative top/bottom strokes
    parts.append(rect(0, 0, SIZE, 40, NAVY))
    parts.append(rect(0, SIZE - 40, SIZE, 40, NAVY))
    parts.append(rect(0, 40, SIZE, 16, GOLD))
    parts.append(rect(0, SIZE - 56, SIZE, 16, GOLD))

    # Top small header
    parts.append(text(SIZE / 2, 220, "THE ULTIMATE NOTION BUNDLE",
                      36, SANS, 800, MID, letter=12))

    # Serif headline (script + serif combo for elegance)
    parts.append(text(SIZE / 2, 340, "Finally,", 120, SCRIPT, 700, GOLD,
                      letter=2))
    parts.append(text(SIZE / 2, 500, "a system for", 110, SERIF, 400, NAVY,
                      letter=1))
    parts.append(text(SIZE / 2, 660, "EVERYTHING.", 180, SERIF, 900, NAVY,
                      letter=4))

    # Three benefit cards in a row
    cards = [
        ("PLAN", "Goals, projects & daily priorities in one place."),
        ("TRACK", "Habits, finance & progress in beautiful dashboards."),
        ("THRIVE", "Clear, calm and in control - finally."),
    ]
    y = 900
    card_w, card_h, gap = 560, 540, 60
    total = 3 * card_w + 2 * gap
    start_x = (SIZE - total) / 2
    for i, (title, body) in enumerate(cards):
        x = start_x + i * (card_w + gap)
        parts.append(rect(x, y, card_w, card_h, "#FFFFFF", rx=28))
        parts.append(rect(x, y, card_w, 16, GOLD, rx=8))
        # big number
        parts.append(text(x + 60, y + 120, f"0{i+1}", 90, SERIF, 900, GOLD,
                          anchor="start", letter=-2))
        # title
        parts.append(text(x + card_w / 2, y + 260, title, 70, SANS, 900, NAVY,
                          letter=8))
        # underline
        parts.append(rect(x + card_w / 2 - 40, y + 290, 80, 6, GOLD))
        # body, wrap manually
        words = body.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if len(trial) > 26:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        if cur:
            lines.append(cur)
        for j, ln in enumerate(lines):
            parts.append(text(x + card_w / 2, y + 360 + j * 44, ln, 32, SANS,
                              500, MID, letter=1))

    # CTA strip
    parts.append(rect(SIZE / 2 - 680, 1530, 1360, 170, NAVY, rx=85))
    parts.append(rect(SIZE / 2 - 680, 1530, 1360, 170, NAVY, rx=85))
    parts.append(text(SIZE / 2, 1640, "192 TEMPLATES - ONE BUNDLE",
                      70, SANS, 900, IVORY, letter=8))

    # Bottom small
    parts.append(text(SIZE / 2, 1800, "INSTANT DOWNLOAD - LIFETIME ACCESS",
                      36, SANS, 700, MID, letter=8))
    parts.append(brand_mark(SIZE / 2, 1900, 0.6, NAVY, NAVY, MID))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 5 - Bestseller / social proof
# ---------------------------------------------------------------------------
def thumb_05():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg5", [(0, NAVY, 1), (1, "#1E3566", 1)]),
        rad_grad("glow5", SIZE / 2, 900, 700,
                 [(0, GOLD, 0.25), (1, GOLD, 0)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg5)"))
    parts.append(circle(SIZE / 2, 900, 700, "url(#glow5)"))

    # Gold laurels (simple arcs)
    parts.append(
        f'<path d="M 520 1080 Q 380 800 520 520" stroke="{GOLD}" '
        f'stroke-width="10" fill="none" stroke-linecap="round"/>'
    )
    for i in range(7):
        ang_y = 520 + i * 80
        parts.append(
            f'<path d="M {460 - i*2} {ang_y} Q 420 {ang_y+10} 460 {ang_y+40}" '
            f'stroke="{GOLD}" stroke-width="8" fill="none"/>'
        )
    parts.append(
        f'<path d="M 1480 1080 Q 1620 800 1480 520" stroke="{GOLD}" '
        f'stroke-width="10" fill="none" stroke-linecap="round"/>'
    )
    for i in range(7):
        ang_y = 520 + i * 80
        parts.append(
            f'<path d="M {1540 + i*2} {ang_y} Q 1580 {ang_y+10} 1540 {ang_y+40}" '
            f'stroke="{GOLD}" stroke-width="8" fill="none"/>'
        )

    # Top chip
    parts.append(badge(SIZE / 2, 220, 560, 76, GOLD,
                       "ETSY BESTSELLER 2026", NAVY, 32, SANS, 900, letter=6))

    # Stars row
    y = 340
    for i in range(5):
        parts.append(star(SIZE / 2 - 280 + i * 140, y, 54, GOLD))

    # Social proof
    parts.append(text(SIZE / 2, 480, "\u201cThis bundle changed my life.\u201d",
                      56, SERIF, 400, IVORY, letter=2))
    parts.append(text(SIZE / 2, 540, "- 4,800+ happy buyers", 30, SANS, 600,
                      "rgba(251,250,247,0.6)", letter=6))

    # Main headline
    parts.append(text(SIZE / 2, 760, "#1", 280, SERIF, 900, GOLD, letter=-6))
    parts.append(text(SIZE / 2, 890, "NOTION BUNDLE", 120, SANS, 900,
                      IVORY, letter=10))
    parts.append(text(SIZE / 2, 990, "on Etsy", 60, SERIF, 400,
                      "rgba(251,250,247,0.75)", letter=4))

    # Stat cards
    stats = [("192", "TEMPLATES"), ("4.9", "RATING"), ("5k+", "DOWNLOADS")]
    y = 1180
    w, h, gap = 440, 280, 60
    total = 3 * w + 2 * gap
    sx = (SIZE - total) / 2
    for i, (n, lab) in enumerate(stats):
        x = sx + i * (w + gap)
        parts.append(rect(x, y, w, h, "rgba(255,255,255,0.06)", rx=30,
                          stroke=GOLD, sw=3))
        parts.append(text(x + w / 2, y + 170, n, 130, SERIF, 900, GOLD,
                          letter=-2))
        parts.append(text(x + w / 2, y + 240, lab, 32, SANS, 800, IVORY,
                          letter=6))

    # Bottom CTA
    parts.append(rect(SIZE / 2 - 580, 1620, 1160, 170, GOLD, rx=85))
    parts.append(text(SIZE / 2, 1735, "GRAB THE BUNDLE NOW",
                      70, SANS, 900, NAVY, letter=6))
    parts.append(text(SIZE / 2, 1880, "DIGITAL DOWNLOAD - INSTANT ACCESS",
                      32, SANS, 700, "rgba(251,250,247,0.65)", letter=8))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 6 - Lifestyle / aspirational pastel
# ---------------------------------------------------------------------------
def thumb_06():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg6", [(0, "#F6E7D6", 1), (1, "#E9D3B8", 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg6)"))

    # Decorative circles
    parts.append(circle(300, 300, 400, "#F1D7B6", 0.6))
    parts.append(circle(1750, 1750, 500, "#E2C59E", 0.55))
    parts.append(circle(1800, 400, 100, NAVY, 0.08))
    parts.append(circle(200, 1750, 140, NAVY, 0.08))

    # Top
    parts.append(text(SIZE / 2, 300, "~  dream productivity system  ~",
                      34, SERIF, 400, NAVY, letter=10))

    # Hero serif headline
    parts.append(text(SIZE / 2, 520, "Your", 110, SCRIPT, 700, NAVY, letter=2))
    parts.append(text(SIZE / 2, 720, "AESTHETIC LIFE", 160, SERIF, 900,
                      NAVY, letter=10))
    parts.append(text(SIZE / 2, 890, "starts here.", 90, SCRIPT, 600, GOLD,
                      letter=2))

    # Gold rule
    parts.append(line(SIZE / 2 - 80, 970, SIZE / 2 + 80, 970, GOLD, 6))

    # Central promise
    parts.append(text(SIZE / 2, 1080, "192 beautifully-designed Notion templates",
                      40, SANS, 500, MID, letter=3))
    parts.append(text(SIZE / 2, 1140, "for the woman who plans her glow-up.",
                      40, SERIF, 500, MID, letter=3))

    # Mini mockup cards (representing Notion pages)
    mocks = [
        (300, 1260, "THAT GIRL"),
        (600, 1260, "LIFE OS"),
        (900, 1260, "BUDGET"),
        (1200, 1260, "HABITS"),
        (1500, 1260, "JOURNAL"),
    ]
    for (x, y, t) in mocks:
        parts.append(rect(x, y, 260, 340, "#FFFFFF", rx=22))
        parts.append(rect(x, y, 260, 70, NAVY, rx=22))
        parts.append(rect(x, y + 48, 260, 22, NAVY))
        parts.append(text(x + 130, y + 48, t, 22, SANS, 800, IVORY, letter=4))
        # body
        for i in range(5):
            parts.append(rect(x + 22, y + 110 + i * 32, 216, 10, "#E7E0D2",
                              rx=5))
        # dot accent
        parts.append(circle(x + 42, y + 300, 8, GOLD))
        parts.append(rect(x + 62, y + 294, 160, 10, "#E7E0D2", rx=5))

    # Bottom CTA
    parts.append(rect(SIZE / 2 - 640, 1680, 1280, 160, NAVY, rx=80))
    parts.append(text(SIZE / 2, 1785, "UPGRADE YOUR LIFE TODAY",
                      60, SANS, 900, IVORY, letter=8))
    parts.append(brand_mark(SIZE / 2, 1910, 0.55, NAVY, NAVY, MID))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 7 - FOMO / Urgency
# ---------------------------------------------------------------------------
def thumb_07():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg7", [(0, CORAL, 1), (1, "#D24A3D", 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg7)"))
    # Diagonal stripes background
    for i in range(-5, 25):
        parts.append(
            f'<rect x="{i*180 - 200}" y="-200" width="60" height="{SIZE+400}" '
            f'fill="#FFFFFF" opacity="0.06" transform="rotate(25 {SIZE/2} {SIZE/2})"/>'
        )

    # Warning banner
    parts.append(rect(0, 140, SIZE, 120, BLACK))
    parts.append(text(SIZE / 2, 220, "! FLASH SALE - ENDS MIDNIGHT !",
                      52, SANS, 900, GOLD, letter=8))

    # Huge discount
    parts.append(rect(SIZE / 2 - 720, 360, 1440, 800, IVORY, rx=40))
    parts.append(text(SIZE / 2, 520, "GET THE ENTIRE", 70, SANS, 800, NAVY,
                      letter=10))
    parts.append(text(SIZE / 2, 700, "NOTION", 180, SERIF, 900, CORAL,
                      letter=6))
    parts.append(text(SIZE / 2, 870, "MEGA BUNDLE", 180, SERIF, 900, NAVY,
                      letter=6))

    # Price tag (ribbon style)
    parts.append(
        f'<polygon points="640,960 1360,960 1430,1040 1360,1120 640,1120 '
        f'570,1040" fill="{GOLD}"/>'
    )
    parts.append(text(SIZE / 2, 1065, "FROM $497 - NOW $19",
                      56, SANS, 900, NAVY, letter=6))

    # Countdown-style (fake ticker)
    parts.append(text(SIZE / 2, 1270, "HURRY - ENDING SOON",
                      60, SANS, 900, IVORY, letter=10))
    timers = [("00", "DAYS"), ("08", "HRS"), ("47", "MIN"), ("12", "SEC")]
    y = 1340
    w, h, gap = 260, 260, 40
    total = 4 * w + 3 * gap
    sx = (SIZE - total) / 2
    for i, (n, lab) in enumerate(timers):
        x = sx + i * (w + gap)
        parts.append(rect(x, y, w, h, BLACK, rx=20))
        parts.append(rect(x, y, w, 14, GOLD, rx=7))
        parts.append(text(x + w / 2, y + 170, n, 130, MONO, 900, IVORY))
        parts.append(text(x + w / 2, y + 230, lab, 28, SANS, 800, GOLD,
                          letter=6))

    # Bottom CTA
    parts.append(rect(0, 1700, SIZE, 220, GOLD))
    parts.append(rect(0, 1700, SIZE, 18, BLACK))
    parts.append(text(SIZE / 2, 1820, "ADD TO CART NOW",
                      90, SANS, 900, NAVY, letter=10))
    parts.append(text(SIZE / 2, 1890, "192 TEMPLATES - INSTANT DOWNLOAD",
                      32, SANS, 700, NAVY, letter=6))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 8 - Category grid
# ---------------------------------------------------------------------------
def thumb_08():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg8", [(0, IVORY, 1), (1, "#F1EDE0", 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg8)"))

    # Top ribbon
    parts.append(rect(0, 0, SIZE, 260, NAVY))
    parts.append(rect(0, 260, SIZE, 12, GOLD))
    parts.append(text(SIZE / 2, 130, "EVERYTHING YOU NEED", 56, SANS, 900,
                      IVORY, letter=12))
    parts.append(text(SIZE / 2, 210, "in ONE Notion bundle", 54, SERIF, 400,
                      GOLD, letter=4))

    # 3x3 category grid with icons (text-drawn)
    cats = [
        ("FINANCE",   "$",  "Budgets, investments\n& subscriptions"),
        ("HABITS",    "v",  "Daily trackers,\nstreaks & routines"),
        ("GOALS",     "*",  "OKRs, dashboards\n& yearly vision"),
        ("PLANNER",   "#",  "Daily, weekly,\nmonthly, yearly"),
        ("JOURNAL",   "=",  "Gratitude, moods\n& reflections"),
        ("STUDENT",   "A",  "Courses, notes\n& study hubs"),
        ("BUSINESS",  "+",  "CRM, projects\n& content hubs"),
        ("HEALTH",    "+",  "Fitness, recipes\n& wellness"),
        ("LIFE OS",   "o",  "The master dashboard\nfor everything"),
    ]
    cols = 3
    cell_w = 540
    cell_h = 380
    gap = 40
    total_w = cols * cell_w + (cols - 1) * gap
    sx = (SIZE - total_w) / 2
    sy = 360
    for i, (t, icon, body) in enumerate(cats):
        r = i // cols
        c = i % cols
        x = sx + c * (cell_w + gap)
        y = sy + r * (cell_h + gap)
        parts.append(rect(x, y, cell_w, cell_h, "#FFFFFF", rx=28))
        parts.append(rect(x, y, cell_w, 8, GOLD, rx=4))
        # Icon circle
        parts.append(circle(x + 90, y + 110, 54, NAVY))
        parts.append(text(x + 90, y + 128, icon, 60, SERIF, 900, GOLD))
        # Title
        parts.append(text(x + 170, y + 125, t, 52, SANS, 900, NAVY,
                          anchor="start", letter=4))
        # Body lines
        for j, ln in enumerate(body.split("\n")):
            parts.append(text(x + cell_w / 2, y + 230 + j * 40, ln,
                              30, SANS, 500, MID, letter=1))

    # Bottom CTA
    parts.append(rect(0, 1770, SIZE, 230, NAVY))
    parts.append(rect(0, 1770, SIZE, 14, GOLD))
    parts.append(text(SIZE / 2, 1860, "192 NOTION TEMPLATES",
                      74, SANS, 900, IVORY, letter=8))
    parts.append(text(SIZE / 2, 1930, "for every corner of your life",
                      40, SERIF, 400, GOLD, letter=4))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 9 - New Year / Fresh Start (evergreen)
# ---------------------------------------------------------------------------
def thumb_09():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg9", [(0, "#12305C", 1), (1, NAVY, 1)], 0, 0, 1, 1),
        rad_grad("sparkle9", 1600, 400, 600,
                 [(0, GOLD, 0.35), (1, GOLD, 0)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg9)"))
    parts.append(circle(1600, 400, 600, "url(#sparkle9)"))

    # Stars / sparkles
    import random
    random.seed(7)
    for _ in range(60):
        x = random.randint(0, SIZE)
        y = random.randint(0, 1500)
        r = random.choice([3, 4, 5, 6, 8])
        parts.append(circle(x, y, r, GOLD if random.random() < 0.6 else IVORY,
                            0.7))
    # big stars
    parts.append(star(320, 360, 40, GOLD))
    parts.append(star(1720, 1180, 50, GOLD))
    parts.append(star(1820, 600, 26, IVORY))

    # Top chip
    parts.append(badge(SIZE / 2, 220, 540, 74, GOLD, "NEW YEAR, NEW YOU",
                       NAVY, 32, SANS, 900, letter=6))

    # Year-ish title
    parts.append(text(SIZE / 2, 480, "your", 110, SCRIPT, 600, GOLD, letter=2))
    parts.append(text(SIZE / 2, 700, "FRESH START", 220, SERIF, 900, IVORY,
                      letter=8))
    parts.append(text(SIZE / 2, 830, "is here.", 100, SCRIPT, 600, GOLD,
                      letter=2))

    # Sub
    parts.append(text(SIZE / 2, 990, "Plan the year of your life in Notion.",
                      42, SERIF, 400, "rgba(251,250,247,0.8)", letter=3))

    # Bento cards with goals
    resolutions = [
        ("SAVE MORE", "Finance Tracker"),
        ("MOVE MORE", "Habit Tracker"),
        ("READ MORE", "Book Tracker"),
        ("DREAM BIG", "Goal Manager"),
    ]
    y = 1120
    w = 440
    h = 260
    gap = 30
    total = 4 * w + 3 * gap
    sx = (SIZE - total) / 2
    for i, (a, b) in enumerate(resolutions):
        x = sx + i * (w + gap)
        # card
        parts.append(rect(x, y, w, h, "rgba(255,255,255,0.07)", rx=24,
                          stroke="rgba(238,175,45,0.5)", sw=3))
        parts.append(circle(x + 40, y + 40, 8, GOLD))
        parts.append(text(x + w / 2, y + 110, a, 48, SANS, 900, IVORY,
                          letter=6))
        parts.append(rect(x + w / 2 - 40, y + 135, 80, 4, GOLD, rx=2))
        parts.append(text(x + w / 2, y + 205, b, 34, SERIF, 500, GOLD,
                          letter=2))

    # Bottom
    parts.append(rect(SIZE / 2 - 640, 1520, 1280, 180, GOLD, rx=90))
    parts.append(text(SIZE / 2, 1635, "START YOUR YEAR RIGHT",
                      68, SANS, 900, NAVY, letter=6))

    parts.append(text(SIZE / 2, 1820, "192 NOTION TEMPLATES - ALL YOU NEED",
                      46, SANS, 700, "rgba(251,250,247,0.8)", letter=8))
    parts.append(brand_mark(SIZE / 2, 1940, 0.55, GOLD, IVORY,
                            "rgba(251,250,247,0.55)"))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# THUMBNAIL 10 - "Everything in one bundle" - Minimal luxe
# ---------------------------------------------------------------------------
def thumb_10():
    parts = [svg_open()]
    parts.append(defs(
        lin_grad("bg10", [(0, "#FAF4E6", 1), (1, IVORY, 1)]),
        lin_grad("gold10", [(0, "#F7C962", 1), (1, "#C98A14", 1)]),
    ))
    parts.append(rect(0, 0, SIZE, SIZE, "url(#bg10)"))

    # Big gold circle centerpiece
    parts.append(circle(SIZE / 2, SIZE / 2 + 40, 620, "url(#gold10)"))
    parts.append(circle(SIZE / 2, SIZE / 2 + 40, 580, IVORY))
    parts.append(circle(SIZE / 2, SIZE / 2 + 40, 560, "none", 1, NAVY, 4))

    # Top header
    parts.append(text(SIZE / 2, 180, "BrightPrintsNY PRESENTS",
                      30, SANS, 700, MID, letter=16))
    parts.append(line(SIZE / 2 - 260, 210, SIZE / 2 + 260, 210, GOLD, 2))

    # Centered huge text
    parts.append(text(SIZE / 2, 750, "the", 80, SCRIPT, 400, MID, letter=2))
    parts.append(text(SIZE / 2, 920, "ULTIMATE", 180, SERIF, 900, NAVY,
                      letter=10))
    parts.append(text(SIZE / 2, 1090, "NOTION BUNDLE", 110, SANS, 800,
                      NAVY, letter=16))
    parts.append(rect(SIZE / 2 - 80, 1130, 160, 6, GOLD))
    parts.append(text(SIZE / 2, 1220, "for your whole life", 48, SERIF, 400,
                      MID, letter=3))

    # Stats around the circle
    stats_top = [
        (200, 480, "192", "TEMPLATES"),
        (1800, 480, "1", "BUNDLE"),
    ]
    for (x, y, n, lab) in stats_top:
        parts.append(text(x, y, n, 120, SERIF, 900, GOLD, letter=-2))
        parts.append(text(x, y + 60, lab, 28, SANS, 800, NAVY, letter=6))

    # Bottom list of categories
    cats = ["Life OS", "Finance", "Planner", "Habits", "Goals", "Journal",
            "Business", "Student", "Health", "Travel"]
    y = 1400
    parts.append(text(SIZE / 2, y, " -  ".join(cats[:5]),
                      40, SANS, 600, MID, letter=5))
    parts.append(text(SIZE / 2, y + 60, " -  ".join(cats[5:]),
                      40, SANS, 600, MID, letter=5))

    # Large CTA
    parts.append(rect(SIZE / 2 - 700, 1560, 1400, 200, NAVY, rx=100))
    parts.append(text(SIZE / 2, 1680, "BUY ONCE - KEEP FOREVER",
                      76, SANS, 900, IVORY, letter=6))
    # Price tag
    parts.append(circle(SIZE / 2 + 580, 1660, 120, GOLD))
    parts.append(text(SIZE / 2 + 580, 1650, "$19", 70, SERIF, 900, NAVY))
    parts.append(text(SIZE / 2 + 580, 1700, "LIMITED", 18, SANS, 900, NAVY,
                      letter=6))

    # Footer
    parts.append(text(SIZE / 2, 1870, "INSTANT DIGITAL DOWNLOAD",
                      36, SANS, 800, NAVY, letter=10))
    parts.append(brand_mark(SIZE / 2, 1950, 0.55, NAVY, NAVY, MID))
    parts.append(svg_close())
    return "".join(parts)


# ---------------------------------------------------------------------------
# Master registry
# ---------------------------------------------------------------------------
THUMBS = [
    ("01_hero_192_templates",    thumb_01,
     "Hero bundle: 192+ templates headline, gold on navy"),
    ("02_before_after",          thumb_02,
     "Before/After transformation contrast"),
    ("03_96_percent_off",        thumb_03,
     "Huge discount / price anchor: 96% off, $497 -> $19"),
    ("04_plan_track_thrive",     thumb_04,
     "Benefit-driven: Plan / Track / Thrive on ivory"),
    ("05_etsy_bestseller",       thumb_05,
     "Social proof / bestseller #1 with stars & laurels"),
    ("06_aesthetic_life",        thumb_06,
     "Aesthetic pastel lifestyle with Notion mockups"),
    ("07_flash_sale_countdown",  thumb_07,
     "FOMO flash sale with countdown ticker"),
    ("08_category_grid",         thumb_08,
     "3x3 category grid: Finance, Habits, Goals..."),
    ("09_new_year_new_you",      thumb_09,
     "New Year fresh start evergreen thumbnail"),
    ("10_ultimate_bundle",       thumb_10,
     "Minimal luxe 'Ultimate Bundle' centered layout"),
]


def write_preview_html(thumbs):
    tiles = []
    for name, _, desc in thumbs:
        tiles.append(f"""
          <div class="tile">
            <div class="tile-svg-wrap">
              <img src="{name}.svg" class="tile-svg" data-name="{name}"/>
            </div>
            <div class="tile-meta">
              <div class="tile-title">{name}</div>
              <div class="tile-desc">{desc}</div>
              <button class="btn" onclick="downloadPng('{name}')">
                Download 2000x2000 PNG
              </button>
            </div>
          </div>
        """)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>BrightPrintsNY - Etsy Thumbnails Preview</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 40px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: #F4F0E6; color: #15284F;
  }}
  h1 {{ font-size: 36px; margin: 0 0 8px; }}
  .sub {{ color: #5a6472; margin: 0 0 32px; }}
  .actions {{ margin-bottom: 32px; }}
  .btn {{
    background: #15284F; color: #FBFAF7; border: 0; padding: 14px 22px;
    font-size: 14px; font-weight: 800; letter-spacing: 2px;
    border-radius: 999px; cursor: pointer;
  }}
  .btn.gold {{ background: #EEAF2D; color: #15284F; }}
  .btn:hover {{ transform: translateY(-1px); }}
  .grid {{
    display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
    gap: 24px;
  }}
  .tile {{ background: #fff; border-radius: 20px; overflow: hidden;
           box-shadow: 0 6px 26px rgba(0,0,0,0.08); }}
  .tile-svg-wrap {{ aspect-ratio: 1; background: #eee; }}
  .tile-svg {{ width: 100%; height: 100%; display: block; }}
  .tile-meta {{ padding: 18px 20px 22px; }}
  .tile-title {{ font-weight: 800; font-size: 16px; letter-spacing: 1px; }}
  .tile-desc {{ color: #5a6472; font-size: 13px; margin: 6px 0 14px; }}
</style>
</head>
<body>
  <h1>Etsy Thumbnails - 2000x2000</h1>
  <p class="sub">192-template Notion Bundle for BrightPrintsNY.
    Click a tile to download its PNG, or use the button below to get all 10.</p>
  <div class="actions">
    <button class="btn gold" onclick="downloadAll()">
      Download ALL 10 as PNG (2000x2000)
    </button>
  </div>
  <div class="grid">
    {''.join(tiles)}
  </div>
<script>
async function svgToPng(url, size) {{
  const res = await fetch(url);
  const svgText = await res.text();
  const blob = new Blob([svgText], {{ type: 'image/svg+xml;charset=utf-8' }});
  const objUrl = URL.createObjectURL(blob);
  return new Promise((resolve, reject) => {{
    const img = new Image();
    img.onload = () => {{
      const c = document.createElement('canvas');
      c.width = size; c.height = size;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#FBFAF7';
      ctx.fillRect(0, 0, size, size);
      ctx.drawImage(img, 0, 0, size, size);
      URL.revokeObjectURL(objUrl);
      c.toBlob(b => resolve(b), 'image/png');
    }};
    img.onerror = reject;
    img.src = objUrl;
  }});
}}
async function downloadPng(name) {{
  const blob = await svgToPng(name + '.svg', 2000);
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name + '.png';
  document.body.appendChild(a); a.click(); a.remove();
}}
async function downloadAll() {{
  const names = [{",".join(f'"{n}"' for (n, _, _) in thumbs)}];
  for (const n of names) {{
    await downloadPng(n);
    await new Promise(r => setTimeout(r, 250));
  }}
}}
</script>
</body>
</html>
"""
    (OUT / "preview.html").write_text(html, encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    total_bytes = 0
    for name, fn, desc in THUMBS:
        svg = fn()
        path = OUT / f"{name}.svg"
        path.write_text(svg, encoding="utf-8")
        total_bytes += len(svg)
        print(f"  - {path.name}  ({len(svg):,} bytes)  {desc}")
    write_preview_html(THUMBS)
    print(f"\n{len(THUMBS)} SVG thumbnails + preview.html written to {OUT}")
    print(f"total svg bytes: {total_bytes:,}")


if __name__ == "__main__":
    main()
