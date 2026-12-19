"""Sing with Pip #66 — "Shadow Show! Guess with Pip!" — original GUESS-THE-ANIMAL song: a cosy Christmas-week
bedtime shadow game. Pip clicks on a torch and a big round spot of light appears on the bedroom wall; an animal's
SHADOW slides into the light, two clue lines (shape + what it does) animate the shadow, and on line 4 the shadow
fills in with colour and the animal is revealed.
Refrain line 1 every verse: "Shadow, shadow, on the wall!" (torch CLICK, spot glows, shadow slides in).
V1 REINDEER (branchy antlers ringed, big + tall arrow, pulls a little sleigh through falling snow, sleigh bells),
V2 SQUIRREL (bushy tail swishes, small ears ringed, hides an acorn in a little snow hole beneath a tree shadow),
V3 KANGAROO (hop, hop, hop with BOING!s and never falls, the baby peeks out of the pouch: PEEK-A-BOO!),
V4 TURTLE (crawls s-l-o-w-l-y, hides inside its shell, head + little feet pop back out on the reveal).
NEW SHADOW SHOW strip (4 "?" slots fill with the revealed animals) + top label SHADOW N -> IT'S A ...!
Original rhyme, original tune (D minor -> D major reveal, 72 BPM "tiptoe mystery pizzicato": plucked pizzicato
strings tiptoeing in eighths, bassoon bass, tremolo vibraphone pads, woodblock tiptoes, finger snaps on 2 + 4,
soft kick, toy-oboe answer licks, cymbal swell into every reveal + celesta arpeggio + vibraphone ta-da).
Verses i-VI-iv/V7-I (Dm-Bb-Gm/A7-D, the reveal bar brightens to D major), intro Bb-A7, outro Bb-A7-D.
Intro hook = torch CLICK + light spot + a mystery antler shadow wiggles in the first second, hook text
"Whose shadow is this?".
NEW kit: night bedroom (star wallpaper, window with snowy rooftops, fairy-light string, bed corner, rug), torch +
light beam + glowing spot, 4 original animals in silhouette AND colour (reindeer, squirrel, kangaroo + joey,
turtle), sleigh, acorn, snow hole, tree shadow, SHADOW SHOW strip.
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
PURP = (160, 90, 220)
NIGHT = (24, 30, 78)
SIL = (34, 26, 52)
BROWN = (150, 96, 58)
THEMES = ["reindeer", "squirrel", "kangaroo", "turtle"]
ANAME = {"reindeer": "REINDEER", "squirrel": "SQUIRREL", "kangaroo": "KANGAROO", "turtle": "TURTLE"}
TCOL = {"reindeer": (215, 150, 90), "squirrel": ORANGE, "kangaroo": PINK, "turtle": LEAF}
SUB = {"reindeer": ["Whose shadow is this?", "Look at those antlers!", "Who pulls a sleigh?", "It's a REINDEER!"],
       "squirrel": ["Whose shadow is this?", "A bushy, bushy tail!", "Where did the nut go?", "It's a SQUIRREL!"],
       "kangaroo": ["Whose shadow is this?", "Hop, hop, hop!", "Who is in the pouch?", "It's a KANGAROO!"],
       "turtle": ["Whose shadow is this?", "Slowly... slowly...", "Hiding in its shell!", "It's a TURTLE!"]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (D minor -> D major; line chords Dm | Bb | Gm/A7 | D)
M1 = ["A4", "F4", "A4", "F4", "D5", "C5", "A4"]
M2 = ["D5", "D5", "A#4", "F4", "G4", "A4", "A#4"]
M3 = ["G4", "A#4", "D5", "A#4", "C#5", "E5", "A4"]
M4 = ["D5", "F#5", "D5", "F#5", "A5", "F#5", "D5"]
MO1 = ["F4", "A#4", "D5", "A#4", "F5", "D5", "A#4"]
MO2 = ["A4", "C#5", "E5", "G5", "F#5", "E5", "D5"]
VERSES = [
    ("reindeer", ["Shad-ow, shad-ow, on the wall!", "Branch-y ant-lers, big and tall,", "Pulls a sleigh through Christ-mas snow,", "Rein-deer! Rein-deer! Off we go!"]),
    ("squirrel", ["Shad-ow, shad-ow, on the wall!", "Bush-y tail and ears so small,", "Hides its nuts be-neath a tree,", "Squir-rel! Squir-rel! Look and see!"]),
    ("kangaroo", ["Shad-ow, shad-ow, on the wall!", "Hop, hop, hop and nev-er fall,", "Ba-by peeks out, peek~a~boo!", "Kan-ga-roo! Hel-lo to you!"]),
    ("turtle", ["Shad-ow, shad-ow, on the wall!", "Slow-ly, slow-ly, it can crawl,", "Hides in-side its shell so neat,", "Tur-tle! Tur-tle! Lit-tle feet!"]),
]
OUTRO = ["Rein-deer, squir-rel, kan-ga-roo,", "Tur-tle too! We guessed, did you?"]
TITLE_WORDS = ["Shadow", "Show!", "Guess", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("reindeer", 2, 6), ("squirrel", 6, 10), ("kangaroo", 10, 14), ("turtle", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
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
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- story events
def fill_t(th): return line_t(th, 3)            # reveal = first word of line 4
def torch_t(th): return verse_t(th) + 0.05
def enter_t(th): return wt1(th, 0, "shadow", 1)
def hop_times(): return [wt1("kangaroo", 1, "hop", k) for k in range(3)]
def peek_times(): return [wt1("kangaroo", 2, "peeks"), wt1("kangaroo", 2, "peekaboo")]

def sfx_events():
    ev = []
    for k, th in enumerate(THEMES):
        ev.append((torch_t(th), ("click", k)))
        ev.append((enter_t(th) - 0.1, ("whoosh", k)))
        ev.append((fill_t(th), ("reveal", k)))
    ev.append((wt1("reindeer", 1, "antlers"), ("ping", 0)))
    ev.append((wt1("reindeer", 1, "tall"), ("rise", 0)))
    a = wt1("reindeer", 2, "sleigh")
    for k in range(6): ev.append((a + k * 0.22, ("jingle", k)))
    ev.append((wt1("squirrel", 1, "tail"), ("swish", 0)))
    ev.append((wt1("squirrel", 1, "small"), ("ping", 1)))
    ev.append((wt1("squirrel", 2, "nuts"), ("plink", 0)))
    ev.append((wt1("squirrel", 2, "tree"), ("dig", 0)))
    for k, st in enumerate(hop_times()): ev.append((st, ("boing", k)))
    for k, st in enumerate(peek_times()): ev.append((st, ("pop", k)))
    a = line_t("turtle", 1)
    for k in range(6): ev.append((a + k * (line_e("turtle", 1) - a) / 6, ("plod", k)))
    ev.append((wt1("turtle", 2, "hides"), ("tok", 0)))
    ev.append((wt1("turtle", 3, "feet"), ("pop", 2)))
    for k, w in enumerate(("reindeer", "squirrel", "kangaroo")): ev.append((wt1("outro", 0, w), ("ping", 2 + k)))
    ev.append((wt1("outro", 1, "turtle"), ("ping", 5)))
    ev.append((wt1("outro", 1, "you"), ("tada", 0)))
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
    def pizz(m, d=0.5):        # Karplus-Strong plucked string (pizzicato)
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(int(m)).uniform(-1, 1, L)
        y = np.zeros(nn)
        for i in range(nn):
            y[i] = buf[i % L]
            buf[i % L] = 0.5 * (buf[i % L] + buf[(i + 1) % L]) * 0.994
        t = T(d)
        return y * np.exp(-t * 5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def bassoon(m, d=0.5):     # reedy low bass: band-limited saw, soft attack
        t = T(d); f = midi_f(m)
        y = sum(np.sin(2 * np.pi * f * h * t) / h * (0.9 ** h) for h in range(1, 9))
        return y * 0.6 * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def vibe(m, d=1.6):        # vibraphone with motor tremolo
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 8)
        return y * np.exp(-t * 1.6) * (1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * t))) * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def celesta(m, d=0.6):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9)) * np.exp(-t * 4) * np.minimum(1, t / 0.001)
    @functools.lru_cache(None)
    def oboe(m, d=0.3):        # toy oboe: bright odd-ish harmonics + vibrato
        t = T(d); f = midi_f(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(a * np.sin(h * ph) for h, a in ((1, 1), (2, 0.6), (3, 0.5), (4, 0.25), (5, 0.18)))
        return y * 0.4 * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def wblock(k=0):
        t = T(0.12); f = (1250, 950)[k % 2]
        return np.sin(2 * np.pi * f * t) * np.exp(-t * 55)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 48 + 40 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def snap(k=0):
        t = T(0.09)
        return (noise_hp(0.09, 3, 40 + k) * 0.8 + np.sin(2 * np.pi * 1800 * t) * 0.4) * np.exp(-t * 70)
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def swell(d=0.7):
        t = T(d); return noise_hp(d, 2, 19) * (t / d) ** 2.2 * 0.6
    def slide(d=0.4, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def click():
        t = T(0.07); return (np.sin(2 * np.pi * 2600 * t) + noise_hp(0.07, 2, 31) * 0.7) * np.exp(-t * 100)
    def whoosh(seed=0, d=0.5):
        t = T(d); x = np.random.default_rng(300 + seed).standard_normal(len(t))
        x = np.convolve(x, np.ones(9) / 9, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    @functools.lru_cache(None)
    def jingle(k=0):
        t = T(0.35); y = 0
        for j, f in enumerate((3900, 5200, 6100)):
            y = y + np.sin(2 * np.pi * (f + 60 * k) * t) * np.exp(-t * (14 + 3 * j))
        return y * (1 + 0.5 * np.sin(2 * np.pi * 32 * t))
    def boing(d=0.35):
        t = T(d); f = 220 + 260 * np.sin(np.pi * t / d) + 40 * np.sin(2 * np.pi * 18 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * np.minimum(1, t / 0.01)
    @functools.lru_cache(None)
    def marimba(m, d=0.4):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 9)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["D6"], N["F#6"], N["A6"], N["D7"]]): add(celesta(m, 0.8), st + j * 0.06, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("D5", "F#5", "A5", "D6")): add(vibe(N[m], 1.4), st + j * 0.05, 0.06 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.025 * g)

    CH = {"Dm": (62, 65, 69), "Bb": (58, 62, 65), "Gm": (55, 58, 62), "A7": (57, 61, 64, 67), "D": (62, 66, 69)}
    ROOT = {"Dm": 38, "Bb": 34, "Gm": 43, "A7": 33, "D": 38}
    FIFTH = {"Dm": 45, "Bb": 41, "Gm": 38, "A7": 40, "D": 45}
    bars = [["Bb"], ["A7"]] + [["Dm"], ["Bb"], ["Gm", "A7"], ["D"]] * 4 + [["Bb"], ["A7"], ["D"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            half = BAR / len(chs)
            for ci, ch in enumerate(chs):
                c0 = t0 + ci * half; cv = CH[ch]
                # bassoon on 1 + 3 (root / fifth)
                add(bassoon(ROOT[ch], 0.55), c0, 0.22)
                if len(chs) == 1: add(bassoon(FIFTH[ch], 0.55), c0 + 2 * Q, 0.18)
                # vibraphone pad on beat 1
                for m in cv: add(vibe(m, half + 0.4), c0, 0.035)
                # pizzicato tiptoe arpeggio in eighths
                pat = [cv[0], cv[1], cv[2], cv[1] + 12 if len(cv) == 3 else cv[3], cv[2], cv[1], cv[0] + 12, cv[2]]
                for k in range(int(8 / len(chs))):
                    add(pizz(pat[k] , 0.4), c0 + k * Q / 2, 0.07 if k % 2 == 0 else 0.05)
            if b >= 2:
                add(kick(), t0, 0.12); add(kick(), t0 + 2 * Q, 0.08)
                add(snap(0), t0 + Q, 0.12); add(snap(1), t0 + 3 * Q, 0.12)
                if role != 3:
                    for k in range(4): add(wblock(k), t0 + k * Q + Q / 2, 0.035)
                else:
                    for k in range(8): add(noise_hp(0.08, 2, 70 + k) * np.exp(-T(0.08) * 30), t0 + k * Q / 2, 0.03)  # tambourine
                if role == 2: add(swell(0.8), t0 + BAR - 0.8, 0.05)
            # toy-oboe answer licks after lines 1 and 3 + the outro's first line
            if role in (0, 2) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12]
                for j, m in enumerate(lick): add(oboe(m, 0.18 if j < 2 else 0.35), t0 + 3 * Q + j * Q / 3, 0.05)
        else:
            for j, m in enumerate((38, 50, 54, 57, 62, 66)): add(vibe(m, 2.4), t0 + j * 0.05, 0.08)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.03)
    # intro hook: torch click + vibraphone shimmer + bassoon tiptoe
    add(click(), 0.12, 0.5); add(swell(0.4), 0.0, 0.03)
    for j, m in enumerate(("D5", "F5", "A5", "D6")): add(vibe(N[m], 1.2), 0.18 + j * 0.07, 0.05)
    add(bassoon(N["D2"], 0.3), 0.55, 0.25); add(bassoon(N["A2"], 0.3), 0.8, 0.22)
    for k in range(5):
        add(celesta(N["D6"] + [0, 3, 7, 10, 12][k], 0.6), TITLE_T[k] + 0.03, 0.05)
    for st, (kind, arg) in sfx_events():
        if kind == "click": add(click(), st, 0.45)
        elif kind == "whoosh": add(whoosh(arg), st, 0.06)
        elif kind == "reveal":
            add(slide(0.3, 600, 1500), st - 0.25, 0.03); tada(st)
            for j, m in enumerate(("D6", "F#6", "A6", "D7", "F#7")): add(celesta(N[m], 0.5), st + 0.3 + j * 0.07, 0.03)
        elif kind == "ping": add(celesta(N["A6"] + [0, 2, 4, 5, 7, 9][arg % 6], 0.6), st, 0.06)
        elif kind == "rise": add(slide(0.4, 400, 1200), st, 0.03)
        elif kind == "jingle": add(jingle(arg), st, 0.035)
        elif kind == "swish": add(whoosh(9, 0.35), st, 0.07)
        elif kind == "plink": add(glock(N["A5"], 0.5), st, 0.08)
        elif kind == "dig":
            for k in range(3): add(snap(5 + k), st + k * 0.12, 0.08)
        elif kind == "boing": add(boing(), st, 0.06)
        elif kind == "pop": add(slide(0.2, 500, 1100), st, 0.04)
        elif kind == "plod": add(marimba(N["D3"] + [0, 3][arg % 2], 0.4), st, 0.08)
        elif kind == "tok": add(wblock(1), st, 0.15)
        elif kind == "tada": tada(st, 1.2)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(glock(N[m], 0.45), L["syl"][k], 0.10)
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

GROUND = 1235

# ---------------------------------------------------------------- Shadow-show kit (NEW original designs)
GROUND = 1235
SPOT = (660, 835)
SR_ = 300                       # spot radius
AS = 0.9                        # animal layer scale (520 -> 468 px)
A_BOTTOM = 1062                 # animal feet line on screen
PIP_X = 200

def eye(d, s, x, y, r=9):
    ell(d, s, (x - r, y - r * 1.15, x + r, y + r * 1.15), fill=INK)
    ell(d, s, (x - r * 0.15, y - r * 0.8, x + r * 0.55, y - r * 0.1), fill=WHITE)

def smile(d, s, x, y, w=14):
    d.arc([(x - w) * s, (y - w * 0.7) * s, (x + w) * s, (y + w * 0.7) * s], 20, 160, fill=INK, width=int(4 * s))

def _pal(kind, col):
    if not col:
        return {k: SIL for k in ("body", "belly", "dark", "light", "acc", "acc2", "joey", "plate")}
    return {"reindeer": dict(body=(160, 104, 62), belly=(206, 160, 112), dark=(86, 56, 40), light=(228, 194, 136), acc=RED, acc2=GOLD, joey=0, plate=0),
            "squirrel": dict(body=(205, 110, 50), belly=(252, 224, 186), dark=(150, 76, 36), light=(240, 172, 104), acc=(160, 100, 50), acc2=(110, 70, 40), joey=0, plate=0),
            "kangaroo": dict(body=(200, 138, 88), belly=(242, 206, 160), dark=(130, 84, 52), light=(255, 170, 170), acc=0, acc2=0, joey=(212, 156, 106), plate=0),
            "turtle": dict(body=(150, 205, 120), belly=(190, 200, 90), dark=(60, 130, 70), light=(110, 186, 92), acc=0, acc2=0, joey=0, plate=(84, 160, 84))}[kind]

def _reindeer(d, s, P, col, nod=0.0, step=0.0):
    n = nod
    for k, (x, sw) in enumerate(((165, 1), (205, -1), (322, 1), (357, -1))):
        dx = 9 * step * sw
        poly(d, s, [(x - 12, 330), (x + 12, 330), (x + 12 + dx, 478), (x - 12 + dx, 478)], fill=P["body"])
        ell(d, s, (x - 15 + dx, 470, x + 15 + dx, 496), fill=P["dark"])
    ell(d, s, (112, 246, 152, 284), fill=P["light"] if col else P["body"])
    ell(d, s, (130, 240, 395, 372), fill=P["body"])
    if col: ell(d, s, (185, 302, 360, 366), fill=P["belly"])
    poly(d, s, [(318, 272), (374, 258), (412, 162 + n), (372, 150 + n), (330, 232)], fill=P["body"])
    if col:
        poly(d, s, [(342, 238), (392, 226), (390, 212), (338, 224)], fill=P["acc"])
        ell(d, s, (356, 230, 378, 252), fill=P["acc2"])
    # antlers
    for base, pts in (((386, 120 + n), [(372, 70), (350, 26)]), ((420, 116 + n), [(430, 66), (452, 28)])):
        line(d, s, [base] + [(x, y + n) for x, y in pts], P["light"] if col else P["body"], 13)
    for a, b in (((374, 78), (340, 60)), ((360, 46), (374, 12)), ((428, 76), (462, 62)), ((440, 46), (428, 10))):
        line(d, s, [(a[0], a[1] + n), (b[0], b[1] + n)], P["light"] if col else P["body"], 11)
    ell(d, s, (336, 110 + n, 378, 134 + n), fill=P["body"])
    ell(d, s, (364, 112 + n, 452, 192 + n), fill=P["body"])
    ell(d, s, (414, 140 + n, 486, 190 + n), fill=P["belly"] if col else P["body"])
    ell(d, s, (470, 148 + n, 494, 170 + n), fill=P["dark"])
    if col:
        eye(d, s, 424, 142 + n, 9); smile(d, s, 452, 176 + n, 13)
        ell(d, s, (380, 158 + n, 402, 170 + n), fill=(255, 160, 150))

def _sleigh(d, s, P, col):
    # small sleigh, local coords ~ (0..200, 0..120)
    poly(d, s, [(20, 30), (170, 30), (185, 92), (30, 92)], fill=(RED if col else P["body"]))
    poly(d, s, [(10, 10), (40, 10), (48, 60), (12, 60)], fill=(RED if col else P["body"]))
    line(d, s, [(14, 112), (180, 112), (200, 96)], GOLD if col else P["body"], 9)
    for x in (50, 150): line(d, s, [(x, 92), (x, 112)], GOLD if col else P["body"], 8)
    if col:
        for k, c in enumerate((GREEN, BLUE, YEL)):
            d.rectangle([(70 + k * 32) * s, 6 * s, (96 + k * 32) * s, 30 * s], fill=c)

def _squirrel(d, s, P, col, swish=0.0, acorn=None):
    base = (330, 462)
    pts = [(330, 462), (398, 404), (432, 306), (424, 214), (386, 160), (344, 172)]
    rad = [40, 54, 62, 60, 50, 36]
    th = math.radians(swish)
    for k, ((x, y), r) in enumerate(zip(pts, rad)):
        dx, dy = x - base[0], y - base[1]
        x2 = base[0] + dx * math.cos(th) - dy * math.sin(th); y2 = base[1] + dx * math.sin(th) + dy * math.cos(th)
        ell(d, s, (x2 - r, y2 - r, x2 + r, y2 + r), fill=P["body"] if (not col or k < 4) else P["light"])
    ell(d, s, (170, 452, 262, 496), fill=P["body"])
    ell(d, s, (190, 290, 342, 482), fill=P["body"])
    if col: ell(d, s, (214, 332, 306, 470), fill=P["belly"])
    poly(d, s, [(200, 212), (212, 148), (238, 200)], fill=P["body"])
    poly(d, s, [(238, 202), (258, 150), (270, 210)], fill=P["body"])
    if col:
        poly(d, s, [(208, 204), (214, 168), (230, 200)], fill=(255, 170, 160))
    ell(d, s, (140, 190, 282, 312), fill=P["body"])
    ell(d, s, (116, 238, 184, 292), fill=P["belly"] if col else P["body"])
    ell(d, s, (112, 250, 130, 266), fill=P["acc2"] if col else P["body"])
    ell(d, s, (172, 332, 214, 366), fill=P["body"])
    if acorn:
        ax, ay, sc = acorn
        ell(d, s, (ax - 16 * sc, ay - 10 * sc, ax + 16 * sc, ay + 20 * sc), fill=(185, 120, 60) if col else P["body"])
        ell(d, s, (ax - 19 * sc, ay - 18 * sc, ax + 19 * sc, ay), fill=(120, 76, 40) if col else P["body"])
        line(d, s, [(ax, ay - 18 * sc), (ax + 4 * sc, ay - 28 * sc)], (120, 76, 40) if col else P["body"], 5 * sc)
    if col:
        eye(d, s, 182, 242, 10); smile(d, s, 150, 280, 12)

def _kangaroo(d, s, P, col, joey=0.0):
    poly(d, s, [(214, 376), (244, 436), (74, 500), (44, 490)], fill=P["body"])
    ell(d, s, (186, 330, 322, 480), fill=P["body"])
    ell(d, s, (226, 468, 384, 502), fill=P["dark"] if col else P["body"])
    if joey > 0.03:
        jx, jy = 302 + 34 * joey, 312 - 34 * joey
        for ex in (-10, 10):
            ell(d, s, (jx + ex - 8, jy - 50, jx + ex + 8, jy - 14), fill=P["joey"] if col else P["body"])
        ell(d, s, (jx - 24, jy - 24, jx + 24, jy + 22), fill=P["joey"] if col else P["body"])
        ell(d, s, (jx + 8, jy - 8, jx + 36, jy + 16), fill=P["joey"] if col else P["body"])
        if col: eye(d, s, jx + 6, jy - 6, 6)
    ell(d, s, (196, 168, 318, 424), fill=P["body"])
    if col:
        ell(d, s, (226, 220, 306, 412), fill=P["belly"])
        d.arc([240 * s, 290 * s, 330 * s, 360 * s], 0, 180, fill=P["dark"], width=int(5 * s))
    line(d, s, [(296, 236), (338, 286), (350, 282)], P["body"], 17)
    ell(d, s, (272, 18, 300, 104), fill=P["body"]); ell(d, s, (300, 12, 328, 98), fill=P["body"])
    if col:
        ell(d, s, (279, 32, 293, 92), fill=P["light"]); ell(d, s, (307, 26, 321, 86), fill=P["light"])
    ell(d, s, (262, 84, 356, 168), fill=P["body"])
    ell(d, s, (318, 108, 398, 162), fill=P["body"])
    ell(d, s, (382, 116, 402, 136), fill=P["dark"])
    if col:
        eye(d, s, 326, 116, 10); smile(d, s, 368, 150, 12)

def _turtle(d, s, P, col, ext=1.0):
    e = max(0.0, min(1.0, ext))
    for x in (172, 226, 300, 352):
        ell(d, s, (x - 24, 404, x + 24, 424 + 58 * e), fill=P["body"])
    if e > 0.05:
        poly(d, s, [(126, 404), (126 - 34 * e, 420), (128, 424)], fill=P["body"])
        hx = 360 + 70 * e
        poly(d, s, [(340, 376), (hx, 372), (hx, 420), (340, 418)], fill=P["body"])
        ell(d, s, (hx - 40, 352, hx + 40, 420), fill=P["body"])
        if col:
            eye(d, s, hx + 8, 378, 9); smile(d, s, hx + 18, 400, 11)
    d.pieslice([128 * s, 270 * s, 392 * s, 540 * s], 180, 360, fill=P["dark"] if col else P["body"])
    if col:
        for cx, cy, r in ((260, 318, 40), (190, 360, 34), (330, 360, 34), (260, 380, 26)):
            d.regular_polygon((cx * s, cy * s, r * s), 6, fill=P["plate"], outline=P["light"], width=int(4 * s))
    d.rounded_rectangle([116 * s, 398 * s, 404 * s, 424 * s], int(13 * s), fill=P["belly"] if col else P["body"])

@functools.lru_cache(maxsize=256)
def animal_layer(kind, col, a=0.0, b=None):
    """kind animal drawn in a 520x520 layer (feet at y~500), col=False -> shadow silhouette."""
    def f(d, s):
        P = _pal(kind, col)
        if kind == "reindeer": _reindeer(d, s, P, col, a, 0.0)
        elif kind == "squirrel": _squirrel(d, s, P, col, a, b)
        elif kind == "kangaroo": _kangaroo(d, s, P, col, a)
        else: _turtle(d, s, P, col, a)
    return aa_layer((520, 520), f)

@functools.lru_cache(maxsize=4)
def sleigh_layer(col):
    return aa_layer((210, 130), lambda d, s: _sleigh(d, s, _pal("reindeer", False), col))

@functools.lru_cache(None)
def spot_img(r=SR_):
    pad = 30; S2 = 2 * (r + pad)
    img = Image.new("RGBA", (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for j in range(24):
        q = j / 23; rr = r * (1 - 0.55 * q)
        c = blend((250, 212, 130), (255, 246, 205), q)
        d.ellipse([r + pad - rr, r + pad - rr, r + pad + rr, r + pad + rr], fill=c + (255,))
    return img.filter(ImageFilter.GaussianBlur(5))

@functools.lru_cache(None)
def spot_mask(r=SR_):
    pad = 30; S2 = 2 * (r + pad)
    m = Image.new("L", (S2, S2), 0)
    ImageDraw.Draw(m).ellipse([pad + 4, pad + 4, S2 - pad - 4, S2 - pad - 4], fill=255)
    return m.filter(ImageFilter.GaussianBlur(3))

def draw_spot(img, amt):
    if amt <= 0.01: return
    sp = spot_img()
    if amt < 0.999:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * amt)))
    comp(img, sp, SPOT[0] - sp.width / 2, SPOT[1] - sp.height / 2)

def beam(img, amt, tx, ty):
    if amt <= 0.01: return
    vx, vy = SPOT[0] - tx, SPOT[1] - ty; L = math.hypot(vx, vy); nx, ny = -vy / L, vx / L
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k, (wf, a) in enumerate(((1.0, 26), (0.7, 26), (0.4, 30))):
        ld.polygon([(tx - nx * 10, ty - ny * 10), (tx + nx * 10, ty + ny * 10),
                    (SPOT[0] + nx * SR_ * wf, SPOT[1] + ny * SR_ * wf), (SPOT[0] - nx * SR_ * wf, SPOT[1] - ny * SR_ * wf)],
                   fill=(255, 240, 180, int(a * amt)))
    img.alpha_composite(lay)

def torch(img, x, y, ang, on):
    """torch held at (x, y), pointing at angle ang (deg, screen), glowing head when on."""
    lay = Image.new("RGBA", (220, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 44, 140, 76], 14, fill=(60, 120, 230), outline=(30, 60, 140), width=4)
    d.polygon([(136, 40), (186, 26), (186, 94), (136, 80)], fill=(250, 200, 40), outline=(170, 120, 20))
    d.ellipse([174, 26, 198, 94], fill=(255, 250, 210) if on else (200, 200, 190))
    d.rounded_rectangle([60, 36, 84, 46], 4, fill=RED)
    r = lay.rotate(-ang, resample=Image.BICUBIC, expand=True)
    comp(img, r, x - r.width / 2, y - r.height / 2)
    hx, hy = x + 76 * math.cos(math.radians(ang)), y + 76 * math.sin(math.radians(ang))
    if on: glow(img, hx, hy, 46, (255, 240, 170), 120, 4)
    return hx, hy

def place_animal(img, lay, dx=0.0, dy=0.0, alpha=1.0, clip=True):
    """paste a 520 layer (scaled by AS) with its feet on A_BOTTOM, clipped to the spot when clip."""
    sc = lay.resize((int(520 * AS), int(520 * AS)), Image.LANCZOS)
    x0 = SPOT[0] - sc.width / 2 + dx; y0 = A_BOTTOM - sc.height + dy
    if alpha < 0.999:
        sc.putalpha(sc.getchannel("A").point(lambda v: int(v * alpha)))
    if not clip:
        comp(img, sc, x0, y0); return
    m = spot_mask(); pad = 30
    box = Image.new("RGBA", m.size, (0, 0, 0, 0))
    box.alpha_composite(sc, (int(x0 - (SPOT[0] - SR_ - pad)), int(y0 - (SPOT[1] - SR_ - pad)))) if True else None
    box.putalpha(ImageChops.multiply(box.getchannel("A"), m))
    comp(img, box, SPOT[0] - SR_ - pad, SPOT[1] - SR_ - pad)

def loc(lx, ly, dx=0.0, dy=0.0):
    """local animal coords -> screen."""
    return SPOT[0] - 260 * AS + lx * AS + dx, A_BOTTOM - 520 * AS + ly * AS + dy

def question_marks(img, t, t0, t1):
    if not (t0 <= t < t1 + 0.3): return
    a = window_amt(t, t0, t1, 0.3)
    d = ImageDraw.Draw(img)
    for k, (x, y) in enumerate(((405, 600), (935, 1010))):
        yy = y + 14 * math.sin(t * 3 + k * 2)
        f = font(int(86 * a) + 10, True)
        outlined(d, (x, yy), "?", f, [YEL, PINK, ICE][k], stroke=DEEP, sw=7, anchor="mm")

def up_arrow(img, t, t0, x, y, dur=1.0, col=YEL):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur; d = ImageDraw.Draw(img)
    yy = y - 60 * q; a = 1 - max(0, (q - 0.7) / 0.3)
    s = 1.7 * ease_back(min(1, q / 0.3))
    pts = [(x, yy - 50 * s), (x + 40 * s, yy), (x + 16 * s, yy), (x + 16 * s, yy + 50 * s), (x - 16 * s, yy + 50 * s), (x - 16 * s, yy), (x - 40 * s, yy)]
    d.polygon(pts, fill=col, outline=DEEP, width=5)

def snow_in_spot(img, t, amt, seed=3):
    if amt <= 0: return
    lay = Image.new("RGBA", (2 * SR_, 2 * SR_), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(int(40 * amt)):
        x0 = rng.uniform(0, 2 * SR_); sp = rng.uniform(50, 100); r = rng.uniform(4, 8)
        y = (rng.uniform(0, 1) * 2 * SR_ + sp * t) % (2 * SR_); x = x0 + 14 * math.sin(t + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 230))
    m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse([6, 6, 2 * SR_ - 6, 2 * SR_ - 6], fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m))
    comp(img, lay, SPOT[0] - SR_, SPOT[1] - SR_)

# ---------------------------------------------------------------- backgrounds
_BG = {}
WALLC = {"intro": ((48, 50, 120), (70, 64, 140)), "reindeer": ((46, 54, 124), (66, 70, 150)),
         "squirrel": ((30, 88, 106), (44, 110, 128)), "kangaroo": ((86, 50, 116), (110, 66, 140)),
         "turtle": ((36, 76, 96), (52, 100, 118)), "outro": ((255, 226, 180), (250, 204, 160))}
def bg_img(key):
    if key in _BG: return _BG[key]
    top, bot = WALLC[key]
    img = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(img)
    night = key != "outro"
    # star wallpaper
    pat = lighter(top, 22) if night else darker(top, 14)
    for j, y in enumerate(range(440, 1150, 96)):
        for x in range(30 + (j % 2) * 60, W, 120):
            sparkle4(d, x, y, 11, pat)
    # window (top left) with snowy rooftops
    x0, y0, x1, y1 = 50, 470, 300, 700
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], 16, fill=(240, 236, 228))
    sky = vgrad((22, 28, 80), (60, 56, 130), x1 - x0, y1 - y0) if night else vgrad((150, 205, 255), (215, 238, 255), x1 - x0, y1 - y0)
    img.paste(sky, (x0, y0)); d = ImageDraw.Draw(img)
    if night:
        stars_field(d, 16, (x0 + 8, y0 + 8, x1 - 8, y0 + 120), 4, 3)
        d.ellipse([x1 - 80, y0 + 24, x1 - 34, y0 + 70], fill=(255, 248, 210)); d.ellipse([x1 - 66, y0 + 18, x1 - 24, y0 + 60], fill=sky.getpixel((200, 30)))
    else:
        sun(d, x1 - 60, y0 + 50, 24)
    for k, (rx, rw, rh) in enumerate(((x0, 110, 70), (x0 + 120, 130, 90))):
        d.rectangle([rx, y1 - rh + 30, rx + rw, y1], fill=(90, 70, 110) if night else (200, 120, 100))
        d.polygon([(rx - 6, y1 - rh + 34), (rx + rw / 2, y1 - rh - 6), (rx + rw + 6, y1 - rh + 34)], fill=SNOW)
        d.rectangle([rx + 30, y1 - rh + 50, rx + 54, y1 - rh + 74], fill=(255, 220, 120))
    d.rectangle([x0 + (x1 - x0) / 2 - 5, y0, x0 + (x1 - x0) / 2 + 5, y1], fill=(240, 236, 228))
    d.rectangle([x0, y0 + (y1 - y0) / 2 - 5, x1, y0 + (y1 - y0) / 2 + 5], fill=(240, 236, 228))
    # curtains
    for cx0, cx1 in ((x0 - 34, x0 + 10), (x1 - 10, x1 + 34)):
        d.rounded_rectangle([cx0, y0 - 30, cx1, y1 + 40], 14, fill=(220, 80, 90))
    d.rectangle([x0 - 50, y0 - 40, x1 + 50, y0 - 26], fill=(150, 100, 60))
    # floor + rug
    d.rectangle([0, 1150, W, H], fill=(150, 104, 70) if night else (196, 140, 92))
    for y in range(1150, H, 70): d.line([(0, y), (W, y)], fill=(132, 90, 60) if night else (176, 122, 78), width=3)
    d.rectangle([0, 1140, W, 1158], fill=(230, 220, 205) if not night else (120, 112, 140))
    d.ellipse([20, 1190, 520, 1300], fill=(80, 150, 200) if night else (240, 120, 140))
    d.ellipse([60, 1206, 480, 1284], fill=(110, 180, 225) if night else (255, 160, 175))
    if not night:
        # lamp on the right
        d.rectangle([960, 900, 976, 1140], fill=(120, 90, 70))
        d.polygon([(905, 900), (1030, 900), (1000, 820), (935, 820)], fill=(255, 220, 120))
        d.ellipse([930, 1130, 1006, 1150], fill=(120, 90, 70))
    _BG[key] = img
    return img

FAIRY = [(k * 64 + 20, 430 + 22 * math.sin(math.pi * ((k * 64) % 320) / 320)) for k in range(18)]
def fairy_lights(img, t):
    d = ImageDraw.Draw(img)
    d.line(FAIRY, fill=(40, 70, 50), width=4)
    cols = [RED, YEL, GREEN, PIPC, PINK]
    for k, (x, y) in enumerate(FAIRY):
        on = 0.55 + 0.45 * math.sin(t * 3 + k * 1.3)
        c = blend(darker(cols[k % 5], 60), cols[k % 5], on)
        d.ellipse([x - 9, y + 2, x + 9, y + 24], fill=c)

# ---------------------------------------------------------------- SHADOW SHOW strip
STRIP_Y = 330
SLOT_X = [300, 460, 620, 780]

@functools.lru_cache(None)
def icon(th, size):
    lay = animal_layer(th, True, 1.0 if th == "turtle" else (1.0 if th == "kangaroo" else 0.0))
    bb = lay.getbbox(); cr = lay.crop(bb)
    k = size / max(cr.width, cr.height)
    return cr.resize((max(1, int(cr.width * k)), max(1, int(cr.height * k))), Image.LANCZOS)

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(236, 232, 255))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, th in enumerate(THEMES):
        x = SLOT_X[k]
        if focus == th:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=TCOL[th])
        ft = fill_t(th)
        filled = t >= ft
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE if filled else (70, 64, 110), outline=(200, 190, 240), width=4)
        if filled:
            p = min(1.0, pop_in(t, ft, 0.4))
            if p > 0.05:
                ic = icon(th, 84)
                if p < 0.999:
                    ic = ic.resize((max(1, int(ic.width * p)), max(1, int(ic.height * p))), Image.LANCZOS)
                comp(img, ic, x - ic.width / 2, STRIP_Y - ic.height / 2)
                d = ImageDraw.Draw(img)
                d.ellipse([x + 26, STRIP_Y + 8, x + 62, STRIP_Y + 44], fill=GREEN, outline=WHITE, width=3)
                d.line([(x + 35, STRIP_Y + 26), (x + 42, STRIP_Y + 34), (x + 54, STRIP_Y + 18)], fill=WHITE, width=5)
        else:
            outlined(d, (x, STRIP_Y + 2), "?", font(64, True), (200, 190, 240), stroke=(50, 44, 90), sw=4, anchor="mm")

def role_at(th, t):
    r = -1
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

SUB4 = {"reindeer": "Off we go!", "squirrel": "Look and see!", "kangaroo": "Hello to you!", "turtle": "Little feet!"}
def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    k = THEMES.index(th)
    if t < fill_t(th):
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
        txt = f"WHOSE SHADOW? #{k + 1}"; col = LAV
    else:
        q = ease_back(min(1, (t - fill_t(th)) / 0.45))
        txt = f"IT'S A {ANAME[th]}!"; col = TCOL[th]
    f = fit_font(d, txt, int(84 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, col, stroke=DEEP, sw=12, anchor="mm")
    role = max(0, role_at(th, t))
    sub = SUB[th][role] if role < 3 else SUB4[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"shadow": LAV, "wall": WHITE, "branchy": (225, 175, 110), "antlers": (225, 175, 110), "big": YEL, "tall": YEL,
        "pulls": RED, "sleigh": RED, "christmas": GREEN, "snow": ICE, "reindeer": (225, 160, 100), "go": YEL,
        "bushy": ORANGE, "tail": ORANGE, "ears": PINK, "small": PINK, "hides": ICE, "nuts": (215, 150, 90),
        "beneath": ICE, "tree": GREEN, "squirrel": ORANGE, "look": YEL, "see": YEL, "hop": PINK, "never": WHITE,
        "fall": RED, "baby": PINK, "peeks": YEL, "peekaboo": YEL, "kangaroo": PINK, "hello": YEL, "you": PIPC,
        "slowly": LEAF, "crawl": LEAF, "inside": ICE, "shell": GREEN, "neat": YEL, "turtle": LEAF, "little": YEL,
        "feet": YEL, "too": YEL, "guessed": YEL, "did": PIPC}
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
TORCH_XY = (300, 1062)
def torch_ang():
    return math.degrees(math.atan2(SPOT[1] - TORCH_XY[1], SPOT[0] - TORCH_XY[0]))

def base_scene(t, th, spot_amt):
    img = bg_img(th).copy()
    fairy_lights(img, t)
    draw_spot(img, spot_amt)
    a = torch_ang()
    beam(img, spot_amt, TORCH_XY[0] + 76 * math.cos(math.radians(a)), TORCH_XY[1] + 76 * math.sin(math.radians(a)))
    return img

def front(img, t, th, spot_amt, joy=False, flip=None, lean=0):
    """Pip + torch + beam (beam drawn over the room, under Pip)."""
    a = torch_ang()
    pip_std(img, t, PIP_X, GROUND, 0.62, flip=flip if flip is not None else 60, joy=joy, lean=lean)
    torch(img, TORCH_XY[0], TORCH_XY[1], a, spot_amt > 0.3)

def enter_dx(t, th, dist=300):
    e = enter_t(th)
    return dist * (1 - _sm((t - (e - 0.35)) / 0.7))

def reveal_q(t, th): return _sm((t - fill_t(th)) / 0.45)

def show_animal(img, t, th, a=0.0, b=None, dx=0.0, dy=0.0):
    q = reveal_q(t, th)
    if q < 1: place_animal(img, animal_layer(th, False, a, b), dx, dy, 1.0, True)
    if q > 0: place_animal(img, animal_layer(th, True, a, b), dx, dy, q, q < 1)

def reveal_fx(img, t, th):
    ft = fill_t(th)
    twinkles(img, t, ft, (400, 560, 940, 1100), 14, 1.4, 3 + THEMES.index(th))
    burst2(img, t, ft + 0.05, ANAME[th] + "!", 660, 560, TCOL[th], 1.4, 96, DEEP)

def pip_react(t, th):
    ft = fill_t(th)
    joy = ft <= t < ft + 1.6
    flip = 120 if joy else 60
    lean = -6 * math.sin(math.pi * prog(t, line_t(th, 2), line_e(th, 2) - line_t(th, 2))) if t < ft else 0
    return joy, flip, lean

def who_bubble(img, t, th):
    sound_bubble(img, t, line_e(th, 2) - 0.6, "WHO IS IT?", 210, 780, LAV, 1.0, 50)

def scene_reindeer(t):
    th = "reindeer"
    amt = _sm((t - torch_t(th)) / 0.25)
    img = base_scene(t, th, amt)
    dx = enter_dx(t, th)
    sa, se = line_t(th, 2), line_e(th, 2)
    shift = 60 * _sm((t - sa + 0.2) / 0.6)
    nod = 5 * math.sin(t * 4.0)
    sl = _sm((t - wt1(th, 2, "sleigh") + 0.2) / 0.7)
    q = reveal_q(t, th)
    if sl > 0:
        lay = sleigh_layer(False)
        sx, sy = SPOT[0] - 240 - 120 * (1 - sl), A_BOTTOM - 130 - 4
        lay2 = Image.new("RGBA", (2 * SR_ + 60, 2 * SR_ + 60), (0, 0, 0, 0))
        lay2.alpha_composite(lay, (int(sx - (SPOT[0] - SR_ - 30)), int(sy - (SPOT[1] - SR_ - 30))))
        if q > 0:
            c = sleigh_layer(True).copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * q)))
            lay2.alpha_composite(c, (int(sx - (SPOT[0] - SR_ - 30)), int(sy - (SPOT[1] - SR_ - 30))))
        lay2.putalpha(ImageChops.multiply(lay2.getchannel("A"), spot_mask()))
        comp(img, lay2, SPOT[0] - SR_ - 30, SPOT[1] - SR_ - 30)
        x0, y0 = sx + 190, sy + 60; x1, y1 = loc(330, 300, dx + shift)
        ImageDraw.Draw(img).line([(x0, y0), (x1, y1)], fill=SIL if q < 0.5 else GOLD, width=6)
    show_animal(img, t, th, round(nod), None, dx + shift)
    snow_in_spot(img, t, window_amt(t, wt1(th, 2, "christmas"), verse_e(th), 0.4))
    ax, ay = loc(400, 50, dx + shift)
    ring_hl(img, t, wt1(th, 1, "antlers"), line_e(th, 1) + 0.2, ax, ay, 95, (225, 175, 110))
    up_arrow(img, t, wt1(th, 1, "tall"), 905, 760, 1.1)
    question_marks(img, t, line_t(th, 0), fill_t(th) - 0.2)
    joy, flip, lean = pip_react(t, th)
    front(img, t, th, amt, joy, flip, lean)
    who_bubble(img, t, th)
    sound_bubble(img, t, wt1(th, 2, "sleigh"), "JINGLE!", 820, 640, RED, 1.0, 58)
    reveal_fx(img, t, th)
    burst2(img, t, wt1(th, 3, "go"), "OFF WE GO!", 660, 650, YEL, 1.2, 80, DEEP)
    draw_label(img, t, th)
    return img

def scene_squirrel(t):
    th = "squirrel"
    amt = _sm((t - torch_t(th)) / 0.25)
    img = base_scene(t, th, amt)
    dx = enter_dx(t, th)
    tt = wt1(th, 1, "tail")
    sw = (16 * math.sin((t - tt) * 9) * math.exp(-max(0, t - tt) * 1.2) if t >= tt else 0) + 3 * math.sin(t * 2.5)
    # acorn: in paws from "nuts", into the snow hole on "tree"
    nt, bt, tr = wt1(th, 2, "nuts"), wt1(th, 2, "beneath"), wt1(th, 2, "tree")
    acorn = None
    if nt - 0.1 <= t < tr + 0.5:
        p = _sm((t - bt) / max(0.2, tr - bt))
        ax, ay = 190 + (70 - 190) * p, 348 + (470 - 348) * p - 60 * math.sin(math.pi * p)
        sc = 1.0 * min(1, pop_in(t, nt, 0.3)) * (1 - _sm((t - tr) / 0.5))
        if sc > 0.05: acorn = (round(ax), round(ay), round(sc, 1))
    # tree shadow + snow mound on the left of the spot
    trq = _sm((t - bt + 0.3) / 0.5)
    if trq > 0:
        lay = Image.new("RGBA", (2 * SR_ + 60, 2 * SR_ + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        ox, oy = SPOT[0] - SR_ - 30, SPOT[1] - SR_ - 30
        tx = 470 - ox - 80 * (1 - trq)
        c = SIL if reveal_q(t, th) < 0.5 else (120, 80, 50)
        d.rectangle([tx - 26, 0, tx + 26, A_BOTTOM - oy], fill=c)
        d.ellipse([tx - 130, 30, tx + 70, 230], fill=SIL if reveal_q(t, th) < 0.5 else (60, 150, 80))
        mx, my = loc(70, 490, dx)
        d.ellipse([mx - ox - 50, my - oy - 22, mx - ox + 50, my - oy + 14], fill=SIL if reveal_q(t, th) < 0.5 else SNOW)
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), spot_mask()))
        comp(img, lay, ox, oy)
    show_animal(img, t, th, round(sw), acorn, dx)
    hx, hy = loc(235, 180, dx)
    ring_hl(img, t, wt1(th, 1, "ears"), line_e(th, 1) + 0.2, hx, hy, 70, PINK)
    tx2, ty2 = loc(410, 300, dx)
    ring_hl(img, t, tt, wt1(th, 1, "and") + 0.1, tx2, ty2, 120, ORANGE)
    if tr <= t < tr + 0.8:
        mx, my = loc(70, 480, dx)
        puffs(img, t, [(tr + k * 0.12, mx + (k - 1) * 30, my) for k in range(3)], 0.45, 0.8, (0, -80))
    question_marks(img, t, line_t(th, 0), fill_t(th) - 0.2)
    joy, flip, lean = pip_react(t, th)
    front(img, t, th, amt, joy, flip, lean)
    who_bubble(img, t, th)
    sound_bubble(img, t, tt, "SWISH!", 900, 640, ORANGE, 0.9, 58)
    reveal_fx(img, t, th)
    draw_label(img, t, th)
    return img

def scene_kangaroo(t):
    th = "kangaroo"
    amt = _sm((t - torch_t(th)) / 0.25)
    img = base_scene(t, th, amt)
    dx = enter_dx(t, th)
    hts = hop_times()
    ent = enter_t(th)
    hop = hop_arc(t, hts + [ent - 0.3, ent + 0.1], 0.42, 80)
    pk, pb = peek_times()
    joey = 0.0
    if t >= pk - 0.1: joey = _sm((t - pk + 0.1) / 0.35)
    if pb - 0.35 <= t < pb + 0.4:
        joey = min(joey, 1 - math.sin(math.pi * prog(t, pb - 0.35, 0.6)))
    if t >= fill_t(th): joey = 1.0
    show_animal(img, t, th, round(joey, 2), None, dx, -hop)
    for k, st in enumerate(hts):
        burst2(img, t, st, "BOING!", [860, 900, 860][k], [680, 640, 600][k], PINK, 0.5, 58, DEEP)
    jx, jy = loc(330, 270, dx)
    ring_hl(img, t, pk, pk + 0.6, jx, jy, 60, YEL)
    burst2(img, t, pb, "PEEK-A-BOO!", 760, 620, YEL, 1.1, 66, DEEP)
    question_marks(img, t, line_t(th, 0), fill_t(th) - 0.2)
    joy, flip, lean = pip_react(t, th)
    front(img, t, th, amt, joy, flip, lean)
    who_bubble(img, t, th)
    reveal_fx(img, t, th)
    hearts_up(img, t, wt1(th, 3, "hello"), 760, 860, 1.4, 6, 4)
    draw_label(img, t, th)
    return img

def scene_turtle(t):
    th = "turtle"
    amt = _sm((t - torch_t(th)) / 0.25)
    img = base_scene(t, th, amt)
    a, b = line_t(th, 1), line_e(th, 1)
    dx = 40 + 150 * (1 - _sm((t - (enter_t(th) - 0.4)) / 1.0)) - 80 * _sm(prog(t, a, b - a))
    ht, ft = wt1(th, 2, "hides"), wt1(th, 3, "feet")
    ext = 1.0
    if t >= ht - 0.05: ext = 1 - _sm((t - ht + 0.05) / 0.3)
    if t >= ft - 0.1: ext = _sm((t - ft + 0.1) / 0.3)
    show_animal(img, t, th, round(ext, 2), None, dx)
    d = ImageDraw.Draw(img)
    if a <= t < b + 0.3:
        s = "s l o w . . ."
        outlined(d, (700, 1180 + 6 * math.sin(t * 2)), s, font(56, True), LEAF, stroke=DEEP, sw=6, anchor="mm")
    sx, sy = loc(260, 360, dx)
    ring_hl(img, t, wt1(th, 2, "shell"), line_e(th, 2) + 0.2, sx, sy, 140, GREEN)
    sound_bubble(img, t, ht, "HIDE!", 880, 680, ICE, 0.9, 58)
    question_marks(img, t, line_t(th, 0), fill_t(th) - 0.2)
    joy, flip, lean = pip_react(t, th)
    front(img, t, th, amt, joy, flip, lean)
    who_bubble(img, t, th)
    reveal_fx(img, t, th)
    burst2(img, t, ft, "LITTLE FEET!", 700, 650, YEL, 1.2, 74, DEEP)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("intro").copy()
    fairy_lights(img, t)
    amt = _sm((t - 0.12) / 0.25)
    draw_spot(img, amt)
    # mystery antler shadow wiggles in the first second (head only, peeking up from the bottom of the light)
    q = _sm((t - 0.2) / 0.5)
    lay = animal_layer("reindeer", False, round(6 * math.sin(t * 9)), None)
    place_animal(img, lay, 40, 140 * (1 - q) + 120, 1.0, True)
    question_marks(img, t, 0.3, 99)
    a = torch_ang()
    hx, hy = TORCH_XY[0] + 76 * math.cos(math.radians(a)), TORCH_XY[1] + 76 * math.sin(math.radians(a))
    beam(img, amt, hx, hy)
    joy = t >= TITLE_T[-1]
    pip_std(img, t, PIP_X, GROUND, 0.62, flip=120 if joy else 60, joy=joy)
    torch(img, TORCH_XY[0], TORCH_XY[1], a, amt > 0.3)
    burst2(img, t, 0.12, "CLICK!", 330, 900, YEL, 0.6, 60, DEEP)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        outlined(d, (540, 125), "SHADOW SHOW!", fit_font(d, "SHADOW SHOW!", int(124 * sc), 1000), LAV, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), "SHADOW SHOW!", fit_font(d, "SHADOW SHOW!", int(124 * sc), 1000), LAV, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 258), "GUESS WITH PIP!", fit_font(d, "GUESS WITH PIP!", int(104 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "4 animal shadows to guess!"
        outlined(d, (540, 365), s3, fit_font(d, s3, int(58 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Whose shadow is this?"
        outlined(d, (540, 250), s, fit_font(d, s, int(92 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

CARDS = [("REINDEER!", TCOL["reindeer"], ("outro", 0, "reindeer")), ("SQUIRREL!", ORANGE, ("outro", 0, "squirrel")),
         ("KANGAROO!", PINK, ("outro", 0, "kangaroo")), ("TURTLE!", LEAF, ("outro", 1, "turtle"))]
OUT_POS = {"reindeer": (850, 1240, 0.66), "kangaroo": (620, 1240, 0.66), "squirrel": (420, 1250, 0.55), "turtle": (560, 1300, 0.5)}
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("outro").copy()
    fairy_lights(img, t)
    marks = [wt1(*c[2]) for c in CARDS]
    for k, th in enumerate(["reindeer", "kangaroo", "squirrel", "turtle"]):
        x, gy, sc = OUT_POS[th]
        mk = marks[THEMES.index(th)]
        hop = hop_arc(t, [mk], 0.4, 50)
        lay = animal_layer(th, True, 1.0 if th in ("turtle", "kangaroo") else 0.0, None)
        s2 = lay.resize((int(520 * sc), int(520 * sc)), Image.LANCZOS)
        shadow(img, x, gy - 6, 200 * sc)
        comp(img, s2, x - s2.width / 2, gy - s2.height + 6 - hop)
    joy = t >= marks[3] - 0.1
    pip_std(img, t, 190, GROUND, 0.7, flip=120 if joy else None, joy=joy, lift=hop_arc(t, marks, 0.38, 60))
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02: continue
        x = [300, 780, 300, 780][k]; y = [560, 560, 680, 680][k]
        dd = ImageDraw.Draw(img)
        f = font(max(10, int(56 * min(1.15, p))), True)
        tw = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw / 2 - 30, y - 44 * p, x + tw / 2 + 30, y + 44 * p], 26, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=6, anchor="mm")
    confetti(img, t, wt1("outro", 1, "you") - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, None)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 105), "4 SHADOWS GUESSED!", fit_font(d, "4 SHADOWS GUESSED!", int(96 * (0.6 + 0.4 * q)), 1000), PIPC, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Did YOU guess them all?"
        outlined(d, (540, 200), s2, fit_font(d, s2, 60, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "reindeer": scene_reindeer, "squirrel": scene_squirrel,
            "kangaroo": scene_kangaroo, "turtle": scene_turtle}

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
