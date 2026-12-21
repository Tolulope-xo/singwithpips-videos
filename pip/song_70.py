"""Sing with Pip #70 — "Is It Christmas Yet, Pip?" — original STORY-SONG for Christmas Eve (21-24 Dec): waiting and
patience. Every verse starts with the refrain "Is it Christmas yet? Not yet!" and Pip finds a fun way to wait:
V1 PAPER CHAIN (cosy living room, morning): a red/green paper chain grows link by link across the wall (pattern
   learning: red, green, red, green... "What comes next?" -> a red link flies into the "?" slot),
V2 SNOW ANGELS (garden): the door opens, Pip + Chicky hop out into the snow; then a NEW bird's-eye view: Pip lies on his
   back and flaps, the snow-angel print builds up under his flippers; he hops aside and the angel sparkles,
V3 DRAW & BREATHE (golden afternoon): a crayon box pops open, a crayon draws a tree and a star on the wall paper;
   "Tick, tock" — the NEW pendulum clock swings and Pip takes a big deep breath (tummy flippers, body swells + relaxes),
V4 GOODNIGHT -> CHRISTMAS DAY (night room): the moon rises in the window, stars pop out, Pip snuggles into a big cushion
   under a patchwork quilt (eyes closed, Zzz); "Morning!" -> white flash -> bright Christmas morning room with the paper
   chain, a tree and presents, Bunny + Chicky pop in.
NEW WAITING CHAIN strip at the top: 4 paper links, one snaps off (SNIP) at the end of every verse; the gold star lights
on Christmas morning.
Original rhyme, original tune (E major, 70 BPM "Christmas Eve tick-tock pop": woodblock tick-tock ostinato, vibraphone
tremolo chords, KS kalimba arpeggios, upright bass, sleigh jingles in the snow verse, soft pad + KS harp at night,
everything + claps + glock run on Christmas morning. Chords I-IV-vi/IV-V/I = E | A | C#m-A | B-E, intro A-B, outro
A-B-E). Intro hook = calendar page tear (23 -> 24) + tick-tock + "?" pops, hook text "Is it Christmas yet?".
Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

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
THEMES = ["chain", "snow", "draw", "night"]
TCOL = {"chain": (240, 70, 80), "snow": (110, 190, 255), "draw": (90, 200, 90), "night": (255, 200, 40)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (E major; line chords E | A | C#m-A | B-E)
M1 = ["B4", "E5", "G#5", "B5", "A5", "G#5", "E5"]
M2 = ["C#5", "E5", "A5", "G#5", "F#5", "E5", "C#5"]
M3 = ["G#5", "G#5", "E5", "C#5", "E5", "A5", "G#5"]
M4 = ["F#5", "G#5", "A5", "B5", "A5", "F#5", "E5"]
MO1 = ["C#5", "E5", "F#5", "A5", "G#5", "F#5", "E5"]
MO2 = ["D#5", "F#5", "B5", "A5", "G#5", "F#5", "E5"]
REFRAIN = "Is it Christ-mas yet? Not yet!"
VERSES = [
    ("chain", [REFRAIN, "Loop by loop, a pa-per chain,", "Red and green and red and green,", "What comes next? A red one! Yay!"]),
    ("snow", [REFRAIN, "Out we go in-to the snow,", "Lie down flat and flap your arms,", "Look! A snow an-gel! Hel-lo!"]),
    ("draw", [REFRAIN, "Cray-ons out, and here we are,", "Draw a tree and draw a star,", "Tick, tock, take a big deep breath."]),
    ("night", [REFRAIN, "Moon comes up, the stars are out,", "Snug-gle down and close your eyes,", "Morn-ing! Yes, it's Christ-mas Day!"]),
]
OUTRO = ["Wait-ing can be fun to do,", "Mer-ry Christ-mas, friends, to you!"]
TITLE_WORDS = ["Is", "it", "Christmas", "yet,", "Pip?"]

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

SCENES = [("intro", 0, 2), ("chain", 2, 6), ("snow", 6, 10), ("draw", 10, 14), ("night", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
def onsets():
    return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)

def line_of(th, role):
    return next(L for L in LINES if L["theme"] == th and L["role"] == role)

def _key(w): return w.strip(",.!?:\"¡").lower()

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
def wi(th, role, i): return line_of(th, role)["wt"][i]
def wie(th, role, i): return line_of(th, role)["we"][i]
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / max(1e-6, dur)))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# key moments
def notyet_t(th): return wi(th, 0, 4)
def link_times():
    return [wi("chain", 1, i) for i in range(6)] + [wi("chain", 2, i) for i in (0, 2, 4, 6)] + [wi("chain", 3, 4)]
def flap_times():
    t0, t1 = wi("snow", 2, 4), line_e("snow", 2) + 0.5
    return [t0 + k * 2 * E for k in range(int((t1 - t0) / (2 * E)) + 1)]
def morning_t(): return wi("night", 3, 0)
def snip_times():
    return [line_e(th, 3) + 0.25 for th in THEMES[:3]] + [morning_t()]

def sfx_events():
    ev = [(0.25, ("tear", 0))]
    for k, st in enumerate((0.1, 0.45, 0.75)): ev.append((st, ("pop", k)))
    ev.append((TITLE_T[2], ("ding", 0)))
    for k, th in enumerate(THEMES):
        ev.append((verse_t(th) + 0.02, ("whoosh", k)))
        ev.append((wi(th, 0, 0), ("q", k)))
        ev.append((notyet_t(th), ("nope", 0))); ev.append((wi(th, 0, 5), ("nope", 1)))
    for k, st in enumerate(link_times()): ev.append((st, ("link", k)))
    ev.append((wt1("chain", 3, "next"), ("hmm", 0)))
    ev.append((wt1("chain", 3, "yay"), ("tada", 0)))
    ev.append((line_t("snow", 1) - 0.35, ("door", 0)))
    for w in ("out", "go", "snow"): ev.append((wt1("snow", 1, w), ("crunch", 0)))
    ev.append((wt1("snow", 2, "lie"), ("flump", 0)))
    for k, st in enumerate(flap_times()): ev.append((st, ("swish", k)))
    ev.append((wt1("snow", 3, "look"), ("chime", 0))); ev.append((wt1("snow", 3, "hello"), ("tada", 0)))
    ev.append((wt1("draw", 1, "crayons"), ("rattle", 0)))
    for k in range(6): ev.append((wi("draw", 2, 0) + k * 0.3, ("scribble", k)))
    for k in range(5): ev.append((wi("draw", 2, 4) + k * 0.25, ("scribble", k + 6)))
    ev.append((line_e("draw", 2) + 0.1, ("ding", 1)))
    ev.append((wt1("draw", 3, "tick"), ("tick", 0))); ev.append((wt1("draw", 3, "tock"), ("tick", 1)))
    ev.append((wt1("draw", 3, "big"), ("breath", 0)))
    ev.append((wt1("night", 1, "moon"), ("chime", 1)))
    for k, w in enumerate(("stars", "are", "out")): ev.append((wt1("night", 1, w), ("star", k)))
    ev.append((wt1("night", 2, "snuggle"), ("flump", 1)))
    ev.append((morning_t(), ("bells", 0)))
    ev.append((wt1("night", 3, "christmas"), ("tada", 1)))
    for k, st in enumerate(snip_times()): ev.append((st, ("snip", k)))
    for k, (r, w) in enumerate(((0, "waiting"), (0, "fun"), (1, "merry"), (1, "friends"))): ev.append((wt1("outro", r, w), ("ping", k)))
    ev.append((wt1("outro", 1, "you"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def bar_theme(b):
    if 2 <= b < 18: return THEMES[(b - 2) // 4]
    return None

def make_music(n, with_lead=True):
    out = np.zeros(n)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def ks(m, d=0.6, bright=0.6, decay=0.995):      # Karplus-Strong plucked string / kalimba-ish when short
        f = midi_f(m); p = max(2, int(SR / f)); nn = int(d * SR)
        rng = np.random.default_rng(m)
        y = np.zeros(nn + p + 1)
        x = rng.uniform(-1, 1, p + 1)
        x = bright * x + (1 - bright) * np.convolve(x, np.ones(3) / 3, "same")
        y[:p + 1] = x
        for i in range(p + 1, nn + p + 1, p):
            j = min(i + p, nn + p + 1)
            y[i:j] = decay * 0.5 * (y[i - p:j - p] + y[i - p - 1:j - p - 1])
        y = y[p + 1:]
        return y * np.minimum(1, np.arange(nn) / (0.002 * SR)) * np.clip((d - T(d)) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def kalimba(m, d=0.5):     # tine: sine + inharmonic partial, fast decay, soft thump
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30) + 0.12 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9)
        return y * np.exp(-t * 5.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def bass(m, d=0.5):          # round plucked upright-ish bass
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)
        return y * np.minimum(1, t / 0.006) * np.exp(-t * 3.2) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def vibes(m, d=1.0):         # vibraphone: sine + 4x partial, motor tremolo
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 7)
        trem = 1 + 0.28 * np.sin(2 * np.pi * 5.5 * t)
        return y * trem * np.exp(-t * 2.2) * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def pad(m, d=2.0):           # soft string pad, slow swell
        t = T(d); y = 0
        for det in (0.996, 1.0, 1.004):
            ph = midi_f(m) * det * t
            y = y + sum(np.sin(2 * np.pi * h * ph) * (0.5 ** h) for h in range(1, 5))
        return y * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.4, 0, 1) * 0.4
    @functools.lru_cache(None)
    def ocarina(m, d=0.42):     # instrumental lead (preview only)
        t = T(d); f = midi_f(m) * (1 + 0.005 * np.sin(2 * np.pi * 5 * t))
        ph = np.cumsum(f) / SR
        y = np.sin(2 * np.pi * ph) + 0.12 * np.sin(4 * np.pi * ph)
        return y * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def wood(hi=True):           # tick-tock woodblock
        t = T(0.12); f = 1250 if hi else 880
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.6 * t)) * np.exp(-t * 55) * np.minimum(1, t / 0.0008)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 70 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def shaker(k=0, d=0.06):
        t = T(d); return noise_hp(d, 2, 60 + k % 7) * np.sin(np.pi * t / d) ** 2
    @functools.lru_cache(None)
    def brush(k=0, d=0.18):
        t = T(d); return noise_hp(d, 3, 40 + k % 5) * np.exp(-t * 18) * 0.6
    @functools.lru_cache(None)
    def clap(k=0):
        t = T(0.16); y = 0
        for j in range(3): y = y + noise_hp(0.16, 3, 30 + k % 4 + j) * np.exp(-np.maximum(0, t - j * 0.011) * 60) * (t >= j * 0.011)
        return y * 0.5
    @functools.lru_cache(None)
    def jingle(k=0, d=0.22):    # sleigh-bell shake
        t = T(d); rng = np.random.default_rng(80 + k)
        y = sum(np.sin(2 * np.pi * rng.uniform(4800, 8600) * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(18, 30)) for _ in range(6))
        return (y * 0.35 + noise_hp(d, 2, 90 + k) * 0.25) * np.minimum(1, t / 0.004) * np.exp(-t * 10)
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def slide(d=0.4, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def whoosh(d=0.6, seed=3, k=12):
        t = T(d); x = np.random.default_rng(seed).standard_normal(len(t))
        y = np.convolve(x, np.ones(k) / k, "same")
        return y * np.sin(np.pi * t / d) ** 2 * 2.0
    def thunk(f0=90):
        t = T(0.25); f = f0 + f0 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) + 0.4 * noise_hp(0.25, 5, 77) * np.exp(-t * 50)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["E5"], N["G#5"], N["B5"], N["E6"]]): add(glock(m, 0.7), st + j * 0.07, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("E4", "G#4", "B4", "E5")): add(vibes(N[m], 1.2), st + j * 0.05, 0.04 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.035 * g)

    CH = {"E": (52, 56, 59), "A": (52, 57, 61), "C#m": (52, 56, 61), "B": (51, 54, 59)}
    ROOT = {"E": 40, "A": 45, "C#m": 49, "B": 47}
    FIFTH = {"E": 47, "A": 40, "C#m": 44, "B": 42}
    bars = [["A"], ["B"]] + [["E"], ["A"], ["C#m", "A"], ["B", "E"]] * 4 + [["A"], ["B"], ["E"]]
    mt = morning_t()
    for b, chs in enumerate(bars):
        t0 = b * BAR
        th = bar_theme(b)
        role = (b - 2) % 4 if th else None
        night_soft = th == "night" and role < 3
        if b >= 20:
            for j, m in enumerate((40, 52, 56, 59, 64, 68)): add(vibes(m, 2.6), t0 + j * 0.04, 0.03)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.035)
            continue
        half = BAR / len(chs)
        beats_per = 4 // len(chs)
        for ci, ch in enumerate(chs):
            c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]; fi = FIFTH[ch]
            if night_soft:
                for m in cv: add(pad(m + 12, half + 0.3), c0, 0.010)
                for k in range(beats_per * 2):     # slow KS harp arps
                    arp = [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 24]
                    add(ks(arp[k % 4], 0.9, 0.35, 0.997), c0 + k * Q / 2, 0.030)
                add(bass(r, half * 0.95), c0, 0.14)
                continue
            # bass: root + fifth
            for k in range(beats_per):
                if k % 2 == 0: add(bass(r if (k // 2) % 2 == 0 else fi, Q * 1.6), c0 + k * Q, 0.20)
                elif th == "snow": add(bass(fi, Q * 0.5), c0 + (k + 0.5) * Q, 0.12)
            # vibes chords on beats 2 and 4 (every theme), kalimba arps
            for k in range(beats_per):
                if k % 2 == 1 or len(chs) == 2:
                    for m in cv: add(vibes(m + 12, Q * 1.6), c0 + k * Q, 0.012 if th == "snow" else 0.016)
            if th in (None, "chain", "night", "draw"):
                arp = [cv[0] + 24, cv[1] + 24, cv[2] + 24, cv[1] + 24]
                for k in range(beats_per * 2):
                    add(kalimba(arp[k % 4], 0.5), c0 + k * Q / 2, (0.05 if k % 2 == 0 else 0.032) * (0.6 if th == "draw" else 1.0))
            if th == "snow":     # bouncy pizzicato off-beats
                for k in range(beats_per):
                    for j, m in enumerate(cv): add(ks(m + 12, 0.18, 0.55, 0.985), c0 + (k + 0.5) * Q + j * 0.01, 0.03)
        # drums / tick-tock
        if th == "draw" and role == 3:       # breathing bar: just a swell (inhale) and release (exhale)
            for m in CH["B"]: add(pad(m + 12, BAR * 0.5 + 0.3), t0, 0.012)
            for m in CH["E"]: add(pad(m + 12, BAR * 0.5 + 0.4), t0 + BAR / 2, 0.012)
            for k in range(2): add(wood(k == 0), t0 + k * Q, 0.07)
            continue
        if not night_soft:
            tick_g = 0.05 if th in ("draw", None) else 0.025
            for k in range(8): add(wood(k % 2 == 0), t0 + k * Q / 2, tick_g if k % 2 == 0 else tick_g * 0.8)
            if th is not None:
                for k in range(4): add(kick(), t0 + k * Q, 0.15 if k % 2 == 0 else 0.0)
                for k in (1, 3): add(brush(b + k), t0 + k * Q, 0.05)
        else:
            for k in range(4): add(wood(k % 2 == 0), t0 + k * Q, 0.012)
        if th == "snow":
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.03 if k % 2 == 0 else 0.018)
            add(clap(b), t0 + 3 * Q, 0.05)
        if th == "night" and role == 3:
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.03)
            add(clap(b), t0 + Q, 0.06); add(clap(b + 1), t0 + 3 * Q, 0.06)
        if b in (18, 19):
            add(clap(b), t0 + Q, 0.05); add(clap(b + 1), t0 + 3 * Q, 0.05)
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.02)
        # answer licks after lines 2 and 4 of the verse (bar end)
        if role in (1, 3) or b == 18:
            cv = CH[chs[-1]]
            lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[1] + 12] if role == 1 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24]
            for j, m in enumerate(lick):
                st = t0 + 3 * Q + j * Q / 4
                if th == "night" and role != 3: add(ks(m + 12, 0.8, 0.4, 0.997), st, 0.05)
                elif th == "snow": add(glock(m + 12, 0.35), st, 0.04)
                else: add(vibes(m + 12, 0.5), st, 0.045)
    # intro hook: "is it?" rising glock question
    for k in range(5):
        add(glock(N["B4"] + [0, 5, 9, 12, 14][k], 0.6), TITLE_T[k] + 0.03, 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "tear": add(whoosh(0.3, 7, 3), st, 0.06); add(slide(0.2, 900, 400), st, 0.02)
        elif kind == "pop": add(slide(0.15, 500, 1100), st, 0.03); add(glock(N["B5"] + [0, 4, 7][arg], 0.5), st + 0.05, 0.05)
        elif kind == "whoosh": add(whoosh(0.7, 3 + arg), st, 0.05)
        elif kind == "q": add(slide(0.3, 600, 1000), st, 0.02)
        elif kind == "nope": add(glock(N["B5"] - 3 * arg, 0.35), st, 0.045)
        elif kind == "link": add(glock(N["E5"] + [0, 4, 7, 12, 16, 19, 12, 16, 19, 24, 24][arg], 0.4), st, 0.045); add(thunk(160), st, 0.03)
        elif kind == "hmm": add(slide(0.5, 500, 800), st, 0.025)
        elif kind == "door": add(slide(0.5, 220, 160), st, 0.02); add(thunk(70), st + 0.45, 0.06)
        elif kind == "crunch": add(brush(arg + 3, 0.2), st, 0.10)
        elif kind == "flump": add(thunk(60), st, 0.10); add(whoosh(0.4, 11), st, 0.04)
        elif kind == "swish": add(whoosh(0.3, 20 + arg % 4), st, 0.04)
        elif kind == "chime": chimes(st, 0.035)
        elif kind == "ding": add(glock(N["B6"], 0.6), st, 0.05)
        elif kind == "rattle":
            for j in range(5): add(wood(j % 2 == 0), st + j * 0.05, 0.04)
        elif kind == "scribble": add(brush(arg, 0.22), st, 0.035)
        elif kind == "tick": add(wood(arg == 0), st, 0.14)
        elif kind == "breath": add(whoosh(1.2, 31, 30), st, 0.05); add(whoosh(1.2, 32, 30), st + 1.3, 0.04)
        elif kind == "star": add(glock(N["E6"] + [0, 4, 7][arg], 0.5), st, 0.05)
        elif kind == "bells":
            for j in range(6): add(jingle(j), st + j * 0.06, 0.07)
            for j, m in enumerate(("E5", "G#5", "B5", "E6", "G#6")): add(glock(N[m], 0.6), st + j * 0.06, 0.045)
        elif kind == "snip": add(shaker(3, 0.05), st, 0.08); add(slide(0.25, 1200, 400), st + 0.03, 0.02)
        elif kind == "ping": add(glock(N["E5"] + [0, 4, 7, 12][arg], 0.6), st, 0.06)
        elif kind == "tada": tada(st, 1.0 + 0.2 * arg)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(ocarina(N[m], 0.4), L["syl"][k], 0.10)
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




# ---------------------------------------------------------------- Christmas Eve waiting kit (NEW original designs)
STRIP_Y = 300
NIGHT_TOP, NIGHT_BOT = (20, 28, 80), (70, 70, 150)
LINK_COL = [RED, GREEN]

def link_draw(d, x, y, k, s=1.0, col=None, a=255, ghost=False):
    """one paper-chain link: even k = ring seen face-on, odd k = ring seen edge-on (narrow)."""
    c = col or LINK_COL[k % 2]
    c = c + (a,) if len(c) == 3 else c
    if ghost:
        for ang in range(0, 360, 30):
            d.arc([x - 46 * s, y - 28 * s, x + 46 * s, y + 28 * s], ang, ang + 16, fill=(150, 150, 175, a), width=int(6 * s))
        return
    if k % 2 == 0:
        d.ellipse([x - 46 * s, y - 28 * s, x + 46 * s, y + 28 * s], outline=darker(c[:3], 40) + (a,), width=int(17 * s))
        d.ellipse([x - 44 * s, y - 26 * s, x + 44 * s, y + 26 * s], outline=c, width=int(13 * s))
        d.arc([x - 40 * s, y - 24 * s, x + 40 * s, y + 20 * s], 200, 300, fill=lighter(c[:3], 70) + (a,), width=int(4 * s))
    else:
        d.rounded_rectangle([x - 13 * s, y - 34 * s, x + 13 * s, y + 34 * s], int(13 * s), fill=darker(c[:3], 25) + (a,))
        d.rounded_rectangle([x - 8 * s, y - 30 * s, x + 6 * s, y + 30 * s], int(8 * s), fill=c)

N_LINKS = 11
def chain_pt(k, x0=150, x1=930, y0=560, sag=90):
    x = x0 + (x1 - x0) * k / (N_LINKS - 1)
    return x, y0 + sag * math.sin(math.pi * (x - x0) / (x1 - x0))

def draw_chain(img, t, times=None, x0=150, x1=930, y0=560, sag=90, s=1.0, hl=None):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # hanging pins at both ends
    for x in (x0 - 50 * s, x1 + 50 * s):
        d.ellipse([x - 10, y0 - 10, x + 10, y0 + 10], fill=(200, 60, 60, 255))
    order = list(range(0, N_LINKS, 2)) + list(range(1, N_LINKS, 2))   # faces under the edge-on links
    for k in order:
        x, y = chain_pt(k, x0, x1, y0, sag)
        if times is not None:
            if k >= len(times): continue
            p = pop_in(t, times[k], 0.35)
            if p <= 0: continue
            if k == N_LINKS - 1:      # the red link flies in from Pip's flipper
                q = smooth(min(1, (t - times[k]) / 0.45))
                x, y = 330 + (x - 330) * q, 1000 + (y - 1000) * q - 160 * math.sin(math.pi * q)
            link_draw(d, x, y, k, s * min(1.15, p))
        else:
            link_draw(d, x, y, k, s)
    img.alpha_composite(lay)
    if hl is not None:
        x, y = chain_pt(hl[0], x0, x1, y0, sag)
        ring_hl(img, t, hl[1], hl[2], x, y, 66 * s, YEL)

# ---- room backgrounds
WALL = {"morning": ((250, 236, 214), (242, 222, 198)), "afternoon": ((255, 222, 182), (246, 200, 160)),
        "night": ((62, 62, 118), (46, 44, 92)), "xmas": ((255, 242, 222), (252, 230, 206))}
def window_view(tod, w, h):
    if tod == "night":
        v = vgrad((14, 20, 64), (44, 50, 120), w, h).convert("RGBA")
    elif tod == "afternoon":
        v = vgrad((255, 170, 140), (255, 220, 170), w, h).convert("RGBA")
    else:
        v = vgrad((120, 190, 255), (200, 232, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(v)
    if tod != "night":
        cloud(d, w * 0.3, h * 0.25, 0.7); cloud(d, w * 0.75, h * 0.18, 0.5)
    gy = h * 0.72
    pine(d, w * 0.18, gy + 10, 0.55, (40, 110, 90) if tod != "night" else (24, 50, 70))
    pine(d, w * 0.8, gy + 20, 0.7, (40, 110, 90) if tod != "night" else (24, 50, 70))
    d.ellipse([-80, gy - 30, w + 80, h + 120], fill=(244, 248, 255) if tod != "night" else (150, 160, 210))
    return v

def draw_window(img, tod, box):
    x0, y0, x1, y1 = box
    img.alpha_composite(window_view(tod, x1 - x0, y1 - y0), (x0, y0))
    d = ImageDraw.Draw(img)
    fr = (255, 255, 255) if tod != "night" else (190, 190, 225)
    d.rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], outline=fr, width=22)
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=fr, width=14)
    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=fr, width=14)
    d.rectangle([x0 - 40, y1 + 14, x1 + 40, y1 + 40], fill=fr)
    # little snow drifts on the sill outside
    d.ellipse([x0 + 10, y1 - 22, x0 + 160, y1 + 10], fill=WHITE)
    d.ellipse([x1 - 150, y1 - 18, x1 - 10, y1 + 10], fill=WHITE)

@functools.lru_cache(None)
def room_bg(tod, window=None):
    top, bot = WALL[tod]
    img = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(img)
    # wallpaper: soft stripes + tiny stars
    for x in range(0, W, 120):
        d.rectangle([x, 0, x + 46, 1160], fill=darker(top, 8))
    rng = random.Random(4)
    for k in range(40):
        x, y = rng.uniform(20, 1060), rng.uniform(430, 1120)
        d.polygon(star_pts(x, y, 9, 0.45, 0.2), fill=darker(top, 22))
    if window: draw_window(img, tod, window)
    # skirting + wooden floor
    d.rectangle([0, 1150, W, 1178], fill=(255, 255, 255) if tod != "night" else (120, 120, 170))
    fl = WOOD if tod != "night" else (96, 70, 80)
    d.rectangle([0, 1178, W, H], fill=fl)
    for y in range(1178, H, 64):
        d.line([(0, y), (W, y)], fill=darker(fl, 25), width=3)
        off = 140 if (y // 64) % 2 else 0
        for x in range(off, W, 280): d.line([(x, y), (x, y + 64)], fill=darker(fl, 25), width=3)
    # round rug
    d.ellipse([170, 1190, 910, 1290], fill=(220, 80, 90) if tod != "night" else (120, 60, 90))
    d.ellipse([220, 1200, 860, 1280], fill=(240, 120, 120) if tod != "night" else (140, 80, 110))
    return img

def snow_in_box(img, t, box, amt=0.6, seed=3):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    snowfall(lay, t, amt, seed, box[1], box[3])
    img.alpha_composite(lay.crop(box), box[:2])

def tint_night(img, amt=0.0):
    if amt <= 0: return img
    ov = Image.new("RGBA", img.size, (20, 24, 70, int(150 * amt)))
    img.alpha_composite(ov); return img

# ---- tear-off calendar
def calendar(img, t, x, y, s=1.0, tear_t=0.25):
    d = ImageDraw.Draw(img)
    w2, h2 = 150 * s, 175 * s
    d.rounded_rectangle([x - w2 - 8, y - h2 - 8, x + w2 + 8, y + h2 + 8], 22, fill=(120, 80, 60))
    d.rounded_rectangle([x - w2, y - h2, x + w2, y + h2], 18, fill=WHITE)
    d.rounded_rectangle([x - w2, y - h2, x + w2, y - h2 + 90 * s], 18, fill=RED)
    d.rectangle([x - w2, y - h2 + 60 * s, x + w2, y - h2 + 90 * s], fill=RED)
    outlined(d, (x, y - h2 + 46 * s), "DECEMBER", font(int(44 * s), True), WHITE, stroke=darker(RED, 60), sw=3, anchor="mm")
    outlined(d, (x, y + 20 * s), "24", font(int(150 * s), True), GREEN, stroke=WHITE, sw=2, anchor="mm")
    outlined(d, (x, y + 128 * s), "CHRISTMAS EVE", font(int(30 * s), True), RED, stroke=WHITE, sw=2, anchor="mm")
    # the "23" page tears off and flies away
    q = (t - tear_t) / 0.7
    if q < 1:
        pg = Image.new("RGBA", (int(2 * w2), int(2 * h2 - 90 * s)), (0, 0, 0, 0)); pd = ImageDraw.Draw(pg)
        pd.rectangle([0, 0, pg.width, pg.height], fill=(250, 250, 245))
        outlined(pd, (pg.width / 2, pg.height / 2 - 10 * s), "23", font(int(150 * s), True), (150, 150, 160), stroke=WHITE, sw=2, anchor="mm")
        if q > 0:
            pg = pg.rotate(-50 * q, resample=Image.BICUBIC, expand=True)
            comp(img, pg, x - pg.width / 2 + 420 * q, y - h2 + 90 * s - 200 * q * q - 40 + 600 * q * q)
        else:
            comp(img, pg, x - w2, y - h2 + 90 * s)
    for k in (-1, 1):
        d.ellipse([x + k * 80 * s - 10, y - h2 - 20, x + k * 80 * s + 10, y - h2 + 2], fill=(80, 80, 90))

def q_marks(img, t, t0, x, y, n=3, dur=1.4, col=YEL):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img)
    for k in range(n):
        st = t0 + k * 0.18
        p = pop_in(t, st, 0.3)
        if p <= 0: continue
        fade = 1 - max(0, (t - t0 - dur + 0.3) / 0.3)
        if fade <= 0: continue
        xx = x + (k - 1) * 90; yy = y - 40 * k % 80 - 30 * (t - st)
        outlined(d, (xx, yy), "?", font(max(10, int(80 * min(1.15, p) * fade)), True), col, stroke=DEEP, sw=7, anchor="mm")

def nope_sign(img, t, th, x, y):
    st = notyet_t(th)
    if not (st <= t < st + 1.6): return
    q = (t - st) / 1.6
    p = ease_back(min(1, (t - st) / 0.3)) * (1 - smooth(max(0, q - 0.8) / 0.2))
    if p <= 0.02: return
    sg = Image.new("RGBA", (440, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(sg)
    sd.rounded_rectangle([10, 10, 430, 160], 34, fill=WHITE, outline=RED, width=10)
    outlined(sd, (220, 88), "NOT YET!", font(78, True), RED, stroke=DEEP, sw=5, anchor="mm")
    sg = sg.resize((max(1, int(440 * p)), max(1, int(170 * p))), Image.LANCZOS)
    ang = 8 * math.sin((t - st) * 14) * (1 - min(1, q * 1.4))
    put(img, sg, x, y, ang)

def shake_lean(t, th):
    st = notyet_t(th)
    if not (st <= t < st + 0.9): return 0
    return 9 * math.sin((t - st) * 18) * (1 - (t - st) / 0.9)

# ---- snow scene
@functools.lru_cache(None)
def garden_bg():
    img = vgrad((110, 180, 250), (200, 232, 255)).convert("RGBA")
    d = ImageDraw.Draw(img)
    cloud(d, 760, 520, 0.9); cloud(d, 320, 460, 0.6)
    for x, s in ((620, 0.9), (760, 1.1), (940, 0.8), (1050, 1.0)): pine(d, x, 1120, s)
    # house wall + door on the left
    d.rectangle([-20, 560, 330, 1160], fill=(250, 214, 170))
    d.polygon([(-40, 580), (370, 580), (170, 430)], fill=(190, 70, 70))
    d.polygon([(-40, 580), (370, 580), (350, 560), (170, 410), (-20, 560)], fill=(245, 250, 255))
    d.rectangle([60, 840, 250, 1160], fill=(140, 80, 50))
    d.rectangle([110, 640, 230, 760], fill=(150, 200, 250)); d.line([(170, 640), (170, 760)], fill=WHITE, width=8)
    d.rectangle([100, 760, 240, 776], fill=WHITE)
    snow_ground(d, 1130, (244, 248, 255), 3)
    rng = random.Random(5)
    for k in range(30):
        x, y = rng.uniform(0, W), rng.uniform(1150, 1900)
        sparkle4(d, x, y, rng.uniform(4, 9), (205, 225, 250))
    return img

def door(img, t, open_q):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 60, 840, 250, 1160
    if open_q <= 0:
        d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1], fill=(40, 130, 80))
        d.ellipse([x1 - 46, 1000, x1 - 26, 1020], fill=GOLD)
        # wreath
        d.ellipse([125, 880, 185, 940], outline=(30, 120, 60), width=14); d.ellipse([148, 930, 162, 944], fill=RED)
    else:
        d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1], fill=(255, 220, 150))
        w = (x1 - x0 - 16) * (1 - open_q * 0.82)
        d.polygon([(x0 + 8, y0 + 8), (x0 + 8 + w, y0 + 8 + 20 * open_q), (x0 + 8 + w, y1 - 6 * open_q), (x0 + 8, y1)], fill=(40, 130, 80))

@functools.lru_cache(None)
def snowfield_bg():
    img = Image.new("RGBA", (W, H), (236, 244, 255, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(8)
    for k in range(70):
        x, y = rng.uniform(0, W), rng.uniform(400, 1900)
        r = rng.uniform(30, 90)
        d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(226, 236, 252))
    for k in range(50):
        sparkle4(d, rng.uniform(0, W), rng.uniform(400, 1900), rng.uniform(4, 9), WHITE)
    # little footprints leading in
    for k in range(7):
        x = 100 + k * 60; y = 1180 - k * 50 + (12 if k % 2 else -12)
        d.ellipse([x - 12, y - 18, x + 12, y + 18], fill=(196, 212, 240))
    return img

ANGEL_C = (196, 214, 244)
def angel_print(img, cx, cy, sc, sweep, a=255):
    """the snow-angel imprint: body hollow + two wing fans covering the flapped range (sweep 0..1)."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = ANGEL_C + (a,)
    if sweep > 0:
        for side in (-1, 1):
            amin, amax = 20, 20 + 100 * sweep
            pts = [(cx + side * 95 * sc, cy - 60 * sc)]
            for j in range(13):
                ang = math.radians(amin + (amax - amin) * j / 12)
                pts.append((cx + side * (95 * sc + 190 * sc * math.sin(ang)), cy - 60 * sc + 190 * sc * math.cos(ang)))
            d.polygon(pts, fill=c)
    d.ellipse([cx - 128 * sc, cy - 200 * sc, cx + 128 * sc, cy + 190 * sc], fill=c)
    d.ellipse([cx - 100 * sc, cy + 160 * sc, cx + 100 * sc, cy + 230 * sc], fill=c)
    img.alpha_composite(lay)

