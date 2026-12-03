#!/usr/bin/env python3
"""Poster generator for the news-image-20261203 entry.

Draws a 1024x1024 broadsheet that sums up Thursday 3 December 2026 in
45 dated stories, using only the Python standard library and Pillow.
Every story below was checked against reporting dated 3 December 2026
(Reuters, AP, BBC, Al Jazeera, NASA, WMO, Bloomberg, UN, NNN).
No network, no randomness, no clock: the same bytes every run.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (250, 244, 230)
INK = (22, 22, 22)
RED = (178, 34, 34)
NAVY = (24, 42, 74)
DARK = (30, 30, 34)
GREY = (105, 105, 100)
LINE = (180, 172, 155)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    out = []
    for para in text.split("\n"):
        out.extend(textwrap.wrap(para, width=width,
                                 break_long_words=False, break_on_hyphens=False)
                   or [""])
    lines, cur = [], ""
    for word in " ".join(out).split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# region -> colour (used for panel top bars, map pins, also-on numbers)
REGION_COLOUR = {
    "EUROPE": (31, 119, 180), "E. EUROPE": (214, 90, 40),
    "MIDDLE EAST": (148, 103, 189), "AFRICA": (44, 160, 44),
    "S. ASIA": (255, 127, 14), "E. ASIA": (220, 40, 40),
    "SE ASIA": (255, 180, 0), "N. AMERICA": (23, 120, 140),
    "LATIN AM.": (140, 86, 75), "OCEANIA": (0, 150, 136),
    "GLOBAL": (110, 110, 110), "SPACE": (90, 60, 160),
}

# (num, place, region, field, chip, data_chip, headline, detail, why, source, lon, lat, art)
PANELS = [
    (1, "KYIV", "E. EUROPE", "WAR", "CONFIRMED", "25+ KILLED",
     "Russian strikes hit a Kyiv mall; four dead there",
     "A day of drone and missile attacks across Ukraine killed at least 25; a Kharkiv bus-station strike killed six.",
     "Why it matters: one day of the war's civilian toll.",
     "BBC · Reuters", 30.5, 50.4, "skyline"),
    (2, "STRAIT OF HORMUZ", "MIDDLE EAST", "WAR", "CLAIM — IRGC", "TANKER HIT",
     "Tanker explodes on a sea mine leaving the Strait",
     "Iran's IRGC navy says the tanker hit a mine on the 'unauthorised' southern route, leaving covertly under US air cover.",
     "Why it matters: the oil chokepoint, one mine from crisis.",
     "Reuters", 56.5, 26.5, "ship"),
    (3, "WASHINGTON", "N. AMERICA", "POLITICS", "OFFICIAL", "419–4 · SENATE",
     "Senate passes Epstein Files Transparency Act II",
     "A day after the House passed it 419–4, the Senate voted unanimously; the bill now goes to President Trump.",
     "Why it matters: Congress orders the files out.",
     "Reuters · AP", -77.0, 38.9, "dome"),
    (4, "WASHINGTON", "N. AMERICA", "TECH", "REPORTED", "900,000 CHIPS",
     "Huang faces Senate over chips reaching China",
     "Nvidia's chief testifies at 10:00 EST after his top lawyer's closed-door account contradicted him.",
     "", "Reuters", -121.9, 37.3, "chip"),
    (5, "JERUSALEM", "MIDDLE EAST", "POLITICS", "REPORTED", "DEC 6 DEADLINE",
     "Eisenkot back on track to oust Netanyahu",
     "Six of Bennett's faction broke with him and will negotiate directly with Eisenkot.",
     "", "Reuters", 35.2, 31.8, "building"),
    (6, "ATLANTIC FLYBY", "SPACE", "SPACE", "OFFICIAL", "20:14 UTC",
     "Europa Clipper swings past Earth, bound for Jupiter",
     "NASA's probe passes 3,140–3,450 km over the Atlantic west of Africa; all nine instruments switch on.",
     "", "NASA", -25.0, 15.0, "orbit"),
    (7, "PLESETSK", "SPACE", "SPACE", "CONFIRMED", "3RD BATCH",
     "Russia launches more Rassvet satellites",
     "A Soyuz-2.1b lofted a third batch of Rassvet broadband satellites, Moscow's answer to Starlink.",
     "", "Reuters", 40.6, 62.8, "rocket"),
    (8, "NEPAL", "S. ASIA", "DISASTER", "OFFICIAL", "3,915 DEAD",
     "Nepal declares August flood missing dead",
     "Nearly 4,000 missing since August's floods are now officially declared dead.",
     "", "Reuters · AP", 84.0, 28.4, "mountains"),
    (9, "GENEVA", "GLOBAL", "CLIMATE", "OFFICIAL", "49M AT RISK",
     "Strongest El Niño on record to run into 2027",
     "The WMO says the supersized El Niño, strongest since 1950, will persist into 2027.",
     "", "Reuters · WMO", 6.1, 46.2, "globe"),
    (10, "NEW YORK", "GLOBAL", "MARKETS", "CLOSE", "$59,000 BTC",
     "Bitcoin sinks to a two-year low",
     "Bitcoin fell to about $59,000 as the NSA and Big Tech warned on encryption; the S&P was flat.",
     "", "Reuters", -74.0, 40.7, "chart"),
    (11, "BEIJING", "E. ASIA", "DIPLOMACY", "CONFIRMED", "1ST STATE VISIT",
     "Kim ends first state visit to China",
     "Kim Jong Un wrapped up his first state visit to China; he and Xi pledged closer ties.",
     "", "Reuters · AP", 116.4, 39.9, "flags"),
    (12, "RIYADH", "MIDDLE EAST", "WAR", "REPORTED", "4 HURT",
     "Houthi missile debris injures four in Riyadh",
     "Debris from an intercepted Houthi missile hurt four in Riyadh; a drone strike killed four children in Yemen.",
     "", "Al Jazeera · Reuters", 46.7, 24.7, "city"),
    (13, "NAGPUR", "S. ASIA", "SPORT", "CONFIRMED", "582 RUNS",
     "Punjab's 326 sets a T20 record aggregate",
     "Abhishek Sharma smashed 140 off 52 balls as Punjab posted 326/7; the 582 aggregate is a T20 record.",
     "", "myKhel · Apex", 79.1, 21.1, "cricket"),
]

# (num, place, region, field, headline, source)
ALSO_ON = [
    (14, "COPENHAGEN", "EUROPE", "DEFENCE", "Denmark and France sign nuclear pact", "Reuters"),
    (15, "OSLO", "EUROPE", "POLITICS", "Nobel Peace Prize chair Frydnes removed", "BBC"),
    (16, "ODESA", "E. EUROPE", "WAR", "Russia says it hit two arms ships off Odesa", "Reuters"),
    (17, "BRUSSELS", "E. EUROPE", "WAR", "Rubio: Ukraine war could spread, NATO told", "BBC"),
    (18, "GAZA", "MIDDLE EAST", "WEATHER", "Storm floods 20,000 shelters in Gaza", "UN"),
    (19, "DAMASCUS", "MIDDLE EAST", "DIPLOMACY", "Trump opens Syria to US military aid", "Reuters"),
    (20, "KUWAIT CITY", "MIDDLE EAST", "DIPLOMACY", "Kuwait condemns Houthi attacks on Saudis", "KUNA"),
    (21, "NOUAKCHOTT", "AFRICA", "MIGRATION", "Boat sinks off Mauritania; 100+ feared dead", "AP"),
    (22, "JUBA", "AFRICA", "ELECTIONS", "South Sudan parties threaten election boycott", "NNN"),
    (23, "CUEIBET", "AFRICA", "WAR", "Fighting kills 23; 24 voter books destroyed", "NNN"),
    (24, "GOMA", "AFRICA", "WAR", "350+ civilians killed in east DRC in 3 months", "UN"),
    (25, "KAMPALA", "AFRICA", "CULTURE", "Ugandan star Jose Chameleone dies at 47", "NNN"),
    (26, "KIGALI", "AFRICA", "HEALTH", "Rwanda rolls out twice-yearly HIV jab", "NNN"),
    (27, "BUJUMBURA", "AFRICA", "AID", "US plans $129m health aid for Burundi", "NNN"),
    (28, "KUALA LUMPUR", "SE ASIA", "JUSTICE", "Ex-PM Muhyiddin acquitted of sedition charge", "Reuters"),
    (29, "SYDNEY", "OCEANIA", "ENERGY", "Australia backs biggest NSW coalmine expansion", "NNN"),
    (30, "OTTAWA", "N. AMERICA", "CYBER", "Canada breach hit 125,000 files, 4,600 people", "Global Affairs"),
    (31, "WASHINGTON", "N. AMERICA", "JUSTICE", "Supreme Court split on assault-weapons bans", "AP"),
    (32, "WASHINGTON", "N. AMERICA", "TRANSPORT", "US air system 'is breaking', secretary warns", "Reuters"),
    (33, "MIAMI", "N. AMERICA", "DIPLOMACY", "US won't invite IMF, World Bank heads to G20", "Bloomberg"),
    (34, "SAN FRANCISCO", "N. AMERICA", "MARKETS", "Salesforce sinks 10%; Snowflake surges", "Reuters"),
    (35, "ATLANTA", "N. AMERICA", "TECH", "Google plans $17bn data centre in Georgia", "Trace"),
    (36, "GLOBAL", "GLOBAL", "TECH", "OpenAI's 'dots' agents reach Plus users", "OpenAI"),
    (37, "GLOBAL", "GLOBAL", "TECH", "Jeff Dean's Discovery Loop raises $1.2bn seed", "AI Pulse"),
    (38, "SACRAMENTO", "N. AMERICA", "JUSTICE", "California sues Kalshi over sports betting", "Trace"),
    (39, "BUENOS AIRES", "LATIN AM.", "MIGRATION", "Argentina urged to limit golden passports", "Reuters"),
    (40, "RABAT", "AFRICA", "SPORT", "Morocco awards 24.43bn MAD stadium deals", "Reports"),
    (41, "BRATISLAVA", "EUROPE", "DISASTER", "Slovakia evacuates Roma site after deadly fire", "AP"),
    (42, "TAMPERE", "EUROPE", "SPORT", "Finland to host Ice Hockey Worlds, Dec 5–13", "News World"),
    (43, "NEWCASTLE", "EUROPE", "SPORT", "Barnes brace sinks Man Utd 2–1", "myKhel"),
    (44, "GENEVA", "GLOBAL", "SPORT", "Gukesh held by Sindarov in chess game 7", "myKhel"),
    (45, "GLOBAL", "GLOBAL", "CULTURE", "Bad Bunny tops Spotify Wrapped a fifth time", "Spotify"),
]

TIMELINE = [
    ("06:36", "Muhyiddin acquitted in Kuala Lumpur"),
    ("~07:30", "Russian strikes hit Kyiv mall; 25 killed"),
    ("10:08", "Argentina told to limit golden passports"),
    ("15:00", "Huang's public Senate hearing (10:00 EST)"),
    ("~19:00", "Senate passes Epstein Files Act II"),
    ("20:14", "Europa Clipper's closest approach"),
]

DAY_NUMBERS = [
    ("25+", "killed in Ukraine strikes"),
    ("3,915", "Nepal flood missing declared dead"),
    ("125,000", "files in Canada's breach"),
    ("$59,000", "Bitcoin's two-year low"),
    ("582", "runs: T20 record aggregate"),
    ("49M", "at risk from El Niño"),
]

SUBHEAD = ("Kyiv mall strike kills four as 25 die across Ukraine  ·  "
           "Senate passes Epstein files bill unanimously  ·  "
           "Europa Clipper swings past Earth at 20:14 UTC")

DATE_CHECK = ("Left out (other days): Buffett tributes (died Wed 2 Dec) · "
              "Gemini 4 Live (Wed 2 Dec) · UK smart-glasses ban (Wed 2 Dec) · "
              "UK pensions attack (Thu 26 Nov). Only Thu's part: Canada breach "
              "(disclosed Mon 30 Nov; toll confirmed Thu) · Salesforce–Snowflake "
              "(Wed 2 Dec; Thu moves shown). Not yet: Eisenkot deadline Dec 6 · "
              "G20 Miami Dec 14–15 · Ice Hockey Worlds Dec 5–13.")

FOOTER_SOURCES = ("Sources: Reuters, AP, BBC, Al Jazeera, NASA, WMO, Bloomberg, UN, "
                  "Spotify, NNN, KUNA, Global Affairs Canada.")


# ---------------- illustrations (flat vector scenes, drawn in code) ----------------

def art_skyline(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 52, 86))
    for i, (bx, bw, bh) in enumerate([(0, 22, 34), (26, 18, 52), (48, 26, 40),
                                      (78, 20, 58), (102, 24, 44), (130, 20, 62),
                                      (154, 26, 38), (184, 22, 50)]):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(20, 28, 52))
        for wy in range(y + h - bh + 5, y + h - 4, 9):
            d.rectangle([x + bx + 4, wy, x + bx + 8, wy + 4], fill=(255, 214, 120))
    d.ellipse([x + w - 52, y + 4, x + w - 22, y + 34], fill=(255, 120, 60))
    for dx, dy in [(0, 0), (14, -6), (-12, 8)]:
        d.ellipse([x + w - 44 + dx, y + 12 + dy, x + w - 30 + dx, y + 26 + dy],
                  fill=(255, 170, 80))


def art_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 68, 110))
    for wy in range(y + h - 22, y + h, 7):
        d.arc([x + 6, wy - 4, x + w - 6, wy + 10], 0, 180, fill=(140, 200, 235))
    d.polygon([(x + 30, y + h - 26), (x + 170, y + h - 26), (x + 150, y + h - 12),
               (x + 50, y + h - 12)], fill=(60, 60, 66))
    d.rectangle([x + 78, y + h - 44, x + 122, y + h - 26], fill=(200, 60, 50))
    d.rectangle([x + 96, y + h - 56, x + 104, y + h - 44], fill=(230, 230, 230))
    d.ellipse([x + 140, y + 6, x + 176, y + 42], fill=(255, 150, 60))
    d.polygon([(x + 158, y + 2), (x + 162, y + 14), (x + 170, y + 2)], fill=(255, 200, 80))
    d.ellipse([x + 20, y + h - 34, x + 30, y + h - 24], fill=(40, 40, 44))


def art_dome(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    d.rectangle([x + 20, y + h - 10, x + w - 20, y + h], fill=(220, 210, 190))
    d.pieslice([x + w // 2 - 30, y + 2, x + w // 2 + 30, y + 32], 180, 360,
               fill=(250, 250, 250), outline=INK)
    d.rectangle([x + w // 2 - 34, y + 30, x + w // 2 + 34, y + h - 10],
                fill=(250, 250, 250), outline=INK)
    for cx in range(x + w // 2 - 26, x + w // 2 + 27, 13):
        d.line([cx, y + 34, cx, y + h - 12], fill=INK)
    d.rectangle([x + 12, y + h - 24, x + 48, y + h - 12], fill=(255, 255, 255),
                outline=INK)
    d.line([x + 16, y + h - 18, x + 44, y + h - 18], fill=RED)
    d.line([x + 16, y + h - 15, x + 40, y + h - 15], fill=INK)


def art_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 40))
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 34, cy - 26, cx + 34, cy + 26], fill=(30, 110, 90),
                outline=(120, 220, 190), width=2)
    d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(16, 24, 40))
    for px in (-34, 34):
        for py in (-16, 0, 16):
            d.line([cx + px, cy + py, cx + px + (10 if px < 0 else -10), cy + py],
                   fill=(120, 220, 190), width=2)
    for py in (-26, 26):
        for px in (-16, 0, 16):
            d.line([cx + px, cy + py, cx + px, cy + py + (10 if py < 0 else -10)],
                   fill=(120, 220, 190), width=2)
    d.text((cx, cy), "AI", font=font(SANS_B, 13), fill=(160, 240, 210),
           anchor="mm")


def art_building(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    d.rectangle([x + 40, y + 12, x + w - 40, y + h - 8], fill=(250, 250, 248),
                outline=INK)
    d.polygon([(x + 32, y + 14), (x + w // 2, y - 2), (x + w - 32, y + 14)],
              fill=(178, 34, 34))
    for r in range(3):
        for c in range(5):
            d.rectangle([x + 56 + c * 22, y + 26 + r * 16,
                         x + 70 + c * 22, y + 38 + r * 16], fill=(90, 130, 180))
    d.rectangle([x + w // 2 - 10, y + h - 26, x + w // 2 + 10, y + h - 8],
                fill=(120, 90, 60))


def art_orbit(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 34))
    cx, cy = x + 52, y + h // 2 + 4
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(40, 110, 190))
    d.arc([cx - 26, cy - 26, cx + 26, cy + 26], 200, 330, fill=(120, 200, 120))
    d.ellipse([x + w - 78, y + 6, x + w - 34, y + 50], fill=(210, 210, 200))
    d.arc([cx, cy - 40, x + w - 20, cy + 44], 290, 90, fill=(255, 220, 120))
    for sx, sy in [(x + 120, y + 12), (x + 150, y + 44), (x + 96, y + 52)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    d.rectangle([x + w - 62, y + 20, x + w - 50, y + 36], fill=(120, 120, 130),
                outline=(255, 255, 255))


def art_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 20, 44))
    cx = x + w // 2
    d.polygon([(cx, y + 2), (cx + 10, y + 16), (cx - 10, y + 16)],
              fill=(220, 60, 50))
    d.rectangle([cx - 10, y + 16, cx + 10, y + h - 12], fill=(235, 235, 235))
    d.ellipse([cx - 5, y + 20, cx + 5, y + 30], fill=(90, 160, 220))
    d.polygon([(cx - 10, y + h - 12), (cx - 20, y + h - 4), (cx - 10, y + h - 8)],
              fill=(220, 60, 50))
    d.polygon([(cx + 10, y + h - 12), (cx + 20, y + h - 4), (cx + 10, y + h - 8)],
              fill=(220, 60, 50))
    d.polygon([(cx - 5, y + h - 12), (cx + 5, y + h - 12), (cx, y + h - 2)],
              fill=(255, 180, 60))
    for sx, sy in [(x + 16, y + 8), (x + w - 20, y + 12), (x + 26, y + 30)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))


def art_mountains(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 220, 235))
    d.polygon([(x, y + h), (x + 55, y + 8), (x + 110, y + h)], fill=(90, 110, 130))
    d.polygon([(x + 70, y + h), (x + 140, y + 2), (x + w, y + h)],
              fill=(60, 80, 105))
    d.polygon([(x + 140, y + 2), (x + 128, y + 18), (x + 152, y + 18)],
              fill=(255, 255, 255))
    d.polygon([(x + 55, y + 8), (x + 44, y + 22), (x + 66, y + 22)],
              fill=(255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(40, 110, 170))
    for wx in range(x + 8, x + w - 8, 22):
        d.arc([wx, y + h - 20, wx + 18, y + h - 6], 0, 180, fill=(220, 240, 255))


def art_globe(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 245))
    cx, cy = x + w // 2 - 30, y + h // 2
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(70, 140, 200))
    d.ellipse([cx - 18, cy - 22, cx + 2, cy - 4], fill=(80, 170, 90))
    d.ellipse([cx - 2, cy + 8, cx + 22, cy + 24], fill=(80, 170, 90))
    d.rectangle([x + w - 62, y + 8, x + w - 52, y + h - 8], fill=(220, 60, 50))
    d.ellipse([x + w - 67, y + 4, x + w - 47, y + 24], fill=(220, 60, 50))
    d.line([x + w - 57, y + 24, x + w - 57, y + h - 8], fill=(120, 120, 120))


def art_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 240, 225))
    d.ellipse([x + 14, y + h // 2 - 22, x + 58, y + h // 2 + 22], fill=(247, 147, 26))
    d.text((x + 36, y + h // 2), "₿", font=font(SANS_B, 26), fill=(255, 255, 255),
           anchor="mm")
    pts = [(x + 70, y + 14), (x + 100, y + 22), (x + 130, y + 18),
           (x + 160, y + 34), (x + 190, y + 48)]
    d.line(pts, fill=(200, 40, 40), width=3)
    d.polygon(pts + [(x + 190, y + h - 8), (x + 70, y + h - 8)],
              fill=(238, 190, 190))
    d.line([x + 70, y + h - 8, x + 190, y + h - 8], fill=INK)


def art_flags(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 238, 230))
    d.line([x + 70, y + 6, x + 70, y + h - 6], fill=INK, width=2)
    d.line([x + w - 70, y + 6, x + w - 70, y + h - 6], fill=INK, width=2)
    d.rectangle([x + 72, y + 8, x + 118, y + 30], fill=(220, 40, 40))
    d.ellipse([x + 88, y + 12, x + 102, y + 26], fill=(255, 255, 255))
    d.rectangle([x + w - 118, y + 8, x + w - 72, y + 30], fill=(220, 40, 40))
    for sy in range(y + 12, y + 28, 4):
        d.line([x + w - 116, sy, x + w - 74, sy], fill=(255, 220, 60))
    d.ellipse([x + w // 2 - 22, y + h - 26, x + w // 2 + 22, y + h - 6],
              fill=(255, 220, 120), outline=INK)


def art_city(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 200))
    for i, (bx, bw, bh) in enumerate([(8, 26, 46), (40, 20, 62), (64, 30, 52),
                                      (100, 22, 70), (128, 26, 48), (160, 24, 60)]):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(190, 170, 140))
    d.polygon([(x + 100, y + h - 70), (x + 122, y + h - 70), (x + 111, y + h - 88)],
              fill=(120, 100, 80))
    for dx, dy in [(30, 12), (90, 22), (150, 10), (60, 30)]:
        d.ellipse([x + dx, y + dy, x + dx + 5, y + dy + 5], fill=(200, 60, 50))


def art_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 130, 60))
    d.ellipse([x + 12, y + h - 26, x + w - 12, y + h - 8], fill=(120, 200, 90))
    d.polygon([(x + 60, y + 10), (x + 78, y + 10), (x + 84, y + h - 24),
               (x + 66, y + h - 24)], fill=(220, 180, 120))
    d.ellipse([x + 150, y + 14, x + 166, y + 30], fill=(200, 40, 40))
    d.rectangle([x + 20, y + 8, x + 56, y + 30], fill=(30, 30, 34))
    d.text((x + 38, y + 19), "326", font=font(SANS_B, 13), fill=(255, 255, 255),
           anchor="mm")


ART = {"skyline": art_skyline, "ship": art_ship, "dome": art_dome,
       "chip": art_chip, "building": art_building, "orbit": art_orbit,
       "rocket": art_rocket, "mountains": art_mountains, "globe": art_globe,
       "chart": art_chart, "flags": art_flags, "city": art_city,
       "cricket": art_cricket}


# ---------------- layout ----------------

def region_counts():
    counts = {}
    for p in PANELS:
        counts[p[2]] = counts.get(p[2], 0) + 1
    for a in ALSO_ON:
        counts[a[2]] = counts.get(a[2], 0) + 1
    return counts


def field_count():
    fields = {p[3] for p in PANELS} | {a[3] for a in ALSO_ON}
    return len(fields)


def draw_panel(img, d, p, x, y, w, h, hero=False):
    (num, place, region, _field, chip, data_chip, headline, detail, why,
     source, _lon, _lat, art) = p
    col = REGION_COLOUR[region]
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=LINE)
    d.rectangle([x, y, x + w, y + 5], fill=col)
    art_h = 56 if hero else 44
    art_img = Image.new("RGB", (w - 2, art_h), (255, 255, 255))
    ad = ImageDraw.Draw(art_img)
    ART[art](ad, 0, 0, w - 2, art_h)
    img.paste(art_img, (x + 1, y + 6))
    ty = y + 6 + art_h + 4
    d.text((x + 6, ty), "%02d" % num, font=font(SANS_B, 15 if hero else 12),
           fill=RED)
    d.text((x + 30, ty + 1), place, font=font(SANS_B, 11 if hero else 9),
           fill=RED)
    chip_f = font(SANS_B, 9 if hero else 8)
    cw = d.textlength(chip, font=chip_f) + 8
    d.rectangle([x + w - cw - 5, ty, x + w - 5, ty + 13], fill=INK)
    d.text((x + w - cw - 1, ty + 1), chip, font=chip_f, fill=(255, 255, 255))
    ty += 17 if hero else 15
    d.text((x + 6, ty), data_chip, font=font(SANS_B, 12 if hero else 10),
           fill=col)
    ty += 15 if hero else 13
    hf = font(SANS_B, 13 if hero else 11)
    for ln in wrap(d, headline, hf, w - 12):
        d.text((x + 6, ty), ln, font=hf, fill=INK)
        ty += 16 if hero else 13
    df = font(SANS, 10 if hero else 9)
    for ln in wrap(d, detail, df, w - 12):
        d.text((x + 6, ty), ln, font=df, fill=(60, 60, 58))
        ty += 12 if hero else 11
    if why:
        wf = font(SERIF_IT, 10)
        for ln in wrap(d, why, wf, w - 12):
            d.text((x + 6, ty), ln, font=wf, fill=RED)
            ty += 12
    if not hero:
        sf = font(SANS, 8)
        d.text((x + 6, y + h - 12), source, font=sf, fill=GREY)


CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-65, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-85, 20), (-95, 18),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60), (-168, 66)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -54), (-73, -40), (-75, -20), (-80, -5),
     (-80, 10)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (32, -29),
     (20, -35), (15, -27), (12, -18), (9, 0), (-8, 5), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (28, 66), (25, 70),
     (18, 69), (12, 66), (5, 60), (-5, 58), (-10, 54), (-10, 43), (-10, 36)],
    [(30, 62), (40, 68), (60, 69), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 50),
     (142, 45), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (115, 23), (108, 18), (105, 10), (100, 8), (98, 12),
     (95, 16), (90, 22), (86, 20), (80, 15), (77, 8), (75, 12), (72, 20),
     (66, 25), (60, 25), (57, 26), (52, 28), (50, 30), (48, 30), (44, 29),
     (40, 32), (36, 36), (30, 36), (28, 41), (30, 45), (28, 50), (30, 55),
     (30, 62)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (146, -19), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17),
     (118, -20), (113, -22)],
]


def project(lon, lat, mx, my, mw, mh):
    px = mx + (lon + 180.0) / 360.0 * mw
    py = my + (75.0 - lat) / 130.0 * mh
    return px, py


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 230, 240), outline=LINE)
    d.text((x + 6, y + 4), "WHERE IT HAPPENED — pins = story numbers",
           font=font(SANS_B, 10), fill=INK)
    mx, my, mw, mh = x + 4, y + 20, w - 8, h - 24
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=(245, 240, 225), outline=(150, 150, 140))
    for p in PANELS:
        px, py = project(p[10], p[11], mx, my, mw, mh)
        # nudge the Europe / Middle East cluster apart so pins stay readable
        ox, oy = {1: (-10, -6), 5: (12, 2), 7: (6, -10), 12: (-2, 10),
                  9: (-10, 0), 2: (8, -6), 3: (-10, 6), 10: (12, -8),
                  8: (8, -8), 13: (-8, 6)}.get(p[0], (0, 0))
        px, py = px + ox, py + oy
        col = REGION_COLOUR[p[2]]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col, outline=(255, 255, 255))
        d.text((px, py), str(p[0]), font=font(SANS_B, 7), fill=(255, 255, 255),
               anchor="mm")


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 5], fill=INK)
    counts = region_counts()
    n_stories = len(PANELS) + len(ALSO_ON)
    n_regions = len(counts)

    y = 8
    d.text((W // 2, y), "ONE DAY OF WORLD NEWS, ONE PICTURE",
           font=font(SANS_B, 12), fill=INK, anchor="mt")
    y += 16
    d.text((W // 2, y), "Thursday 3 December 2026",
           font=font(SERIF, 42), fill=INK, anchor="mt")
    y += 48
    d.text((W // 2, y),
           "%d DATED STORIES · %d REGIONS + SPACE · %d FIELDS · ALL FROM THURSDAY 3 DECEMBER 2026, UTC"
           % (n_stories, n_regions - 1, field_count()),
           font=font(SANS_B, 11), fill=INK, anchor="mt")
    y += 16
    d.text((W // 2, y), SUBHEAD, font=font(SERIF_IT, 13), fill=RED, anchor="mt")
    y += 18
    # region bar
    order = ["EUROPE", "E. EUROPE", "MIDDLE EAST", "AFRICA", "S. ASIA",
             "E. ASIA", "SE ASIA", "N. AMERICA", "LATIN AM.", "OCEANIA",
             "GLOBAL", "SPACE"]
    chips = ["%s %d" % (r, counts[r]) for r in order if r in counts]
    rf = font(SANS_B, 10)
    widths = [d.textlength(c, font=rf) + 12 for c in chips]
    total = sum(widths) + 8 * (len(chips) - 1)
    cx = (W - total) // 2
    for c, cw in zip(chips, widths):
        col = REGION_COLOUR[c.rsplit(" ", 1)[0]]
        d.rounded_rectangle([cx, y, cx + cw, y + 16], radius=8, fill=col)
        d.text((cx + cw // 2, y + 8), c, font=rf, fill=(255, 255, 255),
               anchor="mm")
        cx += cw + 8
    y += 22
    # DAY IN NUMBERS strip
    d.rectangle([16, y, W - 16, y + 46], fill=DARK)
    d.text((24, y + 3), "THE DAY IN NUMBERS", font=font(SANS_B, 10),
           fill=(255, 220, 120))
    cell_w = (W - 32) // 6
    for i, (big, label) in enumerate(DAY_NUMBERS):
        bx = 16 + i * cell_w
        d.text((bx + cell_w // 2, y + 15), big, font=font(SANS_B, 17),
               fill=(255, 255, 255), anchor="mt")
        lf = font(SANS, 8)
        d.text((bx + cell_w // 2, y + 34), label, font=lf,
               fill=(200, 200, 200), anchor="mt")
    y += 50
    # timeline
    d.text((16, y), "THURSDAY IN UTC", font=font(SANS_B, 10), fill=INK)
    d.line([16, y + 15, W - 16, y + 15], fill=LINE, width=2)
    cell_w = (W - 32) // 6
    for i, (t, txt) in enumerate(TIMELINE):
        bx = 16 + i * cell_w
        d.ellipse([bx + 2, y + 11, bx + 10, y + 19], fill=RED)
        d.text((bx + 14, y + 1), t, font=font(SANS_B, 11), fill=RED)
        tf = font(SANS, 9)
        for j, ln in enumerate(wrap(d, txt, tf, cell_w - 18)):
            d.text((bx + 2, y + 21 + j * 11), ln, font=tf, fill=(60, 60, 58))
    y += 48
    # heroes 1-3
    hw = (W - 32 - 16) // 3
    for i, p in enumerate(PANELS[:3]):
        draw_panel(img, d, p, 16 + i * (hw + 8), y, hw, 178, hero=True)
    y += 184
    # grid 4-13: 5 cols x 2 rows
    gw = (W - 32 - 32) // 5
    for i, p in enumerate(PANELS[3:]):
        row, col = divmod(i, 5)
        draw_panel(img, d, p, 16 + col * (gw + 8), y + row * 164, gw, 160)
    y += 328
    # bottom: map + also-on
    d.text((16, y), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=INK)
    d.text((424, y), "ALSO ON THURSDAY 3 DECEMBER — 32 MORE DATED BRIEFS",
           font=font(SANS_B, 11), fill=INK)
    y += 14
    draw_map(d, 16, y, 392, 140)
    # place list under map: two rows, numbered
    places = ["%d %s" % (p[0], p[1].title()) for p in PANELS]
    pf = font(SANS, 8)
    py = y + 144
    for i in range(0, 13, 7):
        row = "  ·  ".join(places[i:i + 7])
        d.text((16, py), row, font=pf, fill=(60, 60, 58))
        py += 10
    # also-on two columns, truncated to fit
    af = font(SANS, 10)
    ab = font(SANS_B, 10)
    col_w = 284
    for i, a in enumerate(ALSO_ON):
        col_i, row_i = divmod(i, 16)
        ax = 424 + col_i * (col_w + 8)
        ay = y + row_i * 12
        col = REGION_COLOUR[a[2]]
        d.text((ax, ay), "%d." % a[0], font=ab, fill=col)
        place_w = d.textlength(a[1], font=ab)
        d.text((ax + 22, ay), a[1], font=ab, fill=INK)
        rest = " — " + a[4]
        max_w = col_w - 22 - place_w - 3
        while d.textlength(rest, font=af) > max_w and len(rest) > 4:
            rest = rest[:-2] + "…"
        d.text((ax + 22 + place_w + 3, ay), rest, font=af, fill=(50, 50, 48))
    y += 192
    # DATE CHECK
    d.rectangle([16, y, W - 16, y + 34], fill=(245, 238, 220), outline=LINE)
    d.text((24, y + 3), "DATE CHECK", font=font(SANS_B, 9), fill=RED)
    dcf = font(SANS, 9)
    ty = y + 14
    for ln in wrap(d, DATE_CHECK, dcf, W - 48):
        d.text((24, ty), ln, font=dcf, fill=(60, 60, 58))
        ty += 11
    y += 36
    # footer
    d.text((16, y), "HOW SURE:  OFFICIAL = an authority's own record  ·  "
           "CONFIRMED = 2+ outlets  ·  REPORTED = one outlet or witnesses  ·  "
           "CLAIM = one side, unverified  ·  CLOSE = final market prices",
           font=font(SANS_B, 9), fill=INK)
    y += 13
    d.text((16, y), "Every story happened or was first reported Thursday 3 December 2026. "
           "No speculation shown as fact. Scenes drawn in code, not photographs.",
           font=font(SANS, 9), fill=(60, 60, 58))
    y += 12
    d.text((16, y), FOOTER_SOURCES, font=font(SANS, 9), fill=(60, 60, 58))
    d.rectangle([0, H - 4, W, H], fill=INK)
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "poster.png"
    build().save(out, "PNG")
    print("wrote", out)
