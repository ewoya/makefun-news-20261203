"""Thursday 3 December 2026 — the world's news on one page (v2, 44 stories).

Every item comes from reporting first published on 2-3 December 2026 by Reuters,
AP, AFP, Al Jazeera, BBC, Bloomberg, CNBC, KCNA via Yonhap, Anadolu, Taipei Times,
The Straits Times, The Financial Express, Euronews, OHCHR, HRW, El Pais, The
Guardian, ABC Australia, Berkshire Hathaway. Nothing is copied from another entry.

Pure vector geometry with Pillow: no network, fixed fonts, byte-identical runs.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = Path(__file__).parent / 'repo' / 'entry.png'

SANS = '/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf'
SANS_B = '/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
SERIF = '/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf'
SERIF_B = '/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'
SERIF_I = '/usr/share/fonts/opentype/urw-base35/NimbusRoman-Italic.otf'

PAPER = '#f9f5ec'
INK = '#141d24'
BODY = '#2c3a43'
MUTED = '#5b686b'
RED = '#a23129'
BLUE = '#1f4e68'
GOLD = '#a8792a'
TEAL = '#2c6159'
TINT_A = '#efe6d2'
TINT_B = '#e6ebe4'
TINT_C = '#eee3e1'
HAIR = '#d3cab4'

im = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(im)

BOXES = []
REC = True


def _text(xy, text, *a, **k):
    font = k.get('font')
    if REC and font is not None and text:
        x, y = xy[0], xy[1]
        BOXES.append((x, y, x + d.textlength(text, font=font), y + font.size, text))
    return _orig_text(xy, text, *a, **k)


_orig_text = d.text
d.text = _text
_fonts = {}


def f(size, face=SANS):
    key = (size, face)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(face, int(round(size)))
    return _fonts[key]


def tw(text, face):
    return d.textlength(text, font=face)


def wrap(text, face, width):
    rows, row = [], ''
    for word in text.split():
        test = word if not row else row + ' ' + word
        if tw(test, face) <= width:
            row = test
        else:
            if row:
                rows.append(row)
            row = word
    if row:
        rows.append(row)
    return rows


def body(text, x, y, width, size=8.4, leading=None, color=BODY, face=SANS, maxrows=99):
    font = f(size, face)
    rows = wrap(text, font, width)
    assert len(rows) <= maxrows, ('too many rows', len(rows), maxrows, text)
    step = leading or size * 1.24
    for i, row in enumerate(rows):
        d.text((x, y + i * step), row, font=font, fill=color)
    return y + (len(rows) - 1) * step + size


def caps(text, x, y, size=8.0, color=MUTED, face=SANS_B, track=1.0):
    global REC
    font = f(size, face)
    cx = x
    REC = False
    for ch in text:
        d.text((cx, y), ch, font=font, fill=color)
        cx += tw(ch, font) + track
    REC = True
    BOXES.append((x, y, cx - track, y + font.size, text))
    return cx


def rule(x0, y, x1, color=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def vline(x, y0, y1, color=INK, width=1):
    d.line([(x, y0), (x, y1)], fill=color, width=width)


STATUS_COLOR = {'OFFICIAL': INK, 'REPORTED': BLUE, 'CLAIM': RED}
CLASS_COLOR = {'WAR': RED, 'POLITICS': BLUE, 'ECONOMY': GOLD, 'CLIMATE': TEAL,
               'WORLD': INK, 'SCIENCE': TEAL, 'SPORT': GOLD, 'CULTURE': BLUE,
               'BUSINESS': GOLD, 'TECH': BLUE, 'JUSTICE': INK}


def tag(text, x, y, fill=RED, fg=PAPER, size=8.2):
    font = f(size, SANS_B)
    w = tw(text, font) + 9
    h = size + 5.6
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.text((x + 4.6, y + 2.2), text, font=font, fill=fg)
    return x + w


def pill(status, x, y, size=6.8):
    return tag(status, x, y, fill=STATUS_COLOR[status], size=size)


# ------------------------------------------------------------------ data
LEADS = [
    dict(x=26, place='KYIV', tag='UKRAINE', status='REPORTED', cls='WAR', region='EUROPE',
         head=['17 killed as Russian missiles', 'damage Kyiv\u2019s opera house'],
         dek='The German embassy was hit too. A strike on Kharkiv\u2019s bus station killed six, and '
             'Russia says it downed 852 Ukrainian drones overnight.',
         src='REUTERS \u00b7 AP \u00b7 AL JAZEERA'),
    dict(x=358, place='STRAIT OF HORMUZ', tag='HORMUZ', status='CLAIM', cls='ENERGY', region='MIDDLE EAST',
         head=['Three tankers hit mines;', 'Brent settles at $94.79'],
         dek='Iran\u2019s Revolutionary Guards say the ships struck mines leaving the strait. Crude rose '
             'about 5%. Tehran threatens Gulf refineries if it is bombed.',
         src='REUTERS \u00b7 CNBC \u00b7 BLOOMBERG'),
    dict(x=690, place='BEIJING', tag='KIM IN CHINA', status='OFFICIAL', cls='DIPLOMACY', region='EAST ASIA',
         head=['Kim ends his first state visit', 'to China after two days with Xi'],
         dek='They met twice at Zhongnanhai. He toured Tianjin and left by train. Rubio says Trump is in '
             'no hurry to meet him.',
         src='KCNA VIA YONHAP \u00b7 REUTERS'),
]

CARDS = [
    dict(x=0, row=0, place='KHARTOUM', status='OFFICIAL', cls='POLITICS', region='AFRICA', icon='table4',
         head='The UAE walks out of the Sudan peace Quartet',
         dek='Abu Dhabi quit at once; the US, Saudi Arabia and Egypt press army and RSF for a truce.'),
    dict(x=1, row=0, place='GAZA', status='REPORTED', cls='CLIMATE', region='MIDDLE EAST', icon='tent',
         head='A winter storm floods 20,000 tents',
         dek='Two camps are under water and medics fear meningitis; fuel for 15 clinics is short.'),
    dict(x=2, row=0, place='WASHINGTON', status='OFFICIAL', cls='JUSTICE', region='N. AMERICA', icon='files',
         head='Congress votes to force out more Epstein files',
         dek='The House passed it 419-4, the Senate by unanimous consent. It now goes to Trump.'),
    dict(x=3, row=0, place='NEW DELHI', status='OFFICIAL', cls='POLITICS', region='S. ASIA', icon='seats',
         head='India\u2019s lower house votes to grow to 850 seats',
         dek='It passed 363-166 and reserves 33% of seats for women. The upper house must agree.'),
    dict(x=4, row=0, place='NEW YORK', status='REPORTED', cls='BUSINESS', region='N. AMERICA', icon='chart',
         head='Markets brace for a Fed rate rise on 8-9 December',
         dek='Nasdaq fell 0.6%, the 10-year closed at 5.06% and the yen slid past 160 per dollar.'),
    dict(x=0, row=1, place='SANTA CLARA', status='OFFICIAL', cls='TECH', region='N. AMERICA', icon='chip',
         head='Nvidia\u2019s Huang admits its chips reached China',
         dek='He conceded it under oath and shares fell 3.2%. The DOJ says he is not a target.'),
    dict(x=1, row=1, place='OMAHA', status='OFFICIAL', cls='BUSINESS', region='N. AMERICA', icon='hat',
         head='Tributes pour in for Warren Buffett, dead at 96',
         dek='The Berkshire chairman emeritus led it for 60 years. Obama and Clinton led the tributes.'),
    dict(x=2, row=1, place='GENEVA', status='OFFICIAL', cls='JUSTICE', region='MIDDLE EAST', icon='rubble',
         head='UN report charges war crimes in Lebanon',
         dek='It finds 200,000 displaced from the south and says 40% of Beirut\u2019s dead were women and children.'),
    dict(x=3, row=1, place='NOUAKCHOTT', status='REPORTED', cls='WORLD', region='AFRICA', icon='boat',
         head='224 feared dead as a migrant boat sinks',
         dek='395 people left Bargny for the Canary Islands; about 171 were rescued off Mauritania.'),
    dict(x=4, row=1, place='MADRID', status='REPORTED', cls='POLITICS', region='EUROPE', icon='podium',
         head='Feij\u00f3o vows to govern for all Spaniards',
         dek='He did not mention Vox, whose support he needs. The Cortes is seated on 23 December.'),
]

BRIEFS = [
    # column 1 - Asia and the Middle East
    ('PAKISTAN', 'WAR', 'S. ASIA', 'A roadside bomb kills four, three of them schoolchildren, in Bannu.'),
    ('ISLAMABAD', 'POLITICS', 'S. ASIA', 'The army\u2019s plan to split the provinces hinges on jailed Imran Khan.'),
    ('SYRIA', 'POLITICS', 'MIDDLE EAST', 'Trump rules Syria eligible for US military aid as ties normalise.'),
    ('WEST BANK', 'WORLD', 'MIDDLE EAST', 'The Vatican and King Charles condemn settler arson at churches.'),
    ('JAKARTA', 'WORLD', 'S.E. ASIA', 'Riots tied to Papua separatism kill seven, among them a policeman.'),
    ('KUALA LUMPUR', 'WORLD', 'S.E. ASIA', '22 held, nine of them air-force staff, over a $37.5m drug ring.'),
    ('SEOUL', 'ECONOMY', 'EAST ASIA', 'A record 825 trillion won budget passes, cutting bond sales by 5tn.'),
    ('SEOUL', 'WORLD', 'EAST ASIA', 'A fire in a basement smoking room hits Yeouido\u2019s 53-storey Park1 Tower.'),
    ('BEIJING', 'ECONOMY', 'EAST ASIA', 'New outbound-investment rules bite; Li Qiang says 2026 targets will be met.'),
    ('TOKYO', 'ECONOMY', 'EAST ASIA', 'A new law subsidises crude bought outside Hormuz to spread import risk.'),
    # column 2 - Europe and Africa
    ('MOSCOW', 'WORLD', 'EUROPE', 'Russia holds a Japanese reporter, Yuki Imai, denying he was a journalist.'),
    ('LONDON', 'WAR', 'EUROPE', 'Police arrest two on suspicion of helping Iranian intelligence.'),
    ('BERN', 'CLIMATE', 'EUROPE', 'A shrinking glacier gives up a man\u2019s body after more than 70 years.'),
    ('ROME', 'CULTURE', 'EUROPE', 'Netflix appeals an order to pay EUR 420,000 for mocking Michelangelo\u2019s David.'),
    ('MANCHESTER', 'SPORT', 'EUROPE', 'Haaland\u2019s 100th home goal beats Leeds 2-0; Liverpool win 2-1.'),
    ('BISSAU', 'POLITICS', 'AFRICA', 'The junta postpones elections again; the African Union objects.'),
    ('YAOUNDE', 'WORLD', 'AFRICA', 'The UN migration agency ends help for US deportees after five flights.'),
    ('BUNIA', 'SCIENCE', 'AFRICA', 'The first vaccine for the Bundibugyo Ebola strain enters trials; 6,000 dead.'),
    ('ABUJA', 'WORLD', 'AFRICA', 'The NUJ demands the release of two detained journalists.'),
    ('UNITED NATIONS', 'POLITICS', 'AFRICA', 'Liberia takes the Security Council chair; Boakai leads a debate.'),
    ('UNITED NATIONS', 'POLITICS', 'WORLD', 'Guterres calls the US attack on Iran a \u201cclear miscalculation\u201d.'),
    # column 3 - the Americas, Oceania and the world
    ('ASUNCION', 'POLITICS', 'LATIN AMERICA', 'Ex-first lady Leticia Ocampos and Santiago Pe\u00f1a are charged.'),
    ('MONTEVIDEO', 'ECONOMY', 'LATIN AMERICA', 'Mercosur meets as Brazil resists solo deals and talks to Canada alone.'),
    ('AUGUSTA', 'ECONOMY', 'N. AMERICA', 'Google plans a $17bn data-centre campus in Georgia.'),
    ('NEW YORK', 'BUSINESS', 'N. AMERICA', 'Business Insider cuts a quarter of its staff, its second cut this year.'),
    ('DETROIT', 'WORLD', 'N. AMERICA', 'Ford recalls nearly 800,000 SUVs over carbon monoxide; two deaths are linked.'),
    ('WASHINGTON', 'WORLD', 'N. AMERICA', 'L3Harris refuses to hand over logs from the ground stop that cut 18,000 flights.'),
    ('LOS ANGELES', 'CLIMATE', 'N. AMERICA', 'A stalled storm drops 23cm of rain on Ventura County; one driver is missing.'),
    ('VANDENBERG', 'SCIENCE', 'N. AMERICA', 'SpaceX flies NROL-132; China\u2019s Kuaizhou 11 lifts off from Jiuquan.'),
    ('WASHINGTON', 'SCIENCE', 'N. AMERICA', 'Sanders calls AI a national emergency and asks Congress to pause.'),
    ('SYDNEY', 'CLIMATE', 'OCEANIA', 'A heatwave greets Australia\u2019s first week of summer.'),
]

BRIEF_COLS = [10, 11, 10]
BRIEF_HEAD = ['ASIA & THE MIDDLE EAST \u2014 %d', 'EUROPE & AFRICA \u2014 %d', 'THE AMERICAS, OCEANIA & THE WORLD \u2014 %d']
assert sum(BRIEF_COLS) == len(BRIEFS), (sum(BRIEF_COLS), len(BRIEFS))

DATE_CHECK = [
    ('US midterm elections', '3 November'),
    ('COP31 closes in Antalya', '22 November'),
    ('Magnitude 5.0 quake off Los Angeles', '28 November'),
    ('Spain votes, PP wins', '29 November'),
    ('Taiwan holds local elections', '29 November'),
    ('US ground stop cancels 18,000 flights', '9 November'),
]

FIGURES = [
    ('224', 'FEARED DEAD AFTER A BOAT LEFT SENEGAL FOR THE CANARY ISLANDS'),
    ('$94.79', 'BRENT A BARREL AFTER MINES HIT THREE TANKERS OFF HORMUZ'),
    ('$5.06', 'THE US 10-YEAR YIELD ON THE EVE OF A LIKELY FED RATE RISE'),
]

REGION_ORDER = ['EUROPE', 'MIDDLE EAST', 'EAST ASIA', 'S. ASIA', 'S.E. ASIA',
                'AFRICA', 'N. AMERICA', 'LATIN AMERICA', 'OCEANIA', 'WORLD']

ALL = [dict(region=c['region']) for c in LEADS] + [dict(region=c['region']) for c in CARDS] + \
      [dict(region=b[2]) for b in BRIEFS]
STORY_N = len(ALL)
CENSUS = [(r, sum(1 for s in ALL if s['region'] == r)) for r in REGION_ORDER]
FIELDS = sorted({c['cls'] for c in LEADS} | {c['cls'] for c in CARDS} | {b[1] for b in BRIEFS})
assert sum(n for _, n in CENSUS) == STORY_N, (sum(n for _, n in CENSUS), STORY_N)

# ------------------------------------------------------------------ masthead
rule(26, 14, 998, width=2)
caps('THE WORLD IN ONE DAY', 26, 19, 8.6, color=RED, track=1.7)
caps('%d STORIES  \u00b7  %d BEATS  \u00b7  DRAWN, NOT PHOTOGRAPHED' % (STORY_N, len(FIELDS)), 700, 19, 7.6)

d.text((22, 28), '3 DECEMBER 2026', font=f(58, SERIF_B), fill=INK)
caps('THURSDAY', 30, 92, 14.0, color=RED, track=3.2)
caps('FIRST REPORTED 2\u20133 DEC  \u00b7  TIMES UTC', 176, 96, 7.6)

deck_font = f(9.4, SERIF)
deck = ('Kim ends his first state visit to China; a winter storm floods 20,000 tents in Gaza; '
        'mines hit three tankers off Hormuz and 17 die in Russian strikes on Kyiv.')
dy = 112
for row in wrap(deck, deck_font, 968):
    d.text((26, dy), row, font=deck_font, fill=INK)
    dy += 11.6

census_text = '  \u00b7  '.join('%s %d' % (r, n) for r, n in CENSUS if n)
caps(census_text, 26, dy + 1, 6.9, color=MUTED, track=0.6)
rule(26, dy + 13, 998, color=HAIR)
TOP = dy + 19

# ------------------------------------------------------------------ icons
def panel(x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)


def icon_drone(x, y, s):
    panel(x, y, s, s, '#1f2b34')
    k = s / 88.0
    def P(v):
        return v * k
    # night skyline with a domed opera house
    d.rectangle([x + P(4), y + P(60), x + P(24), y + P(84)], fill='#46555f')
    d.rectangle([x + P(52), y + P(56), x + P(70), y + P(84)], fill='#46555f')
    d.rectangle([x + P(70), y + P(66), x + P(84), y + P(84)], fill='#3b4952')
    d.ellipse([x + P(24), y + P(52), x + P(52), y + P(74)], fill='#54646e')
    d.rectangle([x + P(24), y + P(62), x + P(52), y + P(84)], fill='#54646e')
    d.line([(x + P(38), y + P(52)), (x + P(38), y + P(44))], fill='#54646e', width=2)
    for i in range(3):
        d.rectangle([x + P(28 + i * 7), y + P(66), x + P(32 + i * 7), y + P(72)], fill='#f0c46a')
    for i in range(2):
        d.rectangle([x + P(8 + i * 7), y + P(64), x + P(12 + i * 7), y + P(70)], fill='#f0c46a')
    # explosion at the dome
    for ang in range(0, 360, 30):
        r = P(12 if ang % 60 == 0 else 6)
        d.line([(x + P(38), y + P(44)),
                (x + P(38) + r * math.cos(math.radians(ang)), y + P(44) + r * math.sin(math.radians(ang)))],
               fill='#e0662c', width=2)
    d.ellipse([x + P(31), y + P(37), x + P(45), y + P(51)], fill='#f4a13c')
    # drone crossing the top right
    d.rectangle([x + P(58), y + P(12), x + P(78), y + P(19)], fill=PAPER)
    d.line([(x + P(56), y + P(8)), (x + P(80), y + P(8))], fill=PAPER, width=2)
    for bx in (P(57), P(77)):
        d.line([(x + bx, y + P(8)), (x + bx, y + P(19))], fill=PAPER, width=2)
    for i in range(3):
        d.ellipse([x + P(46 + i * 8), y + P(22 + i * 5), x + P(58 + i * 8), y + P(31 + i * 5)], fill='#6c7b83')


def icon_tanker(x, y, s):
    panel(x, y, s, s, '#e3ebe8')
    k = s / 88.0
    P = lambda v: v * k
    d.rectangle([x, y + P(58), x + s, y + s], fill='#c9d8d4')
    d.polygon([(x + P(4), y + P(50)), (x + P(80), y + P(54)), (x + P(70), y + P(70)), (x + P(14), y + P(66))], fill=INK)
    d.rectangle([x + P(64), y + P(34), x + P(80), y + P(54)], fill=INK)
    d.line([(x + P(8), y + P(57)), (x + P(72), y + P(61))], fill='#b03028', width=2)
    for fx, fy, r in ((28, 44, 7), (36, 40, 9), (44, 45, 6)):
        d.ellipse([x + P(fx - r), y + P(fy - r), x + P(fx + r), y + P(fy + r)], fill=GOLD)
    for i in range(4):
        d.ellipse([x + P(30 + i * 6), y + P(20 - i * 2), x + P(48 + i * 6), y + P(30 - i * 2)], fill='#b9b5a7')
    d.ellipse([x + P(14), y + P(74), x + P(26), y + P(86)], fill='#4b5a5c')
    for ang in range(0, 360, 45):
        d.line([(x + P(20), y + P(80)),
                (x + P(20) + P(9) * math.cos(math.radians(ang)), y + P(80) + P(9) * math.sin(math.radians(ang)))],
               fill=RED, width=1)


def icon_summit(x, y, s):
    panel(x, y, s, s, TINT_A)
    k = s / 88.0
    P = lambda v: v * k
    d.line([(x + P(26), y + P(18)), (x + P(26), y + P(62))], fill=INK, width=2)
    d.line([(x + P(62), y + P(18)), (x + P(62), y + P(62))], fill=INK, width=2)
    d.rectangle([x + P(26), y + P(18), x + P(46), y + P(33)], fill=RED)
    d.rectangle([x + P(62), y + P(18), x + P(82), y + P(33)], fill='#b3302c')
    for i in range(3):
        d.ellipse([x + P(65 + i * 5), y + P(23), x + P(68 + i * 5), y + P(26)], fill=GOLD)
    d.rectangle([x + P(10), y + P(58), x + P(78), y + P(64)], fill=INK)
    for cx in (P(28), P(60)):
        d.ellipse([x + cx - P(5), y + P(42), x + cx + P(5), y + P(52)], fill=INK)
        d.polygon([(x + cx - P(8), y + P(58)), (x + cx + P(8), y + P(58)),
                   (x + cx + P(6), y + P(52)), (x + cx - P(6), y + P(52))], fill=INK)
    # the handshake over the table
    d.line([(x + P(33), y + P(50)), (x + P(42), y + P(46))], fill=INK, width=3)
    d.line([(x + P(55), y + P(50)), (x + P(46), y + P(46))], fill=INK, width=3)
    d.rectangle([x + P(42), y + P(44), x + P(46), y + P(48)], fill=RED)


def icon_table4(x, y, s):
    panel(x, y, s, s, TINT_B)
    k = s / 78.0
    P = lambda v: v * k
    d.ellipse([x + P(16), y + P(26), x + P(62), y + P(62)], fill='#cdc6b2', outline=INK)
    for cx, cy, empty in ((8, 34, False), (62, 34, True), (24, 10, False), (44, 10, False)):
        if empty:
            for a in range(0, 12, 4):
                d.arc([x + P(cx), y + P(cy), x + P(cx + 12), y + P(cy + 14)], a * 30, a * 30 + 18, fill=RED, width=1)
        else:
            d.rectangle([x + P(cx), y + P(cy), x + P(cx + 12), y + P(cy + 14)], fill=INK)


def icon_tent(x, y, s):
    panel(x, y, s, s, '#e4ecec')
    k = s / 78.0
    P = lambda v: v * k
    for tx in (4, 30, 56):
        d.polygon([(x + P(tx), y + P(62)), (x + P(tx + 15), y + P(40)), (x + P(tx + 30), y + P(62))],
                  fill='#d8d0bd', outline=INK)
    d.rectangle([x, y + P(62), x + s, y + P(70)], fill='#8fa9a5')
    for i in range(5):
        d.line([(x + P(6 + i * 14), y + P(8)), (x + P(2 + i * 14), y + P(26))], fill=BLUE, width=1)
        d.line([(x + P(12 + i * 14), y + P(14)), (x + P(8 + i * 14), y + P(32))], fill=BLUE, width=1)


def icon_files(x, y, s):
    panel(x, y, s, s, TINT_A)
    k = s / 78.0
    P = lambda v: v * k
    for i in range(3):
        d.rectangle([x + P(8 + i * 2), y + P(40 - i * 8), x + P(58 + i * 2), y + P(56 - i * 8)],
                    fill='#ded6c1', outline=INK)
    d.rectangle([x + P(14), y + P(12), x + P(64), y + P(42)], fill=PAPER, outline=INK)
    for i in range(4):
        d.line([(x + P(19), y + P(19 + i * 6)), (x + P(58 - i * 4), y + P(19 + i * 6))], fill=MUTED, width=1)
    d.ellipse([x + P(42), y + P(34), x + P(64), y + P(56)], outline=RED, width=2)
    d.line([(x + P(60), y + P(52)), (x + P(70), y + P(62))], fill=RED, width=2)


def icon_seats(x, y, s):
    panel(x, y, s, s, TINT_B)
    k = s / 78.0
    P = lambda v: v * k
    cx, cy = x + s / 2, y + P(62)
    for i in range(19):
        ang = math.radians(180 + i * 10)
        px = cx + P(30) * math.cos(ang)
        py = cy + P(26) * math.sin(ang)
        d.ellipse([px - P(3), py - P(3), px + P(3), py + P(3)], fill=RED if i % 3 == 0 else INK)
    d.text((x + P(27), y + P(38)), '850', font=f(P(11), SERIF_B), fill=BLUE)


def icon_chart(x, y, s):
    panel(x, y, s, s, TINT_A)
    k = s / 78.0
    P = lambda v: v * k
    d.line([(x + P(10), y + P(12)), (x + P(10), y + P(64))], fill=INK, width=1)
    d.line([(x + P(10), y + P(64)), (x + P(70), y + P(64))], fill=INK, width=1)
    pts = [(10, 56), (20, 50), (30, 54), (40, 40), (50, 44), (60, 26), (70, 20)]
    d.line([(x + P(u), y + P(v)) for u, v in pts], fill=RED, width=2)
    d.text((x + P(30), y + P(4)), 'RATES UP', font=f(P(7.6), SANS_B), fill=RED)


def icon_chip(x, y, s):
    panel(x, y, s, s, '#e6e9ec')
    k = s / 78.0
    P = lambda v: v * k
    d.rectangle([x + P(20), y + P(20), x + P(58), y + P(58)], fill='#3f4b52', outline=INK)
    d.rectangle([x + P(28), y + P(28), x + P(50), y + P(50)], fill='#6f8289')
    for i in range(4):
        d.line([(x + P(20 + i * 10), y + P(20)), (x + P(20 + i * 10), y + P(12))], fill=INK, width=2)
        d.line([(x + P(20 + i * 10), y + P(58)), (x + P(20 + i * 10), y + P(66))], fill=INK, width=2)
        d.line([(x + P(20), y + P(20 + i * 10)), (x + P(12), y + P(20 + i * 10))], fill=INK, width=2)
        d.line([(x + P(58), y + P(20 + i * 10)), (x + P(66), y + P(20 + i * 10))], fill=INK, width=2)
    d.line([(x + P(4), y + P(70)), (x + P(74), y + P(8))], fill=RED, width=2)


def icon_hat(x, y, s):
    panel(x, y, s, s, TINT_A)
    k = s / 78.0
    P = lambda v: v * k
    d.rectangle([x + P(22), y + P(24), x + P(56), y + P(50)], fill=INK)
    d.rectangle([x + P(16), y + P(50), x + P(62), y + P(56)], fill=INK)
    d.line([(x + P(10), y + P(66)), (x + P(68), y + P(66))], fill='#b9b2a3', width=1)
    pts = [(12, 64), (24, 60), (36, 62), (48, 52), (60, 56), (70, 44)]
    d.line([(x + P(u), y + P(v)) for u, v in pts], fill=RED, width=2)


def icon_rubble(x, y, s):
    panel(x, y, s, s, TINT_C)
    k = s / 78.0
    P = lambda v: v * k
    d.rectangle([x + P(10), y + P(20), x + P(40), y + P(62)], fill='#c9c0ae', outline=INK)
    d.rectangle([x + P(44), y + P(34), x + P(68), y + P(62)], fill='#b6ad9c', outline=INK)
    d.line([(x + P(26), y + P(20)), (x + P(30), y + P(34)), (x + P(24), y + P(46))], fill=RED, width=2)
    for i in range(4):
        d.rectangle([x + P(8 + i * 12), y + P(62), x + P(18 + i * 12), y + P(68)], fill=INK)
    d.ellipse([x + P(52), y + P(8), x + P(70), y + P(26)], fill=BLUE)
    d.text((x + P(56), y + P(12)), 'UN', font=f(P(8.4), SANS_B), fill=PAPER)


def icon_boat(x, y, s):
    panel(x, y, s, s, '#e3ebe8')
    k = s / 78.0
    P = lambda v: v * k
    d.polygon([(x + P(10), y + P(40)), (x + P(68), y + P(40)), (x + P(60), y + P(54)), (x + P(18), y + P(54))], fill=INK)
    for i in range(6):
        d.ellipse([x + P(20 + i * 7), y + P(30), x + P(25 + i * 7), y + P(40)], fill='#5d6b70')
    for i in range(3):
        d.line([(x + P(6 + i * 26), y + P(60)), (x + P(20 + i * 26), y + P(60))], fill=BLUE, width=2)
        d.line([(x + P(14 + i * 26), y + P(68)), (x + P(28 + i * 26), y + P(68))], fill=BLUE, width=1)


def icon_podium(x, y, s):
    panel(x, y, s, s, TINT_B)
    k = s / 78.0
    P = lambda v: v * k
    for i, (h, w_) in enumerate(((30, 20), (40, 20), (24, 20))):
        bx = P(8 + i * 21)
        d.rectangle([x + bx, y + P(60 - h), x + bx + P(w_), y + P(64)], fill='#c9c0ae', outline=INK)
    d.ellipse([x + P(14), y + P(20), x + P(22), y + P(28)], fill=INK)
    d.polygon([(x + P(11), y + P(34)), (x + P(25), y + P(34)), (x + P(23), y + P(28)), (x + P(13), y + P(28))], fill=INK)


ICONS = {'drone': icon_drone, 'tanker': icon_tanker, 'summit': icon_summit, 'table4': icon_table4,
         'tent': icon_tent, 'files': icon_files, 'seats': icon_seats, 'chart': icon_chart,
         'chip': icon_chip, 'hat': icon_hat, 'rubble': icon_rubble, 'boat': icon_boat, 'podium': icon_podium}

# ------------------------------------------------------------------- leads
LY = TOP
LW = 308
for i, c in enumerate(LEADS):
    icon_name = ('drone', 'tanker', 'summit')[i]
    ICONS[icon_name](c['x'], LY, 68)
    tx = c['x'] + 78
    tw_ = LW - 78
    caps(c['place'], tx, LY + 4, 7.0, INK, SANS_B, 1.1)
    pill(c['status'], tx, LY + 16, 6.6)
    yy = LY + 30
    for line in wrap(' '.join(c['head']), f(14.6, SERIF_B), tw_)[:2]:
        d.text((tx, yy), line, font=f(14.6, SERIF_B), fill=INK)
        yy += 17.0
    body(c['dek'], tx, yy + 2, tw_, 8.4, 10.2, BODY, SANS, 4)

for i, c in enumerate(LEADS):
    x = c['x']
    d.rectangle([x, LY + 74, x + 16, LY + 89], fill=INK)
    d.text((x + 4.6, LY + 76.4), str(i + 1), font=f(9.2, SANS_B), fill=PAPER)
    tag(c['tag'], x + 20, LY + 74, fill=CLASS_COLOR.get(c['cls'], INK), size=7.6)

CAP_Y = LY + 128
for i, c in enumerate(LEADS):
    x = c['x']
    rule(x, CAP_Y - 5, x + LW - 8, color=HAIR)
    caps(c['src'], x, CAP_Y, 6.9)
for vx in (346, 678):
    vline(vx, LY, CAP_Y + 8, color=HAIR)
rule(26, CAP_Y + 12, 998, width=2)

# ------------------------------------------------------------------- cards
CY = [CAP_Y + 20, CAP_Y + 20 + 118]
CW = 182
for c in CARDS:
    x = 26 + c['x'] * 196
    y = CY[c['row']]
    ICONS[c['icon']](x, y, 38)
    tx = x + 46
    tw_ = CW - 46
    nx = caps(c['place'], tx, y + 2, 6.5, INK, SANS_B, 0.9)
    pill(c['status'], nx + 4, y - 0.4, 5.9)
    yy = y + 14
    for line in wrap(c['head'], f(9.0, SERIF_B), tw_)[:2]:
        d.text((tx, yy), line, font=f(9.0, SERIF_B), fill=INK)
        yy += 10.6
    body(c['dek'], x, y + 42, CW, 6.9, 8.3, BODY, SANS, 4)
    d.rectangle([x + CW - 4, y + 96, x + CW - 3, y + 108], fill=STATUS_COLOR[c['status']])
    caps(c['status'], x, y + 98, 6.0, STATUS_COLOR[c['status']], SANS_B, 1.0)
    # a hairline closes each brief column on a tidy baseline

    if c['row'] == 0:
        rule(x, CY[1] - 8, x + CW, color=HAIR)

# ------------------------------------------------------------------ briefs
BY = CY[1] + 152
rule(26, BY - 9, 998, width=2)
caps('AND ALSO', 26, BY - 40, 7.8, color=RED, track=1.5)
caps('%d MORE STORIES ACROSS %d REGIONS' % (len(BRIEFS), len([1 for _, n in CENSUS if n])), 798, BY - 40, 6.8)

BSTEP = 25.6
STARTS = [0, BRIEF_COLS[0], BRIEF_COLS[0] + BRIEF_COLS[1]]
for col in range(3):
    hx = 26 + col * 324
    caps(BRIEF_HEAD[col] % BRIEF_COLS[col], hx + 24, BY - 28, 6.4, color=INK, track=0.9)
    rule(hx + 24, BY - 18, hx + 4 + 306, color=HAIR)
for col in range(3):
    for row in range(BRIEF_COLS[col]):
        i = STARTS[col] + row
        place, cls, region, text = BRIEFS[i]
        x = 26 + col * 324
        y = BY + row * BSTEP
        d.ellipse([x, y + 3.4, x + 4.6, y + 8], fill=CLASS_COLOR.get(cls, INK))
        d.text((x + 8, y + 0.6), '%02d' % (i + 4), font=f(6.0, SANS_B), fill=MUTED)
        d.text((x + 24, y), place, font=f(6.3, SANS_B), fill=CLASS_COLOR.get(cls, INK))
        rows = wrap(text, f(7.3, SANS), 306 - 24)[:2]
        yy = y + 8.2
        for r in rows:
            d.text((x + 24, yy), r, font=f(7.3, SANS), fill='#26343d')
            yy += 8.8

for col in range(3):
    ex = 26 + col * 324
    er = BY + BRIEF_COLS[col] * BSTEP - 6
    rule(ex, er, ex + 306, color=HAIR)

# ------------------------------------------------------------- bottom band
BB = BY + 11 * BSTEP + 6
rule(26, BB, 998)
caps('THESE ARE NOT 3 DECEMBER \u2014 CHECKED AND LEFT OUT', 26, BB + 5, 7.0, color=RED, track=1.2)
for i, (what, when) in enumerate(DATE_CHECK):
    y = BB + 20 + i * 12.4
    d.text((26, y), what, font=f(7.6, SANS), fill=MUTED)
    wlen = tw(what, f(7.6, SANS))
    d.line([(26, y + 4.4), (26 + wlen, y + 4.4)], fill=RED, width=1)
    d.text((26 + wlen + 6, y), when, font=f(6.4, SANS), fill='#8c7a5c')

caps('THE DAY IN THREE NUMBERS', 470, BB + 5, 7.0, color=INK, track=1.2)
for i, (num, label) in enumerate(FIGURES):
    x = 470
    y = BB + 20 + i * 34
    d.text((x, y), num, font=f(23, SERIF_B), fill=INK)
    body(label, x + 74, y + 3, 240, 6.8, 8.2, MUTED, SANS, 2)

# ------------------------------------------------------------------- footer
rule(26, 976, 998)
body('SOURCES  Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 BBC \u00b7 Bloomberg \u00b7 CNBC \u00b7 KCNA via Yonhap \u00b7 Anadolu \u00b7 '
     'Taipei Times \u00b7 The Straits Times \u00b7 The Financial Express \u00b7 Euronews \u00b7 OHCHR \u00b7 HRW \u00b7 El Pais \u00b7 '
     'The Guardian \u00b7 ABC \u00b7 Berkshire Hathaway', 26, 981, 720, 6.5, 7.8, MUTED, SANS, 3)
caps('COMPILED 08:50 UTC', 800, 981, 6.2, color=INK)
body('Every story here happened, or was first reported, on 2\u20133 December 2026. '
     'Drawn from the services\u2019 own words; where governments or armies differ, the claim is labelled CLAIM.',
     26, 1002, 960, 6.6, 8.0, MUTED, SERIF_I, 2)

# -------------------------------------------------------------------- audit
bad = [b for b in BOXES if b[0] < 18 or b[2] > W - 18 or b[3] > H - 4]
assert not bad, ('out of bounds', bad[:4])

overlaps = []
for i in range(len(BOXES)):
    ax0, ay0, ax1, ay1, at = BOXES[i]
    for j in range(i + 1, len(BOXES)):
        bx0, by0, bx1, by1, bt = BOXES[j]
        if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
            overlaps.append((at[:24], bt[:24], (round(ax0), round(ay0)), (round(bx0), round(by0))))
assert not overlaps, ('text collides', overlaps[:5])

print('stories', STORY_N, 'briefs', len(BRIEFS), 'fields', len(FIELDS), 'boxes', len(BOXES), 'overlaps 0')
OUT.parent.mkdir(parents=True, exist_ok=True)
im.save(OUT, format='PNG', optimize=True)
print('bytes', OUT.stat().st_size)
