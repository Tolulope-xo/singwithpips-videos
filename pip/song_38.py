"""Sing with Pip #38 — "Little Helpers, Help with Pip!" — original routine song about toddler-sized chores.
Original rhyme, original tune (G major, 72 BPM, "front-porch blues shuffle": Karplus-Strong steel-string guitar
boogie riff (root-5th / root-6th shuffle), upright bass, brushed shuffle kit + foot stomps, harmonica lead with
bends, wood-block ticks; a harmonica slide + guitar strum intro hook). Verses I-vi-IV-V (G-Em-C-D); intro C-D,
outro C-D-G.
Format: ROUTINE SONG in 4 JOBS (water the plants / match the socks / feed the fish / set the table). Lines 1-3 do
the job step by step; line 4 is the shared refrain "Helping hands, hooray, hooray!" (Pip throws his flippers up,
HOORAY bursts, a window lights in the HELPER HOUSE).
NEW device: HELPER HOUSE at the top — a little house with 4 windows; each finished job lights its window with the
job's icon (drop / sock / fish / cup) and a heart pops over the roof when all 4 are done.
NEW accessory: Pip's striped helper apron (drawn over the unchanged sprite). Pip identical to video #1;
Bunny + Chick as in earlier videos; new Goldfish character.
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
SOCKC = {"red": (235, 70, 70), "blue": (70, 140, 240), "yellow": (255, 205, 40)}
FISHC = (255, 140, 40)
THEMES = ["plants", "socks", "fish", "table"]
TJOB = {"plants": "WATER THE PLANTS", "socks": "MATCH THE SOCKS", "fish": "FEED THE FISH", "table": "SET THE TABLE"}
TCOL = {"plants": (120, 215, 120), "socks": (255, 150, 150), "fish": (255, 175, 90), "table": (150, 200, 255)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["D5", "D5", "G5", "B5", "A5", "G5", "E5"]
M2 = ["E5", "G5", "E5", "D5", "B4", "D5", "E5"]
M3 = ["C5", "E5", "G5", "C6", "B5", "A5", "A5"]
M4 = ["A5", "A5", "B5", "A5", "F#5", "A5", "G5"]
MO1 = ["C5", "E5", "G5", "E5", "A5", "G5", "E5"]
MO2 = ["D5", "F#5", "A5", "C6", "B5", "A5", "G5"]

REFRAIN = "Help-ing hands, hoo-ray, hoo-ray!"
VERSES = [
    ("plants", ["Fill the can and wa-ter, drip!", "Lit-tle plants drink sip, sip, sip!",
                "Now they grow so tall to-day!", REFRAIN]),
    ("socks", ["Pick a sock, now find its twin,", "Roll them up and drop them in!",
               "Red, blue, yel-low, put a-way!", REFRAIN]),
    ("fish", ["Gold-fish swim-ming round and round,", "Bub-bles pop with-out a sound,",
              "Just one pinch of food a day!", REFRAIN]),
    ("table", ["Plate and cup and spoon for you,", "One for Bun-ny, Chick-y too!",
               "Lunch is read-y, let's all say:", REFRAIN]),
]
OUTRO = ["Wa-ter, match, and feed, and set,", "I love help-ing, don't for-get!"]
TITLE_WORDS = ["Little", "helpers,", "help", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("plants", 2, 6), ("socks", 6, 10), ("fish", 10, 14), ("table", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.5 * E for k in range(5)]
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
def done_t(th): return wt1(th, 3, "hands")
def hoorays(th): return word_times(th, 3, "hooray")
def done_count(t): return sum(t >= done_t(th) for th in THEMES)

def outro_hits():
    return dict(water=wt1("outro", 0, "water"), match=wt1("outro", 0, "match"), feed=wt1("outro", 0, "feed"),
                set=wt1("outro", 0, "set"), love=wt1("outro", 1, "love"), helping=wt1("outro", 1, "helping"),
                forget=wt1("outro", 1, "forget"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "plants"
    ev += [(wt1(th, 0, "fill"), "glug"), (wt1(th, 0, "water"), "pour"), (wt1(th, 0, "drip"), "drip")]
    ev += [(st, "sip") for st in word_times(th, 1, "sip")]
    ev += [(wt1(th, 2, "grow"), "rise"), (wt1(th, 2, "tall"), "bloom")]
    th = "socks"
    ev += [(wt1(th, 0, "sock"), "pop"), (wt1(th, 0, "twin"), "ding"), (wt1(th, 1, "roll"), "roll"),
           (wt1(th, 1, "in"), "thunk")]
    ev += [(wt1(th, 2, c), "boing") for c in ("red", "blue", "yellow")]
    ev += [(wt1(th, 2, "away"), "drawer")]
    th = "fish"
    ev += [(wt1(th, 0, "goldfish"), "swish"), (wt1(th, 0, "round", 1), "swish")]
    ev += [(wt1(th, 1, "bubbles"), "bubble"), (wt1(th, 1, "pop"), "plop"), (wt1(th, 1, "sound"), "bubble")]
    ev += [(wt1(th, 2, "pinch"), "sprinkle"), (wt1(th, 2, "day"), "gulp")]
    th = "table"
    ev += [(wt1(th, 0, "plate"), "clink"), (wt1(th, 0, "cup"), "clink2"), (wt1(th, 0, "spoon"), "ting")]
    ev += [(wt1(th, 1, "bunny"), "pop"), (wt1(th, 1, "chicky"), "pop")]
    ev += [(wt1(th, 2, "lunch"), "bloom"), (wt1(th, 2, "say"), "ding")]
    for th in THEMES:
        ev += [(done_t(th), "tick")] + [(st, "hooray") for st in hoorays(th)]
    oh = outro_hits()
    ev += [(oh["water"], "drip"), (oh["match"], "pop"), (oh["feed"], "bubble"), (oh["set"], "clink"),
           (oh["love"], "chime"), (oh["forget"], "bloom")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(38)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def ks(m, d, bright=0.5, seed=0):
        """Karplus-Strong plucked steel string"""
        f = midi_f(m); p = max(2, int(round(SR / f))); L = int(d * SR)
        r = np.random.default_rng(seed + m)
        buf = r.uniform(-1, 1, p)
        buf = bright * buf + (1 - bright) * np.convolve(buf, np.ones(3) / 3, "same")
        y = np.zeros(L); y[:p] = buf
        for i in range(p, L, p):
            seg = y[i - p:i]
            nxt = 0.5 * (seg + np.roll(seg, 1)) * 0.996
            y[i:i + p] = nxt[: min(p, L - i)]
        return y * np.clip((d - np.arange(L) / SR) / 0.03, 0, 1)
    @functools.lru_cache(None)
    def harp(m, d, bend=True):
        """harmonica: reedy odd-heavy partials, breathy noise, vibrato, optional bend up into the note"""
        t = T(d); f = midi_f(m)
        bendf = (1 - 0.06 * np.exp(-t * 18)) if bend else 1
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.25)
        ph = 2 * np.pi * f * np.cumsum(bendf * vib) / SR
        y = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.55 * np.sin(3 * ph) + 0.3 * np.sin(4 * ph) + 0.25 * np.sin(5 * ph)
        br = np.random.default_rng(m).standard_normal(len(t)); br = np.convolve(br, np.ones(6) / 6, "same")
        y = y + 0.25 * br
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def ubass(m, d=0.45):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
        thump = np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 80) * 0.2
        return (y + thump) * np.minimum(1, t / 0.005) * np.exp(-t * 3.8) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def brush(seed=5, d=0.16, dec=24):
        t = T(d); x = np.random.default_rng(seed).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.minimum(1, t / 0.012) * np.exp(-t * dec)
    @functools.lru_cache(None)
    def stomp():
        t = T(0.25); fr = 55 + 70 * np.exp(-t * 35)
        return (np.sin(2 * np.pi * np.cumsum(fr) / SR) + np.random.default_rng(8).standard_normal(len(t)) * np.exp(-t * 60) * 0.3) * np.exp(-t * 12)
    @functools.lru_cache(None)
    def wblock(f=1250):
        t = T(0.08); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 70)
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
    def drip(f=1400):
        t = T(0.18); fr = f * (1 + 1.2 * t / 0.18)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 25)
    def clink(f=2600):
        t = T(0.5); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (8 + 4 * h)) / h for h in (1, 2.4, 3.9))
    def thunk():
        t = T(0.2); return (np.sin(2 * np.pi * 120 * t) + noise(0.2, 6, 77) * 0.5) * np.exp(-t * 22)

    CH = {"G": (55, 59, 62, 67), "Em": (52, 55, 59, 64), "C": (48, 52, 55, 60), "D": (50, 54, 57, 62)}
    RT = {"G": 43, "Em": 40, "C": 36, "D": 38}
    SW = 4 / 3 * E   # swung off-beat
    prog_ = ["C", "D"] + ["G", "Em", "C", "D"] * 4 + ["C", "D", "G"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # boogie guitar riff: root + 5th / root + 6th, swung
            for k in range(4):
                ints = [7, 7, 9, 9] if ch != "Em" else [7, 7, 8, 7]
                tb = t0 + 2 * k * E
                for dt, iv in ((0, ints[k] if k % 2 else 7), (SW, 9 if k % 2 else 7)):
                    add(ks(rt + 12, round(0.42, 2), 0.6, 1), tb + dt, 0.06)
                    add(ks(rt + 12 + iv, round(0.42, 2), 0.6, 2), tb + dt + 0.004, 0.05)
            # upright bass walking quarters
            walk = (0, 4, 7, 9) if ch != "Em" else (0, 3, 7, 10)
            for k, iv in enumerate(walk):
                add(ubass(rt - 12 + 12 + iv if rt < 40 else rt + iv - 12 + 12, round(2 * E * 0.92, 3)), t0 + 2 * k * E, 0.42)
            if b >= 1:
                for k in range(4):
                    add(stomp(), t0 + 2 * k * E, 0.35 if k % 2 == 0 else 0.18)
                    add(brush(5 + k, 0.2, 14), t0 + 2 * k * E, 0.05 if k % 2 == 0 else 0.11)
                    add(brush(11, 0.08, 40), t0 + 2 * k * E + SW, 0.05)
            if role in (0, 1, 2):
                add(wblock(1250), t0 + 6 * E + SW, 0.05)
            if role == 3 or b in (18, 19):
                # harmonica answer lick at the end of the bar
                for m, k, dd in ((cm[3] + 12, 6, 0.5), (cm[2] + 12, 6.66, 0.4), (cm[3] + 12, 7, 0.9)):
                    add(harp(m, round(dd * E * 0.95 + 0.05, 3), k == 6), t0 + k * E, 0.035)
        else:
            for j, m in enumerate((43, 50, 55, 59, 62, 67)): add(ks(m, 2.4, 0.7, 4), t0 + j * 0.03, 0.08)
            add(ubass(43, 1.4), t0, 0.42); add(stomp(), t0, 0.4)
            add(harp(67, 1.6, True), t0 + 0.05, 0.04); add(harp(71, 1.6, False), t0 + 0.05, 0.03)
            for j, m in enumerate((67, 71, 74, 79)): add(glock(m + 12, 1.0), t0 + 0.08 + j * 0.07, 0.06)
    # intro hook: guitar strum + harmonica slide riff
    for j, m in enumerate((48, 52, 55, 60, 64)): add(ks(m, 1.2, 0.7, 6), 0.02 + j * 0.025, 0.07)
    hook = [("D5", 2, 1, True), ("G5", 3, 1, False), ("B5", 4, 1.5, True), ("A5", 5.5, 0.5, False), ("G5", 6, 2, False),
            ("F#5", 8, 1, True), ("A5", 9, 1, False), ("C6", 10, 1.5, True), ("B5", 11.5, 0.5, False), ("A5", 12, 1, False),
            ("F#5", 13, 1, False), ("A5", 14, 2, True)]
    for m, k, dd, bnd in hook:
        add(harp(N[m], round(dd * E * 0.92, 3), bnd), k * E, 0.045)
    for k in range(5):
        add(glock(N["G5"] + [0, 4, 7, 9, 12][k] + 12, 0.5), TITLE_T[k], 0.05)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["G6"], 0.8), st, 0.09); add(bell(N["D6"] + 12, 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((67, 71, 74, 79)): add(glock(m + 12, 0.6), st + j * 0.08, 0.08)
        elif kind == "bloom":
            for j in range(6): add(bell(N["G6"] + [0, 2, 4, 7, 9, 12][j], 0.5), st + j * 0.045, 0.05)
        elif kind == "hooray":
            for j, m in enumerate((67, 71, 74, 79)): add(glock(m + 12, 0.7), st + j * 0.04, 0.06)
        elif kind == "tick": add(bell(N["B6"], 0.6), st, 0.07); add(wblock(1500), st, 0.08)
        elif kind == "ding": add(bell(N["D6"] + 12, 0.7), st, 0.07)
        elif kind == "glug":
            for j in range(4): add(bloop(300 + 60 * j, 520 + 60 * j, 0.1), st + j * 0.09, 0.12)
        elif kind == "pour": add(whoosh(0.6, 3), st, 0.08)
        elif kind == "drip": add(drip(1400), st, 0.14)
        elif kind == "sip": add(drip(1800), st, 0.1)
        elif kind == "roll": add(whoosh(0.4, 8), st, 0.15)
        elif kind == "thunk": add(thunk(), st, 0.25)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "drawer": add(whoosh(0.3, 12), st, 0.15); add(thunk(), st + 0.25, 0.2)
        elif kind == "swish": add(whoosh(0.35, 5), st, 0.1)
        elif kind == "bubble":
            for j in range(3): add(bloop(400 + 150 * j, 900 + 150 * j, 0.08), st + j * 0.1, 0.09)
        elif kind == "plop": add(bloop(900, 300, 0.12), st, 0.15)
        elif kind == "sprinkle":
            for j in range(6): add(wblock(4200 + 300 * (j % 3)), st + j * 0.05, 0.03)
        elif kind == "gulp": add(bloop(700, 250, 0.15), st, 0.18)
        elif kind == "clink": add(clink(2600), st, 0.05)
        elif kind == "clink2": add(clink(2100), st, 0.05)
        elif kind == "ting": add(clink(3400), st, 0.05)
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



# ---------------------------------------------------------------- Pip's helper apron (accessory over the unchanged sprite)
APRON = (255, 118, 110)
@functools.lru_cache(None)
def apron_layer(k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        for side in (-1, 1):
            line(d, s, [(cx + side * 44, 228), (cx + side * 66, 194)], (235, 95, 90), 7)
        d.rounded_rectangle([(cx - 50) * s, 222 * s, (cx + 50) * s, 292 * s], 14 * s, fill=APRON)
        poly(d, s, [(cx - 62, 284), (cx + 62, 284), (cx + 80, 384), (cx - 80, 384)], fill=APRON)
        ell(d, s, (cx - 80, 366, cx + 80, 400), fill=APRON)
        rng = random.Random(3)
        for x, y in ((cx - 30, 240), (cx + 28, 262), (cx - 50, 320), (cx + 52, 330), (cx - 20, 372), (cx + 30, 380), (cx + 2, 300)):
            ell(d, s, (x - 6, y - 6, x + 6, y + 6), fill=(255, 235, 230))
        d.rounded_rectangle([(cx - 66) * s, 280 * s, (cx + 66) * s, 296 * s], 8 * s, fill=(235, 95, 90))
        for side in (-1, 1):
            ell(d, s, (cx + side * 80 - 13, 278, cx + side * 80 + 13, 298), fill=(235, 95, 90))
        d.rounded_rectangle([(cx - 30) * s, 318 * s, (cx + 30) * s, 362 * s], 10 * s, fill=(255, 245, 240))
        heart(d, cx * s, 336 * s, 11 * s, (235, 80, 100))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

@functools.lru_cache(maxsize=64)
def pip_apron_sprite(flip, mouth, blink, joy, k=1.0):
    spr = pip_sprite(flip, mouth, blink, joy, k).copy()
    spr.alpha_composite(apron_layer(k))
    return spr

def draw_pip(img, t, cx, ground, scale=1.0, bob_amp=22, sway=5, flip_override=None, lean=0, mouth=None,
             lift=0, joy=False, no_shadow=False, apron=1.0):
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
    if apron >= 1.0:
        spr = pip_apron_sprite(flip, singing, blink, joy)
    else:
        spr = pip_sprite(flip, singing, blink, joy).copy()
        if apron > 0:
            ap = apron_layer(1.0); dy = int(-260 * (1 - apron))
            lay = Image.new("RGBA", spr.size, (0, 0, 0, 0)); lay.alpha_composite(ap, (0, 0)) if dy == 0 else comp(lay, ap, 0, dy)
            spr.alpha_composite(lay)
    paste_rot(img, spr, cx, bottom, tilt, scale)
    return bob - lift, tilt

def hand_pos(cx, ground, scale, bob, tilt, side=1):
    """approx. tip of Pip's flipper (flip ~60, held forward)"""
    th = math.radians(tilt)
    dx, dy = side * 150 * scale, -190 * scale
    return cx + dx * math.cos(th) + dy * math.sin(th) * -1, ground + bob + dy

