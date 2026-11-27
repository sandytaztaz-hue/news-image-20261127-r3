#!/usr/bin/env python3
"""Sum 27 R3 broadsheet: Friday 27 November 2026, 40 stories, 1024x1024.

Drawn fresh from the R3 brief with Pillow. Layout is measure-then-place:
every text block is wrapped and measured with the real font metrics before
its band is drawn, and each band starts at (measured bottom above + gap).
Nothing is ever painted over text. All facts come from the clipfix page
plus the three verified corrections (Bangkok 26 Nov out; storm peak
961,000; Karachi toll 8 dead, 10 missing) and one verified SE Asia story
(Singapore Nvidia chip halt, SCMP, 27 Nov).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 10                      # side margin
CW = W - 2 * M              # content width = 1004

# ---- tunable layout constants (tune only these + text to fit) ----
TOPBAR_H = 18
MASTHEAD = 50
KICKER_SZ = 15
FIELDS_SZ = 10
STAT_H = 48
STAT_NUM = 25
STAT_LBL = 9
REGION_SZ = 10
TL_H = 28
HERO_SCENE = 80
HERO_LABEL = 14
HERO_HEAD = 18
HERO_HEAD_LEAD = 19
HERO_DECK = 11
HERO_DECK_LEAD = 14
WHY_SZ = 10
SRC_SZ = 9
SMALL_SCENE = 53
SMALL_LABEL = 13
SMALL_HEAD = 14
SMALL_HEAD_LEAD = 15
SMALL_DECK = 10
SMALL_DECK_LEAD = 12
MAP_H = 90
MAP_HEAD = 12
LEGEND_SZ = 9
ALSO_HEAD = 12
ALSO_SZ = 9
ALSO_LEAD = 10
DC_TITLE = 11
DC_BODY = 9
DC_LEAD = 11
FOOTER_SZ = 10

# ---- colours ----
INK = (20, 20, 20)
NAVY = (13, 43, 82)
RED = (200, 16, 46)
CREAM = (255, 253, 247)
GREY = (90, 90, 90)
LIGHT_GREY = (200, 200, 200)
REGION = {
    "EUROPE": (211, 47, 47), "MIDDLE EAST": (239, 108, 0),
    "SOUTH ASIA": (0, 137, 123), "EAST ASIA": (21, 101, 192),
    "SE ASIA": (124, 179, 66), "NORTH AMERICA": (46, 125, 50),
    "OCEANIA": (123, 31, 162), "AFRICA": (130, 119, 23),
    "GLOBAL & SPACE": (69, 90, 100), "SPACE": (69, 90, 100),
}
STATUS = {"CONFIRMED": (30, 125, 50), "OFFICIAL": (21, 101, 192),
          "REPORTED": (55, 71, 79), "CLAIM": (230, 81, 0)}

DJ = "/usr/share/fonts/truetype/dejavu/"
LB = "/usr/share/fonts/truetype/liberation/"


def F(path, size):
    return ImageFont.truetype(path, size)


serif_b = lambda s: F(DJ + "DejaVuSerif-Bold.ttf", s)
serif_i = lambda s: F(LB + "LiberationSerif-Italic.ttf", s)
sans = lambda s: F(DJ + "DejaVuSans.ttf", s)
sans_b = lambda s: F(DJ + "DejaVuSans-Bold.ttf", s)


def text_w(font, text):
    return font.getlength(text)


def text_h(font, text="Ag"):
    b = font.getbbox(text)
    return b[3] - b[1]


def wrap(font, text, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(font, trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill=INK, lead=None):
    """Draw lines top-down; returns y just below the last line's bbox."""
    if lead is None:
        lead = int(text_h(font) * 1.25)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lead
    return y


