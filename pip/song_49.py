"""Sing with Pip #49 — "Feed the Birds with Pip!" — original SING-ALONG about feeding garden birds in winter.
Original rhyme, original tune (E major, 72 BPM, "kalimba garden groove": KS-style kalimba ostinato in 8ths, talking drum
with pitch glides on 1 + 3&, soft round sub bass, shaker 16ths, rim clicks on 2 + 4, marimba-like chord pad, bird-whistle
answer licks; intro hook = three bird chirps, a kalimba run E-G#-B-E and a talking-drum glide). Verses I-vi-ii-V
(E-C#m-F#m-B), intro IV-V, outro IV-V-I.
Format: SING-ALONG with a call-back refrain as line 4 of every verse ("Tweet, tweet, tweet, hello, birdies!") — on each
"tweet" a bird lands / hops and a TWEET! note pops; on "birdies" the BIRD SPOTTER slot fills. True bird facts: birds need
extra food in frosty winter; a cardinal's strong beak cracks seeds; a chickadee hangs upside down and calls its own name;
a woodpecker taps on tree trunks.
NEW original Sparrow, Cardinal, Chickadee, Woodpecker (bird_img); NEW top device: BIRD SPOTTER board (binoculars + 4 slots).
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
THEMES = ["sparrow", "cardinal", "chickadee", "woodpecker"]
TNAME = {"sparrow": "FEEDER TIME!", "cardinal": "RED CARDINAL!", "chickadee": "CHICKADEE!", "woodpecker": "WOODPECKER!"}
TCOL = {"sparrow": (230, 160, 90), "cardinal": (240, 70, 70), "chickadee": (150, 200, 255), "woodpecker": (255, 120, 120)}
ANAME = {"sparrow": "SPARROWS", "cardinal": "CARDINAL", "chickadee": "CHICKADEE", "woodpecker": "WOODPECKER"}
SUB = {"sparrow": "Birds get hungry in winter!", "cardinal": "Its strong beak cracks seeds!",
       "chickadee": "It hangs upside down!", "woodpecker": "It taps on tree trunks!"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["E5", "G#5", "B5", "G#5", "E5", "F#5", "G#5"]
M2 = ["G#5", "E5", "C#5", "E5", "G#5", "F#5", "E5"]
M3 = ["A5", "A5", "F#5", "A5", "C#6", "B5", "A5"]
M4 = ["F#5", "F#5", "F#5", "D#5", "F#5", "B5", "A5"]
MO1 = ["C#5", "E5", "A5", "E5", "C#5", "B4", "C#5"]
MO2 = ["D#5", "F#5", "B5", "A5", "G#5", "F#5", "E5"]

REFRAIN = "Tweet, tweet, tweet, hel-lo, bird-ies!"
VERSES = [
    ("sparrow", ["Frost is spark-ling on the ground,", "Hun-gry birds fly all a-round,",
                 "Hang a feed-er, fill it up!", REFRAIN]),
    ("cardinal", ["Here's a car-di-nal so red,", "Point-y crest up on its head,",
                  "Crack, crack, crack, it cracks a seed!", REFRAIN]),
    ("chickadee", ["Chick~a~dee in a black cap,", "Hangs up~side down, flap, flap, flap!",
                   "It sings its name: chick~a~dee!", REFRAIN]),
    ("woodpecker", ["Wood~peck~er goes tap, tap, tap,", "On the tree trunk, rap, rap, rap!",
                    "Pine~cone feed-er, yum, yum, yum!", REFRAIN]),
]
OUTRO = ["Birds need friends in win-ter too,", "Pip will share some seeds with you!"]
TITLE_WORDS = ["Feed", "the", "birds", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("sparrow", 2, 6), ("cardinal", 6, 10), ("chickadee", 10, 14), ("woodpecker", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.2 * E for k in range(5)]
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
def tweets(th): return word_times(th, 3, "tweet")
def birdies_t(th): return wt1(th, 3, "birdies")
def hello_t(th): return wt1(th, 3, "hello")
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)

def outro_hits():
    return dict(birds=wt1("outro", 0, "birds"), friends=wt1("outro", 0, "friends"), winter=wt1("outro", 0, "winter"),
                pip=wt1("outro", 1, "pip"), share=wt1("outro", 1, "share"), seeds=wt1("outro", 1, "seeds"),
                you=wt1("outro", 1, "you"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        ev += [(st, "tweet") for st in tweets(th)]
        ev.append((birdies_t(th), "tick"))
    ev.append((wt1("sparrow", 0, "frost"), "sparkle"))
    ev.append((wt1("sparrow", 1, "fly"), "flutter"))
    ev.append((wt1("sparrow", 2, "hang"), "boing"))
    ev.append((wt1("sparrow", 2, "fill"), "pour"))
    ev.append((wt1("cardinal", 0, "here's") - 0.25, "flutter"))
    ev += [(st, "crack") for st in word_times("cardinal", 2, "crack") + word_times("cardinal", 2, "cracks")]
    ev.append((wt1("chickadee", 0, "chickadee") - 0.25, "flutter"))
    ev.append((wt1("chickadee", 1, "upside"), "boing"))
    ev += [(st, "flap") for st in word_times("chickadee", 1, "flap")]
    ev.append((wt1("chickadee", 2, "chickadee"), "call"))
    ev += [(st, "tap") for st in word_times("woodpecker", 0, "tap") + word_times("woodpecker", 1, "rap")]
    ev += [(st, "yum") for st in word_times("woodpecker", 2, "yum")]
    oh = outro_hits()
    ev += [(oh["friends"], "chimes"), (oh["seeds"], "pour"), (oh["you"], "chimes")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(49)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def kalimba(m, d=0.9):
        # Karplus-Strong-ish pluck + metallic tine partials (inharmonic 5.4x, 8.9x)
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
        y += 0.28 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 22)
        y += 0.10 * np.sin(2 * np.pi * f * 8.9 * t) * np.exp(-t * 40)
        y += 0.15 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 7)
        click = np.random.default_rng(m).standard_normal(len(t)) * np.exp(-t * 900) * 0.15
        return (y + click) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def talk(f0, f1, d=0.32):
        # talking drum: membrane tone gliding f0 -> f1 + slap noise
        t = T(d); fr = f1 + (f0 - f1) * np.exp(-t * 9)
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7) + 0.3 * np.sin(2 * np.pi * np.cumsum(fr * 1.6) / SR) * np.exp(-t * 14)
        sl = np.convolve(np.random.default_rng(int(f0)).standard_normal(len(t)), np.ones(8) / 8, "same") * np.exp(-t * 120) * 1.2
        return y + sl
    @functools.lru_cache(None)
    def sub(m, d):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t * 1.6) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def shaker(acc=False):
        t = T(0.07); x = np.random.default_rng(21 + acc).standard_normal(len(t)); x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.minimum(1, t / 0.012) * np.exp(-t * 60) * (1.0 if acc else 0.6)
    @functools.lru_cache(None)
    def rim():
        t = T(0.06)
        return (np.sin(2 * np.pi * 1700 * t) * 0.6 + np.random.default_rng(22).standard_normal(len(t)) * 0.4) * np.exp(-t * 110)
    @functools.lru_cache(None)
    def mpad(m, d):
        # soft mallet pad (marimba-ish rolled)
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.12 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 6)
        roll = 0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)
        return y * roll * np.minimum(1, t / 0.15) * np.clip((d - t) / 0.25, 0, 1)
    def chirp(f0=3000, f1=4200, d=0.09):
        t = T(d); fr = f0 + (f1 - f0) * (t / d) ** 0.7
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 1.5
    def whistle(m, d, glide=0.0):
        t = T(d); f = midi_f(m) * (1 + glide * t / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.12))
        ph = 2 * np.pi * np.cumsum(f) / SR
        br = np.convolve(rng.standard_normal(len(t)), np.ones(4) / 4, "same") * 0.04
        return (np.sin(ph) + 0.04 * np.sin(2 * ph) + br) * env_ad(t, d, 0.025, 0.05)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def flutter(d=0.5):
        t = T(d); x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(6) / 6, "same")
        am = (0.5 + 0.5 * np.sin(2 * np.pi * 18 * t)) ** 3
        return x * am * np.sin(np.pi * t / d) * 0.8
    def pour(d=0.9):
        t = T(d); r = np.random.default_rng(31); x = np.zeros(len(t))
        for k in range(70):
            i = int(r.uniform(0, d - 0.03) * SR); f = r.uniform(2500, 5000)
            tt = np.arange(int(0.012 * SR)) / SR
            x[i:i + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 400) * r.uniform(0.3, 1)
        return x * np.sin(np.pi * t / d) * 0.6
    def crack():
        t = T(0.08); x = np.random.default_rng(33).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * 80) * 0.9 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60) * 0.4
    def woodtap():
        t = T(0.12)
        return (np.sin(2 * np.pi * 820 * t) + 0.5 * np.sin(2 * np.pi * 1960 * t)) * np.exp(-t * 55) + np.random.default_rng(34).standard_normal(len(t)) * np.exp(-t * 300) * 0.4
    def chimes_up(st, g=0.035):
        for j, m in enumerate([88, 92, 95, 100, 104]): add(bell(m, 1.1), st + j * 0.06, g)
    def tweet_call(st, g=0.05, k=0):
        f = 3200 + 300 * (k % 3)
        add(chirp(f, f + 1300, 0.07), st, g); add(chirp(f + 600, f + 1800, 0.06), st + 0.1, g * 0.8)

    # chords (pad voicings) and bass roots
    CH = {"E": (64, 68, 71), "C#m": (61, 64, 68), "F#m": (66, 69, 73), "B": (63, 66, 71), "A": (64, 69, 73)}
    RT = {"E": 40, "C#m": 37, "F#m": 42, "B": 35, "A": 33}
    ARP = {"E": (76, 80, 83, 88), "C#m": (73, 76, 80, 85), "F#m": (78, 81, 85, 90), "B": (75, 78, 83, 87), "A": (76, 81, 85, 88)}
    prog_ = ["A", "B"] + ["E", "C#m", "F#m", "B"] * 4 + ["A", "B", "E"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]; ar = ARP[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # kalimba ostinato: 8ths, pattern 0-2-1-3-2-0-3-1 over the chord, accents on 1 and 3&
            pat = (0, 2, 1, 3, 2, 0, 3, 1)
            for k in range(8):
                g = 0.075 if k in (0, 5) else 0.05
                if b == 0 and k < 2: continue
                add(kalimba(ar[pat[k]] - 12, 0.8), t0 + k * E, g)
            if b >= 1:
                add(sub(rt, 3 * E), t0, 0.26); add(sub(rt, 2 * E), t0 + 3 * E, 0.16); add(sub(rt + 7, 3 * E), t0 + 5 * E, 0.18)
                add(talk(130, 95), t0, 0.16); add(talk(150, 110), t0 + 5 * E, 0.13); add(talk(115, 160, 0.22), t0 + 7 * E, 0.08)
                for k in (2, 6): add(rim(), t0 + k * E, 0.11)
                for k in range(16): add(shaker(k % 4 == 2), t0 + k * E / 2, 0.035)
            for j, m in enumerate(cm): add(mpad(m - 12, BAR + 0.2), t0 + j * 0.02, 0.022)
            # bird-whistle answer licks at the end of lines 1 + 3, and a talking-drum fill before each refrain
            if role in (0, 2) or b == 18:
                ans = [ar[2] + 12, ar[3] + 12, ar[2] + 12] if role == 0 else [ar[3] + 12, ar[1] + 12 + 12 - 12, ar[2] + 12, ar[3] + 12]
                for j, m in enumerate(ans): add(whistle(m - 12, E * 0.42), t0 + 6 * E + j * (E * 0.5), 0.04)
            if role == 2:
                for j, (a_, b_) in enumerate(((120, 170), (140, 190), (160, 220))): add(talk(a_, b_, 0.18), t0 + 6.5 * E + j * E * 0.5, 0.09)
        else:
            for j, m in enumerate((64, 68, 71, 76, 80)): add(kalimba(m, 2.0), t0 + j * 0.05, 0.07)
            add(sub(28, 1.6), t0, 0.3); add(talk(140, 90, 0.5), t0, 0.2)
            for j in range(3): tweet_call(t0 + 0.3 + j * 0.22, 0.04, j)
    # intro hook: three bird chirps, kalimba run E-G#-B-E, talking-drum glide
    for j in range(3): tweet_call(0.08 + j * 0.24, 0.05, j)
    for j, m in enumerate(("E5", "G#5", "B5", "E6")):
        add(kalimba(N[m], 1.0), 0.95 + j * 0.13, 0.09)
    add(talk(100, 200, 0.45), 1.5, 0.15)
    for k in range(len(TITLE_T)):
        add(bell(N["E6"] + [0, 4, 7, 12, 16][k], 0.5), TITLE_T[k], 0.03)
    tw = 0
    for st, kind in sfx_events():
        if kind == "tweet": tweet_call(st + 0.12, 0.045, tw); tw += 1
        elif kind == "tick": add(bell(N["E6"], 0.8), st, 0.06); add(bell(N["B6"], 0.9), st + 0.09, 0.06)
        elif kind == "sparkle": chimes_up(st, 0.025)
        elif kind == "flutter": add(flutter(0.5), st, 0.25)
        elif kind == "boing": add(boing(240, 0.4), st, 0.06)
        elif kind == "pour": add(pour(0.9), st, 0.35)
        elif kind == "crack": add(crack(), st + 0.05, 0.25)
        elif kind == "flap": add(flutter(0.18), st, 0.22)
        elif kind == "call":
            for j, (a_, b_) in enumerate(((3800, 3400), (3800, 3400), (3000, 3000), (3000, 3000))):
                add(chirp(a_, b_, 0.1 if j < 2 else 0.14), st + 0.5 + j * 0.13, 0.03)
        elif kind == "tap": add(woodtap(), st, 0.22)
        elif kind == "yum": add(kalimba(N["B6"], 0.4), st, 0.05)
        elif kind == "chimes": chimes_up(st, 0.028)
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





# ---------------------------------------------------------------- Garden birds (NEW original designs)
BIRD = {
    "sparrow": dict(body=(178, 122, 82), belly=(242, 228, 204), wing=(132, 86, 56), head=(178, 122, 82), cap=(150, 140, 146),
                    beak=(95, 85, 85), tail=(132, 86, 56)),
    "cardinal": dict(body=(226, 48, 52), belly=(242, 96, 88), wing=(184, 32, 42), head=(226, 48, 52), cap=None,
                     beak=(255, 128, 60), tail=(184, 32, 42)),
    "chickadee": dict(body=(150, 156, 168), belly=(248, 246, 238), wing=(118, 124, 138), head=(248, 248, 248), cap=(35, 35, 45),
                      beak=(40, 40, 50), tail=(118, 124, 138)),
    "woodpecker": dict(body=(40, 40, 52), belly=(246, 246, 246), wing=(40, 40, 52), head=(246, 246, 246), cap=(40, 40, 52),
                       beak=(105, 105, 118), tail=(40, 40, 52)),
}
BW, BH = 300, 260
@functools.lru_cache(None)
def bird_img(kind, wing=0, beak=False, blink=False, joy=False, k=1.0):
    """original cartoon garden bird, faces right, feet bottom at y≈252. wing 0 = folded, 1 = up, 2 = down-stroke."""
    c = BIRD[kind]
    def f(d, s):
        # tail
        if kind == "woodpecker":
            poly(d, s, [(78, 150), (6, 196), (16, 214), (92, 178)], fill=c["tail"])
        else:
            poly(d, s, [(80, 130), (8, 104), (2, 128), (18, 150), (6, 172), (84, 168)], fill=c["tail"])
        # legs
        lc = (230, 140, 90) if kind != "woodpecker" else (110, 110, 120)
        for x in (126, 160):
            line(d, s, [(x, 205), (x - 2, 246)], lc, 7)
            for dx in (-14, 0, 14): line(d, s, [(x - 2, 246), (x - 2 + dx, 252)], lc, 5)
        # body + belly
        ell(d, s, (52, 92, 224, 222), fill=c["body"])
        ell(d, s, (96, 128, 222, 222), fill=c["belly"])
        if kind == "chickadee":
            ell(d, s, (70, 140, 140, 210), fill=(236, 204, 164))
        if kind == "sparrow":
            for j in range(4): ell(d, s, (140 + j * 16, 150 + (j % 2) * 18, 148 + j * 16, 158 + (j % 2) * 18), fill=(200, 160, 120))
        # head
        hx, hy, hr = 206, 92, 56
        ell(d, s, (hx - hr, hy - hr, hx + hr, hy + hr), fill=c["head"])
        if kind == "cardinal":
            poly(d, s, [(hx - 30, hy - 40), (hx - 62, hy - 96), (hx - 18, hy - 66), (hx + 14, hy - 54)], fill=c["head"])
            poly(d, s, [(hx + 14, hy - 22), (hx + 56, hy - 6), (hx + 52, hy + 30), (hx + 12, hy + 28)], fill=(40, 30, 35))
        if kind == "chickadee":
            poly(d, s, seg_poly((hx - hr, hy - hr, hx + hr, hy + hr), 180, 360), fill=c["cap"])
            poly(d, s, [(hx - hr + 2, hy - 2), (hx + hr - 2, hy - 2), (hx + hr - 6, hy + 6), (hx - hr + 6, hy + 6)], fill=c["cap"])
            poly(d, s, [(hx + 6, hy + 30), (hx + 46, hy + 30), (hx + 22, hy + 66), (hx - 6, hy + 58)], fill=c["cap"])
        if kind == "sparrow":
            poly(d, s, seg_poly((hx - hr, hy - hr, hx + hr, hy + hr), 200, 340), fill=c["cap"])
            ell(d, s, (hx - 10, hy + 6, hx + 34, hy + 40), fill=(238, 222, 196))
            poly(d, s, [(hx + 14, hy + 36), (hx + 44, hy + 34), (hx + 26, hy + 58)], fill=(60, 50, 50))
        if kind == "woodpecker":
            poly(d, s, seg_poly((hx - hr, hy - hr, hx + hr, hy + hr), 190, 350), fill=c["cap"])
            ell(d, s, (hx - 62, hy - 34, hx - 24, hy + 4), fill=(230, 40, 50))
            poly(d, s, [(hx - 50, hy + 8), (hx + 40, hy + 2), (hx + 40, hy + 14), (hx - 46, hy + 22)], fill=c["cap"])
        # beak
        bl = 64 if kind == "woodpecker" else 40
        if beak:
            poly(d, s, [(hx + 42, hy - 4), (hx + 42 + bl, hy - 10), (hx + 46, hy + 8)], fill=c["beak"])
            poly(d, s, [(hx + 44, hy + 12), (hx + 40 + bl * 0.8, hy + 26), (hx + 42, hy + 24)], fill=c["beak"])
            poly(d, s, [(hx + 44, hy + 8), (hx + 56, hy + 10), (hx + 46, hy + 18)], fill=(170, 40, 60))
        else:
            poly(d, s, [(hx + 42, hy - 2), (hx + 42 + bl, hy + 8), (hx + 42, hy + 20)], fill=c["beak"])
        # eye + blush
        ex, ey = hx + 16, hy - 8
        eye_bg = (246, 246, 246) if kind == "woodpecker" else None
        if eye_bg: ell(d, s, (ex - 16, ey - 16, ex + 16, ey + 16), fill=eye_bg)
        if blink or joy:
            d.arc([(ex - 13) * s, (ey - 6) * s, (ex + 13) * s, (ey + 14) * s], 200, 340, fill=INK, width=int(6 * s))
        else:
            ell(d, s, (ex - 11, ey - 13, ex + 11, ey + 13), fill=INK)
            ell(d, s, (ex - 2, ey - 9, ex + 6, ey - 1), fill=WHITE)
        ell(d, s, (hx - 6, hy + 18, hx + 18, hy + 32), fill=(255, 160, 175))
        # wing
        wc = c["wing"]
        if wing == 1:
            poly(d, s, [(96, 130), (150, 128), (170, 40), (130, 6), (92, 50)], fill=wc)
            for j in range(3): line(d, s, [(108 + j * 18, 118), (120 + j * 16, 40)], lighter(wc, 30), 4)
        elif wing == 2:
            poly(d, s, [(96, 130), (160, 128), (176, 214), (126, 236), (92, 190)], fill=wc)
        else:
            ell(d, s, (70, 112, 176, 184), fill=wc)
            if kind == "sparrow":
                for j in range(3): line(d, s, [(86 + j * 24, 130), (110 + j * 24, 172)], (238, 222, 196), 4)
            if kind == "woodpecker":
                for j in range(6): ell(d, s, (82 + (j % 3) * 30, 124 + (j // 3) * 26, 94 + (j % 3) * 30, 136 + (j // 3) * 26), fill=WHITE)
            if kind == "chickadee":
                for j in range(3): line(d, s, [(84 + j * 26, 132), (104 + j * 26, 176)], (220, 224, 232), 4)
    return aa_layer((int(BW * k), int(BH * k)), lambda d, ss: f(d, int(round(ss * k))))

def bird_spr(kind, s, wing=0, beak=False, blink=False, joy=False):
    return cached_scaled("bird", bird_img, (kind, wing, beak, blink, joy), s)

def draw_bird(img, t, kind, x, feet, s=0.5, wing=0, beak=False, joy=False, flip=False, ang=0, sh=False, seed=0):
    """x = body centre, feet = feet y. ang rotates about the sprite centre."""
    blink = ((t + seed * 0.7) % 3.1) < 0.12
    spr = bird_spr(kind, round(s, 2), wing, beak, blink and not joy, joy)
    if flip: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if sh: shadow(img, x, feet, 150 * s)
    cx = x + (-1 if flip else 1) * (BW / 2 - 140) * s * 0  # body centre ≈ sprite x 140
    ox = (140 if not flip else BW - 140) * s
    if ang:
        r = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
        comp(img, r, x - ox - (r.width - spr.width) / 2, feet - 252 * s - (r.height - spr.height) / 2)
    else:
        comp(img, spr, x - ox, feet - 252 * s)

def flap_wing(t, rate=12, seed=0):
    return 1 if int(t * rate + seed) % 2 == 0 else 2

def fly_pos(t, t0, t1, p0, p1, arc=120):
    q = smooth(prog(t, t0, t1 - t0))
    return p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q - arc * math.sin(math.pi * q), q

HEADBOX = (150, 26, 300, 170)
@functools.lru_cache(None)
def bird_head(kind, size, joy=True):
    spr = bird_img(kind, 0, False, False, joy, 1.0)
    hd = spr.crop((140, 0, 300, 160)) if kind != "cardinal" else spr.crop((120, -10 if False else 0, 300, 180))
    return hd.resize((size, int(size * hd.height / hd.width)), Image.LANCZOS)

@functools.lru_cache(None)
def bird_silhouette(size):
    spr = bird_img("sparrow", 0, False, False, False, 1.0)
    a = spr.getchannel("A")
    sil = Image.new("RGBA", spr.size, (150, 160, 175, 255)); sil.putalpha(a)
    return sil.resize((size, int(size * spr.height / spr.width)), Image.LANCZOS)

# ---------------------------------------------------------------- feeders + garden props
SEED_COLS = [(120, 90, 60), (90, 70, 55), (230, 205, 150), (60, 50, 45), (200, 160, 100)]
def seed_dots(d, box, n, seed=1, r=5):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        c = SEED_COLS[k % len(SEED_COLS)]
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=c)

def tube_feeder(d, x, top, level=1.0):
    """hanging tube feeder: hook top at (x, top). Returns perch y."""
    d.line([(x, top), (x, top + 40)], fill=(90, 90, 100), width=5)
    d.ellipse([x - 14, top - 12, x + 14, top + 12], outline=(90, 90, 100), width=5)
    roof = top + 40
    d.polygon(seg_poly((x - 70, roof - 10, x + 70, roof + 60), 180, 360), fill=(70, 170, 110))
    d.rectangle([x - 70, roof + 22, x + 70, roof + 34], fill=(50, 140, 90))
    t0, t1 = roof + 34, roof + 254
    d.rounded_rectangle([x - 46, t0, x + 46, t1], 16, fill=(225, 240, 250), outline=(150, 180, 200), width=4)
    if level > 0.01:
        ly = t1 - 8 - (t1 - t0 - 16) * level
        d.rounded_rectangle([x - 40, ly, x + 40, t1 - 6], 12, fill=(200, 160, 105))
        seed_dots(d, (x - 34, ly + 6, x + 34, t1 - 10), int(30 * level) + 3, 3, 5)
    for py in (t0 + 70, t1 - 50):
        d.ellipse([x - 16, py - 12, x + 16, py + 12], fill=(60, 50, 50))
    d.rounded_rectangle([x - 62, t1 - 4, x + 62, t1 + 16], 8, fill=(50, 140, 90))
    d.line([(x - 110, t1 - 24), (x + 110, t1 - 24)], fill=(120, 120, 130), width=8)
    return t1 - 24

def platform_feeder(d, x, top, seeds=60):
    d.rectangle([x - 12, top, x + 12, 1200], fill=WOOD_D)
    d.rectangle([x - 150, top - 10, x + 150, top + 22], fill=WOOD)
    d.rectangle([x - 160, top - 24, x - 140, top + 22], fill=WOOD_D); d.rectangle([x + 140, top - 24, x + 160, top + 22], fill=WOOD_D)
    seed_dots(d, (x - 135, top - 18, x + 135, top - 6), seeds, 9, 6)
    for xx in (x - 150, x + 150): d.rectangle([xx - 6, top - 170, xx + 6, top - 10], fill=WOOD_D)
    d.polygon([(x - 190, top - 160), (x, top - 250), (x + 190, top - 160)], fill=(200, 70, 60))
    d.polygon([(x - 190, top - 160), (x, top - 250), (x + 190, top - 160), (x + 175, top - 150), (x, top - 232), (x - 175, top - 150)], fill=(250, 250, 255))

def seed_ball(d, x, y, r=58):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(205, 165, 110))
    seed_dots(d, (x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7), 42, 5, 6)
    d.ellipse([x - r * 0.55, y - r * 0.75, x - r * 0.15, y - r * 0.45], fill=(235, 205, 160))

def shepherd_hook(d, x, top, hx):
    d.line([(x, 1200), (x, top + 40)], fill=(70, 70, 80), width=12)
    d.arc([hx - 20, top - 20, x + 20, top + 80], 180, 360, fill=(70, 70, 80), width=12)

def pinecone(d, x, y, s=1.0):
    for j in range(7):
        yy = y + j * 22 * s; rr = (40 - abs(j - 2.5) * 7) * s
        for k in range(-2, 3):
            cx = x + k * rr * 0.45
            d.ellipse([cx - 16 * s, yy - 12 * s, cx + 16 * s, yy + 14 * s], fill=(150, 98, 58) if (j + k) % 2 else (128, 82, 48),
                      outline=(95, 60, 35), width=2)
    seed_dots(d, (x - 30 * s, y + 10 * s, x + 30 * s, y + 110 * s), 26, 7, 5 * s)

def bare_tree(d, x, base, s=1.0, frost=True):
    col = (120, 88, 70)
    d.polygon([(x - 34 * s, base), (x - 18 * s, base - 380 * s), (x + 18 * s, base - 380 * s), (x + 34 * s, base)], fill=col)
    for (a, ln, y0) in ((-0.9, 220, 330), (0.8, 200, 300), (-0.5, 170, 380), (0.4, 150, 380), (-1.2, 150, 240), (1.1, 140, 220)):
        x0, yy = x, base - y0 * s
        x1, y1 = x0 + math.sin(a) * ln * s, yy - math.cos(a) * ln * s
        d.line([(x0, yy), (x1, y1)], fill=col, width=int(16 * s))
        for b in (-0.5, 0.5):
            x2, y2 = x1 + math.sin(a + b) * 60 * s, y1 - math.cos(a + b) * 60 * s
            d.line([(x1, y1), (x2, y2)], fill=col, width=int(8 * s))
            if frost: d.line([(x1, y1 - 3), (x2, y2 - 3)], fill=(245, 250, 255), width=int(3 * s))
        if frost: d.line([(x0, yy - 6), (x1, y1 - 6)], fill=(245, 250, 255), width=int(4 * s))

def hedge(d, y, col=(60, 130, 90), n=9, seed=4):
    rng = random.Random(seed)
    for k in range(n):
        x = -40 + k * 145 + rng.uniform(-20, 20); r = rng.uniform(80, 110)
        d.ellipse([x - r, y - r, x + r, y + r * 0.7], fill=col)
        for j in range(6):
            fx, fy = x + rng.uniform(-r * 0.7, r * 0.7), y - rng.uniform(0, r * 0.8)
            d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(240, 248, 255))

def fence(d, y0, y1, col=(240, 225, 200)):
    d.rectangle([0, y0 + 30, W, y0 + 46], fill=darker(col, 20)); d.rectangle([0, y1 - 50, W, y1 - 34], fill=darker(col, 20))
    for k in range(14):
        x = 10 + k * 80
        d.polygon([(x, y1), (x, y0 + 20), (x + 28, y0), (x + 56, y0 + 20), (x + 56, y1)], fill=col)
        d.line([(x + 6, y0 + 22), (x + 50, y0 + 22)], fill=(255, 255, 255), width=3)

def frost_tufts(d, n, y0, y1, seed=2):
    rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(0, W), rng.uniform(y0, y1)
        for j in range(3):
            d.line([(x + j * 7 - 7, y), (x + j * 9 - 9, y - 16 - (j == 1) * 6)], fill=(240, 248, 255), width=3)

def house_wall(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(235, 150, 120))
    for r in range(int((y1 - y0) / 40)):
        y = y0 + r * 40
        d.line([(x0, y), (x1, y)], fill=(215, 128, 100), width=3)
        for k in range(int((x1 - x0) / 90) + 1):
            x = x0 + k * 90 + (45 if r % 2 else 0)
            d.line([(x, y), (x, y + 40)], fill=(215, 128, 100), width=3)

def window_box(d, x, y, w=260, h=220):
    d.rectangle([x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14], fill=(250, 250, 255))
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(255, 220, 140))
    d.ellipse([x - 40, y - 30, x + 40, y + 50], fill=(255, 240, 190))
    d.line([(x, y - h / 2), (x, y + h / 2)], fill=(250, 250, 255), width=12)
    d.line([(x - w / 2, y), (x + w / 2, y)], fill=(250, 250, 255), width=12)
    d.rectangle([x - w / 2 - 24, y + h / 2 + 10, x + w / 2 + 24, y + h / 2 + 30], fill=(250, 250, 255))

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

def seed_fall(img, t, t0, t1, x0, y0, x1, y1, n=18, seed=3):
    """seeds stream from (x0,y0) to (x1,y1) during [t0, t1]."""
    if not (t0 <= t < t1 + 0.4): return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        st = t0 + (t1 - t0) * k / n
        q = (t - st) / 0.4
        if 0 <= q < 1:
            x = x0 + (x1 - x0) * q + rng.uniform(-14, 14); y = y0 + (y1 - y0) * q * q
            c = SEED_COLS[k % len(SEED_COLS)]
            d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=c)

def shells(img, t, t0, x, y, n=7, seed=1):
    if not (t0 <= t < t0 + 0.6): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / 0.6
    for k in range(n):
        a = rng.uniform(-math.pi, 0); v = rng.uniform(80, 160)
        px, py = x + math.cos(a) * v * q, y + math.sin(a) * v * q + 220 * q * q
        d.polygon([(px - 7, py), (px, py - 5), (px + 7, py), (px, py + 4)], fill=(110, 80, 55) if k % 2 else (230, 205, 150))

def chips(img, t, t0, x, y, n=6, seed=1):
    if not (t0 <= t < t0 + 0.55): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / 0.55
    for k in range(n):
        a = rng.uniform(-math.pi * 0.9, -math.pi * 0.4); v = rng.uniform(90, 170)
        px, py = x + math.cos(a) * v * q, y + math.sin(a) * v * q + 260 * q * q
        d.rectangle([px - 6, py - 3, px + 6, py + 3], fill=(196, 150, 100))

def frost_sparkles(img, t, t0, t1, box, n=16, seed=5):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        ph = ((t - t0) * 1.8 + rng.random()) % 1
        r = 18 * math.sin(math.pi * ph)
        if r > 2: sparkle4(d, x, y, r); sparkle4(d, x, y, r * 0.45, (210, 235, 255))

def scoop(d, x, y, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.polygon([R(-40, -18), R(30, -18), R(30, 20), R(-40, 20)], fill=(250, 200, 60))
    d.polygon([R(30, -18), R(46, -24), R(46, 26), R(30, 20)], fill=(230, 170, 40))
    d.line([R(-40, 0), R(-80, 0)], fill=(230, 170, 40), width=10)

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def garden_bg(top, bot, grass, seed=1):
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 1010, W, H], fill=grass)
    d.polygon([(0, H), (0, 1250), (1080, 1210), (1080, H)], fill=darker(grass, 12))
    frost_tufts(d, 46, 1030, 1900, seed)
    return bg

FEEDER_X, BRANCH_Y = 640, 700
PLAT_X, PLAT_TOP = 760, 900
HOOK_X, HOOK_TOP, BALL_X, BALL_Y = 900, 600, 720, 830
TRUNK_X = 900
def background(theme):
    if theme == "intro":
        bg = garden_bg((255, 190, 205), (255, 236, 220), (205, 225, 215), 3)
        d = ImageDraw.Draw(bg)
        hedge(d, 1000, (90, 150, 110), 9, 2)
        cloud(d, 170, 560, 0.5, (255, 245, 250)); cloud(d, 900, 520, 0.42, (255, 245, 250))
        return bg
    if theme == "sparrow":
        bg = garden_bg((150, 205, 250), (230, 244, 255), (200, 225, 215), 5)
        d = ImageDraw.Draw(bg)
        d.ellipse([-300, 860, 600, 1120], fill=(185, 215, 205)); d.ellipse([450, 840, 1400, 1120], fill=(175, 210, 200))
        d.rectangle([0, 1010, W, 1040], fill=(200, 225, 215))
        cloud(d, 200, 520, 0.45); sun(d, 160, 640, 34, (255, 225, 120))
        # bare tree on the right with a long branch reaching left over the feeder spot
        col = (120, 88, 70)
        d.polygon([(905, 1240), (930, 560), (975, 560), (1010, 1240)], fill=col)
        d.polygon([(940, 690), (520, BRANCH_Y - 8), (520, BRANCH_Y + 8), (940, 730)], fill=col)
        d.line([(940, 680), (520, BRANCH_Y - 9)], fill=(245, 250, 255), width=5)
        for x0, y0, x1, y1 in ((720, 698, 660, 610), (600, 700, 560, 640), (960, 600, 1060, 480), (950, 640, 870, 520)):
            d.line([(x0, y0), (x1, y1)], fill=col, width=10); d.line([(x0, y0 - 4), (x1, y1 - 4)], fill=(245, 250, 255), width=3)
        return bg
    if theme == "cardinal":
        bg = garden_bg((175, 185, 245), (238, 236, 255), (195, 220, 205), 7)
        d = ImageDraw.Draw(bg)
        fence(d, 860, 1030, (240, 225, 200))
        hedge(d, 1010, (55, 125, 85), 9, 6)
        cloud(d, 860, 520, 0.4)
        platform_feeder(d, PLAT_X, PLAT_TOP, 0)
        return bg
    if theme == "chickadee":
        bg = garden_bg((255, 205, 170), (255, 238, 215), (205, 222, 200), 9)
        d = ImageDraw.Draw(bg)
        house_wall(d, 0, 520, 470, 1020)
        d.polygon([(0, 520), (0, 470), (500, 470), (520, 520)], fill=(150, 90, 80))
        window_box(d, 230, 760)
        bare_tree(d, 1010, 1030, 0.8)
        shepherd_hook(d, HOOK_X, HOOK_TOP, BALL_X)
        d.line([(BALL_X, HOOK_TOP + 30), (BALL_X, BALL_Y - 58)], fill=(90, 90, 100), width=4)
        return bg
    if theme == "woodpecker":
        bg = garden_bg((255, 214, 150), (255, 242, 210), (200, 215, 185), 11)
        d = ImageDraw.Draw(bg)
        d.ellipse([-300, 880, 700, 1120], fill=(190, 205, 175))
        bare_tree(d, 160, 1020, 0.7)
        sun(d, 300, 520, 40, (255, 230, 130))
        col = (130, 92, 66)
        d.polygon([(TRUNK_X - 70, 1240), (TRUNK_X - 50, 420), (TRUNK_X + 90, 420), (TRUNK_X + 130, 1240)], fill=col)
        for k in range(10):
            y = 470 + k * 76
            d.arc([TRUNK_X - 40, y, TRUNK_X + 40, y + 40], 200, 340, fill=darker(col, 30), width=5)
            d.line([(TRUNK_X + 40 + (k % 3) * 10, y + 10), (TRUNK_X + 50 + (k % 3) * 10, y + 60)], fill=darker(col, 30), width=4)
        d.ellipse([TRUNK_X + 10, 560, TRUNK_X + 60, 640], fill=(70, 45, 35))   # a little hole
        d.polygon([(TRUNK_X - 52, 600), (560, 610), (560, 626), (TRUNK_X - 52, 640)], fill=col)
        d.line([(TRUNK_X - 52, 597), (560, 607)], fill=(245, 250, 255), width=4)
        return bg
    if theme == "outro":
        bg = garden_bg((255, 165, 135), (255, 225, 180), (200, 220, 200), 12)
        d = ImageDraw.Draw(bg)
        sun(d, 880, 620, 50, (255, 235, 140))
        hedge(d, 1010, (80, 140, 100), 9, 8)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- BIRD SPOTTER strip (top device)
STX = [205, 375, 545, 715]
SY = 322
@functools.lru_cache(None)
def _mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

def binoculars(d, x, y, s=1.0):
    for k in (-1, 1):
        d.rounded_rectangle([x + k * 26 * s - 20 * s, y - 26 * s, x + k * 26 * s + 20 * s, y + 18 * s], 10, fill=(60, 70, 90))
        d.ellipse([x + k * 26 * s - 20 * s, y + 4 * s, x + k * 26 * s + 20 * s, y + 40 * s], fill=(60, 70, 90))
        d.ellipse([x + k * 26 * s - 13 * s, y + 11 * s, x + k * 26 * s + 13 * s, y + 33 * s], fill=(150, 210, 255))
    d.rectangle([x - 8 * s, y - 14 * s, x + 8 * s, y + 10 * s], fill=(60, 70, 90))

def spotted(all_lit, t):
    return 4 if all_lit else sum(1 for th in THEMES if t >= birdies_t(th))

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([100, SY - 74, 980, SY + 74], 36, fill=(70, 120, 160))
    d.rounded_rectangle([112, SY - 62, 968, SY + 62], 28, fill=(110, 165, 205))
    binoculars(d, 880, SY - 30, 0.9)
    n = spotted(all_lit, t)
    outlined(d, (880, SY + 38), f"{n}/4", font(40, True), YEL, stroke=DEEP, sw=5, anchor="mm")
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; th = THEMES[k]
        got = all_lit or t >= birdies_t(th)
        hot = (k == cur and not got)
        pul = pulse(t, [birdies_t(th)], 0.45) if not all_lit else 0
        r = 52 * (1 + 0.15 * pul + (0.05 * math.sin(t * 6) if hot else 0))
        d.rounded_rectangle([x - r * 0.9, SY - r, x + r * 0.9, SY + r], 18, fill=(255, 250, 235) if got or hot else (205, 220, 232),
                            outline=YEL if hot else (TCOL[th] if got else (150, 175, 195)), width=7 if hot else 5)
        if got:
            ic = bird_head(th, int(88 * (1 + 0.15 * pul)))
            img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2)))
            d = ImageDraw.Draw(img)
            d.polygon(star_pts(x + 38, SY + 38, 20, 0.45), fill=GOLD, outline=WHITE)
        else:
            ic = bird_silhouette(78)
            if not hot:
                ic = ic.copy(); ic.putalpha(ic.getchannel("A").point(lambda v: v * 0.55))
            img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2)))
            d = ImageDraw.Draw(img)
            d.text((x + 34, SY - 34), "?", font=font(30, True), fill=(90, 110, 130), anchor="mm")
    if not all_lit and cur is not None:
        px = STX[cur]
        if cur > 0:
            q = smooth(prog(t, verse_t(THEMES[cur]), 0.6))
            px = STX[cur - 1] + (STX[cur] - STX[cur - 1]) * q
        hop = 10 * abs(math.sin(t * math.pi / (2 * E)))
        mp = _mini_pip(48)
        img.alpha_composite(mp, (int(px - 40 - mp.width / 2), int(SY + 30 - mp.height / 2 - hop)))

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = "Sing along: tweet, tweet, tweet!" if t >= line_t(th, 3) - 0.2 else SUB[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"feed": YEL, "birds": ICE, "pip": PIPC, "frost": ICE, "sparkling": ICE, "ground": (150, 220, 170), "hungry": ORANGE,
        "fly": ICE, "around": ICE, "hang": YEL, "feeder": (120, 220, 150), "fill": (230, 180, 110), "up": (230, 180, 110),
        "tweet": PINK, "hello": YEL, "birdies": PINK, "here's": YEL, "cardinal": (255, 90, 90), "red": (255, 90, 90),
        "pointy": (255, 120, 110), "crest": (255, 120, 110), "head": (255, 120, 110), "crack": ORANGE, "cracks": ORANGE,
        "seed": (230, 180, 110), "chickadee": ICE, "black": (190, 190, 210), "cap": (190, 190, 210), "hangs": YEL,
        "upside": YEL, "down": YEL, "flap": ICE, "sings": PINK, "name": PINK, "woodpecker": (255, 120, 120),
        "tap": (230, 170, 110), "tree": (150, 220, 170), "trunk": (230, 170, 110), "rap": (230, 170, 110),
        "pinecone": (220, 160, 100), "yum": PINK, "need": YEL, "friends": PINK, "winter": ICE, "too": ICE,
        "share": PINK, "seeds": (230, 180, 110), "you": PINK, "with": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- generic verse pieces
PIP_X = 230
def pip_sing(img, t, th, x=PIP_X, flip=None, lift=0, lean=0):
    tw = tweets(th)
    ref = line_t(th, 3) - 0.1 <= t < done_t(th) + 0.4
    if ref and flip is None:
        k = sum(1 for st in tw if t >= st)
        flip = 120 if (k % 2 == 1 or t >= hello_t(th)) else 60
    hp = hop_arc(t, tw + [birdies_t(th)], 0.4, 45) if ref else 0
    return draw_pip(img, t, x, GROUND, 0.72, bob_amp=10, flip_override=flip, lift=lift + hp, lean=lean, joy=ref and t >= hello_t(th))

def refrain_fx(img, t, th, bird_xy, bird_col):
    """TWEET! bubbles on the three tweets, notes from Pip, HELLO!, star burst + twinkles on birdies."""
    tw = tweets(th)
    pos = [(780, 560), (560, 500), (880, 470)]
    for k, st in enumerate(tw):
        sound_bubble(img, t, st, "TWEET!", pos[k][0], pos[k][1], [PINK, bird_col, PIPC][k], 0.6, 58)
        notes_up(img, t, st, PIP_X + 20, GROUND - 330, 0.9, 2, k + 1)
    burst2(img, t, hello_t(th), "HELLO!", 540, 640, YEL, 0.9, 92, DEEP)
    twinkles(img, t, birdies_t(th), (bird_xy[0] - 200, bird_xy[1] - 200, bird_xy[0] + 200, bird_xy[1] + 120), 10, 1.4, 3)
    confetti(img, t, birdies_t(th), 1.6, 22, THEMES.index(th) + 2, 520)

def verse_common(img, t, th):
    draw_label(img, t, th)

def btw(t, th, k=0):
    """bird hop on the tweets / hello / birdies."""
    return hop_arc(t, tweets(th) + [hello_t(th), birdies_t(th)], 0.36, 34 + 6 * k)

# verse 1: hang the feeder (Pip -> branch), Chick fills it, sparrows land on the tweets
def scene_sparrow(img, t):
    th = "sparrow"
    d = ImageDraw.Draw(img)
    frost_sparkles(img, t, wt1(th, 0, "frost") - 0.1, line_e(th, 0) + 0.5, (40, 1030, 1040, 1230), 18, 5)
    burst2(img, t, wt1(th, 0, "sparkling"), "FROSTY!", 760, 900, ICE, 1.0, 84, DEEP)
    # hungry sparrows circle in the sky during line 2
    l2, l2e = line_t(th, 1) - 0.3, line_e(th, 2)
    if l2 <= t < l2e:
        for k in range(4):
            a = (t - l2) * 1.6 + k * math.pi / 2
            x = 560 + 330 * math.cos(a); y = 640 + 90 * math.sin(a * 1.0) + k * 18
            draw_bird(img, t, "sparrow", x, y, 0.32, flap_wing(t, 11, k), flip=math.sin(a) > 0, seed=k)
    # the feeder: in Pip's flippers -> hung on the branch on "hang"; Chick pours seeds on "fill it up"
    hang = wt1(th, 2, "hang"); fill = wt1(th, 2, "fill"); full = line_e(th, 2) + 0.2
    hq = smooth(prog(t, hang - 0.05, 0.55))
    level = 0.08 + 0.92 * smooth(prog(t, fill, full - fill))
    fx = PIP_X + 140 + (FEEDER_X - PIP_X - 140) * hq
    ftop = 860 + (BRANCH_Y - 860) * hq - 120 * math.sin(math.pi * hq)
    if t >= hang - 0.05 or True:
        sc_layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sc_layer)
        perch_y = tube_feeder(sd, fx, ftop, level)
        if hq < 1:
            sc_layer = sc_layer.resize((W, H))
        img.alpha_composite(sc_layer)
    if hq >= 1 and t < fill + 3:
        cq = smooth(prog(t, fill - 0.6, 0.5))
        cx, cy = FEEDER_X + 150 + 300 * (1 - cq), BRANCH_Y - 20 - 180 * (1 - cq)
        if fill - 0.6 <= t < full + 1.2:
            out = smooth(prog(t, full + 0.4, 0.6))
            cx += 400 * out; cy -= 200 * out
            draw_chick(img, t, cx, cy + 80 + 6 * math.sin(t * 14), 0.5, int(t * 10) % 2 == 0)
            d = ImageDraw.Draw(img)
            scoop(d, cx - 70, cy + 10, -0.9 if fill <= t < full else -0.2)
            seed_fall(img, t, fill, full, cx - 120, cy + 20, FEEDER_X, BRANCH_Y + 70, 22, 4)
    if fill <= t < fill + 1.0:
        sound_bubble(img, t, fill, "FILL IT UP!", 760, 560, (200, 140, 70), 1.0, 56)
    # sparrows land on the tweets (left perch, right perch, branch)
    tw = tweets(th)
    perch = BRANCH_Y + 40 + 254 - 24
    spots = [(FEEDER_X - 120, perch, False), (FEEDER_X + 120, perch, True), (FEEDER_X + 210, BRANCH_Y - 6, True)]
    for k, st in enumerate(tw):
        if t < st - 0.5: continue
        x0, y0 = (1150, 520) if k != 1 else (-80, 560)
        if k == 1: x0 = 1180
        x, y, q = fly_pos(t, st - 0.5, st, (x0, y0), spots[k][:2], 60)
        landed = q >= 1
        hop = btw(t, th, k) if landed else 0
        draw_bird(img, t, "sparrow", x, y - hop, 0.36, 0 if landed else flap_wing(t, 12, k),
                  beak=landed and any(s2 <= t < s2 + 0.25 for s2 in tw + [hello_t(th), birdies_t(th)]),
                  joy=t >= birdies_t(th), flip=spots[k][2] if landed else True, seed=k)
    lift_hold = 0
    flip = 150 if hang - 0.4 <= t < hang + 0.4 else (60 if t < hang else None)
    pip_sing(img, t, th, flip=flip, lift=lift_hold)
    if t < hang - 0.05:
        pass
    refrain_fx(img, t, th, (FEEDER_X, perch), TCOL[th])
    verse_common(img, t, th)

# verse 2: cardinal lands on the platform feeder, crest highlight, cracks seeds
def scene_cardinal(img, t):
    th = "cardinal"
    d = ImageDraw.Draw(img)
    eaten = sum(1 for st in word_times(th, 2, "crack") + word_times(th, 2, "cracks") if t >= st)
    seed_dots(d, (PLAT_X - 135, PLAT_TOP - 18, PLAT_X + 135, PLAT_TOP - 6), 60 - eaten * 6, 9, 6)
    arr = wt1(th, 0, "here's") - 0.45
    x, y, q = fly_pos(t, arr, arr + 0.55, (1200, 480), (PLAT_X + 20, PLAT_TOP - 14), 80)
    landed = q >= 1
    cracks = word_times(th, 2, "crack") + word_times(th, 2, "cracks")
    peck = pulse(t, cracks, 0.25)
    hop = btw(t, th) if landed else 0
    sings = tweets(th) + [hello_t(th), birdies_t(th)]
    draw_bird(img, t, "cardinal", x, y - hop, 0.62, 0 if landed else flap_wing(t, 12), ang=-28 * peck,
              beak=landed and (any(s2 <= t < s2 + 0.25 for s2 in sings) or wt1(th, 0, "red") <= t < wt1(th, 0, "red") + 0.3),
              joy=t >= hello_t(th), flip=True, seed=1)
    if t >= arr:
        ring_hl(img, t, wt1(th, 0, "red"), wt1(th, 0, "red") + 0.8, PLAT_X + 20, PLAT_TOP - 100, 120, RED)
    # crest arrow + label on "crest"
    cr = wt1(th, 1, "crest")
    if cr - 0.1 <= t < line_e(th, 1) + 0.5:
        p = ease_back(prog(t, cr - 0.1, 0.35))
        ax, ay = PLAT_X - 60, PLAT_TOP - 250
        d = ImageDraw.Draw(img)
        d.line([(ax - 150 * p, ay - 90 * p), (ax, ay)], fill=WHITE, width=16); d.line([(ax - 150 * p, ay - 90 * p), (ax, ay)], fill=RED, width=8)
        d.polygon([(ax + 8, ay + 4), (ax - 30, ay - 4), (ax - 12, ay - 30)], fill=RED)
        if p > 0.3: sound_bubble(img, t, cr + 0.05, "CREST!", ax - 210, ay - 120, RED, line_e(th, 1) + 0.45 - cr, 56)
    for k, st in enumerate(cracks):
        shells(img, t, st + 0.05, PLAT_X - 80, PLAT_TOP - 30, 7, k + 2)
        sound_bubble(img, t, st, "CRACK!" if k < 3 else "YUM!", [560, 740, 900, 700][k], [640, 560, 650, 520][k], ORANGE, 0.55, 58)
    pip_sing(img, t, th, lean=-6 if t < line_t(th, 3) else 0)
    refrain_fx(img, t, th, (PLAT_X, PLAT_TOP - 100), TCOL[th])
    verse_common(img, t, th)

# verse 3: chickadee on the seed ball: lands, flips upside down + flaps, sings its name
def scene_chickadee(img, t):
    th = "chickadee"
    d = ImageDraw.Draw(img)
    seed_ball(d, BALL_X, BALL_Y)
    arr = wt1(th, 0, "chickadee") - 0.5
    up = wt1(th, 1, "upside")
    flaps = word_times(th, 1, "flap")
    upside = up - 0.1 <= t < line_t(th, 3) - 0.2
    x, y, q = fly_pos(t, arr, arr + 0.55, (1200, 520), (BALL_X - 10, BALL_Y - 54), 80)
    landed = q >= 1
    sings = tweets(th) + [hello_t(th), birdies_t(th), wt1(th, 2, "chickadee"), wt1(th, 2, "sings")]
    beak = landed and any(s2 <= t < s2 + 0.3 for s2 in sings)
    if landed and upside:
        rq = smooth(prog(t, up - 0.1, 0.35))
        fl = any(s2 <= t < s2 + 0.22 for s2 in flaps)
        swing = 6 * math.sin(t * 5)
        draw_bird(img, t, "chickadee", BALL_X + 10, BALL_Y + 58 + 112 * rq, 0.6, flap_wing(t, 14) if fl else 0,
                  beak=beak, joy=False, flip=False, ang=180 * rq + swing, seed=2)
    else:
        hop = btw(t, th) if landed else 0
        back = smooth(prog(t, line_t(th, 3) - 0.2, 0.3)) if t >= line_t(th, 3) - 0.2 else 1
        draw_bird(img, t, "chickadee", x, y - hop, 0.6, 0 if landed else flap_wing(t, 12), beak=beak,
                  joy=t >= hello_t(th), flip=True, seed=2)
    if up <= t < up + 1.0:
        burst2(img, t, up, "UPSIDE DOWN!", 560, 560, ICE, 1.0, 74, DEEP)
    for k, st in enumerate(flaps):
        sound_bubble(img, t, st, "FLAP!", [880, 560, 860][k], [700, 640, 560][k], (90, 140, 210), 0.5, 54)
    nm = wt1(th, 2, "chickadee")
    if nm - 0.1 <= t < line_e(th, 2) + 0.6:
        sound_bubble(img, t, nm - 0.1, "chick-a-dee-dee!", 640, 560, (80, 90, 120), line_e(th, 2) + 0.7 - nm, 60)
        notes_up(img, t, nm, BALL_X + 60, BALL_Y - 80, 1.1, 3, 5)
    pip_sing(img, t, th, lean=0)
    refrain_fx(img, t, th, (BALL_X, BALL_Y), TCOL[th])
    verse_common(img, t, th)

# verse 4: woodpecker taps the trunk, then flies to the pinecone feeder: yum, yum, yum
PINE_X, PINE_Y = 640, 760
def scene_woodpecker(img, t):
    th = "woodpecker"
    d = ImageDraw.Draw(img)
    taps = word_times(th, 0, "tap") + word_times(th, 1, "rap")
    yums = word_times(th, 2, "yum")
    pc = wt1(th, 2, "pinecone")
    # the pinecone feeder drops down on a string from the branch
    dq = ease_back(prog(t, pc - 0.35, 0.45))
    py = 610 + (PINE_Y - 610) * dq
    if t >= pc - 0.35:
        d.line([(PINE_X, 618), (PINE_X, py)], fill=(240, 240, 245), width=4)
        pinecone(d, PINE_X, py, 1.0)
    # woodpecker clings to the trunk (head up), pecks on each tap/rap
    tx, ty = TRUNK_X - 92, 940
    arr = verse_t(th) + 0.05
    move = smooth(prog(t, pc - 0.1, 0.5))
    if t < pc - 0.1:
        x, y, q = fly_pos(t, arr, arr + 0.6, (1200, 520), (tx, ty), 60)
        landed = q >= 1
        peck = pulse(t, taps, 0.22)
        draw_bird(img, t, th, x + 14 * peck, y, 0.6, 0 if landed else flap_wing(t, 12), beak=False, ang=62 if landed else 0, seed=3)
        for k, st in enumerate(taps):
            chips(img, t, st, TRUNK_X - 50, ty - 150, 6, k + 1)
            sound_bubble(img, t, st, "TAP!" if k < 3 else "RAP!", [560, 700, 560, 680, 540, 700][k], [560, 500, 640, 560, 500, 640][k],
                         (200, 130, 70), 0.5, 56)
    else:
        x, y, q = fly_pos(t, pc - 0.1, pc + 0.4, (tx, ty), (PINE_X + 60, PINE_Y + 118), 60)
        landed = q >= 1
        peck = pulse(t, yums, 0.25)
        hop = btw(t, th) if t >= line_t(th, 3) - 0.1 else 0
        sings = tweets(th) + [hello_t(th), birdies_t(th)]
        draw_bird(img, t, th, x, y - hop, 0.6, 0 if landed else flap_wing(t, 12), beak=landed and any(s2 <= t < s2 + 0.25 for s2 in sings),
                  joy=t >= hello_t(th), flip=True, ang=-30 * peck, seed=3)
        for k, st in enumerate(yums):
            sound_bubble(img, t, st, "YUM!", [820, 560, 860][k], [600, 540, 500][k], PINK, 0.5, 58)
            shells(img, t, st + 0.05, PINE_X + 10, PINE_Y + 60, 5, k + 7)
    pip_sing(img, t, th)
    refrain_fx(img, t, th, (PINE_X, PINE_Y + 60), TCOL[th])
    verse_common(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 140), "FEED THE", fit_font(d, "FEED THE", int(130 * sc), 1000), (255, 180, 90), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 270), "BIRDS!", fit_font(d, "BIRDS!", int(150 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 390), "with PIP!", fit_font(d, "with PIP!", int(80 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k, st in enumerate(TITLE_T[:4]):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 540
        r = 58 * min(1.15, p)
        d.rounded_rectangle([x - r * 0.9, y - r, x + r * 0.9, y + r], 18, fill=(255, 250, 235), outline=TCOL[THEMES[k]], width=7)
        ic = bird_head(THEMES[k], max(4, int(88 * min(1.15, p))))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
    # three sparrows flutter across behind Pip on the hook chirps
    for k in range(3):
        x, y, q = fly_pos(t, 0.05 + k * 0.24, 2.2 + k * 0.24, (-120, 760 + k * 50), (1200, 690 + k * 40), 90)
        if 0 < q < 1: draw_bird(img, t, THEMES[k], x, y, 0.34, flap_wing(t, 11, k), seed=k)
    jump = 70 * pulse(t, [TITLE_T[4]], 0.5)
    draw_pip(img, t, 540, 1225, 0.85, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[4], lift=jump)
    seed_fall(img, t, TITLE_T[2], TITLE_T[4] + 0.5, 650, 1000, 760, 1220, 14, 2)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 30 * pulse(t, [oh["friends"], oh["share"], oh["you"]], 0.45)
    # Pip scatters seeds on "share some seeds"; the four birds hop down to peck
    for k, (side) in enumerate((-1, 1)):
        seed_fall(img, t, oh["share"], oh["you"] + 0.3, 540 + side * 60, 1000, 540 + side * 260, 1215, 16, 5 + k)
    d = ImageDraw.Draw(img)
    if t >= oh["seeds"]:
        seed_dots(d, (240, 1200, 840, 1228), int(40 * smooth(prog(t, oh["seeds"], 0.8))) + 1, 11, 6)
    xs = [150, 330, 750, 930]
    for k, th in enumerate(THEMES):
        st = 18 * BAR + k * 0.22
        x, y, q = fly_pos(t, st, st + 0.6, (1200 if k > 1 else -120, 560 + k * 30), (xs[k], 1215), 70)
        if q <= 0: continue
        landed = q >= 1
        peck = pulse(t, [oh["seeds"] + 0.3 + k * 0.15, oh["you"] + 0.2 + k * 0.1], 0.3)
        draw_bird(img, t, th, x, y - (hb if landed else 0), 0.42 if th != "woodpecker" else 0.44,
                  0 if landed else flap_wing(t, 12, k), beak=oh["you"] <= t < oh["you"] + 0.5, joy=t >= oh["friends"],
                  flip=k > 1, ang=(-25 if k > 1 else 25) * peck, sh=landed, seed=k)
    draw_bunny(img, t, 790, 1060, 0.48, "up" if t >= oh["you"] else "down", hb * 0.6)
    draw_chick(img, t, 300, 1060, 0.46, t >= oh["you"], hb * 0.6)
    wave = t >= oh["you"]
    draw_pip(img, t, 540, 1225, 0.78, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if wave or oh["share"] <= t < oh["you"] else 60,
             joy=t >= oh["friends"], lift=hb)
    hearts_up(img, t, oh["friends"], 540, 860, 1.4, 6, 9)
    confetti(img, t, oh["you"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "4 BIRDS SPOTTED!", fit_font(d, "4 BIRDS SPOTTED!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"sparrow": scene_sparrow, "cardinal": scene_cardinal, "chickadee": scene_chickadee, "woodpecker": scene_woodpecker}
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
