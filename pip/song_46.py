"""Sing with Pip #46 — "Library Day with Pip!" — original STORY-SONG: Pip's first trip to the library, in 4 steps.
Original rhyme, original tune (Db major, 72 BPM, "toy-piano tiptoe": bright toy-piano off-beat chord stabs, staccato
bassoon-style tiptoe bass on 1 + 3 with pick-up 8ths, glockenspiel answers, finger snaps 2+4, soft brush shaker 8ths,
woodblock tick-tocks and a warm string pad; intro hook = a little library desk bell "ding", a page flutter, a soft "shh"
and a tiptoe toy-piano run up). Verses I-ii-IV-V (Db-Ebm-Gb-Ab); intro IV-V, outro IV-V-I.
Format: STORY-SONG (no refrain). Step 1 walk to the library + quiet voices (VOICE meter turns down to a whisper),
step 2 pick a book (books slide out of the shelf; Bunny picks a fish book for Pip, Pip picks a star book for Bunny),
step 3 borrow it (wait in line, card "beep", come back in 2 weeks: a 14-day calendar fills in),
step 4 read at home (story night on the sofa with Chick, gentle hands turn the pages, stars and fish pop out of the book).
NEW top device: a STORY PATH of 4 picture stops (door, book, library card, home) with a mini Pip that moves along and a
green tick on each finished step. NEW original character: Miss Tortoise the librarian (round glasses, purple bow).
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
TAN = (205, 172, 120)
WOOD = (160, 104, 62)
WOOD_D = (118, 72, 42)
WOOD_L = (196, 140, 90)
THEMES = ["walk", "pick", "borrow", "home"]
TNAME = {"walk": "STEP 1: QUIET VOICES", "pick": "STEP 2: PICK A BOOK", "borrow": "STEP 3: BORROW IT",
         "home": "STEP 4: READ AT HOME"}
TSUB = {"walk": ("Off to the library!", "Shh... little whispers!"), "pick": ("So many books!", "One for you, one for me!"),
        "borrow": ("Wait for your turn!", "Bring it back in 2 weeks!"), "home": ("Story night!", "Gentle hands, turn the page!")}
TCOL = {"walk": (90, 190, 255), "pick": (255, 150, 60), "borrow": (120, 210, 110), "home": (200, 150, 255)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["G#4", "C#5", "F5", "G#5", "F5", "D#5", "C#5"]
M2 = ["A#4", "D#5", "F#5", "A#5", "G#5", "F#5", "D#5"]
M3 = ["F#5", "A#5", "C#6", "A#5", "G#5", "F#5", "C#5"]
M4 = ["D#5", "G#5", "C6", "G#5", "D#5", "C5", "D#5"]
MO1 = ["C#5", "F#5", "A#5", "F#5", "A#5", "C#6", "A#5"]
MO2 = ["C5", "D#5", "G#5", "C6", "A#5", "G#5", "F5"]

VERSES = [
    ("walk", ["Off we go to town to-day,", "Li~brar~y is on the way!",
              "Hush, we use a qui-et voice,", "Lit-tle whis-pers, that's our choice!"]),
    ("pick", ["Rows and rows of books to see,", "Bun-ny picks a book for me!",
              "Pip picks one with stars that shine,", "One for you and one that's mine!"]),
    ("borrow", ["Here's the desk, we stand in line,", "Wait our turn, we're do-ing fine!",
                "Beep! The card says books can go,", "Back in two weeks, now we know!"]),
    ("home", ["Home we go and snug-gle tight,", "Chick comes too, it's sto-ry night!",
              "Gen-tle hands turn ev-ery page,", "Books are fun at ev-ery age!"]),
]
OUTRO = ["Li~brar~y, hoo-ray, hoo-ray!", "Let's go back an-oth-er day!"]
TITLE_WORDS = ["Library", "day", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("walk", 2, 6), ("pick", 6, 10), ("borrow", 10, 14), ("home", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.2 * E for k in range(4)]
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
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)

def outro_hits():
    return dict(lib=wt1("outro", 0, "library"), h1=wt1("outro", 0, "hooray"), h2=wt1("outro", 0, "hooray", 1),
                back=wt1("outro", 1, "back"), day=wt1("outro", 1, "day"), lets=wt1("outro", 1, "let's"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def walk_steps():
    a, b = verse_t("walk") + 0.1, line_e("walk", 1)
    return [a + k * 2 * E for k in range(int((b - a) / (2 * E)) + 1)]

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((done_t(th), "tick"))
    ev += [(st, "step") for st in walk_steps()]
    ev += [(wt1("walk", 1, "library"), "chime"), (wt1("walk", 2, "hush") - 0.3, "door"), (wt1("walk", 2, "hush"), "shh"),
           (wt1("walk", 3, "whispers"), "whisper"), (wt1("walk", 3, "choice"), "chimes")]
    ev += [(wt1("pick", 0, "rows"), "sparkle"), (wt1("pick", 1, "picks"), "slide"), (wt1("pick", 1, "me"), "pop"),
           (wt1("pick", 2, "picks"), "slide"), (wt1("pick", 2, "shine"), "chimes"), (wt1("pick", 3, "you"), "whoosh"),
           (wt1("pick", 3, "mine"), "chime")]
    ev += [(wt1("borrow", 1, "turn"), "step"), (wt1("borrow", 1, "fine"), "chime"), (wt1("borrow", 2, "beep"), "beep"),
           (wt1("borrow", 2, "go"), "chime"), (wt1("borrow", 3, "two"), "calendar"), (wt1("borrow", 3, "know"), "chimes")]
    ev += [(wt1("home", 0, "snuggle"), "whoosh"), (wt1("home", 1, "chick"), "hop"), (wt1("home", 1, "night"), "chimes"),
           (wt1("home", 2, "turn"), "flip"), (wt1("home", 2, "page"), "flip"), (wt1("home", 3, "fun"), "pop"),
           (wt1("home", 3, "age"), "chimes")]
    oh = outro_hits()
    ev += [(oh["h1"], "chimes"), (oh["h2"], "chimes"), (oh["day"], "chimes")]
    return ev
# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(46)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def toyp(m, d=0.7):
        # toy piano: struck metal rod — fundamental + stiff inharmonic partials, tiny detune shimmer
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t)
             + 0.45 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.22 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 18)
             + 0.12 * np.sin(2 * np.pi * f * 7.9 * t) * np.exp(-t * 30))
        return y * np.exp(-t * 5.5) * np.minimum(1, t / 0.0015) * np.clip((d - t) / 0.03, 0, 1)
    @functools.lru_cache(None)
    def bassoon(m, d=0.22):
        # staccato reedy bass: odd-heavy harmonics, soft attack, short
        t = T(d); f = midi_f(m)
        y = sum(np.sin(2 * np.pi * f * h * t) * a for h, a in ((1, 1.0), (2, 0.55), (3, 0.5), (4, 0.18), (5, 0.25), (7, 0.08)))
        return y * np.minimum(1, t / 0.018) * np.clip((d - t) / 0.05, 0, 1) * np.exp(-t * 3)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 12)) * np.exp(-t * 3.5) * np.minimum(1, t * 800)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def pad(ms, d):
        t = T(d); y = np.zeros(len(t))
        for m in ms:
            f = midi_f(m)
            for dt in (-0.003, 0.003):
                ph = 2 * np.pi * f * (1 + dt) * t
                y += np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.18 + np.sin(3 * ph) * 0.08
        return y * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.35, 0, 1)
    @functools.lru_cache(None)
    def snap():
        t = T(0.09); x = np.random.default_rng(21).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        return (x * 0.7 + np.sin(2 * np.pi * 2100 * t) * 0.4) * np.exp(-t * 75)
    @functools.lru_cache(None)
    def shaker(acc):
        t = T(0.08); x = np.random.default_rng(7 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * (50 if acc else 75)) * np.minimum(1, t / 0.015)
    @functools.lru_cache(None)
    def wblock(f=1300):
        t = T(0.08)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 60)
    @functools.lru_cache(None)
    def kick():
        t = T(0.2); fr = 50 + 60 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def noise_sw(d, sm, shape="sin"):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(sm) / sm, "same") * 3
        e = np.sin(np.pi * t / d) ** 2 if shape == "sin" else np.exp(-t * 12)
        return x * e * 0.35
    def hiss(d):
        # "shh": bright noise, high-passed
        t = T(d); x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(6) / 6, "same")
        return x * np.sin(np.pi * t / d) ** 1.5 * 0.5
    def creak(d=0.45):
        t = T(d); fr = 210 + 60 * np.sin(2 * np.pi * 3 * t) + 40 * t
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.3
        return y * np.sin(np.pi * t / d) * 0.5
    def beep(f=1560, d=0.12):
        t = T(d)
        return np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.01, 0, 1)
    def flip(st, g=0.16):
        add(noise_sw(0.22, 3), st, g); add(noise_sw(0.08, 2, "exp"), st + 0.18, g * 0.8)
    def chimes_up(st, g=0.035):
        for j, m in enumerate([85, 89, 92, 97, 101]): add(bell(m, 1.1), st + j * 0.06, g)

    CH = {"Db": (61, 65, 68), "Ebm": (63, 66, 70), "Gb": (66, 70, 73), "Ab": (68, 72, 75)}
    RT = {"Db": 37, "Ebm": 39, "Gb": 42, "Ab": 44}
    prog_ = ["Gb", "Ab"] + ["Db", "Ebm", "Gb", "Ab"] * 4 + ["Gb", "Ab", "Db"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # tiptoe bassoon: root on 1, fifth on 3, little pick-up 8ths on the "and" of 4
            for k, iv, g in ((0, 0, 0.3), (4, 7, 0.24), (6, 12, 0.14), (7, 7 if b % 2 else 10, 0.14)):
                if b == 0 and k < 4: continue
                add(bassoon(rt + 12 + iv, 0.24 if k < 6 else 0.16), t0 + k * E, g)
            # toy-piano off-beat chord stabs (beats 2 + 4) + a sparkly top on the "and"
            for k in (2, 6):
                for j, m in enumerate(cm): add(toyp(m + 12, 0.5), t0 + k * E + j * 0.008, 0.05)
            add(toyp(cm[2] + 24, 0.4), t0 + 3 * E, 0.035)
            add(pad(cm, BAR + 0.3), t0, 0.012 if b >= 2 else 0.008)
            if b >= 1:
                add(kick(), t0, 0.14); add(kick(), t0 + 4 * E, 0.1)
                add(snap(), t0 + 2 * E, 0.12); add(snap(), t0 + 6 * E, 0.12)
                for k in range(8): add(shaker(k % 2 == 1), t0 + k * E, 0.03 if k % 2 else 0.02)
                add(wblock(1500), t0 + 1 * E, 0.05); add(wblock(1150), t0 + 5 * E, 0.05)
            if role in (1, 3) or b == 18:
                # glockenspiel answer at the end of the bar
                ans = [cm[2] + 24, cm[1] + 24, cm[0] + 24] if role == 1 else [cm[0] + 24, cm[1] + 24, cm[2] + 24]
                for j, m in enumerate(ans): add(glock(m, 0.7), t0 + 6 * E + j * (E * 0.66), 0.05)
        else:
            for j, m in enumerate((61, 65, 68, 73, 77, 80)): add(toyp(m, 1.6), t0 + j * 0.05, 0.08)
            add(bassoon(49, 0.8), t0, 0.3); add(kick(), t0, 0.16)
            add(pad((61, 65, 68), 2.0), t0, 0.02)
    # intro hook: desk bell ding, page flutter, a soft "shh", tiptoe toy-piano run up
    add(bell(N["C#7"], 1.4), 0.05, 0.12); add(bell(N["G#6"], 1.2), 0.07, 0.06)
    for j in range(5): flip(0.35 + j * 0.07, 0.1)
    add(hiss(0.5), 0.75, 0.08)
    run = [N[x] for x in ("C#5", "D#5", "F5", "F#5", "G#5", "A#5", "C6", "C#6")]
    for j, m in enumerate(run): add(toyp(m, 0.35), 0.9 + j * 0.12, 0.06)
    for k in range(len(TITLE_T)):
        add(glock(N["C#6"] + [0, 4, 7, 12][k], 0.5), TITLE_T[k], 0.045)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.1)
        elif kind == "tick":
            add(glock(N["G#6"], 0.8), st, 0.08); add(glock(N["C#7"], 0.9), st + 0.09, 0.08)
        elif kind == "step": add(wblock(900), st, 0.06)
        elif kind == "chime": add(bell(N["G#6"], 0.8), st, 0.06); add(bell(N["C#7"], 0.8), st + 0.07, 0.05)
        elif kind == "chimes": chimes_up(st, 0.03)
        elif kind == "sparkle":
            for j in range(6): add(bell(N["C#7"] + [0, 4, 7, 12, 7, 4][j], 0.5), st + j * 0.09, 0.025)
        elif kind == "door": add(creak(0.5), st, 0.05)
        elif kind == "shh": add(hiss(0.7), st + 0.05, 0.07)
        elif kind == "whisper": add(hiss(0.35), st, 0.04); add(hiss(0.3), st + 0.4, 0.035)
        elif kind == "slide": add(noise_sw(0.35, 4), st, 0.14); add(bloop(300, 700, 0.2), st + 0.2, 0.05)
        elif kind == "whoosh": add(noise_sw(0.45, 7), st, 0.14)
        elif kind == "beep": add(beep(1560, 0.1), st, 0.06); add(beep(2080, 0.14), st + 0.13, 0.06)
        elif kind == "calendar":
            for j in range(7): add(wblock(1400 + j * 60), st + j * 0.06, 0.035)
        elif kind == "hop": add(boing(240, 0.35), st, 0.08)
        elif kind == "flip": flip(st)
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



# ---------------------------------------------------------------- Library kit (NEW original designs)
BOOK_COLS = [(235, 85, 85), (70, 140, 240), (255, 190, 50), (80, 185, 120), (190, 120, 240), (255, 140, 60), (90, 200, 210),
             (255, 120, 170)]
MOUTH, TONGUE = (170, 40, 60), (255, 120, 140)

@functools.lru_cache(None)
def book_img(col, icon, k=1.0):
    """closed book, front cover: spine band on the left, picture in the middle."""
    BW, BH = 150, 196
    c = tuple(col)
    def f(d, s):
        d.rounded_rectangle([6 * s, 4 * s, (BW - 2) * s, (BH - 2) * s], 12 * s, fill=(250, 246, 235))  # page edge
        d.rounded_rectangle([0, 0, (BW - 10) * s, (BH - 8) * s], 12 * s, fill=c)
        d.rectangle([0, 0, 24 * s, (BH - 8) * s], fill=darker(c, 40))
        d.rounded_rectangle([0, 0, 24 * s, (BH - 8) * s], 10 * s, fill=darker(c, 40))
        cx, cy = 80, 82
        d.rounded_rectangle([(cx - 44) * s, (cy - 46) * s, (cx + 44) * s, (cy + 46) * s], 14 * s, fill=lighter(c, 70))
        if icon == "star":
            d.polygon([(x * s, y * s) for x, y in star_pts(cx, cy + 3, 36, 0.46)], fill=(255, 215, 40))
            ell(d, s, (cx - 15, cy - 4, cx - 7, cy + 6), fill=INK); ell(d, s, (cx + 7, cy - 4, cx + 15, cy + 6), fill=INK)
            d.arc([(cx - 8) * s, (cy + 4) * s, (cx + 8) * s, (cy + 16) * s], 0, 180, fill=INK, width=3 * s)
        elif icon == "fish":
            poly(d, s, [(cx + 18, cy), (cx + 40, cy - 18), (cx + 40, cy + 18)], fill=(255, 150, 40))
            ell(d, s, (cx - 36, cy - 24, cx + 26, cy + 24), fill=(255, 150, 40))
            ell(d, s, (cx - 22, cy - 9, cx - 10, cy + 3), fill=INK)
            ell(d, s, (cx - 19, cy - 7, cx - 15, cy - 3), fill=WHITE)
        elif icon == "moon":
            ell(d, s, (cx - 30, cy - 30, cx + 30, cy + 30), fill=(255, 225, 120))
            ell(d, s, (cx - 12, cy - 38, cx + 40, cy + 18), fill=lighter(c, 70))
        elif icon == "heart":
            heart(d, cx * s, cy * s, 30 * s, (255, 90, 120))
        elif icon == "carrot":
            poly(d, s, [(cx - 10, cy - 20), (cx + 10, cy - 20), (cx, cy + 38)], fill=(255, 140, 40))
            for a in (-25, 0, 25):
                poly(d, s, [(cx, cy - 20), (cx + a * 0.6 - 6, cy - 44), (cx + a * 0.6 + 6, cy - 44)], fill=(80, 180, 90))
        for j in range(2):
            d.rounded_rectangle([(cx - 34) * s, (cy + 60 + j * 18) * s, (cx + 34 - j * 18) * s, (cy + 67 + j * 18) * s], 3 * s, fill=lighter(c, 90))
    return aa_layer((int(BW * k), int(BH * k)), lambda d, ss: f(d, int(round(ss * k))))

def put_book(img, col, icon, cx, cy, s=0.8, ang=0.0, sx=1.0):
    spr = cached_scaled("book", book_img, (tuple(col), icon), round(s, 2))
    if sx < 0.999:
        spr = spr.resize((max(1, int(spr.width * sx)), spr.height), Image.LANCZOS)
    put(img, spr, cx, cy, ang)

def bookshelf(d, x0, x1, y0, y1, rows, seed=1, gaps=()):
    d.rounded_rectangle([x0 - 14, y0 - 20, x1 + 14, y1 + 10], 10, fill=WOOD_D)
    d.rectangle([x0, y0, x1, y1], fill=(92, 58, 38))
    rh = (y1 - y0) / rows
    rng = random.Random(seed)
    for r in range(rows):
        yb = y0 + (r + 1) * rh
        x = x0 + 8
        while x < x1 - 30:
            bw = rng.randint(22, 40); bh = rh * rng.uniform(0.62, 0.9)
            skip = any(r == gr and gx - 4 <= x <= gx + gw for gr, gx, gw in gaps)
            if skip:
                gw = next(gw for gr, gx, gw in gaps if r == gr and gx - 4 <= x <= gx + gw)
                x += gw + 6; continue
            c = rng.choice(BOOK_COLS)
            if rng.random() < 0.12 and x + bw + 30 < x1:
                # a leaning book
                d.polygon([(x, yb - 12), (x + bw, yb - 12), (x + bw + 26, yb - 12 - bh * 0.9), (x + 26, yb - 12 - bh * 0.9)], fill=c)
                x += bw + 32; continue
            d.rounded_rectangle([x, yb - 12 - bh, x + bw, yb - 12], 4, fill=c)
            d.rectangle([x + 3, yb - 12 - bh * 0.78, x + bw - 3, yb - 12 - bh * 0.7], fill=lighter(c, 70))
            d.rectangle([x + 3, yb - 12 - bh * 0.28, x + bw - 3, yb - 12 - bh * 0.22], fill=darker(c, 30))
            x += bw + 3
        d.rectangle([x0 - 6, yb - 12, x1 + 6, yb + 2], fill=WOOD_L)
        d.rectangle([x0 - 6, yb, x1 + 6, yb + 4], fill=WOOD_D)

def shelf_row_y(y0, y1, rows, r):
    return y0 + (r + 1) * (y1 - y0) / rows - 12

def library_building(d, cx, base, s=1.0, door=0.0, warm=False):
    w = 500 * s; top = base - 400 * s
    wall = (250, 232, 200) if not warm else (255, 214, 170)
    # steps
    for j in range(3):
        d.rectangle([cx - w / 2 - 20 * s + j * 22 * s, base - (j + 1) * 22 * s, cx + w / 2 + 20 * s - j * 22 * s, base - j * 22 * s],
                    fill=(215, 205, 195) if j % 2 == 0 else (200, 190, 180))
    body_b = base - 66 * s
    d.rectangle([cx - w / 2, top, cx + w / 2, body_b], fill=wall)
    # band + sign
    d.rectangle([cx - w / 2 - 22 * s, top - 70 * s, cx + w / 2 + 22 * s, top], fill=(255, 245, 225))
    d.rectangle([cx - w / 2 - 22 * s, top - 6 * s, cx + w / 2 + 22 * s, top + 4 * s], fill=(210, 190, 160))
    f = font(int(56 * s), True)
    outlined(d, (cx, top - 34 * s), "LIBRARY", f, (60, 110, 200), stroke=WHITE, sw=max(2, int(4 * s)), anchor="mm")
    # pediment
    d.polygon([(cx - w / 2 - 34 * s, top - 70 * s), (cx + w / 2 + 34 * s, top - 70 * s), (cx, top - 200 * s)], fill=(220, 100, 85))
    d.polygon([(cx - w / 2 + 10 * s, top - 82 * s), (cx + w / 2 - 10 * s, top - 82 * s), (cx, top - 180 * s)], fill=(250, 238, 215))
    # open-book emblem in the pediment
    by = top - 112 * s
    d.polygon([(cx, by + 18 * s), (cx - 50 * s, by + 8 * s), (cx - 50 * s, by - 18 * s), (cx, by - 8 * s)], fill=(70, 140, 240))
    d.polygon([(cx, by + 18 * s), (cx + 50 * s, by + 8 * s), (cx + 50 * s, by - 18 * s), (cx, by - 8 * s)], fill=(90, 160, 255))
    # columns
    for j in (-2, -1, 1, 2):
        x = cx + j * w * 0.21 + (-1 if j < 0 else 1) * w * 0.03
        d.rectangle([x - 20 * s, top + 16 * s, x + 20 * s, body_b - 14 * s], fill=(255, 252, 245))
        d.rectangle([x - 28 * s, top + 4 * s, x + 28 * s, top + 18 * s], fill=(235, 225, 210))
        d.rectangle([x - 28 * s, body_b - 16 * s, x + 28 * s, body_b], fill=(235, 225, 210))
        for k in (-8, 0, 8):
            d.line([(x + k * s, top + 22 * s), (x + k * s, body_b - 20 * s)], fill=(232, 226, 215), width=max(1, int(3 * s)))
    # double door (opens outward: each leaf narrows)
    dw, dh = 130 * s, 200 * s
    dx0, dy0 = cx - dw / 2, body_b - dh
    d.rounded_rectangle([dx0 - 10 * s, dy0 - 10 * s, dx0 + dw + 10 * s, body_b], int(16 * s), fill=(200, 170, 130))
    d.rectangle([dx0, dy0, dx0 + dw, body_b], fill=(255, 225, 150) if door > 0 else (150, 90, 60))
    if door > 0:
        # warm light + shelves glimpse
        for j in range(3):
            yy = dy0 + 40 * s + j * 50 * s
            d.rectangle([dx0 + 10 * s, yy, dx0 + dw - 10 * s, yy + 8 * s], fill=WOOD)
            for k in range(6):
                d.rectangle([dx0 + 14 * s + k * 18 * s, yy - 34 * s, dx0 + 26 * s + k * 18 * s, yy], fill=BOOK_COLS[(j * 3 + k) % 8])
    lw = dw / 2 * (1 - 0.8 * door)
    for side in (0, 1):
        x0 = dx0 if side == 0 else dx0 + dw - lw
        d.rectangle([x0, dy0, x0 + lw, body_b], fill=(150, 90, 60), outline=(110, 62, 40), width=max(1, int(4 * s)))
        if lw > 20 * s:
            d.rectangle([x0 + 10 * s, dy0 + 14 * s, x0 + lw - 10 * s, dy0 + 80 * s], outline=(120, 70, 45), width=max(1, int(3 * s)))
            hx = x0 + lw - 14 * s if side == 0 else x0 + 14 * s
            d.ellipse([hx - 7 * s, dy0 + 110 * s, hx + 7 * s, dy0 + 124 * s], fill=GOLD)
    # windows
    for j in (-1, 1):
        x = cx + j * w * 0.36
        d.rounded_rectangle([x - 34 * s, top + 70 * s, x + 34 * s, top + 190 * s], int(30 * s), fill=(150, 205, 250), outline=WHITE, width=max(1, int(5 * s)))
        d.line([(x, top + 74 * s), (x, top + 186 * s)], fill=WHITE, width=max(1, int(4 * s)))

def door_center(cx, base, s=1.0):
    return cx, base - 66 * s

# ---------------------------------------------------------------- Miss Tortoise the librarian (NEW original character)
TORT, TORT_L, SHELL_C, SHELL_L, PLAST = (130, 195, 110), (170, 220, 145), (150, 110, 60), (190, 150, 90), (245, 225, 160)

@functools.lru_cache(None)
def tortoise_img(arm="down", blink=False, mouth=False, joy=False, k=1.0):
    SW, SH = 320, 380
    def f(d, s):
        cx = 160
        # shell rim seen behind the shoulders
        ell(d, s, (cx - 140, 150, cx + 140, 400), fill=SHELL_C)
        for j, (x, y) in enumerate(((cx - 105, 230), (cx + 105, 230), (cx - 118, 310), (cx + 118, 310))):
            ell(d, s, (x - 24, y - 26, x + 24, y + 26), fill=SHELL_L)
        # arms
        for side in (-1, 1):
            if arm == "scan" and side == 1:
                ell(d, s, (cx + 88, 170, cx + 140, 250), fill=TORT)
            elif arm == "wave" and side == -1:
                ell(d, s, (cx - 150, 130, cx - 100, 215), fill=TORT)
            else:
                ell(d, s, (cx + side * 112 - 26, 230, cx + side * 112 + 26, 320), fill=TORT)
        # plastron (front of the shell) with cardigan-like rows
        ell(d, s, (cx - 92, 170, cx + 92, 400), fill=PLAST)
        for j in range(3):
            y = 230 + j * 50
            d.arc([(cx - 70) * s, (y - 20) * s, (cx + 70) * s, (y + 20) * s], 20, 160, fill=(220, 195, 120), width=4 * s)
        # neck + head
        ell(d, s, (cx - 40, 130, cx + 40, 200), fill=TORT)
        ell(d, s, (cx - 82, 18, cx + 82, 170), fill=TORT)
        ell(d, s, (cx - 50, 100, cx + 50, 166), fill=TORT_L)
        # purple bow
        poly(d, s, [(cx, 176), (cx - 40, 156), (cx - 40, 198)], fill=(160, 90, 220))
        poly(d, s, [(cx, 176), (cx + 40, 156), (cx + 40, 198)], fill=(160, 90, 220))
        ell(d, s, (cx - 11, 165, cx + 11, 187), fill=(130, 70, 190))
        # eyes + round glasses
        for side in (-1, 1):
            ex = cx + side * 34
            if blink or joy:
                d.arc([(ex - 14) * s, 70 * s, (ex + 14) * s, 94 * s], 200, 340, fill=INK, width=5 * s)
            else:
                ell(d, s, (ex - 12, 68, ex + 12, 96), fill=INK)
                ell(d, s, (ex - 3, 72, ex + 5, 80), fill=WHITE)
            ell(d, s, (ex - 28, 54, ex + 28, 110), outline=(90, 60, 140), width=6)
            ell(d, s, (ex + side * 22 - 13, 112, ex + side * 22 + 13, 126), fill=(255, 160, 160))
        line(d, s, [(cx - 6, 80), (cx + 6, 80)], (90, 60, 140), 6)
        if mouth:
            ell(d, s, (cx - 16, 118, cx + 16, 146), fill=MOUTH); ell(d, s, (cx - 8, 132, cx + 8, 145), fill=TONGUE)
        else:
            d.arc([(cx - 20) * s, 108 * s, (cx + 20) * s, 138 * s], 20, 160, fill=INK, width=5 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def desk(d, x0, x1, top, base):
    d.rounded_rectangle([x0 - 16, top - 22, x1 + 16, top + 6], 10, fill=WOOD_L)
    d.rectangle([x0, top + 6, x1, base], fill=WOOD)
    for j in range(3):
        xx = x0 + (j + 0.5) * (x1 - x0) / 3
        d.rounded_rectangle([xx - (x1 - x0) / 7, top + 36, xx + (x1 - x0) / 7, base - 30], 10, outline=WOOD_D, width=5)

def lib_card(img, cx, cy, s=1.0, ang=0.0):
    spr = _card_spr(round(s, 2))
    put(img, spr, cx, cy, ang)

@functools.lru_cache(None)
def _card_spr(s):
    CW, CH_ = 150, 96
    def f(d, ss):
        d.rounded_rectangle([0, 0, (CW - 1) * ss, (CH_ - 1) * ss], 12 * ss, fill=(255, 250, 235), outline=(70, 140, 240), width=4 * ss)
        d.rectangle([4 * ss, 4 * ss, (CW - 5) * ss, 28 * ss], fill=(70, 140, 240))
        ell(d, ss, (12, 38, 50, 76), fill=(200, 225, 255))
        ell(d, ss, (22, 46, 40, 66), fill=NAVY)
        for j in range(10):
            x = 64 + j * 7
            d.rectangle([x * ss, 44 * ss, (x + (3 if j % 3 else 5)) * ss, 80 * ss], fill=INK)
    return aa_layer((int(CW * s), int(CH_ * s)), lambda d, ss: f(d, int(round(ss * s))))

def scanner(d, x, y, on=False):
    d.rounded_rectangle([x - 26, y - 22, x + 30, y + 22], 10, fill=(90, 95, 120))
    d.rounded_rectangle([x - 30, y - 6, x - 18, y + 6], 3, fill=(255, 70, 70) if on else (150, 60, 70))
    d.rounded_rectangle([x + 4, y + 10, x + 22, y + 60], 8, fill=(70, 75, 100))

def monitor(d, x, y, tick=0.0):
    d.rounded_rectangle([x - 62, y - 50, x + 62, y + 40], 10, fill=(60, 70, 100))
    d.rounded_rectangle([x - 52, y - 40, x + 52, y + 30], 6, fill=(190, 240, 210) if tick > 0 else (150, 200, 240))
    d.rectangle([x - 10, y + 40, x + 10, y + 62], fill=(60, 70, 100))
    d.rounded_rectangle([x - 40, y + 58, x + 40, y + 70], 5, fill=(60, 70, 100))
    if tick > 0:
        q = min(1, tick)
        pts = [(x - 26, y - 6), (x - 8, y + 12), (x + 28, y - 26)]
        if q < 0.5:
            d.line([pts[0], lerp(pts[0], pts[1], q / 0.5)], fill=GREEN, width=12)
        else:
            d.line([pts[0], pts[1], lerp(pts[1], pts[2], (q - 0.5) / 0.5)], fill=GREEN, width=12, joint="curve")

def calendar(img, t, t0, cx, cy, s=1.0):
    """14-day calendar: days fill in quickly, day 14 gets a book + star."""
    q = pop_in(t, t0, 0.4)
    if q <= 0: return
    s = s * min(1.1, q)
    d = ImageDraw.Draw(img)
    w, h = 330 * s, 270 * s
    d.rounded_rectangle([cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10], int(22 * s), fill=(40, 50, 90))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], int(22 * s), fill=WHITE, outline=(60, 80, 140), width=max(2, int(5 * s)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 74 * s], int(22 * s), fill=RED)
    d.rectangle([cx - w / 2, cy - h / 2 + 40 * s, cx + w / 2, cy - h / 2 + 74 * s], fill=RED)
    for j in (-1, 1):
        d.rounded_rectangle([cx + j * 90 * s - 8 * s, cy - h / 2 - 18 * s, cx + j * 90 * s + 8 * s, cy - h / 2 + 18 * s], int(6 * s), fill=(90, 95, 120))
    if s > 0.3:
        outlined(d, (cx, cy - h / 2 + 38 * s), "2 WEEKS", font(max(10, int(44 * s)), True), WHITE, stroke=(150, 30, 40), sw=max(1, int(4 * s)), anchor="mm")
    cw = 40 * s; x0 = cx - 3.5 * cw - 6 * s * 3; y0 = cy - h / 2 + 92 * s
    nshow = int(max(0, (t - t0 - 0.2)) / 0.07)
    for i in range(14):
        r, c = divmod(i, 7)
        x = x0 + c * (cw + 6 * s); y = y0 + r * (cw + 34 * s)
        filled = i < nshow
        d.rounded_rectangle([x, y, x + cw, y + cw + 16 * s], int(8 * s), fill=(255, 235, 150) if filled else (235, 238, 245))
        if s > 0.5:
            d.text((x + cw / 2, y + cw / 2 + 8 * s), str(i + 1), font=font(max(8, int(22 * s)), True), fill=INK if filled else (170, 170, 190), anchor="mm")
    if nshow >= 14:
        x = x0 + 6 * (cw + 6 * s) + cw / 2; y = y0 + (cw + 34 * s) + cw / 2 + 8 * s
        p = pop_in(t, t0 + 0.2 + 14 * 0.07, 0.35)
        rr = 34 * s * min(1.2, p)
        if rr > 2:
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GREEN, width=max(2, int(6 * s)))

def volume_meter(img, x, y, level, label_t=0.0):
    d = ImageDraw.Draw(img)
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([x - 120, y - 110, x + 120, y + 110], 30, fill=(255, 255, 255, 215))
    img.alpha_composite(pan); d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 120, y - 110, x + 120, y + 110], 30, outline=(90, 190, 255), width=6)
    # speaker
    sx, sy = x - 72, y - 10
    d.rectangle([sx - 20, sy - 16, sx, sy + 16], fill=NAVY)
    d.polygon([(sx, sy - 16), (sx + 26, sy - 38), (sx + 26, sy + 38), (sx, sy + 16)], fill=NAVY)
    for j in range(5):
        h = 18 + j * 15
        bx = x - 20 + j * 26
        on = j < level - 0.01
        c = [(80, 200, 120), (120, 210, 100), (255, 200, 60), (255, 140, 60), (240, 80, 80)][j]
        d.rounded_rectangle([bx, sy + 40 - h, bx + 18, sy + 40], 6, fill=c if on else (215, 222, 235))
    outlined(d, (x, y + 76), "VOICE", font(34, True), (90, 190, 255), stroke=DEEP, sw=4, anchor="mm")

def whisper_bubble(img, t, st, x, y, txt="psst", dur=1.0, seed=1):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    d = ImageDraw.Draw(img)
    a = int(255 * (1 - max(0, q - 0.7) / 0.3))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    sc = ease_back(min(1, q / 0.3))
    r = 50 * sc
    yy = y - 40 * q
    for dx in (-1.1, 0, 1.1):
        ld.ellipse([x + dx * r * 0.9 - r * 0.7, yy - r * 0.6, x + dx * r * 0.9 + r * 0.7, yy + r * 0.6], fill=(255, 255, 255, int(a * 0.92)))
    for j in range(3):
        cx_ = x - 30 - j * 22; cy_ = yy + r * 0.7 + j * 16
        rr = 9 - j * 2
        ld.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], fill=(255, 255, 255, int(a * 0.92)))
    img.alpha_composite(lay)
    if sc > 0.3:
        d = ImageDraw.Draw(img)
        d.text((x, yy), txt, font=font(max(10, int(34 * sc)), True), fill=(110, 130, 190), anchor="mm")

def floor_dot(d, x, y, txt, col):
    d.ellipse([x - 70, y - 20, x + 70, y + 20], fill=col)
    d.ellipse([x - 58, y - 13, x + 58, y + 13], fill=lighter(col, 50))
    d.text((x, y), txt, font=font(22, True), fill=WHITE, anchor="mm")

def open_book(img, cx, cy, w, page_q=None, pics=("star", "fish"), glow_amt=0.0):
    """big open book seen from the front; page_q in [0,1] = a page turning right->left."""
    d = ImageDraw.Draw(img)
    h = w * 0.5
    if glow_amt > 0: glow(img, cx, cy - h * 0.2, w * 0.7, (255, 240, 170), int(130 * glow_amt), 6)
    d = ImageDraw.Draw(img)
    d.polygon([(cx - w / 2 - 14, cy - h / 2 + 18), (cx, cy - h / 2 + 34), (cx + w / 2 + 14, cy - h / 2 + 18),
               (cx + w / 2 + 14, cy + h / 2 + 14), (cx, cy + h / 2 + 30), (cx - w / 2 - 14, cy + h / 2 + 14)], fill=(70, 140, 240))
    for side in (-1, 1):
        x_out = cx + side * w / 2
        d.polygon([(cx, cy - h / 2 + 18), (x_out, cy - h / 2), (x_out, cy + h / 2), (cx, cy + h / 2 + 16)], fill=(255, 252, 240))
        for j in range(3):
            yy = cy + h * 0.18 + j * 18
            xa, xb = (cx + side * 26, cx + side * (w / 2 - 26))
            d.line([(min(xa, xb), yy), (max(xa, xb) - (30 if j == 2 else 0), yy)], fill=(200, 200, 215), width=6)
    d.line([(cx, cy - h / 2 + 18), (cx, cy + h / 2 + 16)], fill=(215, 205, 190), width=4)
    # pictures
    for side, pic in zip((-1, 1), pics):
        px, py = cx + side * w / 4, cy - h * 0.12
        if pic == "star":
            d.polygon(star_pts(px, py, w * 0.09, 0.46), fill=(255, 205, 40))
            sparkle4(d, px + w * 0.1, py - w * 0.07, 10, (255, 200, 60))
        elif pic == "fish":
            d.polygon([(px + w * 0.05, py), (px + w * 0.11, py - w * 0.05), (px + w * 0.11, py + w * 0.05)], fill=(255, 150, 40))
            d.ellipse([px - w * 0.09, py - w * 0.055, px + w * 0.07, py + w * 0.055], fill=(255, 150, 40))
            d.ellipse([px - w * 0.06, py - w * 0.02, px - w * 0.035, py + w * 0.005], fill=INK)
        elif pic == "moon":
            d.ellipse([px - w * 0.08, py - w * 0.08, px + w * 0.08, py + w * 0.08], fill=(255, 220, 110))
            d.ellipse([px - w * 0.03, py - w * 0.11, px + w * 0.12, py + w * 0.04], fill=(255, 252, 240))
        elif pic == "penguin":
            d.ellipse([px - w * 0.06, py - w * 0.08, px + w * 0.06, py + w * 0.08], fill=NAVY)
            d.ellipse([px - w * 0.04, py - w * 0.03, px + w * 0.04, py + w * 0.075], fill=WHITE)
            d.polygon([(px - 8, py - w * 0.035), (px + 8, py - w * 0.035), (px, py - w * 0.015)], fill=ORANGE)
    if page_q is not None and 0 < page_q < 1:
        # turning page: its outer edge travels from the right edge, over the spine, to the left edge
        a = math.pi * page_q
        ex = cx + (w / 2) * math.cos(a)
        lift = (h * 0.18) * math.sin(a)
        pts = [(cx, cy - h / 2 + 18), (ex, cy - h / 2 - lift), (ex, cy + h / 2 - lift * 0.6), (cx, cy + h / 2 + 16)]
        d.polygon(pts, fill=(240, 236, 225) if page_q < 0.5 else (255, 252, 244), outline=(200, 195, 185))

def moon(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 238, 160))
    d.ellipse([x - r * 0.5, y - r * 0.3, x - r * 0.2, y], fill=(240, 220, 140))
    d.ellipse([x + r * 0.2, y + r * 0.2, x + r * 0.45, y + r * 0.45], fill=(240, 220, 140))

def lamp(img, x, base, on=1.0):
    d = ImageDraw.Draw(img)
    if on > 0: glow(img, x, base - 330, 230, (255, 220, 140), int(110 * on), 6)
    d = ImageDraw.Draw(img)
    d.rectangle([x - 6, base - 300, x + 6, base], fill=(120, 90, 70))
    d.ellipse([x - 50, base - 20, x + 50, base + 6], fill=(120, 90, 70))
    d.polygon([(x - 70, base - 280), (x + 70, base - 280), (x + 46, base - 380), (x - 46, base - 380)], fill=(255, 210, 120))

def sofa(d, x0, x1, seat, base):
    d.rounded_rectangle([x0, seat - 230, x1, seat + 20], 60, fill=(230, 110, 110))
    d.rounded_rectangle([x0 - 40, seat - 110, x0 + 70, base], 40, fill=(210, 90, 95))
    d.rounded_rectangle([x1 - 70, seat - 110, x1 + 40, base], 40, fill=(210, 90, 95))
    d.rounded_rectangle([x0 + 50, seat - 20, x1 - 50, base], 30, fill=(240, 125, 120))
    for j in range(2):
        xx = x0 + 50 + (j + 1) * (x1 - x0 - 100) / 3
        d.line([(xx, seat - 10), (xx, seat + 60)], fill=(215, 100, 100), width=5)

def mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

# ---------------------------------------------------------------- backgrounds
def _sky_street(top=(150, 210, 255), bot=(220, 240, 255), grass=(120, 200, 110), ground_y=1200, warm=False):
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.rectangle([0, ground_y - 40, W, H], fill=grass)
    d.rectangle([0, ground_y - 6, W, H], fill=(215, 205, 195))
    for x in range(0, W, 120):
        d.line([(x, ground_y - 6), (x - 40, H)], fill=(200, 190, 180), width=4)
    return bg

def interior(seed=3, gaps=()):
    bg = vgrad((255, 240, 215), (250, 225, 190)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    # wallpaper dots
    rng = random.Random(seed)
    for k in range(70):
        x, y = rng.uniform(0, W), rng.uniform(430, 1150)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(250, 215, 175))
    bookshelf(d, 60, 500, 470, 1150, 5, seed, gaps)
    bookshelf(d, 580, 1020, 470, 1150, 5, seed + 5, gaps)
    # wooden floor
    d.rectangle([0, 1160, W, H], fill=(205, 150, 100))
    for j in range(6):
        y = 1180 + j * 45
        d.line([(0, y), (W, y)], fill=(185, 130, 85), width=3)
    # round reading rug
    d.ellipse([140, 1170, 940, 1260], fill=(120, 180, 230))
    d.ellipse([200, 1182, 880, 1248], fill=(150, 205, 245))
    return bg

GAP_FISH = (1, 300, 46)    # (row, x, width) on the left shelf — Bunny's pick (fish book)
GAP_STAR = (2, 760, 46)    # right shelf — Pip's pick (star book)

def background(theme):
    if theme == "intro":
        bg = _sky_street()
        d = ImageDraw.Draw(bg)
        cloud(d, 170, 520, 0.6); cloud(d, 880, 470, 0.5)
        tree(d, 70, 1170, 0.9)
        library_building(d, 640, 1165, 0.82)
        return bg
    if theme == "walk":
        bg = _sky_street()
        d = ImageDraw.Draw(bg)
        cloud(d, 150, 560, 0.55); cloud(d, 520, 480, 0.4)
        tree(d, 90, 1170, 1.0, (90, 180, 100))
        return bg
    if theme == "inside":
        return interior(3)
    if theme == "pick":
        return interior(11, (GAP_FISH, GAP_STAR))
    if theme == "borrow":
        bg = interior(23)
        d = ImageDraw.Draw(bg)
        floor_dot(d, 330, 1222, "WAIT HERE", (255, 150, 60))
        return bg
    if theme == "home":
        bg = vgrad((110, 95, 175), (75, 65, 140)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        # window with night sky
        d.rounded_rectangle([110, 440, 470, 780], 24, fill=(235, 220, 200))
        sky = vgrad((25, 35, 95), (60, 70, 150), 320, 300).convert("RGBA")
        bg.alpha_composite(sky, (130, 460)); d = ImageDraw.Draw(bg)
        stars_field(d, 26, (140, 470, 440, 750), 5, 3)
        moon(d, 360, 560, 52)
        d.line([(290, 460), (290, 760)], fill=(235, 220, 200), width=12)
        d.line([(130, 610), (450, 610)], fill=(235, 220, 200), width=12)
        d.rectangle([90, 780, 490, 800], fill=(220, 200, 180))
        # little bookshelf with our library books + rug + floor
        d.rectangle([0, 1180, W, H], fill=(160, 110, 80))
        d.ellipse([60, 1190, 1020, 1300], fill=(255, 180, 120))
        d.ellipse([140, 1205, 940, 1285], fill=(255, 205, 150))
        sofa(d, 150, 930, 1110, 1200)
        return bg
    if theme == "outro":
        bg = _sky_street((255, 170, 120), (255, 225, 170), (130, 190, 100))
        d = ImageDraw.Draw(bg)
        sun(d, 900, 640, 54, (255, 235, 140))
        cloud(d, 180, 520, 0.5, (255, 240, 225))
        library_building(d, 540, 1150, 0.78, 0.0, True)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- STORY PATH strip (top device)
STX = [200, 420, 640, 860]
SY = 322

@functools.lru_cache(None)
def step_icon(th, size):
    S_ = 120
    def f(d, s):
        if th == "walk":     # arched door
            d.rounded_rectangle([30 * s, 18 * s, 90 * s, 110 * s], 26 * s, fill=(150, 90, 60))
            d.rectangle([30 * s, 60 * s, 90 * s, 110 * s], fill=(150, 90, 60))
            d.line([(60 * s, 26 * s), (60 * s, 110 * s)], fill=(110, 62, 40), width=4 * s)
            d.ellipse([46 * s, 66 * s, 54 * s, 74 * s], fill=GOLD); d.ellipse([66 * s, 66 * s, 74 * s, 74 * s], fill=GOLD)
        elif th == "pick":   # stack of books
            for j, c in enumerate(((235, 85, 85), (70, 140, 240), (255, 190, 50))):
                y = 92 - j * 28
                d.rounded_rectangle([(22 + j * 6) * s, (y - 24) * s, (98 - j * 4) * s, y * s], 6 * s, fill=c)
                d.rectangle([(30 + j * 6) * s, (y - 16) * s, (90 - j * 4) * s, (y - 12) * s], fill=WHITE)
        elif th == "borrow": # library card
            d.rounded_rectangle([14 * s, 30 * s, 106 * s, 92 * s], 10 * s, fill=(255, 250, 235), outline=(70, 140, 240), width=4 * s)
            d.rectangle([17 * s, 33 * s, 103 * s, 48 * s], fill=(70, 140, 240))
            for j in range(8):
                d.rectangle([(48 + j * 6) * s, 56 * s, (51 + j * 6 + (2 if j % 3 == 0 else 0)) * s, 84 * s], fill=INK)
            ell(d, s, (22, 56, 42, 80), fill=NAVY)
        else:                # house with a moon
            d.polygon([(60 * s, 14 * s), (112 * s, 58 * s), (8 * s, 58 * s)], fill=(220, 100, 85))
            d.rectangle([22 * s, 56 * s, 98 * s, 108 * s], fill=(255, 225, 170))
            d.rectangle([50 * s, 74 * s, 70 * s, 108 * s], fill=(150, 90, 60))
            d.rectangle([28 * s, 66 * s, 44 * s, 82 * s], fill=(255, 210, 90))
            d.ellipse([84 * s, 8 * s, 108 * s, 32 * s], fill=(255, 225, 110))
            d.ellipse([92 * s, 4 * s, 114 * s, 26 * s], fill=(0, 0, 0, 0))
    spr = aa_layer((S_, S_), f)
    return spr.resize((size, size), Image.LANCZOS)

@functools.lru_cache(None)
def _mini_pip(size): return mini_pip(size)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([100, SY - 70, 960, SY + 72], 36, fill=(120, 80, 50))
    d.rounded_rectangle([112, SY - 58, 948, SY + 60], 28, fill=(255, 238, 205))
    dts = [done_t(th) for th in THEMES]
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    # dotted path
    for k in range(3):
        x0, x1 = STX[k] + 56, STX[k + 1] - 56
        lit = all_lit or t >= dts[k]
        for j in range(5):
            x = x0 + (x1 - x0) * (j + 0.5) / 5
            d.ellipse([x - 6, SY - 6, x + 6, SY + 6], fill=GREEN if lit else (205, 180, 150))
    for k in range(4):
        x = STX[k]; th = THEMES[k]
        got = all_lit or t >= dts[k]
        hot = (k == cur and not got)
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 50 * (1 + 0.15 * pul + (0.05 * math.sin(t * 6) if hot else 0))
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=WHITE if got or hot else (235, 220, 195),
                  outline=YEL if hot else (TCOL[th] if got else (205, 180, 150)), width=7 if hot else 5)
        ic = step_icon(th, int(76 * (1 + 0.15 * pul)))
        if not (got or hot):
            ic = ic.copy(); ic.putalpha(ic.getchannel("A").point(lambda v: v * 0.4))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2)))
        d = ImageDraw.Draw(img)
        if got:
            bx, by = x + 38, SY + 36
            d.ellipse([bx - 22, by - 22, bx + 22, by + 22], fill=GREEN, outline=WHITE, width=4)
            d.line([(bx - 10, by), (bx - 2, by + 8), (bx + 11, by - 9)], fill=WHITE, width=6)
        else:
            d.text((x - 36, SY - 40), str(k + 1), font=font(26, True), fill=(150, 110, 80), anchor="mm")
    # mini Pip walks along the path
    if not all_lit:
        if cur is None:
            px = STX[0] if t < verse_t(THEMES[0]) else STX[3]
        else:
            px = STX[cur]
            if cur > 0:
                q = smooth(prog(t, verse_t(THEMES[cur]), 0.6))
                px = STX[cur - 1] + (STX[cur] - STX[cur - 1]) * q
        hop = 10 * abs(math.sin(t * math.pi / (2 * E)))
        mp = _mini_pip(54)
        img.alpha_composite(mp, (int(px - 40 - mp.width / 2), int(SY + 20 - mp.height / 2 - hop)))

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(96 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TSUB[th][1] if t >= line_t(th, 2) - 0.2 else TSUB[th][0]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def step_done_fx(img, t, th):
    dt = done_t(th)
    twinkles(img, t, dt, (200, 560, 1000, 1100), 12, 1.5, 5)
    burst2(img, t, dt, "STEP DONE!", 540, 520, GREEN, 0.9, 74)

# ---------------------------------------------------------------- lyrics
BOOKC, QUIET, CARDC, NIGHT = (255, 150, 60), (120, 170, 255), (90, 190, 110), (190, 150, 255)
COLW = {"off": YEL, "go": YEL, "town": YEL, "today": YEL, "library": (90, 190, 255), "way": YEL,
        "hush": QUIET, "quiet": QUIET, "voice": QUIET, "little": QUIET, "whispers": QUIET, "choice": PINK,
        "rows": BOOKC, "books": BOOKC, "book": BOOKC, "see": YEL, "bunny": BUNC, "picks": BOOKC, "me": PINK,
        "pip": PIPC, "stars": YEL, "shine": YEL, "one": BOOKC, "you": PINK, "mine": PINK,
        "here's": CARDC, "desk": CARDC, "stand": CARDC, "line": CARDC, "wait": CARDC, "turn": CARDC, "fine": PINK,
        "beep": RED, "card": (90, 160, 255), "says": CARDC, "can": CARDC, "back": YEL, "two": YEL, "weeks": YEL,
        "know": PINK, "home": NIGHT, "snuggle": PINK, "tight": PINK, "chick": YEL, "comes": YEL, "too": YEL,
        "story": NIGHT, "night": NIGHT, "gentle": PINK, "hands": PINK, "every": NIGHT, "page": NIGHT,
        "fun": YEL, "age": PINK, "hooray": PINK, "let's": YEL, "another": YEL, "day": YEL, "with": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- shared verse helpers
GROUND = 1200
def pip_book_pos(x, ground, s, ret):
    return x, ground + 8 + ret[0] - 440 * s * 0.36

def bunny_book_pos(x, ground, s, hop=0.0):
    return x, ground - 400 * s * 0.4 - hop

# ---------------------------------------------------------------- verse 1: walk to the library, quiet voices
LIB_X, LIB_S = 760, 0.95
def walk_x(t, x0, x1):
    th = "walk"
    a, b = verse_t(th) + 0.1, line_e(th, 1) + 0.1
    q = prog(t, a, b - a)
    return x0 + (x1 - x0) * q

def scene_walk(img, t):
    th = "walk"
    inside_t = wt1(th, 2, "hush") - 0.25
    door_q = smooth(prog(t, wt1(th, 1, "library") + 0.4, 0.6))
    steps = walk_steps()
    if t < inside_t + 0.3:
        d = ImageDraw.Draw(img)
        library_building(d, LIB_X, GROUND, LIB_S, door_q)
        lib = wt1(th, 1, "library")
        if t >= lib:
            ring_hl(img, t, lib, line_e(th, 1) + 0.3, LIB_X, GROUND - 420 * LIB_S, 200, (90, 190, 255))
            twinkles(img, t, lib, (520, 620, 1000, 820), 10, 1.4, 3)
        px = walk_x(t, 150, 560); bx = px - 170
        hop = hop_arc(t, steps, 0.4, 26)
        draw_bunny(img, t, bx, GROUND, 0.72, "down", hop_arc(t, [s + E for s in steps], 0.4, 24))
        draw_pip(img, t, px, GROUND, 0.75, bob_amp=6, lift=hop, lean=-6, joy=t >= lib)
        burst(img, t, wt1(th, 0, "go"), "LET'S GO!", 420, 700, YEL, 0.8, 84)
    if t >= inside_t:
        a = smooth(prog(t, inside_t, 0.3))
        ins = bg_cached("inside").copy()
        draw_bunny(ins, t, 330, GROUND, 0.75, "down", 18 * pulse(t, word_times(th, 3, "whispers"), 0.5))
        lean = 10 * window_amt(t, wt1(th, 3, "little") - 0.2, line_e(th, 3), 0.25)
        draw_pip(ins, t, 560, GROUND, 0.8, bob_amp=6, sway=2, lean=-lean, flip_override=-15 if t < done_t(th) else None,
                 mouth=False if t < line_t(th, 3) + 0.1 and t > wt1(th, 2, "hush") + 0.5 else None, joy=t >= done_t(th))
        # VOICE meter turns down from 5 to 1
        lv = 5 - 4 * smooth(prog(t, wt1(th, 2, "hush"), max(0.5, line_e(th, 2) - wt1(th, 2, "hush"))))
        mq = pop_in(t, inside_t + 0.2, 0.4)
        if mq > 0.5: volume_meter(ins, 850, 620, lv)
        sound_bubble(ins, t, wt1(th, 2, "hush"), "Shhh...", 620, 760, (120, 170, 255), 1.1, 64)
        for k, st in enumerate(word_times(th, 3, "whispers") + [wt1(th, 3, "choice")]):
            whisper_bubble(ins, t, st, 470 + k * 120, 820 - k * 40, "psst" if k == 0 else "shh", 1.1, k)
        step_done_fx(ins, t, th)
        if a < 1:
            img.paste(Image.blend(img, ins, a))
        else:
            img.paste(ins)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 2: pick a book
FISH_COL, STAR_COL = (70, 140, 240), (190, 120, 240)
def gap_slot(gap, left=True):
    r, x, w = gap
    x0, y0, y1 = (60, 470, 1150) if left else (580, 470, 1150)
    yb = shelf_row_y(y0, y1, 5, r)
    return x + w / 2, yb - 70

def book_path(t, slot, t_out, holder_fn, t_hand):
    """returns (x, y, sx, ang, s) for a book sliding out of a shelf slot, then flying to a holder."""
    sx0, sy0 = slot
    if t < t_out:
        return sx0, sy0, 0.28, 0, 0.72
    q1 = smooth(prog(t, t_out, 0.45))
    if t < t_hand:
        x = sx0; y = sy0 + 20 * q1
        return x, y - 30 * q1 + 8 * math.sin(t * 5) * q1, 0.28 + 0.72 * q1, 8 * math.sin(t * 4) * q1, 0.72
    hx, hy = holder_fn(t)
    q2 = smooth(prog(t, t_hand, 0.45))
    x = sx0 + (hx - sx0) * q2; y = sy0 - 10 + (hy - sy0 + 10) * q2 - 120 * math.sin(math.pi * q2)
    return x, y, 1.0, 0, 0.72 - 0.12 * q2

PICK_PIP, PICK_BUN = (300, GROUND), (780, GROUND)
def scene_pick(img, t):
    th = "pick"
    d = ImageDraw.Draw(img)
    rows = wt1(th, 0, "rows")
    if t >= rows:
        # a sparkle wave runs along the shelves
        q = (t - rows) / 1.4
        if q < 1:
            for k in range(6):
                x = 80 + (940 * q + k * 160) % 940
                sparkle4(d, x, 520 + (k * 113) % 560, 14 + 8 * math.sin(t * 9 + k), (255, 250, 200))
    hop_p = hop_arc(t, [wt1(th, 1, "me"), wt1(th, 2, "shine"), done_t(th)], 0.45, 40)
    hop_b = hop_arc(t, [wt1(th, 1, "picks"), wt1(th, 3, "you")], 0.45, 30)
    bx, bg_ = PICK_BUN
    holding = t >= wt1(th, 1, "picks")
    draw_bunny(img, t, bx, bg_, 0.8, "hold" if holding else ("up" if t >= rows else "down"), hop_b)
    ret = draw_pip(img, t, PICK_PIP[0], PICK_PIP[1], 0.82, bob_amp=8, lift=hop_p,
                   flip_override=60 if t >= wt1(th, 1, "me") - 0.2 else None, joy=t >= wt1(th, 2, "shine"))
    pip_hold = lambda tt: pip_book_pos(PICK_PIP[0], PICK_PIP[1], 0.82, ret)
    bun_hold = lambda tt: bunny_book_pos(bx, bg_, 0.8, hop_b)
    # fish book: Bunny pulls it out ("picks"), gives it to Pip on "me"
    fx, fy, fsx, fang, fs = book_path(t, gap_slot(GAP_FISH, True), wt1(th, 1, "picks") - 0.1, pip_hold, wt1(th, 1, "me") - 0.35)
    # star book: Pip's pick ("picks" in line 3), lands with Pip on "shine", then goes to Bunny on "you"
    t_star = wt1(th, 2, "picks") - 0.1
    sxx, syy, ssx, sang, ss = book_path(t, gap_slot(GAP_STAR, False), t_star, pip_hold, wt1(th, 2, "shine") - 0.35)
    t_give = wt1(th, 3, "you") - 0.3
    if t >= t_give:
        p0 = pip_hold(t); p1 = bun_hold(t)
        q = smooth(prog(t, t_give, 0.5))
        sxx = p0[0] + 60 * (1 - q) + (p1[0] - p0[0] - 60) * q
        syy = p0[1] - 40 + (p1[1] - p0[1] + 40) * q - 160 * math.sin(math.pi * q)
        ss = 0.6
    # draw: star book before the fish book while both are on Pip
    on_pip_star = wt1(th, 2, "shine") - 0.35 <= t < t_give
    if on_pip_star:
        fx_, fy_ = fx - 50, fy + 10
        put_book(img, STAR_COL, "star", sxx + 55, syy - 30, ss, 8, ssx)
        put_book(img, FISH_COL, "fish", fx_, fy_, fs, -6, fsx)
    else:
        put_book(img, FISH_COL, "fish", fx, fy, fs, 0, fsx)
        put_book(img, STAR_COL, "star", sxx, syy, ss, sang, ssx)
    sh = wt1(th, 2, "shine")
    if t >= sh:
        twinkles(img, t, sh, (sxx - 120, syy - 140, sxx + 160, syy + 60), 10, 1.4, 8)
    ring_hl(img, t, wt1(th, 1, "picks") - 0.1, wt1(th, 1, "picks") + 0.6, *gap_slot(GAP_FISH, True), 90, BUNC)
    ring_hl(img, t, t_star, t_star + 0.7, *gap_slot(GAP_STAR, False), 90, PIPC)
    burst(img, t, wt1(th, 1, "me"), "FOR ME?", 330, 720, PIPC, 0.8, 80)
    burst(img, t, wt1(th, 3, "you"), "FOR YOU!", 760, 700, BUNC, 0.8, 80)
    hearts_up(img, t, wt1(th, 3, "mine"), 540, 880, 1.4, 6, 4)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 3: borrow it at the desk
DESK_X0, DESK_X1, DESK_TOP = 600, 1010, 1000
TORT_X = 800
def scene_borrow(img, t):
    th = "borrow"
    beep = wt1(th, 2, "beep")
    turn = wt1(th, 1, "turn")
    fine = wt1(th, 1, "fine")
    # Miss Tortoise behind the desk
    arm = "scan" if beep - 0.4 <= t < beep + 1.0 else ("wave" if wt1(th, 0, "here's") - 0.1 <= t < line_e(th, 0) else "down")
    lo = last_onset(t)
    spr = cached_scaled("tort", tortoise_img, (arm, (t % 4.1) < 0.12, False, t >= wt1(th, 2, "go")), 0.9)
    tb = 12 * math.sin(t * 2.2)
    comp(img, spr, TORT_X - spr.width / 2, DESK_TOP + 60 - spr.height + tb)
    d = ImageDraw.Draw(img)
    desk(d, DESK_X0, DESK_X1, DESK_TOP, GROUND + 10)
    monitor(d, 935, DESK_TOP - 92, prog(t, beep + 0.25, 0.4))
    # stack of books on the desk
    for j, c in enumerate(((235, 85, 85), (255, 190, 50), (80, 185, 120))):
        d.rounded_rectangle([630 + j * 4, DESK_TOP - 30 - j * 26, 740 - j * 6, DESK_TOP - 6 - j * 26], 5, fill=c)
    on = beep <= t < beep + 0.6
    scx, scy = TORT_X + 120, DESK_TOP - 120 + tb
    if arm == "scan":
        scanner(d, scx, scy, on)
        if on:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(scx - 30, scy - 6), (scx - 30, scy + 6), (640, DESK_TOP - 70), (640, DESK_TOP - 150)], fill=(255, 60, 60, 90))
            img.alpha_composite(lay)
    # Chick at the front: gets her book scanned, then hops away on "turn"
    cq = smooth(prog(t, turn - 0.2, 0.9))
    cx_ = 520 + 620 * cq
    if cx_ < 1150:
        draw_chick(img, t, cx_, GROUND, 0.7, cq > 0, 30 * abs(math.sin(cq * math.pi * 3)))
        if cq > 0: put_book(img, (255, 140, 60), "carrot", cx_ + 10, GROUND - 160, 0.38)
    # queue: Pip on the WAIT HERE dot, Bunny behind; both step forward on "turn"
    stp = smooth(prog(t, turn, 0.6))
    px = 330 + 180 * stp; bxx = 150 + 160 * stp
    hop = hop_arc(t, [turn, fine], 0.45, 34)
    draw_bunny(img, t, bxx, GROUND, 0.72, "hold", hop_arc(t, [turn + 0.15], 0.45, 30))
    put_book(img, STAR_COL, "star", *bunny_book_pos(bxx, GROUND, 0.72, hop_arc(t, [turn + 0.15], 0.45, 30)), 0.55)
    card_up = beep - 0.6 <= t < beep + 1.1
    ret = draw_pip(img, t, px, GROUND, 0.8, bob_amp=8, lift=hop, flip_override=120 if card_up else 60, joy=t >= wt1(th, 2, "go"))
    bpx, bpy = pip_book_pos(px, GROUND, 0.8, ret)
    put_book(img, FISH_COL, "fish", bpx, bpy, 0.58)
    if card_up:
        q = smooth(prog(t, beep - 0.6, 0.5)) * (1 - smooth(prog(t, beep + 0.7, 0.4)))
        lib_card(img, px + 60 + (640 - px - 60) * q, DESK_TOP - 220 + (110) * q, 0.9, -8 * (1 - q))
    sound_bubble(img, t, beep, "BEEP!", 700, 720, RED, 0.8, 80)
    burst(img, t, turn, "MY TURN!", 420, 760, CARDC, 0.8, 80)
    burst(img, t, wt1(th, 0, "line") , "WAIT...", 300, 760, (255, 150, 60), 0.9, 70)
    calendar(img, t, wt1(th, 3, "back") - 0.1, 330, 690, 0.95)
    if t >= wt1(th, 3, "two"):
        q = pulse(t, [wt1(th, 3, "two"), wt1(th, 3, "weeks")], 0.4)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 4: read at home
BOOK_CX, BOOK_CY, BOOK_W = 540, 1135, 380
def scene_home(img, t):
    th = "home"
    lamp(img, 990, 1180, 1.0)
    snug = wt1(th, 0, "snuggle")
    lean = 8 * window_amt(t, snug - 0.2, verse_e(th), 0.4)
    ch_t = wt1(th, 1, "chick")
    hp = hop_arc(t, [wt1(th, 3, "fun"), done_t(th)], 0.45, 26)
    draw_bunny(img, t, 270 + lean * 2, 1130, 0.72, "up" if t >= done_t(th) else "hold", hp)
    # Chick hops in from the right on "Chick" and lands on the sofa arm
    cq = smooth(prog(t, ch_t - 0.2, 0.7))
    if t >= ch_t - 0.2:
        cxx = 1150 + (810 - 1150) * cq
        draw_chick(img, t, cxx - lean * 2, 1130 - 70 * math.sin(math.pi * cq), 0.66, t >= wt1(th, 1, "night"), hp)
    draw_pip(img, t, 540, 1140, 0.8, bob_amp=6, sway=3, flip_override=60, joy=t >= snug, lift=hp)
    # turning pages
    pq = None
    for st in (wt1(th, 2, "turn"), wt1(th, 2, "page")):
        if st - 0.05 <= t < st + 0.6: pq = (t - st + 0.05) / 0.65
    pics_set = [("star", "fish"), ("moon", "penguin"), ("star", "moon")]
    n_turned = sum(t >= st + 0.3 for st in (wt1(th, 2, "turn"), wt1(th, 2, "page")))
    open_book(img, BOOK_CX, BOOK_CY, BOOK_W, pq, pics_set[n_turned], window_amt(t, wt1(th, 3, "fun") - 0.1, verse_e(th), 0.3))
    # blanket over laps on "snuggle"
    bq = smooth(prog(t, snug - 0.1, 0.5))
    if bq > 0.2:
        d = ImageDraw.Draw(img)
        top = 1235 - 70 * bq
        d.rounded_rectangle([180, top, 900, 1240], 30, fill=(120, 190, 230))
        for j in range(6):
            x = 200 + j * 120
            d.rectangle([x, top + 10, x + 50, 1235], fill=(150, 210, 245))
    gh = wt1(th, 2, "gentle")
    hearts_up(img, t, gh, 540, 960, 1.3, 5, 6)
    burst(img, t, gh, "GENTLE!", 540, 760, PINK, 0.8, 84)
    burst(img, t, wt1(th, 1, "night"), "STORY NIGHT!", 600, 640, NIGHT, 0.9, 80)
    # book magic: stars + a fish pop out on "fun"
    fun = wt1(th, 3, "fun")
    if t >= fun:
        d = ImageDraw.Draw(img)
        for k in range(7):
            q = (t - fun - k * 0.08) / 1.6
            if q <= 0 or q > 1.4: continue
            qq = min(1, q)
            ang = -math.pi / 2 + (k - 3) * 0.33
            x = BOOK_CX + math.cos(ang) * 360 * qq; y = BOOK_CY - 80 + math.sin(ang) * 330 * qq
            r = 26 * min(1, q * 4) * (1 - 0.3 * qq)
            if k % 3 == 1:
                d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(255, 150, 40))
                d.polygon([(x + r * 0.8, y), (x + r * 1.5, y - r * 0.6), (x + r * 1.5, y + r * 0.6)], fill=(255, 150, 40))
            else:
                d.polygon(star_pts(x, y, r, 0.46, t * 2 + k), fill=[YEL, (255, 240, 170), PINK][k % 3])
    burst(img, t, wt1(th, 3, "age"), "BOOKS ARE FUN!", 540, 700, YEL, 0.9, 80)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 160), "LIBRARY DAY!", fit_font(d, "LIBRARY DAY!", int(150 * sc), 1000), (90, 190, 255), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 290), "with PIP", fit_font(d, "with PIP", int(100 * sc), 1000), WHITE, stroke=DEEP, sw=12, anchor="mm")
    outlined(d, (540, 400), "Let's borrow a book!", fit_font(d, "Let's borrow a book!", 62, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    for k, st in enumerate(TITLE_T):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 535
        r = 56 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=7)
        ic = step_icon(THEMES[k], max(4, int(80 * min(1.15, p))))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
    # flying books flutter round the library
    for k in range(3):
        a = t * 1.6 + k * 2.1
        bx = 640 + 300 * math.cos(a); by = 760 + 70 * math.sin(a * 1.3)
        if t > 0.35 + k * 0.1:
            put_book(img, BOOK_COLS[k * 2 + 1], ["star", "heart", "moon"][k], bx, by, 0.42, 14 * math.sin(a * 2))
    jump = 70 * pulse(t, [TITLE_T[3]], 0.5)
    ret = draw_pip(img, t, 300, 1200, 0.9, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3], lift=jump)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    fin = t >= oh["back"]
    hb = 34 * pulse(t, [oh["h1"], oh["h2"], oh["day"]], 0.45)
    draw_bunny(img, t, 270, 1210, 0.72, "up" if t >= oh["h1"] else "hold", hb)
    if t < oh["h1"]: put_book(img, STAR_COL, "star", *bunny_book_pos(270, 1210, 0.72, hb), 0.5)
    draw_chick(img, t, 810, 1210, 0.68, t >= oh["h1"], hb)
    ret = draw_pip(img, t, 540, 1210, 0.82, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if t >= oh["h1"] else 60,
                   joy=t >= oh["lib"], lift=hb)
    if t < oh["h1"]:
        put_book(img, FISH_COL, "fish", *pip_book_pos(540, 1210, 0.82, ret), 0.55)
    else:
        # books float up happily
        q = smooth(prog(t, oh["h1"], 0.6))
        put_book(img, FISH_COL, "fish", 430, 900 - 30 * q + 10 * math.sin(t * 3), 0.5, 10 * math.sin(t * 2))
        put_book(img, STAR_COL, "star", 650, 880 - 30 * q + 10 * math.sin(t * 3 + 1), 0.5, -10 * math.sin(t * 2))
    for k, st in enumerate((oh["h1"], oh["h2"])):
        burst(img, t, st, "HOORAY!", 330 + k * 420, 760, PINK if k == 0 else YEL, 0.8, 84)
    confetti(img, t, oh["h1"], 2.4, 36, 7, 520)
    hearts_up(img, t, oh["day"], 540, 860, 1.4, 6, 9)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE BORROWED BOOKS!", fit_font(d, "WE BORROWED BOOKS!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"walk": scene_walk, "pick": scene_pick, "borrow": scene_borrow, "home": scene_home}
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