# ---- drawing scene
PAPER = (470, 460, 1010, 980)
def tree_path():
    x0, y0, x1, y1 = PAPER
    cx = (x0 + x1) / 2 - 20
    base = y1 - 90
    pts = [(cx - 25, base + 40), (cx - 25, base), (cx - 170, base), (cx - 70, base - 110), (cx - 140, base - 110),
           (cx - 40, base - 220), (cx - 100, base - 220), (cx, base - 330), (cx + 100, base - 220), (cx + 40, base - 220),
           (cx + 140, base - 110), (cx + 70, base - 110), (cx + 170, base), (cx + 25, base), (cx + 25, base + 40), (cx - 25, base + 40)]
    return pts
def star_path():
    cx, cy = (PAPER[0] + PAPER[2]) / 2 - 20, PAPER[3] - 90 - 330 - 40
    p = star_pts(cx, cy, 62, 0.42, 0.0)
    return p + [p[0]]

def path_partial(pts, q):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(seg) * q; out = [pts[0]]
    for i, s in enumerate(seg):
        if L <= 0: break
        if L >= s: out.append(pts[i + 1]); L -= s
        else:
            f = L / s; out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); L = 0
    return out

def crayon_line(d, pts, col, w=14):
    if len(pts) < 2: return
    d.line(pts, fill=col, width=w, joint="curve")
    for x, y in pts: d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col)

