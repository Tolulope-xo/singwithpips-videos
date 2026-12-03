"""Sing with Pip #36 — "Hot Cocoa Counting with Pip!" — original marshmallow counting song.
Original rhyme, original tune (Bb major, 72 BPM, "cosy cocoa shanty": two-voice musette accordion off-beat chords,
plucked upright bass on 1 + 3, foot stomps + hand claps, tambourine, a squeezebox intro hook + bar-end accordion answers,
glockenspiel count bells). Verses I-IV-ii-V (Bb-Eb-Cm7-F); intro Eb-F, outro Eb-F-Bb.
Format: COUNTING SONG that grows each verse — Pip's cup gets 2 marshmallows, Bunny's big blue mug 3 pink ones, Chick's
little round mug 4 tiny ones, and YOUR mug 5 (the viewer counts along); every number lands with a plop + a big numeral.
NEW device: a MUG SHELF strip of four mini mugs at the top that fills with marshmallow dots and gets its number when
counted. New props: milk jug pour, stirring spoon + swirl, marshmallow bags / dish / jar, steam you can blow on.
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
if not os.path.exists(FONT_X):
    FONT_X = FONT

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
MILK = (250, 244, 232)
COCOA = (128, 76, 46)
MW = (255, 252, 246)      # white marshmallow
MP = (255, 190, 212)      # pink marshmallow
THEMES = ["pip", "bunny", "chick", "you"]
TNAME = {"pip": "PIP'S CUP", "bunny": "BUNNY'S MUG", "chick": "CHICK'S MUG", "you": "YOUR MUG!"}
NCOUNT = {"pip": 2, "bunny": 3, "chick": 4, "you": 5}
CROLE = {"pip": 3, "bunny": 2, "chick": 2, "you": 2}
MUGCOL = {"pip": (235, 85, 70), "bunny": (70, 140, 240), "chick": (255, 200, 50), "you": (255, 125, 175)}
TCOL = {"pip": (255, 140, 120), "bunny": (130, 190, 255), "chick": (255, 225, 90), "you": (255, 160, 200)}
NUMW = ["one", "two", "three", "four", "five"]
NUMC = [(255, 120, 120), (255, 190, 80), (120, 220, 140), (130, 200, 255), (220, 160, 255)]

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["D5", "F5", "Bb5", "F5", "D5", "C5", "D5"]
M2 = ["Eb5", "G5", "Bb5", "G5", "F5", "Eb5", "G5"]
M3 = ["C5", "Eb5", "G5", "F5", "Eb5", "D5", "C5"]
M4 = ["C5", "F5", "A5", "G5", "F5", "Eb5", "F5"]
MO1 = ["Eb5", "G5", "Bb5", "G5", "F5", "Eb5", "D5"]
MO2 = ["F5", "A5", "C6", "Bb5", "A5", "F5", "Bb5"]

VERSES = [
    ("pip", ["Warm milk swirl-ing in my cup,", "Stir the co-coa, stir it up!", "Count the marsh-mal-lows with me:", "One, two, plop! So soft, you see!"]),
    ("bunny", ["Bun-ny's mug is big and blue,", "Pink marsh-mal-lows, just a few.", "One, two, three, they float on top,", "Bob-bing, bob-bing, plip and plop!"]),
    ("chick", ["Chick's lit-tle mug, small and round,", "Four ti-ny marsh-mal-lows found.", "One, two, three, four, in they go,", "Soft white pil-lows in a row."]),
    ("you", ["Here's a mug for you, my friend,", "Count to five, from start to end.", "One, two, three, four, five, hoo-ray!", "Blow, blow, cool it, sip a-way!"]),
]
OUTRO = ["Warm and co-sy, side by side,", "Cheers! Clink mugs, we smile so wide!"]
TITLE_WORDS = ["Hot", "Cocoa", "Counting", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("pip", 2, 6), ("bunny", 6, 10), ("chick", 10, 14), ("you", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E * 1.2 for k in range(5)]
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
def count_times(th):
    return [wt1(th, CROLE[th], NUMW[k]) for k in range(NCOUNT[th])]
def land_t(st): return st + 0.06
def done_t(th): return min(land_t(count_times(th)[-1]) + 0.3, verse_e(th) - 0.3)
def done_times(): return [done_t(th) for th in THEMES]
def done_count(t): return sum(t >= s for s in done_times())

def outro_hits():
    return dict(warm=wt1("outro", 0, "warm"), cosy=wt1("outro", 0, "cosy"), side=wt1("outro", 0, "side", 1),
                cheers=wt1("outro", 1, "cheers"), clink=wt1("outro", 1, "clink"), smile=wt1("outro", 1, "smile"),
                wide=wt1("outro", 1, "wide"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "pip"
    ev += [(wt1(th, 0, "warm") - 0.1, "pour"), (wt1(th, 0, "swirling"), "swirl")]
    for st in word_times(th, 1, "stir"):
        ev += [(st + k * 0.16, "tink") for k in range(4)]
    ev += [(wt1(th, 1, "cocoa"), "twinkle"), (wt1(th, 2, "marshmallows"), "pop"),
           (wt1(th, 3, "plop"), "plop"), (wt1(th, 3, "soft"), "squish"), (wt1(th, 3, "see"), "twinkle")]
    th = "bunny"
    ev += [(wt1(th, 0, "mug"), "pop"), (wt1(th, 0, "big"), "boing"), (wt1(th, 0, "blue"), "ding"),
           (wt1(th, 1, "marshmallows"), "pop"), (wt1(th, 2, "float"), "twinkle")]
    ev += [(st, "boing") for st in word_times(th, 3, "bobbing")]
    ev += [(wt1(th, 3, "plip"), "plip"), (wt1(th, 3, "plop"), "plop")]
    th = "chick"
    ev += [(wt1(th, 0, "mug"), "pop"), (wt1(th, 0, "small"), "ding"), (wt1(th, 0, "round"), "boing"),
           (wt1(th, 1, "tiny"), "pop"), (wt1(th, 1, "found"), "twinkle"),
           (wt1(th, 3, "pillows"), "swirl"), (wt1(th, 3, "row"), "chime")]
    th = "you"
    ev += [(wt1(th, 0, "here's") - 0.1, "swish"), (wt1(th, 0, "mug"), "pop"), (wt1(th, 0, "friend"), "chime"),
           (wt1(th, 1, "five"), "pop"), (wt1(th, 1, "end"), "ding")]
    ev += [(st, "blow") for st in word_times(th, 3, "blow")]
    ev += [(wt1(th, 3, "sip"), "sip"), (wt1(th, 3, "away"), "twinkle")]
    for th in THEMES:
        for k, st in enumerate(count_times(th)):
            ev += [(land_t(st), "drop"), (st, f"count{k}")]
    for st in done_times(): ev.append((st, "rise"))
    oh = outro_hits()
    ev += [(oh["cosy"], "chime"), (oh["side"], "pop"), (oh["cheers"], "rise"), (oh["clink"] + 0.15, "clink"),
           (oh["wide"], "twinkle")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(36)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def reed(m, d, nh=10, det=0.0028, a=0.025):
        """two-voice musette accordion reed (additive saw), tremolo + bellows envelope"""
        t = T(d); f = midi_f(m); y = np.zeros(len(t))
        for v in (-1, 1):
            fv = f * (1 + v * det)
            for h in range(1, nh + 1):
                if fv * h > 9000: break
                y += np.sin(2 * np.pi * fv * h * t + h * 0.7) * (0.85 ** h) / h
        y *= 1 + 0.12 * np.sin(2 * np.pi * 5.5 * t)
        return y * np.minimum(1, t / a) * np.clip((d - t) / 0.07, 0, 1)
    def chord(ns, d, nh=8):
        return sum(reed(m, round(d, 3), nh) for m in ns)
    @functools.lru_cache(None)
    def pizz(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
        return y * np.minimum(1, t / 0.004) * np.exp(-t * 5.5)
    @functools.lru_cache(None)
    def stomp():
        t = T(0.3); fr = 48 + 55 * np.exp(-t * 26)
        body = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)
        wood = np.convolve(np.random.default_rng(3).standard_normal(len(t)), np.ones(12) / 12, "same") * np.exp(-t * 35) * 1.2
        return body + wood
    @functools.lru_cache(None)
    def clap():
        t = T(0.16); x = np.random.default_rng(14).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        envc = np.zeros(len(t))
        for k, o in enumerate((0, 0.011, 0.022)):
            i = int(o * SR); envc[i:] += np.exp(-(t[i:] - o) * (90 if k < 2 else 28)) * (0.7 if k < 2 else 1)
        return x * envc * 0.8
    @functools.lru_cache(None)
    def tamb():
        t = T(0.12); x = np.random.default_rng(19).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        jing = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6900, 8100)) * 0.15
        return (x + jing) * np.minimum(1, t / 0.004) * np.exp(-t * 38)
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
    def plop(f0=900, f1=260, d=0.2):
        t = T(d); fr = f1 + (f0 - f1) * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16) + noise(d, 5, 21) * np.exp(-t * 40) * 0.25
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5, sm=10):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(sm) / sm, "same") * 3
        return x * np.sin(np.pi * t / d) ** 2 * 0.35
    def pour(d=1.1):
        t = T(d); x = noise(d, 3, 51)
        x = x - np.convolve(x, np.ones(9) / 9, "same")
        gurg = np.sin(2 * np.pi * (300 + 120 * np.sin(2 * np.pi * 7 * t)) * t) * 0.15
        return (x * 0.7 + gurg) * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.2, 0, 1)
    def tink():
        t = T(0.18); return (np.sin(2 * np.pi * 3100 * t) + 0.5 * np.sin(2 * np.pi * 4700 * t)) * np.exp(-t * 30)
    def sip(d=0.4):
        t = T(d); x = noise(d, 2, 61); x = x - np.convolve(x, np.ones(6) / 6, "same")
        return x * np.sin(np.pi * t / d) * (0.4 + 0.6 * t / d)

    CH = {"Bb": (58, 62, 65, 70), "Eb": (58, 63, 67, 70), "Cm": (58, 60, 63, 67), "F": (57, 60, 65, 69)}
    RT = {"Bb": 46, "Eb": 51, "Cm": 48, "F": 53}
    prog_ = ["Eb", "F"] + ["Bb", "Eb", "Cm", "F"] * 4 + ["Eb", "F", "Bb"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            add(pizz(rt, 0.7), t0, 0.42); add(pizz(rt + 7, 0.6), t0 + 4 * E, 0.34)
            add(pizz(rt + 12, 0.3), t0 + 3 * E, 0.14); add(pizz(rt + 4 if ch in ("Bb", "Eb", "F") else rt + 3, 0.3), t0 + 7 * E, 0.14)
            for k in (2, 6): add(chord(cm, E * 1.3), t0 + k * E, 0.03)
            add(chord(cm[1:], E * 0.6), t0 + 7 * E + E / 2, 0.018)
            if b >= 1:
                for k in (0, 4): add(stomp(), t0 + k * E, 0.36)
                for k in (2, 6): add(clap(), t0 + k * E, 0.17)
                for k in range(8): add(tamb(), t0 + k * E + E / 2, 0.05 if k % 2 else 0.03)
            if role in (0, 1) or b in (18, 19):
                ans = [(cm[2] + 12, 5, 0.5), (cm[3] + 12, 5.5, 0.5), (cm[1] + 24, 6, 0.5), (cm[3] + 12, 6.5, 1.0)]
                for m, k, dd in ans: add(reed(m, round(dd * E * 0.95, 3), 6, 0.0015, 0.015), t0 + k * E, 0.045)
        else:
            add(chord(CH["Bb"], 2.2), t0, 0.035); add(pizz(46, 1.2), t0, 0.42); add(stomp(), t0, 0.34)
            for j, m in enumerate((70, 74, 77, 82)): add(glock(m + 12, 1.0), t0 + 0.08 + j * 0.07, 0.07)
    hook = [("Bb4", 0, 1), ("D5", 1, 1), ("F5", 2, 2), ("Eb5", 4, 1), ("D5", 5, 1), ("C5", 6, 2),
            ("A4", 8, 1), ("C5", 9, 1), ("F5", 10, 2), ("Eb5", 12, 1), ("C5", 13, 1), ("D5", 14, 2)]
    for m, k, dd in hook:
        add(reed(N[m], round(dd * E * 0.92, 3), 7, 0.0015, 0.015), k * E, 0.075)
    for k in range(5):
        add(glock(N["Bb5"] + [0, 2, 4, 5, 7][k] + 12, 0.6), TITLE_T[k], 0.06)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["Bb6"], 0.8), st, 0.09); add(bell(N["F6"] + 12, 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((70, 74, 77, 82)): add(glock(m + 12, 0.6), st + j * 0.06, 0.08)
        elif kind == "twinkle":
            for j in range(6): add(bell(N["Bb6"] + [0, 2, 4, 7, 9, 12][j], 0.5), st + j * 0.045, 0.05)
        elif kind.startswith("count"):
            k = int(kind[5:])
            add(glock(N["Bb5"] + [0, 2, 4, 5, 7][k] + 12, 0.8), st, 0.1)
        elif kind == "drop": add(plop(), st, 0.2)
        elif kind == "plop": add(plop(700, 200, 0.25), st, 0.26)
        elif kind == "plip": add(plop(1300, 500, 0.15), st, 0.22)
        elif kind == "squish": add(boing(130, 0.5), st, 0.12)
        elif kind == "ding": add(bell(N["F6"] + 12, 0.7), st, 0.07)
        elif kind == "swish": add(whoosh(0.4), st, 0.12)
        elif kind == "swirl": add(whoosh(0.8, 20), st, 0.12)
        elif kind == "boing": add(boing(220, 0.4), st, 0.1)
        elif kind == "pour": add(pour(), st, 0.13)
        elif kind == "tink": add(tink(), st, 0.05)
        elif kind == "blow": add(whoosh(0.55, 4), st, 0.2)
        elif kind == "sip": add(sip(), st, 0.12)
        elif kind == "clink":
            add(bell(N["Bb6"] + 12, 1.0), st, 0.1); add(bell(N["D6"] + 12 + 12, 0.8), st + 0.02, 0.06)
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

# ---------------------------------------------------------------- cocoa props (original simple designs)
def paste_c(img, spr, cx, cy, angle=0.0):
    r = spr.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else spr
    comp(img, r, cx - r.width / 2, cy - r.height / 2)

def liq_col(c):
    return tuple(int(MILK[i] + (COCOA[i] - MILK[i]) * c) for i in range(3))

MUG_CX, MUG_RIM, MUG_BOT = 180, 80, 340
@functools.lru_cache(maxsize=256)
def mug_layer(col, s, liq, level, deco):
    def f(d, ss):
        k = ss * s
        def B(*v): return [x * k for x in v]
        d.arc(B(258, 118, 380, 282), -82, 82, fill=darker(col, 25), width=max(2, int(30 * k)))
        d.rounded_rectangle(B(62, 80, 298, 340), radius=int(48 * k), fill=col)
        d.rounded_rectangle(B(62, 300, 298, 340), radius=int(40 * k), fill=darker(col, 22))
        d.rectangle(B(62, 290, 298, 312), fill=col)
        d.rounded_rectangle(B(84, 112, 104, 290), radius=int(10 * k), fill=lighter(col, 55))
        if deco == "dots":
            for j, (x, y) in enumerate(((140, 150), (220, 135), (180, 215), (260, 210), (130, 265), (215, 280))):
                d.ellipse(B(x - 13, y - 13, x + 13, y + 13), fill=WHITE)
        elif deco == "stripes":
            for y in (150, 228):
                d.rectangle(B(62, y, 298, y + 26), fill=WHITE)
        elif deco == "band":
            d.rectangle(B(62, 190, 298, 236), fill=(255, 150, 40))
            for x in (100, 150, 200, 250): d.ellipse(B(x - 8, 205, x + 8, 221), fill=WHITE)
        elif deco == "heart":
            x, y, r = 186 * k, 205 * k, 56 * k
            d.ellipse([x - r, y - r * 0.8, x, y + r * 0.2], fill=WHITE)
            d.ellipse([x, y - r * 0.8, x + r, y + r * 0.2], fill=WHITE)
            d.polygon([(x - r * 0.97, y - 0.1 * r), (x + r * 0.97, y - 0.1 * r), (x, y + r)], fill=WHITE)
            r2 = r * 0.55; y2 = y + 4 * k
            d.ellipse([x - r2, y2 - r2 * 0.8, x, y2 + r2 * 0.2], fill=PINK)
            d.ellipse([x, y2 - r2 * 0.8, x + r2, y2 + r2 * 0.2], fill=PINK)
            d.polygon([(x - r2 * 0.97, y2 - 0.1 * r2), (x + r2 * 0.97, y2 - 0.1 * r2), (x, y2 + r2)], fill=PINK)
        d.ellipse(B(60, 52, 300, 108), fill=lighter(col, 40))
        d.ellipse(B(74, 60, 286, 100), fill=darker(col, 75))
        if level > 0.01:
            u = 1 - level
            d.ellipse(B(78 + 16 * u, 63 + 26 * u, 282 - 16 * u, 98 + 6 * u), fill=liq)
            d.arc(B(92 + 16 * u, 68 + 26 * u, 268 - 16 * u, 94 + 6 * u), 160, 340, fill=lighter(liq, 28), width=max(1, int(5 * k)))
    return aa_layer((int(420 * s) + 2, int(380 * s) + 2), f)

def rim_y(base, s): return base - (MUG_BOT - MUG_RIM) * s

def paste_mug(img, cx, base, s, col, liq=COCOA, level=1.0, deco="dots", sc=1.0):
    s2 = round(s * sc, 3)
    lay = mug_layer(tuple(col), s2, tuple(liq), round(level, 2), deco)
    comp(img, lay, cx - MUG_CX * s2, base - MUG_BOT * s2)
    return s2

@functools.lru_cache(maxsize=128)
def marsh_sprite(col, r, face=True):
    sz = int(r * 2.8) + 4
    def f(d, ss):
        c = sz * ss / 2; R = r * ss
        d.rounded_rectangle([c - R, c - 0.55 * R, c + R, c + 0.8 * R], radius=int(0.42 * R), fill=darker(col, 22))
        d.rectangle([c - R, c - 0.55 * R, c + R, c + 0.2 * R], fill=darker(col, 14))
        d.ellipse([c - R, c - 0.98 * R, c + R, c - 0.12 * R], fill=col)
        d.ellipse([c - 0.55 * R, c - 0.8 * R, c - 0.05 * R, c - 0.5 * R], fill=lighter(col, 30) if col != MW else (255, 255, 255))
        if face and r >= 12:
            for sx in (-1, 1):
                d.ellipse([c + sx * 0.32 * R - 0.09 * R, c + 0.12 * R, c + sx * 0.32 * R + 0.09 * R, c + 0.3 * R], fill=INK)
            d.arc([c - 0.16 * R, c + 0.18 * R, c + 0.16 * R, c + 0.46 * R], 20, 160, fill=INK, width=max(1, int(0.07 * R)))
            for sx in (-1, 1):
                d.ellipse([c + sx * 0.6 * R - 0.11 * R, c + 0.3 * R, c + sx * 0.6 * R + 0.11 * R, c + 0.42 * R], fill=(255, 150, 170))
    return aa_layer((sz, sz), f)

def draw_marsh(img, x, y, r, col, rot=0.0, sy=1.0, face=True):
    spr = marsh_sprite(tuple(col), int(round(r)), face)
    if abs(sy - 1) > 0.01:
        spr = spr.resize((spr.width, max(1, int(spr.height * sy))), Image.LANCZOS)
        y += spr.height * (1 / sy - 1) * 0.25
    paste_c(img, spr, x, y, rot)

def surf_y(cx, base, s, r, dy=0.0):
    return rim_y(base, s) - 0.42 * r + 6 * s + dy * s

def mug_marsh(img, cx, base, s, items):
    """items: (dx, dy, r, col, rot, sy) relative to the rim centre; clipped by the mug's front rim."""
    if not items: return
    ry0 = rim_y(base, s)
    x0, y0 = int(cx - 170 * s), int(ry0 - 160 * s)
    lay = Image.new("RGBA", (int(340 * s), int(230 * s)), (0, 0, 0, 0))
    for dx, dy, r, col, rot, sy in sorted(items, key=lambda it: it[1]):
        draw_marsh(lay, cx + dx * s - x0, surf_y(cx, base, s, r, dy) - y0, r, col, rot, sy)
    a = np.array(lay)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    X = xx + x0 - cx; Y = yy + y0 - ry0
    rx, ryy = 104 * s, 20 * s
    out = (Y > 0) & ((X / rx) ** 2 + (Y / ryy) ** 2 > 1)
    a[..., 3][out] = 0
    comp(img, Image.fromarray(a), x0, y0)

