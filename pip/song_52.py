"""Sing with Pip #52 — "Achoo! Pip's Sneeze Song!" — original ROUTINE SONG: healthy habits for cold & flu season, in 4 steps.
Original rhyme, original tune (A major, 72 BPM in a swaying 12/8 "doo-wop" feel: triplet piano chords, walking upright bass,
finger snaps on 2 + 4, soft brushed kick, "ooh" choir pad with vibrato, breathy sax answer licks in the line tails, bell
twinkles; intro hook = rising "ah-ah-ah" slide whistle + ACHOO! noise sneeze + piano triplet run + double snap).
Verses I-vi-IV-V (A-F#m-D-E), intro IV-V, outro IV-V-I.
Format: ROUTINE SONG in 4 steps — ELBOW (a feather tickles Pip's beak, ah-ah-ACHOO into the elbow, tiny friendly germ
specks bounce off and float away) / TISSUE (a tissue pops out of the box, blow gently 1-2-3 with soft honks, fold it up,
step on the pedal bin, lid flips up, drop it in) / WASH (Pip on a step stool at the sink: tap on, soap, rub and scrub,
bubbles pop glub glub glub, front + back + in between, rinse, Chick flies in with a towel) / REST (Pip in bed: sip of
water, snuggle under the quilt, sleep with Zzz while the window turns to night, Bunny brings a teddy bear, hearts).
NEW "HEALTHY HABITS" strip (4 badges: elbow, tissue, soap, heart).
Teaches: sneeze/cough into your elbow, blow your nose and bin the tissue, wash hands well, rest + drink water, kindness.
Pip identical to video #1 (the elbow pose only swaps one flipper for a bent arm drawn in Pip's sprite space).
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72
E = 60 / BPM / 2
BAR = 8 * E
BEAT = BAR / 4
TRIP = BAR / 12          # 12/8 triplet eighth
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
AQUA = (70, 200, 220)
MINT = (80, 205, 165)
LIME = (150, 215, 80)
TAN = (205, 172, 120)
WOOD = (176, 116, 70)
WOOD_D = (128, 80, 48)
WOOD_L = (210, 158, 106)
SILVER = (196, 206, 222)
LAV = (170, 140, 230)
THEMES = ["elbow", "tissue", "wash", "rest"]
TNAME = {"elbow": "1. ACHOO! ELBOW!", "tissue": "2. TISSUE TIME!", "wash": "3. WASH, WASH, WASH!", "rest": "4. REST & GET WELL!"}
TCOL = {"elbow": (255, 150, 110), "tissue": (110, 190, 255), "wash": (90, 220, 210), "rest": (200, 160, 255)}
SUB = {"elbow": "Sneeze into your elbow!", "tissue": "Blow, fold, in the bin!", "wash": "Soap and water, scrub!",
       "rest": "Rest, drink water, be kind!"}
EARNW = {"elbow": "friend", "tissue": "in", "wash": "clean", "rest": "care"}
EARNSUB = {"elbow": "Germs, stay away!", "tissue": "In the bin it goes!", "wash": "Squeaky clean hands!",
           "rest": "Friends who care!"}
EARNTXT = {"elbow": "ELBOW!", "tissue": "BIN IT!", "wash": "CLEAN!", "rest": "KIND!"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["E5", "C#5", "E5", "A5", "G#5", "F#5", "E5"]
M2 = ["F#5", "A5", "C#6", "A5", "F#5", "E5", "C#5"]
M3 = ["D5", "F#5", "A5", "F#5", "B5", "A5", "F#5"]
M4 = ["E5", "G#5", "B5", "G#5", "E5", "F#5", "E5"]
MO1 = ["F#5", "A5", "D6", "C#6", "B5", "A5", "F#5"]
MO2 = ["E5", "G#5", "B5", "D6", "C#6", "B5", "A5"]

VERSES = [
    ("elbow", ["Tick-le, tick-le, in my nose,", "Here it comes, a-choo! it goes!",
               "Sneeze in-to my el-bow bend,", "Keep the germs a-way, my friend!"]),
    ("tissue", ["Run-ny nose? A tis-sue, please!", "Blow it gen-tly, one, two, three,",
                "Fold it up and in the bin,", "Lift the lid and drop it in!"]),
    ("wash", ["Soap and wa-ter, rub and scrub,", "Bub-bles pop-ping, glub, glub, glub!",
              "Front and back and in be-tween,", "Rinse and dry, my hands are clean!"]),
    ("rest", ["Sip some wa-ter, snug-gle tight,", "Rest my bo-dy, sleep all night,",
              "Bun-ny brings a cud-dly bear,", "Friends are kind and show they care!"]),
]
OUTRO = ["Sneeze and blow and wash a-way,", "Now I'm well and off to play!"]
TITLE_WORDS = ["Achoo!", "Pip's", "Sneeze", "Song!"]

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

SCENES = [("intro", 0, 2), ("elbow", 2, 6), ("tissue", 6, 10), ("wash", 10, 14), ("rest", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 2 * E for k in range(4)]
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
def earn_t(th): return wt1(th, 3, EARNW[th])

def outro_hits():
    return dict(sneeze=wt1("outro", 0, "sneeze"), blow=wt1("outro", 0, "blow"), wash=wt1("outro", 0, "wash"),
                away=wt1("outro", 0, "away"), now=wt1("outro", 1, "now"), well=wt1("outro", 1, "well"),
                play=wt1("outro", 1, "play"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = [(earn_t(th), ("star", i)) for i, th in enumerate(THEMES)]
    th = "elbow"
    ev += [(st, ("tickle", k)) for k, st in enumerate(word_times(th, 0, "tickle"))]
    ev += [(wt1(th, 1, "here"), ("inhale", 0)), (wt1(th, 1, "achoo"), ("sneeze", 0)),
           (wt1(th, 2, "elbow"), ("whoosh", 0)), (wt1(th, 2, "bend"), ("ting", 0)),
           (wt1(th, 3, "germs"), ("boing", 0)), (wt1(th, 3, "away"), ("pops", 0))]
    th = "tissue"
    ev += [(wt1(th, 0, "tissue") - 0.1, ("fwip", 0)), (wt1(th, 0, "please"), ("chimes", 0))]
    ev += [(wt1(th, 1, w), ("honk", k)) for k, w in enumerate(["one", "two", "three"])]
    ev += [(wt1(th, 2, "fold"), ("rustle", 0)), (wt1(th, 2, "up"), ("rustle", 1)),
           (wt1(th, 3, "lift"), ("clank", 0)), (wt1(th, 3, "drop"), ("whistle_dn", 0)), (wt1(th, 3, "in") + 0.25, ("clank", 1))]
    th = "wash"
    ev += [(wt1(th, 0, "water") - 0.1, ("water", 0)), (wt1(th, 0, "rub"), ("squeak", 0)), (wt1(th, 0, "scrub"), ("squeak", 1))]
    ev += [(st, ("glub", k)) for k, st in enumerate(word_times(th, 1, "glub"))]
    ev += [(wt1(th, 2, "front"), ("squeak", 2)), (wt1(th, 2, "back"), ("squeak", 3)), (wt1(th, 2, "between"), ("squeak", 4)),
           (wt1(th, 3, "rinse") - 0.1, ("water", 1)), (wt1(th, 3, "dry"), ("whoosh", 1))]
    th = "rest"
    ev += [(wt1(th, 0, "sip"), ("slurp", 0)), (wt1(th, 0, "snuggle"), ("whoosh", 2)),
           (wt1(th, 1, "sleep"), ("yawn", 0)), (wt1(th, 2, "bunny") - 0.2, ("steps", 0)), (wt1(th, 2, "bear"), ("squeak", 5)),
           (wt1(th, 3, "kind"), ("chimes", 1))]
    oh = outro_hits()
    ev += [(oh["sneeze"], ("sneeze", 1)), (oh["away"], ("chimes", 2)), (oh["play"], ("boing", 1))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(52)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def piano(m, d=0.7):
        # warm upright piano: decaying partials with slight inharmonic stretch + hammer thump
        t = T(d); f = midi_f(m)
        y = sum(a * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (2.2 + 1.6 * h))
                for h, a in ((1, 1.0), (2, 0.55), (3, 0.3), (4, 0.18), (5, 0.08)))
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def ubass(m, d=0.75):
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10))
        return y * np.exp(-t * 3.0) * np.minimum(1, t / 0.006)
    @functools.lru_cache(None)
    def ooh(m, d):
        # "ooh" choir: low-harmonic tone, gentle vibrato, slow swell (two slightly detuned voices)
        t = T(d); f = midi_f(m)
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t)
        y = 0
        for det in (0.997, 1.003):
            ph = 2 * np.pi * np.cumsum(f * det * vib) / SR
            y = y + np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
        return y * np.minimum(1, t / 0.45) * np.clip((d - t) / 0.35, 0, 1)
    @functools.lru_cache(None)
    def sax(m, d=0.5):
        # breathy tenor-ish sax: odd-heavy partials, vibrato after onset, breath noise
        t = T(d); f = midi_f(m)
        vib = 1 + 0.008 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        y = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.45 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph) + 0.15 * np.sin(5 * ph)
        br = np.random.default_rng(m).standard_normal(len(t)); br = br - np.convolve(br, np.ones(4) / 4, "same")
        return (y + 0.25 * br) * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def snap(k=0):
        t = T(0.09); x = np.random.default_rng(30 + k).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        return (x + 0.6 * np.sin(2 * np.pi * 2100 * t)) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); f = 55 + 60 * np.exp(-t * 35)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    @functools.lru_cache(None)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)) * np.exp(-t * 3) * np.minimum(1, t * 900)
    def noise(d, seed, smooth_n=1):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return np.convolve(x, np.ones(smooth_n) / smooth_n, "same") if smooth_n > 1 else x
    def whistle(f0, f1, d=0.45):
        t = T(d); fr = f0 + (f1 - f0) * (t / d) ** 0.8
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 0.6 * (1 + 0.08 * np.sin(2 * np.pi * 7 * t))
    def sneeze(d=0.55):
        # "CHOO": sharp noise burst with a falling resonant tone
        t = T(d); x = noise(d, 77, 3)
        fr = 900 * np.exp(-t * 3) + 250
        tone = np.sin(2 * np.pi * np.cumsum(fr) / SR)
        env = np.minimum(1, t / 0.01) * np.exp(-t * 6)
        return (x * 0.9 + tone * 0.5) * env
    def boing(f=180, d=0.45, depth=0.35):
        t = T(d); fr = f * (1 + depth * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def honk(f=233, d=0.32):
        # soft, silly nose-blow honk: nasal pulse tone
        t = T(d); ph = 2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 18 * t))) / SR
        y = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.5 * np.sin(3 * ph) + 0.3 * np.sin(5 * ph)
        return y * np.sin(np.pi * t / d) ** 0.7
    def rustle(d=0.35, seed=0):
        t = T(d); x = noise(d, 60 + seed)
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        crack = (np.random.default_rng(seed + 5).random(len(t)) > 0.985).astype(float)
        return (x * 0.5 + crack * 2) * np.sin(np.pi * t / d)
    def clank(f=520, d=0.5):
        t = T(d)
        y = sum(np.sin(2 * np.pi * f * r * t) * a for r, a in ((1, 1), (2.41, 0.6), (3.9, 0.4), (5.3, 0.2)))
        return y * np.exp(-t * 9) * np.minimum(1, t * 1500)
    def water(d=1.2, seed=0):
        t = T(d); x = noise(d, 40 + seed, 6)
        gurgle = 1 + 0.4 * np.sin(2 * np.pi * 11 * t) * np.sin(2 * np.pi * 1.7 * t)
        return x * gurgle * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.3, 0, 1)
    def glub(k=0, d=0.22):
        t = T(d); fr = (300 + 90 * k) * (1 + 2.2 * (t / d))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 1.5
    def squeak(f=1700, d=0.18):
        t = T(d); fr = f * (1 + 0.25 * np.sin(np.pi * t / d))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 2
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    def chimes_up(st, g=0.035):
        for j, m in enumerate([81, 85, 88, 93, 97]): add(bell(m, 1.0), st + j * 0.06, g)

    # chords — A major, I-vi-IV-V (doo-wop)
    CH = {"A": (57, 61, 64, 69), "F#m": (57, 61, 66, 69), "D": (57, 62, 66, 69), "E": (56, 59, 64, 68)}
    RT = {"A": 45, "F#m": 42, "D": 38, "E": 40}
    WALK = {"A": (0, 4, 7, 9), "F#m": (0, 3, 7, 8), "D": (0, 4, 7, 9), "E": (0, 4, 7, 5)}
    prog_ = ["D", "E"] + ["A", "F#m", "D", "E"] * 4 + ["D", "E", "A"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for beat in range(4):
                tb = t0 + beat * BEAT
                if b == 0 and beat < 2: continue
                add(ubass(rt + WALK[ch][beat]), tb, 0.34)
                if beat in (0, 2): add(kick(), tb, 0.16)
                if beat in (1, 3): add(snap(beat), tb, 0.12)
                for k in range(3):
                    g = 0.05 if k == 0 else 0.03
                    for j, m in enumerate(cm[1:]): add(piano(m + 12, 0.5), tb + k * TRIP + j * 0.004, g)
            for j, m in enumerate(cm[1:]): add(ooh(m, BAR + 0.25), t0, 0.018)
            # sax answer licks in the tails of lines 2 + 4 (and outro line 1)
            if role in (1, 3) or b == 18:
                lick = [cm[3] + 12, cm[2] + 12, cm[1] + 12] if role == 1 else [cm[1] + 12, cm[2] + 12, cm[3] + 12, cm[3] + 14]
                for j, m in enumerate(lick): add(sax(m - 12, 0.32 if j < len(lick) - 1 else 0.6), t0 + 3 * BEAT + j * TRIP, 0.05)
            if role == 3 or b == 1:   # piano triplet run up into the next verse
                for j, m in enumerate([69, 73, 76, 81, 85, 88]):
                    add(piano(m, 0.5), t0 + 3 * BEAT + 0.05 + j * TRIP / 2, 0.06)
        else:
            for j, m in enumerate((57, 61, 64, 69, 73, 76, 81)): add(piano(m, 1.6), t0 + j * 0.05, 0.08)
            add(ubass(33, 1.4), t0, 0.35); add(ooh(69, 2.2), t0, 0.03); add(ooh(73, 2.2), t0, 0.025)
            chimes_up(t0 + 0.4, 0.03)
    # intro hook: "ah-ah-ah" rising slide whistle, ACHOO!, piano triplet run, double snap
    for j in range(3): add(whistle(500 + 220 * j, 700 + 260 * j, 0.22), 0.05 + j * 0.24, 0.035)
    add(sneeze(0.6), 0.78, 0.30)
    for j, m in enumerate((69, 73, 76, 81, 85, 88)): add(piano(m, 0.6), 1.1 + j * TRIP / 2, 0.07)
    add(snap(1), 1.65, 0.15); add(snap(2), 1.65 + TRIP, 0.13)
    for k in range(len(TITLE_T)):
        add(bell(N["A6"] + [0, 4, 7, 12][k], 0.6), TITLE_T[k], 0.03)
    for st, (kind, arg) in sfx_events():
        if kind == "star": add(bell(93 + 2 * arg, 1.4), st, 0.05); chimes_up(st + 0.05, 0.03)
        elif kind == "tickle": add(whistle(1800, 2400, 0.25), st, 0.02); add(whistle(2400, 1900, 0.25), st + 0.25, 0.02)
        elif kind == "inhale":
            for j in range(3): add(whistle(450 + 200 * j, 650 + 220 * j, 0.2), st + j * 0.18, 0.03)
        elif kind == "sneeze": add(sneeze(0.55), st, 0.26)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.16)
        elif kind == "ting": add(bell(96, 1.0), st, 0.04)
        elif kind == "boing": add(boing(220 + 60 * arg, 0.45, 0.4), st, 0.06)
        elif kind == "pops":
            for j in range(4): add(glub(j + 2, 0.12), st + j * 0.12, 0.08)
        elif kind == "fwip": add(rustle(0.25, 0), st, 0.12); add(whistle(600, 1500, 0.2), st, 0.03)
        elif kind == "chimes": chimes_up(st, 0.028)
        elif kind == "honk": add(honk(220 + 30 * arg, 0.3), st, 0.06)
        elif kind == "rustle": add(rustle(0.3, arg + 1), st, 0.12)
        elif kind == "clank": add(clank(480 + 140 * arg, 0.45), st, 0.06)
        elif kind == "whistle_dn": add(whistle(1400, 500, 0.4), st, 0.035)
        elif kind == "water": add(water(1.3, arg), st, 0.09)
        elif kind == "squeak": add(squeak(1500 + 150 * (arg % 3), 0.16), st, 0.035)
        elif kind == "glub": add(glub(arg), st, 0.12)
        elif kind == "slurp": add(glub(1, 0.18), st, 0.08); add(glub(2, 0.16), st + 0.18, 0.07)
        elif kind == "yawn": add(whistle(700, 380, 0.7), st, 0.03)
        elif kind == "steps":
            for j in range(3): add(kick(), st - 0.5 + j * 0.25, 0.06)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(bell(N[m] - 12, 0.7), L["syl"][k], 0.08)
    return out

def make_audio(path):
    n = int((DUR + 1.5) * SR)
    out = make_music(n, True)
    out /= np.abs(out).max() * 1.12
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing helpers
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
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0, pose=None):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 95, 395, cx - 15, 435), fill=ORANGE)
        ell(d, s, (cx + 15, 395, cx + 95, 435), fill=ORANGE)
        for side in ((-1,) if pose == "elbow" else (-1, 1)):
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
        if pose == "elbow":   # right flipper bent up across the beak: sneeze into the elbow
            arm = [(cx + 112, 252), (cx + 72, 216), (cx + 22, 197), (cx - 36, 184), (cx - 88, 170)]
            line(d, s, arm, NAVY, 58)
            for x, y in arm: ell(d, s, (x - 29, y - 29, x + 29, y + 29), fill=NAVY)
            d.arc([(cx + 2) * s, 176 * s, (cx + 52) * s, 226 * s], 200, 300, fill=(70, 90, 130), width=4 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def paste_rot(base, spr, cx, cy_bottom, angle=0, scale=1.0, sx=1.0):
    if scale != 1.0 or sx != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale))), Image.LANCZOS)
    r = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy_bottom - spr.height - (r.height - spr.height) / 2)))

def beat_info(t):
    beat = t / BEAT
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
             lift=0, joy=False, no_shadow=False, hat=None, pose=None, force_blink=False):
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
    paste_rot(img, pip_sprite(flip, singing, blink or force_blink, joy, 1.0, pose), cx, bottom, tilt, scale)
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
def bunny_img(arms="down"):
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
            ell(d, s, (cx + k * 36 - 12, 150, cx + k * 36 + 12, 176), fill=INK)
            ell(d, s, (cx + k * 36 - 4, 154, cx + k * 36 + 4, 162), fill=(255, 255, 255))
            ell(d, s, (cx + k * 58 - 14, 188, cx + k * 58 + 14, 204), fill=BUN_P)
        poly(d, s, [(cx - 10, 186), (cx + 10, 186), (cx, 198)], fill=BUN_P)
        d.arc([(cx - 22) * s, 190 * s, cx * s, 214 * s], 0, 180, fill=INK, width=4 * s)
        d.arc([cx * s, 190 * s, (cx + 22) * s, 214 * s], 0, 180, fill=INK, width=4 * s)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def bunny_scaled(arms, s):
    spr = bunny_img(arms)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_bunny(img, t, x, ground, s=1.0, arms="down", hop=0.0):
    spr = bunny_scaled(arms, round(s, 3))
    shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)

@functools.lru_cache(None)
def chick_img(wing=False):
    w, h = 200, 210
    def f(d, s):
        cx = 100
        for k in (-1, 1): line(d, s, [(cx + k * 22, 180), (cx + k * 22, 200)], ORANGE, 6)
        ell(d, s, (cx - 80, 40, cx + 80, 190), fill=(255, 220, 70))
        ell(d, s, (cx - 50, 0, cx + 0, 50), fill=(255, 220, 70))
        for k in (-1, 1):
            if wing: ell(d, s, (cx + k * 80 - 22, 50, cx + k * 80 + 22, 120), fill=(250, 200, 50))
            else: ell(d, s, (cx + k * 74 - 20, 100, cx + k * 74 + 20, 160), fill=(250, 200, 50))
            ell(d, s, (cx + k * 30 - 10, 80, cx + k * 30 + 10, 102), fill=INK)
            ell(d, s, (cx + k * 30 - 3, 84, cx + k * 30 + 3, 90), fill=(255, 255, 255))
            ell(d, s, (cx + k * 50 - 12, 110, cx + k * 50 + 12, 124), fill=(255, 160, 150))
        poly(d, s, [(cx - 14, 108), (cx + 14, 108), (cx, 126)], fill=ORANGE)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def chick_scaled(wing, s):
    spr = chick_img(wing)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_chick(img, t, x, ground, s=1.0, wing=False, hop=0.0):
    spr = chick_scaled(wing, round(s, 3))
    shadow(img, x, ground, 130 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 4 - hop)

# ---------------------------------------------------------------- glow / flames / menorah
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






# ---------------------------------------------------------------- Sea friends (NEW original designs)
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



# ---------------------------------------------------------------- Healthy-habits kit (NEW original designs)
FEATHER = (255, 140, 190)
@functools.lru_cache(None)
def feather_img():
    def f(d, s):
        pts = bez((45, 228), (-10, 150), (10, 40), (48, 8)) + bez((48, 8), (95, 50), (100, 150), (45, 228))
        poly(d, s, pts, fill=FEATHER)
        poly(d, s, bez((45, 210), (18, 150), (26, 60), (48, 24)) + bez((48, 24), (70, 60), (74, 150), (45, 210)), fill=lighter(FEATHER, 40))
        for k in range(5):
            y = 60 + k * 30
            line(d, s, [(48, y + 14), (20 + k * 2, y)], lighter(FEATHER, 60), 3)
            line(d, s, [(48, y + 14), (78 - k * 2, y)], lighter(FEATHER, 60), 3)
        line(d, s, [(45, 238), (48, 20)], darker(FEATHER, 50), 4)
    return aa_layer((96, 244), f)

def draw_feather(img, x, y, ang, s=1.0):
    spr = cached_scaled("feather", lambda: feather_img(), (), s)
    put(img, spr, x, y, ang)

GERM_COLS = [(130, 210, 90), (90, 200, 170), (180, 220, 70), (150, 190, 240)]
def germ(d, x, y, r, col, ph=0.0, a=255):
    for j in range(8):
        aa = j * math.pi / 4 + ph
        bx, by = x + math.cos(aa) * r * 0.92, y + math.sin(aa) * r * 0.92
        d.ellipse([bx - r * 0.28, by - r * 0.28, bx + r * 0.28, by + r * 0.28], fill=col + (a,))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    d.ellipse([x - r * 0.62, y - r * 0.7, x - r * 0.1, y - r * 0.25], fill=lighter(col, 50) + (a,))
    for k in (-1, 1):
        d.ellipse([x + k * r * 0.32 - r * 0.13, y - r * 0.2, x + k * r * 0.32 + r * 0.13, y + r * 0.08], fill=INK + (a,))
    d.arc([x - r * 0.3, y - r * 0.05, x + r * 0.3, y + r * 0.42], 20, 160, fill=INK + (a,), width=max(2, int(r * 0.12)))

def tissue_box(d, x, base, s=1.0, tissue=1.0, col=(120, 190, 255)):
    w, h = 210 * s, 120 * s
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], int(16 * s), fill=col)
    for j in range(5):
        for i in range(2):
            cx, cy = x - w / 2 + 25 * s + j * 40 * s + (i * 20 * s), base - h + 30 * s + i * 45 * s
            if cx < x + w / 2 - 10 * s: d.ellipse([cx - 7 * s, cy - 7 * s, cx + 7 * s, cy + 7 * s], fill=lighter(col, 70))
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base - h + 18 * s], int(8 * s), fill=darker(col, 25))
    d.ellipse([x - 60 * s, base - h - 6 * s, x + 60 * s, base - h + 14 * s], fill=darker(col, 60))
    if tissue > 0:
        th = 70 * s * tissue
        pts = [(x - 40 * s, base - h + 4 * s), (x - 52 * s, base - h - th * 0.7), (x - 20 * s, base - h - th),
               (x, base - h - th * 0.75), (x + 24 * s, base - h - th * 1.05), (x + 50 * s, base - h - th * 0.6), (x + 40 * s, base - h + 4 * s)]
        d.polygon(pts, fill=WHITE, outline=(200, 220, 240))

def tissue(img, x, y, s=1.0, ang=0.0, fold=0.0):
    """loose tissue: fold 0 = open wavy sheet, 1 = small folded square."""
    lay = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    q = smooth(fold)
    w = (120 - 62 * q) * s; h = (110 - 58 * q) * s
    cx, cy = 130, 130
    top = [(cx - w / 2 + i * w / 6, cy - h / 2 + (8 * s * (1 - q)) * math.sin(i * 1.7)) for i in range(7)]
    pts = top + [(cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    ld.polygon(pts, fill=WHITE, outline=(190, 210, 235))
    if q > 0.3:
        ld.line([(cx - w / 2 + 4, cy), (cx + w / 2 - 4, cy)], fill=(200, 215, 235), width=3)
        ld.line([(cx, cy - h / 2 + 4), (cx, cy + h / 2 - 4)], fill=(200, 215, 235), width=3)
    else:
        for k in range(3): ld.line([(cx - w / 3, cy - h / 4 + k * h / 4), (cx + w / 3, cy - h / 4 + k * h / 4)], fill=(232, 240, 250), width=3)
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC)
    comp(img, lay, x - 130, y - 130)

BIN_COL = (90, 200, 170)
def pedal_bin(d, x, base, s=1.0, lid=0.0, press=0.0):
    tw, bw, h = 170 * s, 140 * s, 210 * s
    d.polygon([(x - tw / 2, base - h), (x + tw / 2, base - h), (x + bw / 2, base - 8 * s), (x - bw / 2, base - 8 * s)], fill=BIN_COL)
    for k in (-1, 1): d.line([(x + k * 30 * s, base - h + 30 * s), (x + k * 25 * s, base - 30 * s)], fill=lighter(BIN_COL, 40), width=int(8 * s))
    d.rounded_rectangle([x - 40 * s, base - 14 * s + 6 * s * press, x + 40 * s, base + 2 * s + 6 * s * press], int(6 * s), fill=SILVER, outline=darker(SILVER, 50))
    d.rectangle([x - bw / 2 - 4 * s, base - 14 * s, x + bw / 2 + 4 * s, base - 4 * s], fill=darker(BIN_COL, 50))
    # lid hinged at the back-right corner
    hx, hy = x + tw / 2 + 4 * s, base - h
    a = math.radians(-75 * smooth(lid))
    lp = [(-tw - 8 * s, 0), (0, 0), (0, -18 * s), (-tw * 0.3, -30 * s), (-tw * 0.7, -30 * s), (-tw - 8 * s, -18 * s)]
    pts = [(hx + px * math.cos(a) - py * math.sin(a), hy + px * math.sin(a) + py * math.cos(a)) for px, py in lp]
    d.polygon(pts, fill=darker(BIN_COL, 30), outline=darker(BIN_COL, 70))
    kx, ky = (pts[3][0] + pts[4][0]) / 2, (pts[3][1] + pts[4][1]) / 2
    d.ellipse([kx - 14 * s, ky - 10 * s, kx + 14 * s, ky + 8 * s], fill=SILVER)

def pump_bottle(d, x, base, s=1.0, press=0.0, col=(255, 150, 190)):
    d.rounded_rectangle([x - 50 * s, base - 150 * s, x + 50 * s, base], int(22 * s), fill=col)
    d.rounded_rectangle([x - 34 * s, base - 110 * s, x + 34 * s, base - 40 * s], int(10 * s), fill=lighter(col, 60))
    heart(d, x, base - 82 * s, 18 * s, col)
    py = base - 150 * s + 14 * s * press
    d.rectangle([x - 8 * s, py - 50 * s, x + 8 * s, base - 150 * s], fill=WHITE)
    d.rounded_rectangle([x - 34 * s, py - 66 * s, x + 18 * s, py - 46 * s], int(8 * s), fill=WHITE)
    d.rounded_rectangle([x - 54 * s, py - 62 * s, x - 26 * s, py - 50 * s], int(5 * s), fill=WHITE)
    d.ellipse([x + 26 * s, base - 140 * s, x + 40 * s, base - 110 * s], fill=(255, 255, 255))

def foam(img, x, y, amt, t, seed=1):
    if amt <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(int(16 * amt) + 1):
        bx = x + rng.uniform(-150, 150) * min(1, amt + 0.3) + 6 * math.sin(t * 5 + k)
        by = y + rng.uniform(-50, 40) + 4 * math.cos(t * 4 + k)
        r = rng.uniform(16, 34) * min(1, amt * 1.5)
        ld.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255, 235), outline=(180, 220, 245, 255), width=3)
        ld.arc([bx - r * 0.6, by - r * 0.6, bx + r * 0.2, by + r * 0.2], 190, 260, fill=(200, 240, 255, 255), width=3)
    img.alpha_composite(lay)

def bubble(d, x, y, r, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 245, 255, int(90 * a / 255)), outline=(150, 210, 245, a), width=max(2, int(r * 0.12)))
    d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.25], fill=(255, 255, 255, a))

def pop_fx(img, t, t0, x, y, col=(150, 210, 245), dur=0.4, r=50):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur; d = ImageDraw.Draw(img)
    for k in range(8):
        a = k * math.pi / 4
        r0, r1 = r * (0.4 + 0.8 * q), r * (0.7 + 1.0 * q)
        d.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], fill=col, width=int(8 * (1 - q)) + 2)

def tap(d, x, y_top, s=1.0, on=0.0):
    """chrome tap standing on the counter at x; spout points left. returns spout mouth (x, y)."""
    d.rounded_rectangle([x - 20 * s, y_top - 120 * s, x + 20 * s, y_top], int(10 * s), fill=SILVER, outline=darker(SILVER, 50), width=3)
    d.rounded_rectangle([x - 90 * s, y_top - 130 * s, x + 10 * s, y_top - 100 * s], int(14 * s), fill=SILVER, outline=darker(SILVER, 50), width=3)
    d.rounded_rectangle([x - 92 * s, y_top - 112 * s, x - 66 * s, y_top - 84 * s], int(6 * s), fill=darker(SILVER, 20))
    a = math.radians(-40 * on)
    hx, hy = x, y_top - 132 * s
    d.line([(hx, hy), (hx + 60 * s * math.cos(a), hy - 10 * s + 60 * s * math.sin(a))], fill=darker(SILVER, 30), width=int(14 * s))
    d.ellipse([hx + 60 * s * math.cos(a) - 14 * s, hy - 24 * s + 60 * s * math.sin(a), hx + 60 * s * math.cos(a) + 14 * s, hy + 4 * s + 60 * s * math.sin(a)], fill=(120, 190, 255))
    return x - 79 * s, y_top - 84 * s

def water_stream(img, x, y0, y1, amt, t):
    if amt <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    w = 22 * amt
    ld.rounded_rectangle([x - w / 2, y0, x + w / 2, y1], int(w / 2), fill=(140, 210, 255, 210))
    for k in range(4):
        yy = y0 + ((t * 600 + k * 40) % max(1, (y1 - y0)))
        ld.line([(x - w / 4, yy), (x - w / 4, min(y1, yy + 22))], fill=(235, 250, 255, 230), width=4)
    for k in range(5):
        a = math.pi + k * math.pi / 4 + 0.3 * math.sin(t * 9 + k)
        ld.ellipse([x + math.cos(a) * 34 - 6, y1 + math.sin(a) * 16 - 6, x + math.cos(a) * 34 + 6, y1 + math.sin(a) * 16 + 6], fill=(170, 225, 255, int(230 * amt)))
    img.alpha_composite(lay)

def counter(d, y_top, x0=150, x1=930):
    d.rectangle([x0 + 20, y_top + 34, x1 - 20, 1250], fill=(255, 250, 240))
    for k in range(3):
        cx0 = x0 + 40 + k * (x1 - x0 - 80) / 3
        d.rounded_rectangle([cx0 + 8, y_top + 52, cx0 + (x1 - x0 - 80) / 3 - 8, 1236], 14, fill=(250, 240, 225), outline=(225, 205, 180), width=4)
        d.rounded_rectangle([cx0 + (x1 - x0 - 80) / 6 - 26, y_top + 80, cx0 + (x1 - x0 - 80) / 6 + 26, y_top + 94], 7, fill=(200, 170, 140))
    d.rounded_rectangle([x0, y_top, x1, y_top + 40], 16, fill=(235, 245, 255), outline=(180, 200, 225), width=4)
    d.arc([380, y_top - 40, 700, y_top + 30], 10, 170, fill=(180, 200, 225), width=5)

def towel(img, x, y, s=1.0, ang=0.0, col=(255, 200, 90)):
    lay = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    w, h = 170 * s, 120 * s
    ld.rounded_rectangle([150 - w / 2, 150 - h / 2, 150 + w / 2, 150 + h / 2], int(18 * s), fill=col)
    for k in range(2):
        yy = 150 + h / 2 - 22 * s - k * 22 * s
        ld.rectangle([150 - w / 2, yy, 150 + w / 2, yy + 8 * s], fill=WHITE)
    for k in range(9):
        xx = 150 - w / 2 + 8 * s + k * (w - 16 * s) / 8
        ld.line([(xx, 150 + h / 2), (xx, 150 + h / 2 + 10 * s)], fill=col, width=4)
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC)
    comp(img, lay, x - 150, y - 150)

@functools.lru_cache(None)
def bear_img(k=1.0):
    BR, BRL = (190, 130, 80), (240, 200, 150)
    def f(d, s):
        cx = 100
        for kk in (-1, 1):
            ell(d, s, (cx + kk * 52 - 24, 10, cx + kk * 52 + 24, 58), fill=BR)
            ell(d, s, (cx + kk * 52 - 12, 22, cx + kk * 52 + 12, 46), fill=BRL)
            ell(d, s, (cx + kk * 46 - 28, 160, cx + kk * 46 + 28, 214), fill=BR)
            ell(d, s, (cx + kk * 70 - 20, 100, cx + kk * 70 + 20, 160), fill=BR)
        ell(d, s, (cx - 60, 90, cx + 60, 200), fill=BR)
        ell(d, s, (cx - 36, 112, cx + 36, 186), fill=BRL)
        ell(d, s, (cx - 64, 20, cx + 64, 120), fill=BR)
        ell(d, s, (cx - 26, 66, cx + 26, 106), fill=BRL)
        ell(d, s, (cx - 10, 70, cx + 10, 84), fill=INK)
        for kk in (-1, 1): ell(d, s, (cx + kk * 26 - 7, 48, cx + kk * 26 + 7, 62), fill=INK)
        d.arc([(cx - 12) * s, 80 * s, (cx + 12) * s, 98 * s], 20, 160, fill=INK, width=3 * s)
        heart(d, cx * s, 150 * s, 16 * s, PINK)
    return aa_layer((int(200 * k), int(220 * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_bear(img, x, y_bottom, s=1.0, ang=0):
    spr = cached_scaled("bear", bear_img, (), s)
    put(img, spr, x, y_bottom - spr.height / 2, ang)

def cup(d, x, base, s=1.0, level=0.7):
    w0, w1, h = 70 * s, 56 * s, 110 * s
    d.polygon([(x - w0 / 2, base - h), (x + w0 / 2, base - h), (x + w1 / 2, base), (x - w1 / 2, base)], fill=(225, 240, 255))
    wy = base - h * level
    q = 1 - level
    d.polygon([(x - (w0 / 2 - (w0 - w1) / 2 * q) + 4, wy), (x + (w0 / 2 - (w0 - w1) / 2 * q) - 4, wy), (x + w1 / 2 - 4, base - 4), (x - w1 / 2 + 4, base - 4)], fill=(130, 200, 255))
    d.line([(x + 6 * s, base - 20 * s), (x + 16 * s, base - h - 40 * s), (x + 40 * s, base - h - 56 * s)], fill=PINK, width=int(9 * s))
    d.line([(x - w0 / 2 + 8, base - h + 10), (x - w1 / 2 + 8, base - 12)], fill=WHITE, width=5)

def zzz(img, t, t0, x, y, dur=2.4):
    if t < t0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        q = ((t - t0) / dur + k / 3) % 1
        a = math.sin(math.pi * q)
        if a > 0.05:
            outlined(d, (x + 60 * q + 18 * math.sin(q * 6), y - 200 * q), "Z", font(int(40 + 30 * q), True), (200, 180, 255), stroke=DEEP, sw=5, anchor="mm")

def num_badge(img, t, t0, x, y, txt, col, r=58):
    p = pop_in(t, t0, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img); rr = r * min(1.15, p)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE, outline=col, width=8)
    outlined(d, (x, y + 3), txt, font(int(rr * 1.1), True), col, stroke=DEEP, sw=5, anchor="mm")

def window(d, box, sky0, sky1, snow=True, seed=1, frame=WHITE):
    x0, y0, x1, y1 = box
    for j in range(int(y1 - y0)):
        q = j / (y1 - y0)
        d.line([(x0, y0 + j), (x1, y0 + j)], fill=blend(sky0, sky1, q))
    if snow:
        rng = random.Random(seed)
        for k in range(18):
            x, y = rng.uniform(x0 + 8, x1 - 8), rng.uniform(y0 + 8, y1 - 8)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WHITE)
        d.polygon([(x0, y1 - 30), (x0 + (x1 - x0) * 0.4, y1 - 55), (x1, y1 - 25), (x1, y1), (x0, y1)], fill=(248, 250, 255))
    d.rectangle(box, outline=frame, width=16)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=frame, width=12)
    d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=frame, width=12)
    d.rounded_rectangle([x0 - 26, y1 - 6, x1 + 26, y1 + 22], 8, fill=frame)

def sofa(d, x0, x1, base, col=(120, 170, 235)):
    d.rounded_rectangle([x0, base - 300, x1, base - 110], 50, fill=col)
    d.rounded_rectangle([x0 - 40, base - 190, x0 + 70, base - 30], 34, fill=darker(col, 20))
    d.rounded_rectangle([x1 - 70, base - 190, x1 + 40, base - 30], 34, fill=darker(col, 20))
    d.rounded_rectangle([x0 + 40, base - 150, x1 - 40, base - 40], 26, fill=lighter(col, 20))
    d.rounded_rectangle([x0 + 90, base - 260, x0 + 190, base - 160], 26, fill=(255, 200, 90))
    for xx in (x0 + 10, x1 - 30): d.rectangle([xx, base - 30, xx + 20, base], fill=WOOD_D)

def frame_pic(d, x, y, w, h, col, kind="heart"):
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 10, fill=WOOD_L)
    d.rectangle([x - w / 2 + 14, y - h / 2 + 14, x + w / 2 - 14, y + h / 2 - 14], fill=(255, 252, 240))
    if kind == "heart": heart(d, x, y - 6, min(w, h) * 0.22, col)
    elif kind == "sun": sun(d, x, y, min(w, h) * 0.16, col)
    else: d.polygon(star_pts(x, y, min(w, h) * 0.26), fill=col)

def icon(d, kind, x, y, r):
    if kind == "elbow":
        pts = [(x + r * 0.5, y + r * 0.5), (x + r * 0.05, y + r * 0.1), (x - r * 0.5, y - r * 0.2)]
        d.line(pts, fill=NAVY, width=max(4, int(r * 0.34)), joint="curve")
        for px, py in (pts[0], pts[-1], pts[1]): d.ellipse([px - r * 0.17, py - r * 0.17, px + r * 0.17, py + r * 0.17], fill=NAVY)
        for k in range(3):
            a = -2.2 + k * 0.45
            d.line([(x - r * 0.05 + math.cos(a) * r * 0.42, y - r * 0.1 + math.sin(a) * r * 0.42),
                    (x - r * 0.05 + math.cos(a) * r * 0.62, y - r * 0.1 + math.sin(a) * r * 0.62)], fill=(120, 200, 255), width=max(2, int(r * 0.08)))
    elif kind == "tissue":
        tissue_box(d, x, y + r * 0.45, r / 260, 1.0)
    elif kind == "soap":
        pump_bottle(d, x - r * 0.12, y + r * 0.55, r / 230)
        for k, (dx, dy, rr) in enumerate(((0.38, -0.3, 0.16), (0.5, 0.05, 0.11), (0.3, 0.3, 0.09))):
            d.ellipse([x + dx * r - rr * r, y + dy * r - rr * r, x + dx * r + rr * r, y + dy * r + rr * r], fill=(225, 245, 255), outline=(120, 190, 240), width=2)
    elif kind == "heart":
        heart(d, x, y - r * 0.05, r * 0.5, PINK)
        d.ellipse([x - r * 0.3, y - r * 0.38, x - r * 0.12, y - r * 0.2], fill=(255, 200, 220))

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def room(wall0, wall1, floor0, floor1, floor_y=1120, boards=True):
    bg = vgrad(wall0, wall1).convert("RGBA")
    d = ImageDraw.Draw(bg)
    for j in range(int(H - floor_y)):
        q = j / (H - floor_y)
        d.line([(0, floor_y + j), (W, floor_y + j)], fill=blend(floor0, floor1, q))
    if boards:
        for k in range(1, 6):
            y = floor_y + k * k * 9
            d.line([(0, y), (W, y)], fill=darker(floor0, 18), width=3)
    d.rectangle([0, floor_y - 18, W, floor_y], fill=darker(wall1, 25))
    return bg

def background(theme):
    if theme == "intro":
        bg = room((255, 236, 150), (255, 222, 160), (240, 190, 130), (220, 160, 105))
        d = ImageDraw.Draw(bg)
        for k in range(16):
            a0 = k * 22.5
            if k % 2 == 0:
                d.pieslice([540 - 1400, 760 - 1400, 540 + 1400, 760 + 1400], a0, a0 + 11.25, fill=(255, 244, 190))
        d.rectangle([0, 1102, W, H], fill=(240, 190, 130))
        for k in range(1, 6): d.line([(0, 1120 + k * k * 9), (W, 1120 + k * k * 9)], fill=(222, 172, 115), width=3)
        d.rectangle([0, 1102, W, 1120], fill=(235, 200, 140))
        d.ellipse([200, 1150, 880, 1290], fill=(255, 150, 150)); d.ellipse([240, 1162, 840, 1278], fill=(255, 190, 180))
        return bg
    if theme == "elbow":
        bg = room((255, 214, 190), (255, 230, 210), (214, 160, 112), (190, 136, 92))
        d = ImageDraw.Draw(bg)
        for y in range(470, 1090, 70):
            for x in range(30 + (35 if (y // 70) % 2 else 0), W, 70):
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 238, 222))
        window(d, (90, 560, 400, 860), (150, 190, 240), (205, 225, 250), True, 3)
        frame_pic(d, 610, 640, 150, 120, PINK, "heart")
        sofa(d, 700, 1060, 1180, (120, 170, 235))
        d.ellipse([120, 1160, 900, 1300], fill=(255, 175, 120)); d.ellipse([170, 1176, 850, 1284], fill=(255, 205, 150))
        return bg
    if theme == "tissue":
        bg = room((190, 232, 220), (210, 240, 230), (226, 200, 160), (205, 175, 135))
        d = ImageDraw.Draw(bg)
        d.rectangle([0, 900, W, 1102], fill=(150, 210, 195))
        for x in range(30, W, 170): d.rounded_rectangle([x, 930, x + 140, 1080], 10, outline=(120, 190, 175), width=5)
        d.rectangle([0, 890, W, 906], fill=(250, 250, 245))
        frame_pic(d, 250, 640, 130, 160, (255, 180, 60), "sun"); frame_pic(d, 820, 620, 160, 130, PIPC, "star")
        # little table on the left
        d.rounded_rectangle([60, 1040, 340, 1066], 10, fill=WOOD)
        for xx in (82, 300): d.rectangle([xx, 1066, xx + 18, 1235], fill=WOOD_D)
        d.ellipse([360, 1180, 760, 1280], fill=(120, 170, 235)); d.ellipse([390, 1190, 730, 1270], fill=(160, 200, 245))
        return bg
    if theme == "wash":
        bg = room((200, 240, 250), (215, 245, 250), (200, 220, 235), (180, 200, 220), 1150, False)
        d = ImageDraw.Draw(bg)
        for y in range(440, 1150, 80):
            for x in range(0, W, 80):
                d.rectangle([x + 3, y + 3, x + 77, y + 77], fill=(225, 248, 252) if (x // 80 + y // 80) % 2 else (210, 240, 248))
        for y in range(1150, H, 70):
            for x in range(0, W, 70): d.rectangle([x + 2, y + 2, x + 68, y + 68], fill=(190, 215, 232) if (x // 70 + y // 70) % 2 else (175, 200, 222))
        d.ellipse([370, 470, 710, 810], fill=(255, 210, 130)); d.ellipse([388, 488, 692, 792], fill=(225, 240, 255))
        d.line([(450, 540), (520, 500)], fill=WHITE, width=12); d.line([(440, 590), (560, 520)], fill=WHITE, width=8)
        d.rounded_rectangle([830, 760, 1000, 780], 8, fill=SILVER)
        for k, c in enumerate(((255, 160, 160), (160, 200, 255))): d.rounded_rectangle([850 + k * 70, 780, 905 + k * 70, 920], 12, fill=c)
        return bg
    if theme == "rest":
        bg = room((205, 190, 245), (220, 205, 250), (170, 130, 200), (150, 110, 180))
        d = ImageDraw.Draw(bg)
        for k in range(12):
            x = 40 + k * 90
            d.polygon(star_pts(x, 470 + (k % 3) * 30, 12), fill=(235, 225, 255))
        d.rounded_rectangle([40, 1060, 200, 1084], 10, fill=WOOD)
        d.rectangle([56, 1084, 184, 1235], fill=WOOD_L); d.rectangle([56, 1140, 184, 1146], fill=WOOD_D)
        d.ellipse([110, 1100, 130, 1120], fill=WOOD_D)
        d.rounded_rectangle([230, 820, 760, 1160], 70, fill=WOOD)
        d.rounded_rectangle([262, 850, 728, 1160], 54, fill=WOOD_L)
        d.ellipse([270, 940, 620, 1060], fill=(255, 255, 255)); d.ellipse([290, 952, 600, 1048], fill=(240, 240, 255))
        return bg
    if theme == "outro":
        bg = vgrad((140, 210, 255), (215, 240, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        sun(d, 900, 560, 70)
        cloud(d, 220, 560, 0.9); cloud(d, 640, 500, 0.7)
        d.ellipse([-300, 920, 700, 1400], fill=(130, 210, 120)); d.ellipse([400, 940, 1400, 1420], fill=(110, 195, 105))
        d.rectangle([0, 1120, W, H], fill=(120, 200, 110))
        tree(d, 110, 1080, 0.9); tree(d, 980, 1080, 1.0, (70, 160, 90))
        flowers(d, 22, 1130, 1240, 4)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- HEALTHY HABITS strip (top device)
SY = 322
BADGE_X = [458, 584, 710, 836]
BADGE_IC = ["elbow", "tissue", "soap", "heart"]
STRIP = (40, 160, 150)

@functools.lru_cache(None)
def _mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 70, 984, SY + 70], 34, fill=STRIP)
    d.rounded_rectangle([108, SY - 58, 972, SY + 58], 26, fill=(235, 252, 248))
    mp = _mini_pip(80); comp(img, mp, 118, SY - mp.height / 2 - 4)
    d = ImageDraw.Draw(img)
    outlined(d, (295, SY - 20), "HEALTHY", font(32, True), STRIP, stroke=WHITE, sw=4, anchor="mm")
    outlined(d, (295, SY + 22), "HABITS", font(36, True), STRIP, stroke=WHITE, sw=4, anchor="mm")
    for k, th in enumerate(THEMES):
        x = BADGE_X[k]; et = earn_t(th)
        got = all_lit or t >= et
        if got:
            p = 1 if all_lit else min(1.25, pop_in(t, et, 0.4))
            r = 50 * p
            d.ellipse([x - r, SY + 2 - r, x + r, SY + 2 + r], fill=TCOL[th], outline=WHITE, width=5)
            d.ellipse([x - r * 0.78, SY + 2 - r * 0.78, x + r * 0.78, SY + 2 + r * 0.78], fill=(255, 252, 235))
            icon(d, BADGE_IC[k], x, SY + 2, r * 0.8)
            if not all_lit and et <= t < et + 0.9:
                twinkles(img, t, et, (x - 70, SY - 70, x + 70, SY + 70), 6, 0.9, k + 2); d = ImageDraw.Draw(img)
        else:
            d.ellipse([x - 48, SY - 46, x + 48, SY + 50], outline=(160, 210, 200), fill=(220, 242, 238), width=4)
            outlined(d, (x, SY + 6), "?", font(40, True), (160, 210, 200), stroke=WHITE, sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(96 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = EARNSUB[th] if t >= earn_t(th) else SUB[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"achoo!": (255, 150, 110), "achoo": (255, 150, 110), "pip's": PIPC, "sneeze": (255, 150, 110), "song!": YEL,
        "tickle": FEATHER, "nose": PINK, "here": ORANGE, "comes": ORANGE, "goes": ORANGE, "into": WHITE, "elbow": PIPC,
        "bend": PIPC, "keep": LIME, "germs": LIME, "away": LIME, "friend": PINK, "runny": (110, 190, 255),
        "tissue": (110, 190, 255), "please": PINK, "blow": (110, 190, 255), "gently": PINK, "one": YEL, "two": YEL, "three": YEL,
        "fold": ORANGE, "up": ORANGE, "bin": BIN_COL, "lift": BIN_COL, "lid": BIN_COL, "drop": ORANGE, "in": BIN_COL,
        "soap": PINK, "water": AQUA, "rub": YEL, "scrub": YEL, "bubbles": (150, 210, 245), "popping": (150, 210, 245),
        "glub": AQUA, "front": ORANGE, "back": ORANGE, "between": ORANGE, "rinse": AQUA, "dry": YEL, "hands": PIPC,
        "clean": AQUA, "sip": AQUA, "snuggle": LAV, "tight": LAV, "rest": LAV, "body": LAV, "sleep": LAV, "night": LAV,
        "bunny": BUNC, "brings": BUNC, "cuddly": (220, 160, 110), "bear": (220, 160, 110), "friends": PINK, "kind": PINK,
        "show": PINK, "care": PINK, "wash": AQUA, "now": YEL, "i'm": YEL, "well": GREEN, "play": GREEN,
        "my": WHITE, "the": WHITE, "and": WHITE, "a": WHITE, "it": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), COLW.get(w.lower(), YEL))

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

def earned_fx(img, t, th, x=540, y=700):
    et = earn_t(th)
    if t >= et:
        burst2(img, t, et, EARNTXT[th], x, y, TCOL[th], 1.1, 120, DEEP)
        confetti(img, t, et, 1.8, 26, THEMES.index(th) + 3, 520)

def sneeze_fx(img, t, t0, x, y, dur=0.8, dirx=-1):
    """ACHOO! burst: speed puffs + text, aimed into the elbow."""
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur
    puffs(img, t, [(t0, x + dirx * 30, y), (t0 + 0.05, x + dirx * 70, y - 20), (t0 + 0.1, x + dirx * 40, y + 25)], 0.7, 0.7, (dirx * 80, -40))

GERMS = [(-40, -30, 0), (30, -50, 1), (60, 10, 2), (-10, 30, 3), (-70, 20, 0), (20, -5, 2)]
def germ_cluster(img, t, x, y, born, leave, pop_t, s=1.0):
    """friendly germ specks caught by the elbow; at `leave` they drift up and away, popping at pop_t."""
    if t < born: return
    d = ImageDraw.Draw(img)
    for k, (dx, dy, ci) in enumerate(GERMS):
        p = min(1, pop_in(t, born + k * 0.05, 0.3))
        if p <= 0: continue
        lq = smooth(prog(t, leave + k * 0.06, 1.1))
        gx = x + dx * s - lq * (180 + 50 * k) * (1 if k % 2 else 0.7) + 10 * math.sin(t * 6 + k)
        gy = y + dy * s - lq * (380 + 40 * k) + 8 * math.cos(t * 5 + k)
        pt = pop_t + k * 0.07
        if t >= pt:
            pop_fx(img, t, pt, gx, gy, lighter(GERM_COLS[ci], 20), 0.35, 30)
            twinkles(img, t, pt, (gx - 40, gy - 40, gx + 40, gy + 40), 3, 0.6, k + 9); d = ImageDraw.Draw(img)
            continue
        germ(d, gx, gy, 20 * s * p, GERM_COLS[ci], t * 2 + k)

# ---------------------------------------------------------------- verse 1: ELBOW (feather tickle, ah-ah-ACHOO into the elbow, germs away)
def scene_elbow(img, t):
    th = "elbow"
    tk = word_times(th, 0, "tickle"); nose = wt1(th, 0, "nose")
    here = wt1(th, 1, "here"); ach = wt1(th, 1, "achoo"); goes = wt1(th, 1, "goes")
    snz = wt1(th, 2, "sneeze"); elb = wt1(th, 2, "elbow"); bend = wt1(th, 2, "bend")
    germs = wt1(th, 3, "germs"); away = wt1(th, 3, "away"); fr = earn_t(th)
    px, sc = 470, 0.8
    pre = here <= t < ach - 0.05
    elbow_on = (ach - 0.08 <= t < goes + 0.45) or (snz - 0.1 <= t < bend + 0.5)
    lean = -9 * smooth(prog(t, here - 0.1, 0.4)) if pre else (8 if elbow_on else 0)
    lean += 4 * math.sin(t * 22) * window_amt(t, tk[0] - 0.1, nose + 0.2, 0.1) if len(tk) else 0
    jump = hop_arc(t, [fr], 0.45, 60)
    ret, tilt = draw_pip(img, t, px, GROUND, sc, 16, 4, flip_override=(120 if t >= fr else None), lean=lean,
                         joy=t >= fr or (tk[0] <= t < nose + 0.4), lift=jump, pose="elbow" if elbow_on else None,
                         force_blink=elbow_on or pre)
    bx, by = pip_pt(px, GROUND, sc, ret, tilt, 190, 182)
    # the feather drifts down, tickles the beak, then gets blown away
    st = verse_t(th)
    if t < ach + 0.9:
        dq = smooth(prog(t, st, max(0.4, tk[0] - st - 0.1)))
        fx = 820 + (bx + 70 - 820) * dq + 30 * math.sin(t * 2.5) * (1 - dq)
        fy = 520 + (by - 10 - 520) * dq
        ang = 40 + 25 * math.sin(t * 3) * (1 - dq)
        wig = window_amt(t, tk[0] - 0.1, here, 0.1)
        fx += 14 * math.sin(t * 30) * wig; ang += 22 * math.sin(t * 18) * wig
        bq = smooth(prog(t, ach, 0.8))
        fx += 600 * bq; fy -= 520 * bq + 120 * math.sin(math.pi * bq); ang += 300 * bq
        draw_feather(img, fx, fy, ang, 0.9)
    for k, s0 in enumerate(tk):
        sound_bubble(img, t, s0, "TICKLE!" if k == 0 else "TICKLE!", 780 - 60 * k, 700 + 70 * k, FEATHER, 0.55, 54)
    sound_bubble(img, t, here, "AH... AH...", 760, 650, ORANGE, max(0.6, ach - here), 58)
    ex, ey = pip_pt(px, GROUND, sc, ret, tilt, 90, 200)
    sneeze_fx(img, t, ach, ex, ey, 0.8, -1)
    burst2(img, t, ach, "ACHOO!", 560, 640, (255, 150, 110), 1.0, 130, DEEP)
    sneeze_fx(img, t, snz, ex, ey, 0.6, -1)
    if elb - 0.05 <= t < bend + 0.6:
        ring_hl(img, t, elb - 0.05, bend + 0.6, ex + 30, ey, 110, PIPC)
        sound_bubble(img, t, elb, "INTO MY ELBOW!", 560, 640, PIPC, bend - elb + 0.6, 54)
    germ_cluster(img, t, ex - 60, ey - 10, ach + 0.1, germs - 0.1, away + 0.35, 1.0)
    sound_bubble(img, t, away, "BYE BYE, GERMS!", 640, 560, GREEN, 0.9, 52)
    # Bunny pops up behind the sofa to cheer
    bq = smooth(prog(t, fr - 0.5, 0.4))
    if bq > 0:
        draw_bunny(img, t, 880, 1060 + 160 * (1 - bq), 0.55, "up" if t >= fr else "down")
        sofa(ImageDraw.Draw(img), 700, 1060, 1180, (120, 170, 235))
    hearts_up(img, t, fr, 600, 900, 1.3, 5, 3)
    earned_fx(img, t, th, 560, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 2: TISSUE (tissue pops out, blow 1-2-3, fold, pedal bin)
def scene_tissue(img, t):
    th = "tissue"
    runny = wt1(th, 0, "runny"); tis = wt1(th, 0, "tissue"); please = wt1(th, 0, "please")
    blow = wt1(th, 1, "blow"); cnt = [wt1(th, 1, w) for w in ("one", "two", "three")]; three_e = we1(th, 1, "three")
    fold = wt1(th, 2, "fold"); upw = wt1(th, 2, "up"); binw = wt1(th, 2, "bin")
    lift = wt1(th, 3, "lift"); drop = wt1(th, 3, "drop"); inw = earn_t(th)
    d = ImageDraw.Draw(img)
    walk = smooth(prog(t, binw - 0.3, max(0.5, lift - binw + 0.1)))
    px, sc = 520 + 170 * walk, 0.76
    lid = smooth(prog(t, lift - 0.05, 0.3)) * (1 - smooth(prog(t, inw + 0.2, 0.3)))
    press = 1.0 if lift - 0.05 <= t < inw + 0.2 else 0.0
    box_t = 1.0 if t < tis - 0.15 else 0.55
    tissue_box(d, 200, 1040, 1.0, box_t)
    pedal_bin(d, 900, GROUND, 1.0, lid, press)
    holding = tis + 0.25 <= t
    blowing = blow - 0.1 <= t < three_e + 0.25
    flip = 60 if (please - 0.1 <= t < three_e + 0.3) else (100 if t >= inw else None)
    hop = hop_arc(t, cnt, 0.3, 18) + hop_arc(t, [inw], 0.45, 60)
    ret, tilt = draw_pip(img, t, px, GROUND, sc, 14, 4, flip_override=flip, joy=t >= inw or please <= t < blow, lift=hop,
                         force_blink=blowing)
    bx, by = pip_pt(px, GROUND, sc, ret, tilt, 190, 182)
    hx, hy = pip_pt(px, GROUND, sc, ret, tilt, 330, 300)
    # sniffle
    sound_bubble(img, t, runny, "SNIFF!", 720, 700, (110, 190, 255), 0.6, 56)
    # tissue: out of the box -> to the beak -> blow -> fold -> into the bin
    if tis - 0.15 <= t:
        fq = smooth(prog(t, tis - 0.15, 0.45))
        if t < blow - 0.1:
            sx, sy = 200 + (bx - 200) * fq, 900 + (by + 30 - 900) * fq - 140 * math.sin(math.pi * fq)
            tissue(img, sx, sy, 0.9, 20 * (1 - fq))
        elif t < fold - 0.05:
            pz = 1 + 0.12 * pulse(t, cnt, 0.3)
            tissue(img, bx, by + 12, 0.9 * pz, 0)
        elif t < drop:
            mq = smooth(prog(t, fold - 0.05, 0.4))
            tissue(img, bx + (hx - bx) * mq, by + 12 + (hy - by - 12) * mq, 0.9, -10 * mq, prog(t, fold, max(0.4, upw - fold + 0.3)))
        elif t < inw + 0.25:
            aq = smooth(prog(t, drop, max(0.35, inw - drop + 0.2)))
            tx = hx + (900 - hx) * aq; ty = hy + (GROUND - 230 - hy) * aq - 180 * math.sin(math.pi * aq)
            tissue(img, tx, ty, 0.9, -10 - 200 * aq, 1.0)
    for k, ct in enumerate(cnt):
        if t < three_e + 0.9: num_badge(img, t, ct, 640 + k * 135, 770, str(k + 1), (110, 190, 255))
        sound_bubble(img, t, ct + 0.05, "HONK!", 300 + k * 30, 760 - k * 60, (110, 190, 255), 0.45, 44)
    if t >= three_e + 0.5: pass
    sound_bubble(img, t, blow, "BLOW GENTLY", 560, 560, PINK, 0.8, 50)
    sound_bubble(img, t, fold, "FOLD!", 760, 700, ORANGE, 0.7, 60)
    if binw - 0.05 <= t < lift: ring_hl(img, t, binw - 0.05, lift, 900, GROUND - 120, 150, BIN_COL)
    sound_bubble(img, t, lift, "STEP!", 760, 820, BIN_COL, 0.6, 56)
    pop_fx(img, t, inw + 0.25, 900, GROUND - 220, BIN_COL, 0.4, 60)
    earned_fx(img, t, th, 540, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 3: WASH (tap, soap, rub + scrub, bubbles, rinse, towel)
def scene_wash(img, t):
    th = "wash"
    soap = wt1(th, 0, "soap"); water = wt1(th, 0, "water"); rub = wt1(th, 0, "rub"); scrub = wt1(th, 0, "scrub")
    glubs = word_times(th, 1, "glub"); bub = wt1(th, 1, "bubbles")
    front = wt1(th, 2, "front"); back = wt1(th, 2, "back"); betw = wt1(th, 2, "between")
    rinse = wt1(th, 3, "rinse"); dry = wt1(th, 3, "dry"); clean = earn_t(th)
    CT = 1100
    px, sc = 540, 0.74
    scrubbing = rub - 0.1 <= t < rinse
    flip = (60 if int(t / (TRIP)) % 2 == 0 else 20) if scrubbing else (60 if soap - 0.2 <= t < dry + 0.5 else (120 if t >= clean else None))
    hop = hop_arc(t, [clean], 0.45, 50)
    ret, tilt = draw_pip(img, t, px, 1185, sc, 10, 3, flip_override=flip, joy=t >= clean or bub <= t < glubs[-1] + 0.5, lift=hop,
                         no_shadow=True)
    d = ImageDraw.Draw(img)
    on = max(window_amt(t, water - 0.15, scrub + 0.6, 0.15), window_amt(t, rinse - 0.15, dry - 0.05, 0.15))
    mx, my = tap(d, 790, CT, 1.0, on)
    water_stream(img, mx, my, CT + 10, on, t)
    # foam builds while scrubbing, shrinks while rinsing
    fa = smooth(prog(t, rub - 0.1, 0.8)) * (1 - smooth(prog(t, rinse, 0.7)))
    foam(img, 560, CT - 18, fa, t, 5)
    d = ImageDraw.Draw(img)
    counter(d, CT)
    press = pulse(t, [soap], 0.35)
    pump_bottle(d, 280, CT + 4, 0.9, press)
    if soap <= t < soap + 0.5:
        q = (t - soap) / 0.5
        gx, gy = 235 + (520 - 235) * q, CT - 160 - 120 * math.sin(math.pi * q) + 80 * q
        d.ellipse([gx - 18, gy - 14, gx + 18, gy + 14], fill=(255, 170, 205))
    # bubbles float up and pop
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k, gt in enumerate(glubs):
        t0 = bub - 0.2 + k * 0.15
        if t0 <= t < gt:
            q = (t - t0) / max(0.3, gt - t0)
            bx = 380 + k * 160 + 30 * math.sin(t * 4 + k); by = CT - 60 - 420 * q
            bubble(ld, bx, by, 34 + 20 * q)
    for k in range(6):
        st = rub + k * 0.35
        if st <= t < st + 1.6 and t < rinse + 0.4:
            q = (t - st) / 1.6
            bubble(ld, 420 + k * 50 + 40 * math.sin(t * 3 + k), CT - 40 - 360 * q, 14 + 8 * (k % 3), int(255 * (1 - q)))
    img.alpha_composite(lay)
    for k, gt in enumerate(glubs):
        bx = 380 + k * 160; by = CT - 60 - 420
        pop_fx(img, t, gt, bx, by, (150, 210, 245), 0.4, 60)
        sound_bubble(img, t, gt, "GLUB!", bx, by - 10, AQUA, 0.5, 50)
    sound_bubble(img, t, soap, "PUMP!", 280, 820, PINK, 0.6, 50)
    sound_bubble(img, t, rub, "RUB!", 300, 740, YEL, 0.5, 56)
    sound_bubble(img, t, scrub, "SCRUB!", 780, 740, YEL, 0.6, 56)
    sound_bubble(img, t, front, "FRONT!", 300, 700, ORANGE, 0.55, 54)
    sound_bubble(img, t, back, "BACK!", 780, 700, ORANGE, 0.55, 54)
    sound_bubble(img, t, betw, "IN BETWEEN!", 540, 580, ORANGE, 0.8, 54)
    # Chick flies in with a towel for "dry"
    cq = smooth(prog(t, rinse - 0.2, 0.6))
    if cq > 0:
        out = smooth(prog(t, clean + 0.4, 0.6))
        cx = 1180 - (1180 - 760) * cq + 420 * out; cy = 640 + 300 * cq - 260 * out + 20 * math.sin(t * 8)
        dq = smooth(prog(t, dry - 0.05, 0.3))
        if dq < 1 or t < dry:
            towel(img, cx - 30, cy + 110, 0.9, 10 * math.sin(t * 6))
        else:
            towel(img, 560 + 40 * math.sin(t * 9) * (1 - prog(t, clean, 0.3)), CT - 40, 1.0, 0)
        draw_chick(img, t, cx, cy + 60, 0.55, int(t * 8) % 2 == 0)
    if t >= clean:
        twinkles(img, t, clean, (380, CT - 200, 720, CT), 10, 1.4, 6)
    earned_fx(img, t, th, 540, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 4: REST (sip, snuggle, sleep, Bunny brings a teddy)
def scene_rest(img, t):
    th = "rest"
    sip = wt1(th, 0, "sip"); snug = wt1(th, 0, "snuggle"); tight = wt1(th, 0, "tight")
    rest = wt1(th, 1, "rest"); sleep = wt1(th, 1, "sleep"); night = wt1(th, 1, "night")
    bun = wt1(th, 2, "bunny"); brings = wt1(th, 2, "brings"); bear = wt1(th, 2, "bear")
    friends = wt1(th, 3, "friends"); care = earn_t(th)
    d = ImageDraw.Draw(img)
    # window: evening -> night (moon + stars) -> morning sun
    nq = smooth(prog(t, rest - 0.3, 1.0)) * (1 - smooth(prog(t, bun - 0.6, 0.8)))
    sky0 = blend(blend((255, 190, 150), (30, 40, 100), nq), (140, 205, 255), smooth(prog(t, bun - 0.6, 0.8)))
    sky1 = blend(blend((255, 225, 180), (70, 80, 150), nq), (210, 240, 255), smooth(prog(t, bun - 0.6, 0.8)))
    window(d, (800, 540, 1010, 800), sky0, sky1, False, 4, (250, 240, 255))
    if nq > 0.3:
        d.ellipse([920, 580, 980, 640], fill=(255, 248, 210)); d.ellipse([940, 570, 996, 626], fill=sky0)
        for k in range(5): sparkle4(d, 830 + k * 34, 620 + (k % 2) * 90, 6, (255, 250, 220))
    elif t > bun:
        sun(d, 905, 650, 32)
    px, sc = 445, 0.7
    sleeping = sleep - 0.1 <= t < bun - 0.2
    lean = 5 * smooth(prog(t, snug, 0.4)) * (1 - smooth(prog(t, bun - 0.3, 0.4)))
    cup_t = window_amt(t, sip - 0.3, snug - 0.1, 0.25)
    flip = 60 if cup_t > 0.5 else (120 if t >= care else (-10 if sleeping else None))
    ret, tilt = draw_pip(img, t, px, 1150, sc, 6 if not sleeping else 2, 3, flip_override=flip, lean=lean,
                         joy=t >= bear or (snug <= t < tight + 0.5), force_blink=sleeping, no_shadow=True,
                         mouth=False if sleeping else None)
    bx, by = pip_pt(px, 1150, sc, ret, tilt, 190, 182)
    d = ImageDraw.Draw(img)
    # quilt (front)
    qy = 1092 - 22 * smooth(prog(t, snug - 0.1, 0.4)) * (1 - smooth(prog(t, bun, 0.5)))
    pts = [(200, qy + 10)] + [(200 + k * 40, qy + 8 * math.sin(k * 1.3 + t * 1.5)) for k in range(15)] + [(780, qy + 12), (790, 1240), (190, 1240)]
    d.polygon(pts, fill=(255, 170, 190))
    cols = [(255, 210, 120), (150, 210, 255), (200, 170, 255), (160, 225, 170)]
    for j in range(3):
        for i in range(6):
            x0 = 220 + i * 92; y0 = qy + 30 + j * 46
            if y0 + 36 < 1236: d.rounded_rectangle([x0, y0, x0 + 80, y0 + 36], 8, fill=cols[(i + j) % 4])
    d.rectangle([215, 1210, 240, 1240], fill=WOOD_D); d.rectangle([745, 1210, 770, 1240], fill=WOOD_D)
    # cup of water: nightstand -> Pip's beak -> back
    if cup_t > 0:
        cq = smooth(cup_t)
        cx_, cy_ = 120 + (bx + 10 - 120) * cq, 1062 + (by + 80 - 1062) * cq - 80 * math.sin(math.pi * cq)
        cup(d, cx_, cy_, 0.9, 0.7 - 0.25 * prog(t, sip, 0.6))
    else:
        cup(d, 120, 1062, 0.9, 0.45 if t > sip else 0.7)
    if snug <= t < tight + 0.8: hearts_up(img, t, snug, px, 950, 1.2, 4, 2, LAV)
    if sleeping: zzz(img, t, sleep - 0.1, bx + 70, by - 120)
    sound_bubble(img, t, sip, "SIP, SIP!", 760, 880, AQUA, 0.6, 52)
    sound_bubble(img, t, night, "GOOD NIGHT!", 600, 640, LAV, 0.7, 52)
    # Bunny walks in with a teddy bear, gives it to Pip
    wq = smooth(prog(t, bun - 0.6, 0.9))
    if wq > 0:
        bxx = 1250 - (1250 - 870) * wq
        hopb = hop_arc(t, [bun - 0.2, bun + 0.2, care], 0.3, 26)
        draw_bunny(img, t, bxx, GROUND, 0.62, "up" if t >= care else "hold", hopb)
        gq = smooth(prog(t, bear - 0.1, 0.5))
        tx = bxx + (600 - bxx) * gq; ty = GROUND - 120 - hopb + (1100 - (GROUND - 120)) * gq - 120 * math.sin(math.pi * gq)
        draw_bear(img, tx, ty, 0.6 + 0.1 * gq, -10 * gq)
    if friends - 0.4 <= t:
        cq2 = smooth(prog(t, friends - 0.4, 0.5))
        draw_chick(img, t, 1180 - (1180 - 975) * cq2, GROUND, 0.5, t >= care, hop_arc(t, [care], 0.4, 40))
    hearts_up(img, t, bear, 600, 1000, 1.3, 5, 4)
    hearts_up(img, t, care, 700, 950, 1.5, 8, 6)
    earned_fx(img, t, th, 540, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    shake = 8 * math.sin(t * 40) * pulse(t, [0.78, TITLE_T[0]], 0.4)
    outlined(d, (540 + shake, 160), "ACHOO!", fit_font(d, "ACHOO!", int(190 * sc), 1000), (255, 150, 110), stroke=DEEP, sw=16, anchor="mm")
    outlined(d, (540, 320), "Pip's Sneeze Song!", fit_font(d, "Pip's Sneeze Song!", int(92 * sc), 1000), WHITE, stroke=DEEP, sw=11, anchor="mm")
    pops = [TITLE_T[1], TITLE_T[2], TITLE_T[3], TITLE_T[3] + 0.35]
    for k, st in enumerate(pops):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        s = min(1.15, p); hop = hop_arc(t, [st], 0.35, 30)
        x, y = ICON_X[k], 560 - hop
        d.ellipse([x - 72 * s, y - 72 * s, x + 72 * s, y + 72 * s], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        icon(d, BADGE_IC[k], x, y, 74 * s)
    elbow_on = 0.6 <= t < 1.7
    gq = smooth(prog(t, 1.7, 0.5))
    ret, tilt = draw_pip(img, t, 540, 1225, 0.9, 18, 4, pose="elbow" if elbow_on else None, force_blink=elbow_on,
                         lean=9 if elbow_on else -6 * pulse(t, [0.2], 0.5), flip_override=150 if t >= TITLE_T[3] else (120 if gq > 0 else None),
                         joy=t >= TITLE_T[3], lift=60 * pulse(t, [TITLE_T[3]], 0.5))
    ex, ey = pip_pt(540, 1225, 0.9, ret, tilt, 90, 200)
    sneeze_fx(img, t, 0.78, ex, ey, 0.9, -1)
    germ_cluster(img, t, ex - 60, ey, 0.9, 1.7, 2.6, 1.0)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 50 * pulse(t, [oh["sneeze"], oh["wash"], oh["well"], oh["play"]], 0.45)
    wave = t >= oh["play"]
    # bouncing ball
    bq = (t * 1.2) % 1
    d = ImageDraw.Draw(img)
    bxx = 120 + ((t * 160) % 840); byy = GROUND - 40 - 260 * math.sin(math.pi * bq)
    d.ellipse([bxx - 40, byy - 40, bxx + 40, byy + 40], fill=RED); d.chord([bxx - 40, byy - 40, bxx + 40, byy + 40], 200, 340, fill=YEL)
    d.ellipse([bxx - 40, byy - 40, bxx + 40, byy + 40], outline=WHITE, width=5)
    pose = "elbow" if oh["sneeze"] - 0.05 <= t < oh["sneeze"] + 0.5 else None
    draw_pip(img, t, 430, GROUND, 0.78, 14, 5, pose=pose, force_blink=pose is not None,
             flip_override=(150 if int(t / BEAT) % 2 == 0 else 120) if wave or oh["well"] <= t < oh["well"] + 0.6 else None,
             joy=t >= oh["now"], lift=hb)
    draw_bunny(img, t, 720, GROUND, 0.55, "up" if wave or int(t / BEAT) % 2 == 0 else "down", hb * 0.7)
    draw_chick(img, t, 900, GROUND, 0.6, wave or int(t / BEAT) % 2 == 1, hb * 0.6)
    hearts_up(img, t, oh["away"], 430, 900, 1.4, 6, 9)
    confetti(img, t, oh["play"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "HEALTHY HABITS!", fit_font(d, "HEALTHY HABITS!", int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")

def verse_common(img, t, th):
    draw_label(img, t, th)

SCENE_FN = {"elbow": scene_elbow, "tissue": scene_tissue, "wash": scene_wash, "rest": scene_rest}

@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def scene_frame(theme, t):
    img = bg_cached(theme).copy()
    if theme == "intro":
        scene_intro(img, t)
    elif theme in THEMES:
        SCENE_FN[theme](img, t)
    elif theme == "outro":
        scene_outro(img, t)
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