def crayon_spr(col, k=1.0):
    def f(d, s):
        d.rounded_rectangle([0, 14 * s, 26 * s, 120 * s], int(6 * s), fill=col)
        d.polygon([(0, 16 * s), (26 * s, 16 * s), (13 * s, 0)], fill=lighter(col, 30))
        d.rectangle([0, 40 * s, 26 * s, 52 * s], fill=darker(col, 50)); d.rectangle([0, 90 * s, 26 * s, 102 * s], fill=darker(col, 50))
    return aa_layer((int(28 * k), int(122 * k)), lambda d, ss: f(d, ss * k))

def draw_paper(img, t, tq, sq, fill_on=False):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = PAPER
    d.rectangle([x0 + 10, y0 + 12, x1 + 10, y1 + 12], fill=(200, 170, 140))
    d.rectangle([x0, y0, x1, y1], fill=(255, 255, 252))
    for cx, cy in ((x0 + 20, y0 + 10), (x1 - 20, y0 + 10), (x0 + 20, y1 - 10), (x1 - 20, y1 - 10)):
        d.polygon([(cx - 34, cy - 12), (cx + 30, cy - 18), (cx + 34, cy + 12), (cx - 30, cy + 18)], fill=(255, 240, 180))
    tp = tree_path()
    if fill_on: d.polygon(tp, fill=(150, 225, 150))
    crayon_line(d, path_partial(tp, tq), GREEN, 15)
    if tq >= 1:
        d.rectangle([tp[0][0] + 6, tp[1][1] + 6, tp[-2][0] - 6, tp[0][1] - 4], fill=(150, 96, 58))
    sp = star_path()
    if fill_on and sq >= 1: d.polygon(sp, fill=(255, 236, 120))
    crayon_line(d, path_partial(sp, sq), (245, 185, 0), 14)
    return path_partial(tp, tq)[-1] if 0 < tq < 1 else (path_partial(sp, sq)[-1] if 0 < sq < 1 else None)