# ---------------------------------------------------------------- props (original simple designs)
@functools.lru_cache(None)
def can_img(k=1.0, level=0.0):
    w, h = 280, 210
    def f(d, s):
        col = (70, 185, 200); dk = (45, 140, 160)
        d.arc([60 * s, 10 * s, 170 * s, 120 * s], 180, 360, fill=dk, width=14 * s)
        poly(d, s, [(150, 110), (250, 40), (262, 56), (165, 140)], fill=dk)
        poly(d, s, [(244, 22), (276, 50), (262, 66), (232, 40)], fill=col)
        d.rounded_rectangle([40 * s, 60 * s, 180 * s, 200 * s], 22 * s, fill=col)
        d.rounded_rectangle([40 * s, 60 * s, 180 * s, 84 * s], 12 * s, fill=lighter(col, 30))
        if level > 0:
            top = 190 - 100 * level
            d.rounded_rectangle([70 * s, top * s, 104 * s, 190 * s], 8 * s, fill=(150, 215, 255))
        heart(d, 140 * s, 140 * s, 16 * s, (255, 245, 250))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_can(img, x, y, ang=0.0, k=1.0, level=0.0):
    """x,y = centre of the can body; returns rose (spout tip) position"""
    spr = can_img(round(k, 3), round(level, 1))
    r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, r, x - r.width / 2, y - r.height / 2)
    ox, oy = (260 - 140) * k, (44 - 105) * k
    a = math.radians(-ang)
    return x + ox * math.cos(a) - oy * math.sin(a), y + ox * math.sin(a) + oy * math.cos(a)