def pill(d, x, y, text, font, bg, fg=(255, 255, 255), pad_x=5, h=None):
    """Left-anchored status/tag pill; returns its width."""
    tw = text_w(font, text)
    if h is None:
        h = text_h(font, text) + 6
    w = int(tw + 2 * pad_x)
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=bg)
    d.text((x + pad_x, y + (h - text_h(font, text)) // 2 - 1), text,
           font=font, fill=fg)
    return w


def badge_in_scene(d, x, y, text, font):
    """Red data badge top-left inside a scene; returns width."""
    tw = text_w(font, text)
    w = int(tw + 12)
    h = text_h(font, text) + 8
    d.rectangle([x, y, x + w, y + h], fill=RED)
    d.text((x + 6, y + 3), text, font=font, fill=(255, 255, 255))
    return w


# ---- story data (facts from clipfix + verified corrections) ----
HEROES = [
    dict(num=1, city="KUWAIT", tag="WAR", region="MIDDLE EAST",
         headline="Iranian drones kill two Italians in Kuwait",
         deck="Officials say two Italian nationals died in an Iranian drone "
              "attack on Kuwait. Rome confirms the deaths.",
         why="2 Italians dead; Rome demands answers.",
         source="NYT", status="CONFIRMED", badge="2 KILLED", scene="kuwait"),
    dict(num=2, city="NEW YORK", tag="STORM", region="NORTH AMERICA",
         headline="Storm leaves 961,000 in the dark",
         deck="PowerOutage.us counts 961,000 customers dark at the peak; "
              "600,000+ still out on Friday morning.",
         why="600,000+ still dark; parade postponed.",
         source="AP", status="REPORTED", badge="961,000 DARK", scene="storm"),
    dict(num=3, city="BRUSSELS", tag="POLITICS", region="EUROPE",
         headline="EU summit wraps up after two days on budget and Ukraine",
         deck="Leaders close the two-day Brussels summit on the 2028-34 "
              "budget and Ukraine funding; deal unfinished.",
         why="7 years of spending hinge on one deal.",
         source="EU Council", status="OFFICIAL", badge="2028-34 BUDGET",
         scene="brussels"),
]

SMALL = [
    dict(num=4, city="GAZA", tag="WAR", region="MIDDLE EAST",
         headline="Israel kills 10 in Gaza",
         deck="Hamas weighs its response as strikes continue.",
         source="Reuters", status="REPORTED", badge="10 KILLED", scene="gaza"),
    dict(num=5, city="KYIV", tag="WAR", region="EUROPE",
         headline="Russian missiles hit Kyiv",
         deck="Missiles hit Kyiv; the mayor reports damage. Residents shelter.",
         source="AP", status="REPORTED", badge="MISSILES HIT", scene="kyiv"),
    dict(num=6, city="RIYADH", tag="WAR", region="MIDDLE EAST",
         headline="Saudis intercept Houthi missiles",
         deck="Air defences down two Houthi missiles. No damage in Riyadh.",
         source="Reuters", status="CONFIRMED", badge="2 DOWN", scene="riyadh"),
    dict(num=7, city="LONDON", tag="MIGRATION", region="EUROPE",
         headline="UK migration falls to record low",
         deck="Net migration lowest since 1997. Arrivals fall as rules bite.",
         source="ONS", status="OFFICIAL", badge="SINCE 1997", scene="london"),
    dict(num=8, city="PYONGYANG", tag="NUCLEAR", region="EAST ASIA",
         headline="Kim vows more nuclear weapons",
         deck="Kim pledges more nukes, snubs Trump overture.",
         source="KCNA", status="CLAIM", badge="MORE NUKES", scene="pyongyang"),
    dict(num=9, city="PRETORIA", tag="POLITICS", region="AFRICA",
         headline="Ramaphosa wins court fight",
         deck="Ramaphosa wins bid to overturn impeachment report.",
         source="Reuters", status="CONFIRMED", badge="COURT WIN", scene="pretoria"),
    dict(num=10, city="WELLINGTON", tag="ELECTION", region="OCEANIA",
         headline="NZ coalition holds 67 of 131",
         deck="Final count: coalition holds 67 of 131 seats. A two-seat majority.",
         source="Electoral Comm.", status="OFFICIAL", badge="67 / 131",
         scene="wellington"),
    dict(num=11, city="KARACHI", tag="DISASTER", region="SOUTH ASIA",
         headline="Karachi collapse: 8 dead, 10 missing",
         deck="Toll rises to 8 dead by Friday; 10 missing, 14 injured.",
         source="AP", status="REPORTED", badge="8 DEAD", scene="karachi"),
    dict(num=12, city="NEW DELHI", tag="COURT", region="SOUTH ASIA",
         headline="Top court: PMLA needs a judge",
         deck="PMLA attachment needs a judicial member. Court tightens rules.",
         source="Supreme Court", status="OFFICIAL", badge="COURT RULES",
         scene="delhi"),
    dict(num=13, city="MUMBAI", tag="BUSINESS", region="SOUTH ASIA",
         headline="Tata Trusts fight chief pick in court",
         deck="Trusts fight Chandrasekaran reappointment in court.",
         source="Mint", status="REPORTED", badge="COURT FIGHT", scene="mumbai"),
]

# ALSO items: (region tag, city, headline, source). Numbered 14..40.
ALSO = [
    ("S ASIA", "New Delhi", "Court quashes ex-MP release", "SC"),
    ("S ASIA", "New Delhi", "Cabinet clears Rs 11,000 cr plan", "Govt"),
    ("S ASIA", "New Delhi", "GST cancellations from 1 Dec", "Govt"),
    ("S ASIA", "New Delhi", "IITs add 6,000 AI, robotics seats", "IIT"),
    ("E ASIA", "Beijing", "Border areas 'generally stable'", "China"),
    ("E ASIA", "Beijing", "Drones reshape Asia's militaries", "Reuters"),
    ("N AMER", "Washington", "Trump unveils tariffs", "White House"),
    ("N AMER", "Washington", "Army hails Iowa blast win", "US Army"),
    ("N AMER", "Washington", "Huang cleared of threat", "Reuters"),
    ("MIDEAST", "Doha", "India v Sri Lanka A semi-final", "Asia Cup"),
    ("OCEANIA", "Christchurch", "India begin 2nd Test, 11am", "NZC"),
    ("EUROPE", "London", "Sinner out of Australian Open, knee", "ATP"),
    ("EUROPE", "London", "Barrett to captain All Blacks v England", "NZR"),
    ("EUROPE", "Paris", "Depardieu faces trial over 2018 rape", "AFP"),
    ("S ASIA", "Dhaka", "India weakened Pakistan in 1971", "Parliament"),
    ("S ASIA", "Islamabad", "Pakistan marks 25 Nov as space day", "Govt"),
    ("S ASIA", "Islamabad", "PM orders fast cybercrime reforms", "Govt"),
    ("S ASIA", "Muzaffarabad", "Assembly backs JAAC talks", "AJK"),
    ("EUROPE", "Geneva", "Gukesh faces Sindarov in Game 4", "FIDE"),
    ("N AMER", "San Francisco", "Claude artifacts as apps", "Anthropic"),
    ("SPACE", "Pasadena", "Planet hinted past Neptune", "astronomers"),
    ("S ASIA", "Mumbai", "Flipkart CEO to step down", "company"),
    ("OCEANIA", "Auckland", "Friday deals 'no cheaper'", "Consumer NZ"),
    ("OCEANIA", "Wellington", "English curriculum paused", "Ministry"),
    ("OCEANIA", "Sydney", "Kibon out of PGA opener", "DP World Tour"),
    ("N AMER", "New York", "Markets reopen for short session", "NYSE"),
    ("SE ASIA", "Singapore", "Nvidia chip halt hits local firms", "SCMP"),
]

REGION_FULL = {"S ASIA": "SOUTH ASIA", "MIDEAST": "MIDDLE EAST",
               "N AMER": "NORTH AMERICA", "E ASIA": "EAST ASIA",
               "SE ASIA": "SE ASIA", "EUROPE": "EUROPE",
               "OCEANIA": "OCEANIA", "AFRICA": "AFRICA", "SPACE": "GLOBAL & SPACE"}

STATS = [
    ("961,000", "customers dark at the peak"),
    ("2", "Italians killed in Kuwait"),
    ("10", "killed in Gaza strikes"),
    ("8", "dead in Karachi collapse"),
    ("77,000", "UK net migration"),
    ("67/131", "NZ coalition's majority"),
]

TIMELINE = [
    ("01:00", "Storm peak 961,000"), ("06:00", "Kyiv missiles"),
    ("09:00", "EU summit wraps"), ("12:00", "Tata Trusts to court"),
    ("14:00", "NZ final result"), ("17:00", "Ramaphosa wins"),
    ("20:00", "Kim vows nukes"), ("21:00", "Parade postponed"),
]

REGIONS = [("EUROPE", 7), ("MIDDLE EAST", 4), ("SOUTH ASIA", 12),
           ("EAST ASIA", 3), ("SE ASIA", 1), ("NORTH AMERICA", 6),
           ("OCEANIA", 5), ("AFRICA", 1), ("GLOBAL & SPACE", 1)]

FIELDS_LINE = ("14 FIELDS \u2014 Politics 6 \u00b7 Sport 6 \u00b7 Law 5 \u00b7 "
               "Economy 4 \u00b7 War 4 \u00b7 Business 2 \u00b7 Disaster 2 \u00b7 "
               "Education 2 \u00b7 Space 2 \u00b7 Defence 2 \u00b7 Tech 2 \u00b7 "
               "Society 1 \u00b7 Migration 1 \u00b7 Nuclear 1")

KICKER = ("Drones kill two Italians in Kuwait \u00b7 Storm leaves 961,000 "
          "in the dark \u00b7 EU summit wraps up")

LEFT_OUTS = ("\u2715 Bangkok refinery blast \u2014 26 Nov \u00b7 \u2715 Cairo tanker "
             "fire, 31 dead \u2014 25 Nov \u00b7 \u2715 Israel kills Hamas deputy "
             "minister in Gaza \u2014 26 Nov \u00b7 \u2715 Congo Ebola passes 12,000 "
             "cases \u2014 26 Nov \u00b7 \u2715 Chess Game 3 ends in a draw \u2014 "
             "26 Nov \u00b7 \u2715 FedEx jet overruns Miami runway \u2014 26 Nov "
             "\u00b7 \u2715 Hong Kong mourns Wang Fuk Court fire dead, one year "
             "on \u2014 26 Nov")

HOW_SURE = ("HOW SURE: CONFIRMED = 2+ outlets \u00b7 OFFICIAL = on the record "
            "\u00b7 REPORTED = one outlet \u00b7 CLAIM = one side\u2019s account")

SOURCES = ("SOURCES: Reuters \u00b7 AP \u00b7 NYT \u00b7 ONS \u00b7 Electoral "
           "Commission \u00b7 KCNA \u00b7 Mint \u00b7 FIDE \u00b7 ATP \u00b7 NZR "
           "\u00b7 NZC \u00b7 Anthropic \u00b7 NYSE \u00b7 Consumer NZ \u00b7 EU "
           "Council \u00b7 Supreme Court \u00b7 US Army \u00b7 White House \u00b7 "
           "NZTA \u00b7 AFP \u00b7 Asia Cup \u00b7 IIT \u00b7 Parliament \u00b7 AJK "
           "\u00b7 DP World Tour \u00b7 Govt \u00b7 Ministry \u00b7 China \u00b7 SC "
           "\u00b7 PowerOutage.us \u00b7 SCMP \u00b7 astronomers \u00b7 company")

FOOTER = ("Every story above happened or was first reported on Friday "
          "27 November 2026. All drawings original, made for this page.")


# ---- scene drawing helpers ----
def windows(d, x, y, w, h, cols, rows, lit=(255, 220, 90), dark=(70, 80, 100)):
    cw, ch = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            c = lit if (i * 7 + j * 3) % 3 else dark
            d.rectangle([x + i * cw + 2, y + j * ch + 2,
                         x + (i + 1) * cw - 2, y + (j + 1) * ch - 2], fill=c)


def building(d, x, y, w, h, color):
    d.rectangle([x, y, x + w, y + h], fill=color)
    d.rectangle([x, y, x + w, y + 4], fill=tuple(max(0, c - 30) for c in color))
    windows(d, x + 3, y + 7, w - 6, h - 10, max(2, w // 16), max(2, h // 14))


def people(d, x, y, n, color=(30, 30, 30)):
    for i in range(n):
        px = x + i * 9
        d.ellipse([px, y, px + 5, y + 5], fill=color)
        d.rectangle([px, y + 5, px + 5, y + 12], fill=color)


def smoke(d, x, y, n=3, color=(150, 150, 150)):
    for i in range(n):
        d.ellipse([x + i * 8 - 4, y - i * 12, x + i * 8 + 16, y - i * 12 + 14],
                  fill=color)


def sun(d, x, y, r=11, color=(255, 214, 64)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def tree(d, x, y, s=1.0):
    d.rectangle([x - 1, y, x + 1, y + 7 * s], fill=(120, 72, 20))
    d.ellipse([x - 6 * s, y - 9 * s, x + 6 * s, y + 2 * s], fill=(46, 125, 50))


def scene_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 207, 95))
    sun(d, x + w - 26, y + 20)
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(217, 164, 65))
    building(d, x + 8, y + h - 52, 44, 32, (90, 110, 140))
    building(d, x + 58, y + h - 44, 36, 24, (120, 120, 120))
    # explosion burst
    cx, cy = x + w // 2 - 10, y + h - 46
    for r, c in [(26, (255, 120, 0)), (18, (255, 170, 0)), (10, (255, 230, 80))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    d.polygon([(cx, cy - 30), (cx + 8, cy - 8), (cx + 30, cy - 4),
               (cx + 10, cy + 6), (cx + 16, cy + 26), (cx, cy + 12),
               (cx - 16, cy + 26), (cx - 10, cy + 6), (cx - 30, cy - 4),
               (cx - 8, cy - 8)], fill=(255, 90, 0))
    smoke(d, x + w // 2 + 24, y + h - 58, 3, (110, 110, 110))
    # drone top-right
    dx, dy = x + w - 78, y + 26
    d.rounded_rectangle([dx, dy, dx + 44, dy + 7], radius=3, fill=(40, 40, 40))
    d.line([dx - 8, dy - 2, dx + 52, dy - 2], fill=(40, 40, 40), width=2)
    d.line([dx + 8, dy + 7, dx + 4, dy + 16], fill=(40, 40, 40), width=2)
    d.line([dx + 36, dy + 7, dx + 40, dy + 16], fill=(40, 40, 40), width=2)
    people(d, x + 10, y + h - 16, 5)
    badge_in_scene(d, x + 4, y + 4, "2 KILLED", sans_b(10))


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 107))
    # rain streaks
    for i in range(26):
        rx = x + 6 + (i * 37) % (w - 10)
        ry = y + 8 + (i * 53) % (h - 22)
        d.line([rx, ry, rx - 5, ry + 12], fill=(170, 200, 235), width=1)
    # lightning
    d.polygon([(x + w - 40, y + 6), (x + w - 28, y + 6), (x + w - 36, y + 24),
               (x + w - 26, y + 24), (x + w - 44, y + 48), (x + w - 36, y + 26),
               (x + w - 46, y + 26)], fill=(255, 230, 60))
    # houses, dark windows
    for i, hx in enumerate([10, 74, 138]):
        d.rectangle([x + hx, y + h - 46, x + hx + 52, y + h - 18],
                    fill=(40, 48, 70))
        d.polygon([(x + hx - 3, y + h - 46), (x + hx + 26, y + h - 58),
                   (x + hx + 55, y + h - 46)], fill=(30, 36, 54))
        d.rectangle([x + hx + 8, y + h - 38, x + hx + 16, y + h - 28],
                    fill=(255, 220, 90) if i != 1 else (30, 30, 30))
        d.rectangle([x + hx + 32, y + h - 38, x + hx + 40, y + h - 28],
                    fill=(30, 30, 30))
    # fallen power pole + sagging wire
    d.line([x + w - 96, y + h - 18, x + w - 30, y + h - 52], fill=(90, 60, 30),
           width=4)
    d.line([x + w - 40, y + h - 58, x + w - 20, y + h - 58], fill=(90, 60, 30),
           width=3)
    d.line([x + 10, y + 12, x + w - 40, y + h - 58], fill=(220, 220, 220),
           width=1)
    # flood water
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(91, 127, 166))
    for i in range(6):
        wx = x + 8 + i * 52
        d.arc([wx, y + h - 14, wx + 22, y + h - 4], 0, 180, fill=(255, 255, 255))
    badge_in_scene(d, x + 4, y + 4, "961,000 DARK", sans_b(10))


