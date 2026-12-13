"""Sing with Pip #56 — "Pip Builds an Igloo!" — original STORY-SONG in 4 parts (teamwork + big-to-small + shapes).
Original rhyme, original tune (B major, 72 BPM, "snow-globe handpan pop": modal-synth handpan ostinato (tuned steel
tongue drum, two partials + soft thump), round sine sub-bass with little glides, "snow-crunch" shaker (filtered noise
like boots in snow) on the off-beats, soft rim + finger-clap on 2+4, bowed-glass pad, breathy FM "snow-flute"
answer licks, wind-chime sparkles). Verses vi-IV-I-V (G#m-E-B-F#), intro IV-V, outro IV-V-I.
Intro hook = three boot crunches + a handpan run B-D#-F#-B + a deep snow-block THUNK.
Story (no refrain): 1. MAKE BLOCKS (scoop snow into a wooden box mould, pat, flip, block pops out; Bunny makes more;
count 1-2-3-4), 2. BUILD THE DOME (blocks spiral up row by row, big at the bottom, small at the top, cap block, pat
tight), 3. DOOR & LIGHT (dig the door tunnel, Pip crawls in, Chick flies in with a lantern, the igloo glows from
inside), 4. COSY TOGETHER (cut-away igloo at night: friends squeeze in and snuggle, stars come out, snow blows outside,
TEAMWORK!). NEW IGLOO STEPS strip (block, dome, lantern, heart badges), NEW snow-block dome kit (trapezoid blocks on an
ellipse, row-by-row build, glowing seams), box mould, lantern, door tunnel, cut-away interior.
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
WARM = (255, 196, 90)
WOOD = (176, 116, 66)
SNOW = (246, 250, 255)
SNOWS = (196, 215, 238)
THEMES = ["blocks", "dome", "door", "cosy"]
TNAME = {"blocks": "1. MAKE BLOCKS!", "dome": "2. BUILD THE DOME!", "door": "3. DOOR & LIGHT!", "cosy": "4. COSY TOGETHER!"}
TCOL = {"blocks": (150, 215, 255), "dome": (130, 235, 200), "door": WARM, "cosy": (255, 160, 200)}
SUB = {"blocks": ["Fill the box with snow!", "Pat, flip... a snow block!", "Bunny makes more!", "Count the blocks!"],
       "dome": ["Round and round we build!", "Big blocks first, small on top!", "Lean in, pat tight!", "A round snow dome!"],
       "door": ["Dig a little door!", "Pip crawls inside!", "Chick brings a lantern!", "The igloo glows!"],
       "cosy": ["Snuggle up, friends!", "Look at the stars!", "Cold outside, warm inside!", "Teamwork wins!"]}
STEP = {"blocks": "BLOCKS", "dome": "DOME", "door": "LIGHT", "cosy": "FRIENDS"}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (B major; line chords G#m | E | B | F#)
M1 = ["D#5", "B4", "D#5", "G#5", "F#5", "D#5", "B4"]
M2 = ["E5", "G#5", "B5", "G#5", "F#5", "E5", "D#5"]
M3 = ["D#5", "F#5", "B5", "A#5", "F#5", "D#5", "F#5"]
M4 = ["C#5", "A#4", "C#5", "F#5", "E5", "C#5", "A#4"]
MO1 = ["B4", "E5", "G#5", "E5", "F#5", "G#5", "E5"]
MO2 = ["F#5", "A#5", "C#6", "A#5", "F#5", "D#5", "B5"]
VERSES = [
    ("blocks", ["Pip scoops snow in-to a box,", "pat it, flip it, out it pops!",
                "Bun-ny helps to make some more,", "let's count them: one, two, three, four!"]),
    ("dome", ["Round and round the blocks go up,", "big ones first, then small on top.",
              "Lean them in and pat them tight,", "now our dome is snow-y white!"]),
    ("door", ["Dig a door down at the side,", "Pip crawls in, it's warm in-side!",
              "Chick brings in a lit-tle light,", "look, our ig-loo's glow-ing bright!"]),
    ("cosy", ["Friends squeeze in and snug-gle near,", "stars come out, the sky is clear.",
              "Cold out-side, but we're all in,", "work to-geth-er, we all win!"]),
]
OUTRO = ["Snow-y blocks and friends who care,", "we can build it an-y-where!"]
TITLE_WORDS = ["Pip", "builds", "an", "igloo!"]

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

SCENES = [("intro", 0, 2), ("blocks", 2, 6), ("dome", 6, 10), ("door", 10, 14), ("cosy", 14, 18), ("outro", 18, 21)]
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
def step_t(th): return line_e(th, 3)          # strip badge earned when the verse is finished
def count_times():
    L = line_of("blocks", 3)
    return L["wt"][3:7]

def outro_hits():
    return dict(snowy=wt1("outro", 0, "snowy"), friends=wt1("outro", 0, "friends"), care=wt1("outro", 0, "care"),
                build=wt1("outro", 1, "build"), anywhere=wt1("outro", 1, "anywhere"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

# ---------------------------------------------------------------- dome build schedule
DOME_ROWS = [(0.0, 0.24, 6), (0.24, 0.46, 5), (0.46, 0.64, 5), (0.64, 0.79, 4), (0.79, 0.90, 3)]
N_DOME = sum(r[2] for r in DOME_ROWS)          # 23 blocks + cap
def dome_block_times():
    """time each dome block lands (row by row, left to right): line 1 + line 2 of the dome verse."""
    a = line_t("dome", 0) - 0.1; b = line_e("dome", 1)
    return [a + (b - a) * k / (N_DOME - 1) for k in range(N_DOME)]
def cap_t(): return wt1("dome", 2, "lean")

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((step_t(th), ("step", THEMES.index(th))))
    # verse 1: blocks
    ev.append((wt1("blocks", 0, "scoops"), ("scoop", 0)))
    ev.append((wt1("blocks", 0, "snow"), ("scoop", 1)))
    ev.append((wt1("blocks", 0, "box"), ("thunk", 0)))
    ev.append((wt1("blocks", 1, "pat"), ("pat", 0)))
    ev.append((wt1("blocks", 1, "flip"), ("whoosh", 0)))
    ev.append((wt1("blocks", 1, "pops"), ("pop", 0)))
    for k, w in enumerate(("helps", "make", "more")):
        ev.append((wt1("blocks", 2, w), ("pop", 1 + k)))
    for k, st in enumerate(count_times()):
        ev.append((st, ("count", k)))
    # verse 2: dome
    for k, st in enumerate(dome_block_times()):
        ev.append((st, ("place", k)))
    ev.append((cap_t(), ("thunk", 1)))
    ev.append((wt1("dome", 2, "pat"), ("pat", 1)))
    ev.append((wt1("dome", 2, "tight"), ("pat", 2)))
    ev.append((wt1("dome", 3, "white"), ("chimes", 0)))
    # verse 3: door
    ev.append((wt1("door", 0, "dig"), ("dig", 0)))
    ev.append((wt1("door", 0, "door"), ("dig", 1)))
    ev.append((wt1("door", 1, "crawls"), ("crawl", 0)))
    ev.append((wt1("door", 1, "warm"), ("chimes", 1)))
    ev.append((wt1("door", 2, "chick"), ("flutter", 0)))
    ev.append((wt1("door", 2, "light"), ("ting", 0)))
    ev.append((wt1("door", 3, "glowing"), ("chimes", 2)))
    # verse 4: cosy
    ev.append((wt1("cosy", 0, "squeeze"), ("squeeze", 0)))
    ev.append((wt1("cosy", 0, "snuggle"), ("squeeze", 1)))
    for k, st in enumerate(star_pop_times()):
        ev.append((st, ("star", k)))
    ev.append((wt1("cosy", 2, "cold"), ("wind", 0)))
    ev.append((wt1("cosy", 3, "win"), ("tada", 0)))
    oh = outro_hits()
    ev += [(oh["friends"], ("chimes", 3)), (oh["anywhere"], ("tada", 1))]
    return ev

def star_pop_times():
    a = wt1("cosy", 1, "stars"); b = line_e("cosy", 1)
    return [a + (b - a) * k / 6 for k in range(7)]

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(56)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def handpan(m, d=1.2):
        # tuned steel tongue/handpan: fundamental + octave + slightly sharp 2nd octave, soft mallet thump
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6)
             + 0.45 * np.sin(2 * np.pi * 2.0 * f * t + 0.3) * np.exp(-t * 4.0)
             + 0.18 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 7.0))
        thump = np.sin(2 * np.pi * f * 0.5 * t) * np.exp(-t * 30) * 0.4
        return (y + thump) * np.minimum(1, t / 0.006)
    @functools.lru_cache(None)
    def sub(m, d=0.5, glide=0):
        t = T(d); f = midi_f(m) * (1 + glide * np.exp(-t * 20))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, d, 0.01, 0.08)
    @functools.lru_cache(None)
    def crunch(seed=0):
        t = T(0.11); x = np.random.default_rng(100 + seed).standard_normal(len(t))
        x = np.convolve(x, np.ones(3) / 3, "same") - np.convolve(x, np.ones(18) / 18, "same")
        grains = 1 + 0.8 * (np.random.default_rng(200 + seed).random(len(t)) > 0.93)
        return x * grains * np.exp(-t * 32) * np.minimum(1, t / 0.008)
    @functools.lru_cache(None)
    def rim():
        t = T(0.05); return (np.sin(2 * np.pi * 1700 * t) + 0.6 * np.sin(2 * np.pi * 820 * t)) * np.exp(-t * 110)
    @functools.lru_cache(None)
    def fclap():
        t = T(0.12); x = np.random.default_rng(9).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        env = sum(np.exp(-np.maximum(t - o, 0) * 70) * (t >= o) for o in (0, 0.011))
        return x * env * 0.45
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 45 + 60 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    @functools.lru_cache(None)
    def gpad(ms, d):
        t = T(d); y = np.zeros(len(t))
        for j, m in enumerate(ms):
            f = midi_f(m)
            y += np.sin(2 * np.pi * f * t + j) * (1 + 0.25 * np.sin(2 * np.pi * (0.7 + 0.2 * j) * t))
            y += 0.25 * np.sin(2 * np.pi * 2.0 * f * t + 0.5 * j)
        return y / len(ms) * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.4, 0, 1)
    @functools.lru_cache(None)
    def flute(m, d=0.35):
        # breathy FM "snow flute"
        t = T(d); f = midi_f(m); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        y = np.sin(ph + 0.6 * np.sin(ph) * np.exp(-t * 6)) + 0.15 * np.sin(2 * ph)
        br = np.convolve(np.random.default_rng(m).standard_normal(len(t)), np.ones(6) / 6, "same") * 0.12
        return (y + br) * env_ad(t, d, 0.03, 0.06)
    @functools.lru_cache(None)
    def chime(m, d=1.3):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)) * np.exp(-t * 2.8) * np.minimum(1, t * 900)
    def chimes_up(st, g=0.03):
        for j, m in enumerate([83, 87, 90, 95, 99]): add(chime(m), st + j * 0.07, g)
    def noise_lp(d, k=12):
        return np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    def thunk():
        t = T(0.35); f = 70 + 90 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) + noise_lp(0.35, 20) * np.exp(-t * 30) * 2
    def whoosh(d=0.45):
        t = T(d); return noise_lp(d, 10) * np.sin(np.pi * t / d) ** 2 * 1.5
    def scoop():
        t = T(0.3); return noise_lp(0.3, 5) * np.sin(np.pi * t / 0.3) ** 1.5 * 1.8
    def pop_s():
        t = T(0.12); f = 300 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def wind(d=2.4):
        t = T(d); x = noise_lp(d, 40) * np.sin(np.pi * t / d) ** 2 * 3.0
        return x * (1 + 0.5 * np.sin(2 * np.pi * 0.8 * t))
    def flutter():
        o = np.zeros(int(0.6 * SR))
        for j in range(7):
            w = whoosh(0.07); i = int(j * 0.08 * SR); o[i:i + len(w)] += w[: len(o) - i]
        return o

    # B major: vi-IV-I-V per verse
    CH = {"G#m": (56, 59, 63), "E": (56, 59, 64), "B": (59, 63, 66), "F#": (58, 61, 66)}
    RT = {"G#m": 44, "E": 40, "B": 47, "F#": 42}
    prog_ = ["E", "F#"] + ["G#m", "E", "B", "F#"] * 4 + ["E", "F#", "B"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; rt = RT[ch]; cv = CH[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # handpan ostinato: 8ths, root-5th-3rd-oct pattern with a skip
            pat = [cv[0], cv[2], cv[1] + 12, cv[2], cv[0] + 12, cv[2], cv[1] + 12, cv[2] + 12]
            for k, m in enumerate(pat):
                if b == 0 and k < 4: continue
                add(handpan(m, 1.0), t0 + k * E, 0.085 if k in (0, 4) else 0.06)
            # sub bass: root on 1, root again on 3& with a little glide
            if b >= 1:
                add(sub(rt, 0.9, 0.0), t0, 0.32); add(sub(rt + 7, 0.3, 0.06), t0 + 3 * E, 0.16)
                add(sub(rt, 0.5, 0.08), t0 + 5 * E, 0.24)
                add(kick(), t0, 0.16); add(kick(), t0 + 5 * E, 0.10)
                add(rim(), t0 + 2 * E, 0.07); add(rim(), t0 + 6 * E, 0.07)
                add(fclap(), t0 + 6 * E, 0.07)
                for k in range(8):
                    add(crunch(k % 4), t0 + k * E + (E * 0.5 if k % 2 else 0) * 0, 0.05 if k % 2 else 0.03)
            add(gpad(tuple(m + 12 for m in cv), BAR + 0.3), t0, 0.022)
            if role in (1, 3) or b == 18:   # snow-flute answer licks
                lick = [cv[2] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24] if role == 1 else [cv[0] + 12, cv[1] + 12, cv[0] + 12, cv[2]]
                for j, m in enumerate(lick): add(flute(m, 0.3), t0 + 6 * E + j * (E * 0.5), 0.05)
            if role == 0: chimes_up(t0 + 0.02, 0.015)
        else:
            for j, m in enumerate((59, 63, 66, 71, 75, 78)): add(handpan(m, 1.6), t0 + j * 0.05, 0.07)
            add(sub(35, 1.2), t0, 0.3); add(kick(), t0, 0.18)
            chimes_up(t0 + 0.3, 0.03)
    # intro hook: three boot crunches, handpan run, deep snow-block THUNK
    for j in range(3): add(crunch(j), 0.05 + j * 0.22, 0.22)
    for j, m in enumerate(("B4", "D#5", "F#5", "B5")): add(handpan(N[m], 1.2), 0.75 + j * 0.11, 0.09)
    add(thunk(), 1.25, 0.25)
    for k in range(len(TITLE_T)):
        add(handpan(N["B5"] + [0, 4, 7, 12][k], 0.8), TITLE_T[k], 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "step":
            chimes_up(st, 0.025); add(pop_s(), st, 0.1)
        elif kind == "scoop": add(scoop(), st, 0.10)
        elif kind == "thunk": add(thunk(), st, 0.22)
        elif kind == "pat":
            for j in range(2): add(crunch(j + 2), st + j * 0.14, 0.2)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.14)
        elif kind == "pop": add(pop_s(), st, 0.14); add(thunk(), st + 0.02, 0.08)
        elif kind == "count": add(handpan(N["B5"] + [0, 2, 4, 7][arg], 0.9), st, 0.06); add(pop_s(), st, 0.08)
        elif kind == "place": add(crunch(arg % 4), st, 0.10); add(handpan(N["B5"] + [0, 4, 7, 12, 16][arg % 5] - 12, 0.5), st, 0.02)
        elif kind == "chimes": chimes_up(st, 0.024)
        elif kind == "dig":
            for j in range(3): add(scoop(), st + j * 0.16, 0.06)
        elif kind == "crawl":
            for j in range(4): add(crunch(j), st + j * 0.12, 0.08)
        elif kind == "flutter": add(flutter(), st, 0.10)
        elif kind == "ting": add(chime(N["B6"], 1.4), st, 0.05); add(chime(N["F#6"], 1.4), st + 0.08, 0.04)
        elif kind == "squeeze": add(sub(55, 0.18, 0.4), st, 0.05)
        elif kind == "star": add(chime(N["B6"] + [0, 2, 4, 7, 9, 11, 12][arg], 0.8), st, 0.025)
        elif kind == "wind": add(wind(2.4), st - 0.2, 0.08)
        elif kind == "tada":
            for j, m in enumerate((71, 75, 78, 83)): add(flute(m, 0.6 if j == 3 else 0.14), st + j * 0.1, 0.05)
            chimes_up(st + 0.2, 0.02)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(handpan(N[m], 0.8), L["syl"][k], 0.12)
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

# ---------------------------------------------------------------- Igloo kit (NEW original designs)
GROUND = 1235

def snow_block(d, x, y, w, h, glow=0.0, ang=0):
    """loose snow block centred at x, y."""
    if w < 24 or h < 18: return
    r = int(min(w, h) * 0.18)
    fill = blend(SNOW, (255, 240, 215), 0.35 * glow)
    d.rounded_rectangle([x - w / 2, y - h / 2 + 6, x + w / 2, y + h / 2 + 6], r, fill=(170, 195, 228))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], r, fill=fill, outline=(175, 200, 230), width=4)
    d.rounded_rectangle([x - w / 2 + 8, y - h / 2 + 7, x + w / 2 - 8, y - h / 2 + 7 + h * 0.22], max(2, r // 2), fill=(255, 255, 255))
    d.line([(x + w * 0.18, y + h * 0.18), (x + w * 0.38, y + h * 0.18)], fill=(205, 222, 242), width=4)

def dome_hw(R, Hd, h): return R * math.sqrt(max(0.0, 1 - (h / Hd) ** 2))

def dome_layout():
    """list of (row, f0, f1, th0, th1) in build order (row by row, left to right, brick offset on odd rows)."""
    out = []
    for r, (f0, f1, n) in enumerate(DOME_ROWS):
        step = math.pi / n
        if r % 2 == 0:
            bounds = [-math.pi / 2 + j * step for j in range(n + 1)]
        else:
            bounds = [-math.pi / 2] + [-math.pi / 2 + (j + 0.5) * step for j in range(n)] + [math.pi / 2]
        for j in range(len(bounds) - 1):
            out.append((r, f0, f1, bounds[j], bounds[j + 1]))
    return out
LAYOUT = dome_layout()

def dome_block_times():
    a = line_t("dome", 0) - 0.1; b = line_e("dome", 1)
    n = len(LAYOUT)
    return [a + (b - a) * k / (n - 1) for k in range(n)]

def block_poly(IX, base, R, Hd, f0, f1, th0, th1):
    h0, h1 = f0 * Hd, f1 * Hd
    pts = [(IX + dome_hw(R, Hd, h0) * math.sin(th0 + (th1 - th0) * i / 5), base - h0) for i in range(6)]
    pts += [(IX + dome_hw(R, Hd, h1) * math.sin(th1 - (th1 - th0) * i / 5), base - h1) for i in range(6)]
    return pts

def block_center(IX, base, R, Hd, f0, f1, th0, th1):
    hm = (f0 + f1) / 2 * Hd; th = (th0 + th1) / 2
    return IX + dome_hw(R, Hd, hm) * math.sin(th), base - hm

def cap_poly(IX, base, R, Hd, f=0.9):
    a0 = math.asin(f)
    return [(IX + R * math.cos(a0 + (math.pi - 2 * a0) * i / 16), base - Hd * math.sin(a0 + (math.pi - 2 * a0) * i / 16)) for i in range(17)]

def door_poly(IX, base, w, h):
    return [(IX + w / 2 * math.cos(math.pi * i / 20), base - h * math.sin(math.pi * i / 20)) for i in range(21)]

def draw_igloo(img, t, IX, base, R, Hd, times=None, cap=1.0, door=0.0, glow=0.0, drop=True):
    """dome of snow blocks. times[k] = landing time of block k (None = all built). cap: 0..1 cap drop progress."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([IX - R * 1.08, base - 26, IX + R * 1.08, base + 26], fill=(150, 175, 215, 90))
    seam = blend((172, 196, 228), (255, 196, 100), glow)
    for k, (r, f0, f1, th0, th1) in enumerate(LAYOUT):
        dy = 0
        if times is not None:
            st = times[k]
            if t < st - 0.001: continue
            if drop and t < st + 0.18: dy = -40 * (1 - (t - st) / 0.18)
        u = math.sin((th0 + th1) / 2)
        col = blend(SNOW, (205, 222, 245), 0.12 + 0.35 * max(0.0, u) + 0.08 * (1 - f1))
        col = blend(col, (255, 238, 205), 0.35 * glow)
        pts = [(x, y + dy) for x, y in block_poly(IX, base, R, Hd, f0, f1, th0, th1)]
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=seam, width=5, joint="curve")
        # top-edge highlight
        d.line(pts[6:9], fill=(255, 255, 255), width=3)
    if cap > 0:
        dy = -260 * (1 - smooth(cap)) ** 2
        pts = [(x, y + dy) for x, y in cap_poly(IX, base, R, Hd)]
        d.polygon(pts, fill=blend(SNOW, (255, 238, 205), 0.35 * glow))
        d.line(pts + [pts[0]], fill=seam, width=5, joint="curve")
    if door > 0:
        dw, dh = R * 0.52, Hd * 0.5 * smooth(door)
        dp = door_poly(IX, base, dw + 34, dh + 26)
        d.polygon(dp, fill=blend(SNOW, (255, 238, 205), 0.35 * glow), outline=seam)
        d.line(dp, fill=seam, width=5)
        ip = door_poly(IX, base, dw, dh)
        d.polygon(ip, fill=blend((40, 58, 104), (255, 186, 80), glow))
    img.alpha_composite(lay)
    if glow > 0 and door > 0:
        glow_fn(img, IX, base - Hd * 0.2, R * 0.55, (255, 200, 110), int(60 * glow), 5)

