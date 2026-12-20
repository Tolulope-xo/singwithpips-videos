"""Sing with Pip #68 — "Road Trip! Buckle Up with Pip!" — original ROUTINE song for the Christmas holiday-travel week:
the four steps of a safe, happy car trip.
V1 PACK THE BAG (hallway: a yellow suitcase pops open on "bag"; socks, jammies, toys, a water bottle and a banana fly in
   from Pip's flipper one by one; on the refrain the lid shuts, the strap buckles CLICK and the case hops: READY!),
V2 BUCKLE UP (inside the car: Pip hops into a red car seat on "Climb", the harness straps slide down over his shoulders
   and CLICK into the buckle, hearts on "hug", green ticks pop up on the left and right straps on "side to side";
   on the refrain the window scenery starts rolling: VROOM!),
V3 LOOK AND COUNT (side view on the road: Pip waves from the back window of the teal family car; parallax hills, a
   stone viaduct ("bridges") and a big tree roll past; three little cars pass in the far lane and get counted 1-2-3),
V4 STOP AND ARRIVE (rest stop with a potty hut: brake squeak, Pip stretches up high and waves to three birds, then we
   arrive at Bunny's house: hugs, hearts, and the car winks on "Thank you for a happy ride!").
Refrain line 4 (V1-V3): "Buckle up, enjoy the ride!" -> that step's tick on the NEW TRIP STEPS strip (4 icons + a mini
car driving along a little road under them for the whole video).
Original rhyme, original tune (B major, 72 BPM "toy-car dembow": laid-back dembow kick/rim pattern, gliding sine sub
bass, Karplus-Strong cuatro off-beat strums, egg-shaker 16ths, soft organ pad, melodica answer licks, toy-horn
beep-beeps; I-iii-vi/IV-V/I B-D#m-G#m/E-F#/B, intro E-F#, outro E-F#-B).
Intro hook = BEEP BEEP! the car zooms in from the left in the first second, hook text "Ready for a road trip?".
Pip's sprite is identical to video #1.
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
RED = (238, 58, 58)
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
NIGHT = (24, 30, 78)
BROWN = (150, 96, 58)
TEAL = (52, 186, 196)
CASE = (255, 196, 60)
THEMES = ["pack", "buckle", "road", "arrive"]
TCOL = {"pack": CASE, "buckle": (255, 110, 110), "road": LEAF, "arrive": PINK}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (B major; line chords B | D#m | G#m-E | F#-B)
M1 = ["F#4", "B4", "D#5", "F#5", "D#5", "C#5", "B4"]
M2 = ["A#4", "F#4", "A#4", "C#5", "D#5", "C#5", "A#4"]
M3 = ["G#4", "B4", "D#5", "B4", "E5", "D#5", "B4"]
M4 = ["C#5", "A#4", "F#4", "A#4", "B4", "D#5", "B4"]
MO1 = ["G#4", "B4", "E5", "G#5", "F#5", "E5", "B4"]
MO2 = ["F#4", "A#4", "C#5", "F#5", "E5", "C#5", "A#4"]
VERSES = [
    ("pack", ["Pack the bag, we're on our way!", "Socks and jam-mies, toys for play,", "Wa-ter bot-tle, snacks in-side,", "Buck-le up, en-joy the ride!"]),
    ("buckle", ["Climb in-to my car seat snug,", "Click! The straps give me a hug!", "Check it twice from side to side,", "Buck-le up, en-joy the ride!"]),
    ("road", ["Out the win-dow, what's to see?", "Hills and bridg-es, a big tree!", "Count the cars on ev-ery side,", "Buck-le up, en-joy the ride!"]),
    ("arrive", ["Stop for pot-ty, stretch up high,", "Wave to birds up in the sky!", "Here we are! Hugs o-pen wide!", "Thank you for a hap-py ride!"]),
]
OUTRO = ["Pack it, click it, off we go!", "Safe and hap-py, nice and slow!"]
TITLE_WORDS = ["Road", "Trip!", "Buckle", "Up", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("pack", 2, 6), ("buckle", 6, 10), ("road", 10, 14), ("arrive", 14, 18), ("outro", 18, 21)]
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

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / max(1e-6, dur)))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# key moments
ITEMS = [("socks", 1, "socks"), ("jammies", 1, "jammies"), ("toys", 1, "toys"), ("bottle", 2, "water"), ("banana", 2, "snacks")]
def item_times(): return [wt1("pack", r, w) for _, r, w in ITEMS]
def bag_open_t(): return wt1("pack", 0, "bag")
def bag_close_t(): return wt1("pack", 3, "buckle")
def climb_t(): return wt1("buckle", 0, "climb")
def click_t(): return wt1("buckle", 1, "click")
def check_times(): return [wt1("buckle", 2, "side", 0), wt1("buckle", 2, "side", 1)]
def roll_t(): return wt1("buckle", 3, "enjoy")
def count_times(): return [wt1("road", 2, "cars"), wt1("road", 2, "every"), wt1("road", 2, "side")]
def stop_t(): return wt1("arrive", 0, "stop")
def home_t(): return line_t("arrive", 2) - 0.15
def done_times():
    return [wt1(th, 3, "ride") for th in THEMES]

def sfx_events():
    ev = [(0.12, ("honk", 0)), (0.05, ("vroom", 1))]
    ev.append((bag_open_t(), ("pop", 0)))
    for k, st in enumerate(item_times()): ev.append((st, ("toss", k)))
    ev.append((bag_close_t(), ("zip", 0))); ev.append((wt1("pack", 3, "up"), ("click", 0)))
    ev.append((climb_t(), ("boing", 0))); ev.append((click_t(), ("click", 1)))
    ev.append((wt1("buckle", 1, "hug"), ("chime", 0)))
    for k, st in enumerate(check_times()): ev.append((st, ("ding", k)))
    ev.append((wt1("buckle", 3, "buckle"), ("click", 2)))
    ev.append((roll_t(), ("vroom", 0)))
    ev.append((wt1("road", 0, "window"), ("whoosh", 0)))
    for k, w in enumerate(("hills", "bridges", "tree")): ev.append((wt1("road", 1, w), ("ding", k + 2)))
    for k, st in enumerate(count_times()): ev.append((st - 0.25, ("whoosh", k + 1))); ev.append((st, ("blip", k)))
    ev.append((wt1("road", 3, "buckle"), ("click", 3)))
    ev.append((stop_t(), ("brake", 0)))
    ev.append((wt1("arrive", 0, "stretch"), ("rise", 0)))
    ev.append((wt1("arrive", 1, "birds"), ("tweet", 0))); ev.append((wt1("arrive", 1, "sky"), ("tweet", 1)))
    ev.append((wt1("arrive", 2, "here"), ("honk", 1)))
    ev.append((wt1("arrive", 2, "hugs"), ("chime", 1)))
    for th in THEMES: ev.append((wt1(th, 3, "ride"), ("tada", 0)))
    ev.append((wt1("arrive", 3, "ride") + 0.35, ("honk", 2)))
    for k, w in enumerate(("pack", "click", "go")): ev.append((wt1("outro", 0, w), ("ping", k)))
    ev.append((wt1("outro", 1, "safe"), ("ping", 3)))
    ev.append((wt1("outro", 1, "slow"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def ks(m, d=0.6, bright=0.6, decay=0.995):      # Karplus-Strong plucked string (cuatro)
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
    def sub(m, d=0.5, glide=0.0):    # sine sub bass with a little pitch glide into the note
        t = T(d); f = midi_f(m) * (1 + glide * np.exp(-t * 25))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.008) * np.clip((d - t) / 0.06, 0, 1) * np.exp(-t * 1.2)
    @functools.lru_cache(None)
    def organ(m, d=1.6):        # soft organ pad
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)
        y *= 1 + 0.15 * np.sin(2 * np.pi * 5.5 * t)
        return y * np.minimum(1, t / 0.2) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def melodica(m, d=0.35):   # reedy melodica: odd+even harmonics, breathy attack, vibrato
        t = T(d); f = midi_f(m) * (1 + 0.004 * np.sin(2 * np.pi * 6 * t))
        ph = np.cumsum(f) / SR
        y = sum(np.sin(2 * np.pi * h * ph) * (0.75 ** h) * (1.0 if h % 2 else 0.6) for h in range(1, 9))
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def ocarina(m, d=0.42):     # instrumental lead: soft ocarina
        t = T(d); f = midi_f(m) * (1 + 0.005 * np.sin(2 * np.pi * 5 * t))
        ph = np.cumsum(f) / SR
        y = np.sin(2 * np.pi * ph) + 0.12 * np.sin(4 * np.pi * ph)
        return y * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 48 + 80 * np.exp(-t * 32)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def rim(k=0):               # dembow rim/snare: tonal knock + short noise
        t = T(0.12)
        return (0.7 * np.sin(2 * np.pi * 820 * t) * np.exp(-t * 70) + 0.5 * noise_hp(0.12, 3, 20 + k) * np.exp(-t * 45))
    @functools.lru_cache(None)
    def shaker(k=0):
        t = T(0.06); return noise_hp(0.06, 2, 60 + k % 7) * np.sin(np.pi * t / 0.06) ** 2
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def slide(d=0.4, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def horn(m1, m2, d=0.13):    # toy car horn: two square-ish notes together
        t = T(d)
        y = sum(np.tanh(3 * np.sin(2 * np.pi * midi_f(m) * t)) for m in (m1, m2)) * 0.5
        return y * np.minimum(1, t / 0.005) * np.clip((d - t) / 0.02, 0, 1)
    def honk(st, g=1.0):
        for j in range(2): add(horn(N["A4"], N["C#5"]), st + j * 0.19, 0.09 * g)
    def vroom(d=0.9):
        t = T(d); f = 55 + 70 * (t / d) ** 0.7
        ph = np.cumsum(f) / SR
        y = (2 * (ph % 1) - 1) * 0.6 + noise_hp(d, 6, 5) * 0.25
        return y * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.25, 0, 1)
    def zipper(d=0.5):
        t = T(d); y = noise_hp(d, 2, 44) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (40 + 60 * t / d) * t)))
        return y * np.minimum(1, t / 0.01) * np.clip((d - t) / 0.05, 0, 1) * 0.6
    def clickk():
        t = T(0.09)
        return (noise_hp(0.09, 2, 71) * np.exp(-t * 120) + 0.6 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90)
                + (t > 0.045) * noise_hp(0.09, 2, 72) * np.exp(-np.maximum(0, t - 0.045) * 120))
    def boing(d=0.4):
        t = T(d); f = 220 + 140 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 200 * t
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * np.minimum(1, t / 0.005)
    def whoosh(d=0.6, seed=3):
        t = T(d); x = np.random.default_rng(seed).standard_normal(len(t))
        k = 12; y = np.convolve(x, np.ones(k) / k, "same")
        return y * np.sin(np.pi * t / d) ** 2 * 2.0
    def tweet(st, g=1.0):
        for j in range(3):
            t = T(0.09); f = 2600 + 1400 * (t / 0.09)
            add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.09), st + j * 0.12, 0.05 * g)
    def brake(d=0.35):
        t = T(d); f = 2300 - 500 * t / d
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.3 * np.sin(2 * np.pi * 30 * t)) * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.05, 0, 1)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["B5"], N["D#6"], N["F#6"], N["B6"]]): add(glock(m, 0.7), st + j * 0.07, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("B4", "D#5", "F#5", "B5")): add(melodica(N[m], 0.9), st + j * 0.05, 0.045 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.035 * g)

    CH = {"B": (59, 63, 66), "D#m": (58, 63, 66), "G#m": (59, 63, 68), "E": (59, 64, 68), "F#": (58, 61, 66)}
    ROOT = {"B": 35, "D#m": 39, "G#m": 32, "E": 40, "F#": 30}
    bars = [["E"], ["F#"]] + [["B"], ["D#m"], ["G#m", "E"], ["F#", "B"]] * 4 + [["E"], ["F#"], ["B"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            half = BAR / len(chs)
            for ci, ch in enumerate(chs):
                c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]
                # sine sub: dembow-locked hits on 1 and the "and" of 2 (per half bar when two chords)
                hits = [0, 1.5, 2.5] if len(chs) == 1 else [0, 1.5]
                for k, hq in enumerate(hits): add(sub(r + 12, Q * 0.9, 0.04 if k == 0 else 0.0), c0 + hq * Q, 0.30)
                for m in cv: add(organ(m, half + 0.3), c0, 0.012)
                # KS cuatro: off-beat chord strums (down-strum spread 14 ms)
                for k in range(int(4 / len(chs))):
                    st = c0 + (k + 0.5) * Q
                    for j, m in enumerate(cv + (cv[0] + 12,)): add(ks(m + 12, 0.32, 0.7, 0.993), st + j * 0.014, 0.030)
            if b >= 2:
                for k in range(4):                     # dembow: kick every beat, rim on the "a" of 1 and the "and" of 2
                    add(kick(), t0 + k * Q, 0.16 if k % 2 == 0 else 0.11)
                for cell in range(2):
                    c = t0 + cell * 2 * Q
                    add(rim(cell), c + 0.75 * Q, 0.09); add(rim(cell + 2), c + 1.5 * Q, 0.10)
                for k in range(16): add(shaker(k), t0 + k * Q / 4, 0.035 if k % 2 else 0.018)
                if role == 3:
                    for k in range(4): add(glock(N["F#6"] + [0, -2, -3, -7][k] + 5, 0.4), t0 + k * Q + Q / 2, 0.018)
            else:
                for k in range(8): add(shaker(k), t0 + k * Q / 2, 0.02)
            # melodica answer licks after lines 1 and 3
            if role in (0, 2) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[1] + 12] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24]
                for j, m in enumerate(lick): add(melodica(m, Q / 2 * 0.9), t0 + 3 * Q + j * Q / 4, 0.035)
        else:
            for j, m in enumerate((47, 59, 63, 66, 71, 75)): add(organ(m, 2.4), t0 + j * 0.04, 0.03)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.035)
    # intro hook: car zooms in + beep beep + title arpeggio
    for k in range(6):
        add(glock(N["B5"] + [0, 4, 7, 9, 12, 16][k], 0.6), TITLE_T[k] + 0.03, 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "honk": honk(st, 1.0 if arg != 2 else 0.7)
        elif kind == "vroom": add(vroom(0.9 if arg == 0 else 0.7), st, 0.05 if arg == 0 else 0.04)
        elif kind == "pop": add(slide(0.25, 400, 900), st, 0.04); add(clickk(), st, 0.06)
        elif kind == "toss": add(slide(0.3, 600 + 80 * arg, 1300 + 80 * arg), st, 0.025); add(glock(N["B5"] + [0, 2, 4, 7, 9][arg], 0.4), st + 0.35, 0.05)
        elif kind == "zip": add(zipper(0.5), st, 0.06)
        elif kind == "click": add(clickk(), st, 0.12)
        elif kind == "boing": add(boing(0.4), st, 0.05)
        elif kind == "chime": chimes(st, 0.035)
        elif kind == "ding": add(glock(N["F#6"] + [0, 4, -2, 0, 3][arg], 0.5), st, 0.05)
        elif kind == "whoosh": add(whoosh(0.6, 3 + arg), st, 0.05)
        elif kind == "blip": add(glock(N["B5"] + [0, 4, 7][arg], 0.35), st, 0.05); add(glock(N["B6"] + [0, 4, 7][arg], 0.25), st + 0.06, 0.02)
        elif kind == "brake": add(brake(0.35), st, 0.025)
        elif kind == "rise": add(slide(0.6, 400, 1300), st, 0.03)
        elif kind == "tweet": tweet(st)
        elif kind == "ping": add(glock(N["B5"] + [0, 4, 7, 12][arg], 0.6), st, 0.06)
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

# ---------------------------------------------------------------- road-trip kit (NEW original designs)
STRIP_Y = 300
SKY_TOP, SKY_BOT = (110, 190, 255), (205, 236, 255)

# family car: side view facing right, design units 700 x 430 (wheel bottoms at y=430)
CAR_W, CAR_H, OY = 700, 430, 50
WHEELS = [(165, OY + 318), (545, OY + 318)]
WHEEL_R = 62
REAR_WIN = (175, OY + 62, 330, OY + 170)

@functools.lru_cache(None)
def car_img(k=1.0, wink=False, roof=False, col=TEAL):
    def f(d, s):
        s2 = s * k
        def R(box, r, **kw):
            if "width" in kw: kw["width"] = max(1, int(kw["width"] * s2))
            d.rounded_rectangle([v * s2 for v in box], int(r * s2), **kw)
        def EL(box, **kw):
            if "width" in kw: kw["width"] = max(1, int(kw["width"] * s2))
            d.ellipse([v * s2 for v in box], **kw)
        dk = darker(col, 40)
        if roof:   # roof rack with the yellow suitcase + a red present
            R((185, OY + 22, 520, OY + 36), 6, fill=(120, 130, 150))
            for x in (215, 485): R((x - 6, OY + 26, x + 6, OY + 44), 3, fill=(120, 130, 150))
            R((200, OY - 48, 360, OY + 24), 14, fill=CASE, outline=darker(CASE, 50), width=5)
            R((262, OY - 62, 298, OY - 44), 6, outline=darker(CASE, 60), width=6)
            for x in (240, 320): d.line([(x * s2, (OY - 46) * s2), (x * s2, (OY + 22) * s2)], fill=darker(CASE, 35), width=max(1, int(8 * s2)))
            R((385, OY - 36, 490, OY + 24), 8, fill=RED)
            d.rectangle([428 * s2, (OY - 36) * s2, 446 * s2, (OY + 24) * s2], fill=YEL)
            EL((412, OY - 56, 438, OY - 34), fill=YEL); EL((436, OY - 56, 462, OY - 34), fill=YEL)
        # cabin + body
        R((140, OY + 35, 560, OY + 210), 85, fill=col)
        d.polygon([(470 * s2, (OY + 50) * s2), (612 * s2, (OY + 182) * s2), (470 * s2, (OY + 182) * s2)], fill=col)
        R((20, OY + 170, 690, OY + 322), 62, fill=col)
        R((40, OY + 238, 670, OY + 258), 10, fill=lighter(col, 30))
        # wheel arches
        for wx, wy in WHEELS: d.pieslice([(wx - 82) * s2, (wy - 82) * s2, (wx + 82) * s2, (wy + 82) * s2], 180, 360, fill=(40, 48, 70))
        R((20, OY + 300, 690, OY + 330), 14, fill=col)
        for wx, wy in WHEELS: d.pieslice([(wx - 76) * s2, (wy - 76) * s2, (wx + 76) * s2, (wy + 76) * s2], 180, 360, fill=(40, 48, 70))
        # windows (transparent, tinted glass) so a passenger shows through
        glass = (215, 238, 255, 70)
        R(REAR_WIN, 40, fill=glass, outline=dk, width=8)
        d.polygon([(355 * s2, (OY + 66) * s2), (470 * s2, (OY + 66) * s2), (560 * s2, (OY + 170) * s2), (355 * s2, (OY + 170) * s2)], fill=glass, outline=dk, width=max(1, int(8 * s2)))
        d.line([(200 * s2, (OY + 150) * s2), (250 * s2, (OY + 80) * s2)], fill=(255, 255, 255, 120), width=max(1, int(10 * s2)))
        d.line([(390 * s2, (OY + 150) * s2), (440 * s2, (OY + 80) * s2)], fill=(255, 255, 255, 120), width=max(1, int(10 * s2)))
        d.line([(342 * s2, (OY + 60) * s2), (342 * s2, (OY + 300) * s2)], fill=dk, width=max(1, int(5 * s2)))
        R((292, OY + 206, 326, OY + 218), 5, fill=lighter(col, 60))
        # wreath on the door (holiday trip)
        EL((396, OY + 214, 452, OY + 270), outline=(40, 140, 70), width=13)
        for a in range(0, 360, 60):
            x = 424 + 24 * math.cos(math.radians(a)); y = OY + 242 + 24 * math.sin(math.radians(a))
            EL((x - 4, y - 4, x + 4, y + 4), fill=RED)
        d.polygon([(412 * s2, (OY + 262) * s2), (436 * s2, (OY + 262) * s2), (424 * s2, (OY + 272) * s2)], fill=RED)
        # friendly face: headlight eye + smile at the front, red tail light at the back
        if wink:
            d.arc([630 * s2, (OY + 196) * s2, 684 * s2, (OY + 236) * s2], 200, 340, fill=NAVY, width=max(1, int(7 * s2)))
        else:
            EL((628, OY + 186, 686, OY + 244), fill=(255, 250, 220), outline=dk, width=4)
            EL((648, OY + 200, 674, OY + 232), fill=NAVY)
            EL((654, OY + 204, 663, OY + 213), fill=WHITE)
        d.arc([598 * s2, (OY + 238) * s2, 676 * s2, (OY + 292) * s2], 30, 150, fill=NAVY, width=max(1, int(6 * s2)))
        EL((606, OY + 214, 628, OY + 230), fill=(255, 150, 170))
        R((22, OY + 194, 44, OY + 236), 8, fill=(255, 80, 80))
        R((650, OY + 286, 704, OY + 318), 12, fill=(200, 206, 220))
        R((-4, OY + 286, 50, OY + 318), 12, fill=(200, 206, 220))
    return aa_layer((int(CAR_W * k) + 8, int(CAR_H * k) + 4), f)

@functools.lru_cache(None)
def wheel_img(k=1.0):
    r = WHEEL_R * k
    n = int(2 * r + 6)
    def f(d, s):
        c = n / 2
        d.ellipse([(c - r) * s, (c - r) * s, (c + r) * s, (c + r) * s], fill=(34, 36, 48))
        d.ellipse([(c - r * 0.58) * s, (c - r * 0.58) * s, (c + r * 0.58) * s, (c + r * 0.58) * s], fill=(214, 220, 232))
        for j in range(5):
            a = j * 2 * math.pi / 5
            x, y = c + r * 0.36 * math.cos(a), c + r * 0.36 * math.sin(a)
            d.ellipse([(x - r * 0.09) * s, (y - r * 0.09) * s, (x + r * 0.09) * s, (y + r * 0.09) * s], fill=(130, 138, 160))
        d.ellipse([(c - r * 0.16) * s, (c - r * 0.16) * s, (c + r * 0.16) * s, (c + r * 0.16) * s], fill=RED)
    return aa_layer((n, n), f)

def pip_window(img, t, x, y, s, wave=False, joy=False):
    """Pip's head + shoulders filling a window centred at (x, y), sprite scale s (drawn BEFORE the car body)."""
    beat, ph = beat_info(t)
    lo = last_onset(t); singing = lo is not None and t - lo < 0.16
    flip = (120 if (math.floor(beat * 2) % 2 == 0) else 70) if wave else 5
    blink = (t % 3.7) < 0.12
    bottom = y - 165 * s + 440 * s - abs(math.sin(math.pi * ph)) * 6
    paste_rot(img, pip_sprite(flip, singing, blink, joy), x, bottom, math.sin(math.pi * beat) * 4, s)

