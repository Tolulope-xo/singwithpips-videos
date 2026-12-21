"""Sing with Pip #71 — "Shake the Gift! Guess with Pip!" — original GUESS-THE-SOUND song for Christmas week (21-25 Dec):
listening skills. Every verse starts with the refrain "Shake it, shake it! What's inside?" — a wrapped present on the rug
jiggles (SHAKE! SHAKE!) with sound rings, the sound word pops out of it, two PICTURE GUESS cards appear ("Which one?"),
then the lid POPs off and the toy flies out; the right card gets a green tick:
V1 MARACAS (red dotty wallpaper): "Shaka, shaka" rattle -> maracas vs ball -> two striped maracas shake beside Pip,
V2 RUBBER DUCKY (aqua tiles): "Squeaky, squeaky" -> duck vs train -> a yellow duck squeaks + QUACK x3, Bunny claps,
V3 BOUNCY BALL (green stripes): "Bumpy, bumpy" -> the box hops up and down -> ball vs duck -> BOING! the ball bounces
   across the room with squash + stretch, Chicky hops along,
V4 TOY TRAIN (night window, snow): "Chugga, chugga" + clack + whistle -> train vs maracas -> CHOO CHOO! a little train
   engine with a face + carriage chugs across the rug with steam puffs.
NEW GIFT GUESS strip at the top: 4 little presents; each one turns into its toy icon + tick when guessed.
Original rhyme, original tune (G major, 74 BPM "toy-box gamelan shuffle": interlocking metallophone 8ths with ombak
shimmer, KS pizz bass, maraca 16ths, hand-drum dung/tak, small gong every 2 bars, bamboo-flute answer licks; V2 adds a
squeaky toy-whistle, V3 boing-bass glides, V4 brush chug + train whistle; outro all + claps + sleigh bells.
Chords per line G-D | Em-Bm | C-G | Am-D (I-V | vi-iii | IV-I | ii-V), intro C | D, outro C-D | G).
Intro hook (first second): a big present shakes by itself with SHAKE! SHAKE! + rattle + "?" pops, hook "What's inside?".
Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 74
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
THEMES = ["maracas", "duck", "ball", "train"]
TCOL = {"maracas": (240, 70, 80), "duck": (255, 200, 30), "ball": (60, 190, 90), "train": (90, 160, 255)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (G major; line chords G-D | Em-Bm | C-G | Am-D)
M1 = ["D5", "B4", "D5", "B4", "A5", "F#5", "D5"]
M2 = ["E5", "G5", "B5", "G5", "F#5", "D5", "B4"]
M3 = ["E5", "G5", "C6", "G5", "B5", "G5", "D5"]
M4 = ["C5", "E5", "A5", "E5", "F#5", "A5", "G5"]
MO1 = ["E5", "G5", "C6", "B5", "A5", "F#5", "D5"]
MO2 = ["B4", "D5", "G5", "F#5", "E5", "D5", "G5"]
REFRAIN = "Shake it, shake it! What's in-side?"
VERSES = [
    ("maracas", [REFRAIN, "Shak-a, shak-a, hear that sound?", "Rat-tle, rat-tle, round and round,", "Ma-ra-cas! Let's shake them now!"]),
    ("duck", [REFRAIN, "Squeak-y, squeak-y, lis-ten close,", "Is it lit-tle, is it soft?", "Rub-ber duck-y! Quack, quack, quack!"]),
    ("ball", [REFRAIN, "Bump-y, bump-y, bounc-ing sound,", "Up and down and up and down,", "Boing! A bounc-y, bounc-y ball!"]),
    ("train", [REFRAIN, "Chug-ga, chug-ga, roll-ing by,", "Wheels go clack and whis-tles blow,", "Choo choo! It's a lit-tle train!"]),
]
OUTRO = ["Shake and lis-ten, guess with me,", "Mer-ry Christ-mas, one, two, three!"]
TITLE_WORDS = ["Shake", "the", "gift!", "Guess", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("maracas", 2, 6), ("duck", 6, 10), ("ball", 10, 14), ("train", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(6)]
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
def shake_times(th):
    return [wi(th, 0, 0), wi(th, 0, 1), wi(th, 0, 2), wi(th, 0, 3)]
def sound_times(th):
    return [wi(th, 1, 0), wi(th, 1, 1)]
def cards_t(th): return line_t(th, 2) - 0.1
def reveal_t(th): return wi(th, 3, 0)
def hop_times():      # V3: the box hops on every "up" and "down"
    return [wi("ball", 2, i) for i in (0, 2, 4, 6)]
def quack_times(): return [wi("duck", 3, i) for i in (2, 3, 4)]
def choo_times(): return [wi("train", 3, 0), wi("train", 3, 1)]
def intro_shakes(): return [0.05, 0.3, 0.55]

def sfx_events():
    ev = []
    for k, st in enumerate(intro_shakes()): ev.append((st, ("rattle", k)))
    ev.append((0.8, ("q", 0)))
    ev.append((TITLE_T[2], ("ding", 0)))
    for k, th in enumerate(THEMES):
        ev.append((verse_t(th) + 0.02, ("whoosh", k)))
        for j, st in enumerate(shake_times(th)): ev.append((st, ("shake", j)))
        ev.append((wi(th, 0, 5), ("q", k)))
        snd = {"maracas": "rattle", "duck": "squeak", "ball": "bump", "train": "chug"}[th]
        for j, st in enumerate(sound_times(th)): ev.append((st, (snd, j)))
        ev.append((cards_t(th), ("cards", k)))
        ev.append((reveal_t(th) - 0.03, ("pop", k)))
        ev.append((reveal_t(th) + 0.12, ("tada", k)))
    for j, w in enumerate(("rattle",)):
        for i in (0, 1): ev.append((wi("maracas", 2, i), ("rattle", 3 + i)))
    for j in range(4): ev.append((wi("maracas", 3, 2) + j * E, ("rattle", 5 + j)))
    for j, st in enumerate(quack_times()): ev.append((st, ("squeak", 2 + j)))
    for j, st in enumerate(hop_times()): ev.append((st, ("bump", 2 + j)))
    ev.append((wt1("ball", 3, "boing"), ("boing", 0)))
    for j in range(5): ev.append((wi("ball", 3, 1) + j * 2 * E, ("boing", 1 + j)))
    ev.append((wt1("train", 2, "clack"), ("clack", 0)))
    ev.append((wt1("train", 2, "whistles"), ("whistle", 0)))
    for j, st in enumerate(choo_times()): ev.append((st, ("whistle", 1 + j)))
    for k, w in enumerate(("shake", "listen", "guess", "me")): ev.append((wt1("outro", 0, w), ("ping", k)))
    for k, w in enumerate(("one", "two", "three")): ev.append((wt1("outro", 1, w), ("ping", 4 + k)))
    ev.append((wt1("outro", 1, "three") + 0.3, ("tada", 4)))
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
    def ks(m, d=0.6, bright=0.6, decay=0.995):      # Karplus-Strong plucked string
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
    def metal(m, d=0.7):      # gamelan-ish metallophone bar: detuned pair (ombak shimmer) + 2.4x / 3.9x partials
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * (f + 4.5) * t)
        y = y + 0.35 * np.sin(2 * np.pi * f * 2.42 * t) * np.exp(-t * 7) + 0.15 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 14)
        return y * 0.5 * np.exp(-t * 3.4) * np.minimum(1, t / 0.0015) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def gong(m=43, d=2.6):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * (1 + 0.3 * np.sin(2 * np.pi * 1.6 * t)) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 1.5) \
            + 0.2 * np.sin(2 * np.pi * f * 2.97 * t) * np.exp(-t * 2.5)
        return y * np.exp(-t * 1.1) * np.minimum(1, t / 0.01)
    @functools.lru_cache(None)
    def bass(m, d=0.5):          # pizz bass (KS, darker)
        return ks(m, d, 0.25, 0.993) * 1.6
    @functools.lru_cache(None)
    def boing(m, d=0.42):        # V3 boing bass: sine with upward pitch bounce
        t = T(d); f = midi_f(m) * (1 + 0.5 * np.exp(-t * 18) * np.sin(2 * np.pi * 9 * t) ** 2)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR)
        return y * np.exp(-t * 5) * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def flute(m, d=0.42):        # bamboo flute: breathy sine + vibrato
        t = T(d); f = midi_f(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.15))
        ph = np.cumsum(f) / SR
        nz = np.random.default_rng(m).standard_normal(len(t)); nz = np.convolve(nz, np.ones(6) / 6, "same")
        y = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph) + 0.25 * nz * np.sin(2 * np.pi * ph) ** 2
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def toywhistle(m, d=0.3):    # V2 squeaky toy whistle (soft square + bend)
        t = T(d); f = midi_f(m) * (1 + 0.06 * np.exp(-t * 20))
        ph = np.cumsum(f) / SR
        y = np.tanh(3 * np.sin(2 * np.pi * ph)) * 0.5
        return y * np.minimum(1, t / 0.01) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def drum(hi=False):          # hand drum: dung (low) / tak (slap)
        t = T(0.3)
        if hi:
            return (np.sin(2 * np.pi * 420 * t) * np.exp(-t * 40) + 0.6 * noise_hp(0.3, 3, 5) * np.exp(-t * 60))
        f = 90 + 60 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def maraca(k=0, d=0.07):
        t = T(d); return noise_hp(d, 2, 60 + k % 7) * np.exp(-t * 55) * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def brush(k=0, d=0.18):
        t = T(d); return noise_hp(d, 3, 40 + k % 5) * np.exp(-t * 18) * 0.6
    @functools.lru_cache(None)
    def clap(k=0):
        t = T(0.16); y = 0
        for j in range(3): y = y + noise_hp(0.16, 3, 30 + k % 4 + j) * np.exp(-np.maximum(0, t - j * 0.011) * 60) * (t >= j * 0.011)
        return y * 0.5
    @functools.lru_cache(None)
    def jingle(k=0, d=0.22):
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
    def squeak(st, k=0, g=0.05):     # rubber-toy squeak: two quick upward chirps
        t = T(0.22); f = 1300 + 900 * np.sin(np.pi * t / 0.22) + 60 * k
        y = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 0.22) ** 0.6
        add(y, st, g)
    def whistle(st, d=0.55, g=0.05):  # toy-train whistle: two-tone chord with breath
        t = T(d)
        y = sum(np.sin(2 * np.pi * midi_f(m) * (1 + 0.01 * np.exp(-t * 8)) * t) for m in (N["B5"], N["D6"], N["F#6"]))
        y = y * 0.4 + 0.15 * noise_hp(d, 2, 4)
        add(y * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.1, 0, 1), st, g)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["G5"], N["B5"], N["D6"], N["G6"]]): add(glock(m, 0.7), st + j * 0.07, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("G4", "B4", "D5", "G5")): add(metal(N[m], 1.2), st + j * 0.05, 0.05 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.035 * g)

    CH = {"G": (55, 59, 62), "D": (54, 57, 62), "Em": (55, 59, 64), "Bm": (54, 59, 62), "C": (55, 60, 64), "Am": (57, 60, 64)}
    ROOT = {"G": 43, "D": 50, "Em": 52, "Bm": 47, "C": 48, "Am": 45}
    FIFTH = {"G": 50, "D": 45, "Em": 47, "Bm": 42, "C": 43, "Am": 52}
    bars = [["C"], ["D"]] + [["G", "D"], ["Em", "Bm"], ["C", "G"], ["Am", "D"]] * 4 + [["C", "D"], ["G"], ["G"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        th = bar_theme(b)
        role = (b - 2) % 4 if th else None
        if b >= 20:
            for j, m in enumerate((43, 55, 59, 62, 67, 71)): add(metal(m, 2.4), t0 + j * 0.05, 0.04)
            add(gong(), t0, 0.12); add(cymbal(1.5), t0, 0.03); chimes(t0 + 0.1, 0.035)
            continue
        half = BAR / len(chs)
        beats_per = 4 // len(chs)
        if b % 2 == 0: add(gong(), t0, 0.10)
        for ci, ch in enumerate(chs):
            c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]; fi = FIFTH[ch]
            # bass
            for k in range(beats_per):
                st = c0 + k * Q
                if th == "ball":
                    add(boing(r + 12 if k % 2 else r, Q * 0.9), st, 0.16)
                else:
                    if k % 2 == 0: add(bass(r, Q * 1.5), st, 0.22)
                    else: add(bass(fi, Q * 0.7), st + 0.5 * Q, 0.13)
            # interlocking metallophone 8ths: low pattern on the beat, high answer on the off-beat
            lo = [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 12]
            hi = [cv[2] + 12, cv[0] + 24, cv[1] + 24, cv[0] + 24]
            for k in range(beats_per * 2):
                st = c0 + k * Q / 2
                g = 0.040 if th != "duck" else 0.03
                if k % 2 == 0: add(metal(lo[(k // 2) % 4], 0.55), st, g)
                else: add(metal(hi[(k // 2) % 4], 0.45), st, g * 0.6)
            if th == "duck":       # bubbly KS pluck off-beats
                for k in range(beats_per):
                    for j, m in enumerate(cv): add(ks(m + 12, 0.16, 0.5, 0.985), c0 + (k + 0.5) * Q + j * 0.012, 0.028)
        # percussion
        for k in range(16):      # maraca 16ths (louder in the maracas verse)
            mg = 0.05 if th == "maracas" else 0.028
            add(maraca(k + b), t0 + k * Q / 4, mg * (1.0 if k % 4 == 2 else 0.55))
        for k, hi_ in ((0, False), (1, True), (2, False), (2.5, False), (3, True)):
            add(drum(hi_), t0 + k * Q, 0.12 if not hi_ else 0.05)
        if th == "train":
            for k in range(16): add(brush(k, 0.1), t0 + k * Q / 4, 0.04 if k % 4 == 0 else 0.02)
        if b >= 18:
            add(clap(b), t0 + Q, 0.06); add(clap(b + 1), t0 + 3 * Q, 0.06)
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.025)
        # answer licks after lines 2 and 4 (bar end)
        if role in (1, 3) or b == 18:
            cv = CH[chs[-1]]
            lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[1] + 12] if role == 1 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24]
            for j, m in enumerate(lick):
                st = t0 + 3 * Q + j * Q / 4
                if th == "duck": add(toywhistle(m + 12, 0.22), st, 0.035)
                elif th == "train": add(metal(m + 12, 0.4), st, 0.04)
                else: add(flute(m + 12, 0.3), st, 0.05)
    # intro hook: rising metallophone question
    for k in range(6):
        add(metal(N["D5"] + [0, 2, 4, 5, 7, 9][k], 0.6), TITLE_T[k] + 0.03, 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "rattle":
            for j in range(6): add(maraca(j + arg * 3, 0.09), st + j * 0.035, 0.11)
        elif kind == "shake":
            for j in range(4): add(maraca(j + arg, 0.08), st + j * 0.04, 0.07)
            add(thunk(140), st, 0.03)
        elif kind == "q": add(slide(0.3, 600, 1000), st, 0.02)
        elif kind == "whoosh": add(whoosh(0.7, 3 + arg), st, 0.05)
        elif kind == "squeak": squeak(st, arg, 0.05)
        elif kind == "bump": add(thunk(80), st, 0.12); add(boing(N["G3"], 0.3), st + 0.02, 0.05)
        elif kind == "boing": add(boing(N["G4"] - (arg % 3) * 2, 0.4), st, 0.08)
        elif kind == "chug":
            for j in range(4): add(brush(j + 7, 0.12), st + j * 0.09, 0.10)
        elif kind == "clack":
            for j in range(2): add(thunk(300), st + j * 0.12, 0.06)
        elif kind == "whistle": whistle(st, 0.5, 0.045)
        elif kind == "cards": add(slide(0.25, 700, 1200), st, 0.02); add(glock(N["D6"], 0.4), st + 0.2, 0.03)
        elif kind == "pop": add(thunk(220), st, 0.08); add(slide(0.18, 500, 1500), st, 0.03)
        elif kind == "ding": add(glock(N["G6"], 0.6), st, 0.05)
        elif kind == "ping": add(glock(N["G5"] + [0, 4, 7, 12, 12, 14, 16][arg], 0.6), st, 0.06)
        elif kind == "tada": tada(st, 0.9 + 0.1 * arg)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(flute(N[m], 0.4), L["syl"][k], 0.10)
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




# ---------------------------------------------------------------- Shake-the-gift kit (NEW original designs)
STRIP_Y = 300
PIP_X = 250
BOX_X, BOX_B = 640, 1228
FRIEND_X = 905
GIFT = {"maracas": (RED, GOLD, "dots"), "duck": (YEL, (240, 80, 150), "stars"), "ball": (GREEN, WHITE, "stripes"),
        "train": (BLUE, (255, 215, 40), "zig"), "intro": ((160, 90, 220), GOLD, "dots")}
ANSWER_SIDE = {"maracas": 0, "duck": 1, "ball": 0, "train": 1}
OPTIONS = {"maracas": ("maracas", "ball"), "duck": ("train", "duck"), "ball": ("ball", "duck"), "train": ("maracas", "train")}
NAME = {"maracas": "MARACAS!", "duck": "RUBBER DUCKY!", "ball": "BOUNCY BALL!", "train": "TOY TRAIN!"}

@functools.lru_cache(None)
def gift_img(th, w=280, h=210, lid=True, k=1.0):
    col, rib, pat = GIFT[th]
    LH, LO = 58, 16
    SW, SH = w + 2 * LO + 20, h + LH + 90
    def f(d, s):
        x0, y0 = (SW - w) / 2, SH - h
        d.rounded_rectangle([x0 * s, y0 * s, (x0 + w) * s, SH * s], 10 * s, fill=col, outline=darker(col, 50), width=int(4 * s))
        rng = random.Random(len(th))
        pc = lighter(col, 70)
        if pat == "dots":
            for yy in range(int(y0) + 26, SH - 10, 46):
                for xx in range(int(x0) + 24 + (yy // 46 % 2) * 23, int(x0 + w) - 12, 46): ell(d, s, (xx - 9, yy - 9, xx + 9, yy + 9), fill=pc)
        elif pat == "stars":
            for j in range(9):
                xx, yy = x0 + 26 + (j * 97) % (w - 40), y0 + 30 + (j * 53) % (h - 50)
                poly(d, s, star_pts(xx, yy, 15, 0.45), fill=WHITE)
        elif pat == "stripes":
            for j in range(-6, 12):
                xx = x0 + j * 44
                pts = [(xx, SH), (xx + 22, SH), (xx + 22 + h * 0.5, y0), (xx + h * 0.5, y0)]
                pts = [(min(max(px, x0 + 3), x0 + w - 3), py) for px, py in pts]
                poly(d, s, pts, fill=lighter(col, 40))
        else:
            for yy in range(int(y0) + 30, SH - 10, 52):
                pts = [(x0 + 6 + j * 30, yy + (12 if j % 2 else -12)) for j in range(int(w / 30) + 1)]
                line(d, s, pts, WHITE, 8)
        cx = SW / 2
        d.rectangle([(cx - 20) * s, y0 * s, (cx + 20) * s, SH * s], fill=rib)
        if lid:
            ly = y0 - LH + 6
            d.rounded_rectangle([(x0 - LO) * s, ly * s, (x0 + w + LO) * s, (ly + LH) * s], 12 * s, fill=lighter(col, 10), outline=darker(col, 50), width=int(4 * s))
            d.rectangle([(cx - 22) * s, ly * s, (cx + 22) * s, (ly + LH) * s], fill=rib)
            for sd in (-1, 1):
                ell(d, s, (cx + sd * 62 - 44, ly - 64, cx + sd * 62 + 44, ly + 8), fill=rib, outline=darker(rib, 40), width=4)
                ell(d, s, (cx + sd * 62 - 20, ly - 40, cx + sd * 62 + 20, ly - 14), fill=lighter(col, 10))
            ell(d, s, (cx - 24, ly - 34, cx + 24, ly + 10), fill=rib, outline=darker(rib, 40), width=4)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(None)
def lid_img(th, w=280):
    col, rib, pat = GIFT[th]
    full = gift_img(th, w, 210, True)
    nolid = gift_img(th, w, 210, False)
    a = np.array(full).astype(int); b = np.array(nolid).astype(int)
    diff = (np.abs(a - b).sum(axis=2) > 0)
    out = np.array(full); out[..., 3] = np.where(diff, out[..., 3], 0)
    return Image.fromarray(out.astype(np.uint8), "RGBA")

def draw_gift(img, t, th, x, bottom, s=1.0, ang=0.0, lid_q=0.0, lift=0.0, gone=0.0, shadow_on=True):
    if gone >= 1: return
    sc = s * (1 - gone)
    if shadow_on: shadow(img, x, bottom, 300 * s * (1 - 0.3 * min(1, lift / 120)), 1.0, 50)
    if lid_q <= 0:
        spr = gift_img(th, 280, 210, True)
        paste_rot(img, spr, x, bottom - lift, ang, sc)
        return
    spr = gift_img(th, 280, 210, False)
    # glow from inside
    glows(img, [(x, bottom - 210 * sc - 10, 170 * sc, (255, 236, 150), int(200 * (1 - gone)))])
    paste_rot(img, spr, x, bottom - lift, ang, sc)
    lq = min(1, lid_q)
    lid = lid_img(th)
    if lq < 1:
        l2 = lid.resize((max(1, int(lid.width * s * 0.95)), max(1, int(lid.height * s * 0.95))), Image.LANCZOS)
        l2 = l2.rotate(-70 * lq, resample=Image.BICUBIC, expand=True)
        a = np.array(l2); a[..., 3] = (a[..., 3] * (1 - lq ** 2)).astype(np.uint8); l2 = Image.fromarray(a)
        put(img, l2, x + 330 * lq, bottom - 250 * s - 420 * lq + 520 * lq * lq)

def shake_env(t, times, dur=0.42):
    v = 0.0
    for st in times:
        if st <= t < st + dur: v = max(v, math.sin(math.pi * (t - st) / dur))
    return v

def sound_rings(img, t, st, x, y, col, dur=0.7, rr=150):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    d = ImageDraw.Draw(img)
    for j in range(3):
        r = rr + 40 * j + 60 * q
        a0 = 1 - q
        if a0 <= 0: continue
        w = int(10 * a0) + 2
        d.arc([x - r - 60, y - r, x - r + 60 + 2 * 0, y + r], 150, 210, fill=col, width=w)
        d.arc([x + r - 60, y - r, x + r + 60, y + r], -30, 30, fill=col, width=w)

# ---- toys
@functools.lru_cache(None)
def maraca_img(col, k=1.0):
    SW, SH = 130, 300
    def f(d, s):
        ell(d, s, (10, 6, 120, 156), fill=col, outline=darker(col, 60), width=4)
        pts = [(16 + j * 14, 78 + (10 if j % 2 else -10)) for j in range(8)]
        line(d, s, pts, WHITE, 10)
        pts = [(22 + j * 13, 112 + (8 if j % 2 else -8)) for j in range(7)]
        line(d, s, pts, YEL, 8)
        ell(d, s, (30, 26, 58, 52), fill=lighter(col, 80))
        d.rounded_rectangle([52 * s, 150 * s, 78 * s, 286 * s], 10 * s, fill=(196, 140, 80), outline=(140, 90, 50), width=int(3 * s))
        ell(d, s, (46, 276, 84, 298), fill=(160, 104, 60))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(None)
def duck_img(k=1.0, open_beak=False):
    SW, SH = 320, 270
    DY = (255, 214, 40)
    def f(d, s):
        poly(d, s, [(30, 150), (6, 98), (70, 136)], fill=DY)
        ell(d, s, (20, 116, 290, 262), fill=DY, outline=darker(DY, 50), width=4)
        ell(d, s, (60, 140, 200, 220), fill=(250, 190, 30))
        ell(d, s, (150, 14, 270, 134), fill=DY, outline=darker(DY, 50), width=4)
        ell(d, s, (150, 124, 260, 150), fill=DY)
        if open_beak:
            poly(d, s, [(250, 70), (316, 60), (260, 86)], fill=ORANGE)
            poly(d, s, [(250, 90), (310, 108), (256, 104)], fill=(230, 110, 20))
            ell(d, s, (252, 78, 278, 100), fill=(170, 40, 60))
        else:
            ell(d, s, (240, 70, 310, 102), fill=ORANGE)
            line(d, s, [(248, 86), (304, 86)], (220, 110, 20), 4)
        ell(d, s, (208, 50, 232, 78), fill=INK); ell(d, s, (216, 54, 224, 62), fill=WHITE)
        ell(d, s, (196, 88, 222, 102), fill=(255, 160, 150))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(None)
def ball_img(k=1.0):
    SW = 240
    cols = [RED, YEL, BLUE, WHITE, GREEN, ORANGE]
    def f(d, s):
        box = (8, 8, 232, 232)
        for j in range(6):
            poly(d, s, [(120, 120)] + seg_poly(box, j * 60, (j + 1) * 60, 16), fill=cols[j])
        ell(d, s, (8, 8, 232, 232), outline=(60, 50, 90), width=5)
        ell(d, s, (92, 92, 148, 148), fill=WHITE, outline=(60, 50, 90), width=4)
        ell(d, s, (46, 34, 92, 66), fill=(255, 255, 255, 170))
    return aa_layer((int(SW * k), int(SW * k)), lambda d, ss: f(d, ss * k))

@functools.lru_cache(None)
def train_img(wph=0, k=1.0):
    SW, SH = 560, 300
    def wheel(d, s, x, y, r):
        ell(d, s, (x - r, y - r, x + r, y + r), fill=(50, 50, 70))
        ell(d, s, (x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62), fill=YEL)
        for j in range(3):
            a = math.radians(wph * 15 + j * 60)
            line(d, s, [(x - r * 0.6 * math.cos(a), y - r * 0.6 * math.sin(a)), (x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a))], (200, 140, 20), 5)
        ell(d, s, (x - 8, y - 8, x + 8, y + 8), fill=(50, 50, 70))
    def f(d, s):
        # carriage (left)
        d.rounded_rectangle([14 * s, 130 * s, 210 * s, 250 * s], 14 * s, fill=GREEN, outline=darker(GREEN, 50), width=int(4 * s))
        d.rounded_rectangle([34 * s, 148 * s, 100 * s, 200 * s], 8 * s, fill=(200, 235, 255))
        d.rounded_rectangle([118 * s, 148 * s, 188 * s, 200 * s], 8 * s, fill=(200, 235, 255))
        line(d, s, [(210, 230), (250, 230)], (80, 80, 100), 10)
        # engine (right)
        d.rounded_rectangle([250 * s, 70 * s, 370 * s, 250 * s], 14 * s, fill=BLUE, outline=darker(BLUE, 50), width=int(4 * s))
        d.rounded_rectangle([272 * s, 92 * s, 348 * s, 150 * s], 8 * s, fill=(200, 235, 255))
        d.rounded_rectangle([240 * s, 52 * s, 382 * s, 80 * s], 8 * s, fill=RED)
        d.rounded_rectangle([360 * s, 140 * s, 540 * s, 250 * s], 30 * s, fill=RED, outline=darker(RED, 50), width=int(4 * s))
        d.rectangle([440 * s, 80 * s, 480 * s, 146 * s], fill=(60, 60, 80))
        d.rounded_rectangle([430 * s, 70 * s, 490 * s, 92 * s], 6 * s, fill=(60, 60, 80))
        ell(d, s, (500, 164, 552, 236), fill=YEL, outline=darker(YEL, 60), width=4)
        # friendly face on the front
        ell(d, s, (510, 180, 520, 194), fill=INK); ell(d, s, (532, 180, 542, 194), fill=INK)
        d.arc([514 * s, 196 * s, 540 * s, 222 * s], 20, 160, fill=INK, width=int(4 * s))
        poly(d, s, [(540, 250), (558, 274), (520, 250)], fill=(80, 80, 100))
        for x, r in ((60, 32), (164, 32), (300, 38), (410, 32), (490, 32)):
            wheel(d, s, x, 258, r)
        line(d, s, [(300, 258), (490, 258)], (160, 160, 180), 8)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, ss * k))

def toy_icon(kind, size):
    """square-ish icon sprite of a toy fitting into size x size."""
    if kind == "maracas":
        a = maraca_img(RED, 1.0); b = maraca_img(BLUE, 1.0)
        c = Image.new("RGBA", (260, 320), (0, 0, 0, 0))
        c.alpha_composite(a.rotate(22, resample=Image.BICUBIC, expand=True), (0, 0))
        bb = b.rotate(-22, resample=Image.BICUBIC, expand=True); c.alpha_composite(bb, (260 - bb.width, 0))
        spr = c
    elif kind == "duck": spr = duck_img(1.0)
    elif kind == "ball": spr = ball_img(1.0)
    else: spr = train_img(0, 1.0)
    sc = size / max(spr.width, spr.height)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
toy_icon = functools.lru_cache(None)(toy_icon)

def tick(d, x, y, r=34):
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN)
    d.line([(x - r * 0.5, y + 2), (x - r * 0.1, y + r * 0.42), (x + r * 0.55, y - r * 0.4)], fill=WHITE, width=int(r * 0.32), joint="curve")

# ---- rooms
WALLS = {"maracas": ((255, 228, 214), (250, 212, 196)), "duck": ((206, 244, 240), (180, 232, 228)),
         "ball": ((226, 246, 210), (206, 236, 190)), "train": ((54, 60, 120), (40, 44, 96)),
         "intro": ((255, 238, 206), (250, 224, 186)), "outro": ((255, 240, 222), (250, 228, 206))}
RUG = {"maracas": (232, 80, 90), "duck": (60, 170, 220), "ball": (250, 170, 40), "train": (130, 90, 170),
       "intro": (220, 80, 90), "outro": (230, 90, 120)}

def garland(d, y, x0=0, x1=W, sag=40, n=4):
    seg = (x1 - x0) / n
    for j in range(n):
        a = x0 + j * seg
        pts = [(a + seg * u / 20, y + sag * math.sin(math.pi * u / 20)) for u in range(21)]
        d.line(pts, fill=(40, 130, 70), width=22, joint="curve")
        for u in (4, 10, 16):
            px, py = pts[u]
            d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED if u != 10 else GOLD)
    for j in range(n + 1):
        a = x0 + j * seg
        d.polygon([(a - 22, y - 12), (a + 22, y - 12), (a, y + 18)], fill=RED)

@functools.lru_cache(None)
def room_bg(th):
    top, bot = WALLS[th]
    img = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(img)
    pc = darker(top, 14) if th != "train" else lighter(top, 12)
    if th in ("maracas", "intro", "outro"):
        for yy in range(420, 1150, 70):
            for xx in range(30 + (yy // 70 % 2) * 35, W, 70): d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], fill=pc)
    elif th == "duck":
        for yy in range(400, 1150, 90): d.line([(0, yy), (W, yy)], fill=WHITE, width=5)
        for xx in range(0, W, 90): d.line([(xx, 400), (xx, 1150)], fill=WHITE, width=5)
        rng = random.Random(5)
        for j in range(14):
            x, y, r = rng.uniform(40, 1040), rng.uniform(440, 1100), rng.uniform(10, 26)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255), width=4)
    elif th == "ball":
        for xx in range(0, W, 110): d.rectangle([xx, 400, xx + 50, 1150], fill=pc)
    else:
        rng = random.Random(9)
        for j in range(30):
            x, y = rng.uniform(20, 1060), rng.uniform(420, 1120)
            d.polygon(star_pts(x, y, 8, 0.45, 0.2), fill=pc)
        # big night window with snow
        x0, y0, x1, y1 = 560, 470, 980, 860
        v = vgrad((14, 20, 64), (50, 56, 130), x1 - x0, y1 - y0).convert("RGBA"); vd = ImageDraw.Draw(v)
        stars_field(vd, 18, (0, 0, x1 - x0, 240), 3, 3)
        vd.ellipse([300, 40, 370, 110], fill=(255, 245, 200))
        vd.ellipse([-60, 300, 480, 520], fill=(220, 228, 250))
        pine(vd, 90, 330, 0.5, (24, 60, 70)); pine(vd, 340, 340, 0.6, (24, 60, 70))
        img.alpha_composite(v, (x0, y0))
        fr = (230, 210, 180)
        d.rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], outline=fr, width=22)
        d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=fr, width=14)
        d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=fr, width=14)
        d.rectangle([x0 - 40, y1 + 14, x1 + 40, y1 + 40], fill=fr)
        # lamp glow on the left
        glows(img, [(160, 640, 260, (255, 210, 120), 90)])
        d = ImageDraw.Draw(img)
        d.rectangle([150, 640, 170, 1150], fill=(200, 170, 120))
        d.polygon([(90, 640), (230, 640), (200, 540), (120, 540)], fill=(255, 220, 140))
    garland(d, 405, 0, W, 46, 4)
    d.rectangle([0, 1150, W, 1178], fill=(255, 255, 255) if th != "train" else (150, 140, 180))
    fl = WOOD if th != "train" else (120, 84, 70)
    d.rectangle([0, 1178, W, H], fill=fl)
    for y in range(1178, H, 64):
        d.line([(0, y), (W, y)], fill=darker(fl, 25), width=3)
        off = 140 if (y // 64) % 2 else 0
        for x in range(off, W, 280): d.line([(x, y), (x, y + 64)], fill=darker(fl, 25), width=3)
    rc = RUG[th]
    d.ellipse([120, 1180, 960, 1300], fill=rc)
    d.ellipse([170, 1192, 910, 1288], fill=lighter(rc, 30))
    if th in ("intro", "outro"):
        # little Christmas tree in the corner
        pine(d, 960, 1170, 1.0, (40, 140, 80), snow=False)
        rng = random.Random(3)
        for j in range(9):
            yy = 1170 - rng.uniform(80, 360); half = 0.27 * (yy - (1170 - 420)) * 0.8
            xx = 960 + rng.uniform(-half, half)
            d.ellipse([xx - 12, yy - 12, xx + 12, yy + 12], fill=[RED, GOLD, PIPC, PINK][j % 4])
        d.polygon(star_pts(960, 1170 - 425, 40, 0.45), fill=YEL)
    return img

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

# ---- guess cards
CARD_X = (300, 780)
CARD_Y = 610
def draw_cards(img, t, th, hide_after=None):
    st = cards_t(th); rv = reveal_t(th)
    if t < st: return
    if hide_after is not None and t > hide_after + 0.4: return
    fade_all = 1.0 if hide_after is None or t < hide_after else max(0.0, 1 - (t - hide_after) / 0.4)
    ans = ANSWER_SIDE[th]
    for k, kind in enumerate(OPTIONS[th]):
        p = pop_in(t, st + 0.12 * k, 0.4)
        if p <= 0.02: continue
        right = k == ans
        sc = min(1.12, p)
        if t >= rv and right: sc *= 1 + 0.08 * math.sin(min(1, (t - rv) / 0.3) * math.pi)
        a = 1.0
        if t >= rv and not right: a = max(0.25, 1 - (t - rv) / 0.5)
        a *= fade_all
        if a <= 0.02: continue
        cw, ch = int(300 * sc), int(250 * sc)
        card = Image.new("RGBA", (cw + 20, ch + 20), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        bc = GREEN if (t >= rv and right) else TCOL[th]
        cd.rounded_rectangle([10, 10, cw + 10, ch + 10], int(34 * sc), fill=WHITE, outline=bc, width=max(2, int(10 * sc)))
        ic = toy_icon(kind, max(8, int(190 * sc)))
        card.alpha_composite(ic, (int((cw + 20 - ic.width) / 2), int((ch + 20 - ic.height) / 2)))
        if a < 1:
            arr = np.array(card); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); card = Image.fromarray(arr)
        wob = 3 * math.sin(t * 5 + k * 2) if t < rv else 0
        put(img, card, CARD_X[k], CARD_Y, wob)
        if t >= rv and right:
            d = ImageDraw.Draw(img)
            q = pop_in(t, rv + 0.1, 0.35)
            if q > 0: tick(d, CARD_X[k] + 130, CARD_Y - 110, int(38 * min(1.2, q)))
    # "OR" in between
    if t < rv:
        p = pop_in(t, st + 0.3, 0.35)
        if p > 0:
            d = ImageDraw.Draw(img)
            outlined(d, (540, CARD_Y), "OR", font(max(10, int(64 * min(1.1, p))), True), YEL, stroke=DEEP, sw=7, anchor="mm")

# ---- GIFT GUESS strip
def strip_x(k): return 240 + k * 200
def draw_strip(img, t, final=False):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    y = STRIP_Y
    ld.rounded_rectangle([150, y - 62, 930, y + 62], 40, fill=(255, 255, 255, 160))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for k, th in enumerate(THEMES):
        x = strip_x(k)
        rv = reveal_t(th)
        cur = verse_t(th) <= t < verse_e(th)
        if final or t >= rv:
            q = 1.0 if final else pop_in(t, rv, 0.4)
            ic = toy_icon(th, max(8, int(96 * min(1.15, q))))
            comp(img, ic, x - ic.width / 2, y - ic.height / 2)
            if q > 0.6: tick(ImageDraw.Draw(img), x + 46, y - 34, 18)
        else:
            g = gift_img(th, 280, 210, True, 0.3)
            ang = 10 * math.sin(t * 30) * shake_env(t, shake_times(th)) if cur else 0
            spr = g.rotate(ang, resample=Image.BICUBIC, expand=True)
            comp(img, spr, x - spr.width / 2, y - spr.height / 2 + 4)
            if not cur:
                outlined(d, (x, y + 8), "?", font(44, True), WHITE, stroke=DEEP, sw=5, anchor="mm")
        if cur and not final:
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([x - 70, y - 58, x + 70, y + 58], 26, outline=YEL, width=6)
    if not final:
        done = sum(1 for th in THEMES if t >= reveal_t(th))
        d = ImageDraw.Draw(img)
        outlined(d, (540, y + 88), f"GIFT GUESS: {done} OF 4", font(32, True), WHITE, stroke=DEEP, sw=5, anchor="mm")

LABEL = {"maracas": "GIFT 1: THE RED BOX", "duck": "GIFT 2: THE YELLOW BOX", "ball": "GIFT 3: THE GREEN BOX", "train": "GIFT 4: THE BLUE BOX"}
SUB = {"maracas": ["Shake, shake! Listen...", "Shaka, shaka!", "Which one is it?", "MARACAS!"],
       "duck": ["Shake, shake! Listen...", "Squeak, squeak!", "Little and soft...", "A RUBBER DUCKY!"],
       "ball": ["Shake, shake! Listen...", "Bump, bump!", "Up and down!", "A BOUNCY BALL!"],
       "train": ["Shake, shake! Listen...", "Chugga, chugga!", "Clack! Toot toot!", "A LITTLE TRAIN!"]}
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
    f = fit_font(d, txt, int(80 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), txt, f, col, stroke=DEEP, sw=12, anchor="mm")
    role = role_at(th, t)
    sub = SUB[th][role]
    outlined(d, (540, 184), sub, fit_font(d, sub, 58, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"shake": RED, "it": WHITE, "whats": YEL, "what's": YEL, "inside": YEL, "shaka": RED, "hear": PIPC, "sound": PIPC,
        "rattle": ORANGE, "round": ORANGE, "maracas": RED, "lets": PINK, "let's": PINK, "now": YEL,
        "squeaky": GOLD, "listen": PIPC, "close": PIPC, "little": MINT, "soft": PINK, "rubber": YEL, "ducky": YEL, "quack": ORANGE,
        "bumpy": GREEN, "bouncing": LEAF, "up": ICE, "down": ICE, "boing": PINK, "bouncy": LEAF, "ball": GREEN,
        "chugga": BLUE, "rolling": PIPC, "by": PIPC, "wheels": WARM, "clack": WARM, "whistles": ICE, "blow": ICE,
        "choo": RED, "train": BLUE, "guess": YEL, "me": PINK, "merry": RED, "christmas": GREEN, "one": YEL, "two": YEL, "three": YEL,
        "gift": RED, "pip": PIPC}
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

def gift_state(t, th):
    """angle, lift, lid_q, gone for the verse's present."""
    rv = reveal_t(th)
    env = shake_env(t, shake_times(th)) + 0.6 * shake_env(t, sound_times(th), 0.5)
    ang = 9 * math.sin(t * 42) * min(1, env)
    lift = 0.0
    if th == "maracas":
        ang += 7 * math.sin(t * 30) * shake_env(t, [wi(th, 2, 0), wi(th, 2, 1)], 0.5)
    if th == "ball":
        lift = hop_arc(t, sound_times(th), 0.3, 30) + hop_arc(t, hop_times(), 0.36, 90)
    if th == "train":
        ang += 4 * math.sin(t * 50) * shake_env(t, [wt1(th, 2, "clack")], 0.5)
    lid_q = 0 if t < rv - 0.05 else (t - rv + 0.05) / 0.7
    gone = 0 if t < rv + 0.25 else min(1, (t - rv - 0.25) / 0.3)
    return ang, lift, lid_q, gone