def steam(img, cx, top, t, s=1.0, blow=0.0, amt=1.0):
    if amt <= 0.02: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, dx in enumerate((-45, 0, 45)):
        pts = []
        for j in range(16):
            h = j / 15
            ph = t * 2.2 + k * 2.1
            x = cx + dx * s + 18 * s * math.sin(h * 6 + ph) + blow * 260 * h * h
            y = top - (20 + 170 * h) * s - 10 * math.sin(t * 1.6 + k)
            pts.append((x, y))
        a = int(150 * amt * (1 - 0.6 * blow))
        for j in range(len(pts) - 1):
            aa = int(a * (1 - j / 15))
            d.line([pts[j], pts[j + 1]], fill=(255, 255, 255, aa), width=max(2, int(14 * s * (1 - 0.5 * j / 15))))
    img.alpha_composite(lay)

def splash(img, t, t0, x, y, col=COCOA, dur=0.4, n=7, seed=1, size=1.0):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); q = (t - t0) / dur; rng = random.Random(seed)
    for k in range(n):
        vx = rng.uniform(-150, 150) * size; vy = rng.uniform(-330, -200) * size
        px = x + vx * q; py = y + vy * q + 700 * size * q * q
        r = (9 - 5 * q) * size
        d.ellipse([px - r, py - r, px + r, py + r], fill=lighter(col, 10))

