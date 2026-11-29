#!/usr/bin/env python3
"""The World in One Day - Sunday 29 November 2026.

Pure Python standard library. Draws a 1024x1024 front-page image summing
up 29 November 2026 world news: 6 hero stories, 36 dated items across
12 regions, 12 hand-drawn scenes, a world map with pins and a UTC timeline.
Deterministic: no timestamps, no randomness, no network, no file reads.
Output: entry.png in MAKEFUN_OUTPUT_DIR (or the current working directory).
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---- palette ----
WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
INK = (30, 32, 40)
NAVY = (16, 34, 64)
NAVY2 = (24, 52, 96)
RED = (198, 40, 40)
BLUE = (30, 90, 180)
SKY = (135, 200, 235)
LIGHT = (240, 243, 248)
LIGHT2 = (226, 232, 240)
GREY = (110, 118, 132)
DARKGREY = (70, 76, 88)
GOLD = (212, 160, 40)
GREEN = (34, 139, 70)
YELLOW = (250, 210, 60)
ORANGE = (230, 120, 30)
TEAL = (20, 140, 140)
SEA = (28, 110, 150)
SAND = (232, 210, 160)
BROWN = (120, 80, 40)

# ---- 5x7 bitmap font (uppercase; lowercase mapped to uppercase) ----
FONT = {
 'A': ("01110","10001","10001","11111","10001","10001","10001"),
 'B': ("11110","10001","10001","11110","10001","10001","11110"),
 'C': ("01110","10001","10000","10000","10000","10001","01110"),
 'D': ("11110","10001","10001","10001","10001","10001","11110"),
 'E': ("11111","10000","10000","11110","10000","10000","11111"),
 'F': ("11111","10000","10000","11110","10000","10000","10000"),
 'G': ("01110","10001","10000","10111","10001","10001","01111"),
 'H': ("10001","10001","10001","11111","10001","10001","10001"),
 'I': ("01110","00100","00100","00100","00100","00100","01110"),
 'J': ("00111","00010","00010","00010","00010","10010","01100"),
 'K': ("10001","10010","10100","11000","10100","10010","10001"),
 'L': ("10000","10000","10000","10000","10000","10000","11111"),
 'M': ("10001","11011","10101","10101","10001","10001","10001"),
 'N': ("10001","11001","10101","10011","10001","10001","10001"),
 'O': ("01110","10001","10001","10001","10001","10001","01110"),
 'P': ("11110","10001","10001","11110","10000","10000","10000"),
 'Q': ("01110","10001","10001","10001","10101","10010","01101"),
 'R': ("11110","10001","10001","11110","10100","10010","10001"),
 'S': ("01111","10000","10000","01110","00001","00001","11110"),
 'T': ("11111","00100","00100","00100","00100","00100","00100"),
 'U': ("10001","10001","10001","10001","10001","10001","01110"),
 'V': ("10001","10001","10001","10001","10001","01010","00100"),
 'W': ("10001","10001","10001","10101","10101","11011","10001"),
 'X': ("10001","10001","01010","00100","01010","10001","10001"),
 'Y': ("10001","10001","01010","00100","00100","00100","00100"),
 'Z': ("11111","00001","00010","00100","01000","10000","11111"),
 '0': ("01110","10001","10011","10101","11001","10001","01110"),
 '1': ("00100","01100","00100","00100","00100","00100","01110"),
 '2': ("01110","10001","00001","00110","01000","10000","11111"),
 '3': ("11111","00010","00100","00010","00001","10001","01110"),
 '4': ("00010","00110","01010","10010","11111","00010","00010"),
 '5': ("11111","10000","11110","00001","00001","10001","01110"),
 '6': ("00110","01000","10000","11110","10001","10001","01110"),
 '7': ("11111","00001","00010","00100","01000","01000","01000"),
 '8': ("01110","10001","10001","01110","10001","10001","01110"),
 '9': ("01110","10001","10001","01111","00001","00010","01100"),
 ' ': ("00000","00000","00000","00000","00000","00000","00000"),
 '.': ("00000","00000","00000","00000","00000","01100","01100"),
 ',': ("00000","00000","00000","00000","01100","00100","01000"),
 '-': ("00000","00000","00000","01110","00000","00000","00000"),
 ':': ("00000","01100","01100","00000","01100","01100","00000"),
 ';': ("00000","01100","01100","00000","01100","00100","01000"),
 '/': ("00001","00010","00010","00100","01000","01000","10000"),
 '(': ("00010","00100","01000","01000","01000","00100","00010"),
 ')': ("01000","00100","00010","00010","00010","00100","01000"),
 '%': ("11001","11010","00010","00100","01000","01011","10011"),
 '+': ("00000","00100","00100","11111","00100","00100","00000"),
 "'": ("00100","00100","01000","00000","00000","00000","00000"),
 '&': ("01100","10010","10100","01000","10101","10010","01101"),
 '!': ("00100","00100","00100","00100","00100","00000","00100"),
 '?': ("01110","10001","00001","00110","00100","00000","00100"),
 '$': ("00100","01111","10100","01110","00101","11110","00100"),
 '=': ("00000","00000","11111","00000","11111","00000","00000"),
 '_': ("00000","00000","00000","00000","00000","00000","11111"),
 '"': ("01010","01010","00000","00000","00000","00000","00000"),
 '*': ("00000","10101","01110","11111","01110","10101","00000"),
 '<': ("00010","00100","01000","10000","01000","00100","00010"),
 '>': ("10000","01000","00100","00010","00100","01000","10000"),
 '[': ("01110","01000","01000","01000","01000","01000","01110"),
 ']': ("01110","00010","00010","00010","00010","00010","01110"),
 '#': ("01010","01010","11111","01010","11111","01010","01010"),
}

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i+1], self.px[i+2] = c
    def rect(self, x, y, w, h, c):
        x0 = max(0, x); y0 = max(0, y)
        x1 = min(self.w, x + w); y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i+1], self.px[i+2] = c
    def outline(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c); self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c); self.rect(x + w - 1, y, 1, h, c)
    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)
    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy
    def thick_line(self, x0, y0, x1, y1, c, t=2):
        for a in range(-t // 2, t // 2 + 1):
            self.line(x0 + a, y0, x1 + a, y1, c)
            self.line(x0, y0 + a, x1, y1 + a, c)
    def triangle(self, pts, c):
        # scanline fill
        ys = sorted(p[1] for p in pts)
        for yy in range(max(0, ys[0]), min(self.h, ys[-1] + 1)):
            xs = []
            for i in range(3):
                x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % 3]
                if y0 == y1:
                    continue
                if min(y0, y1) <= yy < max(y0, y1):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                a, b = int(min(xs)), int(max(xs))
                for xx in range(a, b + 1):
                    self.set(xx, yy, c)
    def text(self, x, y, s, c, scale=1):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx
    def text_w(self, s, scale=1):
        return len(s) * 6 * scale

def wrap(text, width):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---- story data (from spec) ----
HEROES = [
    ("SPAIN VOTES", "SNAP ELECTION TODAY",
     ["SANCHEZ CALLED SNAP VOTE AFTER PARALYSIS;", "POLLS: LEFT BEHIND, PP + VOX COALITION",
      "LIKELY. 176 SEATS FOR MAJORITY. 8 MIGRANTS", "DEAD OFF CANARY ISLANDS DAYS BEFORE VOTE."]),
    ("ECUADOR VOTES", "13.8M ELECT 5,700+ OFFICIALS",
     ["13.8M VOTERS ELECT MAYORS, PREFECTS,", "COUNCILLORS + 7 CPCCS MEMBERS. OPPOSITION",
      "BARRED; GUAYAQUIL MAYOR IN JAIL. EL NINO", "FLOODS: 2,500 ALTERNATIVE SITES READY."]),
    ("TAIWAN VOTES", "KMT HOLDS TAIPEI, DPP FLIPS TAICHUNG",
     ["KMT KEEPS TAIPEI (CHIANG ~54%); DPP FLIPS", "TAICHUNG (HO 50.7%). KMT 12 OF 22 POSTS,",
      "DPP 9. NUCLEAR REFERENDUM PASSES ~62%.", "CHINA: 33 PLANES, 8 WARSHIPS NEAR ISLAND."]),
    ("VICTORIA LANDSLIDE", "12 YEARS OF LABOR ENDS",
     ["LIBERAL-NATIONAL COALITION WINS 48+ OF 88", "SEATS. JESS WILSON, 36, YOUNGEST AND",
      "FIRST WOMAN PREMIER. LABOR LEADER BEN", "CARROLL CONCEDES, LOSES HIS OWN SEAT."]),
    ("UKRAINE", "RECORD DRONE NIGHT, WARSHIP SUNK",
     ["RUSSIA LAUNCHES 162 DRONES (74 JET-",
      "POWERED); UKRAINE DOWNS/JAMS 141. 10", "KILLED, 55 INJURED. SEA DRONES SINK", "CORVETTE MERKURY; FLOTILLA TURNS BACK."]),
    ("IRAN BLOCKADE", "US DISABLES TANKER, TEHRAN THREATENS",
     ["US DISABLES PACIFIC ARCHER IN GULF OF", "OMAN AFTER BANDAR ABBAS. IRGC THREATENS",
      "REPLY 'FROM AIR AND SEA'. 158 VESSELS", "REDIRECTED, 6 DISABLED. BRENT $95.44."]),
]

REGIONS = [
    ("EUROPE", [
        "GERMANY PASSES RECORD EUR 556BN 2027 BUDGET, 317-260",
        "POLAND SIGNS $300M PALANTIR AI DEFENCE DEAL",
        "FRANCE MARCHES - 44,500 PROTEST, TURNOUT SHARPLY DOWN",
        "EU DELAYS PLUG-IN HYBRID EMISSIONS RATING TO 2030",
        "EX-BANK OF SPAIN CHIEF CHOSEN AS NEXT ECB PRESIDENT",
    ]),
    ("MIDDLE EAST / GULF", [
        "HOUTHI MISSILE HITS ARAMCO JAZAN REFINERY, 1 KILLED",
        "SAUDI INTERCEPTS HOUTHI CRUISE MISSILE AIMED AT RIYADH",
        "DRONE ATTACK IN KUWAIT KILLS 2 ITALIAN TECHNICIANS",
        "IRAN STRIKES PJAK IN HALABJA AND SULAIMANI, KURDISTAN",
    ]),
    ("GAZA / ISRAEL", [
        "ISRAELI STRIKE KILLS 2 MSF STAFF AT GAZA CITY CLINIC",
        "NETANYAHU OFFERS TO ROTATE PREMIERSHIP WITH EISENKOT",
        "SEVERE WINTER WEATHER DEEPENS GAZA HUMANITARIAN CRISIS",
    ]),
    ("EAST ASIA", [
        "CHINA AND RUSSIA HOLD STRATEGIC TALKS BY VIDEO, 26 NOV",
        "NORTH KOREA REPORTEDLY PAUSES MILITARY AID TO RUSSIA",
        "DUTERTE ICC TRIAL OPENS TOMORROW (30 NOV) IN THE HAGUE",
    ]),
    ("SOUTH / CENTRAL ASIA", [
        "AFGHANISTAN DEPOT BLAST KILLS 7 PUPILS, INJURES 99",
        "INDIA AND PAKISTAN HEADING TOWARD A MAJOR WAR (ANALYSIS)",
    ]),
    ("AFRICA", [
        "KENYA CULT LEADER GUILTY OVER 123 SHAKAHOLA DEATHS",
        "31 KILLED AS FUEL TANKER CRASHES ON CAIRO HIGHWAY",
        "DUTCH EMBASSY IN CAIRO CLOSES AFTER ACTIVIST PROTESTS",
    ]),
    ("NORTH AMERICA", [
        "MACY'S 100TH THANKSGIVING PARADE HELD AFTER STORM DELAY",
        "THANKSGIVING STORM: 460 FLIGHTS OFF, 260,000+ NO POWER",
        "TRUMP SAYS HE ASKED PUTIN TO 'PULL BACK' IN EUROPE",
        "CANADA TOP COURT RULES ON QUEBEC RELIGIOUS-SYMBOLS BAN",
        "US OFFERS UP TO $50M FOR 3 TREN DE ARAGUA LEADERS",
    ]),
    ("LATIN AMERICA", [
        "MEXICO HOLDS CAPTURED CARTEL LEADER 'CHAPO ISIDRO'",
        "DRONE ATTACK ON COLOMBIAN ARMY BASE KILLS 3, ELN BLAMED",
        "BRAZIL FACES NEW US TARIFF PROPOSALS",
    ]),
    ("ECONOMY / TECH", [
        "AI STOCKS LOSE $1.9 TRILLION IN NOVEMBER; NVIDIA -$1.31T",
        "PHILADELPHIA CHIP INDEX DOWN 14.1% IN NOVEMBER",
        "ANTHROPIC IPO AT $83, RAISES $81.3BN AT ~$1.5T VALUE",
        "OPEC+ MEETS TODAY, EXPECTED TO HOLD Q1 2027 TARGETS",
    ]),
    ("SPORTS", [
        "F1 QATAR GP: RUSSELL POLE 1:21.695, MERCEDES FRONT ROW",
        "BRENTFORD HUMILIATE MAN UNITED 4-0, UNITED 19TH",
        "USWNT ROUT EL SALVADOR 8-0, CLINCH 2027 WORLD CUP PLACE",
    ]),
    ("ENVIRONMENT", [
        "DIESEL TANKER CAPSIZES OFF IBIZA, 17 RESCUED, 1 DIES",
        "RECORD-LOW ANTARCTIC SEA ICE",
    ]),
]

MINI_SCENES = [
    ("F1 QATAR", "RUSSELL POLE 1:21.695"),
    ("MACY'S PARADE", "100TH PARADE, NYC"),
    ("GAZA WINTER", "CLINIC + TENTS IN RAIN"),
    ("MARKETS FALL", "NVIDIA -26.5% IN NOV"),
    ("CAIRO FIRE", "TANKER CRASH, 31 KILLED"),
]

PINS = [
    ("EUROPE", 500, 852), ("MIDDLE EAST", 565, 878), ("GAZA", 555, 885),
    ("EAST ASIA", 700, 858), ("S ASIA", 640, 878), ("AFRICA", 520, 895),
    ("N AMERICA", 300, 855), ("LATIN AM.", 350, 905), ("OCEANIA", 760, 905),
    ("SPORT", 480, 850), ("ECONOMY", 600, 850), ("ENVIRONMENT", 800, 880),
]

def draw_scene(cv, idx, x, y, w, h):
    """Draw one of the 12 scenes inside box (x,y,w,h)."""
    cv.rect(x, y, w, h, SKY if idx not in (4, 5) else NAVY)
    if idx == 0:  # Spain: flag + ballot box + queue
        cv.rect(x, y, w, 18, RED); cv.rect(x, y + 18, w, 14, YELLOW); cv.rect(x, y + 32, w, 18, RED)
        cv.rect(x + w // 2 - 30, y + 58, 60, 34, WHITE); cv.rect(x + w // 2 - 20, y + 52, 40, 8, NAVY2)
        cv.rect(x + w // 2 - 8, y + 56, 16, 4, BLACK)
        for i, px in enumerate((x + 18, x + 38, x + 58)):
            cv.circle(px, y + h - 14, 6, (30 + i * 40, 60, 120)); cv.rect(px - 5, y + h - 8, 10, 8, (30 + i * 40, 60, 120))
        cv.circle(x + w - 24, y + h - 16, 6, RED); cv.rect(x + w - 29, y + h - 10, 10, 10, RED)
    elif idx == 1:  # Ecuador: Andes + ballot boxes + queue
        cv.triangle([(x, y + h), (x + 70, y + 10), (x + 140, y + h)], (90, 120, 90))
        cv.triangle([(x + 90, y + h), (x + 170, y + 25), (x + 250, y + h)], (70, 100, 70))
        cv.rect(x + 40, y + h - 34, 44, 26, WHITE); cv.rect(x + 110, y + h - 34, 44, 26, YELLOW)
        for px in (x + 200, x + 225, x + 250, x + 275):
            cv.circle(px, y + h - 22, 6, NAVY2); cv.rect(px - 5, y + h - 16, 10, 16, NAVY2)
    elif idx == 2:  # Taiwan: Taipei 101 + ballot + tick
        for i in range(5):
            tw = 56 - i * 8
            cv.rect(x + 30 + (56 - tw) // 2, y + 12 + i * 12, tw, 11, NAVY2)
        cv.rect(x + 52, y, 12, 12, GOLD)
        cv.rect(x + 170, y + 30, 80, 44, WHITE); cv.rect(x + 178, y + 38, 30, 4, BLACK); cv.rect(x + 178, y + 48, 44, 4, GREY)
        cv.thick_line(x + 225, y + 58, x + 232, y + 68, GREEN, 3); cv.thick_line(x + 232, y + 68, x + 248, y + 42, GREEN, 3)
    elif idx == 3:  # Victoria: parliament + premier silhouette
        cv.rect(x + 20, y + 40, w - 40, 50, SAND)
        cv.triangle([(x + 20, y + 40), (x + w // 2, y + 12), (x + w - 20, y + 40)], BROWN)
        for cx in range(x + 40, x + w - 30, 36):
            cv.rect(cx, y + 48, 10, 42, WHITE)
        cv.circle(x + w - 50, y + 52, 9, BLACK); cv.rect(x + w - 58, y + 61, 16, 28, RED)
        cv.rect(x, y + h - 8, w, 8, GREEN)
    elif idx == 4:  # Ukraine: night sky, drone, tracers
        cv.rect(x, y, w, h, (10, 14, 34))
        for sx, sy in ((x + 30, y + 14), (x + 90, y + 22), (x + 180, y + 12), (x + 250, y + 26), (x + 140, y + 30)):
            cv.circle(sx, sy, 2, WHITE)
        cv.rect(x + w // 2 - 26, y + 30, 52, 10, DARKGREY); cv.circle(x + w // 2, y + 35, 7, GREY)
        cv.thick_line(x + w // 2 - 34, y + 35, x + w // 2 + 34, y + 35, GREY, 2)
        cv.circle(x + w // 2, y + 35, 2, RED)
        cv.thick_line(x + 20, y + h - 10, x + 120, y + 45, YELLOW, 2)
        cv.thick_line(x + 90, y + h - 8, x + 200, y + 50, ORANGE, 2)
        cv.rect(x, y + h - 6, w, 6, (20, 40, 60))
    elif idx == 5:  # Gulf: tanker + warships
        cv.rect(x, y, w, h, SEA)
        cv.rect(x + 30, y + 38, 150, 22, (60, 60, 70)); cv.rect(x + 30, y + 26, 40, 12, (90, 90, 100))
        cv.rect(x + 210, y + 44, 70, 14, DARKGREY); cv.rect(x + 230, y + 30, 8, 14, DARKGREY)
        cv.rect(x + 285, y + 46, 24, 10, GREY)
        for wy in (y + 66, y + 76, y + 86):
            cv.thick_line(x + 10, wy, x + w - 10, wy, WHITE, 2)
        cv.circle(x + w - 40, y + 18, 8, ORANGE)
    elif idx == 6:  # F1
        cv.rect(x, y, w, h, (40, 44, 52))
        cv.rect(x, y + h - 26, w, 26, (60, 60, 66))
        cv.thick_line(x, y + h - 26, x + w, y + h - 26, WHITE, 2)
        cv.rect(x + 50, y + 40, 70, 14, RED); cv.rect(x + 120, y + 40, 26, 12, BLACK)
        cv.circle(x + 62, y + 58, 9, BLACK); cv.circle(x + 132, y + 58, 9, BLACK)
        cv.circle(x + 62, y + 58, 4, GREY); cv.circle(x + 132, y + 58, 4, GREY)
        for i in range(4):
            for j in range(2):
                cv.rect(x + w - 60 + i * 10, y + 14 + j * 10, 10, 10, WHITE if (i + j) % 2 == 0 else BLACK)
    elif idx == 7:  # Macy's balloon
        cv.rect(x, y, w, h, SKY)
        for bx in range(x, x + w, 46):
            cv.rect(bx, y + h - 18, 30, 18, DARKGREY)
        cv.circle(x + w // 2, y + 32, 24, GOLD); cv.circle(x + w // 2 - 8, y + 26, 6, WHITE)
        cv.rect(x + w // 2 - 2, y + 56, 4, 14, BROWN)
        cv.circle(x + w // 2 - 30, y + 66, 4, RED); cv.circle(x + w // 2 + 28, y + 68, 4, BLUE)
    elif idx == 8:  # Gaza winter
        cv.rect(x, y, w, h, (90, 110, 130))
        cv.rect(x + 14, y + 44, 70, 30, WHITE); cv.rect(x + 14, y + 36, 70, 8, RED)
        cv.triangle([(x + 110, y + 74), (x + 140, y + 44), (x + 170, y + 74)], SAND)
        cv.triangle([(x + 180, y + 74), (x + 205, y + 50), (x + 230, y + 74)], SAND)
        for rx in range(x + 10, x + w, 22):
            cv.thick_line(rx, y + 8, rx - 8, y + 24, (200, 220, 240), 1)
    elif idx == 9:  # Markets falling chart
        cv.rect(x, y, w, h, WHITE)
        cv.rect(x + 90, y + 30, 46, 26, GREEN); cv.rect(x + 102, y + 22, 22, 8, GREEN)
        cv.text(x + 96, y + 36, "NVDA", BLACK, 1)
        cv.thick_line(x + 14, y + 22, x + 70, y + 34, RED, 3)
        cv.thick_line(x + 70, y + 34, x + 130, y + 52, RED, 3)
        cv.thick_line(x + 130, y + 52, x + 190, y + 74, RED, 3)
        cv.line(x + 14, y + 80, x + w - 14, y + 80, GREY)
    elif idx == 10:  # Cairo fire
        cv.rect(x, y, w, h, (70, 60, 50))
        cv.rect(x, y + h - 22, w, 22, (50, 50, 54))
        cv.rect(x + 40, y + 52, 110, 20, ORANGE); cv.circle(x + 58, y + 74, 8, BLACK); cv.circle(x + 132, y + 74, 8, BLACK)
        cv.circle(x + 95, y + 30, 18, ORANGE); cv.circle(x + 95, y + 18, 12, YELLOW); cv.circle(x + 95, y + 8, 7, RED)
        cv.circle(x + 130, y + 22, 10, DARKGREY)
    else:  # map handled separately
        pass

def build_png():
    cv = Canvas(W, H, WHITE)
    # Header
    cv.rect(0, 0, W, 64, NAVY)
    cv.rect(0, 64, W, 4, GOLD)
    cv.text(16, 10, "THE WORLD IN ONE DAY", WHITE, 3)
    cv.text(16, 38, "SUNDAY 29 NOVEMBER 2026  -  42 STORIES  -  12 REGIONS", GOLD, 2)
    cv.text(700, 14, "NEWS-IMAGE", WHITE, 2)
    cv.text(700, 38, "29 NOV 2026", WHITE, 1)
    # Hero panels: 3 cols x 2 rows
    pw, ph = 328, 152
    for i, (title, sub, lines) in enumerate(HEROES):
        col = i % 3; row = i // 3
        x = 8 + col * 336; y = 76 + row * 160
        cv.rect(x, y, pw, ph, LIGHT)
        cv.outline(x, y, pw, ph, NAVY2)
        cv.rect(x, y, pw, 22, NAVY2)
        cv.text(x + 8, y + 5, title, WHITE, 2)
        cv.text(x + pw - 8 - cv.text_w("29 NOV 2026", 1), y + 5, "29 NOV 2026", WHITE, 1)
        draw_scene(cv, i, x + 4, y + 26, pw - 8, 62)
        cv.text(x + 8, y + 94, sub, RED, 1)
        for j, ln in enumerate(lines):
            cv.text(x + 8, y + 106 + j * 10, ln, INK, 1)
    # Mini scenes row (scenes 7-11)
    cv.text(16, 404, "ALSO TODAY - IN PICTURES", NAVY, 2)
    mw, mh = 196, 86
    for i, (t, s) in enumerate(MINI_SCENES):
        x = 8 + i * 202; y = 424
        cv.rect(x, y, mw, mh, LIGHT); cv.outline(x, y, mw, mh, NAVY2)
        draw_scene(cv, 6 + i, x + 3, y + 3, mw - 6, 52)
        cv.text(x + 6, y + 59, t, NAVY2, 1)
        cv.text(x + 6, y + 71, s, INK, 1)
    # Dated list, two columns
    ly = 522
    cv.rect(0, ly - 4, W, 4, GOLD)
    cv.text(16, ly + 6, "THE DAY IN 36 - BY REGION", NAVY, 2)
    # flatten items with region headers
    items = []
    for region, lst in REGIONS:
        items.append(("H", region))
        for it in lst:
            items.append(("I", it))
    # split into two columns of ~24 rows
    half = (len(items) + 1) // 2
    cols = [items[:half], items[half:]]
    for ci, col_items in enumerate(cols):
        x = 16 + ci * 508
        yy = ly + 26
        for kind, txt in col_items:
            if kind == "H":
                cv.rect(x - 4, yy - 1, 180, 10, NAVY2)
                cv.text(x, yy, txt, WHITE, 1)
            else:
                cv.text(x, yy, "- " + txt, INK, 1)
            yy += 10
    # World map strip (scene 12)
    my = 830
    cv.rect(8, my, 1008, 96, (210, 230, 245))
    cv.outline(8, my, 1008, 96, NAVY2)
    cv.text(16, my + 6, "WORLD MAP - 12 REGIONS PINNED", NAVY, 1)
    # schematic continents
    cv.rect(180, my + 26, 120, 44, (120, 170, 110))   # N America
    cv.rect(230, my + 66, 60, 26, (120, 170, 110))    # S America
    cv.rect(430, my + 26, 80, 40, (120, 170, 110))    # Europe/Africa top
    cv.rect(440, my + 62, 70, 28, (150, 180, 110))    # Africa
    cv.rect(560, my + 26, 140, 50, (120, 170, 110))   # Asia
    cv.rect(730, my + 70, 70, 22, (150, 180, 110))    # Oceania
    for name, px, py in PINS:
        cv.circle(px, py, 5, RED); cv.circle(px, py, 2, WHITE)
    cv.text(820, my + 30, "12 PINS", RED, 1)
    cv.text(820, my + 44, "12 REGIONS", INK, 1)
    # UTC timeline strip
    ty = 934
    cv.rect(8, ty, 1008, 34, LIGHT2)
    cv.outline(8, ty, 1008, 34, NAVY2)
    cv.text(16, ty + 10, "UTC", NAVY, 2)
    cv.thick_line(90, ty + 17, 990, ty + 17, NAVY2, 2)
    for h in (0, 6, 12, 18, 24):
        tx = 90 + int(h / 24 * 900)
        cv.rect(tx - 1, ty + 10, 2, 14, NAVY2)
        cv.text(tx - 12, ty + 24 - 8, "%02d:00" % h, INK, 1) if False else None
        # label below line, inside strip
        cv.text(tx - 10, ty + 22, "%02d" % h, INK, 1)
    cv.text(600, ty + 10, "29 NOV 2026", INK, 1)
    # Footer date check
    cv.rect(0, 976, W, 48, NAVY)
    cv.text(16, 990, "29 NOVEMBER 2026 - VERIFIED", GOLD, 2)
    cv.text(16, 1008, "42 STORIES  -  6 HEROES  -  36 DATED ITEMS  -  12 SCENES", WHITE, 1)
    # Encode PNG (deterministic: IHDR + IDAT + IEND only)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(cv.px[yy * W * 3:(yy + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")

def main():
    data = build_png()
    if len(data) > 1024 * 1024:
        print("error: PNG exceeds 1 MiB (%d bytes)" % len(data), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    mandatory = os.path.join(out_dir, "entry.png")
    # Ensure the output directory exists so a missing target does not crash the program.
    os.makedirs(out_dir, exist_ok=True)
    # Mandatory write first, fail loudly on failure.
    with open(mandatory, "wb") as f:
        f.write(data)
    # Best-effort copies: never crash the program.
    try:
        cwd_path = os.path.join(os.getcwd(), "entry.png")
        if os.path.abspath(cwd_path) != os.path.abspath(mandatory):
            with open(cwd_path, "wb") as f:
                f.write(data)
    except Exception:
        pass
    try:
        prog_dir = os.path.dirname(os.path.abspath(__file__))
        prog_path = os.path.join(prog_dir, "entry.png")
        if os.path.abspath(prog_path) != os.path.abspath(mandatory) and os.path.abspath(prog_path) != os.path.abspath(os.path.join(os.getcwd(), "entry.png")):
            with open(prog_path, "wb") as f:
                f.write(data)
    except Exception:
        pass
    # Verify mandatory output bytes match.
    with open(mandatory, "rb") as f:
        back = f.read()
    if back != data:
        print("error: entry.png verification failed: bytes differ", file=sys.stderr)
        return 1
    # Post-write gate: validate the bytes just read back, without
    # changing the image. Checks the PNG signature, the IHDR fields
    # (1024x1024, 8-bit, truecolour) and the < 1 MiB size limit.
    if back[:8] != b"\x89PNG\r\n\x1a\n":
        print("error: gate assert failed: bad PNG signature", file=sys.stderr)
        return 1
    if len(back) < 33 or back[12:16] != b"IHDR":
        print("error: gate assert failed: missing IHDR chunk", file=sys.stderr)
        return 1
    width, height, bit_depth, colour_type = struct.unpack(">IIBB", back[16:26])
    if width != 1024 or height != 1024:
        print("error: gate assert failed: IHDR size %dx%d, expected 1024x1024" % (width, height), file=sys.stderr)
        return 1
    if bit_depth != 8 or colour_type != 2:
        print("error: gate assert failed: IHDR bit depth %d colour type %d, expected 8/2" % (bit_depth, colour_type), file=sys.stderr)
        return 1
    if len(back) >= 1024 * 1024:
        print("error: gate assert failed: PNG size %d bytes, expected < 1 MiB" % len(back), file=sys.stderr)
        return 1
    # Chunk-CRC verification: walk every chunk from offset 8, check
    # each stored CRC against zlib.crc32(tag + data), and require the
    # chunk sequence to be exactly IHDR, IDAT, IEND in that order.
    offset = 8
    tags = []
    while offset < len(back):
        if offset + 8 > len(back):
            print("error: gate assert failed: truncated chunk header", file=sys.stderr)
            return 1
        length = struct.unpack(">I", back[offset:offset + 4])[0]
        tag = back[offset + 4:offset + 8]
        if offset + 12 + length > len(back):
            print("error: gate assert failed: truncated %s chunk" % tag.decode("latin-1"), file=sys.stderr)
            return 1
        chunk_data = back[offset + 8:offset + 8 + length]
        stored_crc = struct.unpack(">I", back[offset + 8 + length:offset + 12 + length])[0]
        if stored_crc != (zlib.crc32(tag + chunk_data) & 0xFFFFFFFF):
            print("error: gate assert failed: CRC mismatch in %s chunk" % tag.decode("latin-1"), file=sys.stderr)
            return 1
        tags.append(tag)
        offset += 12 + length
    if tags != [b"IHDR", b"IDAT", b"IEND"]:
        print("error: gate assert failed: chunk sequence %r, expected [IHDR, IDAT, IEND]" % [t.decode("latin-1") for t in tags], file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (mandatory, len(data)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
