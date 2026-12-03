"""Sing with Pip #37 — "Who Moves Like This? Guess with Pip!" — original guess-the-animal-by-its-move action song.
Original rhyme, original tune (F major, 72 BPM, "playground gospel clap": drawbar organ with Leslie wobble, soft choir
"ooh" pad, walking bass, kick on 1 + 3, big hand claps on 2 + 4, tambourine 8ths, gospel piano stabs; an organ
glissando + call-and-answer intro hook). Verses I-IV-vi-V (F-Bb-Dm-C); intro Bb-C, outro Bb-C-F.
Format: GUESS-WHO-MOVES — a mystery animal hides behind a folding "?" screen; lines 1-2 show its MOVE only (legs,
claws, a tail, a tongue, orange feet peek out) while Pip copies the move; line 3 "Who moves like this? Can you guess?"
(screen shakes, "?" pops on every word, drum roll); line 4 the screen folds away, the animal is revealed and a
"YOUR TURN!" prompt invites kids to copy (walk sideways / stand on one leg / wiggle low / waddle).
NEW device: MOVE CARDS strip of 4 cards at the top that flip from "?" to the animal. New characters: Crab, Flamingo,
Snake (original simple designs). Verse 4's mystery mover is Pip himself (Bunny + Chick guess).
Pip identical to video #1; Bunny + Chick as in earlier videos.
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
CRABC = (238, 82, 62)
FLAMC = (255, 135, 175)
SNAKEC = (95, 190, 75)
THEMES = ["crab", "flam", "snake", "pip"]
TNAME = {"crab": "A CRAB!", "flam": "A FLAMINGO!", "snake": "A SNAKE!", "pip": "IT'S PIP!"}
TMOVE = {"crab": "Walk sideways like a crab!", "flam": "Stand on one leg!", "snake": "Wiggle down low!",
         "pip": "Waddle like a penguin!"}
TCOL = {"crab": (255, 120, 100), "flam": (255, 160, 200), "snake": (140, 225, 110), "pip": (130, 195, 255)}
REVEAL_W = {"crab": "crab", "flam": "flamingo", "snake": "snake", "pip": "me"}
NOW_W = {"crab": "now", "flam": "stand", "snake": "now", "pip": "now"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["C5", "F5", "A5", "F5", "G5", "F5", "C5"]
M2 = ["D5", "F5", "Bb5", "A5", "G5", "F5", "D5"]
M3 = ["A5", "A5", "A5", "F5", "G5", "A5", "C6"]
M4 = ["G5", "E5", "C5", "E5", "G5", "A5", "F5"]
MO1 = ["D5", "F5", "Bb5", "A5", "G5", "F5", "D5"]
MO2 = ["E5", "G5", "C6", "A5", "G5", "E5", "F5"]

VERSES = [
    ("crab", ["Side-ways, side-ways, scut-tle, scoot!", "Snap-py claws go snip, snip, snip!",
              "Who moves like this? Can you guess?", "It's a crab! Now walk side-ways!"]),
    ("flam", ["Stand-ing tall on one pink leg,", "Wob-ble, wob-ble, hold it still!",
              "Who moves like this? Can you guess?", "Fla-min-go! Stand on one leg!"]),
    ("snake", ["Wig-gle, wig-gle, through the grass,", "Long and low, it goes hiss, hiss!",
               "Who moves like this? Can you guess?", "It's a snake! Now wig-gle low!"]),
    ("pip", ["Wad-dle, wad-dle, side to side,", "Flap-py flip-pers, slide on ice!",
             "Who moves like this? Can you guess?", "It's me, Pip! Now wad-dle too!"]),
]
OUTRO = ["Scut-tle, stand, and wig-gle, too,", "Wad-dle, wad-dle, I love you!"]
TITLE_WORDS = ["Who", "moves", "like", "this?", "Guess", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("crab", 2, 6), ("flam", 6, 10), ("snake", 10, 14), ("pip", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E for k in range(7)]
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
def reveal_t(th): return wt1(th, 3, REVEAL_W[th])
def now_t(th): return wt1(th, 3, NOW_W[th])
def reveals(): return [reveal_t(th) for th in THEMES]
def reveal_count(t): return sum(t >= s for s in reveals())

def outro_hits():
    return dict(scuttle=wt1("outro", 0, "scuttle"), stand=wt1("outro", 0, "stand"), wiggle=wt1("outro", 0, "wiggle"),
                too=wt1("outro", 0, "too"), w1=wt1("outro", 1, "waddle"), w2=wt1("outro", 1, "waddle", 1),
                love=wt1("outro", 1, "love"), you=wt1("outro", 1, "you"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "crab"
    ev += [(st, "scuttle") for st in word_times(th, 0, "sideways")]
    ev += [(wt1(th, 0, "scuttle"), "scuttle"), (wt1(th, 0, "scoot"), "pop"), (wt1(th, 1, "claws"), "boing")]
    ev += [(st, "snip") for st in word_times(th, 1, "snip")]
    ev += [(wt1(th, 3, "sideways"), "scuttle"), (wt1(th, 3, "walk"), "pop")]
    th = "flam"
    ev += [(wt1(th, 0, "standing"), "rise"), (wt1(th, 0, "one"), "ding"), (wt1(th, 0, "leg"), "boing")]
    ev += [(st, "wobble") for st in word_times(th, 1, "wobble")]
    ev += [(wt1(th, 1, "still"), "chime"), (wt1(th, 3, "stand"), "pop"), (wt1(th, 3, "leg"), "ding")]
    th = "snake"
    ev += [(st, "swish") for st in word_times(th, 0, "wiggle")]
    ev += [(wt1(th, 0, "grass"), "rustle"), (wt1(th, 1, "low"), "boing")]
    ev += [(st, "hiss") for st in word_times(th, 1, "hiss")]
    ev += [(wt1(th, 3, "wiggle"), "swish"), (wt1(th, 3, "low"), "boing")]
    th = "pip"
    ev += [(st, "waddle") for st in word_times(th, 0, "waddle")]
    ev += [(st, "pat") for st in word_times(th, 0, "side")]
    ev += [(wt1(th, 1, "flappy"), "flap"), (wt1(th, 1, "flippers"), "flap"), (wt1(th, 1, "slide"), "slide"),
           (wt1(th, 1, "ice"), "twinkle"), (wt1(th, 3, "pip"), "twinkle"), (wt1(th, 3, "waddle"), "waddle")]
    for th in THEMES:
        ev += [(line_t(th, 2) - 0.05, "drum")]
        ev += [(st, "q") for st in word_times(th, 2, "who") + word_times(th, 2, "guess")]
        ev += [(reveal_t(th) - 0.12, "fold"), (reveal_t(th), "tada")]
    oh = outro_hits()
    ev += [(oh["scuttle"], "scuttle"), (oh["stand"], "ding"), (oh["wiggle"], "swish"), (oh["too"], "pop"),
           (oh["w1"], "waddle"), (oh["w2"], "waddle"), (oh["love"], "chime"), (oh["you"], "twinkle")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(37)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def organ(m, d, a=0.02, perc=True):
        """drawbar organ (16', 8', 4', 2 2/3', 2') with Leslie tremolo + slight vibrato, optional key-click percussion"""
        t = T(d); f = midi_f(m)
        vib = 1 + 0.0025 * np.sin(2 * np.pi * 6.3 * t)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        y = 0.5 * np.sin(0.5 * ph) + np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.32 * np.sin(3 * ph) + 0.22 * np.sin(4 * ph)
        if perc: y += 0.6 * np.sin(3 * ph) * np.exp(-t * 14)
        y *= 1 + 0.18 * np.sin(2 * np.pi * 6.3 * t + 1.0)
        return y * np.minimum(1, t / a) * np.clip((d - t) / 0.05, 0, 1)
    def ochord(ns, d, perc=False):
        return sum(organ(m, round(d, 3), 0.03, perc) for m in ns)
    @functools.lru_cache(None)
    def choir(m, d):
        t = T(d); y = np.zeros(len(t))
        for k, det in enumerate((-0.004, 0.0, 0.0045)):
            f = midi_f(m) * (1 + det)
            ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * (5.0 + k * 0.4) * t + k)) / SR
            y += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
        return y * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def bass(m, d=0.45):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10)
        return y * np.minimum(1, t / 0.006) * np.exp(-t * 3.2) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def piano(m, d=0.35):
        t = T(d); f = midi_f(m)
        y = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (4 + 3 * h)) / h for h in range(1, 7))
        return y * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); fr = 45 + 95 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9)
    @functools.lru_cache(None)
    def clap(seed=14):
        t = T(0.2); x = np.random.default_rng(seed).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        envc = np.zeros(len(t))
        for k, o in enumerate((0, 0.009, 0.019, 0.03)):
            i = int(o * SR); envc[i:] += np.exp(-(t[i:] - o) * (95 if k < 3 else 22)) * (0.6 if k < 3 else 1)
        return x * envc * 0.8
    @functools.lru_cache(None)
    def tamb():
        t = T(0.12); x = np.random.default_rng(19).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        jing = sum(np.sin(2 * np.pi * f * t) for f in (5300, 7000, 8300)) * 0.15
        return (x + jing) * np.minimum(1, t / 0.004) * np.exp(-t * 36)
    @functools.lru_cache(None)
    def snare():
        t = T(0.12); x = np.random.default_rng(23).standard_normal(len(t))
        return (x * 0.8 + np.sin(2 * np.pi * 190 * t) * 0.6) * np.exp(-t * 30)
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
    def click(f=2400):
        t = T(0.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + noise(0.05, 1, 31) * np.exp(-t * 160) * 0.4
    def snip():
        t = T(0.09); x = noise(0.09, 1, 41); x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * 70) + np.sin(2 * np.pi * 3600 * t) * np.exp(-t * 60) * 0.5
    def hiss(d=0.45):
        t = T(d); x = noise(d, 1, 53); x = x - np.convolve(x, np.ones(5) / 5, "same")
        return x * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.15, 0, 1) * 0.8
    def pat(f=160):
        t = T(0.12); return (np.sin(2 * np.pi * f * t) + noise(0.12, 4, 61) * 0.5) * np.exp(-t * 28)
    def slide(d=0.6):
        t = T(d); fr = 500 + 900 * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) * 0.5 + whoosh(d, 6) * 0.8

    CH = {"F": (57, 60, 65, 69), "Bb": (58, 62, 65, 70), "Dm": (57, 62, 65, 69), "C": (55, 60, 64, 67)}
    RT = {"F": 41, "Bb": 46, "Dm": 38, "C": 36}
    WALK = {"F": (0, 4, 7, 9), "Bb": (0, 4, 7, 4), "Dm": (0, 3, 7, 10), "C": (0, 4, 7, 11)}
    prog_ = ["Bb", "C"] + ["F", "Bb", "Dm", "C"] * 4 + ["Bb", "C", "F"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            add(ochord(cm, BAR * 0.98), t0, 0.022)
            add(choir(cm[2] + 12, BAR), t0, 0.012); add(choir(cm[0] + 12, BAR), t0, 0.01)
            for k, iv in enumerate(WALK[ch]):
                add(bass(rt + iv, 2 * E * 0.95), t0 + 2 * k * E, 0.4)
            for k in (3, 7):
                for m in cm[1:]: add(piano(m + 12, 0.3), t0 + k * E, 0.035)
            if b >= 1:
                for k in (0, 4): add(kick(), t0 + k * E, 0.5)
                for k in (2, 6): add(clap(), t0 + k * E, 0.26); add(clap(15), t0 + k * E + 0.012, 0.16)
                for k in range(8): add(tamb(), t0 + k * E + E / 2, 0.05 if k % 2 else 0.032)
            if role == 2:
                pass
            if role in (0, 1) or b in (18, 19):
                ans = [(cm[3] + 12, 6, 0.5), (cm[2] + 12, 6.5, 0.5), (cm[3] + 12, 7, 1.0)]
                for m, k, dd in ans: add(organ(m, round(dd * E * 0.95, 3), 0.01, True), t0 + k * E, 0.03)
        else:
            add(ochord(CH["F"], 2.4), t0, 0.03); add(bass(41, 1.4), t0, 0.42); add(kick(), t0, 0.45)
            add(clap(), t0, 0.25)
            for j, m in enumerate((65, 69, 72, 77)): add(glock(m + 12, 1.0), t0 + 0.08 + j * 0.07, 0.07)
    # intro hook: organ glissando up + call-and-answer lick
    for j in range(12):
        add(organ(N["F4"] + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][j], 0.09, 0.005, False), 0.03 + j * 0.035, 0.03)
    hook = [("F5", 2, 1), ("A5", 3, 1), ("C6", 4, 1), ("A5", 5, 1), ("Bb5", 6, 2),
            ("G5", 8, 1), ("Bb5", 9, 1), ("C6", 10, 1), ("Bb5", 11, 1), ("A5", 12, 1), ("G5", 13, 1), ("C6", 14, 2)]
    for m, k, dd in hook:
        add(organ(N[m], round(dd * E * 0.92, 3), 0.01, True), k * E, 0.05)
    for k in range(7):
        add(glock(N["F5"] + [0, 2, 4, 5, 7, 9, 12][k] + 12, 0.5), TITLE_T[k], 0.05)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["F6"], 0.8), st, 0.09); add(bell(N["C6"] + 12, 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((65, 69, 72, 77)): add(glock(m + 12, 0.6), st + j * 0.06, 0.08)
        elif kind == "twinkle":
            for j in range(6): add(bell(N["F6"] + [0, 2, 4, 7, 9, 12][j], 0.5), st + j * 0.045, 0.05)
        elif kind == "tada":
            for j, m in enumerate((65, 69, 72, 77, 81)): add(glock(m + 12, 0.9), st + j * 0.05, 0.08)
            add(ochord((65, 69, 72, 77), 0.9, True), st, 0.02)
        elif kind == "drum":
            for j in range(16): add(snare(), st + j * 0.075, 0.03 + 0.05 * j / 15)
        elif kind == "q": add(bloop(700, 1300, 0.14), st, 0.1)
        elif kind == "fold": add(whoosh(0.4, 8), st, 0.18)
        elif kind == "ding": add(bell(N["C6"] + 12, 0.7), st, 0.07)
        elif kind == "swish": add(whoosh(0.4), st, 0.13)
        elif kind == "rustle": add(whoosh(0.7, 3), st, 0.1)
        elif kind == "boing": add(boing(220, 0.4), st, 0.1)
        elif kind == "wobble": add(boing(150, 0.5), st, 0.12)
        elif kind == "scuttle":
            for j in range(6): add(click(2000 + 300 * (j % 2)), st + j * 0.06, 0.07)
        elif kind == "snip": add(snip(), st, 0.16); add(snip(), st + 0.06, 0.1)
        elif kind == "hiss": add(hiss(), st, 0.12)
        elif kind == "waddle": add(pat(150), st, 0.2); add(pat(130), st + 0.2, 0.18)
        elif kind == "pat": add(pat(170), st, 0.18)
        elif kind == "flap": add(whoosh(0.18, 4), st, 0.15)
        elif kind == "slide": add(slide(), st, 0.14)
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

def face_eye(d, s, x, y, r, look=(0, 2)):
    ell(d, s, (x - r, y - r, x + r, y + r), fill=WHITE)
    pr = r * 0.52
    ell(d, s, (x + look[0] - pr, y + look[1] - pr, x + look[0] + pr, y + look[1] + pr), fill=INK)
    ell(d, s, (x + look[0] - pr * 0.1, y + look[1] - pr * 0.75, x + look[0] + pr * 0.5, y + look[1] - pr * 0.15), fill=WHITE)

@functools.lru_cache(maxsize=512)
def crab_img(snap=0.0, reach=0.0, legph=0, k=1.0, joy=False):
    w, h = 600, 300
    def f(d, s):
        cx = 300
        dk = darker(CRABC, 45)
        for side in (-1, 1):
            for j in range(3):
                off = 9 * math.sin(legph * math.pi / 4 + j * 2.1 + (side > 0) * math.pi)
                x0, y0 = cx + side * (70 + j * 26), 235
                x1, y1 = cx + side * (128 + j * 26), 214 + off * 0.5
                x2, y2 = cx + side * (146 + j * 28) + off, 292
                line(d, s, [(x0, y0), (x1, y1), (x2, y2)], dk, 13)
        for side in (-1, 1):
            ex, ey = cx + side * (168 + 62 * reach), 150 - 22 * reach
            line(d, s, [(cx + side * 95, 205), (cx + side * 135, 178 - 6 * reach), (ex, ey)], CRABC, 24)
            ell(d, s, (ex - 46, ey - 44, ex + 46, ey + 44), fill=CRABC)
            ang = math.radians(8 + 26 * snap)
            ox, oy = ex + side * 6, ey - 4
            a_dir = -math.pi / 2 + side * math.radians(28)
            L = 72
            poly(d, s, [(ox, oy), (ox + L * math.cos(a_dir - ang), oy + L * math.sin(a_dir - ang)),
                        (ox + L * math.cos(a_dir + ang), oy + L * math.sin(a_dir + ang))], fill=(0, 0, 0, 0))
        ell(d, s, (cx - 128, 122, cx + 128, 278), fill=CRABC)
        ell(d, s, (cx - 92, 136, cx + 50, 186), fill=lighter(CRABC, 30))
        for x, y in ((-70, 240), (60, 236), (88, 200), (-96, 205)):
            ell(d, s, (cx + x - 8, y - 8, cx + x + 8, y + 8), fill=dk)
        for side in (-1, 1):
            line(d, s, [(cx + side * 38, 150), (cx + side * 50, 76)], CRABC, 15)
            if joy:
                d.arc([(cx + side * 50 - 20) * s, 52 * s, (cx + side * 50 + 20) * s, 80 * s], 200, 340, fill=INK, width=max(1, int(7 * s)))
            else:
                face_eye(d, s, cx + side * 50, 64, 26, (-side * 3, 4))
            ell(d, s, (cx + side * 70 - 16, 206, cx + side * 70 + 16, 222), fill=(255, 170, 170))
        d.arc([(cx - 30) * s, 190 * s, (cx + 30) * s, 236 * s], 20, 160, fill=INK, width=max(1, int(7 * s)))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(maxsize=256)
def flam_img(lift=0.0, k=1.0, joy=False):
    w, h = 340, 600
    def f(d, s):
        cx = 170
        legc = (238, 100, 140)
        line(d, s, [(cx - 5, 330), (cx, 455), (cx - 5, 585)], legc, 11)
        ell(d, s, (cx - 9, 446, cx + 9, 464), fill=legc)
        poly(d, s, [(cx - 5, 580), (cx - 38, 594), (cx + 26, 594)], fill=legc)
        kn = lerp((cx + 22, 455), (cx + 78, 400), lift)
        ft = lerp((cx + 16, 585), (cx + 22, 432), lift)
        line(d, s, [(cx + 15, 330), kn, ft], legc, 11)
        ell(d, s, (kn[0] - 9, kn[1] - 9, kn[0] + 9, kn[1] + 9), fill=legc)
        if lift < 0.5:
            poly(d, s, [(ft[0], ft[1] - 5), (ft[0] - 30, ft[1] + 9), (ft[0] + 30, ft[1] + 9)], fill=legc)
        poly(d, s, [(cx - 100, 255), (cx - 168, 236), (cx - 150, 278), (cx - 104, 306)], fill=darker(FLAMC, 20))
        ell(d, s, (cx - 118, 222, cx + 88, 348), fill=FLAMC)
        ell(d, s, (cx - 84, 248, cx + 40, 318), fill=(255, 172, 202))
        neck = bez((cx + 58, 262), (cx + 130, 175), (cx - 30, 160), (cx + 40, 78))
        d.line([(x * s, y * s) for x, y in neck], fill=FLAMC, width=max(1, int(28 * s)), joint="curve")
        for x, y in (neck[0], neck[-1]):
            ell(d, s, (x - 14, y - 14, x + 14, y + 14), fill=FLAMC)
        ell(d, s, (cx + 6, 38, cx + 82, 104), fill=FLAMC)
        if joy:
            d.arc([(cx + 34) * s, 52 * s, (cx + 62) * s, 74 * s], 200, 340, fill=INK, width=max(1, int(6 * s)))
        else:
            face_eye(d, s, cx + 48, 62, 15, (3, 2))
        ell(d, s, (cx + 30, 78, cx + 52, 92), fill=(255, 110, 150))
        poly(d, s, [(cx + 72, 56), (cx + 120, 70), (cx + 114, 102), (cx + 98, 92), (cx + 76, 84)], fill=(252, 246, 240))
        poly(d, s, [(cx + 106, 80), (cx + 120, 70), (cx + 114, 102), (cx + 100, 94)], fill=INK)
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(maxsize=256)
def snake_img(ph=0, tongue=0.0, k=1.0, amp=1.0, joy=False):
    w, h = 600, 260
    def f(d, s):
        pts = []
        for i in range(90):
            u = i / 89
            x = 40 + 400 * u
            y = 212 - 24 * amp * math.sin(2 * math.pi * (x / 170) - ph * 2 * math.pi / 24) * (0.35 + 0.65 * u)
            pts.append((x, y, 9 + 17 * u))
        x0, y0, _ = pts[-1]
        for i in range(1, 26):
            u = i / 25
            pts.append((x0 + 48 * u, y0 - 96 * math.sin(u * math.pi / 2), 26))
        for x, y, r in pts:
            ell(d, s, (x - r, y - r, x + r, y + r), fill=SNAKEC)
        for i in range(6, 112, 10):
            x, y, r = pts[i]
            ell(d, s, (x - r * 0.42, y - r * 0.62, x + r * 0.42, y + r * 0.1), fill=(255, 220, 80))
        hx, hy = pts[-1][0] + 18, pts[-1][1] - 6
        if tongue > 0:
            tx = hx + 44 + 52 * tongue
            line(d, s, [(hx + 36, hy + 14), (tx, hy + 14)], (230, 50, 70), 6)
            line(d, s, [(tx, hy + 14), (tx + 14, hy + 4)], (230, 50, 70), 5)
            line(d, s, [(tx, hy + 14), (tx + 14, hy + 24)], (230, 50, 70), 5)
        ell(d, s, (hx - 50, hy - 36, hx + 50, hy + 34), fill=SNAKEC)
        ell(d, s, (hx - 30, hy + 2, hx + 40, hy + 30), fill=lighter(SNAKEC, 40))
        for ex in (-14, 20):
            if joy:
                d.arc([(hx + ex - 12) * s, (hy - 30) * s, (hx + ex + 12) * s, (hy - 10) * s], 200, 340, fill=INK, width=max(1, int(6 * s)))
            else:
                face_eye(d, s, hx + ex, hy - 18, 13, (3, 2))
        ell(d, s, (hx - 40, hy - 4, hx - 22, hy + 8), fill=(255, 170, 170))
        d.arc([(hx - 8) * s, (hy - 2) * s, (hx + 30) * s, (hy + 22) * s], 20, 160, fill=INK, width=max(1, int(5 * s)))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, ss * k))

