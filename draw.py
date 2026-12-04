#!/usr/bin/env python3
"""THE WORLD — Friday 4 December 2026: one-image summary of the day's world news.

46 stories (3 leads + 43 briefs), 10 regions, 20 fields.
Every story sourced and dated 4 Dec 2026. Drawn with Pillow only.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (12, 12, 12)
GREY = (96, 96, 96)
RULE = (40, 40, 40)
PAPER = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)   # masthead
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)     # kickers, numbers, lead heads
F_REG = lambda s: font("DejaVuSans.ttf", s)           # body text
F_SRC = lambda s: font("DejaVuSans.ttf", s)           # source tags

# --- Lead stories: (kicker, big number, headline, source) -------------------
LEADS = [
    ("US JOBS SHOCK", "-6,000",
     "Jobs -6,000 vs +90,000 expected; jobless 4.0%",
     "BLS / Reuters, 4 Dec"),
    ("BITCOIN NEARS $50K", "$51,555",
     "Bitcoin slides; Kospi -5.0%, Nikkei -2.7% in Asia rout",
     "Reuters / Manila Times, 4 Dec"),
    ("VENEZUELA", "2 YEARS",
     "Gonzalez returns to crowds chanting 'elections now'",
     "BBC / SCMP, 4 Dec"),
]

# --- Short items: (kicker, headline, source) — 43 items, research items 4-46,
# with #29 swapped for #49 (Gaia, science/space) and #46 swapped for #52 (NFL,
# sport) so the printed page covers 20 fields. -------------------------------
ITEMS = [
    ("KYIV", "Russian strikes hit schools, bridges, energy; 8 killed",
     "Paris Times / SCMP"),
    ("UKRAINE", "Zelensky: Ukraine hit Russian explosives maker", "Reuters"),
    ("FAKE CALL", "Kremlin reads out bogus Burnham-Macron transcript",
     "Politico / Reuters"),
    ("GERMANY", "Berlin summons envoy, pledges IRIS-T missiles", "Euronews"),
    ("NATO", "Rubio: Russia not serious about peace talks", "WSJ"),
    ("SAROV", "Blast at nuclear centre kills 5 staff", "Reuters / BBC"),
    ("POLAND", "NATO lacks air defences, warns military chief", "Reuters"),
    ("NATO FLANK", "Russia expands 5 sites on NATO's flank", "Reuters"),
    ("YEMEN", "Houthi strike kills Syria navy chief, 3 officers", "AP"),
    ("IRAN", "Bessent hails sanctions; salaries cut 30%", "The Hill / AP"),
    ("IRAN HACKERS", "Iran-linked hackers sent bomb threats to jails",
     "Reuters"),
    ("ISRAEL", "Eisenkot close to forming new government", "SCMP"),
    ("SERBIA", "Ruling party boycotts 27 Dec presidential vote", "Euronews"),
    ("EU", "States agree 30,000-relocation solidarity pool", "Euronews"),
    ("PAPUA", "Unrest leaves 62 dead after dormitory attack", "Paris Times"),
]

ITEMS += [
    ("MYANMAR", "Airstrike kills 23 at wedding preparations", "Paris Times"),
    ("CONGO", "Rebels capture Luvungi, near Uvira", "Paris Times"),
    ("SENEGAL", "200+ migrants missing at sea", "Paris Times / Reuters"),
    ("HAITI", "Joint raid secures power plant in gang suburb", "Reuters"),
    ("FRANCE", "Macron: return of 'human zoo' remains 'act of truth'",
     "SCMP"),
    ("HONG KONG", "Joshua Wong appeals 10-year sentence", "Paris Times"),
    ("CHINA", "Kim Jong-un makes state visit to China", "SCMP"),
    ("CANADA", "Carney concedes climate targets will be missed",
     "WSJ / SCMP"),
    ("SHIPPING", "No carbon price agreed; regime delayed to 2029",
     "Reuters"),
    ("BRITAIN", "3 charged over bid to enter steel plant", "AP"),
    ("GAIA", "Gaia telescope maps Milky Way in finest detail", "BBC"),
    ("NETHERLANDS", "Court jails Daesh member for 12 years", "AFP"),
    ("UK-IRAN", "Briton pleads not guilty to aiding Iran intel",
     "Arab News"),
    ("TECH", "Gates: major cyberattacks will hit weekly", "Axios"),
    ("NVIDIA", "Senate panel authorises Lutnick subpoena", "Axios / NYT"),
    ("US HOUSE", "Democrats win 260th seat, biggest since 1990", "AP"),
    ("MAGA INC", "Trump PAC spent $471M, left with $3.5M", "NYT"),
    ("JEFFRIES", "Speaker-elect Jeffries, Trump hold first call",
     "Politico"),
    ("DOJ", "Plan to weaken reporter protections in leaks", "NYT"),
    ("NEW YORK", "DOJ fights Mamdani pied-a-terre tax", "AP"),
    ("COLLEGES", "Housing agency probes 28 colleges", "AP"),
    ("NIH", "Rules to require pre-peer-review release", "Politico"),
    ("GOLF", "Panel advances Trump golf course overhaul 8-4", "NYT"),
    ("KUSHNER", "Kushner sues author over corruption claims", "Politico"),
    ("VULCAN", "Commerce gave $35M to Trump Jr.-linked firm", "ProPublica"),
    ("CALIFORNIA", "AG won't defend death penalty law", "NYT"),
    ("WASHINGTON", "Judge blocks ban on trans athletes", "NYT"),
    ("NFL", "Chiefs 17, Rams 10; Kansas City now 9-3", "Sports rundown"),
]

# Regions actually printed (10): North America, South America, Europe, UK,
# Middle East, East Asia, Southeast Asia, Oceania, Africa, Caribbean.
# Fields actually printed (20): war/conflict, politics, elections, markets,
# crypto, jobs/economy, climate, energy, tech/AI, cybersecurity, courts/law,
# immigration, diplomacy, humanitarian, health, culture, trade, crime,
# science/space, sport.
N_STORIES = len(LEADS) + len(ITEMS)   # 46
N_REGIONS = 10
N_FIELDS = 20

# --- Layout -----------------------------------------------------------------
MARGIN = 32            # side margin inside the border
COL_W = 468            # short-item column width
COL_X = [MARGIN, MARGIN + COL_W + 24]   # 32 and 524
ROW_H = 32             # fixed height per short-item row (2 lines of 15px)
ITEMS_Y0 = 254         # top of the short-items grid
FOOTER_Y = 962         # top of the footer panel


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap_mixed(draw, kicker, headline, source, max_w):
    """Wrap one short item into at most 2 lines.

    Line 1: bold kicker + ' — ' + headline words that fit.
    Line 2: remaining headline words + ' · source, 4 Dec'.
    Returns (line1_segments, line2_segments) where each segment is
    (text, font, fill). Shortens the headline with an ellipsis if needed.
    """
    fb, fr, fs = F_BOLD(15), F_REG(15), F_SRC(13)
    head = headline
    while True:
        words = head.split()
        # Greedy wrap of kicker + headline across the two lines.
        line1_words, line2_words = [], []
        cur_w = text_w(draw, kicker + " — ", fb)
        line1_full = False
        for w_ in words:
            ww = text_w(draw, w_ + " ", fr)
            if not line1_full and cur_w + ww <= max_w:
                line1_words.append(w_)
                cur_w += ww
            else:
                line1_full = True
                line2_words.append(w_)
        src = " · " + source + ", 4 Dec"
        line2 = " ".join(line2_words)
        # Line 2 must fit headline remainder + source tag.
        if (text_w(draw, line2, fr) + text_w(draw, src, fs) <= max_w
                or len(words) <= 2):
            break
        # Too long: drop the last headline word and retry.
        head = " ".join(words[:-1]) + " …"
    line1 = [(kicker + " — ", fb, INK)]
    if line1_words:
        line1.append((" ".join(line1_words), fr, INK))
    line2_segs = []
    if line2_words:
        line2_segs.append((" ".join(line2_words), fr, INK))
    line2_segs.append((src, fs, GREY))
    return line1, line2_segs


def draw_segments(draw, x, y, segments):
    """Draw (text, font, fill) segments left-to-right on one baseline."""
    for text, f, fill in segments:
        draw.text((x, y), text, font=f, fill=fill)
        x += text_w(draw, text, f)
    return x


def draw_item(draw, x, y, kicker, headline, source):
    line1, line2 = wrap_mixed(draw, kicker, headline, source, COL_W)
    draw_segments(draw, x, y, line1)
    draw_segments(draw, x, y + 16, line2)


def draw_masthead(draw):
    # Title
    f_title = F_SERIF(52)
    title = "THE WORLD"
    tw = text_w(draw, title, f_title)
    draw.text(((W - tw) / 2, 18), title, font=f_title, fill=INK)
    # Date line
    f_date = F_BOLD(19)
    date = "Friday 4 December 2026"
    dw = text_w(draw, date, f_date)
    draw.text(((W - dw) / 2, 76), date, font=f_date, fill=INK)
    # Counts line — exact numbers of what is printed on this page
    f_cnt = F_REG(15)
    counts = (f"{N_STORIES} stories · {N_REGIONS} regions · {N_FIELDS} fields"
              " — every story sourced, dated 4 Dec 2026")
    cw = text_w(draw, counts, f_cnt)
    draw.text(((W - cw) / 2, 100), counts, font=f_cnt, fill=INK)
    draw.line([(MARGIN, 122), (W - MARGIN, 122)], fill=RULE, width=2)


def wrap_lead(draw, headline, max_w):
    """Wrap a lead headline (bold 17px) into at most 2 lines."""
    words = headline.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(draw, trial, F_BOLD(17)) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines[:2]


def draw_leads(draw):
    box_w, box_h, gap = 312, 118, 12
    y0 = 130
    for i, (kicker, number, headline, source) in enumerate(LEADS):
        x0 = MARGIN + i * (box_w + gap)
        draw.rectangle([x0, y0, x0 + box_w, y0 + box_h], outline=INK, width=2)
        # Kicker
        draw.text((x0 + 10, y0 + 7), kicker, font=F_BOLD(13), fill=GREY)
        # Big concrete number
        draw.text((x0 + 10, y0 + 24), number, font=F_BOLD(32), fill=INK)
        # Headline, 2 lines max
        lines = wrap_lead(draw, headline, box_w - 20)
        ly = y0 + 62
        for ln in lines:
            draw.text((x0 + 10, ly), ln, font=F_BOLD(17), fill=INK)
            ly += 19
        # Source tag
        draw.text((x0 + 10, y0 + 100), source, font=F_SRC(11), fill=GREY)


def draw_items(draw):
    # 43 items: 22 in column 1, 21 in column 2.
    col1 = ITEMS[:22]
    col2 = ITEMS[22:]
    for j, item in enumerate(col1):
        draw_item(draw, COL_X[0], ITEMS_Y0 + j * ROW_H, *item)
    for j, item in enumerate(col2):
        draw_item(draw, COL_X[1], ITEMS_Y0 + j * ROW_H, *item)


def draw_footer(draw):
    draw.line([(MARGIN, FOOTER_Y - 6), (W - MARGIN, FOOTER_Y - 6)],
              fill=RULE, width=1)
    f_check = F_REG(12)
    check = ("Checked 5 Dec 2026 — every story first reported 4 Dec 2026; "
             "US Friday session figures as of 15:00 GMT; Asia figures are "
             "final closes.")
    cw = text_w(draw, check, f_check)
    draw.text(((W - cw) / 2, FOOTER_Y), check, font=f_check, fill=INK)
    f_src = F_REG(11)
    sources = ("Sources: Reuters · AP · BBC · Bloomberg · BLS · SCMP · "
               "Euronews · Politico · Axios · NYT · WSJ · The Hill · AFP · "
               "Arab News · ProPublica · Paris Times")
    sw = text_w(draw, sources, f_src)
    draw.text(((W - sw) / 2, FOOTER_Y + 18), sources, font=f_src, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([5, 5, W - 6, H - 6], outline=INK, width=3)
    draw_masthead(draw)
    draw_leads(draw)
    draw_items(draw)
    draw_footer(draw)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    # 300px-wide downscale for the legibility check.
    small = img.resize((300, 300), Image.LANCZOS)
    small.save("/tmp/news-dec4-300.png", "PNG")
    print(f"wrote {out} ({W}x{H}, {os.path.getsize(out)} bytes); "
          f"{N_STORIES} stories, {N_REGIONS} regions, {N_FIELDS} fields")


if __name__ == "__main__":
    main()