def crayon_box(img, t, x, bottom, open_t):
    d = ImageDraw.Draw(img)
    cols = [RED, (255, 200, 0), GREEN, BLUE, PURP]
    p = smooth((t - open_t) / 0.6)
    for k, c in enumerate(cols):
        ang = (k - 2) * 16 * p
        lift = 70 * p + (8 if k % 2 else 0)
        spr = crayon_spr(c, 1.0)
        cx, cy = x + (k - 2) * 28 + math.sin(math.radians(ang)) * 50, bottom - 120 - lift
        if k == 2 and t > wi("draw", 2, 0) - 0.3: continue       # the green crayon is in Pip's flipper
        put(img, spr, cx, cy, -ang)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 90, bottom - 140, x + 90, bottom], 14, fill=(255, 196, 40))
    d.rounded_rectangle([x - 90, bottom - 140, x + 90, bottom - 110], 10, fill=(240, 120, 40))
    outlined(d, (x, bottom - 60), "CRAYONS", font(32, True), WHITE, stroke=(200, 80, 30), sw=4, anchor="mm")

def pendulum_clock(img, t, x, y, swing=1.0, big=0.0):
    d = ImageDraw.Draw(img)
    # pendulum (behind) swinging once per beat
    ang = math.radians((16 + 10 * big) * math.sin(math.pi * t / (2 * E)) * swing)
    px, py = x + 300 * math.sin(ang), y + 300 * math.cos(ang)
    d.rounded_rectangle([x - 70, y + 60, x + 70, y + 340], 30, fill=(150, 96, 58))
    d.rounded_rectangle([x - 50, y + 80, x + 50, y + 320], 22, fill=(250, 226, 190))
    d.line([(x, y), (px, py - 30)], fill=GOLD, width=8)
    d.ellipse([px - 30, py - 60, px + 30, py], fill=GOLD, outline=darker(GOLD, 60), width=4)
    # clock face
    r = 110
    d.ellipse([x - r - 16, y - r - 16, x + r + 16, y + r + 16], fill=(150, 96, 58))
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for k in range(12):
        a = k * math.pi / 6
        rr = 12 if k % 3 == 0 else 6
        d.ellipse([x + math.sin(a) * (r - 20) - rr / 2, y - math.cos(a) * (r - 20) - rr / 2,
                   x + math.sin(a) * (r - 20) + rr / 2, y - math.cos(a) * (r - 20) + rr / 2], fill=DEEP)
    # smiling clock face (friendly)
    for k in (-1, 1): d.ellipse([x + k * 34 - 9, y - 30, x + k * 34 + 9, y - 10], fill=DEEP)
    d.arc([x - 32, y + 4, x + 32, y + 50], 20, 160, fill=DEEP, width=6)
    hm = t * 0.5
    d.line([(x, y), (x + math.sin(hm) * 70, y - math.cos(hm) * 70)], fill=RED, width=8)
    d.line([(x, y), (x + math.sin(hm / 12 + 2) * 46, y - math.cos(hm / 12 + 2) * 46)], fill=DEEP, width=10)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=RED)

