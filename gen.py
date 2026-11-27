"""Render entry.png (1024x1024) for make.fun news-image-20261126, account trial-b98.
Layout V96: masthead -> DATE CHECK -> tall map + PIN INDEX -> 3 stacked full-width
heroes (art left 25% + text right) -> cards 2x5 (55%) + ALSO 2-col (45%) side by side
-> timeline strip -> footer. 50 stories = 3 heroes + 10 cards + 37 ALSO.
All strings are measured with PIL font metrics and asserted to fit; nothing is
silently truncated. Deterministic: no timestamps, no randomness.
"""
import hashlib
import re
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

F_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- content
MASTHEAD_TITLE = "THE WORLD IN ONE PAGE"
MASTHEAD_DATE = "THURSDAY 26 NOVEMBER 2026"
MASTHEAD_SUB = "50 STORIES  \u00b7  ONE DAY  \u00b7  MAKE.FUN NEWS-IMAGE"

DATECHECK_1 = "DATE CHECK   [CL] ITEMS HAPPENED 25 NOV \u2014 ALL OTHERS 26 NOV"
DATECHECK_2 = "LEFT OUT (NOT 26 NOV): COP31 \u00b7 SHENZHOU-24 \u00b7 CAIRO TANKER \u00b7 CARTAGENA HOSTAGES \u00b7 AUSTRALIA\u2013SOLOMON"
LEGEND = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"

MAP_TITLE = "WHERE IT HAPPENED \u2014 8 PINS, ONE DAY"

HEROES = [
    {
        "kicker": "NEW YORK \u00b7 THANKSGIVING  [C]",
        "headline": "MACY'S 100TH PARADE POSTPONED",
        "deck": "First weather delay in a century as a major East Coast storm bears down on the city.",
        "why": "WHY IT MATTERS: The most-watched US parade of the year moves \u2014 millions of viewers and a century of tradition shift to Saturday.",
        "stats": "100TH PARADE  \u00b7  GUSTS 60 MPH  \u00b7  SAT 28 NOV 08:30 ET",
        "art_label": "100TH PARADE",
        "art": "balloon",
    },
    {
        "kicker": "STRAIT OF HORMUZ \u00b7 IRAN  [CL]",
        "headline": "IRGC CLAIMS 2 TANKERS HIT BY MINES",
        "deck": "Tehran says two tankers exploded and burned north of Khasab; one is a supertanker carrying over 2m barrels.",
        "why": "WHY IT MATTERS: The claim, if true, widens the Iran war to the world's busiest oil chokepoint \u2014 and oil is already climbing.",
        "stats": "2M BARRELS  \u00b7  BRENT $93.8 +0.9% THU  \u00b7  UKMTO 222-26 [C]",
        "art_label": "HORMUZ",
        "art": "tanker",
    },
    {
        "kicker": "TRADE \u00b7 MARKETS  [C]",
        "headline": "TRUMP TARIFFS: MARKETS REBOUND",
        "deck": "Europe and Asia climb as the new tariff salvo lands softer than feared \u2014 levies will not stack on July rates.",
        "why": "WHY IT MATTERS: The week's biggest trade shock turns into relief: no nasty surprise, modest macro impact, months until it bites.",
        "stats": "14 PARTNERS  \u00b7  20% CHINA  \u00b7  STOXX +1.6%  \u00b7  MSCI +0.4%",
        "art_label": "REBOUND",
        "art": "chart",
    },
]