def draw_car(img, t, cx, bottom, k=1.0, pip=True, spin=0.0, wink=False, roof=False, bounce=0.0, wave=False, joy=False, pip_s=None):
    x0 = cx - CAR_W * k / 2
    y0 = bottom - CAR_H * k - bounce
    if pip:
        wx = x0 + (REAR_WIN[0] + REAR_WIN[2]) / 2 * k; wy = y0 + (REAR_WIN[1] + REAR_WIN[3]) / 2 * k + 6 * k
        pip_window(img, t, wx, wy, pip_s or 0.42 * k, wave, joy)
    shadow(img, cx, bottom, CAR_W * k * 0.95, 1.0, 60)
    comp(img, car_img(round(k, 3), wink, roof), x0, y0)
    wsp = wheel_img(round(k, 3))
    rot = wsp.rotate(-spin % 360, resample=Image.BICUBIC)
    for wx, wy in WHEELS:
        comp(img, rot, x0 + wx * k - rot.width / 2, bottom - (CAR_H - wy) * k - rot.height / 2)

def spin_for(dist, k=1.0): return math.degrees(dist / (WHEEL_R * k))

# ---------------------------------------------------------------- outdoor layers
def sky_bg(d, top=SKY_TOP, bot=SKY_BOT, h=1100):
    for y in range(0, h, 4):
        q = y / h
        d.rectangle([0, y, W, y + 4], fill=blend(top, bot, q))