# ---- night props
def cushion_bed(img, x, ground, front=False, q=1.0):
    d = ImageDraw.Draw(img)
    if not front:
        d.ellipse([x - 300, ground - 120, x + 300, ground + 70], fill=(150, 110, 210))
        d.ellipse([x - 270, ground - 100, x + 270, ground + 40], fill=(180, 140, 235))
    else:
        # patchwork quilt (pulled up to Pip's tummy)
        top = ground - 150 * q
        cols = [(255, 150, 170), (130, 200, 255), (255, 220, 110), (150, 220, 150)]
        pts_top = [(x - 250 + k * 50, top + 14 * math.sin(k * 1.3)) for k in range(11)]
        poly_pts = pts_top + [(x + 270, ground + 40), (x - 270, ground + 40)]
        d.polygon(poly_pts, fill=(255, 245, 235))
        for i in range(10):
            for j in range(3):
                xa = x - 250 + i * 50; ya = top + 10 + j * 60
                if ya + 50 > ground + 40: continue
                d.rounded_rectangle([xa + 4, ya + 4, xa + 46, min(ya + 56, ground + 30)], 8, fill=cols[(i + j) % 4])
        d.line(pts_top, fill=WHITE, width=10)

def zzz(img, t, t0, x, y):
    if t < t0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        ph = ((t - t0) * 0.7 + k / 3) % 1
        outlined(d, (x + 40 * ph + 20 * k, y - 160 * ph), "z", font(int(40 + 30 * ph), True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def big_moon(d, x, y, r=70):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 200))
    d.ellipse([x - r * 0.45, y - r * 0.5, x - r * 0.1, y - r * 0.15], fill=(240, 228, 180))
    d.ellipse([x + r * 0.2, y + r * 0.1, x + r * 0.5, y + r * 0.4], fill=(240, 228, 180))
    for k in (-1, 1): d.arc([x + k * 24 - 12, y - 6, x + k * 24 + 12, y + 10], 200, 340, fill=(150, 130, 90), width=5)
    d.arc([x - 20, y + 10, x + 20, y + 40], 20, 160, fill=(150, 130, 90), width=5)

