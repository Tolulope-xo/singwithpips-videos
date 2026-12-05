"""Sing with Pip #41 — "All Aboard! Pip's Train Ride" — original STORY-SONG: Pip takes the train to visit Grandpa.
Original rhyme, original tune (F major, 72 BPM, "ragtime railway": honky-tonk stride piano (bass on 1+3, chords on
2+4), syncopated 3-3-2 right-hand ragtime figures, brushed "chug-a-chug" 16ths on a snare, soft kick, wood-block
clacks on the rail joints, station-bell ding at each verse start, piano break licks at bar ends; intro hook = two-tone
steam-whistle "whoo-whoo" + accelerating chug puffs + piano glissando).
Verses I-VI7-II7-V7 (F-D7-G7-C7, the ragtime "circle"); intro Bb-C7, outro Bb-C7-F.
Format: STORY-SONG in 4 stops, no refrain. Stop 1: ticket hall, Pip gets a red-and-blue ticket from Bunny the
conductor, it is punched with a star hole, a train pulls into the station window. Stop 2: platform — three carriages
roll in and are counted 1-2-3, wait behind the yellow line, doors slide open, Pip pops up in a window seat.
Stop 3: the ride — scrolling countryside, chug puffs, cows say moo, a dark tunnel (lit windows + headlamp beam), then
out into a burst of light. Stop 4: Grandpa's town — the train toots and stops, Pip hops to Grandpa, big hug, "I love you".
NEW devices: TRAIN TRIP strip (a ticket-shaped map with 4 stops: ticket / doors / tunnel / Grandpa's house, each gets a
punched gold star as the verse ends, a mini engine moves along the dotted track, "n/4"); original steam engine (no face)
+ 3 carriages with sliding doors and window passengers; NEW character Grandpa Penguin (flat cap, white eyebrows,
moustache, red bow tie); Bunny wears a conductor's cap.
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
ICE = (120, 200, 255)
THEMES = ["ticket", "board", "ride", "arrive"]
TNAME = {"ticket": "STOP 1: TICKET", "board": "STOP 2: ALL ABOARD", "ride": "STOP 3: CHUG, CHUG!", "arrive": "STOP 4: GRANDPA!"}
TFACT = {"ticket": "a red and blue ticket", "board": "wait behind the yellow line",
         "ride": "dark tunnel, bright light!", "arrive": "big hugs for Grandpa"}
TCOL = {"ticket": (255, 140, 120), "board": (255, 215, 60), "ride": (130, 225, 140), "arrive": (255, 160, 210)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["C5", "A4", "C5", "F5", "E5", "D5", "C5"]
M2 = ["D5", "F#5", "A5", "C6", "A5", "F#5", "D5"]
M3 = ["B4", "D5", "F5", "G5", "F5", "D5", "B4"]
M4 = ["E5", "G5", "Bb5", "C6", "Bb5", "G5", "E5"]
MO1 = ["D5", "F5", "Bb5", "F5", "D5", "C5", "D5"]
MO2 = ["E5", "G5", "C6", "G5", "E5", "D5", "F5"]

VERSES = [
    ("ticket", ["Off we go to see Grand-pa,", "Here's my tick-et, red and blue,",
                "Punch! A lit-tle hole goes through,", "Choo choo! Here's the train for you!"]),
    ("board", ["One, two, three, the cars roll in,", "Wait be-hind the yel-low line,",
               "Doors slide o-pen, step in-side,", "Find my seat, the win-dow's mine!"]),
    ("ride", ["Chug, chug, chug, a-long the track,", "Cows say moo, we moo right back!",
              "In the tun-nel, dark as night,", "Out we come in-to the light!"]),
    ("arrive", ["Toot toot! Here's our sta-tion stop,", "There is Grand-pa! Hop, hop, hop!",
                "O-pen arms, a great big hug,", "Grand-pa, I love you so much!"]),
]
OUTRO = ["Trains can take us near and far,", "Toot toot! Ride in Pip's train car!"]
TITLE_WORDS = ["All", "aboard!", "Pip's", "train", "ride!"]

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

SCENES = [("intro", 0, 2), ("ticket", 2, 6), ("board", 6, 10), ("ride", 10, 14), ("arrive", 14, 18), ("outro", 18, 21)]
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

def count_times():
    return [wt1("board", 0, w) for w in ("one", "two", "three")]
def done_t(th): return min(line_e(th, 3) + 0.2, verse_e(th) - 0.5)

def outro_hits():
    return dict(trains=wt1("outro", 0, "trains"), near=wt1("outro", 0, "near"), far=wt1("outro", 0, "far"),
                toots=word_times("outro", 1, "toot"), ride=wt1("outro", 1, "ride"), car=wt1("outro", 1, "car"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "ticket"
    ev += [(wt1(th, 0, "off"), "boing"), (wt1(th, 0, "go"), "boing"), (wt1(th, 0, "grandpa"), "chimes")]
    ev += [(wt1(th, 1, "ticket"), "slide"), (wt1(th, 1, "red"), "pop"), (wt1(th, 1, "blue"), "pop")]
    ev += [(wt1(th, 2, "punch"), "click"), (wt1(th, 2, "hole"), "tink"), (wt1(th, 2, "through"), "chime")]
    ev += [(st, "toot") for st in word_times(th, 3, "choo")] + [(wt1(th, 3, "train"), "chugs"), (wt1(th, 3, "you"), "brake")]
    th = "board"
    ev += [(st, f"num{k + 1}") for k, st in enumerate(count_times())] + [(st, "clack") for st in count_times()]
    ev += [(wt1(th, 0, "in"), "brake"), (wt1(th, 1, "wait"), "pea"), (wt1(th, 1, "yellow"), "pop")]
    ev += [(wt1(th, 2, "doors"), "slide"), (wt1(th, 2, "open"), "dingdong"), (wt1(th, 2, "step"), "boing"),
           (wt1(th, 2, "inside"), "pop"), (wt1(th, 3, "seat"), "pop"), (wt1(th, 3, "mine"), "chimes")]
    th = "ride"
    ev += [(st, "chug") for st in word_times(th, 0, "chug")] + [(wt1(th, 0, "track"), "clack")]
    mo = word_times(th, 1, "moo")
    ev += [(mo[0], "moo"), (mo[-1], "moo2"), (wt1(th, 1, "back"), "giggle")]
    ev += [(wt1(th, 2, "tunnel") - 0.3, "rumble"), (wt1(th, 2, "dark"), "hoo")]
    ev += [(wt1(th, 3, "out"), "swoop"), (wt1(th, 3, "light"), "chimes")]
    th = "arrive"
    ev += [(st, "toot") for st in word_times(th, 0, "toot")] + [(wt1(th, 0, "stop"), "brake")]
    ev += [(wt1(th, 1, "grandpa"), "chime")] + [(st, "boing") for st in word_times(th, 1, "hop")]
    ev += [(wt1(th, 2, "open"), "pop"), (wt1(th, 2, "hug"), "hug"), (wt1(th, 3, "love"), "hug"), (wt1(th, 3, "much"), "chimes")]
    for th in THEMES: ev.append((done_t(th), "stamp"))
    oh = outro_hits()
    ev += [(st, "toot") for st in oh["toots"]] + [(oh["trains"], "chugs"), (oh["far"], "chime"), (oh["car"], "chimes")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(41)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def piano(m, d=0.9):
        # honky-tonk upright: two slightly detuned strings, bright decaying partials, hammer thump
        t = T(d); f = midi_f(m); y = np.zeros(len(t))
        for det in (1.0, 1.0045):
            for h in range(1, 9):
                y += (1 / h ** 1.15) * np.sin(2 * np.pi * f * det * h * t * (1 + 0.0003 * h)) * np.exp(-t * (1.8 + 0.9 * h))
        y += 0.25 * np.random.default_rng(m).standard_normal(len(t)) * np.exp(-t * 250)
        return y * np.minimum(1, t / 0.002) * np.clip((d - t) / 0.05, 0, 1) * 0.28
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 48 + 70 * np.exp(-t * 32)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 12)
    @functools.lru_cache(None)
    def brush(acc):
        t = T(0.12); x = np.random.default_rng(5).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        return x * np.exp(-t * (30 if acc else 45)) * np.minimum(1, t / 0.01)
    @functools.lru_cache(None)
    def block(f=1250):
        t = T(0.12)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 45)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 12)) * np.exp(-t * 3.5) * np.minimum(1, t * 800)
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5, sm=10):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(sm) / sm, "same") * 3
        return x * np.sin(np.pi * t / d) ** 2 * 0.35
    def chug(d=0.22):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, "same") * 2.5
        return x * np.exp(-t * 16) * np.minimum(1, t / 0.008)
    def whistle(d=0.55, f0=880):
        # steam whistle: three-note chord with a pitch scoop and breathy noise
        t = T(d); scoop = 1 - 0.05 * np.exp(-t * 18)
        y = np.zeros(len(t))
        for r in (1.0, 1.26, 1.5):
            y += np.sin(2 * np.pi * np.cumsum(f0 * r * scoop) / SR)
        br = np.convolve(rng.standard_normal(len(t)), np.ones(3) / 3, "same")
        return (y / 3 + 0.12 * br) * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.08, 0, 1)
    def moo(f0=150, d=0.85):
        t = T(d); fr = f0 * (1 + 0.15 * np.sin(np.pi * t / d)) * (1 - 0.12 * t / d)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = sum((1 / h) * np.sin(h * ph) * (1.6 if 3 <= h <= 5 else 1) for h in range(1, 10))
        return y * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.15, 0, 1) * 0.35
    def pea(d=0.45):
        t = T(d)
        return np.sin(2 * np.pi * 2900 * t) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * t))) * np.minimum(1, t / 0.01) * np.clip((d - t) / 0.05, 0, 1)
    def slidew(f0, f1, d):
        t = T(d); fr = f0 * (f1 / f0) ** (t / d)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.05, 0, 1)
    def chimes_up(st, g=0.04):
        for j, m in enumerate([84, 88, 91, 96, 100]): add(bell(m, 1.1), st + j * 0.06, g)

    CH = {"F": (57, 60, 65), "D7": (54, 60, 62), "G7": (53, 59, 62), "C7": (52, 58, 60), "Bb": (53, 58, 62)}
    RT = {"F": 41, "D7": 38, "G7": 43, "C7": 36, "Bb": 46}
    prog_ = ["Bb", "C7"] + ["F", "D7", "G7", "C7"] * 4 + ["Bb", "C7", "F"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # stride left hand: bass 1 + 3 (root, fifth), chord stabs 2 + 4
            add(piano(rt, 0.7), t0, 0.55); add(piano(rt + 12, 0.7), t0, 0.25)
            add(piano(rt + 7, 0.7), t0 + 4 * E, 0.5); add(piano(rt + 7 + 12, 0.6), t0 + 4 * E, 0.2)
            for k in (2, 6):
                for m in cm: add(piano(m, 0.45), t0 + k * E, 0.22)
            # ragtime right hand: syncopated 3-3-2 sixteenths on chord tones (soft, under the voice)
            if b >= 1:
                top = [cm[0] + 12, cm[1] + 12, cm[2] + 12, cm[0] + 24]
                for j, st16 in enumerate((0, 3, 6, 8, 11, 14)):
                    add(piano(top[j % 4], 0.35), t0 + st16 * E / 2, 0.09 if st16 in (0, 8) else 0.065)
                # train-rhythm brushes ("chug-a-chug") + kick + rail clack
                for j in range(16):
                    add(brush(j % 4 == 0), t0 + j * E / 2, 0.06 if j % 4 == 0 else 0.03)
                add(kick(), t0, 0.3); add(kick(), t0 + 4 * E, 0.22)
                add(block(1250), t0 + 7 * E, 0.05); add(block(1050), t0 + 7.5 * E, 0.04)
            if role == 3 or b in (1, 18, 19):
                # ragtime break lick at the bar end
                for j, m in enumerate((cm[2] + 12, cm[1] + 12, cm[0] + 12, cm[2] + 24)):
                    add(piano(m, 0.4), t0 + 6 * E + j * E / 2, 0.1)
            if role == 0:
                add(bell(N["A6"], 1.2), t0 - 0.05, 0.05); add(bell(N["F6"], 1.2), t0 + 0.25, 0.04)
        else:
            for j, m in enumerate((41, 53, 57, 60, 65, 69, 72, 77)): add(piano(m, 1.6), t0 + j * 0.035, 0.2)
            add(kick(), t0, 0.4)
            add(whistle(0.8, 880), t0 + 0.1, 0.05)
    # intro hook: two-tone steam whistle "whoo-whoo" + accelerating chug puffs + piano glissando
    add(whistle(0.45, 880), 0.05, 0.07); add(whistle(0.7, 880), 0.6, 0.07)
    tt = 0.2
    for j in range(10):
        add(chug(), tt, 0.12 * (0.5 + 0.05 * j)); tt += max(0.2, 0.5 - j * 0.04)
    for j, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81)): add(piano(m, 0.5), 1.45 + j * 0.05, 0.12)
    for k in range(len(TITLE_T)):
        add(glock(N["F6"] + [0, 4, 7, 9, 12][k], 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.15)
        elif kind == "tink": add(bell(N["A6"] + 12, 0.6), st, 0.08)
        elif kind == "chime": add(bell(N["C7"], 0.8), st, 0.08); add(bell(N["G7"], 0.8), st + 0.07, 0.06)
        elif kind == "chimes": chimes_up(st, 0.035)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "slide": add(whoosh(0.45, 6), st, 0.12)
        elif kind == "click":
            add(block(2400), st, 0.12); add(block(1800), st + 0.04, 0.08)
        elif kind == "toot": add(whistle(0.42, 880), st, 0.07)
        elif kind == "chugs":
            for j in range(4): add(chug(), st + j * 0.22, 0.12)
        elif kind == "chug": add(chug(0.3), st, 0.2); add(block(900), st, 0.04)
        elif kind == "clack": add(block(700), st, 0.08); add(block(650), st + 0.12, 0.06)
        elif kind == "brake": add(slidew(2300, 1900, 0.5), st, 0.015); add(whoosh(0.7, 3), st + 0.2, 0.1)
        elif kind.startswith("num"):
            k = int(kind[3:]) - 1; add(glock(N["F6"] + [0, 4, 7][k], 0.8), st, 0.09); add(bell(N["F7"] + [0, 4, 7][k], 0.6), st + 0.05, 0.04)
        elif kind == "pea": add(pea(0.5), st, 0.035)
        elif kind == "dingdong": add(bell(N["E6"], 1.0), st, 0.07); add(bell(N["C6"], 1.2), st + 0.35, 0.07)
        elif kind == "moo": add(moo(140, 0.8), st, 0.22)
        elif kind == "moo2": add(moo(230, 0.6), st, 0.16)
        elif kind == "giggle":
            for j in range(4): add(bloop(700 + 120 * j, 950 + 120 * j, 0.07), st + j * 0.085, 0.08)
        elif kind == "rumble":
            t_ = T(2.8); x = np.convolve(rng.standard_normal(len(t_)), np.ones(60) / 60, "same") * 8
            add(x * np.minimum(1, t_ / 0.4) * np.clip((2.8 - t_) / 0.6, 0, 1), st, 0.12)
        elif kind == "hoo": add(slidew(500, 420, 0.5), st, 0.03); add(slidew(480, 400, 0.6), st + 0.55, 0.03)
        elif kind == "swoop": add(whoosh(0.6, 6), st, 0.13)
        elif kind == "hug":
            for j in range(5): add(bell(N["F6"] + [0, 4, 7, 12, 16][j], 0.6), st + j * 0.05, 0.05)
        elif kind == "stamp":
            add(block(500), st, 0.1); add(bell(N["C7"], 0.9), st + 0.06, 0.06)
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

# ---------------------------------------------------------------- train (original design: steam engine without a face)
ENG_RED, ENG_DK, ENG_GOLD = (226, 62, 58), (62, 48, 72), (255, 200, 60)
CAR_COLS = {1: (70, 140, 240), 2: (60, 178, 110), 3: (255, 150, 50)}
ENG_W, CAR_W, GAP = 380, 340, 16

def wheel(d, cx, cy, r, ang, col=ENG_RED, hub=ENG_GOLD):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(45, 40, 55))
    ri = r * 0.78
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=col)
    for k in range(4):
        a = ang + k * math.pi / 4
        d.line([(cx - ri * math.cos(a), cy - ri * math.sin(a)), (cx + ri * math.cos(a), cy + ri * math.sin(a))], fill=darker(col, 55), width=max(2, int(r * 0.12)))
    d.ellipse([cx - r * 0.26, cy - r * 0.26, cx + r * 0.26, cy + r * 0.26], fill=hub)

def draw_engine(img, L, B, s, ang):
    """engine facing right; L = left x, B = rail top; returns chimney top (x, y) and headlamp (x, y)."""
    d = ImageDraw.Draw(img)
    X = lambda v: L + v * s
    Y = lambda v: B - v * s
    def R(x0, h0, x1, h1): return [X(x0), Y(h1), X(x1), Y(h0)]
    d.rounded_rectangle(R(-10, 275, 130, 300), int(8 * s), fill=ENG_DK)
    d.rectangle(R(0, 60, 120, 280), fill=ENG_RED)
    d.rectangle(R(0, 95, 120, 106), fill=ENG_GOLD)
    d.rounded_rectangle(R(25, 185, 95, 255), int(10 * s), fill=(195, 232, 255), outline=WHITE, width=max(2, int(5 * s)))
    d.ellipse(R(172, 195, 228, 250), fill=ENG_GOLD)
    d.rectangle(R(282, 210, 314, 285), fill=ENG_DK)
    d.rounded_rectangle(R(270, 280, 326, 302), int(6 * s), fill=ENG_DK)
    d.rounded_rectangle(R(110, 80, 330, 215), int(40 * s), fill=ENG_RED)
    for bx in (165, 235, 295): d.rectangle(R(bx, 80, bx + 10, 215), fill=ENG_GOLD)
    d.rounded_rectangle(R(318, 75, 362, 222), int(12 * s), fill=(70, 70, 82))
    d.ellipse(R(340, 178, 372, 210), fill=(255, 235, 120), outline=ENG_GOLD, width=max(2, int(4 * s)))
    d.rectangle(R(-5, 62, 372, 80), fill=ENG_DK)
    d.polygon([(X(330), Y(64)), (X(398), Y(14)), (X(330), Y(14))], fill=ENG_GOLD)
    for k in range(3): d.line([(X(338 + k * 16), Y(56 - k * 12)), (X(338 + k * 16), Y(14))], fill=darker(ENG_GOLD, 50), width=max(2, int(4 * s)))
    for wx, r in ((50, 28), (320, 26)): wheel(d, X(wx), Y(r), r * s, ang * 44 / r, (70, 70, 82))
    for wx in (150, 240): wheel(d, X(wx), Y(44), 44 * s, ang)
    pins = [(X(wx) + 0.55 * 44 * s * math.cos(ang), Y(44) + 0.55 * 44 * s * math.sin(ang)) for wx in (150, 240)]
    d.line(pins, fill=ENG_GOLD, width=max(3, int(9 * s)))
    for px, py in pins: d.ellipse([px - 6 * s, py - 6 * s, px + 6 * s, py + 6 * s], fill=(90, 80, 100))
    return (X(298), Y(302)), (X(362), Y(194)), (X(110), Y(290))

def draw_car(img, L, B, s, col, ang, door=0.0, win_fn=None, num=None):
    """carriage; returns its two window boxes + door center x."""
    d = ImageDraw.Draw(img)
    X = lambda v: L + v * s
    Y = lambda v: B - v * s
    def R(x0, h0, x1, h1): return [X(x0), Y(h1), X(x1), Y(h0)]
    d.rectangle(R(15, 36, 325, 54), fill=(60, 55, 70))
    for wx in (60, 110, 230, 280): wheel(d, X(wx), Y(24), 24 * s, ang * 44 / 24, (90, 90, 100), (200, 200, 210))
    d.rounded_rectangle(R(0, 50, 340, 235), int(22 * s), fill=col)
    d.rounded_rectangle(R(-8, 226, 348, 262), int(16 * s), fill=darker(col, 70))
    d.rectangle(R(0, 86, 340, 97), fill=WHITE)
    boxes = [R(28, 115, 128, 205), R(212, 115, 312, 205)]
    for bx in boxes: d.rounded_rectangle(bx, int(12 * s), fill=(205, 236, 255))
    if win_fn:
        for k, bx in enumerate(boxes): win_fn(img, bx, k)
        d = ImageDraw.Draw(img)
    for bx in boxes:
        d.rounded_rectangle(bx, int(12 * s), outline=WHITE, width=max(2, int(6 * s)))
        d.line([(bx[0] + 14 * s, bx[1] + 12 * s), (bx[0] + 34 * s, bx[1] + 12 * s)], fill=WHITE, width=max(2, int(5 * s)))
    d.rectangle(R(145, 55, 195, 215), fill=(75, 60, 85))
    o = 26 * door
    for x0, x1, sg in ((145, 170, -1), (170, 195, 1)):
        xs = sg * o
        d.rectangle(R(x0 + xs, 55, x1 + xs, 215), fill=lighter(col, 35), outline=darker(col, 40), width=max(1, int(3 * s)))
        d.rounded_rectangle(R(x0 + xs + 5, 150, x1 + xs - 5, 200), int(5 * s), fill=(205, 236, 255))
    if num is not None:
        d.ellipse([X(170) - 26 * s, Y(250) - 26 * s, X(170) + 26 * s, Y(250) + 26 * s], fill=YEL, outline=WHITE, width=max(2, int(4 * s)))
        d.text((X(170), Y(250)), str(num), font=font(max(10, int(36 * s)), True), fill=DEEP, anchor="mm")
    return boxes, X(170)

def car_left(fx, k, s): return fx - s * (ENG_W + GAP + k * CAR_W + (k - 1) * GAP)

def draw_train(img, fx, B, s, ang, cars=(1, 2, 3), door=None, win_fn=None, nums=None, engine=True):
    """train facing right with its front at fx; cars behind (to the left). Returns info dict."""
    d = ImageDraw.Draw(img)
    info = {"cars": {}}
    for k in cars:
        L = car_left(fx, k, s)
        if L > W + 20 or L + CAR_W * s < -20: continue
        d.rectangle([L + CAR_W * s - 2, B - 70 * s, L + (CAR_W + GAP) * s + 2, B - 58 * s], fill=(60, 55, 70))
        wf = (lambda im, bx, i, k=k: win_fn(im, bx, k, i)) if win_fn else None
        boxes, dx = draw_car(img, L, B, s, CAR_COLS[k], ang, (door or {}).get(k, 0.0), wf, (nums or {}).get(k))
        info["cars"][k] = (boxes, dx, L)
        d = ImageDraw.Draw(img)
    if engine:
        chim, lamp, whis = draw_engine(img, fx - ENG_W * s, B, s, ang)
        info["chim"], info["lamp"] = chim, lamp
    return info

def rails(d, y, scroll=0.0, top=(120, 110, 120), ball=(170, 160, 150)):
    d.rectangle([0, y + 6, W, y + 34], fill=ball)
    off = -(scroll % 64)
    x = off - 64
    while x < W + 64:
        d.rectangle([x, y + 8, x + 34, y + 22], fill=(130, 90, 60)); x += 64
    d.rectangle([0, y - 2, W, y + 8], fill=top)

# ---------------------------------------------------------------- characters in windows
@functools.lru_cache(maxsize=256)
def pip_small(flip, mouth, blink, joy, sc):
    spr = pip_sprite(flip, mouth, blink, joy)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def pip_in_window(img, t, box, rise=1.0, joy=False, mouth=None, dim=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in box]; w, h = x1 - x0, y1 - y0
    if w <= 2 or h <= 2: return
    sc = round(h / 215, 2)
    beat, ph = beat_info(t)
    lo = last_onset(t); singing = lo is not None and t - lo < 0.16
    if mouth is not None: singing = mouth
    blink = (t % 3.7) < 0.12
    spr = pip_small(35, singing, blink, joy, sc)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bob = -abs(math.sin(math.pi * ph)) * h * 0.05
    comp(lay, spr, w / 2 - spr.width / 2 + math.sin(math.pi * beat) * 3, h * 0.1 - 30 * sc + bob + (1 - rise) * h)
    img.alpha_composite(lay, (x0, y0))

@functools.lru_cache(maxsize=64)
def chick_small(wing, sc):
    spr = chick_img(wing)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def chick_in_window(img, t, box, wing=False, rise=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in box]; w, h = x1 - x0, y1 - y0
    sc = round(h / 150, 2); spr = chick_small(wing, sc)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    beat, ph = beat_info(t + 0.2)
    comp(lay, spr, w / 2 - spr.width / 2, h * 0.12 - abs(math.sin(math.pi * ph)) * 5 + (1 - rise) * h)
    img.alpha_composite(lay, (x0, y0))

def conductor_cap(d, x, top, s):
    box = (x - 72 * s, top + 92 * s, x + 72 * s, top + 168 * s)
    d.polygon(seg_poly(box, 180, 360), fill=(40, 50, 115))
    d.rectangle([x - 72 * s, top + 120 * s, x + 72 * s, top + 132 * s], fill=RED)
    d.ellipse([x - 15 * s, top + 124 * s, x + 95 * s, top + 144 * s], fill=(25, 25, 40))
    d.ellipse([x - 11 * s, top + 98 * s, x + 11 * s, top + 118 * s], fill=YEL)

def bunny_clip(img, x, ground, s, arms, box, hop=0.0):
    bx0, by0, bx1, by1 = [int(v) for v in box]
    lay = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
    spr = bunny_scaled(arms, round(s, 3))
    top = ground - spr.height + 6 - hop
    comp(lay, spr, x - spr.width / 2 - bx0, top - by0)
    conductor_cap(ImageDraw.Draw(lay), x - bx0, top - by0, s)
    img.alpha_composite(lay, (bx0, by0))

def draw_bunny_c(img, t, x, ground, s=1.0, arms="down", hop=0.0):
    draw_bunny(img, t, x, ground, s, arms, hop)
    conductor_cap(ImageDraw.Draw(img), x, ground - 400 * s + 6 - hop, s)

# ---------------------------------------------------------------- Grandpa Penguin (NEW original character)
GPA, GPA_B, CAP = (108, 128, 168), (250, 246, 236), (160, 112, 72)
@functools.lru_cache(None)
def grandpa_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 90, 398, cx - 15, 436), fill=ORANGE)
        ell(d, s, (cx + 15, 398, cx + 90, 436), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(15 + arms) * side
            px, py = cx + side * 105, 215
            base = [(0, 0), (side * 28, 20), (side * 50, 135), (side * 18, 145), (side * -5, 60)]
            pts = [(px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)) for x, y in base]
            poly(d, s, pts, fill=GPA)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GPA)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GPA_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GPA_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GPA_B)
        # flat cap
        ell(d, s, (cx - 104, 26, cx + 104, 112), fill=CAP)
        ell(d, s, (cx - 30, 78, cx + 130, 108), fill=darker(CAP, 30))
        for j in range(4):
            line(d, s, [(cx - 80 + j * 40, 40), (cx - 90 + j * 40, 95)], darker(CAP, 18), 4)
        ell(d, s, (cx - 10, 22, cx + 10, 38), fill=darker(CAP, 30))
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 18) * s, 124 * s, (ex + 18) * s, 152 * s], 200, 340, fill=NAVY, width=6 * s)
            else:
                ell(d, s, (ex - 18, 114, ex + 18, 154), fill=NAVY)
                ell(d, s, (ex - 3, 120, ex + 9, 132), fill="white")
            ell(d, s, (ex - 26, 100, ex + 26, 116), fill=(245, 245, 250))
        ell(d, s, (cx - 82, 166, cx - 52, 184), fill=(255, 160, 180))
        ell(d, s, (cx + 52, 166, cx + 82, 184), fill=(255, 160, 180))
        poly(d, s, [(cx - 22, 160), (cx + 22, 160), (cx, 186)], fill=ORANGE)
        ell(d, s, (cx - 42, 176, cx + 2, 198), fill=(245, 245, 250))
        ell(d, s, (cx - 2, 176, cx + 42, 198), fill=(245, 245, 250))
        if smile:
            d.arc([(cx - 24) * s, 190 * s, (cx + 24) * s, 216 * s], 20, 160, fill=(170, 40, 60), width=6 * s)
        # red bow tie
        poly(d, s, [(cx, 238), (cx - 40, 220), (cx - 40, 258)], fill=RED)
        poly(d, s, [(cx, 238), (cx + 40, 220), (cx + 40, 258)], fill=RED)
        ell(d, s, (cx - 11, 228, cx + 11, 248), fill=darker(RED, 40))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_grandpa(img, t, cx, ground, scale=0.9, joy=False, smile=False, arms=0, lean=0, lift=0, bob_amp=10):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    blink = ((t + 1.3) % 4.1) < 0.12
    shadow(img, cx, ground, 250 * scale)
    paste_rot(img, grandpa_img(joy, blink, smile, arms), cx, ground + 8 + bob - lift, math.sin(math.pi * beat) * 3 + lean, scale)

# ---------------------------------------------------------------- cows (original)
@functools.lru_cache(None)
def cow_img(mouth=False):
    w, h = 300, 220
    def f(d, s):
        OL = (90, 80, 95)
        for x in (100, 138, 205, 240):
            d.rounded_rectangle([x * s, 140 * s, (x + 22) * s, 205 * s], 8 * s, fill=WHITE, outline=OL, width=3 * s)
            d.rectangle([x * s, 194 * s, (x + 22) * s, 206 * s], fill=(70, 60, 70))
        line(d, s, [(276, 90), (292, 150)], OL, 5)
        ell(d, s, (284, 144, 300, 166), fill=(70, 60, 70))
        d.rounded_rectangle([80 * s, 68 * s, 284 * s, 172 * s], 50 * s, fill=WHITE, outline=OL, width=4 * s)
        for bx in ((150, 82, 205, 126), (228, 108, 272, 152), (108, 128, 142, 160)): ell(d, s, bx, fill=(60, 55, 66))
        ell(d, s, (160, 150, 196, 176), fill=(255, 185, 195))
        poly(d, s, [(42, 48), (52, 22), (62, 48)], fill=(250, 235, 200))
        poly(d, s, [(88, 48), (98, 22), (108, 48)], fill=(250, 235, 200))
        ell(d, s, (0, 52, 40, 76), fill=WHITE, outline=OL, width=3)
        ell(d, s, (110, 52, 150, 76), fill=WHITE, outline=OL, width=3)
        ell(d, s, (22, 36, 128, 142), fill=WHITE, outline=OL, width=4)
        ell(d, s, (60, 40, 112, 84), fill=(60, 55, 66))
        ell(d, s, (18, 100, 132, 156), fill=(255, 185, 195), outline=OL, width=3)
        ell(d, s, (46, 116, 60, 130), fill=(190, 110, 125)); ell(d, s, (90, 116, 104, 130), fill=(190, 110, 125))
        if mouth: ell(d, s, (58, 136, 92, 156), fill=(150, 50, 70))
        for ex in (52, 98):
            ell(d, s, (ex - 9, 76, ex + 9, 96), fill=INK); ell(d, s, (ex - 3, 79, ex + 3, 85), fill=WHITE)
        line(d, s, [(50, 160), (110, 160)], (200, 70, 70), 7)
        ell(d, s, (68, 158, 92, 184), fill=YEL)
    return aa_layer((w, h), f)

# ---------------------------------------------------------------- ticket + hole punch + booth
TKT_R, TKT_B, TKT_P = (235, 70, 70), (70, 130, 235), (255, 250, 235)
def ticket(img, cx, cy, s, red=1.0, blue=1.0, punched=0.0, ang=0.0):
    w, h = 300 * s, 150 * s
    lay = Image.new("RGBA", (int(w + 40), int(h + 40)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 20, 20
    d.rounded_rectangle([ox, oy, ox + w, oy + h], int(18 * s), fill=TKT_P, outline=(140, 100, 90), width=max(2, int(4 * s)))
    d.rounded_rectangle([ox + 8 * s, oy + 8 * s, ox + w / 2 - 5 * s, oy + h - 8 * s], int(12 * s), fill=blend(TKT_P, TKT_R, red))
    d.rounded_rectangle([ox + w / 2 + 5 * s, oy + 8 * s, ox + w - 8 * s, oy + h - 8 * s], int(12 * s), fill=blend(TKT_P, TKT_B, blue))
    for j in range(7):
        yy = oy + 12 * s + j * (h - 24 * s) / 6
        d.ellipse([ox + w / 2 - 3 * s, yy - 3 * s, ox + w / 2 + 3 * s, yy + 3 * s], fill=(200, 180, 170))
    for ex in (ox, ox + w):
        d.ellipse([ex - 15 * s, oy + h / 2 - 15 * s, ex + 15 * s, oy + h / 2 + 15 * s], fill=(0, 0, 0, 0))
    tc = WHITE if red > 0.5 else (210, 190, 180)
    d.text((ox + w / 4, oy + h * 0.36), "PIP", font=font(max(8, int(50 * s)), True), fill=tc, anchor="mm")
    bc = WHITE if blue > 0.5 else (210, 190, 180)
    d.text((ox + w * 0.75, oy + h * 0.34), "TO", font=font(max(8, int(30 * s)), True), fill=bc, anchor="mm")
    d.text((ox + w * 0.75, oy + h * 0.62), "GRANDPA", font=font(max(8, int(26 * s)), True), fill=bc, anchor="mm")
    if punched > 0:
        d.polygon(star_pts(ox + w * 0.25, oy + h * 0.72, 22 * s * min(1.0, punched)), fill=(0, 0, 0, 0))
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    comp(img, lay, cx - lay.width / 2, cy - lay.height / 2)

def ticket_hole(cx, cy, s): return cx - 300 * s * 0.25, cy - 75 * s + 150 * s * 0.72

def hole_punch(img, x, y, s, close):
    d = ImageDraw.Draw(img)
    gap = (8 + 40 * (1 - close)) * s
    px, py = x + 120 * s, y
    grey, dk = (170, 175, 190), (110, 115, 130)
    d.polygon([(x - 26 * s, y - gap - 30 * s), (px, py - 20 * s), (px, py + 4 * s), (x - 26 * s, y - gap)], fill=grey, outline=dk)
    d.polygon([(x - 26 * s, y + gap + 30 * s), (px, py + 20 * s), (px, py - 4 * s), (x - 26 * s, y + gap)], fill=grey, outline=dk)
    d.line([(px, py - 8 * s), (px + 170 * s, py - 14 * s - gap * 0.5)], fill=(60, 160, 220), width=int(26 * s))
    d.line([(px, py + 8 * s), (px + 170 * s, py + 14 * s + gap * 0.5)], fill=(60, 160, 220), width=int(26 * s))
    d.ellipse([px - 18 * s, py - 18 * s, px + 18 * s, py + 18 * s], fill=dk)
    d.ellipse([px - 7 * s, py - 7 * s, px + 7 * s, py + 7 * s], fill=WHITE)

def suitcase(d, x, ground, s=1.0):
    d.rounded_rectangle([x - 34 * s, ground - 118 * s, x + 34 * s, ground - 88 * s], int(12 * s), outline=(120, 70, 50), width=int(9 * s))
    d.rounded_rectangle([x - 70 * s, ground - 96 * s, x + 70 * s, ground], int(16 * s), fill=(255, 190, 60))
    d.rectangle([x - 70 * s, ground - 60 * s, x + 70 * s, ground - 50 * s], fill=(220, 140, 40))
    heart(d, x + 30 * s, ground - 30 * s, 14 * s, RED)
    d.polygon(star_pts(x - 34 * s, ground - 28 * s, 16 * s), fill=PIPC)

def wall_clock(d, x, y, r):
    d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(150, 95, 60))
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for k in range(12):
        a = k * math.pi / 6
        d.ellipse([x + r * 0.8 * math.cos(a) - 4, y + r * 0.8 * math.sin(a) - 4, x + r * 0.8 * math.cos(a) + 4, y + r * 0.8 * math.sin(a) + 4], fill=INK)
    d.line([(x, y), (x, y - r * 0.6)], fill=INK, width=6); d.line([(x, y), (x + r * 0.45, y)], fill=INK, width=6)

def house_icon(d, x, y, s, wall=(255, 205, 130), roof=RED):
    d.rectangle([x - 40 * s, y - 20 * s, x + 40 * s, y + 40 * s], fill=wall)
    d.polygon([(x - 54 * s, y - 18 * s), (x + 54 * s, y - 18 * s), (x, y - 66 * s)], fill=roof)
    d.rectangle([x - 11 * s, y + 6 * s, x + 11 * s, y + 40 * s], fill=(150, 90, 60))
    d.rectangle([x + 18 * s, y - 6 * s, x + 32 * s, y + 8 * s], fill=(130, 200, 255))

def garland(d, y, sag=40, step=95):
    pts = [(x, y + sag * math.sin(math.pi * x / W)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(150, 120, 120), width=4)
    cols = (RED, YEL, GREEN, PIPC, PINK)
    for k, x in enumerate(range(40, W, step)):
        yy = y + sag * math.sin(math.pi * x / W) + 4
        d.polygon([(x - 22, yy), (x + 22, yy), (x, yy + 44)], fill=cols[k % 5])

# ---------------------------------------------------------------- backgrounds
def hills(d, y, col, seed=2, hmin=60, hmax=160):
    rng = random.Random(seed); x = -150
    while x < W + 150:
        w2 = rng.uniform(380, 620); hh = rng.uniform(hmin, hmax)
        d.ellipse([x, y - hh, x + w2, y + hh], fill=col)
        x += w2 * 0.6
    d.rectangle([0, y, W, H], fill=col)

def town(d, y, seed=5, cols=((235, 210, 230), (215, 205, 240), (240, 220, 210))):
    rng = random.Random(seed); x = -20; k = 0
    while x < W:
        w2 = rng.uniform(90, 150); hh = rng.uniform(80, 170); c = cols[k % len(cols)]; k += 1
        d.rectangle([x, y - hh, x + w2, y], fill=c)
        d.polygon([(x - 8, y - hh), (x + w2 + 8, y - hh), (x + w2 / 2, y - hh - 50)], fill=darker(c, 25))
        for j in range(2):
            d.rectangle([x + 18 + j * (w2 - 50), y - hh + 30, x + 36 + j * (w2 - 50), y - hh + 52], fill=lighter(c, 20))
        x += w2 + rng.uniform(10, 40)

def platform(d, y=1040, line_y=1085, col=(206, 204, 216), glow_=0.0):
    d.rectangle([0, y, W, H], fill=col)
    for xx in range(-40, W + 80, 120): d.line([(xx, y + 20), (xx - 60, H)], fill=darker(col, 14), width=3)
    d.rectangle([0, y, W, y + 14], fill=(245, 245, 250))
    yc = blend((255, 210, 40), (255, 250, 180), glow_)
    d.rectangle([0, line_y, W, line_y + 22], fill=yc)

def canopy(d, y=400, col=(90, 150, 120)):
    d.rectangle([0, y, W, y + 50], fill=col)
    for x in range(0, W + 60, 60): d.ellipse([x - 30, y + 30, x + 30, y + 74], fill=col)
    for x in (40, W - 40): d.rectangle([x - 12, y + 50, x + 12, 1045], fill=darker(col, 20))

PLAT_B = 1010

def background(theme):
    if theme == "intro":
        bg = vgrad((255, 200, 205), (190, 225, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 820, 640, 220, (255, 240, 200), 110, 6); d = ImageDraw.Draw(bg)
        d.ellipse([770, 590, 870, 690], fill=(255, 236, 170))
        hills(d, 930, (190, 225, 200), 3, 50, 120)
        town(d, 975, 7)
        rails(d, PLAT_B)
        platform(d)
        return bg
    if theme == "ticket":
        bg = vgrad((255, 238, 214), (255, 222, 196)).convert("RGBA"); d = ImageDraw.Draw(bg)
        # long station window band showing the track outside
        sky = vgrad((150, 210, 255), (225, 242, 255), W, 190).convert("RGBA"); sd = ImageDraw.Draw(sky)
        cloud(sd, 260, 50, 0.55); cloud(sd, 820, 40, 0.45)
        hills(sd, 150, (170, 215, 170), 9, 20, 50)
        rails(sd, 165)
        bg.alpha_composite(sky, (0, 425))
        d.rectangle([0, 410, W, 428], fill=(255, 250, 240)); d.rectangle([0, 612, W, 640], fill=(255, 250, 240))
        for x in (270, 540, 810): d.rectangle([x - 8, 425, x + 8, 615], fill=(255, 250, 240))
        d.rectangle([0, 1150, W, H], fill=(235, 220, 205))
        for j, yy in enumerate(range(1150, H, 70)):
            for i, xx in enumerate(range(-35 * (j % 2), W, 70)):
                if (i + j) % 2 == 0: d.rectangle([xx, yy, xx + 70, yy + 70], fill=(226, 210, 196))
        wall_clock(d, 110, 720, 58)
        # ticket booth
        d.rectangle([650, 660, 1060, 1215], fill=(185, 120, 72))
        d.rectangle([700, 740, 1010, 930], fill=(255, 228, 180))
        d.rectangle([680, 925, 1030, 958], fill=(140, 88, 50))
        for x0 in (690, 870): d.rounded_rectangle([x0, 990, x0 + 150, 1180], 14, outline=(150, 95, 55), width=8)
        d.rounded_rectangle([630, 650, 1080, 728], 18, fill=RED)
        d.text((855, 690), "TICKETS", font=font(54, True), fill=WHITE, anchor="mm")
        return bg
    if theme == "board":
        bg = vgrad((170, 220, 255), (236, 248, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 260, 560, 0.8); cloud(d, 860, 520, 0.6)
        hills(d, 930, (175, 220, 180), 4, 40, 110)
        town(d, 985, 11)
        rails(d, PLAT_B)
        canopy(d)
        return bg
    if theme == "ride":
        bg = vgrad((140, 205, 255), (226, 244, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 880, 520, 170, (255, 245, 200), 110, 6); d = ImageDraw.Draw(bg)
        d.ellipse([835, 475, 925, 565], fill=(255, 230, 110))
        hills(d, 720, (170, 200, 230), 6, 50, 120)
        hills(d, 790, (150, 205, 150), 8, 30, 70)
        d.rectangle([0, 790, W, 1190], fill=(140, 205, 120))
        d.rectangle([0, 1215, W, H], fill=(110, 180, 100))
        return bg
    if theme == "arrive":
        bg = vgrad((255, 205, 170), (255, 238, 220)).convert("RGBA"); d = ImageDraw.Draw(bg)
        hills(d, 930, (220, 210, 170), 12, 40, 100)
        town(d, 985, 3, ((255, 225, 200), (250, 210, 220), (235, 225, 190)))
        # Grandpa's town station building
        d.rectangle([560, 640, 1080, 1000], fill=(255, 240, 205))
        d.polygon([(530, 645), (1110, 645), (1020, 560), (620, 560)], fill=(200, 80, 70))
        d.polygon([(760, 562), (880, 562), (820, 500)], fill=(200, 80, 70))
        wall_clock(d, 820, 600, 34)
        for x0 in (600, 860):
            d.rounded_rectangle([x0, 720, x0 + 120, 860], 50, fill=(170, 215, 250), outline=WHITE, width=8)
            d.rectangle([x0 - 6, 860, x0 + 126, 892], fill=(170, 110, 70))
            for j in range(5): d.ellipse([x0 + j * 28 - 4, 846, x0 + j * 28 + 20, 870], fill=[RED, YEL, PINK, (255, 150, 60), BUNC][j])
        d.rounded_rectangle([760, 700, 1080, 1000], 0, fill=(255, 240, 205))
        d.rounded_rectangle([745, 700, 760, 1000], 0, fill=(235, 215, 180))
        garland(d, 420, 35)
        rails(d, PLAT_B)
        # station sign
        d.rectangle([150, 660, 162, 790], fill=(120, 80, 60)); d.rectangle([398, 660, 410, 790], fill=(120, 80, 60))
        d.rounded_rectangle([110, 600, 450, 690], 18, fill=(40, 90, 150), outline=WHITE, width=6)
        d.text((280, 645), "GRANDPA'S TOWN", font=font(36, True), fill=WHITE, anchor="mm")
        return bg
    if theme == "outro":
        bg = vgrad((255, 190, 210), (205, 195, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 540, 700, 260, (255, 235, 210), 110, 6); d = ImageDraw.Draw(bg)
        hills(d, 820, (215, 200, 245), 13, 60, 130)
        # viaduct
        d.rectangle([0, 905, W, 935], fill=(200, 150, 130))
        for x in range(60, W, 190): d.rounded_rectangle([x - 60, 935, x + 60, 1040], 0, fill=(200, 150, 130))
        for x in range(155, W, 190): d.ellipse([x - 38, 960, x + 38, 1040], fill=(205, 195, 245))
        d.rectangle([0, 1040, W, H], fill=(160, 210, 140))
        rails(d, 900)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- TRAIN TRIP strip (top device)
STX = [220, 395, 570, 745]
SY = 318

def mini_icon(img, k, x, y, lit):
    d = ImageDraw.Draw(img)
    a = 1.0 if lit else 0.45
    def c(col): return blend((95, 110, 170), col, a)
    if k == 0:
        d.rounded_rectangle([x - 34, y - 20, x + 34, y + 20], 6, fill=c(TKT_P))
        d.rectangle([x - 30, y - 16, x - 2, y + 16], fill=c(TKT_R)); d.rectangle([x + 2, y - 16, x + 30, y + 16], fill=c(TKT_B))
    elif k == 1:
        d.rounded_rectangle([x - 36, y - 26, x + 36, y + 20], 8, fill=c(CAR_COLS[1]))
        d.rectangle([x - 8, y - 20, x + 8, y + 18], fill=c((75, 60, 85)))
        d.rectangle([x - 30, y - 18, x - 14, y - 4], fill=c((205, 236, 255))); d.rectangle([x + 14, y - 18, x + 30, y - 4], fill=c((205, 236, 255)))
        for wx in (-22, 22): d.ellipse([x + wx - 8, y + 16, x + wx + 8, y + 32], fill=c((70, 70, 82)))
    elif k == 2:
        d.pieslice([x - 38, y - 34, x + 38, y + 42], 180, 360, fill=c((150, 140, 140)))
        d.rectangle([x - 38, y + 4, x + 38, y + 28], fill=c((150, 140, 140)))
        d.pieslice([x - 22, y - 16, x + 22, y + 28], 180, 360, fill=c((40, 35, 60)))
        d.rectangle([x - 22, y + 6, x + 22, y + 28], fill=c((40, 35, 60)))
    else:
        house_icon(d, x, y + 6, 0.55, c((255, 205, 130)), c(RED))

def draw_strip(img, t, all_lit=False):
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
    pd.rounded_rectangle([110, SY - 68, 970, SY + 68], 40, fill=(30, 50, 120, 150))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    for x in range(STX[0], STX[3], 22): d.line([(x, SY), (x + 11, SY)], fill=(220, 230, 255), width=5)
    dts = [done_t(th) for th in THEMES]
    n = 4 if all_lit else sum(t >= x for x in dts)
    for k in range(4):
        x = STX[k]; lit = k < n
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 50 * (1 + 0.15 * pul)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=(255, 246, 228) if lit else (70, 90, 160), outline=WHITE if lit else (130, 150, 210), width=5)
        mini_icon(img, k, x, SY - 4, lit); d = ImageDraw.Draw(img)
        if lit:
            p = pop_in(t, dts[k], 0.4) if not all_lit else 1.0
            if p > 0:
                d.polygon(star_pts(x + 36, SY - 34, 22 * min(1.15, p)), fill=YEL, outline=(200, 130, 20))
    # mini engine travelling along the dotted track
    pos = 0.0 if all_lit else sum(smooth(prog(t, dts[k], 0.8)) for k in range(3))
    if all_lit: pos = 3.0
    ex = STX[0] + pos * (STX[1] - STX[0]); ey = SY + 50
    d.rounded_rectangle([ex - 26, ey - 18, ex + 18, ey + 6], 6, fill=ENG_RED)
    d.rectangle([ex - 26, ey - 30, ex - 6, ey - 12], fill=ENG_RED)
    d.rectangle([ex + 6, ey - 30, ex + 14, ey - 16], fill=ENG_DK)
    for wx in (-16, 8): d.ellipse([ex + wx - 7, ey, ex + wx + 7, ey + 14], fill=ENG_DK)
    np_ = int(84 * (1 + 0.25 * (pulse(t, dts, 0.4) if not all_lit else 0)))
    outlined(d, (880, SY - 12), f"{n}/4", font(min(np_, 96) - 10, True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (880, SY + 44), "TRAIN TRIP", font(22, True), (200, 230, 255), stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(104 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TFACT[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 54, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def big_number(img, t, st, num, x, y, col=YEL, dur=0.9, size=150):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    sc = ease_back(min(1, q / 0.3))
    d = ImageDraw.Draw(img)
    outlined(d, (x, y - 40 * q), str(num), font(max(10, int(size * sc)), True), col, stroke=WHITE, sw=10, anchor="mm")

# ---------------------------------------------------------------- lyrics
TR = (255, 120, 100)
COLW = {"off": PIPC, "go": PIPC, "grandpa": (255, 150, 200), "ticket": TR, "red": RED, "blue": BLUE,
        "punch": (255, 170, 60), "hole": (255, 170, 60), "through": (255, 170, 60), "choo": TR, "train": TR,
        "one": YEL, "two": YEL, "three": YEL, "cars": TR, "roll": TR, "wait": (255, 150, 60), "yellow": YEL,
        "line": YEL, "doors": (120, 200, 255), "slide": (120, 200, 255), "open": (120, 200, 255), "step": PIPC,
        "inside": PIPC, "seat": PIPC, "window's": (120, 200, 255), "mine": PIPC, "chug": (130, 225, 140),
        "track": (130, 225, 140), "cows": WHITE, "moo": WHITE, "back": WHITE, "tunnel": (190, 170, 255),
        "dark": (190, 170, 255), "night": (190, 170, 255), "out": YEL, "light": YEL, "toot": TR, "station": TR,
        "stop": TR, "hop": PIPC, "arms": (255, 150, 200), "hug": (255, 150, 200), "love": (255, 120, 170),
        "much": (255, 120, 170), "trains": TR, "near": (130, 225, 140), "far": (130, 225, 140), "ride": TR,
        "car": TR, "pip's": PIPC, "aboard": TR, "all": TR}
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

def pip_at(img, t, flip=None, joy=False, lift=0, dx=0, lean=0, ground=PG, mouth=None, scale=PS):
    return draw_pip(img, t, PX + dx, ground, scale, flip_override=flip, joy=joy, lift=lift, lean=lean, mouth=mouth)

def hop_arc(t, times, dur=0.38, h=60):
    v = 0.0
    for st in times:
        if st - 0.08 <= t < st - 0.08 + dur: v = max(v, h * math.sin(math.pi * (t - st + 0.08) / dur))
    return v

TK_C, TK_S = (515, 745), 1.0
def scene_ticket(img, t):
    th = "ticket"; d = ImageDraw.Draw(img)
    off, go, gpa = wt1(th, 0, "off"), wt1(th, 0, "go"), wt1(th, 0, "grandpa")
    tk, red, blue = wt1(th, 1, "ticket"), wt1(th, 1, "red"), wt1(th, 1, "blue")
    punch, hole, through = wt1(th, 2, "punch"), wt1(th, 2, "hole"), wt1(th, 2, "through")
    choos = word_times(th, 3, "choo"); train_t, you = wt1(th, 3, "train"), wt1(th, 3, "you")
    # train arrives in the station window band (clipped)
    band = Image.new("RGBA", (W, 188), (0, 0, 0, 0))
    t0 = choos[0] - 0.3; t1 = you + 0.1
    q = prog(t, t0, t1 - t0); e = 1 - (1 - q) ** 2
    fx = -40 + (1000 + 40) * e
    ems = []
    if t >= t0 - 0.05:
        info = draw_train(band, fx, 165, 0.5, fx / 22, (1, 2, 3))
        for k, st in enumerate([choos[0], choos[-1], train_t] + [t0 + 0.4 * j for j in range(1, 6)]):
            qq = prog(st, t0, t1 - t0); fxx = -40 + 1040 * (1 - (1 - qq) ** 2)
            ems.append((st, fxx - ENG_W * 0.5 + 298 * 0.5, 425 + 165 - 302 * 0.5))
        img.alpha_composite(band, (0, 425))
        puffs(img, t, [e_ for e_ in ems if e_[0] <= t], 0.55, 1.2, (-80, -120))
    d = ImageDraw.Draw(img)
    # booth window: Bunny the conductor
    bunny_clip(img, 855, 1010, 0.8, "up" if pulse(t, [punch], 0.5) > 0.1 or t >= you else "down", (700, 740, 1010, 926),
               20 * pulse(t, [red, blue, you], 0.4))
    d = ImageDraw.Draw(img)
    d.rectangle([680, 925, 1030, 958], fill=(140, 88, 50))
    suitcase(d, 470, 1205, 0.9)
    # thought bubble with Grandpa
    ba = window_amt(t, gpa - 0.15, tk - 0.2, 0.25)
    if ba > 0:
        bx, by, br = 560, 560, 120 * ba
        for j, (xx, yy, rr) in enumerate(((330, 790, 14), (370, 730, 20), (430, 670, 28))):
            d.ellipse([xx - rr * ba, yy - rr * ba, xx + rr * ba, yy + rr * ba], fill=WHITE)
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE, outline=(200, 200, 230), width=5)
        if ba > 0.3:
            g = grandpa_img(True, False, True, 0, 1.0)
            g = g.resize((int(g.width * 0.5 * ba), int(g.height * 0.5 * ba)), Image.LANCZOS)
            comp(img, g, bx - g.width / 2, by - g.height / 2 + 6)
        hearts_up(img, t, gpa + 0.1, bx, by - 30, 1.2, 4, 3)
        d = ImageDraw.Draw(img)
    # the ticket
    if t >= tk - 0.05:
        qq = smooth(prog(t, tk - 0.05, 0.5))
        cx = 850 + (TK_C[0] - 850) * qq; cy = 880 + (TK_C[1] - 880) * qq - 120 * math.sin(math.pi * qq)
        s = 0.3 + (TK_S - 0.3) * qq
        rr = smooth(prog(t, red - 0.05, 0.25)); bb = smooth(prog(t, blue - 0.05, 0.25))
        pp = ease_back(prog(t, punch, 0.3)) if t >= punch else 0
        wob = 4 * math.sin(t * 3) * qq
        sq = 1 + 0.1 * pulse(t, [red, blue], 0.3)
        ticket(img, cx, cy, s * sq, rr, bb, pp, wob)
        hx, hy = ticket_hole(TK_C[0], TK_C[1], TK_S)
        if punch - 0.45 <= t < through + 0.5:
            app = smooth(prog(t, punch - 0.45, 0.3)) * (1 - smooth(prog(t, through + 0.2, 0.3)))
            close = pulse(t, [punch - 0.05], 0.3)
            hole_punch(img, hx + (1 - app) * 400, hy, 0.8, close)
        if t >= hole - 0.05:
            glow(img, hx, hy, 46, (255, 240, 150), int(150 * (0.4 + 0.6 * pulse(t, [hole, through], 0.5))), 4)
        twinkles(img, t, through, (hx - 90, hy - 90, hx + 90, hy + 90), 8, 1.2, 4)
    # Pip
    lift = hop_arc(t, [off, go], 0.38, 50)
    joy = (gpa <= t < gpa + 1.0) or t >= train_t
    flip = None
    if gpa - 0.1 <= t < gpa + 0.8: flip = 120
    if tk + 0.2 <= t < punch - 0.2: flip = 60
    if t >= train_t - 0.1: flip = 120 if int(t / (2 * E)) % 2 == 0 else 150
    pip_at(img, t, flip=flip, joy=joy, lift=lift + 16 * pulse(t, [you], 0.45), lean=-8 * window_amt(t, punch - 0.3, through, 0.2))
    burst(img, t, go, "LET'S GO!", 640, 840, PIPC, 0.8, 84)
    burst(img, t, red, "RED!", 330, 600, RED, 0.6, 96)
    burst(img, t, blue, "BLUE!", 720, 600, BLUE, 0.6, 96)
    burst2(img, t, punch, "CLICK!", 720, 590, WHITE, 0.7, 104, stroke=DEEP)
    for k, st in enumerate(choos):
        burst2(img, t, st, "CHOO!", [300, 760][k % 2], 690, WHITE, 0.6, 100, stroke=TR)
    burst(img, t, you, "HERE IT IS!", 560, 900, TR, 1.0, 84)
    draw_label(img, t, th)

B_FX0, B_FX1 = -60, 1456
def board_fx(t):
    th = "board"; t0 = verse_t(th) - 0.1; t1 = we1(th, 0, "in") + 0.15
    q = prog(t, t0, t1 - t0)
    return B_FX0 + (B_FX1 - B_FX0) * (1 - (1 - q) ** 2.2)

def scene_board(img, t):
    th = "board"
    cts = count_times(); in_t = wt1(th, 0, "in")
    wait, yel, line_ = wt1(th, 1, "wait"), wt1(th, 1, "yellow"), wt1(th, 1, "line")
    doors, open_, step, inside = wt1(th, 2, "doors"), wt1(th, 2, "open"), wt1(th, 2, "step"), wt1(th, 2, "inside")
    seat, window, mine = wt1(th, 3, "seat"), wt1(th, 3, "window's"), wt1(th, 3, "mine")
    d = ImageDraw.Draw(img)
    platform(d, glow_=pulse(t, [wait, yel, line_], 0.5) + 0.0)
    fx = board_fx(t)
    door = {3: smooth(prog(t, doors - 0.1, 0.5))}
    in_win = t >= seat - 0.35
    rise = smooth(prog(t, seat - 0.35, 0.4))
    def wf(im, box, k, i):
        if k == 3 and i == 1 and in_win:
            pip_in_window(im, t, box, rise, joy=t >= mine, mouth=None)
    nums = {k: k for k, st in zip((1, 2, 3), cts) if t >= st}
    info = draw_train(img, fx, PLAT_B, 1.0, (fx - B_FX0) / 44, (1, 2, 3), door, wf, nums)
    # puffs while rolling in
    ems = []
    for j in range(12):
        st = verse_t(th) - 0.1 + j * 0.3
        if st > in_t: break
        ems.append((st, board_fx(st) - ENG_W + 298, PLAT_B - 302))
    puffs(img, t, [e for e in ems if e[0] <= t], 1.0, 1.4, (-140, -200))
    d = ImageDraw.Draw(img)
    # counting numbers follow the carriages
    for k, st in enumerate(cts):
        L = car_left(fx, k + 1, 1.0)
        big_number(img, t, st, k + 1, L + 170, 640, YEL, 1.0, 150)
    if wait - 0.1 <= t < open_:
        a = window_amt(t, wait - 0.1, open_ - 0.3, 0.2)
        if a > 0.5:
            d.polygon([(640, 1150), (660, 1100), (680, 1150)], fill=(255, 150, 60))
    # Bunny the conductor on the platform
    bh = 30 * pulse(t, [wait, mine], 0.45)
    draw_bunny_c(img, t, 880, 1212, 0.75, "up" if (wait - 0.1 <= t < line_ + 0.4) or t >= mine else "down", bh)
    d = ImageDraw.Draw(img)
    if wait - 0.05 <= t < wait + 0.6:
        d.ellipse([940, 1030 - bh, 966, 1050 - bh], fill=(200, 200, 210))
    # Pip: waits behind the line, then steps into carriage 3
    dc = info["cars"].get(3, (None, 178, 0))[1]
    if t < step - 0.05:
        lean = -9 * window_amt(t, wait - 0.1, line_ + 0.3, 0.2)
        flip = 60 if (wait - 0.1 <= t < line_ + 0.3) else (120 if pulse(t, cts, 0.4) > 0.3 else None)
        pip_at(img, t, flip=flip, lean=lean, joy=t >= open_, lift=16 * pulse(t, cts, 0.4))
    elif t < inside + 0.25:
        q = smooth(prog(t, step - 0.05, inside + 0.25 - step + 0.05))
        x = PX + (dc - PX) * q; g = PG + (PLAT_B + 4 - PG) * q
        draw_pip(img, t, x, g, PS * (1 - 0.42 * q), flip_override=120, joy=True, lift=50 * math.sin(math.pi * min(1, q * 1.4)))
    d = ImageDraw.Draw(img)
    if t >= window - 0.1 and 3 in info["cars"]:
        bx = info["cars"][3][0][1]
        glow(img, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, 110, (255, 240, 170), int(70 * (0.5 + 0.5 * pulse(t, [window, mine], 0.5))), 4)
        twinkles(img, t, mine, (bx[0] - 60, bx[1] - 60, bx[2] + 60, bx[3] + 40), 9, 1.3, 7)
    burst2(img, t, wait, "WAIT HERE!", 600, 880, YEL, 1.0, 92, stroke=DEEP)
    burst(img, t, open_, "DING DONG!", 560, 620, (120, 200, 255), 0.8, 84)
    burst(img, t, step, "HOP IN!", 520, 860, PIPC, 0.7, 92)
    burst2(img, t, mine, "MY SEAT!", 560, 600, WHITE, 1.0, 100, stroke=PIPC)
    draw_label(img, t, th)

R_FX, R_B, R_S, R_V = 1050, 1188, 1.15, 330
def scene_ride(img, t):
    th = "ride"
    chugs = word_times(th, 0, "chug"); track = wt1(th, 0, "track")
    cows = wt1(th, 1, "cows"); moos = word_times(th, 1, "moo"); back = wt1(th, 1, "back")
    tun, dark, night = wt1(th, 2, "tunnel"), wt1(th, 2, "dark"), wt1(th, 2, "night")
    out, light = wt1(th, 3, "out"), wt1(th, 3, "light")
    d = ImageDraw.Draw(img)
    sc = t * R_V
    # drifting clouds, trees, fence, then rails
    for k in range(3):
        cloud(d, (300 + 420 * k - t * 18) % 1400 - 160, 560 + 40 * (k % 2), 0.7, (250, 252, 255))
    for k in range(5):
        x = (180 + 330 * k - sc * 0.35) % 1650 - 200
        tree(d, x, 800, 0.42, (70, 160, 90))
    off = -(sc * 0.8 % 90)
    d.rectangle([0, 812, W, 820], fill=(190, 140, 95))
    for x in range(int(off) - 90, W + 90, 90): d.rectangle([x, 790, x + 10, 842], fill=(170, 120, 80))
    # cows stroll past
    for k in range(2):
        cx = 1250 + 280 * k - 190 * (t - (cows - 1.4))
        if -200 < cx < W + 200:
            mo = (moos[0] - 0.05 <= t < moos[0] + 0.55) or (back <= t < back + 0.3)
            spr = cow_img(mo)
            sc_ = 0.62
            spr = spr.resize((int(spr.width * sc_), int(spr.height * sc_)), Image.LANCZOS)
            comp(img, spr, cx - spr.width / 2, 852 - spr.height)
            if k == 0: burst2(img, t, moos[0], "MOO!", cx - 30, 640, WHITE, 0.8, 92, stroke=(90, 80, 95))
    d = ImageDraw.Draw(img)
    rails(d, R_B, sc)
    bounce = 3 * math.sin(t * 2 * math.pi * 2.4)
    in_tun = lambda: None
    wins = {}
    def wf(im, box, k, i):
        wins[(k, i)] = box
        if k == 1 and i == 1:
            pip_in_window(im, t, box, 1.0, joy=(back <= t < back + 0.8) or t >= light,
                          mouth=True if (moos[-1] - 0.05 <= t < moos[-1] + 0.5) else None)
        elif k == 1 and i == 0:
            chick_in_window(im, t, box, wing=(t >= light) or (back <= t < back + 0.6))
        elif k == 2 and i == 1:
            x0, y0, x1, y1 = box
            bunny_clip(im, (x0 + x1) / 2, y1 + 120, 0.62, "down", box)
    pre_info = draw_train(img, R_FX, R_B + bounce, R_S, sc / 44, (1, 2), None, wf)
    chim = pre_info["chim"]; lamp = pre_info["lamp"]
    ems = [(st, chim[0], chim[1]) for st in chugs]
    ems += [(verse_t(th) + j * 0.55, chim[0], chim[1]) for j in range(14)]
    puffs(img, t, [e for e in ems if e[0] <= t], 1.1, 1.3, (-300, -150))
    # tunnel: darkness sweeps in from the right, then light returns from the right
    e_in = W + 120 - (W + 300) * smooth(prog(t, tun - 0.35, 0.55))
    e_out = W + 120 - (W + 300) * smooth(prog(t, out - 0.15, 0.55))
    if e_in < e_out and t < out + 1.0:
        pre = img.copy()
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        if min(W, e_out) > max(0, e_in):
            ld.rectangle([max(0, e_in), 400, min(W, e_out), 1250], fill=(18, 20, 48, 232))
        img.alpha_composite(lay)
        # lit carriage windows
        for (k, i), box in wins.items():
            x0, y0, x1, y1 = [int(v) for v in box]
            if x1 > e_in and x0 < e_out and x0 >= 0 and x1 <= W:
                crop = pre.crop((x0, y0, x1, y1))
                tint = Image.new("RGBA", crop.size, (255, 220, 120, 60))
                crop.alpha_composite(tint)
                glow(img, (x0 + x1) / 2, (y0 + y1) / 2, 100, (255, 220, 130), 70, 4)
                img.alpha_composite(crop, (x0, y0))
        # headlamp beam
        if e_in < lamp[0] < e_out:
            bl = Image.new("RGBA", img.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
            bd.polygon([(lamp[0], lamp[1] - 8), (W, lamp[1] - 120), (W, lamp[1] + 140), (lamp[0], lamp[1] + 8)], fill=(255, 240, 160, 90))
            img.alpha_composite(bl)
            glow(img, lamp[0], lamp[1], 50, (255, 240, 170), 160, 4)
        # stone tunnel mouths at the edges
        d = ImageDraw.Draw(img)
        for ex in (e_in, e_out):
            if -80 < ex < W + 80:
                d.rectangle([ex - 36, 640, ex + 36, R_B + 8], fill=(150, 140, 135))
                for j in range(8):
                    yy = 650 + j * 70
                    d.rectangle([ex - 36, yy, ex + 36, yy + 6], fill=(120, 110, 108))
                    d.line([(ex + (12 if j % 2 else -12), yy), (ex + (12 if j % 2 else -12), yy + 70)], fill=(120, 110, 108), width=5)
                d.ellipse([ex - 120, 560, ex + 120, 700], fill=(90, 160, 90))
        if dark - 0.1 <= t < out:
            stars_twk = random.Random(5)
            for j in range(14):
                x, y = stars_twk.uniform(80, 1000), stars_twk.uniform(460, 820)
                if e_in < x < e_out:
                    r = 6 + 6 * (0.5 + 0.5 * math.sin(t * 5 + j))
                    sparkle4(d, x, y, r, (200, 210, 255))
    # out into the light
    if light - 0.1 <= t < light + 1.4:
        q = prog(t, light - 0.1, 1.5)
        rl = Image.new("RGBA", img.size, (0, 0, 0, 0)); rd = ImageDraw.Draw(rl)
        for j in range(12):
            a = j * math.pi / 6 + t * 0.6
            rd.polygon([(880, 520), (880 + 900 * math.cos(a - 0.08), 520 + 900 * math.sin(a - 0.08)),
                        (880 + 900 * math.cos(a + 0.08), 520 + 900 * math.sin(a + 0.08))], fill=(255, 245, 170, int(110 * math.sin(math.pi * q))))
        img.alpha_composite(rl)
        twinkles(img, t, light, (200, 450, 1000, 900), 14, 1.4, 21)
    for k, st in enumerate(chugs):
        burst2(img, t, st, "CHUG!", [560, 700, 840][k], [620, 580, 620][k], WHITE, 0.6, 96, stroke=(70, 150, 90))
    burst2(img, t, moos[-1], "MOO!", 500, 700, WHITE, 0.8, 96, stroke=PIPC)
    burst2(img, t, dark, "OOOH!", 560, 640, (200, 200, 255), 1.0, 100, stroke=DEEP)
    burst(img, t, light, "HELLO, SUN!", 540, 700, YEL, 1.2, 88)
    draw_label(img, t, th)

A_FX1 = 776
def arrive_fx(t):
    th = "arrive"; t0 = verse_t(th) - 0.15; t1 = we1(th, 0, "stop") + 0.1
    q = prog(t, t0, t1 - t0)
    return -420 + (A_FX1 + 420) * (1 - (1 - q) ** 2.2)

def scene_arrive(img, t):
    th = "arrive"
    toots = word_times(th, 0, "toot"); stop = wt1(th, 0, "stop")
    there, gpa = wt1(th, 1, "there"), wt1(th, 1, "grandpa"); hops = word_times(th, 1, "hop")
    open_, hug = wt1(th, 2, "open"), wt1(th, 2, "hug")
    gpa2, love, much = wt1(th, 3, "grandpa"), wt1(th, 3, "love"), wt1(th, 3, "much")
    d = ImageDraw.Draw(img)
    platform(d)
    fx = arrive_fx(t)
    out_t = there - 0.15
    def wf(im, box, k, i):
        if k == 1 and i == 1 and t < out_t:
            pip_in_window(im, t, box, 1.0, joy=pulse(t, toots, 0.4) > 0.2)
    info = draw_train(img, fx, PLAT_B, 1.0, (fx + 420) / 44, (1, 2), None, wf)
    chim = info["chim"]
    ems = [(st, arrive_fx(st) - ENG_W + 298, PLAT_B - 302) for st in [verse_t(th) + 0.35 * j for j in range(9)] if st < stop] + \
          [(st, chim[0], chim[1]) for st in toots]
    puffs(img, t, [e for e in ems if e[0] <= t], 1.0, 1.4, (-120, -200))
    if stop <= t < stop + 1.2:
        q = prog(t, stop, 1.2)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for j in range(5):
            x = fx - ENG_W + 60 + j * 70; r = (20 + 50 * q)
            ld.ellipse([x - r, PLAT_B - 30 - r * 0.6, x + r, PLAT_B - 30 + r * 0.6], fill=(255, 255, 255, int(200 * (1 - q))))
        img.alpha_composite(lay)
    # Grandpa
    gx = 840
    hugging = hug - 0.15 <= t
    g_arms = 0
    if gpa - 0.1 <= t < hops[-1] + 0.3: g_arms = 100 if int(t / E) % 2 == 0 else 60
    if t >= open_ - 0.1: g_arms = 105
    if t >= hug - 0.15: g_arms = 70
    draw_grandpa(img, t, gx, 1212, 0.95, joy=t >= gpa, smile=t >= gpa - 0.3, arms=g_arms,
                 lean=-7 * smooth(prog(t, hug - 0.2, 0.3)), lift=14 * pulse(t, [love, much], 0.45))
    # Pip hops out and over to Grandpa
    if t >= out_t:
        dc = info["cars"].get(1, (None, 210, 0))[1]
        xs = [dc, 340, 460, 580]
        k = sum(t >= st - 0.08 for st in hops)
        if k == 0:
            q = smooth(prog(t, out_t, 0.35)); x = dc
            g = PLAT_B + (PG - PLAT_B) * q; sc = PS * (0.6 + 0.4 * q); lift = 40 * math.sin(math.pi * q)
        else:
            q = prog(t, hops[k - 1] - 0.08, 0.38)
            x = xs[k - 1] + (xs[k] - xs[k - 1]) * smooth(q); g = PG; sc = PS; lift = 60 * math.sin(math.pi * q)
        if t >= hug - 0.15:
            x = 580 + 70 * smooth(prog(t, hug - 0.15, 0.3)); lift = 0
        flip = None
        if t >= open_ - 0.1: flip = 120
        if hugging: flip = 150 if t < gpa2 else 120
        joy = t >= gpa
        draw_pip(img, t, x, g, sc, flip_override=flip, joy=joy, lift=lift + 14 * pulse(t, [love, much], 0.45),
                 lean=6 * smooth(prog(t, hug - 0.2, 0.3)))
    d = ImageDraw.Draw(img)
    if hugging:
        hp = ease_back(prog(t, hug - 0.1, 0.45))
        heart(d, 720, 690 - 10 * math.sin(t * 4), 70 * hp * (1 + 0.15 * pulse(t, [love], 0.5)), (255, 110, 160))
    hearts_up(img, t, hug, 720, 900, 1.5, 7, 41)
    hearts_up(img, t, love, 720, 880, 1.6, 9, 42)
    twinkles(img, t, much, (450, 600, 1000, 950), 12, 1.4, 43)
    for k, st in enumerate(toots):
        burst2(img, t, st, "TOOT!", [500, 760][k % 2], 600, WHITE, 0.6, 104, stroke=TR)
    burst(img, t, stop, "STOP!", 300, 620, RED, 0.9, 100)
    burst(img, t, gpa, "GRANDPA!", 760, 600, (255, 150, 200), 0.9, 92)
    for k, st in enumerate(hops):
        burst(img, t, st, "HOP!", [380, 500, 620][k], 880, PIPC, 0.5, 80)
    burst2(img, t, hug, "HUG!", 720, 600, WHITE, 1.0, 110, stroke=(255, 110, 160))
    burst(img, t, love, "LOVE YOU!", 600, 540, (255, 110, 160), 1.3, 96)
    draw_label(img, t, th)

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    q = prog(t, 0.0, 1.9); fx = -400 + (1060 + 400) * (1 - (1 - q) ** 2.2)
    info = draw_train(img, fx, PLAT_B, 1.0, (fx + 400) / 44, (1, 2))
    chim = info["chim"]
    ems = [(0.1 + 0.3 * j, -400 + 1460 * (1 - (1 - prog(0.1 + 0.3 * j, 0, 1.9)) ** 2.2) - ENG_W + 298, PLAT_B - 302) for j in range(6)]
    ems += [(st, chim[0], chim[1]) for st in TITLE_T]
    puffs(img, t, [e for e in ems if e[0] <= t], 1.0, 1.4, (-120, -220))
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 165), "ALL ABOARD!", fit_font(d, "ALL ABOARD!", int(140 * sc), 1000), TR, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 315), "PIP'S TRAIN RIDE", fit_font(d, "PIP'S TRAIN RIDE", int(118 * sc), 1000), WHITE, stroke=DEEP, sw=13, anchor="mm")
    outlined(d, (540, 440), "a trip to see Grandpa", fit_font(d, "a trip to see Grandpa", 60, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    suitcase(d, 500, 1205, 0.9)
    draw_pip(img, t, PX, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[4],
             lift=30 * pulse(t, [TITLE_T[0], TITLE_T[4]], 0.45))
    for k, st in enumerate(TITLE_T[:2]):
        burst2(img, t, st, ["WHOO!", "WHOO!"][k], [620, 860][k], 600, WHITE, 0.6, 90, stroke=TR)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    # train loops across the viaduct
    fx = (t - 18 * BAR) * 260 % (W + 900) - 60
    info = draw_train(img, fx, 900, 0.45, t * 6, (1, 2, 3))
    chim = info["chim"]
    ems = [(18 * BAR + j * 0.45, ((18 * BAR + j * 0.45) - 18 * BAR) * 260 % (W + 900) - 60 - ENG_W * 0.45 + 298 * 0.45, 900 - 302 * 0.45) for j in range(20)]
    puffs(img, t, [e for e in ems if e[0] <= t], 0.5, 1.2, (-160, -120))
    fin = t >= oh["far"]
    waving = t >= oh["ride"]
    hop = 22 * pulse(t, [oh["trains"], oh["far"]] + oh["toots"], 0.45)
    draw_bunny_c(img, t, 520, 1205, 0.7, "up" if fin and int(t / (2 * E)) % 2 == 0 else "down", hop * 0.8)
    draw_chick(img, t, 690, 1210, 0.85, waving and int(t / E) % 2 == 0, hop)
    draw_grandpa(img, t, 880, 1212, 0.78, joy=fin, smile=True, arms=(100 if int(t / (2 * E)) % 2 == 0 else 60) if waving else 20)
    draw_pip(img, t, 270, 1210, 0.85, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if waving else (120 if fin else None),
             joy=fin, lift=26 * pulse(t, [oh["far"]], 0.45))
    for k, st in enumerate(oh["toots"]):
        burst2(img, t, st, "TOOT!", [420, 700][k % 2], 640, WHITE, 0.6, 96, stroke=TR)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "ALL ABOARD!", fit_font(d, "ALL ABOARD!", int(112 * (0.6 + 0.4 * q)), 1000), TR, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"ticket": scene_ticket, "board": scene_board, "ride": scene_ride, "arrive": scene_arrive}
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