def paste_bottom(img, spr, cx, bottom, angle=0.0):
    r = spr.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else spr
    comp(img, r, cx - r.width / 2, bottom - spr.height - (r.height - spr.height) / 2)

def draw_crab(img, t, cx, ground, k=1.0, snap=0.0, reach=0.0, legph=0, hop=0.0, joy=False, sh=True):
    spr = crab_img(round(snap, 1), round(reach, 1), int(legph) % 8, k, joy)
    if sh: shadow(img, cx, ground, 300 * k)
    comp(img, spr, cx - spr.width / 2, ground - spr.height + 6 * k - hop)

def draw_flam(img, t, cx, ground, k=1.0, lift=0.0, angle=0.0, hop=0.0, joy=False, sh=True):
    spr = flam_img(round(lift, 1), k, joy)
    if sh: shadow(img, cx, ground, 150 * k)
    paste_bottom(img, spr, cx, ground + 4 * k - hop, angle)

def draw_snake(img, t, cx, ground, k=1.0, ph=0, tongue=0.0, amp=1.0, hop=0.0, joy=False, sh=True):
    spr = snake_img(int(ph) % 24, round(tongue, 1), k, round(amp, 1), joy)
    if sh: shadow(img, cx, ground, 420 * k)
    comp(img, spr, cx - spr.width / 2, ground - spr.height + 14 * k - hop)