def glow_fn(img, x, y, r, col, a, rings=5):
    glow(img, x, y, r, col, a, rings)

def door_open_poly(IX, base, R, Hd, door=1.0):
    return door_poly(IX, base, R * 0.52, Hd * 0.5 * smooth(door))

def clip_draw(img, poly_pts, draw_fn):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(lay)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(poly_pts, fill=255)
    a = np.minimum(np.array(lay.getchannel("A")), np.array(m))
    lay.putalpha(Image.fromarray(a))
    img.alpha_composite(lay)

def mould(img, x, ground, fill=0.0, ang=0.0, lift=0.0, alpha=1.0):
    """wooden box mould (open top), optionally rotated (flip) and lifted."""
    S2 = 260
    lay = Image.new("RGBA", (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bw, bh = 190, 120; cx, cy = S2 / 2, S2 / 2
    x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
    d.rectangle([x0, y0, x1, y1], fill=(120, 76, 42))
    if fill > 0:
        fy = y1 - 12 - (bh - 22) * min(1, fill)
        d.rectangle([x0 + 12, fy, x1 - 12, y1 - 12], fill=SNOW)
        if fill > 1.0:
            d.ellipse([x0 + 12, fy - 20 * min(1, fill - 1), x1 - 12, fy + 20], fill=SNOW)
    d.rectangle([x0, y0, x0 + 12, y1], fill=WOOD); d.rectangle([x1 - 12, y0, x1, y1], fill=WOOD)
    d.rectangle([x0, y1 - 12, x1, y1], fill=WOOD)
    for k in range(3):
        yy = y0 + 18 + k * 36; d.line([(x0 + 2, yy), (x0 + 10, yy)], fill=(140, 90, 50), width=3); d.line([(x1 - 10, yy), (x1 - 2, yy)], fill=(140, 90, 50), width=3)
    d.rectangle([x0 - 8, y0 - 6, x0 + 18, y0 + 6], fill=(150, 100, 58)); d.rectangle([x1 - 18, y0 - 6, x1 + 8, y0 + 6], fill=(150, 100, 58))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    r = lay.rotate(ang, resample=Image.BICUBIC)
    comp(img, r, x - S2 / 2, ground - bh / 2 - S2 / 2 - lift)

def lantern(img, x, y, s=1.0, lit=1.0, t=0.0):
    d = ImageDraw.Draw(img)
    if lit > 0: glow(img, x, y + 10 * s, 150 * s * (0.9 + 0.08 * math.sin(t * 7)), (255, 200, 110), int(110 * lit), 6)
    d = ImageDraw.Draw(img)
    d.arc([x - 22 * s, y - 62 * s, x + 22 * s, y - 18 * s], 180, 360, fill=(90, 60, 50), width=max(2, int(6 * s)))
    d.rounded_rectangle([x - 34 * s, y - 34 * s, x + 34 * s, y - 20 * s], int(5 * s), fill=(200, 60, 60))
    d.rounded_rectangle([x - 28 * s, y - 22 * s, x + 28 * s, y + 42 * s], int(10 * s), fill=blend((150, 170, 200), (255, 226, 120), lit), outline=(200, 60, 60), width=max(2, int(6 * s)))
    if lit > 0:
        fl = 1 + 0.12 * math.sin(t * 13)
        d.ellipse([x - 9 * s, y - 2 * s - 16 * s * fl, x + 9 * s, y + 20 * s], fill=(255, 150, 40))
        d.ellipse([x - 4 * s, y + 4 * s - 8 * s * fl, x + 4 * s, y + 18 * s], fill=(255, 250, 200))
    d.rounded_rectangle([x - 34 * s, y + 40 * s, x + 34 * s, y + 54 * s], int(5 * s), fill=(200, 60, 60))

def snow_chunks(img, t, t0, x, y, dur=0.7, n=8, seed=1, dirn=-1):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        vx = rng.uniform(150, 420) * (dirn if k % 3 else -dirn); vy = rng.uniform(-520, -260)
        px = x + vx * q; py = y + vy * q + 900 * q * q
        r = rng.uniform(7, 15) * (1 - 0.4 * q)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255), outline=(200, 220, 240))