def present(d, x, bottom, w, h, col, rib):
    d.rectangle([x - w / 2, bottom - h, x + w / 2, bottom], fill=col)
    d.rectangle([x - 9, bottom - h, x + 9, bottom], fill=rib)
    d.rectangle([x - w / 2, bottom - h * 0.55 - 9, x + w / 2, bottom - h * 0.55 + 9], fill=rib)
    d.ellipse([x - 34, bottom - h - 24, x - 2, bottom - h + 4], outline=rib, width=8)
    d.ellipse([x + 2, bottom - h - 24, x + 34, bottom - h + 4], outline=rib, width=8)

def xmas_tree(img, t, x, base, s=1.3):
    d = ImageDraw.Draw(img)
    pine(d, x, base, s, (40, 140, 80), snow=False)
    rng = random.Random(3)
    cols = [RED, GOLD, PIPC, PINK]
    for k in range(14):
        yy = base - rng.uniform(70, 380) * s
        lvl = (base - yy) / s
        half = (120 - 0.26 * (lvl - 40)) * s * 0.8
        xx = x + rng.uniform(-half, half)
        c = cols[k % 4]
        d.ellipse([xx - 14, yy - 14, xx + 14, yy + 14], fill=c); d.ellipse([xx - 7, yy - 9, xx - 1, yy - 3], fill=WHITE)
    st = 1 + 0.08 * math.sin(t * 4)
    d.polygon(star_pts(x, base - 425 * s, 44 * s * st, 0.45), fill=YEL)

# ---------------------------------------------------------------- WAITING CHAIN strip
def strip_x(k): return 250 + k * 150
def draw_strip(img, t, final=False):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = STRIP_Y
    sn = snip_times()
    d.rounded_rectangle([150, y - 58, 930, y + 58], 40, fill=(255, 255, 255, 150))
    order = [0, 2, 1, 3]
    for k in order:
        x = strip_x(k)
        gone = t >= sn[3 - k] or final
        if gone:
            q = (t - sn[3 - k]) / 0.8
            if final or q >= 1:
                link_draw(d, x, y, k, 0.9, ghost=True, a=200)
                continue
            link_draw(d, x, y + 300 * q * q, k, 0.95, a=int(255 * (1 - q)))
            continue
        link_draw(d, x, y, k, 1.0)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    # the Christmas star at the end of the chain
    lit = t >= sn[3] or final
    sx = 850
    if lit: glows(img, [(sx, y, 110, (255, 220, 90), 140)])
    d = ImageDraw.Draw(img)
    d.polygon(star_pts(sx, y, 50 * (1 + (0.1 * math.sin(t * 6) if lit else 0)), 0.45), fill=YEL if lit else (205, 200, 190), outline=DEEP)
    for k, st in enumerate(sn):
        if st <= t < st + 0.7 and not final:
            burst2(img, t, st, "SNIP!" if k < 3 else "", strip_x(3 - k), y + 110, RED, 0.7, 52, WHITE)
    left = sum(1 for st in sn if t < st) if not final else 0
    txt = f"{left} MORE TO GO!" if left > 1 else ("1 MORE TO GO!" if left == 1 else "IT'S CHRISTMAS!")
    if not final:
        outlined(d, (540, y + 82), txt, font(34, True), WHITE if left else YEL, stroke=DEEP, sw=5, anchor="mm")

LABEL = {"chain": "1. MAKE A PAPER CHAIN", "snow": "2. MAKE A SNOW ANGEL", "draw": "3. DRAW & BREATHE", "night": "4. GOODNIGHT, PIP!"}
SUB = {"chain": ["Not yet! Let's make something!", "Loop by loop!", "A pattern: red, green...", "Red comes next!"],
       "snow": ["Not yet! Let's play outside!", "Crunch, crunch, snow!", "Flap, flap, flap!", "A snow angel!"],
       "draw": ["Not yet! Let's draw!", "Crayons out!", "A tree and a star!", "Breathe in... and out!"],
       "night": ["Not yet! Bedtime soon!", "Hello, moon and stars!", "Close your eyes... zzz", "MERRY CHRISTMAS!"]}
def role_at(th, t):
    r = 0
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = LABEL[th]
    col = TCOL[th]
    if th == "night" and t >= morning_t(): txt, col = "IT'S CHRISTMAS DAY!", RED
    f = fit_font(d, txt, int(84 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), txt, f, col, stroke=DEEP if col != RED else WHITE, sw=12, anchor="mm")
    if col == RED: outlined(d, (540, 92), txt, f, col, stroke=DEEP, sw=6, anchor="mm")
    role = role_at(th, t)
    sub = SUB[th][role]
    outlined(d, (540, 184), sub, fit_font(d, sub, 58, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"is": WHITE, "christmas": RED, "yet": YEL, "not": PINK, "pip": PIPC, "loop": RED, "paper": WARM, "chain": GREEN,
        "red": RED, "green": GREEN, "next": YEL, "one": RED, "yay": YEL, "out": ICE, "go": ICE, "snow": ICE, "lie": MINT,
        "flat": MINT, "flap": PIPC, "arms": PIPC, "look": YEL, "angel": ICE, "hello": PINK, "crayons": ORANGE, "here": YEL,
        "draw": LEAF, "tree": GREEN, "star": YEL, "tick": WARM, "tock": WARM, "big": MINT, "deep": MINT, "breath": MINT,
        "moon": YEL, "stars": YEL, "snuggle": BUNC, "close": BUNC, "eyes": BUNC, "morning": ORANGE, "yes": YEL, "day": GREEN,
        "waiting": PIPC, "fun": YEL, "merry": RED, "friends": PINK, "you": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), WHITE)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def wave_flip(t, on):
    if not on: return None
    return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60

def refrain_fx(img, t, th, px, head_y):
    q_marks(img, t, wi(th, 0, 0), px, head_y - 40, 3, 1.3)
    nope_sign(img, t, th, px + (230 if px < 540 else -230), head_y - 20)

