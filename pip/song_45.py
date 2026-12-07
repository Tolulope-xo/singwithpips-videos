"""Sing with Pip #45 — "Splash! Ocean Counting with Pip!" — original COUNTING song under the sea (count 2, 3, 4, 5).
Original rhyme, original tune (E major / mixolydian, 72 BPM, "surf-rock splash": twangy Karplus-Strong guitar with a spring-style
slapback echo, palm-muted power-chord 8ths, picked bass 8ths, surf drums (kick 1+3, snare 2+4, tom fills), tremolo-picked
guitar answer licks, bubble bloops; intro hook = a wave crash, a tremolo-picked glissando diving down and three bubble pops).
Verses I-bVII-IV-I (E-D-A-E); intro A-B, outro A-B-E.
Format: COUNTING. Pip (a penguin!) dives into the sea and counts sea friends, one more each verse: 2 starfish on a rock,
3 glowing jellyfish, 4 seahorses holding seagrass (the daddy seahorse lets his babies out — true fact), 5 shells on the sand
(spiral, stripy, big, small). Line 4 of each verse is the count line: each number makes that item jump, a number badge pops on it,
a big number bursts on screen and the SEA COUNT strip adds one to the running total (2 -> 5 -> 9 -> 14).
NEW original characters: Starfish, Jellyfish, Seahorse (+ babies), Shells with faces. Pip identical to video #1.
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
MINT = (80, 205, 165)
TAN = (205, 172, 120)
SAND = (246, 222, 160)
SAND_D = (226, 196, 130)
THEMES = ["star", "jelly", "seahorse", "shell"]
COUNT = {"star": 2, "jelly": 3, "seahorse": 4, "shell": 5}
TNAME = {"star": "COUNT THE STARFISH!", "jelly": "COUNT THE JELLYFISH!", "seahorse": "COUNT THE SEAHORSES!",
         "shell": "COUNT THE SHELLS!"}
TANS = {"star": "2 starfish!", "jelly": "3 jellyfish!", "seahorse": "4 seahorses!", "shell": "5 shells!"}
TCOL = {"star": (255, 110, 90), "jelly": (255, 130, 200), "seahorse": (255, 180, 40), "shell": (200, 150, 255)}
NUMS = ["one", "two", "three", "four", "five"]

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["B4", "E5", "G#5", "B5", "G#5", "E5", "B4"]
M2 = ["A5", "F#5", "D5", "A4", "D5", "F#5", "A5"]
M3 = ["C#5", "E5", "A5", "C#6", "B5", "A5", "E5"]
M4 = ["G#5", "B5", "E6", "B5", "G#5", "E5", "E5"]
MO1 = ["C#5", "E5", "A5", "F#5", "B5", "A5", "F#5"]
MO2 = ["B4", "D#5", "F#5", "B5", "A5", "F#5", "D#5"]

VERSES = [
    ("star", ["Pip jumps in the sea, splash, splash!", "Swim-ming fast, a pen-guin dash!",
              "Star-fish on the rock, let's see!", "Count with me: one, two! Yip-pee!"]),
    ("jelly", ["Deep-er down where wa-ter's blue,", "Jel-ly-fish go bob-bing through,",
               "Pink and wob-bly, soft and bright,", "One, two, three! A glow-y sight!"]),
    ("seahorse", ["Sea-hor-ses with cur-ly tails", "Hold the sea-grass, sway like sails,",
                  "Dad-dy car-ries ba-bies too!", "One, two, three, four! Hel-lo you!"]),
    ("shell", ["San-dy floor, what can Pip find?", "Shi-ny shells of ev-ery kind!",
               "Spi-ral, strip-y, big and small,", "One, two, three, four, five! That's all!"]),
]
OUTRO = ["Splash, splash! Count-ing in the sea,", "Swim back soon and count with me!"]
TITLE_WORDS = ["Ocean", "counting", "with", "Pip!"]

LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", "").replace("~", "-"), w.count("-") + w.count("~") + 1) for w in text.split()]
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

SCENES = [("intro", 0, 2), ("star", 2, 6), ("jelly", 6, 10), ("seahorse", 10, 14), ("shell", 14, 18), ("outro", 18, 21)]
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
def count_times(th): return [wt1(th, 3, NUMS[k]) for k in range(COUNT[th])]
def done_t(th): return min(count_times(th)[-1] + 0.45, verse_e(th) - 0.5)
def appear_t(th):
    if th == "star": return wt1("star", 2, "starfish")
    if th == "jelly": return wt1("jelly", 1, "jellyfish")
    if th == "seahorse": return verse_t("seahorse") + 0.15
    return wt1("shell", 1, "shells")

def outro_hits():
    return dict(splash1=wt1("outro", 0, "splash"), splash2=wt1("outro", 0, "splash", 1), counting=wt1("outro", 0, "counting"),
                sea=wt1("outro", 0, "sea"), swim=wt1("outro", 1, "swim"), soon=wt1("outro", 1, "soon"),
                count=wt1("outro", 1, "count"), me=wt1("outro", 1, "me"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        a = appear_t(th)
        for k in range(COUNT[th]): ev.append((a + k * 0.12, "pop"))
        for k, st in enumerate(count_times(th)): ev.append((st, f"count{k}"))
        ev.append((done_t(th), "stamp"))
        ev.append((verse_t(th) + 0.02, "bubbles"))
    ev += [(st, "splash") for st in word_times("star", 0, "splash")]
    ev += [(wt1("star", 1, "swimming"), "whoosh"), (wt1("star", 1, "dash"), "whoosh")]
    ev += [(wt1("star", 3, "yippee"), "chimes")]
    ev += [(wt1("jelly", 0, "deeper"), "dive"), (wt1("jelly", 1, "bobbing"), "boing"), (wt1("jelly", 2, "wobbly"), "wobble"),
           (wt1("jelly", 3, "glowy"), "chimes")]
    ev += [(wt1("seahorse", 1, "sway"), "whoosh"), (wt1("seahorse", 2, "babies"), "babies"), (wt1("seahorse", 3, "hello"), "chime")]
    ev += [(wt1("shell", 1, "shiny"), "tink"), (wt1("shell", 2, "spiral"), "slide"), (wt1("shell", 2, "stripy"), "tink"),
           (wt1("shell", 2, "big"), "bigboing"), (wt1("shell", 2, "small"), "tiny"), (wt1("shell", 3, "all"), "chimes")]
    oh = outro_hits()
    ev += [(oh["splash1"], "splash"), (oh["splash2"], "splash"), (oh["sea"], "chimes"), (oh["me"], "chimes")]
    return ev
# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(42)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def logdrum(m, d=0.42):
        # pitched log drum: sine with a downward glide, woody 2nd partial, soft click
        t = T(d); f = midi_f(m)
        fr = f * (1 + 0.6 * np.exp(-t * 40))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 14) + 0.12 * np.sin(3.1 * ph) * np.exp(-t * 30)
        return y * np.exp(-t * 7) * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def ks(m, d=0.6, bright=0.5):
        # Karplus-Strong clean guitar pluck
        f = midi_f(m); p = max(2, int(SR / f)); L = int(d * SR)
        buf = np.random.default_rng(m).uniform(-1, 1, p)
        buf = np.convolve(buf, np.ones(2) / 2, "same") * (0.6 + bright * 0.4)
        y = np.zeros(L); ring = buf.copy(); idx = 0
        for i in range(L):
            y[i] = ring[idx]
            nxt = (idx + 1) % p
            ring[idx] = 0.996 * 0.5 * (ring[idx] + ring[nxt])
            idx = nxt
        return y * np.clip((L / SR - np.arange(L) / SR) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def kalimba(m, d=0.9):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 5.95 * t) * np.exp(-t * 22) + 0.15 * np.sin(2 * np.pi * f * 3.02 * t) * np.exp(-t * 9)
        return y * np.exp(-t * 4.2) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 46 + 75 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)
    @functools.lru_cache(None)
    def shaker(acc):
        t = T(0.07); x = np.random.default_rng(7 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * (55 if acc else 80)) * np.minimum(1, t / 0.012)
    @functools.lru_cache(None)
    def rim():
        t = T(0.06)
        return (np.sin(2 * np.pi * 1700 * t) * 0.6 + np.random.default_rng(3).standard_normal(len(t)) * 0.5) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def clap():
        t = T(0.2); x = np.random.default_rng(11).standard_normal(len(t))
        x = np.convolve(x, [1, -0.6], "same")
        env = sum(np.exp(-np.clip(t - o, 0, None) * 60) * (t >= o) for o in (0, 0.011, 0.022)) * np.exp(-t * 14)
        return x * env * 0.5
    @functools.lru_cache(None)
    def talk(f0=170, up=1.45, d=0.32):
        # talking drum: pitch bends up then relaxes
        t = T(d); fr = f0 * (1 + (up - 1) * np.sin(np.pi * np.clip(t / (d * 0.6), 0, 1)) ** 2 * np.exp(-t * 2))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t * 6) * np.minimum(1, t / 0.004)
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
    def breath(d, rising=True):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(5) / 5, "same") * 2.2
        e = (t / d) ** 1.5 if rising else (1 - t / d) ** 1.2
        return x * e * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.06, 0, 1) * 0.35
    def knock(f=180):
        t = T(0.16)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + 0.6 * np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same") * np.exp(-t * 60)
        return y
    def slidew(f0, f1, d):
        t = T(d); fr = f0 * (f1 / f0) ** (t / d)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.05, 0, 1)
    def heartbeat():
        t = T(0.22); fr = 55 + 30 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16)
    def chimes_up(st, g=0.04):
        for j, m in enumerate([87, 91, 94, 99, 103]): add(bell(m, 1.1), st + j * 0.06, g)
    @functools.lru_cache(None)
    def pizz(m, d=0.3):
        y = ks(m, d, 0.85)
        return y * np.exp(-np.arange(len(y)) / SR * 9)
    @functools.lru_cache(None)
    def cello(m, d=0.55):
        y = ks(m, d, 0.5)
        return y * np.exp(-np.arange(len(y)) / SR * 4)
    def fiddle(m, d, glide=None):
        t = T(d); f = midi_f(m)
        fr = f * (1 + 0.007 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / 0.2, 0, 1))
        if glide is not None: fr = fr * (glide ** (1 - np.clip(t / (d * 0.7), 0, 1)))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = sum(np.sin(k * ph) * (0.75 ** k) / k ** 0.5 for k in range(1, 9))
        return y * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def fdrum():
        t = T(0.4); fr = 62 + 55 * np.exp(-t * 22)
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7)
        return y + np.random.default_rng(5).standard_normal(len(t)) * np.exp(-t * 70) * 0.25
    @functools.lru_cache(None)
    def jingle(acc=False):
        t = T(0.2); x = np.random.default_rng(9 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        bl = sum(np.sin(2 * np.pi * f * t + j) for j, f in enumerate((4900, 6150, 7400))) * 0.35
        return (x * 0.5 + bl) * np.exp(-t * (18 if acc else 30)) * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def castanet():
        t = T(0.05)
        return (np.sin(2 * np.pi * 2300 * t) * 0.7 + np.random.default_rng(4).standard_normal(len(t)) * 0.4) * np.exp(-t * 140)
    def clipclop(st, g=0.22):
        add(knock(640), st, g); add(knock(470), st + 0.14, g * 0.85)
    def crunch(st, g=0.16):
        for j in range(5):
            x = rng.standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / SR * 90)
            add(x, st + j * 0.035 + rng.uniform(0, 0.01), g * (1 - j * 0.12))

    @functools.lru_cache(None)

    # ---------------- surf-rock kit
    @functools.lru_cache(None)
    def twang(m, d=0.5):
        y = ks(m, d, 1.0)
        t = np.arange(len(y)) / SR
        y = y * np.exp(-t * 3.2)
        # spring-style slapback echo
        out_ = y.copy()
        for dl, g in ((0.105, 0.32), (0.21, 0.14), (0.315, 0.06)):
            k = int(dl * SR)
            if k < len(y): out_[k:] += y[:-k] * g
        return out_
    @functools.lru_cache(None)
    def mute(m, d=0.14):
        y = ks(m, d, 0.6)
        return y * np.exp(-np.arange(len(y)) / SR * 22)
    @functools.lru_cache(None)
    def ebass(m, d=0.3):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
        return y * np.exp(-t * 5) * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.03, 0, 1)
    @functools.lru_cache(None)
    def snare():
        t = T(0.22); x = np.random.default_rng(13).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same") * 0.6
        tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
        return (x * np.exp(-t * 16) * 0.7 + tone * 0.5)
    @functools.lru_cache(None)
    def tom(f0=140):
        t = T(0.35); fr = f0 * (1 + 0.4 * np.exp(-t * 25))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9)
    @functools.lru_cache(None)
    def hat(acc):
        t = T(0.05); x = np.random.default_rng(17 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.exp(-t * (70 if acc else 110))
    def trem(notes, st, step=0.055, per=3, g=0.05, d=0.16):
        o = 0.0
        for m in notes:
            for j in range(per):
                add(ks(m, d, 1.0) * np.exp(-np.arange(int(d * SR)) / SR * 14), st + o, g * (1 - 0.15 * j)); o += step
    def bub(st, g=0.08, f0=380, seed=0):
        r = random.Random(seed)
        for j in range(3):
            add(bloop(f0 + r.uniform(0, 300), f0 + 700 + r.uniform(0, 500), 0.07), st + j * 0.07, g)

    CH = {"E": (52, 59, 64, 68), "D": (50, 57, 62, 66), "A": (45, 52, 57, 61), "B": (47, 54, 59, 63)}
    RT = {"E": 40, "D": 38, "A": 45, "B": 47}
    prog_ = ["A", "B"] + ["E", "D", "A", "E"] * 4 + ["A", "B", "E"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # picked bass 8ths: root x3, fifth, root, octave, fifth, approach
            pat = [0, 0, 0, 7, 0, 12, 7, 5 if b % 2 else 10]
            for k, iv in enumerate(pat):
                if b == 0 and k < 2: continue
                add(ebass(rt + iv, 0.28), t0 + k * E, 0.26 if k in (0, 4) else 0.18)
            # palm-muted power-chord 8ths + an open twang chord on beat 1
            for k in range(8):
                for m in (cm[0], cm[1]):
                    add(mute(m + 12 if m < 50 else m), t0 + k * E, 0.06 if k % 2 == 0 else 0.045)
            for j, m in enumerate(sorted(cm)): add(twang(m + 12, 0.9), t0 + j * 0.012, 0.045)
            if b >= 1:
                add(kick(), t0, 0.24); add(kick(), t0 + 4 * E, 0.2)
                add(snare(), t0 + 2 * E, 0.13); add(snare(), t0 + 6 * E, 0.13)
                for k in range(8): add(hat(k % 2 == 0), t0 + k * E, 0.035 if k % 2 == 0 else 0.022)
            if role == 3 or b in (1, 17):
                for j, f0 in enumerate((210, 170, 140, 110)): add(tom(f0), t0 + 6 * E + j * (E / 2), 0.14)
            if role in (1, 3) or b == 18:
                lick = [cm[3] + 12, cm[2] + 12, cm[1] + 12, cm[2] + 12]
                trem(lick, t0 + 5 * E, 0.05, 3, 0.04)
        else:
            for j, m in enumerate((52, 59, 64, 68, 71, 76)): add(twang(m, 1.6), t0 + j * 0.035, 0.07)
            add(ebass(40, 1.0), t0, 0.35); add(kick(), t0, 0.26); add(snare(), t0, 0.1)
            for j in range(6): add(tom(220 - j * 20), t0 - 0.36 + j * 0.06, 0.1)
            bub(t0 + 0.5, 0.06, 500, 9)
    # intro hook: wave crash, a tremolo-picked glissando diving down, three bubble pops
    add(whoosh(1.2, 4), 0.0, 0.32); add(whoosh(0.8, 12), 0.25, 0.2)
    glis = [88, 85, 83, 80, 78, 76, 73, 71, 68, 66, 64]
    trem(glis, 0.35, 0.03, 2, 0.05, 0.12)
    for j in range(3): add(bloop(450 + j * 180, 1100 + j * 200, 0.09), 1.15 + j * 0.13, 0.1)
    for k in range(len(TITLE_T)):
        add(glock(N["E5"] + [0, 4, 7, 12][k], 0.5), TITLE_T[k], 0.045)
    CNT = [N["E5"], N["F#5"], N["G#5"], N["A5"], N["B5"]]
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.1)
        elif kind.startswith("count"):
            k = int(kind[5:])
            add(glock(CNT[k] + 12, 0.8), st, 0.11); add(bell(CNT[k] + 24, 0.6), st + 0.02, 0.04)
            bub(st + 0.05, 0.05, 600 + 80 * k, k)
        elif kind == "tink": add(bell(N["E7"], 0.6), st, 0.07); add(bell(N["B6"], 0.6), st + 0.08, 0.05)
        elif kind == "chime": add(bell(N["B6"], 0.8), st, 0.07); add(bell(N["E7"], 0.8), st + 0.07, 0.05)
        elif kind == "chimes": chimes_up(st, 0.032)
        elif kind == "boing": add(boing(200, 0.4), st, 0.09)
        elif kind == "bigboing": add(boing(110, 0.5), st, 0.13)
        elif kind == "tiny": add(bloop(1400, 2200, 0.08), st, 0.08)
        elif kind == "wobble":
            for j in range(4): add(bloop(500 + (j % 2) * 200, 650 + (j % 2) * 200, 0.08), st + j * 0.09, 0.06)
        elif kind == "whoosh": add(whoosh(0.45, 6), st, 0.13)
        elif kind == "dive": add(slidew(1100, 400, 0.5), st, 0.04); bub(st + 0.2, 0.05, 400, 3)
        elif kind == "slide": add(slidew(500, 1200, 0.35), st, 0.04)
        elif kind == "splash":
            add(whoosh(0.35, 2), st, 0.2); add(bloop(900, 300, 0.1), st + 0.04, 0.08); bub(st + 0.15, 0.05, 450, 5)
        elif kind == "bubbles": bub(st, 0.05, 420, 7)
        elif kind == "babies":
            for j in range(6): add(bloop(1100 + j * 90, 1700 + j * 90, 0.06), st + j * 0.08, 0.06)
        elif kind == "stamp":
            add(bloop(600, 1300, 0.12), st, 0.11); add(bell(N["B6"], 0.9), st + 0.06, 0.06)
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
MOUTH, TONGUE = (170, 40, 60), (255, 120, 140)
STAR_COLS = [(255, 110, 90), (255, 160, 60)]
JELLY_COLS = [(255, 150, 205), (200, 150, 255), (255, 175, 140)]
SEA_COLS = [(255, 190, 50), (255, 130, 110), (230, 140, 255), (120, 160, 255)]

def _eyes(d, s, pts, r, blink, joy):
    for ex, ey in pts:
        if blink or joy:
            d.arc([(ex - r) * s, (ey - r * 0.6) * s, (ex + r) * s, (ey + r * 0.8) * s], 200, 340, fill=INK, width=max(2, int(r * 0.45 * s)))
        else:
            ell(d, s, (ex - r, ey - r * 1.1, ex + r, ey + r * 1.1), fill=INK)
            ell(d, s, (ex - r * 0.15, ey - r * 0.8, ex + r * 0.55, ey - r * 0.1), fill=WHITE)

def _smile(d, s, x, y, w, mouth):
    if mouth:
        ell(d, s, (x - w * 0.5, y - w * 0.2, x + w * 0.5, y + w * 0.6), fill=MOUTH)
        ell(d, s, (x - w * 0.28, y + w * 0.2, x + w * 0.28, y + w * 0.55), fill=TONGUE)
    else:
        d.arc([(x - w * 0.55) * s, (y - w * 0.5) * s, (x + w * 0.55) * s, (y + w * 0.35) * s], 20, 160, fill=INK, width=max(2, int(w * 0.16 * s)))

def _k(f, SW, SH, k):
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))) if k != 1.0 else f(d, ss))

@functools.lru_cache(maxsize=64)
def starfish_img(ci=0, joy=False, blink=False, mouth=False, k=1.0):
    SW = SH = 230; col = STAR_COLS[ci % 2]
    def f(d, s):
        cx, cy = 115, 120
        poly(d, s, star_pts(cx, cy, 108, 0.52), fill=darker(col, 40))
        for p in star_pts(cx, cy, 92, 0.52)[::2]: ell(d, s, (p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17), fill=darker(col, 40))
        poly(d, s, star_pts(cx, cy, 100, 0.52), fill=col)
        for p in star_pts(cx, cy, 86, 0.52)[::2]: ell(d, s, (p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13), fill=col)
        for j in range(5):
            a = -math.pi / 2 + j * 2 * math.pi / 5
            for rr in (52, 70):
                x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
                ell(d, s, (x - 5, y - 5, x + 5, y + 5), fill=lighter(col, 70))
        _eyes(d, s, [(cx - 20, cy - 6), (cx + 20, cy - 6)], 9, blink, joy)
        for x in (cx - 34, cx + 34): ell(d, s, (x - 9, cy + 8, x + 9, cy + 16), fill=(255, 170, 170))
        _smile(d, s, cx, cy + 16, 20, mouth)
    return _k(f, SW, SH, k)

@functools.lru_cache(maxsize=128)
def jelly_img(ci=0, ph=0, joy=False, blink=False, mouth=False, k=1.0):
    SW, SH = 240, 400; col = JELLY_COLS[ci % 3]
    def f(d, s):
        cx = 120
        # tentacles (wavy) behind the dome
        for j, x0 in enumerate((52, 86, 120, 154, 188)):
            pts = []
            for i in range(16):
                y = 140 + i * 16
                pts.append((x0 + 12 * math.sin(i * 0.55 + ph * 0.785 + j) * (i / 15), y))
            line(d, s, pts, lighter(col, 30) + (235,), 10 if j % 2 else 7)
        # frill
        for x in range(36, 210, 28):
            ell(d, s, (x - 17, 120, x + 17, 152), fill=darker(col, 15) + (240,))
        poly(d, s, seg_poly((14, 20, 226, 260), 180, 360), fill=col + (240,))
        ell(d, s, (50, 44, 120, 92), fill=lighter(col, 60) + (220,))
        ell(d, s, (62, 52, 86, 70), fill=(255, 255, 255, 230))
        _eyes(d, s, [(cx - 30, 100), (cx + 30, 100)], 11, blink, joy)
        for x in (cx - 58, cx + 58): ell(d, s, (x - 12, 112, x + 12, 124), fill=(255, 120, 160))
        _smile(d, s, cx, 116, 22, mouth)
    return _k(f, SW, SH, k)

def _sea_spine():
    body = bez((128, 122), (160, 190), (156, 250), (118, 292), 20)
    pts = [(x, y, 48 - 20 * i / 20) for i, (x, y) in enumerate(body)]
    cx, cy = 140, 318
    for i in range(22):
        q = i / 21
        a = math.radians(180 - 330 * q)
        R = 26 - 15 * q
        pts.append((cx + R * math.cos(a) * 1.05, cy - R * math.sin(a), 27 - 19 * q))
    return pts
SEA_SPINE = _sea_spine()

@functools.lru_cache(maxsize=128)
def seahorse_img(ci=0, joy=False, blink=False, mouth=False, dad=False, k=1.0):
    SW, SH = 230, 380; col = SEA_COLS[ci % 4]; dk = darker(col, 45); lt = lighter(col, 70)
    def f(d, s):
        # dorsal fin
        for j in range(6):
            a = math.radians(-60 + j * 22)
            line(d, s, [(158, 210), (158 + 46 * math.cos(a), 210 + 46 * math.sin(a))], lighter(col, 40), 7)
        ell(d, s, (140, 180, 190, 240), fill=lighter(col, 40))
        for x, y, r in SEA_SPINE: ell(d, s, (x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=dk)
        for x, y, r in SEA_SPINE: ell(d, s, (x - r, y - r, x + r, y + r), fill=col)
        # belly + ridges
        for i in range(2, 18, 3):
            x, y, r = SEA_SPINE[i]
            d.arc([(x - r) * s, (y - r * 0.7) * s, (x + r * 0.5) * s, (y + r * 0.7) * s], 120, 240, fill=lt, width=int(6 * s))
        if dad: ell(d, s, (92, 190, 150, 262), fill=lt)
        # head + snout + crown
        ell(d, s, (62, 32, 178, 140), fill=dk); ell(d, s, (66, 36, 174, 136), fill=col)
        poly(d, s, [(78, 82), (20, 92), (20, 116), (84, 112)], fill=col)
        ell(d, s, (8, 88, 34, 120), fill=dk); ell(d, s, (11, 91, 31, 117), fill=col)
        for x, y in ((110, 40), (132, 32), (154, 42)):
            poly(d, s, [(x - 12, y + 10), (x, y - 16), (x + 12, y + 10)], fill=lighter(col, 30))
        _eyes(d, s, [(112, 78)], 13, blink, joy)
        ell(d, s, (122, 98, 146, 112), fill=(255, 150, 170))
        if mouth: ell(d, s, (14, 96, 28, 112), fill=MOUTH)
    return _k(f, SW, SH, k)

@functools.lru_cache(maxsize=16)
def baby_img(ci=0):
    return seahorse_img(ci, True, False, False, False, 1.0).resize((58, 96), Image.LANCZOS)

SHELL_COL = {"spiral": (250, 220, 170), "scallop": (255, 170, 190), "stripy": (255, 175, 90), "big": (255, 210, 175), "small": (200, 160, 255)}
@functools.lru_cache(maxsize=64)
def shell_img(kind, joy=False, blink=False, k=1.0):
    SW, SH = 220, 200; col = SHELL_COL[kind]; dk = darker(col, 55)
    def f(d, s):
        if kind in ("spiral", "big"):
            # spiral snail-shell (big = conch with points)
            if kind == "big":
                for a in range(200, 360, 32):
                    x, y = 110 + 92 * math.cos(math.radians(a)), 112 + 80 * math.sin(math.radians(a))
                    poly(d, s, [(x - 14, y + 8), (x + 30 * math.cos(math.radians(a)), y + 30 * math.sin(math.radians(a))), (x + 14, y + 8)], fill=dk)
            ell(d, s, (14, 26, 206, 196), fill=dk); ell(d, s, (20, 32, 200, 190), fill=col)
            pts = []
            for i in range(90):
                a = i * 0.16; r = 78 * (1 - i / 95)
                pts.append((112 + r * math.cos(a + 1.2), 112 + r * math.sin(a + 1.2) * 0.88))
            line(d, s, pts, dk, 7)
            eye_y = 150
        else:
            # fan scallop with ribs (stripy = alternating stripes)
            hinge = (110, 186)
            arc = seg_poly((10, 10, 210, 250), 195, 345, 40)
            poly(d, s, [hinge] + arc, fill=dk)
            arc2 = seg_poly((18, 18, 202, 244), 198, 342, 40)
            poly(d, s, [hinge] + arc2, fill=col)
            for j in range(0, 40, 5):
                if kind == "stripy" and (j // 5) % 2 == 0:
                    poly(d, s, [hinge] + arc2[j:j + 6], fill=(255, 245, 225))
                else:
                    line(d, s, [hinge, arc2[j]], dk, 4)
            poly(d, s, [(84, 170), (136, 170), (148, 198), (72, 198)], fill=dk)
            eye_y = 110
        _eyes(d, s, [(88, eye_y), (132, eye_y)], 10, blink, joy)
        _smile(d, s, 110, eye_y + 18, 16, False)
    return _k(f, SW, SH, k)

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

# ---------------------------------------------------------------- sea props + fx
def seaweed(d, x, base, h, t, col=(60, 160, 90), w=18, ph=0.0):
    pts = []
    for i in range(14):
        y = base - h * i / 13
        pts.append((x + 16 * math.sin(i * 0.5 + t * 1.8 + ph) * (i / 13), y))
    d.line(pts, fill=col, width=w, joint="curve")
    for i in range(3, 13, 3):
        px, py = pts[i]; sd = 1 if i % 2 else -1
        d.ellipse([px + sd * 6 - 16, py - 10, px + sd * 6 + 16, py + 10], fill=lighter(col, 20))

def coral(d, x, base, s=1.0, col=(255, 120, 140), seed=1):
    rng = random.Random(seed)
    def branch(x0, y0, ang, ln, w, depth):
        x1, y1 = x0 + ln * math.cos(ang), y0 - ln * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=col, width=int(w)); d.ellipse([x1 - w / 2, y1 - w / 2, x1 + w / 2, y1 + w / 2], fill=col)
        if depth > 0:
            for da in (-0.45, 0.45):
                branch(x1, y1, ang + da + rng.uniform(-0.15, 0.15), ln * 0.72, w * 0.78, depth - 1)
    branch(x, base, math.pi / 2, 70 * s, 26 * s, 3)
    d.ellipse([x - 20 * s, base - 14 * s, x + 20 * s, base + 10 * s], fill=col)

def brain_coral(d, x, base, s=1.0, col=(200, 150, 255)):
    d.ellipse([x - 70 * s, base - 80 * s, x + 70 * s, base + 20 * s], fill=col)
    for j in range(4):
        d.arc([x - (55 - j * 12) * s, base - (68 - j * 10) * s, x + (55 - j * 12) * s, base + (10 - j * 6) * s], 190, 350, fill=darker(col, 35), width=int(5 * s) + 1)

def rock(d, x, base, s=1.0, col=(150, 140, 180)):
    for dx, dy, rx, ry in ((-140, -60, 120, 95), (110, -55, 130, 100), (0, -110, 170, 120), (0, -30, 230, 70)):
        d.ellipse([x + (dx - rx) * s, base + (dy - ry) * s, x + (dx + rx) * s, base + (dy + ry) * s], fill=col)
    d.ellipse([x - 120 * s, base - 215 * s, x + 60 * s, base - 160 * s], fill=lighter(col, 25))

def light_rays(img, n=5, seed=1, a=34):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = rng.uniform(80, 1000); w0 = rng.uniform(40, 90); sk = rng.uniform(80, 220)
        ld.polygon([(x - w0, 420), (x + w0, 420), (x + w0 * 2.2 + sk, 1250), (x - w0 * 0.6 + sk, 1250)], fill=(255, 255, 255, a))
    img.alpha_composite(lay)

def sand_floor(d, y, seed=1, col=SAND, col2=SAND_D):
    pts = [(0, H)] + [(x, y + 18 * math.sin(x / 140 + seed)) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=col)
    rng = random.Random(seed)
    for k in range(26):
        x, yy = rng.uniform(0, W), rng.uniform(y + 30, y + 120)
        d.arc([x - 40, yy - 8, x + 40, yy + 8], 200, 340, fill=col2, width=4)
    for k in range(14):
        x, yy = rng.uniform(0, W), rng.uniform(y + 20, y + 130)
        d.ellipse([x - 5, yy - 4, x + 5, yy + 4], fill=lighter(col2, 20))

def bubble_glyph(d, x, y, r, a=230):
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, a), width=max(2, int(r * 0.18)))
    d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 255, 255, a))

def amb_bubbles(img, t, n=14, seed=1, y0=1240, y1=440):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x0 = rng.uniform(40, 1040); sp = rng.uniform(90, 170); r = rng.uniform(6, 15); off = rng.uniform(0, 10)
        y = y0 - ((t + off) * sp) % (y0 - y1)
        x = x0 + 14 * math.sin((t + off) * 2.2)
        bubble_glyph(ld, x, y, r, 170)
    img.alpha_composite(lay)

def bubble_burst(img, t, st, x, y, dur=1.0, n=9, seed=1, spread=120):
    if not (st <= t < st + dur): return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed); q = (t - st) / dur
    for k in range(n):
        x0 = x + rng.uniform(-spread, spread) * min(1, q * 3); r = rng.uniform(8, 22) * (0.6 + 0.4 * q)
        yy = y - rng.uniform(120, 320) * q
        bubble_glyph(ld, x0 + 10 * math.sin(q * 9 + k), max(430, yy), r, int(240 * (1 - q * 0.6)))
    img.alpha_composite(lay)

def beak_bubbles(img, t, x, y, seed=3):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(4):
        q = (t * 0.7 + k / 4) % 1
        bubble_glyph(ld, x + 18 * math.sin(q * 7 + k) + 10, y - 230 * q, 6 + 6 * q, int(220 * (1 - q)))
    img.alpha_composite(lay)

def surface(d, y, t, col=(150, 225, 240)):
    pts = [(0, y + 20)] + [(x, y + 10 * math.sin(x / 70 + t * 3)) for x in range(0, W + 20, 20)] + [(W, y + 20)]
    d.polygon(pts + [(W, y + 40), (0, y + 40)], fill=col)
    d.line([(x, y + 10 * math.sin(x / 70 + t * 3)) for x in range(0, W + 20, 20)], fill=WHITE, width=8)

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

# ---------------------------------------------------------------- backgrounds
def background(theme):
    if theme == "intro":
        bg = vgrad((140, 210, 255), (215, 240, 255), W, 900).convert("RGBA")
        full = Image.new("RGBA", (W, H), (0, 0, 0, 255)); full.alpha_composite(bg)
        d = ImageDraw.Draw(full)
        cloud(d, 170, 640, 0.6); cloud(d, 900, 560, 0.5)
        sun(d, 880, 700, 60)
        sea = vgrad((80, 190, 225), (60, 160, 210), W, 300).convert("RGBA")
        full.alpha_composite(sea, (0, 880))
        d = ImageDraw.Draw(full)
        sand_floor(d, 1130, 2)
        return full
    if theme == "star":
        bg = vgrad((140, 220, 238), (55, 160, 205)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        d.rectangle([0, 0, W, 470], fill=(170, 220, 255))
        cloud(d, 860, 430, 0.5)
        light_rays(bg, 5, 3, 30); d = ImageDraw.Draw(bg)
        seaweed(d, 990, 1200, 300, 0.0, (70, 170, 100))
        sand_floor(d, 1170, 4)
        rock(d, 770, 1200, 1.0)
        return bg
    if theme == "jelly":
        bg = vgrad((60, 125, 205), (25, 55, 135)).convert("RGBA")
        light_rays(bg, 4, 8, 22); d = ImageDraw.Draw(bg)
        stars_field(d, 30, (20, 450, 1060, 1150), 4, 2.5)
        sand_floor(d, 1180, 6, (120, 130, 175), (95, 105, 150))
        brain_coral(d, 980, 1200, 0.9)
        return bg
    if theme == "seahorse":
        bg = vgrad((95, 200, 190), (35, 120, 135)).convert("RGBA")
        light_rays(bg, 5, 11, 26); d = ImageDraw.Draw(bg)
        sand_floor(d, 1175, 8, (220, 210, 150), (195, 180, 120))
        return bg
    if theme == "shell":
        bg = vgrad((125, 215, 230), (80, 175, 205)).convert("RGBA")
        light_rays(bg, 6, 14, 30); d = ImageDraw.Draw(bg)
        coral(d, 60, 1150, 1.0, (255, 130, 150), 2)
        coral(d, 1030, 1110, 0.8, (255, 170, 90), 5)
        sand_floor(d, 1080, 12)
        return bg
    if theme == "outro":
        bg = vgrad((110, 205, 230), (50, 140, 200)).convert("RGBA")
        light_rays(bg, 6, 17, 30); d = ImageDraw.Draw(bg)
        coral(d, 90, 1160, 1.1, (255, 120, 150), 3)
        coral(d, 990, 1150, 1.0, (255, 170, 90), 6)
        brain_coral(d, 830, 1185, 0.7)
        sand_floor(d, 1160, 15)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- SEA COUNT strip (top device)
STX = [210, 375, 540, 705]
SY = 322

@functools.lru_cache(None)
def item_icon(th, size):
    if th == "star": spr = starfish_img(0, True)
    elif th == "jelly": spr = jelly_img(0, 0, True).crop((0, 0, 240, 290))
    elif th == "seahorse": spr = seahorse_img(0, True)
    else: spr = shell_img("scallop", True)
    sc = size / max(spr.width, spr.height)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def counted_so_far(t):
    n = 0
    for th in THEMES:
        n += sum(t >= st for st in count_times(th))
    return n

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([100, SY - 70, 980, SY + 72], 36, fill=(30, 90, 160))
    d.rounded_rectangle([112, SY - 58, 968, SY + 60], 28, fill=(60, 150, 215))
    dts = [done_t(th) for th in THEMES]
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; th = THEMES[k]
        got = all_lit or t >= dts[k]
        hot = (k == cur and not got)
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 50 * (1 + 0.15 * pul)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=(235, 248, 255) if got or hot else (120, 185, 230),
                  outline=YEL if hot else WHITE, width=6 if hot else 5)
        ic = item_icon(th, int(70 * (1 + 0.15 * pul)))
        if not (got or hot):
            ic = ic.copy(); ic.putalpha(ic.getchannel("A").point(lambda v: v * 0.35))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2)))
        d = ImageDraw.Draw(img)
        if got:
            bx, by = x + 38, SY + 36
            d.ellipse([bx - 24, by - 24, bx + 24, by + 24], fill=TCOL[th], outline=WHITE, width=4)
            outlined(d, (bx, by + 2), str(COUNT[th]), font(32, True), WHITE, stroke=DEEP, sw=4, anchor="mm")
    n = 14 if all_lit else counted_so_far(t)
    cts = [st for th in THEMES for st in count_times(th)]
    np_ = int(78 * (1 + 0.25 * (pulse(t, cts, 0.35) if not all_lit else 0)))
    outlined(d, (872, SY - 12), str(n), font(min(np_, 96), True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (872, SY + 42), "SEA COUNT", font(24, True), WHITE, stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TANS[th] if t >= done_t(th) else ("Let's count together!" if t >= line_t(th, 3) - 0.3 else "How many can you see?")
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
STC, JEC, SHC, SLC = (255, 110, 90), (255, 120, 200), (255, 175, 30), (180, 130, 255)
SEA_B = (90, 200, 255)
COLW = {"pip": PIPC, "jumps": PIPC, "sea": SEA_B, "splash": SEA_B, "swimming": SEA_B, "fast": YEL, "penguin": PIPC, "dash": YEL,
        "starfish": STC, "rock": (200, 190, 230), "see": YEL, "count": YEL, "me": PINK, "one": YEL, "two": YEL, "three": YEL,
        "four": YEL, "five": YEL, "yippee": PINK, "deeper": SEA_B, "down": SEA_B, "water's": SEA_B, "blue": SEA_B,
        "jellyfish": JEC, "bobbing": JEC, "through": JEC, "pink": PINK, "wobbly": JEC, "soft": JEC, "bright": YEL,
        "glowy": YEL, "sight": YEL, "seahorses": SHC, "curly": SHC, "tails": SHC, "hold": GREEN, "seagrass": GREEN,
        "sway": GREEN, "sails": GREEN, "daddy": SHC, "carries": SHC, "babies": PINK, "too": PINK, "hello": PINK, "you": PINK,
        "sandy": (240, 200, 110), "floor": (240, 200, 110), "find": YEL, "shiny": YEL, "shells": SLC, "kind": SLC,
        "spiral": SLC, "stripy": ORANGE, "big": SLC, "small": SLC, "that's": PINK, "all": PINK,
        "counting": YEL, "swim": SEA_B, "back": SEA_B, "soon": SEA_B, "ocean": SEA_B, "with": WHITE}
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
PIPX = 200
FLOAT_B = 1150

def pip_swim(img, t, th, x=PIPX, bottom=FLOAT_B, s=0.82, extra_lift=0.0, lean=0.0, flip=None, joy=None, shadow_on=False):
    cts = count_times(th)
    k_ = sum(t >= st for st in cts)
    counting = line_t(th, 3) - 0.1 <= t < done_t(th) + 0.1
    if flip is None:
        if counting:
            flip = 60 if pulse(t, cts, 0.35) > 0.1 else 35
        elif t >= done_t(th):
            flip = 120 if int(t / (2 * E)) % 2 == 0 else 150
    if joy is None: joy = t >= done_t(th)
    float_ = 16 * math.sin(t * 2.4)
    lift = float_ + extra_lift + hop_arc(t, cts, 0.4, 40) + hop_arc(t, [done_t(th)], 0.5, 60)
    ret = draw_pip(img, t, x, bottom, s, bob_amp=10, sway=4, flip_override=flip, lean=lean + 4 * math.sin(t * 1.3),
                   lift=lift, joy=joy, no_shadow=not shadow_on)
    bx, by = pip_pt(x, bottom, s, ret[0], ret[1], 190, 190)
    beak_bubbles(img, t, bx, by - 20, THEMES.index(th) + 3)
    return ret

def count_fx(img, t, th, tops):
    """tops = [(x, y_top)] of each item, in counting order."""
    d = ImageDraw.Draw(img)
    cts = count_times(th)
    for k, st in enumerate(cts):
        x, y = tops[k]
        if t >= st:
            p = min(1.15, pop_in(t, st, 0.35)); r = 38 * p
            if r > 3:
                d.ellipse([x - r, y - 46 - r, x + r, y - 46 + r], fill=WHITE, outline=TCOL[th], width=7)
                outlined(d, (x, y - 44), str(k + 1), font(max(10, int(54 * p)), True), TCOL[th], stroke=DEEP, sw=6, anchor="mm")
        burst2(img, t, st, f"{k + 1}!", 540, 560, TCOL[th], 0.6, 150, WHITE)
    for k, st in enumerate(cts):
        x, y = tops[k]
        bubble_burst(img, t, st, x, y + 40, 0.9, 6, k + 11, 70)
    dt = done_t(th)
    twinkles(img, t, dt, (300, 620, 1000, 1150), 12, 1.5, 5)
    bubble_burst(img, t, dt, 620, 1100, 1.4, 16, 3, 330)
    draw_label(img, t, th)

def item_bump(t, th, k):
    cts = count_times(th)
    return pulse(t, [cts[k]], 0.4) if k < len(cts) else 0.0

# ---------------------------------------------------------------- verse 1: Pip dives in, 2 starfish on the rock
STAR_POS = [(675, 1010, -14), (875, 1030, 12)]
SURF_Y = 470
def pip_dive_state(t):
    th = "star"
    v0 = verse_t(th)
    sp = word_times(th, 0, "splash")
    land = line_t(th, 1) - 0.1
    # bottom y: from above the surface down to floating height
    if t < sp[0]:
        q = smooth(prog(t, v0, sp[0] - v0))
        b = 560 + (700 - 560) * q - 120 * math.sin(math.pi * q)
        lean = -25 * q
    else:
        q = smooth(prog(t, sp[0], max(0.3, land - sp[0])))
        b = 700 + (FLOAT_B - 700) * q
        lean = -25 * (1 - q)
    x = PIPX
    l1, l1e = line_t(th, 1), line_e(th, 1)
    if l1 - 0.1 <= t < l1e + 0.5:
        q = prog(t, l1 - 0.1, l1e + 0.5 - (l1 - 0.1))
        x = PIPX + (840 - PIPX) * math.sin(math.pi * q)
        b = FLOAT_B - 260 * math.sin(math.pi * q)
        lean = -22 * math.cos(math.pi * q)
    return x, b, lean

def scene_star(img, t):
    th = "star"
    d = ImageDraw.Draw(img)
    surface(d, SURF_Y, t)
    a = appear_t(th)
    tops = []
    for k, (x, y, ang) in enumerate(STAR_POS):
        p = min(1.1, pop_in(t, a + k * 0.12, 0.4))
        bump = item_bump(t, th, k)
        wig = 8 * math.sin(t * 5 + k) if t >= a else 0
        if p > 0:
            spr = cached_scaled("star", starfish_img, (k, t >= done_t(th), False, bump > 0.2), 0.78 * p * (1 + 0.2 * bump))
            put(img, spr, x, y - 40 * bump, ang + wig)
        tops.append((x, y - 100))
    ring_hl(img, t, wt1(th, 2, "rock"), line_e(th, 2) + 0.2, 775, 1020, 230, YEL)
    x, b, lean = pip_dive_state(t)
    sp = word_times(th, 0, "splash")
    l1, l1e = line_t(th, 1), line_e(th, 1)
    if l1 - 0.1 <= t < l1e + 0.5:
        dd = ImageDraw.Draw(img)
        dirn = 1 if t < (l1 + l1e + 0.4) / 2 else -1
        for j in range(4):
            yy = b - 120 - j * 50
            dd.line([(x - dirn * (150 + j * 18), yy), (x - dirn * (260 + j * 30), yy)], fill=(255, 255, 255), width=8)
        bubble_burst(img, t, l1 - 0.1, x, b - 200, 0.9, 8, 4, 160)
    pip_swim(img, t, th, x, b, 0.82, 0, lean, flip=150 if t < line_t(th, 1) - 0.1 else None, joy=t >= sp[0] if t < line_t(th, 2) else None)
    for k, st in enumerate(sp):
        drops(img, t, st, PIPX + (k * 2 - 1) * 70, SURF_Y - 20, 0.7, 12, k + 2, (255, 255, 255))
        sound_bubble(img, t, st, "SPLASH!", PIPX + 260 + k * 220, SURF_Y + 130 + k * 60, SEA_B, 0.7, 70)
        bubble_burst(img, t, st, PIPX, SURF_Y + 160, 1.0, 12, k + 5, 140)
    burst(img, t, wt1(th, 1, "dash") - 0.05, "ZOOM!", 760, 640, YEL, 0.7, 92)
    count_fx(img, t, th, tops)
    burst(img, t, wt1(th, 3, "yippee"), "YIPPEE!", 540, 700, PINK, 0.8, 96)

def drops(img, t, st, x, y, dur=0.6, n=9, seed=1, col=(120, 190, 240)):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - st) / dur
    for k in range(n):
        vx = rng.uniform(-260, 260); vy = rng.uniform(-520, -300)
        px = x + vx * q; py = y + vy * q + 900 * q * q
        r = 10 * (1 - 0.4 * q)
        d.ellipse([px - r, py - r * 1.3, px + r, py + r], fill=col)

# ---------------------------------------------------------------- verse 2: 3 glowing jellyfish
JELLY_POS = [(500, 820), (700, 640), (880, 800)]
def scene_jelly(img, t):
    th = "jelly"
    a = appear_t(th)
    glow_on = max(window_amt(t, wt1(th, 2, "bright") - 0.1, verse_e(th), 0.3), 0.6 * pulse(t, count_times(th), 0.5))
    tops = []
    for k, (x, y) in enumerate(JELLY_POS):
        q = smooth(prog(t, a + k * 0.15, 0.9))
        if q <= 0:
            tops.append((x, y - 10)); continue
        bob = 26 * math.sin(t * 2.1 + k * 1.7) + (1 - q) * 520
        bump = item_bump(t, th, k)
        wob = 1 + 0.06 * pulse(t, word_times(th, 2, "wobbly"), 0.5) * math.sin(t * 30)
        yy = y + bob - 50 * bump
        if glow_on > 0:
            glow(img, x, yy + 70, 150 * (0.8 + 0.2 * glow_on), (255, 220, 250), int(120 * glow_on), 6)
        ph = int(t * 6 + k * 3) % 8
        spr = cached_scaled("jelly", jelly_img, (k, ph, t >= done_t(th), False, bump > 0.2), 0.72 * (1 + 0.15 * bump) * wob)
        comp(img, spr, x - spr.width / 2, yy - spr.height * 0.05)
        tops.append((x, yy - 10))
    pip_swim(img, t, th, PIPX, FLOAT_B, 0.82, extra_lift=-60 * (1 - smooth(prog(t, verse_t(th), 1.2))))
    burst(img, t, wt1(th, 1, "bobbing"), "BOB! BOB!", 700, 520, JEC, 0.8, 80)
    burst(img, t, wt1(th, 3, "glowy"), "GLOW!", 540, 680, YEL, 0.8, 96)
    count_fx(img, t, th, tops)

# ---------------------------------------------------------------- verse 3: 4 seahorses in the seagrass (daddy has babies)
SEA_POS = [(420, 1090), (590, 1040), (755, 1090), (910, 1045)]
def scene_seahorse(img, t):
    th = "seahorse"
    d = ImageDraw.Draw(img)
    sway = window_amt(t, wt1(th, 1, "sway") - 0.2, verse_e(th), 0.4)
    sw = math.sin(t * 2.6) * (6 + 10 * sway)
    # seagrass blades
    for j, x in enumerate(range(300, 1060, 38)):
        h = 150 + 80 * ((j * 37) % 5) / 4
        seaweed(d, x, 1200, h, t + j * 0.3, (60, 165, 95) if j % 2 else (80, 185, 105), 12, j)
    a = appear_t(th)
    tops = []
    babies_t = wt1(th, 2, "babies")
    for k, (x, b) in enumerate(SEA_POS):
        p = min(1.1, pop_in(t, a + k * 0.15, 0.45))
        bump = item_bump(t, th, k)
        dad = k == 3
        s = (0.86 if dad else 0.78) * p * (1 + 0.15 * bump)
        if s <= 0.02:
            tops.append((x, b - 260)); continue
        yy = b - 12 * math.sin(t * 2 + k) - 50 * bump
        spr = cached_scaled("sea", seahorse_img, (k, t >= done_t(th), False, bump > 0.2, dad), round(s, 2))
        paste_rot(img, spr, x, yy, sw * (1 if k % 2 else -1) * 0.6)
        tops.append((x, yy - spr.height - 5))
    d = ImageDraw.Draw(img)
    dad_x, dad_b = SEA_POS[3]
    ring_hl(img, t, wt1(th, 2, "daddy"), line_e(th, 2) + 0.3, dad_x, dad_b - 130, 150, SHC)
    if t >= babies_t:
        for j in range(6):
            q = (t - babies_t - j * 0.08)
            if q <= 0: continue
            q2 = min(1, q / 1.6)
            bx = dad_x - 40 + (j - 2.5) * 40 * q2 + 18 * math.sin(t * 3 + j)
            by = dad_b - 140 - 260 * q2 - (j % 3) * 30 * q2
            if by < 640: by = 640
            put(img, baby_img(j), bx, by)
    burst(img, t, babies_t, "BABIES!", 760, 560, PINK, 0.9, 84)
    pip_swim(img, t, th, PIPX, FLOAT_B, 0.82)
    burst(img, t, wt1(th, 3, "hello"), "HELLO!", 540, 700, PINK, 0.8, 92)
    count_fx(img, t, th, tops)

# ---------------------------------------------------------------- verse 4: 5 shells on the sandy floor
SHELL_POS = [(410, 1150, "spiral", 0.8), (545, 1140, "scallop", 0.74), (680, 1150, "stripy", 0.74), (820, 1155, "big", 1.0),
             (945, 1150, "small", 0.45)]
def scene_shell(img, t):
    th = "shell"
    a = appear_t(th)
    hl = {"spiral": wt1(th, 2, "spiral"), "stripy": wt1(th, 2, "stripy"), "big": wt1(th, 2, "big"), "small": wt1(th, 2, "small")}
    tops = []
    for k, (x, b, kind, s0) in enumerate(SHELL_POS):
        rise = smooth(prog(t, a + k * 0.13, 0.45))
        bump = item_bump(t, th, k)
        hp = pulse(t, [hl[kind]], 0.5) if kind in hl else 0.0
        s = s0 * (1 + 0.18 * bump + 0.22 * hp)
        if rise <= 0:
            tops.append((x, b - 160 * s0)); continue
        spr = cached_scaled("shell", shell_img, (kind, t >= done_t(th) or hp > 0.2), round(s, 2))
        hh = int(spr.height * rise)
        part = spr.crop((0, 0, spr.width, max(1, hh)))
        yy = b - hh - 40 * bump
        comp(img, part, x - spr.width / 2, yy)
        if rise >= 1 and t >= wt1(th, 1, "shiny"):
            dd = ImageDraw.Draw(img); ph = 0.5 + 0.5 * math.sin(t * 4 + k * 1.3)
            sparkle4(dd, x + spr.width * 0.32, yy + 12, 8 + 10 * ph)
        tops.append((x, yy - 6))
        if kind in hl: ring_hl(img, t, hl[kind], hl[kind] + 0.55, x, b - spr.height / 2, spr.width * 0.62, SLC)
    d = ImageDraw.Draw(img)
    for k, (st, txt) in enumerate(((hl["spiral"], "SPIRAL!"), (hl["stripy"], "STRIPY!"), (hl["big"], "BIG!"), (hl["small"], "small!"))):
        burst(img, t, st, txt, [410, 675, 810, 900][k], 760, [SLC, ORANGE, SLC, SLC][k], 0.55, [86, 86, 110, 60][k])
    look = wt1(th, 0, "find")
    pip_swim(img, t, th, 190, 1160, 0.8, extra_lift=-20, lean=8 * window_amt(t, look - 0.3, line_e(th, 1), 0.2),
             flip=60 if line_t(th, 1) - 0.1 <= t < line_e(th, 2) else None, shadow_on=True)
    if line_t(th, 0) <= t < line_e(th, 0) + 0.3:
        dd = ImageDraw.Draw(img)
        for j in range(3):
            q = ((t * 1.5 + j / 3) % 1)
            outlined(dd, (330 + 42 * j, 820 - 90 * q), "?", font(int(50 + 22 * q), True), SLC, stroke=WHITE, sw=5, anchor="mm")
    burst(img, t, wt1(th, 3, "all"), "THAT'S ALL!", 540, 700, PINK, 0.9, 90)
    count_fx(img, t, th, tops)

# ---------------------------------------------------------------- intro + outro
ICON_X = [300, 480, 660, 840]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    # waves on the sea
    for j in range(4):
        y = 920 + j * 60
        d.line([(x, y + 8 * math.sin(x / 60 + t * 2.5 + j)) for x in range(0, W + 20, 20)], fill=(190, 235, 250), width=6)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 165), "SPLASH!", fit_font(d, "SPLASH!", int(150 * sc), 1000), (90, 200, 255), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 305), "OCEAN COUNTING with PIP", fit_font(d, "OCEAN COUNTING with PIP", int(96 * sc), 1000), WHITE, stroke=DEEP, sw=12, anchor="mm")
    outlined(d, (540, 425), "Count sea friends 1 to 5!", fit_font(d, "Count sea friends 1 to 5!", 62, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    for k, st in enumerate(TITLE_T):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 570
        r = 56 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 248, 255), outline=TCOL[THEMES[k]], width=7)
        ic = item_icon(THEMES[k], max(4, int(78 * min(1.15, p))))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
    # a starfish waves from the sand
    spr = cached_scaled("star", starfish_img, (0, False, False, int(t * 3) % 2 == 0), 0.55)
    put(img, spr, 860, 1150, 12 * math.sin(t * 4))
    jump = 70 * pulse(t, [TITLE_T[3]], 0.5)
    draw_pip(img, t, 300, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3], lift=jump)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    bubble_burst(img, t, 1.15, 760, 1050, 1.0, 8, 2, 100)

PG = 1205
def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    fin = t >= oh["swim"]
    hb = lambda times: 40 * pulse(t, times, 0.4)
    fh = 20 * pulse(t, [oh["count"], oh["me"]], 0.45) if fin else 0
    # friends
    jy = 640 + 22 * math.sin(t * 2)
    glow(img, 900, jy + 70, 130, (255, 220, 250), 90, 5)
    comp(img, cached_scaled("jelly", jelly_img, (0, int(t * 6) % 8, fin, False, False), 0.6), 900 - 72, jy)
    put(img, cached_scaled("sea", seahorse_img, (0, fin, False, fin and int(t / E) % 2 == 0, False), 0.6), 820, 990 - fh + 8 * math.sin(t * 2.3), 6 * math.sin(t * 2))
    put(img, cached_scaled("star", starfish_img, (0, fin, False, fin and int(t / E) % 2 == 1), 0.6), 400, 1150 - hb([oh["splash1"]]) - fh, 10 * math.sin(t * 3))
    put(img, cached_scaled("shell", shell_img, ("stripy", fin), 0.5), 950, 1150 - fh)
    put(img, cached_scaled("shell", shell_img, ("spiral", fin), 0.5), 290, 1170)
    draw_pip(img, t, 540, 1180, 0.85, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if fin else 120,
             joy=fin or t >= oh["splash1"], lift=30 * pulse(t, [oh["splash1"], oh["splash2"], oh["sea"], oh["me"]], 0.45))
    for k, st in enumerate((oh["splash1"], oh["splash2"])):
        sound_bubble(img, t, st, "SPLASH!", 380 + k * 340, 820, SEA_B, 0.7, 66)
        bubble_burst(img, t, st, 560, 900, 1.0, 10, k + 20, 200)
    hearts_up(img, t, oh["me"], 540, 820, 1.4, 6, 9)
    bubble_burst(img, t, end_t + 0.1, 540, 1150, 2.0, 22, 30, 450)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE COUNTED 14!", fit_font(d, "WE COUNTED 14!", int(108 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"star": scene_star, "jelly": scene_jelly, "seahorse": scene_seahorse, "shell": scene_shell}
@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def scene_frame(theme, t):
    img = bg_cached(theme).copy()
    if theme != "intro":
        amb_bubbles(img, t, 12, THEMES.index(theme) + 1 if theme in THEMES else 9)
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