def scene_brussels(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 216, 240))
    sun(d, x + 30, y + 18)
    # EU flag, right
    fx, fy = x + w - 62, y + 10
    d.rectangle([fx, fy, fx + 52, fy + 34], fill=(0, 51, 153))
    for k in range(12):
        import math
        a = math.pi * 2 * k / 12 - math.pi / 2
        d.ellipse([fx + 26 + 11 * math.cos(a) - 2, fy + 17 + 9 * math.sin(a) - 2,
                   fx + 26 + 11 * math.cos(a) + 2, fy + 17 + 9 * math.sin(a) + 2],
                  fill=(255, 204, 0))
    # summit hall
    d.rectangle([x + 14, y + h - 52, x + w - 90, y + h - 18], fill=(225, 225, 225))
    d.rectangle([x + 14, y + h - 60, x + w - 90, y + h - 52], fill=(30, 70, 140))
    for i in range(6):
        cx = x + 26 + i * 30
        d.rectangle([cx, y + h - 50, cx + 8, y + h - 18], fill=(255, 255, 255))
    # flag row
    for i, c in enumerate([(0, 51, 153), (255, 204, 0), (200, 16, 46),
                           (0, 120, 60), (21, 101, 192)]):
        d.rectangle([x + w - 82 + i * 13, y + h - 46, x + w - 72 + i * 13,
                     y + h - 30], fill=c)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(90, 160, 90))
    tree(d, x + w - 70, y + h - 26)
    people(d, x + 16, y + h - 15, 8)
    badge_in_scene(d, x + 4, y + 4, "2028-34 BUDGET", sans_b(10))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 201, 138))
    sun(d, x + w - 22, y + 16, r=9)
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(190, 150, 90))
    building(d, x + 8, y + h - 44, 40, 30, (170, 140, 100))
    building(d, x + 52, y + h - 38, 34, 24, (150, 120, 85))
    d.polygon([(x + w - 62, y + h - 14), (x + w - 30, y + h - 52),
               (x + w - 6, y + h - 14)], fill=(255, 120, 0))
    d.polygon([(x + w - 48, y + h - 14), (x + w - 30, y + h - 36),
               (x + w - 16, y + h - 14)], fill=(255, 220, 60))
    smoke(d, x + w - 44, y + h - 56, 2, (120, 120, 120))
    badge_in_scene(d, x + 4, y + 4, "10 KILLED", sans_b(9))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(127, 178, 229))
    sun(d, x + w - 22, y + 16, r=9)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 90, 60))
    building(d, x + 8, y + h - 40, 42, 28, (70, 90, 130))
    building(d, x + 56, y + h - 34, 36, 22, (90, 110, 150))
    for i in range(3):
        sx = x + 30 + i * 48
        sy = y + 12 + i * 6
        d.line([sx, sy, sx + 34, sy + 12], fill=(255, 255, 255), width=2)
        d.ellipse([sx + 34, sy + 10, sx + 40, sy + 16], fill=(255, 220, 60))
    badge_in_scene(d, x + 4, y + 4, "MISSILES HIT", sans_b(9))


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(143, 208, 200))
    sun(d, x + w - 22, y + 16, r=9)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(200, 170, 110))
    building(d, x + 8, y + h - 38, 40, 26, (210, 190, 140))
    building(d, x + 54, y + h - 32, 34, 20, (190, 170, 120))
    d.line([x + 20, y + h - 20, x + w - 60, y + 12], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w - 66, y + 8, x + w - 46, y + 28], fill=(255, 170, 0))
    d.ellipse([x + w - 60, y + 14, x + w - 52, y + 22], fill=(255, 230, 80))
    d.line([x + w - 30, y + 30, x + w - 10, y + 44], fill=(255, 255, 255),
           width=2)
    badge_in_scene(d, x + 4, y + 4, "2 DOWN", sans_b(9))