def star_shape(d, x, y, r, col=(255, 240, 150), rot=0.0):
    d.polygon(star_pts(x, y, r, 0.45, rot), fill=col)

def step_icon(img, k, x, y, s=1.0, t=0.0):
    d = ImageDraw.Draw(img)
    if k == 0:
        snow_block(d, x, y + 4 * s, 92 * s, 60 * s)
    elif k == 1:
        R, Hd = 62 * s, 62 * s; base = y + 34 * s
        d.pieslice([x - R, base - Hd, x + R, base + Hd], 180, 360, fill=SNOW, outline=(150, 180, 220), width=max(2, int(4 * s)))
        for f in (0.35, 0.68):
            hw = dome_hw(R, Hd, f * Hd); d.line([(x - hw, base - f * Hd), (x + hw, base - f * Hd)], fill=(150, 180, 220), width=max(2, int(3 * s)))
        d.pieslice([x - 18 * s, base - 30 * s, x + 18 * s, base + 30 * s], 180, 360, fill=(60, 80, 130))
    elif k == 2:
        lantern(img, x, y - 2 * s, 0.8 * s, 1.0, t)
    else:
        heart(d, x - 4 * s, y - 4 * s, 34 * s, PINK)
        star_shape(d, x + 34 * s, y - 34 * s, 18 * s, YEL)