def verse_common(img, t, th, pip_joy_after=None):
    ang, lift, lid_q, gone = gift_state(t, th)
    draw_gift(img, t, th, BOX_X, BOX_B, 1.0, ang, lid_q, lift, gone)
    env = shake_env(t, shake_times(th))
    for j, st in enumerate(shake_times(th)):
        if j % 2 == 0: burst2(img, t, st, "SHAKE!", BOX_X + (-160 if j == 0 else 160), 900, TCOL[th], 0.6, 70, WHITE)
        sound_rings(img, t, st, BOX_X, 1110, WHITE, 0.6, 130)
    q_marks(img, t, wi(th, 0, 5), BOX_X, 860, 3, 1.2)
    rv = reveal_t(th)
    twinkles(img, t, rv, (BOX_X - 200, 820, BOX_X + 200, 1150), 12, 1.4, 4)
    if rv <= t < rv + 0.6:
        glows(img, [(BOX_X, 1000, 260 * (1 - (t - rv) / 0.6), (255, 240, 160), 180)])
    burst2(img, t, rv - 0.02, "POP!", BOX_X + 150, 930, ORANGE, 0.5, 74, WHITE)
    return env

def name_banner(img, t, th):
    rv = reveal_t(th)
    if t < rv + 0.15: return
    p = pop_in(t, rv + 0.15, 0.4)
    d = ImageDraw.Draw(img)
    txt = NAME[th]
    f = fit_font(d, txt, max(10, int(92 * min(1.1, p))), 900)
    y = 790
    outlined(d, (540, y), txt, f, TCOL[th] if th != "duck" else YEL, stroke=DEEP, sw=12, anchor="mm")