def scene_london(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(201, 206, 214))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(120, 120, 120))
    building(d, x + 8, y + h - 44, 30, 28, (100, 110, 125))
    building(d, x + 44, y + h - 50, 26, 34, (130, 130, 135))
    building(d, x + 76, y + h - 40, 34, 24, (110, 115, 130))
    # red bus
    bx, by = x + w - 78, y + h - 34
    d.rounded_rectangle([bx, by, bx + 66, by + 20], radius=3, fill=(200, 16, 46))
    for i in range(4):
        d.rectangle([bx + 6 + i * 15, by + 4, bx + 16 + i * 15, by + 11],
                    fill=(255, 255, 255))
    tree(d, x + w - 14, y + h - 24)
    badge_in_scene(d, x + 4, y + 4, "SINCE 1997", sans_b(9))


def scene_pyongyang(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 42, 74))
    d.ellipse([x + w - 34, y + 8, x + w - 12, y + 30], fill=(240, 230, 190))
    d.polygon([(x, y + h - 12), (x + 60, y + h - 48), (x + 120, y + h - 12)],
              fill=(90, 95, 110))
    d.polygon([(x + 90, y + h - 12), (x + 150, y + h - 52),
               (x + w, y + h - 12)], fill=(70, 75, 92))
    d.rectangle([x + 10, y + h - 30, x + 58, y + h - 12], fill=(40, 50, 80))
    windows(d, x + 14, y + h - 28, 40, 14, 4, 2)
    d.rectangle([x + 66, y + h - 26, x + 108, y + h - 12], fill=(50, 60, 90))
    windows(d, x + 70, y + h - 24, 34, 10, 3, 1)
    badge_in_scene(d, x + 4, y + 4, "MORE NUKES", sans_b(9))