def sky_stars(d, n, box, seed=1):
    stars_field(d, n, box, seed, 3)

# ---------------------------------------------------------------- backgrounds
def sky_layer(top, bot):
    return vgrad(top, bot).convert("RGBA")

def hills(d, y, col, seed=1, amp=60):
    rng = random.Random(seed)
    for k in range(7):
        x = k * 190 + rng.uniform(-40, 40); r = rng.uniform(160, 240)
        d.ellipse([x - r, y - amp - rng.uniform(0, 40), x + r, y + r], fill=col)

def background(theme):
    if theme == "intro":
        bg = sky_layer((170, 220, 255), (236, 246, 255))
        d = ImageDraw.Draw(bg)
        sun(d, 880, 560, 50, (255, 228, 120))
        cloud(d, 260, 520, 0.8)
        hills(d, 1000, (226, 238, 252), 2)
        for x in (90, 1000): pine(d, x, 1060, 0.8, (60, 130, 110))
        snow_ground(d, 1060, SNOW, 3)
        return bg
    if theme == "blocks":
        bg = sky_layer((150, 205, 250), (230, 244, 255))
        d = ImageDraw.Draw(bg)
        cloud(d, 780, 520, 0.75); cloud(d, 200, 610, 0.55)
        hills(d, 1010, (222, 236, 252), 5)
        for x, s in ((70, 0.9), (980, 0.75), (870, 0.55)): pine(d, x, 1080, s, (55, 125, 105))
        snow_ground(d, 1070, SNOW, 4)
        # snowbank behind Pip
        d.ellipse([20, 1080, 380, 1260], fill=(236, 244, 254))
        return bg
    if theme == "dome":
        bg = sky_layer((120, 200, 240), (215, 245, 240))
        d = ImageDraw.Draw(bg)
        sun(d, 170, 540, 48, (255, 226, 110))
        cloud(d, 820, 500, 0.7)
        hills(d, 1000, (214, 236, 246), 8, 90)
        for x, s in ((1010, 0.7), (60, 0.6)): pine(d, x, 1070, s, (45, 120, 110))
        snow_ground(d, 1060, SNOW, 6)
        return bg
    if theme == "door":
        bg = sky_layer((120, 110, 200), (255, 180, 160))
        d = ImageDraw.Draw(bg)
        d.ellipse([820, 870, 980, 1030], fill=(255, 210, 150))
        hills(d, 1010, (205, 200, 236), 11, 70)
        for x, s in ((60, 0.75), (1020, 0.6)): pine(d, x, 1080, s, (60, 80, 120))
        snow_ground(d, 1070, (238, 236, 252), 7)
        return bg
    if theme == "cosy":
        bg = sky_layer((18, 26, 70), (60, 70, 140))
        d = ImageDraw.Draw(bg)
        d.ellipse([850, 450, 960, 560], fill=(255, 250, 220)); d.ellipse([880, 440, 975, 540], fill=(26, 34, 82))
        hills(d, 1020, (70, 86, 150), 13, 60)
        snow_ground(d, 1080, (200, 212, 240), 9)
        return bg
    if theme == "outro":
        bg = sky_layer((255, 170, 190), (255, 228, 200))
        d = ImageDraw.Draw(bg)
        d.ellipse([110, 820, 290, 1000], fill=(255, 238, 170))
        hills(d, 1000, (250, 226, 236), 17, 70)
        for x, s in ((1010, 0.75), (80, 0.55)): pine(d, x, 1070, s, (70, 130, 120))
        snow_ground(d, 1060, (252, 246, 250), 10)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- IGLOO STEPS strip (top device)