def pip_listen(img, t, th, joy):
    env = shake_env(t, shake_times(th))
    lean = 8 * env
    flip = 60 if env > 0.1 else wave_flip(t, joy)
    return pip_std(img, t, PIP_X, GROUND, 0.62, flip=flip, joy=joy, lean=-lean)

def emerge(t, rv, x1, y1, dur=0.6):
    """item path: from the box mouth up and over to (x1, y1)."""
    q = _sm((t - rv - 0.05) / dur)
    x = BOX_X + (x1 - BOX_X) * q
    y = (BOX_B - 230) + (y1 - (BOX_B - 230)) * q - 260 * math.sin(math.pi * q)
    return x, y, q

def scene_maracas(t):
    th = "maracas"
    img = room_bg(th).copy()
    rv = reveal_t(th)
    draw_cards(img, t, th, hide_after=None)
    joy = t >= rv
    verse_common(img, t, th)
    pip_listen(img, t, th, joy)
    if t >= rv:
        # two maracas fly out and shake beside the box spot
        for k, (col, dx) in enumerate(((RED, -95), (BLUE, 95))):
            x, y, q = emerge(t, rv + 0.08 * k, BOX_X + dx, 1000)
            beat, ph = beat_info(t)
            sh = 26 * math.sin(math.pi * 2 * beat) * min(1, q)
            spr = cached_scaled("mar", maraca_img, (col,), 0.9 * (0.4 + 0.6 * q))
            put(img, spr, x, y - 10 * abs(math.sin(math.pi * beat)), (sh + (18 if k == 0 else -18)))
            if q >= 1 and ph < 0.3:
                sound_rings(img, t, math.floor(beat) * 2 * E, x, y - 60, (255, 255, 255), 0.4, 70)
        for j in range(4):
            st = wi(th, 3, 2) + j * E
            sound_bubble(img, t, st, "SHAKA!", 880, 900 + 110 * (j % 2), RED, 0.5, 50)
        name_banner(img, t, th)
    else:
        for j, st in enumerate(sound_times(th)):
            sound_bubble(img, t, st, "SHAKA!", BOX_X + (-170 if j == 0 else 170), 880, RED, 0.75, 66)
        for j in (0, 1):
            st = wi(th, 2, j)
            burst2(img, t, st, "RATTLE!", BOX_X + (-150 if j == 0 else 150), 940, ORANGE, 0.6, 56, WHITE)
    draw_label(img, t, th)
    return img