CARDS = [
    ("GAZA [C]", "ISRAEL KILLS HAMAS EDUCATION DEPUTY",
     "Khaled Abu Nada and his wife die in a Deir al-Balah strike; 9 killed overnight."),
    ("KYIV [C]", "BALLISTIC MISSILES HIT KYIV MALL",
     "7 wounded, 2 seriously, as Russia fires missiles and 113 drones; Moscow claims drone sites hit."),
    ("BOGOR [C]", "FLOODED ILLEGAL GOLD MINE: 13 DEAD",
     "13 missing in Bogor, ~100m underground after heavy rain."),
    ("NETANYAHU [C]", "JUDGE URGES BRIBERY CHARGE DROPPED",
     "Court recommends prosecutors drop Case 4000, the sole bribery count."),
    ("KIM [C]", "KIM TOURS NUCLEAR PLANT",
     "North Korea's leader pushes wider use of tactical nuclear arms."),
    ("MOSCOW [C]", "RECORD POST-SOVIET MILITARY BUDGET",
     "Russia approves its largest military budget of the post-Soviet era."),
    ("BANGKOK [C]", "BANGCHAK OIL DEPOT BLAST HURTS 7",
     "Blast triggers evacuation alert; fire controlled in ~30 minutes."),
    ("SYNAGOGUE [C]", "2 HELD OVER SYNAGOGUE ATTACK PLOT",
     "Iraqi suspects arrested in Cologne and Heidelberg over a March plot."),
    ("BELARUS [C]", "OFFER TO FLY ZELENSKY TO MOSCOW",
     "Belarus offers a flight for peace talks; Zelensky refuses."),
    ("UK MIGRATION [C]", "NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show."),
]

ALSO = [
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz: Russia's aims go beyond Ukraine [C]",
    "UK air bases on drone alert [R]",
    "Norse Atlantic halts all flights [C]",
    "Poundland collapses; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m [C]",
    "Kenya court halts US-backed Ebola site [C]",
    "Kushner: Putin a 'grandmaster of politics' [C]",
    "Estonia decides to close its border [C]",
    "Copernicus: longest stretch above 2\u00b0C [C]",
    "Nvidia reportedly halts AI shipments [R]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Savasleyka: 5 aircraft damaged by drones [C]",
    "FCC clears 1m STARMIND modules [CL] 25 Nov",
    "Riyadh downs 2 missiles; Ras Tanura claimed; Jazan port: minor damage [CL] 25 Nov",
    "UKMTO 223-26: tanker hit off Khasab, 25 Nov [CL]",
    "UKMTO 222-26: blast by tanker off Dubai [C]",
    "Nvidia closes Wed at $149.30, -3.91% [CL] 25 Nov",
    "S&P -0.25%, Nasdaq -0.62% Wed [CL] 25 Nov",
    "Brent closes Wed at $94.61 [CL] 25 Nov",
    "Dow rises 0.33% Wed [CL] 25 Nov",
    "Macy's balloons deflated again Wed [CL] 25 Nov",
    "Eurostar strike cancels 8 trains [CL] 25 Nov",
    "Syria seizes 2.3m Captagon pills [CL] 25 Nov",
    "Myanmar rejects full ICJ compliance [CL] 25 Nov",
    "Philadelphia parade cancelled too [C]",
    "NBC airs 2025 parade Thu; live Sat [C]",
    "Gold at $3,572/oz, down 0.2% [C]",
    "OPEC+ meets 29 Nov on 2027 output [C]",
    "WTI up 0.2% to $83.32 [C]",
    "Kharkiv couple, 37 and 38, killed at home [C]",
    "Kryvyi Rih: 18 wounded in strikes [C]",
    "Cargo ship near Odesa claimed hit [R]",
    "Subkhankulovo pump station burns [C]",
    "UN's T\u00fcrk warns of atrocity risk [CL] 25 Nov",
    "Hamas official Abuelouf killed [CL] 25 Nov",
    "Wall St shut; futures up 0.5% [C]",
]

TIMELINE = [
    ("25 NOV", "TARIFFS UNVEILED"),
    ("10:00", "NYC WIND WARNING BEGINS"),
    ("08:30 ET", "NEW PARADE DATE"),
    ("29 NOV", "OPEC+ MEETS"),
    ("25 JAN", "TARIFF HEARINGS SET"),
]

FOOTER_1 = "SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 XINHUA \u00b7 ONS \u00b7 KCNA \u00b7 UKMTO"
FOOTER_2 = "50 STORIES, ONE DAY \u2014 26 NOV 2026"