def pot(d, x, top, s=1.0, col=(215, 110, 70)):
    d.polygon([(x - 62 * s, top + 22 * s), (x + 62 * s, top + 22 * s), (x + 46 * s, top + 120 * s), (x - 46 * s, top + 120 * s)], fill=col)
    d.rounded_rectangle([x - 72 * s, top, x + 72 * s, top + 30 * s], 8 * s, fill=lighter(col, 20))
    d.ellipse([x - 64 * s, top - 6 * s, x + 64 * s, top + 12 * s], fill=(110, 75, 55))

def plant(img, x, soil, hgt, bloom, col, face=False):
    d = ImageDraw.Draw(img)
    if hgt <= 2: return
    top = soil - hgt
    pts = [(x + 8 * math.sin(u * 3), soil - hgt * u) for u in np.linspace(0, 1, 12)]
    d.line(pts, fill=(70, 160, 70), width=10)
    nl = int(min(4, hgt // 45))
    for j in range(nl):
        yy = soil - 30 - j * 48; side = -1 if j % 2 == 0 else 1
        lx = x + side * 40
        d.ellipse([min(x, lx) - 6, yy - 16, max(x, lx) + 6, yy + 12], fill=(95, 190, 85))
    if bloom > 0.01:
        r = 38 * bloom
        for j in range(6):
            a = j * math.pi / 3 + 0.3
            px, py = x + 8 * math.sin(3) + r * 0.9 * math.cos(a), top + r * 0.9 * math.sin(a)
            d.ellipse([px - r * 0.62, py - r * 0.62, px + r * 0.62, py + r * 0.62], fill=col)
        cx = x + 8 * math.sin(3)
        d.ellipse([cx - r * 0.55, top - r * 0.55, cx + r * 0.55, top + r * 0.55], fill=(255, 215, 60))
        if bloom > 0.8:
            for side in (-1, 1): d.ellipse([cx + side * 9 - 3, top - 6, cx + side * 9 + 3, top + 2], fill=INK)
            d.arc([cx - 8, top - 2, cx + 8, top + 10], 20, 160, fill=INK, width=3)
    else:
        d.ellipse([x - 9, top - 12, x + 9, top + 6], fill=(95, 190, 85))

def drop(d, x, y, r, col=(110, 190, 255)):
    d.polygon([(x, y - r * 1.8), (x - r * 0.85, y - r * 0.2), (x + r * 0.85, y - r * 0.2)], fill=col)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15], fill=(230, 245, 255))

@functools.lru_cache(None)
def sock_img(col, k=1.0):
    w, h = 130, 190
    def f(d, s):
        c = SOCKC[col]
        d.rounded_rectangle([30 * s, 20 * s, 82 * s, 140 * s], 16 * s, fill=c)
        d.rounded_rectangle([30 * s, 100 * s, 122 * s, 156 * s], 26 * s, fill=c)
        d.rounded_rectangle([26 * s, 10 * s, 86 * s, 40 * s], 10 * s, fill=WHITE)
        for yy in (60, 84):
            d.rectangle([30 * s, yy * s, 82 * s, (yy + 10) * s], fill=WHITE if col != "yellow" else (255, 130, 60))
        d.pieslice([90 * s, 104 * s, 130 * s, 156 * s], 270, 450, fill=darker(c, 30))
        ell(d, s, (24, 116, 58, 156), fill=darker(c, 30))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_sock(img, x, y, col, ang=0.0, k=1.0):
    spr = sock_img(col, round(k, 2))
    r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, r, x - r.width / 2, y - r.height / 2)

def sock_ball(d, x, y, col, r=42, sq=1.0):
    c = SOCKC[col]
    d.ellipse([x - r / sq, y - r * sq, x + r / sq, y + r * sq], fill=c)
    d.arc([x - r * 0.7, y - r * 0.9, x + r * 0.7, y + r * 0.5], 200, 340, fill=WHITE, width=8)
    d.ellipse([x - r * 0.35, y + r * 0.1, x - r * 0.05, y + r * 0.4], fill=lighter(c, 50))

def basket(d, x, base, w=280, h=150, front=True):
    col, dk = (220, 175, 110), (175, 130, 75)
    if not front:
        d.ellipse([x - w / 2, base - h - 26, x + w / 2, base - h + 26], fill=dk)
        return
    d.polygon([(x - w / 2, base - h), (x + w / 2, base - h), (x + w * 0.42, base), (x - w * 0.42, base)], fill=col)
    for j in range(1, 5):
        yy = base - h + j * h / 5
        d.line([(x - w / 2 + 8 * j / 5 * 10, yy), (x + w / 2 - 8 * j / 5 * 10, yy)], fill=dk, width=4)
    for j in range(-3, 4):
        d.line([(x + j * w / 8, base - h), (x + j * w / 8 * 0.84, base)], fill=dk, width=3)
    d.rounded_rectangle([x - w / 2 - 8, base - h - 14, x + w / 2 + 8, base - h + 12], 12, fill=lighter(col, 15))

def chest(d, x, base, o=0.0):
    w, h = 250, 330
    col, dk = (150, 205, 235), (110, 165, 205)
    d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], 16, fill=col)
    d.rounded_rectangle([x - w / 2 - 10, base - h - 18, x + w / 2 + 10, base - h + 4], 10, fill=dk)
    for j in range(3):
        y0 = base - h + 24 + j * 100
        if j == 0 and o > 0:
            d.rectangle([x - w / 2 + 16, y0, x + w / 2 - 16, y0 + 40 * o], fill=(60, 80, 110))
            y0 += 40 * o
            d.rounded_rectangle([x - w / 2 + 6, y0, x + w / 2 - 6, y0 + 86], 12, fill=lighter(col, 25))
            d.ellipse([x - 16, y0 + 33, x + 16, y0 + 53], fill=(255, 205, 80))
        else:
            d.rounded_rectangle([x - w / 2 + 16, y0, x + w / 2 - 16, y0 + 84], 12, fill=lighter(col, 18))
            d.ellipse([x - 14, y0 + 32, x + 14, y0 + 52], fill=(255, 205, 80))