def swirl_lines(img, cx, ry0, s, t, amt=1.0, col=MILK):
    if amt <= 0.02: return
    d = ImageDraw.Draw(img)
    for k, f in enumerate((0.75, 0.5, 0.27)):
        a0 = (t * 420 + k * 70) % 360
        d.arc([cx - 100 * s * f, ry0 - 18 * s * f, cx + 100 * s * f, ry0 + 18 * s * f], a0, a0 + 200,
              fill=lighter(col, 40), width=max(2, int(5 * s)))

@functools.lru_cache(None)
def jug_img():
    w, h = 240, 260
    def f(d, s):
        ell(d, s, (40, 40, 200, 250), fill=(250, 250, 255))
        d.rectangle([40 * s, 40 * s, 200 * s, 150 * s], fill=(250, 250, 255))
        d.arc([170 * s, 70 * s, 238 * s, 190 * s], -80, 80, fill=(120, 170, 235), width=18 * s)
        poly(d, s, [(40, 40), (6, 26), (14, 52), (50, 66)], fill=(250, 250, 255))
        d.rectangle([40 * s, 120 * s, 200 * s, 146 * s], fill=(120, 170, 235))
        ell(d, s, (36, 26, 204, 58), fill=(230, 236, 248))
        ell(d, s, (50, 32, 190, 52), fill=MILK)
    return aa_layer((w, h), f)
JUG_SPOUT = (-110, -100)

def jug_spout(cx, cy, ang):
    a = math.radians(ang); dx, dy = JUG_SPOUT
    return cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a)

def spoon(img, x, y, ang=-35):
    d = ImageDraw.Draw(img)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    d.line([(x, y), (x + ux * 210, y + uy * 210)], fill=(185, 190, 205), width=16)
    d.line([(x + 3, y - 3), (x + ux * 205 + 3, y + uy * 205 - 3)], fill=(225, 230, 240), width=6)
    d.ellipse([x - 30, y - 20, x + 30, y + 20], fill=(195, 200, 215))
    d.ellipse([x - 20, y - 12, x + 14, y + 8], fill=(230, 234, 244))

@functools.lru_cache(None)
def bag_img(col):
    w, h = 170, 210
    def f(d, s):
        pts = [(20, 40)] + [(20 + k * 13, 20 if k % 2 else 34) for k in range(11)] + [(150, 40)]
        poly(d, s, pts, fill=(205, 225, 250))
        d.rounded_rectangle([14 * s, 36 * s, 156 * s, 205 * s], radius=30 * s, fill=(225, 238, 255))
        for k, (x, y) in enumerate(((50, 90), (95, 82), (130, 100), (60, 135), (110, 130), (45, 175), (85, 170), (128, 168))):
            ell(d, s, (x - 22, y - 17, x + 22, y + 17), fill=col)
            ell(d, s, (x - 22, y - 17, x + 22, y + 3), fill=lighter(col, 10) if col != MW else (255, 255, 255))
        d.rounded_rectangle([14 * s, 36 * s, 156 * s, 205 * s], radius=30 * s, outline=(160, 190, 230), width=5 * s)
        d.rounded_rectangle([36 * s, 108 * s, 134 * s, 152 * s], radius=14 * s, fill=(255, 120, 170))
        for x in (62, 85, 108):
            ell(d, s, (x - 9, 122, x + 9, 138), fill=WHITE)
        line(d, s, [(20, 44), (150, 44)], (160, 190, 230), 6)
    return aa_layer((w, h), f)

def paste_bag(img, x, base, col, sc=1.0, tilt=0):
    spr = bag_img(tuple(col))
    if sc != 1.0:
        spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
    paste_rot(img, spr, x, base, tilt)