SY = 322
CARD_X = [240, 440, 640, 840]
def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([118, SY - 72, 962, SY + 72], 36, fill=(40, 70, 130))
    d.rounded_rectangle([128, SY - 62, 952, SY + 62], 30, fill=(225, 240, 255))
    for k, th in enumerate(THEMES):
        x = CARD_X[k]; st = step_t(th); got = all_lit or t >= st
        sc = 1.0 + (0.25 * math.sin(math.pi * min(1, (t - st) / 0.5)) if (not all_lit and 0 <= t - st < 0.5) else 0)
        cw, chh = 84 * sc, 52 * sc
        d.rounded_rectangle([x - cw, SY - chh, x + cw, SY + chh], int(20 * sc), fill=WHITE if got else (200, 220, 245), outline=TCOL[th] if got else (170, 195, 230), width=6)
        if got:
            step_icon(img, k, x - 24 * sc, SY, 0.5 * sc, t)
            d = ImageDraw.Draw(img)
            outlined(d, (x + 44 * sc, SY + 2), str(k + 1), font(int(44 * sc), True), TCOL[th], stroke=DEEP, sw=5, anchor="mm")
        else:
            outlined(d, (x, SY + 2), "?", font(54, True), WHITE, stroke=(150, 180, 220), sw=5, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"pip": PIPC, "scoops": ICE, "snow": ICE, "into": WHITE, "box": (220, 160, 100), "pat": ORANGE, "flip": MINT,
        "out": WHITE, "pops": PINK, "bunny": BUNC, "helps": PINK, "make": YEL, "more": YEL, "let's": WHITE, "count": YEL,
        "them": WHITE, "one": RED, "two": ORANGE, "three": GREEN, "four": BLUE, "round": MINT, "blocks": ICE, "up": YEL,
        "big": ORANGE, "ones": ORANGE, "first": ORANGE, "small": PINK, "top": PINK, "lean": MINT, "tight": ORANGE,
        "dome": ICE, "snowy": ICE, "white": WHITE, "dig": (220, 160, 100), "door": (220, 160, 100), "side": WHITE,
        "crawls": PIPC, "warm": WARM, "inside": WARM, "it's": WHITE, "chick": YEL, "brings": YEL, "little": YEL,
        "light": WARM, "look": WHITE, "igloo's": ICE, "glowing": WARM, "bright": YEL, "friends": PINK, "squeeze": PINK,
        "snuggle": PINK, "near": PINK, "stars": YEL, "sky": (150, 190, 255), "clear": (150, 190, 255), "cold": ICE,
        "outside": ICE, "we're": WHITE, "all": YEL, "in": WARM, "work": MINT, "together": MINT, "win": YEL,
        "care": PINK, "build": MINT, "anywhere": YEL, "igloo": ICE, "builds": MINT, "an": WHITE, "and": WHITE,
        "the": WHITE, "is": WHITE, "our": WHITE, "a": WHITE, "it": WHITE, "on": WHITE, "then": WHITE, "to": WHITE,
        "some": WHITE, "at": WHITE, "down": WHITE, "come": WHITE, "but": WHITE, "we": WHITE, "who": WHITE, "can": WHITE,
        "go": YEL}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

def pip_std(img, t, x, ground=GROUND, scale=0.62, flip=None, lift=0, joy=False, lean=0, mouth=None):
    return draw_pip(img, t, x, ground, scale, bob_amp=12, flip_override=flip, lift=lift, joy=joy, lean=lean, mouth=mouth)

# ---------------------------------------------------------------- verse 1: make blocks
BOX_X = 540
SLOTS = [380, 530, 680, 830]
BLK_W, BLK_H = 128, 84
def scene_blocks(img, t):
    th = "blocks"
    sc = wt1(th, 0, "scoops"); sn = wt1(th, 0, "snow"); bx = wt1(th, 0, "box")
    pa = wt1(th, 1, "pat"); fl = wt1(th, 1, "flip"); po = wt1(th, 1, "pops")
    l2 = line_t(th, 2); hp = wt1(th, 2, "helps"); mk = wt1(th, 2, "make"); mo = wt1(th, 2, "more")
    cts = count_times()
    d = ImageDraw.Draw(img)
    # box mould: fill while scooping, pat, flip over, lift away
    fill = 0.0
    for k, st in enumerate((sc, sn, bx)):
        fill += 0.42 * smooth(prog(t, st + 0.15, 0.3))
    ang, lift, alpha = 0.0, 0.0, 1.0
    if t >= fl - 0.05:
        q = smooth(prog(t, fl - 0.05, 0.45)); ang = 180 * q; lift = 90 * math.sin(math.pi * q)
    if t >= po - 0.05:
        q = prog(t, po - 0.05, 0.5); lift = 260 * smooth(q); alpha = 1 - smooth(prog(t, po + 0.15, 0.35))
    # blocks (drawn under the lifted box)
    def block_xy(k):
        if k == 0:
            hm = prog(t, l2, 0.6)
            return BOX_X + (SLOTS[0] - BOX_X) * smooth(hm), GROUND - BLK_H / 2
        st = [hp, mk, mo][k - 1]
        q = smooth(prog(t, st - 0.05, 0.4))
        sx, sy = 905, GROUND - 150
        x = sx + (SLOTS[k] - sx) * q; y = sy + (GROUND - BLK_H / 2 - sy) * q - 120 * math.sin(math.pi * q)
        return x, y
    vis = [t >= po - 0.02, t >= hp - 0.05, t >= mk - 0.05, t >= mo - 0.05]
    for k in range(4):
        if not vis[k]: continue
        x, y = block_xy(k)
        p = pop_in(t, po, 0.35) if k == 0 else 1.0
        bnc = 26 * pulse(t, [cts[k]], 0.35)
        snow_block(d, x, y - bnc, BLK_W * min(1.1, p), BLK_H * min(1.1, p))
        badge(img, t, cts[k], x, y - 100 - bnc, k + 1, [RED, ORANGE, GREEN, BLUE][k]); d = ImageDraw.Draw(img)
    if alpha > 0 and t < po + 0.6:
        mould(img, BOX_X, GROUND, fill if t < fl else 0, ang, lift, alpha)
        d = ImageDraw.Draw(img)
    # snow scoops flying from the bank into the box
    for k, st in enumerate((sc, sn, bx)):
        if st - 0.1 <= t < st + 0.35:
            q = prog(t, st - 0.1, 0.45)
            x = 300 + (BOX_X - 300) * q; y = 1150 - 220 * math.sin(math.pi * q) + 0 * q
            for j in range(5):
                r = 30 - j * 4; px = x - 26 * j; py = y + 10 * j * (0.5 - q)
                d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE, outline=(205, 222, 242), width=3)
    if pa <= t < pa + 0.5: snow_chunks(img, t, pa, BOX_X, GROUND - 120, 0.5, 6, 3)
    # Bunny hops in from the right with snow blocks
    if t >= l2 - 0.4:
        q = smooth(prog(t, l2 - 0.4, 0.6))
        bxp = 1200 - (1200 - 930) * q
        hop = hop_arc(t, [l2, hp, mk, mo] + cts, 0.35, 40)
        draw_bunny(img, t, bxp, GROUND, 0.5, "up" if t >= cts[0] - 0.1 else "hold", hop)
    # Pip
    pflip = None; lean = 0; lift = 0
    if sc - 0.2 <= t < bx + 0.4: pflip = 60; lean = -8
    if pa - 0.1 <= t < pa + 0.5: pflip = 120; lift = 40 * pulse(t, [pa, pa + 0.2], 0.2)
    if t >= cts[0] - 0.1: pflip = 120 if any(st <= t < st + 0.3 for st in cts) else None
    pip_std(img, t, 190, scale=0.6, flip=pflip, lean=lean, lift=lift + hop_arc(t, cts, 0.35, 30) if t >= cts[0] - 0.2 else lift, joy=t >= po)
    burst2(img, t, sc, "SCOOP!", 360, 820, ICE, 0.8, 90, DEEP)
    burst2(img, t, pa, "PAT, PAT!", BOX_X, 820, ORANGE, 0.8, 90, DEEP)
    burst2(img, t, fl, "FLIP!", BOX_X, 760, MINT, 0.7, 104, DEEP)
    burst2(img, t, po, "POP!", BOX_X, 820, PINK, 0.8, 120, DEEP)
    sound_bubble(img, t, hp, "MORE BLOCKS!", 760, 780, BUNC, 1.2, 60)
    for k, st in enumerate(cts):
        burst2(img, t, st, str(k + 1), SLOTS[k], 760, [RED, ORANGE, GREEN, BLUE][k], 0.6, 150, WHITE)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 2: build the dome