def scene_pretoria(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 227, 179))
    sun(d, x + w - 22, y + 16, r=9)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 160, 90))
    d.rectangle([x + 30, y + h - 46, x + w - 30, y + h - 12],
                fill=(240, 235, 220))
    d.polygon([(x + 26, y + h - 46), (x + w // 2, y + h - 58),
               (x + w - 26, y + h - 46)], fill=(180, 40, 40))
    for i in range(5):
        cx = x + 42 + i * 24
        d.rectangle([cx, y + h - 44, cx + 6, y + h - 12], fill=(255, 255, 255))
    tree(d, x + 14, y + h - 20)
    tree(d, x + w - 16, y + h - 20)
    badge_in_scene(d, x + 4, y + 4, "COURT WIN", sans_b(9))


def scene_wellington(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(191, 227, 192))
    d.polygon([(x, y + h - 12), (x + 70, y + h - 46), (x + 150, y + h - 12)],
              fill=(90, 160, 90))
    d.polygon([(x + 90, y + h - 12), (x + 160, y + h - 52),
               (x + w, y + h - 12)], fill=(60, 140, 70))
    d.rectangle([x + 16, y + h - 40, x + 76, y + h - 12], fill=(240, 240, 240))
    d.rectangle([x + 16, y + h - 46, x + 76, y + h - 40], fill=(30, 90, 60))
    for i in range(4):
        cx = x + 24 + i * 14
        d.rectangle([cx, y + h - 38, cx + 6, y + h - 12], fill=(180, 200, 220))
    # mini bar chart: 67 vs 64
    for i, (bh, c) in enumerate([(30, (30, 125, 50)), (28, (120, 120, 120))]):
        bx = x + w - 56 + i * 24
        d.rectangle([bx, y + h - 14 - bh, bx + 18, y + h - 14], fill=c)
    tree(d, x + w - 12, y + h - 20)
    badge_in_scene(d, x + 4, y + 4, "67 / 131", sans_b(9))


def scene_karachi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 196, 154))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(170, 140, 100))
    # standing block, left
    building(d, x + 8, y + h - 46, 34, 34, (150, 130, 100))
    # collapsed slabs, tilted
    d.polygon([(x + 60, y + h - 34), (x + 120, y + h - 40),
               (x + 126, y + h - 26), (x + 66, y + h - 20)],
              fill=(120, 115, 105))
    d.polygon([(x + 70, y + h - 20), (x + 130, y + h - 26),
               (x + 136, y + h - 14), (x + 76, y + h - 12)],
              fill=(100, 95, 88))
    d.polygon([(x + 96, y + h - 44), (x + 150, y + h - 52),
               (x + 156, y + h - 38), (x + 102, y + h - 32)],
              fill=(140, 135, 125))
    # dust clouds
    d.ellipse([x + 58, y + h - 30, x + 92, y + h - 12], fill=(220, 200, 160))
    d.ellipse([x + 120, y + h - 36, x + 152, y + h - 18], fill=(220, 200, 160))
    # crane
    d.rectangle([x + w - 26, y + 10, x + w - 20, y + h - 12], fill=(255, 200, 0))
    d.rectangle([x + w - 40, y + 10, x + w - 8, y + 16], fill=(255, 200, 0))
    d.line([x + w - 12, y + 16, x + w - 12, y + 30], fill=(60, 60, 60), width=1)
    people(d, x + 12, y + h - 11, 4)
    badge_in_scene(d, x + 4, y + 4, "8 DEAD", sans_b(9))


def scene_delhi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 176))
    sun(d, x + w - 22, y + 16, r=9)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(130, 170, 100))
    d.rectangle([x + 34, y + h - 44, x + w - 34, y + h - 12],
                fill=(245, 240, 225))
    d.ellipse([x + w // 2 - 12, y + h - 56, x + w // 2 + 12, y + h - 40],
              fill=(200, 170, 90))
    for i in range(5):
        cx = x + 44 + i * 22
        d.rectangle([cx, y + h - 42, cx + 6, y + h - 12], fill=(255, 255, 255))
    # scales of justice, right
    sx, sy = x + w - 34, y + h - 40
    d.line([sx, sy, sx, sy + 22], fill=(40, 40, 40), width=2)
    d.line([sx - 12, sy + 4, sx + 12, sy + 4], fill=(40, 40, 40), width=2)
    d.polygon([(sx - 16, sy + 12), (sx - 8, sy + 12), (sx - 12, sy + 18)],
              fill=(40, 40, 40))
    d.polygon([(sx + 8, sy + 12), (sx + 16, sy + 12), (sx + 12, sy + 18)],
              fill=(40, 40, 40))
    badge_in_scene(d, x + 4, y + 4, "COURT RULES", sans_b(9))


def scene_mumbai(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 200, 232))
    sun(d, x + 24, y + 16, r=9)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 110, 130))
    building(d, x + 10, y + h - 48, 30, 36, (70, 95, 130))
    building(d, x + 46, y + h - 56, 34, 44, (90, 115, 150))
    building(d, x + 86, y + h - 42, 30, 30, (80, 105, 140))
    # gavel, right
    d.line([x + w - 46, y + 16, x + w - 16, y + 40], fill=(120, 72, 20), width=4)
    d.rectangle([x + w - 52, y + 10, x + w - 30, y + 22], fill=(90, 55, 15))
    d.rectangle([x + w - 40, y + h - 26, x + w - 12, y + h - 18],
                fill=(150, 120, 80))
    badge_in_scene(d, x + 4, y + 4, "COURT FIGHT", sans_b(9))


SCENES = {"kuwait": scene_kuwait, "storm": scene_storm,
          "brussels": scene_brussels, "gaza": scene_gaza,
          "kyiv": scene_kyiv, "riyadh": scene_riyadh,
          "london": scene_london, "pyongyang": scene_pyongyang,
          "pretoria": scene_pretoria, "wellington": scene_wellington,
          "karachi": scene_karachi, "delhi": scene_delhi,
          "mumbai": scene_mumbai}