# ---------------------------------------------------------------- folding "?" screen
SCOL = {"crab": ((232, 72, 70), WHITE, "stripes"), "flam": ((40, 172, 168), (255, 165, 205), "dots"),
        "snake": ((250, 196, 50), (90, 175, 80), "zig"), "pip": ((80, 140, 235), WHITE, "flakes"),
        "intro": ((150, 95, 220), (255, 215, 90), "dots")}
GAP = {"crab": 105, "flam": 160, "snake": 110, "pip": 46, "intro": 120}
SW_, SH_ = 470, 560

@functools.lru_cache(None)
def screen_img(th):
    gap = GAP[th]; col, c2, pat = SCOL[th]
    w, h = SW_, SH_ + gap
    def f(d, s):
        for j in range(3):
            px = 5 + j * 155
            top = 20 if j == 1 else 50
            for fx in (px + 22, px + 128):
                d.rectangle([(fx - 6) * s, (SH_ - 10) * s, (fx + 6) * s, (h - 2) * s], fill=darker(col, 60))
            d.rounded_rectangle([px * s, top * s, (px + 150) * s, SH_ * s], int(34 * s), fill=col, outline=darker(col, 55), width=int(7 * s))
            if pat == "stripes":
                for x in range(px + 24, px + 140, 44):
                    d.rectangle([x * s, (top + 30) * s, (x + 18) * s, (SH_ - 18) * s], fill=c2)
            elif pat == "dots":
                for yy in range(top + 50, SH_ - 20, 62):
                    for xx in (px + 40, px + 110):
                        o = 30 if (yy // 62) % 2 else 0
                        ell(d, s, (xx - 13 + o * 0.3, yy - 13, xx + 13 + o * 0.3, yy + 13), fill=c2)
            elif pat == "zig":
                for yy in range(top + 50, SH_ - 20, 70):
                    pts = [(px + 18 + 19 * q, yy + (14 if q % 2 else -14)) for q in range(7)]
                    line(d, s, pts, c2, 9)
            elif pat == "flakes":
                for yy in range(top + 50, SH_ - 20, 66):
                    for xx in (px + 42, px + 108):
                        o = 22 if (yy // 66) % 2 else -10
                        sparkle4(d, (xx + o * 0.4) * s, yy * s, 15 * s, c2)
        for j in (0, 1):
            hx = 155 + j * 155
            for yy in (130, 420):
                d.rounded_rectangle([(hx - 7) * s, yy * s, (hx + 7) * s, (yy + 34) * s], int(4 * s), fill=GOLD)
        cx, cy = 235, 250
        ell(d, s, (cx - 66, cy - 66, cx + 66, cy + 66), fill=WHITE, outline=DEEP, width=int(7 * s))
        d.text((cx * s, (cy + 4) * s), "?", font=font(max(10, int(118 * s)), True), fill=DEEP, anchor="mm")
    return aa_layer((w, h), f)

def draw_screen(img, t, th, cx, ground, angle=0.0, fold=0.0):
    if fold >= 0.999: return
    spr = screen_img(th)
    if fold > 0:
        nw = max(2, int(spr.width * (1 - 0.92 * fold)))
        spr = spr.resize((nw, spr.height), Image.LANCZOS)
        a = spr.getchannel("A").point(lambda v: int(v * (1 - fold)))
        spr.putalpha(a)
        cx = cx + 260 * smooth(fold)
    paste_bottom(img, spr, cx, ground, angle)

def fold_amt(t, th): return smooth(prog(t, reveal_t(th) - 0.15, 0.42))
def pop_amt(t, th): return pop_in(t, reveal_t(th) - 0.05, 0.4)

def q_marks(img, t, th, cx, y=470):
    L = line_of(th, 2)
    d = ImageDraw.Draw(img)
    end = reveal_t(th) - 0.1
    n = len(L["wt"])
    for k, st in enumerate(L["wt"]):
        if not (st <= t < end): continue
        x = cx - 210 + 420 * k / (n - 1)
        q = ease_back(min(1, (t - st) / 0.3))
        bob = 10 * math.sin(t * 7 + k)
        sz = int(64 * q) + 4
        outlined(d, (x, y + bob + (k % 2) * 34), "?", font(sz, True), [YEL, PINK, PIPC, (140, 225, 110)][k % 4], stroke=DEEP, sw=6, anchor="mm")

def shake_ang(t, th):
    a = window_amt(t, line_t(th, 2) - 0.05, line_e(th, 2), 0.2)
    return 3.2 * math.sin(t * 28) * a

def your_turn(img, t, th, y=540):
    st = now_t(th)
    if t < st or t >= verse_e(th) - 0.05: return
    q = ease_back(min(1, (t - st) / 0.35))
    d = ImageDraw.Draw(img)
    txt = "YOUR TURN!"
    f = font(max(10, int(84 * q)), True)
    tw = d.textlength(txt, font=f)
    pul = 1 + 0.04 * math.sin(t * 9)
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([540 - (tw / 2 + 44) * pul, y - 62 * q, 540 + (tw / 2 + 44) * pul, y + 62 * q], 50,
                                          fill=TCOL[th] + (235,), outline=DEEP, width=6)
    img.alpha_composite(pan)
    outlined(d, (540, y + 2), txt, f, WHITE, stroke=DEEP, sw=8, anchor="mm")
    ar = 14 * math.sin(t * 8)
    for side in (-1, 1):
        x = 540 + side * (tw / 2 + 92) + side * ar
        d.polygon([(x, y), (x - side * 34, y - 30), (x - side * 34, y + 30)], fill=YEL, outline=DEEP)

# ---------------------------------------------------------------- backgrounds
GROUND = 1200
def hills(d, y, cols, seed=1):
    rng = random.Random(seed)
    for j, c in enumerate(cols):
        x0 = rng.uniform(-300, 200)
        while x0 < W:
            r = rng.uniform(260, 420)
            d.ellipse([x0, y + j * 40 - r * 0.45, x0 + 2 * r, y + j * 40 + r * 0.9], fill=c)
            x0 += r * 1.4

def sun_rays(bg, cx, cy, col, n=14, r=1400, a=60):
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(n):
        a0 = 2 * math.pi * j / n; a1 = a0 + math.pi / n
        ld.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=col + (a,))
    bg.alpha_composite(lay)

def shell(d, x, y, s, col):
    d.pieslice([x - 26 * s, y - 24 * s, x + 26 * s, y + 24 * s], 180, 360, fill=col)
    for j in range(5):
        a = math.pi + math.pi * (j + 0.5) / 5
        d.line([(x, y), (x + 22 * s * math.cos(a), y + 22 * s * math.sin(a))], fill=darker(col, 40), width=3)

def starfish(d, x, y, r, col):
    d.polygon(star_pts(x, y, r, 0.5, 0.3), fill=col)
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=lighter(col, 40))