def scene_duck(t):
    th = "duck"
    img = room_bg(th).copy()
    rv = reveal_t(th)
    draw_cards(img, t, th)
    joy = t >= rv
    qt = quack_times()
    draw_bunny(img, t, FRIEND_X, GROUND, 0.55, arms="up" if (joy and pulse(t, qt, 0.4) > 0.1) or t >= qt[-1] + 0.5 else "down",
               hop=hop_arc(t, qt, 0.36, 36))
    verse_common(img, t, th)
    pip_listen(img, t, th, joy)
    if t >= rv:
        x, y, q = emerge(t, rv, BOX_X, BOX_B - 120)
        sq = pulse(t, qt, 0.3)
        spr = duck_img(1.0, sq > 0.2)
        s = 0.9 * (0.4 + 0.6 * q)
        spr = spr.resize((max(1, int(spr.width * s * (1 + 0.12 * sq))), max(1, int(spr.height * s * (1 - 0.12 * sq)))), Image.LANCZOS)
        if q >= 1: shadow(img, x, BOX_B, 240, 1.0, 45)
        bob = 8 * math.sin(t * 5) if q >= 1 else 0
        comp(img, spr, x - spr.width / 2, BOX_B - spr.height + 6 + bob if q >= 1 else y - spr.height / 2)
        for j, st in enumerate(qt):
            sound_bubble(img, t, st, "QUACK!", BOX_X + [-150, 170, 10][j], 950 - 20 * j, ORANGE, 0.55, 60)
        name_banner(img, t, th)
    else:
        for j, st in enumerate(sound_times(th)):
            sound_bubble(img, t, st, "SQUEAK!", BOX_X + (-170 if j == 0 else 170), 880, (240, 80, 150), 0.75, 66)
        L2 = line_t(th, 2)
        if L2 - 0.2 <= t:
            d = ImageDraw.Draw(img)
            # "little?  soft?" hint marks
            p1 = pop_in(t, wt1(th, 2, "little"), 0.3); p2 = pop_in(t, wt1(th, 2, "soft"), 0.3)
            if p1 > 0: outlined(d, (BOX_X - 140, 905), "little?", font(max(10, int(50 * min(1.1, p1))), True), MINT, stroke=DEEP, sw=6, anchor="mm")
            if p2 > 0: outlined(d, (BOX_X + 150, 905), "soft?", font(max(10, int(50 * min(1.1, p2))), True), PINK, stroke=DEEP, sw=6, anchor="mm")
    draw_label(img, t, th)
    return img