# ---- world map (equirectangular lon/lat polygons) ----
CONTINENTS = [
    [(-168, 66), (-156, 71), (-140, 70), (-128, 71), (-115, 73), (-105, 72),
     (-96, 69), (-90, 63), (-85, 58), (-81, 62), (-78, 68), (-74, 70),
     (-68, 66), (-60, 60), (-55, 52),
     (-60, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-89, 29), (-94, 29), (-97, 26), (-101, 23),
     (-105, 20), (-110, 23), (-114, 28), (-117, 32), (-122, 37), (-124, 42),
     (-124, 48), (-128, 52), (-135, 58), (-145, 60), (-155, 58), (-162, 58)],
    [(-79, 9), (-77, 7), (-72, 11), (-64, 10), (-59, 8), (-52, 5), (-50, 0),
     (-44, -3), (-38, -5), (-35, -8), (-38, -15), (-41, -22), (-48, -27),
     (-54, -34), (-58, -38), (-65, -41), (-68, -48), (-70, -53), (-73, -50),
     (-73, -42), (-71, -32), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1)],
    [(-17, 15), (-16, 21), (-10, 29), (-6, 33), (0, 36), (5, 37), (10, 37),
     (15, 32), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28), (37, 22),
     (39, 18), (41, 15), (43, 11), (48, 11), (51, 11), (50, 5), (46, 0),
     (42, -5), (40, -10), (38, -15), (35, -20), (33, -25), (30, -29),
     (27, -33), (22, -35), (18, -33), (16, -28), (14, -22), (12, -17),
     (12, -12), (9, -4), (9, 4), (4, 6), (-2, 5), (-8, 5), (-12, 8),
     (-15, 11)],
    [(-10, 37), (-9, 43), (-5, 44), (-2, 44), (-1, 46), (0, 46), (3, 43),
     (6, 43), (8, 44), (12, 44), (16, 44), (19, 42), (23, 37), (26, 38),
     (30, 36), (33, 36), (36, 36), (36, 32), (39, 30), (43, 29), (48, 29),
     (52, 27), (56, 26), (60, 25), (66, 25), (70, 21), (74, 19), (77, 13),
     (80, 8), (80, 13), (84, 18), (88, 21), (92, 21), (94, 17), (98, 14),
     (100, 8), (103, 4), (104, 2), (107, 2), (109, 9), (112, 16), (114, 20),
     (118, 25), (120, 28), (122, 35), (126, 40), (127, 35), (129, 35),
     (130, 38), (132, 40), (136, 44), (140, 46), (142, 50), (141, 53),
     (140, 56), (142, 62), (148, 60), (152, 60), (158, 56), (162, 56),
     (163, 60), (168, 64), (172, 66), (178, 65), (178, 68), (170, 68),
     (160, 70), (150, 72), (140, 73), (130, 72), (120, 73), (110, 74),
     (100, 76), (90, 75), (80, 73), (70, 72), (60, 70), (50, 69), (44, 68),
     (38, 66), (34, 65), (32, 62), (30, 60), (28, 60), (24, 58), (20, 55),
     (18, 56), (14, 58), (10, 57), (6, 53), (2, 51), (-2, 49), (-6, 47),
     (-10, 44), (-10, 40)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (148, -39),
     (150, -37), (152, -34), (153, -30), (153, -26), (150, -22), (146, -19),
     (143, -15), (142, -11), (140, -14), (136, -15), (135, -12), (132, -12),
     (128, -14), (125, -15), (122, -17), (118, -20), (114, -22)],
    [(166, -46), (168, -44), (170, -42), (172, -41), (174, -39), (176, -38),
     (178, -37), (177, -38), (175, -40), (173, -42), (171, -44), (168, -46)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 37), (141, 40),
     (143, 42), (145, 44), (142, 44), (140, 40), (138, 37), (135, 34),
     (132, 32)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 54), (1, 52),
     (-1, 51), (-4, 50)],
]

# story num -> (lat, lon, region, display offset dx, dy)
PINS = {
    1: (29.4, 47.9, "MIDDLE EAST", 0, 0),
    2: (40.7, -74.0, "NORTH AMERICA", 0, 0),
    3: (50.85, 4.35, "EUROPE", 14, -12),
    4: (31.5, 34.45, "MIDDLE EAST", 0, 0),
    5: (50.45, 30.5, "EUROPE", 0, 0),
    6: (24.7, 46.7, "MIDDLE EAST", 18, 14),
    7: (51.5, -0.12, "EUROPE", -14, 10),
    8: (39.0, 125.75, "EAST ASIA", 0, 0),
    9: (-25.75, 28.2, "AFRICA", 0, 0),
    10: (-41.3, 174.8, "OCEANIA", 0, 0),
    11: (24.86, 67.0, "SOUTH ASIA", 0, 0),
    12: (28.6, 77.2, "SOUTH ASIA", 0, 0),
    13: (19.07, 72.87, "SOUTH ASIA", -22, 12),
}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 236, 250),
                outline=(140, 180, 210))
    for lon in range(-150, 181, 30):
        gx = x + (lon + 180) / 360 * w
        d.line([gx, y, gx, y + h], fill=(255, 255, 255), width=1)
    for lat in range(-60, 86, 30):
        gy = y + (85 - lat) / 145 * h
        d.line([x, gy, x + w, gy], fill=(255, 255, 255), width=1)
    for poly in CONTINENTS:
        pts = [(x + (lon + 180) / 360 * w, y + (85 - lat) / 145 * h)
               for lon, lat in poly]
        d.polygon(pts, fill=(158, 203, 128), outline=(110, 165, 95))
    fnum = sans_b(9)
    for num, (lat, lon, region, dx, dy) in sorted(PINS.items()):
        px = x + (lon + 180) / 360 * w
        py = y + (85 - lat) / 145 * h
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, cx, cy], fill=(90, 90, 90), width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(90, 90, 90))
        col = REGION[region]
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=col,
                  outline=(255, 255, 255), width=2)
        t = str(num)
        tw = text_w(fnum, t)
        d.text((cx - tw / 2, cy - 5), t, font=fnum, fill=(255, 255, 255))