# pins: (label, lon, lat, index text)
PINS = [
    ("NEW YORK", -74.0, 40.7, "1 NEW YORK \u2014 PARADE"),
    ("HORMUZ", 56.3, 26.6, "2 HORMUZ \u2014 TANKER CLAIM"),
    ("KYIV", 30.5, 50.4, "3 KYIV \u2014 MALL STRIKE"),
    ("GAZA", 34.5, 31.5, "4 GAZA \u2014 AIRSTRIKE DEATHS"),
    ("BOGOR", 106.8, -6.6, "5 BOGOR \u2014 MINE FLOOD"),
    ("BANGKOK", 100.5, 13.75, "6 BANGKOK \u2014 DEPOT"),
    ("COLOGNE", 7.0, 50.9, "7 COLOGNE \u2014 PLOT PROBE"),
    ("RIYADH", 46.7, 24.6, "8 RIYADH \u2014 MISSILES DOWNED"),
]

# simplified continent outlines (lon, lat), drawn as filled polygons
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
                 (-80, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
                 (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
                 (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)]
SOUTH_AMERICA = [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-35, -8), (-40, -20),
                 (-48, -28), (-58, -35), (-65, -45), (-70, -54), (-73, -40),
                 (-72, -20), (-77, -12), (-81, -5)]