def cattail(d, x, base, h, s=1.0):
    d.line([(x, base), (x + 6 * s, base - h)], fill=(70, 140, 70), width=int(7 * s))
    d.rounded_rectangle([x + 6 * s - 9 * s, base - h - 10 * s, x + 6 * s + 9 * s, base - h + 50 * s], int(9 * s), fill=(130, 85, 55))
    d.polygon([(x - 2, base), (x - 40 * s, base - h * 0.6), (x + 6, base - 20)], fill=(90, 165, 80))

def lily(d, x, y, r):
    d.pieslice([x - r, y - r * 0.4, x + r, y + r * 0.4], 20, 340, fill=(80, 170, 90))

def fence(d, y0, y1, col=(250, 245, 235)):
    for x in range(-10, W + 40, 64):
        d.rectangle([x, y0, x + 40, y1], fill=col)
        d.polygon([(x, y0), (x + 20, y0 - 24), (x + 40, y0)], fill=col)
    d.rectangle([0, y0 + 30, W, y0 + 48], fill=col); d.rectangle([0, y1 - 50, W, y1 - 32], fill=col)

def ice_floe(d, x, y, w, h):
    d.polygon([(x - w / 2, y), (x - w * 0.35, y - h), (x + w * 0.3, y - h * 1.1), (x + w / 2, y)], fill=(235, 248, 255))
    d.polygon([(x - w / 2, y), (x + w / 2, y), (x + w * 0.45, y + h * 0.3), (x - w * 0.45, y + h * 0.3)], fill=(170, 210, 240))