# ---- layout: measure, then place; y only ever moves forward ----
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    log = []
    y = 6

    # top navy bar
    d.rectangle([0, y, W, y + TOPBAR_H], fill=NAVY)
    fb = sans_b(12)
    left = "THE WORLD IN ONE DAY"
    right = "40 STORIES \u00b7 9 REGIONS \u00b7 14 FIELDS \u00b7 EVERY ONE FIRST REPORTED FRI 27 NOV 2026"
    d.text((M, y + 3), left, font=fb, fill=(255, 255, 255))
    d.text((W - M - text_w(fb, right), y + 3), right, font=fb,
           fill=(255, 255, 255))
    y += TOPBAR_H + 2
    log.append(("topbar", y))

    # masthead
    fm = serif_b(MASTHEAD)
    d.text((M, y), "Friday 27 November 2026", font=fm, fill=INK)
    y += text_h(fm, "Friday 27 November 2026") + 2
    log.append(("masthead", y))

    # red italic kicker
    fk = serif_i(KICKER_SZ)
    d.text((M, y), KICKER, font=fk, fill=RED)
    y += text_h(fk, KICKER) + 2
    log.append(("kicker", y))

    # fields line
    ff = sans(FIELDS_SZ)
    d.text((M, y), FIELDS_LINE, font=ff, fill=INK)
    y += text_h(ff, FIELDS_LINE) + 4
    log.append(("fields", y))

    # stat strip: 6 boxes
    gap = 6
    bw = (CW - gap * 5) // 6
    fn = sans_b(STAT_NUM)
    fl = sans(STAT_LBL)
    d.rectangle([M, y, M + CW, y + STAT_H], fill=(255, 255, 255))
    for i, (num, lbl) in enumerate(STATS):
        bx = M + i * (bw + gap)
        d.rectangle([bx, y, bx + bw, y + STAT_H], outline=LIGHT_GREY, width=1)
        d.rectangle([bx, y, bx + bw, y + 3], fill=RED)
        nw = text_w(fn, num)
        d.text((bx + (bw - nw) / 2, y + 4), num, font=fn, fill=INK)
        llines = wrap(fl, lbl, bw - 8)
        # fixed label offset: number ink ends ~y+23, label top y+32 -> 9px gap
        ly = y + 32
        for ln in llines:
            d.text((bx + (bw - text_w(fl, ln)) / 2, ly), ln, font=fl, fill=GREY)
            ly += 11
    y += STAT_H + 4
    log.append(("stats", y))

    # region pills, one row, measured widths
    fr = sans_b(REGION_SZ)
    parts = []
    total = 0
    for name, n in REGIONS:
        wdt = 12 + text_w(fr, name + " " + str(n))
        parts.append((name, n, wdt))
        total += wdt
    total += 12 * (len(parts) - 1)
    assert total <= CW, "region pills overflow: %d" % total
    rx = M
    for name, n, wdt in parts:
        d.rectangle([rx, y + 2, rx + 10, y + 12], fill=REGION[name])
        d.text((rx + 14, y + 2), name + " " + str(n), font=fr, fill=INK)
        rx += wdt + 12
    y += 16
    log.append(("regions", y))

    # UTC timeline
    ft = sans_b(11)
    fl2 = sans(10)
    slot = CW / 8
    line_y = y + 16
    d.line([M, line_y, M + CW, line_y], fill=(150, 150, 150), width=1)
    for i, (t, lbl) in enumerate(TIMELINE):
        cx = M + slot * i + slot / 2
        d.text((cx - text_w(ft, t) / 2, y), t, font=ft, fill=INK)
        d.ellipse([cx - 5, line_y - 5, cx + 5, line_y + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx - text_w(fl2, lbl) / 2, line_y + 7), lbl, font=fl2, fill=INK)
    y += TL_H + 5
    log.append(("timeline", y))

    # heroes: 3 columns
    hgap = 8
    hw = (CW - hgap * 2) // 3
    fhl = sans_b(11)
    fhh = serif_b(HERO_HEAD)
    fhd = sans(HERO_DECK)
    fwhy = sans(WHY_SZ)
    fwhy_b = sans_b(WHY_SZ)
    fsrc = sans_b(SRC_SZ)
    fstat = sans_b(9)
    hero_top = y
    hero_bottom = y
    for i, s in enumerate(HEROES):
        hx = M + i * (hw + hgap)
        hy = hero_top
        SCENES[s["scene"]](d, hx, hy, hw, HERO_SCENE)
        hy += HERO_SCENE
        # black label bar
        d.rectangle([hx, hy, hx + hw, hy + HERO_LABEL], fill=(20, 20, 20))
        d.text((hx + 5, hy + 1), s["city"], font=fhl, fill=(255, 255, 255))
        tag = " \u2014 " + s["tag"]
        d.text((hx + 5 + text_w(fhl, s["city"]), hy + 1), tag, font=fhl,
               fill=(255, 80, 80))
        d.text((hx + hw - 5 - text_w(fhl, str(s["num"])), hy + 1),
               str(s["num"]), font=fhl, fill=(255, 220, 90))
        hy += HERO_LABEL + 3
        # headline, max 2 lines
        hl = wrap(fhh, s["headline"], hw - 4)
        assert len(hl) <= 2, "hero headline wraps to %d: %s" % (len(hl), hl)
        hy = draw_lines(d, hx + 2, hy, hl, fhh, lead=HERO_HEAD_LEAD)
        hy += 2
        # deck, 2 lines
        dl = wrap(fhd, s["deck"], hw - 4)
        assert len(dl) <= 2, "hero deck wraps to %d: %s" % (len(dl), dl)
        hy = draw_lines(d, hx + 2, hy, dl, fhd, lead=HERO_DECK_LEAD)
        hy += 2
        # WHY IT MATTERS, 1 line
        pre = "WHY IT MATTERS: "
        wl = pre + s["why"]
        assert text_w(fwhy_b, pre) + text_w(fwhy, s["why"]) <= hw - 4, \
            "WHY too long: %s" % wl
        d.text((hx + 2, hy), pre, font=fwhy_b, fill=RED)
        d.text((hx + 2 + text_w(fwhy_b, pre), hy), s["why"], font=fwhy,
               fill=INK)
        hy += text_h(fwhy, wl) + 3
        # source + status pill (right-aligned, measured width)
        src = "Source: " + s["source"]
        d.text((hx + 2, hy), src, font=fsrc, fill=INK)
        tw = text_w(fstat, s["status"])
        pw2 = int(tw + 10)
        d.rounded_rectangle([hx + hw - 5 - pw2, hy - 1,
                             hx + hw - 5, hy + 12], radius=2,
                            fill=STATUS[s["status"]])
        d.text((hx + hw - 5 - pw2 + 5, hy + 1), s["status"], font=fstat,
               fill=(255, 255, 255))
        hy += text_h(fsrc, src) + 2
        hero_bottom = max(hero_bottom, hy)
    y = hero_bottom + 6
    log.append(("heroes", y))

    # small cards: 2 rows x 5
    sgap = 8
    sw = (CW - sgap * 4) // 5
    fsl = sans_b(10)
    fsh = serif_b(SMALL_HEAD)
    fsd = sans(SMALL_DECK)
    for row in range(2):
        row_top = y
        row_bottom = y
        for col in range(5):
            s = SMALL[row * 5 + col]
            sx = M + col * (sw + sgap)
            sy = row_top
            SCENES[s["scene"]](d, sx, sy, sw, SMALL_SCENE)
            sy += SMALL_SCENE
            d.rectangle([sx, sy, sx + sw, sy + SMALL_LABEL], fill=(20, 20, 20))
            d.text((sx + 4, sy), s["city"], font=fsl, fill=(255, 255, 255))
            tag = " \u2014 " + s["tag"]
            d.text((sx + 4 + text_w(fsl, s["city"]), sy), tag, font=fsl,
                   fill=(255, 80, 80))
            sy += SMALL_LABEL + 2
            hl = wrap(fsh, s["headline"], sw - 4)
            assert len(hl) <= 2, "small headline wraps to %d: %s" % (len(hl), hl)
            sy = draw_lines(d, sx + 2, sy, hl, fsh, lead=SMALL_HEAD_LEAD)
            sy += 2
            dl = wrap(fsd, s["deck"], sw - 4)
            assert len(dl) <= 2, "small deck wraps to %d: %s" % (len(dl), dl)
            sy = draw_lines(d, sx + 2, sy, dl, fsd, lead=SMALL_DECK_LEAD)
            sy += 2
            src = "Source: " + s["source"]
            d.text((sx + 2, sy), src, font=fsrc, fill=INK)
            tw = text_w(fstat, s["status"])
            pw2 = int(tw + 10)
            d.rounded_rectangle([sx + sw - 3 - pw2, sy - 1, sx + sw - 3,
                                 sy + 12], radius=2, fill=STATUS[s["status"]])
            d.text((sx + sw - 3 - pw2 + 5, sy + 1), s["status"], font=fstat,
                   fill=(255, 255, 255))
            sy += text_h(fsrc, src) + 2
            row_bottom = max(row_bottom, sy)
        y = row_bottom + (5 if row == 0 else 6)
        log.append(("small-row-%d" % (row + 1), y))

    # map band
    fmh = sans_b(MAP_HEAD)
    d.text((M, y), "WHERE IT HAPPENED \u2014 STORIES 1\u201313", font=fmh, fill=INK)
    y += text_h(fmh, "WHERE IT HAPPENED") + 2
    draw_map(d, M, y, CW, MAP_H)
    y += MAP_H + 2
    flg = sans(LEGEND_SZ)
    lx = M
    for name, n in REGIONS:
        d.rectangle([lx, y + 1, lx + 9, y + 10], fill=REGION[name])
        t = name + " " + str(n)
        d.text((lx + 12, y), t, font=flg, fill=INK)
        lx += 12 + text_w(flg, t) + 12
    y += 13 + 5
    log.append(("map", y))

    # ALSO band
    fah = sans_b(ALSO_HEAD)
    n_also = len(ALSO)
    d.text((M, y), "ALSO ON FRIDAY 27 NOVEMBER \u2014 %d MORE STORIES, NUMBERED "
                   "AND COLOUR-MATCHED BY REGION" % n_also, font=fah, fill=INK)
    y += text_h(fah, "ALSO") + 2
    fa = sans(ALSO_SZ)
    fa_b = sans_b(ALSO_SZ)
    colw = (CW - 24) // 3
    rows = (n_also + 2) // 3
    maxw = 0
    for idx, (tag, city, head, src) in enumerate(ALSO):
        num = 14 + idx
        col = idx // rows
        r = idx % rows
        ax = M + col * (colw + 12)
        ay = y + r * ALSO_LEAD
        full = "%d. %s %s \u2014 %s (%s)" % (num, tag, city, head, src)
        # measure: number bold + tag bold coloured + rest regular
        d.text((ax, ay), "%d. " % num, font=fa_b, fill=INK)
        x1 = ax + text_w(fa_b, "%d. " % num)
        d.text((x1, ay), tag + " ", font=fa_b, fill=REGION[REGION_FULL[tag]])
        x2 = x1 + text_w(fa_b, tag + " ")
        d.text((x2, ay), "%s \u2014 %s (%s)" % (city, head, src), font=fa,
               fill=INK)
        maxw = max(maxw, text_w(fa_b, "%d. " % num) + text_w(fa_b, tag + " ")
                   + text_w(fa, "%s \u2014 %s (%s)" % (city, head, src)))
    assert maxw <= colw - 8, "ALSO row too wide: %d > %d" % (maxw, colw - 8)
    y += rows * ALSO_LEAD + 6
    log.append(("also", y))

    # DATE CHECK box
    fdc = sans_b(DC_TITLE)
    fdb = sans(DC_BODY)
    inner_x = M + 10
    inner_w = CW - 10 - 8
    lo_lines = wrap(fdb, LEFT_OUTS, inner_w)
    hs_lines = wrap(fdb, HOW_SURE, inner_w)
    so_lines = wrap(fdb, SOURCES, inner_w)
    dc_h = 6 + text_h(fdc, "DATE CHECK") + 2 + (len(lo_lines) + len(hs_lines)
                                                + len(so_lines)) * DC_LEAD + 6
    d.rectangle([M, y, M + CW, y + dc_h], outline=RED, width=2)
    d.text((inner_x, y + 6), "DATE CHECK \u2014 WHAT WE LEFT OUT AND WHY",
           font=fdc, fill=RED)
    cy = y + 6 + text_h(fdc, "DATE CHECK") + 2
    cy = draw_lines(d, inner_x, cy, lo_lines, fdb, lead=DC_LEAD)
    cy = draw_lines(d, inner_x, cy, hs_lines, fdb, lead=DC_LEAD)
    cy = draw_lines(d, inner_x, cy, so_lines, fdb, lead=DC_LEAD)
    y += dc_h + 5
    log.append(("datecheck", y))

    # footer
    fft = sans(FOOTER_SZ)
    fw = text_w(fft, FOOTER)
    d.text(((W - fw) / 2, y), FOOTER, font=fft, fill=INK)
    y += text_h(fft, FOOTER) + 4
    log.append(("footer-end", y))

    for name, yy in log:
        print("band %-14s ends y=%d" % (name, yy))
    print("TOTAL stories: %d (3 heroes + 10 small + %d also)"
          % (13 + n_also, n_also))
    assert y <= H, "OVERFLOW: final y=%d > %d" % (y, H)
    return img, y


if __name__ == "__main__":
    out = os.environ.get("R3_OUT", "entry.png")
    img, final_y = render()
    img.save(out)
    print("saved %s final_y=%d size=%d bytes" %
          (out, final_y, os.path.getsize(out)))