AFRICA = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
          (40, 15), (43, 11), (48, 11), (51, 12), (44, 0), (40, -10), (35, -18),
          (32, -26), (26, -34), (20, -35), (15, -27), (12, -18), (9, 4), (-8, 4), (-13, 8)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
           (18, 56), (21, 55), (24, 59), (30, 60), (30, 70), (40, 68), (50, 69),
           (60, 70), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
           (130, 72), (140, 72), (150, 70), (160, 70), (170, 66), (178, 65),
           (170, 60), (162, 56), (158, 52), (150, 60), (142, 55), (140, 45),
           (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28),
           (118, 25), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12),
           (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12),
           (72, 20), (68, 23), (62, 25), (58, 25), (54, 26), (50, 29), (48, 30),
           (44, 29), (40, 32), (36, 36), (30, 36), (26, 38), (23, 36), (19, 40),
           (15, 44), (12, 44), (8, 44), (3, 43), (-1, 44), (-2, 47), (-5, 48)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
             (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
             (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA]


# ---------------------------------------------------------------- helpers
def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, width):
    """Greedy wrap; asserts every word fits on its own."""
    words = text.split()
    for w in words:
        assert text_w(draw, w, f) <= width, f"word too wide: {w!r}"
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_w(draw, trial, f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, f, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def fit_text(draw, text, f, width, max_lines):
    lines = wrap(draw, text, f, width)
    assert len(lines) <= max_lines, f"too many lines ({len(lines)}): {text!r}"
    assert len(lines) >= 1
    return lines


def all_rendered_strings():
    """Every string that will appear in the image, for dup / ban scans."""
    out = [MASTHEAD_TITLE, MASTHEAD_DATE, MASTHEAD_SUB,
           DATECHECK_1, DATECHECK_2, LEGEND, MAP_TITLE]
    for h in HEROES:
        out += [h["kicker"], h["headline"], h["deck"], h["why"], h["stats"],
                h["art_label"]]
    for k, hl, fact in CARDS:
        out += [k, hl, fact]
    out += list(ALSO)
    for t, lab in TIMELINE:
        out += [t, lab]
    out += [FOOTER_1, FOOTER_2]
    for label, _lon, _lat, idx in PINS:
        out += [label, idx]
    out += ["ALSO \u2014 37 MORE", "TOP STORIES", "CARDS", "TIMELINE"]
    return out


def distinctive(text):
    return set(re.findall(r"[a-z]{4,}", text.lower()))


def dup_scan():
    items = []
    for h in HEROES:
        items.append(("hero:" + h["headline"][:20],
                      " ".join([h["kicker"], h["headline"], h["deck"],
                                h["why"], h["stats"], h["art_label"]])))
    for k, hl, fact in CARDS:
        items.append(("card:" + hl[:20], " ".join([k, hl, fact])))
    for i, a in enumerate(ALSO):
        items.append((f"also{i + 1}", a))
    items.append(("datecheck", " ".join([DATECHECK_1, DATECHECK_2, LEGEND])))
    items.append(("masthead", " ".join([MASTHEAD_TITLE, MASTHEAD_DATE, MASTHEAD_SUB])))
    for t, lab in TIMELINE:
        items.append(("timeline:" + lab[:12], t + " " + lab))
    items.append(("footer", FOOTER_1 + " " + FOOTER_2))
    for label, _lon, _lat, idx in PINS:
        items.append(("pin:" + label, label + " " + idx))
    flags = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            shared = distinctive(items[i][1]) & distinctive(items[j][1])
            if len(shared) >= 3:
                flags.append((items[i][0], items[j][0], sorted(shared)))
    return flags


def global_asserts():
    assert len(HEROES) == 3, "heroes must be 3"
    assert len(CARDS) == 10, "cards must be 10"
    assert len(ALSO) == 37, "ALSO must be 37"
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50, "total must be 50"
    assert len(PINS) == 8, "pins must be 8"
    assert sum(1 for a in ALSO if a.rstrip().endswith("[R]")) == 3, \
        "ALSO must contain exactly 3 [R] items"
    joined = "\n".join(all_rendered_strings()).lower()
    assert "third senior official" not in joined, "banned phrase present"
    assert "significant figure" not in joined, "banned Kushner phrase present"
    assert "4 drones downed" not in joined, "banned Jazan phrase present"
    assert joined.count("ras tanura") <= 1, "Ras Tanura must appear at most once"
    assert "shenzhou" in joined and "cop31" in joined, "DATE CHECK left-outs missing"
    for bad in ["cop31 fails", "cop31 collapses"]:
        assert bad not in joined
    flags = dup_scan()
    assert not flags, f"dup-scan flags: {flags}"
    return flags


# ---------------------------------------------------------------- geometry
MAP_X0, MAP_X1 = 20, 1004
MAP_Y0, MAP_Y1 = 126, 268
LON0, LON1 = -168.0, 178.0
LAT0, LAT1 = 78.0, -58.0


def project(lon, lat):
    x = MAP_X0 + (lon - LON0) / (LON1 - LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT0 - lat) / (LAT0 - LAT1) * (MAP_Y1 - MAP_Y0)
    return x, y


def pin_points():
    pts = []
    for label, lon, lat, _idx in PINS:
        x, y = project(lon, lat)
        pts.append((label, x, y))
    mind = 1e9
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = ((pts[i][1] - pts[j][1]) ** 2 + (pts[i][2] - pts[j][2]) ** 2) ** 0.5
            mind = min(mind, d)
    assert mind >= 18, f"min dot-dot distance {mind:.1f} < 18px"
    return pts, mind


def rect_point_dist(bbox, px, py):
    x0, y0, x1, y1 = bbox
    dx = max(x0 - px, 0, px - x1)
    dy = max(y0 - py, 0, py - y1)
    return (dx * dx + dy * dy) ** 0.5


def place_pin_labels(draw, pts):
    """Deterministic label placement: first candidate offset whose bbox is
    >=9px from every dot and disjoint from already placed labels."""
    f = font(F_B, 9)
    placed = []
    offsets = [(12, -16), (12, 6), (-12, -16), (-12, 6),
               (12, -26), (-12, 6), (12, 16), (-12, -26)]
    for label, px, py in pts:
        tw = text_w(draw, label, f)
        th = 11
        chosen = None
        for dx, dy in offsets:
            if dx >= 0:
                x0 = px + dx
            else:
                x0 = px + dx - tw
            y0 = py + dy
            bbox = (x0, y0, x0 + tw, y0 + th)
            if bbox[0] < MAP_X0 or bbox[2] > MAP_X1 or bbox[1] < MAP_Y0 or bbox[3] > MAP_Y1:
                continue
            if any(rect_point_dist(bbox, qx, qy) < 9 for _l, qx, qy in pts):
                continue
            clash = False
            for pb in placed:
                if not (bbox[2] + 2 < pb[0] or pb[2] + 2 < bbox[0]
                        or bbox[3] + 2 < pb[1] or pb[3] + 2 < bbox[1]):
                    clash = True
                    break
            if clash:
                continue
            chosen = bbox
            break
        assert chosen is not None, f"no label placement for {label}"
        placed.append(chosen)
    return placed


# ---------------------------------------------------------------- art
def seg_rect_dist(p1, p2, bbox):
    """Min distance from segment p1-p2 to rectangle bbox (sampled)."""
    best = 1e9
    for t in range(0, 101):
        x = p1[0] + (p2[0] - p1[0]) * t / 100.0
        y = p1[1] + (p2[1] - p1[1]) * t / 100.0
        best = min(best, rect_point_dist(bbox, x, y))
    return best


def draw_art(draw, kind, box, label):
    x0, y0, x1, y1 = box
    assert x0 >= 0 and y0 >= 0 and x1 <= W and y1 <= H, "art box out of canvas"
    f = font(F_B, 11)
    lw = text_w(draw, label, f)
    lx = x0 + 8
    ly = y1 - 20
    label_box = (lx, ly, lx + lw, ly + 13)
    assert label_box[2] <= x1 - 4 and label_box[3] <= y1 - 4, "art label outside box"
    if kind == "balloon":
        draw.rectangle(box, fill=(207, 227, 242))
        for i, bx in enumerate(range(x0 + 14, x1 - 14, 34)):
            bh = 26 + (i % 3) * 8
            draw.rectangle([bx, y1 - 8 - bh, bx + 22, y1 - 8], fill=(120, 140, 160))
        draw.ellipse([x0 + 62, y0 + 8, x0 + 178, y0 + 62], fill=(196, 52, 52))
        draw.ellipse([x0 + 92, y0 + 8, x0 + 148, y0 + 62], fill=(255, 255, 255))
        draw.rectangle([x0 + 112, y0 + 62, x0 + 128, y0 + 74], fill=(90, 60, 40))
        draw.rectangle(label_box, fill=(20, 40, 60))
        draw.text((lx + 2, ly), label, font=f, fill=(255, 255, 255))
    elif kind == "tanker":
        draw.rectangle(box, fill=(188, 216, 232))
        draw.rectangle([x0 + 10, y0 + 62, x1 - 10, y0 + 82], fill=(40, 50, 60))
        draw.rectangle([x0 + 150, y0 + 38, x0 + 196, y0 + 62], fill=(60, 70, 80))
        for fx, fy, s in [(x0 + 60, y0 + 30, 14), (x0 + 88, y0 + 22, 18), (x0 + 120, y0 + 34, 12)]:
            draw.polygon([(fx, fy), (fx + s, fy + s), (fx - s, fy + s)], fill=(230, 120, 30))
        draw.line([x0 + 8, y0 + 88, x1 - 8, y0 + 88], fill=(90, 130, 170), width=2)
        draw.rectangle(label_box, fill=(20, 40, 60))
        draw.text((lx + 2, ly), label, font=f, fill=(255, 255, 255))
    elif kind == "chart":
        draw.rectangle(box, fill=(226, 240, 228))
        base = y0 + 78
        bars = [(x0 + 22, base - 18), (x0 + 62, base - 30), (x0 + 102, base - 44),
                (x0 + 142, base - 58)]
        for bx, top in bars:
            draw.rectangle([bx, top, bx + 26, base], fill=(46, 139, 87))
        trend = [(x0 + 22, base - 26), (x0 + 75, base - 40), (x0 + 115, base - 54),
                 (x0 + 168, base - 70)]
        for a, b in zip(trend, trend[1:]):
            draw.line([a, b], fill=(180, 40, 40), width=3)
            assert seg_rect_dist(a, b, label_box) >= 8, "trend line too close to art label"
        draw.line([x0 + 10, base, x1 - 10, base], fill=(60, 60, 60), width=2)
        draw.rectangle(label_box, fill=(20, 40, 60))
        draw.text((lx + 2, ly), label, font=f, fill=(255, 255, 255))
    else:
        raise AssertionError(f"unknown art kind {kind}")
    return label_box


# ---------------------------------------------------------------- render
def render():
    global_asserts()
    img = Image.new("RGB", (W, H), (250, 248, 244))
    d = ImageDraw.Draw(img)
    ink = (22, 28, 34)
    muted = (90, 96, 104)
    accent = (176, 32, 32)
    rule = (200, 196, 188)

    # masthead
    f_title = font(F_B, 30)
    f_date = font(F_B, 15)
    f_sub = font(F_R, 11)
    assert text_w(d, MASTHEAD_TITLE, f_title) <= 620, "masthead title too wide"
    d.text((20, 12), MASTHEAD_TITLE, font=f_title, fill=ink)
    dw = text_w(d, MASTHEAD_DATE, f_date)
    d.text((1004 - dw, 20), MASTHEAD_DATE, font=f_date, fill=accent)
    d.text((20, 46), MASTHEAD_SUB, font=f_sub, fill=muted)
    d.line([(20, 58), (1004, 58)], fill=ink, width=2)

    # DATE CHECK band
    d.rectangle([20, 64, 1004, 108], fill=(255, 243, 205), outline=(220, 190, 90))
    f_dc1 = font(F_B, 12)
    f_dc2 = font(F_R, 10)
    f_leg = font(F_B, 9)
    assert text_w(d, DATECHECK_1, f_dc1) <= 964, "datecheck line 1 too wide"
    assert text_w(d, DATECHECK_2, f_dc2) <= 964, "datecheck line 2 too wide"
    assert text_w(d, LEGEND, f_leg) <= 964, "legend too wide"
    d.text((28, 67), DATECHECK_1, font=f_dc1, fill=ink)
    d.text((28, 84), DATECHECK_2, font=f_dc2, fill=ink)
    d.text((28, 98), LEGEND, font=f_leg, fill=muted)

    # map: continents FIRST, header AFTER polygons
    d.rectangle([20, 112, 1004, 300], fill=(238, 244, 248))
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(214, 226, 232), outline=(140, 165, 185))
    f_map = font(F_B, 12)
    assert text_w(d, MAP_TITLE, f_map) <= 964, "map title too wide"
    d.text((28, 114), MAP_TITLE, font=f_map, fill=ink)
    pts, mind = pin_points()
    f_pin = font(F_B, 9)
    label_boxes = place_pin_labels(d, pts)
    for (label, px, py), bbox in zip(pts, label_boxes):
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=accent,
                  outline=(255, 255, 255), width=2)
        d.text((bbox[0], bbox[1]), label, font=f_pin, fill=ink)
    # PIN INDEX: 2 rows x 4
    f_idx = font(F_R, 10)
    for i, (_label, _lon, _lat, idx) in enumerate(PINS):
        col, row = i % 4, i // 4
        x = 28 + col * 246
        y = 274 + row * 13
        assert text_w(d, idx, f_idx) <= 240, f"pin index too wide: {idx}"
        d.text((x, y), idx, font=f_idx, fill=ink)
    d.rectangle([20, 112, 1004, 300], outline=rule)

    # heroes: 3 stacked full-width bands, art left 25% + text right
    hero_ys = [304, 408, 512]
    for hero, hy in zip(HEROES, hero_ys):
        d.rectangle([20, hy, 1004, hy + 100], fill=(255, 255, 255), outline=rule)
        art_box = (20, hy, 262, hy + 100)
        draw_art(d, hero["art"], art_box, hero["art_label"])
        tx = 274
        tw = 1004 - tx - 8
        f_kick = font(F_B, 10)
        f_head = font(F_B, 19)
        f_deck = font(F_R, 11)
        f_why = font(F_R, 10)
        f_stat = font(F_B, 11)
        assert text_w(d, hero["kicker"], f_kick) <= tw, "hero kicker too wide"
        assert text_w(d, hero["headline"], f_head) <= tw, "hero headline too wide"
        deck_lines = fit_text(d, hero["deck"], f_deck, tw, 2)
        why_lines = fit_text(d, hero["why"], f_why, tw, 2)
        assert text_w(d, hero["stats"], f_stat) <= tw, "hero stats too wide"
        y = hy + 6
        d.text((tx, y), hero["kicker"], font=f_kick, fill=accent)
        y += 14
        d.text((tx, y), hero["headline"], font=f_head, fill=ink)
        y += 25
        y = draw_lines(d, deck_lines, tx, y, f_deck, ink, 13)
        y = draw_lines(d, why_lines, tx, y, f_why, muted, 12)
        d.text((tx, hy + 100 - 16), hero["stats"], font=f_stat, fill=(20, 90, 50))
        assert y <= hy + 100 - 16, "hero text overflows band"

    # bottom: cards 2x5 left 55% + ALSO 2-col right 45%
    d.line([(20, 616), (1004, 616)], fill=ink, width=2)
    f_sec = font(F_B, 12)
    d.text((20, 620), "TOP STORIES", font=f_sec, fill=ink)
    d.text((580, 620), "ALSO \u2014 37 MORE", font=f_sec, fill=ink)
    card_w, card_h = 272, 54
    for i, (kick, hl, fact) in enumerate(CARDS):
        col, row = i % 2, i // 2
        cx = 20 + col * (card_w + 4)
        cy = 638 + row * (card_h + 1)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(255, 255, 255),
                    outline=rule)
        f_ck = font(F_B, 9)
        f_ch = font(F_B, 11)
        f_cf = font(F_R, 9)
        assert text_w(d, kick, f_ck) <= card_w - 12, "card kicker too wide"
        hl_lines = fit_text(d, hl, f_ch, card_w - 12, 2)
        fact_lines = fit_text(d, fact, f_cf, card_w - 12, 2)
        y = cy + 4
        d.text((cx + 6, y), kick, font=f_ck, fill=accent)
        y += 12
        y = draw_lines(d, hl_lines, cx + 6, y, f_ch, ink, 12)
        y = draw_lines(d, fact_lines, cx + 6, y, f_cf, muted, 11)
        assert y <= cy + card_h, "card text overflows card"
    # ALSO: 2 columns, 19 + 18 items
    f_also = font(F_R, 8)
    also_cols = [ALSO[:19], ALSO[19:]]
    for ci, col_items in enumerate(also_cols):
        ax = 580 + ci * 216
        aw = 208
        y = 638
        for item in col_items:
            lines = wrap(d, "\u2022  " + item, f_also, aw)
            assert len(lines) <= 2, f"ALSO item wraps to {len(lines)} lines: {item!r}"
            y = draw_lines(d, lines, ax, y, f_also, ink, 11)
            y += 1
        assert y <= 908, f"ALSO column {ci} overflows: ends y={y}"

    # timeline strip
    d.rectangle([20, 914, 1004, 950], fill=(232, 238, 242))
    f_tl_t = font(F_B, 10)
    f_tl_l = font(F_R, 9)
    for i, (t, lab) in enumerate(TIMELINE):
        x = 28 + i * 196
        assert text_w(d, t, f_tl_t) <= 190, "timeline time too wide"
        assert text_w(d, lab, f_tl_l) <= 190, "timeline label too wide"
        d.text((x, 918), t, font=f_tl_t, fill=accent)
        d.text((x, 932), lab, font=f_tl_l, fill=ink)
        if i:
            d.line([(x - 8, 920), (x - 8, 944)], fill=rule, width=1)

    # footer
    f_ft = font(F_R, 9)
    assert text_w(d, FOOTER_1, f_ft) <= 964, "footer line 1 too wide"
    assert text_w(d, FOOTER_2, f_ft) <= 964, "footer line 2 too wide"
    d.text((20, 956), FOOTER_1, font=f_ft, fill=muted)
    d.text((20, 970), FOOTER_2, font=f_ft, fill=muted)
    d.line([(20, 986), (1004, 986)], fill=rule, width=1)

    img.save(OUT, format="PNG")
    raw = open(OUT, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    print(f"entry.png sha256={sha} size={len(raw)} min_dot_dist={mind:.1f}")
    print(f"stories={len(HEROES) + len(CARDS) + len(ALSO)} "
          f"heroes={len(HEROES)} cards={len(CARDS)} also={len(ALSO)} pins={len(PINS)}")
    return sha, len(raw)


if __name__ == "__main__":
    render()