D_IX, D_BASE, D_R, D_HD = 650, 1225, 285, 320
PILE_X = 300
def scene_dome(img, t):
    th = "dome"
    times = dome_block_times(); ct = cap_t()
    bg_ = wt1(th, 1, "big"); sm = wt1(th, 1, "small"); pa = wt1(th, 2, "pat"); ti = wt1(th, 2, "tight")
    dm = wt1(th, 3, "dome"); wh = wt1(th, 3, "white")
    cap = prog(t, ct - 0.35, 0.35) if t >= ct - 0.35 else 0
    draw_igloo(img, t, D_IX, D_BASE, D_R, D_HD, times, cap=cap)
    d = ImageDraw.Draw(img)
    # pile of blocks by Pip, shrinking as they are used
    left = max(0, 3 - int(3 * prog(t, times[0], times[-1] - times[0] + 0.01)))
    for k in range(left):
        snow_block(d, PILE_X, GROUND - 30 - k * 46, 96, 52)
    # flying blocks
    for k, st in enumerate(times):
        if st - 0.4 <= t < st:
            q = smooth(prog(t, st - 0.4, 0.4))
            r, f0, f1, th0, th1 = LAYOUT[k]
            tx, ty = block_center(D_IX, D_BASE, D_R, D_HD, f0, f1, th0, th1)
            x = PILE_X + (tx - PILE_X) * q; y = GROUND - 80 + (ty - GROUND + 80) * q - 160 * math.sin(math.pi * q)
            sz = 1.0 - 0.45 * (r / 4)
            snow_block(d, x, y, 96 * sz, 54 * sz)
    rt = [st for st in times if st <= t]
    if bg_ - 0.1 <= t < sm - 0.1:
        r, f0, f1, th0, th1 = LAYOUT[1]
        sound_bubble(img, t, bg_, "BIG at the bottom!", D_IX, 820, ORANGE, sm - bg_, 58)
    if sm - 0.1 <= t < pa - 0.3:
        sound_bubble(img, t, sm, "small on top!", D_IX, 640, PINK, min(pa, ct) - sm - 0.05, 58)
    if t >= sm - 0.1 and t < min(pa - 0.3, ct - 0.1):
        ring_hl(img, t, sm - 0.1, min(pa - 0.3, ct - 0.1), D_IX, D_BASE - D_HD * 0.85, 90, PINK)
    for st in (pa, ti):
        if st <= t < st + 0.5: snow_chunks(img, t, st, D_IX - 220, D_BASE - 160, 0.5, 6, int(st * 10), 1)
    burst2(img, t, ct, "TOP BLOCK!", D_IX, 560, ICE, 0.9, 84, DEEP)
    burst2(img, t, pa, "PAT!", D_IX - 120, 780, ORANGE, 0.5, 100, DEEP)
    burst2(img, t, ti, "TIGHT!", D_IX - 60, 780, ORANGE, 0.8, 100, DEEP)
    burst2(img, t, dm, "A DOME!", D_IX, 700, MINT, 1.1, 110, DEEP)
    twinkles(img, t, wh - 0.2, (D_IX - D_R, D_BASE - D_HD - 40, D_IX + D_R, D_BASE - 40), 12, 1.6, 4)
    # Pip carries blocks, then pats the dome
    lift = 0; flip = None; x = 175; lean = 0
    if times[0] - 0.4 <= t < times[-1]:
        flip = 60 if int((t - times[0]) / 0.3) % 2 == 0 else 100
    if pa - 0.3 <= t < ti + 0.6:
        x = 175 + 120 * smooth(prog(t, pa - 0.3, 0.3)); flip = 60; lean = -10
        lift = 20 * pulse(t, [pa, ti], 0.25)
    elif t >= ti + 0.6:
        x = 295 - 120 * smooth(prog(t, ti + 0.6, 0.4))
    if t >= dm - 0.1: flip = 120; lift = 40 * pulse(t, [dm, wh], 0.4)
    pip_std(img, t, x, scale=0.58, flip=flip, lift=lift, lean=lean, joy=t >= dm - 0.1)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 3: door & light
