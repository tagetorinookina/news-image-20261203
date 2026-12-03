#!/usr/bin/env python3
"""World News in One Image - 3 December 2026.

Draws a 1024x1024 poster: a dotted world map with leader lines to six
numbered story cards (emoji beside each number badge), plus a dense
one-line headlines section. Pure PIL, no network, deterministic.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (10, 18, 34)
PANEL = (19, 32, 54)
PANEL_EDGE = (43, 63, 92)
LAND = (110, 156, 199)
INK = (238, 244, 250)
MUTED = (154, 174, 198)
ACCENT = (255, 180, 0)
LEADER = (166, 124, 32)

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJAVU_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- map data
# Coarse continent outlines as (lon, lat) polygons, written for this entry.
POLYS = [
    # North America
    [(-165, 60), (-150, 60), (-140, 70), (-130, 71), (-115, 69), (-100, 69),
     (-90, 69), (-85, 66), (-80, 62), (-76, 60), (-80, 56), (-85, 52),
     (-88, 48), (-84, 46), (-76, 44), (-70, 42), (-74, 39), (-76, 35),
     (-80, 32), (-81, 26), (-84, 22), (-87, 21), (-90, 20), (-94, 17),
     (-97, 16), (-102, 18), (-105, 22), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 44), (-124, 48), (-130, 54), (-140, 60), (-155, 58)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-55, 80),
     (-60, 76), (-55, 70), (-53, 64)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-55, -33), (-58, -38),
     (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-73, -50),
     (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-75, -15), (-79, -8),
     (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (46, 0),
     (42, -5), (40, -12), (38, -20), (35, -26), (32, -29), (28, -33),
     (20, -35), (17, -32), (15, -27), (13, -18), (12, -10), (13, -5),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 12),
     (-17, 16), (-16, 21), (-15, 27), (-10, 31)],
    # Madagascar
    [(44, -16), (47, -15), (50, -18), (48, -22), (46, -25), (44, -24),
     (43, -20)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 55),
     (8, 57), (10, 59), (18, 56), (21, 60), (25, 66), (30, 70), (45, 68),
     (60, 69), (75, 72), (90, 75), (105, 77), (120, 73), (135, 72),
     (150, 70), (160, 69), (170, 66), (178, 65), (178, 62), (162, 60),
     (158, 52), (150, 50), (142, 50), (140, 40), (135, 35), (129, 33),
     (126, 38), (122, 38), (120, 34), (122, 30), (118, 25), (110, 20),
     (108, 15), (106, 9), (103, 6), (100, 8), (98, 12), (95, 16), (92, 20),
     (90, 22), (88, 22), (86, 20), (80, 15), (77, 8), (74, 12), (72, 20),
     (70, 22), (66, 25), (61, 25), (57, 26), (54, 26), (52, 28), (50, 29),
     (48, 30), (50, 24), (55, 24), (58, 22), (59, 20), (55, 17), (52, 15),
     (48, 14), (44, 12), (43, 15), (40, 20), (38, 24), (35, 28), (34, 31),
     (36, 36), (33, 36), (30, 36), (27, 37), (26, 40), (23, 36), (20, 40),
     (19, 42), (15, 44), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37),
     (-6, 36)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-2, 58), (-1, 57), (0, 54),
     (1, 52), (-1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (143, 43), (141, 39), (139, 35), (135, 34), (131, 32)],
    # Indonesia / maritime SE Asia
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (125, -10), (131, -3), (136, -2), (141, -3), (141, -8), (136, -7),
     (130, -4), (125, -1), (120, 1), (117, 3), (110, 1), (103, 3), (98, 4)],
    # Philippines
    [(120, 18), (122, 16), (121, 13), (123, 10), (122, 8), (120, 10),
     (119, 13), (120, 16)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (147, -38),
     (150, -37), (153, -32), (153, -27), (151, -24), (146, -19), (142, -15),
     (142, -11), (140, -13), (136, -12), (135, -15), (132, -11), (130, -12),
     (126, -14), (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -43), (172, -41), (174, -39), (176, -38), (174, -37),
     (172, -40), (170, -42), (168, -46)],
]


def in_poly(lon, lat, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and \
           (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(in_poly(lon, lat, p) for p in POLYS)


# ---------------------------------------------------------------- content
# num, emoji, place, headline, detail, lon, lat, side
STORIES = [
    (1, "\U0001F4A5", "KYIV, UKRAINE", "RUSSIA BOMBARDS UKRAINE — 25 DEAD",
     "German embassy damaged in Kyiv as drone strikes hit the capital",
     30.5, 50.4, "L"),
    (2, "\U0001F6E1\uFE0F", "BRUSSELS, BELGIUM", "RUBIO: UKRAINE WAR MAY SPREAD",
     "NATO summit told the spillover risk on allied territory is rising",
     4.4, 50.8, "L"),
    (3, "\U0001F54A\uFE0F", "OSLO, NORWAY", "NOBEL PEACE PRIZE CHAIR OUSTED",
     "Norway removes the committee chair in a rare, contested move",
     10.7, 59.9, "L"),
    (4, "\U0001F30A", "KATHMANDU, NEPAL", "NEPAL: 4,000 FLOOD MISSING NOW DEAD",
     "August flood victims confirmed dead, ending families' legal limbo",
     85.3, 27.7, "R"),
    (5, "\U0001F680", "RIYADH, SAUDI ARABIA", "HOUTHI MISSILE DEBRIS HITS RIYADH",
     "Tower struck and 4 injured as air defences intercept the missile",
     46.7, 24.6, "R"),
    (6, "\U0001F91D", "KHARTOUM, SUDAN", "UAE QUITS SUDAN 'QUAD' ALLIANCE",
     "Withdrawal clouds the ceasefire mediation for Sudan's civil war",
     32.5, 15.6, "R"),
]

BRIEFS = [
    "Record El Niño pushes global temperatures to new heights",
    "Record 15,754 migrants reached Canary Islands by boat in Nov.",
    "China deletes 500,000 'vulgar' AI microdramas in crackdown",
    "Tech giants urge post-quantum encryption after NSA warning",
    "Trump pushes the ICC to rewrite its Rome Statute rules",
    "US Congress votes to release more Epstein files",
    "Trump posthumously pardons boxing legend Joe Louis",
    "Trump slams bid to strip John Wayne's name from airport",
    "Nvidia's top lawyer contradicted CEO Huang, US lawmakers say",
    "Supreme Court weighs challenge to AR-15-style rifle bans",
    "Afghans face deportation from US despite fears for their safety",
    "UN: famine warnings 'flashing red' in Somalia & Sudan",
    "17 killed in Papua, Indonesia, amid independence-day unrest",
    "Gambia to vote for its president with marbles, not paper ballots",
    "Ghana's Ibrahim Mahama tops art power list for a second year",
    "Morocco's Hakimi named African Player of the Year",
    "Pochettino makes the worst Man Utd start in 105 years",
    "Ressa recounts drug-war victims at Duterte's ICC trial",
    "Paraguay's ex-first lady charged with money laundering",
    "Israel's Bennett rejects an Arab-backed Eisenkot government",
    "Italy's Salvini calls Islam the country's 'number one problem'",
    "UK petrol prices fall a record 16p a litre in November",
    "UK to ban ransom payments by hospitals, schools, power sites",
    "Europe's AI boom could pollute as much as Belgium every year",
    "Swiss seek identity of body frozen in a glacier for 70 years",
    "NZ hedgehog roams a record-breaking 4km in a single night",
    "Cape Town housing crisis leaves locals priced out of paradise",
    "Pakistani love song 'Alfaaz' tops charts in India and Pakistan",
]


# ---------------------------------------------------------------- helpers
def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def emoji_tile(ch, px):
    big = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.text((7, 7), ch, font=font(EMOJI_FONT, 109), embedded_color=True)
    return big.resize((px, px), Image.LANCZOS)


def badge(draw, cx, cy, r, num, fnt):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
    t = str(num)
    w = draw.textlength(t, font=fnt)
    draw.text((cx - w / 2, cy - r + 2), t, font=fnt, fill=(20, 20, 20))


# ---------------------------------------------------------------- drawing
def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # header
    d.text((24, 20), "WORLD NEWS IN ONE IMAGE", font=font(DEJAVU_B, 29), fill=INK)
    date_f = font(DEJAVU_B, 21)
    dt = "THURSDAY · 3 DECEMBER 2026"
    d.text((W - 24 - d.textlength(dt, font=date_f), 24), dt, font=date_f, fill=ACCENT)
    d.line([24, 74, W - 24, 74], fill=PANEL_EDGE, width=2)

    # map geometry
    mx0, my0, mx1, my1 = 268, 118, 756, 534
    step = 6
    gx = mx0
    while gx <= mx1:
        lon = (gx - mx0) / (mx1 - mx0) * 360 - 180
        gy = my0
        while gy <= my1:
            lat = 90 - (gy - my0) / (my1 - my0) * 180
            if on_land(lon, lat):
                d.ellipse([gx - 1.6, gy - 1.6, gx + 1.6, gy + 1.6], fill=LAND)
            gy += step
        gx += step

    def to_xy(lon, lat):
        x = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        y = my0 + (90 - lat) / 180 * (my1 - my0)
        return x, y

    # cards
    card_w, card_h, gap = 232, 132, 10
    left_x, right_x = 24, W - 24 - card_w
    rows_y = [118, 260, 402]
    left_stories = [s for s in STORIES if s[7] == "L"]
    right_stories = [s for s in STORIES if s[7] == "R"]
    head_f = font(DEJAVU_B, 15)
    det_f = font(DEJAVU, 12)
    badge_f = font(DEJAVU_B, 14)

    placed = []
    for stories, cx in ((left_stories, left_x), (right_stories, right_x)):
        for s, cy in zip(stories, rows_y):
            placed.append((s, cx, cy))

    # leader lines first (under cards)
    for s, cx, cy in placed:
        num, _, _, _, _, lon, lat, side = s
        px, py = to_xy(lon, lat)
        if side == "L":
            ex, ey = cx + card_w, cy + card_h // 2
        else:
            ex, ey = cx, cy + card_h // 2
        midx = (px + ex) / 2
        d.line([ex, ey, midx, ey], fill=LEADER, width=2)
        d.line([midx, ey, midx, py], fill=LEADER, width=2)
        d.line([midx, py, px, py], fill=LEADER, width=2)

    for s, cx, cy in placed:
        num, emo, place, head, detail, lon, lat, side = s
        d.rounded_rectangle([cx, cy, cx + card_w, cy + card_h],
                            radius=8, fill=PANEL, outline=PANEL_EDGE, width=1)
        d.rectangle([cx, cy + 8, cx + 4, cy + card_h - 8], fill=ACCENT)
        badge(d, cx + 24, cy + 22, 12, num, badge_f)
        img.paste(emoji_tile(emo, 27), (cx + 42, cy + 8), emoji_tile(emo, 27))
        d.text((cx + 76, cy + 13), place, font=font(DEJAVU_B, 11), fill=MUTED)
        yy = cy + 44
        for ln in wrap(d, head, head_f, card_w - 20)[:3]:
            d.text((cx + 10, yy), ln, font=head_f, fill=INK)
            yy += 19
        for ln in wrap(d, detail, det_f, card_w - 20)[:2]:
            d.text((cx + 10, yy + 2), ln, font=det_f, fill=MUTED)
            yy += 16

    # markers on the map
    for s in STORIES:
        px, py = to_xy(s[5], s[6])
        badge(d, px, py, 11, s[0], badge_f)

    # briefs header
    by = 552
    d.rectangle([24, by, W - 24, by + 26], fill=PANEL)
    d.text((36, by + 4), "MORE HEADLINES", font=font(DEJAVU_B, 16), fill=ACCENT)
    src = "SOURCES: BBC · THE GUARDIAN · AL JAZEERA"
    sf = font(DEJAVU, 11)
    d.text((W - 36 - d.textlength(src, font=sf), by + 7), src, font=sf, fill=MUTED)

    brief_f = font(DEJAVU, 14)
    num_f = font(DEJAVU_B, 14)
    col_x = [24, 524]
    col_w = 476
    per_col = (len(BRIEFS) + 1) // 2
    for i, text in enumerate(BRIEFS):
        col = 0 if i < per_col else 1
        row = i if col == 0 else i - per_col
        x = col_x[col]
        y = 592 + row * 30
        n = str(i + 7)
        d.text((x, y), n, font=num_f, fill=ACCENT)
        off = d.textlength(n, font=num_f) + 8
        lines = wrap(d, text, brief_f, col_w - off)
        d.text((x + off, y), lines[0], font=brief_f, fill=INK)

    img.save("image.png")
    print("wrote image.png", img.size)


if __name__ == "__main__":
    main()