@functools.lru_cache(None)
def fish_img(k=1.0, mouth=0.0, joy=False):
    w, h = 220, 150
    def f(d, s):
        poly(d, s, [(60, 75), (10, 30), (24, 75), (10, 120)], fill=(255, 110, 40))
        ell(d, s, (40, 25, 190, 125), fill=FISHC)
        poly(d, s, [(100, 30), (130, 5), (150, 34)], fill=(255, 110, 40))
        ell(d, s, (95, 85, 125, 120), fill=(255, 175, 90))
        if joy:
            d.arc([135 * s, 50 * s, 163 * s, 74 * s], 200, 340, fill=INK, width=5 * s)
        else:
            ell(d, s, (138, 46, 162, 72), fill=WHITE); ell(d, s, (146, 52, 160, 68), fill=INK)
            ell(d, s, (150, 54, 155, 59), fill=WHITE)
        ell(d, s, (150, 80, 166, 90), fill=(255, 150, 160))
        if mouth > 0.2:
            ell(d, s, (172, 76 - 10 * mouth, 190, 90 + 10 * mouth), fill=(170, 40, 60))
        else:
            d.arc([164 * s, 70 * s, 184 * s, 90 * s], 30, 150, fill=INK, width=4 * s)
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_fish(img, x, y, k=1.0, face=1, mouth=0.0, joy=False, ang=0.0):
    spr = fish_img(round(k, 2), round(mouth, 1), joy)
    if face < 0: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if ang: spr = spr.rotate(ang * face, resample=Image.BICUBIC, expand=True)
    comp(img, spr, x - spr.width / 2, y - spr.height / 2)

BOWL = (760, 830, 180)
def bowl_back(img, cx, cy, r):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(220, 240, 255, 90))
    d.polygon(seg_poly([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], -20, 200), fill=(90, 175, 245, 150))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for x0, hh, c in ((cx - 90, 70, (60, 160, 80)), (cx - 60, 100, (80, 190, 90)), (cx + 100, 80, (60, 160, 80))):
        for j in range(4):
            d.ellipse([x0 - 12 + 10 * math.sin(j), cy + r - 30 - j * hh / 4 - 22, x0 + 12 + 10 * math.sin(j), cy + r - 30 - j * hh / 4 + 6], fill=c)
    for j in range(9):
        x = cx - 110 + j * 28
        d.ellipse([x - 16, cy + r - 44, x + 16, cy + r - 16], fill=[(255, 220, 150), (250, 170, 140), (200, 220, 255)][j % 3])

def bowl_front(img, cx, cy, r):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 200), width=8)
    d.arc([cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30], 200, 250, fill=(255, 255, 255, 210), width=14)
    d.ellipse([cx - r * 0.62, cy - r - 18, cx + r * 0.62, cy - r * 0.78], outline=(255, 255, 255, 230), width=8)
    img.alpha_composite(lay)

def food_tub(d, x, y, s=1.0):
    d.rounded_rectangle([x - 34 * s, y - 40 * s, x + 34 * s, y + 40 * s], 10 * s, fill=(255, 215, 70))
    d.rounded_rectangle([x - 38 * s, y - 52 * s, x + 38 * s, y - 34 * s], 6 * s, fill=(235, 80, 80))
    d.ellipse([x - 18 * s, y - 14 * s, x + 18 * s, y + 14 * s], fill=FISHC)

def plate(d, x, y, s=1.0, col=(255, 255, 255)):
    d.ellipse([x - 70 * s, y - 22 * s, x + 70 * s, y + 22 * s], fill=darker(col, 25))
    d.ellipse([x - 62 * s, y - 20 * s, x + 62 * s, y + 16 * s], fill=col)
    d.ellipse([x - 40 * s, y - 12 * s, x + 40 * s, y + 8 * s], fill=darker(col, 10))

def cup(d, x, base, s=1.0, col=(120, 200, 255)):
    d.arc([x + 18 * s, base - 62 * s, x + 50 * s, base - 26 * s], 270, 90, fill=col, width=int(9 * s))
    d.polygon([(x - 30 * s, base - 70 * s), (x + 30 * s, base - 70 * s), (x + 24 * s, base), (x - 24 * s, base)], fill=col)
    d.ellipse([x - 30 * s, base - 78 * s, x + 30 * s, base - 62 * s], fill=lighter(col, 40))
    heart(d, x, base - 38 * s, 10 * s, WHITE)

def spoon(d, x, base, s=1.0):
    d.line([(x, base), (x + 8 * s, base - 70 * s)], fill=(190, 195, 210), width=int(8 * s))
    d.ellipse([x - 4 * s, base - 102 * s, x + 22 * s, base - 64 * s], fill=(205, 210, 225))

def sandwiches(d, x, y, s=1.0):
    d.ellipse([x - 110 * s, y - 26 * s, x + 110 * s, y + 26 * s], fill=(240, 240, 250))
    for j, dx in enumerate((-55, 0, 55)):
        bx = x + dx * s; by = y - 6 * s
        d.polygon([(bx - 40 * s, by + 12 * s), (bx + 40 * s, by + 12 * s), (bx, by - 50 * s)], fill=(250, 225, 170))
        d.line([(bx - 32 * s, by + 4 * s), (bx + 32 * s, by + 4 * s)], fill=(120, 200, 90), width=int(6 * s))
        d.line([(bx - 26 * s, by - 6 * s), (bx + 26 * s, by - 6 * s)], fill=(240, 90, 80), width=int(5 * s))
    for j, (dx, c) in enumerate(((-90, (235, 60, 60)), (95, (255, 160, 40)))):
        d.ellipse([x + dx * s - 16 * s, y - 10 * s, x + dx * s + 16 * s, y + 20 * s], fill=c)

def steam_puffs(d, x, y, t, n=3):
    for j in range(n):
        ph = (t * 0.8 + j / n) % 1
        a = int(200 * (1 - ph))
        xx = x + (j - 1) * 30 + 10 * math.sin(t * 3 + j); yy = y - 80 * ph
        d.ellipse([xx - 12, yy - 12, xx + 12, yy + 12], outline=(255, 255, 255), width=4)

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

def floorboards(d, y0, col=(205, 150, 100)):
    d.rectangle([0, y0, W, H], fill=col)
    for j, y in enumerate(range(int(y0) + 40, H, 60)):
        d.line([(0, y), (W, y)], fill=darker(col, 22), width=4)
        for x in range(((j * 137) % 200) - 200, W, 260):
            d.line([(x, y - 60), (x, y)], fill=darker(col, 18), width=3)

def wallpaper(bg, top, bot, stripe, y1=GROUND - 60, sw=70):
    d = ImageDraw.Draw(bg)
    for x in range(0, W, sw * 2):
        d.rectangle([x, 0, x + sw, y1], fill=stripe)

def window(d, x0, y0, x1, y1, sky=((150, 215, 255),), frame=(255, 255, 255)):
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 18, fill=frame)
    d.rectangle([x0, y0, x1, y1], fill=sky[0])

def picture(d, x, y, w, h, col):
    d.rounded_rectangle([x - w / 2 - 10, y - h / 2 - 10, x + w / 2 + 10, y + h / 2 + 10], 8, fill=(190, 130, 80))
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=col)

