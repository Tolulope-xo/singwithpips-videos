"""Sing with Pip #39 — "Arctic Animals with Pip!" — original sing-along about four Arctic animals.
Original rhyme, original tune (C major, 72 BPM, "Arctic calypso": marimba 3-3-2 comping, tresillo plucked bass,
congas + bongos, shaker 16ths, son clave, cowbell, ocarina answer licks at bar ends, ice wind-chime glissandi;
intro hook = marimba roll up + slide-whistle swoop). Verses I-V-vi-IV (C-G-Am-F); intro F-G, outro F-G-C.
Format: SING-ALONG, one Arctic animal per verse (polar bear + cub, walrus, narwhal, puffin), each line acts out a
true, simple fact (thick fur keeps warm, walrus tusks + whiskers, the narwhal's "horn" is a tooth + it breathes air,
puffins fly fast and carry fish in their beaks — counted 1, 2, 3).
NEW device: AURORA strip at the top — a northern-lights ribbon with 4 animal badges that light up in a new colour as
each friend is met ("n/4"). New characters: Polar Bear + cub, Walrus, Narwhal, Puffin (original simple designs).
Pip identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72
E = 60 / BPM / 2
BAR = 8 * E
TOTAL_BARS = 21
DUR = TOTAL_BARS * BAR
SR = 44100
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_X = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"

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
THEMES = ["bear", "walrus", "narwhal", "puffin"]
TNAME = {"bear": "POLAR BEAR", "walrus": "WALRUS", "narwhal": "NARWHAL", "puffin": "PUFFIN"}
TFACT = {"bear": "thick fur keeps it warm", "walrus": "tusks help it climb on ice",
         "narwhal": "its long horn is a tooth!", "puffin": "carries fish in its beak"}
TCOL = {"bear": (140, 235, 170), "walrus": (110, 225, 235), "narwhal": (255, 140, 210), "puffin": (190, 150, 255)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["E5", "E5", "G5", "C6", "G5", "E5", "G5"]
M2 = ["D5", "D5", "G5", "B5", "A5", "G5", "D5"]
M3 = ["C5", "E5", "A5", "C6", "B5", "A5", "E5"]
M4 = ["F5", "A5", "C6", "A5", "G5", "F5", "E5"]
MO1 = ["A5", "A5", "C6", "A5", "G5", "F5", "A5"]
MO2 = ["G5", "B5", "D6", "B5", "A5", "G5", "C6"]

VERSES = [
    ("bear", ["Po-lar bear is big and white,", "Pad-ding through the Arc-tic light,",
              "Thick white fur so warm and snug,", "Ba-by cub gets one big hug!"]),
    ("walrus", ["Wal-rus has two tusks so long,", "Whisk-ers wig-gle all day long,",
                "Flop-py flip-pers, flop, flop, flop,", "Down he slides and in, plop, plop!"]),
    ("narwhal", ["Nar-whal swims be-neath the sea,", "Twist-y tooth for all to see,",
                 "Pop-ping up to breathe the air,", "Sing-ing whis-tles ev-ery-where!"]),
    ("puffin", ["Puf-fin has a beak so bright,", "Or-ange, red, and black and white,",
                "Fly-ing fast with flap, flap, flap,", "Fish for sup-per, snap, snap, snap!"]),
]
OUTRO = ["Arc-tic friends, we love you so,", "Wave good-bye from ice and snow!"]
TITLE_WORDS = ["Arctic", "animals", "with", "Pip!"]

LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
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

SCENES = [("intro", 0, 2), ("bear", 2, 6), ("walrus", 6, 10), ("narwhal", 10, 14), ("puffin", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.5 * E for k in range(4)]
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
def nidx(th): return THEMES.index(th) + 1
def met_t(th): return line_t(th, 0)
def met_count(t): return sum(t >= met_t(th) for th in THEMES)

def outro_hits():
    return dict(arctic=wt1("outro", 0, "arctic"), friends=wt1("outro", 0, "friends"), love=wt1("outro", 0, "love"),
                so=wt1("outro", 0, "so"), wave=wt1("outro", 1, "wave"), goodbye=wt1("outro", 1, "goodbye"),
                ice=wt1("outro", 1, "ice"), snow=wt1("outro", 1, "snow"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "bear"
    ev += [(wt1(th, 0, "polar"), "pop"), (wt1(th, 0, "big"), "boom"), (wt1(th, 0, "white"), "chime")]
    ev += [(st, "pad") for st in (wt1(th, 1, "padding"), wt1(th, 1, "through"), wt1(th, 1, "the"), wt1(th, 1, "arctic"), wt1(th, 1, "light"))]
    ev += [(wt1(th, 2, "fur"), "fluff"), (wt1(th, 2, "warm"), "chime"), (wt1(th, 2, "snug"), "fluff")]
    ev += [(wt1(th, 3, "cub"), "pop"), (wt1(th, 3, "hug"), "hug")]
    th = "walrus"
    ev += [(wt1(th, 0, "walrus"), "pop"), (wt1(th, 0, "tusks"), "ting"), (wt1(th, 0, "long"), "rise")]
    ev += [(wt1(th, 1, "whiskers"), "wiggle"), (wt1(th, 1, "long"), "wiggle")]
    ev += [(st, "flop") for st in word_times(th, 2, "flop")]
    ev += [(wt1(th, 3, "slides"), "slide")] + [(st, "splash") for st in word_times(th, 3, "plop")]
    th = "narwhal"
    ev += [(wt1(th, 0, "narwhal"), "bubble"), (wt1(th, 0, "sea"), "bubble"), (wt1(th, 1, "tooth"), "ting"),
           (wt1(th, 1, "see"), "rise")]
    ev += [(wt1(th, 2, "popping"), "pop"), (wt1(th, 2, "breathe"), "spout")]
    ev += [(wt1(th, 3, "singing"), "whistle"), (wt1(th, 3, "whistles"), "whistle"), (wt1(th, 3, "everywhere"), "whistle")]
    th = "puffin"
    ev += [(wt1(th, 0, "puffin"), "pop"), (wt1(th, 0, "bright"), "chime")]
    ev += [(wt1(th, 1, c), "boing") for c in ("orange", "red", "black", "white")]
    ev += [(wt1(th, 2, "flying"), "swoop")] + [(st, "flap") for st in word_times(th, 2, "flap")]
    ev += [(st, "snap") for st in word_times(th, 3, "snap")] + [(wt1(th, 3, "fish"), "splash")]
    for th in THEMES:
        ev += [(met_t(th), "aurora")]
    oh = outro_hits()
    ev += [(oh["arctic"], "pop"), (oh["friends"], "pop"), (oh["love"], "chime"), (oh["wave"], "swoop"),
           (oh["snow"], "aurora")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(39)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def marimba(m, d=0.6):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) \
            + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
        return y * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def pbass(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 10) + 0.25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 18)
        return y * np.minimum(1, t / 0.004) * np.exp(-t * 4) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def conga(f0=190, d=0.3, slap=False):
        t = T(d); fr = f0 * (1 + 0.25 * np.exp(-t * 40))
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * (14 if not slap else 26))
        if slap: y = y + np.random.default_rng(4).standard_normal(len(t)) * np.exp(-t * 70) * 0.5
        return y
    @functools.lru_cache(None)
    def shaker(seed=1):
        t = T(0.09); x = np.random.default_rng(seed).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.minimum(1, t / 0.015) * np.exp(-t * 45)
    @functools.lru_cache(None)
    def clave():
        t = T(0.1); return np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 60)
    @functools.lru_cache(None)
    def cowbell():
        t = T(0.3); return (np.sign(np.sin(2 * np.pi * 560 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 845 * t)) * 0.5) * np.exp(-t * 14) * 0.6
    @functools.lru_cache(None)
    def ocarina(m, d):
        t = T(d); f = midi_f(m)
        vib = 1 + 0.005 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.3)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        br = np.convolve(np.random.default_rng(m).standard_normal(len(t)), np.ones(8) / 8, "same")
        y = np.sin(ph) + 0.08 * np.sin(2 * ph) + 0.06 * br
        return y * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 50 + 80 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 12)) * np.exp(-t * 3.5) * np.minimum(1, t * 800)
    def noise(d, smooth_n=1, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return np.convolve(x, np.ones(smooth_n) / smooth_n, "same") if smooth_n > 1 else x
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5, sm=10):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(sm) / sm, "same") * 3
        return x * np.sin(np.pi * t / d) ** 2 * 0.35
    def slidew(f0, f1, d):
        t = T(d); fr = f0 * (f1 / f0) ** (t / d)
        vib = 1 + 0.01 * np.sin(2 * np.pi * 6 * t)
        return np.sin(2 * np.pi * np.cumsum(fr * vib) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.05, 0, 1)
    def splash():
        t = T(0.6); x = noise(0.6, 4, 21)
        return x * np.exp(-t * 7) * 0.6
    def chimes(st, g=0.04, n_=7, up=True):
        notes = [84, 86, 88, 91, 93, 96, 98]
        if not up: notes = notes[::-1]
        for j in range(n_): add(bell(notes[j % 7], 1.2), st + j * 0.06, g)

    CH = {"C": (60, 64, 67), "G": (59, 62, 67), "Am": (57, 60, 64), "F": (57, 60, 65)}
    RT = {"C": 36, "G": 43, "Am": 45, "F": 41}
    S16 = E / 2
    prog_ = ["F", "G"] + ["C", "G", "Am", "F"] * 4 + ["F", "G", "C"]
    MAR = [0, 3, 6, 8, 10, 11, 13, 14]                # 3-3-2 + answer, in 16ths
    CONGA = [(2, 190, False), (6, 190, True), (7, 150, False), (10, 190, False), (14, 190, True), (15, 150, False)]
    CLAVE = [0, 3, 6, 10, 12]                          # 3-2 son clave (16ths)
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            for j, p in enumerate(MAR):
                tone = [cm[0], cm[2], cm[1] + 12, cm[0] + 12, cm[2], cm[1] + 12, cm[2] + 12, cm[1]][j]
                add(marimba(tone, 0.5), t0 + p * S16, 0.07 if j % 2 == 0 else 0.055)
                add(marimba(tone - 12, 0.5), t0 + p * S16, 0.03)
            for p, iv in ((0, 0), (6, 0), (12, 7)):
                add(pbass(rt + iv, round(S16 * 5.5, 3)), t0 + p * S16, 0.42)
            if b >= 1:
                for p, f0, sl in CONGA: add(conga(f0, 0.3, sl), t0 + p * S16, 0.16)
                for k in range(16): add(shaker(k % 3), t0 + k * S16, 0.05 if k % 2 else 0.03)
                for p in CLAVE: add(clave(), t0 + p * S16, 0.05)
                add(kick(), t0, 0.35); add(kick(), t0 + 8 * S16, 0.25)
                add(cowbell(), t0 + 4 * S16, 0.03); add(cowbell(), t0 + 12 * S16, 0.03)
            if role == 3 or b in (18, 19) or b == 1:
                # ocarina answer lick at the end of the bar
                for m, k, dd in ((cm[2] + 12, 6, 0.5), (cm[1] + 12, 6.5, 0.5), (cm[0] + 12, 7, 0.95)):
                    add(ocarina(m, round(dd * E, 3)), t0 + k * E, 0.05)
            if role == 0:
                chimes(t0 - 0.2, 0.025)
        else:
            for j, m in enumerate((48, 55, 60, 64, 67, 72, 76)): add(marimba(m, 1.0), t0 + j * 0.035, 0.08)
            add(pbass(36, 1.4), t0, 0.45); add(kick(), t0, 0.4); add(conga(190, 0.4, True), t0, 0.2)
            add(ocarina(72, 1.6), t0 + 0.05, 0.05)
            chimes(t0 + 0.1, 0.03)
    # intro hook: marimba roll up + slide-whistle swoop
    for j, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81)): add(marimba(m, 0.5), 0.02 + j * 0.06, 0.07)
    add(slidew(600, 1500, 0.55), 0.6, 0.05); add(slidew(1500, 900, 0.4), 1.15, 0.045)
    hook = [("C6", 8, 1), ("A5", 9, 1), ("C6", 10, 1.5), ("D6", 11.5, 0.5), ("B5", 12, 2), ("G5", 14, 2)]
    for m, k, dd in hook:
        add(ocarina(N[m], round(dd * E * 0.95, 3)), k * E, 0.045)
    for k in range(4):
        add(glock(N["C6"] + [0, 4, 7, 12][k] + 12, 0.5), TITLE_T[k], 0.05)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["G6"], 0.8), st, 0.09); add(bell(N["C7"], 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((72, 76, 79, 84)): add(glock(m + 12, 0.6), st + j * 0.08, 0.08)
        elif kind == "aurora": chimes(st, 0.035)
        elif kind == "boom": add(kick(), st, 0.5); add(bloop(220, 90, 0.25), st, 0.2)
        elif kind == "pad": add(conga(110, 0.25), st, 0.25)
        elif kind == "fluff": add(whoosh(0.35, 14), st, 0.12)
        elif kind == "hug":
            for j in range(5): add(bell(N["C6"] + [0, 4, 7, 12, 16][j], 0.6), st + j * 0.05, 0.05)
        elif kind == "ting": add(bell(N["E7"], 0.5), st, 0.08)
        elif kind == "wiggle":
            for j in range(4): add(bloop(700 + 200 * (j % 2), 900 + 200 * (j % 2), 0.07), st + j * 0.07, 0.08)
        elif kind == "flop": add(conga(140, 0.2, True), st, 0.3); add(noise(0.1, 3, 5) * np.exp(-T(0.1) * 40), st, 0.15)
        elif kind == "slide": add(slidew(900, 300, 0.6), st, 0.05)
        elif kind == "splash": add(splash(), st, 0.25); add(bloop(600, 200, 0.15), st, 0.12)
        elif kind == "bubble":
            for j in range(3): add(bloop(400 + 150 * j, 900 + 150 * j, 0.08), st + j * 0.1, 0.09)
        elif kind == "spout": add(whoosh(0.7, 4), st, 0.18)
        elif kind == "whistle": add(slidew(1200, 1900, 0.18), st, 0.035); add(slidew(1900, 1400, 0.15), st + 0.2, 0.03)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "swoop": add(whoosh(0.6, 6), st, 0.14)
        elif kind == "flap": add(whoosh(0.18, 3), st, 0.14)
        elif kind == "snap": add(clave(), st, 0.2); add(bloop(900, 1500, 0.08), st + 0.05, 0.08)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                d = E * (2 if k == 6 else 1)
                t = T(d * 0.95); f = midi_f(N[m])
                add(np.sin(2 * np.pi * f * t) * env_ad(t, d * 0.95, 0.02, 0.05), L["syl"][k], 0.08)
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





# ---------------------------------------------------------------- Arctic friends (original simple designs)
BEAR, BEAR_O, BEAR_S = (250, 248, 242), (160, 178, 210), (220, 228, 242)
WAL, WAL_D, WAL_L, WAL_O = (192, 132, 102), (155, 100, 74), (228, 180, 146), (118, 78, 58)
NAR, NAR_D, NAR_O = (150, 172, 202), (112, 132, 168), (80, 96, 132)
PUF_B = (38, 38, 54)
IVORY = (255, 250, 232)

def _k(f, w, h, k):
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def rot_pts(base, px, py, ang_deg):
    a = math.radians(ang_deg)
    return [(px + x * math.cos(a) - y * math.sin(a), py + x * math.sin(a) + y * math.cos(a)) for x, y in base]

def eyes(d, s, xs, y0, y1, blink, joy, col=INK):
    for ex in xs:
        if blink or joy:
            d.arc([(ex - 18) * s, (y0 + 4) * s, (ex + 18) * s, (y1 + 4) * s], 200, 340, fill=col, width=6 * s)
        else:
            ell(d, s, (ex - 15, y0, ex + 15, y1), fill=col)
            ell(d, s, (ex - 3, y0 + 5, ex + 8, y0 + 15), fill=WHITE)

@functools.lru_cache(None)
def bear_img(arms="down", mouth=False, blink=False, joy=False, k=1.0):
    w, h = 420, 470
    def f(d, s):
        cx = 210; o = dict(outline=BEAR_O, width=5)
        if arms in ("up", "wave"):
            for side in ((-1, 1) if arms == "up" else (1,)):
                ell(d, s, (cx + side * 150 - 38, 120, cx + side * 150 + 38, 275), fill=BEAR, **o)
        for side in (-1, 1):
            ell(d, s, (cx + side * 80 - 45, 395, cx + side * 80 + 45, 462), fill=BEAR, **o)
            ell(d, s, (cx + side * 80 - 20, 425, cx + side * 80 + 20, 452), fill=(200, 190, 205))
        ell(d, s, (cx - 150, 170, cx + 150, 445), fill=BEAR, **o)
        ell(d, s, (cx - 95, 245, cx + 95, 425), fill=(255, 255, 253))
        if arms == "down":
            for side in (-1, 1): ell(d, s, (cx + side * 140 - 36, 240, cx + side * 140 + 36, 390), fill=BEAR, **o)
        if arms == "wave":
            ell(d, s, (cx - 140 - 36, 240, cx - 140 + 36, 390), fill=BEAR, **o)
        if arms == "hug":
            ell(d, s, (cx - 150, 262, cx + 30, 334), fill=BEAR, **o)
            ell(d, s, (cx - 30, 292, cx + 150, 362), fill=BEAR, **o)
        for side in (-1, 1):
            ell(d, s, (cx + side * 80 - 36, 18, cx + side * 80 + 36, 90), fill=BEAR, **o)
            ell(d, s, (cx + side * 80 - 18, 36, cx + side * 80 + 18, 72), fill=(232, 212, 225))
        ell(d, s, (cx - 115, 38, cx + 115, 238), fill=BEAR, **o)
        ell(d, s, (cx - 58, 128, cx + 58, 216), fill=(255, 255, 251), outline=BEAR_S, width=3)
        eyes(d, s, (cx - 52, cx + 52), 92, 124, blink, joy)
        for side in (-1, 1): ell(d, s, (cx + side * 82 - 17, 150, cx + side * 82 + 17, 170), fill=(255, 178, 192))
        ell(d, s, (cx - 25, 124, cx + 25, 154), fill=INK)
        ell(d, s, (cx - 12, 129, cx + 1, 137), fill=(150, 140, 170))
        if mouth:
            ell(d, s, (cx - 20, 164, cx + 20, 206), fill=(170, 40, 60))
            ell(d, s, (cx - 12, 186, cx + 12, 205), fill=(255, 120, 140))
        else:
            line(d, s, [(cx, 152), (cx, 168)], INK, 4)
            d.arc([(cx - 22) * s, 156 * s, cx * s, 180 * s], 10, 170, fill=INK, width=4 * s)
            d.arc([cx * s, 156 * s, (cx + 22) * s, 180 * s], 10, 170, fill=INK, width=4 * s)
    return _k(f, w, h, k)

@functools.lru_cache(None)
def walrus_img(flop=0.0, wig=0, tusk=1.0, blink=False, joy=False, k=1.0):
    w, h = 440, 400
    def f(d, s):
        cx = 220; o = dict(outline=WAL_O, width=5)
        for side in (-1, 1):
            ell(d, s, (cx + side * 115 - 58, 345, cx + side * 115 + 58, 392), fill=WAL_D, **o)
            pts = rot_pts([(-48 * math.cos(a) * side, 28 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28)],
                          cx + side * 168, 300 - 55 * flop, -side * 38 * flop)
            poly(d, s, pts, fill=WAL_D, outline=WAL_O)
        ell(d, s, (cx - 175, 130, cx + 175, 385), fill=WAL, **o)
        ell(d, s, (cx - 110, 225, cx + 110, 380), fill=(208, 152, 120))
        for j in range(3):
            d.arc([(cx - 120 + j * 10) * s, (250 + j * 30) * s, (cx - 60 + j * 10) * s, (280 + j * 30) * s], 200, 330, fill=WAL_O, width=3 * s)
            d.arc([(cx + 60 - j * 10) * s, (250 + j * 30) * s, (cx + 120 - j * 10) * s, (280 + j * 30) * s], 210, 340, fill=WAL_O, width=3 * s)
        ell(d, s, (cx - 118, 25, cx + 118, 232), fill=WAL, **o)
        eyes(d, s, (cx - 50, cx + 50), 66, 94, blink, joy)
        # tusks
        L = 128 * tusk
        for side in (-1, 1):
            poly(d, s, [(cx + side * 38, 182), (cx + side * 14, 182), (cx + side * 30, 182 + L)], fill=IVORY, outline=(200, 190, 160))
        for side in (-1, 1):
            for j in range(4):
                x0 = cx + side * (62 + 4 * j); y0 = 140 + 12 * j
                dy = wig * 7 * (1 if j % 2 else -1)
                line(d, s, [(x0, y0), (x0 + side * 72, y0 - 10 + j * 8 + dy)], (90, 60, 45), 3)
        ell(d, s, (cx - 84, 116, cx + 4, 198), fill=WAL_L, outline=WAL_O, width=3)
        ell(d, s, (cx - 4, 116, cx + 84, 198), fill=WAL_L, outline=WAL_O, width=3)
        for side in (-1, 1):
            for j in range(6):
                xx = cx + side * (22 + 14 * (j % 3)); yy = 140 + 18 * (j // 3)
                ell(d, s, (xx - 3, yy - 3, xx + 3, yy + 3), fill=WAL_O)
        ell(d, s, (cx - 22, 106, cx + 22, 132), fill=(110, 66, 58))
        ell(d, s, (cx - 10, 110, cx + 0, 117), fill=(160, 120, 110))
        for side in (-1, 1): ell(d, s, (cx + side * 92 - 14, 96, cx + side * 92 + 14, 112), fill=(255, 160, 160))
    return _k(f, w, h, k)

@functools.lru_cache(None)
def narwhal_img(blink=False, joy=False, k=1.0):
    """faces LEFT; tusk tip at (0, 118)"""
    w, h = 600, 270
    def f(d, s):
        for (y0, y1) in ((62, 136), (134, 208)):
            ell(d, s, (492, y0, 592, y1), fill=NAR_D, outline=NAR_O, width=4)
        poly(d, s, [(400, 82), (525, 118), (525, 152), (400, 200)], fill=NAR, outline=NAR_O)
        ell(d, s, (128, 48, 472, 222), fill=NAR, outline=NAR_O, width=4)
        ell(d, s, (165, 132, 440, 214), fill=(230, 238, 246))
        rng = random.Random(9)
        for j in range(16):
            x = rng.uniform(250, 440); y = rng.uniform(66, 118) + (x - 250) * 0.1
            r = rng.uniform(5, 9)
            ell(d, s, (x - r, y - r * 0.7, x + r, y + r * 0.7), fill=NAR_D)
        ell(d, s, (255, 168, 330, 212), fill=NAR_D, outline=NAR_O, width=3)
        ell(d, s, (296, 52, 318, 61), fill=NAR_O)
        eyes(d, s, (212,), 96, 126, blink, joy)
        ell(d, s, (224, 130, 254, 146), fill=(255, 170, 190))
        d.arc([158 * s, 122 * s, 206 * s, 152 * s], 20, 150, fill=INK, width=4 * s)
        # spiral tusk (a long tooth)
        poly(d, s, [(156, 106), (0, 118), (156, 130)], fill=IVORY, outline=(200, 190, 160))
        for x in range(14, 150, 13):
            hw = 12 * x / 156
            line(d, s, [(x, 118 - hw), (x + 7, 118 + hw)], (205, 192, 160), 2)
    return _k(f, w, h, k)

@functools.lru_cache(None)
def puffin_img(wing=0, beak_open=False, fish=0, blink=False, joy=False, k=1.0):
    w, h = 280, 380
    def f(d, s):
        cx = 140
        for side in (-1, 1):
            ell(d, s, (cx + side * 37 - 26, 344, cx + side * 37 + 26, 374), fill=(255, 140, 40))
        for side in (-1, 1):
            base = [(0, 0), (side * 28, 8), (side * 40, 128), (side * 12, 142), (side * -6, 40)]
            pts = rot_pts(base, cx + side * 72, 168, -side * (8 + wing))
            poly(d, s, pts, fill=PUF_B)
        ell(d, s, (cx - 82, 100, cx + 82, 356), fill=PUF_B)
        ell(d, s, (cx - 60, 162, cx + 60, 350), fill=WHITE)
        ell(d, s, (cx - 78, 14, cx + 78, 172), fill=PUF_B)
        ell(d, s, (cx - 64, 34, cx + 64, 152), fill=(244, 244, 248))
        for side in (-1, 1):
            ex = cx + side * 32
            poly(d, s, [(ex - 14 * side, 58), (ex + 10 * side, 54), (ex, 68)], fill=(125, 125, 140))
        for ex in (cx - 32, cx + 32):
            if not (blink or joy): ell(d, s, (ex - 17, 65, ex + 17, 97), fill=(255, 140, 90))
        eyes(d, s, (cx - 32, cx + 32), 68, 94, blink, joy)
        for side in (-1, 1): ell(d, s, (cx + side * 56 - 12, 112, cx + side * 56 + 12, 126), fill=(255, 160, 170))
        poly(d, s, [(cx - 44, 96), (cx + 44, 96), (cx + 40, 112), (cx - 40, 112)], fill=(110, 122, 145))
        poly(d, s, [(cx - 41, 111), (cx + 41, 111), (cx, 200)], fill=(255, 132, 40))
        poly(d, s, [(cx - 20, 156), (cx + 20, 156), (cx, 200)], fill=(235, 58, 50))
        line(d, s, [(cx - 36, 117), (cx + 36, 117)], (255, 215, 60), 6)
        line(d, s, [(cx - 25, 138), (cx + 25, 138)], (255, 215, 60), 4)
        if beak_open:
            poly(d, s, [(cx - 22, 138), (cx + 22, 138), (cx, 152)], fill=(120, 30, 40))
        for j in range(fish):
            fx = cx + [-44, 44, 0][j]; fy = 188 + [0, 4, 18][j]
            sd = -1 if j == 0 else 1
            poly(d, s, [(fx + sd * 24, fy), (fx + sd * 40, fy - 11), (fx + sd * 40, fy + 11)], fill=(150, 175, 205))
            ell(d, s, (fx - 28, fy - 10, fx + 28, fy + 10), fill=(195, 215, 235), outline=(120, 150, 185), width=2)
            ell(d, s, (fx - sd * 18 - 3, fy - 5, fx - sd * 18 + 3, fy + 1), fill=INK)
    return _k(f, w, h, k)

SPR = {"bear": bear_img, "walrus": walrus_img, "narwhal": narwhal_img, "puffin": puffin_img}

@functools.lru_cache(maxsize=512)
def scaled(name, args, sc):
    spr = SPR[name](*args)
    return spr if sc == 1.0 else spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def put(img, name, args, x, base, sc, ang=0.0, shadow_w=0, ground=None):
    spr = scaled(name, args, round(sc, 3))
    if shadow_w: shadow(img, x, ground if ground is not None else base, shadow_w * sc)
    if abs(ang) > 0.2:
        r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
        comp(img, r, x - r.width / 2, base - spr.height / 2 - r.height / 2)
    else:
        comp(img, spr, x - spr.width / 2, base - spr.height)
    return spr.width, spr.height

def put_water(img, name, args, x, base, sc, wl, ang=0.0, under=0.38, tint=(40, 95, 150)):
    """paste with everything below the waterline wl seen faintly through the water"""
    spr = scaled(name, args, round(sc, 3))
    if abs(ang) > 0.2: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    x0 = int(x - spr.width / 2); y0 = int(base - (scaled(name, args, round(sc, 3)).height / 2) - spr.height / 2)
    a = np.array(spr).astype(np.float32)
    cut = int(min(max(wl - y0, 0), spr.height))
    if cut < spr.height:
        a[cut:, :, :3] = a[cut:, :, :3] * 0.5 + np.array(tint) * 0.5
        a[cut:, :, 3] *= under
    comp(img, Image.fromarray(a.astype(np.uint8), "RGBA"), x0, y0)
    return x0, y0, spr.width, spr.height

def small_fish(d, x, y, s=1.0, face=-1, col=(195, 215, 235)):
    d.polygon([(x - face * 22 * s, y), (x - face * 38 * s, y - 12 * s), (x - face * 38 * s, y + 12 * s)], fill=(150, 175, 205))
    d.ellipse([x - 28 * s, y - 11 * s, x + 28 * s, y + 11 * s], fill=col, outline=(120, 150, 185), width=2)
    d.ellipse([x + face * 16 * s - 3 * s, y - 6 * s, x + face * 16 * s + 3 * s, y], fill=INK)

def note_glyph(d, x, y, s, col):
    d.ellipse([x - 13 * s, y - 9 * s, x + 13 * s, y + 9 * s], fill=col, outline=DEEP, width=3)
    d.line([(x + 11 * s, y), (x + 11 * s, y - 48 * s)], fill=DEEP, width=int(5 * s))
    d.polygon([(x + 11 * s, y - 48 * s), (x + 30 * s, y - 34 * s), (x + 11 * s, y - 32 * s)], fill=DEEP)

def burst2(img, t, t0, txt, x, y, col, dur=0.7, size=78, stroke=(255, 255, 255)):
    if not (t0 <= t < t0 + dur): return
    y = max(y, 400 + size * 0.5)
    q = (t - t0) / dur
    sc = ease_back(min(1, q / 0.35))
    d = ImageDraw.Draw(img); f = font(max(10, int(size * sc)), True)
    tw = d.textlength(txt, font=f)
    x = min(max(x, tw / 2 + 30), W - tw / 2 - 50)
    outlined(d, (x, y - 30 * q), txt, f, col, stroke=stroke, sw=8, anchor="mm")

def splash_fx(img, t, t0, x, y, dur=0.9, n=12, seed=3):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); q = (t - t0) / dur; rng = random.Random(seed)
    for j in range(n):
        a = math.radians(rng.uniform(-160, -20)); v = rng.uniform(180, 380)
        px = x + math.cos(a) * v * q; py = y + math.sin(a) * v * q + 600 * q * q
        r = rng.uniform(7, 13) * (1 - 0.5 * q)
        if py < y + 10: d.ellipse([px - r, py - r, px + r, py + r], fill=(215, 240, 255))
    for j in range(2):
        rr = 60 + 160 * q + 60 * j
        d.ellipse([x - rr, y - rr * 0.22, x + rr, y + rr * 0.22], outline=(220, 240, 255), width=max(1, int(6 * (1 - q))))

# ---------------------------------------------------------------- aurora (northern lights)
AUR_COLS = [(90, 255, 170), (80, 220, 255), (255, 120, 220), (180, 130, 255)]
def aurora(img, t, amt=1.0, y0=120, y1=900, ncol=4, seed=0):
    if amt <= 0.01: return
    sw, sh = W // 4, (y1 - y0) // 4
    X = np.arange(sw)[None, :] * 4.0; Y = np.arange(sh)[:, None] * 4.0 + y0
    rgb = np.zeros((sh, sw, 3)); al = np.zeros((sh, sw))
    for k in range(ncol):
        c = np.array(AUR_COLS[(k + seed) % 4], float)
        base = y0 + (y1 - y0) * (0.42 + 0.13 * k)
        cy = base + 70 * np.sin(X * 0.004 + t * 0.6 + k * 1.7) + 35 * np.sin(X * 0.011 - t * 0.9 + k)
        dy = Y - cy
        streak = 0.55 + 0.45 * np.sin(X * 0.045 + t * 1.3 + k * 2.1) * np.sin(X * 0.013 - t * 0.4)
        a = np.where(dy < 0, np.exp(dy / 170.0) * streak, np.exp(-(dy / 34.0) ** 2))
        a = a * (0.55 if k else 0.7)
        rgb += c[None, None, :] * a[..., None]; al += a
    al2 = np.clip(al, 0, 1) * amt * 0.75 * np.clip((Y - y0) / 160.0, 0, 1)
    col = rgb / np.maximum(al[..., None], 1e-3)
    arr = np.dstack([np.clip(col, 0, 255), al2 * 255]).astype(np.uint8)
    lay = Image.fromarray(arr, "RGBA").resize((W, y1 - y0), Image.BILINEAR)
    comp(img, lay, 0, y0)

# ---------------------------------------------------------------- backgrounds
GROUND = 1200
WL_WAL = 1235
WL_NAR = 1010

def ice_hills(d, y, seed=1, col=(236, 245, 255), shade=(205, 222, 245)):
    rng = random.Random(seed); x = -100
    while x < W + 100:
        w2 = rng.uniform(160, 300); hh = rng.uniform(90, 230)
        d.polygon([(x, y), (x + w2 / 2, y - hh), (x + w2, y)], fill=col)
        d.polygon([(x + w2 / 2, y - hh), (x + w2, y), (x + w2 * 0.62, y)], fill=shade)
        x += w2 * 0.8

def iceberg(d, x, y, s=1.0):
    pts = [(x - 120 * s, y), (x - 80 * s, y - 70 * s), (x - 30 * s, y - 90 * s), (x + 10 * s, y - 150 * s), (x + 60 * s, y - 80 * s), (x + 130 * s, y)]
    d.polygon(pts, fill=(240, 248, 255))
    d.polygon([(x + 10 * s, y - 150 * s), (x + 60 * s, y - 80 * s), (x + 130 * s, y), (x + 20 * s, y)], fill=(200, 222, 248))

def floe(d, x0, x1, top, thick=55, col=(242, 249, 255)):
    d.rounded_rectangle([x0, top - 25, x1, top + thick], 30, fill=(185, 212, 240))
    d.ellipse([x0, top - 45, x1, top + 15], fill=col)

def background(theme):
    if theme in ("intro", "outro"):
        bg = vgrad((14, 24, 70), (60, 55, 135)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        stars_field(d, 90, (0, 0, W, 880), seed=4 if theme == "intro" else 8, rmax=3.2)
        d.rectangle([0, 880, W, 1080], fill=(30, 55, 110))
        for j in range(6): d.line([(60 + j * 170, 930 + 25 * (j % 3)), (150 + j * 170, 930 + 25 * (j % 3))], fill=(70, 100, 160), width=4)
        iceberg(d, 150, 900, 0.8); iceberg(d, 900, 905, 1.05)
        d.rectangle([0, 1080, W, H], fill=(222, 236, 250))
        d.ellipse([-200, 1030, 700, 1130], fill=(222, 236, 250)); d.ellipse([420, 1040, 1300, 1135], fill=(222, 236, 250))
        for y in range(1150, H, 70): d.line([(0, y), (W, y)], fill=(205, 222, 242), width=3)
        return bg
    if theme == "bear":
        bg = vgrad((160, 205, 250), (238, 246, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        glow(bg, 545, 840, 240, (255, 210, 200), 120, 7)
        d = ImageDraw.Draw(bg)
        d.ellipse([495, 790, 595, 890], fill=(255, 226, 200))
        ice_hills(d, 930, 3, (240, 247, 255), (208, 224, 246))
        d.rectangle([0, 925, W, H], fill=(232, 242, 252))
        for j, y in enumerate(range(960, H, 55)):
            d.line([(0 + (j * 90) % 200, y), (W, y + 10)], fill=(214, 228, 246), width=3)
        for x, y, s in ((120, 990, 0.5), (980, 1010, 0.6)):
            d.polygon([(x - 60 * s, y), (x - 20 * s, y - 60 * s), (x + 50 * s, y - 45 * s), (x + 70 * s, y)], fill=(245, 250, 255))
            d.polygon([(x - 20 * s, y - 60 * s), (x + 50 * s, y - 45 * s), (x + 70 * s, y), (x + 10 * s, y)], fill=(210, 226, 246))
        return bg
    if theme == "walrus":
        bg = vgrad((135, 195, 245), (215, 238, 252)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 250, 560, 1.0); cloud(d, 820, 470, 0.8)
        sea = vgrad((90, 165, 205), (35, 105, 160), W, H - 760).convert("RGBA")
        bg.alpha_composite(sea, (0, 760)); d = ImageDraw.Draw(bg)
        iceberg(d, 560, 790, 0.55)
        for j in range(9):
            y = 830 + j * 45; d.line([(80 + (j * 230) % 700, y), (200 + (j * 230) % 700, y)], fill=(130, 195, 225), width=4)
        d.polygon([(0, 1060), (260, 1070), (480, 1100), (600, 1160), (650, H), (0, H)], fill=(178, 168, 158))
        rng = random.Random(5)
        for j in range(60):
            x = rng.uniform(0, 600); y = rng.uniform(1090, H)
            if x < 480 + (y - 1100) * 0.5:
                r = rng.uniform(8, 20); c = rng.choice([(150, 142, 135), (196, 188, 178), (165, 155, 150)])
                d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=c)
        # the walrus rock (lower part in the water)
        d.ellipse([600, 1100, 975, 1300], fill=(128, 134, 146))
        d.ellipse([630, 1105, 940, 1180], fill=(150, 156, 168))
        sea2 = vgrad((60, 140, 190), (35, 105, 160), W, H - WL_WAL).convert("RGBA")
        m = Image.new("L", sea2.size, 0)
        ImageDraw.Draw(m).polygon([(612, 0), (W, 0), (W, H), (650 + (H - WL_WAL) * 0.0, H - WL_WAL)], fill=255)
        bg.paste(sea2, (0, WL_WAL), m); d = ImageDraw.Draw(bg)
        d.line([(612, WL_WAL), (W, WL_WAL)], fill=(170, 220, 240), width=5)
        return bg
    if theme == "narwhal":
        bg = vgrad((255, 160, 120), (255, 220, 175)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        glow(bg, 760, 820, 260, (255, 240, 170), 140, 7); d = ImageDraw.Draw(bg)
        d.ellipse([680, 740, 840, 900], fill=(255, 236, 160))
        sea = vgrad((80, 115, 175), (20, 52, 112), W, H - 820).convert("RGBA")
        bg.alpha_composite(sea, (0, 820)); d = ImageDraw.Draw(bg)
        d.rectangle([700, 822, 820, 834], fill=(255, 200, 150))
        for x, y, w2 in ((140, 860, 160), (930, 880, 200), (520, 905, 130)):
            d.ellipse([x - w2 / 2, y - 10, x + w2 / 2, y + 12], fill=(245, 225, 215))
        for j in range(10):
            y = 870 + j * 40; x = (j * 290) % 900 + 60
            d.line([(x, y), (x + 110, y)], fill=(110, 150, 200), width=3)
        d.line([(480, WL_NAR), (W, WL_NAR)], fill=(150, 190, 230), width=3)
        floe(d, -60, 520, 1205, 70)
        return bg
    if theme == "puffin":
        bg = vgrad((115, 185, 250), (205, 232, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 260, 540, 1.1); cloud(d, 820, 620, 0.8)
        sea = vgrad((70, 150, 210), (30, 95, 165), W, H - 820).convert("RGBA")
        bg.alpha_composite(sea, (0, 820)); d = ImageDraw.Draw(bg)
        for j in range(8):
            y = 850 + j * 38; d.line([(600 + (j * 170) % 400, y), (700 + (j * 170) % 400, y)], fill=(120, 190, 230), width=3)
        top = [(0, 1125)] + [(x, 1135 + 12 * math.sin(x * 0.02)) for x in range(0, 880, 40)] + [(880, 1145)]
        d.polygon(top + [(930, H), (0, H)], fill=(150, 120, 95))
        d.polygon(top + [(870, 1200), (0, 1200)], fill=(110, 190, 90))
        d.polygon([(880, 1145), (870, 1200), (930, H), (960, H)], fill=(120, 95, 75))
        flowers(d, 26, 1150, 1195, seed=6, cols=((255, 150, 200), (255, 120, 180), (255, 255, 255)))
        d.chord([540, 1150, 640, 1230], 180, 360, fill=(60, 45, 40))
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- AURORA strip (top device)
SX = [190, 360, 530, 700]
SY = 318

@functools.lru_cache(None)
def badge_icon(th, r=40):
    args = {"bear": ("down", False, False, True), "walrus": (0.0, 0, 1.0, False, True),
            "narwhal": (False, True), "puffin": (0, False, 0, False, True)}[th]
    spr = SPR[th](*args)
    box = 2 * r * (1.25 if th == "narwhal" else 0.92)
    sc = min(box / spr.width, box / spr.height)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def draw_strip(img, t, cur=None, all_lit=False):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([105, SY - 72, 975, SY + 72], 40, fill=(20, 30, 80, 150))
    for k, th in enumerate(THEMES):
        lit = all_lit or t >= met_t(th)
        x0, x1 = SX[k] - 85, SX[k] + 85
        col = TCOL[th] if lit else (90, 100, 150)
        pts_top = [(x, SY - 14 + 10 * math.sin(x * 0.03 + t * 3)) for x in range(int(x0), int(x1) + 1, 10)]
        pts_bot = [(x, y + 26) for x, y in pts_top[::-1]]
        pd.polygon(pts_top + pts_bot, fill=col + ((210 if lit else 120),))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    for k, th in enumerate(THEMES):
        lit = all_lit or t >= met_t(th)
        x = SX[k]
        p = 1.0 if all_lit else (pop_in(t, met_t(th), 0.4) if lit else 0)
        r = 48 * (1 + 0.12 * pulse(t, [met_t(th)], 0.4))
        if cur == th:
            g = 5 + 3 * math.sin(t * 8)
            d.ellipse([x - r - g, SY - r - g, x + r + g, SY + r + g], fill=YEL)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=WHITE if lit else (60, 70, 125), outline=TCOL[th] if lit else (120, 130, 180), width=6)
        if lit:
            ic = badge_icon(th)
            if p < 1: ic = ic.resize((max(1, int(ic.width * min(1.1, p))), max(1, int(ic.height * min(1.1, p)))))
            comp(img, ic, x - ic.width / 2, SY - ic.height / 2)
            d = ImageDraw.Draw(img)
        else:
            outlined(d, (x, SY + 2), "?", font(54, True), (150, 160, 210), stroke=DEEP, sw=4, anchor="mm")
    n = 4 if all_lit else met_count(t)
    outlined(d, (880, SY - 14), f"{n}/4", font(54, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    outlined(d, (880, SY + 34), "FRIENDS", font(24, True), (190, 230, 255), stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    k = nidx(th)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(118 * (0.6 + 0.4 * q)), 990)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TFACT[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 52, 980), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"polar": (150, 235, 175), "bear": (150, 235, 175), "big": (150, 235, 175), "white": (200, 235, 255),
        "padding": (150, 235, 175), "arctic": (120, 220, 255), "light": YEL, "fur": (200, 235, 255),
        "warm": (255, 170, 110), "snug": (255, 170, 110), "baby": (255, 150, 200), "cub": (255, 150, 200),
        "hug": (255, 150, 200), "walrus": (110, 225, 235), "tusks": (110, 225, 235), "long": (110, 225, 235),
        "whiskers": (255, 190, 140), "wiggle": (255, 190, 140), "floppy": (110, 225, 235), "flippers": (110, 225, 235),
        "flop": (110, 225, 235), "slides": (130, 200, 255), "plop": (130, 200, 255), "in": (130, 200, 255),
        "narwhal": (255, 150, 215), "sea": (130, 200, 255), "twisty": (255, 150, 215), "tooth": (255, 150, 215),
        "see": (255, 150, 215), "popping": (130, 200, 255), "breathe": (130, 200, 255), "air": (130, 200, 255),
        "singing": (255, 150, 215), "whistles": (255, 150, 215), "everywhere": YEL, "puffin": (200, 165, 255),
        "beak": (255, 150, 60), "bright": YEL, "orange": (255, 150, 60), "red": (255, 100, 100), "black": (170, 170, 200),
        "flying": (200, 165, 255), "fast": (200, 165, 255), "flap": (200, 165, 255), "fish": (150, 205, 255),
        "supper": (150, 205, 255), "snap": (255, 150, 60), "friends": (150, 235, 175), "love": (255, 150, 200),
        "wave": (150, 205, 255), "goodbye": (150, 205, 255), "ice": (200, 235, 255), "snow": (200, 235, 255),
        "animals": (150, 235, 175), "pip": (150, 205, 255)}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- verse scenes
PX, PG, PS = 250, 1205, 0.9

def pip_at(img, t, flip=None, joy=False, lift=0, dx=0, lean=0, ground=PG):
    return draw_pip(img, t, PX + dx, ground, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)

def blink_at(t, off=0.0): return ((t + off) % 3.3) < 0.13

def scene_bear(img, t):
    th = "bear"; d = ImageDraw.Draw(img)
    pol, big, white = wt1(th, 0, "polar"), wt1(th, 0, "big"), wt1(th, 0, "white")
    L1 = line_of(th, 1); pads = L1["wt"]
    fur, warm, snug = wt1(th, 2, "fur"), wt1(th, 2, "warm"), wt1(th, 2, "snug")
    baby, cub, hug = wt1(th, 3, "baby"), wt1(th, 3, "cub"), wt1(th, 3, "hug")
    # mama bear walks in, then pads across the ice
    pin = smooth(prog(t, verse_t(th), pol + 0.35 - verse_t(th)))
    bx = 1250 - (1250 - 830) * pin
    bx -= 110 * smooth(prog(t, pads[0] - 0.1, L1["we"][-1] - pads[0] + 0.2))
    step = 14 * pulse(t, pads, 0.3) + 10 * pulse(t, [big], 0.4)
    if t < pol + 0.35: step += 10 * abs(math.sin(t * 7))
    # footprints left behind on "padding"
    for k, st in enumerate(pads):
        if t >= st:
            q = min(1, (t - st) / 0.2)
            fx = 960 - k * 52; fy = 1222 + (14 if k % 2 else -8)
            d.ellipse([fx - 20 * q, fy - 11 * q, fx + 20 * q, fy + 11 * q], fill=(200, 214, 236))
            for j in range(3): d.ellipse([fx - 18 + j * 14 - 4, fy - 20, fx - 18 + j * 14 + 4, fy - 12], fill=(200, 214, 236)) if q >= 1 else None
    sc = 0.86 * (1 + 0.1 * pulse(t, [big], 0.5))
    hugging = hug - 0.1 <= t
    arms = "hug" if hugging else "down"
    mouth = pulse(t, [big, white, hug], 0.4) > 0.3
    joy = (snug <= t < snug + 0.8) or hugging
    if warm - 0.1 <= t < line_t(th, 3):
        a = window_amt(t, warm - 0.1, line_t(th, 3) - 0.2, 0.3)
        glow(img, bx, 1000, 300, (255, 190, 120), int(110 * a), 6)
    put(img, "bear", (arms, mouth, blink_at(t), joy), bx, 1205 - step, sc, shadow_w=290, ground=1205)
    # baby cub
    if t >= baby - 0.1:
        cp = ease_back(prog(t, baby - 0.1, 0.45))
        cx = bx + 150 - 55 * smooth(prog(t, hug - 0.3, 0.35))
        hop = 30 * pulse(t, [cub, hug], 0.4)
        put(img, "bear", ("up" if hugging else "down", cub <= t < cub + 0.4, blink_at(t, 1.1), hugging), cx,
            1222 - hop, 0.4 * min(1.1, cp), shadow_w=290, ground=1222)
    d = ImageDraw.Draw(img)
    # icy breeze on "thick white fur" (bear stays cosy)
    if line_t(th, 2) - 0.2 <= t < warm:
        q = prog(t, line_t(th, 2) - 0.2, warm - line_t(th, 2) + 0.2)
        for j in range(4):
            xx = -100 + 1300 * ((q * 1.2 + j * 0.23) % 1); yy = 620 + j * 70
            d.arc([xx - 70, yy - 18, xx + 70, yy + 18], 200, 340, fill=(255, 255, 255), width=6)
    hearts_up(img, t, hug, bx + 40, 950, 1.5, 7, 11)
    twinkles(img, t, white, (bx - 220, 760, bx + 220, 1150), 12, 1.4, 21)
    flip = None
    if pads[0] - 0.1 <= t < L1["we"][-1]: flip = 35 if int((t - pads[0]) / (2 * E)) % 2 == 0 else 5
    if hugging: flip = 120
    pip_at(img, t, flip=flip, joy=joy or (big <= t < big + 0.6), lift=20 * pulse(t, [hug], 0.45))
    burst(img, t, big, "BIG!", 760, 640, (150, 235, 175), 0.8, 110)
    burst2(img, t, white, "WHITE!", 860, 600, WHITE, 0.8, 96, stroke=DEEP)
    burst2(img, t, pads[0], "PAD, PAD!", 760, 640, WHITE, 0.9, 80, stroke=DEEP)
    burst2(img, t, fur, "FLUFFY FUR!", 640, 620, WHITE, 0.9, 82, stroke=DEEP)
    burst(img, t, warm, "WARM!", 820, 600, (255, 170, 110), 0.8, 96)
    burst(img, t, snug, "SNUG!", 820, 600, (255, 170, 110), 0.8, 96)
    burst(img, t, cub, "BABY CUB!", 760, 620, (255, 150, 200), 0.9, 90)
    burst(img, t, hug, "BIG HUG!", 700, 600, (255, 120, 170), 1.1, 104)
    draw_label(img, t, th)

def scene_walrus(img, t):
    th = "walrus"
    wal, tusks, long0 = wt1(th, 0, "walrus"), wt1(th, 0, "tusks"), wt1(th, 0, "long")
    whisk, wig_t, long1 = wt1(th, 1, "whiskers"), wt1(th, 1, "wiggle"), wt1(th, 1, "long")
    flippers = wt1(th, 2, "flippers"); flops = word_times(th, 2, "flop")
    slides, in_t = wt1(th, 3, "slides"), wt1(th, 3, "in"); plops = word_times(th, 3, "plop")
    sc0 = 0.85
    p0 = pop_in(t, wal - 0.15, 0.45)
    if p0 <= 0:
        sc = 0.0
    else:
        sc = sc0 * min(1.1, p0)
    tusk = 1.0 + 0.3 * smooth(prog(t, long0 - 0.05, 0.3)) - 0.15 * smooth(prog(t, whisk - 0.2, 0.3))
    tusk = round(tusk * 20) / 20
    wig = int(round(2 * math.sin(t * 20))) if whisk - 0.05 <= t < line_e(th, 1) + 0.2 else 0
    fl = pulse(t, [flippers] + flops, 0.38)
    fl = round(fl * 4) / 4
    hop = 22 * pulse(t, flops, 0.38)
    x, base, ang = 780, 1128 - hop, 0.0
    joy = (long0 <= t < long0 + 0.7) or (whisk <= t < line_e(th, 1))
    s_end = plops[0] if plops else in_t + 0.4
    if t >= slides - 0.15:
        p = smooth(prog(t, slides - 0.15, s_end - slides + 0.15))
        x = 780 + 120 * p; base = 1128 + 470 * p * p; ang = -28 * math.sin(math.pi * min(1, p * 1.2))
    if len(plops) > 1 and t >= plops[1] - 0.1:
        q = ease_back(prog(t, plops[1] - 0.1, 0.45))
        hh = 400 * sc0
        x = 900; ang = 0; joy = True
        base = (WL_WAL + hh + 30) - (hh + 30 - 0.47 * hh) * q + 6 * math.sin(t * 5)
    if sc > 0:
        args = (fl, wig, tusk, blink_at(t, 0.5), joy)
        if t < slides - 0.15:
            put(img, "walrus", args, x, base, sc, shadow_w=0)
        else:
            put_water(img, "walrus", args, x, base, sc, WL_WAL, ang)
    if len(plops): splash_fx(img, t, plops[0] - 0.05, 900, WL_WAL, 1.0, 14, 5)
    if len(plops) > 1: splash_fx(img, t, plops[1] - 0.05, 900, WL_WAL, 0.8, 8, 7)
    twinkles(img, t, tusks, (700, 900, 880, 1120), 8, 1.2, 31)
    flip = None
    if flippers - 0.1 <= t < line_e(th, 2) + 0.2:
        flip = 120 if pulse(t, [flippers] + flops, 0.38) > 0.3 else -15
    pip_at(img, t, flip=flip, joy=joy or t >= plops[-1] if plops else joy, lift=18 * pulse(t, flops, 0.38))
    burst(img, t, wal, "HELLO!", 760, 640, (110, 225, 235), 0.8, 90)
    burst2(img, t, tusks, "2 TUSKS!", 700, 640, IVORY, 0.9, 92, stroke=DEEP)
    burst(img, t, long0, "SO LONG!", 820, 600, (110, 225, 235), 0.8, 92)
    burst(img, t, wig_t, "WIGGLE!", 780, 620, (255, 190, 140), 0.9, 96)
    for k, st in enumerate(flops):
        burst(img, t, st, "FLOP!", [640, 820, 720][k % 3], [640, 590, 540][k % 3], (110, 225, 235), 0.6, 92)
    burst2(img, t, slides, "WHEE!", 820, 620, WHITE, 0.8, 100, stroke=DEEP)
    for k, st in enumerate(plops):
        burst(img, t, st, "PLOP!", [600, 820][k % 2], [700, 560][k % 2], (130, 200, 255), 0.4, 100)
    draw_label(img, t, th)

def scene_narwhal(img, t):
    th = "narwhal"; d = ImageDraw.Draw(img)
    nar, sea = wt1(th, 0, "narwhal"), wt1(th, 0, "sea")
    twisty, tooth, see = wt1(th, 1, "twisty"), wt1(th, 1, "tooth"), wt1(th, 1, "see")
    popping, breathe, air = wt1(th, 2, "popping"), wt1(th, 2, "breathe"), wt1(th, 2, "air")
    singing, whistles, every = wt1(th, 3, "singing"), wt1(th, 3, "whistles"), wt1(th, 3, "everywhere")
    sc = 0.95
    pin = smooth(prog(t, verse_t(th) - 0.2, sea + 0.4 - verse_t(th)))
    x = 1400 - (1400 - 730) * pin
    cy = 1150 + 12 * math.sin(t * 2.4)
    ang = 3 * math.sin(t * 3)
    up1 = window_amt(t, twisty - 0.2, see + 0.4, 0.35)
    cy -= 60 * up1; ang += 16 * up1
    up2 = smooth(prog(t, popping - 0.25, 0.5))
    cy -= (1150 - 990) * up2 * (1 - up1)
    joy = t >= tooth or (nar <= t < nar + 0.6)
    hh = 270 * sc
    # bubbles while swimming
    if t < popping:
        for j in range(7):
            q = ((t * 0.8 + j / 7) % 1)
            bx = x + 120 + 25 * math.sin(j * 3 + t * 2) + j * 18; by = cy - 30 - 160 * q
            if by > WL_NAR: d.ellipse([bx - 8, by - 8, bx + 8, by + 8], outline=(200, 230, 255), width=3)
    x0, y0, sw, sh = put_water(img, "narwhal", (blink_at(t, 0.8), joy), x, cy + hh / 2, sc, WL_NAR, ang, 0.45, (30, 80, 140))
    d = ImageDraw.Draw(img)
    if up2 > 0.5 or up1 > 0.5:
        rr = 150 + 20 * math.sin(t * 4)
        d.ellipse([x - rr, WL_NAR - 14, x + rr, WL_NAR + 14], outline=(220, 240, 255), width=4)
    # tusk sparkle
    tip_x = x - 300 * sc * math.cos(math.radians(ang)); tip_y = cy - 300 * sc * math.sin(math.radians(ang)) - 20
    twinkles(img, t, tooth, (tip_x - 40, tip_y - 80, tip_x + 160, tip_y + 40), 10, 1.4, 41)
    # blowhole spout
    bhx = x + (307 - 300) * sc; bhy = cy - (135 - 56) * sc
    if breathe - 0.05 <= t < breathe + 1.4:
        q = (t - breathe + 0.05) / 1.45
        for j in range(14):
            a = math.radians(-90 + (j - 6.5) * 6)
            v = 300 * min(1, q * 2.5)
            px = bhx + math.cos(a) * v * (0.6 + 0.4 * (j % 3) / 2); py = bhy + math.sin(a) * v * (0.6 + 0.4 * (j % 3) / 2) + 200 * q * q
            r = 12 * (1 - 0.5 * q)
            d.ellipse([px - r, py - r, px + r, py + r], fill=(225, 242, 255))
    # whistle notes
    if t >= singing - 0.1:
        for j in range(8):
            st = singing + j * 0.35
            if t < st: continue
            q = ((t - st) / 1.8)
            if q > 1: continue
            nx = x - 120 + 60 * math.sin(j * 1.7) + 70 * (j % 3) + 25 * math.sin(t * 4 + j) - 60 * q
            ny = cy - 110 - 380 * q
            note_glyph(d, nx, max(ny, 430), 1.0 + 0.3 * (j % 2), [(255, 150, 215), (255, 230, 90), (130, 220, 255)][j % 3])
    flip = None
    if popping - 0.1 <= t < air + 0.5: flip = 120
    if singing - 0.1 <= t: flip = 150 if int((t - singing) / (2 * E)) % 2 == 0 else 60
    pip_at(img, t, flip=flip, joy=joy and t >= popping, lift=16 * pulse(t, [breathe, whistles], 0.45))
    burst2(img, t, nar, "NARWHAL!", 760, 640, (255, 150, 215), 0.9, 90, stroke=WHITE)
    burst2(img, t, twisty, "TWISTY!", 780, 600, IVORY, 0.8, 92, stroke=DEEP)
    burst(img, t, tooth, "IT'S A TOOTH!", 640, 650, (255, 150, 215), 1.1, 86)
    burst(img, t, popping, "POP UP!", 760, 600, (130, 200, 255), 0.8, 96)
    burst2(img, t, breathe, "WHOOSH!", 760, 520, WHITE, 0.9, 100, stroke=DEEP)
    burst(img, t, whistles, "LA LA!", 820, 600, YEL, 0.9, 100)
    draw_label(img, t, th)

def scene_puffin(img, t):
    th = "puffin"; d = ImageDraw.Draw(img)
    puf, beak, bright = wt1(th, 0, "puffin"), wt1(th, 0, "beak"), wt1(th, 0, "bright")
    cols = [("orange", (255, 140, 40), "ORANGE!"), ("red", (232, 62, 62), "RED!"), ("black", (40, 40, 55), "BLACK!"), ("white", WHITE, "WHITE!")]
    flying, flaps = wt1(th, 2, "flying"), word_times(th, 2, "flap")
    fish_t, supper = wt1(th, 3, "fish"), wt1(th, 3, "supper"); snaps = word_times(th, 3, "snap")
    HX, HB, sc0 = 730, 1172, 0.85
    p0 = pop_in(t, puf - 0.2, 0.45)
    sc = sc0 * (1 + 0.1 * pulse(t, [beak, bright], 0.45))
    x, base, ang = HX, HB - 120 * (1 - min(1, p0)), 0.0
    wing = 0
    f0, f1 = flying - 0.15, line_e(th, 2) + 0.35
    if f0 <= t < f1:
        p = (t - f0) / (f1 - f0)
        x = HX - 150 * math.sin(2 * math.pi * p); base = HB - 440 * math.sin(math.pi * p)
        ang = -14 * math.cos(2 * math.pi * p)
        wing = int(round((70 + 50 * math.sin(t * 28)) / 10) * 10)
        if pulse(t, flaps, 0.3) > 0.4: wing = 120
    nfish = sum(t >= s for s in snaps)
    snap_open = any(s - 0.25 <= t < s for s in snaps)
    joy = (bright <= t < bright + 0.7) or t >= snaps[-1] if snaps else False
    if p0 > 0:
        if not (f0 <= t < f1): shadow(img, x, HB, 200 * sc)
        put(img, "puffin", (wing, snap_open, nfish, blink_at(t, 0.3), joy), x, base, sc * min(1.1, p0) if p0 < 1 else sc, ang)
    d = ImageDraw.Draw(img)
    # colour swatches pop on each colour word
    for k, (w, c, lab) in enumerate(cols):
        st = wt1(th, 1, w)
        q = pop_in(t, st, 0.35)
        if q > 0 and t < line_t(th, 2) - 0.1:
            sx, sy = 560 + 120 * k, 700
            r = 42 * min(1.1, q) * (1 + 0.15 * pulse(t, [st], 0.3))
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=c, outline=DEEP, width=5)
    twinkles(img, t, beak, (HX - 120, 830, HX + 120, 1020), 10, 1.4, 51)
    # fish leap from the sea into the beak on each "snap"
    tip = (HX, HB - 380 * sc0 + 196 * sc0)
    for k, st in enumerate(snaps):
        if st - 0.5 <= t < st:
            q = (t - st + 0.5) / 0.5
            fx = 1010 + (tip[0] - 1010) * q; fy = 1180 + (tip[1] - 1180) * q - 260 * 4 * q * (1 - q)
            small_fish(d, fx, fy, 1.2, -1)
    if fish_t - 0.1 <= t < snaps[0] - 0.4 if snaps else False:
        q = prog(t, fish_t - 0.1, 0.6)
        for j in range(3):
            small_fish(d, 960 + 40 * j, 1240 - 120 * math.sin(math.pi * min(1, q + j * 0.15)), 0.9, -1)
    flip = None
    if f0 <= t < f1: flip = 150 if pulse(t, flaps, 0.3) > 0.3 else 100
    pip_at(img, t, flip=flip, joy=(f0 <= t < f1) or nfish == 3, lift=18 * pulse(t, snaps, 0.4))
    burst2(img, t, puf, "PUFFIN!", 760, 640, (200, 165, 255), 0.9, 92)
    burst(img, t, bright, "SO BRIGHT!", 680, 620, YEL, 0.9, 90)
    for k, (w, c, lab) in enumerate(cols):
        burst2(img, t, wt1(th, 1, w), lab, 760, 560, c, 0.6, 90, stroke=DEEP if w == "white" else WHITE)
    burst2(img, t, flying, "WHOOSH!", 760, 560, WHITE, 0.8, 96, stroke=DEEP)
    for k, st in enumerate(flaps):
        burst(img, t, st, "FLAP!", [880, 640, 860][k % 3], [520, 520, 760][k % 3], (200, 165, 255), 0.55, 84)
    for k, st in enumerate(snaps):
        burst2(img, t, st, f"SNAP! {k + 1}", [560, 860, 700][k % 3], [600, 720, 500][k % 3], (255, 150, 60), 0.5, 92)
    draw_label(img, t, th)

ICON_SPOTS = [(700, 660), (910, 690), (700, 900), (910, 930)]
def scene_intro(img, t):
    aurora(img, t, 0.6 + 0.4 * smooth(prog(t, 0.3, 2.0)))
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    for k, (th, (x, y)) in enumerate(zip(THEMES, ICON_SPOTS)):
        q = pop_in(t, TITLE_T[k], 0.4)
        if q <= 0: continue
        yy = y + 10 * math.sin(t * 4 + k)
        r = 96 * min(1.1, q)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=WHITE, outline=TCOL[th], width=9)
        ic = badge_icon(th, 92)
        ic = ic.resize((max(1, int(ic.width * min(1.1, q))), max(1, int(ic.height * min(1.1, q)))))
        comp(img, ic, x - ic.width / 2, yy - ic.height / 2)
        d = ImageDraw.Draw(img)
    outlined(d, (540, 175), "ARCTIC", fit_font(d, "ARCTIC", int(150 * sc), 1000), (140, 235, 255), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 330), "ANIMALS!", fit_font(d, "ANIMALS!", int(160 * sc), 1000), (150, 240, 175), stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 455), "sing along with Pip", fit_font(d, "sing along with Pip", 58, 940), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    draw_pip(img, t, PX + 30, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3],
             lift=30 * pulse(t, [TITLE_T[3]], 0.45))
    twinkles(img, t, TITLE_T[1] + 0.3, (120, 700, 480, 1100), 10, 1.4, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    aurora(img, t, 0.7 + 0.3 * pulse(t, [oh["love"], oh["snow"]], 0.8), seed=1)
    d = ImageDraw.Draw(img)
    fin = t >= oh["love"]
    waving = t >= oh["wave"]
    hops = [oh["arctic"], oh["friends"], oh["love"], oh["wave"]]
    hop = 22 * pulse(t, hops, 0.45)
    # narwhal leaps in the sea behind
    lp = ((t - 18 * BAR) / 3.2) % 1
    if lp < 0.5:
        q = lp / 0.5
        put_water(img, "narwhal", (False, True), 640 - 260 * q, 1060 - 150 * math.sin(math.pi * q) + 100, 0.42, 960, -30 + 60 * q, 0.0)
    put(img, "bear", ("wave" if waving and int(t / (2 * E)) % 2 == 0 else ("up" if fin else "down"), fin, blink_at(t), fin),
        165, 1200 - hop, 0.55, shadow_w=290, ground=1200)
    put(img, "walrus", (round(pulse(t, hops, 0.45) * 4) / 4, int(round(2 * math.sin(t * 16))) if waving else 0, 1.0, blink_at(t, 1), fin),
        700, 1205 - hop * 0.7, 0.5, shadow_w=380, ground=1205)
    put(img, "puffin", (120 if waving and int(t / E) % 2 == 0 else 40 if waving else 0, False, 3, blink_at(t, 2), fin),
        905, 1200 - hop, 0.55, shadow_w=200, ground=1200)
    draw_pip(img, t, 440, 1210, 0.85, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if waving else (120 if fin else None),
             joy=fin, lift=26 * pulse(t, [oh["love"]], 0.45))
    hearts_up(img, t, oh["love"], 540, 950, 1.4, 8, 131, (255, 150, 190))
    if t >= oh["snow"] - 0.2:
        d = ImageDraw.Draw(img); rng = random.Random(77)
        for j in range(26):
            sx = rng.uniform(30, 1050) + 20 * math.sin(t * 1.5 + j); sy = 380 + ((t - oh["snow"]) * 120 + rng.uniform(0, 700)) % 760
            sparkle4(d, sx, sy, rng.uniform(6, 11), (240, 248, 255))
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "ARCTIC FRIENDS!", fit_font(d, "ARCTIC FRIENDS!", int(108 * (0.6 + 0.4 * q)), 1000), (150, 240, 175), stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, None, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"bear": scene_bear, "walrus": scene_walrus, "narwhal": scene_narwhal, "puffin": scene_puffin}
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