def dish(img, x, base, n_left, sc=1.0):
    d = ImageDraw.Draw(img)
    w = 120 * sc
    for k in range(n_left):
        draw_marsh(img, x - 33 * sc + k * 22 * sc, base - 52 * sc - (k % 2) * 6 * sc, 14 * sc, MW, 0, face=False)
    d = ImageDraw.Draw(img)
    d.chord([x - w, base - 90 * sc, x + w, base], 0, 180, fill=(120, 200, 190))
    d.ellipse([x - w, base - 58 * sc, x + w, base - 34 * sc], fill=(150, 220, 210))
    d.chord([x - w, base - 60 * sc, x + w, base], 0, 180, fill=(120, 200, 190))
    d.rectangle([x - 40 * sc, base - 6 * sc, x + 40 * sc, base], fill=(90, 170, 160))
    for k in range(4):
        d.ellipse([x - 70 * sc + k * 45 * sc, base - 30 * sc, x - 58 * sc + k * 45 * sc, base - 18 * sc], fill=WHITE)

def jar(img, x, base, n_left, sc=1.0):
    d = ImageDraw.Draw(img)
    w, h = 95 * sc, 190 * sc
    glass = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glass)
    gd.rounded_rectangle([x - w, base - h, x + w, base], 30 * sc, fill=(220, 240, 255, 150), outline=(170, 205, 235, 255), width=int(6 * sc))
    img.alpha_composite(glass)
    pos = [(-45, -40), (5, -36), (52, -44), (-25, -88), (30, -92)]
    for k in range(n_left):
        dx, dy = pos[k]
        draw_marsh(img, x + dx * sc, base + dy * sc, 24 * sc, [MW, MP][k % 2], 0, face=False)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - w * 0.82, base - h - 30 * sc, x + w * 0.82, base - h + 8 * sc], 12 * sc, fill=(230, 85, 80))
    for k in range(5): d.line([x - w * 0.7 + k * w * 0.35, base - h - 26 * sc, x - w * 0.7 + k * w * 0.35, base - h + 4 * sc], fill=(200, 60, 60), width=int(5 * sc))
    d.line([x - w * 0.7, base - h + 20 * sc, x - w * 0.7, base - 30 * sc], fill=(255, 255, 255), width=int(8 * sc))

def wind_lines(img, t, t0, x0, y0, x1, y1, dur=0.55):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); q = (t - t0) / dur
    for k in range(3):
        off = (k - 1) * 30
        a = min(1, q * 2.2); b = max(0, q * 1.6 - 0.4)
        xa, ya = x0 + (x1 - x0) * b, y0 + off + (y1 - y0) * b
        xb, yb = x0 + (x1 - x0) * a, y0 + off + (y1 - y0) * a
        if a > b: d.line([(xa, ya), (xb, yb)], fill=(200, 235, 255), width=10)

def lantern(d, x, y, col):
    d.line([x, y - 40, x, y - 14], fill=(90, 70, 70), width=3)
    d.ellipse([x - 26, y - 20, x + 26, y + 30], fill=col)
    d.rectangle([x - 14, y - 24, x + 14, y - 16], fill=(90, 70, 70)); d.rectangle([x - 14, y + 26, x + 14, y + 34], fill=(90, 70, 70))
    for k in (-1, 1): d.arc([x - 18, y - 20, x + 18, y + 30], 90 + k * 90 - 40, 90 + k * 90 + 40, fill=lighter(col, 50), width=3)

# ---------------------------------------------------------------- friends wrappers
def friend_bunny(img, t, x, ground, s, arms="down", hop=0.0):
    draw_bunny(img, t, x, ground, s, arms, hop)

# ---------------------------------------------------------------- backgrounds
TABLE_Y = 1085
def wood_floor(d, y, col=(205, 150, 100)):
    d.rectangle([0, y, W, H], fill=col)
    for k, yy in enumerate(range(y, H, 60)):
        d.line([0, yy, W, yy], fill=darker(col, 22), width=4)
        for x in range((k % 2) * 140, W, 280): d.line([x, yy, x, yy + 60], fill=darker(col, 22), width=4)

