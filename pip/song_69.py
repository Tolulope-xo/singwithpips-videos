"""Sing with Pip #69 — "Merry Christmas Around the World!" — original SING-ALONG for Christmas week (holidays-around-the-
world circle-time theme): Pip flies a paper plane to three places and learns how friends there say Merry Christmas.
V1 MEXICO (dusk plaza with pastel houses: papel-picado bunting sways, "¡HOLA!" on Hello, a star piñata swings to and fro,
   four red poinsettias pop up in a row; line 4 "Feliz Navidad to you!" -> greeting banner + passport stamp),
V2 FRANCE (cosy room, arched window onto a snowy night skyline with a twinkly lattice tower; "BONJOUR!", four little
   shoes hop into a line by the fireplace (French children leave shoes out for Christmas), Pip + Chicky dance, a yule-log
   cake appears on the table; "Joyeux Noël to you too!"),
V3 NIGERIA (warm evening compound: palm trees, bungalow with fairy lights + a star lantern; a pot of jollof rice and a
   bowl of akara appear, Bunny plays a talking drum, Pip dances; "Ẹ kú ọdún!" (Yoruba season's greeting) + sparklers),
V4 ALL TOGETHER (night sky + spinning cartoon globe: Pip, Bunny + Chicky hop together, a string of sleigh bells rings,
   the globe spins and pins pop up for all three places; "Merry Christmas, all of you!").
NEW PIP'S PASSPORT strip: 4 stamp slots get stamped (THUNK) on each greeting line; a tiny paper plane flies the dotted
route for the whole video. Paper-plane swoop transition at every verse.
Original rhyme, original tune (F major, 74 BPM "world-tour carol": the band changes every stop — Mexico: KS vihuela
rasgueado + guitarron bass + twin trumpets + maracas; France: musette accordion (detuned reeds) oom-pah + triangle;
Nigeria: highlife KS guitar riffs + syncopated bass + agogo bell + shekere + talking-drum bends; All together: every
instrument + sleigh bells + claps + glockenspiel. Chords I-iii-IV/ii-V/I F-Am-Bb/Gm-C/F, intro Bb-C, outro Bb-C-F).
Intro hook = spinning globe + HOLA! / BONJOUR! / HELLO! pops in the first second, hook text "How do you say Merry
Christmas?". Pip's sprite is identical to video #1.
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
TERRA = (214, 110, 72)
POIN = (226, 40, 52)
THEMES = ["mexico", "france", "nigeria", "world"]
TCOL = {"mexico": (255, 120, 160), "france": (90, 150, 255), "nigeria": (60, 190, 100), "world": (255, 200, 40)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (F major; line chords F | Am | Bb-Gm | C-F)
M1 = ["C5", "F5", "A5", "G5", "F5", "E5", "F5"]
M2 = ["E5", "C5", "E5", "A5", "G5", "E5", "C5"]
M3 = ["D5", "F5", "A#5", "A5", "G5", "F5", "D5"]
M4 = ["E5", "G5", "C6", "A#5", "A5", "G5", "F5"]
MO1 = ["F5", "D5", "F5", "A#5", "A5", "G5", "F5"]
MO2 = ["G5", "E5", "G5", "C6", "A#5", "G5", "E5"]
VERSES = [
    ("mexico", ["Hel-lo, friends in Mex-i-co!", "Pi-ña-tas swing to and fro,", "Bright red flow-ers in a row,", "Fe-liz Na-vi-dad to you!"]),
    ("france", ["Bon-jour, friends in snow-y France!", "Lit-tle shoes in line, let's dance!", "Yum-my yule log cake for you,", "Joy-eux No-ël to you too!"]),
    ("nigeria", ["Hel-lo there, Ni-ge-ri-a!", "Jol-lof rice and a-ka-ra!", "Danc-ing to the talk-ing drum,", "Ẹ kú ọ-dún! Here we come!"]),
    ("world", ["Now let's all join hands and sing,", "Hear the hap-py sleigh bells ring!", "Near and far, the whole world through,", "Mer-ry Christ-mas, all of you!"]),
]
OUTRO = ["Thank you for sing-ing a-long,", "Share some love and sing this song!"]
TITLE_WORDS = ["Merry", "Christmas", "round", "the", "world!"]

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

SCENES = [("intro", 0, 2), ("mexico", 2, 6), ("france", 6, 10), ("nigeria", 10, 14), ("world", 14, 18), ("outro", 18, 21)]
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
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / max(1e-6, dur)))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# key moments
def greet_t(th): return line_t(th, 3)
def flower_times(): return [wi("mexico", 2, i) for i in (0, 1, 2, 5)]
def shoe_times(): return [wi("france", 1, i) for i in (0, 1, 2, 3)]
def drum_times():
    t0, t1 = line_t("nigeria", 2), verse_e("nigeria") - 0.2
    return [t0 + k * E for k in range(int((t1 - t0) / E)) if k % 4 != 3]
def pin_times(): return [wt1("world", 2, w) for w in ("whole", "world", "through")]
def done_times(): return [greet_t(th) for th in THEMES]

def sfx_events():
    ev = [(0.0, ("whirr", 0))]
    for k, st in enumerate((0.1, 0.35, 0.6)): ev.append((st, ("pop", k)))
    ev.append((2 * BAR - 0.6, ("whoosh", 0)))
    for k, th in enumerate(THEMES): ev.append((verse_t(th) + 0.05, ("whoosh", k + 1)))
    ev.append((wi("mexico", 0, 0), ("pop", 3)))
    ev.append((wt1("mexico", 1, "swing"), ("swish", 0))); ev.append((wt1("mexico", 1, "fro"), ("swish", 1)))
    for k, st in enumerate(flower_times()): ev.append((st, ("plink", k)))
    ev.append((wi("france", 0, 0), ("pop", 4)))
    for k, st in enumerate(shoe_times()): ev.append((st + 0.25, ("tap", k)))
    ev.append((wt1("france", 1, "dance"), ("chime", 0)))
    ev.append((wt1("france", 2, "yummy"), ("ding", 0)))
    ev.append((wi("nigeria", 0, 0), ("pop", 5)))
    ev.append((wt1("nigeria", 1, "jollof"), ("plop", 0))); ev.append((wt1("nigeria", 1, "akara"), ("plop", 1)))
    for k, st in enumerate(drum_times()): ev.append((st, ("tdrum", k)))
    ev.append((wt1("nigeria", 3, "come") + 0.2, ("fizz", 0)))
    ev.append((wt1("world", 0, "join"), ("chime", 1)))
    ev.append((wt1("world", 1, "bells"), ("jingle", 0))); ev.append((wt1("world", 1, "ring"), ("jingle", 1)))
    ev.append((wt1("world", 2, "near"), ("whirr", 1)))
    for k, st in enumerate(pin_times()): ev.append((st, ("pin", k)))
    for th in THEMES:
        ev.append((greet_t(th), ("stamp", 0)))
        ev.append((line_e(th, 3) - 0.1, ("tada", 0)))
    for k, (r, w) in enumerate(((0, "thank"), (0, "singing"), (1, "share"), (1, "sing"))): ev.append((wt1("outro", r, w), ("ping", k)))
    ev.append((wt1("outro", 1, "song"), ("tada", 1)))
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
    def bass(m, d=0.5):          # round plucked upright-ish bass
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)
        return y * np.minimum(1, t / 0.006) * np.exp(-t * 3.2) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def accordion(m, d=0.6, trem=True):   # musette: two reeds detuned ~ +-8 cents, bellows swell
        t = T(d); y = 0
        for det in (0.9954, 1.0046):
            ph = midi_f(m) * det * t
            y = y + sum(np.sin(2 * np.pi * h * ph) * (0.62 ** h) for h in range(1, 8))
        env = np.minimum(1, t / 0.04) * np.clip((d - t) / 0.08, 0, 1)
        if trem: env = env * (1 + 0.12 * np.sin(2 * np.pi * 5.2 * t))
        return y * env * 0.5
    @functools.lru_cache(None)
    def trumpet(m, d=0.3):     # bright brass: harmonics open up after the attack, light vibrato
        t = T(d); f = midi_f(m) * (1 + 0.004 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.15))
        ph = np.cumsum(f) / SR
        br = np.minimum(1, t / 0.05)
        y = sum(np.sin(2 * np.pi * h * ph) * (br ** (h * 0.4)) / h for h in range(1, 11))
        return y * np.minimum(1, t / 0.015) * np.clip((d - t) / 0.06, 0, 1)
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
    def clap(k=0):
        t = T(0.16); y = 0
        for j in range(3): y = y + noise_hp(0.16, 3, 30 + k % 4 + j) * np.exp(-np.maximum(0, t - j * 0.011) * 60) * (t >= j * 0.011)
        return y * 0.5
    @functools.lru_cache(None)
    def agogo(hi=True):
        t = T(0.25); f = 900 if hi else 680
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.71 * t)) * np.exp(-t * 18) * np.minimum(1, t / 0.001)
    @functools.lru_cache(None)
    def tdrum(f0=180, bend=0.45, d=0.35):   # talking drum: pitch bends as the strings are squeezed
        t = T(d); f = f0 * (1 + bend * np.exp(-t * 10) - 0.15 * t / d)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.3 * noise_hp(d, 8, 5) * np.exp(-t * 60)
        return y * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def triangle():
        t = T(0.8); return (np.sin(2 * np.pi * 2600 * t) + 0.4 * np.sin(2 * np.pi * 6900 * t)) * np.exp(-t * 4)
    @functools.lru_cache(None)
    def jingle(k=0, d=0.22):    # sleigh-bell shake: cluster of tiny bells + hiss
        t = T(d); rng = np.random.default_rng(80 + k)
        y = sum(np.sin(2 * np.pi * rng.uniform(4800, 8600) * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(18, 30)) for _ in range(6))
        return (y * 0.35 + noise_hp(d, 2, 90 + k) * 0.25) * np.minimum(1, t / 0.004) * np.exp(-t * 10)
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def slide(d=0.4, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def whoosh(d=0.6, seed=3):
        t = T(d); x = np.random.default_rng(seed).standard_normal(len(t))
        k = 12; y = np.convolve(x, np.ones(k) / k, "same")
        return y * np.sin(np.pi * t / d) ** 2 * 2.0
    def thunk():
        t = T(0.25); f = 90 + 90 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) + 0.4 * noise_hp(0.25, 5, 77) * np.exp(-t * 50)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["F5"], N["A5"], N["C6"], N["F6"]]): add(glock(m, 0.7), st + j * 0.07, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("F4", "A4", "C5", "F5")): add(accordion(N[m], 0.9, False), st + j * 0.05, 0.03 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.035 * g)

    CH = {"F": (53, 57, 60), "Am": (52, 57, 60), "Bb": (53, 58, 62), "Gm": (55, 58, 62), "C": (55, 60, 64)}
    ROOT = {"F": 41, "Am": 45, "Bb": 46, "Gm": 43, "C": 36}
    FIFTH = {"F": 48, "Am": 40, "Bb": 41, "Gm": 50, "C": 43}
    bars = [["Bb"], ["C"]] + [["F"], ["Am"], ["Bb", "Gm"], ["C", "F"]] * 4 + [["Bb"], ["C"], ["F"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        th = bar_theme(b)
        role = (b - 2) % 4 if th else None
        if b >= 20:
            for j, m in enumerate((41, 53, 57, 60, 65, 69)): add(accordion(m, 2.4, False), t0 + j * 0.04, 0.02)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.035)
            continue
        half = BAR / len(chs)
        beats_per = 4 // len(chs)
        for ci, ch in enumerate(chs):
            c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]; fi = FIFTH[ch]
            if th in (None, "world"):
                for k in range(beats_per):
                    add(bass(r if k % 2 == 0 else fi, Q * 0.95), c0 + k * Q, 0.20 if k % 2 == 0 else 0.0)
                    if k % 2 == 1 or th is None:
                        for j, m in enumerate(cv + (cv[0] + 12,)): add(ks(m, 0.5, 0.55, 0.994), c0 + k * Q + j * 0.012, 0.024)
                if th == "world":
                    for m in cv: add(accordion(m + 12, half + 0.2), c0, 0.006)
            elif th == "mexico":
                for k in range(beats_per):
                    add(ks(r if k % 2 == 0 else fi, 0.45, 0.5, 0.996), c0 + k * Q, 0.11)    # guitarron
                    # vihuela rasgueado: quick down-up-down on the off-beats
                    for s_, off in enumerate((0.5, 0.75)):
                        for j, m in enumerate(cv + (cv[0] + 12,)):
                            add(ks(m + 12, 0.22, 0.75, 0.990), c0 + (k + off) * Q + j * (0.008 if s_ == 0 else -0.006) + 0.03, 0.020)
                for k in range(beats_per * 2): add(shaker(k, 0.07), c0 + k * Q / 2, 0.03 if k % 2 else 0.018)
            elif th == "france":
                for k in range(beats_per):
                    if k % 2 == 0: add(bass(r if (k // 2) % 2 == 0 else fi, Q * 0.9), c0 + k * Q, 0.20)
                    else:
                        for m in cv: add(accordion(m + 12, Q * 0.45, False), c0 + k * Q, 0.012)
                for m in cv: add(accordion(m, half + 0.2), c0, 0.005)
            elif th == "nigeria":
                for hq, m in ((0, r), (1.5, fi), (2, r), (3.5, r + 12)):
                    if hq < beats_per: add(bass(m, Q * 0.7), c0 + hq * Q, 0.20)
                arp = [cv[0] + 24, cv[1] + 24, cv[2] + 24, cv[1] + 24]
                for k in range(beats_per * 2):
                    add(ks(arp[k % 4], 0.25, 0.7, 0.991), c0 + k * Q / 2, 0.028 if k % 2 == 0 else 0.020)
        if th is not None:
            for k in range(4): add(kick(), t0 + k * Q, 0.15 if k % 2 == 0 else (0.07 if th == "nigeria" else 0.0))
        if th == "france":
            add(triangle(), t0 + 3 * Q, 0.012)
        if th == "nigeria":
            for hq, hi in ((0, True), (0.5, True), (1, False), (1.75, True), (2.5, True), (3, False)):
                add(agogo(hi), t0 + hq * Q, 0.022)
            for k in range(16): add(shaker(k, 0.05), t0 + k * Q / 4, 0.03 if k % 4 == 2 else 0.014)
        if th == "world":
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.035 if k % 2 == 0 else 0.02)
            add(clap(b), t0 + Q, 0.06); add(clap(b + 1), t0 + 3 * Q, 0.06)
            if role == 3:
                for k in range(4): add(glock(N["C6"] + [0, 2, 4, 5][k], 0.4), t0 + k * Q + Q / 2, 0.02)
        if th is None and b < 2:
            for k in range(8): add(jingle(k), t0 + k * Q / 2, 0.015)
        # answer licks after lines 1 and 3 (instrument of the current stop)
        if role in (0, 2) or b == 18:
            cv = CH[chs[-1]]
            lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[1] + 12] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24]
            for j, m in enumerate(lick):
                st = t0 + 3 * Q + j * Q / 4
                if th == "mexico":
                    add(trumpet(m, Q / 4 * 0.95), st, 0.03); add(trumpet(m - (3 if j % 2 else 4), Q / 4 * 0.95), st, 0.02)
                elif th == "france": add(accordion(m, Q / 4 * 0.95, False), st, 0.03)
                elif th == "nigeria": add(ks(m + 12, 0.3, 0.75, 0.992), st, 0.05)
                else: add(glock(m + 12, 0.4), st, 0.04)
    # intro hook: spinning globe arpeggio
    for k in range(5):
        add(glock(N["F5"] + [0, 4, 7, 9, 12][k], 0.6), TITLE_T[k] + 0.03, 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "whirr": add(slide(1.0, 300, 900), st, 0.015); add(whoosh(1.0, 2), st, 0.03)
        elif kind == "pop": add(slide(0.15, 500, 1100), st, 0.03); add(glock(N["C6"] + [0, 4, 7, 2, 5, 9][arg], 0.5), st + 0.05, 0.05)
        elif kind == "whoosh": add(whoosh(0.7, 3 + arg), st, 0.05)
        elif kind == "swish": add(whoosh(0.4, 20 + arg), st, 0.04)
        elif kind == "plink": add(glock(N["F5"] + [0, 4, 7, 12][arg], 0.5), st, 0.05)
        elif kind == "tap": add(thunk(), st, 0.05); add(glock(N["C6"] + [0, 2, 4, 7][arg], 0.3), st + 0.02, 0.03)
        elif kind == "chime": chimes(st, 0.035)
        elif kind == "ding": add(glock(N["A6"], 0.6), st, 0.05)
        elif kind == "plop": add(slide(0.18, 900, 300), st, 0.04)
        elif kind == "tdrum": add(tdrum(150 + 40 * (arg % 3 == 1), 0.5 if arg % 2 else 0.3), st, 0.05)
        elif kind == "fizz":
            for j in range(3): add(shaker(j, 0.4), st + j * 0.25, 0.04); add(glock(N["F6"] + 3 * j, 0.5), st + j * 0.25 + 0.1, 0.03)
        elif kind == "jingle":
            for j in range(4): add(jingle(j + 3 * arg), st + j * 0.07, 0.06)
        elif kind == "pin": add(slide(0.12, 700, 1400), st, 0.03); add(glock(N["A5"] + [0, 3, 7][arg], 0.4), st + 0.05, 0.05)
        elif kind == "stamp": add(thunk(), st, 0.12)
        elif kind == "ping": add(glock(N["F5"] + [0, 4, 7, 12][arg], 0.6), st, 0.06)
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


# ---------------------------------------------------------------- around-the-world kit (NEW original designs)
STRIP_Y = 300
NIGHT_TOP, NIGHT_BOT = (20, 28, 80), (70, 70, 150)

# ---- cartoon globe: equirectangular texture mapped onto a sphere with numpy
@functools.lru_cache(None)
def globe_tex(R):
    TW, TH = 4 * R, 2 * R
    img = Image.new("RGB", (TW, TH), (64, 148, 236))
    d = ImageDraw.Draw(img)
    rng = random.Random(5)
    lands = []
    for c in range(7):
        cx, cy = rng.uniform(0, TW), rng.uniform(TH * 0.22, TH * 0.78)
        for k in range(9):
            lands.append((cx + rng.uniform(-R * 0.45, R * 0.45), cy + rng.uniform(-R * 0.3, R * 0.3), rng.uniform(R * 0.12, R * 0.26)))
    for col, grow in (((236, 214, 150), 1.0), ((96, 190, 110), 0.82)):
        for x, y, r in lands:
            for dx in (-TW, 0, TW):
                d.ellipse([x + dx - r * grow, y - r * grow, x + dx + r * grow, y + r * grow], fill=col)
    d.rectangle([0, 0, TW, TH * 0.07], fill=(245, 250, 255)); d.rectangle([0, TH * 0.93, TW, TH], fill=(245, 250, 255))
    return np.array(img)

@functools.lru_cache(None)
def globe_maps(R):
    yy, xx = np.mgrid[0:2 * R, 0:2 * R]
    dx, dy = (xx - R + 0.5) / R, (yy - R + 0.5) / R
    rr = dx * dx + dy * dy
    inside = rr < 1
    half = np.sqrt(np.clip(1 - dy * dy, 1e-6, 1))
    u = np.clip(dx / half, -1, 1)
    sx = ((np.arcsin(u) / np.pi + 0.5) * (2 * R)).astype(np.int32)
    sy = np.clip(((np.arcsin(np.clip(dy, -1, 1)) / np.pi + 0.5) * (2 * R)).astype(np.int32), 0, 2 * R - 1)
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    shade = 0.55 + 0.45 * np.clip(z * 0.8 + (-dx * 0.35 - dy * 0.45), 0, 1)
    spec = np.clip(1 - np.sqrt((dx + 0.4) ** 2 + (dy + 0.45) ** 2) / 0.35, 0, 1) ** 2 * 0.5
    alpha = np.clip((1 - np.sqrt(rr)) * R * 1.5, 0, 1) * 255
    return sx, sy, shade, spec, alpha.astype(np.uint8)

def globe_img(R, off):
    tex = globe_tex(R); TW = tex.shape[1]
    sx, sy, shade, spec, alpha = globe_maps(R)
    px = tex[sy, (sx + int(off)) % TW].astype(float)
    px = px * shade[..., None] + spec[..., None] * 255
    arr = np.zeros((2 * R, 2 * R, 4), np.uint8)
    arr[..., :3] = np.clip(px, 0, 255).astype(np.uint8); arr[..., 3] = alpha
    return Image.fromarray(arr, "RGBA")

def draw_globe(img, cx, cy, R, off):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12], fill=(255, 255, 255, 255))
    glows(img, [(cx, cy, R * 1.45, (150, 200, 255), 60)])
    comp(img, globe_img(R, off), cx - R, cy - R)

# ---- paper plane (swoops across at every verse start)
def plane_pts(x, y, s, ang=0.0):
    pts = [(130, 0), (-90, -60), (-50, 4), (-90, 40)]
    fold = [(130, 0), (-50, 4), (-70, 26)]
    ca, sa = math.cos(ang), math.sin(ang)
    tr = lambda P: [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in P]
    return tr(pts), tr(fold)

def draw_plane(d, x, y, s, ang=0.0, col=WHITE):
    body, fold = plane_pts(x, y, s, ang)
    d.polygon(body, fill=col, outline=(70, 90, 150))
    d.polygon(fold, fill=(196, 220, 255), outline=(70, 90, 150))

def plane_swoop(img, t, t0, dur=1.0):
    q = (t - t0) / dur
    if not (0 <= q <= 1): return
    d = ImageDraw.Draw(img)
    path = lambda u: (-180 + 1440 * u, 760 - 200 * math.sin(math.pi * u) + 60 * u)
    for k in range(14):
        u = q - 0.03 * (k + 1)
        if u < 0: break
        px, py = path(u)
        r = 7 - k * 0.4
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))
    x, y = path(q); x2, y2 = path(min(1, q + 0.01))
    draw_plane(d, x, y, 1.3, math.atan2(y2 - y, x2 - x))

# ---- greeting banner (line 4 of every verse)
def greet_banner(img, t, st, txt, sub, col, y=560, until=1e9):
    if t < st or t > until: return
    p = ease_back(min(1, (t - st) / 0.45))
    d = ImageDraw.Draw(img)
    f = fit_font(d, txt, max(10, int(96 * p)), 900)
    tw = d.textlength(txt, font=f)
    w2 = tw / 2 + 50; h2 = 70 * p
    wob = 4 * math.sin(t * 5)
    # folded ribbon tails
    for sgn in (-1, 1):
        ex = 540 + sgn * w2
        d.polygon([(ex - sgn * 20, y - h2 * 0.6 + 26), (ex + sgn * 70, y - h2 * 0.6 + 26), (ex + sgn * 40, y + 20 + wob), (ex + sgn * 70, y + h2 * 0.6 + 26), (ex - sgn * 20, y + h2 * 0.6 + 26)], fill=darker(col, 50))
    d.rounded_rectangle([540 - w2, y - h2, 540 + w2, y + h2], 30, fill=col, outline=WHITE, width=8)
    outlined(d, (540, y + 4 + wob * 0.3), txt, f, WHITE, stroke=DEEP, sw=10, anchor="mm")
    if sub and p > 0.6:
        outlined(d, (540, y + h2 + 46), sub, fit_font(d, sub, 46, 900), YEL, stroke=DEEP, sw=7, anchor="mm")
    twinkles(img, t, st, (540 - w2, y - 120, 540 + w2, y + 120), 10, 1.2, 4)

# ---- Mexico props
PICADO = [(255, 90, 150), (255, 160, 40), (255, 220, 60), (80, 200, 120), (70, 160, 255), (170, 100, 230)]
def papel_picado(img, t, y0=440, sway=1.0):
    d = ImageDraw.Draw(img)
    pts = [(x, y0 + 40 * math.sin(math.pi * x / W)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(250, 245, 230), width=4)
    for k, x in enumerate(range(30, W, 118)):
        y = y0 + 40 * math.sin(math.pi * x / W)
        a = 6 * math.sin(t * 2.4 + k) * sway
        col = PICADO[k % len(PICADO)]
        w, h = 92, 110
        dx = math.sin(math.radians(a)) * h
        poly_pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + h)]
        for j in range(6, -1, -1):
            zx = x + w / 2 - j * w / 6 + dx
            poly_pts.append((zx, y + h - (12 if j % 2 else 0)))
        poly_pts.append((x - w / 2 + dx, y + h))
        d.polygon(poly_pts, fill=col)
        # cut-out pattern: flower + diamonds (lighter)
        lc = lighter(col, 80)
        cx, cy = x + dx * 0.5, y + h * 0.48
        for ang in range(0, 360, 60):
            r = math.radians(ang)
            d.ellipse([cx + 16 * math.cos(r) - 7, cy + 16 * math.sin(r) - 7, cx + 16 * math.cos(r) + 7, cy + 16 * math.sin(r) + 7], fill=lc)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=lc)
        for sx_ in (-30, 30):
            d.polygon([(cx + sx_, cy - 34), (cx + sx_ + 7, cy - 26), (cx + sx_, cy - 18), (cx + sx_ - 7, cy - 26)], fill=lc)

@functools.lru_cache(None)
def pinata_img():
    Wp, Hp = 760, 640
    def f(d, s):
        cx, cy = Wp / 2, 400
        d.line([(cx * s, 0), (cx * s, (cy - 120) * s)], fill=(240, 230, 200), width=int(6 * s))
        cols = [(255, 90, 150), (255, 200, 40), (70, 170, 255), (90, 200, 110), (255, 140, 40), (170, 100, 230), (255, 90, 90)]
        for k in range(7):
            a = -math.pi / 2 + k * 2 * math.pi / 7
            tip = (cx + 205 * math.cos(a), cy + 205 * math.sin(a))
            b1 = (cx + 70 * math.cos(a - 0.42), cy + 70 * math.sin(a - 0.42))
            b2 = (cx + 70 * math.cos(a + 0.42), cy + 70 * math.sin(a + 0.42))
            poly(d, s, [b1, tip, b2], fill=cols[k])
            # paper stripes on the cone
            for q in (0.45, 0.7):
                p1 = lerp(b1, tip, q); p2 = lerp(b2, tip, q)
                line(d, s, [p1, p2], WHITE, 7)
            # tassels
            for j in (-1, 0, 1):
                tx, ty = tip
                line(d, s, [(tx, ty), (tx + j * 10, ty + 34)], cols[(k + 2) % 7], 5)
        ell(d, s, (cx - 92, cy - 92, cx + 92, cy + 92), fill=(255, 220, 80))
        ell(d, s, (cx - 70, cy - 70, cx + 70, cy + 70), fill=(255, 120, 170))
        # friendly face
        ell(d, s, (cx - 36, cy - 22, cx - 16, cy + 2), fill=INK); ell(d, s, (cx + 16, cy - 22, cx + 36, cy + 2), fill=INK)
        ell(d, s, (cx - 31, cy - 18, cx - 24, cy - 11), fill=WHITE); ell(d, s, (cx + 21, cy - 18, cx + 28, cy - 11), fill=WHITE)
        d.arc([(cx - 26) * s, (cy - 4) * s, (cx + 26) * s, (cy + 34) * s], 20, 160, fill=INK, width=int(6 * s))
        ell(d, s, (cx - 56, cy + 6, cx - 38, cy + 20), fill=(255, 180, 200)); ell(d, s, (cx + 38, cy + 6, cx + 56, cy + 20), fill=(255, 180, 200))
    return aa_layer((Wp, Hp), f)

def draw_pinata(img, x, top, ang, sc=0.8):
    spr = pinata_img()
    if sc != 1.0: spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.LANCZOS)
    r = spr.rotate(ang, resample=Image.BICUBIC, center=(spr.width / 2, 0))
    comp(img, r, x - spr.width / 2, top)

def pinata_center(x, top, ang, sc=0.8):
    L = 400 * sc; a = math.radians(ang)
    return x + L * math.sin(a), top + L * math.cos(a)

@functools.lru_cache(None)
def poinsettia_img():
    Wp, Hp = 240, 270
    def f(d, s):
        cx = Wp / 2
        poly(d, s, [(cx - 62, 170), (cx + 62, 170), (cx + 48, 268), (cx - 48, 268)], fill=TERRA)
        d.rounded_rectangle([(cx - 72) * s, 158 * s, (cx + 72) * s, 192 * s], int(10 * s), fill=lighter(TERRA, 20))
        for k in range(6):
            a = k * math.pi / 3 + 0.5
            ex, ey = cx + 86 * math.cos(a), 104 + 56 * math.sin(a)
            poly(d, s, [(cx, 104), (cx + 40 * math.cos(a + 0.5), 104 + 30 * math.sin(a + 0.5)), (ex, ey), (cx + 40 * math.cos(a - 0.5), 104 + 30 * math.sin(a - 0.5))], fill=(50, 150, 70))
        for k in range(7):
            a = k * 2 * math.pi / 7 - math.pi / 2
            ex, ey = cx + 74 * math.cos(a), 96 + 62 * math.sin(a)
            poly(d, s, [(cx, 96), (cx + 30 * math.cos(a + 0.6), 96 + 26 * math.sin(a + 0.6)), (ex, ey), (cx + 30 * math.cos(a - 0.6), 96 + 26 * math.sin(a - 0.6))], fill=POIN)
        for k in range(5):
            a = k * 2 * math.pi / 5
            ell(d, s, (cx + 9 * math.cos(a) - 7, 96 + 9 * math.sin(a) - 7, cx + 9 * math.cos(a) + 7, 96 + 9 * math.sin(a) + 7), fill=YEL)
    return aa_layer((Wp, Hp), f)

def put_bottom(img, spr, cx, bottom, sc=1.0):
    if sc <= 0.01: return
    if sc != 1.0: spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
    comp(img, spr, cx - spr.width / 2, bottom - spr.height)

# ---- France props
def tower_sil(d, x, base, h, col):
    """original lattice-tower silhouette (generic iron tower)."""
    w = h * 0.36
    d.polygon([(x - w, base), (x - w * 0.18, base - h * 0.62), (x - w * 0.05, base - h), (x + w * 0.05, base - h), (x + w * 0.18, base - h * 0.62), (x + w, base)], fill=col)
    d.chord([x - w * 0.55, base - h * 0.28, x + w * 0.55, base + h * 0.2], 180, 360, fill=(0, 0, 0, 0))
    d.rectangle([x - w * 0.7, base - h * 0.3, x + w * 0.7, base - h * 0.26], fill=col)
    d.rectangle([x - w * 0.34, base - h * 0.62, x + w * 0.34, base - h * 0.59], fill=col)
    d.line([(x, base - h), (x, base - h * 1.08)], fill=col, width=4)

def shoe(d, x, bottom, s, col):
    d.rounded_rectangle([x - 40 * s, bottom - 46 * s, x + 10 * s, bottom], int(14 * s), fill=col)
    d.ellipse([x - 20 * s, bottom - 34 * s, x + 46 * s, bottom], fill=col)
    d.rectangle([x - 42 * s, bottom - 8 * s, x + 46 * s, bottom], fill=darker(col, 60))
    d.ellipse([x - 32 * s, bottom - 52 * s, x + 2 * s, bottom - 38 * s], fill=darker(col, 40))
    d.ellipse([x + 4 * s, bottom - 28 * s, x + 14 * s, bottom - 18 * s], fill=WHITE)

def yule_log(d, x, bottom, s=1.0):
    d.ellipse([x - 120 * s, bottom - 14 * s, x + 120 * s, bottom + 10 * s], fill=(250, 250, 255))
    d.rounded_rectangle([x - 100 * s, bottom - 86 * s, x + 80 * s, bottom - 6 * s], int(38 * s), fill=(120, 70, 40))
    for k in range(4):
        yy = bottom - 70 * s + k * 16 * s
        d.line([(x - 80 * s, yy), (x + 50 * s, yy + 4 * s)], fill=(96, 54, 30), width=int(4 * s))
    d.ellipse([x + 40 * s, bottom - 86 * s, x + 110 * s, bottom - 6 * s], fill=(150, 92, 54))
    for r in (28, 18, 8):
        d.ellipse([x + 75 * s - r * s, bottom - 46 * s - r * s, x + 75 * s + r * s, bottom - 46 * s + r * s], outline=(250, 236, 214), width=int(4 * s))
    # icing-sugar snow + holly
    for k in range(5):
        d.ellipse([x - 90 * s + k * 34 * s, bottom - 94 * s, x - 60 * s + k * 34 * s, bottom - 78 * s], fill=WHITE)
    for dx in (-24, 4):
        d.ellipse([x - 40 * s + dx * s, bottom - 112 * s, x - 6 * s + dx * s, bottom - 94 * s], fill=(40, 150, 70))
    for dx in (-18, -6, 6):
        d.ellipse([x - 16 * s + dx * s, bottom - 108 * s, x - 4 * s + dx * s, bottom - 96 * s], fill=RED)

def fire(img, t, x, bottom, s=1.0):
    d = ImageDraw.Draw(img)
    for k, (dx, h, col) in enumerate(((-50, 90, (255, 120, 40)), (0, 130, (255, 150, 40)), (48, 100, (255, 120, 40)), (-20, 70, (255, 220, 80)), (24, 80, (255, 220, 80)))):
        hh = h * (0.85 + 0.15 * math.sin(t * 11 + k * 1.7)) * s
        ww = 34 * s
        d.polygon([(x + dx * s - ww, bottom), (x + dx * s + 6 * math.sin(t * 9 + k) * s, bottom - hh), (x + dx * s + ww, bottom)], fill=col)
    d.rounded_rectangle([x - 90 * s, bottom - 18 * s, x + 90 * s, bottom + 6 * s], int(10 * s), fill=(120, 76, 44))
    glows(img, [(x, bottom - 60 * s, 180 * s, (255, 170, 80), 70)])

# ---- Nigeria props
def palm(d, x, base, s=1.0, lean=0.0):
    pts = []
    for k in range(9):
        q = k / 8
        pts.append((x + lean * 120 * q * q * s, base - 420 * q * s))
    for k in range(len(pts) - 1):
        d.line([pts[k], pts[k + 1]], fill=(150, 100, 60), width=int((26 - k) * s))
    tx, ty = pts[-1]
    for k in range(7):
        a = math.pi + k * math.pi / 6
        ex, ey = tx + 170 * math.cos(a) * s, ty + 60 * math.sin(a) * s + 60 * s
        mx, my = tx + 90 * math.cos(a) * s, ty - 30 * s + 40 * math.sin(a) * s
        d.line([(tx, ty), (mx, my), (ex, ey)], fill=(40, 150, 80), width=int(20 * s), joint="curve")
    d.ellipse([tx - 18 * s, ty - 10 * s, tx + 18 * s, ty + 22 * s], fill=(120, 80, 40))

def star_lantern(img, t, x, y, s=1.0):
    d = ImageDraw.Draw(img)
    d.line([(x, y - 90 * s), (x, y - 56 * s)], fill=(80, 70, 60), width=3)
    glows(img, [(x, y, 120 * s, (255, 220, 120), 90 + 30 * math.sin(t * 3))])
    d = ImageDraw.Draw(img)
    d.polygon(star_pts(x, y, 58 * s, 0.45, 0.0), fill=(255, 210, 60), outline=(240, 140, 40))
    d.polygon(star_pts(x, y, 30 * s, 0.45, 0.0), fill=(255, 246, 190))
    for k in (-1, 0, 1): d.line([(x + k * 12 * s, y + 40 * s), (x + k * 16 * s, y + 80 * s)], fill=(255, 120, 160), width=4)

def jollof_pot(d, x, bottom, s=1.0, steam_t=None):
    d.ellipse([x - 92 * s, bottom - 40 * s, x + 92 * s, bottom], fill=(90, 90, 100))
    d.rounded_rectangle([x - 90 * s, bottom - 100 * s, x + 90 * s, bottom - 20 * s], int(20 * s), fill=(120, 124, 140))
    d.rounded_rectangle([x - 112 * s, bottom - 84 * s, x - 86 * s, bottom - 66 * s], int(8 * s), fill=(90, 90, 100))
    d.rounded_rectangle([x + 86 * s, bottom - 84 * s, x + 112 * s, bottom - 66 * s], int(8 * s), fill=(90, 90, 100))
    d.chord([x - 86 * s, bottom - 150 * s, x + 86 * s, bottom - 60 * s], 180, 360, fill=(236, 96, 40))
    rng = random.Random(3)
    for k in range(40):
        a = rng.uniform(math.pi * 1.05, math.pi * 1.95); r = rng.uniform(0.2, 0.95)
        px, py = x + 82 * s * r * math.cos(a), bottom - 105 * s + 42 * s * r * math.sin(a)
        d.ellipse([px - 5 * s, py - 2.5 * s, px + 5 * s, py + 2.5 * s], fill=(255, 150, 70))
    for px, py in ((x - 30 * s, bottom - 128 * s), (x + 24 * s, bottom - 120 * s)):
        d.ellipse([px - 8 * s, py - 8 * s, px + 8 * s, py + 8 * s], fill=(70, 180, 80))

def akara_bowl(d, x, bottom, s=1.0):
    d.chord([x - 86 * s, bottom - 70 * s, x + 86 * s, bottom + 10 * s], 0, 180, fill=(250, 250, 255))
    d.chord([x - 86 * s, bottom - 60 * s, x + 86 * s, bottom + 2 * s], 0, 180, fill=(80, 160, 230))
    for k, (dx, dy) in enumerate(((-50, -40), (0, -44), (50, -40), (-26, -70), (26, -70), (0, -96))):
        r = 26 * s
        cx, cy = x + dx * s, bottom + dy * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(196, 120, 40))
        d.ellipse([cx - r * 0.6, cy - r * 0.7, cx + r * 0.2, cy - r * 0.1], fill=(226, 156, 70))

def talking_drum(d, x, cy, s=1.0, squeeze=0.0):
    hw, hh = 52 * s, 96 * s
    waist = (18 + 6 * squeeze) * s
    d.polygon([(x - hw, cy - hh), (x + hw, cy - hh), (x + waist, cy), (x + hw, cy + hh), (x - hw, cy + hh), (x - waist, cy)], fill=(176, 110, 60))
    d.ellipse([x - hw, cy - hh - 14 * s, x + hw, cy - hh + 14 * s], fill=(244, 226, 190), outline=(120, 70, 40), width=3)
    d.ellipse([x - hw, cy + hh - 12 * s, x + hw, cy + hh + 12 * s], fill=(150, 90, 50))
    for k in range(7):
        ux = x - hw + k * 2 * hw / 6
        lx = x - waist + k * 2 * waist / 6
        d.line([(ux, cy - hh), (lx, cy), (ux, cy + hh)], fill=(250, 240, 210), width=3)
    d.rounded_rectangle([x - 34 * s, cy - 8 * s, x + 34 * s, cy + 8 * s], int(6 * s), fill=(220, 60, 60))

def sparkler_burst(img, t, t0, x, y, col, dur=1.4, seed=1):
    q = (t - t0) / dur
    if not (0 <= q <= 1): return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(14):
        a = k * 2 * math.pi / 14 + rng.uniform(-0.1, 0.1)
        r0, r1 = 120 * q, 120 * q + 26
        fade = 1 - q
        c = blend(WHITE, col, min(1, q * 2))
        d.line([(x + r0 * math.cos(a), y + r0 * math.sin(a) + 30 * q * q), (x + r1 * math.cos(a), y + r1 * math.sin(a) + 30 * q * q)], fill=c, width=max(1, int(6 * fade + 1)))
    if q < 0.2: sparkle4(d, x, y, 30 * (1 - q * 5))

# ---- World props
def jingle_bell(d, x, y, r, col=GOLD):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=darker(col, 60), width=3)
    d.line([(x - r * 0.7, y + r * 0.1), (x + r * 0.7, y + r * 0.1)], fill=darker(col, 80), width=max(2, int(r * 0.18)))
    d.ellipse([x - r * 0.18, y + r * 0.25, x + r * 0.18, y + r * 0.6], fill=darker(col, 90))
    d.ellipse([x - r * 0.55, y - r * 0.65, x - r * 0.1, y - r * 0.25], fill=lighter(col, 70))

def bell_string(img, t, shake_times, y0=455):
    d = ImageDraw.Draw(img)
    pts = [(x, y0 + 30 * math.sin(math.pi * x / W)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(200, 40, 50), width=10)
    sh = pulse(t, shake_times, 0.9)
    for k, x in enumerate(range(80, W, 115)):
        y = y0 + 30 * math.sin(math.pi * x / W) + 28
        a = math.sin(t * 22 + k) * 14 * sh + 3 * math.sin(t * 2 + k)
        bx = x + 22 * math.sin(math.radians(a)); by = y + 22 * math.cos(math.radians(a))
        d.line([(x, y - 26), (bx, by - 10)], fill=(200, 40, 50), width=4)
        jingle_bell(d, bx, by + 10, 26, [GOLD, (220, 220, 235), GOLD, (255, 150, 60)][k % 4])
        if sh > 0.2:
            for j in (-1, 1):
                d.arc([bx - 48, by - 30, bx + 48, by + 50], 200 if j < 0 else -20, 250 if j < 0 else 30, fill=WHITE, width=4)

def map_pin(d, x, y, s, col, p=1.0):
    if p <= 0.02: return
    s = s * min(1.2, p)
    d.ellipse([x - 26 * s, y - 70 * s, x + 26 * s, y - 18 * s], fill=col, outline=WHITE, width=4)
    d.polygon([(x - 20 * s, y - 34 * s), (x + 20 * s, y - 34 * s), (x, y)], fill=col)
    d.ellipse([x - 10 * s, y - 54 * s, x + 10 * s, y - 34 * s], fill=WHITE)

# ---------------------------------------------------------------- PIP'S PASSPORT strip
def icon(d, kind, x, y, s=1.0, col=None):
    if kind == "mexico":
        d.polygon(star_pts(x, y, 36 * s, 0.5, 0.0, 7), fill=col or (255, 110, 160))
        d.ellipse([x - 13 * s, y - 13 * s, x + 13 * s, y + 13 * s], fill=YEL if col is None else col)
    elif kind == "france":
        c = col or (70, 110, 200)
        tower_sil(d, x, y + 34 * s, 70 * s, c)
    elif kind == "nigeria":
        c = col or (176, 110, 60)
        d.polygon([(x - 22 * s, y - 32 * s), (x + 22 * s, y - 32 * s), (x + 8 * s, y), (x + 22 * s, y + 32 * s), (x - 22 * s, y + 32 * s), (x - 8 * s, y)], fill=c)
        d.ellipse([x - 22 * s, y - 38 * s, x + 22 * s, y - 26 * s], fill=(244, 226, 190) if col is None else c)
    elif kind == "world":
        d.ellipse([x - 32 * s, y - 32 * s, x + 32 * s, y + 32 * s], fill=col or (70, 150, 240))
        if col is None:
            d.ellipse([x - 20 * s, y - 18 * s, x + 4 * s, y + 6 * s], fill=(90, 190, 110))
            d.ellipse([x + 4 * s, y + 2 * s, x + 22 * s, y + 22 * s], fill=(90, 190, 110))

PLACE = {"mexico": "MEXICO", "france": "FRANCE", "nigeria": "NIGERIA", "world": "WORLD"}
def strip_x(k): return 195 + k * 230
def draw_strip(img, t, final=False):
    d = ImageDraw.Draw(img)
    y = STRIP_Y
    # dotted flight route
    for x in range(strip_x(0), strip_x(3), 22):
        yy = y - 8 * math.sin(math.pi * ((x - strip_x(0)) % 230) / 230)
        d.ellipse([x - 4, yy - 4, x + 4, yy + 4], fill=WHITE)
    dt = done_times()
    for k, th in enumerate(THEMES):
        x = strip_x(k)
        done = t >= dt[k] or final
        cur = (verse_t(th) <= t < verse_e(th)) and not done
        r = 52 * (1 + (0.1 if cur else 0) * (0.5 + 0.5 * math.sin(t * 6)))
        d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=YEL if cur else WHITE)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 246, 232))
        if done:
            p = 1.0 if final else min(1, (t - dt[k]) / 0.25)
            sc = 1.6 - 0.6 * p
            col = TCOL[th]
            stamp = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
            rr = 46 * sc
            sd.ellipse([110 - rr, 110 - rr, 110 + rr, 110 + rr], outline=col, width=6)
            sd.ellipse([110 - rr + 9, 110 - rr + 9, 110 + rr - 9, 110 + rr - 9], outline=col, width=3)
            icon(sd, th, 110, 104, 0.85 * sc)
            stamp = stamp.rotate(-12 + 8 * k, resample=Image.BICUBIC)
            comp(img, stamp, x - 110, y - 110)
            d = ImageDraw.Draw(img)
        else:
            for a in range(0, 360, 30): d.arc([x - 40, y - 40, x + 40, y + 40], a, a + 15, fill=(190, 186, 176), width=4)
            icon(d, th, x, y - 4, 0.75, (214, 210, 200))
        outlined(d, (x, y + 72), PLACE[th], font(28, True), TCOL[th] if done else WHITE, stroke=DEEP, sw=4, anchor="mm")
    # tiny plane flies the route for the whole video
    q = min(1, max(0, (t - 1.0) / (18 * BAR - 1.0)))
    mx = strip_x(0) - 60 + (strip_x(3) + 60 - strip_x(0) + 60) * q
    my = y - 64 - 10 * math.sin(t * 3)
    draw_plane(d, mx, my, 0.32, -0.05)

LABEL = {"mexico": "STOP 1: MEXICO", "france": "STOP 2: FRANCE", "nigeria": "STOP 3: NIGERIA", "world": "ALL TOGETHER!"}
SUB = {"mexico": ["¡Hola! = Hello!", "Swing, piñata!", "Red Christmas flowers!", "Spanish: ¡Feliz Navidad!"],
       "france": ["Bonjour! = Hello!", "Shoes by the fire!", "Yule log cake!", "French: Joyeux Noël!"],
       "nigeria": ["Hello, Nigeria!", "Jollof rice + akara!", "The talking drum!", "Yoruba: Ẹ kú ọdún!"],
       "world": ["Join hands and sing!", "Ring the sleigh bells!", "Near and far!", "Merry Christmas!"]}
def role_at(th, t):
    r = 0
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = LABEL[th]
    f = fit_font(d, txt, int(84 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = role_at(th, t)
    sub = SUB[th][role]
    outlined(d, (540, 184), sub, fit_font(d, sub, 58, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"hello": YEL, "friends": PINK, "mexico": (255, 120, 160), "piñatas": (255, 120, 160), "swing": ORANGE, "fro": ORANGE,
        "bright": RED, "red": RED, "flowers": RED, "row": LEAF, "feliz": (255, 120, 160), "navidad": (255, 120, 160),
        "bonjour": (90, 150, 255), "snowy": ICE, "france": (90, 150, 255), "little": PINK, "shoes": RED, "line": YEL,
        "dance": MINT, "yummy": WARM, "yule": WARM, "log": WARM, "cake": WARM, "joyeux": (90, 150, 255), "noël": (90, 150, 255),
        "there": YEL, "nigeria": LEAF, "jollof": ORANGE, "rice": ORANGE, "akara": WARM, "dancing": MINT, "talking": (230, 170, 120),
        "drum": (230, 170, 120), "ẹ": LEAF, "kú": LEAF, "ọdún": LEAF, "come": YEL, "join": PINK, "hands": PINK, "sing": YEL,
        "happy": YEL, "sleigh": GOLD, "bells": GOLD, "ring": GOLD, "near": ICE, "far": ICE, "whole": LEAF, "world": PIPC,
        "through": PIPC, "merry": RED, "christmas": LEAF, "thank": YEL, "singing": PINK, "along": PINK, "share": PINK,
        "love": PINK, "song": YEL, "round": PIPC, "you": WHITE, "too": WHITE}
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
    if key == "night":
        for y in range(0, H, 4): d.rectangle([0, y, W, y + 4], fill=blend(NIGHT_TOP, NIGHT_BOT, min(1, y / 1240)))
        stars_field(d, 70, (0, 380, W, 1150), 4, 4)
        d.ellipse([-300, 1150, W + 300, 1700], fill=(236, 244, 255))
        d.rectangle([0, 1320, W, H], fill=(236, 244, 255))
        for x in (90, 990): pine(d, x, 1200, 0.7)
    elif key == "mexico":
        for y in range(0, 1200, 4): d.rectangle([0, y, W, y + 4], fill=blend((255, 150, 130), (255, 222, 160), y / 1100))
        sun(d, 200, 640, 56, (255, 236, 140))
        cols = [(255, 190, 200), (255, 226, 120), (120, 210, 210), (255, 170, 110), (190, 170, 240)]
        x = -40
        for k, wd in enumerate((260, 220, 250, 230, 260)):
            top = 760 + (k % 2) * 50
            c = cols[k]
            d.rectangle([x, top, x + wd, 1180], fill=c)
            d.rectangle([x, top - 16, x + wd, top + 8], fill=darker(c, 30))
            dx = x + wd / 2
            d.rounded_rectangle([dx - 46, 1020, dx + 46, 1180], 46, fill=darker(c, 70))
            for wx in (x + 40, x + wd - 90):
                d.rounded_rectangle([wx, top + 60, wx + 50, top + 130], 22, fill=(90, 70, 110))
                d.rectangle([wx - 6, top + 128, wx + 56, top + 138], fill=WHITE)
            x += wd
        d.rectangle([0, 1180, W, H], fill=(226, 150, 110))
        for yy in range(1180, H, 60): d.line([(0, yy), (W, yy)], fill=(200, 126, 90), width=4)
        for xx in range(0, W, 90): d.line([(xx, 1180), (xx - 60, H)], fill=(200, 126, 90), width=4)
        # cactus in a pot (left corner)
        d.rounded_rectangle([40, 960, 110, 1180], 34, fill=(70, 170, 90))
        d.rounded_rectangle([0, 1020, 50, 1060], 18, fill=(70, 170, 90)); d.rounded_rectangle([0, 960, 34, 1050], 16, fill=(70, 170, 90))
        d.polygon([(20, 1150), (130, 1150), (115, 1240), (35, 1240)], fill=TERRA)
    elif key == "france":
        for y in range(0, 1180, 4): d.rectangle([0, y, W, y + 4], fill=blend((176, 200, 240), (204, 220, 246), y / 1180))
        for xx in range(0, W, 80): d.rectangle([xx, 0, xx + 30, 1180], fill=(190, 212, 244))
        # arched window onto a snowy night skyline
        d.rounded_rectangle([60, 420, 590, 960], 40, fill=(250, 246, 236))
        win = Image.new("RGBA", (470, 480), (0, 0, 0, 0)); wd_ = ImageDraw.Draw(win)
        for y in range(0, 480, 4): wd_.rectangle([0, y, 470, y + 4], fill=blend((24, 30, 86), (80, 80, 160), y / 480))
        stars_field(wd_, 20, (0, 0, 470, 220), 2, 3)
        wd_.ellipse([370, 40, 430, 100], fill=(255, 246, 200))
        tower_sil(wd_, 300, 420, 330, (40, 44, 96))
        for k, (bx, bw, bh) in enumerate(((0, 110, 140), (100, 90, 110), (330, 140, 130), (400, 80, 160))):
            wd_.rectangle([bx, 480 - bh, bx + bw, 480], fill=(60, 62, 120))
            wd_.polygon([(bx - 6, 480 - bh), (bx + bw + 6, 480 - bh), (bx + bw - 14, 480 - bh - 30), (bx + 14, 480 - bh - 30)], fill=(90, 100, 150))
            for wy in range(480 - bh + 20, 470, 40):
                for wx in range(bx + 14, bx + bw - 14, 30): wd_.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 220, 120))
            wd_.rectangle([bx - 6, 480 - bh - 34, bx + bw + 6, 480 - bh - 28], fill=WHITE)
        m = Image.new("L", win.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 469, 479], 210, fill=255)
        m2 = Image.new("L", win.size, 0); ImageDraw.Draw(m2).rectangle([0, 200, 469, 479], fill=255)
        m = ImageChops.lighter(m, m2)
        win.putalpha(ImageChops.multiply(win.getchannel("A"), m))
        mm = Image.new("L", (530, 540), 0); ImageDraw.Draw(mm).rounded_rectangle([0, 0, 529, 539], 240, fill=255); ImageDraw.Draw(mm).rectangle([0, 230, 529, 539], fill=255)
        frame = Image.new("RGBA", (530, 540), (250, 246, 236, 255)); frame.putalpha(mm)
        img.paste((176, 200, 240, 255), (60, 420, 590, 960))
        for xx in range(60, 590, 80):
            pass
        img.alpha_composite(frame, (60, 420))
        img.alpha_composite(win, (90, 450))
        d = ImageDraw.Draw(img)
        d.line([(325, 450), (325, 930)], fill=(250, 246, 236), width=12); d.line([(90, 690), (560, 690)], fill=(250, 246, 236), width=12)
        d.rectangle([40, 950, 610, 980], fill=(250, 246, 236))
        # fireplace (right)
        d.rectangle([640, 800, 1020, 1190], fill=(236, 226, 210))
        d.rectangle([610, 780, 1050, 812], fill=(214, 200, 180))
        d.rounded_rectangle([700, 930, 960, 1190], 30, fill=(50, 40, 46))
        d.rectangle([700, 1010, 960, 1190], fill=(50, 40, 46))
        for k in range(8): d.ellipse([640 + k * 52, 770, 690 + k * 52, 800], fill=(50, 140, 80))
        for k in range(8): d.ellipse([656 + k * 52, 774, 672 + k * 52, 790], fill=RED if k % 2 else GOLD)
        # floor + rug
        d.rectangle([0, 1190, W, H], fill=(190, 130, 86))
        for xx in range(0, W, 110): d.line([(xx, 1190), (xx, H)], fill=(170, 112, 72), width=4)
        d.ellipse([140, 1196, 820, 1300], fill=(220, 90, 100)); d.ellipse([180, 1206, 780, 1290], fill=(240, 130, 130))
        # little table (left) for the yule log
        d.ellipse([90, 1040, 330, 1080], fill=(150, 96, 58)); d.rectangle([196, 1060, 224, 1230], fill=(130, 82, 50))
        d.ellipse([150, 1220, 270, 1240], fill=(130, 82, 50))
    elif key == "nigeria":
        for y in range(0, 1200, 4): d.rectangle([0, y, W, y + 4], fill=blend((110, 70, 170), (255, 170, 110), y / 1050))
        stars_field(d, 18, (0, 380, W, 640), 6, 3)
        d.ellipse([780, 560, 880, 660], fill=(255, 230, 160))
        # bungalow with a veranda
        d.rectangle([150, 800, 940, 1150], fill=(250, 226, 180))
        d.polygon([(100, 820), (990, 820), (880, 700), (210, 700)], fill=(190, 80, 60))
        for xx in range(220, 880, 40): d.line([(xx, 704), (xx - 20 + (xx - 540) * 0.1, 818)], fill=(160, 64, 50), width=3)
        d.rectangle([150, 820, 940, 860], fill=(230, 200, 150))
        for xx in (190, 400, 690, 900): d.rectangle([xx - 14, 860, xx + 14, 1150], fill=WHITE)
        d.rounded_rectangle([500, 930, 590, 1150], 12, fill=(60, 140, 90))
        for wx in (260, 760): d.rectangle([wx - 50, 920, wx + 50, 1020], fill=(80, 120, 170)); d.line([(wx, 920), (wx, 1020)], fill=WHITE, width=6)
        # ground + low wall
        d.rectangle([0, 1150, W, H], fill=(214, 150, 96))
        rng = random.Random(9)
        for k in range(60):
            x, y = rng.uniform(0, W), rng.uniform(1160, H)
            d.ellipse([x - 6, y - 3, x + 6, y + 3], fill=(196, 132, 84))
        palm(d, 70, 1170, 1.15, 0.3); palm(d, 1010, 1170, 1.0, -0.35)
    return img

# ---------------------------------------------------------------- scenes
def lights_string(img, t, y0, x0, x1, seed=1):
    d = ImageDraw.Draw(img)
    pts = [(x, y0 + 26 * math.sin(math.pi * (x - x0) / (x1 - x0))) for x in range(int(x0), int(x1) + 1, 20)]
    d.line(pts, fill=(60, 60, 60), width=3)
    cols = [RED, GOLD, LEAF, PIPC, PINK]
    gl = []
    for k, x in enumerate(range(int(x0) + 20, int(x1), 46)):
        y = y0 + 26 * math.sin(math.pi * (x - x0) / (x1 - x0)) + 12
        on = (math.floor(t * 2.5) + k) % 3 != 0
        c = cols[(k + seed) % 5]
        gl.append((x, y, 34, c, 80 if on else 0))
    glows(img, gl)
    d = ImageDraw.Draw(img)
    for k, x in enumerate(range(int(x0) + 20, int(x1), 46)):
        y = y0 + 26 * math.sin(math.pi * (x - x0) / (x1 - x0)) + 12
        on = (math.floor(t * 2.5) + k) % 3 != 0
        c = cols[(k + seed) % 5]
        d.ellipse([x - 8, y - 11, x + 8, y + 11], fill=c if on else darker(c, 80))

GLOBE_V = 60
def scene_intro(t):
    img = bg_img("night").copy()
    snowfall(img, t, 0.5, 3, 420, 1300)
    # spinning globe: fast at first, eases to a gentle turn
    off = GLOBE_V * t + 700 * (1 - math.exp(-t * 2.2))
    draw_globe(img, 470, 800, 290, off)
    pops = [(0.1, "¡HOLA!", 250, 560, (255, 120, 160)), (0.35, "BONJOUR!", 760, 540, (90, 150, 255)), (0.6, "HELLO!", 300, 1020, LEAF)]
    for st, txt, x, y, col in pops:
        sound_bubble(img, t, st, txt, x, y, col, 1.6 if st < 0.7 else 1.0, 70)
    joy = t >= TITLE_T[-1]
    pip_std(img, t, 860, GROUND, 0.58, flip=120 if joy or t < 0.8 else None, joy=joy)
    d = ImageDraw.Draw(img)
    off_t = 2 * BAR - 0.7
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        s1 = "MERRY CHRISTMAS"
        outlined(d, (540, 120), s1, fit_font(d, s1, int(118 * sc), 1010), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 122), s1, fit_font(d, s1, int(118 * sc), 1010), RED, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 252), "AROUND THE WORLD!", fit_font(d, "AROUND THE WORLD!", int(100 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "A Christmas sing-along with Pip!"
        outlined(d, (540, 358), s3, fit_font(d, s3, int(54 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "How do you say"
        p = 0.6 + 0.4 * ease_back(min(1, t / 0.35))
        outlined(d, (540, 150), s, fit_font(d, s, int(92 * p), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s = "Merry Christmas?"
        outlined(d, (540, 270), s, fit_font(d, s, int(104 * p), 1000), WHITE, stroke=DEEP, sw=12, anchor="mm")
    if t >= off_t:
        sound_bubble(img, t, off_t + 0.1, "LET'S FLY!", 640, 1040, PIPC, 0.8, 58)
        plane_swoop(img, t, off_t, 1.0)
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def wave_flip(t, on):
    if not on: return None
    return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60

def scene_mexico(t):
    th = "mexico"
    img = bg_img("mexico").copy()
    papel_picado(img, t, 420)
    # star piñata swings to and fro on line 2
    s0, s1 = wt1(th, 1, "swing"), line_e(th, 1) + 0.6
    amp = 22 * window_amt(t, s0 - 0.1, s1, 0.3) + 3
    ang = amp * math.sin((t - s0) * 2 * math.pi / (2 * E * 2))
    draw_pinata(img, 770, 430, ang, 0.95)
    burst2(img, t, s0, "SWING!", 760, 1000, ORANGE, 0.8, 80, DEEP)
    # four poinsettias pop up in a row
    ft = flower_times()
    for k, st in enumerate(ft):
        p = pop_in(t, st, 0.35)
        if p > 0: put_bottom(img, poinsettia_img(), 520 + k * 145, 1245, 0.85 * min(1.15, p))
        if k == 3: burst2(img, t, st, "IN A ROW!", 770, 1010, RED, 0.9, 72, DEEP)
    gt = greet_t(th)
    hello = wi(th, 0, 0)
    waving = hello - 0.1 <= t < line_e(th, 0) + 0.3 or t >= gt
    pip_std(img, t, 300, GROUND, 0.64, flip=wave_flip(t, waving), joy=waving)
    sound_bubble(img, t, hello, "¡HOLA!", 330, 760, (255, 120, 160), 1.0, 72)
    greet_banner(img, t, gt, "¡FELIZ NAVIDAD!", "Merry Christmas in Spanish!", (255, 110, 160), 600)
    confetti(img, t, gt, 2.2, 30, 3, 420)
    plane_swoop(img, t, verse_t(th) - 0.2, 0.9)
    draw_label(img, t, th)
    return img

def scene_france(t):
    th = "france"
    img = bg_img("france").copy()
    snowfall(img, t, 0.45, 5, 470, 930)
    d = ImageDraw.Draw(img)
    # cover snow outside window region only (cheap clip: redraw wall bands)
    img2 = bg_img("france")
    for box in ((0, 420, 90, 980), (560, 420, 640, 980)):
        img.paste(img2.crop(box), box[:2])
    fire(img, t, 830, 1170, 1.0)
    # four little shoes hop into a line by the fireplace
    cols = [RED, PIPC, YEL, PINK]
    d = ImageDraw.Draw(img)
    for k, st in enumerate(shoe_times()):
        q = (t - st) / 0.35
        if q < 0: continue
        drop = 0 if q >= 1 else -160 * (1 - q) ** 2
        bnc = hop_arc(t, [wt1(th, 1, "dance") + k * 0.08], 0.35, 22)
        shoe(d, 700 + k * 92, 1236 + drop - bnc, 1.05, cols[k])
    # Chicky sits on the mantel
    dance = wt1(th, 1, "dance")
    dancing = dance - 0.1 <= t < line_e(th, 1) + 0.9 or t >= greet_t(th)
    draw_chick(img, t, 930, 784, 0.42, wing=dancing, hop=hop_arc(t, [dance, dance + 2 * E, dance + 4 * E], 0.35, 30), no_shadow=True)
    # yule log cake on the table
    yt = wt1(th, 2, "yummy")
    p = pop_in(t, yt, 0.4)
    if p > 0:
        lay = Image.new("RGBA", (300, 200), (0, 0, 0, 0))
        yule_log(ImageDraw.Draw(lay), 150, 170, 0.95)
        put_bottom(img, lay, 210, 1066 + 30, min(1.1, p))
        if t < yt + 1.5: twinkles(img, t, yt, (90, 900, 330, 1060), 8, 1.4, 6)
        if t > yt + 0.3:
            for k in range(3):
                ph = (t * 0.8 + k / 3) % 1
                xx = 180 + k * 30 + 10 * math.sin(t * 3 + k)
                ImageDraw.Draw(img).arc([xx - 14, 930 - ph * 80, xx + 14, 960 - ph * 80], 90, 270, fill=(255, 255, 255), width=4)
    sound_bubble(img, t, wt1(th, 2, "cake"), "YUM YUM!", 260, 860, WARM, 1.0, 64)
    hello = wi(th, 0, 0)
    gt = greet_t(th)
    waving = hello - 0.1 <= t < line_e(th, 0) + 0.3 or t >= gt
    lean = 10 * math.sin(math.pi * beat_info(t)[0]) if dancing else 0
    pip_std(img, t, 470, GROUND, 0.64, flip=wave_flip(t, waving or dancing), joy=waving or dancing, lean=lean)
    sound_bubble(img, t, hello, "BONJOUR!", 480, 790, (90, 150, 255), 1.0, 72)
    burst2(img, t, dance, "LET'S DANCE!", 560, 760, MINT, 1.0, 76, DEEP)
    greet_banner(img, t, gt, "JOYEUX NOËL!", "Merry Christmas in French!", (80, 140, 250), 600)
    confetti(img, t, gt, 2.2, 30, 8, 420)
    plane_swoop(img, t, verse_t(th) - 0.2, 0.9)
    draw_label(img, t, th)
    return img

def scene_nigeria(t):
    th = "nigeria"
    img = bg_img("nigeria").copy()
    lights_string(img, t, 830, 150, 940, 2)
    star_lantern(img, t, 545, 930, 0.8)
    gt = greet_t(th)
    # sparklers / fireworks over the roof after the greeting
    for k, (dt_, x, y, col) in enumerate(((0.05, 300, 520, PINK), (0.4, 760, 470, YEL), (0.8, 520, 560, LEAF), (1.3, 220, 470, PIPC), (1.6, 860, 560, ORANGE))):
        sparkler_burst(img, t, wt1(th, 3, "come") + dt_ - 0.2, x, y, col, 1.3, k)
    # table with jollof + akara
    jt, at = wt1(th, 1, "jollof"), wt1(th, 1, "akara")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([400, 1080, 720, 1104], 10, fill=(150, 96, 58))
    d.rectangle([420, 1104, 440, 1236], fill=(130, 82, 50)); d.rectangle([680, 1104, 700, 1236], fill=(130, 82, 50))
    for st, fn, x in ((jt, jollof_pot, 490), (at, akara_bowl, 640)):
        p = pop_in(t, st, 0.4)
        if p > 0:
            lay = Image.new("RGBA", (260, 200), (0, 0, 0, 0))
            fn(ImageDraw.Draw(lay), 130, 190, 0.8)
            put_bottom(img, lay, x, 1082 + 10, min(1.1, p))
    if t > jt + 0.3:
        d = ImageDraw.Draw(img)
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            xx = 470 + k * 22 + 8 * math.sin(t * 3 + k)
            d.arc([xx - 12, 940 - ph * 70, xx + 12, 966 - ph * 70], 90, 270, fill=WHITE, width=4)
    burst2(img, t, jt, "JOLLOF RICE!", 500, 880, ORANGE, 1.0, 66, DEEP)
    burst2(img, t, at, "AKARA!", 640, 880, WARM, 0.9, 70, DEEP)
    # Bunny plays the talking drum
    dts = drum_times()
    playing = t >= line_t(th, 2) - 0.1
    draw_bunny(img, t, 890, GROUND, 0.52, arms="hold" if playing else ("up" if t >= gt else "down"), hop=hop_arc(t, [gt, gt + 2 * E], 0.4, 40))
    if playing:
        hit = pulse(t, dts, 0.18)
        talking_drum(ImageDraw.Draw(img), 800, 1110, 0.8, hit)
        d = ImageDraw.Draw(img)
        sx_ = 840 + 20 * (1 - hit); sy_ = 990 + 26 * (1 - hit)
        d.line([(sx_ + 50, sy_ - 40), (sx_ + 10, sy_ - 10), (sx_ - 20, sy_)], fill=(110, 70, 40), width=8, joint="curve")
        if hit > 0.3:
            for r in (60, 90):
                d.arc([800 - r, 1020 - r * 0.6, 800 + r, 1020 + r * 0.4], 200, 340, fill=WHITE, width=4)
        sound_bubble(img, t, wt1(th, 2, "drum"), "DUN DUN DUN!", 780, 820, (230, 150, 90), 1.0, 60)
    dancing = playing
    hello = wi(th, 0, 0)
    waving = hello - 0.1 <= t < line_e(th, 0) + 0.3 or t >= gt
    lean = 12 * math.sin(math.pi * beat_info(t)[0]) if dancing else 0
    pip_std(img, t, 230, GROUND, 0.62, flip=wave_flip(t, waving or dancing), joy=waving or dancing, lean=lean,
            lift=hop_arc(t, dts[::4], 0.3, 26) if dancing and t < gt else 0)
    sound_bubble(img, t, hello, "HELLO, NAIJA!", 300, 780, LEAF, 1.0, 64)
    greet_banner(img, t, gt, "Ẹ KÚ ỌDÚN!", "Season's greetings in Yoruba!", (50, 170, 90), 640)
    plane_swoop(img, t, verse_t(th) - 0.2, 0.9)
    draw_label(img, t, th)
    return img

PINS = [((255, 110, 160), -120, -70), ((80, 140, 250), 30, -150), ((50, 170, 90), 70, 30)]
def world_off(t):
    s0 = wt1("world", 2, "near")
    extra = 900 * _sm((t - s0) / 1.4)
    return GLOBE_V * t + extra

def friends_line(img, t, xs, ground, scale, hops, joy):
    bx, px, cx = xs
    draw_bunny(img, t, bx, ground, 0.58 * scale, arms="up" if joy else "down", hop=hop_arc(t, hops, 0.4, 40))
    draw_chick(img, t, cx, ground + 6, 0.64 * scale, wing=joy, hop=hop_arc(t, [h + 0.15 for h in hops], 0.4, 40))
    pip_std(img, t, px, ground, 0.62 * scale, flip=120 if joy else 60, joy=joy, lift=hop_arc(t, hops, 0.38, 50))

def scene_world(t):
    th = "world"
    img = bg_img("night").copy()
    snowfall(img, t, 0.6, 7, 420, 1300)
    gcx, gcy, R = 540, 800, 250
    draw_globe(img, gcx, gcy, R, world_off(t))
    d = ImageDraw.Draw(img)
    for k, (st, (col, dx, dy)) in enumerate(zip(pin_times(), PINS)):
        map_pin(d, gcx + dx, gcy + dy, 1.0, col, pop_in(t, st, 0.35))
        if t >= st + 0.2:
            icon(d, THEMES[k], gcx + dx, gcy + dy - 120, 0.5)
    bell_string(img, t, [wt1(th, 1, "bells"), wt1(th, 1, "ring")], 455)
    burst2(img, t, wt1(th, 1, "ring"), "JINGLE JINGLE!", 540, 560, GOLD, 1.0, 70, DEEP)
    burst2(img, t, wt1(th, 2, "near"), "WHIRR!", 820, 640, PIPC, 0.9, 72, DEEP)
    jt = wt1(th, 0, "join")
    hops = [wt1(th, 0, "sing"), wt1(th, 1, "ring"), wt1(th, 3, "merry"), wt1(th, 3, "christmas")]
    joy = t >= jt - 0.1
    friends_line(img, t, (300, 540, 790), GROUND, 1.0, hops, joy)
    if t >= jt:
        d = ImageDraw.Draw(img)
        for k in range(6):
            heart(d, 360 + k * 80, 1100 + 8 * math.sin(t * 5 + k), 14, [PINK, RED, YEL, PINK, RED, YEL][k])
    hearts_up(img, t, jt, 540, 1060, 1.4, 7, 4)
    gt = greet_t(th)
    greet_banner(img, t, gt, "MERRY CHRISTMAS!", "Merry Christmas, everyone!", (230, 60, 60), 590)
    confetti(img, t, gt, 2.4, 36, 6, 420)
    plane_swoop(img, t, verse_t(th) - 0.2, 0.9)
    draw_label(img, t, th)
    return img

def outro_t(): return 18 * BAR
CARDS = [("¡FELIZ NAVIDAD!", (255, 110, 160), ("outro", 0, "thank")), ("JOYEUX NOËL!", (80, 140, 250), ("outro", 0, "singing")),
         ("Ẹ KÚ ỌDÚN!", (50, 170, 90), ("outro", 1, "share")), ("MERRY CHRISTMAS!", (230, 60, 60), ("outro", 1, "sing"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("night").copy()
    snowfall(img, t, 0.6, 9, 420, 1300)
    draw_globe(img, 540, 890, 170, GLOBE_V * t)
    marks = [wt1(*c[2]) for c in CARDS]
    hops = marks + [wt1("outro", 1, "song"), end_t + 0.2]
    friends_line(img, t, (250, 540, 830), GROUND, 1.0, hops, t >= marks[0] - 0.1)
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02 or t >= end_t: continue
        x = [285, 795, 285, 795][k]; y = [500, 500, 610, 610][k]
        dd = ImageDraw.Draw(img)
        f = fit_font(dd, txt, max(10, int(44 * min(1.15, p))), 420)
        tw_ = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw_ / 2 - 22, y - 42 * p, x + tw_ / 2 + 22, y + 42 * p], 24, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=5, anchor="mm")
    confetti(img, t, wt1("outro", 1, "song") - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, True)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        s1 = "4 WAYS TO SAY IT!"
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


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "mexico": scene_mexico, "france": scene_france,
            "nigeria": scene_nigeria, "world": scene_world}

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