def background(theme):
    if theme == "intro":
        bg = vgrad((255, 228, 200), (255, 205, 180)).convert("RGBA")
        wallpaper(bg, None, None, (255, 238, 215))
        d = ImageDraw.Draw(bg)
        d.rounded_rectangle([0, GROUND - 90, W, GROUND - 60], 0, fill=(255, 255, 255))
        floorboards(d, GROUND - 60)
        d.ellipse([60, GROUND - 10, 1020, GROUND + 120], fill=(120, 200, 190))
        d.ellipse([110, GROUND + 5, 970, GROUND + 105], fill=(150, 220, 205))
    elif theme == "plants":
        bg = vgrad((200, 240, 215), (175, 225, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for y in range(560, 1020, 60):
            for x in range((y // 60 % 2) * 30, W, 60):
                d.rectangle([x + 3, y + 3, x + 57, y + 57], fill=(220, 248, 232))
        window(d, 560, 470, 980, 760)
        d.rectangle([560, 680, 980, 760], fill=(130, 205, 110))
        d.ellipse([820, 500, 920, 600], fill=(255, 220, 70))
        for side in (-1, 1): d.ellipse([870 + side * 16 - 5, 535, 870 + side * 16 + 5, 547], fill=INK)
        d.arc([848, 540, 892, 580], 20, 160, fill=INK, width=4)
        cloud(d, 660, 540, 0.55)
        d.line([(770, 454), (770, 776)], fill=WHITE, width=12); d.line([(544, 615), (996, 615)], fill=WHITE, width=12)
        d.rectangle([0, 1000, W, GROUND - 60], fill=(255, 250, 240))
        floorboards(d, GROUND - 60, (215, 165, 115))
        d.rounded_rectangle([540, 1080, 1010, 1110], 10, fill=(170, 115, 70))
        for x in (590, 960): d.rectangle([x - 14, 1100, x + 14, 1215], fill=(150, 100, 60))
        d.rounded_rectangle([380, 780, 470, 820], 10, fill=(190, 195, 210))
        d.rectangle([414, 800, 436, 850], fill=(190, 195, 210))
    elif theme == "socks":
        bg = vgrad((225, 210, 250), (205, 190, 240)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(30, W, 90):
            for y in range(450, 1100, 90):
                d.ellipse([x + (y // 90 % 2) * 45 - 5, y - 5, x + (y // 90 % 2) * 45 + 5, y + 5], fill=(240, 230, 255))
        d.line([(0, 520), (W, 520)], fill=(150, 120, 90), width=5)
        for x, c in ((120, (255, 200, 210)), (330, (200, 235, 255)), (920, (255, 240, 170))):
            d.rounded_rectangle([x - 50, 520, x + 50, 600], 10, fill=c)
            d.rectangle([x - 6, 510, x + 6, 535], fill=(240, 120, 120))
        floorboards(d, GROUND - 60, (200, 160, 130))
    elif theme == "fish":
        bg = vgrad((190, 220, 250), (170, 205, 245)).convert("RGBA"); d = ImageDraw.Draw(bg)
        wallpaper(bg, None, None, (200, 228, 252), sw=40)
        picture(d, 230, 620, 150, 120, (255, 235, 160)); d.ellipse([195, 590, 265, 650], fill=(255, 180, 90))
        picture(d, 1000, 560, 70, 90, (200, 240, 200))
        floorboards(d, GROUND - 60, (190, 140, 105))
        d.rounded_rectangle([590, 1005, 930, 1200], 18, fill=(240, 175, 120))
        d.rounded_rectangle([570, 990, 950, 1022], 10, fill=(225, 150, 95))
        for x in (680, 840): d.ellipse([x - 12, 1090, x + 12, 1114], fill=(255, 220, 120))
        d.line([(760, 1030), (760, 1190)], fill=(215, 145, 95), width=5)
    elif theme == "table":
        bg = vgrad((255, 245, 205), (255, 230, 185)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for y in range(470, 1100, 80):
            d.line([(0, y), (W, y)], fill=(255, 235, 180), width=6)
        picture(d, 640, 560, 200, 130, (190, 230, 255))
        for x, c in ((590, (255, 160, 170)), (690, (130, 210, 130))): d.ellipse([x - 26, 550, x + 26, 602], fill=c)
        d.ellipse([140, 470, 260, 590], fill=(255, 255, 255)); d.ellipse([150, 480, 250, 580], fill=(255, 250, 235))
        for k in range(12):
            a = k * math.pi / 6
            d.ellipse([200 + 42 * math.cos(a) - 3, 530 + 42 * math.sin(a) - 3, 200 + 42 * math.cos(a) + 3, 530 + 42 * math.sin(a) + 3], fill=INK)
        floorboards(d, GROUND - 60, (200, 150, 110))
        for x in (460, 640, 820):
            d.rounded_rectangle([x - 70, 820, x + 70, 1000], 30, fill=(150, 205, 235))
            d.rounded_rectangle([x - 52, 840, x + 52, 980], 22, fill=(180, 225, 245))
    else:  # outro: front garden of Pip's house
        bg = vgrad((140, 210, 255), (255, 225, 235)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 200, 520, 0.8); cloud(d, 900, 470, 0.6)
        d.rectangle([250, 640, 830, 1080], fill=(255, 225, 140))
        d.polygon([(200, 650), (540, 430), (880, 650)], fill=(235, 95, 85))
        d.rounded_rectangle([470, 860, 610, 1080], 60, fill=(120, 170, 235)); d.ellipse([580, 960, 596, 976], fill=YEL)
        for x in (330, 680):
            d.rounded_rectangle([x, 720, x + 100, 820], 10, fill=WHITE); d.rectangle([x + 8, 728, x + 92, 812], fill=(255, 240, 170))
            d.line([(x + 50, 720), (x + 50, 820)], fill=WHITE, width=8); d.line([(x, 770), (x + 100, 770)], fill=WHITE, width=8)
        heart(d, 540, 560, 30, (255, 245, 245))
        hills(d, 1040, [(150, 215, 120)], 21)
        d.rectangle([0, GROUND - 60, W, H], fill=(115, 190, 95))
        flowers(d, 26, GROUND - 50, GROUND + 30, 23)
    return bg

# ---------------------------------------------------------------- label + HELPER HOUSE strip
HX, HY = 540, 338
WIN_X = [HX - 99, HX - 33, HX + 33, HX + 99]

def job_icon(d, th, x, y, s=1.0):
    if th == "plants":
        drop(d, x, y + 6 * s, 13 * s)
    elif th == "socks":
        c = SOCKC["red"]
        d.rounded_rectangle([x - 14 * s, y - 20 * s, x + 4 * s, y + 8 * s], 6 * s, fill=c)
        d.rounded_rectangle([x - 14 * s, y - 2 * s, x + 20 * s, y + 15 * s], 8 * s, fill=c)
        d.rectangle([x - 15 * s, y - 23 * s, x + 5 * s, y - 15 * s], fill=WHITE)
        d.rectangle([x - 14 * s, y - 10 * s, x + 4 * s, y - 6 * s], fill=WHITE)
        d.ellipse([x - 16 * s, y + 2 * s, x - 6 * s, y + 15 * s], fill=darker(c, 35))
        d.ellipse([x + 12 * s, y - 1 * s, x + 21 * s, y + 15 * s], fill=darker(c, 35))
    elif th == "fish":
        d.polygon([(x - 8 * s, y), (x - 20 * s, y - 10 * s), (x - 20 * s, y + 10 * s)], fill=(255, 110, 40))
        d.ellipse([x - 12 * s, y - 10 * s, x + 18 * s, y + 10 * s], fill=FISHC)
        d.ellipse([x + 6 * s, y - 5 * s, x + 11 * s, y], fill=INK)
    else:
        cup(d, x, y + 16 * s, 0.42 * s, (120, 200, 255))

def draw_house(img, t, cur=None):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([HX - 230, HY - 98, HX + 330, HY + 78], 30, fill=(255, 255, 255, 110))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    nd = done_count(t)
    all_t = done_t("table")
    bounce = 8 * pulse(t, [done_t(th) for th in THEMES], 0.35)
    d.polygon([(HX - 160, HY - 22 - bounce), (HX, HY - 88 - bounce), (HX + 160, HY - 22 - bounce)], fill=(235, 95, 85), outline=DEEP, width=4)
    d.rounded_rectangle([HX - 140, HY - 30 - bounce, HX + 140, HY + 58], 12, fill=(255, 225, 140), outline=DEEP, width=4)
    for k, (x, th) in enumerate(zip(WIN_X, THEMES)):
        lit = t >= done_t(th)
        p = pop_in(t, done_t(th), 0.35) if lit else 0
        on_cur = cur == th and not lit
        if on_cur:
            g = 4 + 3 * math.sin(t * 8)
            d.rounded_rectangle([x - 28 - g, HY - 26 - g - bounce / 2, x + 28 + g, HY + 30 + g - bounce / 2], 10, fill=YEL)
        d.rounded_rectangle([x - 26, HY - 24 - bounce / 2, x + 26, HY + 28 - bounce / 2], 8,
                            fill=(255, 245, 190) if lit else (70, 90, 150), outline=DEEP, width=3)
        if lit:
            job_icon(d, th, x, HY + 2 - bounce / 2, 0.6 + 0.4 * min(1.1, p))
        else:
            d.line([(x, HY - 22 - bounce / 2), (x, HY + 26 - bounce / 2)], fill=(110, 130, 190), width=3)
    if t >= all_t:
        q = pop_in(t, all_t, 0.4)
        heart(d, HX, HY - 108 - 6 * math.sin(t * 5), 26 * min(1.1, q), (255, 110, 150))
    outlined(d, (HX + 250, HY - 4), f"{nd}/4", font(48, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    outlined(d, (HX - 190, HY - 4), "JOBS", font(30, True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    k = nidx(th)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = f"JOB {k}: {TJOB[th]}"
    col = lighter(TCOL[th], 10)
    if t >= done_t(th):
        txt, col = "HOORAY! JOB DONE!", YEL
        q = ease_back(min(1, (t - done_t(th)) / 0.35))
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 990)
    outlined(d, (540, 100), txt, f, col, stroke=DEEP, sw=11, anchor="mm")
    sub = "Little helper · we did it together!" if t >= done_t(th) else f"Little helper · job {k} of 4"
    outlined(d, (540, 190), sub, fit_font(d, sub, 48, 980), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_house(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"water": (130, 200, 255), "drip": (130, 200, 255), "sip": (130, 200, 255), "plants": (130, 220, 120),
        "grow": (130, 220, 120), "tall": (130, 220, 120), "today": (130, 220, 120), "fill": (130, 200, 255),
        "sock": (255, 140, 140), "twin": (255, 140, 140), "roll": (255, 140, 140), "in": (255, 140, 140),
        "red": (255, 110, 110), "blue": (120, 175, 255), "yellow": (255, 225, 60), "away": (255, 140, 140),
        "goldfish": (255, 170, 80), "round": (255, 170, 80), "bubbles": (180, 225, 255), "pop": (180, 225, 255),
        "sound": (180, 225, 255), "pinch": (255, 170, 80), "food": (255, 170, 80), "one": (255, 170, 80),
        "plate": (150, 205, 255), "cup": (150, 205, 255), "spoon": (150, 205, 255), "you": (255, 150, 200),
        "bunny": (200, 170, 255), "chicky": (255, 225, 90), "lunch": (255, 190, 110), "ready": (255, 190, 110),
        "helping": (255, 150, 200), "hands": (255, 150, 200), "hooray": YEL, "match": (255, 140, 140),
        "feed": (255, 170, 80), "set": (150, 205, 255), "love": (255, 150, 200), "forget": (255, 150, 200),
        "helpers": (255, 150, 200), "little": YEL, "pip": (150, 205, 255)}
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

def refrain_pose(t, th):
    """line 4 (refrain): flippers up on each hooray, joyful hop"""
    if t < line_t(th, 3) - 0.1: return None
    hs = hoorays(th)
    up = pulse(t, hs, 0.45)
    flip = 150 if (t >= hs[0] and int((t - hs[0]) / (2 * E)) % 2 == 0) else 120
    return dict(flip=flip, joy=True, lift=30 * up + 14 * pulse(t, [done_t(th)], 0.4))

def verse_common(img, t, th):
    for k, st in enumerate(hoorays(th)):
        burst(img, t, st, "HOORAY!", [640, 860][k], [620, 560][k], [YEL, (255, 150, 200)][k], 0.8, 92)
    confetti(img, t, done_t(th), 1.8, 26, 40 + nidx(th), 420)
    draw_label(img, t, th)

def pip_with(img, t, th, flip=None, lean=0, lift=0, joy=False, dx=0):
    rp = refrain_pose(t, th)
    if rp: flip, joy, lift = rp["flip"], rp["joy"], rp["lift"]
    return draw_pip(img, t, PX + dx, PG, PS, flip_override=flip, lean=lean, lift=lift, joy=joy)

def scene_plants(img, t):
    th = "plants"
    d = ImageDraw.Draw(img)
    fill_t, wat_t, drip_t = wt1(th, 0, "fill"), wt1(th, 0, "water"), wt1(th, 0, "drip")
    sips = word_times(th, 1, "sip")
    grow_t, tall_t = wt1(th, 2, "grow"), wt1(th, 2, "tall")
    pots = [(640, (215, 110, 70), (255, 110, 120)), (790, (110, 160, 220), (255, 200, 60)), (940, (230, 150, 70), (190, 130, 245))]
    # tap drips into the can on "fill"
    if fill_t - 0.2 <= t < wat_t:
        for j in range(3):
            q = ((t - fill_t) * 2.2 + j / 3) % 1
            drop(d, 425, 860 + 70 * q, 9)
    for k, (x, col, fcol) in enumerate(pots):
        hgt = 26
        st = sips[k] if k < len(sips) else 1e9
        hgt += 50 * smooth(prog(t, st, 0.35))
        if k == 0: hgt += 10 * smooth(prog(t, drip_t, 0.3))
        hgt += 150 * smooth(prog(t, grow_t - 0.1 + 0.12 * k, 0.9))
        bloom = ease_back(prog(t, tall_t - 0.05 + 0.1 * k, 0.4)) if t >= tall_t - 0.05 else 0
        plant(img, x, 984, hgt, bloom, fcol)
        d = ImageDraw.Draw(img)
        pot(d, x, 978, 0.95, col)
    # Pip + the watering can
    level = min(1.0, prog(t, fill_t, 0.9)) * (1 - 0.6 * prog(t, sips[-1] if sips else 1e9, 0.4))
    pour_tgt = None
    if wat_t - 0.1 <= t < wt1(th, 2, "now"):
        if t < sips[0] - 0.05: pour_tgt = 0
        else: pour_tgt = max(k for k, s in enumerate(sips) if s - 0.05 <= t) if any(s - 0.05 <= t for s in sips) else 0
    pour = window_amt(t, wat_t - 0.1, line_e(th, 1) + 0.1, 0.2)
    dxp = 0
    if pour_tgt is not None: dxp = [60, 160, 260][pour_tgt] * pour
    dxp = 0 if t < wat_t - 0.1 else dxp * smooth(prog(t, wat_t - 0.1, 0.25))
    if t > line_e(th, 1): dxp *= 1 - smooth(prog(t, line_e(th, 1), 0.4))
    bob, tilt = pip_with(img, t, th, flip=60 if (fill_t - 0.2 <= t < line_e(th, 1) + 0.3) else None, dx=dxp,
                         joy=t >= tall_t and t < line_t(th, 3))
    show_can = t < line_t(th, 3) - 0.1
    if show_can:
        cx, cy = PX + dxp + 165, PG - 190 + bob
        ang = -32 * pour
        rx, ry = draw_can(img, cx, cy, ang, 0.85, level)
        if pour > 0.6:
            d = ImageDraw.Draw(img)
            for j in range(5):
                q = ((t * 2.5) + j / 5) % 1
                drop(d, rx + 12 + 20 * q + 6 * math.sin(j), ry + 30 + 120 * q * q + 10 * j % 30, 8)
    burst(img, t, fill_t, "FILL!", 520, 640, (130, 200, 255), 0.7, 84)
    burst(img, t, drip_t, "DRIP!", 760, 620, (130, 200, 255), 0.7, 84)
    for k, st in enumerate(sips): burst(img, t, st, "SIP!", [640, 790, 930][k], [640, 600, 640][k], WHITE, 0.6, 80)
    burst(img, t, grow_t, "GROW!", 760, 600, (130, 220, 120), 0.8, 96)
    burst(img, t, tall_t, "SO TALL!", 760, 560, YEL, 0.9, 96)
    twinkles(img, t, tall_t, (560, 560, 1000, 900), 12, 1.4, 81)
    verse_common(img, t, th)

def arc_pos(p, a, b, h):
    return a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p - h * 4 * p * (1 - p)

def scene_socks(img, t):
    th = "socks"
    d = ImageDraw.Draw(img)
    pick_t, twin_t = wt1(th, 0, "pick"), wt1(th, 0, "twin")
    roll_t, in_t = wt1(th, 1, "roll"), wt1(th, 1, "in")
    red_t, blue_t, yel_t, away_t = wt1(th, 2, "red"), wt1(th, 2, "blue"), wt1(th, 2, "yellow"), wt1(th, 2, "away")
    BX, BB = 560, 1200
    CX, CB = 875, 1200
    o = window_amt(t, roll_t - 0.2, away_t, 0.25)
    chest(d, CX, CB, o)
    drawer_mouth = (CX, CB - 330 + 24 + 20)
    basket(d, BX, BB, front=False)
    # socks peeking in the basket
    for x, c, a in ((500, "blue", -20), (610, "yellow", 15), (560, "red", 5)):
        if c == "red" and t >= pick_t - 0.1: continue
        draw_sock(img, x, BB - 160, c, a, 0.8)
    if t < in_t + 0.6:
        # sock A rises on "pick", twin pops on "twin", they roll into a ball, ball flies into the drawer on "in"
        rl = smooth(prog(t, roll_t - 0.05, 0.35))
        pa = smooth(prog(t, pick_t - 0.1, 0.4))
        ax, ay = 560 + 60 * pa, BB - 160 - 300 * pa
        pb = ease_back(prog(t, twin_t - 0.1, 0.4)) if t >= twin_t - 0.1 else 0
        bx_, by_ = 560 + 230 * pb, BB - 160 - 300 * min(1, pb)
        mx, my = (ax + bx_) / 2, (ay + by_) / 2
        if rl < 0.98:
            if pa > 0: draw_sock(img, ax + (mx - ax) * rl, ay + (my - ay) * rl, "red", 10 * math.sin(t * 6) * (1 - rl) + 360 * rl, 0.95 * (1 - 0.5 * rl))
            if pb > 0: draw_sock(img, bx_ + (mx - bx_) * rl, by_ + (my - by_) * rl, "red", -10 * math.sin(t * 6) * (1 - rl) - 360 * rl, 0.95 * (1 - 0.5 * rl))
            if twin_t <= t < twin_t + 0.9:
                heart(ImageDraw.Draw(img), mx, my - 140 - 30 * prog(t, twin_t, 0.9), 26, (255, 110, 150))
        if rl > 0.5:
            fly = smooth(prog(t, in_t - 0.35, 0.4))
            x, y = arc_pos(fly, (mx, my), drawer_mouth, 160)
            if fly < 0.99: sock_ball(ImageDraw.Draw(img), x, y, "red", 44 * (1 - 0.3 * fly))
    # line 3: colours go into the drawer
    if t >= line_t(th, 1) + 0.2:
        balls = [("red", red_t, None), ("blue", blue_t, (470, BB - 200)), ("yellow", yel_t, (650, BB - 200))]
        for c, st, start in balls:
            dd = ImageDraw.Draw(img)
            if start is None:
                if st - 0.1 <= t < st + 0.6:
                    q = prog(t, st - 0.1, 0.7)
                    sock_ball(dd, drawer_mouth[0], drawer_mouth[1] - 150 * math.sin(math.pi * q), c, 40)
                continue
            if t < st - 0.15:
                sock_ball(dd, start[0], start[1] + 4 * math.sin(t * 6 + start[0]), c, 40)
            else:
                fly = smooth(prog(t, st - 0.15, 0.45))
                if fly < 0.99:
                    x, y = arc_pos(fly, start, drawer_mouth, 200)
                    sock_ball(dd, x, y, c, 40 * (1 - 0.25 * fly))
    d = ImageDraw.Draw(img)
    basket(d, BX, BB)
    d = ImageDraw.Draw(img)
    # drawer front redrawn on top so balls vanish inside
    if o > 0:
        y0 = CB - 330 + 24 + 40 * o
        d.rounded_rectangle([CX - 125 + 6, y0, CX + 125 - 6, y0 + 86], 12, fill=(195, 235, 255))
        d.ellipse([CX - 16, y0 + 33, CX + 16, y0 + 53], fill=(255, 205, 80))
    flip = None
    if pick_t - 0.1 <= t < line_e(th, 1) + 0.2: flip = 60
    for st in (red_t, blue_t, yel_t):
        if st - 0.1 <= t < st + 0.35: flip = 120
    pip_with(img, t, th, flip=flip, joy=twin_t <= t < twin_t + 0.8)
    burst(img, t, pick_t, "PICK!", 640, 640, WHITE, 0.6, 80)
    burst(img, t, twin_t, "A PAIR!", 680, 600, (255, 140, 140), 0.9, 96)
    burst(img, t, roll_t, "ROLL!", 660, 620, WHITE, 0.7, 84)
    burst(img, t, in_t, "IN!", 880, 640, YEL, 0.7, 96)
    burst(img, t, red_t, "RED!", 860, 600, (255, 110, 110), 0.7, 92)
    burst(img, t, blue_t, "BLUE!", 700, 620, (120, 175, 255), 0.7, 92)
    burst(img, t, yel_t, "YELLOW!", 760, 600, (255, 225, 60), 0.7, 92)
    burst(img, t, away_t, "ALL AWAY!", 760, 640, WHITE, 0.9, 88)
    verse_common(img, t, th)

def fish_pos(t, speed):
    a = t * speed
    cx, cy, r = BOWL
    x = cx + 95 * math.cos(a); y = cy + 30 + 35 * math.sin(a)
    face = -1 if math.sin(a) > 0 else 1
    return x, y, face

def scene_fish(img, t):
    th = "fish"
    gf_t = wt1(th, 0, "goldfish")
    bub_t, pop_t, snd_t = wt1(th, 1, "bubbles"), wt1(th, 1, "pop"), wt1(th, 1, "sound")
    pinch_t, food_t, day_t = wt1(th, 2, "pinch"), wt1(th, 2, "food"), wt1(th, 2, "day")
    cx, cy, r = BOWL
    bowl_back(img, cx, cy, r)
    # integrate swim speed: fast in line 1, slow otherwise (closed form piecewise)
    l0, l0e = line_t(th, 0), line_e(th, 0) + 0.3
    base = 1.2
    ph = base * (t - verse_t(th)) + 2.0 * max(0, min(t, l0e) - l0)
    eat = window_amt(t, food_t, day_t + 0.5, 0.2)
    fx, fy, face = fish_pos(ph, 1.0)
    # during the feeding the fish swims up to the surface
    fx = fx + (cx + 10 - fx) * eat; fy = fy + (cy - 20 - fy) * eat; face = face if eat < 0.5 else 1
    d = ImageDraw.Draw(img)
    # bubbles
    if bub_t - 0.1 <= t < snd_t + 0.8:
        for j in range(5):
            q = ((t - bub_t) * 0.8 + j / 5) % 1
            bx = fx + face * 70 + 10 * math.sin(t * 4 + j); by = fy - 20 - (fy - (cy - 55)) * q
            rr = 10 + 6 * (j % 2)
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=WHITE, width=4)
    for st in (pop_t, snd_t):
        if st <= t < st + 0.5:
            q = prog(t, st, 0.5)
            for j in range(6):
                a = j * math.pi / 3
                x0, y0 = cx + 30, cy - 62
                d.line([(x0 + 20 * q * math.cos(a), y0 + 20 * q * math.sin(a)), (x0 + 50 * q * math.cos(a), y0 + 50 * q * math.sin(a))], fill=WHITE, width=5)
    # food flakes
    if pinch_t - 0.1 <= t < day_t + 0.4:
        for j in range(7):
            fly = smooth(prog(t, pinch_t - 0.05 + 0.03 * j, 0.5))
            sx, sy = 470, 820
            tx, ty = cx - 40 + 14 * j, cy - 62
            x, y = arc_pos(fly, (sx, sy), (tx, ty), 120)
            if fly >= 1: y = ty + 30 * prog(t, pinch_t + 0.6, 1.2) + 4 * math.sin(t * 5 + j)
            if t >= day_t and abs(x - fx) < 120: continue
            d.rectangle([x - 5, y - 4, x + 5, y + 4], fill=[(240, 120, 60), (230, 190, 80), (200, 90, 60)][j % 3])
    mouth = pulse(t, [day_t, day_t + 0.25], 0.25)
    draw_fish(img, fx, fy, 0.95, face, mouth, joy=t >= day_t)
    bowl_front(img, cx, cy, r)
    if t >= day_t: hearts_up(img, t, day_t, cx, cy - 60, 1.3, 6, 91, (255, 150, 90))
    flip = None
    shh = window_amt(t, wt1(th, 1, "without") - 0.1, snd_t + 0.3, 0.15)
    if shh > 0: flip = -15
    tub = window_amt(t, line_t(th, 2) - 0.3, day_t + 0.5, 0.2)
    if tub > 0: flip = 60
    if pinch_t - 0.1 <= t < pinch_t + 0.3: flip = 100
    bob, tilt = pip_with(img, t, th, flip=flip, lean=5 * math.sin(t * 3) if t < l0e and t > l0 else 0, joy=t >= day_t)
    if tub > 0 and t < line_t(th, 3) - 0.1:
        food_tub(ImageDraw.Draw(img), PX + 150, PG - 190 + bob, 0.9 * tub)
    if shh > 0:
        outlined(ImageDraw.Draw(img), (PX + 60, 760), "shh...", font(58, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    burst(img, t, gf_t, "GOLDFISH!", 700, 600, (255, 170, 80), 0.9, 90)
    burst(img, t, wt1(th, 0, "round"), "ROUND...", 640, 640, WHITE, 0.6, 76)
    burst(img, t, wt1(th, 0, "round", 1), "...AND ROUND!", 760, 600, WHITE, 0.7, 76)
    burst(img, t, bub_t, "BUBBLES!", 700, 600, (180, 225, 255), 0.8, 88)
    burst(img, t, pop_t, "POP!", 800, 620, WHITE, 0.6, 96)
    burst(img, t, pinch_t, "1 PINCH", 760, 600, (255, 170, 80), 1.0, 96)
    burst(img, t, day_t, "YUM!", 840, 640, YEL, 0.8, 96)
    verse_common(img, t, th)

def table_front(img, t):
    d = ImageDraw.Draw(img)
    cx, top = 650, 1010
    d.ellipse([cx - 295, top - 62, cx + 295, top + 62], fill=(255, 205, 95))
    d.rectangle([cx - 295, top, cx + 295, top + 150], fill=(255, 205, 95))
    for j in range(9):
        x = cx - 297 + j * 66
        d.ellipse([x, top + 120, x + 66, top + 180], fill=(255, 205, 95))
        d.ellipse([x + 26, top + 140, x + 40, top + 154], fill=WHITE)
    d.ellipse([cx - 283, top - 56, cx + 283, top + 56], fill=(255, 220, 125))

def place_setting(img, t, x, t_plate, t_cup, t_spoon, col):
    d = ImageDraw.Draw(img)
    y = 1035
    sp = pop_in(t, t_plate, 0.35)
    if sp > 0: plate(d, x, y, 0.9 * min(1.1, sp), WHITE)
    sc = pop_in(t, t_cup, 0.35)
    if sc > 0: cup(d, x + 92, y + 6, 0.62 * min(1.1, sc), col)
    ss = pop_in(t, t_spoon, 0.35)
    if ss > 0: spoon(d, x - 92, y + 18, 0.8 * min(1.1, ss))

def scene_table(img, t):
    th = "table"
    pl_t, cup_t, sp_t, you_t = wt1(th, 0, "plate"), wt1(th, 0, "cup"), wt1(th, 0, "spoon"), wt1(th, 0, "you")
    bun_t, chk_t = wt1(th, 1, "bunny"), wt1(th, 1, "chicky")
    lunch_t, say_t = wt1(th, 2, "lunch"), wt1(th, 2, "say")
    fin = t >= done_t(th)
    hop = 16 * pulse(t, hoorays(th), 0.45)
    bp = ease_back(prog(t, bun_t - 0.15, 0.4)) if t >= bun_t - 0.15 else 0
    if bp > 0:
        draw_bunny(img, t, 640, 1000 + 160 * (1 - min(1, bp)), 0.78, "up" if fin and hop > 2 else "hold", hop + 18 * pulse(t, [bun_t], 0.4))
    cp = ease_back(prog(t, chk_t - 0.15, 0.4)) if t >= chk_t - 0.15 else 0
    if cp > 0:
        draw_chick(img, t, 830, 975 + 160 * (1 - min(1, cp)), 0.8, fin and hop > 2, hop * 0.8 + 18 * pulse(t, [chk_t], 0.4))
    table_front(img, t)
    lp = pop_in(t, lunch_t, 0.4)
    if lp > 0:
        sandwiches(ImageDraw.Draw(img), 650, 968, 1.0 * min(1.1, lp))
    place_setting(img, t, 450, pl_t, cup_t, sp_t, (120, 200, 255))
    place_setting(img, t, 640 + 10, bun_t + 0.05, bun_t + 0.15, bun_t + 0.25, (200, 160, 255))
    place_setting(img, t, 830 + 10, chk_t + 0.05, chk_t + 0.15, chk_t + 0.25, (255, 210, 70))
    if you_t <= t < you_t + 1.0: hearts_up(img, t, you_t, 450, 980, 1.0, 4, 61)
    flip = None
    if pl_t - 0.1 <= t < line_e(th, 0) + 0.2: flip = 60
    if bun_t - 0.1 <= t < line_e(th, 1) + 0.2: flip = 100
    if lunch_t - 0.1 <= t < line_t(th, 3) - 0.1: flip = 120
    pip_with(img, t, th, flip=flip, joy=lunch_t <= t < line_t(th, 3))
    burst(img, t, pl_t, "PLATE!", 560, 640, WHITE, 0.6, 80)
    burst(img, t, cup_t, "CUP!", 700, 600, (150, 205, 255), 0.6, 84)
    burst(img, t, sp_t, "SPOON!", 600, 620, WHITE, 0.6, 80)
    burst(img, t, bun_t, "BUNNY!", 700, 560, (200, 170, 255), 0.7, 88)
    burst(img, t, chk_t, "CHICK!", 860, 600, (255, 225, 90), 0.7, 88)
    burst(img, t, lunch_t, "LUNCH!", 700, 600, (255, 190, 110), 0.9, 100)
    verse_common(img, t, th)

ICON_SPOTS = [(700, 640), (900, 660), (700, 880), (900, 900)]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    for k, (th, (x, y)) in enumerate(zip(THEMES, ICON_SPOTS)):
        st = TITLE_T[min(k + 1, 4)] - (0.25 if k == 3 else 0) + (0.0 if k < 3 else 0.12)
        q = pop_in(t, TITLE_T[k] + 0.1 if k else TITLE_T[0], 0.4)
        if q <= 0: continue
        yy = y + 10 * math.sin(t * 4 + k)
        d.ellipse([x - 94 * q, yy - 94 * q, x + 94 * q, yy + 94 * q], fill=WHITE, outline=lighter(TCOL[th], -10), width=9)
        job_icon(d, th, x, yy, 2.9 * min(1.1, q))
    outlined(d, (540, 175), "LITTLE", fit_font(d, "LITTLE", int(150 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 330), "HELPERS!", fit_font(d, "HELPERS!", int(160 * sc), 1000), (255, 150, 200), stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 455), "jobs at home with Pip", fit_font(d, "jobs at home with Pip", 58, 940), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    ap = smooth(prog(t, TITLE_T[1] - 0.1, 0.45))
    draw_pip(img, t, PX + 30, PG, 0.95, flip_override=120 if t >= TITLE_T[2] else 60, joy=t >= TITLE_T[4],
             lift=30 * pulse(t, [TITLE_T[4]], 0.45), apron=ap)
    twinkles(img, t, TITLE_T[1] + 0.3, (120, 700, 480, 1100), 10, 1.4, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    d = ImageDraw.Draw(img)
    fin = t >= oh["love"]
    hop = 18 * pulse(t, [oh["love"], oh["forget"]], 0.45)
    draw_bunny(img, t, 190, GROUND + 20, 0.78, "up" if fin else "down", hop)
    draw_chick(img, t, 890, GROUND + 20, 0.8, fin, hop)
    draw_pip(img, t, 540, GROUND + 20, 0.9, flip_override=150 if fin and t < end_t + 2 else (120 if t >= end_t else None),
             joy=fin, lift=26 * pulse(t, [oh["love"]], 0.45))
    hearts_up(img, t, oh["love"], 540, 1000, 1.4, 8, 131, (255, 150, 190))
    confetti(img, t, oh["love"], 2.4, 40, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "GREAT HELPING!", fit_font(d, "GREAT HELPING!", int(112 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        items = [("plants", oh["water"]), ("socks", oh["match"]), ("fish", oh["feed"]), ("table", oh["set"])]
        for k, (th, st) in enumerate(items):
            x = 270 + 180 * k; y = 300
            q2 = pop_in(t, st, 0.35)
            on = t >= st
            rr = 62 * (1 + 0.15 * pulse(t, [st], 0.3))
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE if on else (230, 230, 240), outline=TCOL[th], width=7)
            job_icon(d, th, x, y, 2.5 if on else 1.8)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"plants": scene_plants, "socks": scene_socks, "fish": scene_fish, "table": scene_table}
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