def dusk_window(bg, box, seed=1, moon=True):
    x0, y0, x1, y1 = box
    sky = vgrad((70, 70, 150), (255, 160, 150), x1 - x0, y1 - y0).convert("RGBA")
    d = ImageDraw.Draw(sky); rng = random.Random(seed)
    for k in range(10):
        x, y = rng.uniform(10, x1 - x0 - 10), rng.uniform(10, (y1 - y0) * 0.5); r = rng.uniform(2, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
    if moon:
        mx, my = (x1 - x0) * 0.72, (y1 - y0) * 0.28
        d.ellipse([mx - 30, my - 30, mx + 30, my + 30], fill=(255, 245, 200))
        d.ellipse([mx - 16, my - 36, mx + 40, my + 22], fill=(78, 80, 158))
    for k in range(5):
        hx = k * (x1 - x0) / 4 - 20
        d.ellipse([hx - 90, (y1 - y0) * 0.75, hx + 90, (y1 - y0) * 1.3], fill=(95, 80, 140))
    bg.alpha_composite(sky, (x0, y0))

def background(theme):
    if theme == "intro":
        bg = vgrad((120, 90, 170), (255, 175, 150)).convert("RGBA"); d = ImageDraw.Draw(bg)
        stars_field(d, 30, (20, 400, 1060, 760), 3, 4)
        for x in range(40, W, 110):
            lantern(d, x, 560 + 30 * math.sin(x / 140), [YEL, (255, 160, 120), (255, 200, 230)][(x // 110) % 3])
        d.line([(0, 520)] + [(x, 520 + 30 * math.sin(x / 140)) for x in range(0, W + 20, 20)], fill=(90, 70, 70), width=3)
        d.ellipse([-200, 880, 600, 1160], fill=(120, 95, 160)); d.ellipse([400, 900, 1300, 1180], fill=(105, 85, 150))
        wood_floor(d, TABLE_Y + 20, (170, 110, 75))
    elif theme == "pip":
        bg = vgrad((200, 140, 95), (220, 160, 110)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for k, y in enumerate(range(380, 1100, 64)):
            d.rounded_rectangle([-20, y, W + 20, y + 58], 28, fill=(190, 128, 82) if k % 2 else (198, 136, 88))
            d.ellipse([(k * 237) % 1000 + 30, y + 22, (k * 237) % 1000 + 50, y + 36], fill=(160, 105, 66))
        d.ellipse([90, 430, 430, 770], fill=(150, 95, 60))
        dusk_window(bg, (110, 450, 410, 750), 4)
        d = ImageDraw.Draw(bg)
        m = Image.new("L", (300, 300), 0); ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255)
        mask = Image.new("L", bg.size, 255); mask.paste(Image.new("L", (300, 300), 0), (110, 450), m)
        ring = Image.new("RGBA", bg.size, (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse([100, 440, 420, 760], outline=(120, 75, 45), width=22)
        bg.alpha_composite(ring)
        d = ImageDraw.Draw(bg)
        d.line([260, 450, 260, 750], fill=(120, 75, 45), width=10); d.line([110, 600, 410, 600], fill=(120, 75, 45), width=10)
        for k, x in enumerate((60, 380)):
            for j in range(6):
                c = (220, 70, 70) if (j + k) % 2 else (240, 230, 210)
                d.rectangle([x + j * 14, 420, x + j * 14 + 14, 800], fill=c)
            for j in range(0, 380, 28): d.line([x, 420 + j, x + 84, 420 + j], fill=(200, 60, 60, 120), width=3)
        d.rectangle([40, 405, 480, 425], fill=(120, 75, 45))
        d.rectangle([600, 600, 1000, 622], fill=(120, 75, 45))
        for k, (c, x) in enumerate((((120, 180, 240), 640), ((255, 200, 60), 740), ((120, 200, 140), 840), ((240, 120, 160), 930))):
            d.rounded_rectangle([x - 34, 530, x + 34, 600], 12, fill=c); d.arc([x + 22, 545, x + 56, 585], -80, 80, fill=c, width=10)
        wood_floor(d, TABLE_Y + 120, (160, 100, 65))
        d.rectangle([380, TABLE_Y, W, TABLE_Y + 34], fill=(150, 95, 55)); d.rectangle([400, TABLE_Y + 34, W, TABLE_Y + 50], fill=(120, 75, 45))
        d.rectangle([430, TABLE_Y + 50, 460, TABLE_Y + 200], fill=(120, 75, 45)); d.rectangle([1000, TABLE_Y + 50, 1030, TABLE_Y + 200], fill=(120, 75, 45))
        d.ellipse([20, 1180, 520, 1330], fill=(220, 80, 80)); d.ellipse([60, 1195, 480, 1315], fill=(240, 200, 120))
        d.ellipse([110, 1212, 430, 1298], fill=(220, 80, 80))
    elif theme == "bunny":
        bg = vgrad((60, 70, 150), (220, 140, 190)).convert("RGBA"); d = ImageDraw.Draw(bg)
        stars_field(d, 40, (20, 400, 1060, 820), 8, 4)
        d.ellipse([820, 430, 900, 510], fill=(255, 245, 200))
        for x, s in ((90, 1.0), (330, 0.8), (1000, 0.9)):
            tree(d, x, 1000, s, (70, 90, 150))
        d.ellipse([-200, 900, 700, 1150], fill=(90, 110, 160)); d.ellipse([350, 920, 1300, 1180], fill=(80, 100, 150))
        d.line([(0, 470)] + [(x, 470 + 45 * math.sin(x / 170)) for x in range(0, W + 20, 20)], fill=(60, 50, 70), width=3)
        for x in range(60, W, 120):
            lantern(d, x, 470 + 45 * math.sin(x / 170) + 40, [YEL, (255, 150, 120), (150, 230, 255), (255, 190, 230)][(x // 120) % 4])
        d.rectangle([0, 1150, W, H], fill=(110, 140, 110))
        for x in range(0, W, 90): d.rectangle([x + 10, 1500, x + 70, 1520], fill=(130, 160, 130))
        # cocoa cart sign posts
        d.rectangle([560, 640, 580, 1090], fill=(140, 90, 60)); d.rectangle([980, 640, 1000, 1090], fill=(140, 90, 60))
        d.rounded_rectangle([540, 590, 1020, 690], 26, fill=(255, 240, 220), outline=(140, 90, 60), width=10)
        outlined(d, (780, 640), "HOT COCOA", font(62, True), (150, 90, 55), stroke=(255, 240, 220), sw=2, anchor="mm")
    elif theme == "chick":
        bg = vgrad((255, 214, 170), (255, 232, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        # blanket fort: draped blanket triangle with stars
        d.polygon([(-60, 1100), (540, 380), (1140, 1100)], fill=(120, 170, 230))
        for k in range(9):
            x = 540 + (k - 4) * 70
            d.line([540, 380, x * 1.0 + (x - 540) * 0.6, 1100], fill=(140, 185, 240), width=18)
        rng = random.Random(4)
        for k in range(22):
            y = rng.uniform(470, 1050); half = (y - 380) / 720 * 600
            x = 540 + rng.uniform(-half + 30, half - 30)
            d.polygon(star_pts(x, y, 16, 0.45, rng.uniform(0, 1)), fill=(255, 240, 160))
        d.polygon([(540, 470), (300, 1100), (780, 1100)], fill=(70, 60, 110))
        for k in range(14):
            x, y = 540 + rng.uniform(-150, 150), rng.uniform(640, 1050)
            if abs(x - 540) < (y - 470) / 630 * 240 - 10: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 250, 220))
        d.ellipse([500, 340, 580, 420], fill=(250, 120, 120))
        for k, (x, c) in enumerate(((120, (255, 150, 190)), (260, (180, 230, 170)), (880, (255, 210, 120)), (1000, (200, 180, 255)))):
            d.rounded_rectangle([x - 90, 980, x + 90, 1110], 50, fill=c)
            d.line([x - 60, 1045, x + 60, 1045], fill=lighter(c, 40), width=8)
        d.rectangle([0, 1100, W, H], fill=(235, 170, 120))
        for x in range(0, W, 70): d.line([x, 1100, x, H], fill=(225, 155, 105), width=6)
        d.rectangle([400, TABLE_Y, W, TABLE_Y + 30], fill=(210, 160, 100))
        d.rectangle([420, TABLE_Y + 30, W - 20, TABLE_Y + 120], fill=(195, 145, 90))
        for x in (440, 600, 760, 920): d.rectangle([x, TABLE_Y + 40, x + 120, TABLE_Y + 110], outline=(170, 120, 70), width=6)
    elif theme == "you":
        bg = vgrad((250, 225, 235), (255, 238, 240)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for y in range(400, 1100, 80):
            for x in range(((y - 400) // 80) % 2 * 60, W, 120): heart(d, x + 30, y + 30, 10, (250, 205, 220))
        d.rounded_rectangle([120, 430, 960, 900], 60, fill=(255, 255, 255))
        dusk_window(bg, (150, 460, 930, 870), 9)
        d = ImageDraw.Draw(bg)
        d.line([540, 460, 540, 870], fill=WHITE, width=16); d.line([150, 665, 930, 665], fill=WHITE, width=16)
        d.rounded_rectangle([90, 880, 990, 930], 20, fill=(240, 210, 225))
        for k, (x, c) in enumerate(((170, (255, 180, 200)), (330, (190, 220, 255)), (900, (255, 230, 150)))):
            d.rounded_rectangle([x - 80, 900, x + 80, 1010], 40, fill=c)
        d.rectangle([0, 960, W, H], fill=(200, 160, 210))
        for x in range(0, W, 80): d.line([x, 960, x - 30, H], fill=(190, 150, 200), width=4)
        d.rectangle([380, TABLE_Y, W, TABLE_Y + 36], fill=(150, 225, 205))
        for x in range(380, W, 40): d.chord([x, TABLE_Y + 16, x + 40, TABLE_Y + 56], 0, 180, fill=(150, 225, 205))
        d.rectangle([440, TABLE_Y + 50, 470, TABLE_Y + 210], fill=(170, 120, 90)); d.rectangle([1000, TABLE_Y + 50, 1030, TABLE_Y + 210], fill=(170, 120, 90))
    elif theme == "outro":
        bg = vgrad((255, 205, 140), (255, 225, 175)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(0, W, 90): d.rectangle([x, 380, x + 45, 1100], fill=(255, 214, 155))
        for k, (x, y, c) in enumerate(((150, 560, (240, 120, 120)), (900, 540, (120, 170, 240)))):
            d.rectangle([x - 80, y - 70, x + 80, y + 70], fill=(170, 110, 70)); d.rectangle([x - 64, y - 54, x + 64, y + 54], fill=(255, 250, 240))
            draw_marsh(bg, x, y + 4, 34, [MW, MP][k], 0)
            d = ImageDraw.Draw(bg)
        d.line([(0, 420)] + [(x, 420 + 35 * math.sin(x / 120) ** 2) for x in range(0, W + 20, 20)], fill=(120, 80, 60), width=3)
        for k, x in enumerate(range(30, W, 75)):
            y = 420 + 35 * math.sin(x / 120) ** 2
            d.polygon([(x - 24, y), (x + 24, y), (x, y + 44)], fill=[RED, YEL, PIPC, (120, 200, 120), PINK][k % 5])
        d.rounded_rectangle([60, 820, 1020, 1060], 60, fill=(200, 110, 90))
        d.rounded_rectangle([40, 760, 160, 1080], 50, fill=(185, 95, 80)); d.rounded_rectangle([920, 760, 1040, 1080], 50, fill=(185, 95, 80))
        wood_floor(d, 1110, (190, 130, 85))
        d.ellipse([40, 1150, 1040, 1310], fill=(120, 170, 220)); d.ellipse([110, 1170, 970, 1290], fill=(150, 195, 235))
    return bg

# ---------------------------------------------------------------- label + mug shelf strip
STRIP_Y = 318
STRIP_X = [330, 460, 590, 720]
def landed(th, t):
    return sum(t >= land_t(st) for st in count_times(th))

def draw_strip(img, t):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([250, STRIP_Y - 66, 900, STRIP_Y + 66], 30, fill=(255, 255, 255, 120))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([268, STRIP_Y + 38, 782, STRIP_Y + 52], 6, fill=(170, 115, 75))
    for k, (x, th) in enumerate(zip(STRIP_X, THEMES)):
        n = landed(th, t) if t >= verse_t(th) else 0
        done = t >= done_t(th)
        s = 0.3
        sc = 1 + 0.25 * pulse(t, [done_t(th)], 0.35)
        s2 = paste_mug(img, x - 6, STRIP_Y + 40, s, MUGCOL[th] if (done or t >= verse_t(th)) else (205, 205, 215), COCOA, 1.0 if t >= verse_t(th) else 0.0,
                       {"pip": "dots", "bunny": "stripes", "chick": "band", "you": "heart"}[th], sc)
        d = ImageDraw.Draw(img)
        ry0 = rim_y(STRIP_Y + 40, s2)
        for j in range(n):
            xx = x - 6 + (j - (NCOUNT[th] - 1) / 2) * 13
            d.ellipse([xx - 7, ry0 - 12, xx + 7, ry0 + 2], fill=MP if th == "bunny" else MW, outline=(200, 180, 180))
        if done:
            q = ease_back(min(1, (t - done_t(th)) / 0.3))
            r = 22 * q
            d.ellipse([x + 22 - r, STRIP_Y - 46 - r, x + 22 + r, STRIP_Y - 46 + r], fill=YEL, outline=DEEP, width=3)
            if q > 0.5: outlined(d, (x + 22, STRIP_Y - 46), str(NCOUNT[th]), font(int(30 * q), True), DEEP, stroke=YEL, sw=1, anchor="mm")
    nd = done_count(t)
    outlined(d, (840, STRIP_Y), f"{nd}/4", font(46, True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    n = NCOUNT[th]
    if t >= done_t(th):
        q = ease_back(min(1, (t - done_t(th)) / 0.35)); txt, col, size = f"{n} MARSHMALLOWS!", YEL, 112
        sub = ["Yummy! Well counted!", "Pink and puffy! Well counted!", "Tiny and white! Well counted!", "All for you! Well counted!"][nidx(th) - 1]
    else:
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); txt, col, size = TNAME[th], lighter(TCOL[th], 20), 120
        sub = f"Mug {nidx(th)} of 4 · let's count to {n}!"
    f = fit_font(d, txt, int(size * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 104), txt, f, col, stroke=DEEP, sw=11, anchor="mm")
    outlined(d, (540, 196), sub, fit_font(d, sub, 46, 990), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"one": NUMC[0], "two": NUMC[1], "three": NUMC[2], "four": NUMC[3], "five": NUMC[4],
        "marshmallows": (255, 170, 200), "cocoa": (225, 160, 120), "milk": (240, 240, 255), "pip": (150, 205, 255),
        "bunny's": (200, 170, 255), "chick's": (255, 225, 90), "blue": (130, 190, 255), "pink": (255, 160, 200),
        "plop": (255, 190, 80), "plip": (255, 190, 80), "hooray": (255, 235, 110), "cheers": (255, 235, 110),
        "clink": (150, 220, 255), "blow": (150, 220, 255), "sip": (225, 160, 120), "you": (255, 150, 200), "row": (255, 235, 110)}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lambda w: COLW.get(_key(w), YEL))

# ---------------------------------------------------------------- counting machinery
PX, PG, PS = 215, 1205, 0.9
MUG = {"pip": (680, 0.95, "dots"), "bunny": (615, 1.05, "stripes"), "chick": (680, 0.7, "band"), "you": (700, 1.2, "heart")}
SPOTS = {"pip": [(-42, 2), (40, -3)], "bunny": [(-55, 2), (2, -5), (56, 3)], "chick": [(-38, -4), (20, 3), (-6, 7), (46, -2)],
         "you": [(-72, 2), (-36, -6), (0, 3), (36, -5), (72, 2)]}
MR = {"pip": 26, "bunny": 25, "chick": 15, "you": 23}
def mcol(th, k):
    return MP if th == "bunny" else (MW if th in ("pip", "chick") else [MW, MP][k % 2])

def src_pt(th):
    if th == "chick": return (470, TABLE_Y - 60)
    if th == "you": return (450, TABLE_Y - 210)
    return (445 if th == "bunny" else 470, TABLE_Y - 190)

def mug_items(th, t, base, s, cx, extra_dy=None):
    items = []
    cts = count_times(th)
    for k, st in enumerate(cts):
        lt = land_t(st)
        if t < lt: continue
        dx, dy = SPOTS[th][k]
        if extra_dy: dx, dy = extra_dy(k, dx, dy)
        q = (t - lt) / 0.3
        sy = 1 - 0.3 * math.sin(math.pi * q) if q < 1 else 1.0
        items.append((dx, dy, MR[th], mcol(th, k), 0, sy))
    return items

def flights(img, t, th, cx, base, s):
    for k, st in enumerate(count_times(th)):
        t0, lt = st - 0.34, land_t(st)
        if not (t0 <= t < lt): continue
        p = (t - t0) / (lt - t0)
        sx, sy0 = src_pt(th)
        dx, dy = SPOTS[th][k]
        r = MR[th]
        tx, ty = cx + dx * s, surf_y(cx, base, s, r, dy)
        x = sx + (tx - sx) * p
        y = sy0 + (ty - sy0) * p - 260 * 4 * p * (1 - p)
        draw_marsh(img, x, y, r, mcol(th, k), 360 * p * (1 if k % 2 else -1))

def count_fx(img, t, th, cx, base, s, num_y=620, nums=True):
    ry0 = rim_y(base, s)
    for k, st in enumerate(count_times(th)):
        splash(img, t, land_t(st), cx + SPOTS[th][k][0] * s, ry0, COCOA, 0.4, 7, k + 3, 0.9 * s + 0.2)
        if nums: burst(img, t, st, str(k + 1), cx + 20, num_y, NUMC[k], 0.85, 170)

def pip_counting(t, th):
    cts = count_times(th)
    if cts[0] - 0.4 <= t < land_t(cts[-1]) + 0.1:
        return 60, False, 18 * pulse(t, cts, 0.35), -5
    if done_t(th) <= t < verse_e(th):
        return 150 if pulse(t, [done_t(th)], 0.6) > 0 else 120, True, 34 * pulse(t, [done_t(th)], 0.5), 0
    return None, False, 0, 0

# ---------------------------------------------------------------- verse scenes
def scene_pip(img, t):
    th = "pip"; cx, s, deco = MUG[th]; base = TABLE_Y + 4
    tw, tc = wt1(th, 0, "warm"), we1(th, 0, "cup")
    level = 0.08 + 0.92 * smooth(prog(t, tw, tc - tw))
    st1 = word_times(th, 1, "stir")
    c = smooth(prog(t, st1[0], line_e(th, 1) - st1[0]))
    liq = liq_col(c)
    paste_mug(img, cx, base, s, MUGCOL[th], liq, level, deco)
    ry0 = rim_y(base, s)
    sw_amt = window_amt(t, wt1(th, 0, "swirling"), line_e(th, 1) + 0.2)
    swirl_lines(img, cx, ry0 + 4, s, t, sw_amt, liq)
    steam(img, cx, ry0 - 10, t, s, 0, smooth(prog(t, tc, 0.8)))
    # bag
    bt = wt1(th, 2, "marshmallows")
    q = pop_in(t, bt, 0.4)
    if q > 0.01: paste_bag(img, 470, TABLE_Y + 6, MW, 0.95 * min(1.08, q), -6 * pulse(t, count_times(th), 0.3))
    mug_items_ = mug_items(th, t, base, s, cx)
    if t >= wt1(th, 3, "plop"):
        qq = prog(t, wt1(th, 3, "plop"), 0.5)
        mug_items_ = [(dx, dy - 22 * math.sin(math.pi * qq) * (1 - qq), r, col, rot, sy) for dx, dy, r, col, rot, sy in mug_items_]
    sft = wt1(th, 3, "soft")
    if sft <= t < sft + 0.6:
        qq = (t - sft) / 0.6
        mug_items_ = [(dx, dy, r, col, rot, 1 - 0.28 * math.sin(math.pi * qq * 2) * (1 - qq)) for dx, dy, r, col, rot, sy in mug_items_]
    mug_marsh(img, cx, base, s, mug_items_)
    # jug pour
    jt0, jt1 = line_t(th, 0) - 0.3, tc + 0.5
    if jt0 <= t < jt1 + 0.5:
        ang = 52 * smooth(prog(t, tw - 0.35, 0.35)) * (1 - smooth(prog(t, tc, 0.4)))
        slide = 300 * (1 - smooth(prog(t, jt0, 0.35))) + 340 * smooth(prog(t, jt1, 0.45))
        jx, jy = 905 + slide, 760
        if tw - 0.05 <= t < tc:
            spx, spy = jug_spout(jx, jy, ang)
            d = ImageDraw.Draw(img)
            wob = 4 * math.sin(t * 30)
            d.line([(spx, spy), (spx - 20 + wob, (spy + ry0) / 2), (cx + 40, ry0)], fill=MILK, width=22, joint="curve")
        paste_c(img, jug_img(), jx, jy, ang)
    # spoon
    sp0, sp1 = st1[0] - 0.15, line_e(th, 1) + 0.25
    if sp0 <= t < sp1:
        a = (t - sp0) * 9
        spoon(img, cx + 55 * math.cos(a), ry0 + 2 + 10 * math.sin(a), -40)
    flights(img, t, th, cx, base, s)
    count_fx(img, t, th, cx, base, s)
    splash(img, t, wt1(th, 3, "plop"), cx, ry0, COCOA, 0.45, 9, 41, 1.2)
    # Pip
    flip, joy, lift, lean = pip_counting(t, th)
    if sp0 <= t < sp1 or (tw <= t < tc): flip, lean = 60, -4
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)
    burst(img, t, wt1(th, 0, "milk"), "WARM MILK!", 640, 560, (150, 205, 255), 0.9, 80)
    for k, st in enumerate(st1): burst(img, t, st, "STIR!", [560, 800][k], 600, (225, 160, 120), 0.7, 84)
    burst(img, t, wt1(th, 1, "cocoa"), "COCOA!", 700, 520, (225, 160, 120), 0.7, 80)
    burst(img, t, bt, "MARSHMALLOWS!", 560, 560, (255, 170, 200), 0.9, 80)
    burst(img, t, wt1(th, 3, "plop"), "PLOP!", 760, 600, (255, 190, 80), 0.7, 96)
    burst(img, t, sft, "SO SOFT!", 640, 560, WHITE, 0.8, 84)
    twinkles(img, t, wt1(th, 3, "see"), (520, 760, 880, 1000), 10, 1.2, 33)
    draw_label(img, t, th)

def counter_front_bunny(img):
    d = ImageDraw.Draw(img)
    d.rectangle([400, TABLE_Y, W, TABLE_Y + 34], fill=(120, 75, 50))
    d.rectangle([420, TABLE_Y + 34, W, TABLE_Y + 210], fill=(70, 170, 160))
    for k, x in enumerate(range(420, W, 60)):
        d.rectangle([x, TABLE_Y + 34, x + 30, TABLE_Y + 210], fill=(250, 245, 235))
    d.rectangle([420, TABLE_Y + 34, W, TABLE_Y + 60], fill=(70, 170, 160))
    for x in (500, 960):
        d.ellipse([x - 40, TABLE_Y + 170, x + 40, TABLE_Y + 250], fill=(60, 60, 70)); d.ellipse([x - 16, TABLE_Y + 194, x + 16, TABLE_Y + 226], fill=(200, 200, 210))

def scene_bunny(img, t):
    th = "bunny"; cx, s0, deco = MUG[th]; base = TABLE_Y + 4
    cts = count_times(th)
    hop = 26 * pulse(t, cts + word_times(th, 3, "bobbing"), 0.4)
    arms = "up" if t >= done_t(th) and pulse(t, [done_t(th)], 0.9) > 0 else ("up" if pulse(t, cts, 0.4) > 0 else "down")
    draw_bunny(img, t, 935, 1150, 0.95, arms, hop)
    counter_front_bunny(img)
    mt = wt1(th, 0, "mug")
    q = pop_in(t, mt, 0.4)
    if q > 0.01:
        sc = min(1.08, q) * (1 + 0.12 * pulse(t, [wt1(th, 0, "big")], 0.45))
        s = paste_mug(img, cx, base, s0, MUGCOL[th], COCOA, 1.0, deco, sc)
        ry0 = rim_y(base, s)
        steam(img, cx, ry0 - 10, t, s, 0, smooth(prog(t, mt + 0.3, 0.6)))
        fl, bb = wt1(th, 2, "float"), word_times(th, 3, "bobbing")
        def bob(k, dx, dy):
            amp = 3 * (t >= fl) + 7 * (t >= bb[0])
            return dx, dy + amp * math.sin(t * 7 + k * 2.1)
        mug_marsh(img, cx, base, s, mug_items(th, t, base, s, cx, bob))
        flights(img, t, th, cx, base, s)
        count_fx(img, t, th, cx, base, s, 500)
        splash(img, t, wt1(th, 3, "plip"), cx - 50 * s, ry0, COCOA, 0.4, 6, 51, 1.0)
        splash(img, t, wt1(th, 3, "plop"), cx + 50 * s, ry0, COCOA, 0.45, 8, 52, 1.2)
    bt = wt1(th, 1, "marshmallows")
    qb = pop_in(t, bt, 0.4)
    if qb > 0.01: paste_bag(img, 445, TABLE_Y + 6, MP, 0.9 * min(1.08, qb), -6 * pulse(t, cts, 0.3))
    flip, joy, lift, lean = pip_counting(t, th)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)
    burst(img, t, wt1(th, 0, "big"), "BIG!", 640, 600, WHITE, 0.7, 90)
    burst(img, t, wt1(th, 0, "blue"), "BLUE!", 760, 560, (130, 190, 255), 0.8, 90)
    burst(img, t, wt1(th, 1, "pink"), "PINK!", 470, 640, (255, 160, 200), 0.8, 90)
    burst(img, t, wt1(th, 2, "float"), "FLOAT!", 700, 560, WHITE, 0.8, 84)
    burst(img, t, wt1(th, 3, "plip"), "PLIP!", 520, 600, (255, 190, 80), 0.6, 90)
    burst(img, t, wt1(th, 3, "plop"), "PLOP!", 800, 600, (255, 190, 80), 0.7, 96)
    twinkles(img, t, wt1(th, 0, "blue"), (480, 760, 860, 1000), 8, 1.0, 44)
    draw_label(img, t, th)

def scene_chick(img, t):
    th = "chick"; cx, s0, deco = MUG[th]; base = TABLE_Y + 4
    cts = count_times(th)
    mt = wt1(th, 0, "mug")
    q = pop_in(t, mt, 0.4)
    if q > 0.01:
        sc = min(1.08, q) * (1 - 0.15 * pulse(t, [wt1(th, 0, "small")], 0.45))
        wob = 8 * pulse(t, [wt1(th, 0, "round")], 0.5) * math.sin(t * 30)
        s = paste_mug(img, cx + wob, base, s0, MUGCOL[th], COCOA, 1.0, deco, sc)
        ry0 = rim_y(base, s)
        steam(img, cx, ry0 - 6, t, s, 0, smooth(prog(t, mt + 0.3, 0.6)))
        rt = wt1(th, 3, "pillows")
        rowp = smooth(prog(t, rt, 0.7))
        ROW = [(-54, 0), (-18, 0), (18, 0), (54, 0)]
        def lineup(k, dx, dy):
            return dx + (ROW[k][0] - dx) * rowp, dy + (ROW[k][1] - dy) * rowp
        mug_marsh(img, cx, base, s, mug_items(th, t, base, s, cx, lineup))
        flights(img, t, th, cx, base, s)
        count_fx(img, t, th, cx, base, s)
        if t >= wt1(th, 3, "row"):
            glow(img, cx, ry0 - 20, 150 * s + 60, (255, 250, 210), 70 * window_amt(t, wt1(th, 3, "row"), verse_e(th) - 0.3), 5)
    dt = wt1(th, 1, "tiny")
    qd = pop_in(t, dt, 0.4)
    if qd > 0.01: dish(img, 470, TABLE_Y + 6, 4 - landed(th, t) if t >= dt else 0, min(1.08, qd))
    hop = 22 * pulse(t, cts, 0.4) + 30 * pulse(t, [done_t(th)], 0.5)
    draw_chick(img, t, 905, TABLE_Y + 4, 0.8, pulse(t, cts, 0.4) > 0 or t >= done_t(th), hop)
    flip, joy, lift, lean = pip_counting(t, th)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)
    burst(img, t, wt1(th, 0, "small"), "SMALL!", 680, 640, (255, 225, 90), 0.7, 90)
    burst(img, t, wt1(th, 0, "round"), "ROUND!", 820, 600, WHITE, 0.7, 84)
    burst(img, t, wt1(th, 1, "tiny"), "TINY!", 470, 680, WHITE, 0.8, 90)
    burst(img, t, wt1(th, 3, "row"), "IN A ROW!", 680, 600, (255, 235, 110), 0.9, 90)
    twinkles(img, t, wt1(th, 3, "row"), (540, 760, 820, 1000), 10, 1.4, 55)
    draw_label(img, t, th)

def scene_you(img, t):
    th = "you"; cx0, s0, deco = MUG[th]; base = TABLE_Y + 4
    cts = count_times(th)
    ht = wt1(th, 0, "here's")
    slide = 520 * (1 - smooth(prog(t, ht - 0.2, 0.55)))
    sip_t = wt1(th, 3, "sip")
    lift = 40 * pulse(t, [sip_t], 0.8)
    cx = cx0 + slide
    s = paste_mug(img, cx, base - lift, s0, MUGCOL[th], COCOA, 1.0, deco, 1 + 0.06 * pulse(t, [wt1(th, 0, "mug")], 0.4))
    b2 = base - lift
    ry0 = rim_y(b2, s)
    bl = word_times(th, 3, "blow")
    blow = max(pulse(t, bl, 0.7), 0)
    cool = smooth(prog(t, wt1(th, 3, "cool"), 0.6))
    steam(img, cx, ry0 - 10, t, s, blow, 1.0 - 0.6 * cool)
    mug_marsh(img, cx, b2, s, mug_items(th, t, b2, s, cx))
    flights(img, t, th, cx, b2, s)
    count_fx(img, t, th, cx, b2, s, nums=False)
    jt = line_t(th, 1)
    qj = pop_in(t, jt, 0.4)
    if qj > 0.01: jar(img, 450, TABLE_Y + 6, 5 - landed(th, t), min(1.08, qj))
    # count track 1..5
    ft = wt1(th, 1, "five")
    if t >= ft - 0.1:
        d = ImageDraw.Draw(img)
        for k in range(5):
            qk = pop_in(t, ft + k * 0.06, 0.3)
            if qk <= 0.01: continue
            x = 400 + k * 110; y = 560; r = 42 * min(1.1, qk) * (1 + 0.35 * pulse(t, [cts[k]], 0.45))
            lit = t >= cts[k]
            d.ellipse([x - r, y - r, x + r, y + r], fill=NUMC[k] if lit else (255, 255, 255), outline=DEEP, width=5)
            outlined(d, (x, y + 2), str(k + 1), font(int(52 * min(1.1, qk)), True), WHITE if lit else (190, 190, 205), stroke=DEEP, sw=4 if lit else 0, anchor="mm")
    flip, joy, liftp, lean = pip_counting(t, th)
    hr = wt1(th, 2, "hooray")
    if hr <= t < hr + 0.7: flip, joy, liftp = 150, True, 40 * pulse(t, [hr], 0.6)
    mouth = None
    if pulse(t, bl, 0.5) > 0: flip, lean, mouth = 60, -8, True
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=liftp, lean=lean, mouth=mouth)
    for st in bl: wind_lines(img, t, st, PX + 70, PG - 300, cx - 100, ry0 - 60)
    if t >= hr: confetti(img, t, hr, 1.8, 30, 17)
    hearts_up(img, t, wt1(th, 0, "friend"), cx, ry0 - 40, 1.3, 6, 61)
    hearts_up(img, t, sip_t, cx, ry0 - 60, 1.3, 5, 62)
    for k, st in enumerate(bl): burst(img, t, st, "BLOW!", [620, 780][k], 640 - k * 40, (150, 220, 255), 0.6, 90)
    burst(img, t, sip_t, "SIP!", 720, 600, (225, 160, 120), 0.8, 100)
    burst(img, t, hr, "HOORAY!", 640, 760, YEL, 0.8, 100)
    burst(img, t, wt1(th, 0, "you"), "FOR YOU!", 700, 700, (255, 150, 200), 0.9, 90)
    draw_label(img, t, th)

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    # floating marshmallows drifting in the dusk sky
    for k in range(7):
        x = (k * 163 + t * 40 * (1 + k % 3)) % 1180 - 50
        y = 640 + 90 * math.sin(t * 1.3 + k * 1.7) + (k % 2) * 120
        draw_marsh(img, x, y, 22 + 6 * (k % 3), [MW, MP][k % 2], 20 * math.sin(t + k), face=False)
    d = ImageDraw.Draw(img)
    d.rectangle([380, TABLE_Y, W, TABLE_Y + 34], fill=(150, 95, 55)); d.rectangle([400, TABLE_Y + 34, W, TABLE_Y + 50], fill=(120, 75, 45))
    cx, base, s = 700, TABLE_Y + 4, 1.1
    qm = pop_in(t, 0.2, 0.5)
    if qm > 0.01:
        s2 = paste_mug(img, cx, base, s, MUGCOL["pip"], COCOA, 1.0, "dots", min(1.08, qm))
        ry0 = rim_y(base, s2)
        steam(img, cx, ry0 - 10, t, s2, 0, smooth(prog(t, 0.5, 0.6)))
        spots = [(-66, 2), (-30, -5), (6, 4), (40, -4), (72, 2)]
        items = []
        for k, st in enumerate(TITLE_T):
            if t >= st + 0.05:
                q = (t - st - 0.05) / 0.3
                items.append((spots[k][0], spots[k][1], 24, [MW, MP][k % 2], 0, 1 - 0.3 * math.sin(math.pi * q) if q < 1 else 1))
            elif t >= st - 0.35:
                p = (t - st + 0.35) / 0.4
                draw_marsh(img, cx + spots[k][0] * s2, 420 + (surf_y(cx, base, s2, 24, spots[k][1]) - 420) * p * p, 24, [MW, MP][k % 2], 300 * p)
        mug_marsh(img, cx, base, s2, items)
        for k, st in enumerate(TITLE_T): splash(img, t, st + 0.05, cx + spots[k][0] * s2, ry0, COCOA, 0.35, 5, k + 70, 1.0)
    d = ImageDraw.Draw(img)
    outlined(d, (540, 190), "HOT COCOA", fit_font(d, "HOT COCOA", int(160 * sc), 1000), (235, 175, 130), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 345), "COUNTING!", fit_font(d, "COUNTING!", int(160 * sc), 1010), (255, 170, 205), stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 470), "count marshmallows with Pip", fit_font(d, "count marshmallows with Pip", 58, 920), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    flip = 120 if t >= TITLE_T[1] else None
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=t >= TITLE_T[4], lift=30 * pulse(t, [TITLE_T[4]], 0.45))
    twinkles(img, t, TITLE_T[4], (420, 640, 980, 1000), 12, 1.6, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lambda w: COLW.get(_key(w), YEL))

def scene_outro(img, t):
    global CONF_COLS
    end_t = 20 * BAR
    oh = outro_hits()
    d = ImageDraw.Draw(img)
    hp = 30 * pulse(t, [oh["warm"], oh["cheers"], oh["smile"]], 0.45)
    fin = t >= oh["cheers"]
    draw_bunny(img, t, 560, 1215, 0.85, "up" if fin else "hold", hp)
    draw_chick(img, t, 850, 1220, 0.8, fin, hp)
    draw_pip(img, t, 250, 1215, 0.86, flip_override=150 if fin and t < end_t + 2 else (120 if t >= end_t else 60), joy=fin,
             lift=hp)
    # three mugs: held in front, raised for "Cheers!", clink in the middle
    home = [(355, 1060), (655, 1150), (755, 1205)]
    meet = [(445, 760), (540, 740), (635, 760)]
    up = smooth(prog(t, oh["cheers"] - 0.2, 0.45)) * (1 - smooth(prog(t, oh["wide"] + 0.4, 0.5)))
    ck = oh["clink"]
    tap = 18 * pulse(t, [ck + 0.15], 0.3)
    cols = [(MUGCOL["pip"], "dots"), (MUGCOL["bunny"], "stripes"), (MUGCOL["chick"], "band")]
    for k in range(3):
        x = home[k][0] + (meet[k][0] - home[k][0]) * up + (tap if k == 0 else (-tap if k == 2 else 0))
        y = home[k][1] + (meet[k][1] - home[k][1]) * up
        s = paste_mug(img, x, y, 0.36, cols[k][0], COCOA, 1.0, cols[k][1])
        mug_marsh(img, x, y, s, [(-30, 0, 10, MW, 0, 1), (28, -2, 10, MP, 0, 1)])
        steam(img, x, rim_y(y, s) - 5, t + k, s * 1.2, 0, 0.7)
    if t >= ck + 0.15:
        q = prog(t, ck + 0.15, 0.6)
        if q < 1:
            dd = ImageDraw.Draw(img)
            for j in range(8):
                a = j * math.pi / 4
                r0, r1 = 40 + 90 * q, 70 + 120 * q
                dd.line([(540 + r0 * math.cos(a), 650 + r0 * math.sin(a)), (540 + r1 * math.cos(a), 650 + r1 * math.sin(a))], fill=(255, 240, 150), width=10)
    d = ImageDraw.Draw(img)
    CONF_COLS = [PINK, (255, 250, 245), YEL, (225, 160, 120), PIPC, (255, 190, 212)]
    confetti(img, t, oh["cheers"], 2.6, 42, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    burst(img, t, ck, "CLINK!", 540, 560, (150, 220, 255), 0.8, 100)
    hearts_up(img, t, oh["cosy"], 540, 1000, 1.4, 6, 131, (255, 150, 190))
    twinkles(img, t, oh["wide"], (300, 600, 800, 900), 12, 1.4, 121)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 130), "COSY COCOA!", fit_font(d, "COSY COCOA!", int(116 * (0.6 + 0.4 * q)), 1000), (235, 175, 130), stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 250), "Great counting!", fit_font(d, "Great counting!", int(76 * (0.6 + 0.4 * q)), 960), (150, 215, 255), stroke=DEEP, sw=9, anchor="mm")
        outlined(d, (540, 345), "2 · 3 · 4 · 5 marshmallows", fit_font(d, "2 · 3 · 4 · 5 marshmallows", 50, 980), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"pip": scene_pip, "bunny": scene_bunny, "chick": scene_chick, "you": scene_you}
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