G_IX, G_BASE, G_R, G_HD = 640, 1225, 300, 330
def scene_door(img, t):
    th = "door"
    dg = wt1(th, 0, "dig"); dr = wt1(th, 0, "door"); sd = we1(th, 0, "side")
    cr = wt1(th, 1, "crawls"); wa = wt1(th, 1, "warm"); l1e = line_e(th, 1)
    ch = wt1(th, 2, "chick"); li = wt1(th, 2, "light"); gl = wt1(th, 3, "glowing"); br = wt1(th, 3, "bright")
    lk = wt1(th, 3, "look")
    door = smooth(prog(t, dg - 0.1, sd - dg + 0.1))
    glow_a = 0.25 * smooth(prog(t, wa - 0.2, 0.4)) + 0.75 * smooth(prog(t, li - 0.1, 0.5))
    # sky darkens as the evening comes
    dk = smooth(prog(t, li, 2.5))
    if dk > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle([0, 0, W, 1075], fill=(30, 30, 90, int(110 * dk)))
        img.alpha_composite(lay)
        if dk > 0.3:
            d = ImageDraw.Draw(img); stars_field(d, 14, (40, 430, 1040, 820), 21, 3)
    if glow_a > 0.3:
        glow(img, G_IX, G_BASE - G_HD * 0.5, G_R * 1.25, (255, 200, 120), int(80 * glow_a), 6)
    draw_igloo(img, t, G_IX, G_BASE, G_R, G_HD, None, door=door, glow=glow_a)
    dp = door_open_poly(G_IX, G_BASE, G_R, G_HD, max(door, 0.01))
    if dg <= t < sd + 0.4:
        for st in (dg, dr, dr + 0.4):
            snow_chunks(img, t, st, G_IX, G_BASE - 40, 0.7, 9, int(st * 7), 1)
    # Pip walks to the door, crawls in, then peeks out
    if t < cr - 0.1:
        pip_std(img, t, 300, scale=0.56, flip=60 if dg <= t < sd else None, lean=-6 if dg <= t < sd else 0)
    elif t < cr + 0.6:
        q = smooth(prog(t, cr - 0.1, 0.7))
        x = 300 + (G_IX - 300) * q; s = 0.56 - 0.12 * q
        clip_draw(img, [(0, 0), (W, 0), (W, H), (0, H)] if q < 0.75 else dp,
                  lambda L: draw_pip(L, t, x, GROUND - 4, s, bob_amp=8, flip_override=60, lean=-14 * q, no_shadow=q > 0.7))
    elif t >= wa - 0.1:
        # Pip peeks out of the door
        pq = smooth(prog(t, wa - 0.1, 0.35))
        clip_draw(img, dp, lambda L: draw_pip(L, t, G_IX - (40 if t >= li else 0), G_BASE + 150 - 70 * pq, 0.44, bob_amp=6,
                                               flip_override=120 if t >= gl else 60, joy=True, no_shadow=True))
    # Chick flies in with a lantern and pops into the door
    if ch - 0.6 <= t < li + 0.25:
        q = smooth(prog(t, ch - 0.6, li - ch + 0.75))
        cx = 1150 + (G_IX + 50 - 1150) * q; cy = 760 + (G_BASE - 90 - 760) * q - 60 * math.sin(math.pi * q)
        flap = int(t * 12) % 2 == 0
        lantern(img, cx, cy + 90, 0.7, 0.6 + 0.4 * prog(t, li - 0.2, 0.3), t)
        d = ImageDraw.Draw(img); d.line([(cx, cy + 20), (cx, cy + 50)], fill=(90, 60, 50), width=4)
        draw_chick(img, t, cx, cy + 30, 0.5, flap)
    elif t >= li + 0.25:
        q = smooth(prog(t, li + 0.25, 0.35))
        clip_draw(img, dp, lambda L: (lantern(L, G_IX + 55, G_BASE - 50, 0.55, 1.0, t),
                                      draw_chick(L, t, G_IX + 55, G_BASE - 25 + 60 * (1 - q) - 10 * pulse(t, [gl, br], 0.4), 0.42, t >= gl)))
    # Bunny watches from the left
    hop = hop_arc(t, [gl, br], 0.4, 40)
    if t >= cr - 0.1:
        draw_bunny(img, t, 220, GROUND, 0.5, "up" if t >= lk - 0.1 else "down", hop)
    sound_bubble(img, t, dg, "DIG, DIG!", G_IX, 760, (210, 150, 90), 1.0, 64)
    sound_bubble(img, t, wa, "So warm!", G_IX + 40, 760, WARM, 1.0, 64)
    burst2(img, t, li, "LIGHT!", G_IX, 640, YEL, 0.9, 110, DEEP)
    burst2(img, t, gl, "GLOW!", G_IX, 620, WARM, 1.1, 120, DEEP)
    twinkles(img, t, gl, (G_IX - G_R, G_BASE - G_HD - 40, G_IX + G_R, G_BASE - 60), 14, 1.8, 6)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 4: cosy together (cut-away)
