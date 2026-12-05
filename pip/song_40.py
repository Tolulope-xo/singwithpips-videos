"""Sing with Pip #40 — "Catch a Snowflake! Count with Pip" — original COUNTING song, 1 to 5 snowflakes (+ 6 points).
Original rhyme, original tune (D major, 72 BPM, "baroque-pop snow day": broken-chord harpsichord 8ths, pizzicato
walking bass, soft string pad, recorder answer licks at bar ends, soft kick 1+3, finger snaps 2+4, triangle on the
"and" of 4; intro hook = falling-snow bell glissando + harpsichord run up + recorder motif).
Verses I-vi-ii-V (D-Bm-Em-A); intro G-A, outro G-A-D.
Format: COUNTING song. Verse 1: ONE snowflake lands on Pip's beak, a big magnifying glass shows it has 6 points,
counted 1-6. Verse 2: TWO flakes caught on Pip's tongue (tickly, they melt). Verse 3: THREE flakes land on Bunny's
ears, counted, she wiggles them off. Verse 4: FOUR and FIVE land on Chick's head (peekaboo!), then 5 different
snowflakes show "no two look the same — each is special, so are you".
NEW devices: SNOW COUNT strip (5 snowflake slots that fill on each counted word + big running number), magnifying
glass with numbered points, snowflake sprites with 5 different designs (some with tiny smiley faces).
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
ICE = (120, 200, 255)
THEMES = ["one", "two", "three", "four"]
TNAME = {"one": "ONE SNOWFLAKE", "two": "TWO SNOWFLAKES", "three": "THREE SNOWFLAKES", "four": "FOUR AND FIVE!"}
TFACT = {"one": "a snowflake has 6 points", "two": "catch them on your tongue!",
         "three": "they land on Bunny's ears", "four": "no two look the same!"}
TCOL = {"one": (130, 210, 255), "two": (120, 235, 200), "three": (255, 170, 120), "four": (200, 160, 255)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["A5", "F#5", "A5", "D6", "C#6", "B5", "A5"]
M2 = ["B5", "F#5", "B5", "D6", "B5", "A5", "F#5"]
M3 = ["G5", "E5", "G5", "B5", "A5", "G5", "E5"]
M4 = ["E5", "A5", "C#6", "E6", "D6", "C#6", "A5"]
MO1 = ["G5", "B5", "D6", "B5", "A5", "G5", "B5"]
MO2 = ["A5", "C#6", "E6", "C#6", "B5", "A5", "D6"]

VERSES = [
    ("one", ["Look up, look up, snow is here!", "One white snow-flake drift-ing down,",
             "Count its points: one, two, three, four,", "Five, six points, a spark-ly crown!"]),
    ("two", ["Stick your tongue out, here they come,", "Two cold snow-flakes, one and two!",
             "Tick-ly, tick-ly, on my tongue,", "Melt-ing fast, they're gone, it's true!"]),
    ("three", ["Bun-ny hops out in the snow,", "Three flakes land on Bun-ny's ears,",
               "One, two, three, she wig-gles them,", "Now she gig-gles, laughs and cheers!"]),
    ("four", ["Chick comes peep-ing, hop, hop, hop,", "Four flakes, five flakes, Peek-a-boo!",
              "No two snow-flakes look the same,", "Each is spe-cial, so are you!"]),
]
OUTRO = ["One to five, they twirl and fly,", "Catch a snow-flake, wave good-bye!"]
TITLE_WORDS = ["Catch", "a", "snowflake,", "count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("one", 2, 6), ("two", 6, 10), ("three", 10, 14), ("four", 14, 18), ("outro", 18, 21)]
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
def nidx(th): return THEMES.index(th) + 1

# counting events per verse (word times) + the count already shown when the verse starts
def count_times(th):
    if th == "one": return [wt1("one", 1, "one")]
    if th == "two": return [wt1("two", 1, "one"), wt1("two", 1, "two", 1)]
    if th == "three": return [wt1("three", 2, w) for w in ("one", "two", "three")]
    if th == "four": return [wt1("four", 1, "four"), wt1("four", 1, "five")]
    return []
COUNT_BASE = {"one": 0, "two": 0, "three": 0, "four": 3}
def point_times():
    return [wt1("one", 2, w) for w in ("one", "two", "three", "four")] + [wt1("one", 3, "five"), wt1("one", 3, "six")]
def count_now(th, t):
    return COUNT_BASE[th] + sum(t >= s for s in count_times(th))

def outro_hits():
    return dict(one=wt1("outro", 0, "one"), five=wt1("outro", 0, "five"), twirl=wt1("outro", 0, "twirl"),
                fly=wt1("outro", 0, "fly"), catch=wt1("outro", 1, "catch"), snowflake=wt1("outro", 1, "snowflake"),
                wave=wt1("outro", 1, "wave"), goodbye=wt1("outro", 1, "goodbye"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "one"
    ev += [(st, "pop") for st in word_times(th, 0, "look")] + [(wt1(th, 0, "snow"), "snowfall")]
    ev += [(wt1(th, 1, "drifting"), "flutter"), (we1(th, 1, "down") - 0.05, "tink")]
    ev += [(st, f"count{k}") for k, st in enumerate(point_times())]
    ev += [(wt1(th, 3, "sparkly"), "chimes"), (wt1(th, 3, "crown"), "chime")]
    th = "two"
    ev += [(wt1(th, 0, "tongue"), "boing"), (wt1(th, 0, "come"), "flutter")]
    ev += [(st, "gulp") for st in count_times(th)]
    ev += [(st, "tickle") for st in word_times(th, 2, "tickly")] + [(wt1(th, 2, "tongue"), "giggle")]
    ev += [(wt1(th, 3, "melting"), "melt"), (wt1(th, 3, "gone"), "pop"), (wt1(th, 3, "true"), "chime")]
    th = "three"
    ev += [(wt1(th, 0, "hops"), "boing"), (wt1(th, 0, "out"), "boing"), (wt1(th, 0, "snow"), "flutter")]
    ev += [(wt1(th, 1, w), "tink") for w in ("land", "bunny's", "ears")]
    ev += [(wt1(th, 3, "giggles"), "giggle"), (wt1(th, 3, "laughs"), "giggle"), (wt1(th, 3, "cheers"), "chimes")]
    ev += [(wt1(th, 2, "wiggles"), "wiggle")]
    th = "four"
    ev += [(st, "boing") for st in word_times(th, 0, "hop")]
    ev += [(wt1(th, 1, "peekaboo"), "peek")]
    ev += [(wt1(th, 2, w), "pop") for w in ("no", "two", "snowflakes", "look", "same")]
    ev += [(wt1(th, 3, "special"), "chimes"), (wt1(th, 3, "you"), "hug")]
    for th in THEMES:
        ev += [(st, f"num{COUNT_BASE[th] + k + 1}") for k, st in enumerate(count_times(th))]
    oh = outro_hits()
    ev += [(oh["one"], "num1"), (oh["five"], "num5"), (oh["twirl"], "swoop"), (oh["fly"], "flutter"),
           (oh["catch"], "pop"), (oh["goodbye"], "chimes")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(40)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def harpsi(m, d=0.7):
        t = T(d); f = midi_f(m); y = np.zeros(len(t))
        for h in range(1, 10):
            y += (1 / h ** 0.7) * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * (2.5 + 1.6 * h))
        y += 0.15 * np.random.default_rng(m).standard_normal(len(t)) * np.exp(-t * 300)
        return y * np.minimum(1, t / 0.0015) * np.clip((d - t) / 0.03, 0, 1) * 0.5
    @functools.lru_cache(None)
    def pizz(m, d=0.45):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 12) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 20)
        return y * np.minimum(1, t / 0.006) * np.exp(-t * 6) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def pad(chord, d):
        t = T(d); y = np.zeros(len(t))
        for m in chord:
            f = midi_f(m)
            for dt in (-0.003, 0.0, 0.003):
                ph = 2 * np.pi * f * (1 + dt) * t
                y += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
        return y * np.minimum(1, t / 0.5) * np.clip((d - t) / 0.4, 0, 1) / (3 * len(chord))
    @functools.lru_cache(None)
    def recorder(m, d):
        t = T(d); f = midi_f(m)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.25)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        br = np.convolve(np.random.default_rng(m + 7).standard_normal(len(t)), np.ones(6) / 6, "same")
        y = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph) + 0.05 * br
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 48 + 70 * np.exp(-t * 32)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 12)
    @functools.lru_cache(None)
    def snap():
        t = T(0.08); x = np.random.default_rng(3).standard_normal(len(t)); x = x - np.convolve(x, np.ones(3) / 3, "same")
        return (x * 0.8 + 0.4 * np.sin(2 * np.pi * 1900 * t)) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def triangle():
        t = T(0.8)
        return (np.sin(2 * np.pi * 2650 * t) + 0.5 * np.sin(2 * np.pi * 4310 * t) + 0.3 * np.sin(2 * np.pi * 6020 * t)) * np.exp(-t * 4.5) * np.minimum(1, t * 900)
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
    def snowgliss(st, g=0.035, n_=10):
        notes = [98, 95, 93, 90, 88, 86, 83, 81, 78, 76]
        for j in range(n_): add(bell(notes[j % 10], 1.3), st + j * 0.07, g * (1 - 0.04 * j))
    def chimes_up(st, g=0.04):
        for j, m in enumerate([86, 88, 90, 93, 95, 98]): add(bell(m, 1.1), st + j * 0.06, g)

    CH = {"D": (62, 66, 69), "Bm": (59, 62, 66), "Em": (59, 64, 67), "A": (57, 61, 64), "G": (59, 62, 67)}
    RT = {"D": 38, "Bm": 35, "Em": 40, "A": 33, "G": 43}
    prog_ = ["G", "A"] + ["D", "Bm", "Em", "A"] * 4 + ["G", "A", "D"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            pat = [cm[0], cm[2], cm[1] + 12, cm[2], cm[0] + 12, cm[2], cm[1] + 12, cm[2]]
            for j, m in enumerate(pat):
                add(harpsi(m, 0.6), t0 + j * E, 0.10 if j % 2 == 0 else 0.075)
            add(harpsi(cm[0] - 12, 1.0), t0, 0.07)
            walk = [rt, rt + 7, rt + 12, rt + 7]
            for q, m in enumerate(walk):
                add(pizz(m, 0.45), t0 + q * 2 * E, 0.45 if q % 2 == 0 else 0.33)
            add(pad(tuple(cm), round(BAR + 0.2, 3)), t0, 0.05 if b >= 2 else 0.035)
            if b >= 1:
                add(kick(), t0, 0.32); add(kick(), t0 + 4 * E, 0.24)
                add(snap(), t0 + 2 * E, 0.14); add(snap(), t0 + 6 * E, 0.14)
                add(triangle(), t0 + 7 * E, 0.03)
            if role == 3 or b in (1, 18, 19):
                for m, k, dd in ((cm[2] + 12, 6, 0.5), (cm[1] + 12, 6.5, 0.5), (cm[0] + 12, 7, 0.95)):
                    add(recorder(m, round(dd * E, 3)), t0 + k * E, 0.045)
            if role == 0:
                snowgliss(t0 - 0.25, 0.02, 6)
        else:
            for j, m in enumerate((38, 50, 57, 62, 66, 69, 74, 78)): add(harpsi(m, 1.4), t0 + j * 0.04, 0.09)
            add(pizz(38, 1.0), t0, 0.5); add(kick(), t0, 0.4); add(triangle(), t0 + 0.05, 0.05)
            add(recorder(74, 1.6), t0 + 0.05, 0.045)
            snowgliss(t0 + 0.1, 0.03)
    # intro hook: falling-snow bell glissando + harpsichord run up + recorder motif
    snowgliss(0.02, 0.04)
    for j, m in enumerate((62, 64, 66, 67, 69, 71, 73, 74)): add(harpsi(m, 0.5), 0.75 + j * 0.06, 0.09)
    hook = [("F#6", 9, 1), ("E6", 10, 1), ("D6", 11, 1), ("A5", 12, 1.5), ("B5", 13.5, 0.5), ("C#6", 14, 2)]
    for m, k, dd in hook:
        add(recorder(N[m], round(dd * E * 0.95, 3)), k * E, 0.04)
    for k in range(len(TITLE_T)):
        add(glock(N["D6"] + [0, 2, 4, 7, 9, 12][k] + 12, 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.15)
        elif kind == "tink": add(bell(N["A6"] + 12, 0.6), st, 0.08)
        elif kind == "chime": add(bell(N["D7"], 0.8), st, 0.08); add(bell(N["A7"], 0.8), st + 0.07, 0.06)
        elif kind == "chimes": chimes_up(st, 0.035)
        elif kind == "snowfall": snowgliss(st, 0.03, 8)
        elif kind == "flutter": add(whoosh(0.6, 16), st, 0.10)
        elif kind.startswith("count"):
            k = int(kind[5:]); add(glock(N["D6"] + [0, 2, 4, 5, 7, 9][k] + 12, 0.7), st, 0.10)
        elif kind.startswith("num"):
            k = int(kind[3:]) - 1; add(glock(N["D6"] + [0, 2, 4, 7, 9][k], 0.8), st, 0.09); add(bell(N["D7"] + [0, 2, 4, 7, 9][k], 0.6), st + 0.05, 0.04)
        elif kind == "gulp": add(bloop(900, 400, 0.12), st, 0.12); add(bell(N["E7"], 0.5), st + 0.05, 0.05)
        elif kind == "tickle":
            for j in range(6): add(bloop(1200 + 150 * (j % 2), 1500 + 150 * (j % 2), 0.05), st + j * 0.05, 0.06)
        elif kind == "giggle":
            for j in range(4): add(bloop(700 + 120 * j, 950 + 120 * j, 0.07), st + j * 0.085, 0.08)
        elif kind == "melt": add(slidew(1400, 500, 0.6), st, 0.04)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "wiggle":
            for j in range(5): add(bloop(700 + 200 * (j % 2), 900 + 200 * (j % 2), 0.07), st + j * 0.07, 0.08)
        elif kind == "peek": add(slidew(500, 1300, 0.45), st, 0.05)
        elif kind == "hug":
            for j in range(5): add(bell(N["D6"] + [0, 4, 7, 12, 16][j], 0.6), st + j * 0.05, 0.05)
        elif kind == "swoop": add(whoosh(0.6, 6), st, 0.12)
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

# ---------------------------------------------------------------- snowflakes (5 original designs)
FLAKE_EDGE = (110, 165, 235)

def _flake_draw(d, s, c, r, style, col, edge, face):
    def seg(p0, p1, w, fill):
        d.line([(p0[0] * s, p0[1] * s), (p1[0] * s, p1[1] * s)], fill=fill, width=max(1, int(w * s)))
        for p in (p0, p1):
            d.ellipse([(p[0] - w / 2) * s, (p[1] - w / 2) * s, (p[0] + w / 2) * s, (p[1] + w / 2) * s], fill=fill)
    def P(a, rr): return (c + rr * math.cos(a), c + rr * math.sin(a))
    segs, dots = [], []
    for k in range(6):
        a = math.radians(-90 + 60 * k)
        segs.append((P(a, 0), P(a, r), r * 0.13))
        if style == 0:
            for f, L in ((0.45, 0.30), (0.72, 0.21)):
                b = P(a, r * f)
                for sg in (-1, 1): segs.append((b, (b[0] + r * L * math.cos(a + sg * 0.85), b[1] + r * L * math.sin(a + sg * 0.85)), r * 0.10))
        elif style == 1:
            b = P(a, r * 0.58)
            for sg in (-1, 1): segs.append((b, (b[0] + r * 0.36 * math.cos(a + sg * 0.75), b[1] + r * 0.36 * math.sin(a + sg * 0.75)), r * 0.10))
            dots.append((P(a, r * 0.98), r * 0.13))
        elif style == 2:
            dots.append((P(a, r), r * 0.15))
            segs.append((P(a, r * 0.38), P(a + math.radians(60), r * 0.38), r * 0.10))
        elif style == 3:
            for f, L in ((0.32, 0.30), (0.55, 0.24), (0.78, 0.15)):
                b = P(a, r * f)
                for sg in (-1, 1): segs.append((b, (b[0] + r * L * math.cos(a + sg * 1.0), b[1] + r * L * math.sin(a + sg * 1.0)), r * 0.08))
        else:
            b = P(a, r * 0.7)
            for sg in (-1, 1): segs.append((b, (b[0] + r * 0.32 * math.cos(a + sg * 0.45), b[1] + r * 0.32 * math.sin(a + sg * 0.45)), r * 0.10))
            segs.append((P(a + math.radians(30), r * 0.3), P(a + math.radians(30), r * 0.45), r * 0.09))
    for pass_ in (0, 1):
        fill = edge if pass_ == 0 else col
        grow = r * 0.07 if pass_ == 0 else 0
        for p0, p1, w in segs: seg(p0, p1, w + grow, fill)
        for p, rr in dots: d.ellipse([(p[0] - rr - grow / 2) * s, (p[1] - rr - grow / 2) * s, (p[0] + rr + grow / 2) * s, (p[1] + rr + grow / 2) * s], fill=fill)
        cr = r * (0.34 if face else 0.18) + grow / 2
        d.ellipse([(c - cr) * s, (c - cr) * s, (c + cr) * s, (c + cr) * s], fill=fill)
        if style == 4 and pass_ == 1 and not face:
            d.ellipse([(c - r * 0.1) * s, (c - r * 0.1) * s, (c + r * 0.1) * s, (c + r * 0.1) * s], fill=edge)
    if face:
        fr = r * 0.34
        for sg in (-1, 1):
            ex, ey = c + sg * fr * 0.38, c - fr * 0.12
            d.ellipse([(ex - fr * 0.11) * s, (ey - fr * 0.15) * s, (ex + fr * 0.11) * s, (ey + fr * 0.15) * s], fill=INK)
            d.ellipse([(c + sg * fr * 0.62 - fr * 0.14) * s, (c + fr * 0.22 - fr * 0.09) * s, (c + sg * fr * 0.62 + fr * 0.14) * s, (c + fr * 0.22 + fr * 0.09) * s], fill=(255, 170, 190))
        d.arc([(c - fr * 0.3) * s, (c - fr * 0.05) * s, (c + fr * 0.3) * s, (c + fr * 0.45) * s], 20, 160, fill=INK, width=max(1, int(fr * 0.1 * s)))

@functools.lru_cache(maxsize=256)
def flake_img(r, style=0, face=False, col=WHITE, edge=FLAKE_EDGE):
    size = int(r * 2.4) + 4
    return aa_layer((size, size), lambda d, s: _flake_draw(d, s, size / 2, r, style, col, edge, face))

@functools.lru_cache(maxsize=512)
def flake_rot(r, style, face, ang, col=WHITE, edge=FLAKE_EDGE):
    im = flake_img(r, style, face, col, edge)
    return im if ang == 0 else im.rotate(ang, resample=Image.BICUBIC)

def put_flake(img, x, y, r, style=0, face=False, ang=0.0, col=WHITE, edge=FLAKE_EDGE):
    r = max(4, int(round(r)))
    a = int(round(ang / 6)) * 6 % 60 if not face else int(round(ang / 4)) * 4 % 360
    im = flake_rot(r, style, face, a, col, edge)
    comp(img, im, x - im.width / 2, y - im.height / 2)

# gentle ambient snowfall
FLAKES = [(random.Random(k).uniform(0, W), random.Random(k + 500).uniform(0, 1), random.Random(k + 900).uniform(0.6, 1.0),
           k % 5) for k in range(44)]
def snowfall(img, t, amt=1.0, y0=380, y1=1240, n=44, big=True):
    if amt <= 0.02: return
    d = ImageDraw.Draw(img)
    span = y1 - y0
    for k, (x0, ph, z, st) in enumerate(FLAKES[:n]):
        v = 55 + 50 * z
        y = y0 + ((ph * span + t * v) % span)
        x = x0 + 26 * math.sin(t * 0.9 + k * 1.3)
        if k % 3 == 0 and big:
            put_flake(img, x, y, (9 + 6 * z) * amt, st, False, t * 40 + k * 10)
            d = ImageDraw.Draw(img)
        else:
            r = (3 + 4 * z) * amt
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def flight(t, t0, t1, p0, p1, sway=70):
    """hero-flake drift from p0 (at t0) to p1 (at t1) with a side-to-side sway; returns (x, y, angle, q)."""
    q = prog(t, t0, t1 - t0)
    e = smooth(q)
    x = p0[0] + (p1[0] - p0[0]) * e + sway * math.sin(q * math.pi * 2.2) * (1 - q)
    y = p0[1] + (p1[1] - p0[1]) * (0.35 * q + 0.65 * e)
    return x, y, 140 * (1 - q) * math.sin(q * 3), q

# ---------------------------------------------------------------- scenery
def pine(d, x, base, s=1.0, col=(46, 120, 92), snow=(250, 252, 255)):
    d.rectangle([x - 12 * s, base - 50 * s, x + 12 * s, base], fill=(120, 80, 55))
    for j, (w2, y0, y1) in enumerate(((120, -60, -190), (95, -140, -265), (70, -215, -330))):
        d.polygon([(x - w2 * s, base + y0 * s), (x + w2 * s, base + y0 * s), (x, base + y1 * s)], fill=col)
        d.polygon([(x - w2 * 0.42 * s, base + (y1 + (y0 - y1) * 0.42) * s), (x + w2 * 0.42 * s, base + (y1 + (y0 - y1) * 0.42) * s),
                   (x, base + y1 * s)], fill=snow)
        for k in range(3):
            bx = x + (-w2 * 0.66 + k * w2 * 0.66) * s
            d.ellipse([bx - 22 * s, base + (y0 - 14) * s, bx + 22 * s, base + (y0 + 8) * s], fill=snow)

def snow_ground(d, y, col=(250, 252, 255), shade=(222, 234, 250), seed=1):
    rng = random.Random(seed)
    d.rectangle([0, y, W, H], fill=col)
    x = -80
    while x < W + 80:
        w2 = rng.uniform(220, 380)
        d.ellipse([x, y - rng.uniform(25, 60), x + w2, y + 60], fill=col)
        x += w2 * 0.7
    for j in range(7):
        yy = y + 120 + j * 95
        d.arc([rng.uniform(-200, 600), yy, rng.uniform(700, 1300), yy + 60], 200, 340, fill=shade, width=4)

def hills(d, y, col, seed=2, hmin=60, hmax=160):
    rng = random.Random(seed); x = -150
    while x < W + 150:
        w2 = rng.uniform(380, 620); hh = rng.uniform(hmin, hmax)
        d.ellipse([x, y - hh, x + w2, y + hh], fill=col)
        x += w2 * 0.6
    d.rectangle([0, y, W, H], fill=col)

def fence(d, x0, x1, y, col=(196, 140, 96), snow=(252, 253, 255)):
    d.rectangle([x0, y - 70, x1, y - 54], fill=col); d.rectangle([x0, y - 30, x1, y - 14], fill=col)
    for x in range(x0, x1 + 1, 74):
        d.rectangle([x - 14, y - 120, x + 14, y], fill=col)
        d.polygon([(x - 14, y - 120), (x, y - 138), (x + 14, y - 120)], fill=col)
        d.ellipse([x - 20, y - 146, x + 20, y - 118], fill=snow)
    d.rounded_rectangle([x0 - 6, y - 80, x1 + 6, y - 66], 7, fill=snow)

def bird_feeder(d, x, y):
    d.rectangle([x - 8, y, x + 8, y + 330], fill=(150, 105, 70))
    d.polygon([(x - 95, y - 10), (x, y - 85), (x + 95, y - 10)], fill=(220, 80, 80))
    d.ellipse([x - 100, y - 40, x + 100, y - 2], fill=(252, 253, 255))
    d.rectangle([x - 70, y - 12, x + 70, y + 58], fill=(240, 205, 150))
    d.rectangle([x - 82, y + 52, x + 82, y + 70], fill=(170, 120, 80))
    for k in range(9): d.ellipse([x - 60 + k * 14, y + 40, x - 52 + k * 14, y + 50], fill=(200, 150, 60))

def hutch(d, x, base):
    d.rectangle([x - 115, base - 200, x + 115, base], fill=(205, 130, 90))
    for j in range(5): d.line([(x - 115, base - 200 + j * 40), (x + 115, base - 200 + j * 40)], fill=(180, 110, 75), width=4)
    d.polygon([(x - 140, base - 195), (x, base - 300), (x + 140, base - 195)], fill=(140, 80, 160))
    d.polygon([(x - 150, base - 192), (x - 120, base - 215), (x, base - 310), (x + 120, base - 215), (x + 150, base - 192), (x, base - 285)], fill=(252, 253, 255))
    d.rounded_rectangle([x - 50, base - 120, x + 50, base], 40, fill=(110, 60, 45))
    heart(d, x, base - 180, 20, (255, 140, 170))

def carrot_top(d, x, y):
    d.polygon([(x - 18, y), (x + 18, y), (x, y + 30)], fill=(255, 140, 40))
    for a in (-30, 0, 30):
        ang = math.radians(-90 + a)
        d.line([(x, y), (x + 40 * math.cos(ang), y + 40 * math.sin(ang))], fill=(70, 170, 80), width=9)

def sledge(d, x, base, s=1.0):
    d.arc([x - 150 * s, base - 30 * s, x - 90 * s, base + 30 * s], 90, 270, fill=(150, 90, 50), width=int(10 * s))
    d.line([(x - 120 * s, base + 30 * s), (x + 150 * s, base + 30 * s)], fill=(150, 90, 50), width=int(10 * s))
    for k in (-80, 0, 80): d.line([(x + k * s, base - 10 * s), (x + k * s, base + 30 * s)], fill=(150, 90, 50), width=int(10 * s))
    d.rounded_rectangle([x - 130 * s, base - 40 * s, x + 140 * s, base - 8 * s], int(12 * s), fill=(225, 60, 60))
    d.rounded_rectangle([x - 130 * s, base - 50 * s, x + 140 * s, base - 34 * s], int(8 * s), fill=(252, 253, 255))

GROUND = 1200

def background(theme):
    if theme in ("intro", "outro"):
        bg = vgrad((255, 196, 220), (196, 214, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        glow(bg, 540, 760, 300, (255, 245, 220), 110, 7); d = ImageDraw.Draw(bg)
        hills(d, 1010, (226, 232, 255), 3, 70, 150)
        for x, s in ((80, 0.9), (210, 0.65), (880, 0.75), (1010, 1.0)): pine(d, x, 1100, s, (70, 140, 120))
        snow_ground(d, 1120, seed=4)
        return bg
    if theme == "one":
        bg = vgrad((150, 205, 255), (226, 242, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 200, 470, 1.0, (240, 246, 255)); cloud(d, 900, 430, 0.8, (240, 246, 255))
        hills(d, 1000, (218, 232, 252), 5, 60, 130)
        fence(d, 0, W, 1110)
        snow_ground(d, 1120, seed=1)
        bird_feeder(d, 980, 820)
        return bg
    if theme == "two":
        bg = vgrad((140, 215, 215), (226, 248, 240)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        hills(d, 980, (205, 232, 230), 7, 50, 120)
        for x, s in ((60, 1.2), (330, 0.7), (520, 0.55), (700, 0.75), (900, 1.05), (1060, 0.85)): pine(d, x, 1080, s, (40, 120, 100))
        snow_ground(d, 1110, seed=2)
        return bg
    if theme == "three":
        bg = vgrad((255, 196, 160), (255, 236, 214)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        glow(bg, 820, 720, 200, (255, 240, 200), 110, 6); d = ImageDraw.Draw(bg)
        d.ellipse([770, 670, 870, 770], fill=(255, 238, 190))
        hills(d, 1000, (250, 224, 214), 9, 50, 110)
        snow_ground(d, 1110, (255, 250, 248), (240, 226, 226), seed=3)
        hutch(d, 960, 1150)
        for x in (430, 540, 650): carrot_top(d, x, 1575)
        return bg
    if theme == "four":
        bg = vgrad((196, 180, 255), (240, 232, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        hills(d, 960, (226, 220, 252), 11, 80, 170)
        for x, s in ((150, 0.6), (300, 0.45), (1000, 0.7)): pine(d, x, 1040, s, (90, 110, 160))
        snow_ground(d, 1110, (252, 250, 255), (230, 224, 248), seed=5)
        sledge(d, 960, 1160, 0.75)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- SNOW COUNT strip (top device)
SX = [195, 325, 455, 585, 715]
SY = 318

def draw_strip(img, t, th=None, all_lit=False):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([110, SY - 68, 970, SY + 68], 40, fill=(30, 50, 120, 150))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    n = 5 if all_lit else count_now(th, t)
    times = [] if all_lit else ([None] * COUNT_BASE[th] + count_times(th))
    for k in range(5):
        x = SX[k]; lit = k < n
        st = times[k] if (not all_lit and k < len(times)) else None
        pul = pulse(t, [st], 0.4) if st is not None else 0
        r = 50 * (1 + 0.15 * pul)
        if lit:
            d.ellipse([x - r, SY - r, x + r, SY + r], fill=(225, 242, 255), outline=WHITE, width=5)
            p = pop_in(t, st, 0.4) if st is not None else 1.0
            put_flake(img, x, SY - 6, 34 * min(1.1, p), k % 5, False, 0)
            d = ImageDraw.Draw(img)
            outlined(d, (x + 30, SY + 30), str(k + 1), font(34, True), YEL, stroke=DEEP, sw=5, anchor="mm")
        else:
            d.ellipse([x - r, SY - r, x + r, SY + r], fill=(70, 90, 160), outline=(130, 150, 210), width=4)
            outlined(d, (x, SY + 2), str(k + 1), font(46, True), (150, 170, 225), stroke=DEEP, sw=3, anchor="mm")
    lp = pulse(t, [s for s in times if s is not None], 0.4) if not all_lit else 0
    outlined(d, (865, SY - 10), str(n), font(int(84 * (1 + 0.25 * lp)), True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (865, SY + 44), "SNOW COUNT", font(22, True), (200, 230, 255), stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(112 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TFACT[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 54, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

def big_number(img, t, st, num, x, y, col=YEL, dur=0.9, size=150):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    sc = ease_back(min(1, q / 0.3))
    d = ImageDraw.Draw(img)
    outlined(d, (x, y - 40 * q), str(num), font(max(10, int(size * sc)), True), col, stroke=WHITE, sw=10, anchor="mm")

# ---------------------------------------------------------------- lyrics
SNOWC = (130, 205, 255)
COLW = {"look": YEL, "up": YEL, "snow": SNOWC, "here": SNOWC, "one": YEL, "two": YEL, "three": YEL, "four": YEL,
        "five": YEL, "six": YEL, "white": SNOWC, "snowflake": SNOWC, "snowflakes": SNOWC, "drifting": SNOWC,
        "down": SNOWC, "count": YEL, "points": (255, 170, 120), "sparkly": (255, 170, 230), "crown": GOLD,
        "stick": (120, 235, 200), "tongue": (255, 140, 170), "out": (120, 235, 200), "come": SNOWC, "cold": SNOWC,
        "tickly": (255, 150, 200), "melting": (120, 235, 200), "fast": (120, 235, 200), "gone": (120, 235, 200),
        "true": (120, 235, 200), "bunny": (200, 165, 255), "hops": (200, 165, 255), "flakes": SNOWC,
        "land": SNOWC, "bunny's": (200, 165, 255), "ears": (255, 160, 190), "wiggles": (255, 170, 120),
        "giggles": (255, 150, 200), "laughs": (255, 150, 200), "cheers": (255, 150, 200), "chick": YEL,
        "peeping": YEL, "hop": YEL, "peekaboo": (255, 170, 120), "same": (200, 160, 255), "special": (255, 150, 200),
        "you": (255, 150, 200), "twirl": SNOWC, "fly": SNOWC, "catch": (120, 235, 200), "wave": (120, 235, 200),
        "goodbye": (120, 235, 200), "pip": PIPC}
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

def pip_at(img, t, flip=None, joy=False, lift=0, dx=0, lean=0, ground=PG, mouth=None):
    return draw_pip(img, t, PX + dx, ground, PS, flip_override=flip, joy=joy, lift=lift, lean=lean, mouth=mouth)

def blink_at(t, off=0.0): return ((t + off) % 3.3) < 0.13

LENS_C, LENS_R = (735, 745), 215

def lens(img, t, amt, pts_t):
    if amt <= 0: return
    cx, cy = LENS_C; R = LENS_R * min(1.08, amt)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    # handle toward Pip's beak
    hx0, hy0 = cx - R * 0.72, cy + R * 0.72
    ld.line([(hx0, hy0), (hx0 - 110 * amt, hy0 + 110 * amt)], fill=(150, 95, 60, 255), width=int(46 * amt))
    ld.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(214, 236, 255, 235))
    img.alpha_composite(lay)
    # big flake inside
    fr = int(165 * min(1.0, amt))
    put_flake(img, cx, cy, fr, 0, True, 0)
    d = ImageDraw.Draw(img)
    for k, st in enumerate(pts_t):
        if t < st: continue
        a = math.radians(-90 + 60 * k)
        tx, ty = cx + fr * 1.0 * math.cos(a), cy + fr * 1.0 * math.sin(a)
        rr = 26 * (1 + 0.4 * pulse(t, [st], 0.4))
        d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], fill=YEL, outline=WHITE, width=4)
        outlined(d, (tx, ty + 1), str(k + 1), font(34, True), DEEP, stroke=WHITE, sw=3, anchor="mm")
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(150, 95, 60), width=int(22 * amt))
    d.ellipse([cx - R + 12, cy - R + 12, cx + R - 12, cy + R - 12], outline=(255, 210, 150), width=5)
    d.arc([cx - R * 0.75, cy - R * 0.75, cx + R * 0.75, cy + R * 0.75], 200, 250, fill=WHITE, width=10)

def scene_one(img, t):
    th = "one"; d = ImageDraw.Draw(img)
    looks = word_times(th, 0, "look"); snow_t = wt1(th, 0, "snow")
    one, drift, down = wt1(th, 1, "one"), wt1(th, 1, "drifting"), we1(th, 1, "down")
    pts = point_times(); sparkly, crown = wt1(th, 3, "sparkly"), wt1(th, 3, "crown")
    snowfall(img, t, smooth(prog(t, snow_t - 0.3, 1.2)))
    lens_amt = ease_back(prog(t, line_t(th, 2) - 0.35, 0.45)) if t >= line_t(th, 2) - 0.35 else 0
    lens(img, t, lens_amt, pts)
    if sparkly - 0.1 <= t:
        twinkles(img, t, sparkly, (LENS_C[0] - 220, LENS_C[1] - 220, LENS_C[0] + 220, LENS_C[1] + 220), 14, 1.6, 9)
    lean = 0
    if looks[0] - 0.1 <= t < one: lean = 10 * window_amt(t, looks[0] - 0.1, one - 0.3, 0.25)
    joy = (snow_t <= t < snow_t + 0.8) or t >= down
    flip = None
    if snow_t <= t < snow_t + 0.7: flip = 120
    if t >= line_t(th, 2) - 0.2: flip = 60 if int((t - line_t(th, 2)) / (2 * E)) % 2 else 35
    if crown <= t: flip = 120
    ret, tilt = pip_at(img, t, flip=flip, joy=joy, lean=lean, lift=18 * pulse(t, [down, crown], 0.45))
    bx, by = pip_pt(PX, PG, PS, ret, tilt, 190, 40)
    # hero flake drifts down onto Pip's beak
    if t >= one - 0.6:
        x, y, ang, q = flight(t, one - 0.6, down, (800, 430), (bx, by - 22))
        if q >= 1: x, y, ang = bx, by - 22, 0
        put_flake(img, x, y, 40, 0, True, ang)
    big_number(img, t, one, 1, 760, 600, YEL, 0.9, 160)
    burst(img, t, looks[0], "LOOK UP!", 720, 620, YEL, 0.8, 96)
    burst2(img, t, snow_t, "SNOW!", 760, 560, WHITE, 0.9, 110, stroke=DEEP)
    burst2(img, t, down, "PLINK!", 520, 760, WHITE, 0.6, 70, stroke=DEEP)
    burst(img, t, crown, "SPARKLY!", 700, 1040, (255, 170, 230), 1.0, 84)
    draw_label(img, t, th)

def scene_two(img, t):
    th = "two"
    stick, tongue0, come = wt1(th, 0, "stick"), wt1(th, 0, "tongue"), wt1(th, 0, "come")
    cts = count_times(th)
    tick = word_times(th, 2, "tickly"); tongue2 = wt1(th, 2, "tongue")
    melt, gone, true_ = wt1(th, 3, "melting"), wt1(th, 3, "gone"), wt1(th, 3, "true")
    snowfall(img, t, 1.0)
    open_mouth = (stick - 0.1 <= t < cts[-1] + 0.3)
    lean = 12 * window_amt(t, stick - 0.1, cts[-1] + 0.1, 0.25)
    giggle = tick[0] - 0.1 <= t < line_e(th, 2) + 0.2
    if giggle: lean = 7 * math.sin(t * 22)
    joy = giggle or (gone <= t < gone + 0.9) or t >= true_
    flip = None
    if giggle: flip = 120 if int(t / E) % 2 else 60
    if melt - 0.1 <= t < gone: flip = -15
    if gone <= t < true_ + 0.2: flip = 150
    mouth = True if open_mouth else (True if giggle and int(t / (E / 2)) % 2 else None)
    ret, tilt = pip_at(img, t, flip=flip, joy=joy, lean=lean, mouth=mouth, lift=14 * pulse(t, tick + [true_], 0.4))
    mx, my = pip_pt(PX, PG, PS, ret, tilt, 190, 188)
    starts = [(760, 420), (930, 470)]
    for k, st in enumerate(cts):
        t0 = come - 0.6 + k * 0.5
        if t0 <= t < st:
            x, y, ang, q = flight(t, t0, st, starts[k], (mx, my - 10), 60)
            put_flake(img, x, y, 36 * (1 - 0.3 * q), 1 + k, True, ang)
        twinkles(img, t, st, (mx - 80, my - 120, mx + 80, my + 20), 6, 0.8, 3 + k)
    # melting drops
    if melt - 0.1 <= t < gone + 0.6:
        d = ImageDraw.Draw(img)
        q = prog(t, melt - 0.1, gone + 0.6 - melt + 0.1)
        for j in range(3):
            dx = (j - 1) * 26; dy = 40 + 220 * ((q * 1.6 + j * 0.3) % 1)
            dxp, dyp = mx + dx, my + dy
            d.ellipse([dxp - 10, dyp - 10, dxp + 10, dyp + 12], fill=(140, 205, 255))
            d.polygon([(dxp - 9, dyp - 4), (dxp + 9, dyp - 4), (dxp, dyp - 22)], fill=(140, 205, 255))
    for k, st in enumerate(cts):
        big_number(img, t, st, k + 1, [700, 860][k], 620, YEL, 0.9, 160)
    burst2(img, t, stick, "AAAH!", 720, 600, WHITE, 0.8, 100, stroke=DEEP)
    burst(img, t, come, "HERE THEY COME!", 640, 560, (120, 235, 200), 0.9, 76)
    for k, st in enumerate(tick):
        burst(img, t, st, "HEE HEE!", [720, 820][k % 2], [600, 760][k % 2], (255, 150, 200), 0.6, 92)
    burst2(img, t, tongue2, "TICKLY!", 760, 640, WHITE, 0.8, 96, stroke=DEEP)
    burst(img, t, melt, "DRIP, DRIP!", 720, 620, ICE, 0.9, 90)
    burst2(img, t, gone, "ALL GONE!", 720, 600, WHITE, 1.0, 100, stroke=DEEP)
    draw_label(img, t, th)

EAR_PTS = [(88, 22), (172, 22), (172, 70)]
def scene_three(img, t):
    th = "three"; d = ImageDraw.Draw(img)
    hops, out_t, snow_t = wt1(th, 0, "hops"), wt1(th, 0, "out"), wt1(th, 0, "snow")
    lands = [wt1(th, 1, w) for w in ("land", "bunny's", "ears")]
    cts = count_times(th); wig = wt1(th, 2, "wiggles"); wig_e = line_e(th, 2) + 0.25
    gig, laughs, cheers = wt1(th, 3, "giggles"), wt1(th, 3, "laughs"), wt1(th, 3, "cheers")
    snowfall(img, t, 0.8)
    BX, BG, BS = 735, 1212, 1.0
    pin = prog(t, verse_t(th) - 0.1, snow_t + 0.3 - verse_t(th) + 0.1)
    bx = 1250 - (1250 - BX) * smooth(pin)
    hop = 70 * abs(math.sin(math.pi * pin * 3)) if pin < 1 else 0
    hop += 40 * pulse(t, [gig, laughs, cheers], 0.4)
    ang = 0.0
    if wig - 0.1 <= t < wig_e: ang = 9 * math.sin((t - wig) * 26)
    if laughs <= t < cheers + 0.6: ang = 5 * math.sin(t * 16)
    arms = "up" if t >= cheers - 0.1 or (gig <= t < gig + 0.5) else "down"
    spr = bunny_scaled(arms, BS)
    shadow(img, bx, BG, 170 * BS * (1 - hop / 400))
    bottom = BG + 6 - hop
    paste_rot(img, spr, bx, bottom, ang)
    # flakes land on Bunny's ears; count glow; wiggle shakes them off
    for k, st in enumerate(lands):
        ex, ey = spr_pt(bx, bottom, spr.width, spr.height, ang, EAR_PTS[k][0] * BS, EAR_PTS[k][1] * BS)
        t0 = st - 1.0
        if t0 <= t < st:
            x, y, a2, q = flight(t, t0, st, (500 + 180 * k, 420), (ex, ey - 18), 50)
            put_flake(img, x, y, 30, 2 + k % 3, True, a2)
        elif st <= t < wig + 0.15 * k + 0.2:
            g = pulse(t, [cts[k]], 0.45)
            if t >= cts[k]: glow(img, ex, ey - 18, 50, (255, 240, 150), int(140 * (0.5 + 0.5 * g)), 4)
            put_flake(img, ex, ey - 18, 30 * (1 + 0.25 * g), 2 + k % 3, True, 0)
        elif t >= wig + 0.15 * k + 0.2:
            q = prog(t, wig + 0.15 * k + 0.2, 0.9)
            if q < 1:
                put_flake(img, ex + (k - 1) * 260 * q, ey - 18 - 260 * q + 400 * q * q, 30 * (1 - 0.5 * q), 2 + k % 3, True, q * 300)
    d = ImageDraw.Draw(img)
    for k, st in enumerate(cts):
        ex, ey = spr_pt(bx, bottom, spr.width, spr.height, ang, EAR_PTS[k][0] * BS, EAR_PTS[k][1] * BS)
        big_number(img, t, st, k + 1, ex + [-70, 70, 120][k], ey - 120, YEL, 0.9, 120)
    hearts_up(img, t, gig, bx, 900, 1.4, 6, 33)
    twinkles(img, t, cheers, (bx - 250, 650, bx + 200, 1000), 12, 1.5, 34)
    joy = t >= wig
    flip = 120 if (t >= cheers - 0.1 or pulse(t, cts, 0.4) > 0.3) else None
    pip_at(img, t, flip=flip, joy=joy, lift=18 * pulse(t, [laughs, cheers] + cts, 0.4))
    burst(img, t, hops, "HOP!", 880, 650, (200, 165, 255), 0.6, 96)
    burst(img, t, out_t, "HOP!", 760, 600, (200, 165, 255), 0.6, 96)
    burst2(img, t, wig, "WIGGLE!", 720, 1060, WHITE, 1.0, 92, stroke=DEEP)
    burst(img, t, gig, "HA HA!", 700, 640, (255, 150, 200), 0.7, 96)
    burst(img, t, cheers, "HOORAY!", 720, 620, (255, 150, 200), 1.0, 104)
    draw_label(img, t, th)

def scene_four(img, t):
    th = "four"; d = ImageDraw.Draw(img)
    hopz = word_times(th, 0, "hop"); chick_t = wt1(th, 0, "chick")
    cts = count_times(th); peek = wt1(th, 1, "peekaboo"); peek_e = we1(th, 1, "peekaboo")
    row_w = [wt1(th, 2, w) for w in ("no", "two", "snowflakes", "look", "same")]
    special, you = wt1(th, 3, "special"), wt1(th, 3, "you")
    snowfall(img, t, 0.7)
    CX, CG, CS = 735, 1215, 1.35
    pin = prog(t, verse_t(th) - 0.1, hopz[-1] + 0.3 - verse_t(th) + 0.1)
    cx = 1250 - (1250 - CX) * smooth(pin)
    hop = 60 * pulse(t, hopz, 0.4) + 30 * pulse(t, [you], 0.45)
    if pin < 1 and t < hopz[0]: hop = 40 * abs(math.sin(t * 7))
    covering = peek - 0.45 <= t < peek_e - 0.05
    wing = t >= you - 0.1
    spr = chick_scaled(wing, CS)
    shadow(img, cx, CG, 130 * CS)
    top = CG - spr.height + 4 - hop
    comp(img, spr, cx - spr.width / 2, top)
    d = ImageDraw.Draw(img)
    if covering:
        for sg in (-1, 1):
            ex, ey = cx + sg * 30 * CS, top + 92 * CS
            d.ellipse([ex - 30 * CS, ey - 22 * CS, ex + 30 * CS, ey + 22 * CS], fill=(250, 200, 50))
    heads = [(cx - 28 * CS, top + 45 * CS), (cx + 32 * CS, top + 50 * CS)]
    for k, st in enumerate(cts):
        t0 = st - 1.0
        hx, hy = heads[k]
        if t0 <= t < st:
            x, y, a2, q = flight(t, t0, st, (560 + 260 * k, 430), (hx, hy - 14), 50)
            put_flake(img, x, y, 30, 3 + k, True, a2)
        elif st <= t < row_w[0]:
            g = pulse(t, [st], 0.45)
            put_flake(img, hx, hy - 14, 30 * (1 + 0.25 * g), 3 + k, True, 0)
        elif t >= row_w[0]:
            q = prog(t, row_w[0] - 0.1, 0.5)
            if q < 1: put_flake(img, hx, hy - 14 - 300 * smooth(q), 30, 3 + k, True, q * 200)
    # "no two snowflakes look the same": a row of 5 different flakes
    for k, st in enumerate(row_w):
        p = pop_in(t, st - 0.05, 0.4)
        if p <= 0: continue
        x = 175 + 182 * k; y = 640 + 14 * math.sin(t * 3 + k)
        sp = pulse(t, [special], 0.6)
        if t >= special - 0.1: glow(img, x, y, 90, (255, 235, 170), int(100 + 60 * sp), 4)
        put_flake(img, x, y, 64 * min(1.1, p) * (1 + 0.12 * sp), k, True, 6 * math.sin(t * 2 + k))
        d = ImageDraw.Draw(img)
    hearts_up(img, t, you, 540, 900, 1.6, 9, 44)
    joy = (peek_e <= t < peek_e + 0.8) or t >= special
    flip = 120 if (t >= you - 0.1 or pulse(t, cts, 0.4) > 0.3) else None
    pip_at(img, t, flip=flip, joy=joy, lift=18 * pulse(t, cts + [you], 0.45))
    for k, st in enumerate(hopz):
        burst(img, t, st, "HOP!", [880, 760, 640][k % 3], [600, 560, 600][k % 3], YEL, 0.5, 92)
    for k, st in enumerate(cts):
        big_number(img, t, st, k + 4, [600, 880][k], 820, YEL, 0.9, 140)
    burst2(img, t, peek_e - 0.1, "PEEKABOO!", 700, 1000, WHITE, 1.0, 96, stroke=DEEP)
    burst(img, t, you, "SO ARE YOU!", 600, 900, (255, 150, 200), 1.2, 92)
    draw_label(img, t, th)

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    snowfall(img, t, smooth(prog(t, 0.1, 1.2)))
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    spots = [(700, 640), (900, 720), (690, 900), (900, 950)]
    for k, (x, y) in enumerate(spots):
        q = pop_in(t, TITLE_T[min(k + 1, len(TITLE_T) - 1)], 0.4)
        if q <= 0: continue
        put_flake(img, x, y + 12 * math.sin(t * 3 + k), 72 * min(1.1, q), k + 1, k % 2 == 0, 10 * math.sin(t + k))
    d = ImageDraw.Draw(img)
    outlined(d, (540, 165), "CATCH A", fit_font(d, "CATCH A", int(130 * sc), 1000), (120, 235, 200), stroke=DEEP, sw=13, anchor="mm")
    outlined(d, (540, 315), "SNOWFLAKE!", fit_font(d, "SNOWFLAKE!", int(150 * sc), 1000), WHITE, stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 445), "count 1 to 5 with Pip", fit_font(d, "count 1 to 5 with Pip", 60, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    ret, tilt = draw_pip(img, t, PX + 30, PG, 0.95, flip_override=120 if t >= TITLE_T[2] else 60, joy=t >= TITLE_T[5],
                         lift=30 * pulse(t, [TITLE_T[5]], 0.45))
    if t >= TITLE_T[2]:
        bx, by = pip_pt(PX + 30, PG, 0.95, ret, tilt, 190, 30)
        x, y, a, q = flight(t, TITLE_T[2] - 0.3, TITLE_T[5], (560, 560), (bx, by - 40), 60)
        put_flake(img, x, y + (6 * math.sin(t * 4) if q >= 1 else 0), 42, 0, True, a if q < 1 else 0)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    snowfall(img, t, 1.0)
    fin = t >= oh["five"]
    waving = t >= oh["wave"]
    hops = [oh["one"], oh["five"], oh["catch"], oh["wave"]]
    hop = 22 * pulse(t, hops, 0.45)
    # 5 big snowflakes twirl in a ring
    if t < end_t:
        tw = smooth(prog(t, oh["twirl"] - 0.2, 1.0))
        for k in range(5):
            st = oh["one"] + k * 0.12
            p = pop_in(t, st, 0.4)
            if p <= 0: continue
            a = math.radians(-90 + 72 * k) + tw * 2.2 + (t - oh["twirl"]) * 0.8 * tw
            x = 540 + 300 * math.cos(a); y = 700 + 170 * math.sin(a)
            put_flake(img, x, y, 56 * min(1.1, p), k, True, 0)
            d = ImageDraw.Draw(img)
            outlined(d, (x + 44, y + 44), str(k + 1), font(40, True), YEL, stroke=DEEP, sw=5, anchor="mm")
    draw_bunny(img, t, 610, 1205, 0.75, "up" if fin and int(t / (2 * E)) % 2 == 0 else "down", hop * 0.8)
    draw_chick(img, t, 880, 1210, 1.0, waving and int(t / E) % 2 == 0, hop)
    draw_pip(img, t, 300, 1210, 0.85, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if waving else (120 if fin else None),
             joy=fin, lift=26 * pulse(t, [oh["five"]], 0.45))
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "1, 2, 3, 4, 5!", fit_font(d, "1, 2, 3, 4, 5!", int(112 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, None, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"one": scene_one, "two": scene_two, "three": scene_three, "four": scene_four}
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