def scene_ball(t):
    th = "ball"
    img = room_bg(th).copy()
    rv = reveal_t(th)
    draw_cards(img, t, th)
    joy = t >= rv
    verse_common(img, t, th)
    pip_listen(img, t, th, joy)
    if t >= rv:
        x0, y0, q = emerge(t, rv, BOX_X, 900, 0.5)
        if q < 1:
            put(img, cached_scaled("ball", ball_img, (), 0.7 * (0.4 + 0.6 * q)), x0, y0, 0)
        else:
            t1 = rv + 0.55
            u = t - t1
            period = 2 * E
            ph = (u % period) / period
            hgt = 330 * (4 * ph * (1 - ph))
            x = BOX_X + 150 * math.sin(2 * math.pi * u / (4 * period))
            r = 0.7 * 120
            contact = max(0.0, 1 - min(ph, 1 - ph) / 0.08)
            sqx, sqy = 1 + 0.25 * contact, 1 - 0.25 * contact
            spr = cached_scaled("ball", ball_img, (), 0.7)
            spr = spr.rotate(-u * 260 % 360, resample=Image.BICUBIC)
            spr = spr.resize((int(spr.width * sqx), int(spr.height * sqy)), Image.LANCZOS)
            shadow(img, x, BOX_B, 200 * (1 - 0.4 * hgt / 330), 1.0, 45)
            comp(img, spr, x - spr.width / 2, BOX_B - spr.height - hgt + 4)
            if contact > 0.5:
                burst2(img, t, t - 0.05, "BOING!", x, BOX_B - 250, PINK, 0.4, 56, WHITE)
        burst2(img, t, rv, "BOING!", BOX_X, 860, PINK, 0.7, 92, WHITE)
        draw_chick(img, t, FRIEND_X, GROUND, 0.55, wing=True, hop=abs(math.sin(math.pi * beat_info(t)[0])) * 40)
        name_banner(img, t, th)
    else:
        draw_chick(img, t, FRIEND_X, GROUND, 0.55, wing=False, hop=hop_arc(t, hop_times(), 0.36, 30))
        for j, st in enumerate(sound_times(th)):
            sound_bubble(img, t, st, "BUMP!", BOX_X + (-170 if j == 0 else 170), 880, GREEN, 0.75, 70)
        for j, st in enumerate(hop_times()):
            burst2(img, t, st, "UP!" if j % 2 == 0 else "DOWN!", BOX_X + (-180 if j % 2 == 0 else 180), 930, ICE, 0.55, 60, DEEP)
    draw_label(img, t, th)
    return img

