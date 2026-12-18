"""Sing with Pip #65 — "Pip's Gingerbread House!" — original STORY-SONG for Christmas week: Pip builds and
decorates a gingerbread house on the craft table, one step per verse, no refrain; a HOUSE STEPS strip ticks one step
per verse and the same house grows all through the video (every step stays on).
V1 WALLS & ROOF (4 cookie walls fly from the baking tray and land 1-2-3-4, the house WOBBLES, Pip props it up,
roof pieces land on "one, two", CLICK!), V2 ICING SNOW (piping bag squeezes scallops along the roof, drips hang
"row by row", door + windows framed in icing, snowy blobs on the ridge + snow on the board),
V3 SWEETS (red / yellow / green / blue gumdrops pop on the roof as they are named, gumdrop buttons in pairs on the
front, candy canes beside a little gate, 8 lollipops counted 1-8 along the board), V4 SHARE (sugar shaker
SHAKE x3 + sparkle snow, windows light up + chimney puffs, Bunny + Chicky come to see, a plate of heart-shaped
gingerbread cookies shared "for you and me").
Original rhyme, original tune (G major, 70 BPM "toy-shop ragtime": honky-tonk stride piano (bass on 1 + 3, chords on
2 + 4), whistled answer licks, wooden-spoon-on-bowl bonks, brushed snare, triangle on 4, music-box counting dings;
SFX cookie CRUNCH landings, roof CLICKs, icing squishes, gumdrop plinks, sugar-shaker rattles).
Verses I-VI7-ii-V7 (G-E7-Am-D7, ragtime circle), intro C-D7, outro C-D7-G.
Intro hook = the finished house sparkles, a red gumdrop DROPS onto the roof with a plink + whistle slide in the
first second, hook text "Can you build a gingerbread house?".
NEW kit: craft-table kitchen nook (striped wallpaper, frosty window, garland, wooden craft table), gingerbread
house builder (4 wall pieces, front gable + side roof, chimney, door, windows), piping bag, icing scallops +
drips, gumdrops, candy canes, picket gate, lollipops, sugar shaker, heart cookies plate, HOUSE STEPS strip.
Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 70
E = 60 / BPM / 2
BAR = 8 * E
TOTAL_BARS = 21
DUR = TOTAL_BARS * BAR
SR = 44100
_FD = "/usr/share/fonts/truetype/google-fonts/"
FONT = _FD + "Poppins-Bold.ttf" if os.path.exists(_FD + "Poppins-Bold.ttf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_X = _FD + "Poppins-ExtraBold.ttf" if os.path.exists(_FD + "Poppins-ExtraBold.ttf") else "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

NAVY = (30, 42, 66)
ORANGE = (255, 150, 30)
DEEP = (30, 40, 110)
YEL = (255, 215, 40)
GOLD = (255, 190, 30)
PINK = (255, 120, 170)
PIPC = (90, 165, 255)
BUNC = (185, 130, 245)
RED = (232, 62, 62)
BLUE = (70, 140, 240)
GREEN = (55, 170, 90)
INK = (55, 35, 60)
WHITE = (255, 255, 255)
ICE = (120, 200, 255)
MINT = (80, 205, 165)
WARM = (255, 196, 90)
WOOD = (176, 116, 66)
SNOW = (246, 250, 255)
LAV = (175, 150, 255)
LEAF = (90, 200, 90)
PURP = (160, 90, 220)
NIGHT = (24, 30, 78)
GINGER = (196, 120, 60)
GINGER_D = (150, 84, 40)
CHOC = (110, 62, 36)
THEMES = ["walls", "icing", "sweets", "share"]
TNAME = {"walls": "1. WALLS & ROOF!", "icing": "2. ICING SNOW!", "sweets": "3. SWEETS & COLOURS!", "share": "4. SPRINKLE & SHARE!"}
TCOL = {"walls": ORANGE, "icing": ICE, "sweets": PINK, "share": (150, 130, 255)}
SUB = {"walls": ["1, 2, 3, 4 walls!", "Wobble, wobble... hold it!", "Roof on: one, two, CLICK!", "Built so quick!"],
       "icing": ["Squeeze, squeeze, squeeze!", "Drip, drip, drip!", "Round the door and windows!", "More snowy icing!"],
       "sweets": ["Red, yellow, green, blue!", "Buttons in pairs!", "Candy canes by the gate!", "Count the lollipops: 1 to 8!"],
       "share": ["Shake, shake, shake!", "The windows light up!", "Here come our friends!", "Sharing is caring!"]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (G major; line chords G | E7 | Am | D7)
M1 = ["D5", "B4", "G4", "B4", "D5", "E5", "D5"]
M2 = ["E5", "G#4", "B4", "D5", "E5", "D5", "B4"]
M3 = ["C5", "E5", "A5", "G5", "E5", "C5", "A4"]
M4 = ["A4", "C5", "F#5", "E5", "D5", "C5", "B4"]
MO1 = ["C5", "E5", "G5", "E5", "C5", "D5", "E5"]
MO2 = ["D5", "F#5", "A5", "F#5", "C5", "B4", "G4"]
VERSES = [
    ("walls", ["Four brown walls stand up so tall,", "Wob-ble, wob-ble, don't you fall!", "Put the roof on, one, two, click!", "Gin~ger~bread house, built so quick!"]),
    ("icing", ["Squeeze the ic-ing, white as snow,", "Drip-py, drip-py, row by row!", "On the roof and round the door,", "Snow-y ic-ing, more and more!"]),
    ("sweets", ["Red and yel-low, green and blue,", "Gum-drop but-tons, two by two!", "Can-dy canes be-side the gate,", "Lol-li-pops, let's count to eight!"]),
    ("share", ["Sprin-kle su-gar, shake, shake, shake!", "What a ti-ny house we make!", "Call our friends to come and see,", "Gin~ger~bread for you and me!"]),
]
OUTRO = ["Walls and ic-ing, can-dy too,", "Gin~ger~bread house, made by you!"]
TITLE_WORDS = ["Pip's", "Gingerbread", "House!"]

LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", "").replace("~", ""), w.count("-") + w.count("~") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, words=words, mel=mel, theme=theme, role=role))

for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, [M1, M2, M3, M4])):
        add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], MO1, "outro", 0)
add_line(19, OUTRO[1], MO2, "outro", 1)

def retime_default():
    for i, L in enumerate(LINES):
        L["t"] = L["bar"] * BAR
        L["end"] = LINES[i + 1]["bar"] * BAR if i + 1 < len(LINES) else 20 * BAR
        L["syl"] = [L["t"] + k * E for k in range(7)]
        wt, we, k = [], [], 0
        for w, n in L["words"]:
            wt.append(L["syl"][k]); k += n
            we.append(L["t"] + k * E - 0.05)
        L["wt"], L["we"] = wt, we
retime_default()

SCENES = [("intro", 0, 2), ("walls", 2, 6), ("icing", 6, 10), ("sweets", 10, 14), ("share", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.4 * E for k in range(3)]
def onsets():
    return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)

def line_of(th, role):
    return next(L for L in LINES if L["theme"] == th and L["role"] == role)

def _key(w): return w.strip(",.!?:\"").lower()

def word_times(th, role, word):
    L = line_of(th, role)
    return [st for (w, n), st in zip(L["words"], L["wt"]) if _key(w) == word]

def wt1(th, role, word, k=0):
    v = word_times(th, role, word)
    return v[k] if len(v) > k else 1e9
def we1(th, role, word, k=0):
    L = line_of(th, role)
    v = [e for (w, n), e in zip(L["words"], L["we"]) if _key(w) == word]
    return v[k] if len(v) > k else 1e9
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- story events
def fill_t(th):
    return line_t(th, 3)

def wall_times():
    L = line_of("walls", 0)
    return L["wt"][:4]
def wobble_span(): return line_t("walls", 1), we1("walls", 1, "fall")
def roof_times(): return [wt1("walls", 2, "one"), wt1("walls", 2, "two")]
def click_t(): return wt1("walls", 2, "click")
def built_t(): return line_t("walls", 3)
def icing_span(): return wt1("icing", 0, "squeeze"), line_e("icing", 0)
def drip_span(): return line_t("icing", 1), line_e("icing", 1)
def frame_span(): return line_t("icing", 2), line_e("icing", 2)
def snow_span(): return line_t("icing", 3), line_e("icing", 3)
def drop_times(): return [wt1("sweets", 0, w) for w in ("red", "yellow", "green", "blue")]
def button_times(): return [wt1("sweets", 1, "gumdrop"), wt1("sweets", 1, "buttons"), wt1("sweets", 1, "two", 0), wt1("sweets", 1, "two", 1)]
def cane_times(): return [wt1("sweets", 2, "candy"), wt1("sweets", 2, "beside")]
def gate_t(): return wt1("sweets", 2, "gate")
def lolly_times():
    a = wt1("sweets", 3, "lollipops"); b = line_e("sweets", 3) + 0.5
    return [a + (b - a) * k / 7.6 for k in range(8)]
def shake_times(): return [wt1("share", 0, "shake", k) for k in range(3)]
def sprinkle_t(): return wt1("share", 0, "sprinkle")
def lights_t(): return wt1("share", 1, "tiny")
def friend_times(): return [wt1("share", 2, "friends"), wt1("share", 2, "come")]
def cookie_t(): return line_t("share", 3)
def give_times(): return [wt1("share", 3, "you"), wt1("share", 3, "me")]

def sfx_events():
    ev = []
    for k, st in enumerate(wall_times()): ev.append((st, ("crunch", k)))
    a, b = wobble_span()
    for k in range(4): ev.append((a + (b - a) * k / 4, ("wobble", k)))
    ev.append((we1("walls", 1, "fall") - 0.1, ("whistle", 0)))
    for k, st in enumerate(roof_times()): ev.append((st, ("crunch", 4 + k)))
    ev.append((click_t(), ("click", 0)))
    ev.append((built_t(), ("tada", 0)))
    a, b = icing_span()
    for k in range(5): ev.append((a + (b - a) * k / 5, ("squish", k)))
    a, b = drip_span()
    for k in range(6): ev.append((a + (b - a) * k / 6, ("drip", k)))
    a, b = frame_span()
    for k in range(4): ev.append((a + (b - a) * k / 4, ("squish", 5 + k)))
    ev.append((wt1("icing", 3, "more", 1), ("sparkle", 0)))
    for k, st in enumerate(drop_times()): ev.append((st, ("plink", k)))
    for k, st in enumerate(button_times()): ev.append((st, ("pair", k)))
    for k, st in enumerate(cane_times()): ev.append((st, ("pop", k)))
    ev.append((gate_t(), ("click", 1)))
    for k, st in enumerate(lolly_times()): ev.append((st, ("count", k)))
    for k, st in enumerate(shake_times()): ev.append((st, ("shake", k)))
    ev.append((sprinkle_t(), ("sparkle", 1)))
    ev.append((lights_t(), ("glow", 0)))
    for k, st in enumerate(friend_times()): ev.append((st, ("hop", k)))
    ev.append((cookie_t(), ("whistle", 1)))
    for k, st in enumerate(give_times()): ev.append((st, ("pop", 2 + k)))
    ev.append((wt1("share", 3, "me") + 0.3, ("tada", 1)))
    for k, w in enumerate(("walls", "icing", "candy")): ev.append((wt1("outro", 0, w), ("ping", k)))
    ev.append((wt1("outro", 1, "you"), ("tada", 2)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(65)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def honky(m, d=0.6):      # honky-tonk upright piano: two slightly detuned strings, hammer attack
        t = T(d); f = midi_f(m)
        y = 0
        for det in (-0.0035, 0.0035):
            ff = f * (1 + det)
            y = y + sum(a * np.sin(2 * np.pi * ff * h * t) * np.exp(-t * (2.5 + 2.2 * h)) for h, a in ((1, 1), (2, 0.45), (3, 0.22), (4, 0.1)))
        return y * 0.5 * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def whistle(m, d=0.35):   # human-ish whistle: pure sine, vibrato, breath
        t = T(d); f = midi_f(m) * (1 + 0.008 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.1))
        ph = 2 * np.pi * np.cumsum(f) / SR
        br = np.random.default_rng(int(m) + 7).standard_normal(len(t)) * 0.03
        return (np.sin(ph) + 0.04 * np.sin(2 * ph) + br) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.07, 0, 1)
    def whistle_slide(m0, m1, d=0.4):
        t = T(d); f = midi_f(m0) * (midi_f(m1) / midi_f(m0)) ** (t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return np.sin(ph) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.07, 0, 1)
    @functools.lru_cache(None)
    def mbox(m, d=0.8):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)
        return y * np.exp(-t * 3.4) * np.minimum(1, t / 0.0015)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def bonk(k=0):            # wooden spoon on a mixing bowl
        t = T(0.35); f = (520, 660)[k % 2]
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 20)) * np.exp(-t * 11) * np.minimum(1, t / 0.001)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 40 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def brush(k=0):
        t = T(0.22); return noise_hp(0.22, 3, 200 + k) * np.exp(-t * 16) * np.minimum(1, t / 0.01)
    @functools.lru_cache(None)
    def tri():
        t = T(1.0); return (np.sin(2 * np.pi * 4100 * t) + 0.5 * np.sin(2 * np.pi * 6230 * t)) * np.exp(-t * 3.5)
    @functools.lru_cache(None)
    def crunch(k=0):          # cookie piece landing: crispy noise burst + low thud
        t = T(0.22)
        cr = noise_hp(0.22, 2, 700 + k) * (np.random.default_rng(800 + k).random(len(t)) > 0.6) * np.exp(-t * 22)
        return cr * 0.9 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30)
    def click():
        t = T(0.08); return (np.sin(2 * np.pi * 2400 * t) + noise_hp(0.08, 2, 31) * 0.6) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def squish(k=0):
        t = T(0.25); f = 300 + 200 * t / 0.25
        return noise_lp(0.25, 30, 900 + k) * np.sin(np.pi * t / 0.25) * 2.0 + 0.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25)
    @functools.lru_cache(None)
    def drip(k=0):
        t = T(0.18); f = 900 + 900 * t / 0.18 + 60 * k
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    @functools.lru_cache(None)
    def rattle(k=0):          # sugar shaker
        t = T(0.3); return noise_hp(0.3, 2, 1000 + k) * (np.random.default_rng(1100 + k).random(len(t)) > 0.75) * np.sin(np.pi * t / 0.3) ** 2
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def slide_up(d=0.6, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.1, 0, 1)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["G6"], N["B6"], N["D7"], N["G7"]]): add(glock(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("G4", "B4", "D5", "G5")): add(whistle(N[m], 0.22 if j < 3 else 0.8), st + j * 0.08, 0.07)
        add(cymbal(1.3), st + 0.24, 0.035); chimes(st + 0.24, 0.025)

    CH = {"G": (55, 59, 62, 67), "E7": (56, 59, 62, 64), "Am": (57, 60, 64, 69), "D7": (54, 57, 60, 62), "C": (55, 60, 64, 67)}
    ROOT = {"G": 43, "E7": 40, "Am": 45, "D7": 38, "C": 36}
    FIFTH = {"G": 38, "E7": 35, "Am": 40, "D7": 45, "C": 43}
    bars = ["C", "D7"] + ["G", "E7", "Am", "D7"] * 4 + ["C", "D7", "G"]
    for b, ch in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            cv = CH[ch]
            # stride piano: left-hand bass on 1 + 3 (root / fifth), right-hand chord stabs on 2 + 4 (+ off-beat "and of 4")
            add(honky(ROOT[ch], 0.5), t0, 0.30); add(honky(FIFTH[ch], 0.5), t0 + 2 * Q, 0.26)
            for beat in (1, 3):
                for m in cv: add(honky(m + 12, 0.28), t0 + beat * Q, 0.06)
            for m in cv[1:]: add(honky(m + 12, 0.18), t0 + 3.5 * Q, 0.035)
            # ragtime pickup walk on beat 4 of the last bar of each line pair
            if role in (1, 3):
                for j, m in enumerate((ROOT[ch] + 2, ROOT[ch] + 4)): add(honky(m, 0.25), t0 + 3 * Q + j * Q / 2, 0.18)
            if b >= 2:
                add(kick(), t0, 0.14); add(kick(), t0 + 2 * Q, 0.10)
                for k in range(8): add(brush(k % 4), t0 + k * Q / 2, 0.05 if k % 2 else 0.035)
                add(bonk(0), t0 + Q, 0.05); add(bonk(1), t0 + 3 * Q, 0.05)
                if role == 3: add(tri(), t0 + 3 * Q, 0.03)
            # whistled answer licks after lines 1 and 3
            if role in (0, 2) or b == 18:
                lick = [cv[3] + 12, cv[2] + 12, cv[3] + 14] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12]
                for j, m in enumerate(lick): add(whistle(m, 0.2 if j < 2 else 0.4), t0 + 3 * Q + j * Q / 3, 0.05)
        else:
            for j, m in enumerate((43, 55, 59, 62, 67, 71)): add(honky(m, 2.0), t0 + j * 0.05, 0.12)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.03)
    # intro hook: sparkle chimes + gumdrop DROP (whistle slide down + plink) + piano run
    chimes(0.0, 0.03)
    add(whistle_slide(N["G6"], N["G5"], 0.45), 0.15, 0.06)
    add(mbox(N["G6"], 0.7), 0.62, 0.09); add(crunch(9), 0.62, 0.25)
    for j, m in enumerate(("G4", "B4", "D5", "G5", "B5")): add(honky(N[m], 0.3), 0.7 + j * 0.06, 0.08)
    for k in range(3):
        add(mbox(N["G6"] + [0, 4, 7][k], 0.8), TITLE_T[k] + 0.03, 0.07)
    for st, (kind, arg) in sfx_events():
        if kind == "crunch": add(crunch(arg), st, 0.30); add(mbox(N["G5"] + [0, 2, 4, 5, 7, 9][arg % 6], 0.4), st, 0.04)
        elif kind == "wobble": add(whistle(N["D6"] + (1 if arg % 2 else -1), 0.2), st, 0.03)
        elif kind == "whistle": add(whistle_slide(N["G5"], N["D6"], 0.35), st, 0.05)
        elif kind == "click": add(click(), st, 0.4); add(glock(N["D7"], 0.4), st + 0.02, 0.04)
        elif kind == "squish": add(squish(arg), st, 0.10)
        elif kind == "drip": add(drip(arg), st, 0.06)
        elif kind == "sparkle": chimes(st, 0.03)
        elif kind == "plink": add(mbox(N["G6"] + [0, 2, 4, 7][arg], 0.6), st, 0.08)
        elif kind == "pair": add(mbox(N["B5"] + [0, 3, 5, 8][arg], 0.5), st, 0.06); add(mbox(N["B5"] + [0, 3, 5, 8][arg] + 12, 0.4), st + 0.09, 0.04)
        elif kind == "pop": add(slide_up(0.22, 500, 1000), st, 0.04)
        elif kind == "count": add(glock(N["G5"] + [0, 2, 4, 5, 7, 9, 11, 12][arg], 0.5), st, 0.08)
        elif kind == "shake": add(rattle(arg), st - 0.05, 0.25)
        elif kind == "glow": add(slide_up(0.7, 400, 1300), st, 0.02); chimes(st + 0.2, 0.025)
        elif kind == "hop": add(slide_up(0.25, 400, 800), st, 0.04)
        elif kind == "ping": add(mbox(N["G6"] + [0, 4, 7, 12][arg % 4], 0.8), st, 0.06)
        elif kind == "tada": tada(st)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(glock(N[m], 0.45), L["syl"][k], 0.10)
    return out

def make_audio(path):
    n = int((DUR + 1.5) * SR)
    out = make_music(n, True)
    out /= np.abs(out).max() * 1.12
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing helpers
@functools.lru_cache(None)
def font(size, x=False): return ImageFont.truetype(FONT_X if x else FONT, size)

def vgrad(top, bot, w=W, h=H):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), "RGB")

def aa_layer(size, draw_fn, ss=2):
    big = Image.new("RGBA", (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(big), ss)
    return big.resize(size, Image.LANCZOS)

def ell(d, s, box, **kw):
    if "width" in kw: kw["width"] = int(kw["width"] * s)
    d.ellipse([v * s for v in box], **kw)

def poly(d, s, pts, **kw):
    d.polygon([(x * s, y * s) for x, y in pts], **kw)

def line(d, s, pts, fill, width):
    d.line([(x * s, y * s) for x, y in pts], fill=fill, width=int(width * s))

def seg_poly(box, a0, a1, n=48):
    x0, y0, x1, y1 = box; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

def outlined(d, xy, txt, f, fill, stroke=(40, 30, 70), sw=7, anchor="la"):
    d.text(xy, txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)

def fit_font(d, txt, size, maxw, x=True):
    while size > 30 and d.textlength(txt, font=font(size, x)) > maxw:
        size -= 4
    return font(size, x)

def ease_back(p):
    p = max(0, min(1, p)); c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

def smooth(p):
    p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def pop_in(t, t0, dur=0.35):
    p = (t - t0) / dur
    return 0 if p <= 0 else ease_back(p)

def lighter(c, k=45): return tuple(min(255, v + k) for v in c[:3])
def darker(c, k=45): return tuple(max(0, v - k) for v in c[:3])

# ---------------------------------------------------------------- Pip (identical to video #1)
@functools.lru_cache(None)
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 95, 395, cx - 15, 435), fill=ORANGE)
        ell(d, s, (cx + 15, 395, cx + 95, 435), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(20 + flip) * side
            px, py = cx + side * 105, 210
            base = [(0, 0), (side * 30, 20), (side * 55, 140), (side * 20, 150), (side * -5, 60)]
            pts = []
            for x, y in base:
                xr = x * math.cos(-ang) - y * math.sin(-ang)
                yr = x * math.sin(-ang) + y * math.cos(-ang)
                pts.append((px + xr, py + yr))
            poly(d, s, pts, fill=NAVY)
        ell(d, s, (cx - 120, 40, cx + 120, 415), fill=NAVY)
        ell(d, s, (cx - 88, 150, cx + 88, 405), fill=(250, 250, 255))
        ell(d, s, (cx - 82, 70, cx - 2, 190), fill=(250, 250, 255))
        ell(d, s, (cx + 2, 70, cx + 82, 190), fill=(250, 250, 255))
        poly(d, s, [(cx - 10, 45), (cx + 5, 10), (cx + 12, 48)], fill=NAVY)
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 20) * s, 120 * s, (ex + 20) * s, 150 * s], 200, 340, fill=NAVY, width=(7 if joy else 6) * s)
            else:
                ell(d, s, (ex - 22, 105, ex + 22, 155), fill=NAVY)
                ell(d, s, (ex - 4, 112, ex + 12, 128), fill="white")
                ell(d, s, (ex - 12, 136, ex - 4, 144), fill="white")
        ell(d, s, (cx - 82, 160, cx - 50, 180), fill=(255, 160, 180))
        ell(d, s, (cx + 50, 160, cx + 82, 180), fill=(255, 160, 180))
        if mouth:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 176)], fill=ORANGE)
            ell(d, s, (cx - 16, 172, cx + 16, 204), fill=(170, 40, 60))
            ell(d, s, (cx - 9, 188, cx + 9, 203), fill=(255, 120, 140))
            poly(d, s, [(cx - 20, 200), (cx + 20, 200), (cx, 214)], fill=ORANGE)
        else:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 192)], fill=ORANGE)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def paste_rot(base, spr, cx, cy_bottom, angle=0, scale=1.0, sx=1.0):
    if scale != 1.0 or sx != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale))), Image.LANCZOS)
    r = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy_bottom - spr.height - (r.height - spr.height) / 2)))

def beat_info(t):
    beat = t / (2 * E)
    return beat, beat - math.floor(beat)

def last_onset(t):
    lo = None
    for s in onsets():
        if s <= t: lo = s
        else: break
    return lo

def shadow(img, cx, ground, w, k=1.0, a=55):
    sh = Image.new("RGBA", (max(1, int(w * k)), max(1, int(w * 0.15 * k))), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(40, 60, 120, a))
    img.alpha_composite(sh, (int(cx - sh.width / 2), int(ground - sh.height / 2)))

def draw_pip(img, t, cx, ground, scale=1.0, bob_amp=22, sway=5, flip_override=None, lean=0, mouth=None,
             lift=0, joy=False, no_shadow=False, hat=None):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    tilt = math.sin(math.pi * beat) * sway + lean
    lo = last_onset(t)
    singing = lo is not None and t - lo < 0.16
    flip = 35 if (math.floor(beat) % 2 == 0 and ph < 0.5) else 5
    if flip_override is not None: flip = flip_override
    blink = (t % 3.7) < 0.12
    if not no_shadow: shadow(img, cx, ground, 260 * scale, 1 + (bob - lift) / 300)
    if mouth is not None: singing = mouth
    bottom = ground + 8 + bob - lift
    paste_rot(img, pip_sprite(flip, singing, blink, joy), cx, bottom, tilt, scale)
    if hat:
        x, y = pip_head(cx, bottom, scale, tilt)
        draw_hat(ImageDraw.Draw(img), x, y, scale * 0.95, tilt - 8, hat)
    return bob - lift, tilt

def pip_head(cx, bottom, scale, tilt):
    h = 440 * scale
    dx, dy = 12 * scale, -h / 2 + 44 * scale
    th = math.radians(tilt)
    return cx + dx * math.cos(th) + dy * math.sin(th), bottom - h / 2 - dx * math.sin(th) + dy * math.cos(th)

# ---------------------------------------------------------------- small shapes / fx
def star_pts(cx, cy, r, inner=0.45, rot=0.0, n=5):
    pts = []
    for j in range(2 * n):
        rr = r if j % 2 == 0 else r * inner
        a = -math.pi / 2 + j * math.pi / n + rot
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def sparkle4(d, x, y, r, col=(255, 255, 255)):
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25),
               (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=col)

def heart(d, x, y, r, col):
    d.ellipse([x - r, y - r * 0.8, x, y + r * 0.2], fill=col)
    d.ellipse([x, y - r * 0.8, x + r, y + r * 0.2], fill=col)
    d.polygon([(x - r * 0.97, y - 0.1 * r), (x + r * 0.97, y - 0.1 * r), (x, y + r)], fill=col)

def twinkles(img, t, t0, box, n=10, dur=1.6, seed=1):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        ph = (t - t0) * 3 - rng.uniform(0, 1.2)
        if 0 < ph < 1:
            r = 24 * math.sin(math.pi * ph)
            sparkle4(d, x, y, r); sparkle4(d, x, y, r * 0.5, (255, 240, 170))

def burst(img, t, t0, txt, x, y, col, dur=0.7, size=78):
    if not (t0 <= t < t0 + dur): return
    y = max(y, 400 + size * 0.5)
    q = (t - t0) / dur
    sc = ease_back(min(1, q / 0.35))
    fsz = max(10, int(size * sc))
    d = ImageDraw.Draw(img)
    f = font(fsz, True)
    tw = d.textlength(txt, font=f)
    x = min(max(x, tw / 2 + 30), W - tw / 2 - 50)
    outlined(d, (x, y - 30 * q), txt, f, col, stroke=(255, 255, 255), sw=8, anchor="mm")

def cloud(d, x, y, s=1.0, col=(255, 255, 255)):
    for dx, dy, rr in ((-60, 10, 40), (-20, -15, 52), (35, -5, 45), (75, 12, 34)):
        d.ellipse([x + (dx - rr) * s, y + (dy - rr) * s, x + (dx + rr) * s, y + (dy + rr) * s], fill=col)
    d.rectangle([x - 60 * s, y + 10 * s, x + 75 * s, y + 46 * s], fill=col)

def comp(img, spr, x, y):
    x, y = int(x), int(y)
    cx0, cy0 = max(0, -x), max(0, -y)
    if cx0 >= spr.width or cy0 >= spr.height: return
    if cx0 or cy0:
        spr = spr.crop((cx0, cy0, spr.width, spr.height)); x += cx0; y += cy0
    if spr.width > 0 and spr.height > 0 and x < img.width and y < img.height:
        img.alpha_composite(spr, (x, y))

def pulse(t, times, dur=0.35):
    v = 0.0
    for st in times:
        if st <= t < st + dur: v = max(v, math.sin(math.pi * (t - st) / dur))
    return v

def window_amt(t, a, b, fade=0.3):
    if t < a or t > b + fade: return 0.0
    return min(smooth((t - a) / fade), 1 - smooth((t - b) / fade))

def hearts_up(img, t, t0, x, y, dur=1.3, n=5, seed=1, col=PINK):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        px = x + rng.uniform(-110, 110) + 20 * math.sin(q * 8 + k); py = y - rng.uniform(150, 330) * q
        r = (14 + rng.uniform(0, 10)) * min(1, q * 5) * (1 - 0.3 * q)
        heart(d, px, max(py, 420), r, col)

CONF_COLS = [PINK, PIPC, YEL, RED, GREEN, BUNC]
def confetti(img, t, t0, dur=2.0, n=34, seed=7, y_top=400):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        xx = rng.uniform(40, 1040) + 30 * math.sin(q * 6 + k); yy = y_top - 60 + (rng.uniform(0, 260) + 760 * q) % 860
        c = CONF_COLS[k % len(CONF_COLS)]
        if k % 4 == 0: d.polygon(star_pts(xx, yy, 13, 0.45, q * 5 + k), fill=c)
        elif k % 4 == 1: d.ellipse([xx - 7, yy - 7, xx + 7, yy + 7], fill=c)
        else:
            a = q * 9 + k; w2, h2 = 10 * abs(math.cos(a)) + 2, 5
            d.rectangle([xx - w2, yy - h2, xx + w2, yy + h2], fill=c)

def draw_word_panel(img, t, words, starts, colfn, fs=74):
    d = ImageDraw.Draw(img)
    f = font(fs)
    space = d.textlength(" ", font=f) + 14
    rows, cur, cw = [], [], 0
    for wtxt, st in zip(words, starts):
        wl = d.textlength(wtxt, font=f)
        if cur and cw + space + wl > 860:
            rows.append((cur, cw)); cur, cw = [], 0
        cw = cw + (space if cur else 0) + wl
        cur.append((wtxt, st, wl))
    rows.append((cur, cw))
    if len(rows) > 2 and f.size > 62:
        return draw_word_panel(img, t, words, starts, colfn, 62)
    lh = int(f.size * 1.32); total_h = lh * len(rows); y0 = 1385 - total_h / 2
    pw = max(c for _, c in rows) + 68
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([540 - pw / 2, y0 - 18, 540 + pw / 2, y0 + total_h + 14], 40, fill=(255, 255, 255, 170))
    img.alpha_composite(panel)
    for r, (row, rw) in enumerate(rows):
        x = 540 - rw / 2; y = y0 + r * lh
        for wtxt, st, wl in row:
            sung = t >= st
            col = colfn(wtxt) if sung else (255, 255, 255)
            pop = -10 * math.sin(math.pi * (t - st) / 0.2) if sung and t - st < 0.2 else 0
            outlined(d, (x, y + pop), wtxt, f, col, stroke=DEEP)
            x += wl + space


# ---------------------------------------------------------------- props (original simple designs)
def tree(d, x, base, s=1.0, col=(80, 170, 95)):
    d.rectangle([x - 16 * s, base - 200 * s, x + 16 * s, base], fill=(140, 95, 60))
    for dx, dy, r in ((-60, -230, 80), (50, -240, 85), (0, -310, 95), (-20, -200, 70), (40, -190, 70)):
        d.ellipse([x + (dx - r) * s, base + (dy - r) * s, x + (dx + r) * s, base + (dy + r) * s], fill=col)

def flowers(d, n, y0, y1, seed=1, cols=((255, 255, 255), (255, 220, 80), (255, 150, 180))):
    rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(20, 1060), rng.uniform(y0, y1)
        c = cols[k % len(cols)]
        for j in range(5):
            a = j * 2 * math.pi / 5
            d.ellipse([x + 9 * math.cos(a) - 6, y + 9 * math.sin(a) - 6, x + 9 * math.cos(a) + 6, y + 9 * math.sin(a) + 6], fill=c)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 190, 40))

def stars_field(d, n, box, seed=1, rmax=4):
    rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        r = rng.uniform(1.2, rmax); c = rng.choice([(255, 255, 255), (255, 245, 200), (200, 220, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)

STAR_TW = [(random.Random(k).uniform(40, 1040), random.Random(k + 99).uniform(420, 1180)) for k in range(26)]

def twinkle_field(img, t, amt=1.0, boost=0.0):
    d = ImageDraw.Draw(img)
    for k, (x, y) in enumerate(STAR_TW):
        ph = 0.5 + 0.5 * math.sin(t * 2.6 + k * 1.7)
        r = (6 + 8 * ph) * amt * (1 + boost)
        if r > 2: sparkle4(d, x, y, r, (255, 250, 220))



# ---------------------------------------------------------------- friends (original designs, as in earlier videos)
BUN, BUN_L, BUN_P = (200, 180, 235), (245, 238, 255), (255, 160, 185)

@functools.lru_cache(None)
def bunny_img(arms="down", eyes_closed=False):
    w, h = 260, 400
    def f(d, s):
        cx = 130
        for k in (-1, 1):
            ell(d, s, (cx + k * 42 - 24, 0, cx + k * 42 + 24, 150), fill=BUN)
            ell(d, s, (cx + k * 42 - 12, 18, cx + k * 42 + 12, 135), fill=BUN_P)
        ell(d, s, (cx - 30, 340, cx - 2, 395), fill=BUN); ell(d, s, (cx + 2, 340, cx + 30, 395), fill=BUN)
        ell(d, s, (cx - 80, 200, cx + 80, 385), fill=BUN)
        ell(d, s, (cx - 52, 240, cx + 52, 372), fill=BUN_L)
        for k in (-1, 1):
            if arms == "up": ell(d, s, (cx + k * 78 - 20, 150, cx + k * 78 + 20, 250), fill=BUN)
            elif arms == "hold": ell(d, s, (cx + k * 40 - 20, 228, cx + k * 40 + 20, 300), fill=BUN)
            else: ell(d, s, (cx + k * 78 - 18, 240, cx + k * 78 + 18, 330), fill=BUN)
        ell(d, s, (cx - 85, 105, cx + 85, 255), fill=BUN)
        ell(d, s, (cx - 40, 175, cx + 40, 235), fill=BUN_L)
        for k in (-1, 1):
            if eyes_closed:
                d.arc([(cx + k * 36 - 13) * s, 150 * s, (cx + k * 36 + 13) * s, 172 * s], 20, 160, fill=INK, width=5 * s)
            else:
                ell(d, s, (cx + k * 36 - 12, 150, cx + k * 36 + 12, 176), fill=INK)
                ell(d, s, (cx + k * 36 - 4, 154, cx + k * 36 + 4, 162), fill=(255, 255, 255))
            ell(d, s, (cx + k * 58 - 14, 188, cx + k * 58 + 14, 204), fill=BUN_P)
        poly(d, s, [(cx - 10, 186), (cx + 10, 186), (cx, 198)], fill=BUN_P)
        d.arc([(cx - 22) * s, 190 * s, cx * s, 214 * s], 0, 180, fill=INK, width=4 * s)
        d.arc([cx * s, 190 * s, (cx + 22) * s, 214 * s], 0, 180, fill=INK, width=4 * s)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def bunny_scaled(arms, s, ec=False):
    spr = bunny_img(arms, ec)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_bunny(img, t, x, ground, s=1.0, arms="down", hop=0.0, eyes_closed=False, no_shadow=False):
    spr = bunny_scaled(arms, round(s, 3), eyes_closed)
    if not no_shadow: shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)

@functools.lru_cache(None)
def chick_img(wing=False, eyes_closed=False):
    w, h = 200, 210
    def f(d, s):
        cx = 100
        for k in (-1, 1): line(d, s, [(cx + k * 22, 180), (cx + k * 22, 200)], ORANGE, 6)
        ell(d, s, (cx - 80, 40, cx + 80, 190), fill=(255, 220, 70))
        ell(d, s, (cx - 50, 0, cx + 0, 50), fill=(255, 220, 70))
        for k in (-1, 1):
            if wing: ell(d, s, (cx + k * 80 - 22, 50, cx + k * 80 + 22, 120), fill=(250, 200, 50))
            else: ell(d, s, (cx + k * 74 - 20, 100, cx + k * 74 + 20, 160), fill=(250, 200, 50))
            if eyes_closed:
                d.arc([(cx + k * 30 - 11) * s, 80 * s, (cx + k * 30 + 11) * s, 98 * s], 20, 160, fill=INK, width=4 * s)
            else:
                ell(d, s, (cx + k * 30 - 10, 80, cx + k * 30 + 10, 102), fill=INK)
                ell(d, s, (cx + k * 30 - 3, 84, cx + k * 30 + 3, 90), fill=(255, 255, 255))
            ell(d, s, (cx + k * 50 - 12, 110, cx + k * 50 + 12, 124), fill=(255, 160, 150))
        poly(d, s, [(cx - 14, 108), (cx + 14, 108), (cx, 126)], fill=ORANGE)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def chick_scaled(wing, s, ec=False):
    spr = chick_img(wing, ec)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_chick(img, t, x, ground, s=1.0, wing=False, hop=0.0, eyes_closed=False, no_shadow=False):
    spr = chick_scaled(wing, round(s, 3), eyes_closed)
    if not no_shadow: shadow(img, x, ground, 130 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 4 - hop)

# ---------------------------------------------------------------- glow
def glow(img, x, y, r, col=(255, 210, 120), a=90, rings=5):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for j in range(rings):
        rr = r * (1 - j / rings)
        gd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(a / rings),))
    img.alpha_composite(g)

def draw_hat(d, x, y, s, ang, style):
    pass


# ---------------------------------------------------------------- new characters (original simple designs)
def lerp(a, b, q): return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)

def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        u = i / n; v = 1 - u
        out.append((v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
                    v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1]))
    return out


def burst2(img, t, t0, txt, x, y, col, dur=0.7, size=78, stroke=(255, 255, 255)):
    if not (t0 <= t < t0 + dur): return
    y = max(y, 400 + size * 0.5)
    q = (t - t0) / dur
    sc = ease_back(min(1, q / 0.35))
    d = ImageDraw.Draw(img); f = font(max(10, int(size * sc)), True)
    tw = d.textlength(txt, font=f)
    x = min(max(x, tw / 2 + 30), W - tw / 2 - 50)
    outlined(d, (x, y - 30 * q), txt, f, col, stroke=stroke, sw=8, anchor="mm")


# ---------------------------------------------------------------- sprite point mapping (rotated paste_rot sprites)
def spr_pt(cx, bottom, w, h, ang, sx, sy):
    """screen position of sprite point (sx, sy) (already-scaled sprite of w x h) pasted with paste_rot at cx/bottom."""
    x, y = sx - w / 2, sy - h / 2
    th = math.radians(ang)
    return cx + x * math.cos(th) + y * math.sin(th), bottom - h / 2 - x * math.sin(th) + y * math.cos(th)

def pip_pt(cx, ground, scale, ret, tilt, sx, sy):
    bottom = ground + 8 + ret
    return spr_pt(cx, bottom, 380 * scale, 440 * scale, tilt, sx * scale, sy * scale)

# ---------------------------------------------------------------- small helpers
def blend(a, b, q): return tuple(int(a[i] + (b[i] - a[i]) * q) for i in range(3))

def puffs(img, t, ems, s=1.0, dur=1.5, drift=(-60, -210)):
    """steam puffs: ems = list of (start_time, x, y)."""
    live = [(st, x, y) for st, x, y in ems if 0 <= t - st < dur]
    if not live: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k, (st, x, y) in enumerate(live):
        q = (t - st) / dur
        r = (24 + 58 * q) * s; a = int(235 * (1 - q) ** 1.3)
        px = x + drift[0] * q * s; py = y + drift[1] * q * s
        for dx, dy, rr in ((0, 0, 1), (-0.65, 0.25, 0.7), (0.65, 0.2, 0.75), (0, -0.45, 0.72)):
            ld.ellipse([px + dx * r - rr * r, py + dy * r - rr * r, px + dx * r + rr * r, py + dy * r + rr * r], fill=(255, 255, 255, a))
    img.alpha_composite(lay)






# ---------------------------------------------------------------- sprite cache + put
def sprite_scaled(fn, args, s):
    spr = fn(*args)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)
_SC = {}
def cached_scaled(key, fn, args, s):
    kk = (key, args, round(s, 2))
    if kk not in _SC:
        if len(_SC) > 400: _SC.clear()
        _SC[kk] = sprite_scaled(fn, args, round(s, 2))
    return _SC[kk]

def put(img, spr, cx, cy, ang=0):
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, spr, cx - spr.width / 2, cy - spr.height / 2)

def sound_bubble(img, t, st, txt, x, y, col, dur=0.75, size=72, tail=(0, 1)):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    sc = ease_back(min(1, q / 0.3)) * (1 - 0.15 * max(0, q - 0.75) / 0.25)
    d = ImageDraw.Draw(img)
    f = fit_font(d, txt, max(10, int(size * sc)), 760)
    tw = d.textlength(txt, font=f); th_ = f.size
    x = min(max(x, tw / 2 + 60), W - tw / 2 - 70)
    y = y - 25 * q
    px, py = 30 + 12 * sc, 18 + 8 * sc
    d.rounded_rectangle([x - tw / 2 - px, y - th_ / 2 - py, x + tw / 2 + px, y + th_ / 2 + py], int(30 * sc) + 4, fill=WHITE, outline=col, width=6)
    outlined(d, (x, y + 4), txt, f, col, stroke=DEEP, sw=6, anchor="mm")

def ring_hl(img, t, t0, t1, x, y, r, col=YEL):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img)
    p = min(1, (t - t0) / 0.3); rr = r * (0.6 + 0.4 * ease_back(p)) * (1 + 0.06 * math.sin(t * 10))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=WHITE, width=14)
    d.ellipse([x - rr + 5, y - rr + 5, x + rr - 5, y + rr - 5], outline=col, width=6)

def hop_arc(t, times, dur=0.38, h=60):
    v = 0.0
    for st in times:
        if st - 0.08 <= t < st - 0.08 + dur: v = max(v, h * math.sin(math.pi * (t - st + 0.08) / dur))
    return v

def sun(d, x, y, r, col=(255, 214, 80)):
    for k in range(12):
        a = k * math.pi / 6
        d.line([(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2), (x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5)], fill=col, width=10)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)






def note_glyph(d, x, y, s, col):
    d.ellipse([x - 14 * s, y - 10 * s, x + 10 * s, y + 10 * s], fill=col)
    d.line([(x + 8 * s, y), (x + 8 * s, y - 48 * s)], fill=col, width=int(6 * s))
    d.line([(x + 8 * s, y - 48 * s), (x + 30 * s, y - 36 * s)], fill=col, width=int(6 * s))

def notes_up(img, t, t0, x, y, dur=1.0, n=3, seed=1, col=PIPC):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        px = x + rng.uniform(-80, 80) + 18 * math.sin(q * 7 + k); py = y - 30 - rng.uniform(80, 200) * q
        note_glyph(d, px, max(py, 430), 0.8 + 0.3 * rng.random(), CONF_COLS[(k + seed) % len(CONF_COLS)])


# ---------------------------------------------------------------- snow helpers
def snowfall(img, t, amt=1.0, seed=1, y0=420, y1=1240, n=46):
    if amt <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(int(n * amt)):
        x0 = rng.uniform(20, 1060); yy = rng.uniform(0, 1); sp = rng.uniform(40, 90); r = rng.uniform(3, 7)
        y = y0 + (yy * (y1 - y0) + sp * t) % (y1 - y0)
        x = x0 + 18 * math.sin(t * 0.9 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def badge(img, t, st, x, y, num, col):
    p = pop_in(t, st, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img)
    r = 34 * min(1.2, p)
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    outlined(d, (x, y + 2), str(num), font(max(8, int(46 * min(1.2, p))), True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def pine(d, x, base, s=1.0, col=(40, 120, 90), snow=True):
    d.rectangle([x - 12 * s, base - 50 * s, x + 12 * s, base], fill=(110, 75, 50))
    for k, (wd, y0, y1) in enumerate(((120, -250, -40), (95, -340, -150), (65, -420, -260))):
        d.polygon([(x - wd * s, base + y1 * s), (x + wd * s, base + y1 * s), (x, base + y0 * s)], fill=col)
        if snow:
            d.polygon([(x - wd * 0.42 * s, base + (y0 + (y1 - y0) * 0.42) * s), (x + wd * 0.42 * s, base + (y0 + (y1 - y0) * 0.42) * s), (x, base + y0 * s)], fill=(245, 250, 255))

def snow_ground(d, y, col=(240, 246, 252), seed=1):
    d.rectangle([0, y, W, H], fill=col)
    rng = random.Random(seed)
    for k in range(9):
        x = k * 135 + rng.uniform(-30, 30)
        d.ellipse([x - 110, y - 30, x + 110, y + 40], fill=col)

# ---------------------------------------------------------------- Igloo kit (NEW original designs)

# ---------------------------------------------------------------- Pip with expression / pose overlays (base sprite = video #1)
@functools.lru_cache(None)
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0, pose=None, expr=None):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 95, 395, cx - 15, 435), fill=ORANGE)
        ell(d, s, (cx + 15, 395, cx + 95, 435), fill=ORANGE)
        if pose is None:
            for side in (-1, 1):
                ang = math.radians(20 + flip) * side
                px, py = cx + side * 105, 210
                base = [(0, 0), (side * 30, 20), (side * 55, 140), (side * 20, 150), (side * -5, 60)]
                pts = []
                for x, y in base:
                    xr = x * math.cos(-ang) - y * math.sin(-ang)
                    yr = x * math.sin(-ang) + y * math.cos(-ang)
                    pts.append((px + xr, py + yr))
                poly(d, s, pts, fill=NAVY)
        ell(d, s, (cx - 120, 40, cx + 120, 415), fill=NAVY)
        ell(d, s, (cx - 88, 150, cx + 88, 405), fill=(250, 250, 255))
        ell(d, s, (cx - 82, 70, cx - 2, 190), fill=(250, 250, 255))
        ell(d, s, (cx + 2, 70, cx + 82, 190), fill=(250, 250, 255))
        poly(d, s, [(cx - 10, 45), (cx + 5, 10), (cx + 12, 48)], fill=NAVY)
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if expr == "calm":
                d.arc([(ex - 20) * s, 116 * s, (ex + 20) * s, 146 * s], 20, 160, fill=NAVY, width=7 * s)
            elif blink or joy:
                d.arc([(ex - 20) * s, 120 * s, (ex + 20) * s, 150 * s], 200, 340, fill=NAVY, width=(7 if joy else 6) * s)
            else:
                ell(d, s, (ex - 22, 105, ex + 22, 155), fill=NAVY)
                ell(d, s, (ex - 4, 112, ex + 12, 128), fill="white")
                ell(d, s, (ex - 12, 136, ex - 4, 144), fill="white")
        if expr == "cross":
            line(d, s, [(cx - 70, 90), (cx - 16, 104)], NAVY, 10)
            line(d, s, [(cx + 16, 104), (cx + 70, 90)], NAVY, 10)
            ell(d, s, (cx - 88, 156, cx - 44, 184), fill=(255, 95, 95))
            ell(d, s, (cx + 44, 156, cx + 88, 184), fill=(255, 95, 95))
        else:
            ell(d, s, (cx - 82, 160, cx - 50, 180), fill=(255, 160, 180))
            ell(d, s, (cx + 50, 160, cx + 82, 180), fill=(255, 160, 180))
        if mouth:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 176)], fill=ORANGE)
            ell(d, s, (cx - 16, 172, cx + 16, 204), fill=(170, 40, 60))
            ell(d, s, (cx - 9, 188, cx + 9, 203), fill=(255, 120, 140))
            poly(d, s, [(cx - 20, 200), (cx + 20, 200), (cx, 214)], fill=ORANGE)
        else:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 192)], fill=ORANGE)
        def arm(pts, w=46, edge=False):
            if edge:
                line(d, s, pts, (80, 100, 140), w + 8)
                for x, y in pts: ell(d, s, (x - (w + 8) / 2, y - (w + 8) / 2, x + (w + 8) / 2, y + (w + 8) / 2), fill=(80, 100, 140))
            line(d, s, pts, NAVY, w)
            for x, y in pts: ell(d, s, (x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=NAVY)
        if pose == "tummy":     # both flippers resting on the tummy
            arm([(cx - 112, 226), (cx - 98, 282), (cx - 62, 318), (cx - 24, 330)])
            arm([(cx + 112, 226), (cx + 98, 282), (cx + 62, 318), (cx + 24, 330)])
        elif pose == "hug":     # flippers crossed over the chest: a big self-hug
            arm([(cx + 112, 226), (cx + 70, 292), (cx + 5, 306), (cx - 64, 288)])
            arm([(cx - 112, 222), (cx - 64, 258), (cx + 4, 268), (cx + 66, 250)], 44, True)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_pip(img, t, cx, ground, scale=1.0, bob_amp=22, sway=5, flip_override=None, lean=0, mouth=None,
             lift=0, joy=False, no_shadow=False, pose=None, expr=None, sx=1.0, force_blink=False):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    tilt = math.sin(math.pi * beat) * sway + lean
    lo = last_onset(t)
    singing = lo is not None and t - lo < 0.16
    flip = 35 if (math.floor(beat) % 2 == 0 and ph < 0.5) else 5
    if flip_override is not None: flip = flip_override
    blink = ((t % 3.7) < 0.12 or force_blink) and expr is None
    if not no_shadow: shadow(img, cx, ground, 260 * scale * sx, 1 + (bob - lift) / 300)
    if mouth is not None: singing = mouth
    bottom = ground + 8 + bob - lift
    paste_rot(img, pip_sprite(flip, singing, blink, joy and expr is None, 1.0, pose, expr), cx, bottom, tilt, scale, sx)
    return bob - lift, tilt

def beak_xy(cx, ground, scale, ret):
    return cx, ground + 8 + ret - 440 * scale + 176 * scale

def head_top(cx, ground, scale, ret):
    return cx, ground + 8 + ret - 440 * scale + 30 * scale

def pip_std(img, t, x, ground=1235, scale=0.66, flip=None, lift=0, joy=False, lean=0, mouth=None, **kw):
    return draw_pip(img, t, x, ground, scale, bob_amp=kw.pop("bob_amp", 12), flip_override=flip, lift=lift, joy=joy,
                    lean=lean, mouth=mouth, **kw)

GROUND = 1235

GROUND = 1235


# ---------------------------------------------------------------- Granny's-visit kit (NEW original designs)
def paste_tf(img, spr, cx, bottom, scale=1.0, sx=1.0, sy=1.0, ang=0.0):
    """paste a sprite squashed/stretched (sx, sy) and rotated by ang degrees about its bottom-centre (the feet)."""
    w = max(1, int(spr.width * scale * sx)); h = max(1, int(spr.height * scale * sy))
    s2 = spr.resize((w, h), Image.LANCZOS) if (w, h) != spr.size else spr
    if abs(ang) > 0.2:
        r = s2.rotate(ang, resample=Image.BICUBIC, expand=True)
        th = math.radians(ang)
        ccx, ccy = cx - h / 2 * math.sin(th), bottom - h / 2 * math.cos(th)
        comp(img, r, ccx - r.width / 2, ccy - r.height / 2)
    else:
        comp(img, s2, cx - w / 2, bottom - h)
    return w, h




# ---------------------------------------------------------------- Gingerbread-house kit (NEW original designs)
GROUND = 1235
OX, OY, HS = 440, 640, 2          # house layer origin + supersample
HW, HH = 540, 520
HB = 1100                          # house base line
BACK = [(670, 895), (780, 775), (890, 895), (890, 1060), (670, 1060)]
LEFTW = [(590, 935), (670, 895), (670, 1060), (590, 1100)]
SIDE = [(810, 935), (890, 895), (890, 1060), (810, 1100)]
FRONT = [(590, 935), (700, 815), (810, 935), (810, 1100), (590, 1100)]
ROOF_SIDE = [(700, 812), (780, 772), (907, 903), (827, 948)]
FASCIA = [(568, 950), (700, 798), (832, 950), (800, 950), (700, 838), (600, 950)]
CHIMNEY = [(840, 790), (874, 790), (874, 870), (840, 870)]
ICE_PATH = [(568, 948), (700, 798), (832, 948), (907, 903)]
WALL_COL = [GINGER_D, (165, 96, 46), (178, 104, 52), GINGER]
PIECES = [BACK, LEFTW, SIDE, FRONT]
GUM_COL = [RED, YEL, GREEN, BLUE]
LOLLY_X = [500 + k * 60 for k in range(8)]
LOLLY_COL = [RED, BLUE, GREEN, ORANGE, PINK, PURP, (40, 180, 200), YEL]
CANE_X = [650, 750]
BUTTONS = [((612, 1032), (638, 1032)), ((762, 1032), (788, 1032)), ((612, 1068), (638, 1068)), ((762, 1068), (788, 1068))]

def path_pts(path, step=15):
    pts = []
    for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / step))
        for i in range(n): pts.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n))
    pts.append(path[-1])
    return pts
ICE_PTS = path_pts(ICE_PATH)
DRIP_PTS = [ICE_PTS[i] for i in range(2, len(ICE_PTS) - 1, 3)]

def gum_pos(k):
    (x0, y0), (x1, y1), (x2, y2) = ICE_PATH[0], ICE_PATH[1], ICE_PATH[2]
    f = [0.36, 0.72][k % 2]
    if k < 2: return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - 12
    f = [0.28, 0.64][k % 2]
    return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f - 12

def house_state(t):
    s = {}
    s["walls"] = [_sm((t - (st - 0.42)) / 0.42) for st in wall_times()]
    s["roof"] = [_sm((t - (st - 0.42)) / 0.42) for st in roof_times()]
    a, b = icing_span(); s["ice"] = prog(t, a - 0.1, b - a + 0.1)
    a, b = drip_span(); s["drip"] = prog(t, a - 0.1, b - a + 0.1)
    a, b = frame_span(); s["frame"] = prog(t, a - 0.1, b - a + 0.1)
    a, b = snow_span(); s["snow"] = prog(t, a - 0.1, b - a + 0.3)
    s["gum"] = [st for st in drop_times()]
    s["btn"] = [st for st in button_times()]
    s["lights"] = _sm((t - lights_t()) / 0.6)
    s["sugar"] = prog(t, sprinkle_t(), 2.6)
    return s

def wobble_ang(t):
    a, b = wobble_span()
    if not (a <= t < b + 0.3): return 0.0
    env = min(1, (t - a) / 0.3) * (1 - _sm((t - b) / 0.3))
    return 4.5 * env * math.sin(2 * math.pi * 2.2 * (t - a))

def gumdrop(d, x, y, r, col):
    d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=col)
    d.rectangle([x - r, y - 1, x + r, y + r * 0.45], fill=col)
    d.ellipse([x - r * 0.55, y - r * 0.75, x - r * 0.1, y - r * 0.3], fill=lighter(col, 70))
    for dx, dy in ((0.35, -0.3), (0.1, 0.15), (-0.45, 0.2), (0.55, 0.15)):
        d.ellipse([x + dx * r - 2, y + dy * r - 2, x + dx * r + 2, y + dy * r + 2], fill=(255, 255, 255))

def draw_house(img, t, lights=None, skip_red=False, wob=True):
    """the gingerbread house at time t (all earlier steps stay on). Drawn at 2x on its own layer (so it can wobble)."""
    s = house_state(t)
    if lights is not None: s["lights"] = lights
    lay = Image.new("RGBA", (HW * HS, HH * HS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def P(pts, dx=0, dy=0): return [((x + dx - OX) * HS, (y + dy - OY) * HS) for x, y in pts]
    def E(x, y, r): return [(x - r - OX) * HS, (y - r - OY) * HS, (x + r - OX) * HS, (y + r - OY) * HS]
    OUT = (90, 50, 26)
    def fly(q, k):
        sx, sy = (-260 + 40 * k, -230)
        return sx * (1 - q), sy * (1 - q) - 160 * math.sin(math.pi * q)
    # walls (back, left, side, front)
    for k in range(4):
        q = s["walls"][k]
        if q <= 0: continue
        dx, dy = fly(q, k)
        d.polygon(P(PIECES[k], dx, dy), fill=WALL_COL[k], outline=OUT, width=3 * HS)
        if k == 2 and q > 0.99:   # side window
            d.polygon(P([(832, 975), (868, 957), (868, 995), (832, 1013)]), fill=(255, 214, 110) if s["lights"] > 0.5 else (70, 44, 40), outline=OUT, width=2 * HS)
        if k == 3:
            lit = s["lights"]
            wcol = blend((70, 44, 40), (255, 214, 110), lit)
            for x0 in (607, 755):
                d.rectangle(P([(x0, 960), (x0 + 38, 998)], dx, dy)[0] + P([(x0, 960), (x0 + 38, 998)], dx, dy)[1], fill=wcol, outline=OUT, width=2 * HS)
                cx_, cy_ = x0 + 19 + dx, 979 + dy
                d.line(P([(cx_, 960 + dy), (cx_, 998 + dy)]), fill=OUT, width=2 * HS)
                d.line(P([(x0 + dx, cy_), (x0 + 38 + dx, cy_)]), fill=OUT, width=2 * HS)
            d.ellipse(E(700 + dx, 885 + dy, 17), fill=wcol, outline=OUT, width=2 * HS)
            # arched door
            d.rectangle([(670 + dx - OX) * HS, (1050 + dy - OY) * HS, (730 + dx - OX) * HS, (1100 + dy - OY) * HS], fill=CHOC)
            d.pieslice(E(700 + dx, 1050 + dy, 30), 180, 360, fill=CHOC)
            d.ellipse(E(718 + dx, 1072 + dy, 4), fill=GOLD)
    # chimney + side roof plane, then the front fascia
    q1, q2 = s["roof"]
    if q1 > 0:
        dx, dy = fly(q1, 4)
        d.polygon(P(CHIMNEY, dx, dy), fill=(200, 70, 60), outline=OUT, width=2 * HS)
        for yy in (808, 828, 848):
            d.line(P([(840, yy), (874, yy)], dx, dy), fill=(150, 50, 45), width=2 * HS)
        d.polygon(P(ROOF_SIDE, dx, dy), fill=CHOC, outline=OUT, width=3 * HS)
        for j in range(1, 5):
            f = j / 5
            a = (700 + (827 - 700) * f, 812 + (948 - 812) * f); b = (780 + (907 - 780) * f, 772 + (903 - 772) * f)
            d.line(P([a, b], dx, dy), fill=(140, 84, 52), width=2 * HS)
    if q2 > 0:
        dx, dy = fly(q2, 5)
        d.polygon(P(FASCIA, dx, dy), fill=(96, 52, 30), outline=OUT, width=2 * HS)
    # icing scallops
    n = int(len(ICE_PTS) * s["ice"])
    for (x, y) in ICE_PTS[:n]:
        d.ellipse(E(x, y, 9), fill=WHITE)
    # drips
    nd = int(len(DRIP_PTS) * s["drip"] + 0.999) if s["drip"] > 0 else 0
    for j, (x, y) in enumerate(DRIP_PTS[:nd]):
        ln = (14 + 10 * ((j * 7) % 3)) * min(1, (s["drip"] * len(DRIP_PTS) - j) * 1.5)
        if ln <= 1: continue
        d.rectangle([(x - 4 - OX) * HS, (y - OY) * HS, (x + 4 - OX) * HS, (y + ln - OY) * HS], fill=WHITE)
        d.ellipse(E(x, y + ln, 5), fill=WHITE)
    # door + window frames
    fq = s["frame"]
    if fq > 0:
        qa = min(1, fq / 0.5)
        if qa > 0:
            d.arc(E(700, 1050, 33), 180, 180 + 180 * qa, fill=WHITE, width=7 * HS)
            if qa > 0.5:
                d.line(P([(667, 1050), (667, 1100)]), fill=WHITE, width=7 * HS)
            if qa >= 1:
                d.line(P([(733, 1050), (733, 1100)]), fill=WHITE, width=7 * HS)
        qb = max(0, (fq - 0.5) / 0.5)
        for j, x0 in enumerate((607, 755)):
            if qb > j * 0.4:
                d.rectangle([(x0 - 3 - OX) * HS, (957 - OY) * HS, (x0 + 41 - OX) * HS, (1001 - OY) * HS], outline=WHITE, width=6 * HS)
        if qb > 0.8:
            d.ellipse(E(700, 885, 20), outline=WHITE, width=6 * HS)
    # snowy blobs on the ridge + chimney
    sq = s["snow"]
    if sq > 0:
        ridge = path_pts([(700, 798), (780, 768)], 12)
        for j, (x, y) in enumerate(ridge[:int(len(ridge) * min(1, sq * 1.6)) + 1]):
            d.ellipse(E(x, y - 2, 12 + 4 * (j % 2)), fill=SNOW)
        if sq > 0.6:
            r = 14 * _sm((sq - 0.6) / 0.3)
            for dx in (-10, 6, 20):
                d.ellipse(E(851 + dx, 788, r), fill=SNOW)
    # gumdrops on the roof (drop + bounce)
    for k, st in enumerate(s["gum"]):
        if skip_red and k == 0: continue
        if t < st - 0.35: continue
        x, y = gum_pos(k)
        q = _sm((t - (st - 0.35)) / 0.35)
        yy = y - 260 * (1 - q) - 12 * math.sin(math.pi * min(1, max(0, (t - st) / 0.25)))
        gumdrop(d, (x - OX) * HS, (yy - OY) * HS, 15 * HS, GUM_COL[k])
    # gumdrop buttons in pairs
    for k, st in enumerate(s["btn"]):
        p = pop_in(t, st, 0.3)
        if p <= 0.02: continue
        col = [PINK, (40, 180, 200), ORANGE, PURP][k]
        for (x, y) in BUTTONS[k]:
            gumdrop(d, (x - OX) * HS, (y - OY) * HS, 10 * HS * min(1.2, p), col)
    lay = lay.resize((HW, HH), Image.LANCZOS)
    ang = wobble_ang(t) if wob else 0.0
    if abs(ang) > 0.05:
        paste_tf(img, lay, OX + HW / 2, OY + HH, 1.0, 1.0, 1.0, ang)
    else:
        comp(img, lay, OX, OY)
    if s["lights"] > 0:
        a = int(70 * s["lights"])
        for (x, y, r) in ((626, 979, 60), (774, 979, 60), (700, 885, 44), (850, 985, 46)):
            glow(img, x, y, r, (255, 220, 120), a, 4)

def board(img):
    d = ImageDraw.Draw(img)
    d.ellipse([500, 1078, 950, 1150], fill=(200, 205, 215))
    d.ellipse([504, 1074, 946, 1144], fill=(236, 240, 246))
    d.ellipse([690, 1094, 722, 1112], fill=(222, 200, 170)); d.ellipse([686, 1110, 722, 1130], fill=(222, 200, 170))

def board_snow(img, t):
    a, b = snow_span()
    q = prog(t, a + 0.6, b - a)
    if q <= 0: return
    d = ImageDraw.Draw(img)
    for k, (x, y, r) in enumerate([(540, 1104, 26), (585, 1112, 20), (900, 1104, 26), (860, 1120, 20), (790, 1128, 16), (612, 1128, 16)]):
        rr = r * _sm(q * 6 - k)
        if rr > 1: d.ellipse([x - rr * 1.6, y - rr * 0.7, x + rr * 1.6, y + rr * 0.7], fill=SNOW)

def candy_cane(d, x, base, h, q=1.0):
    if q <= 0.25: return
    h = h * q; top = base - h
    w = 11
    d.rectangle([x - w / 2, top + 14, x + w / 2, base], fill=WHITE, outline=(200, 60, 60), width=1)
    d.arc([x - 2, top, x + 28, top + 30], 180, 360, fill=WHITE, width=w)
    d.arc([x - 2, top, x + 28, top + 30], 180, 360, fill=WHITE, width=w)
    for yy in range(int(top + 18), int(base), 14):
        d.polygon([(x - w / 2, yy), (x + w / 2, yy - 6), (x + w / 2, yy), (x - w / 2, yy + 6)], fill=RED)
    for a in (200, 250, 300):
        r = math.radians(a)
        cx, cy = x + 13 + 15 * math.cos(r), top + 15 + 15 * math.sin(r)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)

def gate(d, q):
    if q <= 0: return
    y1 = 1132; ht = 34 * q
    for x in range(672, 732, 12):
        d.polygon([(x, y1), (x + 8, y1), (x + 8, y1 - ht + 6), (x + 4, y1 - ht), (x, y1 - ht + 6)], fill=WHITE, outline=(180, 160, 150))
    d.rectangle([668, y1 - ht * 0.65, 734, y1 - ht * 0.5], fill=WHITE, outline=(180, 160, 150))

def lollipop(img, x, base, col, num, q):
    if q <= 0: return
    d = ImageDraw.Draw(img)
    r = 21 * min(1.15, q)
    d.rectangle([x - 3, base - 42, x + 3, base], fill=WHITE, outline=(200, 200, 200))
    cy = base - 42 - r * 0.6
    d.ellipse([x - r - 3, cy - r - 3, x + r + 3, cy + r + 3], fill=WHITE)
    d.ellipse([x - r, cy - r, x + r, cy + r], fill=col)
    d.arc([x - r * 0.65, cy - r * 0.65, x + r * 0.65, cy + r * 0.65], 0, 300, fill=lighter(col, 80), width=4)
    if num and q > 0.6:
        outlined(d, (x, cy + 2), str(num), font(26, True), WHITE, stroke=DEEP, sw=4, anchor="mm")

def board_items(img, t, final=False):
    d = ImageDraw.Draw(img)
    for k, st in enumerate(cane_times()):
        candy_cane(d, CANE_X[k] - (13 if k == 0 else 0), 1128, 72, 1.0 if final else ease_back(min(1, max(0, (t - st) / 0.35))))
    gate(d, 1.0 if final else ease_back(min(1, max(0, (t - gate_t()) / 0.3))))
    for k, st in enumerate(lolly_times()):
        q = 1.0 if final else ease_back(min(1, max(0, (t - st) / 0.3)))
        lollipop(img, LOLLY_X[k], 1190, LOLLY_COL[k], k + 1, q)

def piping_bag(img, tx, ty, ang=35, squeeze=0.0):
    lay = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sq = 1 - 0.12 * squeeze
    d.polygon([(100, 190), (60 * sq + 40 * (1 - sq), 60), (140 - 40 * (1 - sq), 60)], fill=(240, 248, 255), outline=(120, 160, 200), width=3)
    d.ellipse([56, 40, 144, 80], fill=(200, 230, 255), outline=(120, 160, 200), width=3)
    d.rectangle([94, 172, 106, 196], fill=(180, 180, 190))
    for k in range(3): d.line([(70 + 8 * k, 90 + 10 * k), (130 - 8 * k, 90 + 10 * k)], fill=(170, 210, 240), width=3)
    r = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    th = math.radians(ang)
    # tip at (100, 196) relative to centre (100, 100) -> rotated offset
    ox, oy = 0 * math.cos(th) + 96 * math.sin(th), -0 * math.sin(th) + 96 * math.cos(th)
    comp(img, r, tx - ox - r.width / 2, ty - oy - r.height / 2)

def shaker(img, x, y, ang):
    lay = Image.new("RGBA", (140, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([30, 50, 110, 190], 22, fill=(230, 240, 255), outline=(120, 140, 170), width=4)
    d.rectangle([40, 100, 100, 180], fill=WHITE)
    d.rounded_rectangle([34, 20, 106, 58], 12, fill=(240, 90, 120), outline=(160, 50, 80), width=4)
    for k in range(3): d.ellipse([52 + 16 * k, 30, 60 + 16 * k, 38], fill=(120, 30, 50))
    d.polygon(star_pts(70, 140, 22, 0.45), fill=(255, 200, 220))
    r = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, r, x - r.width / 2, y - r.height / 2)

def sugar_fall(img, t, t0, dur, x0, x1, y0, y1, n=60, seed=3):
    if not (t0 <= t < t0 + dur + 0.8): return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        st = t0 + rng.uniform(0, dur); age = t - st
        if not (0 <= age < 0.8): continue
        x = rng.uniform(x0, x1) + 8 * math.sin(age * 9 + k)
        y = y0 + (y1 - y0) * age / 0.8
        r = 3 + (k % 3)
        if k % 5 == 0: sparkle4(d, x, y, 9)
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)

def heart_cookie(d, x, y, r, bite=False):
    heart(d, x, y, r + 3, GINGER_D)
    heart(d, x, y, r, GINGER)
    # icing outline dots
    for a in range(0, 360, 40):
        rr = math.radians(a)
        d.ellipse([x + r * 0.55 * math.cos(rr) - 2, y + r * 0.5 * math.sin(rr) - 2, x + r * 0.55 * math.cos(rr) + 2, y + r * 0.5 * math.sin(rr) + 2], fill=WHITE)

def cookie_plate(img, t, x, y):
    p = pop_in(t, cookie_t(), 0.35)
    if p <= 0.02: return
    d = ImageDraw.Draw(img)
    d.ellipse([x - 70 * p, y - 16 * p, x + 70 * p, y + 16 * p], fill=(250, 250, 250), outline=(180, 200, 230), width=3)
    taken = sum(1 for st in give_times() if t >= st)
    for k, dx in enumerate((-34, 0, 34)):
        if k < taken: continue
        heart_cookie(d, x + dx * p, y - 12 * p, 22 * p)

def arc_pt(p0, p1, q, h=200):
    q = _sm(q)
    return p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q - h * math.sin(math.pi * q)

def cookie_fly(img, t, st, p0, p1, dur=0.6):
    if not (st <= t < st + dur + 1.2): return
    d = ImageDraw.Draw(img)
    q = min(1, (t - st) / dur)
    x, y = arc_pt(p0, p1, q, 140)
    heart_cookie(d, x, y, 24)

# ---------------------------------------------------------------- backgrounds
_BG = {}
WALLC = {"walls": ((255, 226, 190), (250, 200, 160)), "icing": ((206, 232, 255), (170, 210, 245)),
         "sweets": ((255, 214, 230), (250, 182, 206)), "share": ((222, 212, 255), (196, 182, 245)),
         "outro": ((70, 72, 140), (110, 92, 160))}
def bg_img(key):
    if key in _BG: return _BG[key]
    top, bot = WALLC[key]
    img = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90):
        d.rectangle([x, 420, x + 36, 1160], fill=lighter(top, 10) if key != "outro" else darker(top, 8))
    night = key in ("share", "outro")
    # window (left) with snowy garden
    x0, y0, x1, y1 = 70, 520, 380, 820
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 18, fill=WHITE)
    sky = vgrad((30, 40, 100), (80, 70, 150), x1 - x0, y1 - y0) if night else vgrad((150, 205, 255), (215, 238, 255), x1 - x0, y1 - y0)
    img.paste(sky, (x0, y0))
    d = ImageDraw.Draw(img)
    if night:
        stars_field(d, 18, (x0 + 10, y0 + 10, x1 - 10, y0 + 170), 4, 3)
        d.ellipse([x1 - 90, y0 + 30, x1 - 40, y0 + 80], fill=(255, 248, 210))
    else:
        cloud(d, x0 + 90, y0 + 70, 0.6)
    pine(d, x0 + 70, y1 - 30, 0.55, (40, 110, 80)); pine(d, x1 - 70, y1 - 25, 0.7, (50, 130, 90))
    d.rectangle([x0, y1 - 40, x1, y1], fill=SNOW)
    d.rectangle([x0 + (x1 - x0) / 2 - 6, y0, x0 + (x1 - x0) / 2 + 6, y1], fill=WHITE)
    d.rectangle([x0, y0 + (y1 - y0) / 2 - 6, x1, y0 + (y1 - y0) / 2 + 6], fill=WHITE)
    for k in range(5):   # frost corners
        d.ellipse([x0 - 6 + 14 * k, y1 - 22 - 4 * k, x0 + 16 + 14 * k, y1 - 2 - 4 * k], fill=(240, 248, 255))
    # garland swag with bows
    pts = [(k * 30, 440 + 40 * math.sin(math.pi * ((k * 30) % 360) / 360)) for k in range(37)]
    d.line(pts, fill=(40, 120, 70), width=16)
    for k, (x, y) in enumerate(pts[::6]):
        d.polygon([(x, y), (x - 22, y - 14), (x - 22, y + 14)], fill=RED); d.polygon([(x, y), (x + 22, y - 14), (x + 22, y + 14)], fill=RED)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(190, 40, 50))
    # little framed picture top right
    d.rectangle([840, 520, 990, 640], fill=(170, 110, 70)); d.rectangle([852, 532, 978, 628], fill=(255, 250, 235))
    d.polygon(star_pts(915, 582, 34, 0.45), fill=GOLD)
    # floor
    d.rectangle([0, 1150, W, H], fill=(196, 140, 92))
    for y in range(1150, H, 70): d.line([(0, y), (W, y)], fill=(176, 122, 78), width=3)
    # craft table
    d.polygon([(410, 1070), (1080, 1070), (1080, 1195), (380, 1195)], fill=(214, 160, 104))
    for y in (1100, 1135, 1170): d.line([(400, y), (1080, y)], fill=(198, 144, 92), width=2)
    d.rectangle([380, 1195, W, 1230], fill=(160, 100, 60))
    d.rectangle([400, 1230, 440, 1700], fill=(150, 94, 56))
    _BG[key] = img
    return img

# ---------------------------------------------------------------- HOUSE STEPS strip
STRIP_Y = 330
SLOT_X = [300, 460, 620, 780]

@functools.lru_cache(None)
def icon(th, size):
    def f(d, s):
        k = s * size / 100
        if th == "walls":
            d.polygon([(20 * k, 52 * k), (50 * k, 18 * k), (80 * k, 52 * k), (80 * k, 92 * k), (20 * k, 92 * k)], fill=GINGER, outline=(90, 50, 26))
            d.polygon([(12 * k, 56 * k), (50 * k, 12 * k), (88 * k, 56 * k), (78 * k, 56 * k), (50 * k, 26 * k), (22 * k, 56 * k)], fill=CHOC)
            d.rectangle([42 * k, 66 * k, 58 * k, 92 * k], fill=CHOC)
        elif th == "icing":
            d.polygon([(50 * k, 94 * k), (22 * k, 30 * k), (78 * k, 30 * k)], fill=(240, 248, 255), outline=(120, 160, 200))
            d.ellipse([20 * k, 18 * k, 80 * k, 42 * k], fill=(200, 230, 255), outline=(120, 160, 200))
        elif th == "sweets":
            gumdrop(d, 34 * k, 66 * k, 22 * k, RED); gumdrop(d, 68 * k, 50 * k, 20 * k, GREEN)
        else:
            heart_cookie(d, 50 * k, 50 * k, 36 * k)
    return aa_layer((size, size), f)

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(255, 240, 226))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, th in enumerate(THEMES):
        x = SLOT_X[k]
        if focus == th:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=TCOL[th])
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE, outline=(235, 205, 180), width=4)
        ft = fill_t(th)
        if t >= ft:
            p = min(1.0, pop_in(t, ft, 0.4))
            if p > 0.05:
                ic = icon(th, 84)
                if p < 0.999:
                    ic = ic.resize((max(1, int(ic.width * p)), max(1, int(ic.height * p))), Image.LANCZOS)
                comp(img, ic, x - ic.width / 2, STRIP_Y - ic.height / 2)
                d = ImageDraw.Draw(img)
                d.ellipse([x + 26, STRIP_Y + 8, x + 62, STRIP_Y + 44], fill=GREEN, outline=WHITE, width=3)
                d.line([(x + 35, STRIP_Y + 26), (x + 42, STRIP_Y + 34), (x + 54, STRIP_Y + 18)], fill=WHITE, width=5)
        else:
            outlined(d, (x, STRIP_Y + 2), str(k + 1), font(60, True), (240, 215, 195), stroke=(225, 195, 170), sw=3, anchor="mm")

def role_at(th, t):
    r = -1
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(84 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = max(0, role_at(th, t))
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"four": ORANGE, "brown": (200, 120, 60), "walls": ORANGE, "tall": YEL, "wobble": PINK, "fall": RED,
        "roof": (200, 120, 60), "one": ICE, "two": ICE, "click": YEL, "gingerbread": ORANGE, "house": PINK,
        "quick": YEL, "squeeze": ICE, "icing": ICE, "white": WHITE, "snow": ICE, "drippy": ICE, "row": ICE,
        "door": GREEN, "snowy": ICE, "more": YEL, "red": RED, "yellow": YEL, "green": GREEN, "blue": BLUE,
        "gumdrop": PINK, "buttons": PINK, "candy": RED, "canes": RED, "gate": GREEN, "lollipops": PINK,
        "count": YEL, "eight": YEL, "sprinkle": WHITE, "sugar": WHITE, "shake": LAV, "tiny": PINK, "make": YEL,
        "friends": GREEN, "see": YEL, "you": PINK, "me": PINK, "too": YEL, "made": GREEN}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), WHITE)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
PIP_X = 260
def scene_walls(t):
    th = "walls"
    img = bg_img(th).copy()
    board(img)
    draw_house(img, t)
    wa, wb = wobble_span()
    flip = None; lean = 0; joy = False
    wts = wall_times()
    if wts[0] - 0.5 <= t < wts[3] + 0.2: flip = 60; lean = -4
    if wa <= t < wb: flip = 95 if t < wb - 0.5 else 60; lean = -8 * math.sin(2 * math.pi * 2.2 * (t - wa))
    if wb - 0.5 <= t < wb + 0.6: flip = 60; lean = -10
    rt = roof_times()
    if rt[0] - 0.5 <= t < click_t() + 0.3: flip = 60
    if t >= built_t() - 0.1: joy = True; flip = 120 if t < built_t() + 1.2 else None
    pip_std(img, t, PIP_X, GROUND, 0.72, flip=flip, joy=joy, lean=lean)
    for k, st in enumerate(wts):
        badge(img, t, st, [705, 640, 870, 560][k], [745, 870, 860, 900][k], k + 1, [ORANGE, PINK, GREEN, BLUE][k]) if t < line_e(th, 0) + 0.6 else None
    sound_bubble(img, t, wa, "WOBBLE!", 560, 650, PINK, 1.0, 70)
    sound_bubble(img, t, wb - 0.35, "HOLD IT!", 330, 720, ORANGE, 1.0, 62)
    for k, st in enumerate(rt):
        badge(img, t, st, [880, 600][k], [740, 760][k], k + 1, [RED, PURP][k]) if t < click_t() + 0.8 else None
    burst2(img, t, click_t(), "CLICK!", 760, 640, YEL, 0.9, 96, DEEP)
    twinkles(img, t, built_t(), (520, 720, 940, 1080), 12, 1.4, 3)
    burst2(img, t, built_t() + 0.1, "TA-DA!", 700, 640, ORANGE, 1.4, 100, DEEP)
    draw_label(img, t, th)
    return img

def ice_tip(t):
    """where the piping bag nozzle is now (icing verse), or None."""
    a, b = icing_span()
    if a - 0.2 <= t < b + 0.2:
        q = prog(t, a - 0.1, b - a + 0.1); i = min(len(ICE_PTS) - 1, int(q * (len(ICE_PTS) - 1)))
        return ICE_PTS[i], -30
    a, b = drip_span()
    if a - 0.2 <= t < b + 0.2:
        q = prog(t, a - 0.1, b - a + 0.1); i = min(len(DRIP_PTS) - 1, int(q * (len(DRIP_PTS) - 1)))
        x, y = DRIP_PTS[i]; return (x, y - 4), -30
    a, b = frame_span()
    if a - 0.2 <= t < b + 0.2:
        q = prog(t, a - 0.1, b - a + 0.1)
        if q < 0.5:
            ang = math.radians(180 + 360 * q)
            return (700 + 33 * math.cos(ang), 1050 + 33 * math.sin(ang)), -20
        q2 = (q - 0.5) / 0.5
        return ((626, 957) if q2 < 0.4 else ((774, 957) if q2 < 0.8 else (700, 865))), -20
    a, b = snow_span()
    if a - 0.2 <= t < b - 0.2:
        q = prog(t, a, b - a)
        return (700 + 80 * q, 790 - 30 * q), -30
    return None

def scene_icing(t):
    th = "icing"
    img = bg_img(th).copy()
    board(img)
    board_snow(img, t)
    draw_house(img, t)
    tip = ice_tip(t)
    flip = 60 if tip else None
    joy = t >= wt1(th, 3, "more", 1)
    if joy: flip = 120
    pip_std(img, t, PIP_X, GROUND, 0.72, flip=flip, joy=joy, lean=-4 if tip else 0)
    if tip:
        (x, y), ang = tip
        piping_bag(img, x, y, ang, 0.5 + 0.5 * math.sin(t * 14))
    sound_bubble(img, t, wt1(th, 0, "squeeze"), "SQUEEZE!", 400, 650, ICE, 1.0, 70)
    sound_bubble(img, t, line_t(th, 1), "DRIP, DRIP!", 420, 650, ICE, 1.2, 66)
    a, b = snow_span()
    snowfall(img, t, _sm((t - a) / 0.6) * (1 - _sm((t - verse_e(th) + 0.6) / 0.6)), 4, 440, 1060, 30)
    burst2(img, t, wt1(th, 3, "more", 1), "SO SNOWY!", 560, 640, ICE, 1.3, 90, DEEP)
    twinkles(img, t, wt1(th, 3, "more", 1), (520, 740, 940, 1080), 10, 1.4, 4)
    draw_label(img, t, th)
    return img

def scene_sweets(t):
    th = "sweets"
    img = bg_img(th).copy()
    board(img)
    board_snow(img, t)
    draw_house(img, t)
    board_items(img, t)
    dts = drop_times()
    flip = None; joy = False
    if dts[0] - 0.3 <= t < dts[3] + 0.4: flip = 60
    lts = lolly_times()
    cnt = sum(1 for st in lts if t >= st)
    if cnt == 8: joy = True; flip = 120 if t < lts[-1] + 1.0 else None
    pip_std(img, t, PIP_X, GROUND, 0.72, flip=flip, joy=joy)
    names = ["RED!", "YELLOW!", "GREEN!", "BLUE!"]
    for k, st in enumerate(dts):
        x, y = gum_pos(k)
        burst2(img, t, st, names[k], [430, 520, 860, 900][k], 640, GUM_COL[k], 0.7, 74, DEEP)
    for k, st in enumerate(button_times()):
        (x0, y0), (x1, y1) = BUTTONS[k]
        ring_hl(img, t, st, st + 0.5, (x0 + x1) / 2, y0, 34, PINK)
    sound_bubble(img, t, button_times()[0], "TWO BY TWO!", 400, 650, PINK, 1.6, 62)
    for k, st in enumerate(cane_times()):
        ring_hl(img, t, st, st + 0.5, CANE_X[k], 1090, 44, RED)
    burst2(img, t, gate_t(), "GATE!", 700, 700, GREEN, 0.8, 70, DEEP)
    # big count number next to Pip
    for k, st in enumerate(lts):
        if st <= t < (lts[k + 1] if k < 7 else st + 1.4):
            p = pop_in(t, st, 0.3)
            d = ImageDraw.Draw(img)
            outlined(d, (470, 700), str(k + 1), font(max(10, int(150 * min(1.15, p))), True), LOLLY_COL[k], stroke=WHITE, sw=12, anchor="mm")
            ring_hl(img, t, st, st + 0.35, LOLLY_X[k], 1127, 32, LOLLY_COL[k])
    if cnt == 8:
        burst2(img, t, lts[-1] + 0.1, "8 LOLLIPOPS!", 640, 610, PINK, 1.5, 82, DEEP)
    draw_label(img, t, th)
    return img

def scene_share(t):
    th = "share"
    img = bg_img(th).copy()
    board(img)
    board_snow(img, t)
    draw_house(img, t)
    board_items(img, t, final=True)
    sts = shake_times(); sp = sprinkle_t()
    fts = friend_times(); gts = give_times(); ct = cookie_t()
    # sugar shaker over the house
    if sp - 0.4 <= t < sts[-1] + 0.8:
        p = ease_back(min(1, (t - (sp - 0.4)) / 0.4))
        sh = pulse(t, sts, 0.3)
        shaker(img, 760 + 18 * sh, 640 - 60 * (1 - p) - 20 * sh, 150 + 15 * sh * (1 if int(t * 30) % 2 else -1))
        sugar_fall(img, t, sp, sts[-1] + 0.4 - sp, 600, 900, 700, 960, 70, 5)
    for k, st in enumerate(sts):
        sound_bubble(img, t, st, "SHAKE!", [380, 520, 660][k], [650, 610, 650][k], LAV, 0.5, 60)
    if lights_t() <= t < lights_t() + 3.0:
        ems = [(lights_t() + 0.3 + k * 0.45, 857, 770) for k in range(int((min(t, lights_t() + 3) - lights_t()) / 0.45) + 1)]
        puffs(img, t, ems, 0.55, 1.4, (-40, -150))
    burst2(img, t, lights_t() + 0.1, "COSY!", 640, 640, YEL, 1.2, 90, DEEP)
    # friends hop in from the left
    bq = _sm((t - (fts[0] - 0.5)) / 0.6); cq = _sm((t - (fts[1] - 0.5)) / 0.6)
    joy = t >= gts[1]
    if bq > 0:
        draw_bunny(img, t, -120 + 230 * bq, GROUND, 0.56, "up" if joy or (fts[0] <= t < fts[0] + 0.8) else "down",
                   hop=hop_arc(t, [fts[0] - 0.4, fts[0]] + ([gts[1]] if joy else []), 0.4, 50))
    pip_std(img, t, 360, GROUND, 0.72, flip=120 if (sp - 0.4 <= t < sts[-1] + 0.6 or joy) else (60 if ct <= t < gts[1] + 0.4 else None), joy=joy or lights_t() <= t < lights_t() + 1.2)
    if cq > 0:
        draw_chick(img, t, -80 + 290 * cq, GROUND + 4, 0.62, wing=joy, hop=hop_arc(t, [fts[1] - 0.4, fts[1]], 0.4, 45))
    sound_bubble(img, t, fts[0], "COME AND SEE!", 300, 700, GREEN, 1.3, 60)
    # heart cookies
    cookie_plate(img, t, 500, 1100)
    cookie_fly(img, t, gts[0], (466, 1088), (115, 1000), 0.6)
    cookie_fly(img, t, gts[0] + 0.15, (500, 1088), (210, 1080), 0.6)
    cookie_fly(img, t, gts[1], (534, 1088), (395, 1010), 0.5)
    sound_bubble(img, t, gts[0], "FOR YOU!", 320, 700, PINK, 1.0, 64)
    hearts_up(img, t, gts[1] + 0.2, 260, 900, 1.6, 7, 9)
    burst2(img, t, gts[1] + 0.3, "SHARING IS CARING!", 540, 620, PINK, 1.8, 70, DEEP)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("walls").copy()
    board(img)
    board_snow(img, 1e9)
    draw_house(img, 1e9, lights=0.0, skip_red=True, wob=False)
    board_items(img, 1e9, final=True)
    # red gumdrop drops onto the roof in the first second
    lay = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); gumdrop(ImageDraw.Draw(lay), 40, 50, 22, RED)
    gx, gy = gum_pos(0)
    q = _sm(t / 0.6)
    bounce = 10 * math.sin(math.pi * min(1, max(0, (t - 0.6) / 0.25)))
    put(img, lay.resize((40, 40), Image.LANCZOS) if True else lay, gx, gy - 300 * (1 - q) - bounce + 5)
    if t < 1.2: twinkles(img, t, 0.0, (520, 740, 940, 1080), 12, 1.2, 2)
    burst2(img, t, 0.62, "PLINK!", 520, 700, RED, 0.6, 64, DEEP)
    joy = t >= TITLE_T[-1]
    pip_std(img, t, PIP_X, GROUND, 0.74, flip=(120 if joy else (60 if t < 0.9 else None)), joy=joy)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        outlined(d, (540, 125), "PIP'S", fit_font(d, "PIP'S", int(116 * sc), 1000), PIPC, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), "PIP'S", fit_font(d, "PIP'S", int(116 * sc), 1000), PIPC, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 255), "GINGERBREAD HOUSE!", fit_font(d, "GINGERBREAD HOUSE!", int(110 * sc), 1000), ORANGE, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Build it! Decorate it! Share it!"
        outlined(d, (540, 362), s3, fit_font(d, s3, int(58 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Can you build a gingerbread house?"
        outlined(d, (540, 250), s, fit_font(d, s, int(80 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

CARDS = [("WALLS!", ORANGE, ("outro", 0, "walls")), ("ICING!", ICE, ("outro", 0, "icing")), ("CANDY!", PINK, ("outro", 0, "candy")), ("SHARE!", LAV, ("outro", 1, "you"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("outro").copy()
    board(img)
    board_snow(img, 1e9)
    draw_house(img, 1e9, lights=1.0, wob=False)
    board_items(img, 1e9, final=True)
    marks = [wt1(*c[2]) for c in CARDS]
    joy = t >= marks[3] - 0.1
    draw_bunny(img, t, 110, GROUND, 0.56, "up" if joy else "down", hop=hop_arc(t, marks, 0.38, 50))
    pip_std(img, t, 360, GROUND, 0.72, flip=120 if joy else None, joy=joy, lift=hop_arc(t, marks, 0.38, 60))
    draw_chick(img, t, 210, GROUND + 4, 0.62, wing=joy, hop=hop_arc(t, marks, 0.38, 50))
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02: continue
        x = [300, 780, 300, 780][k]; y = [560, 560, 680, 680][k]
        dd = ImageDraw.Draw(img)
        f = font(max(10, int(56 * min(1.15, p))), True)
        tw = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw / 2 - 30, y - 44 * p, x + tw / 2 + 30, y + 44 * p], 26, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=6, anchor="mm")
    confetti(img, t, marks[3] - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, None)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 105), "GINGERBREAD HOUSE!", fit_font(d, "GINGERBREAD HOUSE!", int(100 * (0.6 + 0.4 * q)), 1000), ORANGE, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Made by YOU!"
        outlined(d, (540, 200), s2, fit_font(d, s2, 62, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "walls": scene_walls, "icing": scene_icing, "sweets": scene_sweets, "share": scene_share}

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    draw_lyrics(img, t)
    if t < 0.3 or t > DUR - 0.4:
        a = t / 0.3 if t < 0.3 else max(0, (DUR - t) / 0.4)
        img = Image.blend(Image.new("RGBA", img.size, (255, 255, 255, 255)), img, a)
    return img.convert("RGB")

def frame_at(t):
    for name, b0, b1 in SCENES:
        if b0 * BAR <= t < b1 * BAR:
            return scene_frame(name, t)
    return scene_frame("outro", t)

def render_scene(name, b0, b1, outdir):
    final = os.path.join(outdir, f"{name}.mp4")
    tmp = os.path.join(outdir, f"{name}.tmp.mp4")
    f0, f1 = round(b0 * BAR * FPS), round(b1 * BAR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(scene_frame(name, fi / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    return final

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "frames":
        for t in map(float, sys.argv[3:]):
            frame_at(t).save(os.path.join(out, f"f_{t:05.2f}.jpg"), quality=88)
    elif mode == "audio":
        make_audio(os.path.join(out, "song.wav"))
    elif mode == "scene":
        sc = next(s for s in SCENES if s[0] == sys.argv[3])
        render_scene(*sc, out)
