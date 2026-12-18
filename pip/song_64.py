"""Sing with Pip #64 — "Good Manners at Granny's!" — original ROUTINE song for the Christmas-visit season:
the 4 steps of a polite visit to Granny's house, no refrain, a MANNERS STEPS strip ticks one step per verse.
V1 HELLO at the door (KNOCK x3 on the wreath door, TAP TAP footsteps, door swings open, Granny, big hello + hug),
V2 HAT, SCARF & BOOTS OFF (wipe feet on the WELCOME mat, scarf + woolly hat fly onto the coat hooks, red boots
hop onto the shoe rack next to Bunny's and Chicky's, Granny says it's cosy inside),
V3 PLEASE & THANK YOU at the table (Granny's pot of jollof rice + steam, PLEASE! magic sparkle, plate slides along
the table and fills, THANK YOU! + YUM!), V4 TIDY, SHARE & GOODBYE (toys hop into the basket, tangerines shared with
Bunny + Chicky, wave, blown-kiss heart flies to Granny, THANK YOU, GRANNY!).
Original rhyme, original tune (Eb major, 72 BPM in a lilting 12/8, "music-box parlour lilt": music-box triplet
arpeggios, pizzicato cello bass on 1 + 3, felt-piano chord swells, egg-shaker triplets, finger-cymbal + rim on 2 + 4,
warm flute answer licks; door knocks, doorbell, footstep taps, hook clinks, boot thunks, magic-word chimes).
Verses I-iii7-IVmaj7-ivm6 (Eb-Gm7-Abmaj7-Abm6), intro IV-V, outro IV-ivm6-I.
Intro hook = DING-DONG doorbell + KNOCK KNOCK on Granny's door in the first second, hook text "Can you use your manners?".
NEW kit: Granny's porch (wreath door that swings open, porch lamp, fairy-light eave, snowy shrubs), hallway (coat hooks,
shoe rack, WELCOME mat), dining room (table, jollof pot with lid + steam, plates), living room (toy basket, ball, drum,
ring stacker, tangerine bowl), Pip's winter outfit (woolly hat, striped scarf, red boots) that comes off in V2,
Granny Penguin (from #35), MANNERS STEPS strip.
Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 72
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
JOLLOF = (232, 96, 40)
THEMES = ["hello", "off", "table", "bye"]
TNAME = {"hello": "1. SAY HELLO!", "off": "2. HAT & BOOTS OFF!", "table": "3. PLEASE & THANK YOU!", "bye": "4. TIDY UP & SAY BYE!"}
TCOL = {"hello": (255, 120, 170), "off": (80, 200, 150), "table": ORANGE, "bye": (150, 130, 255)}
SUB = {"hello": ["Knock, knock, knock!", "Tap... tap... tap... who's coming?", "Hello, Granny!", "A big warm hug!"],
       "off": ["Wipe, wipe, wipe!", "Scarf on a hook, hat on a hook!", "Boots side by side!", "Cosy and warm!"],
       "table": ["Yummy jollof rice!", "The magic word: PLEASE!", "Here comes the plate!", "Say THANK YOU!"],
       "bye": ["Toys in the basket!", "Sharing is caring!", "Wave and blow a kiss!", "Thank you, Granny!"]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Eb major; line chords Eb | Gm7 | Abmaj7 | Abm6)
M1 = ["A#4", "D#5", "G5", "F5", "D#5", "G5", "A#5"]
M2 = ["D5", "F5", "G5", "A#5", "G5", "F5", "D5"]
M3 = ["C5", "D#5", "G#5", "G5", "D#5", "C5", "D#5"]
M4 = ["D#5", "F5", "D#5", "B4", "G#4", "A#4", "D#5"]
MO1 = ["G#4", "C5", "D#5", "G#5", "G5", "F5", "D#5"]
MO2 = ["F5", "D#5", "B4", "C5", "A#4", "G4", "D#5"]
VERSES = [
    ("hello", ["Knock, knock, knock on Gran-ny's door,", "Hear her foot-steps on the floor!", "Smile and say a big hel-lo,", "Hug-gy hug from head to toe!"]),
    ("off", ["Wipe your feet up-on the mat,", "Hang your scarf and hang your hat,", "Line your shoes up, side by side,", "Gran-ny's house is warm in-side!"]),
    ("table", ["Gran-ny made some jol-lof rice!", "Ask with please, it's al-ways nice!", "When she pass-es you the plate,", "Say thank you, the food is great!"]),
    ("bye", ["Help to ti-dy up the toys,", "Share with all the girls and boys!", "Wave good-bye and blow a kiss,", "Thank you, Gran-ny, for all this!"]),
]
OUTRO = ["Hel-lo, please and thank you too,", "Good man-ners, from me to you!"]
TITLE_WORDS = ["Good", "Manners", "at", "Granny's!"]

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

SCENES = [("intro", 0, 2), ("hello", 2, 6), ("off", 6, 10), ("table", 10, 14), ("bye", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.2 * E for k in range(4)]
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

def knock_times():
    return [wt1("hello", 0, "knock", k) for k in range(3)]

def step_times():
    L = line_of("hello", 1)
    a = wt1("hello", 1, "footsteps"); b = we1("hello", 1, "floor")
    return [a + (b - a) * k / 4 for k in range(4)]

def door_open_t(): return wt1("hello", 2, "smile") - 0.35
def hug_t(): return wt1("hello", 3, "huggy")
def scarf_t(): return wt1("off", 1, "scarf")
def hat_t(): return wt1("off", 1, "hat")
def boots_t(): return wt1("off", 2, "shoes")
def lid_t(): return wt1("table", 0, "made")
def please_t(): return wt1("table", 1, "please")
def pass_t(): return wt1("table", 2, "passes")
def thanks_t(): return wt1("table", 3, "thank")
def toy_times(): return [wt1("bye", 0, w) for w in ("help", "tidy", "toys")]
def share_times(): return [wt1("bye", 1, w) for w in ("girls", "boys")]
def kiss_t(): return wt1("bye", 2, "kiss")

def sfx_events():
    ev = []
    for k, st in enumerate(knock_times()): ev.append((st, ("knock", k)))
    for k, st in enumerate(step_times()): ev.append((st, ("step", k)))
    ev.append((door_open_t(), ("door", 0)))
    ev.append((wt1("hello", 2, "hello"), ("chime", 0)))
    ev.append((hug_t(), ("heart", 0)))
    for k, w in enumerate(("wipe", "mat")): ev.append((wt1("off", 0, w), ("wipe", k)))
    ev.append((scarf_t(), ("whoosh", 0))); ev.append((scarf_t() + 0.45, ("clink", 0)))
    ev.append((hat_t(), ("whoosh", 1))); ev.append((hat_t() + 0.45, ("clink", 1)))
    ev.append((boots_t(), ("whoosh", 2)))
    for k, w in enumerate(("side", "side")): ev.append((wt1("off", 2, w, k), ("thunk", k)))
    ev.append((wt1("off", 3, "warm"), ("heart", 1)))
    ev.append((lid_t(), ("lid", 0)))
    ev.append((please_t(), ("magic", 0)))
    ev.append((pass_t(), ("slide", 0)))
    ev.append((wt1("table", 2, "plate"), ("clink", 2)))
    ev.append((thanks_t(), ("magic", 1)))
    ev.append((wt1("table", 3, "great"), ("heart", 2)))
    for k, st in enumerate(toy_times()): ev.append((st, ("plink", k)))
    for k, st in enumerate(share_times()): ev.append((st, ("pop", k)))
    ev.append((kiss_t(), ("kiss", 0)))
    ev.append((wt1("bye", 3, "granny"), ("tada", 0)))
    for k, w in enumerate(("hello", "please", "thank")): ev.append((wt1("outro", 0, w), ("ping", k)))
    ev.append((wt1("outro", 1, "manners"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
TRIP = BAR / 12           # 12/8 lilt: 4 dotted-quarter beats x 3 triplet eighths

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(64)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def mbox(m, d=0.9):      # music-box tine: bright sine + inharmonic tine partials, fast attack
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14) + 0.18 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 7)
        return y * np.exp(-t * 3.2) * np.minimum(1, t / 0.0015)
    @functools.lru_cache(None)
    def pizz(m, d=0.7):      # pizzicato cello
        t = T(d); f = midi_f(m)
        y = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (5 + 3 * h)) for h, a in ((1, 1), (2, 0.5), (3, 0.22), (4, 0.1)))
        return y * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def felt(m, d=1.6):      # soft felt piano swell
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3) + 0.1 * np.sin(6 * np.pi * f * t) * np.exp(-t * 5)
        return y * np.minimum(1, t / 0.03) * np.exp(-t * 1.6) * np.clip((d - t) / 0.2, 0, 1)
    @functools.lru_cache(None)
    def flute(m, d=0.35):
        t = T(d); f = midi_f(m) * (1 + 0.005 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.12))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
        br = np.random.default_rng(int(m)).standard_normal(len(t)) * 0.04
        return (y + br) * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.6):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 48 + 40 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def shaker(k=0):
        t = T(0.09); return noise_hp(0.09, 2, 300 + k) * np.sin(np.pi * t / 0.09) ** 2
    @functools.lru_cache(None)
    def rim(k=0):
        t = T(0.08); return (np.sin(2 * np.pi * 1700 * t) * 0.6 + noise_hp(0.08, 3, 400 + k) * 0.5) * np.exp(-t * 60)
    @functools.lru_cache(None)
    def fcym(k=0):           # finger cymbal
        t = T(0.8); return sum(np.sin(2 * np.pi * fr * t + j) for j, fr in enumerate((3150, 4720, 6020))) * np.exp(-t * 5) * 0.3
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def whoosh(d=0.5, seed=None):
        t = T(d); return noise_lp(d, 7, seed) * np.sin(np.pi * t / d) ** 2 * 1.5
    @functools.lru_cache(None)
    def knock(k=0):          # knuckle on a wooden door
        t = T(0.18); f = 180 + 40 * k
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 38) + 0.6 * noise_lp(0.18, 6, 500 + k) * np.exp(-t * 70)
        return y
    @functools.lru_cache(None)
    def step(k=0):
        t = T(0.12); return (np.sin(2 * np.pi * (130 + 10 * k) * t) * 0.8 + noise_lp(0.12, 5, 600 + k) * 0.4) * np.exp(-t * 45)
    def bell(f, d=1.3):
        t = T(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 4)) * np.exp(-t * 2.6)
    def slide_up(d=0.6, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        y = np.sin(2 * np.pi * np.cumsum(f) / SR)
        return y * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.1, 0, 1)
    def creak(d=0.6):
        t = T(d); f = 300 + 120 * np.sin(2 * np.pi * 2.2 * t)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + np.sin(2 * np.pi * np.cumsum(f) / SR)
        return y * np.sin(np.pi * t / d) * 0.3
    def chimes(st, g=0.03):
        for j, m in enumerate([N["D#6"], N["G6"], N["A#6"], N["D#7"]]): add(glock(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("A#4", "D#5", "G5", "A#5")): add(flute(N[m], 0.3 if j < 3 else 1.0), st + j * 0.08, 0.06)
        add(cymbal(1.3), st + 0.24, 0.035); chimes(st + 0.24, 0.025)

    CH = {"Eb": (63, 67, 70, 74), "Gm7": (62, 65, 67, 70), "Ab": (60, 63, 67, 68), "Abm": (59, 63, 65, 68), "Bb": (62, 65, 68, 70)}
    ROOT = {"Eb": 39, "Gm7": 43, "Ab": 44, "Abm": 44, "Bb": 46}
    FIFTH = {"Eb": 46, "Gm7": 38, "Ab": 39, "Abm": 39, "Bb": 41}
    bars = ["Ab", "Bb"] + ["Eb", "Gm7", "Ab", "Abm"] * 4 + ["Ab", "Abm", "Eb"]
    for b, ch in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            cv = CH[ch]
            # music-box triplet arpeggio (up-down over the chord, an octave up)
            pat = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 1]
            for k, j in enumerate(pat):
                add(mbox(cv[j] + 12, 0.8), t0 + k * TRIP, 0.030 if k % 3 else 0.042)
            # pizzicato cello bass on 1 and 3 (+ pickup on the last triplet)
            add(pizz(ROOT[ch], 0.8), t0, 0.32); add(pizz(FIFTH[ch], 0.8), t0 + 2 * Q, 0.26)
            add(pizz(ROOT[ch] + 12, 0.3), t0 + 3 * Q + 2 * TRIP, 0.14)
            # felt-piano chord swell on 1
            for m in cv: add(felt(m - 12 if m > 66 else m, 1.6), t0, 0.022)
            # egg shaker on triplets, rim + finger cymbal 2 + 4, soft kick 1 + 3
            for k in range(12): add(shaker(k % 6), t0 + k * TRIP, 0.05 if k % 3 == 0 else 0.028)
            if b >= 2:
                add(kick(), t0, 0.15); add(kick(), t0 + 2 * Q, 0.11)
                add(rim(0), t0 + Q, 0.07); add(rim(1), t0 + 3 * Q, 0.07)
                if role == 3: add(fcym(0), t0 + 3 * Q, 0.05)
            # warm flute answer licks at the end of lines 1 and 3
            if role in (0, 2) or b == 18:
                lick = [cv[3] + 12, cv[2] + 12, cv[1] + 12] if role == 0 else [cv[1] + 12, cv[2] + 12, cv[3] + 12]
                for j, m in enumerate(lick): add(flute(m, 0.3 if j < 2 else 0.5), t0 + 3 * Q + j * TRIP, 0.04)
        else:
            for j, m in enumerate((51, 63, 67, 70, 74, 75)): add(felt(m, 2.4), t0 + j * 0.05, 0.05)
            add(pizz(39, 1.2), t0, 0.4); add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.03)
    # intro hook: DING-DONG doorbell + KNOCK KNOCK, music-box run, then a tine per title word
    add(bell(midi_f(N["G5"])), 0.0, 0.10); add(bell(midi_f(N["D#5"])), 0.42, 0.10)
    add(knock(0), 0.62, 0.5); add(knock(1), 0.80, 0.5)
    for j, m in enumerate(("D#5", "G5", "A#5", "D#6")): add(mbox(N[m], 0.6), 0.95 + j * 0.09, 0.05)
    for k in range(4):
        add(mbox(N["D#6"] + [0, 4, 7, 12][k], 0.8), TITLE_T[k] + 0.03, 0.07)
    for st, (kind, arg) in sfx_events():
        if kind == "knock": add(knock(arg), st, 0.55); add(knock(arg + 3), st + 0.09, 0.3)
        elif kind == "step": add(step(arg), st, 0.30)
        elif kind == "door": add(creak(0.7), st, 0.10); add(bell(midi_f(N["G6"]), 0.9), st + 0.3, 0.03)
        elif kind == "chime": chimes(st, 0.035)
        elif kind == "heart": add(slide_up(0.5, 600, 1200), st, 0.025); add(glock(N["A#6"], 0.8), st + 0.2, 0.05)
        elif kind == "wipe": add(whoosh(0.35, 20 + arg), st - 0.05, 0.07)
        elif kind == "whoosh": add(whoosh(0.5, 30 + arg), st - 0.05, 0.08)
        elif kind == "clink": add(glock(N["D#7"] - arg * 3, 0.4), st, 0.05)
        elif kind == "thunk": add(step(arg + 2), st, 0.45); add(mbox(N["A#5"] + 5 * arg, 0.5), st, 0.04)
        elif kind == "lid": add(glock(N["G6"], 0.5), st, 0.05); add(whoosh(0.8, 44), st + 0.1, 0.05)
        elif kind == "magic": add(slide_up(0.5, 700, 1800), st - 0.05, 0.025); chimes(st + 0.05, 0.035)
        elif kind == "slide": add(whoosh(0.9, 46), st, 0.06)
        elif kind == "plink": add(mbox(N["D#6"] + [0, 4, 7][arg], 0.5), st, 0.07); add(step(arg), st + 0.25, 0.2)
        elif kind == "pop": add(slide_up(0.25, 500, 900), st, 0.04)
        elif kind == "kiss": add(slide_up(0.35, 900, 1600), st - 0.1, 0.03); add(whoosh(0.8, 50), st, 0.05)
        elif kind == "ping": add(mbox(N["D#6"] + [0, 4, 7, 12][arg % 4], 0.8), st, 0.06)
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


# ---------------------------------------------------------------- Granny Penguin (from #35, unchanged design)
GRAN, GRAN_B, SHAWL = (125, 115, 175), (250, 244, 232), (255, 140, 175)
@functools.lru_cache(None)
def granny_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 90, 398, cx - 15, 436), fill=ORANGE)
        ell(d, s, (cx + 15, 398, cx + 90, 436), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(15 + arms) * side
            px, py = cx + side * 105, 215
            base = [(0, 0), (side * 28, 20), (side * 50, 135), (side * 18, 145), (side * -5, 60)]
            pts = [(px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)) for x, y in base]
            poly(d, s, pts, fill=GRAN)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GRAN)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GRAN_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GRAN_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GRAN_B)
        for dx, dy, r in ((-34, 52, 24), (0, 38, 28), (34, 52, 24)):
            ell(d, s, (cx + dx - r, dy - r, cx + dx + r, dy + r), fill=(245, 245, 252))
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 60, 290), (cx, 335), (cx - 60, 290)], fill=SHAWL)
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 110, 232), (cx - 110, 232)], fill=(235, 100, 145))
        for j in range(9):
            x = cx - 56 + j * 14
            line(d, s, [(x, 300 + 30 * (1 - abs(j - 4) / 4)), (x, 318 + 30 * (1 - abs(j - 4) / 4))], (235, 100, 145), 4)
        ell(d, s, (cx - 14, 222, cx + 14, 250), fill=YEL)
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 18) * s, 122 * s, (ex + 18) * s, 150 * s], 200, 340, fill=NAVY, width=6 * s)
            else:
                ell(d, s, (ex - 18, 110, ex + 18, 152), fill=NAVY)
                ell(d, s, (ex - 3, 116, ex + 9, 128), fill="white")
            d.ellipse([(ex - 32) * s, 100 * s, (ex + 32) * s, 162 * s], outline=(200, 150, 40), width=5 * s)
        line(d, s, [(cx - 8, 128), (cx + 8, 128)], (200, 150, 40), 5)
        ell(d, s, (cx - 82, 165, cx - 52, 183), fill=(255, 160, 180))
        ell(d, s, (cx + 52, 165, cx + 82, 183), fill=(255, 160, 180))
        poly(d, s, [(cx - 22, 162), (cx + 22, 162), (cx, 188)], fill=ORANGE)
        if smile:
            d.arc([(cx - 30) * s, 172 * s, (cx + 30) * s, 206 * s], 20, 160, fill=(170, 40, 60), width=6 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_granny(img, t, cx, ground, scale=0.9, joy=False, smile=True, arms=0, lean=0, lift=0, bob_amp=8, no_shadow=False):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    blink = ((t + 1.3) % 4.1) < 0.12
    if not no_shadow: shadow(img, cx, ground, 250 * scale)
    paste_rot(img, granny_img(joy, blink, smile, int(round(arms / 5) * 5)), cx, ground + 8 + bob - lift, math.sin(math.pi * beat) * 3 + lean, scale)


# ---------------------------------------------------------------- Pip's winter outfit (hat, scarf, boots) — drawn over the unchanged sprite
HAT_R, HAT_W = (220, 50, 70), (255, 250, 250)
SCARF_A, SCARF_B = (60, 170, 110), (255, 255, 255)
BOOT = (215, 45, 60)

def spt(cx, ground, scale, ret, sx, sy):
    """screen point of Pip sprite point (sx, sy) (sprite 380x440, drawn untilted)."""
    return cx + (sx - 190) * scale, ground + 8 + ret - (440 - sy) * scale

def hat_draw(d, x, y, s, ang=0.0):
    """woolly hat; (x, y) = centre of the bottom of the rib band."""
    def R(px, py):
        a = math.radians(ang)
        return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    dome = [R(110 * math.cos(math.pi * (1 - k / 20)), -30 - 92 * math.sin(math.pi * k / 20)) for k in range(21)]
    d.polygon(dome + [R(110, -26), R(-110, -26)], fill=HAT_R)
    for j in (-55, 0, 55):
        d.line([R(j * 0.95, -32), R(j * 0.55, -100)], fill=(190, 35, 55), width=max(1, int(7 * s / 1.0)))
    band = [R(-118, -36), R(118, -36), R(118, 0), R(-118, 0)]
    d.polygon(band, fill=HAT_W)
    for k in range(-5, 6):
        d.line([R(k * 20, -34), R(k * 20, -2)], fill=(225, 225, 235), width=max(1, int(5 * s)))
    bx, by = R(0, -128)
    r = 30 * s
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=HAT_W)

def hat_at(d, x, y, s, ang=0.0):
    # scale the geometry: hat_draw uses unit sizes * s
    def R2(px, py): return px * s, py * s
    a = math.radians(ang)
    def R(px, py):
        px, py = px * s, py * s
        return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    dome = [R(110 * math.cos(math.pi * (1 - k / 20)), -30 - 92 * math.sin(math.pi * k / 20)) for k in range(21)]
    d.polygon(dome + [R(110, -26), R(-110, -26)], fill=HAT_R)
    for j in (-55, 0, 55):
        d.line([R(j * 0.95, -32), R(j * 0.55, -100)], fill=(190, 35, 55), width=max(1, int(7 * s)))
    d.polygon([R(-118, -36), R(118, -36), R(118, 0), R(-118, 0)], fill=HAT_W)
    for k in range(-5, 6):
        d.line([R(k * 20, -34), R(k * 20, -2)], fill=(222, 222, 234), width=max(1, int(5 * s)))
    bx, by = R(0, -128); r = 30 * s
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=HAT_W)

def scarf_band(d, cx, ground, scale, ret):
    x0, y0 = spt(cx, ground, scale, ret, 190 - 116, 206)
    x1, y1 = spt(cx, ground, scale, ret, 190 + 116, 242)
    d.rounded_rectangle([x0, y0, x1, y1], int(18 * scale), fill=SCARF_A)
    w = x1 - x0
    for k in range(1, 6):
        xx = x0 + w * k / 6
        d.line([(xx, y0 + 3), (xx, y1 - 3)], fill=SCARF_B, width=max(2, int(9 * scale)))
    # hanging tail on Pip's left (screen right)
    tx0, ty0 = spt(cx, ground, scale, ret, 190 + 40, 226)
    tx1, ty1 = spt(cx, ground, scale, ret, 190 + 88, 340)
    d.rounded_rectangle([tx0, ty0, tx1, ty1], int(12 * scale), fill=SCARF_A)
    for k in range(1, 4):
        yy = ty0 + (ty1 - ty0) * k / 4
        d.line([(tx0 + 2, yy), (tx1 - 2, yy)], fill=SCARF_B, width=max(2, int(9 * scale)))
    for k in range(4):
        fx = tx0 + 6 * scale + k * (tx1 - tx0 - 12 * scale) / 3
        d.line([(fx, ty1), (fx, ty1 + 16 * scale)], fill=SCARF_A, width=max(2, int(6 * scale)))

def scarf_hang(d, x, y, s, ang=0.0):
    """scarf folded over a hook: (x, y) = the fold at the top."""
    a = math.radians(ang)
    def R(px, py):
        px, py = px * s, py * s
        return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    for side, ln in ((-1, 230), (1, 190)):
        x0 = 0 if side > 0 else -52
        pts = [R(x0, 0), R(x0 + 52, 0), R(x0 + 52, ln), R(x0, ln)]
        d.polygon(pts, fill=SCARF_A if side > 0 else darker(SCARF_A, 18))
        for k in range(1, 5):
            yy = ln * k / 5
            d.line([R(x0 + 2, yy), R(x0 + 50, yy)], fill=SCARF_B, width=max(2, int(10 * s)))
        for k in range(4):
            fx = x0 + 6 + k * 13
            d.line([R(fx, ln), R(fx, ln + 18)], fill=SCARF_A, width=max(2, int(6 * s)))
    d.ellipse([*R(-30, -16), *R(30, 16)], fill=SCARF_A) if False else None

def boot_draw(d, x, yb, s, col=BOOT, mirror=1):
    """one welly boot; (x, yb) = bottom centre."""
    w, h = 92 * s, 96 * s
    d.rounded_rectangle([x - w / 2, yb - h, x + w / 2 - 6 * s, yb], int(14 * s), fill=col)
    tx = x + mirror * 18 * s
    d.ellipse([tx - 34 * s, yb - 44 * s, tx + 34 * s, yb + 2 * s], fill=col)
    d.rectangle([x - w / 2 - 4 * s, yb - 8 * s, x + w / 2 + 10 * s, yb], fill=darker(col, 50))
    d.rounded_rectangle([x - w / 2 - 6 * s, yb - h - 4 * s, x + w / 2, yb - h + 20 * s], int(8 * s), fill=WHITE)
    d.ellipse([x - 20 * s, yb - 70 * s, x - 6 * s, yb - 56 * s], fill=lighter(col, 70))

def boots_on_pip(d, cx, ground, scale, ret):
    for side in (-1, 1):
        x, yb = spt(cx, ground, scale, ret, 190 + side * 55, 438)
        boot_draw(d, x, yb, scale, BOOT, side)

def outfit(img, cx, ground, scale, ret, hat=True, scarf=True, boots=True):
    d = ImageDraw.Draw(img)
    if boots: boots_on_pip(d, cx, ground, scale, ret)
    if scarf: scarf_band(d, cx, ground, scale, ret)
    if hat:
        x, y = spt(cx, ground, scale, ret, 190, 74)
        hat_at(d, x, y, scale)

def arc_pt(p0, p1, q, h=200):
    q = _sm(q)
    return p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q - h * math.sin(math.pi * q)

def pip_at(img, t, x, ground, scale, hat=False, scarf=False, boots=False, **kw):
    kw.setdefault("sway", 0 if (hat or scarf or boots) else 4)
    kw.setdefault("bob_amp", 12)
    ret, tilt = draw_pip(img, t, x, ground, scale, **kw)
    if hat or scarf or boots:
        outfit(img, x, ground, scale, ret, hat, scarf, boots)
    return ret


# ---------------------------------------------------------------- shared bits
GROUND = 1235
DOOR_X, DOOR_W, DOOR_T, DOOR_B = 330, 260, 640, 1170

LIGHTS = [(40 + k * 62, 512 + 14 * math.sin(k * 1.1)) for k in range(17)]
LIGHT_COL = [RED, YEL, BLUE, GREEN, PINK, ORANGE]
def fairy_lights(img, t, pts=LIGHTS, wire=(40, 70, 50)):
    beat = t / (2 * E)
    d = ImageDraw.Draw(img)
    d.line(pts, fill=wire, width=4)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k, (x, y) in enumerate(pts):
        c = LIGHT_COL[k % len(LIGHT_COL)]
        on = (k + int(beat)) % 2 == 0
        if on:
            for j in range(3):
                r = 26 - j * 7
                ld.ellipse([x - r, y + 14 - r, x + r, y + 14 + r], fill=c + (45,))
        d.rectangle([x - 5, y, x + 5, y + 7], fill=(80, 80, 90))
        d.ellipse([x - 8, y + 5, x + 8, y + 26], fill=c if on else darker(c, 70))
    img.alpha_composite(lay)

def wreath(d, x, y, r):
    for k in range(18):
        a = 2 * math.pi * k / 18
        rr = r * 0.28
        cx, cy = x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(30, 120, 70) if k % 2 else (50, 150, 85))
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        cx, cy = x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(220, 30, 50))
    by = y + r * 0.82
    d.polygon([(x, by), (x - 40, by - 24), (x - 40, by + 24)], fill=RED)
    d.polygon([(x, by), (x + 40, by - 24), (x + 40, by + 24)], fill=RED)
    d.ellipse([x - 12, by - 12, x + 12, by + 12], fill=(200, 30, 40))
    d.line([(x - 5, by + 8), (x - 18, by + 56)], fill=RED, width=10); d.line([(x + 5, by + 8), (x + 18, by + 56)], fill=RED, width=10)

def shrub(d, x, base, s=1.0):
    for dx, dy, r in ((-50, -40, 55), (40, -45, 58), (0, -85, 60)):
        d.ellipse([x + (dx - r) * s, base + (dy - r) * s, x + (dx + r) * s, base + (dy + r) * s], fill=(45, 130, 85))
    for dx, dy, r in ((-50, -78, 34), (40, -84, 36), (0, -128, 38)):
        d.chord([x + (dx - r) * s, base + (dy - r) * s, x + (dx + r) * s, base + (dy + r) * s], 180, 360, fill=SNOW)

def window_box(d, x0, y0, x1, y1, night=False, frame=WHITE):
    d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], fill=frame)
    inner = (40, 50, 110) if night else (255, 214, 140)
    d.rectangle([x0, y0, x1, y1], fill=inner)
    if night:
        stars_field(d, 14, (x0 + 10, y0 + 10, x1 - 10, y1 - 60), 3, 4)
        d.ellipse([x0, y1 - 50, x1, y1 + 30], fill=SNOW)
    else:
        d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.55], fill=(255, 226, 165))
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=frame, width=12)
    d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=frame, width=12)
    d.rectangle([x0 - 26, y1 + 12, x1 + 26, y1 + 30], fill=frame)

# ---------------------------------------------------------------- backgrounds (cached)
_BG = {}
def bg_img(key):
    if key in _BG: return _BG[key]
    if key in ("porch", "porch_night"): img = porch_bg(key == "porch_night")
    elif key == "hall": img = hall_bg()
    elif key == "table": img = dining_bg()
    else: img = living_bg()
    _BG[key] = img
    return img

def porch_bg(night):
    img = vgrad((40, 40, 110) if night else (92, 84, 170), (90, 70, 150) if night else (200, 140, 200)).convert("RGBA")
    d = ImageDraw.Draw(img)
    stars_field(d, 40, (0, 0, W, 470), 11, 4)
    if night:
        d.ellipse([820, 395, 900, 475], fill=(255, 245, 200))
    # wall with siding
    d.rectangle([0, 470, W, DOOR_B], fill=(255, 226, 164))
    for y in range(490, DOOR_B, 42):
        d.line([(0, y), (W, y)], fill=(238, 202, 140), width=4)
    # roof eave
    d.polygon([(-20, 500), (W + 20, 500), (W + 20, 430), (-20, 430)], fill=(170, 50, 60))
    d.rectangle([0, 488, W, 504], fill=(130, 35, 45))
    for x in range(-20, W + 40, 70):
        d.chord([x, 410, x + 90, 450], 180, 360, fill=SNOW)
    # door frame + doorstep
    d.rectangle([DOOR_X - DOOR_W / 2 - 24, DOOR_T - 24, DOOR_X + DOOR_W / 2 + 24, DOOR_B], fill=WHITE)
    d.rectangle([DOOR_X - DOOR_W / 2, DOOR_T, DOOR_X + DOOR_W / 2, DOOR_B], fill=(120, 70, 50))
    # window with warm light + curtains
    window_box(d, 650, 650, 950, 930)
    for side, xx in ((-1, 650), (1, 950)):
        d.polygon([(xx, 650), (xx - side * 70, 650), (xx - side * 30, 930), (xx, 930)], fill=(235, 90, 110))
    d.ellipse([680, 905, 920, 960], fill=SNOW)
    # porch lamp
    d.rectangle([536, 720, 548, 760], fill=(60, 50, 50))
    d.polygon([(518, 760), (566, 760), (558, 830), (526, 830)], fill=(60, 50, 50))
    d.rectangle([528, 768, 556, 822], fill=(255, 225, 120))
    # porch deck + steps
    d.rectangle([0, DOOR_B, W, H], fill=(170, 112, 70))
    for y in (DOOR_B + 30, DOOR_B + 90, DOOR_B + 170, DOOR_B + 280):
        d.line([(0, y), (W, y)], fill=(140, 90, 55), width=5)
    d.rectangle([0, DOOR_B - 6, W, DOOR_B + 6], fill=(130, 82, 50))
    # snowy shrubs + doormat
    shrub(d, 60, DOOR_B + 10, 1.0); shrub(d, 1040, DOOR_B + 10, 0.95)
    d.rounded_rectangle([DOOR_X - 130, DOOR_B + 8, DOOR_X + 130, DOOR_B + 52], 14, fill=(150, 90, 50))
    outlined(d, (DOOR_X, DOOR_B + 30), "HELLO", font(30, True), (255, 220, 150), stroke=(110, 60, 30), sw=3, anchor="mm")
    return img

def door_layer(img, t, q, shake=0.0, granny=None):
    """door q = 0 shut .. 1 open (swings inward, hinge on the left); granny = callable drawing her in the doorway."""
    d = ImageDraw.Draw(img)
    x0, x1 = DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2
    if q > 0:
        lay = vgrad((255, 232, 170), (255, 196, 120), int(x1 - x0), DOOR_B - DOOR_T).convert("RGBA")
        ld = ImageDraw.Draw(lay)
        ld.rectangle([0, lay.height - 110, lay.width, lay.height], fill=(200, 140, 90))
        ld.rectangle([lay.width * 0.55, 120, lay.width * 0.9, 300], fill=(255, 245, 220), outline=(190, 140, 90), width=6)
        img.alpha_composite(lay, (int(x0), DOOR_T))
        if granny: granny()
    w = DOOR_W * (1 - 0.86 * _sm(q))
    dx = shake * 5
    pts = [(x0 + dx, DOOR_T), (x0 + w + dx, DOOR_T - 18 * q), (x0 + w + dx, DOOR_B + 10 * q), (x0 + dx, DOOR_B)]
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=(36, 120, 90))
    if w > 60:
        k = w / DOOR_W
        for (a, b, c_, e) in ((0.12, 0.06, 0.88, 0.40), (0.12, 0.52, 0.88, 0.94)):
            d.rectangle([x0 + dx + a * w, DOOR_T + b * (DOOR_B - DOOR_T), x0 + dx + c_ * w, DOOR_T + e * (DOOR_B - DOOR_T)], outline=(26, 96, 70), width=6)
        d.ellipse([x0 + dx + 0.85 * w - 14, 900 - 14, x0 + dx + 0.85 * w + 14, 900 + 14], fill=GOLD)
        if q < 0.2:
            wreath(d, x0 + dx + w / 2, 770, 82 * k)
    return

def hall_bg():
    img = vgrad((210, 240, 226), (178, 222, 206)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90):
        d.rectangle([x, 400, x + 30, 900], fill=(198, 232, 216))
    d.rectangle([0, 900, W, 1170], fill=(120, 175, 150))
    for x in range(30, W, 170):
        d.rectangle([x, 935, x + 130, 1130], outline=(100, 150, 128), width=6)
    d.rectangle([0, 888, W, 904], fill=(240, 250, 244))
    d.rectangle([0, 1170, W, H], fill=(186, 128, 80))
    for k in range(-8, 9):
        d.line([(540 + k * 70, 1170), (540 + k * 190, H)], fill=(160, 104, 62), width=4)
    d.rectangle([0, 1160, W, 1176], fill=(140, 92, 54))
    # paper-chain garland
    for k in range(26):
        x = 20 + k * 41; y = 470 + 28 * math.sin(math.pi * (k % 13) / 12)
        c = [RED, GREEN, YEL, BLUE][k % 4]
        d.ellipse([x - 16, y - 12, x + 16, y + 12], outline=c, width=7)
    # coat-hook board (hook 0 holds Granny's lilac coat)
    d.rounded_rectangle([110, 560, 540, 606], 12, fill=(150, 98, 60))
    for hx in HOOKS:
        d.ellipse([hx - 9, 574, hx + 9, 592], fill=GOLD)
        d.line([(hx, 590), (hx, 626)], fill=GOLD, width=8)
        d.arc([hx - 4, 612, hx + 22, 640], 0, 180, fill=GOLD, width=7)
    hx = HOOKS[0]
    d.polygon([(hx - 20, 626), (hx + 20, 626), (hx + 70, 900), (hx - 70, 900)], fill=(160, 140, 220))
    d.polygon([(hx - 20, 626), (hx + 20, 626), (hx, 700)], fill=(130, 110, 190))
    for yy in (720, 780, 840): d.ellipse([hx - 7, yy - 7, hx + 7, yy + 7], fill=GOLD)
    # shoe rack (Bunny's purple boots + Chicky's yellow boots already there)
    d.rectangle([110, 1010, 570, 1028], fill=(150, 98, 60))
    d.rectangle([110, 1150, 570, 1168], fill=(150, 98, 60))
    d.rectangle([110, 1010, 126, 1168], fill=(130, 84, 50)); d.rectangle([554, 1010, 570, 1168], fill=(130, 84, 50))
    for bx, col, s in ((200, (150, 110, 230), 0.62), (330, (255, 200, 40), 0.48)):
        boot_draw(d, bx - 28 * s, 1010, s, col, -1); boot_draw(d, bx + 28 * s, 1010, s, col, 1)
    # framed photo (Pip + Granny hearts)
    d.rectangle([740, 560, 940, 740], fill=(200, 150, 90)); d.rectangle([758, 578, 922, 722], fill=(255, 240, 220))
    heart(d, 840, 640, 40, PINK)
    # WELCOME mat
    d.rounded_rectangle([560, 1190, 900, 1262], 18, fill=(160, 96, 52))
    d.rounded_rectangle([572, 1200, 888, 1252], 14, outline=(210, 150, 90), width=4)
    return img

HOOKS = [180, 325, 470]

def dining_bg():
    img = vgrad((255, 224, 196), (250, 190, 162)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for k in range(30):
        x = (k % 6) * 190 + 40 + (95 if (k // 6) % 2 else 0); y = 470 + (k // 6) * 120
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 205, 175))
    window_box(d, 300, 560, 620, 860, True)
    for side, xx in ((-1, 300), (1, 620)):
        d.polygon([(xx, 545), (xx - side * 80, 545), (xx - side * 36, 875), (xx, 875)], fill=(80, 150, 110))
    # bunting
    pts = [(k * 54, 455 + 26 * math.sin(math.pi * (k % 10) / 9)) for k in range(21)]
    d.line(pts, fill=(120, 80, 60), width=4)
    for k, (x, y) in enumerate(pts[:-1]):
        d.polygon([(x + 6, y + 2), (x + 48, y + 2), (x + 27, y + 46)], fill=[RED, GREEN, YEL, BLUE, PINK][k % 5])
    # picture frame + floor
    d.rectangle([760, 590, 940, 760], fill=(160, 110, 70)); d.rectangle([776, 606, 924, 744], fill=(200, 230, 255))
    d.polygon([(790, 730), (850, 650), (910, 730)], fill=(60, 150, 90)); d.ellipse([880, 620, 910, 650], fill=YEL)
    d.rectangle([0, 1160, W, H], fill=(178, 120, 74))
    return img

def table_front(img):
    d = ImageDraw.Draw(img)
    d.rectangle([70, 1040, 1010, 1072], fill=(255, 250, 240))
    d.rectangle([70, 1068, 1010, 1205], fill=(205, 50, 60))
    for x in range(70, 1010, 56):
        d.chord([x, 1180, x + 56, 1230], 0, 180, fill=(205, 50, 60))
    for x in range(98, 1000, 112):
        d.polygon(star_pts(x, 1135, 18, 0.5), fill=(255, 225, 120))
    d.line([(70, 1074), (1010, 1074)], fill=(255, 255, 255), width=6)

def living_bg():
    img = vgrad((232, 222, 255), (196, 180, 245)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 120):
        for y in range(440, 1120, 120):
            d.polygon(star_pts(x + (60 if (y // 120) % 2 else 0), y, 10, 0.45), fill=(214, 204, 250))
    window_box(d, 120, 600, 400, 860, True)
    d.ellipse([310, 620, 370, 680], fill=(255, 245, 200))
    # Granny's door on the right
    d.rectangle([840, 640, 1060, 1170], fill=WHITE)
    d.rectangle([862, 662, 1060, 1170], fill=(36, 120, 90))
    d.ellipse([880, 900, 904, 924], fill=GOLD)
    # floor + rug
    d.rectangle([0, 1160, W, H], fill=(184, 124, 78))
    d.rectangle([0, 1150, W, 1166], fill=(140, 92, 54))
    d.ellipse([60, 1175, 820, 1290], fill=(220, 110, 140)); d.ellipse([90, 1185, 790, 1280], outline=(255, 200, 215), width=6)
    # paper chain
    for k in range(26):
        x = 20 + k * 41; y = 470 + 28 * math.sin(math.pi * (k % 13) / 12)
        c = [RED, GREEN, YEL, PINK][k % 4]
        d.ellipse([x - 16, y - 12, x + 16, y + 12], outline=c, width=7)
    return img

# ---------------------------------------------------------------- props
def pot_draw(img, x, base, s, lid_q=0.0, t=0.0, steam=True):
    d = ImageDraw.Draw(img)
    w, h = 170 * s, 110 * s
    d.ellipse([x - w / 2 - 22 * s, base - h + 10 * s, x - w / 2 + 6 * s, base - h + 40 * s], fill=(40, 40, 50))
    d.ellipse([x + w / 2 - 6 * s, base - h + 10 * s, x + w / 2 + 22 * s, base - h + 40 * s], fill=(40, 40, 50))
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(30 * s), fill=(200, 45, 55))
    d.rectangle([x - w / 2, base - h + 18 * s, x + w / 2, base - h + 30 * s], fill=(170, 35, 45))
    d.ellipse([x - w / 2, base - h - 16 * s, x + w / 2, base - h + 16 * s], fill=(150, 30, 40))
    if lid_q > 0.05:
        d.ellipse([x - w / 2 + 10 * s, base - h - 10 * s, x + w / 2 - 10 * s, base - h + 12 * s], fill=JOLLOF)
        for k in range(10):
            rx = x - w / 2 + 25 * s + (k * 37 % 120) * s; ry = base - h - 4 * s + (k % 3) * 4 * s
            d.ellipse([rx - 4 * s, ry - 3 * s, rx + 4 * s, ry + 3 * s], fill=(80, 170, 70) if k % 3 == 0 else (255, 200, 80))
    lx, ly = arc_pt((x, base - h - 6 * s), (x + 330 * s, base - h + 20 * s), lid_q, 150 * s)
    ang = -70 * _sm(lid_q)
    lay = Image.new("RGBA", (int(220 * s), int(80 * s)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse([10 * s, 26 * s, 210 * s, 66 * s], fill=(230, 70, 80))
    ld.rounded_rectangle([95 * s, 6 * s, 125 * s, 34 * s], int(8 * s), fill=(40, 40, 50))
    put(img, lay, lx, ly, ang)

def rice_plate(d, x, y, s, full=1.0):
    d.ellipse([x - 92 * s, y - 20 * s, x + 92 * s, y + 20 * s], fill=(210, 225, 240))
    d.ellipse([x - 80 * s, y - 15 * s, x + 80 * s, y + 13 * s], fill=WHITE)
    if full > 0.02:
        r = 62 * s * full
        d.chord([x - r, y - r * 0.9, x + r, y + r * 0.55], 180, 360, fill=JOLLOF)
        for k in range(6):
            rx = x - r * 0.6 + k * r * 0.24; ry = y - r * 0.25 - (k % 2) * r * 0.2
            d.ellipse([rx - 4 * s, ry - 3 * s, rx + 4 * s, ry + 3 * s], fill=(80, 170, 70) if k % 2 else (255, 200, 80))

def spoon(d, x, y, s, ang=0):
    a = math.radians(ang)
    ex, ey = x + 70 * s * math.cos(a), y + 70 * s * math.sin(a)
    d.line([(x, y), (ex, ey)], fill=(190, 195, 205), width=max(2, int(10 * s)))
    d.ellipse([x - 18 * s, y - 12 * s, x + 18 * s, y + 12 * s], fill=(205, 210, 220))

def ball_draw(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 140, 240))
    d.chord([x - r, y - r, x + r, y + r], 200, 340, fill=(255, 215, 40))
    d.chord([x - r, y - r, x + r, y + r], 20, 160, fill=(232, 62, 62))

def drum_draw(d, x, y, r):
    d.rectangle([x - r, y - r * 0.5, x + r, y + r * 0.6], fill=(232, 62, 62))
    for k in range(5):
        xx = x - r + k * r / 2
        d.line([(xx, y - r * 0.45), (xx + r / 2, y + r * 0.55)], fill=(255, 215, 40), width=5)
    d.ellipse([x - r, y - r * 0.75, x + r, y - r * 0.25], fill=(250, 245, 235), outline=(200, 190, 170), width=3)
    d.ellipse([x - r, y + r * 0.35, x + r, y + r * 0.85], fill=(200, 45, 55))

def stacker_draw(d, x, yb, s):
    d.rounded_rectangle([x - 8 * s, yb - 150 * s, x + 8 * s, yb], int(6 * s), fill=(180, 120, 70))
    for k, (rw, col) in enumerate(((62, RED), (52, ORANGE), (42, YEL), (32, GREEN), (24, BLUE))):
        y = yb - 14 * s - k * 26 * s
        d.ellipse([x - rw * s, y - 14 * s, x + rw * s, y + 14 * s], fill=col)
    d.ellipse([x - 14 * s, yb - 168 * s, x + 14 * s, yb - 140 * s], fill=PURP)

def toy_draw(d, k, x, y, s=1.0):
    if k == 0: ball_draw(d, x, y, 46 * s)
    elif k == 1: drum_draw(d, x, y, 50 * s)
    else: stacker_draw(d, x, y + 70 * s, 0.85 * s)

def basket_back(d, x, base, s):
    d.ellipse([x - 120 * s, base - 160 * s, x + 120 * s, base - 110 * s], fill=(150, 95, 50))

def basket_front(d, x, base, s):
    d.polygon([(x - 120 * s, base - 136 * s), (x + 120 * s, base - 136 * s), (x + 96 * s, base), (x - 96 * s, base)], fill=(205, 150, 85))
    for k in range(5):
        y = base - 120 * s + k * 26 * s
        d.line([(x - 114 * s + k * 4 * s, y), (x + 114 * s - k * 4 * s, y)], fill=(175, 120, 62), width=max(2, int(6 * s)))
    d.arc([x - 90 * s, base - 260 * s, x + 90 * s, base - 40 * s], 200, 340, fill=(175, 120, 62), width=max(3, int(12 * s)))
    d.rounded_rectangle([x - 126 * s, base - 150 * s, x + 126 * s, base - 128 * s], int(10 * s), fill=(175, 120, 62))

def tangerine(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 140, 30))
    d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 190, 110))
    d.polygon([(x, y - r), (x + r * 0.7, y - r * 1.25), (x + r * 0.2, y - r * 0.8)], fill=(60, 160, 80))

def bowl(d, x, y, s, n=3):
    for k in range(n):
        tangerine(d, x - 34 * s + k * 34 * s, y - 26 * s - (12 * s if k == 1 else 0), 26 * s)
    d.chord([x - 90 * s, y - 50 * s, x + 90 * s, y + 40 * s], 0, 180, fill=(80, 150, 220))
    d.rectangle([x - 90 * s, y - 8 * s, x + 90 * s, y - 2 * s], fill=(60, 120, 190))

def stool(d, x, top, s=1.0):
    d.ellipse([x - 90 * s, top - 18 * s, x + 90 * s, top + 18 * s], fill=(150, 98, 60))
    for dx in (-60, 60):
        d.line([(x + dx * s, top + 10 * s), (x + dx * 1.2 * s, top + 140 * s)], fill=(130, 84, 50), width=max(3, int(14 * s)))

def mini_heart_fly(img, t, t0, p0, p1, dur=0.9, r=34):
    if not (t0 <= t < t0 + dur + 0.5): return
    q = min(1, (t - t0) / dur)
    x, y = arc_pt(p0, p1, q, 160)
    rr = r * (1 + 0.25 * math.sin(t * 14)) * (1 if q < 1 else max(0, 1 - (t - t0 - dur) / 0.5))
    if rr > 1: heart(ImageDraw.Draw(img), x, y, rr, (240, 60, 110))

def wave_flip(t, period=0.36):
    return 150 if int(t / period) % 2 == 0 else 95

def ear_rings(img, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img)
    for k in range(3):
        ph = ((t - t0) * 2.2 - k * 0.33) % 1
        r = 30 + 70 * ph
        d.arc([x - r, y - r, x + r, y + r], 140, 220, fill=WHITE, width=7)

def granny_silhouette(img, x, y, s, a=150):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse([x - 70 * s, y - 120 * s, x + 70 * s, y + 120 * s], fill=(120, 60, 80, a))
    for dx, r in ((-22, 16), (0, 18), (22, 16)): ld.ellipse([x + (dx - r) * s, y - (138 + r) * s, x + (dx + r) * s, y - (138 - r) * s], fill=(120, 60, 80, a))
    img.alpha_composite(lay)

# ---------------------------------------------------------------- MANNERS STEPS strip
STRIP_Y = 330
SLOT_X = [300, 460, 620, 780]

@functools.lru_cache(None)
def icon(th, size):
    def f(d, s):
        k = s * size / 100
        if th == "hello":
            d.rectangle([22 * k, 8 * k, 78 * k, 96 * k], fill=(36, 120, 90))
            wreath(d, 50 * k, 40 * k, 20 * k) if False else None
            d.ellipse([30 * k, 20 * k, 70 * k, 60 * k], outline=(40, 150, 80), width=int(9 * k))
            d.ellipse([60 * k, 62 * k, 70 * k, 72 * k], fill=GOLD)
        elif th == "off":
            boot_draw(d, 32 * k, 92 * k, 0.5 * k, BOOT, -1); boot_draw(d, 68 * k, 92 * k, 0.5 * k, BOOT, 1)
        elif th == "table":
            rice_plate(d, 50 * k, 62 * k, 0.5 * k)
        else:
            heart(d, 50 * k, 48 * k, 40 * k, (240, 60, 110))
    return aa_layer((size, size), f)

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(240, 236, 255))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, th in enumerate(THEMES):
        x = SLOT_X[k]
        if focus == th:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=TCOL[th])
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE, outline=(210, 200, 240), width=4)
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
            outlined(d, (x, STRIP_Y + 2), str(k + 1), font(60, True), (220, 212, 245), stroke=(200, 190, 235), sw=3, anchor="mm")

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
COLW = {"knock": ORANGE, "on": WHITE, "granny's": PINK, "door": GREEN, "hear": ICE, "her": WHITE, "footsteps": ICE,
        "the": WHITE, "floor": WHITE, "smile": YEL, "and": WHITE, "say": WHITE, "a": WHITE, "big": ORANGE, "hello": PINK,
        "huggy": PINK, "hug": PINK, "from": WHITE, "head": ICE, "to": WHITE, "toe": ICE, "wipe": ORANGE, "your": WHITE,
        "feet": ICE, "upon": WHITE, "mat": ORANGE, "hang": MINT, "scarf": GREEN, "hat": RED, "line": MINT, "shoes": RED,
        "up": WHITE, "side": YEL, "by": WHITE, "house": PINK, "is": WHITE, "warm": ORANGE, "inside": ORANGE,
        "granny": PINK, "made": WHITE, "some": WHITE, "jollof": ORANGE, "rice": ORANGE, "ask": WHITE, "with": WHITE,
        "please": YEL, "it's": WHITE, "always": WHITE, "nice": YEL, "when": WHITE, "she": WHITE, "passes": ICE,
        "you": WHITE, "plate": ICE, "thank": GREEN, "food": ORANGE, "great": YEL, "help": MINT, "tidy": MINT,
        "toys": LAV, "share": ORANGE, "all": WHITE, "girls": PINK, "boys": ICE, "wave": YEL, "goodbye": LAV,
        "blow": PINK, "kiss": PINK, "for": WHITE, "this": YEL, "too": GREEN, "good": YEL, "manners": GREEN,
        "me": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def knock_shake(t):
    return pulse(t, knock_times(), 0.25) * (1 if int(t * 40) % 2 else -1)

def scene_hello(t):
    th = "hello"
    img = bg_img("porch").copy()
    fairy_lights(img, t)
    glow(img, 542, 795, 110, (255, 220, 120), 80)
    d = ImageDraw.Draw(img)
    ot = door_open_t(); ht = hug_t()
    oq = _sm((t - ot) / 0.6)
    # Granny's silhouette crosses the window on "footsteps"
    sa, sb = line_t(th, 1) - 0.1, line_e(th, 1) + 0.3
    if sa <= t < sb:
        q = (t - sa) / (sb - sa)
        granny_silhouette(img, 920 - 260 * q, 840, 0.9, int(170 * min(1, 4 * q, 4 * (1 - q))))
    # Pip walks over for the hug
    px = 720 - 230 * _sm((t - (ht - 0.6)) / 0.6)
    hugging = t >= ht - 0.1
    def gran():
        draw_granny(img, t, DOOR_X, DOOR_B, 0.9, joy=t >= wt1(th, 2, "hello") or hugging, smile=True,
                    arms=60 if hugging else (40 if t >= wt1(th, 2, "hello") else 0), no_shadow=True)
    door_layer(img, t, oq, knock_shake(t), gran if oq > 0 else None)
    # Pip: knocks (leans to the door), cups an ear, waves hello, hugs
    flip = None; lean = 0; joy = False
    if line_t(th, 0) - 0.2 <= t < line_e(th, 0) + 0.2:
        lean = -6; flip = 95 if pulse(t, knock_times(), 0.25) > 0.2 else 60
    elif line_t(th, 1) - 0.2 <= t < ot:
        flip = 20
    elif ot <= t < ht - 0.3:
        flip = wave_flip(t); joy = t >= wt1(th, 2, "smile")
    elif hugging:
        flip = 120; joy = True; lean = -8
    pip_at(img, t, px, GROUND, 0.8, True, True, True, flip_override=flip, lean=lean, joy=joy)
    # effects
    for k, st in enumerate(knock_times()):
        sound_bubble(img, t, st, "KNOCK!", 300 + 110 * k, 600 - 30 * k, ORANGE, 0.55, 60)
    for k, st in enumerate(step_times()):
        if st <= t < st + 0.5:
            dd = ImageDraw.Draw(img)
            x = 930 - 95 * k; y = 600 + (14 if k % 2 else -14)
            outlined(dd, (x, y - 30 * (t - st)), "tap", font(50, True), PINK, stroke=WHITE, sw=6, anchor="mm")
    ear_rings(img, t, px + 120, GROUND - 300, line_t(th, 1) - 0.1, ot)
    if line_t(th, 1) <= t < ot:
        sound_bubble(img, t, line_t(th, 1), "Who's coming?", 760, 650, ICE, ot - line_t(th, 1), 54)
    sound_bubble(img, t, wt1(th, 2, "hello"), "HELLO, GRANNY!", 640, 610, PINK, 1.3, 66)
    twinkles(img, t, ot + 0.2, (180, 640, 480, 1100), 10, 1.2, 2)
    if hugging:
        hearts_up(img, t, ht, (px + DOOR_X) / 2, 760, 1.5, 7, 3)
        burst2(img, t, ht + 0.1, "HUG!", 640, 560, PINK, 1.0, 110, DEEP)
        hearts_up(img, t, wt1(th, 3, "toe"), (px + DOOR_X) / 2, 700, 1.3, 5, 4)
    draw_label(img, t, th)
    return img

def scene_off(t):
    th = "off"
    img = bg_img("hall").copy()
    d = ImageDraw.Draw(img)
    st_s, st_h, st_b = scarf_t(), hat_t(), boots_t()
    px = 730
    # wipe feet: shuffle on the mat
    wa, wb = line_t(th, 0) - 0.1, line_e(th, 0) + 0.2
    shuffle = 0
    if wa <= t < wb:
        shuffle = 18 * math.sin((t - wa) * 2 * math.pi * 2.6)
    # Pip
    hat_on, scarf_on, boots_on = t < st_h, t < st_s, t < st_b
    flip = None; joy = False
    if line_t(th, 1) - 0.2 <= t < line_e(th, 1) + 0.3: flip = 120
    if t >= line_t(th, 3) - 0.2: joy = True
    ret = pip_at(img, t, px + shuffle, GROUND, 0.8, hat_on, scarf_on, boots_on, flip_override=flip, joy=joy)
    d = ImageDraw.Draw(img)
    if wa <= t < wb:
        for k in range(4):
            ph = ((t - wa) * 2.6 + k * 0.25) % 1
            x = px + (-120 + 80 * k) + 20 * ph; y = GROUND - 10 - 60 * ph
            r = 9 * (1 - ph) + 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for k, w in enumerate(("wipe", "mat")):
        sound_bubble(img, t, wt1(th, 0, w), "WIPE! WIPE!", 420 + 300 * k, 640, ORANGE, 0.75, 56)
    # flying scarf / hat to the hooks, then hanging
    hs, hh = (HOOKS[1], 632), (HOOKS[2], 650)
    if not scarf_on:
        q = min(1, (t - st_s) / 0.5)
        p0 = spt(px, GROUND, 0.8, ret, 190, 214)
        x, y = arc_pt(p0, hs, q, 220)
        scarf_hang(d, x, y, 0.9 * (0.7 + 0.3 * q), 20 * (1 - q) + (6 * math.sin((t - st_s) * 9) * math.exp(-(t - st_s) * 2) if q >= 1 else 0))
    if not hat_on:
        q = min(1, (t - st_h) / 0.5)
        p0 = spt(px, GROUND, 0.8, ret, 190, 74)
        x, y = arc_pt(p0, (hh[0], hh[1] + 60), q, 220)
        sw = 5 * math.sin((t - st_h) * 9) * math.exp(-(t - st_h) * 2) if q >= 1 else -30 * (1 - q)
        hat_at(d, x, y, 0.62 + 0.18 * (1 - q), sw)
    sound_bubble(img, t, st_s + 0.4, "ON THE HOOK!", 420, 520, MINT, 0.7, 52)
    sound_bubble(img, t, st_h + 0.4, "ON THE HOOK!", 560, 520, RED, 0.7, 52)
    # boots hop to the rack: left boot on the 1st "side", right boot on the 2nd
    sides = [wt1(th, 2, "side", 0), wt1(th, 2, "side", 1)]
    if not boots_on:
        for k, side in enumerate((-1, 1)):
            p0 = spt(px, GROUND, 0.8, ret, 190 + side * 55, 438)
            p1 = (470 + side * 30, 1010)
            t0 = st_b + 0.05
            t1 = sides[k]
            q = min(1, max(0, (t - t0) / max(0.3, t1 - t0)))
            x, y = arc_pt(p0, p1, q, 240 + 60 * k)
            boot_draw(d, x, y, 0.8 - 0.25 * q, BOOT, side)
        for k in range(2):
            ring_hl(img, t, sides[k], sides[k] + 0.5, 470 + (k * 2 - 1) * 30, 960, 60, YEL)
            sound_bubble(img, t, sides[k], "SIDE!", 350 + 240 * k, 820, YEL, 0.6, 60)
    else:
        sound_bubble(img, t, line_t(th, 0) - 0.15, "Boots on the mat!", 760, 640, BLUE, 0.0, 50)
    # Granny comes in: cosy and warm
    gq = _sm((t - (line_t(th, 3) - 0.6)) / 0.6)
    if gq > 0:
        draw_granny(img, t, 1180 - 230 * gq, GROUND, 0.82, joy=t >= wt1(th, 3, "warm"), arms=40 if t >= wt1(th, 3, "warm") else 0)
        glow(img, 540, 800, 330, (255, 200, 120), 60)
        sound_bubble(img, t, wt1(th, 3, "warm"), "COSY!", 640, 620, ORANGE, 1.0, 76)
        hearts_up(img, t, wt1(th, 3, "inside"), 830, 820, 1.2, 5, 9)
    draw_label(img, t, th)
    return img

def scene_table(t):
    th = "table"
    img = bg_img("table").copy()
    d = ImageDraw.Draw(img)
    lq = _sm((t - lid_t()) / 0.5)
    pl, ps = please_t(), pass_t()
    ty = thanks_t()
    # characters behind the table
    bunny_joy = t >= ty
    draw_bunny(img, t, 150, 1130, 0.62, "up" if bunny_joy and pulse(t, [ty, ty + 0.4], 0.4) > 0 else "down", no_shadow=True)
    draw_chick(img, t, 300, 1090, 0.7, wing=bunny_joy, no_shadow=True)
    flip = None; joy = False
    if pl - 0.1 <= t < pl + 0.9: flip = 120
    if t >= ty - 0.1: joy = True; flip = 120 if t < ty + 0.8 else None
    pip_at(img, t, 465, 1150, 0.7, flip_override=flip, joy=joy, no_shadow=True)
    gx = 900
    garms = 30 if lq > 0.2 else 0
    if t >= ps - 0.1: garms = 50
    draw_granny(img, t, gx, 1190, 0.82, joy=t >= ty, smile=True, arms=garms, no_shadow=True)
    table_front(img)
    d = ImageDraw.Draw(img)
    # plates for Bunny + Chick (already served)
    rice_plate(d, 150, 1052, 0.7); rice_plate(d, 300, 1052, 0.6)
    # Pip's plate: waits by the pot, filled after "please", slides to Pip on "passes"
    fill = _sm((t - (wt1(th, 1, "nice") - 0.1)) / 0.4)
    sq = _sm((t - ps) / 0.9)
    plx = 610 - 145 * sq
    rice_plate(d, plx, 1052, 0.78, fill)
    # the pot
    pot_draw(img, 735, 1050, 0.9, lq, t)
    if lq > 0.3:
        ems = [(lid_t() + 0.2 + k * 0.4, 735 + (k % 3 - 1) * 40, 930) for k in range(int((min(t, verse_e(th)) - lid_t()) / 0.4) + 1)]
        puffs(img, t, ems, 0.7, 1.5, (0, -200))
    burst2(img, t, lid_t() + 0.15, "JOLLOF RICE!", 600, 600, JOLLOF, 1.3, 84, DEEP)
    # spoonful on "nice"
    if wt1(th, 1, "nice") - 0.4 <= t < wt1(th, 1, "nice") + 0.2:
        q = (t - (wt1(th, 1, "nice") - 0.4)) / 0.6
        x, y = arc_pt((735, 970), (610, 1030), q, 90)
        spoon(ImageDraw.Draw(img), x, y, 0.9, 200)
        ImageDraw.Draw(img).ellipse([x - 14, y - 12, x + 14, y + 6], fill=JOLLOF)
    sound_bubble(img, t, pl, "PLEASE!", 465, 640, YEL, 1.1, 80)
    twinkles(img, t, pl, (280, 560, 660, 860), 12, 1.2, 5)
    if ps <= t < ps + 1.0:
        dd = ImageDraw.Draw(img)
        for k in range(3):
            yy = 1030 + 14 * k; xx = plx + 110 + 30 * k
            dd.line([(xx, yy), (xx + 70, yy)], fill=WHITE, width=6)
    sound_bubble(img, t, ps, "Here you are!", 820, 640, PINK, 1.2, 54)
    sound_bubble(img, t, ty, "THANK YOU!", 465, 640, GREEN, 1.4, 80)
    burst2(img, t, wt1(th, 3, "great"), "YUM!", 300, 760, ORANGE, 1.0, 96, DEEP)
    hearts_up(img, t, wt1(th, 3, "great"), 900, 860, 1.2, 5, 8)
    draw_label(img, t, th)
    return img

TOYS = [(330, 1190), (500, 1195), (230, 1150)]
def scene_bye(t):
    th = "bye"
    img = bg_img("bye").copy()
    d = ImageDraw.Draw(img)
    BX = 110
    basket_back(d, BX, 1240, 0.9)
    # toys hop into the basket
    for k, st in enumerate(toy_times()):
        q = min(1, max(0, (t - st) / 0.55))
        x0, y0 = TOYS[k]
        x, y = arc_pt((x0, y0), (BX + (k - 1) * 40, 1120), q, 260)
        if q < 1:
            toy_draw(ImageDraw.Draw(img), k, x, y, 1.0 - 0.3 * q)
        else:
            toy_draw(ImageDraw.Draw(img), k, BX + (k - 1) * 40, 1120 - (20 if k == 2 else 0), 0.7)
    basket_front(ImageDraw.Draw(img), BX, 1240, 0.9)
    for k, st in enumerate(toy_times()):
        sound_bubble(img, t, st + 0.45, ["IN!", "IN!", "ALL TIDY!"][k], 200 + 90 * k, 830, MINT, 0.55, 58)
    # Bunny + Chicky hop in for the sharing line
    fq = _sm((t - (line_t(th, 1) - 0.6)) / 0.5)
    sh = share_times()
    if fq > 0:
        draw_bunny(img, t, -120 + 460 * fq, GROUND, 0.7, "up" if t >= sh[0] + 0.5 else "down", hop=60 * math.sin(math.pi * fq) if fq < 1 else 0)
        draw_chick(img, t, -120 + 600 * fq, GROUND + 2, 0.8, wing=t >= sh[1] + 0.5, hop=60 * math.sin(math.pi * fq) if fq < 1 else 0)
    # tangerine bowl on a stool
    dd = ImageDraw.Draw(img)
    stool(dd, 610, 1100, 0.75)
    left = 3 - sum(1 for st in sh if t >= st)
    bowl(dd, 610, 1088, 0.75, max(1, left))
    for k, st in enumerate(sh):
        if t >= st:
            q = min(1, (t - st) / 0.5)
            tgt = (365, GROUND - 120) if k == 0 else (515, GROUND - 70)
            x, y = arc_pt((610, 1050), tgt, q, 200)
            tangerine(ImageDraw.Draw(img), x, y, 26)
        sound_bubble(img, t, st, ["FOR YOU!", "AND YOU!"][k], 380 + 160 * k, 720 - 40 * k, ORANGE, 0.8, 58)
    # Granny at her door for the goodbye
    gq = _sm((t - (line_t(th, 2) - 0.6)) / 0.6)
    if gq > 0:
        draw_granny(img, t, 1200 - 240 * gq, GROUND, 0.82, joy=t >= kiss_t() + 0.6, arms=50 if t >= kiss_t() + 0.6 else 20)
    # Pip
    flip = None; joy = False
    if line_t(th, 0) - 0.2 <= t < line_e(th, 0): flip = 60
    elif line_t(th, 2) - 0.2 <= t < kiss_t(): flip = wave_flip(t)
    elif t >= line_t(th, 3) - 0.2: flip = 120; joy = True
    if line_t(th, 1) - 0.2 <= t < line_e(th, 1): flip = 80
    pip_at(img, t, 790, GROUND, 0.8, flip_override=flip, joy=joy)
    sound_bubble(img, t, wt1(th, 2, "goodbye"), "BYE, GRANNY!", 640, 600, LAV, 1.1, 60)
    mini_heart_fly(img, t, kiss_t(), (800, 1000), (965, 880), 0.8, 38)
    if t >= kiss_t() + 0.8: hearts_up(img, t, kiss_t() + 0.8, 960, 880, 1.2, 5, 6)
    burst2(img, t, wt1(th, 3, "thank"), "THANK YOU, GRANNY!", 540, 640, PINK, 1.6, 74, DEEP)
    confetti(img, t, wt1(th, 3, "granny"), 1.6, 24, 3, 420)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("porch").copy()
    fairy_lights(img, t)
    glow(img, 542, 795, 110, (255, 220, 120), 80)
    shake = (1 if int(t * 40) % 2 else -1) * (pulse(t, [0.62, 0.80], 0.22))
    door_layer(img, t, 0.0, shake)
    d = ImageDraw.Draw(img)
    # doorbell button
    d.rounded_rectangle([488, 880, 512, 920], 8, fill=(240, 240, 240)); d.ellipse([492, 892, 508, 908], fill=GOLD)
    sound_bubble(img, t, 0.0, "DING-DONG!", 700, 700, PINK, 0.65, 70)
    sound_bubble(img, t, 0.6, "KNOCK KNOCK!", 420, 600, ORANGE, 0.7, 66)
    joy = t >= TITLE_T[-1]
    flip = 95 if t < 0.25 else (60 if t < 0.95 else (120 if joy else None))
    pip_at(img, t, 730, GROUND, 0.85, True, True, True, flip_override=flip, joy=joy, lean=-5 if t < 0.95 else 0)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        outlined(d, (540, 125), "GOOD MANNERS", fit_font(d, "GOOD MANNERS", int(116 * sc), 1000), PINK, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), "GOOD MANNERS", fit_font(d, "GOOD MANNERS", int(116 * sc), 1000), PINK, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 255), "AT GRANNY'S!", fit_font(d, "AT GRANNY'S!", int(118 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Hello! Please! Thank you!"
        outlined(d, (540, 362), s3, fit_font(d, s3, int(60 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Can you use your manners?"
        outlined(d, (540, 250), s, fit_font(d, s, int(88 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

CARDS = [("HELLO!", PINK, "hello"), ("PLEASE!", YEL, "please"), ("THANK YOU!", GREEN, "thank"), ("BYE BYE!", LAV, "manners")]
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("porch_night").copy()
    fairy_lights(img, t)
    glow(img, 542, 795, 110, (255, 220, 120), 80)
    def gran():
        draw_granny(img, t, DOOR_X, DOOR_B, 0.9, joy=True, arms=40 + 30 * (int(t / 0.4) % 2), no_shadow=True)
    door_layer(img, t, 1.0, 0.0, gran)
    marks = [wt1("outro", 0, "hello"), wt1("outro", 0, "please"), wt1("outro", 0, "thank"), wt1("outro", 1, "manners")]
    joy = t >= marks[3] - 0.1
    draw_bunny(img, t, 560, GROUND, 0.66, "up" if joy else "down", hop=hop_arc(t, marks, 0.38, 50))
    draw_chick(img, t, 940, GROUND + 2, 0.78, wing=joy, hop=hop_arc(t, marks, 0.38, 50))
    pip_at(img, t, 760, GROUND, 0.82, flip_override=wave_flip(t) if not joy else 120, joy=joy, lift=hop_arc(t, marks, 0.38, 60))
    # magic-word cards pop in
    for k, (txt, col, w) in enumerate(CARDS):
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
        outlined(d, (540, 105), "GOOD MANNERS!", fit_font(d, "GOOD MANNERS!", int(104 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Hello, please and thank you!"
        outlined(d, (540, 200), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "hello": scene_hello, "off": scene_off, "table": scene_table, "bye": scene_bye}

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