def background(theme):
    if theme == "intro":
        bg = vgrad((255, 214, 120), (255, 160, 190)).convert("RGBA")
        sun_rays(bg, 540, 820, (255, 255, 255), 16, 1500, 50)
        d = ImageDraw.Draw(bg)
        hills(d, 1000, [(140, 205, 120), (110, 185, 100)], 5)
        d.rectangle([0, GROUND - 40, W, H], fill=(105, 180, 95))
        flowers(d, 22, GROUND - 20, GROUND + 30, 3)
    elif theme == "crab":
        bg = vgrad((120, 195, 255), (205, 238, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        d.ellipse([60, 420, 240, 600], fill=(255, 226, 90))
        for c, x, y in ((WHITE, 760, 470), (WHITE, 420, 640)): cloud(d, x, y, 0.8, c)
        d.rectangle([0, 760, W, 930], fill=(60, 150, 230))
        for y in (790, 840, 890):
            for x in range(0, W, 120):
                d.arc([x + (y % 60), y - 12, x + 70 + (y % 60), y + 12], 200, 340, fill=(180, 225, 255), width=5)
        d.polygon([(0, 930)] + [(x, 930 - 18 * math.sin(x / 70)) for x in range(0, W + 30, 30)] + [(W, 960), (0, 960)], fill=(245, 245, 255))
        d.rectangle([0, 950, W, H], fill=(246, 220, 160))
        rng = random.Random(4)
        for k in range(40):
            x, y = rng.uniform(0, W), rng.uniform(980, 1240)
            d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=(225, 195, 135))
        shell(d, 470, 1010, 1.0, (255, 180, 190)); shell(d, 120, 1160, 0.8, (255, 230, 200))
        starfish(d, 980, 1040, 30, (255, 150, 70)); starfish(d, 560, 1180, 22, (250, 110, 140))
    elif theme == "flam":
        bg = vgrad((255, 200, 215), (255, 236, 210)).convert("RGBA"); d = ImageDraw.Draw(bg)
        d.ellipse([780, 450, 940, 610], fill=(255, 245, 200))
        hills(d, 760, [(190, 160, 210), (160, 190, 170)], 8)
        d.rectangle([0, 840, W, 1110], fill=(110, 200, 210))
        for y in (880, 950, 1030):
            for x in range(-40, W, 150):
                d.line([(x + (y % 70), y), (x + 70 + (y % 70), y)], fill=(170, 230, 235), width=5)
        for x, y, r in ((140, 930, 48), (420, 1000, 38), (960, 900, 40)): lily(d, x, y, r)
        d.ellipse([125, 905, 150, 930], fill=(255, 170, 200))
        d.rectangle([0, 1100, W, H], fill=(205, 215, 140))
        d.polygon([(0, 1110)] + [(x, 1104 + 10 * math.sin(x / 50)) for x in range(0, W + 30, 30)] + [(W, 1130), (0, 1130)], fill=(185, 200, 120))
        for x, hh in ((40, 330), (80, 280), (1010, 300), (1050, 350)): cattail(d, x, 1130, hh)
    elif theme == "snake":
        bg = vgrad((140, 210, 255), (220, 245, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 260, 500, 0.9); cloud(d, 860, 600, 0.7)
        hills(d, 800, [(150, 215, 120), (120, 195, 100)], 11)
        fence(d, 860, 1040)
        d.rectangle([0, 1020, W, H], fill=(115, 190, 95))
        flowers(d, 26, 1050, 1180, 9, ((255, 255, 255), (255, 220, 80), (255, 140, 170), (190, 150, 255)))
    elif theme == "pip":
        bg = vgrad((255, 170, 110), (175, 120, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        d.ellipse([400, 700, 680, 980], fill=(255, 210, 120))
        d.rectangle([0, 820, W, 1040], fill=(70, 95, 170))
        for y in (860, 920, 980):
            for x in range(0, W, 140):
                d.line([(x + (y % 90), y), (x + 60 + (y % 90), y)], fill=(255, 190, 140), width=5)
        ice_floe(d, 150, 880, 200, 50); ice_floe(d, 930, 900, 160, 40)
        d.polygon([(0, 1040)] + [(x, 1030 - 14 * math.sin(x / 90)) for x in range(0, W + 30, 30)] + [(W, H), (0, H)], fill=(222, 240, 252))
        d.rectangle([0, 1060, W, H], fill=(222, 240, 252))
        for x0 in (60, 330, 700):
            d.line([(x0, 1120), (x0 + 160, 1108)], fill=(255, 255, 255), width=6)
        twk = random.Random(2)
        for k in range(10):
            sparkle4(d, twk.uniform(40, 1040), twk.uniform(1070, 1230), 7, WHITE)
    else:  # outro
        bg = vgrad((150, 215, 255), (255, 230, 245)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for j, c in enumerate([(255, 110, 110), (255, 180, 80), (255, 230, 90), (120, 210, 120), (110, 170, 255), (180, 130, 240)]):
            r = 620 - j * 42
            d.arc([540 - r, 1040 - r, 540 + r, 1040 + r], 180, 360, fill=c, width=42)
        hills(d, 1000, [(150, 215, 120), (120, 195, 100)], 13)
        d.rectangle([0, GROUND - 40, W, H], fill=(110, 185, 95))
        flowers(d, 24, GROUND - 25, GROUND + 30, 17)
    return bg

# ---------------------------------------------------------------- label + move-card strip
STRIP_Y = 318
STRIP_X = [330, 460, 590, 720]

@functools.lru_cache(None)
def icon(th):
    if th == "crab": return crab_img(0.6, 0.4, 0, 0.15, False)
    if th == "flam": return flam_img(1.0, 0.165, False)
    if th == "snake": return snake_img(0, 0.0, 0.16, 1.0, False)
    spr = pip_sprite(35)
    return spr.resize((int(spr.width * 0.215), int(spr.height * 0.215)), Image.LANCZOS)

def draw_strip(img, t):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([250, STRIP_Y - 70, 900, STRIP_Y + 70], 30, fill=(255, 255, 255, 120))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    for k, (x, th) in enumerate(zip(STRIP_X, THEMES)):
        rt = reveal_t(th)
        cur = verse_t(th) <= t < verse_e(th)
        flip = prog(t, rt - 0.05, 0.3)
        sxf = abs(math.cos(math.pi * flip))
        face = flip >= 0.5
        sc = 1 + 0.18 * pulse(t, [rt + 0.1], 0.4)
        hw, hh = 52 * sxf * sc, 60 * sc
        if cur and not face:
            d.rounded_rectangle([x - 60, STRIP_Y - 68, x + 60, STRIP_Y + 68], 22, fill=YEL)
        fill = TCOL[th] if face else WHITE
        d.rounded_rectangle([x - max(hw, 2), STRIP_Y - hh, x + max(hw, 2), STRIP_Y + hh], 18, fill=fill, outline=DEEP, width=4)
        if sxf > 0.3:
            if face:
                ic = icon(th)
                if sxf < 0.98: ic = ic.resize((max(1, int(ic.width * sxf)), ic.height), Image.LANCZOS)
                comp(img, ic, x - ic.width / 2, STRIP_Y - ic.height / 2 + 4)
                d = ImageDraw.Draw(img)
            else:
                outlined(d, (x, STRIP_Y + 2), "?", font(int(70 * sxf) + 2, True), DEEP if cur else (170, 170, 200), stroke=WHITE, sw=2, anchor="mm")
    nd = reveal_count(t)
    outlined(d, (840, STRIP_Y), f"{nd}/4", font(46, True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    rt = reveal_t(th)
    if t >= rt:
        q = ease_back(min(1, (t - rt) / 0.35)); txt, col, size = TNAME[th], lighter(TCOL[th], 10), 118
        sub = TMOVE[th]
    else:
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); txt, col, size = "WHO MOVES?", YEL, 120
        sub = "Can you guess?" if t >= line_t(th, 2) - 0.1 else f"Animal {nidx(th)} of 4 · watch the moves!"
    f = fit_font(d, txt, int(size * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 104), txt, f, col, stroke=DEEP, sw=11, anchor="mm")
    outlined(d, (540, 196), sub, fit_font(d, sub, 50, 990), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"sideways": (255, 140, 120), "scuttle": (255, 140, 120), "scoot": (255, 140, 120), "crab": (255, 120, 100),
        "snip": (255, 120, 100), "claws": (255, 140, 120), "snappy": (255, 140, 120),
        "pink": (255, 160, 205), "leg": (255, 160, 205), "flamingo": (255, 150, 200), "wobble": (255, 160, 205),
        "standing": (255, 160, 205), "stand": (255, 160, 205), "still": (255, 160, 205),
        "wiggle": (150, 230, 110), "grass": (150, 230, 110), "snake": (140, 225, 110), "hiss": (150, 230, 110),
        "low": (150, 230, 110), "waddle": (130, 195, 255), "flippers": (130, 195, 255), "ice": (200, 235, 255),
        "slide": (200, 235, 255), "pip": (150, 205, 255), "me": (150, 205, 255), "flappy": (130, 195, 255),
        "who": WHITE, "guess": (255, 235, 110), "love": (255, 150, 200), "you": (255, 150, 200), "moves": YEL}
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
SX = 735

def sidestep(t, t0, amp=55):
    return amp * math.sin(2 * math.pi * (t - t0) / (4 * E))

def verse_common(img, t, th):
    q_marks(img, t, th, SX, 470)
    your_turn(img, t, th, 545)
    twinkles(img, t, reveal_t(th), (SX - 260, 620, SX + 220, 1050), 12, 1.4, 31 + nidx(th))

def scene_crab(img, t):
    th = "crab"
    rt, nt = reveal_t(th), now_t(th)
    l0, l0e = line_t(th, 0), line_e(th, 0) + 0.2
    snips = word_times(th, 1, "snip")
    # mystery crab behind the screen
    mv = window_amt(t, l0 - 0.1, l0e, 0.2)
    snap = pulse(t, snips, 0.3)
    reach = smooth(prog(t, wt1(th, 1, "snappy") - 0.1, 0.3)) * (1 - smooth(prog(t, line_e(th, 1) + 0.1, 0.3)))
    if t < rt + 0.4:
        cx = SX + 70 * math.sin(2 * math.pi * (t - l0) / (2 * E)) * mv
        draw_crab(img, t, cx, GROUND, 1.0, snap, reach, int(t * 16) if mv > 0.1 else 0, sh=False)
        draw_screen(img, t, th, SX, GROUND + 4, shake_ang(t, th), fold_amt(t, th))
    if t >= rt - 0.05:
        p = pop_amt(t, th)
        walk = window_amt(t, nt, verse_e(th), 0.2)
        cx = SX + sidestep(t, nt, 95) * walk
        k = 0.4 + 0.6 * min(1.05, p)
        draw_crab(img, t, cx, GROUND, k, 0.6 * pulse(t, [rt], 0.5) + 0.4 * walk * (0.5 + 0.5 * math.sin(t * 10)), 0.3,
                  int(t * 16) if walk > 0.1 else 0, 30 * pulse(t, [rt], 0.45), joy=t < rt + 0.8)
    # Pip copies the move
    lean, flip, dx = 0, None, 0
    if mv > 0: dx = sidestep(t, l0, 55) * mv; flip = 60
    if line_t(th, 1) - 0.1 <= t < line_e(th, 1) + 0.2: flip = 30 if snap > 0.3 else 75
    walk = window_amt(t, nt, verse_e(th), 0.2)
    if walk > 0: dx = sidestep(t, nt, 55) * walk; flip = 60
    if line_t(th, 2) - 0.1 <= t < rt: flip, lean = 5, 8 * math.sin(t * 4)
    draw_pip(img, t, PX + dx, PG, PS, flip_override=flip, lean=lean, joy=rt <= t < rt + 0.9, lift=24 * pulse(t, [rt], 0.45))
    for k, st in enumerate(word_times(th, 0, "sideways")): burst(img, t, st, "SIDEWAYS!", [600, 760][k], 600 + 60 * k, (255, 140, 120), 0.75, 76)
    burst(img, t, wt1(th, 0, "scoot"), "SCOOT!", 700, 620, YEL, 0.7, 84)
    for k, st in enumerate(snips): burst(img, t, st, "SNIP!", [520, 940, 720][k], [640, 600, 560][k], WHITE, 0.6, 80)
    burst(img, t, rt, "CRAB!", 740, 700, (255, 120, 100), 0.9, 120)
    verse_common(img, t, th)
    draw_label(img, t, th)

def scene_flam(img, t):
    th = "flam"
    rt, nt = reveal_t(th), now_t(th)
    lift = smooth(prog(t, wt1(th, 0, "one") - 0.1, 0.45))
    wob = window_amt(t, line_t(th, 1) - 0.05, wt1(th, 1, "hold"), 0.2)
    wang = 7 * math.sin(2 * math.pi * (t - line_t(th, 1)) / (2 * E)) * wob
    if t < rt + 0.4:
        draw_flam(img, t, SX + 8 * wang, GROUND, 1.0, lift, wang * 0.8, sh=False)
        draw_screen(img, t, th, SX, GROUND + 4, shake_ang(t, th) + wang * 0.35, fold_amt(t, th))
    if t >= rt - 0.05:
        p = pop_amt(t, th)
        st = window_amt(t, nt, verse_e(th), 0.2)
        a = 5 * math.sin(t * 5) * st
        k = 0.4 + 0.6 * min(1.05, p)
        draw_flam(img, t, SX, GROUND, k, 1.0, a, 30 * pulse(t, [rt], 0.45), joy=t < rt + 0.8)
    pl, lean, flip = 0, 0, None
    if wt1(th, 0, "standing") - 0.1 <= t < wt1(th, 1, "hold"):
        pl, flip = 18 * lift, 120
    if wob > 0: lean = wang * 1.4
    hold = window_amt(t, wt1(th, 1, "hold"), line_e(th, 1) + 0.2, 0.15)
    if hold > 0: flip, pl = 150, 18
    st = window_amt(t, nt, verse_e(th), 0.2)
    if st > 0: flip, pl, lean = 120, 18, 6 * math.sin(t * 5)
    if line_t(th, 2) - 0.1 <= t < rt: flip, lean = 5, 8 * math.sin(t * 4)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, lean=lean, lift=pl + 24 * pulse(t, [rt], 0.45), joy=(rt <= t < rt + 0.9) or hold > 0.5)
    burst(img, t, wt1(th, 0, "tall"), "TALL!", 720, 600, WHITE, 0.7, 84)
    burst(img, t, wt1(th, 0, "one"), "ONE LEG!", 720, 640, (255, 160, 205), 0.9, 84)
    for k, s0 in enumerate(word_times(th, 1, "wobble")): burst(img, t, s0, "WOBBLE!", [560, 860][k], [600, 660][k], YEL, 0.7, 78)
    burst(img, t, wt1(th, 1, "still"), "STILL!", 720, 620, WHITE, 0.8, 90)
    burst(img, t, rt, "FLAMINGO!", 700, 620, (255, 150, 200), 0.9, 110)
    verse_common(img, t, th)
    draw_label(img, t, th)

def grass_front(img, t, x0, x1, base, wave_t0=None, wave_t1=None):
    d = ImageDraw.Draw(img)
    for j, x in enumerate(range(int(x0), int(x1), 26)):
        sway = 0.0
        if wave_t0 is not None:
            a = window_amt(t, wave_t0, wave_t1, 0.2)
            sway = 26 * a * math.sin(2 * math.pi * ((t - wave_t0) * 1.6 - (x - x0) / 260))
        hgt = 120 + 26 * ((j * 37) % 5) / 4
        col = [(70, 160, 70), (95, 185, 80), (80, 170, 75)][j % 3]
        d.polygon([(x - 18, base), (x + 18, base), (x + sway + 4, base - hgt)], fill=col)

def tail_tip(img, t, x, base, amt):
    if amt <= 0.01: return
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(20):
        u = i / 19
        pts.append((x + 34 * math.sin(t * 9 - u * 4) * u, base - 240 * amt * u))
    for i, (px, py) in enumerate(pts):
        r = 30 - 19 * i / 19 + 5
        d.ellipse([px - r, py - r, px + r, py + r], fill=DEEP)
    for i, (px, py) in enumerate(pts):
        r = 30 - 19 * i / 19
        d.ellipse([px - r, py - r, px + r, py + r], fill=(120, 215, 60))
    for i in (3, 8, 13):
        px, py = pts[i]; d.ellipse([px - 10, py - 12, px + 10, py + 4], fill=(255, 220, 80))

def scene_snake(img, t):
    th = "snake"
    rt, nt = reveal_t(th), now_t(th)
    l0, l0e = line_t(th, 0), line_e(th, 0) + 0.2
    hiss = word_times(th, 1, "hiss")
    if t < rt + 0.4:
        draw_screen(img, t, th, SX, GROUND + 4, shake_ang(t, th), fold_amt(t, th))
        # forked tongue peeking out the right edge on "hiss"
        tg = max(pulse(t, hiss, 0.4), 0)
        if tg > 0 and t < rt:
            d = ImageDraw.Draw(img); x0 = SX + 228; y = GROUND - 300; tx = x0 + 70 * tg
            d.line([(x0 - 10, y), (tx, y)], fill=DEEP, width=16)
            d.line([(x0 - 10, y), (tx, y)], fill=(235, 50, 70), width=10)
            for dy in (-1, 1):
                d.line([(tx - 2, y), (tx + 24, y + dy * 18)], fill=(235, 50, 70), width=9)
            for j in range(3):
                a = 1 - prog(t, max([h for h in hiss if h <= t] or [t]) + 0.1 * j, 0.5)
                if 0 < a < 1:
                    d.arc([tx + 10 + 30 * j, y - 40 - 10 * j, tx + 50 + 30 * j, y + 40 + 10 * j], -50, 50, fill=WHITE, width=6)
        f = fold_amt(t, th)
        tail_tip(img, t, SX - 140 + 40 * math.sin(t * 2), GROUND - 40, window_amt(t, l0 - 0.1, line_e(th, 1) + 0.3, 0.25) * (1 - f))
        if f < 1: grass_front(img, t, SX - 250 + 300 * f, SX + 250, GROUND + 20, l0 - 0.1, l0e)
    if t >= rt - 0.05:
        p = pop_amt(t, th)
        wg = window_amt(t, nt, verse_e(th), 0.2)
        k = 0.4 + 0.6 * min(1.05, p)
        draw_snake(img, t, SX - 20, GROUND, k, int(t * 20) if wg > 0.1 else 0, 1.0 if pulse(t, [rt + 0.2], 0.5) > 0 else 0.0,
                   1.0 + 0.5 * wg, 30 * pulse(t, [rt], 0.45), joy=t < rt + 0.8)
    lean, flip, pl = 0, None, 0
    wig = max(window_amt(t, l0 - 0.1, l0e, 0.2), window_amt(t, nt, verse_e(th), 0.2))
    if wig > 0: lean, flip, pl = 12 * math.sin(t * 11) * wig, 60, -6 * wig
    if line_t(th, 1) - 0.1 <= t < wt1(th, 1, "hiss"): flip = 5
    if line_t(th, 2) - 0.1 <= t < rt: flip, lean = 5, 8 * math.sin(t * 4)
    draw_pip(img, t, PX - 10, PG, PS, flip_override=flip, lean=lean, lift=pl + 24 * pulse(t, [rt], 0.45), joy=rt <= t < rt + 0.9)
    for k, s0 in enumerate(word_times(th, 0, "wiggle")): burst(img, t, s0, "WIGGLE!", [580, 860][k], [620, 680][k], (150, 230, 110), 0.7, 80)
    burst(img, t, wt1(th, 1, "long"), "LONG!", 640, 620, WHITE, 0.6, 80)
    burst(img, t, wt1(th, 1, "low"), "LOW!", 820, 660, WHITE, 0.6, 80)
    for k, s0 in enumerate(hiss): burst(img, t, s0, "HISS!", [700, 880][k], [600, 540][k], (150, 230, 110), 0.7, 90)
    burst(img, t, rt, "SNAKE!", 720, 640, (140, 225, 110), 0.9, 120)
    verse_common(img, t, th)
    draw_label(img, t, th)

def flipper_tip(img, x, y, side, ang):
    lay = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(80, 80), (80 + side * 70, 60), (80 + side * 74, 92), (80, 100)], fill=NAVY)
    r = lay.rotate(ang * side, resample=Image.BICUBIC)
    comp(img, r, x - 80, y - 80)

def scene_pip(img, t):
    th = "pip"
    rt, nt = reveal_t(th), now_t(th)
    l0, l0e = line_t(th, 0), line_e(th, 0) + 0.2
    wad = window_amt(t, l0 - 0.1, l0e, 0.2)
    sld = wt1(th, 1, "slide")
    # friends who guess
    fin = t >= rt
    wd2 = window_amt(t, nt, verse_e(th), 0.2)
    hop = 22 * pulse(t, [rt], 0.45) + 14 * wd2 * abs(math.sin(math.pi * t / (2 * E)))
    draw_bunny(img, t, 190, GROUND + 10, 0.8, "up" if (fin and pulse(t, [rt], 0.9) > 0) else ("hold" if line_t(th, 2) - 0.1 <= t < rt else "down"), hop)
    draw_chick(img, t, 390, GROUND + 12, 0.7, fin and pulse(t, [rt], 0.9) > 0, hop * 0.8)
    if t < rt + 0.4:
        tilt = 12 * math.sin(2 * math.pi * (t - l0) / (2 * E)) * wad
        dxw = 22 * math.sin(2 * math.pi * (t - l0) / (2 * E)) * wad
        dsl = 40 * math.sin(math.pi * prog(t, sld, 0.6))
        draw_pip(img, t, SX + dxw + dsl, GROUND, 0.92, bob_amp=4, sway=0, flip_override=35, lean=tilt, mouth=False, no_shadow=True)
        flap = max(pulse(t, [wt1(th, 1, "flappy"), wt1(th, 1, "flippers")], 0.4), 0)
        fw = window_amt(t, line_t(th, 1) - 0.1, wt1(th, 1, "slide"), 0.15)
        draw_screen(img, t, th, SX, GROUND + 4, shake_ang(t, th) + tilt * 0.12, fold_amt(t, th))
        if fw > 0 and t < rt:
            for side in (-1, 1):
                flipper_tip(img, SX + side * (240 + 10 * fw), GROUND - 260, side, 25 * flap - 10)
        if sld <= t < sld + 0.8:
            d = ImageDraw.Draw(img); q = prog(t, sld, 0.8)
            for j in range(3):
                y = GROUND - 10 + j * 10
                d.line([(SX - 200 + 300 * q - 60 * j, y), (SX - 60 + 300 * q - 60 * j, y)], fill=WHITE, width=6)
    if t >= rt - 0.05:
        p = pop_amt(t, th)
        dxp = 30 * math.sin(2 * math.pi * (t - nt) / (2 * E)) * wd2
        lean = 12 * math.sin(2 * math.pi * (t - nt) / (2 * E)) * wd2
        draw_pip(img, t, SX + dxp, GROUND, 0.92 * (0.5 + 0.5 * min(1.04, p)), flip_override=150 if t < nt else 60, lean=lean,
                 joy=t < nt + 0.6, lift=40 * pulse(t, [rt], 0.5))
    for k, s0 in enumerate(word_times(th, 0, "waddle")): burst(img, t, s0, "WADDLE!", [600, 860][k], [620, 680][k], (130, 195, 255), 0.7, 80)
    burst(img, t, wt1(th, 1, "flappy"), "FLAP!", 560, 600, WHITE, 0.6, 84)
    burst(img, t, wt1(th, 1, "flippers"), "FLAP!", 900, 640, WHITE, 0.6, 84)
    burst(img, t, sld, "SLIDE!", 760, 640, (200, 235, 255), 0.8, 96)
    burst(img, t, rt, "IT'S PIP!", 720, 640, (130, 195, 255), 1.0, 110)
    hearts_up(img, t, wt1(th, 3, "pip"), SX, 900, 1.3, 6, 77, (130, 195, 255))
    verse_common(img, t, th)
    draw_label(img, t, th)

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    # mystery mover behind the purple screen: crab claws poke out on each title word
    snap = pulse(t, TITLE_T, 0.3)
    reach = smooth(prog(t, TITLE_T[0] - 0.2, 0.3))
    draw_crab(img, t, SX, GROUND, 1.0, snap, reach, int(t * 16), sh=False)
    draw_screen(img, t, "intro", SX, GROUND + 4, 2.5 * math.sin(t * 6) * smooth(prog(t, 0.3, 0.4)), 0.0)
    qa = pop_in(t, TITLE_T[4], 0.4)
    if qa > 0.01:
        for k in range(3):
            x = SX - 140 + 140 * k
            outlined(ImageDraw.Draw(img), (x, 560 + 14 * math.sin(t * 6 + k)), "?", font(int(80 * qa) + 2, True),
                     [YEL, PINK, PIPC][k], stroke=DEEP, sw=7, anchor="mm")
    d = ImageDraw.Draw(img)
    outlined(d, (540, 175), "WHO MOVES", fit_font(d, "WHO MOVES", int(150 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 330), "LIKE THIS?", fit_font(d, "LIKE THIS?", int(150 * sc), 1000), (255, 150, 200), stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 450), "guess the animal · copy the move!", fit_font(d, "guess the animal · copy the move!", 54, 940), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    dx = 40 * math.sin(2 * math.pi * (t - TITLE_T[0]) / (2 * E)) * smooth(prog(t, TITLE_T[0], 0.3))
    draw_pip(img, t, PX + dx, PG, PS, flip_override=120 if t >= TITLE_T[4] else 60, joy=t >= TITLE_T[6], lift=30 * pulse(t, [TITLE_T[6]], 0.45))
    twinkles(img, t, TITLE_T[6], (120, 640, 980, 1000), 12, 1.6, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    global CONF_COLS
    end_t = 20 * BAR
    oh = outro_hits()
    d = ImageDraw.Draw(img)
    fin = t >= oh["w1"]
    sc_amt = window_amt(t, oh["scuttle"], end_t + 3, 0.2)
    cx = 185 + 30 * math.sin(2 * math.pi * t / (2 * E)) * sc_amt
    draw_crab(img, t, cx, GROUND, 0.52, 0.5 + 0.5 * math.sin(t * 9) * sc_amt, 0.3, int(t * 16) if sc_amt > 0 else 0,
              26 * pulse(t, [oh["scuttle"], oh["love"]], 0.45), joy=fin)
    st_amt = smooth(prog(t, oh["stand"] - 0.1, 0.3))
    draw_flam(img, t, 415, GROUND, 0.66, st_amt, 4 * math.sin(t * 5) * st_amt, 26 * pulse(t, [oh["stand"], oh["love"]], 0.45), joy=fin)
    wg = smooth(prog(t, oh["wiggle"] - 0.1, 0.3))
    draw_snake(img, t, 640, GROUND, 0.58, int(t * 20) if wg > 0 else 0, 0.0, 1.0 + 0.5 * wg, 26 * pulse(t, [oh["wiggle"], oh["love"]], 0.45), joy=fin)
    wd = smooth(prog(t, oh["w1"] - 0.1, 0.3))
    lean = 12 * math.sin(2 * math.pi * (t - oh["w1"]) / (2 * E)) * wd
    draw_pip(img, t, 860, GROUND + 5, 0.74, flip_override=150 if t >= oh["love"] and t < end_t + 2 else (120 if t >= end_t else 60),
             lean=lean, joy=fin, lift=26 * pulse(t, [oh["love"]], 0.45))
    d = ImageDraw.Draw(img)
    CONF_COLS = [PINK, (255, 120, 100), YEL, (140, 225, 110), PIPC, BUNC]
    confetti(img, t, oh["love"], 2.6, 42, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    hearts_up(img, t, oh["love"], 540, 1000, 1.4, 8, 131, (255, 150, 190))
    twinkles(img, t, oh["you"], (250, 600, 850, 900), 12, 1.4, 121)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 130), "GREAT MOVING!", fit_font(d, "GREAT MOVING!", int(116 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        words = [("Scuttle", oh["scuttle"], (255, 140, 120)), ("Stand", oh["stand"], (255, 160, 205)),
                 ("Wiggle", oh["wiggle"], (150, 230, 110)), ("Waddle", oh["w1"], (130, 195, 255))]
        f = font(58, True); x = 540 - sum(d.textlength(w, font=f) for w, _, _ in words) / 2 - 1.5 * 40
        for w, st, c in words:
            on = t >= st
            pop = -12 * math.sin(math.pi * (t - st) / 0.25) if on and t - st < 0.25 else 0
            outlined(d, (x, 250 + pop), w, f, c if on else WHITE, stroke=DEEP, sw=7, anchor="lm")
            x += d.textlength(w, font=f) + 40
        outlined(d, (540, 345), "crab · flamingo · snake · penguin", fit_font(d, "crab · flamingo · snake · penguin", 48, 960), WHITE, stroke=DEEP, sw=6, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"crab": scene_crab, "flam": scene_flam, "snake": scene_snake, "pip": scene_pip}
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
