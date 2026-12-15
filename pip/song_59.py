"""Sing with Pip #59 — "Mitten Pairs! Count with Pip!" — original COUNTING song: matching pairs + counting in twos to 10.
Original rhyme, original tune (Eb major, 72 BPM, "laundry-day bossa": Karplus-Strong nylon guitar comping,
plucked upright bass on 1 + 3, rim-click clave, soft shaker eighths, brushed kick, breathy flute answer licks,
celesta "count" dings that climb one step per number, wooden clothes-peg CLIPs when a mitten lands on the line).
Verses I-vi-IV/V-I (Eb-Cm-Ab/Bb-Eb), intro IV-V, outro IV-V-I.
Intro hook = 5 colourful mittens drop one by one onto an empty washing line (peg CLIP + rising celesta) then float away.
Story: Pip's RED mittens (left + right = a pair) fly to the line; Bunny's stripy BLUE pair is hung (count 1-4);
Chick's tiny spotty GREEN pair is pinned up (count in twos 2-4-6); YELLOW + PURPLE mittens are found under two chairs,
matched and hung (2-4-6-8-10). NEW kit: mitten_img (5 colours/patterns, left/right), washing line with pegs and
swinging mittens, PAIR COUNT strip (2-4-6-8-10), mittens worn on Pip's flippers / Bunny's paws / Chick's wings,
chairs, laundry room, radiator room, playroom. Pip's sprite is identical to video #1.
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
THEMES = ["red", "blue", "green", "yp"]
TNAME = {"red": "RED MITTENS!", "blue": "BLUE MITTENS!", "green": "GREEN MITTENS!", "yp": "YELLOW & PURPLE!"}
TCOL = {"red": (255, 110, 110), "blue": (110, 170, 255), "green": (110, 215, 120), "yp": (255, 205, 60)}
SUB = {"red": ["Brrr! It's snowing!", "Pip's warm mittens!", "Left + right = a PAIR!", "1 pair = 2 mittens!"],
       "blue": ["Bunny's mittens!", "Stripy blue!", "Hang them on the line!", "Count them: 1, 2, 3, 4!"],
       "green": ["Chick's tiny mittens!", "Spotty dotty!", "Pin them up!", "Count in twos: 2, 4, 6!"],
       "yp": ["Two more pairs!", "Where are they hiding?", "Match the pairs!", "2, 4, 6, 8, 10!"]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Eb major; line chords Eb | Cm | Ab-Bb | Eb)
M1 = ["G4", "A#4", "D#5", "D5", "D#5", "A#4", "G4"]
M2 = ["G4", "G4", "C5", "D#5", "D5", "C5", "G4"]
M3 = ["G#4", "C5", "D#5", "C5", "A#4", "D5", "F5"]
M4 = ["G5", "F5", "D#5", "D5", "A#4", "C5", "D#5"]
MO1 = ["C5", "D#5", "G#5", "G5", "F5", "D#5", "C5"]
MO2 = ["D5", "F5", "A#5", "G#5", "F5", "D5", "D#5"]
VERSES = [
    ("red", ["Snow is fall-ing, cold and white,", "Pip has mit-tens, red and bright!",
             "Left and right, a match-ing pair,", "One, two mit-tens in the air!"]),
    ("blue", ["Bun-ny's mit-tens, blue and new,", "Stripes on this one, stripes there too!",
              "Hang them up be-side the red,", "One, two, three, four, on the thread!"]),
    ("green", ["Chick has tin-y mit-tens, green,", "Spot-ty, dot-ty, ve-ry clean!",
               "Pin them on the wash-ing line,", "Two, four, six! They look so fine!"]),
    ("yp", ["Yel-low, pur-ple, two more pairs,", "Hid-ing un-der-neath the chairs!",
            "Match them up and hang them high,", "Two, four, six, eight, ten! Oh my!"]),
]
OUTRO = ["Ten warm mit-tens, five pairs bright,", "Count in twos and hold them tight!"]
TITLE_WORDS = ["Mitten", "pairs!", "Count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("red", 2, 6), ("blue", 6, 10), ("green", 10, 14), ("yp", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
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

# ---------------------------------------------------------------- mitten schedule
FLY = 0.6
SLOT_KIND = ["red", "red", "blue", "blue", "green", "green", "yellow", "yellow", "purple", "purple"]
def launches():
    """slot -> launch time (mitten leaves its owner and flies to the washing line)."""
    L = {}
    L[0] = wt1("red", 3, "one") - 0.2
    L[1] = wt1("red", 3, "two") - 0.2
    L[2] = wt1("blue", 2, "hang") - 0.05
    L[3] = wt1("blue", 2, "beside") - 0.05
    L[4] = wt1("green", 2, "pin") - 0.05
    L[5] = wt1("green", 2, "washing") - 0.05
    L[6] = wt1("yp", 2, "hang") - 0.1
    L[7] = wt1("yp", 2, "hang") + 0.12
    L[8] = wt1("yp", 2, "high") - 0.15
    L[9] = wt1("yp", 2, "high") + 0.07
    return L
def land_t(slot): return launches()[slot] + FLY
def pair_done(p): return land_t(2 * p + 1)

def count_events():
    """(time, kind, index, label) number pops on the washing line."""
    ev = []
    for k, w in enumerate(["one", "two"]): ev.append((land_t(k), "slot", k, str(k + 1)))
    for k, w in enumerate(["one", "two", "three", "four"]): ev.append((wt1("blue", 3, w), "slot", k, str(k + 1)))
    for k, w in enumerate(["two", "four", "six"]): ev.append((wt1("green", 3, w), "pair", k, str(2 * k + 2)))
    for k, w in enumerate(["two", "four", "six", "eight", "ten"]): ev.append((wt1("yp", 3, w), "pair", k, str(2 * k + 2)))
    f5 = wt1("outro", 0, "five")
    for k in range(5): ev.append((f5 + k * 0.13, "pair", k, str(2 * k + 2)))
    return ev

def sfx_events():
    ev = []
    for k in range(10):
        ev.append((launches()[k], ("whoosh", k)))
        ev.append((land_t(k), ("clip", k)))
    for st, kind, idx, lab in count_events():
        ev.append((st, ("count", int(lab) if kind == "pair" else idx + 1)))
    ev.append((wt1("red", 0, "cold"), ("brrr", 0)))
    ev.append((wt1("red", 1, "mittens"), ("pop", 0)))
    ev.append((wt1("red", 2, "pair"), ("ding", 0)))
    ev.append((wt1("blue", 0, "bunny's") - 0.35, ("boing", 0)))
    ev.append((wt1("blue", 0, "mittens"), ("pop", 1)))
    for w in ("this", "there"): ev.append((wt1("blue", 1, w), ("twinkle", 0)))
    ev.append((wt1("green", 0, "chick") - 0.3, ("flutter", 0)))
    ev.append((wt1("green", 0, "mittens"), ("pop", 2)))
    for w in ("spotty", "dotty"): ev.append((wt1("green", 1, w), ("twinkle", 1)))
    ev.append((wt1("green", 3, "fine"), ("chimes", 0)))
    ev.append((wt1("yp", 0, "yellow"), ("peek", 0)))
    ev.append((wt1("yp", 0, "purple"), ("peek", 1)))
    ev.append((wt1("yp", 1, "underneath"), ("peek", 2)))
    ev.append((wt1("yp", 1, "chairs"), ("peek", 3)))
    ev.append((wt1("yp", 2, "match"), ("slide", 0)))
    ev.append((wt1("yp", 3, "oh"), ("tada", 0)))
    ev.append((wt1("outro", 0, "ten"), ("chimes", 1)))
    ev.append((wt1("outro", 1, "hold"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(59)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    def ks(m, d, decay, seed, smooth=2):
        f = midi_f(m); P = max(2, int(SR / f)); L = int(d * SR)
        buf = np.random.default_rng(seed).uniform(-1, 1, P)
        buf = np.convolve(buf, np.ones(smooth) / smooth, "same")
        y = np.zeros(L); b = list(buf)
        for i in range(L):
            j = i % P; v = b[j]; y[i] = v
            b[j] = decay * (v + b[(j + 1) % P])
        return y
    @functools.lru_cache(None)
    def gtr(m, d=1.1):   # nylon guitar
        y = ks(m, d, 0.4975, m + 3, 3)
        return y * np.clip((d - np.arange(len(y)) / SR) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def bass(m, d=0.9):
        y = ks(m, d, 0.4993, m + 11, 6)
        y = np.convolve(y, np.ones(6) / 6, "same")
        t = np.arange(len(y)) / SR
        return y * np.exp(-t * 2.5) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def flute(m, d=0.4):
        t = T(d); f = midi_f(m) * (1 + 0.006 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
        br = np.random.default_rng(m).standard_normal(len(t)); br = br - np.convolve(br, np.ones(5) / 5, "same")
        y = y + 0.12 * br * np.exp(-t * 12)
        return y * env_ad(t, d, 0.035, 0.08)
    @functools.lru_cache(None)
    def celesta(m, d=1.2):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + 0.4 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
        y += 0.15 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 25)
        return y * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 48 + 55 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def shaker(k=0):
        t = T(0.09); return noise_hp(0.09, 2, 30 + k) * np.sin(np.pi * t / 0.09) ** 3
    @functools.lru_cache(None)
    def rim():
        t = T(0.07); return (np.sin(2 * np.pi * 1700 * t) * 0.6 + noise_hp(0.07, 3, 5) * 0.5) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def peg_clip(k=0):
        t = T(0.12)
        y = np.sin(2 * np.pi * 950 * t) * np.exp(-t * 80) + noise_hp(0.12, 3, 70 + k) * np.exp(-t * 110) * 0.8
        t2 = np.maximum(0, t - 0.035)
        y += (np.sin(2 * np.pi * 1450 * t2) * np.exp(-t2 * 90)) * (t > 0.035) * 0.8
        return y
    def whoosh(d=0.45):
        t = T(d); return noise_lp(d, 7) * np.sin(np.pi * t / d) ** 2 * 1.6
    def popS():
        t = T(0.15); f = 300 + 900 * np.minimum(1, t / 0.05)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def boing(d=0.45):
        t = T(d); f = 180 + 260 * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def flutter():
        t = T(0.5); return noise_lp(0.5, 5) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * np.sin(np.pi * t / 0.5) * 1.5
    def brrr():
        t = T(0.6); f = 160 * (1 + 0.04 * np.sin(2 * np.pi * 30 * t))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 26 * t)))
        return np.convolve(y, np.ones(12) / 12, "same") * env_ad(t, 0.6, 0.03, 0.15)
    def slideS(d=0.5):
        t = T(d); f = 400 + 700 * (t / d)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, d, 0.03, 0.1)
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def chimes_up(st, g=0.03):
        for j, m in enumerate([N["D#6"], N["G6"], N["A#6"], N["D#7"]]): add(celesta(m, 0.9), st + j * 0.07, g)
    def tada(st):
        for j, m in enumerate(("A#4", "D#5", "G5", "A#5")): add(flute(N[m], 0.18 if j < 3 else 0.6), st + j * 0.09, 0.05)
        add(cymbal(1.3), st + 0.27, 0.05); chimes_up(st + 0.27, 0.025)

    # Eb major bossa: I-vi-IV/V-I per verse
    CH = {"Eb": (63, 67, 70, 74), "Cm": (60, 63, 67, 70), "Ab": (60, 63, 67, 68), "Bb": (62, 65, 68, 70)}
    RT = {"Eb": 39, "Cm": 36, "Ab": 44, "Bb": 46}
    bars = [["Ab"], ["Bb"]] + [["Eb"], ["Cm"], ["Ab", "Bb"], ["Eb"]] * 4 + [["Ab"], ["Bb"], ["Eb"]]
    COMP = [1, 3, 4, 6]               # guitar chord stabs (eighths)
    CLAVE = [[0, 3, 6], [2, 4]]       # rim-click clave over 2 bars
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for hi, ch in enumerate(chs):
                hb = t0 + hi * 4 * E; span = 8 // len(chs)
                cv = CH[ch]; rt = RT[ch]
                for k in COMP:
                    if k < span:
                        for j, m in enumerate(cv): add(gtr(m - 12 if j == 0 else m, 0.9), hb + k * E + j * 0.012, 0.05)
                if b >= 1 or hi == 1:
                    add(bass(rt, 1.0), hb, 0.42)
                    if span == 8: add(bass(rt + 7, 0.8), hb + 4 * E, 0.32)
            if b >= 1:
                add(kick(), t0, 0.16); add(kick(), t0 + 3 * E, 0.08); add(kick(), t0 + 4 * E, 0.12)
                for k in CLAVE[b % 2]: add(rim(), t0 + k * E, 0.07)
                for k in range(8): add(shaker(k % 4), t0 + k * E, 0.05 if k % 2 == 0 else 0.03)
            if role in (0, 2) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[3] + 12, cv[2] + 12, cv[1] + 12, cv[2] + 12] if role == 0 else [cv[1] + 12, cv[2] + 12, cv[3] + 12, cv[3] + 14]
                for j, m in enumerate(lick): add(flute(m, 0.22 if j < 3 else 0.45), t0 + 6 * E + j * (E * 0.5), 0.04)
        else:
            for j, m in enumerate((51, 63, 67, 70, 74, 79)): add(gtr(m, 2.0), t0 + j * 0.05, 0.07)
            add(bass(39, 1.6), t0, 0.45); add(kick(), t0, 0.15); add(cymbal(1.5), t0, 0.05)
    # intro hook: 5 mittens drop onto the line: peg CLIP + rising celesta
    for k in range(5):
        add(peg_clip(k), TITLE_T[k] + 0.05, 0.16)
        add(celesta(N["D#5"] + [0, 4, 7, 12, 16][k], 1.0), TITLE_T[k] + 0.05, 0.05)
    add(whoosh(0.7), 2 * BAR - 0.75, 0.07)
    for j, m in enumerate(("A#4", "C5", "D5", "F5")): add(flute(N[m], 0.2 if j < 3 else 0.5), 2 * BAR - 0.65 + j * 0.12, 0.04)
    count_notes = {k: N["D#5"] + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16][k - 1] for k in range(1, 11)}
    for st, (kind, arg) in sfx_events():
        if kind == "clip": add(peg_clip(arg), st, 0.15)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.05)
        elif kind == "count": add(celesta(count_notes[arg] + 12, 1.0), st, 0.06)
        elif kind == "brrr": add(brrr(), st, 0.04)
        elif kind == "pop": add(popS(), st, 0.08); chimes_up(st + 0.05, 0.02)
        elif kind == "ding": add(celesta(N["A#5"], 1.2), st, 0.05); add(celesta(N["D#6"], 1.2), st + 0.1, 0.04)
        elif kind == "boing": add(boing(), st, 0.06)
        elif kind == "twinkle": add(celesta(N["G6"], 0.6), st, 0.03); add(celesta(N["A#6"], 0.6), st + 0.08, 0.03)
        elif kind == "flutter": add(flutter(), st, 0.05)
        elif kind == "chimes": chimes_up(st, 0.03)
        elif kind == "peek": add(popS(), st, 0.06); add(celesta(N["F5"] + 2 * arg, 0.6), st, 0.03)
        elif kind == "slide": add(slideS(0.5), st, 0.03)
        elif kind == "tada": tada(st)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(flute(N[m], 0.36), L["syl"][k], 0.12)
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


# ---------------------------------------------------------------- Mitten kit (NEW original designs)
MIT = {"red": ((228, 60, 60), "flake"), "blue": ((60, 120, 230), "stripes"), "green": ((60, 175, 85), "dots"),
       "yellow": ((250, 200, 40), "star"), "purple": ((150, 85, 215), "heart")}
MW, MH = 130, 175

def _ell_poly(cx, cy, rx, ry, a, n=40):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    out = []
    for i in range(n):
        u = 2 * math.pi * i / n; x, y = rx * math.cos(u), ry * math.sin(u)
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out

@functools.lru_cache(None)
def mitten_img(kind, k=1.0, mirror=False):
    """fingers UP, cuff at the bottom, thumb on the left (mirror=True: thumb on the right)."""
    col, pat = MIT[kind]
    s = 2 * k
    w, h = int(MW * s), int(MH * s)
    def S(v): return v * s
    mask = Image.new("L", (w, h), 0); md = ImageDraw.Draw(mask)
    md.rounded_rectangle([S(30), S(8), S(110), S(142)], radius=int(S(40)), fill=255)
    md.polygon([(x * s, y * s) for x, y in _ell_poly(30, 86, 17, 34, -28)], fill=255)
    rad = max(3, int(S(10)) | 1)
    omask = mask.filter(ImageFilter.MaxFilter(rad))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste(darker(col, 80) + (255,), (0, 0), omask)
    img.paste(col + (255,), (0, 0), mask)
    pl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
    wc = (255, 255, 255, 235)
    if pat == "stripes":
        for y in (30, 66, 102):
            pd.rectangle([0, S(y), w, S(y + 15)], fill=wc)
    elif pat == "dots":
        for j, y in enumerate((28, 58, 88, 118)):
            for x in ((46, 78, 104) if j % 2 == 0 else (30, 62, 94)):
                pd.ellipse([S(x - 8), S(y - 8), S(x + 8), S(y + 8)], fill=wc)
    elif pat == "flake":
        cx, cy, r = 72, 72, 24
        for a in range(0, 180, 60):
            dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            pd.line([(S(cx - dx), S(cy - dy)), (S(cx + dx), S(cy + dy))], fill=wc, width=int(S(6)))
        pd.ellipse([S(cx - 7), S(cy - 7), S(cx + 7), S(cy + 7)], fill=wc)
    elif pat == "star":
        pd.polygon([(x * s, y * s) for x, y in star_pts(72, 74, 30, 0.48)], fill=(255, 140, 30, 255))
    elif pat == "heart":
        heart(pd, S(72), S(70), S(26), (255, 150, 200, 255))
    a = ImageChops.multiply(pl.split()[3], mask); pl.putalpha(a)
    img.alpha_composite(pl)
    d = ImageDraw.Draw(img)
    d.ellipse([S(84), S(20), S(100), S(58)], fill=(255, 255, 255, 80))
    # ribbed cuff
    cuff = lighter(col, 110)
    d.rounded_rectangle([S(25), S(128), S(115), S(172)], radius=int(S(14)), fill=darker(col, 80))
    d.rounded_rectangle([S(29), S(132), S(111), S(168)], radius=int(S(11)), fill=cuff)
    for x in range(38, 110, 12):
        d.line([(S(x), S(136)), (S(x), S(164))], fill=lighter(col, 70), width=max(1, int(S(3))))
    out = img.resize((max(1, int(MW * k)), max(1, int(MH * k))), Image.LANCZOS)
    return ImageOps.mirror(out) if mirror else out

def draw_mitten(img, kind, x, y, ang=0.0, k=0.62, mirror=False, pop=1.0):
    kk = round(k * pop, 2)
    if kk <= 0.02: return
    put(img, mitten_img(kind, kk, mirror), x, y, ang)

# ---------------------------------------------------------------- washing line
HOOK_L, HOOK_R, HOOK_Y, SAG = 55, 1025, 612, 55
def rope_y(x):
    u = (x - (HOOK_L + HOOK_R) / 2) / ((HOOK_R - HOOK_L) / 2)
    return HOOK_Y + SAG * (1 - u * u)
PAIR_X = [160 + p * 190 for p in range(5)]
SLOT_X = [PAIR_X[s // 2] + (-48 if s % 2 == 0 else 48) for s in range(10)]
HANG_K = 0.72

def draw_rope(d, col=(235, 225, 200)):
    pts = [(x, rope_y(x)) for x in range(HOOK_L, HOOK_R + 1, 10)]
    d.line([(x, y + 3) for x, y in pts], fill=darker(col, 70), width=7)
    d.line(pts, fill=col, width=6)
    for x in (HOOK_L, HOOK_R):
        d.ellipse([x - 13, HOOK_Y - 13, x + 13, HOOK_Y + 13], fill=(200, 160, 70), outline=(140, 100, 40), width=3)

def peg(d, x, y, col=(214, 160, 100)):
    d.rounded_rectangle([x - 8, y - 22, x + 8, y + 22], 5, fill=col, outline=darker(col, 70), width=2)
    d.line([(x, y - 18), (x, y + 18)], fill=darker(col, 40), width=2)
    d.ellipse([x - 5, y - 4, x + 5, y + 6], fill=(170, 180, 190), outline=(110, 115, 130), width=1)

def hang_pose(slot, t, landed_at):
    """mitten centre + angle when hanging from its peg (swings, bigger wobble right after landing)."""
    x = SLOT_X[slot]; py = rope_y(x) - 4
    sw = 4 * math.sin(t * 2.1 + slot * 1.3)
    dt = t - landed_at
    if 0 <= dt < 1.2: sw += 16 * math.sin(dt * 13) * math.exp(-dt * 3.5)
    hh = MH * HANG_K
    a = math.radians(sw)
    return x + math.sin(a) * hh / 2, py + math.cos(a) * hh / 2, 180 + sw, x, py

def bounce_y(t, times, h=26, dur=0.4):
    return -hop_arc(t, times, dur, h)

def draw_line_mittens(img, t, extra=None):
    """all mittens that have landed (+ intro previews)."""
    d = ImageDraw.Draw(img)
    for s in range(10):
        la = land_t(s)
        if t < la: continue
        cx, cy, ang, px, py = hang_pose(s, t, la)
        bt = [st for st, kind, idx, lab in count_events() if (kind == "slot" and idx == s) or (kind == "pair" and idx == s // 2)]
        b = bounce_y(t, bt, 22, 0.35)
        draw_mitten(img, SLOT_KIND[s], cx, cy + b, ang, HANG_K, s % 2 == 1)
        peg(d, px, py + b)

def count_badges(img, t):
    for st, kind, idx, lab in count_events():
        if t < st: continue
        if kind == "slot":
            x = SLOT_X[idx]; y = rope_y(x) + 172
            # badge stays while the scene (verse) lasts
            vend = next(b1 * BAR for nm, b0, b1 in SCENES if b0 * BAR <= st < b1 * BAR)
            if t < vend - 0.1: badge(img, t, st, x, y, lab, (255, 120, 90) if idx < 2 else BLUE)
        else:
            x = PAIR_X[idx]; y = rope_y(x) + 188
            vend = next(b1 * BAR for nm, b0, b1 in SCENES if b0 * BAR <= st < b1 * BAR)
            if t < vend - 0.1:
                p = pop_in(t, st, 0.35)
                d = ImageDraw.Draw(img)
                # bracket joining the pair
                yb = rope_y(x) + 140
                d.line([(x - 62, yb - 14), (x - 62, yb), (x + 62, yb), (x + 62, yb - 14)], fill=WHITE, width=9)
                d.line([(x - 62, yb - 14), (x - 62, yb), (x + 62, yb), (x + 62, yb - 14)], fill=DEEP, width=4)
                r = 44 * min(1.2, p)
                kcol = MIT[SLOT_KIND[2 * idx]][0]
                d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=WHITE)
                d.ellipse([x - r, y - r, x + r, y + r], fill=kcol)
                outlined(d, (x, y + 3), lab, font(max(8, int(54 * min(1.2, p))), True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def fly_mitten(img, t, slot, origin):
    """origin = (x, y, ang, k) at launch."""
    st = launches()[slot]
    if not (st <= t < st + FLY): return
    q = _sm((t - st) / FLY)
    x0, y0, a0, k0 = origin
    cx, cy, ang, px, py = hang_pose(slot, t, 1e9)
    x = x0 + (cx - x0) * q; y = y0 + (cy - y0) * q - 220 * math.sin(math.pi * q)
    a = a0 + (ang + (360 if ang - a0 < -180 else 0) - a0) * q
    k = k0 + (HANG_K - k0) * q
    # little motion trail
    d = ImageDraw.Draw(img)
    for j in range(3):
        qq = max(0, q - 0.08 * (j + 1))
        xx = x0 + (cx - x0) * qq; yy = y0 + (cy - y0) * qq - 220 * math.sin(math.pi * qq)
        r = 9 - 2 * j
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255))
    draw_mitten(img, SLOT_KIND[slot], x, y, a, k, slot % 2 == 1)

# ---------------------------------------------------------------- mittens worn by Pip / Bunny / Chick
PIP_X, PIP_S = 200, 0.62
BUN_X, BUN_S = 760, 0.55
CHK_X, CHK_S = 920, 0.52

def pip_mitten_pose(side, flip, cx, ground, scale, ret, tilt):
    ang = math.radians(20 + flip) * side
    lx, ly = side * 36, 132
    xr = lx * math.cos(-ang) - ly * math.sin(-ang)
    yr = lx * math.sin(-ang) + ly * math.cos(-ang)
    sx, sy = 190 + side * 105 + xr, 210 + yr
    x, y = pip_pt(cx, ground, scale, ret, tilt, sx, sy)
    a = math.degrees(math.atan2(-xr, -yr)) + tilt
    return x, y, a, 0.62 * scale / 0.62

def bunny_paws(arms, x, ground, s, hop=0.0):
    top = ground - 400 * s + 6 - hop
    if arms == "up": pts = [(130 - 78, 182, 12), (130 + 78, 182, -12)]
    elif arms == "hold": pts = [(130 - 40, 262, 8), (130 + 40, 262, -8)]
    else: pts = [(130 - 78, 300, 180), (130 + 78, 300, 180)]
    return [(x + (px - 130) * s, top + py * s, a, 0.56 * s / 0.55) for px, py, a in pts]

def chick_wings(wing, x, ground, s, hop=0.0):
    top = ground - 210 * s + 4 - hop
    if wing: pts = [(100 - 82, 74, 18), (100 + 82, 74, -18)]
    else: pts = [(100 - 76, 136, 160), (100 + 76, 136, 200)]
    return [(x + (px - 100) * s, top + py * s, a, 0.38 * s / 0.52) for px, py, a in pts]

def wear(img, kind, poses, pop=1.0):
    for i, (x, y, a, k) in enumerate(poses):
        draw_mitten(img, kind, x, y, a, k, i == 1, pop)

# ---------------------------------------------------------------- top label + PAIR COUNT strip
STRIP_X = [220, 380, 540, 700, 860]
STRIP_Y = 325
def draw_strip(img, t, cur=None):
    d = ImageDraw.Draw(img)
    for p in range(5):
        x, y, r = STRIP_X[p], STRIP_Y, 54
        done = t >= pair_done(p)
        kind = SLOT_KIND[2 * p]
        if done and t < pair_done(p) + 1.0:
            g = 0.5 + 0.5 * math.sin(t * 9)
            d.rounded_rectangle([x - r - 9 - 3 * g, y - r - 9 - 3 * g, x + r + 9 + 3 * g, y + r + 9 + 3 * g], 26, fill=YEL)
        d.rounded_rectangle([x - r - 5, y - r - 5, x + r + 5, y + r + 5], 24, fill=WHITE)
        if done:
            pp = min(1.15, pop_in(t, pair_done(p), 0.4))
            d.rounded_rectangle([x - r, y - r, x + r, y + r], 20, fill=lighter(MIT[kind][0], 120))
            draw_mitten(img, kind, x - 22, y - 6, 8, 0.33, False, pp)
            draw_mitten(img, kind, x + 22, y - 6, -8, 0.33, True, pp)
            d = ImageDraw.Draw(img)
            outlined(d, (x + 36, y + 38), str(2 * p + 2), font(40, True), WHITE, stroke=DEEP, sw=5, anchor="mm")
        else:
            d.rounded_rectangle([x - r, y - r, x + r, y + r], 20, fill=(225, 230, 240))
            outlined(d, (x, y + 4), str(2 * p + 2), font(56, True), (190, 196, 210), stroke=WHITE, sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- backgrounds
FLOOR_Y = 1100
def outdoor_bg(sky0, sky1, hill, seed=1, house=False):
    bg = vgrad(sky0, sky1).convert("RGBA"); d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    for k in range(5):
        cloud(d, rng.uniform(80, 1000), rng.uniform(430, 520), rng.uniform(0.5, 0.8), (255, 255, 255))
    d.ellipse([-300, 880, 700, 1300], fill=hill); d.ellipse([400, 900, 1400, 1300], fill=lighter(hill, 10))
    for x, s in ((90, 0.7), (980, 0.75), (300, 0.45), (820, 0.5)):
        pine(d, x, 1010 + (0 if s > 0.6 else -30), s)
    if house:
        hx, hy = 560, 1000
        d.rectangle([hx - 90, hy - 110, hx + 90, hy], fill=(255, 240, 225))
        d.polygon([(hx - 115, hy - 105), (hx + 115, hy - 105), (hx, hy - 200)], fill=(200, 70, 70))
        d.polygon([(hx - 115, hy - 105), (hx + 115, hy - 105), (hx + 70, hy - 130), (hx - 70, hy - 130)], fill=SNOW)
        d.rectangle([hx - 22, hy - 60, hx + 22, hy], fill=(150, 95, 60))
        d.rectangle([hx + 38, hy - 85, hx + 74, hy - 50], fill=(255, 220, 120))
    snow_ground(d, FLOOR_Y, SNOW, seed)
    for x in (48, 1032):   # washing-line posts
        d.rectangle([x - 12, HOOK_Y - 20, x + 12, FLOOR_Y + 30], fill=WOOD, outline=darker(WOOD, 60), width=3)
        d.ellipse([x - 16, HOOK_Y - 30, x + 16, HOOK_Y - 6], fill=SNOW)
    draw_rope(d)
    return bg

def room_bg(wall0, wall1, floor_col, deco):
    bg = vgrad(wall0, wall1).convert("RGBA"); d = ImageDraw.Draw(bg)
    deco(bg, d)
    d = ImageDraw.Draw(bg)
    d.rectangle([0, FLOOR_Y - 26, W, FLOOR_Y], fill=(255, 250, 240))
    fl = vgrad(floor_col, darker(floor_col, 40), W, H - FLOOR_Y).convert("RGBA")
    bg.alpha_composite(fl, (0, FLOOR_Y)); d = ImageDraw.Draw(bg)
    for k in range(1, 8):
        y = FLOOR_Y + k * 34 + k * k * 4
        d.line([(0, y), (W, y)], fill=darker(floor_col, 30), width=3)
    draw_rope(d)
    return bg

def window(d, x0, y0, x1, y1, sky0, sky1, night=False):
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 26, fill=(255, 255, 255))
    g = vgrad(sky0, sky1, int(x1 - x0), int(y1 - y0))
    return g

def deco_laundry(bg, d):
    x0, y0, x1, y1 = 360, 700, 720, 1010
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 26, fill=(255, 255, 255))
    bg.paste(vgrad((170, 210, 250), (235, 245, 255), x1 - x0, y1 - y0), (x0, y0))
    d = ImageDraw.Draw(bg)
    d.ellipse([x0 - 80, y1 - 70, x0 + 260, y1 + 80], fill=SNOW); d.ellipse([x0 + 160, y1 - 50, x1 + 60, y1 + 80], fill=SNOW)
    d.rectangle([0, y1 + 1, W, y1 + 18], fill=(255, 255, 255))
    d.rectangle([x0, y1 + 1, x1, y1 + 18], fill=(255, 255, 255))
    rng = random.Random(3)
    for k in range(30):
        x, y, r = rng.uniform(x0 + 10, x1 - 10), rng.uniform(y0 + 10, y1 - 60), rng.uniform(3, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    d.rectangle([(x0 + x1) / 2 - 7, y0, (x0 + x1) / 2 + 7, y1], fill=(255, 255, 255))
    d.rectangle([x0, (y0 + y1) / 2 - 7, x1, (y0 + y1) / 2 + 7], fill=(255, 255, 255))
    for k in range(6):   # frost corners
        d.ellipse([x0 + k * 14 - 30, y0 - 20 + k * 6, x0 + k * 14 + 10, y0 + 20 + k * 6], fill=(240, 248, 255))
    # laundry basket in the corner
    bx, by = 1000, 1100
    d.polygon([(bx - 70, by - 110), (bx + 70, by - 110), (bx + 55, by), (bx - 55, by)], fill=(210, 170, 110))
    for k in range(4): d.line([(bx - 66 + k * 2, by - 85 + k * 24), (bx + 66 - k * 2, by - 85 + k * 24)], fill=(170, 130, 80), width=5)
    d.ellipse([bx - 60, by - 140, bx + 40, by - 100], fill=(255, 200, 220))

def deco_radiator(bg, d):
    rng = random.Random(5)
    for k in range(70):
        x, y = rng.uniform(0, W), rng.uniform(380, 1060)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(200, 240, 220))
    # round window with a snowy evening
    cx, cy, r = 540, 820, 150
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=WHITE)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    bg.paste(vgrad((80, 90, 170), (190, 160, 220), 2 * r, 2 * r), (cx - r, cy - r), m)
    d = ImageDraw.Draw(bg)
    d.ellipse([cx + 40, cy - 90, cx + 90, cy - 40], fill=(255, 245, 200))
    for k in range(14):
        x, y = cx + rng.uniform(-110, 110), cy + rng.uniform(-110, 110)
        if (x - cx) ** 2 + (y - cy) ** 2 < (r - 12) ** 2: d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WHITE)
    d.line([(cx - r, cy), (cx + r, cy)], fill=WHITE, width=10); d.line([(cx, cy - r), (cx, cy + r)], fill=WHITE, width=10)
    # radiator under the window
    rx0, rx1, ry0, ry1 = 420, 660, 985, 1085
    d.rounded_rectangle([rx0, ry0, rx1, ry1], 14, fill=(250, 250, 250), outline=(190, 190, 200), width=4)
    for x in range(rx0 + 20, rx1 - 10, 28):
        d.rounded_rectangle([x, ry0 + 10, x + 16, ry1 - 10], 8, fill=(232, 232, 240))
    # potted plant
    px = 960
    d.polygon([(px - 50, 1000), (px + 50, 1000), (px + 38, 1090), (px - 38, 1090)], fill=(220, 120, 80))
    for a in (-50, -20, 10, 40):
        d.ellipse([px + a - 22, 880 + abs(a) * 0.8, px + a + 22, 1000], fill=(70, 160, 90))

def deco_playroom(bg, d):
    for x in range(0, W, 90):
        d.rectangle([x, 380, x + 45, FLOOR_Y], fill=(255, 236, 150))
    # bunting under the label area
    for k in range(9):
        x = 80 + k * 115
        d.polygon([(x - 40, 420), (x + 40, 420), (x, 480)], fill=CONF_COLS[k % len(CONF_COLS)])
    d.line([(40, 420), (1040, 420)], fill=(200, 160, 120), width=4)
    # framed picture of a snowy hill
    d.rounded_rectangle([450, 720, 630, 860], 12, fill=WOOD)
    d.rectangle([465, 735, 615, 845], fill=(170, 215, 255)); d.ellipse([440, 800, 640, 900], fill=SNOW)
    d.rectangle([465, 846, 615, 860], fill=WOOD)
    # rug
    d.ellipse([260, 1150, 900, 1290], fill=(255, 160, 140)); d.ellipse([300, 1165, 860, 1275], fill=(255, 190, 170))

CHAIR_X = [430, 650]
CHAIR_SEAT = 1080
def chair(d, x, col):
    d.rectangle([x - 78, CHAIR_SEAT - 200, x - 62, CHAIR_SEAT], fill=darker(col, 40))
    d.rectangle([x + 62, CHAIR_SEAT - 200, x + 78, CHAIR_SEAT], fill=darker(col, 40))
    d.rounded_rectangle([x - 82, CHAIR_SEAT - 210, x + 82, CHAIR_SEAT - 150], 16, fill=col)
    d.rounded_rectangle([x - 90, CHAIR_SEAT - 12, x + 90, CHAIR_SEAT + 14], 8, fill=col)
    for dx in (-74, 74):
        d.rectangle([x + dx - 7, CHAIR_SEAT + 14, x + dx + 7, 1236], fill=darker(col, 40))

def deco_outro(bg, d):
    x0, y0, x1, y1 = 300, 690, 780, 1030
    d.rounded_rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 30, fill=(255, 255, 255))
    bg.paste(vgrad((60, 60, 140), (240, 150, 170), x1 - x0, y1 - y0), (x0, y0))
    d = ImageDraw.Draw(bg)
    d.ellipse([x0 + 60, y0 + 40, x0 + 140, y0 + 120], fill=(255, 245, 200)); d.ellipse([x0 + 85, y0 + 30, x0 + 165, y0 + 110], fill=(85, 75, 150))
    rng = random.Random(9)
    for k in range(14):
        sparkle4(d, rng.uniform(x0 + 180, x1 - 20), rng.uniform(y0 + 20, y0 + 180), rng.uniform(5, 10), (255, 250, 210))
    d.ellipse([x0 - 60, y1 - 80, x0 + 300, y1 + 80], fill=SNOW); d.ellipse([x0 + 200, y1 - 60, x1 + 80, y1 + 80], fill=SNOW)
    d.rectangle([0, y1 + 1, W, y1 + 18], fill=WHITE)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=WHITE, width=12)

def background(theme):
    if theme == "intro":
        return outdoor_bg((120, 190, 255), (215, 238, 255), (225, 240, 250), 2)
    if theme == "red":
        return outdoor_bg((170, 170, 215), (225, 225, 245), (230, 236, 248), 4, house=True)
    if theme == "blue":
        return room_bg((255, 214, 185), (255, 230, 205), (205, 150, 100), deco_laundry)
    if theme == "green":
        return room_bg((170, 230, 205), (205, 245, 225), (190, 140, 100), deco_radiator)
    if theme == "yp":
        bg = room_bg((255, 246, 190), (255, 240, 170), (200, 150, 105), deco_playroom)
        d = ImageDraw.Draw(bg)
        chair(d, CHAIR_X[0], (90, 160, 235)); chair(d, CHAIR_X[1], (240, 110, 120))
        return bg
    return room_bg((250, 190, 215), (255, 215, 230), (185, 130, 100), deco_outro)

# ---------------------------------------------------------------- lyrics
COLW = {"snow": ICE, "is": WHITE, "falling": ICE, "cold": ICE, "and": WHITE, "white": WHITE, "pip": PIPC, "has": WHITE,
        "mittens": PINK, "red": RED, "bright": YEL, "left": ORANGE, "right": ORANGE, "a": WHITE, "matching": GREEN,
        "pair": GREEN, "one": YEL, "two": YEL, "three": YEL, "four": YEL, "six": YEL, "eight": YEL, "ten": YEL,
        "in": WHITE, "the": WHITE, "air": ICE, "bunny's": BUNC, "blue": BLUE, "new": YEL, "stripes": BLUE, "on": WHITE,
        "this": WHITE, "there": WHITE, "too": WHITE, "hang": ORANGE, "them": WHITE, "up": ORANGE, "beside": WHITE,
        "thread": WARM, "chick": YEL, "tiny": PINK, "green": GREEN, "spotty": GREEN, "dotty": GREEN, "very": WHITE,
        "clean": ICE, "pin": ORANGE, "washing": WARM, "line": WARM, "they": WHITE, "look": WHITE, "so": WHITE,
        "fine": YEL, "yellow": YEL, "purple": LAV, "more": WHITE, "pairs": GREEN, "hiding": ORANGE,
        "underneath": ORANGE, "chairs": PINK, "match": GREEN, "high": ORANGE, "oh": YEL, "my": YEL, "warm": ORANGE,
        "five": YEL, "count": YEL, "twos": YEL, "hold": PINK, "tight": PINK, "mitten": PINK, "with": WHITE}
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

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    kinds = ["red", "blue", "green", "yellow", "purple"]
    away = 2 * BAR - 0.75
    for k in range(5):
        st = TITLE_T[k] - 0.25
        if t < st: continue
        x = PAIR_X[k]; py = rope_y(x) - 4
        q = _sm(prog(t, st, 0.3))
        sw = 14 * math.sin((t - st) * 11) * math.exp(-(t - st) * 3) + 3 * math.sin(t * 2 + k)
        hh = MH * HANG_K
        cy = py + hh / 2 - (1 - q) * 380
        up = _sm(prog(t, away + k * 0.06, 0.6))
        cy -= up * 900; xx = x + up * 120
        if up < 1:
            draw_mitten(img, kinds[k], xx + math.sin(math.radians(sw)) * hh / 2, cy, 180 + sw, HANG_K, k % 2 == 1)
            if up == 0: peg(d, x, py)
        twinkles(img, t, TITLE_T[k], (x - 60, py, x + 60, py + 150), 5, 0.8, k + 1)
    hb = hop_arc(t, [TITLE_T[4] + 0.1], 0.4, 34)
    draw_bunny(img, t, BUN_X, 1238, BUN_S, "up" if t >= TITLE_T[4] and int(t * 6) % 2 == 0 else "down", hb)
    draw_chick(img, t, CHK_X, 1236, CHK_S, t >= TITLE_T[4] and int(t * 6) % 2 == 1, hop_arc(t, [TITLE_T[4] + 0.3], 0.4, 30))
    draw_pip(img, t, PIP_X, 1235, 0.7, flip_override=(pip_wave_flip(t) if t < TITLE_T[4] else 150),
             joy=t >= TITLE_T[4], lift=hop_arc(t, [TITLE_T[4]], 0.5, 60))
    snowfall(img, t, 0.5, 2, 420, 1240, 40)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.75) / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 130), "MITTEN PAIRS!", fit_font(d, "MITTEN PAIRS!", int(124 * sc), 1000), (255, 110, 110), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 268), "COUNT WITH PIP!", fit_font(d, "COUNT WITH PIP!", int(120 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 380), "Count in twos!  2, 4, 6, 8, 10", fit_font(d, "Count in twos!  2, 4, 6, 8, 10", int(56 * sc), 1000), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        outlined(d, (540, 250), "Brrr! Mittens!", font(int(100 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), True), (255, 110, 110), stroke=DEEP, sw=12, anchor="mm")
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_red(img, t):
    th = "red"
    snowfall(img, t, 1.0, 4, 420, 1240, 50)
    draw_line_mittens(img, t)
    put_on = wt1(th, 1, "mittens"); L0, L1 = launches()[0], launches()[1]
    shiver = 4 * math.sin(t * 40) if wt1(th, 0, "cold") <= t < line_e(th, 0) + 0.3 and t < put_on else 0
    left_t, right_t = wt1(th, 2, "left"), wt1(th, 2, "right")
    if t < put_on: flip = 5
    elif t < line_t(th, 2) - 0.2: flip = 60
    elif t < line_t(th, 3) - 0.3: flip = 95 if t >= right_t else 70
    else: flip = 140
    ret, tilt = draw_pip(img, t, PIP_X, 1235, PIP_S, bob_amp=12, sway=4, flip_override=flip, lean=shiver,
                         joy=t >= put_on, lift=hop_arc(t, [put_on, land_t(1)], 0.45, 50))
    pop = min(1.0, pop_in(t, put_on, 0.35)) if t >= put_on else 0
    poses = [pip_mitten_pose(s, flip, PIP_X, 1235, PIP_S, ret, tilt) for s in (-1, 1)]
    for i, (x, y, a, k) in enumerate(poses):
        if (i == 0 and t >= L0) or (i == 1 and t >= L1): continue
        draw_mitten(img, "red", x, y, a, k, i == 1, pop)
    origin = {0: pip_mitten_pose(-1, 140, PIP_X, 1235, PIP_S, 0, 0), 1: pip_mitten_pose(1, 140, PIP_X, 1235, PIP_S, 0, 0)}
    if put_on <= t < line_e(th, 1) + 0.4:
        twinkles(img, t, put_on, (60, 900, 360, 1200), 8, 1.2, 3)
    d = ImageDraw.Draw(img)
    if left_t - 0.05 <= t < line_t(th, 3) - 0.2:
        x, y = poses[0][0], poses[0][1]
        ring_hl(img, t, left_t - 0.05, line_t(th, 3) - 0.2, x, y, 62, ORANGE)
        sound_bubble(img, t, left_t, "LEFT", x - 10, y - 140, ORANGE, line_t(th, 3) - 0.2 - left_t, 50)
    if right_t - 0.05 <= t < line_t(th, 3) - 0.2:
        x, y = poses[1][0], poses[1][1]
        ring_hl(img, t, right_t - 0.05, line_t(th, 3) - 0.2, x, y, 62, ORANGE)
        sound_bubble(img, t, right_t, "RIGHT", x + 110, y - 60, ORANGE, line_t(th, 3) - 0.2 - right_t, 50)
    pt = wt1(th, 2, "pair")
    if pt <= t < line_t(th, 3) - 0.1:
        hearts_up(img, t, pt, PIP_X, 860, 1.2, 4, 2)
        burst2(img, t, pt, "A PAIR!", 520, 1010, GREEN, line_t(th, 3) - 0.1 - pt, 84, DEEP)
    burst2(img, t, wt1(th, 0, "cold"), "BRRR!", 460, 1010, ICE, 1.0, 90, DEEP)
    burst2(img, t, put_on, "WARM!", 470, 1010, (255, 110, 110), 1.0, 90, DEEP)
    for s in (0, 1): fly_mitten(img, t, s, origin[s])
    count_badges(img, t)
    burst2(img, t, wt1(th, 3, "air"), "WHEE!", 520, 1010, ICE, 0.9, 80, DEEP)
    draw_label(img, t, th)

def bunny_enter_x(t, th):
    q = _sm(prog(t, verse_t(th) + 0.1, 0.8))
    return 1250 + (BUN_X - 1250) * q

def scene_blue(img, t):
    th = "blue"
    draw_line_mittens(img, t)
    bx = bunny_enter_x(t, th)
    put_on = wt1(th, 0, "mittens"); L2, L3 = launches()[2], launches()[3]
    hops = [verse_t(th) + 0.2 + k * 0.4 for k in range(2)] + [wt1(th, 0, "bunny's")] + [wt1(th, 3, w) for w in ("one", "two", "three", "four")]
    hb = hop_arc(t, hops, 0.38, 40)
    arms = "up" if (put_on <= t < L3 + 0.1) or t >= line_t(th, 3) else "down"
    draw_bunny(img, t, bx, 1238, BUN_S, arms, hb)
    paws = bunny_paws(arms, bx, 1238, BUN_S, hb)
    pop = min(1.0, pop_in(t, put_on, 0.35)) if t >= put_on else 0
    for i, (x, y, a, k) in enumerate(paws):
        if (i == 0 and t >= L2) or (i == 1 and t >= L3): continue
        draw_mitten(img, "blue", x, y, a, k, i == 1, pop)
    ring_hl(img, t, wt1(th, 1, "this") - 0.05, wt1(th, 1, "stripes", 1), paws[0][0], paws[0][1], 52, BLUE)
    ring_hl(img, t, wt1(th, 1, "there") - 0.05, line_e(th, 1) + 0.4, paws[1][0], paws[1][1], 52, BLUE)
    draw_pip(img, t, PIP_X, 1235, PIP_S, bob_amp=12, flip_override=(60 if t < line_t(th, 3) else 120), lean=5,
             joy=t >= line_t(th, 3), lift=hop_arc(t, [land_t(3)], 0.45, 40))
    up = bunny_paws("up", BUN_X, 1238, BUN_S, 0)
    for s, pz in ((2, up[0]), (3, up[1])): fly_mitten(img, t, s, pz)
    burst2(img, t, put_on, "STRIPY!", 760, 1010, BLUE, 1.0, 80, WHITE)
    burst2(img, t, wt1(th, 2, "hang"), "CLIP!", 540, 1010, ORANGE, 0.7, 76, DEEP)
    burst2(img, t, wt1(th, 2, "beside"), "CLIP!", 540, 1010, ORANGE, 0.7, 76, DEEP)
    count_badges(img, t)
    burst2(img, t, wt1(th, 3, "thread") + 0.1, "4 MITTENS!", 540, 1010, YEL, 1.1, 78, DEEP)
    draw_label(img, t, th)

def scene_green(img, t):
    th = "green"
    draw_line_mittens(img, t)
    # heat waves above the radiator
    d = ImageDraw.Draw(img)
    for k in range(3):
        x = 480 + k * 60
        pts = [(x + 10 * math.sin(y / 18 + t * 4 + k), y) for y in range(900, 975, 5)]
        d.line(pts, fill=(255, 190, 150), width=5)
    cin = wt1(th, 0, "chick") - 0.45
    q = _sm(prog(t, cin, 0.7))
    cx = 1200 + (CHK_X - 1200) * q
    cy_lift = 220 * (1 - q) + hop_arc(t, [wt1(th, 1, "spotty"), wt1(th, 1, "dotty")] + [wt1(th, 3, w) for w in ("two", "four", "six")], 0.38, 34)
    put_on = wt1(th, 0, "mittens"); L4, L5 = launches()[4], launches()[5]
    wing = (q < 1) or (put_on <= t < L5 + 0.1) or int(t * 6) % 2 == 0 and t >= line_t(th, 3)
    hb = hop_arc(t, [wt1(th, 3, w) for w in ("two", "four", "six")], 0.4, 34)
    draw_bunny(img, t, BUN_X - 20, 1238, BUN_S, "up" if t >= line_t(th, 3) and int(t * 6) % 2 == 1 else "down", hb)
    draw_chick(img, t, cx, 1236, CHK_S, wing, cy_lift)
    wings = chick_wings(wing, cx, 1236, CHK_S, cy_lift)
    pop = min(1.0, pop_in(t, put_on, 0.35)) if t >= put_on else 0
    for i, (x, y, a, k) in enumerate(wings):
        if (i == 0 and t >= L4) or (i == 1 and t >= L5): continue
        draw_mitten(img, "green", x, y, a, k, i == 1, pop)
    ring_hl(img, t, wt1(th, 1, "spotty") - 0.05, wt1(th, 1, "dotty"), wings[0][0], wings[0][1], 40, GREEN)
    ring_hl(img, t, wt1(th, 1, "dotty") - 0.05, line_e(th, 1) + 0.4, wings[1][0], wings[1][1], 40, GREEN)
    burst2(img, t, put_on, "TINY!", 760, 1010, PINK, 1.0, 84, DEEP)
    burst2(img, t, wt1(th, 1, "clean"), "SPARKLY!", 760, 1010, ICE, 0.9, 72, DEEP)
    twinkles(img, t, wt1(th, 1, "clean"), (820, 1000, 1020, 1200), 8, 1.0, 4)
    draw_pip(img, t, PIP_X, 1235, PIP_S, bob_amp=12, flip_override=(60 if t < line_t(th, 3) else pip_wave_flip(t)), lean=5,
             joy=t >= line_t(th, 3), lift=hop_arc(t, [land_t(5)], 0.45, 40))
    w0 = chick_wings(True, CHK_X, 1236, CHK_S, 0)
    for s, pz in ((4, w0[0]), (5, w0[1])): fly_mitten(img, t, s, pz)
    count_badges(img, t)
    burst2(img, t, wt1(th, 3, "fine"), "3 PAIRS!", 540, 1010, YEL, 1.1, 82, DEEP)
    draw_label(img, t, th)

UNDER = [("yellow", 385, 0), ("purple", 690, 1), ("purple", 470, 2), ("yellow", 610, 3)]   # (kind, x, peek order)
MATCH_X = {6: 330, 7: 430, 8: 610, 9: 710}
def under_t(i):
    th = "yp"
    return [wt1(th, 0, "yellow"), wt1(th, 0, "purple"), wt1(th, 1, "underneath"), wt1(th, 1, "chairs")][i]

def scene_yp(img, t):
    th = "yp"
    draw_line_mittens(img, t)
    tm = wt1(th, 2, "match")
    # which floor mitten becomes which slot
    dest = {0: 6, 3: 7, 2: 8, 1: 9}
    for i, (kind, x, order) in enumerate(UNDER):
        st = under_t(i)
        if t < st: continue
        slot = dest[i]
        if t >= launches()[slot]: continue
        y0 = 1205
        wig = 8 * math.sin(t * 9 + i) if t < tm else 0
        p = min(1.0, pop_in(t, st, 0.35))
        mq = _sm(prog(t, tm, 0.6))
        x1, y1 = MATCH_X[slot], 1000
        xx = x + (x1 - x) * mq; yy = y0 + (y1 - y0) * mq - 120 * math.sin(math.pi * mq)
        ang = (90 if i % 2 == 0 else -90) * (1 - mq) + wig
        draw_mitten(img, kind, xx, yy, ang, 0.5, slot % 2 == 1, p)
        if t < tm:
            twinkles(img, t, st, (x - 50, 1150, x + 50, 1240), 4, 0.8, i + 3)
    if tm <= t < tm + 1.2:
        d = ImageDraw.Draw(img)
        for a, b, col in ((6, 7, YEL), (8, 9, LAV)):
            if t < launches()[a]:
                xa, xb = MATCH_X[a], MATCH_X[b]
                d.arc([xa - 10, 900, xb + 10, 1080], 200, 340, fill=col, width=8)
        burst2(img, t, tm + 0.3, "MATCH!", 540, 1010, GREEN, 0.9, 84, DEEP)
    # chick sits on the red chair, Bunny on the right
    hb = hop_arc(t, [wt1(th, 3, w) for w in ("two", "four", "six", "eight", "ten")], 0.38, 30)
    draw_bunny(img, t, 880, 1238, BUN_S, "up" if t >= wt1(th, 3, "oh") and int(t * 6) % 2 == 0 else "down", hb)
    draw_chick(img, t, CHAIR_X[1], CHAIR_SEAT - 10, 0.45, t >= wt1(th, 3, "oh") and int(t * 6) % 2 == 1, hb * 0.6)
    look = line_t(th, 1) - 0.2 <= t < tm
    draw_pip(img, t, PIP_X, 1235, PIP_S, bob_amp=12, flip_override=(60 if t < wt1(th, 3, "oh") else 150), lean=(14 if look else 4),
             joy=t >= wt1(th, 3, "oh"), lift=hop_arc(t, [land_t(9), wt1(th, 3, "oh")], 0.45, 50))
    for i in range(4):
        st = under_t(i); kind, x, _ = UNDER[i]
        sound_bubble(img, t, st, "!", x, 1080, MIT[kind][0], 0.7, 60)
    if line_t(th, 0) <= t < under_t(0):
        burst2(img, t, line_t(th, 0), "?", 540, 1000, DEEP, 0.6, 100, WHITE)
    for s in (6, 7, 8, 9): fly_mitten(img, t, s, (MATCH_X[s], 1000, 0, 0.5))
    count_badges(img, t)
    oh = wt1(th, 3, "oh")
    burst2(img, t, oh, "10 MITTENS!", 540, 1010, YEL, 1.3, 86, DEEP)
    confetti(img, t, oh, 2.0, 34, 5, 420)
    draw_label(img, t, th)

def outro_t(): return 18 * BAR

def scene_outro(img, t):
    end_t = 20 * BAR
    d = ImageDraw.Draw(img)
    # fairy lights along the rope
    for k in range(18):
        x = HOOK_L + 30 + k * 53; y = rope_y(x) + 14
        on = (int(t * 4) + k) % 3 != 0 or t >= wt1("outro", 0, "bright")
        col = CONF_COLS[k % len(CONF_COLS)]
        if on: glow(img, x, y, 22, col, 120, 3)
        d = ImageDraw.Draw(img)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col if on else darker(col, 60))
    draw_line_mittens(img, t)
    hold = wt1("outro", 1, "hold")
    hb = hop_arc(t, [wt1("outro", 0, "ten"), hold, end_t], 0.4, 34)
    cheer = t >= hold
    draw_bunny(img, t, BUN_X, 1238, BUN_S, "hold" if hold - 0.1 <= t < end_t else ("up" if t >= end_t and int(t * 6) % 2 == 0 else "down"), hb)
    draw_chick(img, t, CHK_X, 1236, CHK_S, t >= end_t and int(t * 6) % 2 == 1, hb * 0.8)
    if hold - 0.1 <= t < end_t:
        ret, tilt = draw_pip(img, t, PIP_X, 1235, 0.66, bob_amp=10, pose="hug", joy=True, lift=hb)
        hearts_up(img, t, hold, PIP_X, 950, 1.6, 5, 3)
        hearts_up(img, t, hold + 0.2, BUN_X, 1000, 1.6, 4, 4)
    else:
        draw_pip(img, t, PIP_X, 1235, 0.66, flip_override=(pip_wave_flip(t) if t >= end_t else 120), joy=t >= wt1("outro", 0, "ten"), lift=hb)
    count_badges(img, t)
    burst2(img, t, wt1("outro", 0, "ten"), "10!", 540, 1010, YEL, 0.9, 110, DEEP)
    burst2(img, t, wt1("outro", 1, "count"), "2, 4, 6, 8, 10!", 540, 1010, WHITE, 1.2, 74, DEEP)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    draw_strip(img, t, None)
    if t < end_t:
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 110), "10 MITTENS!", fit_font(d, "10 MITTENS!", int(104 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "5 pairs = 10 mittens!", fit_font(d, "5 pairs = 10 mittens!", 58, 940), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"red": scene_red, "blue": scene_blue, "green": scene_green, "yp": scene_yp}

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