C_IX, C_BASE, C_R, C_HD = 560, 1225, 400, 420
STAR_POS = [(150, 470), (330, 540), (520, 455), (700, 520), (880, 600), (90, 640), (990, 700)]
def igloo_cut_back(img, t, g=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    outer = cap_poly(C_IX, C_BASE, C_R, C_HD, 0.0)
    d.polygon(outer, fill=(245, 248, 255))
    inner = cap_poly(C_IX, C_BASE, C_R - 30, C_HD - 30, 0.0)
    d.polygon(inner, fill=blend((150, 175, 220), (255, 214, 160), 0.55 * g))
    img.alpha_composite(lay)
    # back-wall seams (curved rows + staggered joints) clipped to the inside
    def seams(L):
        dd = ImageDraw.Draw(L)
        col = blend((120, 145, 195), (235, 170, 100), g) + (150,)
        for f in (0.2, 0.38, 0.55, 0.7, 0.83):
            hw = dome_hw(C_R - 30, C_HD - 30, f * (C_HD - 30))
            pts = [(C_IX + hw * math.sin(-math.pi / 2 + math.pi * i / 20), C_BASE - f * (C_HD - 30) + 26 * math.cos(-math.pi / 2 + math.pi * i / 20)) for i in range(21)]
            dd.line(pts, fill=col, width=4)
        for r, (f0, f1) in enumerate(((0.0, 0.2), (0.2, 0.38), (0.38, 0.55), (0.55, 0.7), (0.7, 0.83))):
            n = 7 - r
            for j in range(1, n):
                th_ = -math.pi / 2 + math.pi * (j + 0.5 * (r % 2)) / n
                if abs(th_) >= math.pi / 2: continue
                hm = (f0 + f1) / 2 * (C_HD - 30)
                x = C_IX + dome_hw(C_R - 30, C_HD - 30, hm) * math.sin(th_)
                y0 = C_BASE - f0 * (C_HD - 30) + 26 * math.cos(th_); y1 = C_BASE - f1 * (C_HD - 30) + 26 * math.cos(th_)
                dd.line([(x, y0), (x, y1)], fill=col, width=4)
    clip_draw(img, inner, seams)
    d = ImageDraw.Draw(img)
    d.ellipse([C_IX - 260, C_BASE - 70, C_IX + 260, C_BASE + 10], fill=(230, 90, 100))
    d.ellipse([C_IX - 230, C_BASE - 62, C_IX + 230, C_BASE + 2], outline=(255, 200, 120), width=6)

def igloo_cut_front(img, t, g=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    seam = blend((172, 196, 228), (255, 196, 100), 0.4 * g)
    n = 7
    for j in range(n):
        th0 = -math.pi / 2 + math.pi * j / n; th1 = th0 + math.pi / n
        pts = block_poly(C_IX, C_BASE + 30, C_R, C_HD, 0.0, 0.2, th0, th1)
        u = math.sin((th0 + th1) / 2)
        d.polygon(pts, fill=blend(SNOW, (205, 222, 245), 0.12 + 0.3 * max(0, u)))
        d.line(pts + [pts[0]], fill=seam, width=5, joint="curve")
        d.line(pts[6:9], fill=WHITE, width=3)
    img.alpha_composite(lay)

def scene_cosy(img, t):
    th = "cosy"
    sq = wt1(th, 0, "squeeze"); sn = wt1(th, 0, "snuggle"); ne = wt1(th, 0, "near")
    stp = star_pop_times(); cl = wt1(th, 1, "clear")
    co = wt1(th, 2, "cold"); ou = wt1(th, 2, "outside"); al = wt1(th, 2, "all"); inn = wt1(th, 2, "in")
    wk = wt1(th, 3, "work"); tg = wt1(th, 3, "together"); wi = wt1(th, 3, "win")
    d = ImageDraw.Draw(img)
    # clouds drift away, stars come out one by one
    cq = smooth(prog(t, stp[0] - 0.3, cl - stp[0] + 0.6))
    for k, st in enumerate(stp):
        p = pop_in(t, st, 0.35)
        if p > 0:
            x, y = STAR_POS[k]
            r = (22 + 6 * math.sin(t * 3 + k)) * min(1.2, p)
            star_shape(d, x, y, r, (255, 240, 150), 0.2 * math.sin(t + k))
    if t >= cl: twinkle_field(img, t, 0.5 * smooth(prog(t, cl, 0.5)))
    d = ImageDraw.Draw(img)
    for k, (x0, y0) in enumerate(((150, 560), (760, 500), (470, 640))):
        cloud(d, x0 + (-1 if k % 2 else 1) * 900 * cq, y0, 0.8, (120, 130, 180))
    # snow + wind outside (the igloo is drawn over them)
    snowfall(img, t, 0.5 + 0.8 * smooth(prog(t, co - 0.2, 0.4)), 8, 420, 1240)
    if co - 0.2 <= t < wk:
        wind_lines(img, t, smooth(prog(t, co - 0.2, 0.4)))
    igloo_cut_back(img, t, 1.0)
    lantern(img, C_IX, C_BASE - C_HD * 0.62, 0.85, 1.0, t)
    d = ImageDraw.Draw(img); d.line([(C_IX, C_BASE - C_HD + 34), (C_IX, C_BASE - C_HD * 0.62 - 56)], fill=(90, 60, 50), width=5)
    # friends inside (rise up from behind the front wall = crawling in)
    gin = C_BASE - 40
    win = t >= wi - 0.1
    hb = hop_arc(t, [wk, tg, wi], 0.4, 30)
    snug = smooth(prog(t, sn - 0.1, 0.5))
    bq = smooth(prog(t, sq - 0.3, 0.5)); cq2 = smooth(prog(t, sn - 0.3, 0.5))
    if bq > 0:
        draw_bunny(img, t, C_IX + 70 - 40 * snug, gin + 260 * (1 - bq), 0.56, "up" if win else ("hold" if snug > 0.5 else "down"), hb)
    if cq2 > 0:
        draw_chick(img, t, C_IX + 230 - 50 * snug, gin + 200 * (1 - cq2), 0.56, win or (sn <= t < sn + 0.5), hb)
    pip_std(img, t, C_IX - 150 + 30 * snug, ground=gin, scale=0.6, flip=120 if win else (60 if snug > 0.5 else None),
            lift=hb, joy=t >= sn, lean=8 * snug)
    igloo_cut_front(img, t, 1.0)
    if t >= sn: hearts_up(img, t, sn, C_IX, C_BASE - 260, 1.4, 6, 3)
    if t >= ne: hearts_up(img, t, ne, C_IX + 60, C_BASE - 240, 1.2, 4, 5)
    sound_bubble(img, t, sq, "SQUEEZE IN!", C_IX, 700, PINK, 1.0, 62)
    sound_bubble(img, t, co, "BRRR!", 900, 900, ICE, ou - co + 0.6, 66)
    sound_bubble(img, t, inn - 0.1, "WARM!", C_IX, 760, WARM, 1.0, 74)
    burst2(img, t, tg, "TEAMWORK!", 540, 640, MINT, 1.4, 110, DEEP)
    if win: confetti(img, t, wi, 2.0, 30, 11, 430)
    draw_label(img, t, th)

def wind_lines(img, t, amt=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = random.Random(7)
    for k in range(10):
        y = rng.uniform(560, 1160); sp = rng.uniform(700, 1100); ln = rng.uniform(80, 170)
        x = (rng.uniform(0, 1300) + sp * t) % 1400 - 200
        pts = [(x - ln + i * ln / 8, y + 6 * math.sin(i * 0.9 + t * 3)) for i in range(9)]
        d.line(pts, fill=(255, 255, 255, int(170 * amt)), width=5)
    img.alpha_composite(lay)

# ---------------------------------------------------------------- intro + outro
ICON_X = [250, 430, 650, 830]
I_BLOCK_X = 820
def scene_intro(img, t):
    snowfall(img, t, 0.5, 1)
    # hook: Pip crunches in from the left (3 steps), then a big snow block THUNKs down
    if t < 0.75:
        q = smooth(prog(t, 0.0, 0.75)); x = -120 + 560 * q
        draw_pip(img, t, x, 1225, 0.85, flip_override=35 if int(t / 0.22) % 2 else 5, lean=6 * math.sin(t * 14))
    else:
        jump = 70 * pulse(t, [TITLE_T[3]], 0.5) + 40 * pulse(t, [1.25], 0.35)
        draw_pip(img, t, 440, 1225, 0.85, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3], lift=jump)
    d = ImageDraw.Draw(img)
    if t >= 0.95:
        q = prog(t, 0.95, 0.3)
        y = 500 + (1225 - 70 - 500) * q * q
        snow_block(d, I_BLOCK_X, y, 200, 140)
        if t >= 1.25:
            snow_chunks(img, t, 1.25, I_BLOCK_X, 1200, 0.6, 10, 2, 1)
            burst2(img, t, 1.25, "THUNK!", I_BLOCK_X, 900, ICE, 0.8, 90, DEEP)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        tq = t - 0.75
        sc = 0.5 + 0.5 * ease_back(min(1, tq / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 140), "PIP BUILDS", fit_font(d, "PIP BUILDS", int(140 * sc), 1000), (150, 215, 255), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 285), "AN IGLOO!", fit_font(d, "AN IGLOO!", int(160 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 405), "A snowy story song", fit_font(d, "A snowy story song", int(64 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k in range(4):
        st = TITLE_T[0] + 0.25 + k * 0.32
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        hop = hop_arc(t, [st], 0.35, 30)
        dd = ImageDraw.Draw(img)
        x, y = ICON_X[k], 590 - hop
        r = 78 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        step_icon(img, k, x, y, 0.85 * min(1.15, p), t)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

O_IX, O_BASE, O_R, O_HD = 640, 1120, 250, 280
def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    waving = t >= oh["care"]
    hb = 26 * pulse(t, [oh["snowy"], oh["friends"], oh["build"], oh["anywhere"]], 0.45)
    snowfall(img, t, 0.3, 3)
    draw_igloo(img, t, O_IX, O_BASE, O_R, O_HD, None, door=1.0, glow=0.6)
    lantern(img, O_IX, O_BASE - 70, 0.45, 1.0, t)
    def wflip(ph): return 120 if (math.floor(t / (2 * E) + ph) % 2 == 0) else 70
    draw_bunny(img, t, 790, 1240, 0.55, "up" if waving else "down", hb * 0.6)
    draw_chick(img, t, 930, 1245, 0.5, waving and int(t * 6) % 2 == 0, hb * 0.7)
    draw_pip(img, t, 330, 1232, 0.74, flip_override=(wflip(0) if waving else (120 if t >= oh["friends"] else 60)), joy=t >= oh["friends"], lift=hb)
    for k in range(4):
        st = 18 * BAR + 0.1 + k * 0.25
        p = pop_in(t, st, 0.4)
        if p <= 0 or t >= end_t: continue
        x, y = 200 + k * 227, 560 - hop_arc(t, [st, oh["snowy"] + k * 0.1], 0.35, 24)
        dd = ImageDraw.Draw(img); r = 72 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        step_icon(img, k, x, y, 0.78 * min(1.15, p), t)
        outlined(dd, (x, y + r + 26), STEP[THEMES[k]], font(40, True), TCOL[THEMES[k]], stroke=DEEP, sw=5, anchor="mm")
    twinkles(img, t, oh["friends"], (100, 480, 980, 760), 14, 1.6, 9)
    hearts_up(img, t, oh["care"], 330, 920, 1.5, 6, 5)
    confetti(img, t, oh["anywhere"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE BUILT AN IGLOO!", fit_font(d, "WE BUILT AN IGLOO!", int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "Blocks, dome, light, friends!", fit_font(d, "Blocks, dome, light, friends!", 52, 900), WHITE, stroke=DEEP, sw=7, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"blocks": scene_blocks, "dome": scene_dome, "door": scene_door, "cosy": scene_cosy}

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
