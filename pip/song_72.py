"""Sing with Pip #72 — "Reindeer Crunch! Count with Pip!" — original COUNTING song for Christmas Eve week (22-25 Dec):
counting DOWN / one less / ZERO. Pip plants four big carrots in the snow; each verse a new reindeer friend comes and
munches one (3 bites on "Munch, munch, munch"), then we count what is left:
V1 FOUR -> 3 (sunset pines): a reindeer in a red scarf swooshes down out of the sky, lands with a snow puff,
V2 THREE -> 2 (violet dusk, birch wood + cabin): a cream reindeer in a teal scarf tiptoes in slowly (TIP! TOE!),
V3 TWO -> 1 (moonlit mountains): Big Joe stomps in (the ground shakes), dark brown, blue scarf,
V4 ONE -> 0 (starry sky + aurora): little Bo the fawn peeks out from behind a snow mound -> NONE LEFT = big ZERO.
Friends who have eaten stay on the hill behind. NEW CARROTS LEFT strip (4 carrots, one is crossed out per verse + numeral).
Outro: the four reindeer fly past the moon while Pip, Bunny and Chicky wave.
Original rhyme (lines 1+2 always rhyme on "snow"), original tune (A mixolydian, 72 BPM "reindeer trot folk": KS guitar
boom-chick, jaw harp, bowed drone, sleigh bells on the off-beats, tin-whistle answer licks; V2 pizzicato tiptoe,
V3 low tuba + big stomps, V4 music box, no drums until "zero"). Chords per line A-G | D-A | F#m-D | E-A.
Intro hook (first second): a reindeer takes a giant CRUNCH out of a big carrot. Pip's sprite is identical to video #1.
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
RED = (232, 52, 60)
BLUE = (70, 140, 240)
GREEN = (40, 165, 85)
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
BROWN = (150, 96, 58)
TEAL = (52, 186, 196)
CARR = (255, 138, 36)
THEMES = ["four", "three", "two", "one"]
TCOL = {"four": (255, 120, 60), "three": (190, 130, 250), "two": (120, 195, 255), "one": (90, 225, 170)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (A mixolydian; line chords A-G | D-A | F#m-D | E-A)
M1 = ["E5", "A5", "C#5", "E5", "D5", "B4", "G4"]
M2 = ["F#5", "D5", "F#5", "A5", "E5", "C#5", "A4"]
M3 = ["A5", "F#5", "C#5", "D5", "F#5", "A5", "F#5"]
M4 = ["E5", "G#5", "B5", "G#5", "E5", "C#5", "A4"]
MO1 = ["D5", "F#5", "A5", "B5", "G5", "B5", "D6"]
MO2 = ["C#5", "E5", "A5", "E5", "B4", "C#5", "A4"]
VERSES = [
    ("four", ["Four big car-rots in the snow,", "Swoosh! A rein-deer says hel-lo!", "Munch, munch, munch, what do we see?", "Count what's left now: one, two, three!"]),
    ("three", ["Three big car-rots in the snow,", "Tip-toe, tip-toe, nice and slow,", "Munch, munch, munch! She likes them too!", "Count what's left now: just one, two!"]),
    ("two", ["Two big car-rots in the snow,", "Stomp, stomp, stomp! Here comes big Joe!", "Munch, munch, munch! That's so much fun!", "Count what's left now: on-ly one!"]),
    ("one", ["One big car-rot in the snow,", "Peek~a~boo! It's lit-tle Bo!", "Munch, munch, munch, and now we know:", "None are left now! That's ze-ro!"]),
]
OUTRO = ["Thank you, Pip! They fly up high,", "Mer-ry Christ-mas! Wave good-bye!"]
TITLE_WORDS = ["Reindeer", "Crunch!", "Count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("four", 2, 6), ("three", 6, 10), ("two", 10, 14), ("one", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
def onsets():
    return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)

def line_of(th, role):
    return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def wie(th, role, i): return line_of(th, role)["we"][i]
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# key moments
def munch_times(th): return [wi(th, 2, i) for i in (0, 1, 2)]
def eaten_t(th): return munch_times(th)[2] + 0.3
def count_times(th):
    return [wi(th, 3, i) for i in {"four": (4, 5, 6), "three": (5, 6), "two": (5,), "one": (5,)}[th]]
def stomp_times(): return [wi("two", 1, i) for i in (0, 1, 2)]
def tip_times():
    a, b = wi("three", 1, 0), wi("three", 1, 1); ea, eb = wie("three", 1, 0), wie("three", 1, 1)
    return [a, (a + ea) / 2, b, (b + eb) / 2]
def swoosh_t(): return wi("four", 1, 0)
def peek_t(): return wi("one", 1, 0)
def intro_bites(): return [0.08, 0.38, 0.66]
def outro_t(): return 18 * BAR

def sfx_events():
    ev = [(st, ("crunch", k)) for k, st in enumerate(intro_bites())]
    ev.append((TITLE_T[1], ("crunch", 5)))
    for k, th in enumerate(THEMES):
        ev.append((verse_t(th) + 0.02, ("whoosh", k)))
        ev.append((line_t(th, 0), ("ding", k)))
        for j, st in enumerate(munch_times(th)): ev.append((st, ("crunch", j + k)))
        ev.append((eaten_t(th), ("pop", k)))
        if th != "one":
            for j, st in enumerate(count_times(th)): ev.append((st, ("ping", j)))
    for j in range(4): ev.append((verse_t("four") + 0.1 + 0.16 * j, ("plant", j)))
    ev.append((swoosh_t() - 0.1, ("fly", 0))); ev.append((swoosh_t() + 1.15, ("land", 0)))
    for j, st in enumerate(tip_times()): ev.append((st, ("tip", j)))
    for j, st in enumerate(stomp_times()): ev.append((st, ("stomp", j)))
    ev.append((peek_t(), ("peek", 0)))
    ev.append((count_times("one")[0], ("tada", 0)))
    ev.append((wi("outro", 0, 3), ("fly", 1)))
    ev.append((wi("outro", 1, 0), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def bar_theme(b): return THEMES[(b - 2) // 4] if 2 <= b < 18 else None

def make_music(n, with_lead=True):
    out = np.zeros(n)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def nz(d, k=2, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def ks(m, d=0.6, bright=0.6, decay=0.996):
        f = midi_f(m); p = max(2, int(SR / f)); nn = int(d * SR)
        x = np.random.default_rng(m).uniform(-1, 1, p + 1)
        x = bright * x + (1 - bright) * np.convolve(x, np.ones(5) / 5, "same")
        y = np.zeros(nn + p + 1); y[:p + 1] = x
        for i in range(p + 1, nn + p + 1, p):
            j = min(i + p, nn + p + 1)
            y[i:j] = decay * 0.5 * (y[i - p:j - p] + y[i - p - 1:j - p - 1])
        y = y[p + 1:]
        return y * np.clip((d - T(d)[:len(y)]) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def drone(m, d):      # bowed fiddle-ish drone: soft saw stack + slow bow swell
        t = T(d); f = midi_f(m) * (1 + 0.003 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 9))
        return y * np.minimum(1, t / 0.18) * np.clip((d - t) / 0.2, 0, 1)
    @functools.lru_cache(None)
    def jawharp(m, d=0.34, up=True):      # buzzing root with a sweeping overtone
        t = T(d); f = midi_f(m); y = np.zeros(len(t))
        c = 500 + 1300 * (t / d if up else 1 - t / d)
        for k in range(1, 26): y += np.sin(2 * np.pi * f * k * t) * np.exp(-((f * k - c) / 260) ** 2) + (0.25 / k) * np.sin(2 * np.pi * f * k * t)
        return y * np.exp(-t * 5) * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.05, 0, 1) * 0.6
    @functools.lru_cache(None)
    def whistle(m, d=0.3):        # tin whistle
        t = T(d); f = midi_f(m) * (1 - 0.04 * np.exp(-t * 40) + 0.005 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.12))
        ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)) * np.minimum(1, t / 0.015) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def mbox(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9)) * np.exp(-t * 4) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def tuba(m, d=0.5):
        t = T(d); f = midi_f(m); y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.7 for k in range(1, 7))
        return y * np.minimum(1, t / 0.03) * np.exp(-t * 2) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def bells(k=0, d=0.2):
        t = T(d); r = np.random.default_rng(80 + k)
        y = sum(np.sin(2 * np.pi * r.uniform(4600, 8400) * t + r.uniform(0, 6)) * np.exp(-t * r.uniform(16, 28)) for _ in range(6))
        return (y * 0.35 + nz(d, 2, 90 + k) * 0.2) * np.minimum(1, t / 0.004) * np.exp(-t * 9)
    def kick(f0=60, d=0.3):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 + f0 * 1.3 * np.exp(-t * 28)) / SR) * np.exp(-t * 11)
    @functools.lru_cache(None)
    def clap(k=0):
        t = T(0.15); return sum(nz(0.15, 3, 30 + k + j) * np.exp(-np.maximum(0, t - j * 0.011) * 60) * (t >= j * 0.011) for j in range(3)) * 0.5
    def slide(d, f0, f1):
        t = T(d); f = f0 + (f1 - f0) * (t / d)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def whoosh(d=0.7, seed=3):
        t = T(d); x = np.random.default_rng(seed).standard_normal(len(t))
        return np.convolve(x, np.ones(12) / 12, "same") * np.sin(np.pi * t / d) ** 2 * 2
    def crunch(k):      # crisp carrot bite: a few random crackles over a dull snap
        d = 0.26; t = T(d); r = np.random.default_rng(200 + k); y = np.zeros(len(t))
        for j in range(9):
            t0 = 0 if j == 0 else r.uniform(0.01, 0.17)
            y += nz(d, 3, 300 + 10 * k + j) * np.exp(-np.maximum(0, t - t0) * r.uniform(90, 200)) * (t >= t0) * r.uniform(0.4, 1)
        return y * 0.7 + 0.5 * np.sin(2 * np.pi * 260 * t) * np.exp(-t * 45)
    def tada(st):
        for j, m in enumerate(("A4", "C#5", "E5", "A5", "C#6")): add(mbox(N[m], 1.3), st + j * 0.06, 0.06)
        for j in range(6): add(bells(j), st + j * 0.07, 0.05)
        t = T(1.2); add(nz(1.2, 2, 9) * np.exp(-t * 3.5), st, 0.015)

    CH = {"A": (57, 61, 64), "G": (55, 59, 62), "D": (57, 62, 66), "F#m": (54, 57, 61), "E": (56, 59, 64)}
    ROOT = {"A": 45, "G": 43, "D": 38, "F#m": 42, "E": 40}
    bars = [["A"], ["G", "E"]] + [["A", "G"], ["D", "A"], ["F#m", "D"], ["E", "A"]] * 4 + [["D", "G"], ["A", "E"], ["A"]]
    z0 = count_times("one")[0]
    for b, chs in enumerate(bars):
        t0 = b * BAR; th = bar_theme(b); role = (b - 2) % 4 if th else None
        if b == 20:
            for j, m in enumerate((45, 52, 57, 61, 64, 69, 73)): add(ks(m, 2.6, 0.6, 0.998), t0 + j * 0.045, 0.09)
            add(kick(55, 0.5), t0, 0.2); add(drone(45, 2.8), t0, 0.03)
            for j, m in enumerate(("A5", "C#6", "E6", "A6")): add(mbox(N[m], 1.2), t0 + 0.3 + j * 0.14, 0.04)
            continue
        half = BAR / len(chs); nb = 4 // len(chs); quiet = th == "one"
        for ci, ch in enumerate(chs):
            c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]
            add(drone(r + 12, half), c0, 0.022); add(drone(r + 19, half), c0, 0.013)
            for k in range(nb):
                st = c0 + k * Q; m = r if k % 2 == 0 else r + 7
                if th == "two": add(tuba(m, Q * 0.85), st, 0.13)
                else: add(ks(m, Q * 1.2, 0.35), st, 0.26 if not quiet else 0.16)
                if quiet:
                    for j in range(4): add(mbox((cv[j % 3] + 24) if j % 2 else cv[0] + 24 + (12 if j == 2 else 0), 0.7), st + j * Q / 4, 0.022)
                elif th == "three":        # tiptoe pizzicato
                    for j in (0, 1): add(ks(cv[(k * 2 + j) % 3] + 12, 0.18, 0.4, 0.985), st + j * Q / 2, 0.10)
                else:
                    for off, g in ((0.5, 0.055), (0.75, 0.03)):
                        for j, mm in enumerate(cv): add(ks(mm, 0.3, 0.7, 0.992), st + off * Q + j * 0.008, g)
                if th in ("four", "two", None):
                    add(jawharp(r + 12, 0.32, k % 2 == 0), st, 0.05); add(jawharp(r + 12, 0.18, True), st + 0.75 * Q, 0.03)
        for k in range(4):
            if not quiet or t0 + k * Q >= z0:
                if th != "three": add(kick(62 if k % 2 == 0 else 78, 0.25), t0 + k * Q, 0.17 if k % 2 == 0 else 0.07)
                if b >= 18 or th == "two": add(clap(k), t0 + k * Q, 0.05 if k % 2 else 0)
            for off in (0, 0.5): add(bells(k + b), t0 + (k + off) * Q, (0.05 if off else 0.028) * (0.5 if th == "three" else 1))
        if role in (1, 3) or b in (18, 19):
            cv = CH[chs[-1]]
            seq = [cv[2], cv[1], cv[2], cv[0] + 12] if role == 1 else [cv[0] + 12, cv[2], cv[1], cv[0]]
            for j, m in enumerate(seq):
                add(mbox(m + 24, 0.6) if quiet else whistle(m + 24 - (12 if th == "two" else 0), Q / 4 * 0.95), t0 + 3 * Q + j * Q / 4, 0.04)
    for k, m in enumerate(("A4", "C#5", "E5", "G5", "A5")): add(whistle(N[m] + 12, 0.22), TITLE_T[k] + 0.02, 0.03)
    for st, (kind, a) in sfx_events():
        if kind == "crunch": add(crunch(a), st, 0.17)
        elif kind == "whoosh": add(whoosh(0.6, 3 + a), st, 0.05)
        elif kind == "fly":
            add(whoosh(1.1, 21), st, 0.10); add(slide(0.9, 1500, 600) if a == 0 else slide(1.0, 500, 1500), st, 0.012)
            for j in range(9): add(bells(j), st + j * 0.12, 0.06)
        elif kind == "land": add(kick(60), st, 0.18); add(whoosh(0.4, 8), st, 0.08)
        elif kind == "plant": add(kick(130, 0.15), st, 0.10); add(ks(N["A4"] + [0, 4, 7, 12][a], 0.3), st, 0.10)
        elif kind == "tip": add(ks(N["E5"] + (5 if a % 2 else 0), 0.2, 0.5, 0.98), st, 0.14)
        elif kind == "stomp": add(kick(42, 0.5), st, 0.42); add(whoosh(0.25, 40 + a), st, 0.08)
        elif kind == "peek": add(slide(0.3, 500, 1200), st, 0.03); add(mbox(N["E6"], 0.6), st + 0.25, 0.05)
        elif kind == "pop": add(slide(0.12, 400, 1300), st, 0.03)
        elif kind == "ding": add(mbox(N["A5"], 0.7), st, 0.05)
        elif kind == "ping": add(mbox(N["A5"] + [0, 4, 7][a], 0.7), st, 0.07)
        elif kind == "tada": tada(st)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]): add(whistle(N[m], 0.35), L["syl"][k], 0.10)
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

@functools.lru_cache(maxsize=256)
def _glow_spr(r, col, a):
    r = max(4, r); n = 2 * r
    yy, xx = np.mgrid[0:n, 0:n]
    dd = np.sqrt((xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2) / r
    al = (np.clip(1 - dd, 0, 1) ** 1.8 * a).astype(np.uint8)
    arr = np.zeros((n, n, 4), np.uint8); arr[..., 0], arr[..., 1], arr[..., 2] = col; arr[..., 3] = al
    return Image.fromarray(arr, "RGBA")

def glows(img, items):
    """items: list of (x, y, r, col, a) -> soft radial glows."""
    for x, y, r, col, a in items:
        if a <= 2: continue
        spr = _glow_spr(int(r), tuple(int(c) for c in col[:3]), int(min(255, a * 1.4)))
        comp(img, spr, x - spr.width / 2, y - spr.height / 2)



# ---------------------------------------------------------------- reindeer (design from #43, new colours + scarves)
ANT, ANT_D = (222, 190, 136), (180, 150, 102)
EYE_GOLD, EYE_BLUE = (226, 170, 40), (70, 150, 235)
RSW, RSH, RGR = 560, 580, 570
HOOF = (70, 54, 60)
PALS = [((176, 118, 76), (146, 94, 60), (232, 206, 176), (240, 220, 196), RED), ((214, 178, 140), (182, 146, 110), (248, 234, 214), (252, 240, 224), TEAL),
        ((122, 82, 66), (98, 64, 52), (206, 180, 160), (222, 198, 178), BLUE), ((200, 138, 84), (170, 112, 66), (250, 230, 200), (252, 236, 214), PINK)]
def rd_head(hd):
    return 385 + 60 * hd, 190 + 225 * hd

def antler(d, s, bx, by, g, col, w=13):
    def P(dx, dy): return (bx + dx * g, by + dy * g)
    beam = bez(P(0, 0), P(-55, -55), P(-80, -140), P(-30, -215), 20)
    line(d, s, beam, col, w * (0.6 + 0.4 * g))
    def at(u): return beam[int(u * 20)]
    for u, dx, dy in ((0.18, 46, -30), (0.45, -48, -26), (0.62, 40, -34), (0.85, -40, -18), (1.0, 30, -14)):
        p = at(u)
        q = (p[0] + dx * g, p[1] + dy * g)
        line(d, s, [p, q], col, w * 0.75 * (0.6 + 0.4 * g))
        ell(d, s, (q[0] - w * 0.38, q[1] - w * 0.38, q[0] + w * 0.38, q[1] + w * 0.38), fill=col)

def rd_leg(d, s, hip, ang, col, L=185):
    a = math.radians(ang)
    fx, fy = hip[0] + L * math.sin(a), hip[1] + L * math.cos(a)
    nx, ny = math.cos(a), -math.sin(a)
    pts = [(hip[0] - 15 * nx, hip[1] - 15 * ny), (hip[0] + 15 * nx, hip[1] + 15 * ny), (fx + 9 * nx, fy + 9 * ny), (fx - 9 * nx, fy - 9 * ny)]
    poly(d, s, pts, fill=col)
    ell(d, s, (fx - 20, fy - 6, fx + 22, fy + 14), fill=HOOF)
    line(d, s, [(fx + 1, fy - 2), (fx + 1, fy + 12)], col, 3)

@functools.lru_cache(maxsize=400)
def reindeer_img(wq=0, hdq=0, gq=10, blue=False, mouth=False, blink=False, joy=False, pq=0, pal=0):
    """wq: walk phase step (0-11, -1 = standing), hdq: head-down 0-10, gq: antler growth 0-10, pq: front-hoof paw 0-8."""
    RD, RD_D, RD_L, MUZ, scarf = PALS[pal]
    hd, g, paw = hdq / 10, gq / 10, pq / 8
    def f(d, s):
        hx, hy = rd_head(hd)
        ph = wq / 12 * 2 * math.pi if wq >= 0 else None
        def la(off): return 0 if ph is None else 16 * math.sin(ph + off)
        # far legs (darker)
        rd_leg(d, s, (150, 372), la(0), RD_D)
        rd_leg(d, s, (325, 372), la(math.pi), RD_D)
        # back antler (behind the head)
        antler(d, s, hx - 8, hy - 40, g, ANT_D, 12)
        # body
        ell(d, s, (88, 245, 375, 405), fill=RD)
        ell(d, s, (96, 280, 170, 380), fill=RD_L)
        ell(d, s, (78, 268, 112, 300), fill=RD_L)
        # neck + mane
        poly(d, s, [(292, 285), (345, 250), (hx - 30, hy - 20), (hx + 10, hy + 30), (370, 345), (320, 360)], fill=RD)
        ell(d, s, (318, 268 + 30 * hd, 392, 378), fill=RD_L)
        for k in range(4):
            yy = 330 + k * 14
            ell(d, s, (322 + k * 6, yy, 352 + k * 6, yy + 34), fill=RD_L)
        # near legs
        rd_leg(d, s, (175, 378), la(math.pi), RD)
        fa = la(0) + 38 * paw
        rd_leg(d, s, (345, 378), fa, RD, 185 - 30 * paw)
        # scarf round the neck + tail
        ax, ay = lerp((338, 300), (hx - 14, hy + 14), 0.42); vx, vy = hx - 352, hy - 286; ln = math.hypot(vx, vy) or 1; px, py = -vy / ln, vx / ln
        p0, p1 = (ax - px * 54, ay - py * 54), (ax + px * 48, ay + py * 48)
        line(d, s, [p0, p1], scarf, 34)
        for p in (p0, p1): ell(d, s, (p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17), fill=scarf)
        for u in (0.25, 0.5, 0.75): q = lerp(p0, p1, u); ell(d, s, (q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=WHITE)
        if pal != 3: line(d, s, [(ax, ay + 6), (ax - 14, ay + 78)], darker(scarf, 25), 28)
        else: ell(d, s, (p1[0] - 22, p1[1] - 4, p1[0] + 22, p1[1] + 40), fill=GOLD)
        if pal == 3:
            for x, y in ((150, 290), (200, 275), (250, 290), (180, 325), (225, 330)): ell(d, s, (x - 11, y - 8, x + 11, y + 8), fill=RD_L)
        # head
        ear = [(hx - 30, hy - 30), (hx - 92, hy - 58), (hx - 52, hy - 10)]
        poly(d, s, ear, fill=RD_D)
        poly(d, s, [(hx - 36, hy - 30), (hx - 80, hy - 50), (hx - 52, hy - 18)], fill=(240, 170, 180))
        ell(d, s, (hx - 58, hy - 48, hx + 40, hy + 36), fill=RD)
        ell(d, s, (hx + 2, hy - 18, hx + 92, hy + 40), fill=MUZ)
        ell(d, s, (hx + 66, hy - 6, hx + 98, hy + 20), fill=(58, 44, 44))
        ell(d, s, (hx + 72, hy - 3, hx + 82, hy + 4), fill=(140, 120, 120))
        if mouth:
            ell(d, s, (hx + 44, hy + 18, hx + 76, hy + 44), fill=(120, 40, 55))
            ell(d, s, (hx + 52, hy + 30, hx + 70, hy + 43), fill=(250, 130, 150))
        else:
            d.arc([(hx + 44) * s, (hy + 14) * s, (hx + 76) * s, (hy + 34) * s], 20, 160, fill=INK, width=4 * s)
        ex, ey = hx - 8, hy - 10
        if blink or joy:
            d.arc([(ex - 14) * s, (ey - 6) * s, (ex + 14) * s, (ey + 14) * s], 200, 340, fill=INK, width=6 * s)
        else:
            ell(d, s, (ex - 16, ey - 16, ex + 16, ey + 16), fill=WHITE)
            ell(d, s, (ex - 12, ey - 12, ex + 12, ey + 12), fill=EYE_BLUE if blue else EYE_GOLD)
            ell(d, s, (ex - 7, ey - 7, ex + 7, ey + 7), fill=INK)
            ell(d, s, (ex - 1, ey - 9, ex + 6, ey - 2), fill=WHITE)
        ell(d, s, (hx - 2, hy + 10, hx + 26, hy + 26), fill=(240, 150, 160))
        # front antler
        antler(d, s, hx + 10, hy - 44, g, ANT, 14)
    return aa_layer((RSW, RSH), f)

@functools.lru_cache(maxsize=600)
def reindeer_scaled(key, s, facing):
    spr = reindeer_img(*key)
    if facing < 0: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def rd_pt(x, ground, s, facing, sx, sy, hop=0.0):
    if facing < 0: sx = RSW - sx
    return x - RSW * s / 2 + sx * s, ground - RSH * s + 6 - hop + sy * s

def draw_reindeer(img, t, x, ground, s=1.0, facing=-1, walk=False, hd=0.0, grow=1.0, blue=False, mouth=False,
                  joy=False, paw=0.0, hop=0.0, shade=True, pal=0):
    wq = int((t / (2 * E)) * 12) % 12 if walk else -1
    blink = (t % 4.3) < 0.12
    key = (wq, int(round(hd * 10)), int(round(grow * 10)), blue, mouth, blink, joy, int(round(paw * 8)), pal)
    spr = reindeer_scaled(key, round(s, 3), facing)
    if shade: shadow(img, x, ground, 360 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)
    hx, hy = rd_head(hd)
    return dict(nose=rd_pt(x, ground, s, facing, hx + 92, hy + 8, hop), eye=rd_pt(x, ground, s, facing, hx - 8, hy - 10, hop),
                mouth=rd_pt(x, ground, s, facing, hx + 60, hy + 34, hop), knee=rd_pt(x, ground, s, facing, 345, 470, hop),
                hoof=rd_pt(x, ground, s, facing, 345 + 120 * paw, 560 - 60 * paw, hop), back=rd_pt(x, ground, s, facing, 215, 250, hop),
                antler=rd_pt(x, ground, s, facing, hx - 30, hy - 200, hop), body=rd_pt(x, ground, s, facing, 230, 325, hop))

def hoofprint(d, x, y, r, col):
    for sd in (-1, 1):
        d.ellipse([x + sd * r * 0.55 - r * 0.45, y - r * 0.8, x + sd * r * 0.55 + r * 0.45, y + r * 0.8], fill=col)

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


# ---------------------------------------------------------------- Reindeer Crunch kit (carrots, places, strip)
GROUND = 1232
SLOT_X = [385, 490, 595, 700]
SLOT_OF = {"four": 3, "three": 2, "two": 1, "one": 0}
NUM = {"four": 4, "three": 3, "two": 2, "one": 1}
WHO = {"four": 0, "three": 1, "two": 2, "one": 3}
DEER_S = {"four": 0.70, "three": 0.66, "two": 0.92, "one": 0.50}
FRIEND_SPOT = {"four": (120, 905), "three": (330, 880), "two": (945, 915)}
PIP_X = 165

@functools.lru_cache(None)
def carrot_img(bites=0, face=True, k=1.0):
    """carrot standing in the snow, tip down. bites 0-3 removes it from the top down."""
    SW, SH = 130, 230
    def f(d, s):
        if bites == 0:
            for a, L in ((-32, 80), (-12, 98), (10, 100), (32, 78)):
                x1, y1 = 65 + L * math.sin(math.radians(a)), 92 - L * math.cos(math.radians(a))
                line(d, s, [(65, 92), (x1, y1)], (60, 170, 80), 15); ell(d, s, (x1 - 13, y1 - 13, x1 + 13, y1 + 13), fill=(90, 200, 95))
        pts = [(18, 104), (26, 86), (48, 78), (82, 78), (104, 86), (112, 104), (102, 170), (80, 230), (50, 230), (28, 170)]
        poly(d, s, pts, fill=CARR)
        for y, x0, x1 in ((112, 26, 50), (150, 80, 100), (188, 38, 56)): line(d, s, [(x0, y), (x1, y + 3)], (226, 104, 20), 5)
        if face and bites == 0:
            for x in (48, 82): ell(d, s, (x - 6, 122, x + 6, 136), fill=INK); ell(d, s, (x - 1, 124, x + 4, 129), fill=WHITE)
            d.arc([54 * s, 130 * s, 76 * s, 150 * s], 20, 160, fill=INK, width=int(4 * s))
    im = aa_layer((SW, SH), f) if k == 1.0 else aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, ss * k))
    if bites:
        cut = [0, 118, 164, 230][bites]
        m = Image.new("L", (SW * 2, SH * 2), 0); md = ImageDraw.Draw(m)
        md.rectangle([0, cut * 2, SW * 2, SH * 2], fill=255)
        for x in range(10, 130, 28): md.ellipse([(x - 16) * 2, (cut - 14) * 2, (x + 16) * 2, (cut + 13) * 2], fill=0)
        m = m.resize(im.size, Image.LANCZOS); im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im

def crumbs(img, t, st, x, y, dur=0.6, n=10, seed=1):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); u = t - st
    for k in range(n):
        px = x + rng.uniform(-230, 230) * u * 1.4; py = y + rng.uniform(-420, -120) * u + 900 * u * u
        r = rng.uniform(5, 11) * (1 - 0.5 * u / dur)
        d.ellipse([px - r, py - r, px + r, py + r], fill=CARR if k % 4 else (90, 200, 95))

def snow_puff(img, t, st, x, y, s=1.0, dur=0.6, seed=2):
    if not (st <= t < st + dur): return
    q = (t - st) / dur; lay = Image.new("RGBA", (int(520 * s), int(240 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(13):
        a = rng.uniform(0.1, 0.9) * math.pi; L = (60 + rng.uniform(40, 170) * q) * s; r = (14 + 22 * q) * s
        px, py = 260 * s + math.cos(a) * L, 215 * s - math.sin(a) * L * 0.55
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255, int(235 * (1 - q))))
    comp(img, lay, x - 260 * s, y - 215 * s)

def carrots_left(t):
    return 4 - sum(1 for th in THEMES if t >= eaten_t(th))

def draw_carrots(img, t, th):
    """the 4 slots; returns nothing. Eaten slots keep a little dent in the snow."""
    cur = SLOT_OF[th]; d = ImageDraw.Draw(img)
    for k, x in enumerate(SLOT_X):
        d.ellipse([x - 52, GROUND - 13, x + 52, GROUND + 15], fill=(196, 212, 240))
        if k > cur: continue
        b = 0
        if k == cur:
            b = sum(1 for m in munch_times(th) if t >= m + 0.06)
            if t >= eaten_t(th): b = 3
        if b >= 3: continue
        up = 1.0
        if th == "four": up = pop_in(t, verse_t(th) + 0.1 + 0.16 * k, 0.35)
        if up <= 0.05: continue
        spr = carrot_img(b)
        hop = hop_arc(t, [line_t(th, 0)] + ([count_times(th)[k]] if k < cur and k < len(count_times(th)) and th != "one" else []), 0.4, 26)
        sq = 2.5 * math.sin(t * 5 + k * 1.3)
        if up != 1.0: spr = spr.resize((spr.width, max(1, int(spr.height * min(1.1, up)))), Image.LANCZOS)
        spr = spr.rotate(sq, resample=Image.BICUBIC, center=(65, spr.height))
        comp(img, spr, x - 65, GROUND + 6 - spr.height - hop)
        d = ImageDraw.Draw(img)
        for dx, r in ((-34, 17), (-8, 21), (22, 19), (42, 13)): d.ellipse([x + dx - r, GROUND + 4 - r * 0.6, x + dx + r, GROUND + 4 + r * 0.9], fill=(250, 252, 255))

# ---- places
def cabin(d, x, base, s=1.0):
    d.rectangle([x - 110 * s, base - 130 * s, x + 110 * s, base], fill=(140, 86, 62))
    for k in range(5): d.line([(x - 110 * s, base - 26 * k * s), (x + 110 * s, base - 26 * k * s)], fill=(112, 66, 48), width=4)
    d.polygon([(x - 145 * s, base - 125 * s), (x + 145 * s, base - 125 * s), (x, base - 235 * s)], fill=(246, 248, 255))
    d.rectangle([x + 50 * s, base - 245 * s, x + 82 * s, base - 170 * s], fill=(120, 74, 60)); d.ellipse([x + 42 * s, base - 256 * s, x + 90 * s, base - 236 * s], fill=WHITE)
    d.rounded_rectangle([x - 24 * s, base - 84 * s, x + 24 * s, base], 8, fill=(196, 60, 66))
    for k in (-1, 1):
        d.rectangle([x + k * 68 * s - 22 * s, base - 92 * s, x + k * 68 * s + 22 * s, base - 48 * s], fill=(255, 222, 120), outline=(110, 64, 44), width=4)

SKY = {"intro": ((96, 190, 250), (232, 246, 255)), "four": ((255, 146, 108), (255, 224, 160)), "three": ((92, 66, 160), (240, 160, 200)),
       "two": ((18, 34, 96), (86, 130, 210)), "one": ((14, 18, 62), (40, 70, 130)), "outro": ((20, 24, 84), (110, 90, 180))}
SNOWC = {"intro": ((226, 238, 252), (250, 252, 255)), "four": ((255, 224, 214), (255, 246, 240)), "three": ((214, 200, 240), (240, 234, 252)),
         "two": ((160, 184, 232), (222, 232, 252)), "one": ((150, 178, 220), (218, 232, 250)), "outro": ((176, 176, 228), (230, 232, 252))}
PINEC = {"intro": (54, 140, 104), "four": (120, 84, 96), "three": (74, 62, 120), "two": (28, 60, 104), "one": (24, 58, 84), "outro": (40, 50, 104)}

_SKY_ONLY = {}
@functools.lru_cache(None)
def land_mask(th):
    diff = np.abs(np.array(bg(th))[..., :3].astype(int) - _SKY_ONLY[th]).sum(axis=2) > 0
    return Image.fromarray((diff * 255).astype(np.uint8), "L")

@functools.lru_cache(None)
def bg(th):
    a, b = SKY[th]
    img = Image.new("RGBA", (W, H)); img.paste(vgrad(a, b, W, 1000), (0, 0)); d = ImageDraw.Draw(img)
    back, front = SNOWC[th]; pc = PINEC[th]
    if th in ("two", "one", "outro"): stars_field(d, 90, (0, 0, W, 800), {"two": 3, "one": 8, "outro": 5}[th], 4)
    if th == "four":
        glows(img, [(760, 780, 330, (255, 244, 190), 150)]); d = ImageDraw.Draw(img); d.ellipse([675, 695, 845, 865], fill=(255, 240, 170))
        for x, y, s in ((210, 520, 0.8), (880, 480, 0.7)): cloud(d, x, y, s, (255, 214, 190))
    if th == "intro":
        for x, y, s in ((190, 560, 0.9), (890, 520, 0.8)): cloud(d, x, y, s)
    if th == "two":
        glows(img, [(240, 540, 200, (255, 250, 210), 120)]); d = ImageDraw.Draw(img); d.ellipse([170, 470, 310, 610], fill=(255, 248, 214))
        for pts, cap in (([(-60, 960), (250, 640), (560, 960)], 0.3), ([(380, 960), (760, 560), (1160, 960)], 0.28)):
            d.polygon(pts, fill=(60, 88, 160))
            (x0, y0), (x1, y1), (x2, y2) = pts; q = cap
            d.polygon([(x1, y1), lerp(pts[1], pts[0], q), (x1 - 30, y1 + (y0 - y1) * q * 0.75), (x1 + 25, y1 + (y0 - y1) * q * 1.1), lerp(pts[1], pts[2], q)], fill=(228, 236, 255))
    if th == "outro":
        glows(img, [(760, 640, 330, (255, 246, 200), 150)]); d = ImageDraw.Draw(img); d.ellipse([590, 470, 930, 810], fill=(255, 246, 206))
        for x, y, r in ((700, 580, 30), (820, 690, 40), (800, 550, 18)): d.ellipse([x - r, y - r, x + r, y + r], fill=(246, 232, 180))
    rng = random.Random({"intro": 1, "four": 2, "three": 3, "two": 4, "one": 5, "outro": 6}[th])
    _SKY_ONLY[th] = np.array(img)[..., :3].astype(int)
    n = 0 if th == "three" else 9
    for k in range(n):
        x = k * 130 + rng.uniform(-30, 30); pine(d, x, 905 + rng.uniform(-10, 25), rng.uniform(0.45, 0.75), pc, snow=th in ("intro", "one"))
    if th == "three":
        for k in range(9):
            x = 30 + k * 128 + rng.uniform(-24, 24); w = rng.uniform(16, 24)
            if 600 < x < 900: continue
            d.rectangle([x - w / 2, 460, x + w / 2, 930], fill=(236, 226, 244))
            for j in range(6): yy = 500 + j * 68 + rng.uniform(-16, 16); d.rectangle([x - w / 2, yy, x + rng.uniform(-2, w / 2), yy + 7], fill=(84, 66, 110))
            for sg, yy in ((-1, 590), (1, 660), (-1, 740)): d.line([(x, yy), (x + sg * 58, yy - 56)], fill=(236, 226, 244), width=7)
        cabin(d, 750, 925, 1.0)
    d.ellipse([-260, 850, 760, 1300], fill=back); d.ellipse([420, 870, 1400, 1300], fill=back); d.rectangle([0, 1060, W, H], fill=back)
    d.ellipse([-300, 1080, 1380, 1420], fill=front); d.rectangle([0, 1240, W, H], fill=front)
    d.ellipse([-420, 1560, 760, 2200], fill=blend(front, back, 0.35)); d.ellipse([380, 1620, 1500, 2300], fill=blend(front, back, 0.6))
    for x, y, sc in ((110, 1690, 1.0), (930, 1720, 1.15), (560, 1800, 0.8)):      # snowy berry sprigs in front
        for a_ in (-50, -25, 0, 25, 50):
            x1, y1 = x + 95 * sc * math.sin(math.radians(a_)), y - 95 * sc * math.cos(math.radians(a_))
            d.line([(x, y), (x1, y1)], fill=pc, width=int(8 * sc)); r = 15 * sc; d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=(226, 62, 74)); d.ellipse([x1 - r * .5, y1 - r * .6, x1, y1 - r * .1], fill=(255, 170, 170))
        d.ellipse([x - 90 * sc, y - 18 * sc, x + 90 * sc, y + 34 * sc], fill=front)
    for k in range(26):
        x, y = rng.uniform(0, W), rng.uniform(1260, 1880); sparkle4(d, x, y, rng.uniform(5, 10), WHITE if th not in ("intro",) else (206, 224, 250))
    return img

# ---- CARROTS LEFT strip
def draw_strip(img, t, final=False):
    left = 0 if final else carrots_left(t); y = 312
    lay = Image.new("RGBA", (780, 132), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([0, 0, 779, 131], 44, fill=(255, 255, 255, 165)); comp(img, lay, 150, y - 66)
    ic = cached_scaled("cic", carrot_img, (0, False), 0.5)
    ghost = _ghost()
    for k in range(4):
        x = 230 + k * 110
        th = THEMES[3 - k]
        gone = k >= left
        if not gone:
            hp = 10 * pulse(t, [line_t(th, 0)], 0.4) if not final else 0
            comp(img, ic, x - ic.width / 2, y - ic.height / 2 - hp)
        else:
            comp(img, ghost, x - ghost.width / 2, y - ghost.height / 2)
            p = 1 if final else pop_in(t, eaten_t(th), 0.35); d = ImageDraw.Draw(img); r = 30 * min(1.15, max(0, p))
            for sg in (-1, 1): d.line([(x - r, y - sg * r), (x + r, y + sg * r)], fill=RED, width=11)
    d = ImageDraw.Draw(img)
    lt = max([eaten_t(th) for th in THEMES if t >= eaten_t(th)] or [-9]); p = 1 + 0.35 * math.sin(math.pi * min(1, max(0, (t - lt) / 0.35)))
    outlined(d, (690, y), "=", font(70, True), WHITE, stroke=DEEP, sw=7, anchor="mm")
    outlined(d, (820, y + 2), str(left), font(int(108 * p), True), YEL, stroke=DEEP, sw=10, anchor="mm")

@functools.lru_cache(None)
def _ghost():
    s = cached_scaled("cic", carrot_img, (0, False), 0.5).copy(); a = s.getchannel("A").point(lambda v: int(v * 0.35))
    g = ImageOps.grayscale(s.convert("RGB")).convert("RGB").convert("RGBA"); g.putalpha(a); return g

LABEL = {"four": "4 CARROTS", "three": "3 CARROTS", "two": "2 CARROTS", "one": "1 CARROT"}
SUB = {"four": ["Yum! Who is hungry?", "Swoosh! Hello!", "Munch, munch, munch!", "4 take away 1 = 3"],
       "three": ["Who comes next?", "Shhh... tiptoe!", "Munch, munch, munch!", "3 take away 1 = 2"],
       "two": ["Who is that?", "It's Big Joe!", "Munch, munch, munch!", "2 take away 1 = 1"],
       "one": ["Who is hiding?", "It's little Bo!", "Munch, munch, munch!", "1 take away 1 = 0"]}
def role_at(th, t): return max([0] + [k for k in range(4) if t >= line_t(th, k) - 0.2])
def draw_label(img, t, th):
    d = ImageDraw.Draw(img); q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    outlined(d, (540, 92), LABEL[th], fit_font(d, LABEL[th], int(104 * (0.6 + 0.4 * q)), 1000), TCOL[th], stroke=DEEP, sw=13, anchor="mm")
    r = role_at(th, t); s = SUB[th][r]
    outlined(d, (540, 190), s, fit_font(d, s, 58, 960), WHITE if r < 3 else YEL, stroke=DEEP, sw=8, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"reindeer": (240, 170, 110), "crunch": CARR, "count": YEL, "pip": PIPC, "four": YEL, "three": YEL, "two": YEL, "one": YEL, "zero": YEL, "none": YEL, "only": MINT,
        "carrots": CARR, "carrot": CARR, "snow": ICE, "swoosh": PIPC, "hello": PINK, "munch": CARR, "see": MINT, "tiptoe": LAV, "slow": LAV, "she": PINK, "too": PINK,
        "stomp": RED, "joe": BLUE, "big": WHITE, "fun": PINK, "peekaboo": PINK, "bo": MINT, "know": MINT, "left": MINT, "thank": PINK, "you": PINK, "fly": ICE, "up": ICE, "high": ICE,
        "merry": RED, "christmas": LEAF, "wave": YEL, "goodbye": YEL}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def wave_flip(t, on):
    if not on: return None
    return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60

def deer_x(th): return SLOT_X[SLOT_OF[th]] + (537 - 280) * DEER_S[th] + 6

def munch_pose(t, th):
    """head-down amount 0..1 for lines 3 and 4."""
    m = munch_times(th)
    a = _sm((t - (m[0] - 0.35)) / 0.3); up = _sm((t - eaten_t(th) - 0.15) / 0.35)
    bob = 0.13 * max(pulse(t, [x - 0.12 for x in m], 0.3), 0)
    return max(0.0, a * (1 - up) * (0.86 + bob))

def deer_state(t, th):
    """x, hop, angle, head, walk, mouth, joy, visible"""
    x1 = deer_x(th); t2 = line_t(th, 1); m = munch_times(th)
    ate = t >= eaten_t(th); hop = ang = 0.0; walk = False; vis = t >= t2 - 0.15
    x = x1
    if th == "four":
        q = (t - t2 + 0.15) / 1.3; u = max(0.0, min(1.0, q))
        x = 1330 + (x1 - 1330) * _sm(u); hop = 560 * (1 - _sm(u)) ; ang = 14 * math.sin(math.pi * u); walk = u < 1
    elif th == "three":
        tt = tip_times(); n = sum(_sm((t - s) / 0.24) for s in tt) / 4
        x = 1200 + (x1 - 1200) * n * 0.82 + (x1 - 1200) * 0.18 * _sm((t - wi(th, 1, 2) - 0.4) / 0.9)
        hop = 16 * max(pulse(t, tt, 0.24), 0); walk = t < line_e(th, 1) - 0.2
    elif th == "two":
        n = sum(_sm((t - s + 0.3) / 0.3) for s in stomp_times()) / 3
        x = 1400 + (x1 - 1400) * n; hop = hop_arc(t, [s - 0.22 for s in stomp_times()], 0.3, 60)
    else:
        q = _sm((t - wi(th, 1, 1) - 0.45) / 0.6); x = 760 + (x1 - 760) * q; hop = 60 * math.sin(math.pi * q)
    if ate and t >= line_t(th, 3): hop += hop_arc(t, count_times(th), 0.38, 34)
    chew = any(s + 0.1 <= t < s + 0.34 for s in m) and int(t * 14) % 2 == 0
    mouth = chew or (th == "four" and t2 + 0.9 < t < line_e(th, 1) and int(t * 5) % 2 == 0)
    return x, hop, ang, munch_pose(t, th), walk, mouth, ate or (th == "one" and t < m[0] - 0.4), vis

def friends_behind(img, t, th):
    for f in THEMES[:THEMES.index(th)]:
        x, g = FRIEND_SPOT[f]; s = 0.36 if f != "two" else 0.44
        hop = hop_arc(t, count_times(th) + [line_t(th, 1)], 0.38, 22)
        draw_reindeer(img, t + x, x, g, s, 1 if x < 540 else -1, pal=WHO[f], joy=hop > 1 or t >= eaten_t(th), hop=hop)

def scene_verse(t, th):
    img = bg(th).copy()
    if th == "one":
        aurora(img, t, 1.0, 380, 900)
        img.paste(bg(th), (0, 0), land_mask(th))
    if th == "three":
        puffs(img, t, [(k * 0.7, 816, 680) for k in range(int(t / 0.7) - 4, int(t / 0.7) + 1)], 0.5, 2.2, (50, -200))
    friends_behind(img, t, th)
    if th != "four": snowfall(img, t, 0.8, 4, 420, 1240, 40)
    x, hop, ang, hd, walk, mouth, joy, vis = deer_state(t, th)
    s = DEER_S[th]; pk = 0
    if th == "one":      # Bo hides behind the snow mound
        if t < wi(th, 1, 1) + 0.45:
            pk = _sm((t - peek_t() + 0.05) / 0.25); wig = 14 * math.sin(t * 9) * (1 - pk) * (t < peek_t())
            hid = 1 - pk
            if pk > 0:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_reindeer(lay, t, 760, GROUND + 175 * hid + 12, s, -1, pal=3, grow=0.25, mouth=pk > 0.8 and int(t * 5) % 2 == 0, shade=False)
                comp(img, lay.crop((0, 0, W, GROUND + 20)), 0, 0)
            vis = False
        else: wig = 0
    if vis:
        kw = dict(pal=WHO[th], hd=hd, walk=walk, mouth=mouth, joy=joy, hop=hop, grow=0.25 if th == "one" else 1.0)
        if ang: 
            lay = Image.new("RGBA", (W + 500, H), (0, 0, 0, 0)); draw_reindeer(lay, t, x, GROUND + 10, s, -1, shade=False, **kw)
            bb = (int(x - 260), int(GROUND - hop - 460), int(x + 260), int(GROUND - hop + 60)); c = lay.crop(bb).rotate(ang, resample=Image.BICUBIC); comp(img, c, bb[0], bb[1])
        else: draw_reindeer(img, t, x, GROUND + 10, s, -1, **kw)
    draw_carrots(img, t, th)
    d = ImageDraw.Draw(img)
    if th == "one":
        mx = 770 + (wig if t < peek_t() else 0)
        fr = SNOWC[th][1]
        d.ellipse([mx - 180, GROUND - 118, mx + 180, GROUND + 80], fill=darker(fr, 16)); d.ellipse([mx - 172, GROUND - 108, mx + 168, GROUND + 80], fill=(240, 246, 255))
        d.rectangle([560, GROUND + 26, 980, GROUND + 90], fill=fr)
        if line_t(th, 0) <= t < peek_t(): 
            for k, dx in enumerate((-70, 0, 70)): outlined(d, (mx + dx, GROUND - 165 - 14 * abs(math.sin(t * 4 + k))), "?", font(74, True), YEL, stroke=DEEP, sw=7, anchor="mm")
    joyp = t >= eaten_t(th) or t < line_t(th, 0) + 0.8
    lk = hop_arc(t, count_times(th), 0.36, 30)
    pip_std(img, t, PIP_X, GROUND, 0.56, flip=wave_flip(t, joyp), joy=t >= eaten_t(th), lift=lk)
    # effects
    big = {"four": "4", "three": "3", "two": "2", "one": "1"}[th]
    q0 = line_t(th, 0)
    if q0 <= t < q0 + 1.7:
        p = ease_back(min(1, (t - q0) / 0.3)) * (1 - _sm((t - q0 - 1.4) / 0.3)); d = ImageDraw.Draw(img)
        if p > 0.05: outlined(d, (540, 640), big, font(int(280 * p), True), YEL, stroke=DEEP, sw=18, anchor="mm")
    sx = SLOT_X[SLOT_OF[th]]
    for j, st in enumerate(munch_times(th)):
        crumbs(img, t, st + 0.05, sx, GROUND - 90, 0.6, 12, j + 3)
        burst2(img, t, st, "MUNCH!", sx + (-120, 110, 0)[j], (900, 860, 790)[j], CARR, 0.5, 78, WHITE)
    if th == "four":
        if t2_in(t, swoosh_t() - 0.15, 1.2):
            for k in range(3):
                yy = GROUND - 200 - hop + k * 46; d = ImageDraw.Draw(img); d.line([(x + 190 + k * 20, yy - 50), (x + 330 + k * 20, yy - 110)], fill=WHITE, width=9)
        burst2(img, t, swoosh_t(), "SWOOSH!", 560, 640, PIPC, 0.9, 100, WHITE); snow_puff(img, t, swoosh_t() + 1.12, x, GROUND + 10, 1.0)
        burst2(img, t, wi(th, 1, 4), "HELLO!", 560, 760, PINK, 0.8, 84, WHITE)
    if th == "three":
        for j, st in enumerate(tip_times()): burst2(img, t, st, "TIP" if j % 2 == 0 else "TOE", (800, 860, 660, 740)[j], (700, 760, 680, 740)[j], LAV, 0.5, 66, WHITE)
        d = ImageDraw.Draw(img)
        for j, st in enumerate(tip_times()):
            if t >= st + 0.2: hoofprint(d, 1040 - j * 50, GROUND + 14 + (j % 2) * 12, 11, (196, 184, 226))
    if th == "two":
        for j, st in enumerate(stomp_times()):
            snow_puff(img, t, st, max(200, deer_state(st + 0.05, th)[0] - 60), GROUND + 14, 1.25, 0.55, j + 5)
            burst2(img, t, st, "STOMP!", (720, 520, 420)[j], (560, 640, 560)[j], RED, 0.55, 104, WHITE)
        env = max(pulse(t, stomp_times(), 0.28), 0)
        if env > 0.05:
            dy = int(12 * env * math.sin(t * 70)); c = img.copy(); img.paste(c, (0, dy))
        burst2(img, t, wi(th, 1, 6), "BIG JOE!", 400, 600, BLUE, 0.7, 92, WHITE)
    if th == "one":
        burst2(img, t, peek_t(), "PEEKABOO!", 620, 760, PINK, 0.9, 96, WHITE); snow_puff(img, t, peek_t(), 770, GROUND - 60, 0.9)
        hearts_up(img, t, wi(th, 1, 3), 640, 980, 1.2, 5, 4)
        z = count_times(th)[0]
        twinkles(img, t, z, (200, 480, 880, 900), 14, 1.8, 6); confetti(img, t, z, 2.0, 30, 9, 420)
        p = pop_in(t, z, 0.35)
        if p > 0.05:
            d = ImageDraw.Draw(img); outlined(d, (540, 640), "0", font(int(330 * min(1.15, p)), True), YEL, stroke=DEEP, sw=20, anchor="mm")
            outlined(d, (540, 850), "ZERO!", font(int(110 * min(1.1, p)), True), WHITE, stroke=DEEP, sw=12, anchor="mm")
    else:
        for k, st in enumerate(count_times(th)): badge(img, t, st, SLOT_X[k], GROUND - 270, k + 1, TCOL[th])
        lc = count_times(th)[-1]; p = pop_in(t, lc, 0.35)
        if p > 0.05:
            d = ImageDraw.Draw(img); s = f"{NUM[th] - 1} LEFT!"
            outlined(d, (540, 600), s, font(int(130 * min(1.1, p)), True), YEL, stroke=DEEP, sw=14, anchor="mm")
        twinkles(img, t, lc, (300, 520, 780, 900), 8, 1.2, 3)
    draw_label(img, t, th)
    return img

def t2_in(t, a, dur): return a <= t < a + dur

def scene_intro(t):
    img = bg("intro").copy(); snowfall(img, t, 0.7, 2, 420, 1240, 40)
    b = intro_bites(); n = sum(1 for x in b if t >= x + 0.05)
    big = 1 - _sm((t - 0.95) / 0.45)
    # giant carrot + reindeer munching it, then it settles into the title picture
    s = 0.74 + 0.36 * big; cx = 560 - 20 * big; dx = cx + (537 - 280) * s + 30 * s
    bob = 0.12 * pulse(t, [x - 0.08 for x in b] + [TITLE_T[1]], 0.26)
    hd = (0.62 + bob) if t < 0.95 else max(0.0, 0.62 * (1 - _sm((t - TITLE_T[1] - 0.5) / 0.4)) + bob)
    draw_reindeer(img, t, min(dx, 850), GROUND + 10, s, -1, pal=0, hd=hd, mouth=any(x <= t < x + 0.2 for x in b), joy=t > TITLE_T[-1])
    k = min(n, 2) if t < 1.05 else 0
    spr = cached_scaled("bigc", carrot_img, (k, True), round(1.0 + 0.55 * big, 2))
    if t >= 1.05:
        p = pop_in(t, 1.05, 0.35); spr = spr.resize((spr.width, max(2, int(spr.height * min(1.12, max(0.02, p))))), Image.LANCZOS)
    comp(img, spr, cx - 40 - spr.width / 2, GROUND + 8 - spr.height)
    d = ImageDraw.Draw(img)
    for ddx, r in ((-60, 24), (-15, 30), (35, 27), (66, 18)): d.ellipse([cx - 40 + ddx - r, GROUND + 6 - r * 0.6, cx - 40 + ddx + r, GROUND + 6 + r], fill=(250, 252, 255))
    for j, st in enumerate(b):
        crumbs(img, t, st + 0.03, cx - 40, GROUND - 230, 0.6, 16, j + 1)
        burst2(img, t, st, "CRUNCH!", (300, 720, 270)[j], (640, 520, 760)[j], CARR, 0.42 if j < 2 else 0.3, 110, WHITE)
    pip_std(img, t, 200, GROUND, 0.60, flip=120 if t >= TITLE_T[-1] else 60, joy=t >= TITLE_T[-1], mouth=True if t < 0.9 and int(t * 6) % 2 else None)
    d = ImageDraw.Draw(img)
    if t < 0.88:
        s_ = "How many carrots?"; outlined(d, (540, 190), s_, fit_font(d, s_, int(108 * (0.75 + 0.25 * ease_back(min(1, t / 0.3)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    else:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.88) / 0.5))
        for s_, y, sz, c in (("REINDEER", 115, 150, (214, 120, 60)), ("CRUNCH!", 270, 160, CARR)):
            f = fit_font(d, s_, int(sz * sc), 1000)
            outlined(d, (540, y), s_, f, c, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, y), s_, f, c, stroke=DEEP, sw=10, anchor="mm")
        s_ = "Count with Pip!"; outlined(d, (540, 400), s_, fit_font(d, s_, int(84 * sc), 960), YEL, stroke=DEEP, sw=10, anchor="mm")
        s_ = "A Christmas counting song"; outlined(d, (540, 490), s_, fit_font(d, s_, int(52 * sc), 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def scene_outro(t):
    img = bg("outro").copy(); end_t = 20 * BAR; twinkle_field(img, t, 0.6); snowfall(img, t, 0.8, 6, 420, 1240, 44)
    fl = wi("outro", 0, 3)
    for k, (th, s) in enumerate((("one", 0.26), ("two", 0.44), ("three", 0.35), ("four", 0.36))):
        # line up on the hill, then fly up in an arc across the moon
        x0 = [250, 440, 660, 850][k]; g0 = 960
        q = (t - fl - 0.18 * k) / 5.2
        if q <= 0:
            draw_reindeer(img, t + k, x0, g0 + 30, s * 1.15, 1, pal=WHO[th], grow=0.25 if th == "one" else 1.0, joy=True, hop=hop_arc(t, [wi("outro", 0, i) for i in (0, 1, 2)], 0.36, 24))
        else:
            u = min(1, q * 2.4); u = _sm(u)
            if t < end_t + 10:
                ph = max(0, t - fl - 0.18 * k)
                tx = 130 + k * 255; ty = 890 - 62 * k + 26 * math.sin(t * 2.4 + k)
                x = x0 + (tx - x0) * u; y = g0 + 30 + (ty - g0 - 30) * u
                w0 = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
                draw_reindeer(w0, t, 350, 560, s * 1.15, 1, pal=WHO[th], grow=0.25 if th == "one" else 1.0, walk=True, joy=True, shade=False)
                w0 = w0.rotate(12 * u, resample=Image.BICUBIC, center=(350, 460)); comp(img, w0, x - 350, y - 560)
                d = ImageDraw.Draw(img)
                for j in range(5):
                    a = t * 5 + j * 1.3; r = 9 + 5 * math.sin(a); sparkle4(d, x - 70 - j * 26, y - 40 + 14 * math.sin(a) + j * 8, max(3, r * u), (255, 240, 170))
    waving = t >= outro_t()
    hops = [wi("outro", 0, 0), wi("outro", 0, 2), wi("outro", 1, 0), wi("outro", 1, 1), end_t + 0.2]
    draw_bunny(img, t, 270, GROUND + 6, 0.66, arms="up" if int(t * 3) % 2 == 0 else "down", hop=hop_arc(t, hops, 0.38, 36))
    pip_std(img, t, 540, GROUND + 6, 0.62, flip=wave_flip(t, waving), joy=True, lift=hop_arc(t, hops, 0.4, 46))
    draw_chick(img, t, 800, GROUND + 6, 0.62, wing=int(t * 4) % 2 == 0, hop=hop_arc(t, [h + E for h in hops], 0.35, 36))
    confetti(img, t, wi("outro", 1, 1), 2.4, 30, 5, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, max(0, (t - outro_t()) / 0.4)))
        s1 = "4, 3, 2, 1, ZERO!"; outlined(d, (540, 100), s1, fit_font(d, s1, int(108 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=13, anchor="mm")
        s2 = "Great counting, everyone!"; outlined(d, (540, 200), s2, fit_font(d, s2, 60, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
        draw_strip(img, t, True)
    else:
        s2 = 0.6 + 0.4 * ease_back(min(1, (t - end_t) / 0.4))
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 330), "Merry Christmas!", font(int(80 * s2), True), RED, stroke=WHITE, sw=9, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, **{th: functools.partial(scene_verse, th=th) for th in THEMES}}

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    draw_lyrics(img, t)
    if t < 0.3 or t > DUR - 0.4:
        a = t / 0.3 if t < 0.3 else max(0, (DUR - t) / 0.4)
        if t < 0.3: a = max(a, 0.55)      # hook visible from the very first frame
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