def hill_layer(seed, base, hmin, hmax, col, width=2 * W, n=9):
    lay = Image.new("RGBA", (width, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = random.Random(seed)
    for k in range(n + 1):
        x = k * width / n; hw = rng.uniform(170, 260); hh = rng.uniform(hmin, hmax)
        for dx in (0, width):
            d.ellipse([x + dx - hw - width, base - hh, x + dx + hw - width, base + hh], fill=col)
            d.ellipse([x + dx - hw, base - hh, x + dx + hw, base + hh], fill=col)
    d.rectangle([0, base, width, base + 400], fill=col)
    return lay

@functools.lru_cache(None)
def far_hills(): return hill_layer(3, 980, 120, 220, (150, 205, 160))
@functools.lru_cache(None)
def near_hills(): return hill_layer(8, 1050, 70, 140, (110, 190, 120))
@functools.lru_cache(None)
def bush_layer():
    lay = Image.new("RGBA", (2 * W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = random.Random(4)
    for k in range(14):
        x = k * 2 * W / 14 + rng.uniform(-30, 30)
        if k % 3 == 0:
            tree(d, x, 1068, 0.55, (70, 165, 85))
        else:
            for dx, rr in ((-30, 34), (0, 44), (32, 32)): d.ellipse([x + dx - rr, 1068 - rr * 1.5, x + dx + rr, 1068 + rr * 0.3], fill=(80, 170, 90))
    return lay

def scroll(img, lay, off):
    off = int(off) % lay.width
    comp(img, lay.crop((off, 0, min(lay.width, off + W), H)), 0, 0)
    if off + W > lay.width:
        comp(img, lay.crop((0, 0, off + W - lay.width, H)), lay.width - off, 0)

ROAD_TOP, FAR_LANE, NEAR_Y = 1070, 1120, 1238
def road_fg(img, off):
    d = ImageDraw.Draw(img)
    d.rectangle([0, ROAD_TOP, W, 1262], fill=(108, 112, 128))
    d.rectangle([0, ROAD_TOP, W, ROAD_TOP + 8], fill=(200, 200, 210))
    d.rectangle([0, 1262, W, H], fill=(120, 196, 110))
    d.rectangle([0, 1256, W, 1266], fill=(220, 220, 228))
    o = int(off) % 160
    for x in range(-o, W + 160, 160): d.rounded_rectangle([x, 1146, x + 90, 1156], 4, fill=(255, 236, 140))
    rng = random.Random(2)
    for k in range(22):
        x = (rng.uniform(0, 2 * W) - off * 1.1) % (W + 80) - 40; y = rng.uniform(1300, 1880)
        d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(150, 214, 130))

def viaduct(img, x, base=905, n=4):
    """stone viaduct (bridges!) in the far valley, centred at x."""
    d = ImageDraw.Draw(img)
    w = n * 120
    x0 = x - w / 2
    d.rectangle([x0 - 10, base - 160, x0 + w + 10, base - 128], fill=(196, 170, 150))
    d.rectangle([x0, base - 128, x0 + w, base], fill=(176, 148, 128))
    for k in range(n):
        ax = x0 + k * 120 + 60
        d.rounded_rectangle([ax - 40, base - 96, ax + 40, base + 60], 40, fill=(150, 205, 160))
    for k in range(n + 1):
        d.line([(x0 + k * 120, base - 128), (x0 + k * 120, base)], fill=(160, 132, 112), width=4)
    d.rectangle([x0 - 30, base - 2, x0 + w + 30, base + 18], fill=(120, 190, 230))

def big_tree(img, x, base=1072, s=1.45):
    d = ImageDraw.Draw(img)
    tree(d, x, base, s, (60, 160, 80))
    rng = random.Random(9)
    for k in range(7):
        dx, dy = rng.uniform(-110, 110) * s / 1.45, rng.uniform(-420, -230) * s / 1.45
        d.ellipse([x + dx - 9, base + dy - 9, x + dx + 9, base + dy + 9], fill=(255, 120, 90))

def mini_car(img, x, bottom, k, col, spin):
    spr = car_img(round(k, 3), False, False, col)
    x0 = x - CAR_W * k / 2
    comp(img, spr.transpose(Image.FLIP_LEFT_RIGHT), x0, bottom - CAR_H * k)
    wsp = wheel_img(round(k, 3)).rotate(spin % 360, resample=Image.BICUBIC)
    for wx, wy in WHEELS:
        comp(img, wsp, x0 + (CAR_W - wx) * k - wsp.width / 2, bottom - (CAR_H - wy) * k - wsp.height / 2)

# ---------------------------------------------------------------- props: suitcase + items
CASE_BOX = (180, 1000, 540, 1215)
SLOTS = [(232, 1012), (300, 1000), (372, 1010), (440, 996), (500, 1008)]

@functools.lru_cache(None)
def item_img(kind):
    w, h = 140, 150
    def f(d, s):
        if kind == "socks":
            for k, col in ((0, (255, 110, 150)), (1, (120, 170, 255))):
                ox = 22 + k * 50
                ell(d, s, (ox, 20, ox + 40, 30), fill=col)
                d.rectangle([ox * s, 24 * s, (ox + 40) * s, 100 * s], fill=col)
                ell(d, s, (ox - 22, 82, ox + 40, 126), fill=col)
                for yy in (40, 58): d.rectangle([ox * s, yy * s, (ox + 40) * s, (yy + 8) * s], fill=WHITE)
        elif kind == "jammies":
            col = (150, 120, 240)
            poly(d, s, [(30, 30), (110, 30), (136, 70), (112, 84), (106, 140), (34, 140), (28, 84), (4, 70)], fill=col)
            for yy in (54, 82, 110): d.rectangle([30 * s, yy * s, 110 * s, (yy + 10) * s], fill=(255, 230, 120))
            ell(d, s, (54, 22, 86, 44), fill=(120, 90, 210))
        elif kind == "toys":
            ell(d, s, (8, 60, 82, 134), fill=RED)
            d.arc([8 * s, 60 * s, 82 * s, 134 * s], 0, 360, fill=WHITE, width=0)
            d.rectangle([8 * s, 92 * s, 82 * s, 102 * s], fill=WHITE)
            # little teddy
            for dx in (78, 122): ell(d, s, (dx - 12, 18, dx + 12, 42), fill=(196, 140, 90))
            ell(d, s, (76, 24, 124, 72), fill=(196, 140, 90))
            ell(d, s, (72, 62, 128, 138), fill=(196, 140, 90))
            ell(d, s, (86, 80, 114, 122), fill=(236, 200, 160))
            for dx in (91, 109): ell(d, s, (dx - 4, 40, dx + 4, 48), fill=INK)
            ell(d, s, (95, 50, 105, 58), fill=INK)
        elif kind == "bottle":
            d.rounded_rectangle([42 * s, 40 * s, 98 * s, 146 * s], int(16 * s), fill=(110, 200, 255))
            d.rectangle([42 * s, 84 * s, 98 * s, 112 * s], fill=WHITE)
            d.rounded_rectangle([52 * s, 14 * s, 88 * s, 44 * s], int(8 * s), fill=(60, 200, 150))
            ell(d, s, (60, 90, 80, 106), fill=PIPC)
        elif kind == "banana":
            pts = bez((14, 60), (40, 150), (110, 150), (134, 50), 20)
            pts2 = bez((134, 50), (100, 110), (50, 110), (14, 60), 20)
            poly(d, s, pts + pts2, fill=(255, 220, 60))
            ell(d, s, (126, 40, 140, 58), fill=(130, 100, 40))
    return aa_layer((w, h), f)

def suitcase(img, t, lid_q, items_shown, hop=0.0, buckled=False):
    """lid_q: 0 = open (lid up behind), 1 = shut."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = CASE_BOX
    y0 -= hop; y1 -= hop
    shadow(img, (x0 + x1) / 2, CASE_BOX[3], 400, 1.0, 70)
    d = ImageDraw.Draw(img)
    lid_h = 250 * math.cos(lid_q * math.pi / 2)
    def lid():
        if lid_h > 4:
            d.rounded_rectangle([x0, y0 - lid_h, x1, y0 + 20], 24, fill=darker(CASE, 25))
            if lid_h < 30: return
            d.rounded_rectangle([x0 + 18, y0 - lid_h + 16, x1 - 18, y0 + 6], 16, fill=(120, 190, 240))
            for k in range(1, 5):
                yy = y0 - lid_h + 16 + k * (lid_h - 10) / 5
                d.line([(x0 + 18, yy), (x1 - 18, yy)], fill=(150, 210, 250), width=5)
    if lid_q < 0.5: lid()
    if lid_q < 0.75:
        for (x, y), (kind, st, tl) in zip(SLOTS, items_shown):
            spr = item_img(kind)
            comp(img, spr, x - spr.width / 2, y - spr.height + 40 - hop)
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=CASE, outline=darker(CASE, 50), width=6)
    for x in (x0 + 90, x1 - 90): d.rectangle([x - 8, y0 + 6, x + 8, y1 - 6], fill=darker(CASE, 30))
    d.ellipse([x0 + 30, y1 - 8, x0 + 70, y1 + 22], fill=(70, 70, 90)); d.ellipse([x1 - 70, y1 - 8, x1 - 30, y1 + 22], fill=(70, 70, 90))
    if lid_q >= 0.5:
        lid()
    if lid_q >= 0.98:
        d.rounded_rectangle([x0 - 4, y0 - 16, x1 + 4, y0 + 22], 14, fill=darker(CASE, 25))
        d.rounded_rectangle([(x0 + x1) / 2 - 50, y0 - 56, (x0 + x1) / 2 + 50, y0 - 14], 14, outline=darker(CASE, 70), width=12)
        cx = (x0 + x1) / 2
        d.rectangle([cx - 20, y0 - 10, cx + 20, y0 + 110], fill=(150, 96, 58))
        if buckled:
            d.rounded_rectangle([cx - 30, y0 + 70, cx + 30, y0 + 118], 8, outline=(230, 230, 240), width=8)

def item_flight(img, t, kind, st, slot):
    """item flies from Pip's flipper to its slot: start st - 0.15, land st + 0.35."""
    q = (t - (st - 0.15)) / 0.5
    if not (0 <= q < 1): return
    sx, sy = 770, 1000; ex, ey = slot[0], slot[1] - 70
    x = sx + (ex - sx) * q; y = sy + (ey - sy) * q - 260 * math.sin(math.pi * q)
    put(img, item_img(kind), x, y, 360 * q * (1 if kind != "bottle" else 0.5))

# ---------------------------------------------------------------- birds, ticks, icons
def bird(d, x, y, s, flap, col=(255, 140, 70)):
    d.ellipse([x - 22 * s, y - 16 * s, x + 22 * s, y + 16 * s], fill=col)
    d.ellipse([x + 10 * s, y - 24 * s, x + 34 * s, y], fill=col)
    d.ellipse([x + 22 * s, y - 18 * s, x + 28 * s, y - 12 * s], fill=INK)
    d.polygon([(x + 32 * s, y - 14 * s), (x + 46 * s, y - 10 * s), (x + 32 * s, y - 6 * s)], fill=YEL)
    wy = -30 * s if flap else 14 * s
    d.polygon([(x - 10 * s, y - 4 * s), (x + 12 * s, y - 4 * s), (x - 6 * s, y + wy)], fill=darker(col, 30))

def tick(d, x, y, s, col=GREEN):
    pts = [(x - 34 * s, y), (x - 10 * s, y + 26 * s), (x + 38 * s, y - 30 * s)]
    d.line(pts, fill=WHITE, width=int(30 * s), joint="curve")
    d.line(pts, fill=col, width=int(18 * s), joint="curve")

def icon(d, kind, x, y, s=1.0):
    if kind == "pack":
        d.rounded_rectangle([x - 30 * s, y - 18 * s, x + 30 * s, y + 24 * s], int(8 * s), fill=CASE, outline=darker(CASE, 60), width=3)
        d.rounded_rectangle([x - 12 * s, y - 30 * s, x + 12 * s, y - 16 * s], int(4 * s), outline=darker(CASE, 70), width=4)
        for xx in (x - 14 * s, x + 14 * s): d.line([(xx, y - 16 * s), (xx, y + 22 * s)], fill=darker(CASE, 40), width=4)
    elif kind == "buckle":
        d.line([(x - 22 * s, y - 34 * s), (x, y + 4 * s)], fill=NAVY, width=int(10 * s))
        d.line([(x + 22 * s, y - 34 * s), (x, y + 4 * s)], fill=NAVY, width=int(10 * s))
        d.rounded_rectangle([x - 20 * s, y - 4 * s, x + 20 * s, y + 24 * s], int(6 * s), fill=(190, 196, 210))
        d.ellipse([x - 8 * s, y + 2 * s, x + 8 * s, y + 18 * s], fill=RED)
    elif kind == "road":
        d.rounded_rectangle([x - 32 * s, y - 26 * s, x + 32 * s, y + 26 * s], int(10 * s), fill=(150, 215, 255), outline=WHITE, width=4)
        d.ellipse([x - 40 * s, y + 2 * s, x + 6 * s, y + 46 * s], fill=LEAF)
        d.ellipse([x - 4 * s, y + 8 * s, x + 40 * s, y + 46 * s], fill=(70, 170, 90))
        d.ellipse([x + 8 * s, y - 20 * s, x + 24 * s, y - 4 * s], fill=YEL)
        d.rectangle([x - 34 * s, y + 26 * s, x + 34 * s, y + 34 * s], fill=WHITE)
    elif kind == "arrive":
        d.polygon([(x - 34 * s, y - 2 * s), (x, y - 34 * s), (x + 34 * s, y - 2 * s)], fill=RED)
        d.rectangle([x - 26 * s, y - 2 * s, x + 26 * s, y + 28 * s], fill=(255, 236, 200))
        d.rounded_rectangle([x - 8 * s, y + 6 * s, x + 8 * s, y + 28 * s], int(6 * s), fill=(150, 96, 58))

def strip_x(k): return 200 + k * 205
def draw_strip(img, t, final=False):
    d = ImageDraw.Draw(img)
    y = STRIP_Y
    d.rounded_rectangle([110, y + 62, 930, y + 80], 9, fill=(108, 112, 128), outline=WHITE, width=3)
    for x in range(130, 920, 50): d.line([(x, y + 71), (x + 22, y + 71)], fill=(255, 236, 140), width=3)
    dt = done_times()
    for k, th in enumerate(THEMES):
        x = strip_x(k)
        done = t >= dt[k] or final
        cur = (verse_t(th) <= t < verse_e(th)) and not done
        r = 46 * (1 + (0.12 if cur else 0) * (0.5 + 0.5 * math.sin(t * 6)))
        if done and t - dt[k] < 0.35: r *= 1 + 0.4 * (1 - (t - dt[k]) / 0.35)
        d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=YEL if cur else WHITE)
        d.ellipse([x - r, y - r, x + r, y + r], fill=blend(TCOL[th], WHITE, 0.55) if not done else blend(TCOL[th], WHITE, 0.2))
        icon(d, th, x, y, r / 46 * 0.95)
        if done: tick(d, x + 34, y + 30, 0.55)
    # mini car drives along the little road for the whole video
    q = min(1, max(0, t / (18 * BAR)))
    mx = 120 + (900 - 120) * q
    mini = car_img(0.12, False, False)
    comp(img, mini, mx - mini.width / 2, y + 66 - mini.height)
    for wx, wy in WHEELS:
        d.ellipse([mx - CAR_W * 0.06 + wx * 0.12 - 7, y + 66 - (CAR_H - wy) * 0.12 - 7, mx - CAR_W * 0.06 + wx * 0.12 + 7, y + 66 - (CAR_H - wy) * 0.12 + 7], fill=(34, 36, 48))

LABEL = {"pack": "STEP 1: PACK THE BAG", "buckle": "STEP 2: BUCKLE UP", "road": "STEP 3: LOOK AND COUNT", "arrive": "STEP 4: STOP + ARRIVE"}
SUB = {"pack": ["Pack your bag!", "Socks, jammies, toys!", "Water + snacks!", "Bag is ready!"],
       "buckle": ["Into the car seat!", "Click! Snug straps!", "Check both sides!", "Ready to go!"],
       "road": ["What can you see?", "Hills, bridges, a tree!", "Count the cars!", "Enjoy the ride!"],
       "arrive": ["Potty + stretch!", "Wave to the birds!", "We're here! Hugs!", "Say thank you!"]}
def role_at(th, t):
    r = 0
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = LABEL[th]
    f = fit_font(d, txt, int(80 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = role_at(th, t)
    sub = SUB[th][role]
    outlined(d, (540, 186), sub, fit_font(d, sub, 58, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"pack": CASE, "bag": CASE, "way": PIPC, "socks": PINK, "jammies": LAV, "toys": RED, "play": YEL,
        "water": ICE, "bottle": ICE, "snacks": YEL, "inside": CASE, "buckle": (255, 110, 110), "up": (255, 110, 110),
        "enjoy": YEL, "ride": MINT, "climb": PIPC, "car": TEAL, "seat": RED, "snug": PINK, "click": YEL,
        "straps": PIPC, "hug": PINK, "check": LEAF, "twice": LEAF, "side": LEAF, "window": ICE, "see": YEL,
        "hills": LEAF, "bridges": (230, 180, 140), "big": LEAF, "tree": LEAF, "count": YEL, "cars": TEAL,
        "every": YEL, "stop": RED, "potty": PIPC, "stretch": YEL, "high": YEL, "wave": PIPC, "birds": ORANGE,
        "sky": ICE, "here": YEL, "hugs": PINK, "open": PINK, "wide": PINK, "thank": YEL, "happy": YEL,
        "go": MINT, "safe": LEAF, "slow": ICE, "it": WHITE, "pip": PIPC, "trip": ORANGE, "road": ORANGE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), WHITE)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- backgrounds
@functools.lru_cache(None)
def bg_img(key):
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    if key == "hall":
        for y in range(0, 1160, 4): d.rectangle([0, y, W, y + 4], fill=blend((255, 238, 214), (250, 214, 186), y / 1160))
        for yy in range(430, 1160, 90):
            for xx in range(30 + (45 if (yy // 90) % 2 else 0), W, 90):
                d.ellipse([xx - 7, yy - 7, xx + 7, yy + 7], fill=(255, 226, 196))
        # window with a sunny morning outside
        d.rounded_rectangle([70, 440, 420, 800], 20, fill=(250, 250, 255))
        d.rectangle([90, 460, 400, 780], fill=(150, 210, 255))
        d.ellipse([300, 490, 370, 560], fill=YEL)
        cloud(d, 170, 540, 0.6)
        d.chord([90, 700, 300, 860], 180, 360, fill=(110, 190, 120)); d.chord([220, 720, 400, 840], 180, 360, fill=(90, 175, 105))
        d.rectangle([90, 760, 400, 780], fill=(110, 190, 120))
        d.rectangle([90, 780, 400, 800], fill=(250, 250, 255))
        d.line([(245, 460), (245, 780)], fill=(250, 250, 255), width=10); d.line([(90, 620), (400, 620)], fill=(250, 250, 255), width=10)
        # calendar: TRIP DAY!
        d.rounded_rectangle([700, 460, 930, 720], 16, fill=WHITE, outline=(220, 200, 190), width=4)
        d.rounded_rectangle([700, 460, 930, 530], 16, fill=RED); d.rectangle([700, 505, 930, 530], fill=RED)
        outlined(d, (815, 497), "DEC", font(44, True), WHITE, stroke=(170, 30, 40), sw=3, anchor="mm")
        outlined(d, (815, 600), "20", font(96, True), INK, stroke=WHITE, sw=2, anchor="mm")
        d.text((815, 680), "TRIP DAY!", font=font(32, True), fill=PIPC, anchor="mm")
        for x in (740, 890): d.ellipse([x - 8, 452, x + 8, 468], fill=(120, 120, 140))
        # floor
        d.rectangle([0, 1160, W, H], fill=(214, 160, 112))
        for yy in range(1160, H, 70): d.line([(0, yy), (W, yy)], fill=(190, 138, 94), width=4)
        d.rectangle([0, 1150, W, 1166], fill=(240, 220, 200))
        d.ellipse([90, 1170, 990, 1300], fill=(120, 170, 230))
        d.ellipse([130, 1182, 950, 1288], fill=(150, 196, 245))
    elif key == "inside":
        d.rectangle([0, 0, W, H], fill=(96, 118, 150))
        d.rounded_rectangle([60, 420, 1020, 840], 80, fill=(70, 86, 112))
        d.rectangle([0, 860, W, 1240], fill=(86, 104, 136))
        d.rounded_rectangle([40, 900, 1040, 1060], 30, fill=(104, 124, 158))
        d.rounded_rectangle([0, 1080, W, 1250], 40, fill=(126, 140, 170))
        for x in range(60, W, 120): d.line([(x, 1100), (x, 1240)], fill=(110, 124, 156), width=4)
        d.rectangle([0, 1250, W, H], fill=(60, 66, 90))
        # door handle + pocket
        d.rounded_rectangle([830, 930, 960, 960], 14, fill=(160, 172, 200))
        d.rounded_rectangle([780, 990, 1000, 1040], 16, fill=(80, 96, 126))
    elif key in ("road", "rest", "home"):
        sky_bg(d)
        sun(d, 880, 560, 58)
        for x, y, s in ((170, 520, 0.9), (620, 470, 0.7)): cloud(d, x, y, s)
        if key in ("rest", "home"):
            comp(img, far_hills(), -300, 0); comp(img, near_hills(), -500, 0)
            d = ImageDraw.Draw(img)
        if key == "rest":
            # rest-stop hut with a potty sign + bench + picnic tree
            d.rectangle([620, 760, 960, 1070], fill=(214, 170, 120))
            for yy in range(780, 1070, 36): d.line([(620, yy), (960, yy)], fill=(190, 146, 100), width=4)
            d.polygon([(590, 770), (990, 770), (790, 640)], fill=(170, 80, 70))
            d.rounded_rectangle([745, 900, 835, 1070], 20, fill=(120, 80, 60))
            d.ellipse([812, 980, 824, 992], fill=GOLD)
            d.rounded_rectangle([650, 820, 740, 900], 14, fill=(90, 150, 230), outline=WHITE, width=5)
            # potty icon on the sign
            d.ellipse([672, 846, 718, 866], fill=WHITE); d.rounded_rectangle([676, 860, 714, 886], 8, fill=WHITE)
            d.rounded_rectangle([700, 832, 718, 852], 4, fill=WHITE)
            d.rounded_rectangle([850, 820, 940, 900], 14, fill=(90, 190, 120), outline=WHITE, width=5)
            outlined(d, (895, 860), "REST", font(26, True), WHITE, stroke=(40, 120, 70), sw=2, anchor="mm")
            tree(d, 140, 1060, 0.8, (70, 165, 85))
        if key == "home":
            # Bunny's house
            d.rectangle([520, 720, 1010, 1075], fill=(255, 226, 236))
            for yy in range(750, 1075, 40): d.line([(520, yy), (1010, yy)], fill=(245, 206, 220), width=3)
            d.polygon([(490, 730), (1040, 730), (765, 560)], fill=(130, 110, 220))
            d.ellipse([570, 790, 690, 910], fill=WHITE); d.ellipse([582, 802, 678, 898], fill=(255, 226, 140))
            d.line([(630, 802), (630, 898)], fill=WHITE, width=6); d.line([(582, 850), (678, 850)], fill=WHITE, width=6)
            d.rounded_rectangle([760, 860, 880, 1080], 54, fill=(90, 160, 230))
            d.ellipse([850, 960, 866, 976], fill=GOLD)
            d.ellipse([786, 880, 854, 948], outline=(40, 140, 70), width=12)
            d.polygon([(806, 944), (834, 944), (820, 956)], fill=RED)
            for x in (540, 980): d.ellipse([x - 50, 1000, x + 50, 1085], fill=(80, 170, 90))
        if key == "road":
            pass
        else:
            road_fg(img, 0)
    return img

# ---------------------------------------------------------------- scenes
CAR_V = 0.0
def drive_off(t):
    """distance driven by time t (road scene scroll); constant speed."""
    return 300 * t

def road_layers(img, t, dist):
    scroll(img, far_hills(), dist * 0.08)
    scroll(img, near_hills(), dist * 0.22)

def scene_intro(t):
    img = bg_img("road").copy()
    road_layers(img, t, 0)
    scroll(img, bush_layer(), 0)
    road_fg(img, 0)
    # BEEP BEEP: the car zooms in from the left and stops in the middle
    q = _sm(min(1, t / 0.85))
    cx = -420 + (540 + 420) * (1 - (1 - q) ** 2)
    spin = spin_for(cx + 420)
    joy = t >= TITLE_T[-1]
    draw_car(img, t, cx, NEAR_Y, 1.0, True, spin, False, True, bounce=3 * abs(math.sin(t * 9)) if t < 0.9 else 0, wave=joy, joy=joy)
    if t < 1.0:
        for k in range(3):
            y = 1000 + k * 60
            ImageDraw.Draw(img).line([(cx - 420 - 80 * k, y), (cx - 380, y)], fill=WHITE, width=8)
    sound_bubble(img, t, 0.12, "BEEP BEEP!", 760, 760, ORANGE, 0.8, 70)
    d = ImageDraw.Draw(img)
    off_t = 2 * BAR - 0.7
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        s1 = "ROAD TRIP!"
        outlined(d, (540, 125), s1, fit_font(d, s1, int(140 * sc), 1010), ORANGE, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), s1, fit_font(d, s1, int(140 * sc), 1010), ORANGE, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 265), "BUCKLE UP WITH PIP!", fit_font(d, "BUCKLE UP WITH PIP!", int(96 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "A car-trip routine song!"
        outlined(d, (540, 370), s3, fit_font(d, s3, int(58 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Ready for a road trip?"
        outlined(d, (540, 250), s, fit_font(d, s, int(96 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t >= off_t:
        sound_bubble(img, t, off_t + 0.1, "LET'S PACK!", 640, 740, PIPC, 0.8, 58)
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def scene_pack(t):
    th = "pack"
    img = bg_img("hall").copy()
    ot = bag_open_t(); ct = bag_close_t()
    lid = 1.0 if t < ot - 0.1 else (1 - _sm((t - ot + 0.1) / 0.35))
    if t >= ct: lid = _sm((t - ct) / 0.45)
    its = item_times()
    shown = [(ITEMS[k][0], its[k], 0) for k in range(5) if t >= its[k] + 0.35]
    up_t = wt1(th, 3, "up"); ride = wt1(th, 3, "ride")
    hop = hop_arc(t, [ride, ride + 0.45], 0.4, 50)
    suitcase(img, t, lid, shown, hop, buckled=t >= up_t)
    if ot - 0.1 <= t < ot + 0.6: twinkles(img, t, ot, (180, 700, 540, 1000), 8, 0.8, 3)
    burst2(img, t, ot, "OPEN!", 360, 640, CASE, 0.7, 80, DEEP)
    for k, (kind, r, w) in enumerate(ITEMS):
        item_flight(img, t, kind, its[k], SLOTS[k])
        burst2(img, t, its[k] + 0.3, kind.upper() + "!", 360, 660, [PINK, LAV, RED, ICE, YEL][k], 0.7, 66, DEEP)
    burst2(img, t, up_t, "CLICK!", 360, 820, YEL, 0.7, 84, DEEP)
    if t >= up_t: ring_hl(img, t, up_t, up_t + 0.6, 360, 1080, 70, YEL)
    burst2(img, t, ride, "READY!", 360, 700, MINT, 1.0, 96, DEEP)
    tossing = any(st - 0.3 <= t < st + 0.15 for st in its)
    joy = t >= ride - 0.1
    pip_std(img, t, 830, GROUND, 0.64, flip=60 if tossing else (120 if joy else None), joy=joy)
    draw_label(img, t, th)
    return img

SEAT_X, SEAT_GROUND = 520, 1170
def scene_buckle(t):
    th = "buckle"
    img = bg_img("inside").copy()
    rt = roll_t()
    # side window: sky outside, trees + posts roll past once the engine starts
    win = Image.new("RGBA", (880, 360), (0, 0, 0, 0)); wd = ImageDraw.Draw(win)
    for y in range(0, 360, 4): wd.rectangle([0, y, 880, y + 4], fill=blend(SKY_TOP, SKY_BOT, y / 360))
    roll = max(0.0, t - rt) * 600 * min(1, max(0.0, t - rt) / 0.6)
    for k in range(8):
        x = (k * 260 - roll) % 1560 - 200
        wd.ellipse([x - 70, 200, x + 70, 330], fill=(80, 170, 90)); wd.rectangle([x - 10, 290, x + 10, 360], fill=(140, 95, 60))
    wd.rectangle([0, 320, 880, 360], fill=(110, 190, 120))
    cloud(wd, (300 - roll * 0.1) % 1000 - 60, 90, 0.6)
    m = Image.new("L", win.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 879, 359], 70, fill=255)
    win.putalpha(m)
    comp(img, win, 100, 450)
    d = ImageDraw.Draw(img)
    d.line([(100 + 120, 470), (100 + 280, 790)], fill=(255, 255, 255), width=8)
    shake = 3 * math.sin(t * 40) if t >= rt else 0
    # car seat (red) — back + headrest
    sx = SEAT_X
    d.rounded_rectangle([sx - 170, 790 + shake, sx + 170, 1190], 60, fill=(220, 70, 80))
    d.rounded_rectangle([sx - 130, 830 + shake, sx + 130, 1170], 46, fill=(150, 160, 190))
    d.rounded_rectangle([sx - 190, 760 + shake, sx + 190, 900 + shake], 60, fill=(200, 56, 70))
    d.rounded_rectangle([sx - 150, 790 + shake, sx + 150, 880 + shake], 40, fill=(160, 170, 200))
    ct_ = climb_t(); kt = click_t()
    # Pip: waits at the right, hops into the seat on "Climb"
    q = _sm((t - ct_ + 0.05) / 0.6)
    px = 880 + (sx - 880) * q
    pg = GROUND + (SEAT_GROUND - GROUND) * q
    lift = 160 * math.sin(math.pi * q) if 0 < q < 1 else 0
    hug_t = wt1(th, 1, "hug")
    joy = (hug_t <= t < hug_t + 1.0) or t >= wt1(th, 3, "ride")
    flip = 120 if (0 < q < 1) else (-15 if q >= 1 and t < wt1(th, 3, "ride") else None)
    if joy: flip = 120
    ret, tilt = draw_pip(img, t, px, pg, 0.62, bob_amp=5 if q >= 1 else 12, sway=2 if q >= 1 else 5, flip_override=flip,
                         lift=lift, joy=joy, no_shadow=q >= 1)
    d = ImageDraw.Draw(img)
    # side bolsters (hide Pip's sides a little) + cushion
    d.rounded_rectangle([sx - 196, 1040, sx - 120, 1200], 34, fill=(200, 56, 70))
    d.rounded_rectangle([sx + 120, 1040, sx + 196, 1200], 34, fill=(200, 56, 70))
    d.rounded_rectangle([sx - 200, 1170, sx + 200, 1240], 30, fill=(200, 56, 70))
    if q >= 1:
        by = SEAT_GROUND - 70 + ret
        # crotch strap
        d.line([(sx, 1200), (sx, by)], fill=(36, 42, 66), width=22)
        sq = _sm((t - kt + 0.55) / 0.5)
        tops = [(sx - 78, 935 + ret), (sx + 78, 935 + ret)]
        for tx, ty in tops:
            ex, ey = tx + (sx - tx) * sq * 0.9, ty + (by - ty) * sq
            if sq > 0:
                d.line([(tx, ty), (ex, ey)], fill=(36, 42, 66), width=24)
                d.line([(tx, ty), (ex, ey)], fill=(60, 70, 104), width=10)
        if sq >= 1:
            d.rounded_rectangle([sx - 40, 1018 + ret, sx + 40, 1044 + ret], 8, fill=RED)
            d.rounded_rectangle([sx - 34, by - 22, sx + 34, by + 26], 10, fill=(196, 202, 218), outline=(130, 136, 156), width=3)
            d.ellipse([sx - 12, by - 10, sx + 12, by + 14], fill=RED)
            bk = wt1(th, 3, "buckle")
            if bk <= t < bk + 0.5: glows(img, [(sx, by, 90, (255, 240, 150), 200)])
    burst2(img, t, ct_, "HOP IN!", 760, 720, PIPC, 0.8, 74, DEEP)
    burst2(img, t, kt, "CLICK!", 760, 760, YEL, 0.8, 92, DEEP)
    hearts_up(img, t, hug_t, sx, 980, 1.3, 6, 3)
    d = ImageDraw.Draw(img)
    chk = check_times()
    for k, st in enumerate(chk):
        x = sx - 80 if k == 0 else sx + 80
        ring_hl(img, t, st - 0.4, st + 0.3, x, 990, 60, LEAF)
        if t >= st:
            p = pop_in(t, st, 0.35)
            tick(ImageDraw.Draw(img), x + (-120 if k == 0 else 120), 960, 1.0 * min(1.2, p))
    burst2(img, t, chk[1] + 0.25, "CHECKED!", 540, 700, LEAF, 0.9, 80, DEEP)
    burst2(img, t, wt1(th, 3, "buckle"), "CLICK!", 760, 760, YEL, 0.7, 80, DEEP)
    burst2(img, t, wt1(th, 3, "ride"), "VROOM!", 540, 640, ORANGE, 1.0, 100, DEEP)
    draw_label(img, t, th)
    return img

def scene_road(t):
    th = "road"
    img = bg_img("road").copy()
    t0 = verse_t(th)
    dist = drive_off(t - t0) + 400
    road_layers(img, t, dist)
    # stone viaduct in the far valley: centred on screen on "bridges"
    bt = wt1(th, 1, "bridges")
    vx = 540 + (bt - t) * 300 * 0.22
    if -400 < vx < W + 400: viaduct(img, vx, 905, 4)
    scroll(img, bush_layer(), dist * 0.55)
    # big tree passes on the left on "tree"
    tt_ = wt1(th, 1, "tree")
    tx = 170 + (tt_ - t) * 300 * 0.55
    if -300 < tx < W + 300: big_tree(img, tx)
    road_fg(img, dist)
    # three little cars in the far lane, counted 1-2-3 (they drive the other way)
    cols = [(255, 120, 150), (255, 200, 60), (150, 120, 240)]
    ct = count_times()
    d = ImageDraw.Draw(img)
    for k, st in enumerate(ct):
        x = 960 + (st - t) * 420
        if -200 < x < W + 200:
            mini_car(img, x, FAR_LANE + 14, 0.34, cols[k], spin_for((st - t) * 420, 0.34))
        if t >= st:
            badge(img, t, st, 110 + k * 100, 600, k + 1, cols[k])
    for k, st in enumerate(ct): burst2(img, t, st, str(k + 1) + "!", 880, 760, cols[k], 0.6, 110, DEEP)
    burst2(img, t, ct[-1] + 0.4, "3 CARS!", 540, 700, YEL, 1.0, 92, DEEP)
    bounce = 3 * abs(math.sin(t * 7))
    wave = line_t(th, 0) - 0.1 <= t < line_e(th, 0) + 0.3 or t >= wt1(th, 3, "ride")
    draw_car(img, t, 520, NEAR_Y, 1.0, True, spin_for(dist), False, True, bounce, wave=wave, joy=t >= wt1(th, 3, "ride"))
    # look-out ring on the window
    wsee = wt1(th, 0, "window")
    ring_hl(img, t, wsee - 0.1, wsee + 0.9, 520 - 350 + 252, NEAR_Y - CAR_H + 116 - bounce, 92, ICE)
    burst2(img, t, wt1(th, 1, "hills"), "HILLS!", 300, 720, LEAF, 0.8, 80, DEEP)
    burst2(img, t, bt, "BRIDGES!", 540, 660, (230, 170, 120), 0.9, 80, DEEP)
    burst2(img, t, tt_, "BIG TREE!", 300, 700, LEAF, 0.9, 80, DEEP)
    burst2(img, t, wt1(th, 3, "ride"), "WHEE!", 700, 690, MINT, 1.0, 96, DEEP)
    draw_label(img, t, th)
    return img

def scene_arrive(t):
    th = "arrive"
    ht = home_t()
    if t < ht:
        img = bg_img("rest").copy()
        st = stop_t()
        q = _sm((t - (st - 1.2)) / 1.2)
        cx = -400 + (330 + 400) * (1 - (1 - q) ** 2)
        out_t = wt1(th, 0, "potty")
        draw_car(img, t, cx, NEAR_Y, 0.85, t < out_t, spin_for(cx + 400, 0.85), False, True, 0)
        burst2(img, t, st, "STOP!", 330, 700, RED, 0.8, 90, DEEP)
        if t >= out_t:
            sp = wt1(th, 0, "stretch"); hi = we1(th, 0, "high")
            stretching = sp - 0.1 <= t < hi + 0.5
            wv = wt1(th, 1, "wave")
            waving = t >= wv - 0.1
            beat = beat_info(t)[0]
            flip = 150 if stretching else ((120 if math.floor(beat * 2) % 2 == 0 else 60) if waving else None)
            lift = hop_arc(t, [out_t], 0.45, 80) + (24 * _sm((t - sp) / 0.3) if stretching else 0)
            px = 800
            pip_std(img, t, px, GROUND, 0.66, flip=flip, lift=lift, joy=stretching or waving, sx=0.94 if stretching else 1.0)
            burst2(img, t, sp, "STRETCH!", 800, 720, YEL, 0.9, 84, DEEP)
            # three birds fly across on "Wave to birds"
            bt = wt1(th, 1, "birds")
            d = ImageDraw.Draw(img)
            for k in range(3):
                bq = (t - bt + 0.6 - 0.25 * k) / 3.2
                if 0 <= bq <= 1:
                    bx = 1140 - 1300 * bq; by = 560 + 60 * k + 30 * math.sin(bq * 9 + k)
                    bird(d, bx, by, 1.2 - 0.15 * k, (t * 8 + k) % 2 < 1, [(255, 140, 70), (90, 165, 255), (255, 120, 170)][k])
            sound_bubble(img, t, wt1(th, 1, "sky"), "TWEET TWEET!", 520, 760, ORANGE, 0.9, 58)
    else:
        img = bg_img("home").copy()
        ar = ht + 0.15
        q = _sm((t - ht + 0.6) / 0.9)
        cx = -300 + (250 + 300) * (1 - (1 - q) ** 2)
        rd = wt1(th, 3, "ride")
        wink = rd <= t < rd + 0.6
        draw_car(img, t, cx, NEAR_Y, 0.72, False, spin_for(cx + 300, 0.72), wink, True, 0)
        hugs = wt1(th, 2, "hugs"); wide = wt1(th, 2, "wide")
        hop = hop_arc(t, [ar, hugs], 0.4, 55)
        draw_bunny(img, t, 730, GROUND, 0.55, arms="up" if t >= wide - 0.1 else ("hold" if t >= hugs else "down"), hop=hop_arc(t, [hugs + 0.1, wide], 0.4, 40))
        draw_chick(img, t, 880, GROUND + 6, 0.6, wing=t >= ar, hop=hop_arc(t, [ar + 0.2, wide + 0.2], 0.4, 40))
        pxq = _sm((t - hugs + 0.3) / 0.4)
        px = 470 + 110 * pxq
        thank = wt1(th, 3, "thank")
        joy = t >= hugs - 0.1
        flip = 120 if (t >= hugs - 0.1 and t < thank) else (60 if t >= thank else None)
        pip_std(img, t, px, GROUND, 0.64, flip=flip, joy=joy, lift=hop)
        sound_bubble(img, t, ar, "WE'RE HERE!", 640, 740, PINK, 0.9, 62)
        hearts_up(img, t, hugs, 650, 1000, 1.5, 7, 5)
        hearts_up(img, t, wide, 800, 1000, 1.4, 6, 9, BUNC)
        sound_bubble(img, t, thank, "THANK YOU!", 520, 760, YEL, 1.0, 62)
        burst2(img, t, rd, "WINK!", 250, 790, TEAL, 0.8, 78, DEEP)
        hearts_up(img, t, rd + 0.1, 250, 1000, 1.3, 5, 11)
    draw_label(img, t, th)
    return img

def outro_t(): return 18 * BAR
CARDS = [("PACK!", CASE, ("outro", 0, "pack")), ("CLICK!", (255, 110, 110), ("outro", 0, "click")),
         ("GO!", MINT, ("outro", 0, "go")), ("SAFE!", LEAF, ("outro", 1, "safe"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("home").copy()
    marks = [wt1(*c[2]) for c in CARDS]
    draw_car(img, t, 265, NEAR_Y, 0.74, False, 0, (t % 2.4) < 0.15, True, 0)
    hops = marks + [wt1("outro", 1, "slow"), end_t + 0.2]
    draw_bunny(img, t, 790, GROUND, 0.52, arms="up" if t >= marks[0] else "down", hop=hop_arc(t, hops, 0.4, 50))
    draw_chick(img, t, 930, GROUND + 6, 0.58, wing=t >= marks[1], hop=hop_arc(t, [h + 0.2 for h in hops], 0.4, 45))
    joy = t >= marks[2] - 0.1
    pip_std(img, t, 610, GROUND, 0.68, flip=120 if joy else None, joy=joy, lift=hop_arc(t, hops, 0.38, 60))
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02: continue
        x = [200, 870, 200, 870][k]; y = [520, 520, 630, 630][k]
        dd = ImageDraw.Draw(img)
        f = font(max(10, int(56 * min(1.15, p))), True)
        tw_ = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw_ / 2 - 30, y - 44 * p, x + tw_ / 2 + 30, y + 44 * p], 26, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=6, anchor="mm")
    confetti(img, t, wt1("outro", 1, "slow") - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, True)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        s1 = "4 TRIP STEPS!"
        outlined(d, (540, 95), s1, fit_font(d, s1, int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Buckle up every ride!"
        outlined(d, (540, 188), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "pack": scene_pack, "buckle": scene_buckle,
            "road": scene_road, "arrive": scene_arrive}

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