def scene_train(t):
    th = "train"
    img = room_bg(th).copy()
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    snowfall(lay, t, 0.5, 4, 470, 860, 30)
    img.alpha_composite(lay.crop((560, 470, 980, 860)), (560, 470))
    rv = reveal_t(th)
    draw_cards(img, t, th)
    joy = t >= rv
    verse_common(img, t, th)
    pip_listen(img, t, th, joy)
    if t >= rv:
        x0, y0, q = emerge(t, rv, BOX_X + 60, BOX_B - 120, 0.6)
        if q < 1:
            put(img, cached_scaled("trn", train_img, (0,), 0.6 * (0.4 + 0.6 * q)), x0, y0, 0)
        else:
            u = t - rv - 0.65
            span = verse_e(th) - rv - 0.65
            x = BOX_X + 60 + 120 * math.sin(2 * math.pi * u / max(1.0, span) * 1.0)
            vx = math.cos(2 * math.pi * u / max(1.0, span))
            wph = int((t * 12) % 24)
            spr = cached_scaled("trn", train_img, (wph,), 0.6)
            if vx < 0: spr = ImageOps.mirror(spr)
            jig = 3 * abs(math.sin(t * 14))
            shadow(img, x, BOX_B, 320, 1.0, 45)
            comp(img, spr, x - spr.width / 2, BOX_B - spr.height + 6 - jig)
            chim_x = x + (166 if vx >= 0 else -166) * 0.6 * 0 + ((460 - 280) * 0.6 if vx >= 0 else -(460 - 280) * 0.6)
            ems = [(rv + 0.7 + k * 0.35, chim_x, BOX_B - spr.height + 40) for k in range(int((t - rv - 0.7) / 0.35) + 1)]
            puffs(img, t, [e for e in ems if t - e[0] < 1.4], 0.6, 1.4, (-40 if vx >= 0 else 40, -200))
        for j, st in enumerate(choo_times()):
            sound_bubble(img, t, st, "CHOO CHOO!", BOX_X + (-120 if j == 0 else 120), 950 - 30 * j, RED, 0.7, 58)
        name_banner(img, t, th)
    else:
        for j, st in enumerate(sound_times(th)):
            sound_bubble(img, t, st, "CHUGGA!", BOX_X + (-170 if j == 0 else 170), 880, BLUE, 0.75, 66)
        burst2(img, t, wt1(th, 2, "clack"), "CLACK!", BOX_X - 160, 930, WARM, 0.6, 64, DEEP)
        sound_bubble(img, t, wt1(th, 2, "whistles"), "TOOT TOOT!", BOX_X + 120, 900, PIPC, 0.8, 58)
        ws = wt1(th, 2, "whistles")
        puffs(img, t, [(ws + k * 0.15, BOX_X, BOX_B - 250) for k in range(3)], 0.6, 1.2, (20, -180))
    draw_label(img, t, th)
    return img

