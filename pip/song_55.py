"""Sing with Pip #55 — "Penguin Facts with Pip!" — original SING-ALONG of 4 TRUE penguin facts.
Original rhyme, original tune (F major, 72 BPM, "waddle parade": bass-clarinet waddle bass (root-fifth-root-octave hops),
Karplus-Strong pizzicato off-beat chords, wooden xylophone answer licks, glass ice-chimes, soft kick + finger snaps 2+4,
woodblock "waddle" ticks, hand claps + penguin honks on the refrain; intro hook = slide-whistle WHEE as Pip belly-slides
in + xylophone glissando + two honks). Verses I-iii-vi-IV (F-Am-Dm-Bb), intro IV-V, outro IV-V-I.
Format: SING-ALONG — 3 fact lines + the call-out refrain "Flap your flippers, sing along!" as line 4 of every verse
(everyone on screen flaps). Facts: (1) penguins huddle close to stay warm and take turns in the middle, (2) penguin dads
keep the egg on their feet under a snug tummy flap until the chick hatches, (3) penguins toboggan (slide on their
tummies, pushing with their feet), which is faster than walking, (4) penguins cannot fly in the air but "fly" underwater
with their flippers. PENGUIN FACTS card strip at the top fills one card per verse.
NEW original emperor-style penguins (emp_img: tall, slate back, yellow ear patches) + fluffy grey chick (pchick_img),
egg + brood flap, huddle carousel, slide lanes with finish flag, ice floe + underwater swim + porpoise leaps.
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
SLATE = (58, 68, 96)
HEADK = (28, 30, 44)
EARY = (255, 186, 60)
CHEST = (255, 238, 178)
THEMES = ["huddle", "egg", "slide", "swim"]
TNAME = {"huddle": "1. HUDDLE UP!", "egg": "2. DADDY'S EGG", "slide": "3. BELLY SLIDE!", "swim": "4. SWIM & DIVE!"}
TCOL = {"huddle": (150, 210, 255), "egg": (255, 225, 140), "slide": (130, 235, 200), "swim": (110, 200, 255)}
SUB = {"huddle": ["Huddles keep penguins warm!", "Huddles keep penguins warm!", "Everyone gets a turn inside!"],
       "egg": ["Penguin dads keep the egg!", "The egg sits on his feet!", "The baby chick hatches!"],
       "slide": ["Penguins slide on their tummies!", "Sliding is faster than walking!", "Push with your feet!"],
       "swim": ["Penguins can't fly in the sky...", "...but they FLY underwater!", "Flippers are strong!"]}
FACT = {"huddle": "HUDDLE", "egg": "EGG", "slide": "SLIDE", "swim": "SWIM"}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["C5", "A4", "C5", "F5", "E5", "D5", "C5"]
M2 = ["E5", "C5", "E5", "A5", "G5", "E5", "C5"]
M3 = ["D5", "F5", "A5", "F5", "D5", "E5", "F5"]
M4 = ["F5", "D5", "F5", "A#5", "A5", "G5", "F5"]
MO1 = ["A#4", "D5", "F5", "D5", "C5", "A#4", "A4"]
MO2 = ["C5", "E5", "G5", "E5", "D5", "E5", "F5"]
REFRAIN = "Flap your flip-pers, sing a-long!"
VERSES = [
    ("huddle", ["Pen-guins hud-dle, snug and tight,", "close to-geth-er, day and night.",
                "Turn and shuf-fle all day long.", REFRAIN]),
    ("egg", ["Dad-dy holds the egg with care,", "on his feet, so snug-gly there.",
             "Crack! A ba-by peeps a song!", REFRAIN]),
    ("slide", ["Pen-guins slide on tum-mies, whee!", "fast-er than they walk, you see.",
               "Push with feet and zoom a-long.", REFRAIN]),
    ("swim", ["Pen-guins can-not fly up high,", "but they swim like birds that fly.",
              "Flip-pers flap-ping, fast and strong.", REFRAIN]),
]
OUTRO = ["Pen-guin facts are fun to know,", "wave good-bye, and off we go!"]
TITLE_WORDS = ["Penguin", "facts", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("huddle", 2, 6), ("egg", 6, 10), ("slide", 10, 14), ("swim", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.4 * E for k in range(4)]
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
def fact_t(th): return line_e(th, 1)          # card earned when the fact has been sung (end of line 2)
def refrain_times(th):
    L = line_of(th, 3)
    return [L["wt"][0], L["wt"][2], L["wt"][3], L["wt"][4]]   # flap, flippers, sing, along

def outro_hits():
    return dict(facts=wt1("outro", 0, "facts"), fun=wt1("outro", 0, "fun"), know=wt1("outro", 0, "know"),
                wave=wt1("outro", 1, "wave"), goodbye=wt1("outro", 1, "goodbye"), go=wt1("outro", 1, "go"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((fact_t(th), ("card", THEMES.index(th))))
        ev += [(st, ("clap", k)) for k, st in enumerate(refrain_times(th))]
        ev.append((wt1(th, 3, "flap"), ("honk", 0)))
        ev.append((wt1(th, 3, "along"), ("honk", 1)))
    # verse 1: huddle
    ev.append((wt1("huddle", 0, "huddle"), ("wind", 0)))
    ev.append((wt1("huddle", 0, "tight"), ("chimes", 0)))
    ev.append((wt1("huddle", 1, "night"), ("chimes", 1)))
    ev.append((wt1("huddle", 2, "turn"), ("shuffle", 0)))
    ev.append((wt1("huddle", 2, "shuffle"), ("shuffle", 1)))
    # verse 2: egg
    ev.append((wt1("egg", 0, "egg"), ("pop", 0)))
    ev.append((wt1("egg", 1, "snuggly"), ("chimes", 2)))
    ev.append((wt1("egg", 2, "crack") - 0.6, ("wobble", 0)))
    ev.append((wt1("egg", 2, "crack"), ("crack", 0)))
    ev.append((wt1("egg", 2, "baby"), ("pop", 1)))
    ev.append((wt1("egg", 2, "peeps"), ("peep", 0)))
    # verse 3: slide
    ev.append((wt1("slide", 0, "slide"), ("slidewhistle", 0)))
    ev.append((wt1("slide", 0, "whee"), ("whee", 0)))
    ev.append((wt1("slide", 1, "faster"), ("slidewhistle", 1)))
    ev.append((wt1("slide", 1, "walk"), ("waddle", 0)))
    ev.append((wt1("slide", 2, "push"), ("swish", 0)))
    ev.append((wt1("slide", 2, "feet"), ("swish", 1)))
    ev.append((wt1("slide", 2, "zoom"), ("slidewhistle", 2)))
    # verse 4: swim
    ev.append((wt1("swim", 0, "fly"), ("flutter", 0)))
    ev.append((wt1("swim", 0, "high"), ("boing", 0)))
    ev.append((dive_t(), ("splash", 0)))
    ev.append((wt1("swim", 1, "swim"), ("bubbles", 0)))
    ev.append((wt1("swim", 2, "fast"), ("whoosh", 0)))
    for k, st in enumerate(leap_times()):
        ev.append((st, ("splash", 1 + k))); ev.append((st + LEAP_D, ("splash", 5 + k)))
    oh = outro_hits()
    ev += [(oh["fun"], ("chimes", 4)), (oh["wave"], ("honk", 2)), (oh["go"], ("whee", 1))]
    return ev

def dive_t(): return wt1("swim", 1, "but") - 0.1
LEAP_D = 0.75
def leap_times():
    L = line_of("swim", 3)
    return [L["wt"][0] - 0.15, L["wt"][3] - 0.15]

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(55)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def pizz(m, d=0.32):
        # Karplus-Strong pizzicato: darker loop filter, fast decay
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(m + 11).uniform(-1, 1, L)
        buf = np.convolve(buf, np.ones(4) / 4, "same")
        y = np.zeros(nn)
        for i in range(nn):
            y[i] = buf[i % L]
            buf[i % L] = 0.975 * 0.5 * (buf[i % L] + buf[(i + 1) % L])
        t = T(d)
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def bclar(m, d=0.22):
        # bass-clarinet-ish waddle note: odd harmonics, soft attack, short
        t = T(d); ph = 2 * np.pi * midi_f(m) * t
        y = np.sin(ph) + 0.42 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph) + 0.09 * np.sin(7 * ph)
        return y * np.minimum(1, t / 0.018) * np.exp(-t * 3) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def xylo(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30)
        return y * np.minimum(1, t * 1500)
    @functools.lru_cache(None)
    def glass(m, d=1.4):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.92 * t) * np.exp(-t * 4)) * np.exp(-t * 2.5) * np.minimum(1, t * 900)
    @functools.lru_cache(None)
    def kick():
        t = T(0.28); f = 50 + 70 * np.exp(-t * 32)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
    @functools.lru_cache(None)
    def snap():
        t = T(0.06); x = np.random.default_rng(4).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        return x * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 120)
    @functools.lru_cache(None)
    def wblock(hi=False):
        t = T(0.12); f = 1250 if hi else 900
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 55)
    @functools.lru_cache(None)
    def clap():
        t = T(0.16); x = np.random.default_rng(8).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        env = sum(np.exp(-np.maximum(t - o, 0) * 60) * (t >= o) for o in (0, 0.009, 0.019))
        return x * env * 0.5
    def honk(m, d=0.22):
        t = T(d); vib = 1 + 0.02 * np.sin(2 * np.pi * 9 * t)
        ph = 2 * np.pi * np.cumsum(midi_f(m) * vib * (1 - 0.06 * t / d)) / SR
        y = sum(np.sin(k * ph) * (1.3 if k in (2, 3) else 1.0) / k for k in range(1, 9))
        return y / 2.5 * env_ad(t, d, 0.015, 0.05)
    def slide_whistle(f0, f1, d):
        t = T(d); q = t / d
        f = f0 * (f1 / f0) ** (q ** 0.8) * (1 + 0.015 * np.sin(2 * np.pi * 7 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, d, 0.03, 0.08)
    def noise_lp(d, k=12):
        return np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    def splash(d=0.7):
        t = T(d); x = noise_lp(d, 6) * np.exp(-t * 7) * np.minimum(1, t * 200)
        return x * 2.2
    def bubble(f0=400):
        t = T(0.09); f = f0 * (1 + 2.2 * t / 0.09)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25)
    def whoosh(d=0.55):
        t = T(d); return noise_lp(d, 10) * np.sin(np.pi * t / d) ** 2 * 1.5
    def wind(d=2.5):
        t = T(d); return noise_lp(d, 40) * np.sin(np.pi * t / d) ** 2 * 3.0
    def crack():
        t = T(0.08); x = rng.standard_normal(len(t)); return x * np.exp(-t * 80)
    def peep(m=96):
        t = T(0.13); f = midi_f(m) * (1 + 0.25 * t / 0.13)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.13, 0.01, 0.04)
    def boing(f=200, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def pop_s():
        t = T(0.12); f = 300 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def chimes_up(st, g=0.03):
        for j, m in enumerate([84, 88, 91, 96, 100]): add(glass(m, 1.2), st + j * 0.07, g)

    # F major: I-iii-vi-IV per verse
    CH = {"F": (65, 69, 72), "Am": (64, 69, 72), "Dm": (62, 65, 69), "Bb": (62, 65, 70), "C": (64, 67, 72)}
    RT = {"F": 41, "Am": 45, "Dm": 38, "Bb": 46, "C": 36}
    prog_ = ["Bb", "C"] + ["F", "Am", "Dm", "Bb"] * 4 + ["Bb", "C", "F"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; rt = RT[ch]; cv = CH[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # waddle bass: root . . 5th root . 8va .
            if b >= 1 or True:
                for k, iv in ((0, 0), (3, 7), (4, 0), (6, 12)):
                    if b == 0 and k < 4: continue
                    add(bclar(rt + iv, 0.24 if k != 6 else 0.16), t0 + k * E, 0.20 if k in (0, 4) else 0.14)
            # pizzicato off-beat chords
            for k in (1, 3, 5, 7):
                if b == 0 and k < 4: continue
                for j, m in enumerate(cv): add(pizz(m), t0 + k * E + j * 0.008, 0.06)
            if b >= 1:
                add(kick(), t0, 0.22); add(kick(), t0 + 4 * E, 0.18)
                add(snap(), t0 + 2 * E, 0.10); add(snap(), t0 + 6 * E, 0.10)
                add(wblock(False), t0 + 7 * E, 0.05); add(wblock(True), t0 + 3 * E + E / 2, 0.035)
            if role in (0, 2) or b == 18:   # xylophone answer licks
                lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[1] + 12] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[2] + 17]
                for j, m in enumerate(lick): add(xylo(m), t0 + 6 * E + j * (E * 0.5), 0.07)
            if role == 0:   # ice chimes at each verse start
                chimes_up(t0 + 0.02, 0.018)
            if role == 3:   # refrain: extra claps on 2 + 4 and a bright pizz roll
                add(clap(), t0 + 2 * E, 0.12); add(clap(), t0 + 6 * E, 0.12)
        else:
            for j, m in enumerate((65, 69, 72, 77, 81, 84)): add(pizz(m, 0.6), t0 + j * 0.035, 0.07)
            add(bclar(41, 0.9), t0, 0.25); add(kick(), t0, 0.2)
            chimes_up(t0 + 0.3, 0.03)
    # intro hook: slide-whistle WHEE as Pip belly-slides in, xylophone glissando, two honks
    add(slide_whistle(500, 1500, 0.75), 0.0, 0.07)
    for j in range(10): add(xylo(N["F5"] + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16][j]), 0.2 + j * 0.05, 0.04)
    add(honk(N["F4"], 0.16), 0.95, 0.05); add(honk(N["C5"], 0.3), 1.15, 0.06)
    for k in range(len(TITLE_T)):
        add(xylo(N["F6"] + [0, 4, 7, 12][k]), TITLE_T[k], 0.03)
    for st, (kind, arg) in sfx_events():
        if kind == "card":
            chimes_up(st, 0.025); add(pop_s(), st, 0.1)
        elif kind == "clap": add(clap(), st, 0.09)
        elif kind == "honk": add(honk(N["F4"] + [0, 7, 12][arg], 0.18), st, 0.035)
        elif kind == "wind": add(wind(2.6), st - 0.3, 0.09)
        elif kind == "chimes": chimes_up(st, 0.022)
        elif kind == "shuffle":
            for j in range(4): add(wblock(j % 2 == 1), st + j * 0.13, 0.05)
        elif kind == "pop": add(pop_s(), st, 0.16)
        elif kind == "wobble":
            for j in range(4): add(wblock(j % 2 == 0), st + j * 0.12, 0.04)
        elif kind == "crack": add(crack(), st, 0.2); add(crack(), st + 0.07, 0.12)
        elif kind == "peep": add(peep(96), st, 0.05); add(peep(98), st + 0.17, 0.05)
        elif kind == "slidewhistle": add(slide_whistle(600, 1400, 0.5), st, 0.05)
        elif kind == "whee": add(slide_whistle(700, 1800, 0.6), st, 0.06)
        elif kind == "waddle":
            for j in range(4): add(wblock(j % 2 == 1), st + j * 0.28, 0.04)
        elif kind == "swish": add(whoosh(0.35), st, 0.12)
        elif kind == "flutter":
            for j in range(6): add(whoosh(0.08), st + j * 0.07, 0.08)
        elif kind == "boing": add(boing(220, 0.45), st, 0.06)
        elif kind == "splash":
            add(splash(0.6), st, 0.10)
            for j in range(5): add(bubble(350 + 90 * j), st + 0.15 + j * 0.06, 0.03)
        elif kind == "bubbles":
            for j in range(7): add(bubble(300 + 70 * ((j * 5) % 7)), st + j * 0.09, 0.03)
        elif kind == "whoosh": add(whoosh(0.6), st, 0.16)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(xylo(N[m], 0.6), L["syl"][k], 0.12)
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

TABLE_X0, TABLE_X1, TABLE_TOP = 370, 1050, 1000

# ---------------------------------------------------------------- Penguin kit (NEW original designs)
def _flipper(d, s, px, py, side, ang_deg, length, width, col):
    ang = math.radians(ang_deg) * side
    base = [(0, 0), (side * width * 0.6, length * 0.12), (side * width, length * 0.85), (side * width * 0.35, length),
            (side * -width * 0.15, length * 0.4)]
    pts = []
    for x, y in base:
        pts.append((px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)))
    poly(d, s, pts, fill=col)

@functools.lru_cache(None)
def emp_img(flip=0, blink=False, joy=False, mouth=False, k=1.0):
    """tall emperor-style penguin, front-facing, 300x480 (feet at y~475)."""
    SW, SH = 300, 480
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 72, 448, cx - 8, 478), fill=(52, 52, 62))
        ell(d, s, (cx + 8, 448, cx + 72, 478), fill=(52, 52, 62))
        for side in (-1, 1):
            _flipper(d, s, cx + side * 92, 205, side, 12 + flip, 185, 46, SLATE)
        ell(d, s, (cx - 104, 70, cx + 104, 468), fill=SLATE)
        ell(d, s, (cx - 82, 168, cx + 82, 460), fill=(252, 252, 255))
        ell(d, s, (cx - 66, 160, cx + 66, 262), fill=CHEST)
        ell(d, s, (cx - 70, 205, cx + 70, 300), fill=(252, 252, 255))
        ell(d, s, (cx - 80, 0, cx + 80, 165), fill=HEADK)
        for side in (-1, 1):
            poly(d, s, [(cx + side * 58, 96), (cx + side * 84, 112), (cx + side * 74, 176), (cx + side * 46, 186), (cx + side * 52, 140)], fill=EARY)
        for side, ex in ((-1, cx - 34), (1, cx + 34)):
            if blink or joy:
                d.arc([(ex - 16) * s, 58 * s, (ex + 16) * s, 84 * s], 200, 340, fill=WHITE, width=6 * s)
            else:
                ell(d, s, (ex - 16, 52, ex + 16, 86), fill=WHITE)
                ell(d, s, (ex - 10, 58, ex + 10, 82), fill=HEADK)
                ell(d, s, (ex - 2, 61, ex + 6, 69), fill=WHITE)
        ell(d, s, (cx - 64, 92, cx - 40, 106), fill=(255, 150, 170))
        ell(d, s, (cx + 40, 92, cx + 64, 106), fill=(255, 150, 170))
        if mouth:
            poly(d, s, [(cx - 15, 92), (cx + 15, 92), (cx + 6, 116), (cx - 6, 116)], fill=(45, 45, 58))
            ell(d, s, (cx - 11, 112, cx + 11, 134), fill=(200, 70, 90))
            poly(d, s, [(cx - 10, 130), (cx + 10, 130), (cx, 150)], fill=(45, 45, 58))
            line(d, s, [(cx - 6, 133), (cx, 146)], (255, 140, 80), 4)
        else:
            poly(d, s, [(cx - 15, 92), (cx + 15, 92), (cx + 3, 150), (cx - 3, 150)], fill=(45, 45, 58))
            poly(d, s, [(cx - 8, 116), (cx + 8, 116), (cx + 2, 146), (cx - 2, 146)], fill=(255, 140, 80))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

@functools.lru_cache(None)
def pchick_img(flip=0, blink=False, joy=False, mouth=False, k=1.0):
    """fluffy grey penguin chick with a black cap + white face, 220x230 (feet at y~226)."""
    SW, SH = 220, 230
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 46, 206, cx - 8, 228), fill=(60, 60, 70)); ell(d, s, (cx + 8, 206, cx + 46, 228), fill=(60, 60, 70))
        for side in (-1, 1):
            _flipper(d, s, cx + side * 66, 120, side, 20 + flip, 70, 26, (150, 156, 170))
        for a in range(0, 360, 30):
            r = math.radians(a)
            x, y = cx + 78 * math.cos(r), 150 + 62 * math.sin(r)
            ell(d, s, (x - 18, y - 18, x + 18, y + 18), fill=(176, 182, 196))
        ell(d, s, (cx - 80, 84, cx + 80, 215), fill=(176, 182, 196))
        ell(d, s, (cx - 50, 130, cx + 50, 205), fill=(200, 205, 216))
        ell(d, s, (cx - 64, 10, cx + 64, 130), fill=HEADK)
        ell(d, s, (cx - 52, 46, cx + 52, 128), fill=(250, 250, 255))
        ell(d, s, (cx - 14, 40, cx + 14, 70), fill=HEADK)
        for side, ex in ((-1, cx - 25), (1, cx + 25)):
            if blink or joy:
                d.arc([(ex - 11) * s, 70 * s, (ex + 11) * s, 88 * s], 200, 340, fill=HEADK, width=5 * s)
            else:
                ell(d, s, (ex - 10, 68, ex + 10, 92), fill=HEADK)
                ell(d, s, (ex - 2, 72, ex + 5, 79), fill=WHITE)
        ell(d, s, (cx - 46, 96, cx - 30, 106), fill=(255, 160, 180)); ell(d, s, (cx + 30, 96, cx + 46, 106), fill=(255, 160, 180))
        if mouth:
            poly(d, s, [(cx - 9, 94), (cx + 9, 94), (cx, 102)], fill=(45, 45, 58))
            ell(d, s, (cx - 7, 100, cx + 7, 114), fill=(200, 70, 90))
        else:
            poly(d, s, [(cx - 9, 94), (cx + 9, 94), (cx, 110)], fill=(45, 45, 58))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_emp(img, t, x, ground, s=0.8, flip=0, joy=False, mouth=False, bob=0.0, tilt=0.0, phase=0.0, no_shadow=False):
    blink = ((t + phase) % 4.1) < 0.12
    spr = cached_scaled("emp", emp_img, (int(flip), blink and not joy, joy, mouth), s)
    if not no_shadow: shadow(img, x, ground, 210 * s)
    paste_rot(img, spr, x, ground + 6 * s - bob, tilt)

def draw_pchick(img, t, x, ground, s=0.6, flip=0, joy=False, mouth=False, bob=0.0, tilt=0.0, no_shadow=False):
    blink = (t % 3.3) < 0.12
    spr = cached_scaled("pch", pchick_img, (int(flip), blink and not joy, joy, mouth), s)
    if not no_shadow: shadow(img, x, ground, 150 * s)
    paste_rot(img, spr, x, ground + 4 * s - bob, tilt)

def flap_flip(t, on, fast=False):
    """flipper angle for flapping: alternates every half beat (or quarter beat if fast)."""
    if not on: return 0
    beat = t / (E * (1 if fast else 2))
    return 120 if int(beat) % 2 == 0 else 30

def egg_shape(d, x, y, w, h, col=(255, 236, 196), crack=0.0):
    """egg centred at x, bottom at y."""
    d.ellipse([x - w / 2, y - h, x + w / 2, y], fill=col, outline=(190, 160, 120), width=4)
    d.ellipse([x - w * 0.3, y - h * 0.82, x - w * 0.08, y - h * 0.55], fill=(255, 255, 255))
    if crack > 0:
        pts = [(x - w / 2 + 4, y - h * 0.55), (x - w * 0.28, y - h * 0.68), (x - w * 0.1, y - h * 0.52), (x + w * 0.08, y - h * 0.7),
               (x + w * 0.27, y - h * 0.53), (x + w / 2 - 4, y - h * 0.64)]
        n = max(2, int(len(pts) * min(1, crack)))
        d.line(pts[:n], fill=(120, 100, 80), width=5, joint="curve")

def wind_streaks(img, t, amt=1.0, y0=430, y1=1220, n=14, seed=3, speed=900):
    if amt <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(int(n * amt)):
        y = rng.uniform(y0, y1); ln = rng.uniform(80, 200); sp = speed * rng.uniform(0.7, 1.3)
        x = (rng.uniform(0, 1400) + sp * t) % 1500 - 200
        wob = 8 * math.sin(t * 3 + k)
        ld.line([(x, y + wob), (x + ln, y + wob - 6)], fill=(255, 255, 255, 150), width=4)
    img.alpha_composite(lay)

def speed_lines(img, x, y, length=180, n=4, col=(255, 255, 255), a=200, dirn=-1, spread=70):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(n):
        yy = y - spread / 2 + spread * j / max(1, n - 1)
        x0 = x + dirn * (20 + 18 * (j % 2)); ld.line([(x0, yy), (x0 + dirn * length * (0.7 + 0.3 * (j % 2)), yy)], fill=col + (a,), width=7)
    img.alpha_composite(lay)

def snow_spray(img, t, t0, x, y, dur=0.6, n=10, seed=1, dirn=-1):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        vx = dirn * rng.uniform(60, 220); vy = -rng.uniform(80, 220)
        px = x + vx * q; py = y + vy * q + 380 * q * q
        r = rng.uniform(5, 11) * (1 - 0.5 * q)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))

def gull(d, x, y, s, t, ph=0.0):
    up = math.sin(t * 9 + ph) * 12 * s
    d.line([(x - 34 * s, y - up), (x - 14 * s, y - 4 * s), (x, y + 4 * s)], fill=(70, 80, 110), width=int(6 * s) + 1, joint="curve")
    d.line([(x + 34 * s, y - up), (x + 14 * s, y - 4 * s), (x, y + 4 * s)], fill=(70, 80, 110), width=int(6 * s) + 1, joint="curve")

def fish(d, x, y, s, col, facing=1):
    d.ellipse([x - 30 * s, y - 16 * s, x + 26 * s, y + 16 * s], fill=col)
    tx = x - facing * 26 * s
    d.polygon([(tx, y), (tx - facing * 22 * s, y - 15 * s), (tx - facing * 22 * s, y + 15 * s)], fill=col)
    d.ellipse([x + facing * 10 * s - 4 * s, y - 7 * s, x + facing * 10 * s + 4 * s, y + 1 * s], fill=INK)

def splash_fx(img, t, t0, x, y, dur=0.7, s=1.0):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); q = (t - t0) / dur
    for k in range(9):
        a = math.radians(200 + k * 17.5)
        r = (40 + 150 * q) * s
        px, py = x + math.cos(a) * r, y + math.sin(a) * r * 1.1 + 260 * q * q * s
        rr = (14 - 8 * q) * s
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(235, 248, 255))
    rw = (60 + 160 * q) * s
    d.ellipse([x - rw, y - rw * 0.18, x + rw, y + rw * 0.18], outline=(235, 248, 255), width=max(2, int(8 * (1 - q))))

def bubbles_up(img, t, t0, x, y, dur=1.4, n=8, seed=1):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        dl = rng.uniform(0, 0.4); qq = (q - dl) / (1 - dl)
        if qq <= 0: continue
        px = x + rng.uniform(-40, 40) + 10 * math.sin(qq * 9 + k); py = y - rng.uniform(80, 260) * qq
        r = rng.uniform(6, 14)
        if py < WATER_Y + 10: continue
        d.ellipse([px - r, py - r, px + r, py + r], outline=(230, 248, 255), width=3)
        d.ellipse([px - r * 0.4, py - r * 0.5, px - r * 0.05, py - r * 0.15], fill=(255, 255, 255))

def berg(d, pts, col=(240, 248, 255), shade=(200, 225, 245)):
    d.polygon(pts, fill=col)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    mx = (min(xs) + max(xs)) / 2
    d.polygon([p for p in pts if p[0] >= mx] + [(mx, max(ys))], fill=shade)

def pip_lying(img, cx, cy, scale, ang=-90, flip=-15, joy=True, mouth=False):
    """Pip belly-sliding: same sprite, rotated (head points along the direction of travel)."""
    spr = pip_sprite(flip, mouth, False, joy)
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    put(img, spr, cx, cy, ang)

# ---------------------------------------------------------------- mini icons (fact cards / intro)
def fact_icon(img, k, x, y, s=1.0, t=0.0):
    d = ImageDraw.Draw(img)
    if k == 0:      # huddle: three penguins snug together + warm glow
        glow(img, x, y + 5 * s, 60 * s, (255, 200, 120), 90, 4)
        for dx, sc in ((-30, 0.17), (30, 0.17), (0, 0.2)):
            spr = cached_scaled("emp", emp_img, (0, False, True, False), sc * s)
            comp(img, spr, x + dx * s - spr.width / 2, y + 48 * s - spr.height)
    elif k == 1:    # egg on dark feet + heart
        d.ellipse([x - 38 * s, y + 30 * s, x - 2 * s, y + 46 * s], fill=(52, 52, 62)); d.ellipse([x + 2 * s, y + 30 * s, x + 38 * s, y + 46 * s], fill=(52, 52, 62))
        egg_shape(d, x, y + 38 * s, 50 * s, 64 * s)
        heart(d, x + 30 * s, y - 34 * s, 13 * s, PINK)
    elif k == 2:    # penguin sliding on tummy + speed lines
        spr = cached_scaled("emp", emp_img, (60, False, True, False), 0.2 * s)
        put(img, spr, x + 10 * s, y + 8 * s, -100)
        for j in range(3):
            yy = y - 8 * s + j * 14 * s
            d.line([(x - 60 * s, yy), (x - 38 * s, yy)], fill=WHITE, width=max(2, int(5 * s)))
        d.rectangle([x - 70 * s, y + 34 * s, x + 70 * s, y + 40 * s], fill=(200, 230, 255))
    else:           # swim: waves + fish
        for j in range(2):
            yy = y + (10 + 22 * j) * s
            pts = [(x - 66 * s + i * 8 * s, yy + 6 * s * math.sin(i * 0.9 + j)) for i in range(17)]
            d.line(pts, fill=(80, 170, 240), width=max(2, int(6 * s)))
        fish(d, x - 12 * s, y - 18 * s, 0.9 * s, (255, 160, 60))
        fish(d, x + 34 * s, y - 34 * s, 0.6 * s, (255, 120, 150))

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
WATER_Y = 720
def sky_layer(top, bot):
    return vgrad(top, bot).convert("RGBA")

def background(theme):
    if theme == "intro":
        bg = sky_layer((255, 150, 150), (255, 222, 185))
        d = ImageDraw.Draw(bg)
        d.ellipse([700, 760, 940, 1000], fill=(255, 236, 160))
        d.rectangle([0, 900, W, 1000], fill=(120, 170, 220))
        for k in range(6): d.line([(80 + k * 170, 930 + k % 2 * 30), (160 + k * 170, 930 + k % 2 * 30)], fill=(170, 210, 240), width=4)
        berg(d, [(30, 905), (120, 760), (190, 800), (260, 905)])
        berg(d, [(820, 905), (900, 820), (990, 790), (1080, 905)])
        d.rectangle([0, 990, W, H], fill=(236, 245, 253))
        for k in range(8):
            x = k * 150 + 40; d.ellipse([x - 120, 960, x + 120, 1030], fill=(236, 245, 253))
        return bg
    if theme == "huddle":
        bg = sky_layer((140, 165, 205), (210, 222, 240))
        d = ImageDraw.Draw(bg)
        for x0, top in ((-40, 760), (230, 820), (520, 740), (800, 800)):
            d.polygon([(x0, 1100), (x0 + 120, top), (x0 + 220, top + 40), (x0 + 330, 1100)], fill=(205, 220, 240))
            d.polygon([(x0 + 120, top), (x0 + 220, top + 40), (x0 + 330, 1100), (x0 + 175, 1100)], fill=(185, 205, 232))
        d.rectangle([0, 1080, W, H], fill=(238, 244, 252))
        for k in range(9):
            x = k * 135 + 20; d.ellipse([x - 110, 1050, x + 110, 1115], fill=(238, 244, 252))
        return bg
    if theme == "egg":
        bg = sky_layer((185, 170, 230), (245, 225, 240))
        d = ImageDraw.Draw(bg)
        stars_field(d, 16, (0, 430, W, 700), 4, 3)
        d.ellipse([820, 470, 920, 570], fill=(255, 250, 225)); d.ellipse([850, 462, 935, 548], fill=(198, 182, 234))
        for x0, top in ((-60, 880), (300, 920), (650, 860)):
            d.polygon([(x0, 1100), (x0 + 200, top), (x0 + 480, 1100)], fill=(225, 220, 245))
        d.rectangle([0, 1080, W, H], fill=(246, 242, 252))
        for k in range(9):
            x = k * 135 + 60; d.ellipse([x - 110, 1050, x + 110, 1112], fill=(246, 242, 252))
        return bg
    if theme == "slide":
        bg = sky_layer((110, 195, 255), (215, 240, 255))
        d = ImageDraw.Draw(bg)
        sun(d, 900, 520, 55, (255, 220, 90))
        cloud(d, 230, 500, 0.8)
        d.polygon([(-50, 860), (260, 660), (560, 860)], fill=(240, 248, 255)); d.polygon([(260, 660), (560, 860), (380, 860)], fill=(212, 230, 248))
        d.polygon([(420, 860), (720, 700), (1130, 860)], fill=(232, 244, 255)); d.polygon([(720, 700), (1130, 860), (850, 860)], fill=(205, 225, 245))
        d.rectangle([0, 850, W, H], fill=(225, 240, 252))
        # two lanes: WALK (upper) and SLIDE (lower, shiny ice)
        d.rounded_rectangle([20, 900, 1060, 990], 40, fill=(244, 249, 255))
        d.rounded_rectangle([20, 1150, 1060, 1255], 50, fill=(190, 228, 250))
        for k in range(6):
            d.line([(80 + k * 170, 1185), (150 + k * 170, 1185)], fill=(235, 248, 255), width=6)
        # finish flag
        d.rectangle([985, 760, 995, 1240], fill=(120, 90, 70))
        for r in range(3):
            for c in range(4):
                col = INK if (r + c) % 2 == 0 else WHITE
                d.rectangle([995 + c * 18, 762 + r * 18, 1013 + c * 18, 780 + r * 18], fill=col)
        return bg
    if theme == "swim":
        bg = sky_layer((150, 215, 250), (225, 245, 255))
        d = ImageDraw.Draw(bg)
        cloud(d, 760, 520, 0.7)
        berg(d, [(700, WATER_Y), (800, 590), (900, 620), (980, WATER_Y)])
        water = vgrad((70, 165, 225), (18, 60, 140), W, H - WATER_Y).convert("RGBA")
        bg.alpha_composite(water, (0, WATER_Y))
        d = ImageDraw.Draw(bg)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for k in range(5):
            x = 150 + k * 220
            ld.polygon([(x, WATER_Y), (x + 70, WATER_Y), (x + 160, 1250), (x + 40, 1250)], fill=(255, 255, 255, 28))
        bg.alpha_composite(lay); d = ImageDraw.Draw(bg)
        # ice floe (left), submerged part paler
        d.polygon([(-20, WATER_Y), (400, WATER_Y), (360, WATER_Y + 70), (-20, WATER_Y + 90)], fill=(170, 215, 240))
        d.polygon([(-20, WATER_Y - 30), (380, WATER_Y - 30), (410, WATER_Y), (-20, WATER_Y)], fill=(245, 251, 255))
        d.rectangle([-20, WATER_Y - 40, 372, WATER_Y - 28], fill=(250, 253, 255))
        for k in range(14):
            x = k * 80; d.line([(x, WATER_Y + 3), (x + 40, WATER_Y + 3)], fill=(200, 235, 255), width=4)
        # seabed rocks + weeds near the bottom of the play area
        for x, r in ((480, 60), (620, 40), (900, 70)):
            d.ellipse([x - r, 1205 - r * 0.6, x + r, 1205 + r * 0.6], fill=(40, 80, 130))
        return bg
    if theme == "outro":
        bg = sky_layer((255, 160, 120), (255, 228, 175))
        d = ImageDraw.Draw(bg)
        d.ellipse([110, 760, 330, 980], fill=(255, 240, 170))
        d.rectangle([0, 900, W, 1020], fill=(110, 150, 210))
        for k in range(6): d.line([(60 + k * 180, 940 + k % 2 * 30), (140 + k * 180, 940 + k % 2 * 30)], fill=(255, 200, 160), width=4)
        berg(d, [(560, 905), (650, 770), (760, 800), (840, 905)], (250, 240, 245), (230, 210, 225))
        d.rectangle([0, 1010, W, H], fill=(250, 244, 246))
        for k in range(9):
            x = k * 135 + 20; d.ellipse([x - 110, 980, x + 110, 1045], fill=(250, 244, 246))
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

@functools.lru_cache(None)
def water_tint():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([0, WATER_Y, W, H], fill=(40, 120, 200, 70))
    return lay

# ---------------------------------------------------------------- PENGUIN FACTS card strip (top device)
SY = 322
CARD_X = [240, 440, 640, 840]
def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([118, SY - 72, 962, SY + 72], 36, fill=(40, 70, 130))
    d.rounded_rectangle([128, SY - 62, 952, SY + 62], 30, fill=(225, 240, 255))
    for k, th in enumerate(THEMES):
        x = CARD_X[k]; got = all_lit or t >= fact_t(th)
        p = 1.0 if all_lit else pop_in(t, fact_t(th), 0.4)
        sc = 1.0 + (0.25 * math.sin(math.pi * min(1, (t - fact_t(th)) / 0.5)) if (not all_lit and 0 <= t - fact_t(th) < 0.5) else 0)
        cw, chh = 84 * sc, 52 * sc
        d.rounded_rectangle([x - cw, SY - chh, x + cw, SY + chh], int(20 * sc), fill=WHITE if got else (200, 220, 245), outline=TCOL[th] if got else (170, 195, 230), width=6)
        if got and p > 0:
            fact_icon(img, k, x - 26 * sc, SY - 2, 0.52 * sc, t)
            d = ImageDraw.Draw(img)
            outlined(d, (x + 38 * sc, SY + 2), str(k + 1), font(int(44 * sc), True), TCOL[th], stroke=DEEP, sw=5, anchor="mm")
        else:
            outlined(d, (x, SY + 2), "?", font(54, True), WHITE, stroke=(150, 180, 220), sw=5, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    if t >= line_t(th, 3) - 0.3: sub = "Flap your flippers! Sing along!"
    elif t >= line_t(th, 2) - 0.3: sub = SUB[th][2]
    elif t >= line_t(th, 1) - 0.3: sub = SUB[th][1]
    else: sub = SUB[th][0]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def refrain_on(t, th):
    return line_t(th, 3) - 0.15 <= t < verse_e(th)

def refrain_fx(img, t, th, x=540, y=560):
    if not refrain_on(t, th): return
    for k, st in enumerate(refrain_times(th)):
        notes_up(img, t, st, x + (k - 1.5) * 200, y + 120, 1.0, 3, k + 3)
    rt = refrain_times(th)
    sound_bubble(img, t, rt[2], "SING ALONG!", x, y, PINK, 1.1, 66)

# ---------------------------------------------------------------- lyrics
COLW = {"penguins": PIPC, "penguin": PIPC, "huddle": (150, 210, 255), "snug": (255, 170, 90), "tight": (255, 170, 90),
        "close": (255, 170, 90), "together": (255, 170, 90), "day": YEL, "night": (170, 160, 255), "turn": MINT,
        "shuffle": MINT, "long": MINT, "flap": PINK, "your": WHITE, "flippers": PIPC, "sing": PINK, "along": PINK,
        "daddy": (255, 200, 90), "holds": WHITE, "egg": (255, 235, 170), "care": PINK, "feet": ORANGE, "snuggly": (255, 170, 90),
        "there": WHITE, "crack": (255, 150, 80), "baby": (200, 205, 220), "peeps": YEL, "song": PINK, "slide": MINT,
        "tummies": WHITE, "whee": YEL, "faster": RED, "walk": (190, 200, 220), "see": WHITE, "push": ORANGE,
        "zoom": RED, "cannot": (190, 200, 220), "fly": (130, 200, 255), "high": (130, 200, 255), "swim": (90, 190, 255),
        "birds": (130, 200, 255), "flapping": PIPC, "fast": RED, "strong": ORANGE, "facts": YEL, "fun": PINK,
        "know": YEL, "wave": PIPC, "goodbye": PINK, "go": YEL, "pip": PIPC, "with": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- verse pieces
def pip_std(img, t, th, x, ground=GROUND, scale=0.66, flip=None, lift=0, joy=False, lean=0):
    on = refrain_on(t, th)
    if flip is None and on: flip = flap_flip(t, True)
    hp = hop_arc(t, refrain_times(th), 0.4, 34) if on else 0
    return draw_pip(img, t, x, ground, scale, bob_amp=10, flip_override=flip, lift=lift + hp, joy=joy or (on and t >= refrain_times(th)[2]), lean=lean)

# verse 1: a huddle of penguins in a snowy wind; they squeeze close, it gets night, they shuffle round taking turns
HUD_X, HUD_Y = 660, 1120
def scene_huddle(img, t):
    th = "huddle"
    hd = wt1(th, 0, "huddle"); tg = wt1(th, 0, "tight"); cl = wt1(th, 1, "close")
    dy = wt1(th, 1, "day"); nt = wt1(th, 1, "night"); tu = wt1(th, 2, "turn"); lg = we1(th, 2, "long")
    nq = smooth(prog(t, nt - 0.2, 0.6))
    if nq > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rectangle([0, 0, W, 1085], fill=(25, 30, 80, int(150 * nq)))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        if nq > 0.3:
            stars_field(d, 20, (40, 440, 1040, 760), 6, 3)
            d.ellipse([860, 470, 960, 570], fill=(255, 250, 220)); d.ellipse([890, 460, 975, 548], fill=blend((140, 165, 205), (60, 70, 120), nq))
    if dy <= t < nt - 0.1 or t < nt - 0.1 and t >= dy - 0.1:
        d = ImageDraw.Draw(img); sun(d, 920, 520, 45 * pop_in(t, dy - 0.1, 0.3), (255, 214, 80))
    snowfall(img, t, 0.9, 2)
    wind_streaks(img, t, 0.8 if t < hd + 2.5 else 0.5)
    # huddle carousel
    rad = 1.0 - 0.32 * smooth(prog(t, cl - 0.1, 0.5)) - 0.12 * smooth(prog(t, hd - 0.1, 0.5))
    rot = 0.25 * (t - verse_t(th)) + 2 * math.pi / 6 * 2 * smooth(prog(t, tu - 0.1, lg - tu + 0.1))
    glow_a = smooth(prog(t, tg - 0.2, 0.5))
    if glow_a > 0:
        glow(img, HUD_X, HUD_Y - 170, 260 * (0.85 + 0.1 * math.sin(t * 4)), (255, 190, 110), int(120 * glow_a), 6)
    on = refrain_on(t, th)
    peng = []
    for k in range(6):
        a = rot + k * 2 * math.pi / 6
        x = HUD_X + 250 * rad * math.cos(a); y = HUD_Y + 70 * rad * math.sin(a)
        peng.append((y, x, k, a))
    for y, x, k, a in sorted(peng):
        s = 0.5 + 0.1 * (math.sin(a) + 1) / 2
        moving = tu - 0.1 <= t < lg + 0.1
        bob = abs(math.sin((t + k * 0.2) * 7)) * 10 if moving else 0
        tilt = 6 * math.sin((t + k * 0.3) * 7) if moving else 0
        draw_emp(img, t, x, y, s, flap_flip(t + k * 0.05, on), joy=t >= tg or on, bob=bob, tilt=tilt, phase=k * 0.7)
    burst2(img, t, tg, "WARM!", HUD_X, 620, (255, 170, 80), 0.9, 96, DEEP)
    burst2(img, t, tu, "TAKE TURNS!", HUD_X, 620, MINT, 1.2, 80, DEEP)
    if on:
        hearts_up(img, t, refrain_times(th)[0], HUD_X, 900, 1.4, 5, 2)
    pip_std(img, t, th, 175, scale=0.6, flip=60 if hd <= t < tg + 0.5 else None, joy=t >= tg)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

# verse 2: Daddy penguin keeps the egg on his feet under a snug tummy flap; it cracks and a fluffy chick peeps out
DAD_X, DAD_S = 650, 0.98
def dad_feet_y(): return GROUND + 6 * DAD_S - (480 - 462) * DAD_S
def scene_egg(img, t):
    th = "egg"
    eg = wt1(th, 0, "egg"); ca = wt1(th, 0, "care"); ft = wt1(th, 1, "feet"); sn = wt1(th, 1, "snuggly")
    cr = wt1(th, 2, "crack"); bb = wt1(th, 2, "baby"); pp = wt1(th, 2, "peeps")
    on = refrain_on(t, th)
    snowfall(img, t, 0.4, 5)
    bob = abs(math.sin(t * math.pi / (2 * E))) * 6
    draw_emp(img, t, DAD_X, GROUND, DAD_S, flap_flip(t, on) if on else 0, joy=t >= ca, mouth=pp <= t < pp + 0.5, bob=0)
    d = ImageDraw.Draw(img)
    fy = dad_feet_y()
    hatched = t >= bb
    # egg on the feet
    eq = pop_in(t, eg - 0.15, 0.35) if t < eg + 0.5 else 1.0
    wob = 0
    if cr - 0.6 <= t < bb: wob = 10 * math.sin((t - cr + 0.6) * 22)
    if not hatched:
        if t >= eg - 0.15:
            ew, eh = 92 * DAD_S * min(1.1, eq), 116 * DAD_S * min(1.1, eq)
            lay = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
            egg_shape(ImageDraw.Draw(lay), 110, 200, ew, eh, crack=prog(t, cr, 0.25) if t >= cr else 0)
            put(img, lay, DAD_X, fy - 100 + 10, wob)
    else:
        d = ImageDraw.Draw(img)
        # shell halves on the feet
        d.chord([DAD_X - 50, fy - 60, DAD_X + 50, fy + 10], 0, 180, fill=(255, 250, 236), outline=(225, 210, 185), width=3)
        d.polygon([(DAD_X - 50, fy - 26), (DAD_X - 30, fy - 44), (DAD_X - 10, fy - 28), (DAD_X + 10, fy - 44), (DAD_X + 30, fy - 28), (DAD_X + 50, fy - 26)], fill=(255, 250, 236))
    # brood flap (tummy fold) lowers over the egg from "snuggly"
    fq = smooth(prog(t, sn - 0.2, 0.5)) * (1 - 0.6 * smooth(prog(t, cr, 0.3)))
    if fq > 0:
        d = ImageDraw.Draw(img)
        top = fy - 190 * DAD_S; bot = top + (100 + 50 * fq) * DAD_S
        d.ellipse([DAD_X - 66 * DAD_S, top, DAD_X + 66 * DAD_S, bot], fill=(250, 250, 255))
        d.arc([DAD_X - 66 * DAD_S, top, DAD_X + 66 * DAD_S, bot], 10, 170, fill=(200, 205, 225), width=5)
    # chick pops up out of the shell
    if hatched:
        cq = ease_back(min(1, (t - bb) / 0.45))
        chop = hop_arc(t, [pp] + (refrain_times(th) if on else []), 0.4, 30)
        draw_pchick(img, t, DAD_X, fy - 40 + (1 - cq) * 60, 0.72 * max(0.2, cq), flap_flip(t, on or pp <= t < pp + 0.7, True),
                    joy=t >= pp + 0.7 or on, mouth=pp <= t < pp + 0.7, bob=chop, no_shadow=True)
    if eg <= t < ca + 0.6:
        ring_hl(img, t, eg, ca + 0.6, DAD_X, fy - 60, 95, YEL)
    hearts_up(img, t, ca, DAD_X, fy - 120, 1.3, 5, 4)
    if ft - 0.1 <= t < sn + 0.3:
        d = ImageDraw.Draw(img)
        ay = fy - 10 + 8 * math.sin(t * 12)
        for side in (-1, 1):
            ax = DAD_X + side * 190
            d.polygon([(ax - side * 40, ay - 26), (ax - side * 40, ay + 26), (ax - side * 90, ay)], fill=ORANGE)
            d.rectangle([min(ax - side * 40, ax + side * 20), ay - 10, max(ax - side * 40, ax + side * 20), ay + 10], fill=ORANGE)
        burst2(img, t, ft, "ON HIS FEET!", DAD_X, 620, ORANGE, 1.1, 76, DEEP)
    burst2(img, t, sn, "SNUG!", DAD_X, 620, (255, 170, 90), 0.9, 96, DEEP)
    burst2(img, t, cr, "CRACK!", DAD_X + 150, 700, (255, 150, 80), 0.7, 100, DEEP)
    sound_bubble(img, t, pp, "PEEP! PEEP!", DAD_X - 40, 640, YEL, 1.1, 64)
    notes_up(img, t, pp, DAD_X, fy - 160, 1.2, 4, 3)
    hearts_up(img, t, bb + 0.2, 220, 860, 1.3, 4, 8)
    pip_std(img, t, th, 200, scale=0.62, joy=t >= bb, flip=120 if bb <= t < pp + 0.8 else None, lean=6 if t < bb else 0)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

# verse 3: belly-slide! Pip toboggans across the shiny ice lane; a race WALK vs SLIDE; push with feet and zoom
SLANE, WLANE = 1205, 975
def scene_slide(img, t):
    th = "slide"
    l0 = line_t(th, 0) - 0.2; wh = wt1(th, 0, "whee")
    l1 = line_t(th, 1) - 0.1; se = we1(th, 1, "see")
    l2 = line_t(th, 2) - 0.1; zm = wt1(th, 2, "zoom"); l2e = line_e(th, 2)
    pu = wt1(th, 2, "push"); fe = wt1(th, 2, "feet")
    on = refrain_on(t, th)
    d = ImageDraw.Draw(img)
    outlined(d, (100, 945), "WALK", font(40, True), (150, 160, 190), stroke=WHITE, sw=5, anchor="mm")
    outlined(d, (100, 1135), "SLIDE", font(40, True), (60, 150, 220), stroke=WHITE, sw=5, anchor="mm")
    # walker (grown-up penguin) in the upper lane during the race (line 2), slow waddle
    if l1 - 0.3 <= t < line_t(th, 3) - 0.2:
        wq = prog(t, l1, (se - l1) + 0.4)
        wx = 220 + 300 * wq
        draw_emp(img, t, wx, WLANE, 0.42, 0, joy=False, bob=abs(math.sin(t * 6)) * 8, tilt=7 * math.sin(t * 6))
    # Pip's path
    sx, sliding = None, False
    if t < l0:
        draw_pip(img, t, 230, SLANE + 20, 0.56, bob_amp=10)
    elif t < wh + 0.6:                      # slide 1: across the lane
        q = smooth(prog(t, l0, wh + 0.6 - l0)); sx = -120 + 1300 * q; sliding = True
    elif t < l1:
        pass
    elif t < se + 0.3:                      # race: fast slide to the flag
        q = smooth(prog(t, l1, se + 0.3 - l1)) ; sx = 150 + 790 * min(1, q * 1.35); sliding = True
    elif t < l2:
        sx = 940; sliding = True
    elif t < l2e + 0.2:                     # slide 3: push with feet, zoom along (right to left? no: from left again)
        q = prog(t, l2, l2e + 0.2 - l2); sx = -120 + 1300 * smooth(q); sliding = True
    if sliding and sx is not None:
        moving = not (se + 0.3 <= t < l2)
        cy = SLANE - 64
        pip_lying(img, sx, cy, 0.5, -96, -15, joy=True, mouth=(wh <= t < wh + 0.5) or (zm <= t < zm + 0.5))
        if moving:
            speed_lines(img, sx - 150, cy, 160, 4, (255, 255, 255), 210, -1, 70)
            for st in (l0 + 0.1, l1, pu, fe, l2):
                snow_spray(img, t, st, sx - 120, cy + 30, 0.5, 8, int(st * 10), -1)
    if t >= l2e + 0.2 or (l1 > t >= wh + 0.6):
        # standing Pip (between slides / refrain)
        x = 540 if t >= l2e + 0.2 else 230
        pip_std(img, t, th, x, ground=SLANE + 20, scale=0.56, joy=True)
    if on:
        draw_emp(img, t, 800, WLANE + 160, 0.46, flap_flip(t + 0.1, True), joy=True, bob=hop_arc(t, refrain_times(th), 0.4, 26))
    burst2(img, t, wh, "WHEE!", 540, 760, YEL, 0.9, 120, DEEP)
    burst2(img, t, wt1(th, 1, "faster"), "FASTER!", 640, 780, RED, 1.0, 104, DEEP)
    if se - 0.2 <= t < l2:
        sound_bubble(img, t, se - 0.2, "SLIDE WINS!", 760, 700, MINT, l2 - se + 0.2, 60)
    burst2(img, t, pu, "PUSH!", 300, 820, ORANGE, 0.6, 90, DEEP)
    burst2(img, t, zm, "ZOOM!", 700, 820, RED, 0.8, 110, DEEP)
    refrain_fx(img, t, th, 540, 600)
    draw_label(img, t, th)

# verse 4: can't fly in the sky — but they "fly" underwater: dive, swim, zoom past fish, porpoise leaps
FLOE_X = 190
def pip_swim_pos(t, th):
    dv = dive_t(); l1e = line_e(th, 1); l2 = line_t(th, 2) - 0.1; l2e = line_e(th, 2) + 0.2
    if t < dv + 0.45:
        q = prog(t, dv, 0.45)
        x = FLOE_X + 260 * q; y = (WATER_Y - 30 - 60) - 260 * math.sin(math.pi * q * 0.5) * (1 - q) + q * (WATER_Y + 120 - (WATER_Y - 90))
        return x, y, -90 * q - 20 * math.sin(math.pi * q), False
    if t < l1e + 0.3:
        q = prog(t, dv + 0.45, l1e + 0.3 - dv - 0.45)
        x = 450 + 520 * q; y = WATER_Y + 170 + 60 * math.sin(q * 2 * math.pi * 1.5)
        return x, y, -90 + 18 * math.cos(q * 2 * math.pi * 1.5), False
    if t < l2:
        return None
    if t < l2e:
        q = smooth(prog(t, l2, l2e - l2))
        x = -120 + 1320 * q; y = WATER_Y + 330 + 25 * math.sin(q * 10)
        return x, y, -90, True
    return None

def scene_swim(img, t):
    th = "swim"
    fl = wt1(th, 0, "fly"); hi = wt1(th, 0, "high"); dv = dive_t(); sw = wt1(th, 1, "swim"); bd = wt1(th, 1, "birds")
    fa = wt1(th, 2, "fast"); stg = wt1(th, 2, "strong")
    on = refrain_on(t, th)
    d = ImageDraw.Draw(img)
    for k in range(3):
        gx = (180 + k * 260 + 120 * (t - verse_t(th))) % 1300 - 100
        gull(d, gx, 470 + 40 * k + 10 * math.sin(t * 2 + k), 0.9 + 0.15 * (k % 2), t, k)
    # fish school (scatters when Pip zooms past)
    sc_q = smooth(prog(t, fa - 0.3, 0.6))
    for k in range(7):
        fx = 620 + 60 * (k % 4) + 20 * math.sin(t * 2 + k)
        fy = 1000 + 45 * (k // 4) + 10 * math.sin(t * 3 + k)
        fx += sc_q * (k - 3) * 70; fy -= sc_q * (60 + 25 * (k % 3))
        fish(d, fx, fy, 0.8, [(255, 160, 60), (255, 120, 150), (255, 210, 80)][k % 3], 1)
    pos = pip_swim_pos(t, th)
    leaps = leap_times()
    if t < dv:
        hop = hop_arc(t, [fl, hi], 0.45, 40)
        draw_pip(img, t, FLOE_X, WATER_Y - 30, 0.55, bob_amp=8, flip_override=flap_flip(t, fl - 0.1 <= t < hi + 0.6, True), lift=hop, joy=t >= hi + 0.4)
        if fl <= t:
            sound_bubble(img, t, hi + 0.15, "?", FLOE_X + 140, 560, PIPC, dv - hi, 70)
    elif pos is not None:
        x, y, ang, fast = pos
        fl_ = flap_flip(t, True, True)
        pip_lying(img, x, y, 0.5, ang, fl_, joy=True, mouth=False)
        if t > dv + 0.45:
            if fast: speed_lines(img, x - 150, y, 170, 4, (220, 245, 255), 190, -1, 70)
            bubbles_up(img, t, max(sw, dv + 0.45) + 0.2 * int((t - dv) / 0.4), x - 110, y, 0.8, 4, int(t * 2.5))
    elif t >= line_e(th, 2) + 0.2:
        # refrain: porpoise leaps out of the water
        lx = [520, 820]
        drawn = False
        for k, st in enumerate(leaps):
            if st <= t < st + LEAP_D:
                q = (t - st) / LEAP_D
                x = lx[k] - 150 + 300 * q; y = WATER_Y + 60 - 250 * math.sin(math.pi * q)
                pip_lying(img, x, y, 0.5, -45 - 90 * q, flap_flip(t, True, True), joy=True, mouth=True)
                drawn = True
        if not drawn:
            k = 0 if t < leaps[0] + LEAP_D else 1
            x = lx[k] + 150 if t >= leaps[0] else lx[0] - 150
            pip_lying(img, x, WATER_Y + 150, 0.5, -150, flap_flip(t, True, True), joy=True)
    if dv <= t < dv + 0.75: splash_fx(img, t, dv + 0.3, FLOE_X + 260, WATER_Y, 0.7)
    for k, st in enumerate(leaps):
        splash_fx(img, t, st, [520, 820][k] - 150, WATER_Y, 0.6, 0.8)
        splash_fx(img, t, st + LEAP_D, [520, 820][k] + 150, WATER_Y, 0.6, 0.8)
    img.alpha_composite(water_tint())
    sound_bubble(img, t, sw, "SWIM!", 760, 640, (60, 160, 240), 1.0, 70)
    burst2(img, t, bd, "LIKE A BIRD!", 600, 560, PIPC, 1.0, 76, DEEP)
    burst2(img, t, fa, "ZOOM!", 760, 860, RED, 0.8, 110, DEEP)
    burst2(img, t, stg, "STRONG!", 600, 860, ORANGE, 0.9, 96, DEEP)
    if on:
        draw_emp(img, t, 860, WATER_Y - 2, 0.38, flap_flip(t + 0.1, True), joy=True, bob=hop_arc(t, refrain_times(th), 0.4, 24))
    refrain_fx(img, t, th, 600, 560)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [250, 430, 650, 830]
def scene_intro(img, t):
    snowfall(img, t, 0.4, 1)
    beat, ph = beat_info(t)
    # hook: Pip belly-slides in from the left (WHEE!) and pops upright
    stand = 1.05
    if t < stand:
        q = smooth(prog(t, 0.0, 0.95))
        x = -150 + 750 * q
        pip_lying(img, x, 1170, 0.8, -96, -15, joy=True, mouth=t < 0.6)
        speed_lines(img, x - 220, 1170, 200, 4, (255, 255, 255), 220, -1, 90)
        snow_spray(img, t, 0.0, x - 170, 1220, 0.9, 12, 3, -1)
        burst2(img, t, 0.15, "WHEE!", 640, 760, YEL, 0.9, 120, DEEP)
    else:
        jump = 70 * pulse(t, [TITLE_T[3]], 0.5) + 50 * pulse(t, [stand], 0.4)
        draw_pip(img, t, 600, 1225, 0.85, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3], lift=jump)
    d = ImageDraw.Draw(img)
    if t >= 0.75:
        tq = t - 0.75
        sc = 0.5 + 0.5 * ease_back(min(1, tq / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 140), "PENGUIN", fit_font(d, "PENGUIN", int(150 * sc), 1000), (150, 215, 255), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 285), "FACTS!", fit_font(d, "FACTS!", int(160 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 405), "with PIP!", fit_font(d, "with PIP!", int(76 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k in range(4):
        st = TITLE_T[0] + 0.25 + k * 0.32
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        hop = hop_arc(t, [st], 0.35, 30)
        dd = ImageDraw.Draw(img)
        x, y = ICON_X[k], 590 - hop
        r = 78 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        fact_icon(img, k, x, y, 0.85 * min(1.15, p), t)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    waving = t >= oh["wave"]
    hb = 26 * pulse(t, [oh["facts"], oh["fun"], oh["know"], oh["wave"], oh["go"]], 0.45)
    snowfall(img, t, 0.4, 3)
    draw_emp(img, t, 690, 1160, 0.5, flap_flip(t + 0.1, waving), joy=True, bob=hb * 0.5, phase=1)
    draw_emp(img, t, 880, 1190, 0.62, flap_flip(t + 0.2, waving), joy=True, bob=hb * 0.6, phase=2)
    draw_pchick(img, t, 990, 1240, 0.5, flap_flip(t, waving, True), joy=True, bob=hb * 0.7)
    draw_pip(img, t, 360, 1232, 0.74, flip_override=(flap_flip(t, True) if waving else (120 if t >= oh["fun"] else 60)), joy=t >= oh["fun"], lift=hb)
    for k in range(4):
        st = 18 * BAR + 0.1 + k * 0.25
        p = pop_in(t, st, 0.4)
        if p <= 0 or t >= end_t: continue
        x, y = 200 + k * 227, 560 - hop_arc(t, [st, oh["facts"] + k * 0.1], 0.35, 24)
        dd = ImageDraw.Draw(img); r = 72 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        fact_icon(img, k, x, y, 0.78 * min(1.15, p), t)
        outlined(dd, (x, y + r + 26), FACT[THEMES[k]], font(40, True), TCOL[THEMES[k]], stroke=DEEP, sw=5, anchor="mm")
    twinkles(img, t, oh["fun"], (100, 480, 980, 760), 14, 1.6, 9)
    hearts_up(img, t, oh["goodbye"], 360, 920, 1.5, 6, 5)
    confetti(img, t, oh["go"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "4 PENGUIN FACTS!", fit_font(d, "4 PENGUIN FACTS!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "Huddle, egg, slide, swim!", fit_font(d, "Huddle, egg, slide, swim!", 52, 900), WHITE, stroke=DEEP, sw=7, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"huddle": scene_huddle, "egg": scene_egg, "slide": scene_slide, "swim": scene_swim}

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