def scene_intro(t):
    img = room_bg("morning", (640, 500, 980, 860)).copy()
    snow_in_box(img, t, (640, 500, 980, 860))
    calendar(img, t, 330, 730, 1.0, 0.25)
    joy = t >= TITLE_T[-1]
    pip_std(img, t, 800, GROUND, 0.6, flip=120 if joy else None, joy=joy, lean=-6 if t < 0.9 else 0)
    q_marks(img, t, 0.1, 800, 900, 3, 1.6)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        s1 = "IS IT CHRISTMAS"
        outlined(d, (540, 120), s1, fit_font(d, s1, int(112 * sc), 1010), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 122), s1, fit_font(d, s1, int(112 * sc), 1010), RED, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 250), "YET, PIP?", fit_font(d, "YET, PIP?", int(116 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "A Christmas Eve story-song!"
        outlined(d, (540, 360), s3, fit_font(d, s3, int(54 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        p = 0.6 + 0.4 * ease_back(min(1, t / 0.35))
        s = "Is it Christmas yet?"
        outlined(d, (540, 190), s, fit_font(d, s, int(104 * p), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t >= 2 * BAR - 0.9:
        sound_bubble(img, t, 2 * BAR - 0.8, "LET'S WAIT!", 640, 900, RED, 0.8, 58)
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def scene_chain(t):
    th = "chain"
    img = room_bg("morning").copy()
    d = ImageDraw.Draw(img)
    lt = link_times()
    hl = None
    for k, w in enumerate((0, 2, 4, 6)):
        st = wi(th, 2, w)
        if st <= t < st + 0.5: hl = (6 + k, st, st + 0.5)
    # "?" slot pulses until the red link arrives
    q0, q1 = wt1(th, 3, "what"), lt[10]
    if q0 - 0.1 <= t < q1 + 0.2:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        x, y = chain_pt(10)
        link_draw(ld, x, y, 10, 1.3 + 0.1 * math.sin(t * 9), ghost=True, a=255)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        outlined(d, (x, y + 4), "?", font(64, True), YEL, stroke=DEEP, sw=6, anchor="mm")
    draw_chain(img, t, lt, s=1.3, sag=110, hl=hl)
    # choices: red or green link? (line 4 "What comes next?")
    if q0 <= t < q1 + 0.1:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        p = pop_in(t, q0, 0.35)
        link_draw(ld, 600, 870, 0, 1.4 * min(1.1, p), RED)
        link_draw(ld, 820, 870, 0, 1.4 * min(1.1, p), GREEN)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        outlined(d, (710, 872), "or", font(48, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    making = line_t(th, 1) - 0.1 <= t < line_e(th, 2) + 0.3
    yay = wt1(th, 3, "yay")
    joy = t >= yay - 0.1
    ret, tilt = pip_std(img, t, 330, GROUND, 0.66, flip=(60 if making and (t * 4) % 1 < 0.5 else (120 if joy else None)), joy=joy,
                        lean=shake_lean(t, th))
    draw_bunny(img, t, 840, GROUND, 0.82, arms="up" if joy or making else "down", hop=hop_arc(t, [yay, yay + 2 * E], 0.38, 50))
    refrain_fx(img, t, th, 330, 920)
    burst2(img, t, lt[10], "RED!", 860, 760, RED, 0.9, 80, WHITE)
    confetti(img, t, yay, 2.2, 30, 3, 420)
    draw_label(img, t, th)
    return img

def scene_snow(t):
    th = "snow"
    top_t = line_t(th, 2) - 0.25
    if t < top_t:
        img = garden_bg().copy()
        snowfall(img, t, 0.5, 5, 420, 1150)
        out_t = line_t(th, 1) - 0.35
        door(img, t, smooth((t - out_t) / 0.4))
        # Pip hops out of the door on "out / go / snow"
        hops = [wt1(th, 1, w) for w in ("out", "go", "snow")]
        if t < out_t:
            px = 540
        else:
            q = smooth((t - out_t) / max(0.1, (hops[-1] + 0.3 - out_t)))
            px = 150 + (540 - 150) * q
        if t < out_t: px = 540
        pip_std(img, t, px, GROUND, 0.66, lift=hop_arc(t, hops, 0.38, 70), lean=shake_lean(t, th),
                flip=120 if t >= hops[-1] else None, joy=t >= hops[-1])
        if t >= hops[0] + 0.3:
            cx = 150 + (760 - 150) * smooth((t - hops[0] - 0.3) / 1.2)
            draw_chick(img, t, cx, GROUND, 0.7, wing=True, hop=hop_arc(t, [h + 0.3 for h in hops], 0.35, 40))
        for k, st in enumerate(hops): burst2(img, t, st, "CRUNCH!", [300, 520, 760][k], 860, ICE, 0.6, 60, DEEP)
        refrain_fx(img, t, th, 540, 920)
        draw_label(img, t, th)
        return img
    # bird's-eye view: Pip lies on his back in the snow and flaps
    img = snowfield_bg().copy()
    lie = wt1(th, 2, "lie")
    fl = flap_times()
    look = wt1(th, 3, "look")
    cx, cy, sc = 540, 830, 0.95
    sweep = 0.0
    if t >= fl[0]: sweep = min(1, (t - fl[0]) / (fl[-1] - fl[0] + 0.3))
    angel_print(img, cx, cy + 10, sc, sweep if t < look else 1.0)
    if t >= look:
        twinkles(img, t, look, (250, 480, 830, 1150), 14, 2.4, 4)
        # Pip has hopped up and stands beside his angel, waving
        q = smooth((t - look) / 0.35)
        hello = wt1(th, 3, "hello")
        draw_pip(img, t, 880, 1235, 0.55, bob_amp=10, flip_override=wave_flip(t, t >= hello - 0.1) or 120, joy=True)
        draw_chick(img, t, 170, 1235, 0.65, wing=True, hop=hop_arc(t, [hello], 0.38, 40))
        burst2(img, t, look, "SNOW ANGEL!", 540, 560, (90, 150, 240), 1.6, 92, WHITE)
    else:
        # lying on his back (front view from above), flippers sweep up and down
        flapping = t >= fl[0]
        fa = 50 + 50 * math.sin(math.pi * (t - fl[0]) / (2 * E) * 2 - math.pi / 2) if flapping else -15
        drop = smooth((t - lie) / 0.35) if t >= lie - 0.2 else 0
        s2 = sc * (1.08 - 0.08 * drop)
        spr = pip_sprite(int(round(fa / 5)) * 5, False, False, True)
        paste_rot(img, spr, cx, cy + 220 * s2, 0, s2)
        if flapping and int((t - fl[0]) / (2 * E)) % 2 == 0:
            burst2(img, t, fl[0] + int((t - fl[0]) / (2 * E)) * 2 * E, "FLAP!", 860 if int((t - fl[0]) / (2 * E)) % 4 == 0 else 220, 560, PIPC, 0.6, 64, WHITE)
        d = ImageDraw.Draw(img)
        if t < fl[0]:
            outlined(d, (540, 1150), "Bird's-eye view!", font(48, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    draw_label(img, t, th)
    return img

def scene_draw(t):
    th = "draw"
    img = room_bg("afternoon").copy()
    # warm sunbeam
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(0, 420), (260, 420), (760, 1240), (300, 1240)], fill=(255, 240, 200, 40)); img.alpha_composite(lay)
    t0t, t1t = wi(th, 2, 0), wi(th, 2, 3)
    t0s, t1s = wi(th, 2, 4), line_e(th, 2) + 0.2
    tq = prog(t, t0t, t1t - t0t + 0.15); sq = prog(t, t0s, t1s - t0s)
    tip = draw_paper(img, t, tq, sq, fill_on=t >= t1s + 0.2)
    tick, tock = wt1(th, 3, "tick"), wt1(th, 3, "tock")
    big = window_amt(t, tick - 0.2, line_e(th, 3) + 0.4, 0.3)
    pendulum_clock(img, t, 220, 560, 1.0, big)
    burst2(img, t, tick, "TICK!", 210, 470, WARM, 0.7, 64, DEEP)
    burst2(img, t, tock, "TOCK!", 210, 470, ORANGE, 0.7, 64, DEEP)
    cr = wt1(th, 1, "crayons")
    if t >= cr - 0.2:
        crayon_box(img, t, 820, 1215, cr)
    # breathing: tummy pose, body swells on "big deep breath", relaxes after
    bt = wt1(th, 3, "big")
    breathe = 0.0
    if t >= bt - 0.1:
        u = t - bt + 0.1
        breathe = smooth(u / 1.1) if u < 1.1 else max(0, 1 - smooth((u - 1.3) / 1.2))
    breathing = bt - 0.15 <= t < bt + 2.8
    drawing = t0t - 0.3 <= t < t1s + 0.3
    ret, tilt = pip_std(img, t, 330, GROUND, 0.66, flip=60 if drawing else None, lean=shake_lean(t, th) + (-6 if drawing else 0),
                        pose="tummy" if breathing else None, expr="calm" if breathe > 0.6 else None, sx=1 + 0.12 * breathe,
                        bob_amp=4 if breathing else 12)
    if breathing:
        d = ImageDraw.Draw(img)
        lab = "BREATHE IN..." if breathe > 0 and t < bt + 1.2 else "...AND OUT!"
        outlined(d, (330, 870), lab, font(50, True), MINT, stroke=DEEP, sw=6, anchor="mm")
    # the crayon tip follows the drawing; otherwise it rests in Pip's flipper
    if t >= t0t - 0.3 and t < t1s + 0.6:
        col = GREEN if t < t0s - 0.1 else (255, 200, 0)
        spr = crayon_spr(col, 1.1)
        if tip is not None:
            put(img, spr, tip[0] + 22, tip[1] - 54, -25)
        else:
            put(img, spr, 470, 1020, -40)
    refrain_fx(img, t, th, 330, 920)
    twinkles(img, t, t1s, (600, 380, 900, 640), 10, 1.6, 6)
    draw_label(img, t, th)
    return img

def scene_night(t):
    th = "night"
    mt = morning_t()
    if t >= mt:
        img = xmas_room(t)
        q = 1 - smooth((t - mt) / 0.5)
        if q > 0: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(255 * q))))
        pip_std(img, t, 330, GROUND, 0.68, flip=wave_flip(t, True), joy=True, lift=hop_arc(t, [mt + 0.1, wt1(th, 3, "christmas")], 0.4, 80))
        hop2 = wt1(th, 3, "christmas")
        if t >= hop2 - 0.3:
            draw_bunny(img, t, 560, GROUND, 0.78, arms="up", hop=hop_arc(t, [hop2, hop2 + 2 * E], 0.38, 50))
            draw_chick(img, t, 690, GROUND, 0.62, wing=True, hop=hop_arc(t, [hop2 + E, hop2 + 3 * E], 0.35, 40))
        burst2(img, t, mt + 0.05, "GOOD MORNING!", 540, 640, ORANGE, 1.1, 84, WHITE)
        confetti(img, t, hop2, 2.4, 34, 5, 420)
        draw_label(img, t, th)
        return img
    img = room_bg("night", (300, 470, 780, 880)).copy()
    d = ImageDraw.Draw(img)
    # moon rises inside the window, stars pop out on "stars are out"
    mo = wt1(th, 1, "moon")
    mq = smooth((t - mo + 0.3) / 1.4)
    win = Image.new("RGBA", (480, 410), (0, 0, 0, 0)); wd = ImageDraw.Draw(win)
    big_moon(wd, 330, 330 - 210 * mq, 62)
    for k, w in enumerate(("stars", "are", "out")):
        st = wt1(th, 1, w)
        for j in range(3):
            p = pop_in(t, st + j * 0.08, 0.3)
            if p > 0:
                rr = random.Random(k * 7 + j)
                sparkle4(wd, rr.uniform(30, 250), rr.uniform(30, 200), 16 * min(1.2, p) * (0.8 + 0.2 * math.sin(t * 5 + j)), (255, 250, 210))
    # clip the moon so it sits behind the bottom hills of the view
    mask = Image.new("L", win.size, 0); ImageDraw.Draw(mask).rectangle([0, 0, 480, 270], fill=255)
    win.putalpha(ImageChops.multiply(win.getchannel("A"), mask))
    comp(img, win, 300, 470)
    # redraw window frame bars over the moon
    d = ImageDraw.Draw(img)
    fr = (190, 190, 225)
    d.line([(540, 470), (540, 880)], fill=fr, width=14); d.line([(300, 675), (780, 675)], fill=fr, width=14)
    # lamp glow
    glows(img, [(950, 760, 260, (255, 210, 120), 70)])
    d = ImageDraw.Draw(img)
    d.rectangle([935, 820, 965, 1180], fill=(200, 170, 120)); d.polygon([(880, 820), (1020, 820), (990, 720), (910, 720)], fill=(255, 210, 120))
    draw_chain(img, t, None, 150, 930, 440, 30, 0.7)
    sn = wt1(th, 2, "snuggle")
    cushion_bed(img, 540, 1215)
    sleepy = t >= wt1(th, 2, "close") - 0.1
    if t < sn - 0.2:
        pip_std(img, t, 540, GROUND - 10, 0.66, lean=shake_lean(t, th), flip=120 if t >= mo else None)
        refrain_fx(img, t, th, 540, 920)
    else:
        ret, tilt = pip_std(img, t, 540, 1120, 0.66, bob_amp=3, flip=-15, expr="calm" if sleepy else None, lean=-4)
        cushion_bed(img, 540, 1215, front=True, q=smooth((t - sn) / 0.5))
        zzz(img, t, wt1(th, 2, "eyes") - 0.2, 660, 860)
    draw_bunny(img, t, 140, GROUND, 0.6, eyes_closed=t >= wt1(th, 2, "close"))
    img = img
    draw_label(img, t, th)
    return img

@functools.lru_cache(None)
def xmas_static():
    img = room_bg("xmas", (90, 500, 470, 860)).copy()
    d = ImageDraw.Draw(img)
    for x, w, h, c, r in ((700, 130, 110, RED, GOLD), (850, 110, 140, PIPC, WHITE), (980, 120, 90, GREEN, RED), (620, 90, 70, PINK, WHITE)):
        pass
    return img

def xmas_room(t):
    img = xmas_static().copy()
    xmas_tree(img, t, 840, 1180, 1.3)
    d = ImageDraw.Draw(img)
    for x, w, h, c, r in ((720, 120, 100, RED, GOLD), (880, 110, 130, PIPC, WHITE), (1010, 110, 85, GREEN, RED)):
        present(d, x, 1200, w, h, c, r)
    draw_chain(img, t, None, 150, 930, 440, 40, 0.75)
    # the crayon drawing is taped on the wall now
    d.rectangle([500, 520, 640, 680], fill=WHITE, outline=(220, 200, 170), width=4)
    d.polygon([(570, 545), (530, 650), (610, 650)], fill=(150, 225, 150), outline=GREEN)
    d.polygon(star_pts(570, 548, 16, 0.42), fill=(255, 220, 90))
    return img

def friends_line(img, t, xs, ground, scale, hops, joy):
    draw_bunny(img, t, xs[0], ground, 0.78 * scale, arms="up" if joy else "down", hop=hop_arc(t, hops, 0.38, 45))
    pip_std(img, t, xs[1], ground, 0.66 * scale, flip=wave_flip(t, joy), joy=joy, lift=hop_arc(t, hops, 0.4, 60))
    draw_chick(img, t, xs[2], ground, 0.62 * scale, wing=joy, hop=hop_arc(t, [h + E for h in hops], 0.35, 40))

def outro_t(): return 18 * BAR
CARDS = [("PAPER CHAIN", RED, ("outro", 0, "waiting")), ("SNOW ANGEL", (90, 150, 240), ("outro", 0, "fun")),
         ("DRAW & BREATHE", GREEN, ("outro", 1, "merry")), ("SLEEP TIGHT", PURP, ("outro", 1, "friends"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = xmas_room(t)
    marks = [wt1(*c[2]) for c in CARDS]
    hops = marks + [wt1("outro", 1, "you"), end_t + 0.2]
    friends_line(img, t, (210, 450, 640), GROUND, 1.0, hops, t >= marks[0] - 0.1)
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02 or t >= end_t: continue
        x = [285, 795, 285, 795][k]; y = [500, 500, 610, 610][k]
        dd = ImageDraw.Draw(img)
        f = fit_font(dd, txt, max(10, int(44 * min(1.15, p))), 420)
        tw_ = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw_ / 2 - 22, y - 42 * p, x + tw_ / 2 + 22, y + 42 * p], 24, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=5, anchor="mm")
    confetti(img, t, wt1("outro", 1, "you") - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, True)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        s1 = "WAITING CAN BE FUN!"
        outlined(d, (540, 95), s1, fit_font(d, s1, int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Merry Christmas, everyone!"
        outlined(d, (540, 188), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "chain": scene_chain, "snow": scene_snow,
            "draw": scene_draw, "night": scene_night}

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
