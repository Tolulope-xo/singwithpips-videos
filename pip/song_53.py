"""Sing with Pip #53 — "Whose Tail? Guess with Pip!" — original GUESS-THE-ANIMAL song: guess the animal from its tail.
Original rhyme, original tune (F major, a lilting 3/4 WALTZ: two waltz measures per sung line, ~108 BPM dotted feel —
Karplus-Strong harp arpeggios, pizzicato bass on 1, soft celesta "pah-pah" on 2 + 3, triangle, glockenspiel answers,
timpani drumroll under every "Who...?" line + cymbal + brass "ta-da!" on every reveal; intro hook = harp glissando +
four boing/wiggle tail sounds + ta-da). Verse progression per line: F-Am | Dm-Bb | Gm-C (drumroll) | F-F (reveal);
intro Bb-C, outro Dm-Bb | Gm-C | F.
Format: GUESS THE ANIMAL from its TAIL — lines 1-2 = the tail peeks out from a hiding place and does its thing,
line 3 = "Who...?" (drumroll, the hiding place wobbles, big ? over it, Pip shrugs), line 4 = POOF reveal + name card.
PEACOCK (hedge in a formal garden: green train peeks out, then the fan OPENS above the hedge with eye-spots, struts) /
BEAVER (stick lodge by a river: flat scaly paddle tail SLAPs the water, splash drops; reveal with a stick, chomp chips) /
ZEBRA (tall savanna grass + acacia: tufted stripy tail swishes, two cartoon flies buzz off "shoo, shoo"; gallops) /
PUPPY (backyard kennel: tail wiggle-waggles with motion arcs; Pip throws a ball, the puppy dashes after it).
NEW "WHOSE TAIL?" strip: 4 badges show the tail, then flip to the animal's face when it is revealed.
Teaches: animal names, tails and what they are for (peacock display, beaver slap warning + lodge of sticks, zebra
swats flies, dogs wag when happy), colours, stripes, observing clues. Pip identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72
E = 60 / BPM / 2
BAR = 8 * E
BEAT = BAR / 4
WBEAT = BAR / 6          # waltz beat (two 3/4 measures per line-bar)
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
AQUA = (70, 200, 220)
MINT = (80, 205, 165)
LIME = (150, 215, 80)
TAN = (205, 172, 120)
WOOD = (176, 116, 70)
WOOD_D = (128, 80, 48)
WOOD_L = (210, 158, 106)
SILVER = (196, 206, 222)
LAV = (170, 140, 230)
TEAL = (20, 150, 160)
PEA_B = (40, 110, 215)
PEA_G = (40, 160, 110)
BEAV = (150, 95, 55)
BEAV_L = (205, 160, 115)
BEAV_T = (95, 70, 60)
PUP = (235, 185, 110)
PUP_D = (165, 105, 60)
ZGREY = (70, 70, 80)
THEMES = ["peacock", "beaver", "zebra", "puppy"]
TNAME = {"peacock": "TAIL 1: FANCY!", "beaver": "TAIL 2: FLAT!", "zebra": "TAIL 3: STRIPY!", "puppy": "TAIL 4: WAGGY!"}
ANAME = {"peacock": "PEACOCK!", "beaver": "BEAVER!", "zebra": "ZEBRA!", "puppy": "PUPPY!"}
TCOL = {"peacock": (60, 190, 170), "beaver": (215, 140, 80), "zebra": (255, 205, 60), "puppy": (255, 130, 150)}
SUB = {"peacock": "Blue and green feathers...", "beaver": "Flat and brown... SLAP!", "zebra": "Black and white, swish!",
       "puppy": "Wiggle, waggle..."}
QSUB = "Whose tail is it? Guess!"
ASUB = {"peacock": "It opens like a fan!", "beaver": "Slap means 'look out!'", "zebra": "Tails swat the flies!",
        "puppy": "Wagging = happy!"}
REVW = {"peacock": "peacock", "beaver": "beaver", "zebra": "zebra", "puppy": "puppy"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["C5", "A4", "C5", "F5", "E5", "C5", "E5"]
M2 = ["D5", "F5", "A5", "G5", "F5", "D5", "D5"]
M3 = ["D5", "E5", "F5", "G5", "A5", "A#5", "C6"]
M4 = ["C6", "A5", "F5", "G5", "A5", "G5", "F5"]
MO1 = ["D5", "F5", "A5", "F5", "D5", "F5", "D5"]
MO2 = ["E5", "G5", "C6", "A5", "G5", "E5", "F5"]

VERSES = [
    ("peacock", ["Ma-ny fea-thers, blue and green,", "O-pen-ing, a spark-ly screen!",
                 "Who has such a fan-cy tail?", "Pea-cock struts a-long the trail!"]),
    ("beaver", ["By the ri-ver, flat and brown,", "Slap! It splash-es up and down!",
                "Who builds hous-es out of sticks?", "Bea-ver! Clev-er buil-ding tricks!"]),
    ("zebra", ["Black and white and swish-y too,", "Swat-ting flies a-way, shoo, shoo!",
               "Who is strip-y, head to toe?", "Ze-bra! Gal-lop, off you go!"]),
    ("puppy", ["Wig-gle, wag-gle, side to side,", "Hap-py tail wags far and wide!",
               "Who comes run-ning when you call?", "Pup-py! Let's go throw the ball!"]),
]
OUTRO = ["Fan-cy, flat, and strip-y too,", "Wag-gy tails say I love you!"]
TITLE_WORDS = ["Whose", "Tail?", "Guess", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("peacock", 2, 6), ("beaver", 6, 10), ("zebra", 10, 14), ("puppy", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 2 * E for k in range(5)]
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
def rev_t(th): return wt1(th, 3, REVW[th])
def earn_t(th): return rev_t(th)

def outro_hits():
    return dict(fancy=wt1("outro", 0, "fancy"), flat=wt1("outro", 0, "flat"), stripy=wt1("outro", 0, "stripy"),
                too=wt1("outro", 0, "too"), waggy=wt1("outro", 1, "waggy"), love=wt1("outro", 1, "love"),
                you=wt1("outro", 1, "you"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for i, th in enumerate(THEMES):
        ev.append((line_t(th, 2), ("roll", line_e(th, 2) + 0.15)))
        ev.append((rev_t(th), ("tada", i)))
    th = "peacock"
    ev += [(wt1(th, 0, "feathers"), ("shimmer", 0)), (wt1(th, 1, "opening"), ("fan", 0)), (wt1(th, 1, "sparkly"), ("chimes", 0)),
           (rev_t(th) + 0.35, ("call", 0))]
    ev += [(st, ("step", k)) for k, st in enumerate([wt1(th, 3, "struts"), wt1(th, 3, "along"), wt1(th, 3, "trail")])]
    th = "beaver"
    ev += [(wt1(th, 0, "flat"), ("boing", 0)), (wt1(th, 1, "slap"), ("slap", 0)), (wt1(th, 1, "up"), ("splash", 0)),
           (wt1(th, 1, "down"), ("slap", 1)), (wt1(th, 2, "sticks"), ("knock", 0)),
           (wt1(th, 3, "clever"), ("chomp", 0)), (wt1(th, 3, "building"), ("chomp", 1)), (wt1(th, 3, "tricks"), ("knock", 1))]
    th = "zebra"
    ev += [(wt1(th, 0, "swishy"), ("whoosh", 0)), (wt1(th, 1, "swatting"), ("buzz", 0)),
           (wt1(th, 1, "shoo"), ("whoosh", 1)), (wt1(th, 1, "shoo", 1), ("whoosh", 2))]
    ev += [(wt1(th, 3, "gallop") + k * 0.22, ("clop", k)) for k in range(8)]
    th = "puppy"
    ev += [(wt1(th, 0, "wiggle"), ("wag", 0)), (wt1(th, 0, "waggle"), ("wag", 1)), (wt1(th, 1, "wags"), ("wag", 2)),
           (rev_t(th) + 0.35, ("woof", 0)), (wt1(th, 3, "throw"), ("whistle_up", 0)), (wt1(th, 3, "ball") + 0.3, ("boing", 1)),
           (wt1(th, 3, "ball") + 0.6, ("woof", 1))]
    oh = outro_hits()
    ev += [(oh["fancy"], ("fan", 1)), (oh["flat"], ("slap", 2)), (oh["stripy"], ("whoosh", 3)), (oh["waggy"], ("wag", 3)),
           (oh["love"], ("chimes", 1))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(53)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def harp(m, d=1.2):
        # Karplus-Strong plucked string, bright attack, gentle lowpass
        f = midi_f(m); p = max(2, int(SR / f)); L = int(d * SR)
        buf = np.random.default_rng(m).uniform(-1, 1, p)
        buf = np.convolve(buf, np.ones(2) / 2, "same")
        y = np.zeros(L); ring = buf.copy()
        for i in range(0, L, p):
            k = min(p, L - i); y[i:i + k] = ring[:k]
            ring = 0.996 * 0.5 * (ring + np.roll(ring, -1))
        return y * np.clip((d - T(d)) / 0.1, 0, 1)
    @functools.lru_cache(None)
    def pizz(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8) + 0.25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
        return y * np.exp(-t * 7) * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def celesta(m, d=0.45):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 12)
        return y * np.exp(-t * 6) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def glock(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 7)
                + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * np.exp(-t * 3.2) * np.minimum(1, t * 900)
    @functools.lru_cache(None)
    def triangle(d=0.6):
        t = T(d)
        return sum(np.sin(2 * np.pi * f * t) for f in (3150, 4620, 6280)) * np.exp(-t * 5) / 3
    @functools.lru_cache(None)
    def brass(m, d=0.6):
        t = T(d); f = midi_f(m)
        bright = np.minimum(1, t / 0.08)
        ph = 2 * np.pi * f * t
        y = sum((0.9 ** h) * np.sin(h * ph) * (bright if h > 2 else 1) for h in range(1, 8))
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.12, 0, 1)
    def noise(d, seed, smooth_n=1):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return np.convolve(x, np.ones(smooth_n) / smooth_n, "same") if smooth_n > 1 else x
    def timp_roll(d):
        t = T(d); y = np.zeros(len(t))
        hit = 0.0
        while hit < d - 0.05:
            tt = T(0.12); s = np.sin(2 * np.pi * 98 * tt) * np.exp(-tt * 18) + 0.4 * noise(0.12, int(hit * 1000), 3) * np.exp(-tt * 30)
            i = int(hit * SR); j = min(len(y), i + len(s)); y[i:j] += s[: j - i] * (0.35 + 0.65 * hit / d)
            hit += 0.055
        return y
    def cymbal(d=1.4):
        t = T(d); x = noise(d, 9)
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
    def whistle(f0, f1, d=0.45):
        t = T(d); fr = f0 + (f1 - f0) * (t / d) ** 0.8
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 0.6 * (1 + 0.08 * np.sin(2 * np.pi * 7 * t))
    def boing(f=180, d=0.45, depth=0.35):
        t = T(d); fr = f * (1 + depth * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    def slap(d=0.5, seed=0):
        t = T(d); x = noise(d, 20 + seed)
        smack = x * np.exp(-t * 40)
        spl = np.convolve(noise(d, 30 + seed), np.ones(5) / 5, "same") * np.exp(-t * 5) * (1 + 0.5 * np.sin(2 * np.pi * 13 * t))
        return smack * 1.2 + spl * 0.8
    def bloops(st, g=0.06):
        for j in range(4):
            tt = T(0.14); fr = (500 + 140 * j) * (1 + 1.8 * tt / 0.14)
            add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / 0.14), st + 0.12 + j * 0.09, g)
    def knock(f=300, d=0.18):
        t = T(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 35)
    def buzz(d=1.6):
        t = T(d); fr = 210 + 40 * np.sin(2 * np.pi * 3 * t) + 25 * np.sin(2 * np.pi * 7.3 * t)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3
        return y * np.sin(np.pi * t / d) ** 0.5
    def woof(f=260, d=0.26):
        t = T(d); fr = f * (1 + 0.5 * np.sin(np.pi * t / d)) * np.exp(-t * 1.5)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.3 * noise(d, 5, 2)
        return y * np.sin(np.pi * t / d) ** 0.6
    def peacall(d=0.6):
        # cartoon "may-AWW": rising then falling nasal tone (gentle)
        t = T(d); fr = 700 + 500 * np.sin(np.pi * t / d) ** 2
        ph = 2 * np.pi * np.cumsum(fr) / SR
        return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.sin(np.pi * t / d) ** 0.8
    def clop(k):
        t = T(0.1); f = 900 if k % 2 else 700
        return (np.sin(2 * np.pi * f * t) + 0.4 * noise(0.1, 70 + k, 2)) * np.exp(-t * 50)
    def wag(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same")
        return x * (0.5 + 0.5 * np.sin(2 * np.pi * 8 * t)) * np.sin(np.pi * t / d)
    def chimes_up(st, g=0.035):
        for j, m in enumerate([77, 81, 84, 89, 93]): add(glock(m, 1.0), st + j * 0.06, g)
    def harp_gliss(st, g=0.05, down=False):
        ms = [53, 57, 60, 65, 69, 72, 77, 81, 84, 89]
        if down: ms = ms[::-1]
        for j, m in enumerate(ms): add(harp(m, 1.0), st + j * 0.045, g)

    # chords — F major
    CH = {"F": (53, 57, 60), "Am": (57, 60, 64), "Dm": (50, 53, 57), "Bb": (50, 53, 58), "Gm": (55, 58, 62), "C": (55, 60, 64)}
    RT = {"F": 41, "Am": 45, "Dm": 38, "Bb": 46, "Gm": 43, "C": 36}
    VPROG = [("F", "Am"), ("Dm", "Bb"), ("Gm", "C"), ("F", "F")]
    bars = [("Bb", "C"), ("Bb", "C")] + VPROG * 4 + [("Dm", "Bb"), ("Gm", "C"), ("F", "F")]
    for b, pair in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for mi, ch in enumerate(pair):
                cm = CH[ch]; rt = RT[ch]; m0 = t0 + mi * 3 * WBEAT
                if b == 0 and mi == 0: continue
                add(pizz(rt, 0.55), m0, 0.32)
                add(pizz(rt + 7, 0.4), m0 + 2 * WBEAT, 0.12)
                for bt in (1, 2):
                    for j, m in enumerate(cm): add(celesta(m + 12, 0.35), m0 + bt * WBEAT + j * 0.004, 0.022)
                add(triangle(0.5), m0, 0.03 if mi == 0 else 0.018)
                # harp arpeggio: 6 eighths up-and-down the chord
                arp = [cm[0], cm[1], cm[2], cm[0] + 12, cm[2], cm[1]]
                for j, m in enumerate(arp): add(harp(m + 12, 0.9), m0 + j * WBEAT / 2, 0.045)
            # glockenspiel answers in the tails of lines 1 + 2
            if role in (0, 1) or b == 18:
                ans = [77, 76, 72] if role == 0 else [74, 77, 81]
                for j, m in enumerate(ans): add(glock(m, 0.8), t0 + 5 * WBEAT + j * WBEAT / 3, 0.03)
        else:
            harp_gliss(t0, 0.06)
            add(pizz(29, 1.2), t0, 0.35)
            for j, m in enumerate((65, 69, 72, 77)): add(brass(m - 12, 1.3), t0 + 0.02 * j, 0.02)
            chimes_up(t0 + 0.4, 0.03)
    # intro hook: harp glissando, four tail sounds, ta-da
    harp_gliss(0.05, 0.06)
    for k in range(len(TITLE_T)):
        add(glock(N["F6"] + [0, 4, 7, 12, 16][k], 0.6), TITLE_T[k], 0.03)
    for st, (kind, arg) in sfx_events():
        if kind == "roll":
            d = max(0.3, arg - st); add(timp_roll(d), st, 0.05)
        elif kind == "tada":
            add(cymbal(1.2), st, 0.05)
            for j, m in enumerate((65, 69, 72)): add(brass(m - 12, 0.22), st + j * 0.0, 0.02)
            for j, m in enumerate((65, 69, 72, 77)): add(brass(m - 12, 0.7), st + 0.22, 0.016)
            chimes_up(st + 0.1, 0.025)
        elif kind == "shimmer": chimes_up(st, 0.02)
        elif kind == "fan": add(whoosh(0.5), st, 0.12); harp_gliss(st, 0.03)
        elif kind == "chimes": chimes_up(st, 0.028)
        elif kind == "call": add(peacall(0.55), st, 0.025)
        elif kind == "step": add(knock(420 + 60 * arg, 0.12), st, 0.05)
        elif kind == "boing": add(boing(200 + 60 * arg, 0.45, 0.4), st, 0.06)
        elif kind == "slap": add(slap(0.5, arg), st, 0.14); bloops(st, 0.03)
        elif kind == "splash": add(slap(0.6, 9), st, 0.09)
        elif kind == "knock":
            for j in range(3): add(knock(260 + 30 * j), st + j * 0.12, 0.08)
        elif kind == "chomp":
            for j in range(3): add(knock(700 + 80 * j, 0.08), st + j * 0.09, 0.06)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.15)
        elif kind == "buzz": add(buzz(1.8), st - 0.3, 0.015)
        elif kind == "clop": add(clop(arg), st, 0.07)
        elif kind == "wag": add(wag(0.5), st, 0.10)
        elif kind == "woof": add(woof(280 if arg == 0 else 320, 0.22), st, 0.07); add(woof(300 if arg == 0 else 340, 0.2), st + 0.28, 0.06)
        elif kind == "whistle_up": add(whistle(500, 1500, 0.5), st, 0.035)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(glock(N[m] - 12, 0.7), L["syl"][k], 0.08)
    return out

def make_audio(path):
    n = int((DUR + 1.5) * SR)
    out = make_music(n, True)
    out /= np.abs(out).max() * 1.12
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing helpers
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
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0, pose=None):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 95, 395, cx - 15, 435), fill=ORANGE)
        ell(d, s, (cx + 15, 395, cx + 95, 435), fill=ORANGE)
        for side in ((-1,) if pose == "elbow" else (-1, 1)):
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
        if pose == "elbow":   # right flipper bent up across the beak: sneeze into the elbow
            arm = [(cx + 112, 252), (cx + 72, 216), (cx + 22, 197), (cx - 36, 184), (cx - 88, 170)]
            line(d, s, arm, NAVY, 58)
            for x, y in arm: ell(d, s, (x - 29, y - 29, x + 29, y + 29), fill=NAVY)
            d.arc([(cx + 2) * s, 176 * s, (cx + 52) * s, 226 * s], 200, 300, fill=(70, 90, 130), width=4 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def paste_rot(base, spr, cx, cy_bottom, angle=0, scale=1.0, sx=1.0):
    if scale != 1.0 or sx != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale))), Image.LANCZOS)
    r = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy_bottom - spr.height - (r.height - spr.height) / 2)))

def beat_info(t):
    beat = t / BEAT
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
             lift=0, joy=False, no_shadow=False, hat=None, pose=None, force_blink=False):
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
    paste_rot(img, pip_sprite(flip, singing, blink or force_blink, joy, 1.0, pose), cx, bottom, tilt, scale)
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






# ---------------------------------------------------------------- Sea friends (NEW original designs)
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



# ---------------------------------------------------------------- Healthy-habits kit (NEW original designs)

# ---------------------------------------------------------------- Tails kit (NEW original designs)
def rot_pts(pts, ang, cx, cy):
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for x, y in pts]

def ell_pts(cx, cy, rx, ry, n=40):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]

TAIL_CANVAS = {"peacock": ((560, 400), (280, 330)), "beaver": ((300, 200), (30, 100)),
               "zebra": ((260, 300), (30, 40)), "puppy": ((240, 240), (30, 170))}

def tail_draw(d, s, kind, q, ox=0, oy=0):
    """draw a tail with its pivot at canvas pivot + (ox, oy). q: peacock fan 0..1, beaver/zebra/puppy angle in degrees."""
    px, py = TAIL_CANVAS[kind][1]; px += ox; py += oy
    P = lambda pts: [(x * s, y * s) for x, y in pts]
    if kind == "peacock":
        c = -8 + (-90 + 8) * q; spread = 22 + 146 * q
        n = 11
        for layer in (0, 1):
            for i in range(n):
                a = math.radians(c - spread / 2 + spread * i / (n - 1) + (spread / (2 * (n - 1)) if layer else 0))
                L = (250 if layer == 0 else 190) * (0.93 + 0.07 * math.cos((i - n / 2) * 0.5))
                w = (16 + 26 * q) * (1 if layer == 0 else 0.85)
                ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
                tip = (px + ux * L, py + uy * L)
                mid = (px + ux * L * 0.62, py + uy * L * 0.62)
                col = PEA_G if layer == 0 else (60, 185, 120)
                d.polygon(P([(px + nx * 3, py + ny * 3), (mid[0] + nx * w, mid[1] + ny * w), (tip[0] + nx * w * 0.55, tip[1] + ny * w * 0.55), tip,
                             (tip[0] - nx * w * 0.55, tip[1] - ny * w * 0.55), (mid[0] - nx * w, mid[1] - ny * w), (px - nx * 3, py - ny * 3)]), fill=col)
                d.line(P([(px, py), (tip[0] - ux * 10, tip[1] - uy * 10)]), fill=(30, 120, 80), width=max(1, int(3 * s)))
                ex, ey = px + ux * L * 0.8, py + uy * L * 0.8
                r = w * 0.78
                for rr, cc in ((1.0, GOLD), (0.74, (40, 190, 200)), (0.45, (30, 50, 150))):
                    d.ellipse([(ex - r * rr) * s, (ey - r * rr) * s, (ex + r * rr) * s, (ey + r * rr) * s], fill=cc)
    elif kind == "beaver":
        pts = [(px, py - 12), (px + 70, py - 16)] + [(x, y) for x, y in ell_pts(px + 170, py, 108, 48, 48) if x > px + 70] + [(px + 70, py + 16), (px, py + 12)]
        pts = sorted(pts[2:-2], key=lambda p: math.atan2(p[1] - py, p[0] - (px + 170)))
        body = ell_pts(px + 170, py, 108, 48, 48)
        d.polygon(P(rot_pts([(px, py - 13), (px + 80, py - 18), (px + 80, py + 18), (px, py + 13)], q, px, py)), fill=BEAV_T)
        d.polygon(P(rot_pts(body, q, px, py)), fill=BEAV_T)
        d.polygon(P(rot_pts(ell_pts(px + 170, py - 4, 96, 38, 40), q, px, py)), fill=(120, 92, 80))
        for gx in range(-80, 90, 24):
            for gy in range(-30, 31, 18):
                x0, y0 = px + 170 + gx + (12 if (gy // 18) % 2 else 0), py + gy
                if ((x0 - px - 170) / 92) ** 2 + ((y0 - py) / 34) ** 2 < 1:
                    seg = rot_pts([(x0 - 9, y0 - 6), (x0, y0 + 3), (x0 + 9, y0 - 6)], q, px, py)
                    d.line(P(seg), fill=(80, 60, 55), width=max(1, int(3 * s)))
    elif kind == "zebra":
        curve = bez((px, py), (px + 60, py + 10), (px + 120, py + 70), (px + 120, py + 165), 20)
        curve = rot_pts(curve, q, px, py)
        d.line(P(curve), fill=ZGREY, width=int(18 * s)); d.line(P(curve), fill=WHITE, width=int(12 * s))
        for k in (6, 12):
            x, y = curve[k]
            d.ellipse([(x - 9) * s, (y - 9) * s, (x + 9) * s, (y + 9) * s], fill=(25, 25, 30))
        tx, ty = curve[-1]
        ang = math.atan2(curve[-1][1] - curve[-3][1], curve[-1][0] - curve[-3][0])
        ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
        tuft = [(tx - ux * 8 + nx * 14, ty - uy * 8 + ny * 14)]
        for j in range(7):
            f = -1 + 2 * j / 6
            ln = 60 + 12 * (1 - abs(f))
            tuft.append((tx + ux * ln * (1 if j % 2 == 0 else 0.75) + nx * 18 * f, ty + uy * ln * (1 if j % 2 == 0 else 0.75) + ny * 18 * f))
        tuft.append((tx - ux * 8 - nx * 14, ty - uy * 8 - ny * 14))
        d.polygon(P(tuft), fill=(25, 25, 30))
    elif kind == "puppy":
        outer, inner = [], []
        for j in range(17):
            u = j / 16
            x = px + 150 * u; y = py - 140 * u ** 1.3 + 30 * math.sin(math.pi * u) * 0
            w = 26 * (1 - u) + 12
            a = math.atan2(-140 * 1.3 * max(u, 0.01) ** 0.3, 150); nx, ny = -math.sin(a), math.cos(a)
            outer.append((x + nx * w, y + ny * w)); inner.append((x - nx * w, y - ny * w))
        pts = rot_pts(outer + inner[::-1], q, px, py)
        d.polygon(P(pts), fill=PUP, outline=PUP_D, width=max(1, int(4 * s)))
        tipc = rot_pts([(px + 150, py - 140)], q, px, py)[0]
        d.ellipse([(tipc[0] - 13) * s, (tipc[1] - 13) * s, (tipc[0] + 13) * s, (tipc[1] + 13) * s], fill=(255, 248, 235))

@functools.lru_cache(maxsize=256)
def tail_img(kind, q):
    size, _ = TAIL_CANVAS[kind]
    return aa_layer(size, lambda d, s: tail_draw(d, s, kind, q))

def draw_tail(img, kind, q, x, y, sc=1.0):
    """tail with its pivot at world (x, y)."""
    q = round(q, 2) if kind == "peacock" else round(q)
    spr = cached_scaled("tail_" + kind, tail_img, (kind, q), sc)
    px, py = TAIL_CANVAS[kind][1]
    comp(img, spr, x - px * sc, y - py * sc)

# animals (face LEFT, feet on the canvas bottom)
ANIM = {"peacock": ((560, 620), (20, 140)), "beaver": ((640, 420), (350, 220)),
        "zebra": ((660, 600), (440, 250)), "puppy": ((520, 420), (300, 100))}
HEADBOX = {"peacock": (95, 140, 260, 300), "beaver": (40, 70, 245, 275), "zebra": (20, 60, 230, 260), "puppy": (30, 70, 250, 285)}

def eye(d, s, x, y, r, blink):
    if blink:
        d.arc([(x - r) * s, (y - r * 0.6) * s, (x + r) * s, (y + r * 0.9) * s], 200, 340, fill=INK, width=int(5 * s))
    else:
        ell(d, s, (x - r, y - r * 1.15, x + r, y + r * 1.15), fill=INK)
        ell(d, s, (x - r * 0.15, y - r * 0.8, x + r * 0.55, y - r * 0.1), fill=WHITE)

def animal_draw(d, s, kind, tq, blink, mouth):
    ox, oy = ANIM[kind][1]
    tail_draw(d, s, kind, tq, ox, oy)
    if kind == "peacock":
        for x0, x1 in ((210, 198), (252, 258)):
            line(d, s, [(x0, 520), (x1, 600)], (150, 150, 165), 9)
            for dx in (-18, 0, 16): line(d, s, [(x1, 600), (x1 + dx, 612)], (150, 150, 165), 6)
        ell(d, s, (140, 330, 335, 550), fill=PEA_B)
        ell(d, s, (215, 385, 335, 525), fill=(55, 95, 190))
        for k in range(3): d.arc([(230 + k * 18) * s, (410 + k * 22) * s, (320) * s, (500) * s], 150, 260, fill=(80, 130, 215), width=int(4 * s))
        poly(d, s, [(160, 370), (245, 360), (208, 240), (148, 248)], fill=PEA_B)
        ell(d, s, (170, 390, 250, 470), fill=(70, 135, 230))
        for tx in (165, 185, 205):
            line(d, s, [(188, 185), (tx, 128)], (40, 80, 170), 4)
            ell(d, s, (tx - 10, 116, tx + 10, 136), fill=PEA_B); ell(d, s, (tx - 5, 121, tx + 5, 131), fill=(40, 190, 200))
        ell(d, s, (122, 176, 230, 284), fill=PEA_B)
        ell(d, s, (140, 198, 205, 238), fill=WHITE)
        eye(d, s, 168, 222, 13, blink)
        poly(d, s, [(128, 232), (100, 248), (132, 258)], fill=(235, 205, 150))
        if mouth: poly(d, s, [(130, 250), (106, 258), (132, 262)], fill=(200, 120, 100))
        ell(d, s, (175, 245, 205, 262), fill=(255, 160, 190))
    elif kind == "beaver":
        ell(d, s, (330, 365, 430, 412), fill=BEAV_T); ell(d, s, (140, 368, 230, 412), fill=BEAV_T)
        ell(d, s, (110, 170, 430, 400), fill=BEAV)
        ell(d, s, (150, 240, 320, 395), fill=BEAV_L)
        for ex in (102, 208):
            ell(d, s, (ex - 26, 70, ex + 26, 122), fill=BEAV); ell(d, s, (ex - 13, 84, ex + 13, 112), fill=(120, 75, 45))
        ell(d, s, (65, 82, 245, 262), fill=BEAV)
        ell(d, s, (52, 170, 180, 252), fill=BEAV_L)
        ell(d, s, (54, 168, 102, 200), fill=INK); ell(d, s, (64, 174, 80, 184), fill=(150, 130, 150))
        if mouth: ell(d, s, (88, 228, 150, 262), fill=(150, 50, 60))
        d.rounded_rectangle([96 * s, 232 * s, 116 * s, 268 * s], 5 * s, fill=WHITE, outline=(200, 190, 180), width=2 * s)
        d.rounded_rectangle([118 * s, 232 * s, 138 * s, 268 * s], 5 * s, fill=WHITE, outline=(200, 190, 180), width=2 * s)
        eye(d, s, 118, 145, 13, blink); eye(d, s, 186, 142, 13, blink)
        ell(d, s, (180, 188, 214, 206), fill=(255, 150, 160))
        ell(d, s, (150, 280, 200, 335), fill=BEAV); ell(d, s, (205, 285, 255, 340), fill=BEAV)
    elif kind == "zebra":
        S2 = s
        base = Image.new("RGBA", (660 * S2, 600 * S2), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
        for x0 in (205, 255, 380, 430):
            bd.rounded_rectangle([x0 * S2, 360 * S2, (x0 + 36) * S2, 582 * S2], 16 * S2, fill=WHITE)
        bd.ellipse([150 * S2, 235 * S2, 480 * S2, 420 * S2], fill=WHITE)
        bd.polygon([(x * S2, y * S2) for x, y in [(165, 330), (255, 300), (205, 160), (130, 150)]], fill=WHITE)
        bd.ellipse([60 * S2, 100 * S2, 215 * S2, 235 * S2], fill=WHITE)
        st = Image.new("RGBA", base.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        for k, x in enumerate(range(180, 480, 38)):
            pts = [(x + 10 * math.sin(y / 30 + k), y) for y in range(220, 430, 10)]
            sd.line([(a * S2, b * S2) for a, b in pts], fill=(25, 25, 30), width=int(15 * S2))
        for y in range(180, 320, 30):
            sd.line([(120 * S2, y * S2), (270 * S2, (y + 30) * S2)], fill=(25, 25, 30), width=int(13 * S2))
        for y in range(400, 560, 34):
            sd.line([(190 * S2, y * S2), (480 * S2, y * S2)], fill=(25, 25, 30), width=int(11 * S2))
        for k in range(3):
            sd.arc([(120 + k * 14) * S2, (95 + k * 16) * S2, (215 - k * 2) * S2, (210) * S2], 270, 360, fill=(25, 25, 30), width=int(8 * S2))
        stA = np.array(st); bA = np.array(base)
        stA[..., 3] = np.minimum(stA[..., 3], bA[..., 3])
        lay = Image.alpha_composite(base, Image.fromarray(stA))
        d._image.alpha_composite(lay) if hasattr(d, "_image") else None
        for x0 in (205, 255, 380, 430):
            d.rounded_rectangle([(x0 - 2) * S2, 572 * S2, (x0 + 38) * S2, 598 * S2], 8 * S2, fill=(40, 40, 45))
        ell(d, s, (28, 160, 125, 245), fill=ZGREY)
        ell(d, s, (45, 185, 60, 200), fill=INK); ell(d, s, (75, 180, 90, 195), fill=INK)
        if mouth: ell(d, s, (55, 215, 95, 240), fill=(150, 50, 60))
        else: d.arc([55 * s, 205 * s, 100 * s, 232 * s], 20, 160, fill=INK, width=int(4 * s))
        mane = []
        for j in range(9):
            u = j / 8
            bx, by = 150 + 110 * u, 120 + 170 * u
            mane.append((bx + (22 if j % 2 == 0 else 6), by - (22 if j % 2 == 0 else 6)))
        poly(d, s, [(140, 125)] + mane + [(255, 300), (205, 170)], fill=(25, 25, 30))
        for ex, ey in ((150, 120), (182, 112)):
            poly(d, s, [(ex - 16, ey + 10), (ex, ey - 55), (ex + 16, ey + 10)], fill=WHITE)
            poly(d, s, [(ex - 7, ey + 4), (ex, ey - 38), (ex + 7, ey + 4)], fill=(255, 175, 190))
        eye(d, s, 140, 160, 13, blink)
        ell(d, s, (150, 185, 180, 202), fill=(255, 160, 180))
    elif kind == "puppy":
        for x0, x1 in ((150, 190), (200, 240), (290, 330), (340, 376)):
            d.rounded_rectangle([x0 * s, 315 * s, x1 * s, 398 * s], 16 * s, fill=PUP)
            ell(d, s, (x0 - 4, 380, x1 + 4, 405), fill=(255, 245, 230))
        ell(d, s, (130, 205, 385, 362), fill=PUP)
        ell(d, s, (165, 270, 300, 362), fill=(250, 228, 190))
        ell(d, s, (58, 78, 242, 262), fill=PUP)
        ell(d, s, (155, 118, 218, 182), fill=PUP_D)
        ell(d, s, (68, 178, 188, 260), fill=(255, 240, 215))
        poly(d, s, [(85, 95), (50, 130), (45, 215), (80, 230), (105, 160)], fill=PUP_D)
        poly(d, s, [(215, 92), (250, 125), (258, 210), (225, 225), (200, 160)], fill=PUP_D)
        eye(d, s, 118, 152, 14, blink); eye(d, s, 186, 150, 14, blink)
        ell(d, s, (106, 182, 150, 210), fill=INK); ell(d, s, (116, 186, 128, 194), fill=(150, 140, 160))
        if mouth:
            ell(d, s, (108, 222, 152, 258), fill=(150, 50, 60)); ell(d, s, (116, 236, 146, 276), fill=(255, 120, 150))
        else:
            d.arc([100 * s, 205 * s, 130 * s, 232 * s], 20, 160, fill=INK, width=int(4 * s))
            d.arc([126 * s, 205 * s, 156 * s, 232 * s], 20, 160, fill=INK, width=int(4 * s))
            ell(d, s, (120, 225, 142, 255), fill=(255, 120, 150))
        ell(d, s, (75, 196, 100, 212), fill=(255, 160, 170)); ell(d, s, (200, 192, 225, 208), fill=(255, 160, 170))
        poly(d, s, [(170, 245), (250, 236), (258, 258), (176, 268)], fill=RED)
        ell(d, s, (198, 258, 222, 282), fill=GOLD)

class _DW:
    """ImageDraw wrapper that remembers its image (zebra needs a masked stripe layer)."""
def animal_layer(kind, tq, blink, mouth):
    size, _ = ANIM[kind]
    ss = 2
    big = Image.new("RGBA", (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big); d._image = big
    animal_draw(d, ss, kind, tq, blink, mouth)
    return big.resize(size, Image.LANCZOS)

@functools.lru_cache(maxsize=160)
def animal_img(kind, tq, blink=False, mouth=False):
    return animal_layer(kind, tq, blink, mouth)

def draw_animal(img, t, kind, x, ground, sc, tq, mouth=False, ang=0, hop=0.0, shadow_on=True, alpha=1.0):
    tq = round(tq, 2) if kind == "peacock" else round(tq)
    blink = (t + THEMES.index(kind) * 0.9) % 3.3 < 0.12
    spr = cached_scaled("an_" + kind, animal_img, (kind, tq, blink, mouth), sc)
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = np.array(spr); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); spr = Image.fromarray(a)
    if shadow_on: shadow(img, x, ground, spr.width * 0.7)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 4 - hop)

@functools.lru_cache(maxsize=16)
def head_icon(kind, size):
    spr = animal_img(kind, 0.0 if kind == "peacock" else 0)
    crop = spr.crop(HEADBOX[kind])
    sc = size / max(crop.size)
    return crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.LANCZOS)

@functools.lru_cache(maxsize=16)
def tail_icon(kind, size):
    q = {"peacock": 1.0, "beaver": -20, "zebra": 0, "puppy": 0}[kind]
    spr = tail_img(kind, q)
    bb = spr.getbbox(); crop = spr.crop(bb)
    sc = size / max(crop.size)
    return crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.LANCZOS)

# ---------------------------------------------------------------- hiding places (NEW props)
@functools.lru_cache(None)
def hedge_img():
    def f(d, s):
        rng = random.Random(5)
        d.rounded_rectangle([20 * s, 90 * s, 470 * s, 380 * s], 50 * s, fill=(45, 130, 70))
        for k in range(9):
            x = 40 + k * 52; r = 46 + rng.uniform(-6, 8)
            ell(d, s, (x - r, 100 - r * 0.9, x + r, 100 + r), fill=(45, 130, 70))
        for k in range(150):
            x, y = rng.uniform(30, 460), rng.uniform(70, 370)
            ell(d, s, (x - 9, y - 6, x + 9, y + 6), fill=rng.choice([(70, 160, 90), (60, 150, 85), (35, 115, 60)]))
        for k in range(14):
            x, y = rng.uniform(50, 440), rng.uniform(140, 340)
            for j in range(5):
                a = j * 2 * math.pi / 5
                ell(d, s, (x + 8 * math.cos(a) - 6, y + 8 * math.sin(a) - 6, x + 8 * math.cos(a) + 6, y + 8 * math.sin(a) + 6), fill=(255, 170, 210))
            ell(d, s, (x - 4, y - 4, x + 4, y + 4), fill=YEL)
    return aa_layer((490, 390), f)

@functools.lru_cache(None)
def lodge_img():
    def f(d, s):
        rng = random.Random(8)
        dome = [(230 + 220 * math.cos(math.pi + math.pi * k / 30), 340 - 290 * math.sin(math.pi * k / 30) ** 0.9) for k in range(31)]
        poly(d, s, dome + [(450, 360), (10, 360)], fill=(120, 80, 50))
        for k in range(70):
            a = rng.uniform(0.05, math.pi - 0.05); rr = rng.uniform(0.15, 0.98)
            cx = 230 + 220 * rr * math.cos(math.pi + a); cy = 345 - 285 * rr * math.sin(a) ** 0.9
            ang = rng.uniform(-0.8, 0.8); ln = rng.uniform(50, 110)
            col = rng.choice([(150, 100, 60), (170, 120, 75), (110, 72, 45), (185, 140, 90)])
            line(d, s, [(cx - ln / 2 * math.cos(ang), cy - ln / 2 * math.sin(ang)), (cx + ln / 2 * math.cos(ang), cy + ln / 2 * math.sin(ang))], col, rng.uniform(7, 12))
        for k in range(10):
            x = rng.uniform(40, 420); y = rng.uniform(250, 340)
            ell(d, s, (x - 18, y - 8, x + 18, y + 8), fill=(95, 70, 50))
    return aa_layer((460, 370), f)

@functools.lru_cache(None)
def grass_img():
    def f(d, s):
        rng = random.Random(11)
        for k in range(90):
            x = rng.uniform(20, 460); h = rng.uniform(230, 400); lean = rng.uniform(-50, 50); w = rng.uniform(14, 24)
            col = rng.choice([(215, 175, 70), (195, 160, 60), (230, 195, 95), (170, 150, 60), (150, 165, 70)])
            poly(d, s, [(x - w / 2, 430), (x + lean * 0.5, 430 - h * 0.55), (x + lean, 430 - h), (x + w / 2, 430)], fill=col)
        d.rounded_rectangle([0, 380 * s, 480 * s, 430 * s], 20 * s, fill=(200, 160, 70))
    return aa_layer((480, 430), f)

@functools.lru_cache(None)
def kennel_img():
    def f(d, s):
        d.rectangle([40 * s, 150 * s, 340 * s, 380 * s], fill=(225, 80, 70))
        for y in range(170, 380, 34): line(d, s, [(40, y), (340, y)], (200, 65, 60), 3)
        poly(d, s, [(10, 165), (190, 20), (370, 165), (345, 180), (190, 55), (35, 180)], fill=(110, 70, 50))
        poly(d, s, [(35, 180), (190, 55), (345, 180)], fill=(225, 80, 70))
        for y in range(90, 180, 30): line(d, s, [(190 - (y - 55) * 1.2, y), (190 + (y - 55) * 1.2, y)], (200, 65, 60), 3)
        d.rounded_rectangle([120 * s, 210 * s, 260 * s, 380 * s], 70 * s, fill=(70, 40, 45))
        d.rectangle([120 * s, 290 * s, 260 * s, 380 * s], fill=(70, 40, 45))
        # bone plaque
        ell(d, s, (150, 108, 172, 128), fill=WHITE); ell(d, s, (150, 124, 172, 144), fill=WHITE)
        ell(d, s, (208, 108, 230, 128), fill=WHITE); ell(d, s, (208, 124, 230, 144), fill=WHITE)
        d.rectangle([162 * s, 116 * s, 218 * s, 136 * s], fill=WHITE)
        d.rectangle([30 * s, 370 * s, 350 * s, 390 * s], fill=(110, 70, 50))
    return aa_layer((380, 395), f)

def put_bottom(img, spr, cx, bottom, dx=0.0, ang=0.0):
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, spr, cx - spr.width / 2 + dx, bottom - spr.height)

def q_bubble(img, t, t0, t1, x, y, r=90, col=(255, 130, 150)):
    if not (t0 <= t < t1 + 0.25): return
    p = pop_in(t, t0, 0.4); out = 1 - smooth(prog(t, t1, 0.25))
    rr = r * min(1.15, p) * out * (1 + 0.06 * math.sin(t * 9))
    if rr < 4: return
    d = ImageDraw.Draw(img)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE, outline=col, width=8)
    outlined(d, (x, y + rr * 0.06), "?", font(max(10, int(rr * 1.3)), True), col, stroke=DEEP, sw=6, anchor="mm")

def q_marks(img, t, x, y, amt, seed=1):
    if amt <= 0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        px = x + (k - 1) * 70 + 14 * math.sin(t * 3 + k); py = y - 90 * ph
        a = math.sin(math.pi * ph) * amt
        if a > 0.05:
            outlined(d, (px, py), "?", font(int(44 + 26 * a), True), CONF_COLS[(k + seed) % 6], stroke=WHITE, sw=5, anchor="mm")

def motion_arcs(img, x, y, r, a0, a1, amt, col=WHITE):
    if amt <= 0.05: return
    d = ImageDraw.Draw(img)
    for k in range(2):
        rr = r + k * 26
        d.arc([x - rr, y - rr, x + rr, y + rr], a0, a1, fill=col, width=int(7 * amt) + 1)

def drops(img, t, t0, x, y, n=8, dur=0.7, seed=1, col=(120, 200, 245)):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        vx = rng.uniform(-260, 260); vy = rng.uniform(-520, -300)
        px = x + vx * q; py = y + vy * q + 900 * q * q
        r = rng.uniform(8, 14) * (1 - 0.4 * q)
        d.ellipse([px - r, py - r * 1.3, px + r, py + r], fill=col)
        d.ellipse([px - r * 0.4, py - r * 0.8, px, py - r * 0.3], fill=WHITE)

def ripple(img, t, t0, x, y, dur=1.0):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur; d = ImageDraw.Draw(img)
    for k in range(3):
        qq = q - k * 0.15
        if qq <= 0: continue
        rx, ry = 40 + 160 * qq, 10 + 30 * qq
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=(230, 245, 255), width=max(1, int(6 * (1 - qq))))

def fly(d, x, y, t, k):
    wf = abs(math.sin(t * 40 + k))
    d.ellipse([x - 10 - 12, y - 16 - 10 * wf, x - 10 + 6, y - 4], fill=(235, 245, 255))
    d.ellipse([x + 2, y - 16 - 10 * wf, x + 26, y - 4], fill=(235, 245, 255))
    d.ellipse([x - 12, y - 9, x + 12, y + 9], fill=(60, 60, 75))
    d.ellipse([x - 7, y - 5, x - 1, y + 1], fill=WHITE); d.ellipse([x + 1, y - 5, x + 7, y + 1], fill=WHITE)
    d.ellipse([x - 5, y - 3, x - 2, y], fill=INK); d.ellipse([x + 3, y - 3, x + 6, y], fill=INK)

def poof(img, t, t0, x, y, s=1.0):
    puffs(img, t, [(t0, x, y), (t0, x - 110 * s, y + 40), (t0, x + 110 * s, y + 30), (t0 + 0.04, x - 40, y - 90 * s),
                   (t0 + 0.04, x + 60, y - 80 * s)], 1.5 * s, 0.75, (0, -60))
    twinkles(img, t, t0, (x - 220, y - 220, x + 220, y + 160), 12, 1.2, 4)

def ball(d, x, y, r=34):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 90, 90))
    d.chord([x - r, y - r, x + r, y + r], 200, 340, fill=YEL)
    d.ellipse([x - r, y - r, x + r, y + r], outline=WHITE, width=5)

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def background(theme):
    if theme == "intro":
        bg = vgrad((180, 120, 230), (255, 170, 200)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        for k in range(18):
            a0 = k * 20
            if k % 2 == 0: d.pieslice([540 - 1500, 700 - 1500, 540 + 1500, 700 + 1500], a0, a0 + 10, fill=(205, 150, 240))
        d.rectangle([0, 1110, W, H], fill=(120, 200, 120))
        d.ellipse([-200, 1040, 1280, 1190], fill=(140, 215, 130))
        flowers(d, 18, 1150, 1240, 3)
        return bg
    if theme == "peacock":
        bg = vgrad((200, 180, 245), (250, 235, 250)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 200, 520, 0.8); cloud(d, 820, 470, 0.65)
        d.rectangle([0, 1000, W, H], fill=(120, 200, 110))
        # distant topiaries + low hedges
        for x in (60, 1020):
            d.rectangle([x - 8, 900, x + 8, 1000], fill=WOOD_D)
            d.ellipse([x - 55, 780, x + 55, 920], fill=(60, 150, 80)); d.ellipse([x - 35, 700, x + 35, 800], fill=(60, 150, 80))
        d.rounded_rectangle([0, 950, W, 1010], 20, fill=(70, 160, 90))
        # stone path
        for k in range(7):
            y = 1060 + k * 32; x = 540 + (k % 2) * 40 - 20
            d.ellipse([x - 90 - k * 10, y - 14, x + 90 + k * 10, y + 14], fill=(225, 215, 200))
        flowers(d, 30, 1020, 1300, 6, ((255, 120, 190), (190, 140, 255), (255, 255, 255)))
        return bg
    if theme == "beaver":
        bg = vgrad((140, 200, 250), (215, 240, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 760, 520, 0.75)
        for k in range(12):
            x = 20 + k * 95; h = 220 + (k * 37) % 90
            d.polygon([(x, 990 - h), (x - 60, 990), (x + 60, 990)], fill=(40, 120, 80) if k % 2 else (55, 140, 90))
            d.rectangle([x - 8, 975, x + 8, 995], fill=WOOD_D)
        d.rectangle([0, 980, W, 1000], fill=(110, 170, 90))
        for j in range(160):
            y = 1000 + j; d.line([(0, y), (W, y)], fill=blend((90, 170, 230), (60, 140, 210), j / 160))
        for k in range(14):
            x = (k * 83) % W; y = 1020 + (k * 29) % 120
            d.line([(x, y), (x + 50, y)], fill=(170, 220, 250), width=4)
        for x, y in ((140, 1070), (980, 1050)):
            d.ellipse([x - 40, y - 14, x + 40, y + 14], fill=(70, 170, 90)); d.pieslice([x - 40, y - 14, x + 40, y + 14], 300, 330, fill=(90, 170, 230))
        d.rectangle([0, 1160, W, H], fill=(120, 190, 95))
        d.ellipse([-100, 1130, 1180, 1200], fill=(120, 190, 95))
        for k in range(8): d.ellipse([60 + k * 140, 1150, 110 + k * 140, 1175], fill=(150, 200, 110))
        flowers(d, 12, 1200, 1300, 8)
        return bg
    if theme == "zebra":
        bg = vgrad((255, 190, 110), (255, 235, 170)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        sun(d, 180, 620, 80, (255, 240, 150))
        d.ellipse([-300, 900, 600, 1100], fill=(225, 170, 100)); d.ellipse([400, 880, 1400, 1100], fill=(215, 160, 95))
        d.rectangle([0, 1010, W, H], fill=(230, 190, 100))
        # acacia tree (back right)
        d.polygon([(930, 1010), (950, 780), (968, 780), (990, 1010)], fill=(120, 80, 50))
        d.line([(958, 820), (880, 740)], fill=(120, 80, 50), width=14); d.line([(960, 800), (1030, 730)], fill=(120, 80, 50), width=14)
        d.ellipse([780, 670, 1100, 760], fill=(120, 150, 60)); d.ellipse([820, 640, 1060, 720], fill=(135, 165, 70))
        for k in range(16):
            x = (k * 71) % W; y = 1030 + (k * 41) % 200
            for j in range(4): d.line([(x + j * 8, y), (x + j * 8 - 6 + j * 4, y - 26)], fill=(200, 160, 70), width=4)
        for x, y in ((120, 1180), (900, 1200)):
            d.ellipse([x - 40, y - 22, x + 40, y + 16], fill=(180, 160, 140))
        return bg
    if theme == "puppy":
        bg = vgrad((130, 200, 255), (210, 240, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 640, 520, 0.85)
        # house wall + window (left back)
        d.rectangle([0, 640, 300, 1040], fill=(255, 225, 170))
        d.polygon([(-20, 650), (150, 520), (320, 650)], fill=(200, 90, 80))
        d.rectangle([70, 760, 230, 900], fill=WHITE); d.rectangle([82, 772, 218, 888], fill=(170, 215, 250))
        d.line([(150, 772), (150, 888)], fill=WHITE, width=8); d.line([(82, 830), (218, 830)], fill=WHITE, width=8)
        # tree (right back)
        d.rectangle([905, 760, 945, 1040], fill=WOOD_D)
        for dx, dy, r in ((-80, -40, 90), (60, -60, 95), (0, -150, 110)):
            d.ellipse([925 + dx - r, 780 + dy - r, 925 + dx + r, 780 + dy + r], fill=(80, 170, 95))
        d.rectangle([0, 1030, W, H], fill=(125, 205, 110))
        for k in range(6): d.ellipse([340 + k * 90, 1015, 400 + k * 90, 1050], fill=(90, 170, 85))
        flowers(d, 14, 1040, 1080, 9)
        # bone on the grass
        return bg
    if theme == "outro":
        bg = vgrad((140, 210, 255), (225, 245, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        for k, c in enumerate([(255, 120, 120), (255, 190, 90), (255, 235, 110), (130, 220, 130), (110, 180, 255), (180, 140, 240)]):
            r = 560 - k * 34
            d.arc([540 - r, 1080 - r, 540 + r, 1080 + r], 180, 360, fill=c, width=34)
        cloud(d, 120, 1010, 1.0); cloud(d, 960, 1010, 1.0)
        d.ellipse([-300, 1000, 700, 1400], fill=(130, 210, 120)); d.ellipse([400, 1010, 1400, 1420], fill=(110, 195, 105))
        d.rectangle([0, 1110, W, H], fill=(120, 200, 110))
        flowers(d, 22, 1140, 1260, 4)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- WHOSE TAIL? strip (top device)
SY = 322
BADGE_X = [470, 600, 730, 860]
STRIP = (150, 90, 200)

@functools.lru_cache(None)
def _mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 70, 984, SY + 70], 34, fill=STRIP)
    d.rounded_rectangle([108, SY - 58, 972, SY + 58], 26, fill=(248, 240, 255))
    mp = _mini_pip(80); comp(img, mp, 118, SY - mp.height / 2 - 4)
    d = ImageDraw.Draw(img)
    outlined(d, (300, SY - 20), "WHOSE", font(34, True), STRIP, stroke=WHITE, sw=4, anchor="mm")
    outlined(d, (300, SY + 22), "TAIL?", font(40, True), STRIP, stroke=WHITE, sw=4, anchor="mm")
    for k, th in enumerate(THEMES):
        x = BADGE_X[k]; et = rev_t(th)
        got = all_lit or t >= et
        active = verse_t(th) <= t
        if got:
            p = 1 if all_lit else min(1.25, pop_in(t, et, 0.4))
            r = 52 * p
            d.ellipse([x - r, SY - r, x + r, SY + r], fill=TCOL[th], outline=WHITE, width=5)
            d.ellipse([x - r * 0.8, SY - r * 0.8, x + r * 0.8, SY + r * 0.8], fill=(255, 252, 240))
            hi = head_icon(th, max(4, int(r * 1.45)))
            comp(img, hi, x - hi.width / 2, SY - hi.height / 2 + 4); d = ImageDraw.Draw(img)
            if not all_lit and et <= t < et + 0.9:
                twinkles(img, t, et, (x - 70, SY - 70, x + 70, SY + 70), 6, 0.9, k + 2); d = ImageDraw.Draw(img)
        elif active:
            r = 50 * (1 + 0.06 * math.sin(t * 6))
            d.ellipse([x - r, SY - r, x + r, SY + r], fill=(255, 255, 255), outline=TCOL[th], width=5)
            ti = tail_icon(th, 70); comp(img, ti, x - ti.width / 2, SY - ti.height / 2); d = ImageDraw.Draw(img)
            outlined(d, (x + 34, SY - 30), "?", font(34, True), TCOL[th], stroke=WHITE, sw=4, anchor="mm")
        else:
            d.ellipse([x - 48, SY - 48, x + 48, SY + 48], outline=(200, 180, 225), fill=(236, 226, 248), width=4)
            outlined(d, (x, SY + 4), "?", font(40, True), (200, 180, 225), stroke=WHITE, sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    rv = rev_t(th)
    if t < rv:
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); txt = TNAME[th]
    else:
        q = ease_back(min(1, (t - rv) / 0.45)); txt = "IT'S A " + ANAME[th]
    f = fit_font(d, txt, int(96 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = ASUB[th] if t >= rv else (QSUB if t >= line_t(th, 2) - 0.1 else SUB[th])
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"whose": (255, 130, 150), "tail?": YEL, "tail": YEL, "guess": (120, 220, 255), "with": WHITE, "pip!": PIPC, "pip": PIPC,
        "many": PEA_G, "feathers": PEA_G, "blue": (90, 150, 255), "green": (80, 210, 120), "opening": (60, 190, 170),
        "sparkly": GOLD, "screen": (60, 190, 170), "who": (255, 130, 150), "has": WHITE, "such": WHITE, "fancy": (60, 190, 170),
        "peacock": (60, 190, 170), "struts": (60, 190, 170), "along": WHITE, "trail": LIME,
        "by": WHITE, "river": AQUA, "flat": (215, 140, 80), "brown": (215, 140, 80), "slap": ORANGE, "splashes": AQUA,
        "up": AQUA, "down": AQUA, "builds": (215, 140, 80), "houses": (215, 140, 80), "out": WHITE, "of": WHITE, "sticks": (215, 140, 80),
        "beaver": (215, 140, 80), "clever": YEL, "building": (215, 140, 80), "tricks": YEL,
        "black": (190, 190, 200), "white": WHITE, "swishy": YEL, "too": YEL, "swatting": YEL, "flies": LIME, "away": LIME,
        "shoo": ORANGE, "is": WHITE, "stripy": YEL, "head": YEL, "to": WHITE, "toe": YEL, "zebra": YEL, "gallop": ORANGE,
        "off": ORANGE, "you": PINK, "go": ORANGE,
        "wiggle": (255, 130, 150), "waggle": (255, 130, 150), "side": PINK, "happy": YEL, "wags": (255, 130, 150), "far": PINK,
        "wide": PINK, "comes": WHITE, "running": ORANGE, "when": WHITE, "call": ORANGE, "puppy": (255, 130, 150),
        "let's": ORANGE, "throw": ORANGE, "ball": RED, "waggy": (255, 130, 150), "tails": YEL, "say": WHITE, "i": PINK, "love": PINK,
        "the": WHITE, "and": WHITE, "a": WHITE, "it": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), COLW.get(w.lower(), YEL))

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- shared guess choreography
PIPX, PIPS = 190, 0.72
PROP_X = 545
def pip_guess(img, t, th, extra_lift=0.0, flip=None):
    """Pip on the left: leans toward the clue (lines 1-2), shrugs + ? marks (line 3), jumps for joy (line 4)."""
    l2, rv = line_t(th, 2), rev_t(th)
    if t < l2:
        fo, lean, joy = (60 if int(t / BEAT) % 2 == 0 else 35), 7, False
    elif t < rv:
        fo, lean, joy = 120, -4 * math.sin(t * 5), False
    else:
        fo, lean, joy = (150 if int(t / BEAT) % 2 == 0 else 120), 0, True
    if flip is not None: fo = flip
    lift = 70 * pulse(t, [rv], 0.5) + extra_lift
    ret, tilt = draw_pip(img, t, PIPX, GROUND, PIPS, 16, 4, flip_override=fo, lean=lean, joy=joy, lift=lift)
    q_marks(img, t, PIPX, 860 - ret, window_amt(t, l2 - 0.2, rv - 0.1, 0.25), THEMES.index(th))
    return ret, tilt

def guess_fx(img, t, th, prop_top):
    l2, rv = line_t(th, 2), rev_t(th)
    q_bubble(img, t, l2, rv - 0.05, PROP_X + 20, prop_top - 120, 95, TCOL[th])
    if t >= rv:
        poof(img, t, rv - 0.05, PROP_X + 40, prop_top + 160, 1.2)
        burst2(img, t, rv, ANAME[th], 560, 600, TCOL[th], 1.4, 128, DEEP)
        confetti(img, t, rv, 1.8, 26, THEMES.index(th) + 3, 520)

def wobble(t, th):
    l2, rv = line_t(th, 2), rev_t(th)
    if l2 <= t < rv: return 9 * math.sin(t * 22) * min(1, (t - l2) / 0.6)
    return 0.0

# ---------------------------------------------------------------- verse 1: PEACOCK (hedge in a formal garden)
def scene_peacock(img, t):
    th = "peacock"
    v0 = verse_t(th); op = wt1(th, 1, "opening"); rv = rev_t(th)
    wob = wobble(t, th)
    if t < rv:
        peek = smooth(prog(t, v0 + 0.2, 0.8))
        fanq = smooth(prog(t, op - 0.1, 1.0))
        fanq = max(fanq, 0) * (1 - 0.12 * smooth(prog(t, line_t(th, 2) + 1.2, 1.5)) * 0)
        x = 745 - 120 * (1 - peek) + (545 - 745) * fanq + wob
        y = 1080 + (830 - 1080) * fanq
        sway = 0.04 * math.sin(t * 3) if fanq > 0.9 else 0
        draw_tail(img, th, min(1.0, fanq + sway), x, y, 0.88)
        put_bottom(img, hedge_img(), PROP_X, 1190, wob)
        if t >= op:
            twinkles(img, t, op + 0.3, (360, 560, 760, 820), 10, 1.6, 2)
    else:
        put_bottom(img, hedge_img(), PROP_X, 1190, 0)
        st = [wt1(th, 3, "struts"), wt1(th, 3, "along"), wt1(th, 3, "trail")]
        strut = smooth(prog(t, st[0], line_e(th, 3) - st[0] + 0.6))
        hop = hop_arc(t, st, 0.3, 24)
        x = 600 - 60 * strut
        pq = 1.0 if t < rv + 0.2 else 0.92 + 0.08 * math.cos(t * 4)
        draw_animal(img, t, th, x, GROUND - 10, 0.84 * min(1.1, pop_in(t, rv - 0.05, 0.45)), pq,
                    mouth=rv + 0.3 <= t < rv + 0.9, hop=hop)
    pip_guess(img, t, th)
    guess_fx(img, t, th, 800)

# ---------------------------------------------------------------- verse 2: BEAVER (stick lodge by the river)
def scene_beaver(img, t):
    th = "beaver"
    v0 = verse_t(th); rv = rev_t(th)
    slaps = [wt1(th, 1, "slap"), wt1(th, 1, "up"), wt1(th, 1, "down")]
    wob = wobble(t, th)
    tx, ty = 735, 1120
    if t < rv:
        peek = smooth(prog(t, v0 + 0.2, 0.8))
        ang = -6 + 4 * math.sin(t * 3)
        for st in slaps:
            if st - 0.35 <= t < st: ang = -6 - 34 * smooth((t - st + 0.35) / 0.3)
            elif st <= t < st + 0.12: ang = -40 + 50 * (t - st) / 0.12
            elif st + 0.12 <= t < st + 0.4: ang = 10 - 16 * (t - st - 0.12) / 0.28
        draw_tail(img, th, ang, tx - 140 * (1 - peek) + wob, ty, 0.9)
        put_bottom(img, lodge_img(), PROP_X, 1175, wob)
        for k, st in enumerate(slaps):
            drops(img, t, st, 925, 1130, 10, 0.75, k + 1)
            ripple(img, t, st, 925, 1140, 1.1)
            if st <= t < st + 0.6: burst2(img, t, st, "SLAP!" if k != 1 else "SPLASH!", 880, 900, AQUA, 0.6, 70, DEEP)
    else:
        put_bottom(img, lodge_img(), PROP_X, 1175, 0)
        chomps = [wt1(th, 3, "clever"), wt1(th, 3, "building")]
        ch = any(st <= t < st + 0.45 for st in chomps)
        sc = 0.8 * min(1.1, pop_in(t, rv - 0.05, 0.45))
        hop = hop_arc(t, [rv + 0.4, wt1(th, 3, "tricks")], 0.35, 30)
        draw_animal(img, t, th, 600, GROUND, sc, -8 + 6 * math.sin(t * 4), mouth=ch or rv + 0.3 <= t < rv + 0.8, hop=hop)
        # stick held at the beaver's teeth
        d = ImageDraw.Draw(img)
        if t >= rv + 0.3:
            sx, sy = 600 - 320 * sc + 115 * sc, GROUND - 420 * sc + 4 + 252 * sc - hop
            d.line([(sx - 110, sy + 10), (sx + 70, sy - 6)], fill=(110, 70, 40), width=20)
            d.line([(sx - 110, sy + 10), (sx + 70, sy - 6)], fill=(225, 175, 105), width=12)
            d.line([(sx - 40, sy + 4), (sx - 60, sy - 30)], fill=(225, 175, 105), width=8)
            d.ellipse([sx - 92, sy - 52, sx - 50, sy - 26], fill=(90, 200, 90)); d.ellipse([sx - 64, sy - 46, sx - 28, sy - 22], fill=(70, 180, 80))
            for st in chomps:
                if st <= t < st + 0.6:
                    rng = random.Random(int(st * 10)); q = (t - st) / 0.6
                    for k in range(6):
                        px = sx + rng.uniform(-80, 60) * (0.3 + q); py = sy - 40 * q + 300 * q * q - rng.uniform(0, 60) * q
                        d.rectangle([px - 7, py - 4, px + 7, py + 4], fill=(225, 180, 120))
        burst2(img, t, wt1(th, 3, "tricks"), "CHOMP!", 820, 880, ORANGE, 0.7, 70, DEEP)
    pip_guess(img, t, th)
    guess_fx(img, t, th, 830)

# ---------------------------------------------------------------- verse 3: ZEBRA (tall savanna grass)
def scene_zebra(img, t):
    th = "zebra"
    v0 = verse_t(th); rv = rev_t(th)
    sw = wt1(th, 0, "swishy"); shoo = word_times(th, 1, "shoo"); sv = wt1(th, 1, "swatting")
    wob = wobble(t, th)
    if t < rv:
        peek = smooth(prog(t, v0 + 0.2, 0.8))
        ang = 6 * math.sin(t * 2.5)
        for st in [sw, sv] + shoo:
            if st - 0.1 <= t < st + 0.5: ang += 38 * math.sin(math.pi * (t - st + 0.1) / 0.6) * (1 if int(st * 7) % 2 else -1)
        draw_tail(img, th, ang, 740 - 130 * (1 - peek) + wob, 950, 1.15)
        put_bottom(img, grass_img(), PROP_X, 1215, wob)
        # two cartoon flies buzz round the tail, then zoom away on "shoo"
        d = ImageDraw.Draw(img)
        if sw - 0.6 <= t < shoo[-1] + 1.2 if len(shoo) > 1 else False:
            for k in range(2):
                leave = smooth(prog(t, shoo[min(k, len(shoo) - 1)], 0.8))
                bx = 880 + 50 * math.sin(t * 5 + k * 2) + 400 * leave
                by = 1010 + 40 * math.cos(t * 6.5 + k * 2) - 420 * leave - k * 50
                if bx < 1100: fly(d, bx, by, t, k)
        for st in shoo: burst2(img, t, st, "SHOO!", 860, 870, ORANGE, 0.55, 68, DEEP)
    else:
        put_bottom(img, grass_img(), PROP_X, 1215, 0)
        gal = wt1(th, 3, "gallop"); go = wt1(th, 3, "go")
        galloping = t >= gal
        hop = abs(math.sin((t - gal) * 9)) * 26 if galloping else hop_arc(t, [rv + 0.4], 0.35, 30)
        away = smooth(prog(t, go, 1.0))
        x = 590 + 520 * away
        sc = 0.78 * min(1.1, pop_in(t, rv - 0.05, 0.45))
        draw_animal(img, t, th, x, GROUND, sc, 20 * math.sin(t * 6) if galloping else 5 * math.sin(t * 3),
                    mouth=rv + 0.3 <= t < rv + 0.8, ang=4 * math.sin((t - gal) * 9) if galloping else 0, hop=hop)
        if galloping:
            puffs(img, t, [(gal + k * 0.25, x + 120 - 300 * away * 0, GROUND - 10) for k in range(8)], 0.6, 0.8, (120, -60))
    pip_guess(img, t, th)
    guess_fx(img, t, th, 800)

# ---------------------------------------------------------------- verse 4: PUPPY (backyard kennel)
def scene_puppy(img, t):
    th = "puppy"
    v0 = verse_t(th); rv = rev_t(th)
    wags = [wt1(th, 0, "wiggle"), wt1(th, 0, "waggle"), wt1(th, 1, "wags")]
    wob = wobble(t, th)
    if t < rv:
        peek = smooth(prog(t, v0 + 0.2, 0.8))
        fast = max(window_amt(t, wags[0], line_e(th, 1), 0.3), 0.3)
        ang = -8 + 22 * math.sin(t * (6 + 12 * fast))
        tx, ty = 735 - 120 * (1 - peek) + wob, 1110
        draw_tail(img, th, ang, tx, ty, 1.0)
        motion_arcs(img, tx + 10, ty - 30, 170, 260, 330, fast * (1 if fast > 0.4 else 0))
        put_bottom(img, kennel_img(), PROP_X + 20, 1200, wob)
        hearts_up(img, t, wt1(th, 1, "happy"), 860, 1000, 1.4, 5, 3)
    else:
        put_bottom(img, kennel_img(), PROP_X + 20, 1200, 0)
        th_t = wt1(th, 3, "throw"); bl = wt1(th, 3, "ball")
        run = smooth(prog(t, bl, 0.9))
        x = 610 + 260 * run
        sc = 0.9 * min(1.1, pop_in(t, rv - 0.05, 0.45))
        hop = abs(math.sin((t - bl) * 10)) * 20 if run > 0 else hop_arc(t, [rv + 0.4], 0.35, 30)
        draw_animal(img, t, th, x, GROUND, sc, -8 + 22 * math.sin(t * 18), mouth=True, hop=hop)
        motion_arcs(img, x + 150 * sc, GROUND - 280 * sc, 120, 260, 330, 0.8)
        # Pip throws the ball: it arcs to the right and bounces
        d = ImageDraw.Draw(img)
        if t >= th_t:
            q = prog(t, th_t, 1.0)
            bx = PIPX + 60 + (900 - PIPX - 60) * q
            by = 960 - 420 * math.sin(math.pi * min(1, q)) + (0 if q < 1 else -60 * abs(math.sin((t - th_t - 1) * 6)) * math.exp(-(t - th_t - 1) * 2))
            by = min(by, GROUND - 40)
            if q >= 1: by = GROUND - 40 - 80 * abs(math.sin((t - th_t - 1) * 6)) * math.exp(-(t - th_t - 1) * 2.5)
            ball(d, bx, by)
        else:
            ball(d, PIPX + 70, 1010)
    pip_guess(img, t, th, flip=150 if wt1(th, 3, "throw") - 0.1 <= t < wt1(th, 3, "throw") + 0.4 else None)
    guess_fx(img, t, th, 820)

# ---------------------------------------------------------------- intro + outro
ICON_X = [195, 412, 628, 845]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 170), "WHOSE TAIL?", fit_font(d, "WHOSE TAIL?", int(170 * sc), 1000), YEL, stroke=DEEP, sw=16, anchor="mm")
    outlined(d, (540, 330), "Guess with Pip!", fit_font(d, "Guess with Pip!", int(100 * sc), 1000), WHITE, stroke=DEEP, sw=11, anchor="mm")
    for k, th in enumerate(THEMES):
        st = TITLE_T[k] if k < 4 else TITLE_T[3]
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        s = min(1.15, p); hop = hop_arc(t, [st], 0.35, 30)
        x, y = ICON_X[k], 590 - hop
        d.ellipse([x - 92 * s, y - 92 * s, x + 92 * s, y + 92 * s], fill=WHITE, outline=TCOL[th], width=9)
        ti = tail_icon(th, max(4, int(120 * s)))
        comp(img, ti, x - ti.width / 2, y - ti.height / 2); d = ImageDraw.Draw(img)
        outlined(d, (x + 62 * s, y - 62 * s), "?", font(max(10, int(50 * s)), True), TCOL[th], stroke=WHITE, sw=5, anchor="mm")
    joy = t >= TITLE_T[4]
    draw_pip(img, t, 540, 1225, 0.92, 18, 4, flip_override=150 if joy else (60 if t > 0.6 else None), joy=joy,
             lift=70 * pulse(t, [TITLE_T[4]], 0.5))
    q_marks(img, t, 540, 790, window_amt(t, 0.4, TITLE_T[4] - 0.1, 0.3))
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hits = {"peacock": oh["fancy"], "beaver": oh["flat"], "zebra": oh["stripy"], "puppy": oh["waggy"]}
    allhop = t >= oh["love"]
    def hp(th, h=50):
        return hop_arc(t, [hits[th]], 0.4, h) + (abs(math.sin((t - oh["love"]) * 6)) * 24 if allhop else 0)
    fan = 0.35 + 0.65 * smooth(prog(t, hits["peacock"] - 0.2, 0.6))
    draw_animal(img, t, "peacock", 330, 1060, 0.5, fan, hop=hp("peacock"))
    zsw = 30 * math.sin((t - hits["zebra"]) * 12) * window_amt(t, hits["zebra"], hits["zebra"] + 1.0, 0.2)
    draw_animal(img, t, "zebra", 790, 1060, 0.46, zsw, hop=hp("zebra"))
    bang = -6
    st = hits["beaver"]
    if st - 0.3 <= t < st: bang = -6 - 30 * (t - st + 0.3) / 0.3
    elif st <= t < st + 0.3: bang = 8
    draw_animal(img, t, "beaver", 190, GROUND + 10, 0.55, bang, hop=hp("beaver"))
    drops(img, t, st, 290, GROUND - 20, 8, 0.7, 5)
    wagf = 1.0 if t >= hits["puppy"] else 0.3
    draw_animal(img, t, "puppy", 885, GROUND + 10, 0.6, -8 + 22 * math.sin(t * (6 + 12 * wagf)), mouth=t >= hits["puppy"], hop=hp("puppy"))
    hb = 50 * pulse(t, [oh["fancy"], oh["love"]], 0.45)
    wave = t >= oh["love"]
    draw_pip(img, t, 540, GROUND, 0.76, 14, 5, flip_override=(150 if int(t / BEAT) % 2 == 0 else 120) if wave else None,
             joy=t >= oh["waggy"], lift=hb)
    for th in THEMES:
        sx = {"peacock": 330, "beaver": 190, "zebra": 790, "puppy": 885}[th]
        sy = {"peacock": 640, "beaver": 900, "zebra": 680, "puppy": 900}[th]
        if hits[th] <= t < hits[th] + 0.9:
            burst2(img, t, hits[th], {"peacock": "FANCY!", "beaver": "FLAT!", "zebra": "STRIPY!", "puppy": "WAGGY!"}[th],
                   sx, sy, TCOL[th], 0.9, 66, DEEP)
    hearts_up(img, t, oh["love"], 540, 900, 1.6, 8, 9)
    confetti(img, t, oh["you"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "TERRIFIC TAILS!", fit_font(d, "TERRIFIC TAILS!", int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")

def verse_common(img, t, th):
    draw_label(img, t, th)

SCENE_FN = {"peacock": scene_peacock, "beaver": scene_beaver, "zebra": scene_zebra, "puppy": scene_puppy}

@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def scene_frame(theme, t):
    img = bg_cached(theme).copy()
    if theme == "intro":
        scene_intro(img, t)
    elif theme in THEMES:
        SCENE_FN[theme](img, t)
        verse_common(img, t, theme)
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
