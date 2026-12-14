"""Sing with Pip #58 — "Animal Riddles with Pip!" — original GUESS-THE-ANIMAL riddle song (owl, giraffe, frog, elephant).
Original rhyme, original tune (Db major, 70 BPM, "quiz-show vibes & pizzicato": tremolo vibraphone comping, pizzicato
walking bass, soft kick 1+3, brushed swishes + finger snaps 2+4, muted-trumpet answer licks, woodblock "thinking clock"
tick-tock under every "Who am I?" line, harp glissando + cymbal swell + trumpet ta-da on every reveal).
Verses I-iii-IV/V-I (Db-Fm-Gb/Ab-Db), intro IV-V, outro IV-V-I.
Intro hook = 4 jigsaw pieces fly in and CLICK into a golden marquee frame, making a big "?" card.
Riddles (no refrain): each verse has 3 clue lines, one jigsaw piece per clue lands in the frame (the clue part is ringed),
line 3 ends "Who am I?" (thinking clock, "?" bubbles), line 4 "Yes, a ...!" — last piece CLICKs, seams vanish,
the picture comes ALIVE (owl flaps & flies, giraffe munches leaves, frog catches the fly & hops, elephant sprays & waves).
NEW kit: jigsaw masks with tabs (2x2), marquee frame with chasing bulbs, quiz stage with sunburst, RIDDLE strip,
original owl / giraffe / frog / elephant pictures. Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
THEMES = ["owl", "giraffe", "frog", "elephant"]
TNAME = {"owl": "RIDDLE 1", "giraffe": "RIDDLE 2", "frog": "RIDDLE 3", "elephant": "RIDDLE 4"}
ANAME = {"owl": "OWL", "giraffe": "GIRAFFE", "frog": "FROG", "elephant": "ELEPHANT"}
TCOL = {"owl": LAV, "giraffe": (255, 185, 60), "frog": (110, 220, 110), "elephant": ICE}
SUB = {"owl": ["Clue 1: big, round eyes!", "Clue 2: awake at night!", "Clue 3: Hoo, hoo, hoo!", "It's an OWL!"],
       "giraffe": ["Clue 1: spots, spots, spots!", "Clue 2: a long, long neck!", "Clue 3: eats leaves up high!", "It's a GIRAFFE!"],
       "frog": ["Clue 1: green, says ribbit!", "Clue 2: lives by a pond!", "Clue 3: catches flies!", "It's a FROG!"],
       "elephant": ["Clue 1: big, flappy ears!", "Clue 2: a long trunk!", "Clue 3: stomp, stomp!", "It's an ELEPHANT!"]}
# which jigsaw piece (0 TL, 1 TR, 2 BL, 3 BR) lands on each line
ORDER = {"owl": [0, 1, 2, 3], "giraffe": [3, 1, 0, 2], "frog": [0, 2, 1, 3], "elephant": [0, 1, 2, 3]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Db major; line chords Db | Fm | Gb-Ab | Db)
M1 = ["C#5", "C#5", "D#5", "F5", "G#5", "F5", "D#5"]
M2 = ["F5", "G#5", "F5", "C5", "G#4", "C5", "D#5"]
M3 = ["F#4", "A#4", "C#5", "D#5", "C5", "D#5", "G#5"]
M4 = ["F5", "D#5", "C#5", "G#4", "A#4", "C5", "C#5"]
MO1 = ["A#4", "C#5", "F#5", "F5", "D#5", "C#5", "A#4"]
MO2 = ["C5", "D#5", "G#5", "F5", "D#5", "C5", "C#5"]
VERSES = [
    ("owl", ["I have big eyes, round and bright,", "I stay up all through the night.",
             "Hoo, hoo, hoo! Now, who am I?", "Yes, an owl! Now watch me fly!"]),
    ("giraffe", ["I have spots from head to toe,", "and a long, long neck, you know!",
                 "Munch the tree~tops! Who am I?", "Yes, a gi-raffe, tall and high!"]),
    ("frog", ["I say rib-bit, I am green,", "hop-ping where the pond is clean.",
              "Catch a fly! Now, who am I?", "Yes, a frog! Splash, hop, oh my!"]),
    ("elephant", ["I have big ears, flap, flap, flap,", "and a long trunk, swish and splash.",
                  "I go stomp, stomp! Who am I?", "Yes, an el-e-phant! Wave hi!"]),
]
OUTRO = ["Owl, gi-raffe, frog, el-e-phant,", "you guessed them all! Clap, clap, clap!"]
TITLE_WORDS = ["Animal", "riddles", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("owl", 2, 6), ("giraffe", 6, 10), ("frog", 10, 14), ("elephant", 14, 18), ("outro", 18, 21)]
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

def outro_hits():
    return dict(owl=wt1("outro", 0, "owl"), giraffe=wt1("outro", 0, "giraffe"), frog=wt1("outro", 0, "frog"),
                elephant=wt1("outro", 0, "elephant"), all=wt1("outro", 1, "all"),
                claps=[wt1("outro", 1, "clap", k) for k in range(3)], end=line_e("outro", 1))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def kf(t, pts, before=None):
    if t <= pts[0][0]: return pts[0][1] if before is None else before
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return va + (vb - va) * _sm((t - a) / max(1e-6, b - a))
    return pts[-1][1]

# ---------------------------------------------------------------- jigsaw schedule
FLY = 0.55
def piece_start(th, role):
    if role == 3: return wt1(th, 3, "yes") - 0.25
    return line_t(th, role) + 0.05
def piece_land(th, role): return piece_start(th, role) + FLY
def reveal_t(th): return piece_land(th, 3)

def sfx_events():
    ev = []
    for th in THEMES:
        for r in range(4):
            ev.append((piece_land(th, r), ("click", r)))
        ev.append((reveal_t(th) + 0.02, ("tada", THEMES.index(th))))
        ev.append((line_t(th, 2), ("clock", line_e(th, 2) - line_t(th, 2) + 0.2)))
    ev += [(wt1("owl", 0, "eyes"), ("ding", 0)), (wt1("owl", 1, "night"), ("chimes", 0))]
    for k in range(3): ev.append((wt1("owl", 2, "hoo", k) + 0.25, ("hoot", k)))
    for k in range(3): ev.append((wt1("owl", 3, "fly") + k * 0.28, ("flap", k)))
    ev.append((wt1("giraffe", 0, "spots"), ("ding", 1)))
    ev.append((wt1("giraffe", 1, "long", 0), ("slide", 0)))
    for k in range(3): ev.append((wt1("giraffe", 2, "munch") + k * 0.18, ("crunch", k)))
    ev.append((wt1("giraffe", 3, "tall"), ("slide", 1)))
    ev.append((wt1("frog", 0, "ribbit") + 0.2, ("croak", 0)))
    ev.append((wt1("frog", 1, "hopping"), ("boing", 0)))
    ev.append((line_t("frog", 2) - 0.2, ("buzz", line_e("frog", 2) - line_t("frog", 2) + 0.4)))
    ev.append((wt1("frog", 3, "splash"), ("splash", 0)))
    ev.append((wt1("frog", 3, "hop"), ("boing", 1)))
    for k in range(3): ev.append((wt1("elephant", 0, "flap", k), ("flap", k)))
    ev.append((wt1("elephant", 1, "splash"), ("splash", 1)))
    for k in range(2): ev.append((wt1("elephant", 2, "stomp", k), ("stomp", k)))
    ev.append((wt1("elephant", 3, "elephant") + 0.3, ("toot", 0)))
    oh = outro_hits()
    for k, st in enumerate(oh["claps"]): ev.append((st, ("clap", k)))
    ev.append((oh["all"], ("chimes", 1)))
    ev.append((oh["end"] + 0.1, ("tada", 4)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(58)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def vibes(m, d=1.4):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9)
        y += 0.1 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t * 30)
        return y * (1 + 0.3 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def pizz(m, d=0.5):
        f = midi_f(m); P = max(2, int(SR / f)); L = int(d * SR)
        buf = list(np.random.default_rng(m + 7).uniform(-1, 1, P))
        y = np.zeros(L)
        for i in range(L):
            j = i % P; v = buf[j]; y[i] = v
            buf[j] = 0.492 * (v + buf[(j + 1) % P])
        y = np.convolve(y, np.ones(4) / 4, "same")
        t = np.arange(L) / SR
        return y * np.exp(-t * 6) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def harp(m, d=0.9):
        f = midi_f(m); P = max(2, int(SR / f)); L = int(d * SR)
        buf = list(np.random.default_rng(m + 99).uniform(-1, 1, P))
        y = np.zeros(L)
        for i in range(L):
            j = i % P; v = buf[j]; y[i] = v
            buf[j] = 0.4985 * (v + buf[(j + 1) % P])
        return y * np.clip((d - np.arange(L) / SR) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def trumpet(m, d=0.35):
        t = T(d); f = midi_f(m) * (1 + 0.004 * np.sin(2 * np.pi * 6 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        wah = 0.3 + 0.7 * np.minimum(1, t / 0.08)
        y = sum(np.sin(k * ph) / k * np.exp(-k * (1.3 - wah)) for k in range(1, 9))
        return y * env_ad(t, d, 0.02, 0.08)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 60 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12):
        return np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def snap(k=0):
        t = T(0.08); return noise_hp(0.08, 3, 40 + k) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def brush(k=0):
        t = T(0.25); return noise_hp(0.25, 6, 60 + k) * np.sin(np.pi * t / 0.25) ** 2 * 0.5
    @functools.lru_cache(None)
    def ride(k=0):
        t = T(0.2); x = noise_hp(0.2, 2, 80 + k)
        return x * np.exp(-t * 18) * 0.5
    @functools.lru_cache(None)
    def wblock(hi=True):
        t = T(0.09); f = 1250 if hi else 900
        return np.sin(2 * np.pi * f * t) * np.exp(-t * 60)
    def cymbal_swell(d=0.7):
        t = T(d); return noise_hp(d, 2, 7) * (t / d) ** 2 * 0.6
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def hoot(f0=420):
        t = T(0.4); f = f0 * (1 + 0.03 * np.sin(2 * np.pi * 5 * t)) * (1 - 0.08 * t / 0.4)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.4) ** 1.5
    def whoosh(d=0.3):
        t = T(d); return noise_lp(d, 8) * np.sin(np.pi * t / d) ** 2 * 2.0
    def slide(up=True, d=0.6):
        t = T(d); f = (500 + 900 * (t / d)) if up else (1400 - 900 * (t / d))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, d, 0.03, 0.1)
    def crunch(k):
        t = T(0.12); return noise_hp(0.12, 3, 200 + k) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t))) * np.exp(-t * 25)
    def croak():
        t = T(0.45); f = 110 + 30 * np.sin(np.pi * t / 0.45)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t)))
        y = np.convolve(y, np.ones(20) / 20, "same")
        return y * env_ad(t, 0.45, 0.02, 0.1)
    def boing(d=0.45):
        t = T(d); f = 180 + 260 * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def buzz(d):
        t = T(d); f = 210 + 25 * np.sin(2 * np.pi * 3 * t)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); y = np.convolve(y, np.ones(10) / 10, "same")
        return y * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t) ** 2) * env_ad(t, d, 0.1, 0.2)
    def splash():
        t = T(0.7); return noise_lp(0.7, 3) * np.exp(-t * 5) * np.minimum(1, t / 0.01) * 1.2
    def thump():
        t = T(0.35); f = 45 + 50 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    def toot():
        t = T(0.8); f = midi_f(N["C#5"]) * (0.8 + 0.25 * np.minimum(1, t / 0.15)) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * ph) / k for k in range(1, 8))
        return y * env_ad(t, 0.8, 0.04, 0.2)
    def clapS(k):
        t = T(0.14); return noise_hp(0.14, 3, 300 + k) * (np.exp(-t * 35) + 0.5 * np.exp(-np.maximum(0, t - 0.012) * 35) * (t > 0.012))
    def click():
        t = T(0.06); return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) + noise_hp(0.06, 2, 3) * np.exp(-t * 150) * 0.6
    def chimes_up(st, g=0.03):
        for j, m in enumerate([N["C#6"], N["F6"], N["G#6"], N["C#7"]]): add(vibes(m, 0.8), st + j * 0.07, g)
    def gliss(st, g=0.05):
        sc = [N[x] for x in ("C#5", "D#5", "F5", "F#5", "G#5", "A#5", "C6", "C#6", "D#6", "F6")]
        for j, m in enumerate(sc): add(harp(m, 0.8), st + j * 0.035, g)

    # Db major: I-iii-IV/V-I per verse
    CH = {"Db": (61, 65, 68), "Fm": (60, 65, 68), "Gb": (61, 66, 70), "Ab": (60, 63, 68), "Bbm": (61, 65, 70)}
    RT = {"Db": 37, "Fm": 41, "Gb": 42, "Ab": 44, "Bbm": 46}
    bars = [["Gb"], ["Ab"]] + [["Db"], ["Fm"], ["Gb", "Ab"], ["Db"]] * 4 + [["Gb"], ["Ab"], ["Db"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for hi, ch in enumerate(chs):
                hb = t0 + hi * 4 * E; span = 8 // len(chs)
                cv = CH[ch]; rt = RT[ch]
                # vibes comping (off-beat chords)
                for k in range(1, span, 2):
                    for j, m in enumerate(cv): add(vibes(m + 12, 1.0), hb + k * E + j * 0.008, 0.028)
                if b >= 1 or hi == 1:
                    walk = [rt, rt + 4 if ch in ("Db", "Gb", "Ab") else rt + 3, rt + 7, rt + 9][: span // 2 * 1 + (span // 2)]
                    for k in range(span // 2):
                        add(pizz(walk[k % len(walk)], 0.6), hb + k * 2 * E, 0.32 if k == 0 else 0.22)
            if b >= 1:
                add(kick(), t0, 0.16); add(kick(), t0 + 4 * E, 0.12)
                if role == 2:   # thinking clock: woodblock tick-tock 8ths
                    for k in range(8): add(wblock(k % 2 == 0), t0 + k * E, 0.06)
                else:
                    add(snap(0), t0 + 2 * E, 0.12); add(snap(1), t0 + 6 * E, 0.12)
                    add(brush(b % 3), t0 + 2 * E - 0.05, 0.05); add(brush((b + 1) % 3), t0 + 6 * E - 0.05, 0.05)
                    for k in range(4):   # swung ride
                        add(ride(k), t0 + k * 2 * E, 0.05); add(ride(k + 4), t0 + k * 2 * E + E * 1.33, 0.03)
            if role in (0, 1) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[2] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 12]
                for j, m in enumerate(lick): add(trumpet(m, 0.22 if j < 3 else 0.4), t0 + 6 * E + j * (E * 0.5), 0.035)
        else:
            for j, m in enumerate((61, 65, 68, 73, 77, 80, 85)): add(vibes(m, 1.6), t0 + j * 0.06, 0.05)
            add(pizz(37, 1.0), t0, 0.35); add(kick(), t0, 0.15); add(cymbal(1.5), t0, 0.05)
    # intro hook: drum-roll swell, 4 jigsaw CLICKs, vibes run, trumpet "ta-da"
    for k in range(16): add(snap(k % 2), 0.05 + k * 0.045, 0.03 + 0.004 * k)
    add(cymbal_swell(0.75), 0.0, 0.05)
    for k in range(4):
        add(click(), TITLE_T[k] + 0.02, 0.12)
        add(vibes(N["C#6"] + [0, 4, 7, 12][k], 0.8), TITLE_T[k], 0.04)
    for j, m in enumerate(("G#4", "C#5", "F5", "G#5")): add(trumpet(N[m], 0.2 if j < 3 else 0.5), 0.8 + j * 0.11, 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "click": add(click(), st, 0.12); add(vibes(N["G#5"] + [0, 2, 4, 5][arg], 0.6), st, 0.025)
        elif kind == "tada":
            gliss(st - 0.4, 0.035); add(cymbal_swell(0.4), st - 0.4, 0.05); add(cymbal(1.2), st, 0.05)
            for j, m in enumerate(("C#5", "F5", "G#5", "C#6")): add(trumpet(N[m], 0.16 if j < 3 else 0.55), st + j * 0.1, 0.045)
        elif kind == "clock": pass
        elif kind == "ding": add(vibes(N["C#6"], 1.2), st, 0.05); add(vibes(N["G#6"], 1.2), st + 0.1, 0.03)
        elif kind == "chimes": chimes_up(st, 0.025)
        elif kind == "hoot": add(hoot(380 if arg < 2 else 330), st, 0.035)
        elif kind == "flap": add(whoosh(0.25), st, 0.06)
        elif kind == "slide": add(slide(True, 0.6), st, 0.025)
        elif kind == "crunch": add(crunch(arg), st, 0.07)
        elif kind == "croak": add(croak(), st, 0.035)
        elif kind == "boing": add(boing(), st, 0.06)
        elif kind == "buzz": add(buzz(arg), st, 0.012)
        elif kind == "splash": add(splash(), st, 0.07)
        elif kind == "stomp": add(thump(), st, 0.25)
        elif kind == "toot": add(toot(), st, 0.04)
        elif kind == "clap": add(clapS(arg), st, 0.12)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(vibes(N[m], 0.8), L["syl"][k], 0.10)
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

# ---------------------------------------------------------------- Riddle kit (NEW original designs)
P = 480                      # picture size inside the frame
OX, OY = 360, 450            # picture top-left on screen
FCX, FCY = OX + P // 2, OY + P // 2
FB = 34                      # frame border
TAB_R = 0.11 * P

def _quad(p):
    return ((p % 2) * P / 2, (p // 2) * P / 2, (p % 2 + 1) * P / 2, (p // 2 + 1) * P / 2)

TABS = [(0, 1, P / 2 + 0.6 * TAB_R, P / 4), (3, 2, P / 2 - 0.6 * TAB_R, 3 * P / 4),
        (0, 2, P / 4, P / 2 + 0.6 * TAB_R), (3, 1, 3 * P / 4, P / 2 - 0.6 * TAB_R)]

def _build_masks():
    ss = 2; n = P * ss
    yy, xx = np.mgrid[0:n, 0:n] / ss
    out = []
    for p in range(4):
        x0, y0, x1, y1 = _quad(p)
        m = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
        for own, intr, cx, cy in TABS:
            c = (xx - cx) ** 2 + (yy - cy) ** 2 <= TAB_R ** 2
            if own == p: m |= c
            elif intr == p: m &= ~c
        im = Image.fromarray((m * 255).astype(np.uint8), "L").resize((P, P), Image.LANCZOS)
        out.append(im)
    return out
MASKS = _build_masks()
MASK_NP = [np.asarray(m, dtype=np.float32) / 255 for m in MASKS]
BBOX = [m.getbbox() for m in MASKS]

def _seam(p, col=(30, 30, 70), a=200):
    m = MASKS[p]
    edge = np.asarray(m, dtype=np.int16) - np.asarray(m.filter(ImageFilter.MinFilter(5)), dtype=np.int16)
    arr = np.zeros((P, P, 4), np.uint8); arr[..., :3] = col
    arr[..., 3] = np.clip(edge * a / 255, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
SEAMS = [_seam(p) for p in range(4)]
SEAMS_W = [_seam(p, (255, 255, 255), 120) for p in range(4)]

@functools.lru_cache(None)
def slot_img(col):
    im = Image.new("RGBA", (P, P), (38, 48, 100, 255))
    d = ImageDraw.Draw(im)
    for k in range(0, P, 40):
        d.line([(k, 0), (k + P, P)], fill=(48, 60, 118), width=14)
    for p in range(4): im.alpha_composite(SEAMS_W[p])
    outlined(d, (P / 2, P / 2 + 10), "?", font(300, True), col, stroke=(255, 255, 255), sw=10, anchor="mm")
    return im

def masked(pic, mask):
    lay = pic.copy(); lay.putalpha(mask); return lay

def union_mask(ps):
    if not ps: return None
    a = np.zeros((P, P), np.float32)
    for p in ps: a = np.maximum(a, MASK_NP[p])
    return Image.fromarray((a * 255).astype(np.uint8), "L")

def with_alpha(im, k):
    if k >= 0.999: return im
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda v: int(v * k))))

PIECE_FROM = [(1180, 300, -220), (1220, 520, 260), (-160, 560, -240), (1200, 760, 200)]

def assemble(img, pic, placed, flying, seam_a, col, dx=0, dy=0):
    """placed: list of piece ids; flying: list of (piece, q 0..1)."""
    comp(img, slot_img(col), OX + dx, OY + dy)
    if placed:
        img.alpha_composite(masked(pic, union_mask(placed)), (int(OX + dx), int(OY + dy)))
        if seam_a > 0:
            for p in placed: comp(img, with_alpha(SEAMS[p], seam_a), OX + dx, OY + dy)
    for p, q in flying:
        bb = BBOX[p]
        spr = masked(pic, MASKS[p]).crop(bb)
        seam = SEAMS[p].crop(bb); spr.alpha_composite(seam)
        tx, ty = OX + (bb[0] + bb[2]) / 2, OY + (bb[1] + bb[3]) / 2
        sx, sy, a0 = PIECE_FROM[p]
        e = _sm(q)
        x = sx + (tx - sx) * e; y = sy + (ty - sy) * e - 160 * math.sin(math.pi * e)
        sc = 1.18 - 0.18 * e
        if sc != 1.0: spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.LANCZOS)
        sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.split()[3].point(lambda v: v * 60 // 255))
        put(img, sh, x + 16 * (1 - e), y + 22 * (1 - e), a0 * (1 - e))
        put(img, spr, x, y, a0 * (1 - e))

# ---------------------------------------------------------------- marquee frame
def bulb_pts():
    pts = []
    x0, y0, x1, y1 = OX - FB / 2, OY - FB / 2, OX + P + FB / 2, OY + P + FB / 2
    per = 2 * ((x1 - x0) + (y1 - y0)); n = 40
    for k in range(n):
        s = per * k / n
        if s < x1 - x0: pts.append((x0 + s, y0))
        elif s < (x1 - x0) + (y1 - y0): pts.append((x1, y0 + s - (x1 - x0)))
        elif s < 2 * (x1 - x0) + (y1 - y0): pts.append((x1 - (s - (x1 - x0) - (y1 - y0)), y1))
        else: pts.append((x0, y1 - (s - 2 * (x1 - x0) - (y1 - y0))))
    return pts
BULBS = bulb_pts()

def draw_frame_static(d):
    x0, y0, x1, y1 = OX - FB, OY - FB, OX + P + FB, OY + P + FB
    # easel stand
    for lx in (OX + 90, OX + P - 90):
        d.polygon([(lx - 14, y1 - 10), (lx + 14, y1 - 10), (lx + 30 * (1 if lx > FCX else -1) + 14, 1120), (lx + 30 * (1 if lx > FCX else -1) - 14, 1120)], fill=(200, 140, 40))
    d.rounded_rectangle([x0 + 10, y0 + 14, x1 + 10, y1 + 14], 30, fill=(60, 40, 90))
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=(240, 180, 40))
    d.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], 26, outline=(255, 225, 120), width=4)
    d.rectangle([OX - 6, OY - 6, OX + P + 6, OY + P + 6], fill=(170, 110, 30))

def draw_bulbs(img, t, flash=0.0, dx=0, dy=0):
    d = ImageDraw.Draw(img)
    step = int(t * 7)
    for k, (x, y) in enumerate(BULBS):
        on = (k + step) % 3 == 0 or flash > 0 and int(t * 12) % 2 == 0
        x += dx; y += dy
        if on:
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 245, 170))
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=WHITE)
        else:
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(200, 150, 60))

# ---------------------------------------------------------------- pictures (original simple designs)
def _bez_line(d, s, pts, w0, w1, col):
    for i, (x, y) in enumerate(pts):
        w = w0 + (w1 - w0) * i / max(1, len(pts) - 1)
        d.ellipse([(x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s], fill=col)

def _rot(pts, cx, cy, a):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def _ell_pts(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]

def _eye(d, s, x, y, r, blink, iris=None, look=(0, 0)):
    if blink:
        d.arc([(x - r) * s, (y - r * 0.5) * s, (x + r) * s, (y + r * 0.7) * s], 200, 340, fill=INK, width=int(6 * s))
        return
    if iris:
        ell(d, s, (x - r, y - r, x + r, y + r), fill=iris)
        rr = r * 0.55
    else:
        ell(d, s, (x - r, y - r, x + r, y + r), fill=WHITE)
        rr = r * 0.6
    px, py = x + look[0] * r * 0.25, y + look[1] * r * 0.25
    ell(d, s, (px - rr, py - rr, px + rr, py + rr), fill=INK)
    ell(d, s, (px - rr * 0.1, py - rr * 0.75, px + rr * 0.55, py - rr * 0.15), fill=WHITE)

@functools.lru_cache(maxsize=4)
def _bg_pic(th):
    if th == "owl":
        im = vgrad((25, 35, 95), (85, 70, 155), P, P).convert("RGBA"); d = ImageDraw.Draw(im)
        rng = random.Random(5)
        for k in range(40):
            x, y = rng.uniform(0, P), rng.uniform(0, 300); r = rng.uniform(1.5, 3.5)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
        d.ellipse([340, 50, 440, 150], fill=(255, 245, 190))
        for cx, cy, r in ((370, 85, 10), (405, 115, 14), (382, 128, 7)): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 225, 160))
        for cx, cy, s in ((90, 300, 0.7), (400, 260, 0.6)):
            pine(d, cx, 470, s * 0.9, (35, 70, 90), False)
    elif th == "giraffe":
        im = vgrad((120, 195, 255), (215, 240, 255), P, P).convert("RGBA"); d = ImageDraw.Draw(im)
        sun(d, 410, 70, 34)
        cloud(d, 330, 170, 0.5)
        d.ellipse([-120, 380, 300, 620], fill=(120, 200, 100)); d.ellipse([200, 400, 640, 620], fill=(100, 185, 90))
        d.rectangle([60, 140, 86, 470], fill=(140, 95, 60))
        d.line([(73, 260), (20, 210)], fill=(140, 95, 60), width=14)
        flowers(d, 10, 440, 475, 4)
    elif th == "frog":
        im = vgrad((170, 225, 255), (225, 245, 255), P, P).convert("RGBA"); d = ImageDraw.Draw(im)
        cloud(d, 120, 80, 0.55)
        wat = vgrad((80, 170, 215), (40, 110, 175), P, P - 190)
        im.paste(wat, (0, 190)); d = ImageDraw.Draw(im)
        d.ellipse([-60, 160, 540, 215], fill=(95, 180, 220))
        rng = random.Random(8)
        for k in range(14):
            x, y = rng.uniform(0, P), rng.uniform(230, 470)
            d.line([(x - 20, y), (x + 20, y)], fill=(130, 200, 235), width=3)
        for cx, cy, rx, ry in ((70, 300, 60, 20), (420, 270, 52, 17)):
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(70, 170, 80))
            d.polygon([(cx, cy), (cx + rx, cy - 6), (cx + rx, cy + 6)], fill=(80, 165, 210))
        # water-lily flower
        for a in range(6):
            x = 70 + 16 * math.cos(a * math.pi / 3); y = 290 + 7 * math.sin(a * math.pi / 3)
            d.ellipse([x - 10, y - 8, x + 10, y + 8], fill=(255, 170, 200))
        d.ellipse([62, 284, 78, 296], fill=(255, 220, 90))
        d.ellipse([90, 400, 400, 470], fill=(70, 170, 80))
        d.polygon([(245, 435), (400, 425), (400, 445)], fill=(60, 130, 190))
    else:
        im = vgrad((255, 215, 160), (255, 240, 215), P, P).convert("RGBA"); d = ImageDraw.Draw(im)
        sun(d, 70, 70, 30, (255, 200, 80))
        cloud(d, 300, 80, 0.5)
        d.rectangle([0, 370, P, P], fill=(150, 205, 110))
        d.ellipse([-60, 340, 200, 400], fill=(150, 205, 110)); d.ellipse([260, 345, 560, 400], fill=(140, 198, 105))
        d.ellipse([300, 410, 480, 470], fill=(70, 150, 220)); d.ellipse([320, 418, 460, 452], fill=(110, 185, 240))
        for x in (30, 200, 260): d.polygon([(x, 380), (x + 8, 350), (x + 16, 380)], fill=(110, 180, 90))
    return im

@functools.lru_cache(maxsize=256)
def pic_owl(blink, wing, rise, hoo):
    im = _bg_pic("owl").copy()
    def f(d, s):
        line(d, s, [(0, 400), (160, 386), (330, 380), (480, 366)], (120, 80, 50), 28)
        for x, y in ((360, 368), (440, 358)):
            ell(d, s, (x - 20, y - 26, x + 20, y - 4), fill=(80, 160, 90))
        ox, oy = 230, 382 - rise
        for side in (-1, 1):
            a = -side * wing * 18
            pts = _rot(_ell_pts(ox + side * 74, oy - 100, 34, 72), ox + side * 62, oy - 150, a)
            poly(d, s, pts, fill=(115, 75, 50))
        ell(d, s, (ox - 82, oy - 175, ox + 82, oy), fill=(150, 100, 65))
        ell(d, s, (ox - 94, oy - 268, ox + 94, oy - 118), fill=(150, 100, 65))
        for side in (-1, 1):
            poly(d, s, [(ox + side * 80, oy - 236), (ox + side * 66, oy - 290), (ox + side * 40, oy - 252)], fill=(150, 100, 65))
        ell(d, s, (ox - 56, oy - 135, ox + 56, oy - 8), fill=(240, 215, 170))
        for r in range(3):
            for c in range(3 - (r % 2)):
                x = ox - 28 + c * 28 + (14 if r % 2 else 0); y = oy - 105 + r * 30
                d.arc([(x - 10) * s, (y - 8) * s, (x + 10) * s, (y + 8) * s], 20, 160, fill=(200, 160, 115), width=int(4 * s))
        for side in (-1, 1):
            ell(d, s, (ox + side * 44 - 48, oy - 243, ox + side * 44 + 48, oy - 147), fill=(235, 205, 160))
            _eye(d, s, ox + side * 44, oy - 195, 34, blink, iris=(255, 205, 50))
        if hoo:
            poly(d, s, [(ox - 13, oy - 168), (ox + 13, oy - 168), (ox, oy - 156)], fill=ORANGE)
            ell(d, s, (ox - 9, oy - 156, ox + 9, oy - 138), fill=(120, 40, 50))
        else:
            poly(d, s, [(ox - 13, oy - 168), (ox + 13, oy - 168), (ox, oy - 138)], fill=ORANGE)
        for side in (-1, 1):
            ell(d, s, (ox + side * 64 - 14, oy - 165, ox + side * 64 + 14, oy - 151), fill=(255, 150, 160))
            for k in (-1, 0, 1):
                ell(d, s, (ox + side * 30 + k * 10 - 7, oy - 12, ox + side * 30 + k * 10 + 7, oy + 8), fill=ORANGE)
    im.alpha_composite(aa_layer((P, P), f))
    return im

GSPOTS = [(250, 320, 22, 16), (300, 305, 18, 14), (350, 318, 22, 16), (385, 345, 14, 12), (275, 360, 18, 13), (330, 360, 20, 13),
          (230, 350, 12, 10)]
@functools.lru_cache(maxsize=256)
def pic_giraffe(blink, chew, stretch, eaten):
    im = _bg_pic("giraffe").copy()
    BODY, SPOT = (250, 200, 90), (205, 125, 55)
    def f(d, s):
        # leafy tree crown (some leaves get eaten)
        for k, (cx, cy, r) in enumerate(((70, 120, 70), (40, 180, 52), (110, 70, 50), (130, 150, 48), (150, 100, 40), (160, 140, 30))):
            if k >= 6 - eaten: continue
            ell(d, s, (cx - r, cy - r, cx + r, cy + r), fill=(60, 160, 70) if k % 2 else (80, 180, 80))
        hy = 112 - 28 * stretch
        # legs
        for x, yb in ((240, 470), (270, 466), (350, 470), (380, 466)):
            d.rounded_rectangle([(x - 12) * s, 340 * s, (x + 12) * s, yb * s], int(10 * s), fill=BODY)
            d.rounded_rectangle([(x - 13) * s, (yb - 14) * s, (x + 13) * s, (yb + 2) * s], int(5 * s), fill=(120, 80, 50))
        # tail
        line(d, s, [(408, 318), (432, 360)], BODY, 8); ell(d, s, (424, 352, 444, 378), fill=(120, 80, 50))
        ell(d, s, (215, 270, 415, 380), fill=BODY)
        # neck
        poly(d, s, [(225, 300), (275, 290), (205, hy + 20), (170, hy + 26)], fill=BODY)
        # mane
        for k in range(8):
            q = k / 7; x = 275 + (205 - 275) * q + 6; y = 290 + (hy + 20 - 290) * q
            ell(d, s, (x - 7, y - 9, x + 7, y + 9), fill=(190, 110, 50))
        for k, (x, y, rx, ry) in enumerate(GSPOTS):
            poly(d, s, _ell_pts(x, y, rx, ry, 7), fill=SPOT)
        for k in range(4):
            q = 0.18 + k * 0.2; x = 250 + (188 - 250) * q; y = 295 + (hy + 24 - 295) * q
            poly(d, s, _ell_pts(x, y, 11, 13, 6), fill=SPOT)
        # head (facing left)
        hx = 175
        for side in (-1, 1):
            line(d, s, [(hx + 10 + side * 14, hy - 20), (hx + 16 + side * 16, hy - 50)], (190, 130, 60), 8)
            ell(d, s, (hx + 16 + side * 16 - 9, hy - 60, hx + 16 + side * 16 + 9, hy - 42), fill=(150, 90, 40))
        ell(d, s, (hx + 30, hy - 26, hx + 62, hy - 8), fill=BODY)
        ell(d, s, (hx - 40, hy - 32, hx + 45, hy + 30), fill=BODY)
        ell(d, s, (hx - 62, hy - 12 + (4 if chew else 0), hx - 8, hy + 30 + (4 if chew else 0)), fill=(240, 180, 110))
        ell(d, s, (hx - 52, hy - 2, hx - 44, hy + 6), fill=INK)
        _eye(d, s, hx + 4, hy - 8, 11, blink)
        d.arc([(hx - 50) * s, (hy + 8 + (3 if chew else 0)) * s, (hx - 22) * s, (hy + 24 + (3 if chew else 0)) * s], 20, 160, fill=INK, width=int(4 * s))
        ell(d, s, (hx + 6, hy + 10, hx + 26, hy + 22), fill=(255, 150, 160))
    im.alpha_composite(aa_layer((P, P), f))
    return im

@functools.lru_cache(maxsize=256)
def pic_frog(blink, sac, hop, tongue_to):
    im = _bg_pic("frog").copy()
    G, GL, GD = (95, 200, 95), (175, 235, 140), (60, 160, 70)
    def f(d, s):
        cx, cy = 240, 360 - hop
        for side in (-1, 1):
            ell(d, s, (cx + side * 92 - 38, cy - 10, cx + side * 92 + 38, cy + 52), fill=GD)
            ell(d, s, (cx + side * 105 - 30, cy + 40, cx + side * 105 + 30, cy + 58), fill=GD)
        ell(d, s, (cx - 95, cy - 90, cx + 95, cy + 55), fill=G)
        ell(d, s, (cx - 60, cy - 30, cx + 60, cy + 52), fill=GL)
        if sac > 0:
            r = 22 + 14 * sac
            ell(d, s, (cx - r * 1.2, cy - 30, cx + r * 1.2, cy - 30 + r * 1.6), fill=(255, 175, 190))
        for side in (-1, 1):
            ell(d, s, (cx + side * 46 - 38, cy - 128, cx + side * 46 + 38, cy - 52), fill=G)
            _eye(d, s, cx + side * 46, cy - 92, 25, blink, look=(0.6, -0.6) if tongue_to else (0, 0))
            ell(d, s, (cx + side * 70 - 16, cy - 50, cx + side * 70 + 16, cy - 36), fill=(255, 150, 160))
            ell(d, s, (cx + side * 42 - 20, cy + 40, cx + side * 42 + 20, cy + 58), fill=G)
        d.arc([(cx - 52) * s, (cy - 80) * s, (cx + 52) * s, (cy - 34) * s], 20, 160, fill=INK, width=int(5 * s))
        if tongue_to:
            tx, ty = tongue_to
            line(d, s, [(cx + 10, cy - 40), (tx, ty)], (255, 110, 140), 12)
            ell(d, s, (tx - 11, ty - 11, tx + 11, ty + 11), fill=(255, 110, 140))
    im.alpha_composite(aa_layer((P, P), f))
    return im

def trunk_pts(a, wave=0.0):
    """a: 0 = hanging down into the pool, 1 = curled up high (waving)."""
    x0, y0 = 350, 245
    p3 = (400 + 20 * a, 385 - 300 * a + 14 * math.sin(wave))
    p1 = (395, 260 - 20 * a); p2 = (420 + 15 * a, 320 - 140 * a)
    return bez((x0, y0), p1, p2, p3, 22)

@functools.lru_cache(maxsize=256)
def pic_elephant(blink, ear, trunk_a, wave_i, lift):
    im = _bg_pic("elephant").copy()
    GR, GRD, EARIN = (155, 170, 205), (130, 145, 185), (240, 175, 195)
    def f(d, s):
        # tail
        line(d, s, [(60, 290), (40, 330)], GR, 8); ell(d, s, (30, 324, 50, 346), fill=(90, 100, 140))
        legs = [(85, 0), (130, 0), (205, lift), (250, 0)]
        for x, lf in legs:
            d.rounded_rectangle([(x - 22) * s, (330 - lf) * s, (x + 22) * s, (440 - lf) * s], int(14 * s), fill=GR if x != 130 else GRD)
            for k in (-1, 0, 1): ell(d, s, (x + k * 12 - 6, 428 - lf, x + k * 12 + 6, 440 - lf), fill=(240, 235, 225))
        ell(d, s, (40, 215, 300, 395), fill=GR)
        ell(d, s, (215, 130, 375, 300), fill=GR)
        # big ear (flaps)
        ew = 58 + 20 * ear
        ear_pts = _ell_pts(242 - 6 * ear, 215, ew, 88)
        poly(d, s, ear_pts, fill=GRD)
        poly(d, s, _ell_pts(242 - 6 * ear, 218, ew - 18, 66), fill=EARIN)
        # trunk
        _bez_line(d, s, trunk_pts(trunk_a, wave_i * 0.7), 46, 26, GR)
        tx, ty = trunk_pts(trunk_a, wave_i * 0.7)[-1]
        ell(d, s, (tx - 15, ty - 9, tx + 15, ty + 9), fill=GRD)
        _eye(d, s, 318, 200, 14, blink)
        d.arc([304 * s, 240 * s, 346 * s, 268 * s], 20, 160, fill=INK, width=int(5 * s))
        ell(d, s, (330, 225, 356, 241), fill=(255, 150, 170))
        # little tusk
        poly(d, s, [(338, 262), (352, 262), (362, 280)], fill=(250, 248, 235))
    im.alpha_composite(aa_layer((P, P), f))
    return im

def blink_at(t, off=0.0): return ((t + off) % 3.3) < 0.13

# overlays drawn onto a frame's copy of the picture
def ov_sparkles(pic, t, box, n=8, seed=1):
    d = ImageDraw.Draw(pic); rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        r = 5 + 7 * (0.5 + 0.5 * math.sin(t * 5 + k * 1.9))
        sparkle4(d, x, y, r, (255, 250, 210))

def fly_pos(t):
    return 360 + 55 * math.sin(t * 3.1) + 20 * math.sin(t * 7.3), 95 + 30 * math.sin(t * 4.3 + 1)

def ov_fly(pic, x, y, t):
    d = ImageDraw.Draw(pic)
    wa = 10 if int(t * 30) % 2 else 4
    d.ellipse([x - 22, y - 16 - wa, x - 2, y + 2], fill=(220, 240, 255, 230)); d.ellipse([x + 2, y - 16 - wa, x + 22, y + 2], fill=(220, 240, 255, 230))
    d.ellipse([x - 13, y - 9, x + 13, y + 11], fill=(60, 60, 80))
    d.ellipse([x + 6, y - 7, x + 14, y + 1], fill=(200, 40, 40))
    for k in range(3):
        a = t * 6 + k * 2.1
        d.arc([x - 40 - k * 8, y - 30 - k * 6, x + 40 + k * 8, y + 30 + k * 6], math.degrees(a) % 360, math.degrees(a) % 360 + 30, fill=(255, 255, 255), width=3)

def ov_drops(pic, t, t0, x, y, dur=1.0, n=10, seed=1, up=-1, spread=140):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(pic); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        vx = rng.uniform(-spread, spread); vy = rng.uniform(160, 300) * up
        px = x + vx * q; py = y + vy * q + 380 * q * q
        r = rng.uniform(5, 9) * (1 - 0.4 * q)
        d.ellipse([px - r, py - r * 1.3, px + r, py + r], fill=(120, 200, 255))
        d.ellipse([px - r * 0.4, py - r * 0.9, px + r * 0.1, py - r * 0.3], fill=WHITE)

def ov_rings(pic, t, t0, x, y, dur=1.0):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(pic); q = (t - t0) / dur
    for k in range(3):
        qq = q - k * 0.18
        if 0 < qq < 1:
            rx = 40 + 140 * qq; ry = rx * 0.25
            d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=(230, 245, 255), width=4)

def ov_leaves(pic, t, t0, x, y, dur=0.8, seed=1):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(pic); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(5):
        px = x + rng.uniform(-60, 40) * q; py = y + rng.uniform(-50, 10) * q + 120 * q * q
        a = q * 8 + k
        pts = _rot([(px - 9, py), (px, py - 5), (px + 9, py), (px, py + 5)], px, py, math.degrees(a))
        d.polygon(pts, fill=(70, 170, 70))

def ov_dust(pic, t, t0, x, y, dur=0.7):
    if not (t0 <= t < t0 + dur): return
    lay = Image.new("RGBA", pic.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = (t - t0) / dur
    for side in (-1, 1):
        for k in range(3):
            px = x + side * (20 + 60 * q + k * 18); py = y - 8 - 20 * q - k * 6; r = 10 + 14 * q
            d.ellipse([px - r, py - r, px + r, py + r], fill=(230, 215, 190, int(220 * (1 - q))))
    pic.alpha_composite(lay)

# ---------------------------------------------------------------- per-verse picture state
def picture(th, t):
    rv = reveal_t(th)
    b = blink_at(t, THEMES.index(th))
    if th == "owl":
        hoo = any(wt1(th, 2, "hoo", k) <= t < we1(th, 2, "hoo", k) for k in range(3))
        wing, rise = 0, 0
        if t >= rv:
            wing = [0, 1, 3, 4, 3, 1][int((t - rv) * 14) % 6]
            rise = int(min(70, 70 * _sm(prog(t, wt1(th, 3, "fly") - 0.4, 0.8))) + 8 * math.sin((t - rv) * 4)) // 4 * 4
        pic = pic_owl(b and t < rv, wing, rise, hoo or (rv <= t < rv + 0.4)).copy()
        n0 = wt1(th, 1, "night")
        if t >= n0: ov_sparkles(pic, t, (250, 10, 470, 220), 9, 3)
        return pic
    if th == "giraffe":
        ng = wt1(th, 1, "long", 0)
        stretch = _sm(prog(t, ng, 0.7)) * 0.7 + 0.3 * pulse(t, [wt1(th, 3, "tall")], 0.9)
        munch = wt1(th, 2, "munch"); tre_e = we1(th, 2, "treetops")
        chew = (munch <= t < tre_e + 0.3 or t >= rv + 1.2) and int(t * 7) % 2 == 0
        eaten = min(3, int(max(0, t - munch) / 0.35) + (1 if t >= munch else 0)) if t >= munch else 0
        pic = pic_giraffe(b, chew, round(stretch * 8) / 8, eaten).copy()
        for k in range(3):
            ov_leaves(pic, t, munch + k * 0.35, 125, 110 - 28 * stretch, 0.8, k + 1)
        return pic
    if th == "frog":
        rb = wt1(th, 0, "ribbit")
        sac = round(pulse(t, [rb, rb + 0.3], 0.35) * 3) / 3
        hop = int(hop_arc(t, [wt1(th, 1, "hopping")], 0.4, 40) + hop_arc(t, [wt1(th, 3, "hop")], 0.5, 90)) // 3 * 3
        fx, fy = fly_pos(t)
        caught = t >= rv + 0.35
        tongue = None
        if rv <= t < rv + 0.55:
            q = math.sin(math.pi * prog(t, rv, 0.55))
            cx, cy = 250, 320 - hop
            tongue = (int(cx + (fx - cx) * q) // 4 * 4, int(cy + (fy - cy) * q) // 4 * 4)
        pic = pic_frog(b, sac, hop, tongue).copy()
        if line_t(th, 2) - 0.6 <= t and not caught: ov_fly(pic, fx, fy, t)
        sp = wt1(th, 3, "splash")
        ov_drops(pic, t, sp, 240, 420, 0.9, 12, 3)
        ov_rings(pic, t, sp, 240, 430, 1.2)
        return pic
    # elephant
    fl = [wt1(th, 0, "flap", k) for k in range(3)]
    ear = pulse(t, fl, 0.35)
    if t >= rv: ear = max(ear, 0.5 + 0.5 * math.sin((t - rv) * 9))
    tr = wt1(th, 1, "trunk"); sw = wt1(th, 1, "swish"); spl = wt1(th, 1, "splash")
    a = kf(t, [(tr - 0.2, 0.0), (tr + 0.3, 0.55), (sw + 0.2, 0.8), (spl, 0.95), (spl + 0.8, 0.35), (rv - 0.3, 0.2), (rv + 0.2, 1.0)], 0.0)
    wv = 0
    if sw <= t < spl: wv = int(math.sin((t - sw) * 12) * 3)
    if t >= rv + 0.2: wv = int(math.sin((t - rv) * 10) * 3)
    st = [wt1(th, 2, "stomp", k) for k in range(2)]
    lift = int(hop_arc(t, st, 0.3, 26)) // 4 * 4
    pic = pic_elephant(b, round(ear * 4) / 4, round(a * 10) / 10, wv, lift).copy()
    tx, ty = trunk_pts(round(a * 10) / 10, wv * 0.7)[-1]
    ov_drops(pic, t, spl, tx, ty, 1.0, 14, 5, -1, 120)
    if t >= rv + 0.4: ov_drops(pic, t, rv + 0.4 + int((t - rv - 0.4) / 0.9) * 0.9, tx, ty, 0.9, 10, int((t - rv) / 0.9) + 9, -1, 100)
    for k in range(2): ov_dust(pic, t, st[k] + 0.12, 205, 440)
    return pic

@functools.lru_cache(maxsize=8)
def final_pic(th):
    rv = reveal_t(th)
    t = rv + (0.2 if th != "owl" else 1.6) + (0.9 if th == "giraffe" else 0)
    if th == "frog": t = rv + 1.5
    return picture(th, t)

@functools.lru_cache(maxsize=32)
def thumb_pic(th, size):
    return final_pic(th).resize((size, size), Image.LANCZOS)

INTRO_COLS = [LAV, (255, 185, 60), (110, 220, 110), ICE]
@functools.lru_cache(maxsize=2)
def intro_pic():
    im = Image.new("RGBA", (P, P), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for p in range(4):
        x0, y0, x1, y1 = _quad(p)
        d.rectangle([x0, y0, x1, y1], fill=INTRO_COLS[p])
    rng = random.Random(3)
    for k in range(26):
        x, y = rng.uniform(10, P - 10), rng.uniform(10, P - 10)
        sparkle4(d, x, y, rng.uniform(6, 14), (255, 255, 255))
    outlined(d, (P / 2, P / 2 + 12), "?", font(330, True), WHITE, stroke=DEEP, sw=14, anchor="mm")
    return im

# ---------------------------------------------------------------- top label + riddle strip
STRIP_X = [300, 460, 620, 780]
STRIP_Y = 325
def draw_strip(img, t, cur=None):
    d = ImageDraw.Draw(img)
    for k, th in enumerate(THEMES):
        x, y = STRIP_X[k], STRIP_Y
        r = 52
        if th == cur:
            g = 0.5 + 0.5 * math.sin(t * 6)
            d.rounded_rectangle([x - r - 9 - 3 * g, y - r - 9 - 3 * g, x + r + 9 + 3 * g, y + r + 9 + 3 * g], 24, fill=YEL)
        d.rounded_rectangle([x - r - 5, y - r - 5, x + r + 5, y + r + 5], 22, fill=WHITE)
        rv = reveal_t(th)
        if t >= rv:
            p = min(1.15, pop_in(t, rv, 0.4))
            sz = max(8, int(2 * r * p))
            th_im = thumb_pic(th, 104).resize((sz, sz), Image.LANCZOS) if sz != 104 else thumb_pic(th, 104)
            m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sz - 1, sz - 1], max(2, int(18 * sz / 104)), fill=255)
            th_im = th_im.copy(); th_im.putalpha(m)
            comp(img, th_im, x - sz / 2, y - sz / 2)
        else:
            d.rounded_rectangle([x - r, y - r, x + r, y + r], 18, fill=TCOL[th])
            outlined(d, (x, y + 4), "?", font(70, True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    if role == 3 and t < reveal_t(th) - 0.1: role = 2
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

def name_banner(img, t, th):
    rv = reveal_t(th)
    p = pop_in(t, rv, 0.45)
    if p <= 0: return
    d = ImageDraw.Draw(img)
    txt = ANAME[th] + "!"
    f = font(max(8, int(76 * min(1.1, p))), True)
    tw = d.textlength(txt, font=f)
    x, y = FCX, OY + P + FB + 38
    w2 = tw / 2 + 50; h2 = 46 * min(1.1, p)
    for side in (-1, 1):
        d.polygon([(x + side * (w2 - 10), y - h2 + 14), (x + side * (w2 + 50), y - h2 + 14), (x + side * (w2 + 26), y + 6), (x + side * (w2 + 50), y + h2 + 14), (x + side * (w2 - 10), y + h2 + 14)], fill=darker(TCOL[th], 50))
    d.rounded_rectangle([x - w2, y - h2, x + w2, y + h2], 16, fill=TCOL[th], outline=WHITE, width=6)
    outlined(d, (x, y + 3), txt, f, WHITE, stroke=DEEP, sw=8, anchor="mm")

def think_bubble(img, t, x, y, t0, t1, s=1.0):
    a = window_amt(t, t0, t1, 0.25)
    if a <= 0: return
    d = ImageDraw.Draw(img)
    r = 44 * s * (0.6 + 0.4 * a); bob = 6 * math.sin(t * 5)
    for k, (dx, dy, rr) in enumerate(((-36, 66, 9), (-20, 46, 14))):
        d.ellipse([x + dx * s - rr * s, y + dy * s - rr * s + bob, x + dx * s + rr * s, y + dy * s + rr * s + bob], fill=WHITE, outline=DEEP, width=3)
    d.ellipse([x - r, y - r + bob, x + r, y + r + bob], fill=WHITE, outline=DEEP, width=4)
    outlined(d, (x, y + 4 + bob), "?", font(int(64 * s * (0.6 + 0.4 * a)), True), RED, stroke=DEEP, sw=4, anchor="mm")

# ---------------------------------------------------------------- backgrounds: quiz stage with sunburst
FLOOR_Y = 1100
def background(theme):
    col = TCOL.get(theme, YEL)
    c1, c2 = lighter(col, 70), lighter(col, 40)
    bg = Image.new("RGBA", (W, H), c1 + (255,)); d = ImageDraw.Draw(bg)
    n = 28
    for k in range(0, n, 2):
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
        d.polygon([(FCX, FCY), (FCX + 2400 * math.cos(a0), FCY + 2400 * math.sin(a0)), (FCX + 2400 * math.cos(a1), FCY + 2400 * math.sin(a1))], fill=c2)
    # soft vignette band behind the title
    top = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); td = ImageDraw.Draw(top)
    for y in range(420):
        td.line([(0, y), (W, y)], fill=(255, 255, 255, int(60 * (1 - y / 420))))
    bg.alpha_composite(top)
    # stage floor
    fl = vgrad(darker(col, 90), darker(col, 140), W, H - FLOOR_Y).convert("RGBA")
    bg.alpha_composite(fl, (0, FLOOR_Y))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, FLOOR_Y - 10, W, FLOOR_Y + 6], fill=(255, 215, 90))
    for k in range(12):
        x = 45 + k * 90
        d.ellipse([x - 10, FLOOR_Y - 12, x + 10, FLOOR_Y + 8], fill=(255, 250, 200))
    for k in range(7):
        y = FLOOR_Y + 40 + k * 30 + k * k * 6
        d.line([(0, y), (W, y)], fill=darker(col, 110), width=3)
    # spotlight pools
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    for cx in (190, 800):
        sd.ellipse([cx - 190, 1180, cx + 190, 1270], fill=(255, 255, 220, 70))
    bg.alpha_composite(sp)
    draw_frame_static(ImageDraw.Draw(bg))
    return bg

# ---------------------------------------------------------------- lyrics
COLW = {"i": WHITE, "have": WHITE, "big": ORANGE, "eyes": YEL, "round": YEL, "and": WHITE, "bright": YEL,
        "stay": WHITE, "up": WHITE, "all": WHITE, "through": WHITE, "the": WHITE, "night": LAV,
        "hoo": LAV, "now": WHITE, "who": RED, "am": RED, "yes": GREEN, "an": WHITE, "a": WHITE, "owl": LAV,
        "watch": WHITE, "me": WHITE, "fly": PIPC, "spots": ORANGE, "from": WHITE, "head": WHITE, "to": WHITE, "toe": WHITE,
        "long": ORANGE, "neck": ORANGE, "you": WHITE, "know": WHITE, "munch": GREEN, "treetops": GREEN,
        "giraffe": (255, 185, 60), "tall": ORANGE, "high": ORANGE, "say": WHITE, "ribbit": GREEN, "green": GREEN,
        "hopping": GREEN, "where": WHITE, "pond": PIPC, "is": WHITE, "clean": PIPC, "catch": PINK,
        "frog": GREEN, "splash": PIPC, "hop": GREEN, "oh": YEL, "my": YEL, "ears": PINK, "flap": PINK,
        "trunk": ICE, "swish": ICE, "go": WHITE, "stomp": ORANGE, "elephant": ICE, "wave": YEL, "hi": YEL,
        "guessed": YEL, "them": YEL, "clap": PINK, "animal": YEL, "riddles": YEL, "with": WHITE, "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- characters on stage
PX = 190
BUN_X, CHK_X = 760, 920
def friends(img, t, th):
    w3 = line_t(th, 2); rv = reveal_t(th); e3 = verse_e(th)
    cheer = rv <= t < rv + 1.6
    hb = hop_arc(t, [rv, rv + 0.45, rv + 0.9], 0.4, 34)
    draw_bunny(img, t, BUN_X, 1238, 0.42, "up" if cheer and int(t * 6) % 2 == 0 else ("hold" if w3 <= t < rv else "down"), hb)
    draw_chick(img, t, CHK_X, 1236, 0.4, cheer and int(t * 6) % 2 == 1, hop_arc(t, [rv + 0.2, rv + 0.65, rv + 1.1], 0.4, 30))
    think_bubble(img, t, BUN_X + 20, 1000, wt1(th, 2, "who") - 0.2, rv - 0.25, 0.8)
    think_bubble(img, t, CHK_X + 30, 1050, wt1(th, 2, "who") - 0.05, rv - 0.25, 0.7)

def pip_host(img, t, th, extra_lift=0.0, stretch=0.0, mouth=None):
    l2 = line_t(th, 2); who = wt1(th, 2, "who"); rv = reveal_t(th)
    if t < who - 0.15:
        flip, lean = 60, 7
    elif t < rv - 0.1:
        flip, lean = 120, 0
    else:
        flip, lean = (150 if int(t * 5) % 2 else 110), 0
    lift = hop_arc(t, [rv], 0.5, 60) + extra_lift
    ret, tilt = draw_pip(img, t, PX, 1235, 0.62 * (1 + 0.1 * stretch), bob_amp=12, sway=5, flip_override=flip, lean=lean,
                         joy=t >= rv, lift=lift, sx=1 - 0.12 * stretch, mouth=mouth)
    hx, hy = head_top(PX, 1235, 0.62 * (1 + 0.1 * stretch), ret)
    think_bubble(img, t, hx + 70, hy - 60, who - 0.15, rv - 0.25, 0.9)
    return ret

def verse_common(img, t, th, pic, dx=0, dy=0):
    ps = [ORDER[th][r] for r in range(4)]
    placed = [ps[r] for r in range(4) if t >= piece_land(th, r)]
    flying = [(ps[r], prog(t, piece_start(th, r), FLY)) for r in range(4) if piece_start(th, r) <= t < piece_land(th, r)]
    rv = reveal_t(th)
    seam_a = 1.0 - _sm(prog(t, rv + 0.1, 0.5))
    flash = 1.0 if rv <= t < rv + 1.0 else 0.0
    assemble(img, pic, placed, [], seam_a, TCOL[th], dx, dy)
    draw_bulbs(img, t, flash)
    if rv <= t < rv + 0.35:
        lay = Image.new("RGBA", (P, P), (255, 255, 255, int(200 * (1 - (t - rv) / 0.35))))
        comp(img, lay, OX + dx, OY + dy)
    return flying

def finish_flying(img, pic, flying):
    if flying:
        for p, q in flying:
            assemble_fly(img, pic, p, q)

def assemble_fly(img, pic, p, q):
    bb = BBOX[p]
    spr = masked(pic, MASKS[p]).crop(bb)
    spr.alpha_composite(SEAMS[p].crop(bb))
    tx, ty = OX + (bb[0] + bb[2]) / 2, OY + (bb[1] + bb[3]) / 2
    sx, sy, a0 = PIECE_FROM[p]
    e = _sm(q)
    x = sx + (tx - sx) * e; y = sy + (ty - sy) * e - 160 * math.sin(math.pi * e)
    sc = 1.18 - 0.18 * e
    spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
    sh = Image.new("RGBA", spr.size, (20, 20, 50, 0)); sh.putalpha(spr.split()[3].point(lambda v: v * 70 // 255))
    put(img, sh, x + 18 * (1 - e), y + 24 * (1 - e), a0 * (1 - e))
    put(img, spr, x, y, a0 * (1 - e))

def clue_ring(img, t, t0, t1, px, py, r, col=YEL, dx=0, dy=0):
    ring_hl(img, t, t0, t1, OX + px + dx, OY + py + dy, r, col)

def landed_sparkle(img, t, th):
    for r in range(4):
        st = piece_land(th, r)
        p = ORDER[th][r]; bb = BBOX[p]
        twinkles(img, t, st, (OX + bb[0], OY + bb[1], OX + bb[2], OY + bb[3]), 6, 0.8, r + 1)

# ---------------------------------------------------------------- verses
def scene_owl(img, t):
    th = "owl"; rv = reveal_t(th)
    pic = picture(th, t)
    flying = verse_common(img, t, th, pic)
    clue_ring(img, t, wt1(th, 0, "eyes") - 0.05, line_e(th, 0) + 0.5, 230, 187, 120, YEL)
    clue_ring(img, t, wt1(th, 1, "night") - 0.05, line_e(th, 1) + 0.6, 390, 100, 75, LAV)
    landed_sparkle(img, t, th)
    name_banner(img, t, th)
    friends(img, t, th)
    hoo = any(wt1(th, 2, "hoo", k) <= t < we1(th, 2, "hoo", k) for k in range(3))
    pip_host(img, t, th, mouth=True if hoo else None)
    for k in range(3):
        burst2(img, t, wt1(th, 2, "hoo", k), "HOO!", [150, 185, 150][k], [560, 700, 840][k], LAV, 0.8, 78, DEEP)
    burst2(img, t, wt1(th, 0, "eyes"), "BIG EYES!", 170, 520, YEL, 1.0, 64, DEEP)
    burst2(img, t, wt1(th, 1, "night"), "NIGHT!", 170, 560, LAV, 1.0, 74, DEEP)
    burst2(img, t, wt1(th, 3, "fly"), "WHOOSH!", 170, 620, PIPC, 1.0, 74, WHITE)
    finish_flying(img, pic, flying)
    confetti(img, t, rv, 1.8, 30, 5, 420)
    draw_label(img, t, th)

def scene_giraffe(img, t):
    th = "giraffe"; rv = reveal_t(th)
    pic = picture(th, t)
    flying = verse_common(img, t, th, pic)
    clue_ring(img, t, wt1(th, 0, "spots") - 0.05, line_e(th, 0) + 0.5, 315, 330, 105, ORANGE)
    clue_ring(img, t, wt1(th, 1, "neck") - 0.15, line_e(th, 1) + 0.5, 220, 230, 85, YEL)
    clue_ring(img, t, wt1(th, 2, "munch") - 0.05, we1(th, 2, "treetops") + 0.4, 120, 105, 85, GREEN)
    landed_sparkle(img, t, th)
    name_banner(img, t, th)
    friends(img, t, th)
    ng = wt1(th, 1, "long", 0)
    st = _sm(prog(t, ng, 0.6)) * (1 - _sm(prog(t, line_e(th, 1), 0.5))) + pulse(t, [wt1(th, 3, "tall")], 0.9)
    pip_host(img, t, th, stretch=min(1, st))
    burst2(img, t, wt1(th, 0, "spots"), "SPOTS!", 170, 540, ORANGE, 1.0, 76, DEEP)
    burst2(img, t, ng, "LONG!", 170, 560, ORANGE, 0.9, 86, DEEP)
    for k in range(3): burst2(img, t, wt1(th, 2, "munch") + k * 0.35, "MUNCH!", 170, 520 + k * 110, GREEN, 0.6, 64, WHITE)
    burst2(img, t, wt1(th, 3, "tall"), "SO TALL!", 170, 600, YEL, 1.0, 66, DEEP)
    finish_flying(img, pic, flying)
    confetti(img, t, rv, 1.8, 30, 6, 420)
    draw_label(img, t, th)

def scene_frog(img, t):
    th = "frog"; rv = reveal_t(th)
    pic = picture(th, t)
    flying = verse_common(img, t, th, pic)
    clue_ring(img, t, wt1(th, 0, "ribbit") - 0.05, line_e(th, 0) + 0.5, 190, 268, 70, GREEN)
    clue_ring(img, t, wt1(th, 1, "pond") - 0.1, line_e(th, 1) + 0.5, 110, 330, 90, PIPC)
    if t < rv:
        fx, fy = fly_pos(t)
        clue_ring(img, t, wt1(th, 2, "catch") - 0.05, wt1(th, 2, "now"), fx, fy, 50, PINK)
    landed_sparkle(img, t, th)
    name_banner(img, t, th)
    friends(img, t, th)
    pip_host(img, t, th, extra_lift=hop_arc(t, [wt1(th, 1, "hopping"), wt1(th, 3, "hop")], 0.45, 50))
    burst2(img, t, wt1(th, 0, "ribbit"), "RIBBIT!", 170, 540, GREEN, 1.0, 70, DEEP)
    burst2(img, t, wt1(th, 1, "hopping"), "HOP!", 170, 600, GREEN, 0.8, 84, WHITE)
    burst2(img, t, wt1(th, 2, "catch"), "BZZZ!", 170, 560, (90, 90, 110), 1.0, 74, WHITE)
    burst2(img, t, rv + 0.2, "ZAP!", 170, 520, PINK, 0.8, 84, DEEP)
    burst2(img, t, wt1(th, 3, "splash"), "SPLASH!", 170, 660, PIPC, 0.9, 66, WHITE)
    finish_flying(img, pic, flying)
    confetti(img, t, rv, 1.8, 30, 7, 420)
    draw_label(img, t, th)

def scene_elephant(img, t):
    th = "elephant"; rv = reveal_t(th)
    st = [wt1(th, 2, "stomp", k) for k in range(2)]
    shake = 0
    for s0 in st:
        if s0 + 0.1 <= t < s0 + 0.45: shake = 7 * math.sin((t - s0) * 70) * (1 - (t - s0 - 0.1) / 0.35)
    pic = picture(th, t)
    flying = verse_common(img, t, th, pic, 0, shake)
    clue_ring(img, t, wt1(th, 0, "ears") - 0.05, line_e(th, 0) + 0.5, 235, 215, 100, PINK, 0, shake)
    clue_ring(img, t, wt1(th, 1, "trunk") - 0.05, line_e(th, 1) + 0.5, 400, 230, 95, ICE, 0, shake)
    clue_ring(img, t, st[0] - 0.05, line_e(th, 2), 150, 400, 105, ORANGE, 0, shake)
    landed_sparkle(img, t, th)
    name_banner(img, t, th)
    friends(img, t, th)
    pip_host(img, t, th, extra_lift=hop_arc(t, st, 0.3, 30))
    for k in range(3): burst2(img, t, wt1(th, 0, "flap", k), "FLAP!", 170, 520 + k * 110, PINK, 0.5, 66, DEEP)
    burst2(img, t, wt1(th, 1, "swish"), "SWISH!", 170, 560, ICE, 0.7, 70, DEEP)
    burst2(img, t, wt1(th, 1, "splash"), "SPLASH!", 170, 680, PIPC, 0.8, 66, WHITE)
    for k in range(2): burst2(img, t, st[k], "STOMP!", 170, 560 + k * 130, ORANGE, 0.6, 72, DEEP)
    burst2(img, t, rv + 0.3, "TOOT!", 170, 560, YEL, 0.9, 84, DEEP)
    finish_flying(img, pic, flying)
    confetti(img, t, rv, 1.8, 30, 8, 420)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
def scene_intro(img, t):
    pic = intro_pic()
    lands = TITLE_T
    placed = [k for k in range(4) if t >= lands[k]]
    assemble(img, pic, placed, [], 1.0 - _sm(prog(t, lands[3] + 0.6, 0.5)), WHITE)
    draw_bulbs(img, t, 1.0 if t >= lands[3] else 0.0)
    friends_intro = t >= 0.3
    if friends_intro:
        draw_bunny(img, t, BUN_X, 1238, 0.42, "up" if t >= lands[3] and int(t * 6) % 2 == 0 else "down", hop_arc(t, [lands[3] + 0.1], 0.4, 34))
        draw_chick(img, t, CHK_X, 1236, 0.4, t >= lands[3] and int(t * 6) % 2 == 1, hop_arc(t, [lands[3] + 0.3], 0.4, 30))
    draw_pip(img, t, PX, 1235, 0.7, flip_override=(120 if t < 0.8 else (60 if t < lands[3] else 150)), lean=6 if t < lands[3] else 0,
             joy=t >= lands[3], lift=hop_arc(t, [lands[3]], 0.5, 60))
    for k in range(4):
        if lands[k] - FLY <= t < lands[k]:
            assemble_fly(img, pic, k, prog(t, lands[k] - FLY, FLY))
        twinkles(img, t, lands[k], (OX + _quad(k)[0], OY + _quad(k)[1], OX + _quad(k)[2], OY + _quad(k)[3]), 6, 0.8, k + 1)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        tq = t - 0.75
        sc = 0.5 + 0.5 * ease_back(min(1, tq / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 135), "ANIMAL RIDDLES", fit_font(d, "ANIMAL RIDDLES", int(124 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 275), "WITH PIP!", fit_font(d, "WITH PIP!", int(150 * sc), 1000), (255, 150, 200), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 378), "Guess who I am!", fit_font(d, "Guess who I am!", int(60 * sc), 1000), WHITE, stroke=DEEP, sw=9, anchor="mm")
    else:
        outlined(d, (540, 250), "Can you guess?", font(int(100 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), True), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

@functools.lru_cache(maxsize=2)
def outro_grid():
    im = Image.new("RGBA", (P, P), (255, 255, 255, 255))
    for k, th in enumerate(THEMES):
        x0, y0, _, _ = _quad(k)
        tp = thumb_pic(th, P // 2 - 8)
        im.alpha_composite(tp, (int(x0 + 4), int(y0 + 4)))
    return im

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    comp(img, outro_grid(), OX, OY)
    draw_bulbs(img, t, 1.0 if t >= oh["all"] else 0.0)
    for k, th in enumerate(THEMES):
        st = oh[th]
        x0, y0, x1, y1 = _quad(k)
        if st <= t < st + 0.9:
            ring_hl(img, t, st, st + 0.9, OX + (x0 + x1) / 2, OY + (y0 + y1) / 2, 120, TCOL[th])
            burst2(img, t, st, ANAME[th] + "!", 170, 540 + k * 0, TCOL[th], 0.8, 62, DEEP)
    claps = oh["claps"]
    clapping = any(c - 0.05 <= t < c + 0.2 for c in claps)
    hb = hop_arc(t, claps + [oh["all"]], 0.35, 30)
    draw_bunny(img, t, BUN_X, 1238, 0.42, "up" if clapping or t >= end_t else "hold", hb)
    draw_chick(img, t, CHK_X, 1236, 0.4, clapping or t >= end_t and int(t * 6) % 2 == 0, hb * 0.8)
    def wflip(): return 120 if (math.floor(t / (2 * E)) % 2 == 0) else 70
    draw_pip(img, t, PX, 1235, 0.7, flip_override=(20 if clapping else (wflip() if t >= end_t else 120)), joy=t >= oh["all"], lift=hb)
    for c in claps:
        burst2(img, t, c, "CLAP!", 170, 520 + 120 * claps.index(c), PINK, 0.5, 70, DEEP)
    confetti(img, t, oh["all"], 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    draw_strip(img, t, None)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 110), "YOU DID IT!", fit_font(d, "YOU DID IT!", int(104 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "4 riddles, 4 animals!", fit_font(d, "4 riddles, 4 animals!", 56, 940), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"owl": scene_owl, "giraffe": scene_giraffe, "frog": scene_frog, "elephant": scene_elephant}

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