INTRO_SH = [(0.0, 0.42), (0.25, 0.42), (0.5, 0.42)]
def scene_intro(t):
    img = room_bg("intro").copy()
    tt = TITLE_T[-1]
    shake = shake_env(t, intro_shakes(), 0.4) + shake_env(t, [TITLE_T[0], TITLE_T[3]], 0.4) * 0.8
    if t < 0.85:
        x, s, b = 540, 1.45, 1180
    else:
        q = _sm((t - 0.85) / 0.6)
        x, s, b = 540 + (700 - 540) * q, 1.45 + (1.0 - 1.45) * q, 1180 + (BOX_B - 1180) * q
    ang = 10 * math.sin(t * 42) * min(1, shake)
    draw_gift(img, t, "intro", x, b, s, ang)
    for j, st in enumerate(intro_shakes()):
        sound_rings(img, t, st, x, b - 160 * s, WHITE, 0.6, 150 * s)
    if t < 0.85:
        burst2(img, t, 0.02, "SHAKE!", 300, 760, RED, 0.8, 90, WHITE)
        burst2(img, t, 0.3, "SHAKE!", 780, 700, RED, 0.6, 90, WHITE)
    q_marks(img, t, 0.15, x, 700 if t < 0.85 else 880, 3, 1.6)
    if t >= 0.85:
        joy = t >= tt
        lift = 0 if t > 1.3 else 400 * (1 - _sm((t - 0.85) / 0.45))
        pip_std(img, t, 300, GROUND, 0.62, flip=120 if joy else 60, joy=joy, lift=-lift if False else 0)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        s1 = "SHAKE THE GIFT!"
        outlined(d, (540, 120), s1, fit_font(d, s1, int(112 * sc), 1010), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 122), s1, fit_font(d, s1, int(112 * sc), 1010), RED, stroke=DEEP, sw=8, anchor="mm")
        s2 = "GUESS WITH PIP!"
        outlined(d, (540, 250), s2, fit_font(d, s2, int(108 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "A Christmas guess-the-sound song!"
        outlined(d, (540, 360), s3, fit_font(d, s3, int(54 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        p = 0.6 + 0.4 * ease_back(min(1, t / 0.35))
        s = "What's inside?"
        outlined(d, (540, 190), s, fit_font(d, s, int(112 * p), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t >= 2 * BAR - 1.0:
        sound_bubble(img, t, 2 * BAR - 0.9, "LET'S LISTEN!", 560, 860, PIPC, 0.9, 62)
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def friends_line(img, t, xs, ground, scale, hops, joy):
    draw_bunny(img, t, xs[0], ground, 0.7 * scale, arms="up" if joy else "down", hop=hop_arc(t, hops, 0.38, 45))
    pip_std(img, t, xs[1], ground, 0.62 * scale, flip=wave_flip(t, joy), joy=joy, lift=hop_arc(t, hops, 0.4, 60))
    draw_chick(img, t, xs[2], ground, 0.55 * scale, wing=joy, hop=hop_arc(t, [h + E for h in hops], 0.35, 40))

def outro_t(): return 18 * BAR
CARDS = [("maracas", ("outro", 0, "shake")), ("duck", ("outro", 0, "listen")), ("ball", ("outro", 0, "guess")), ("train", ("outro", 0, "me"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = room_bg("outro").copy()
    marks = [wt1(*c[1]) for c in CARDS]
    hops = marks + [wt1("outro", 1, w) for w in ("one", "two", "three")] + [end_t + 0.2]
    friends_line(img, t, (150, 370, 560), GROUND, 1.0, hops, t >= marks[0] - 0.1)
    for k, (kind, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02 or t >= end_t: continue
        x = [285, 795, 285, 795][k]; y = [560, 560, 860, 860][k]
        cw, ch = int(330 * min(1.12, p)), int(250 * min(1.12, p))
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2], 30, fill=WHITE, outline=TCOL[kind], width=8)
        ic = toy_icon(kind, max(8, int(150 * min(1.12, p))))
        comp(img, ic, x - ic.width / 2, y - ic.height / 2 - 24 * p)
        nm = {"maracas": "MARACAS", "duck": "DUCKY", "ball": "BALL", "train": "TRAIN"}[kind]
        outlined(dd, (x, y + ch / 2 - 34), nm, font(max(10, int(40 * min(1.1, p))), True), TCOL[kind] if kind != "duck" else GOLD, stroke=DEEP, sw=5, anchor="mm")
    for k, w in enumerate(("one", "two", "three") if t < end_t else ()):
        badge(img, t, wt1("outro", 1, w), 700 + k * 110, 1090, k + 1, [RED, GREEN, BLUE][k])
    confetti(img, t, wt1("outro", 1, "three") + 0.2, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, True)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        s1 = "4 GIFTS GUESSED!"
        outlined(d, (540, 95), s1, fit_font(d, s1, int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Great listening, everyone!"
        outlined(d, (540, 188), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 330), "Merry Christmas!", font(int(80 * s2), True), RED, stroke=WHITE, sw=9, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "maracas": scene_maracas, "duck": scene_duck,
            "ball": scene_ball, "train": scene_train}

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
