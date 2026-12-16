"""Sing with Pip #61 — "What's That Sound? Kitchen with Pip!" — original GUESS-THE-SOUND song about breakfast kitchen sounds
(kettle whistle, sizzling pancakes, whirring blender, ticking + popping toaster) with a gentle kitchen-safety beat ("Hot, stand back!").
Original rhyme, original tune (Eb major, 72 BPM, "kitchen-band shuffle": FM Wurli e-piano off-beat comping, KS plucked bass,
pots-and-pans kit (pot-lid clanks, wooden-spoon clave, whisk shaker, soft kick), blown-bottle answer licks).
Verses I-iii-vi-IV/V (Eb-Gm-Cm-Ab/Bb), intro IV-V, outro IV-V-I.
Intro hook = a fast montage of the four kitchen sounds behind the closed serving hatch (whistle, sizzle, whirr, POP + ding)
while sound bubbles pop from the doors on each title word.
Each verse: refrain "Listen! Listen! What's that sound?" (Pip cups an ear, sound rings come from the closed hatch doors),
two clue lines (sounds + clue visuals through/over the doors), then the hatch doors SWING OPEN on the answer line and
Chef Bunny shows the appliance; a KITCHEN SOUNDS strip fills one slot per verse.
NEW kit: serving hatch with swinging cafe doors (hatch_frame/hatch_doors(openq)), kitchen interior (tiles, shelf, hob),
Chef Bunny with a chef hat + apron, kettle/pan+pancake/blender+fruit/toaster+toast drawers, smoothie glasses, HOT sign,
sound rings, wavy smell lines, sizzle sparks, KITCHEN SOUNDS strip, breakfast table outro. Pip's sprite is identical to video #1.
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
STEEL = (200, 210, 225)
TOAST = (222, 160, 80)
THEMES = ["kettle", "pan", "blender", "toaster"]
TNAME = {"kettle": "SOUND NUMBER 1", "pan": "SOUND NUMBER 2", "blender": "SOUND NUMBER 3", "toaster": "SOUND NUMBER 4"}
TCOL = {"kettle": (120, 200, 255), "pan": (255, 200, 60), "blender": (255, 130, 190), "toaster": (255, 160, 70)}
ANSWER = {"kettle": "KETTLE!", "pan": "PANCAKES!", "blender": "BLENDER!", "toaster": "TOASTER!"}
SUB = {"kettle": ["Shh... listen!", "Hiss... wheee!", "Puff, puff, steam!", "The KETTLE! Too hot to touch!"],
       "pan": ["Shh... listen!", "Sizzle, sizzle!", "Round... and brown?", "PANCAKES! Flip, flip!"],
       "blender": ["Shh... listen!", "Whirr, whirr, whirr!", "Fruit goes in...", "The BLENDER! Smoothie time!"],
       "toaster": ["Shh... listen!", "Tick, tick, tick... POP!", "Golden brown!", "The TOASTER! Hooray!"]}
WALL = {"kettle": (200, 228, 250), "pan": (255, 236, 180), "blender": (196, 240, 220), "toaster": (255, 214, 196)}
TILE = {"kettle": (150, 200, 240), "pan": (250, 210, 120), "blender": (130, 215, 180), "toaster": (250, 170, 150)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Eb major; line chords Eb | Gm | Cm | Ab-Bb)
M1 = ["G4", "G4", "A#4", "A#4", "D#5", "D5", "A#4"]
M2 = ["A#4", "D5", "G5", "F5", "D5", "A#4", "G4"]
M3 = ["C5", "D#5", "G5", "G5", "F5", "D#5", "C5"]
M4 = ["C5", "D#5", "G#5", "G5", "F5", "D5", "A#4"]
MO1 = ["G#4", "C5", "D#5", "G#5", "G5", "F5", "D#5"]
MO2 = ["A#4", "D5", "F5", "A#5", "G5", "F5", "D#5"]
REF = "Lis-ten! Lis-ten! What's that sound?"
VERSES = [
    ("kettle", [REF, "Hiss and whis-tle, high and loud,", "Steam puffs up and floats a-round,", "It's the ket-tle! Hot, stand back!"]),
    ("pan", [REF, "Siz-zle, siz-zle, nice and warm,", "Some-thing round is turn-ing brown,", "Pan-cakes in the pan! Flip, flip!"]),
    ("blender", [REF, "Whir-ring, whir-ring, round and round,", "Ba-nan-a and ber-ries spin,", "It's the blend-er! Smoo-thie time!"]),
    ("toaster", [REF, "Tick, tick, tick, then up it jumps!", "Two warm slic-es, gold-en brown,", "It's the toast-er! Pop! Hoo-ray!"]),
]
OUTRO = ["Ears can lis-ten, ears can guess,", "Break-fast time! Let's eat, yum yum!"]
TITLE_WORDS = ["What's", "that", "sound?", "Kitchen", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("kettle", 2, 6), ("pan", 6, 10), ("blender", 10, 14), ("toaster", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(6)]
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
REVEAL_WORD = {"kettle": "kettle", "pan": "pancakes", "blender": "blender", "toaster": "toaster"}
def reveal_t(th): return wt1(th, 3, REVEAL_WORD[th]) - 0.12

def sfx_events():
    ev = []
    for th in THEMES:
        for k in range(2): ev.append((wt1(th, 0, "listen", k), ("ear", k)))
        ev.append((wt1(th, 0, "sound"), ("q", 0)))
        ev.append((reveal_t(th), ("doors", 0)))
        ev.append((reveal_t(th) + 0.25, ("tada", 0)))
    ev.append((wt1("kettle", 1, "hiss"), ("hiss", 0)))
    ev.append((wt1("kettle", 1, "whistle"), ("whistle", 0)))
    ev.append((wt1("kettle", 1, "high"), ("whistle", 1)))
    ev.append((wt1("kettle", 2, "steam"), ("puff", 0)))
    ev.append((wt1("kettle", 2, "floats"), ("puff", 1)))
    ev.append((wt1("kettle", 3, "hot"), ("warn", 0)))
    for k in range(2): ev.append((wt1("pan", 1, "sizzle", k), ("sizzle", k)))
    ev.append((wt1("pan", 2, "round"), ("plink", 0)))
    for k in range(2): ev.append((wt1("pan", 3, "flip", k), ("flip", k)))
    for k in range(2): ev.append((wt1("blender", 1, "whirring", k), ("whirr", k)))
    ev.append((wt1("blender", 1, "round"), ("whirr", 2)))
    ev.append((wt1("blender", 2, "banana"), ("plop", 0)))
    ev.append((wt1("blender", 2, "berries"), ("plop", 1)))
    ev.append((wt1("blender", 3, "smoothie"), ("slurp", 0)))
    for k in range(3): ev.append((wt1("toaster", 1, "tick", k), ("tick", k)))
    ev.append((wt1("toaster", 1, "jumps"), ("pop", 0)))
    ev.append((wt1("toaster", 3, "pop"), ("pop", 1)))
    ev.append((wt1("toaster", 3, "pop") + 0.15, ("ding", 0)))
    ev.append((wt1("outro", 1, "yum"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(61)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def wurli(m, d=0.6):   # FM electric piano (Wurli-ish, a bit of bark)
        t = T(d); f = midi_f(m)
        mod = np.sin(2 * np.pi * f * 1.0 * t) * (1.6 * np.exp(-t * 9) + 0.3)
        y = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.2)
        y += 0.15 * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t * 30)
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def ks(m, d=0.7, damp=0.5):   # Karplus-Strong pluck (bass)
        f = midi_f(m); p = max(2, int(SR / f)); L = int(d * SR)
        buf = np.random.default_rng(m).uniform(-1, 1, p); y = np.zeros(L)
        for i in range(L):
            y[i] = buf[i % p]
            buf[i % p] = damp * (buf[i % p] + buf[(i + 1) % p]) * 0.996
        t = T(d)
        return y * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def bottle(m, d=0.45):   # blown bottle: sine + breath noise, soft attack
        t = T(d); f = midi_f(m)
        br = np.random.default_rng(m + 7).standard_normal(len(t)); br = np.convolve(br, np.ones(6) / 6, "same")
        y = np.sin(2 * np.pi * f * t + 0.15 * np.sin(2 * np.pi * 5 * t)) + 0.25 * br * np.exp(-t * 6)
        return y * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.12, 0, 1)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 50 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def lid(k=0):   # pot-lid clank: inharmonic metallic partials
        t = T(0.5); y = np.zeros(len(t))
        for j, (fr, dec) in enumerate(((523, 7), (1187, 9), (1764, 12), (2630, 16), (3511, 20))):
            y += np.sin(2 * np.pi * fr * (1 + 0.02 * k) * t + j) * np.exp(-t * dec) / (1 + j * 0.4)
        return y * 0.5 + noise_hp(0.5, 2, 70 + k) * np.exp(-t * 40) * 0.3
    @functools.lru_cache(None)
    def spoon():   # wooden spoon on a board
        t = T(0.07); return (np.sin(2 * np.pi * 900 * t) + 0.5 * np.sin(2 * np.pi * 1450 * t)) * np.exp(-t * 80)
    @functools.lru_cache(None)
    def whisk(k=0):
        t = T(0.09); return noise_hp(0.09, 2, 40 + k) * np.sin(np.pi * t / 0.09) ** 3
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    @functools.lru_cache(None)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * np.minimum(1, t / 0.002)
    def whoosh(d=0.5):
        t = T(d); return noise_lp(d, 7) * np.sin(np.pi * t / d) ** 2 * 1.5
    def popS():
        t = T(0.15); f = 300 + 900 * np.minimum(1, t / 0.05)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def boing(d=0.45, up=1):
        t = T(d); f = 200 + 240 * up * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def hissS(d=0.9):
        t = T(d); return noise_hp(d, 2, 31) * np.minimum(1, t / 0.5) * np.clip((d - t) / 0.1, 0, 1)
    def whistleS(d=0.9, f0=1600, f1=2100):
        t = T(d); f = f0 + (f1 - f0) * np.minimum(1, t / 0.5) + 25 * np.sin(2 * np.pi * 7 * t)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * noise_lp(d, 3, 32)
        return y * np.minimum(1, t / 0.15) * np.clip((d - t) / 0.12, 0, 1)
    def sizzleS(d=0.8, seed=0):
        t = T(d); x = noise_hp(d, 2, 50 + seed)
        cr = (np.random.default_rng(60 + seed).random(len(t)) > 0.9965).astype(float)
        cr = np.convolve(cr, np.exp(-np.arange(200) / 30), "same")
        return (x * 0.35 + cr * 0.8) * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.2, 0, 1)
    def whirrS(d=0.8):
        t = T(d); f = 95 + 25 * np.minimum(1, t / 0.2)
        ph = np.cumsum(f) / SR
        y = (2 * (ph % 1) - 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t))
        y = np.convolve(y, np.ones(5) / 5, "same")
        return y * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.12, 0, 1)
    def tickS():
        t = T(0.05); return (np.sin(2 * np.pi * 3200 * t) + noise_hp(0.05, 2, 5)) * np.exp(-t * 140)
    def springS():
        t = T(0.4); f = 500 + 600 * np.exp(-t * 9) * np.cos(2 * np.pi * 22 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    def plop(m):
        t = T(0.18); f = midi_f(m) * (1 + 0.8 * np.exp(-t * 40))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    def chimes(st, g=0.03, down=False):
        ns = [N["A#6"], N["G6"], N["D#6"], N["A#5"]] if down else [N["D#6"], N["G6"], N["A#6"], N["D#7"]]
        for j, m in enumerate(ns): add(bell(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("A#4", "D#5", "G5", "A#5")): add(wurli(N[m], 0.5 if j < 3 else 1.4), st + j * 0.08, 0.09)
        add(cymbal(1.3), st + 0.24, 0.04); chimes(st + 0.24, 0.025)

    # Eb major kitchen shuffle: I-iii-vi-IV/V per verse
    CH = {"Eb": (63, 67, 70, 74), "Gm": (62, 67, 70, 74), "Cm": (63, 67, 70, 72), "Ab": (63, 68, 72, 75), "Bb": (62, 65, 70, 74)}
    RT = {"Eb": 39, "Gm": 43, "Cm": 36, "Ab": 44, "Bb": 46}
    bars = [["Ab"], ["Bb"]] + [["Eb"], ["Gm"], ["Cm"], ["Ab", "Bb"]] * 4 + [["Ab"], ["Bb"], ["Eb"]]
    SW = 0.18 * E   # swing on off-beat eighths
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for hi, ch in enumerate(chs):
                hb = t0 + hi * 4 * E; span = 8 // len(chs)
                cv = CH[ch]; rt = RT[ch]
                for k in range(span):
                    if k % 2 == 1:   # off-beat Wurli chord stabs
                        for m in cv[1:]: add(wurli(m, 0.32), hb + k * E + SW, 0.03)
                if b >= 1 or hi == 1:
                    pat = [0, 3, 4, 6] if span == 8 else [0, 2]
                    notes = [rt, rt + 7, rt + 12, rt + 10] if span == 8 else [rt, rt + 7]
                    for p, m in zip(pat, notes): add(ks(m, 0.6), hb + p * E + (SW if p % 2 else 0), 0.30)
            if b >= 2:
                add(kick(), t0, 0.16); add(kick(), t0 + 4 * E, 0.12)
                add(lid(b % 3), t0 + 2 * E, 0.035); add(lid((b + 1) % 3), t0 + 6 * E, 0.035)
                for p in (0, 3, 6): add(spoon(), t0 + p * E + (SW if p % 2 else 0), 0.05)
            if b >= 1:
                for k in range(8): add(whisk(k % 4), t0 + k * E + (SW if k % 2 else 0), 0.03 if k % 2 else 0.045)
            if role in (1, 2) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[3], cv[2], cv[3], cv[1] + 12] if role == 1 else [cv[1], cv[2], cv[3], cv[2] + 12]
                for j, m in enumerate(lick): add(bottle(m, 0.4), t0 + 6 * E + j * (E * 0.5), 0.05)
        else:
            for j, m in enumerate((51, 63, 67, 70, 75, 79)): add(wurli(m, 2.2), t0 + j * 0.06, 0.07)
            add(ks(39, 2.0), t0, 0.4); add(cymbal(1.5), t0, 0.04); add(lid(0), t0, 0.05)
    # intro hook: quick montage of the four kitchen sounds, then a bell per title word
    add(whistleS(0.45, 1700, 2300), 0.02, 0.05)
    add(sizzleS(0.3, 9), 0.18, 0.12)
    add(whirrS(0.3), 0.36, 0.08)
    add(springS(), 0.56, 0.08); add(bell(N["D#6"], 0.6), 0.62, 0.05)
    for k in range(6):
        add(bell(N["D#5"] + [0, 4, 7, 12, 16, 19][k] - (1 if k in (1, 4) else 0), 0.9), TITLE_T[k] + 0.03, 0.05)
    add(whoosh(0.7), 2 * BAR - 0.75, 0.05)
    for st, (kind, arg) in sfx_events():
        if kind == "ear": add(bell(N["A#5"] + 3 * arg, 0.5), st, 0.03)
        elif kind == "q": add(boing(0.4, 1), st + 0.3, 0.04)
        elif kind == "doors": add(whoosh(0.45), st, 0.07); add(spoon(), st + 0.05, 0.1); add(spoon(), st + 0.22, 0.08)
        elif kind == "tada": tada(st)
        elif kind == "hiss": add(hissS(0.9), st, 0.035)
        elif kind == "whistle": add(whistleS(0.7, 1650 + 200 * arg, 2050 + 250 * arg), st, 0.035)
        elif kind == "puff": add(whoosh(0.5), st, 0.05)
        elif kind == "warn":
            for j in range(2): add(bell(N["A5"], 0.25), st + j * 0.18, 0.04)
        elif kind == "sizzle": add(sizzleS(0.7, arg), st, 0.09)
        elif kind == "plink": add(bell(N["G5"], 0.6), st, 0.04)
        elif kind == "flip": add(boing(0.4, 1), st, 0.05); add(spoon(), st + 0.3, 0.08)
        elif kind == "whirr": add(whirrS(0.7), st, 0.06)
        elif kind == "plop": add(plop(N["C5"] + 5 * arg), st, 0.08); add(plop(N["G5"]), st + 0.12, 0.06)
        elif kind == "slurp": chimes(st, 0.03)
        elif kind == "tick": add(tickS(), st, 0.10)
        elif kind == "pop": add(springS(), st, 0.07); add(popS(), st, 0.06)
        elif kind == "ding": add(bell(N["D#6"], 1.0), st, 0.05)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(bottle(N[m], 0.4), L["syl"][k], 0.12)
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



# ---------------------------------------------------------------- positions
PIP_X, PIP_S = 190, 0.76
CHK_X, CHK_S = 915, 0.7
FLOOR_Y = 1100
HX0, HX1, HY0, HY1 = 250, 830, 520, 900     # serving hatch opening
HCX = (HX0 + HX1) / 2
INNER_Y = 872                               # inner counter top (inside the hatch)
LEDGE_Y = 900

# ---------------------------------------------------------------- KITCHEN SOUNDS strip (NEW)
SLOT_X = [285, 455, 625, 795]
STRIP_Y = 330
def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(255, 246, 228))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, th in enumerate(THEMES):
        x = SLOT_X[k]
        if focus == th:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=TCOL[th])
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE, outline=(220, 200, 180), width=4)
        rt = reveal_t(th)
        if t >= rt:
            p = min(1.0, pop_in(t, rt + 0.2, 0.4))
            if p > 0: icon(img, th, x, STRIP_Y + 2, 0.36 * p)
        else:
            outlined(d, (x, STRIP_Y + 2), "?", font(64, True), TCOL[th], stroke=DEEP, sw=6, anchor="mm")

def icon(img, th, x, y, s):
    d = ImageDraw.Draw(img)
    if th == "kettle": draw_kettle(d, x, y + 95 * s, s, face=False)
    elif th == "pan": draw_pan(d, x + 25 * s, y + 10 * s, s * 1.1, 1.0)
    elif th == "blender": draw_blender(d, x, y + 120 * s, s * 0.85, 1.0, 0, face=False)
    else: draw_toaster(d, x, y + 70 * s, s, 0.0, 1.0, face=False)

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th] if t < reveal_t(th) else ANSWER[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- kitchen props (NEW original designs)
def face(d, x, y, s, blink=False, col=INK):
    for k in (-1, 1):
        if blink: d.arc([x + k * 22 * s - 9 * s, y - 6 * s, x + k * 22 * s + 9 * s, y + 6 * s], 200, 340, fill=col, width=max(2, int(4 * s)))
        else:
            d.ellipse([x + k * 22 * s - 7 * s, y - 9 * s, x + k * 22 * s + 7 * s, y + 9 * s], fill=col)
            d.ellipse([x + k * 22 * s - 2 * s, y - 6 * s, x + k * 22 * s + 3 * s, y - 1 * s], fill=WHITE)
    d.arc([x - 14 * s, y - 2 * s, x + 14 * s, y + 18 * s], 20, 160, fill=col, width=max(2, int(4 * s)))
    for k in (-1, 1): d.ellipse([x + k * 38 * s - 8 * s, y + 4 * s, x + k * 38 * s + 8 * s, y + 13 * s], fill=(255, 150, 160))

KET = (90, 190, 200)
def draw_kettle(d, x, by, s, face_on=True, blink=False, face=True):
    """cordless kettle on a base, spout left, handle right; (x, by) = bottom centre."""
    d.rounded_rectangle([x - 95 * s, by - 22 * s, x + 95 * s, by], int(10 * s), fill=(70, 80, 100))
    d.polygon([(x - 120 * s, by - 150 * s), (x - 150 * s, by - 175 * s), (x - 140 * s, by - 186 * s), (x - 70 * s, by - 120 * s), (x - 70 * s, by - 90 * s)], fill=darker(KET, 25))
    d.rounded_rectangle([x + 50 * s, by - 185 * s, x + 122 * s, by - 55 * s], int(30 * s), outline=darker(KET, 40), width=max(2, int(20 * s)))
    d.polygon([(x - 80 * s, by - 22 * s), (x + 80 * s, by - 22 * s), (x + 62 * s, by - 190 * s), (x - 62 * s, by - 190 * s)], fill=KET)
    d.ellipse([x - 64 * s, by - 205 * s, x + 64 * s, by - 175 * s], fill=lighter(KET, 30))
    d.ellipse([x - 16 * s, by - 222 * s, x + 16 * s, by - 196 * s], fill=(70, 80, 100))
    d.rectangle([x - 48 * s, by - 160 * s, x - 36 * s, by - 60 * s], fill=lighter(KET, 50))
    if face: globals()["face"](d, x + 5 * s, by - 105 * s, s, blink)

WALL_CUR = [(255, 250, 240)]

def draw_pan(d, x, y, s, brown, pancake=True, cake_dy=0.0, cake_sq=1.0):
    """frying pan seen from the front-top; (x, y) = pan centre; handle to the right."""
    d.rounded_rectangle([x + 95 * s, y - 12 * s, x + 230 * s, y + 12 * s], int(10 * s), fill=(110, 70, 45))
    d.ellipse([x - 110 * s, y - 40 * s, x + 110 * s, y + 46 * s], fill=(60, 64, 78))
    d.ellipse([x - 96 * s, y - 32 * s, x + 96 * s, y + 30 * s], fill=(90, 96, 112))
    if pancake:
        c = blend((250, 230, 170), (215, 140, 60), brown)
        cy = y - 6 * s + cake_dy
        d.ellipse([x - 72 * s, cy - 22 * s * cake_sq, x + 72 * s, cy + 22 * s * cake_sq], fill=c, outline=darker(c, 30), width=max(1, int(3 * s)))
        if brown > 0.5 and cake_sq > 0.6:
            for k in range(4):
                bx = x + (-40 + k * 26) * s; d.ellipse([bx - 5 * s, cy - 6 * s * cake_sq, bx + 5 * s, cy + 2 * s * cake_sq], fill=darker(c, 40))

BLN = (255, 110, 150)
def draw_blender(d, x, by, s, fill, spin, face=True, blink=False, col=BLN):
    """blender: motor base + glass jar; fill 0..1 of smoothie; spin = angle for the swirl."""
    d.rounded_rectangle([x - 75 * s, by - 80 * s, x + 75 * s, by], int(16 * s), fill=(240, 90, 90))
    d.ellipse([x - 16 * s, by - 52 * s, x + 16 * s, by - 20 * s], fill=WHITE)
    d.polygon([(x - 62 * s, by - 80 * s), (x + 62 * s, by - 80 * s), (x + 80 * s, by - 300 * s), (x - 80 * s, by - 300 * s)], fill=(225, 240, 250))
    if fill > 0:
        top = by - 80 * s - 200 * s * fill
        q = (by - 80 * s - top) / (220 * s)
        wtop = 62 + 18 * min(1, q)
        d.polygon([(x - 60 * s, by - 84 * s), (x + 60 * s, by - 84 * s), (x + wtop * s, top), (x - wtop * s, top)], fill=col)
        for k in range(3):
            a = spin + k * 2.1
            d.arc([x - 40 * s, by - 80 * s - 160 * s * fill + k * 30 * s, x + 40 * s, by - 80 * s - 120 * s * fill + k * 30 * s], math.degrees(a) % 360, (math.degrees(a) + 140) % 360, fill=lighter(col, 60), width=max(2, int(6 * s)))
    d.line([(x - 80 * s, by - 300 * s), (x - 62 * s, by - 80 * s)], fill=(180, 200, 215), width=max(2, int(6 * s)))
    d.line([(x + 80 * s, by - 300 * s), (x + 62 * s, by - 80 * s)], fill=(180, 200, 215), width=max(2, int(6 * s)))
    d.rounded_rectangle([x - 88 * s, by - 322 * s, x + 88 * s, by - 296 * s], int(10 * s), fill=(240, 90, 90))
    d.rounded_rectangle([x - 20 * s, by - 340 * s, x + 20 * s, by - 318 * s], int(8 * s), fill=(200, 60, 70))
    d.rounded_rectangle([x + 80 * s, by - 270 * s, x + 120 * s, by - 130 * s], int(18 * s), outline=(180, 200, 215), width=max(2, int(10 * s)))
    if face: globals()["face"](d, x, by - 42 * s, s * 0.8, blink, WHITE)

TSTR = (255, 170, 60)
def draw_toast(d, x, by, s, brown, ang=0):
    c = blend((250, 236, 200), TOAST, brown)
    crust = blend((235, 200, 150), (170, 100, 40), brown)
    pts = [(-48, 0), (48, 0), (48, -80), (36, -100), (14, -110), (-14, -110), (-36, -100), (-48, -80)]
    a = math.radians(ang)
    P = [(x + (px * math.cos(a) - py * math.sin(a)) * s, by + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in pts]
    d.polygon(P, fill=crust)
    P2 = [(x + (px * 0.82 * math.cos(a) - (py * 0.85 - 8) * math.sin(a)) * s, by + (px * 0.82 * math.sin(a) + (py * 0.85 - 8) * math.cos(a)) * s) for px, py in pts]
    d.polygon(P2, fill=c)

def draw_toaster(d, x, by, s, up, brown, face=True, blink=False):
    """toaster; up 0..1 = how far the slices stick out; (x, by) bottom centre."""
    for k in (-1, 1):
        draw_toast(d, x + k * 46 * s, by - 150 * s - 90 * s * up + 70 * s, s * 0.8, brown)
    d.rounded_rectangle([x - 130 * s, by - 170 * s, x + 130 * s, by], int(50 * s), fill=TSTR)
    d.rounded_rectangle([x - 130 * s, by - 170 * s, x + 130 * s, by - 120 * s], int(40 * s), fill=lighter(TSTR, 30))
    for k in (-1, 1): d.rounded_rectangle([x + k * 46 * s - 40 * s, by - 172 * s, x + k * 46 * s + 40 * s, by - 158 * s], int(6 * s), fill=(90, 60, 50))
    d.rounded_rectangle([x + 128 * s, by - 110 * s + 50 * s * (1 - up), x + 152 * s, by - 90 * s + 50 * s * (1 - up)], int(6 * s), fill=(90, 60, 50))
    for k in (-1, 1): d.rounded_rectangle([x + k * 90 * s - 18 * s, by - 8 * s, x + k * 90 * s + 18 * s, by + 6 * s], int(5 * s), fill=(90, 60, 50))
    if face: globals()["face"](d, x, by - 80 * s, s, blink)

def glass(d, x, by, s, col, fill=1.0):
    d.polygon([(x - 34 * s, by), (x + 34 * s, by), (x + 46 * s, by - 130 * s), (x - 46 * s, by - 130 * s)], fill=(235, 245, 252))
    top = by - 120 * s * fill
    d.polygon([(x - 33 * s, by - 4 * s), (x + 33 * s, by - 4 * s), (x + (34 + 12 * fill) * s, top), (x - (34 + 12 * fill) * s, top)], fill=col)
    d.line([(x + 10 * s, by - 60 * s), (x + 40 * s, by - 175 * s)], fill=(80, 200, 120), width=max(2, int(9 * s)))
    d.ellipse([x + 20 * s, by - 150 * s, x + 56 * s, by - 116 * s], fill=(255, 220, 60))

def plate(d, x, y, s):
    d.ellipse([x - 90 * s, y - 20 * s, x + 90 * s, y + 20 * s], fill=(230, 235, 245))
    d.ellipse([x - 70 * s, y - 13 * s, x + 70 * s, y + 13 * s], fill=WHITE)

def banana(d, x, y, s, ang=0):
    pts = []
    for k in range(13):
        u = k / 12; a = math.radians(-60 + 120 * u)
        pts.append((math.sin(a) * 60, -math.cos(a) * 30 + 30))
    inner = [(px * 0.85, py * 0.4 + 20) for px, py in reversed(pts)]
    P = pts + inner; r = math.radians(ang)
    d.polygon([(x + (px * math.cos(r) - py * math.sin(r)) * s, y + (px * math.sin(r) + py * math.cos(r)) * s) for px, py in P], fill=(255, 220, 60), outline=(200, 160, 40))

def berry(d, x, y, s, col=(200, 40, 90)):
    d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], fill=col)
    d.ellipse([x - 8 * s, y - 10 * s, x - 1 * s, y - 3 * s], fill=lighter(col, 80))

def fruit_bowl(d, x, y, s, n_ban=1, n_ber=3):
    if n_ban: banana(d, x - 10 * s, y - 50 * s, s * 0.8, -15)
    for k in range(n_ber): berry(d, x + (-30 + k * 30) * s, y - 30 * s, s, [(200, 40, 90), (90, 60, 190), (220, 50, 60)][k % 3])
    d.polygon(seg_poly([x - 75 * s, y - 70 * s, x + 75 * s, y + 40 * s], 0, 180), fill=(120, 180, 255))

def sound_rings(img, t, x, y, amt=1.0, col=WHITE, r0=60, n=3, speed=1.6):
    if amt <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n):
        q = (t * speed + k / n) % 1
        r = r0 + 220 * q; a = int(200 * (1 - q) * amt)
        for side in (-1, 1):
            a0, a1 = (-40, 40) if side > 0 else (140, 220)
            ld.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col + (a,), width=10)
    img.alpha_composite(lay)

def ear_arcs(img, t, x, y, amt):
    if amt <= 0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        r = 22 + k * 20 + 6 * math.sin(t * 8)
        d.arc([x - r, y - r, x + r, y + r], 135, 225, fill=blend(WHITE, YEL, k / 2), width=7)

def smell_lines(img, t, x, y, amt, col=(255, 255, 255)):
    if amt <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(3):
        q = (t * 0.8 + k / 3) % 1
        pts = [(x + (k - 1) * 55 + 16 * math.sin(j * 0.9 + t * 4 + k), y - j * 14 - 60 * q) for j in range(9)]
        ld.line(pts, fill=col + (int(220 * amt * (1 - q)),), width=8)
    img.alpha_composite(lay)

def sparks(img, t, x, y, amt, seed=1):
    if amt <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(int(t * 12) + seed)
    for k in range(int(8 * amt)):
        a = rng.uniform(-math.pi * 0.9, -math.pi * 0.1); r = rng.uniform(20, 90)
        sparkle4(d, x + math.cos(a) * r * 1.6, y + math.sin(a) * r, rng.uniform(6, 12), (255, 240, 170))

def q_mark(img, t, st, x, y, col=YEL, dur=1.2):
    if not (st <= t < st + dur): return
    q = (t - st) / dur; p = ease_back(min(1, q / 0.3))
    d = ImageDraw.Draw(img)
    outlined(d, (x, y - 20 * q), "?", font(max(10, int(110 * p)), True), col, stroke=DEEP, sw=9, anchor="mm")

def hot_sign(img, t, st, x, y):
    p = pop_in(t, st, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img); s = min(1.15, p)
    d.regular_polygon((x, y, 92 * s), 3, rotation=0, fill=WHITE)
    d.regular_polygon((x, y + 6 * s, 74 * s), 3, rotation=0, fill=RED)
    outlined(d, (x, y + 22 * s), "!", font(max(8, int(80 * s)), True), WHITE, stroke=RED, sw=2, anchor="mm")
    outlined(d, (x, y + 112 * s), "HOT!", font(max(8, int(64 * s)), True), RED, stroke=WHITE, sw=8, anchor="mm")

# ---------------------------------------------------------------- Chef Bunny (Bunny + chef hat + apron)
@functools.lru_cache(None)
def chef_bunny_img(arms="down"):
    base = bunny_img(arms)
    img = Image.new("RGBA", (260, 470), (0, 0, 0, 0))
    img.alpha_composite(base, (0, 70))
    def f(d, s):
        cx = 130
        # apron
        d.rounded_rectangle([(cx - 50) * s, 330 * s, (cx + 50) * s, 440 * s], 18 * s, fill=(255, 255, 255))
        d.rounded_rectangle([(cx - 22) * s, 380 * s, (cx + 22) * s, 410 * s], 8 * s, fill=(255, 200, 210))
        line(d, s, [(cx - 50, 335), (cx - 70, 320)], WHITE, 8); line(d, s, [(cx + 50, 335), (cx + 70, 320)], WHITE, 8)
        # chef hat between the ears
        d.rounded_rectangle([(cx - 52) * s, 150 * s, (cx + 52) * s, 190 * s], 10 * s, fill=(250, 250, 255))
        for dx, dy, r in ((-40, 120, 36), (0, 100, 44), (40, 120, 36), (-20, 140, 34), (20, 140, 34)):
            ell(d, s, (cx + dx - r, dy - r, cx + dx + r, dy + r), fill=(250, 250, 255))
        d.line([((cx - 52) * s, 186 * s), ((cx + 52) * s, 186 * s)], fill=(215, 220, 235), width=4 * s)
    lay = aa_layer((260, 470), f)
    img.alpha_composite(lay)
    return img

def draw_chef(img, t, x, ground, s=0.62, arms="down", hop=0.0, no_shadow=True):
    spr = cached_scaled("chef", chef_bunny_img, (arms,), s)
    if not no_shadow: shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)

# ---------------------------------------------------------------- kitchen room + hatch (NEW)
@functools.lru_cache(maxsize=8)
def room_bg(th):
    wall = WALL.get(th, (255, 240, 220))
    bg = vgrad(lighter(wall, 15), wall).convert("RGBA"); d = ImageDraw.Draw(bg)
    # wallpaper dots
    for yy in range(430, FLOOR_Y, 70):
        for xx in range(30 + (yy // 70 % 2) * 35, W, 70):
            d.ellipse([xx - 5, yy - 5, xx + 5, yy + 5], fill=darker(wall, 14))
    # clock + small window decor (left top) and a spoon rack (right)
    d.ellipse([60, 450, 190, 580], fill=WHITE, outline=darker(wall, 60), width=8)
    d.line([(125, 515), (125, 470)], fill=INK, width=6); d.line([(125, 515), (160, 525)], fill=INK, width=6)
    d.rounded_rectangle([880, 450, 1030, 470], 8, fill=WOOD)
    for k, c in enumerate([(240, 90, 90), (255, 200, 60), (90, 170, 240)]):
        x = 910 + k * 45
        d.line([(x, 470), (x, 560)], fill=darker(c, 30), width=7); d.ellipse([x - 16, 545, x + 16, 590], fill=c)
    # hatch frame + ledge
    d.rounded_rectangle([HX0 - 28, HY0 - 28, HX1 + 28, HY1 + 10], 26, fill=WOOD)
    d.rounded_rectangle([HX0 - 14, HY0 - 14, HX1 + 14, HY1], 18, fill=darker(WOOD, 25))
    # skirting + floor (checker lino)
    d.rectangle([0, FLOOR_Y - 24, W, FLOOR_Y], fill=WHITE)
    fl = Image.new("RGBA", (W, H - FLOOR_Y), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    c1, c2 = (250, 245, 235), lighter(TILE.get(th, (230, 200, 160)), 10)
    for r in range(0, (H - FLOOR_Y) // 60 + 1):
        for c in range(0, W // 60 + 2):
            fd.rectangle([c * 60 - (r % 2) * 0, r * 60, c * 60 + 60, r * 60 + 60], fill=c1 if (r + c) % 2 else c2)
    bg.alpha_composite(fl, (0, FLOOR_Y))
    return bg

@functools.lru_cache(maxsize=8)
def inner_bg(th):
    """the kitchen seen through the hatch (opening-sized image)."""
    w, h = HX1 - HX0, HY1 - HY0
    tile = TILE.get(th, (240, 200, 150))
    img = Image.new("RGBA", (w, h), lighter(tile, 40) + (255,)); d = ImageDraw.Draw(img)
    for yy in range(0, h, 48):
        for xx in range(0, w, 48):
            d.rectangle([xx + 2, yy + 2, xx + 46, yy + 46], fill=lighter(tile, 25))
    d.rounded_rectangle([20, 70, 230, 86], 6, fill=WOOD)       # shelf with jars
    for k, c in enumerate([(240, 120, 100), (120, 190, 240), (255, 210, 80)]):
        d.rounded_rectangle([34 + k * 66, 10, 84 + k * 66, 70], 10, fill=(240, 248, 255))
        d.rectangle([34 + k * 66, 32, 84 + k * 66, 70], fill=c); d.rectangle([30 + k * 66, 4, 88 + k * 66, 16], fill=darker(c, 30))
    d.rectangle([0, INNER_Y - HY0, w, h], fill=(170, 120, 80))
    d.rectangle([0, INNER_Y - HY0, w, INNER_Y - HY0 + 8], fill=(200, 150, 100))
    return img

def hatch_doors(img, t, th, openq, shake=0.0, col=None):
    col = col or {"kettle": (90, 150, 230), "pan": (240, 150, 50), "blender": (70, 180, 120), "toaster": (230, 90, 80)}.get(th, (160, 110, 220))
    d = ImageDraw.Draw(img)
    c = math.cos(openq * math.pi / 2)
    wob = shake * 7 * math.sin(t * 46)
    hw = (HX1 - HX0) / 2
    for side in (-1, 1):
        hinge = HX0 if side < 0 else HX1
        w = hw * c
        if w < 3:
            d.rectangle([hinge - 6, HY0 + 8, hinge + 6, HY1 - 8] if side < 0 else [hinge - 6, HY0 + 8, hinge + 6, HY1 - 8], fill=darker(col, 40))
            continue
        x0, x1 = (hinge, hinge + w) if side < 0 else (hinge - w, hinge)
        x0 += wob * side; x1 += wob * side
        d.rounded_rectangle([x0, HY0 + 6, x1, HY1 - 6], 18, fill=col, outline=darker(col, 45), width=6)
        d.rounded_rectangle([x0 + 18 * c, HY0 + 30, x1 - 18 * c, HY1 - 30], 12, outline=lighter(col, 40), width=5)
        mx = (x0 + x1) / 2
        r = 70 * c
        if r > 8:
            d.ellipse([mx - r, 710 - 70, mx + r, 710 + 70], fill=WHITE)
            if c > 0.45:
                outlined(d, (mx, 714), "?", font(max(10, int(110 * c)), True), col, stroke=DEEP, sw=5, anchor="mm")
        knob = x1 - 26 * c if side < 0 else x0 + 26 * c
        d.ellipse([knob - 10, 780 - 10, knob + 10, 780 + 10], fill=GOLD)

def draw_ledge(img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([HX0 - 40, LEDGE_Y - 6, HX1 + 40, LEDGE_Y + 26], 10, fill=lighter(WOOD, 20))
    d.rectangle([HX0 - 36, LEDGE_Y + 18, HX1 + 36, LEDGE_Y + 26], fill=darker(WOOD, 20))

def inner_layer(th, t, draw_fn):
    """render the inside of the hatch (tiles + whatever draw_fn draws) clipped to the opening."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(inner_bg(th), (HX0, HY0))
    draw_fn(lay)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([HX0, HY0, HX1, HY1], 14, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(lay, (0, 0), mask)
    return out

# ---------------------------------------------------------------- lyrics
COLW = {"listen": YEL, "what's": WHITE, "that": WHITE, "sound": PINK, "hiss": ICE, "and": WHITE, "whistle": ICE,
        "high": ICE, "loud": ICE, "steam": WHITE, "puffs": WHITE, "up": YEL, "floats": WHITE, "around": WHITE,
        "it's": WHITE, "the": WHITE, "kettle": (120, 210, 230), "hot": RED, "stand": RED, "back": RED,
        "sizzle": ORANGE, "nice": WHITE, "warm": ORANGE, "something": WHITE, "round": YEL, "is": WHITE,
        "turning": WHITE, "brown": TOAST, "pancakes": GOLD, "in": WHITE, "pan": STEEL, "flip": YEL,
        "whirring": PINK, "banana": YEL, "berries": PURP, "spin": PINK, "blender": PINK, "smoothie": PINK,
        "time": WHITE, "tick": WHITE, "then": WHITE, "it": WHITE, "jumps": ORANGE, "two": YEL, "slices": TOAST,
        "golden": GOLD, "toaster": ORANGE, "pop": RED, "hooray": YEL, "ears": PIPC, "can": WHITE, "guess": PINK,
        "breakfast": GOLD, "let's": WHITE, "eat": ORANGE, "yum": PINK, "kitchen": ORANGE, "with": WHITE, "pip": PIPC}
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
def pip_wave_flip(t): return 120 if (math.floor(t / (2 * E)) % 2 == 0) else 70

def bob_blink(t, seed=0): return ((t + seed * 1.3) % 3.1) < 0.12

def hearing(th, t):
    """1 while the refrain line is sung (Pip listens)."""
    return window_amt(t, line_t(th, 0) - 0.1, line_e(th, 0) + 0.2, 0.2)

def clue_amt(th, t):
    return window_amt(t, line_t(th, 1) - 0.1, reveal_t(th) - 0.1, 0.25)

def scene_verse(th, t):
    WALL_CUR[0] = TILE[th]
    img = room_bg(th).copy()
    rt = reveal_t(th)
    oq = _sm(prog(t, rt, 0.4))
    d = ImageDraw.Draw(img)
    L1, L2, L3 = line_t(th, 1), line_t(th, 2), line_t(th, 3)
    # ------- inside the hatch (only once the doors start to open)
    if oq > 0:
        def inner(lay):
            ld = ImageDraw.Draw(lay)
            bl = bob_blink(t, THEMES.index(th))
            arms = "up" if int(t * 3) % 2 == 0 else "down"
            if th == "kettle":
                draw_chef(lay, t, 690, 975, 0.84, arms)
                kx, kb = 430, INNER_Y + 6
                glow(lay, kx, kb - 120, 170, (255, 160, 120), 70 * _sm(prog(t, wt1(th, 3, "hot"), 0.3)), 5)
                draw_kettle(ld, kx, kb, 0.95, blink=bl)
                puffs(lay, t, [(rt + 0.1 + k * 0.35, kx - 150, kb - 190) for k in range(8)], 0.8)
            elif th == "pan":
                draw_chef(lay, t, 690, 975, 0.84, "hold")
                ld.rounded_rectangle([300, INNER_Y - 6, 560, INNER_Y + 8], 6, fill=(60, 60, 70))   # hob
                fl = [wt1(th, 3, "flip", k) for k in range(2)]
                dy, sq = 0.0, 1.0
                for st in fl:
                    if st <= t < st + 0.55:
                        q = (t - st) / 0.55; dy = -230 * math.sin(math.pi * q); sq = abs(math.cos(math.pi * 2 * q))
                draw_pan(ld, 450, INNER_Y - 30, 1.0, 0.85, True, dy, max(0.12, sq))
                smell_lines(lay, t, 450, INNER_Y - 80, 0.8)
            elif th == "blender":
                draw_chef(lay, t, 700, 975, 0.84, arms)
                draw_blender(ld, 430, INNER_Y + 4, 0.9, 0.75, t * 9 if t < wt1(th, 3, "smoothie") else t * 2, blink=bl)
            else:
                draw_chef(lay, t, 700, 975, 0.84, arms)
                pp = wt1(th, 3, "pop")
                up = 1.0 if t < pp else 0.0
                draw_toaster(ld, 420, INNER_Y + 2, 0.9, up if t >= rt else 0, 1.0, blink=bl)
        img.alpha_composite(inner_layer(th, t, inner))
    # ------- doors
    shake = 0.0
    if th == "kettle": shake = 0.5 * window_amt(t, wt1(th, 1, "whistle"), line_e(th, 1), 0.15)
    elif th == "pan": shake = 0.3 * window_amt(t, L1, line_e(th, 1), 0.15)
    elif th == "blender": shake = window_amt(t, L1, line_e(th, 1), 0.15) + 0.6 * window_amt(t, wt1(th, 2, "spin"), line_e(th, 2), 0.1)
    else: shake = 0.8 * pulse(t, word_times(th, 1, "tick"), 0.2) + pulse(t, [wt1(th, 1, "jumps")], 0.4)
    hatch_doors(img, t, th, oq, shake)
    draw_ledge(img)
    d = ImageDraw.Draw(img)
    # ------- clue effects (over the closed doors)
    hear = hearing(th, t)
    sound_rings(img, t, HCX, 710, hear, WHITE, 300, 3, 1.3)
    if th == "kettle":
        sound_bubble(img, t, wt1(th, 1, "hiss"), "HISSS...", 380, 470, BLUE, 0.9, 64)
        sound_bubble(img, t, wt1(th, 1, "whistle"), "WHEEEE!", 700, 470, BLUE, 1.3, 76)
        puffs(img, t, [(st, 540 + 60 * math.sin(k * 1.7), 520) for k, st in enumerate(np.arange(L2 - 0.2, rt, 0.22))], 1.0, 1.6, (40 * math.sin(t), -230))
    elif th == "pan":
        sz = window_amt(t, L1, line_e(th, 1) + 0.3, 0.15)
        sparks(img, t, HCX, 520, sz * 1.5)
        for k in range(2): sound_bubble(img, t, wt1(th, 1, "sizzle", k), "SIZZLE!", [380, 700][k], 470, ORANGE, 0.9, 70)
        smell_lines(img, t, HCX, 510, window_amt(t, L1, rt, 0.3) * 0.9, (255, 250, 235))
    elif th == "blender":
        for k in range(2): sound_bubble(img, t, wt1(th, 1, "whirring", k), "WHIRR!", [380, 700][k], 470, PINK, 0.9, 72)
        sound_bubble(img, t, wt1(th, 1, "round"), "WHIRR!", 540, 450, PINK, 0.9, 80)
        # fruit flies from the bowl on the ledge into the hatch
        fruit_bowl(d, 760, LEDGE_Y - 2, 0.8, 0 if t >= wt1(th, 2, "banana") + 0.3 else 1, 0 if t >= wt1(th, 2, "berries") + 0.3 else 3)
        for k, (st, kind) in enumerate([(wt1(th, 2, "banana"), "ban"), (wt1(th, 2, "berries"), "ber")]):
            if st <= t < st + 0.6:
                q = (t - st) / 0.6
                x = 760 + (HCX - 760) * q; y = 850 - 520 * q + 320 * q * q
                if kind == "ban": banana(d, x, y, 0.9, 360 * q)
                else:
                    for j in range(3): berry(d, x + (j - 1) * 34, y + 10 * math.sin(j + q * 6), 1.0, [(200, 40, 90), (90, 60, 190), (220, 50, 60)][j])
        sp = window_amt(t, wt1(th, 2, "spin"), rt, 0.15)
        if sp > 0:
            for k in range(6):
                a = t * 7 + k * math.pi / 3
                x, y = HCX + 170 * math.cos(a), 710 + 120 * math.sin(a)
                if k % 2 == 0: banana(d, x, y, 0.5, math.degrees(a))
                else: berry(d, x, y, 0.9, [(200, 40, 90), (90, 60, 190), (220, 50, 60)][k % 3])
    else:
        for k in range(3): sound_bubble(img, t, wt1(th, 1, "tick", k), "TICK", [360, 540, 720][k], 470, INK, 0.55, 58)
        jt = wt1(th, 1, "jumps")
        if jt <= t < jt + 0.8:
            q = (t - jt) / 0.8; dy = -260 * math.sin(math.pi * q)
            for k in (-1, 1): draw_toast(d, HCX + k * 70, HY0 + 40 + dy, 1.0, 0.2, k * 20 * q)
            sound_bubble(img, t, jt, "POP!", 840, 470, RED, 0.8, 76)
        g = window_amt(t, L2, rt, 0.2)
        if g > 0:
            br = _sm(prog(t, L2, line_e(th, 2) - L2))
            for k in (-1, 1): draw_toast(d, HCX + k * 70, HY0 + 30 - 60 * g, 1.0, br)
            glow(img, HCX, HY0 - 20, 120, (255, 200, 120), 60 * g, 4)
            d = ImageDraw.Draw(img)
            for k in (-1, 1): draw_toast(d, HCX + k * 70, HY0 + 30 - 60 * g, 1.0, br)
    # ------- after the reveal: foreground extras on the ledge
    if th == "blender":
        gt = wt1(th, 3, "smoothie")
        for k, gx in enumerate((380, 700)):
            p = _sm(prog(t, gt + k * 0.15, 0.4))
            if p > 0: glass(d, gx + (1 - p) * (120 if k else -120), LEDGE_Y + 2, 0.85, BLN)
    if th == "toaster":
        pp = wt1(th, 3, "pop")
        plate(d, 700, LEDGE_Y - 4, 0.9)
        if t >= pp:
            q = min(1, (t - pp) / 0.9)
            for k in (-1, 1):
                x0, y0 = 420 + k * 41, INNER_Y - 120
                x1, y1 = 700 + k * 30, LEDGE_Y - 8
                x = x0 + (x1 - x0) * q; y = y0 + (y1 - y0) * q - 420 * math.sin(math.pi * q)
                draw_toast(d, x, y, 0.75, 1.0, (1 - q) * 360 * k)
    # ------- characters in front
    pl = hear
    flip = None
    lean = 0; px = PIP_X; joy = False
    if pl > 0.3: flip = 150 if int((t - line_t(th, 0)) * 2.5) % 2 == 0 else 120
    if t >= rt: joy = True; flip = pip_wave_flip(t)
    if th == "kettle" and t >= wt1(th, 3, "stand") - 0.1:
        bq = _sm(prog(t, wt1(th, 3, "stand") - 0.1, 0.35)); px = PIP_X - 70 * bq; lean = 10 * bq; flip = 60; joy = False
    hb = hop_arc(t, [rt + 0.15], 0.45, 60)
    if th == "toaster": hb = max(hb, hop_arc(t, [wt1(th, 3, "hooray")], 0.45, 70))
    ret, tilt = pip_std(img, t, px, 1235, PIP_S, flip=flip, lift=hb, joy=joy, lean=lean)
    bx, by = head_top(px, 1235, PIP_S, ret)
    ear_arcs(img, t, bx + 120, by + 80, pl)
    q_mark(img, t, wt1(th, 0, "sound") + 0.1, bx + 60, by - 60, TCOL[th])
    chop = hop_arc(t, [rt + 0.3], 0.45, 50)
    if th == "toaster": chop = max(chop, hop_arc(t, [wt1(th, 3, "hooray") + 0.1], 0.45, 60))
    cx = CHK_X + (40 * _sm(prog(t, wt1(th, 3, "hot") if th == "kettle" else 1e9, 0.3)))
    draw_chick(img, t, cx, 1236, CHK_S, (pl > 0.3 and int(t * 4) % 2 == 0) or (t >= rt and int(t * 4) % 2 == 0), chop)
    if th == "pan":
        g2 = window_amt(t, L2, rt, 0.25)
        if g2 > 0:   # think bubble: something round turning brown
            d = ImageDraw.Draw(img)
            bxx, byy = 450, 990
            for k, (ox, oy, rr) in enumerate(((-140, 95, 14), (-110, 60, 22))):
                d.ellipse([bxx + ox - rr * g2, byy + oy - rr * g2, bxx + ox + rr * g2, byy + oy + rr * g2], fill=WHITE)
            r = 105 * g2
            d.ellipse([bxx - r * 1.3, byy - r, bxx + r * 1.3, byy + r], fill=WHITE, outline=(220, 200, 180), width=5)
            br = _sm(prog(t, wt1(th, 2, "turning"), 1.0))
            c = blend((250, 230, 170), (215, 140, 60), br)
            d.ellipse([bxx - 70 * g2, byy - 26 * g2, bxx + 70 * g2, byy + 26 * g2], fill=c, outline=darker(c, 30), width=3)
            outlined(d, (bxx + 100 * g2, byy - 60 * g2), "?", font(max(8, int(60 * g2)), True), ORANGE, stroke=DEEP, sw=5, anchor="mm")
    # ------- reveal fx
    burst2(img, t, rt + 0.1, ANSWER[th], 540, 470, TCOL[th], 1.3, 92, DEEP)
    twinkles(img, t, rt + 0.1, (HX0, HY0, HX1, HY1), 10, 1.4, THEMES.index(th) + 2)
    if th == "kettle":
        hot_sign(img, t, wt1(th, 3, "hot"), 945, 640)
        if t >= wt1(th, 3, "hot") + 1.6: pass
    if th == "pan":
        for k in range(2): burst2(img, t, wt1(th, 3, "flip", k), "FLIP!", [330, 760][k], 470, YEL, 0.7, 76, DEEP)
    if th == "blender": burst2(img, t, wt1(th, 3, "smoothie"), "YUM!", 860, 760, PINK, 1.0, 76, DEEP)
    if th == "toaster":
        burst2(img, t, wt1(th, 3, "pop"), "POP!", 860, 600, RED, 0.8, 90, WHITE)
        confetti(img, t, wt1(th, 3, "hooray"), 1.8, 30, 5, 420)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    WALL_CUR[0] = (230, 200, 160)
    img = room_bg("intro").copy()
    hatch_doors(img, t, "intro", 0, 0.8 * window_amt(t, 0, 0.75, 0.05) + 0.4 * pulse(t, TITLE_T, 0.25))
    draw_ledge(img)
    d = ImageDraw.Draw(img)
    hook = [("WHEEE!", 0.02, BLUE, 370, 600), ("SIZZLE!", 0.2, ORANGE, 720, 640), ("WHIRR!", 0.38, PINK, 380, 820), ("POP!", 0.56, RED, 720, 850)]
    for txt, st, col, x, y in hook: sound_bubble(img, t, st, txt, x, y, col, 0.45, 74)
    for k, st in enumerate(TITLE_T):
        sound_rings(img, t, HCX, 710, window_amt(t, st, st + 0.3, 0.1), WHITE, 300, 2, 1.6)
    hb = hop_arc(t, [TITLE_T[5] + 0.1], 0.45, 60)
    draw_chick(img, t, CHK_X, 1236, CHK_S, t >= TITLE_T[5] and int(t * 6) % 2 == 1, hop_arc(t, [TITLE_T[5] + 0.3], 0.4, 40))
    ret, tilt = pip_std(img, t, PIP_X, 1235, 0.8, flip=(150 if t >= TITLE_T[5] else (150 if t < 0.8 else pip_wave_flip(t))),
                        lift=hb, joy=t >= TITLE_T[5])
    bx, by = head_top(PIP_X, 1235, 0.8, ret)
    if t < TITLE_T[5]: ear_arcs(img, t, bx + 130, by + 90, 1.0)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.75) / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 130), "WHAT'S THAT SOUND?", fit_font(d, "WHAT'S THAT SOUND?", int(118 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 265), "KITCHEN WITH PIP!", fit_font(d, "KITCHEN WITH PIP!", int(112 * sc), 1000), ORANGE, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Listen... and guess!"
        outlined(d, (540, 380), s3, fit_font(d, s3, int(60 * sc), 1000), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Can you guess the sound?"
        outlined(d, (540, 250), s, fit_font(d, s, int(84 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

def scene_outro(t):
    end_t = 20 * BAR
    WALL_CUR[0] = (240, 200, 150)
    img = room_bg("outro").copy()
    def inner(lay):
        ld = ImageDraw.Draw(lay)
        bl = bob_blink(t)
        draw_kettle(ld, 330, INNER_Y + 6, 0.6, blink=bl)
        draw_blender(ld, 470, INNER_Y + 4, 0.55, 0.6, t * 2, blink=bl)
        draw_toaster(ld, 640, INNER_Y + 2, 0.6, 0.0, 1.0, blink=bl)
        ld.rounded_rectangle([700, INNER_Y - 4, 820, INNER_Y + 6], 4, fill=(60, 60, 70))
        draw_pan(ld, 760, INNER_Y - 20, 0.5, 0.85)
    img.alpha_composite(inner_layer("outro", t, inner))
    hatch_doors(img, t, "outro", 1.0)
    draw_ledge(img)
    d = ImageDraw.Draw(img)
    # breakfast on the ledge: pancake stack, toast plate, smoothies
    plate(d, 360, LEDGE_Y - 4, 0.9)
    for k in range(4):
        c = blend((250, 230, 170), (215, 140, 60), 0.85)
        d.ellipse([290, LEDGE_Y - 30 - k * 18, 430, LEDGE_Y - 4 - k * 18], fill=c, outline=darker(c, 30), width=3)
    d.rounded_rectangle([345, LEDGE_Y - 104, 375, LEDGE_Y - 84], 6, fill=(255, 240, 150))
    plate(d, 560, LEDGE_Y - 4, 0.8)
    for k in (-1, 1): draw_toast(d, 560 + k * 28, LEDGE_Y - 10, 0.6, 1.0, k * 12)
    for gx in (730, 820): glass(d, gx, LEDGE_Y + 2, 0.7, BLN)
    yum = [wt1("outro", 1, "yum", k) for k in range(2)]
    hb = hop_arc(t, [wt1("outro", 0, "guess"), wt1("outro", 1, "breakfast"), end_t] + yum, 0.4, 40)
    draw_chef(img, t, 690, 1238, 0.68, "up" if int(t * 3) % 2 == 0 else "down", hb, no_shadow=False)
    draw_chick(img, t, CHK_X + 20, 1236, CHK_S, int(t * 3) % 2 == 1, hb * 0.8)
    ret, tilt = pip_std(img, t, PIP_X, 1235, 0.76, flip=(pip_wave_flip(t) if t >= end_t else (150 if t >= wt1("outro", 1, "breakfast") else 120)), joy=True, lift=hb)
    bx, by = head_top(PIP_X, 1235, 0.76, ret)
    ear_arcs(img, t, bx + 120, by + 85, window_amt(t, wt1("outro", 0, "ears"), we1("outro", 0, "guess"), 0.2))
    for k, st in enumerate(yum): burst2(img, t, st, "YUM!", [330, 760][k], 1000, PINK, 0.8, 80, DEEP)
    burst2(img, t, wt1("outro", 1, "breakfast"), "BREAKFAST!", 540, 470, GOLD, 1.3, 90, DEEP)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, None)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 110), "GREAT LISTENING!", fit_font(d, "GREAT LISTENING!", int(104 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "4 kitchen sounds - you got them!", fit_font(d, "4 kitchen sounds - you got them!", 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro}
for _th in THEMES: SCENE_FN[_th] = functools.partial(scene_verse, _th)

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
