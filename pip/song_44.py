"""Sing with Pip #44 — "Who Says That? Farm Sounds with Pip!" — original GUESS-THE-SOUND song: 4 hidden farm animals.
Original rhyme, original tune (Bb major, 72 BPM, "barnyard skiffle": Karplus-Strong ukulele down-up strum, blown jug bass
(root / fifth with a lip "whomp"), washboard scrape 16ths, spoons clicks on 2+4, soft kick, steel-pan answer licks; intro hook =
a creaky barn door swinging open, a washboard roll, two jug whomps and a rising steel-pan arpeggio).
Verses I-IV-vi-V (Bb-Eb-Gm-F); intro Eb-F, outro Eb-F-Bb.
Format: GUESS-THE-SOUND. Each verse: line 1 = the animal's sound comes from a hiding place (it shakes, sound bubbles pop out,
the real animal sound plays in the gap), line 2 = Pip cups an ear / "?" marks, line 3 = a CLUE peeks out (curly tail beside the
hay bales, orange feet under the pond reeds, red comb over the henhouse roof, long wiggly ears over the haystack), line 4 =
REVEAL: the animal pops out, name badge, confetti, the FARM FRIENDS fence strip fills its "?" slot with the animal's face.
NEW original characters: Pig, Duck, Rooster, Donkey (front-facing, simple shapes). Chick hugs the Rooster; Bunny in the outro.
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
MINT = (80, 205, 165)
TAN = (205, 172, 120)
THEMES = ["pig", "duck", "rooster", "donkey"]
TNAME = {"pig": "SOUND 1: OINK, OINK!", "duck": "SOUND 2: QUACK, QUACK!", "rooster": "SOUND 3: COCK-A-DOODLE-DOO!",
         "donkey": "SOUND 4: HEE-HAW!"}
TANS = {"pig": "Pigs say OINK!", "duck": "Ducks say QUACK!", "rooster": "Roosters crow in the morning!",
        "donkey": "Donkeys say HEE-HAW!"}
TCOL = {"pig": (255, 160, 190), "duck": (255, 200, 60), "rooster": (255, 120, 80), "donkey": (190, 180, 220)}
ANIMAL_NAME = {"pig": "PIG!", "duck": "DUCK!", "rooster": "ROOSTER!", "donkey": "DONKEY!"}
SOUND_WORD = {"pig": "oink", "duck": "quack", "rooster": "cock-a-doodle-doo", "donkey": "hee-haw"}
REVEAL_WORD = {"pig": "piggy", "duck": "duck", "rooster": "rooster", "donkey": "donkey"}
BUBBLE = {"pig": "OINK!", "duck": "QUACK!", "rooster": "COCK-A-DOODLE-DOO!", "donkey": "HEE-HAW!"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["D5", "F5", "A#5", "F5", "D5", "C5", "A#4"]
M2 = ["D#5", "G5", "A#5", "G5", "F5", "D#5", "G5"]
M3 = ["D5", "A#4", "D5", "G5", "F5", "D5", "A#4"]
M4 = ["C5", "F5", "A5", "C6", "A5", "F5", "A#5"]
MO1 = ["G5", "A#5", "D#6", "D6", "C6", "A#5", "G5"]
MO2 = ["F5", "A5", "C6", "A5", "F5", "C5", "A#4"]

VERSES = [
    ("pig", ["Oink, oink, oink! Who can that be?", "Some-one's hid-ing, let's go see!",
             "Curl-y tail and pink-y snout,", "It's a pig-gy! Come on out!"]),
    ("duck", ["Quack, quack, quack! I hear a sound,", "Splish-ing, splash-ing all a-round!",
              "Or-ange feet and feath-ers too,", "It's a duck! Hel-lo to you!"]),
    ("rooster", ["Cock~a~doo-dle~doo! Who's there?", "Sing-ing loud up in the air!",
                 "Red comb on his head so bright,", "It's a roost-er! Morn-ing light!"]),
    ("donkey", ["Hee~haw, hee~haw! What a noise!", "Loud-est song for girls and boys!",
                "Long, long ears that wig-gle so,", "It's a don-key! Now you know!"]),
]
OUTRO = ["Oink, quack, cock~a~doo-dle~doo!", "Farm friends wave good-bye to you!"]
TITLE_WORDS = ["Farm", "sounds", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("pig", 2, 6), ("duck", 6, 10), ("rooster", 10, 14), ("donkey", 14, 18), ("outro", 18, 21)]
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
def reveal_t(th): return wt1(th, 3, REVEAL_WORD[th])
def done_t(th): return min(reveal_t(th) + 0.25, verse_e(th) - 0.5)
def sound_times(th): return word_times(th, 0, SOUND_WORD[th])
def clue_t(th): return line_t(th, 2)
def animal_call_t(th): return min(line_e(th, 0) + 0.12, line_t(th, 1) - 0.5)

def outro_hits():
    return dict(oink=wt1("outro", 0, "oink"), quack=wt1("outro", 0, "quack"), cock=wt1("outro", 0, "cock-a-doodle-doo"),
                farm=wt1("outro", 1, "farm"), wave=wt1("outro", 1, "wave"), goodbye=wt1("outro", 1, "goodbye"),
                you=wt1("outro", 1, "you"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        for st in sound_times(th): ev.append((st, "rustle"))
        ev.append((animal_call_t(th), "call_" + th))
        ev.append((line_t(th, 1), "boop"))
        ev.append((clue_t(th), "clue"))
        ev.append((reveal_t(th) - 0.12, "drumroll"))
        ev.append((reveal_t(th), "reveal"))
        ev.append((reveal_t(th) + 0.35, "call_" + th + "_soft"))
        ev.append((done_t(th), "stamp"))
    ev += [(wt1("pig", 1, "hiding"), "whoosh"), (wt1("pig", 2, "tail"), "boing")]
    ev += [(st, "splash") for st in word_times("duck", 1, "splishing") + word_times("duck", 1, "splashing")]
    ev += [(wt1("duck", 2, "feet"), "pat"), (wt1("duck", 2, "feet") + 0.25, "pat")]
    ev += [(wt1("rooster", 1, "singing"), "chimes"), (wt1("rooster", 2, "comb"), "tink"), (wt1("rooster", 3, "morning"), "chimes")]
    ev += [(wt1("donkey", 1, "loudest"), "boing"), (wt1("donkey", 2, "wiggle"), "wiggle"), (wt1("donkey", 3, "know"), "chime")]
    oh = outro_hits()
    ev += [(oh["oink"], "call_pig_soft"), (oh["quack"], "call_duck_soft"), (oh["cock"] + 0.15, "call_rooster_soft"),
           (oh["wave"], "chimes"), (oh["you"], "chimes")]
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
    def uke(m, d=0.42):
        y = ks(m, d, 0.95)
        return y * np.exp(-np.arange(len(y)) / SR * 5.5)
    @functools.lru_cache(None)
    def jug(m, d=0.36):
        t = T(d); f = midi_f(m)
        fr = f * (0.88 + 0.12 * np.minimum(1, t / 0.045))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph) + 0.1 * np.sin(4 * ph)
        br = np.convolve(np.random.default_rng(m).standard_normal(len(t)), np.ones(30) / 30, "same") * 0.4
        return (y + br) * np.minimum(1, t / 0.03) * np.exp(-t * 4.5) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def wboard(acc):
        t = T(0.045); x = np.random.default_rng(21 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        ring = np.sin(2 * np.pi * 5200 * t) * 0.25 + np.sin(2 * np.pi * 7300 * t) * 0.15
        return (x + ring) * np.exp(-t * (60 if acc else 95)) * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def spoon():
        t = T(0.05)
        return (np.sin(2 * np.pi * 3100 * t) * 0.6 + np.sin(2 * np.pi * 4700 * t) * 0.3 +
                np.random.default_rng(6).standard_normal(len(t)) * 0.3) * np.exp(-t * 120)
    @functools.lru_cache(None)
    def pan(m, d=0.7):
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) + 0.55 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5) +
             0.3 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9) + 0.12 * np.sin(2 * np.pi * 4.02 * f * t) * np.exp(-t * 14))
        return y * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
    def voiced(f0s, d, center, width, noise=0.0, vib=0.0):
        # buzzy source with a formant bump: f0s = (start, end) pitch glide
        t = T(d); fr = f0s[0] * (f0s[1] / f0s[0]) ** (t / d) * (1 + vib * np.sin(2 * np.pi * 7 * t))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.zeros(len(t)); f_avg = (f0s[0] + f0s[1]) / 2
        for k in range(1, 40):
            if k * f_avg > 9000: break
            y += np.sin(k * ph) * math.exp(-((k * f_avg - center) / width) ** 2) / k ** 0.3
        if noise: y += np.random.default_rng(int(center)).standard_normal(len(t)) * noise
        return y / (np.abs(y).max() + 1e-9) * np.minimum(1, t / 0.015) * np.clip((d - t) / 0.04, 0, 1)
    def call(kind, st, g):
        if kind == "pig":
            for j in range(2): add(voiced((150, 105), 0.17, 700, 380, 0.15), st + j * 0.24, g)
        elif kind == "duck":
            for j in range(2): add(voiced((520, 430), 0.16, 1900, 700, 0.05), st + j * 0.22, g)
        elif kind == "rooster":
            seq = [(560, 600, 0.11), (640, 680, 0.1), (700, 760, 0.13), (820, 860, 0.12), (900, 760, 0.42)]
            o = 0.0
            for a, b, dd in seq:
                add(voiced((a, b), dd, 2000, 900, 0.04, 0.02), st + o, g); o += dd + 0.02
        elif kind == "donkey":
            for j in range(2):
                add(voiced((820, 900), 0.22, 1800, 900, 0.25), st + j * 0.62, g * 0.8)
                add(voiced((260, 220), 0.3, 900, 500, 0.12), st + j * 0.62 + 0.26, g)

    CH = {"Bb": (58, 62, 65), "Eb": (58, 63, 67), "Gm": (58, 62, 67), "F": (57, 60, 65)}
    RT = {"Bb": 46, "Eb": 39, "Gm": 43, "F": 41}
    prog_ = ["Eb", "F"] + ["Bb", "Eb", "Gm", "F"] * 4 + ["Eb", "F", "Bb"]
    S16 = E / 2
    STRUM = [(0, 1, 0.16), (2, 1, 0.13), (3, -1, 0.08), (5, -1, 0.08), (6, 1, 0.12), (7, -1, 0.08)]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # jug bass: root on 1, fifth on 3, passing note on the "and" of 4
            for k, iv in ((0, 0), (4, 7), (7, 12 if b % 2 else 5)):
                if b == 0 and k == 0: continue
                add(jug(rt + iv, 0.36 if k < 7 else 0.2), t0 + k * E, 0.3 if k == 0 else 0.22)
            # ukulele down-up strum
            notes = [cm[0] + 7 if cm[0] + 7 <= 67 else cm[0] - 5, cm[0], cm[1], cm[2]]
            for pos, dirn, g in STRUM:
                order = notes if dirn > 0 else notes[::-1]
                for j, m in enumerate(order):
                    add(uke(m + 12 if m < 60 else m), t0 + pos * E + j * 0.011, g * 0.32)
            if b >= 1:
                add(kick(), t0, 0.22); add(kick(), t0 + 4 * E, 0.18)
                for p in (2, 6): add(spoon(), t0 + p * E, 0.11); add(spoon(), t0 + p * E + 0.07, 0.06)
                for j in range(16): add(wboard(j % 4 == 2), t0 + j * S16, 0.05 if j % 4 == 2 else 0.025)
            if role in (1, 3) or b == 18:
                lick = [cm[2] + 12, cm[1] + 12, cm[2] + 12, cm[0] + 24]
                for j, m in enumerate(lick): add(pan(m, 0.5), t0 + 6 * E + j * S16, 0.045)
            if role == 0:
                add(pan(cm[0] + 24, 0.9), t0 - 0.05, 0.04)
        else:
            for j, m in enumerate((58, 62, 65, 70, 74, 77, 82)): add(uke(m, 0.9), t0 + j * 0.03, 0.12)
            for j, m in enumerate((70, 74, 77, 82)): add(pan(m, 1.2), t0 + 0.05 + j * 0.06, 0.05)
            add(jug(46, 0.8), t0, 0.35); add(kick(), t0, 0.25)
            for j in range(10): add(wboard(True), t0 + j * 0.03, 0.04)
    # intro hook: creaky barn door, washboard roll, two jug whomps, rising steel-pan arpeggio
    t = T(0.9); fr = 300 + 140 * np.sin(np.pi * t / 0.9) + 25 * np.sin(2 * np.pi * 23 * t)
    creak = voiced((320, 420), 0.9, 1400, 700, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    add(creak, 0.02, 0.05)
    for j in range(12): add(wboard(j % 3 == 0), 0.95 + j * 0.035, 0.05)
    add(jug(46, 0.3), 1.0, 0.3); add(jug(53, 0.3), 1.3, 0.28)
    for j, m in enumerate((70, 74, 77, 82)): add(pan(m, 0.6), 1.2 + j * 0.07, 0.04)
    for k in range(len(TITLE_T)):
        add(glock(N["A#5"] + [0, 4, 7, 12][k], 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.15)
        elif kind == "tink": add(bell(N["F6"] + 12, 0.6), st, 0.08)
        elif kind == "chime": add(bell(N["A#6"], 0.8), st, 0.08); add(bell(N["F7"], 0.8), st + 0.07, 0.05)
        elif kind == "chimes": chimes_up(st, 0.035)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "boop": add(bloop(900, 600, 0.12), st, 0.1)
        elif kind == "whoosh": add(whoosh(0.4, 10), st, 0.12)
        elif kind == "rustle":
            for j in range(4): add(whoosh(0.08, 3), st + j * 0.05, 0.07)
        elif kind == "splash":
            add(whoosh(0.25, 2), st, 0.12); add(bloop(800, 400, 0.08), st + 0.05, 0.05)
        elif kind == "pat": add(knock(300), st, 0.12)
        elif kind == "wiggle":
            for j in range(4): add(bloop(500 + (j % 2) * 250, 700 + (j % 2) * 250, 0.07), st + j * 0.09, 0.07)
        elif kind == "clue": add(slidew(500, 1100, 0.3), st, 0.04); add(bell(N["D7"], 0.6), st + 0.28, 0.05)
        elif kind == "drumroll":
            for j in range(8): add(wboard(True), st - 0.45 + j * 0.055, 0.04 + 0.01 * j)
        elif kind == "reveal": chimes_up(st, 0.04); add(bloop(400, 1300, 0.18), st, 0.14)
        elif kind.startswith("call_"):
            nm = kind[5:].replace("_soft", "")
            call(nm, st, 0.07 if kind.endswith("_soft") else 0.13)
        elif kind == "stamp":
            add(bloop(600, 1300, 0.12), st, 0.12); add(bell(N["A#6"], 0.9), st + 0.06, 0.06)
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





# ---------------------------------------------------------------- Farm friends (NEW original designs, front-facing)
PIG, PIG_D, PIG_L, PIG_S, NOSTRIL = (255, 172, 192), (236, 128, 158), (255, 208, 218), (246, 140, 172), (170, 70, 100)
DUCK_W, DUCK_G = (252, 252, 246), (228, 228, 218)
ROO_B, ROO_C, ROO_W, ROO_H = (232, 118, 52), (252, 178, 80), (196, 88, 40), (250, 160, 70)
BEAK = (255, 200, 40)
TAILC = [(40, 140, 95), (35, 105, 150), (55, 60, 120)]
DONK, DONK_D, DONK_L, DONK_P = (168, 164, 182), (110, 104, 128), (234, 230, 236), (245, 170, 190)
HAY, HAY_D, HAY_L = (238, 198, 92), (200, 152, 60), (252, 224, 130)
MOUTH, TONGUE = (170, 40, 60), (255, 120, 140)

def _eyes(d, s, pts, r, blink, joy):
    for ex, ey in pts:
        if blink or joy:
            d.arc([(ex - r) * s, (ey - r * 0.6) * s, (ex + r) * s, (ey + r * 0.8) * s], 200, 340, fill=INK, width=int(6 * s))
        else:
            ell(d, s, (ex - r, ey - r * 1.1, ex + r, ey + r * 1.1), fill=INK)
            ell(d, s, (ex - r * 0.15, ey - r * 0.8, ex + r * 0.55, ey - r * 0.1), fill=WHITE)

def _cheeks(d, s, pts, rx=15, ry=9, col=(255, 140, 165)):
    for x, y in pts: ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)

def _k(f, SW, SH, k):
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))) if k != 1.0 else f(d, ss))

@functools.lru_cache(None)
def pig_img(mouth=False, blink=False, joy=False, k=1.0):
    def f(d, s):
        cx = 160
        for sx in (-100, 100):
            ell(d, s, (cx + sx - 22, 240, cx + sx + 22, 298), fill=PIG_D)
            ell(d, s, (cx + sx - 20, 284, cx + sx + 20, 300), fill=(200, 100, 130))
        ell(d, s, (cx - 132, 140, cx + 132, 290), fill=PIG)
        ell(d, s, (cx - 82, 180, cx + 82, 282), fill=PIG_L)
        for sx in (-45, 45):
            ell(d, s, (cx + sx - 24, 250, cx + sx + 24, 306), fill=PIG)
            ell(d, s, (cx + sx - 22, 292, cx + sx + 22, 308), fill=(200, 100, 130))
        for sd in (-1, 1):
            poly(d, s, [(cx + sd * 88, 62), (cx + sd * 36, 44), (cx + sd * 98, 6)], fill=PIG_D)
            poly(d, s, [(cx + sd * 80, 54), (cx + sd * 50, 44), (cx + sd * 90, 20)], fill=PIG_S)
        ell(d, s, (cx - 98, 32, cx + 98, 212), fill=PIG)
        _eyes(d, s, [(cx - 40, 98), (cx + 40, 98)], 13, blink, joy)
        _cheeks(d, s, [(cx - 72, 142), (cx + 72, 142)], 16, 10, (255, 130, 160))
        ell(d, s, (cx - 44, 116, cx + 44, 170), fill=PIG_S)
        ell(d, s, (cx - 23, 133, cx - 9, 155), fill=NOSTRIL); ell(d, s, (cx + 9, 133, cx + 23, 155), fill=NOSTRIL)
        if mouth:
            ell(d, s, (cx - 18, 174, cx + 18, 204), fill=MOUTH); ell(d, s, (cx - 10, 190, cx + 10, 203), fill=TONGUE)
        else:
            d.arc([(cx - 20) * s, 166 * s, (cx + 20) * s, 192 * s], 20, 160, fill=INK, width=4 * s)
    return _k(f, 320, 310, k)

@functools.lru_cache(None)
def duck_img(mouth=False, blink=False, joy=False, wing=0, k=1.0):
    def f(d, s):
        cx = 130
        for sd in (-1, 1):
            line(d, s, [(cx + sd * 32, 272), (cx + sd * 32, 300)], ORANGE, 8)
            poly(d, s, [(cx + sd * 32, 292), (cx + sd * 66, 316), (cx + sd * 2, 316)], fill=ORANGE)
        poly(d, s, [(cx + 70, 182), (cx + 120, 140), (cx + 100, 210)], fill=DUCK_G)
        ell(d, s, (cx - 100, 150, cx + 100, 292), fill=DUCK_W)
        for sd in (-1, 1):
            if wing: ell(d, s, (cx + sd * 100 - 24, 112, cx + sd * 100 + 24, 200), fill=DUCK_G)
            else: ell(d, s, (cx + sd * 84 - 24, 182, cx + sd * 84 + 24, 270), fill=DUCK_G)
        ell(d, s, (cx - 4, 4, cx + 14, 36), fill=DUCK_W); ell(d, s, (cx + 6, 10, cx + 24, 38), fill=DUCK_W)
        ell(d, s, (cx - 72, 22, cx + 72, 162), fill=DUCK_W)
        _eyes(d, s, [(cx - 30, 76), (cx + 30, 76)], 12, blink, joy)
        _cheeks(d, s, [(cx - 54, 108), (cx + 54, 108)], 13, 8)
        if mouth:
            ell(d, s, (cx - 50, 90, cx + 50, 122), fill=ORANGE)
            ell(d, s, (cx - 30, 110, cx + 30, 140), fill=MOUTH)
            ell(d, s, (cx - 42, 128, cx + 42, 152), fill=(240, 130, 20))
        else:
            ell(d, s, (cx - 50, 96, cx + 50, 136), fill=ORANGE)
            line(d, s, [(cx - 36, 117), (cx + 36, 117)], (220, 110, 20), 3)
            ell(d, s, (cx - 14, 103, cx - 8, 109), fill=(210, 100, 20)); ell(d, s, (cx + 8, 103, cx + 14, 109), fill=(210, 100, 20))
    return _k(f, 260, 320, k)

def duck_feet(d, x, y, s, ph):
    for j, sd in enumerate((-1, 1)):
        lift = 10 * s * max(0, math.sin(ph + j * math.pi))
        fx = x + sd * 32 * s
        d.polygon([(fx, y - 24 * s - lift), (fx + 34 * s, y - lift), (fx - 30 * s, y - lift)], fill=ORANGE)
        d.line([(fx, y - 60 * s - lift), (fx, y - 20 * s - lift)], fill=ORANGE, width=int(8 * s))

@functools.lru_cache(None)
def rooster_img(mouth=False, blink=False, joy=False, wing=0, k=1.0):
    def f(d, s):
        cx = 150
        for j, col in enumerate(TAILC):
            pts = bez((cx + 40, 240), (cx + 100, 120 + 25 * j), (cx + 150, 80 + 32 * j), (cx + 142, 200 + 22 * j))
            line(d, s, pts, col, 28 - 5 * j)
        for sx in (-28, 28):
            line(d, s, [(cx + sx, 285), (cx + sx, 338)], (240, 170, 40), 9)
            for dx, dy in ((-22, 12), (0, 16), (22, 12)):
                line(d, s, [(cx + sx, 336), (cx + sx + dx, 336 + dy)], (240, 170, 40), 7)
        ell(d, s, (cx - 96, 150, cx + 96, 300), fill=ROO_B)
        ell(d, s, (cx - 62, 186, cx + 62, 296), fill=ROO_C)
        for sd in (-1, 1):
            if wing: ell(d, s, (cx + sd * 102 - 24, 128, cx + sd * 102 + 24, 220), fill=ROO_W)
            else: ell(d, s, (cx + sd * 90 - 24, 190, cx + sd * 90 + 24, 272), fill=ROO_W)
        for box in ((cx - 32, 40, cx - 2, 78), (cx - 14, 20, cx + 18, 64), (cx + 8, 36, cx + 38, 74)):
            ell(d, s, box, fill=RED)
        ell(d, s, (cx - 60, 56, cx + 60, 180), fill=ROO_H)
        _eyes(d, s, [(cx - 24, 106), (cx + 24, 106)], 11, blink, joy)
        _cheeks(d, s, [(cx - 44, 138), (cx + 44, 138)], 12, 7)
        ell(d, s, (cx - 11, 146, cx + 11, 184), fill=RED)
        if mouth:
            poly(d, s, [(cx - 19, 118), (cx + 19, 118), (cx, 136)], fill=BEAK)
            ell(d, s, (cx - 12, 130, cx + 12, 150), fill=MOUTH)
            poly(d, s, [(cx - 13, 146), (cx + 13, 146), (cx, 166)], fill=BEAK)
        else:
            poly(d, s, [(cx - 17, 122), (cx + 17, 122), (cx, 152)], fill=BEAK)
    return _k(f, 300, 360, k)

@functools.lru_cache(None)
def donkey_img(mouth=False, blink=False, joy=False, wig=0, k=1.0):
    o = 50
    def f(d, s):
        cx = 170
        for sx in (-86, 86):
            ell(d, s, (cx + sx - 20, 300 + o, cx + sx + 20, 420 + o), fill=DONK_D)
            ell(d, s, (cx + sx - 20, 404 + o, cx + sx + 20, 424 + o), fill=(80, 70, 85))
        ell(d, s, (cx - 122, 226 + o, cx + 122, 396 + o), fill=DONK)
        ell(d, s, (cx - 72, 286 + o, cx + 72, 392 + o), fill=DONK_L)
        for sx in (-40, 40):
            d.rounded_rectangle([(cx + sx - 22) * s, (320 + o) * s, (cx + sx + 22) * s, (432 + o) * s], 18 * s, fill=DONK)
            ell(d, s, (cx + sx - 22, 414 + o, cx + sx + 22, 436 + o), fill=(80, 70, 85))
        for sd in (-1, 1):
            a = math.radians(sd * 18 + wig * 6)
            bx, by = cx + sd * 46, 104 + o
            for col, sc in ((DONK, 1.0), (DONK_P, 0.62)):
                pts = []
                for i in range(28):
                    u = 2 * math.pi * i / 28
                    lx, ly = 27 * sc * math.cos(u), -78 - 72 * sc * math.sin(u) + (1 - sc) * 30
                    pts.append((bx + lx * math.cos(a) - ly * math.sin(a), by + lx * math.sin(a) + ly * math.cos(a)))
                poly(d, s, pts, fill=col)
        ell(d, s, (cx - 28, 50 + o, cx + 4, 102 + o), fill=DONK_D); ell(d, s, (cx - 6, 44 + o, cx + 26, 100 + o), fill=DONK_D)
        ell(d, s, (cx - 82, 66 + o, cx + 82, 256 + o), fill=DONK)
        _cheeks(d, s, [(cx - 64, 172 + o), (cx + 64, 172 + o)], 14, 9)
        ell(d, s, (cx - 64, 172 + o, cx + 64, 268 + o), fill=DONK_L)
        ell(d, s, (cx - 34, 202 + o, cx - 20, 220 + o), fill=(110, 100, 120)); ell(d, s, (cx + 20, 202 + o, cx + 34, 220 + o), fill=(110, 100, 120))
        _eyes(d, s, [(cx - 40, 140 + o), (cx + 40, 140 + o)], 13, blink, joy)
        if mouth:
            ell(d, s, (cx - 22, 228 + o, cx + 22, 262 + o), fill=MOUTH); ell(d, s, (cx - 12, 246 + o, cx + 12, 261 + o), fill=TONGUE)
        else:
            d.arc([(cx - 24) * s, (222 + o) * s, (cx + 24) * s, (250 + o) * s], 20, 160, fill=INK, width=4 * s)
    return _k(f, 340, 490, k)

ANIM_FN = {"pig": pig_img, "duck": duck_img, "rooster": rooster_img, "donkey": donkey_img}
HEAD_BOX = {"pig": (0, 0, 320, 215), "duck": (40, 0, 220, 160), "rooster": (70, 15, 230, 190), "donkey": (40, 30, 300, 320)}

@functools.lru_cache(maxsize=256)
def animal_spr(kind, s, mouth=False, blink=False, joy=False, extra=0):
    if kind in ("pig",): spr = pig_img(mouth, blink, joy)
    else: spr = ANIM_FN[kind](mouth, blink, joy, extra)
    if s != 1.0: spr = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)
    return spr

@functools.lru_cache(None)
def head_icon(kind, size):
    spr = animal_spr(kind, 1.0, False, False, True, 0).crop(HEAD_BOX[kind])
    sc = size / max(spr.width, spr.height)
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)

def draw_animal(img, t, kind, x, bottom, s, mouth=False, joy=False, extra=0, clip=None, shad=True):
    blink = ((t + THEMES.index(kind) * 0.9) % 3.3) < 0.12 and not joy
    spr = animal_spr(kind, round(s, 3), mouth, blink, joy, extra)
    top = bottom - spr.height
    if clip is not None:
        hmax = int(clip - top)
        if hmax <= 0: return top
        if hmax < spr.height: spr = spr.crop((0, 0, spr.width, hmax))
    if shad and clip is None: shadow(img, x, bottom - 4, spr.width * 0.85)
    comp(img, spr, x - spr.width / 2, top)
    return top

# ---------------------------------------------------------------- farm props
def hay_bales(d, x, base, s=1.0, dx=0):
    bw, bh = 150 * s, 105 * s
    boxes = [(x - bw + dx, base - bh, x + dx, base), (x + dx, base - bh, x + bw + dx, base),
             (x - bw / 2 + dx * 1.4, base - 2 * bh, x + bw / 2 + dx * 1.4, base - bh)]
    rng = random.Random(4)
    for x0, y0, x1, y1 in boxes:
        d.rounded_rectangle([x0, y0, x1, y1], int(16 * s), fill=HAY, outline=HAY_D, width=int(4 * s))
        for k in range(9):
            yy = rng.uniform(y0 + 12, y1 - 12); xx = rng.uniform(x0 + 10, x1 - 40)
            d.line([(xx, yy), (xx + 28 * s, yy + rng.uniform(-4, 4))], fill=HAY_D if k % 2 else HAY_L, width=int(3 * s))
        for q in (0.3, 0.7):
            bx = x0 + (x1 - x0) * q
            d.line([(bx, y0 + 2), (bx, y1 - 2)], fill=(180, 110, 55), width=int(6 * s))
    return base - 2 * bh

def curly_tail(d, x, y, s, ph):
    pts = []
    for i in range(34):
        u = i / 33; a = u * 2.3 * 2 * math.pi + ph
        r = s * (5 + 20 * (1 - u))
        pts.append((x + 46 * s * u + r * math.cos(a), y + r * math.sin(a) - 6 * s * u))
    d.line(pts, fill=PIG_D, width=int(10 * s), joint="curve")

def reeds(d, x, base, s=1.0, t=0.0, shake=0.0):
    w = 175 * s
    for j in range(12):
        xx = x - w + j * (2 * w / 11)
        hh = (330 + 50 * math.sin(j * 1.9)) * s
        sw = (8 + 26 * shake) * math.sin(t * 2.2 + j * 0.9)
        d.line([(xx, base), (xx + sw, base - hh)], fill=(90, 150, 70), width=int(9 * s))
        if j % 3 == 1:
            d.rounded_rectangle([xx + sw - 11 * s, base - hh - 10 * s, xx + sw + 11 * s, base - hh + 52 * s], int(10 * s), fill=(140, 85, 50))
    pts = [(x - w - 20 * s, base + 12)]
    for j in range(17):
        xx = x - w - 10 * s + j * (2 * w + 20 * s) / 16
        yy = base - (250 if j % 2 == 0 else 205) * s - 12 * shake * math.sin(t * 9 + j)
        pts.append((xx + (10 * shake * math.sin(t * 7 + j)), yy))
    pts.append((x + w + 20 * s, base + 12))
    d.polygon(pts, fill=(70, 150, 80))
    for j in range(16):
        xx = x - w + j * (2 * w / 15)
        d.line([(xx, base + 8), (xx + 6 * s * math.sin(j), base - (160 + 30 * (j % 3)) * s)], fill=(100, 180, 95), width=int(5 * s))

def coop(d, x, base, s=1.0, dx=0):
    x = x + dx
    d.rectangle([x - 140 * s, base - 222 * s, x + 140 * s, base], fill=(214, 72, 60))
    for k in range(1, 6):
        yy = base - k * 37 * s
        d.line([(x - 140 * s, yy), (x + 140 * s, yy)], fill=(186, 54, 46), width=int(3 * s))
    for sx in (-1, 1):
        d.rectangle([x + sx * 140 * s - 8 * s, base - 222 * s, x + sx * 140 * s + 8 * s, base], fill=WHITE)
    d.polygon([(x - 172 * s, base - 210 * s), (x, base - 330 * s), (x + 172 * s, base - 210 * s)], fill=(120, 72, 58))
    d.line([(x - 172 * s, base - 210 * s), (x, base - 330 * s), (x + 172 * s, base - 210 * s)], fill=(90, 52, 44), width=int(8 * s))
    d.rounded_rectangle([x - 50 * s, base - 120 * s, x + 30 * s, base], int(36 * s), fill=(80, 44, 40))
    d.ellipse([x + 52 * s, base - 182 * s, x + 108 * s, base - 126 * s], fill=(255, 236, 160), outline=WHITE, width=int(6 * s))
    d.polygon([(x - 50 * s, base), (x - 10 * s, base), (x - 120 * s, base + 30), (x - 170 * s, base + 30)], fill=(170, 120, 80))
    return base - 330 * s

def haystack(d, x, base, s=1.0, dx=0):
    x = x + dx
    pts = [(x + 205 * s * math.cos(math.pi * i / 40), base - 330 * s * math.sin(math.pi * i / 40) ** 0.9) for i in range(41)]
    pts = [(x + 215 * s, base + 10)] + pts + [(x - 215 * s, base + 10)]
    d.polygon(pts, fill=HAY)
    rng = random.Random(9)
    for k in range(70):
        a = rng.uniform(0.15, math.pi - 0.15); r = rng.uniform(0.15, 0.92)
        px = x + 200 * s * r * math.cos(a); py = base - 320 * s * r * math.sin(a)
        ang = a + rng.uniform(-0.4, 0.4)
        d.line([(px, py), (px + 30 * s * math.cos(ang), py - 20 * s * math.sin(ang))], fill=HAY_D if k % 2 else HAY_L, width=int(3 * s))
    for j in range(5):
        tx = x - 20 * s + j * 10 * s
        d.line([(tx, base - 325 * s), (tx + (j - 2) * 9 * s, base - 362 * s)], fill=HAY_D, width=int(4 * s))
    return base - 330 * s

def barn(d, x, base, s=1.0):
    bw, bh = 190 * s, 290 * s
    d.rectangle([x - bw, base - bh, x + bw, base], fill=(200, 55, 50))
    for k in range(1, 12):
        xx = x - bw + k * 2 * bw / 12
        d.line([(xx, base - bh), (xx, base)], fill=(178, 44, 40), width=int(3 * s))
    d.polygon([(x - bw - 20 * s, base - bh), (x - bw + 40 * s, base - bh - 120 * s), (x, base - bh - 170 * s),
               (x + bw - 40 * s, base - bh - 120 * s), (x + bw + 20 * s, base - bh)], fill=(120, 70, 60))
    d.rectangle([x - 50 * s, base - bh - 70 * s, x + 50 * s, base - bh + 10 * s], fill=WHITE)
    d.rectangle([x - 40 * s, base - bh - 60 * s, x + 40 * s, base - bh], fill=(90, 50, 45))
    d.rectangle([x - 110 * s, base - 200 * s, x + 110 * s, base], fill=(70, 38, 36))
    return (x - 110 * s, base - 200 * s, x + 110 * s, base)

def barn_doors(d, box, o):
    x0, y0, x1, y1 = box; mid = (x0 + x1) / 2; w = (x1 - x0) / 2
    for sd, xa in ((-1, x0), (1, x1)):
        ww = w * (1 - 0.82 * o)
        xb = xa - sd * ww
        l, r = min(xa, xb), max(xa, xb)
        d.rectangle([l, y0, r, y1], fill=(214, 70, 62), outline=WHITE, width=8)
        d.line([(l, y0), (r, y1)], fill=WHITE, width=8); d.line([(l, y1), (r, y0)], fill=WHITE, width=8)

def fence(d, y, col=(250, 245, 235), x0=0, x1=W, step=120):
    d.rectangle([x0, y - 70, x1, y - 54], fill=col); d.rectangle([x0, y - 30, x1, y - 14], fill=col)
    for x in range(int(x0) + 30, int(x1), step):
        d.rectangle([x - 11, y - 98, x + 11, y], fill=col)
        d.polygon([(x - 11, y - 98), (x, y - 114), (x + 11, y - 98)], fill=col)

def hills(d, y, cols, seed=1):
    rng = random.Random(seed)
    for j, c in enumerate(cols):
        for k in range(4):
            cx = rng.uniform(-100, 1180); r = rng.uniform(380, 600)
            d.ellipse([cx - r, y + j * 40 - r * 0.32, cx + r, y + j * 40 + r * 0.6], fill=c)

def sun(d, x, y, r, col=(255, 214, 80)):
    for k in range(12):
        a = k * math.pi / 6
        d.line([(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2), (x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5)], fill=col, width=10)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def apple_tree(d, x, base, s=1.0):
    tree(d, x, base, s, (90, 175, 95))
    rng = random.Random(int(x))
    for k in range(7):
        ax, ay = x + rng.uniform(-110, 110) * s, base + rng.uniform(-360, -200) * s
        d.ellipse([ax - 11 * s, ay - 11 * s, ax + 11 * s, ay + 11 * s], fill=RED)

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
    d.polygon([(x - 20, y + th_ / 2 + py - 4), (x + 20, y + th_ / 2 + py - 4), (x + tail[0] * 40, y + th_ / 2 + py + 36 * sc)], fill=WHITE, outline=col)
    d.rounded_rectangle([x - tw / 2 - px, y - th_ / 2 - py, x + tw / 2 + px, y + th_ / 2 + py], int(30 * sc) + 4, fill=WHITE, outline=col, width=6)
    outlined(d, (x, y + 4), txt, f, col, stroke=DEEP, sw=6, anchor="mm")

def note_glyph(d, x, y, r, col):
    d.ellipse([x - r, y - r * 0.75, x + r, y + r * 0.75], fill=col)
    d.line([(x + r * 0.85, y), (x + r * 0.85, y - r * 3)], fill=col, width=max(2, int(r * 0.35)))
    d.line([(x + r * 0.85, y - r * 3), (x + r * 2, y - r * 2.4)], fill=col, width=max(2, int(r * 0.35)))

def notes_up(img, t, t0, x, y, dur=1.4, n=5, seed=2, col=PIPC):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        qq = q - k * 0.12
        if 0 < qq < 1:
            note_glyph(d, x + rng.uniform(-120, 120) + 30 * math.sin(qq * 6 + k), max(420, y - 300 * qq), 14 + 6 * (1 - qq), [col, PINK, YEL, GREEN][k % 4])

def drops(img, t, st, x, y, dur=0.6, n=9, seed=1, col=(120, 190, 240)):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - st) / dur
    for k in range(n):
        vx = rng.uniform(-260, 260); vy = rng.uniform(-520, -300)
        px = x + vx * q; py = y + vy * q + 900 * q * q
        r = 9 * (1 - 0.4 * q)
        d.ellipse([px - r, py - r * 1.3, px + r, py + r], fill=col)

def straw_bits(img, t, st, x, y, dur=0.7, n=10, seed=1):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - st) / dur
    for k in range(n):
        vx = rng.uniform(-300, 300); vy = rng.uniform(-500, -250)
        px = x + vx * q; py = y + vy * q + 700 * q * q
        a = q * 8 + k
        d.line([(px, py), (px + 22 * math.cos(a), py + 22 * math.sin(a))], fill=HAY_D if k % 2 else HAY, width=5)

def ring_hl(img, t, t0, t1, x, y, r, col=YEL):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img)
    p = min(1, (t - t0) / 0.3); rr = r * (0.6 + 0.4 * ease_back(p)) * (1 + 0.06 * math.sin(t * 10))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=WHITE, width=14)
    d.ellipse([x - rr + 5, y - rr + 5, x + rr - 5, y + rr - 5], outline=col, width=6)

# ---------------------------------------------------------------- backgrounds
def ground_band(d, y, col, col2=None):
    d.rectangle([0, y, W, H], fill=col)
    if col2:
        rng = random.Random(y)
        for k in range(40):
            x, yy = rng.uniform(0, W), rng.uniform(y + 10, y + 140)
            d.ellipse([x - 30, yy - 8, x + 30, yy + 8], fill=col2)

def background(theme):
    if theme == "intro":
        bg = vgrad((150, 215, 255), (222, 242, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 180, 640, 0.7); cloud(d, 950, 700, 0.55)
        hills(d, 1000, [(150, 205, 120), (130, 190, 105)], 3)
        ground_band(d, 1120, (125, 190, 100), (140, 205, 115))
        barn(d, 770, 1150, 1.0)
        fence(d, 1150, x0=0, x1=560)
        return bg
    if theme == "pig":
        bg = vgrad((255, 214, 190), (255, 242, 226)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 200, 760, 180, (255, 240, 200), 110, 6); d = ImageDraw.Draw(bg)
        hills(d, 1000, [(170, 210, 130), (150, 196, 115)], 5)
        ground_band(d, 1110, (150, 196, 105), (165, 208, 120))
        fence(d, 1110, (200, 150, 100), 0, W, 140)
        d.ellipse([360, 1135, 640, 1195], fill=(150, 100, 70)); d.ellipse([400, 1145, 600, 1180], fill=(170, 118, 84))
        flowers(d, 10, 1150, 1240, 3)
        return bg
    if theme == "duck":
        bg = vgrad((175, 232, 225), (232, 250, 244)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 860, 620, 0.6)
        for x, h in ((60, 760), (180, 640)):
            tree(d, x, 1100, 1.3, (95, 170, 105))
        hills(d, 1010, [(150, 205, 140)], 8)
        ground_band(d, 1100, (140, 200, 115), (155, 212, 128))
        d.ellipse([380, 1110, 1260, 1290], fill=(95, 175, 230)); d.ellipse([440, 1130, 1220, 1270], fill=(120, 195, 240))
        for x, y in ((520, 1200), (640, 1240), (1000, 1250)):
            d.pieslice([x - 34, y - 16, x + 34, y + 16], 30, 330, fill=(80, 170, 90))
        d.ellipse([625, 1225, 645, 1240], fill=(255, 170, 200))
        return bg
    if theme == "rooster_sky":
        return vgrad((255, 168, 140), (255, 228, 186)).convert("RGBA")
    if theme == "rooster":
        bg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(bg)
        hills(d, 1000, [(205, 170, 150), (175, 190, 120)], 11)
        ground_band(d, 1110, (150, 190, 105), (165, 204, 120))
        fence(d, 1110, (250, 240, 225), 0, 560, 130)
        flowers(d, 8, 1140, 1230, 6, ((255, 255, 255), (255, 200, 80)))
        return bg
    if theme == "donkey":
        bg = vgrad((185, 220, 255), (255, 236, 205)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 200, 600, 0.6)
        hills(d, 1010, [(225, 205, 120), (210, 190, 100)], 14)
        ground_band(d, 1110, (215, 196, 110), (228, 210, 125))
        apple_tree(d, 70, 1130, 1.1); apple_tree(d, 1030, 1110, 0.9)
        return bg
    if theme == "outro":
        bg = vgrad((255, 186, 170), (255, 226, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 540, 880, 280, (255, 240, 200), 120, 6); d = ImageDraw.Draw(bg)
        hills(d, 990, [(225, 170, 160), (180, 200, 125)], 17)
        ground_band(d, 1100, (150, 196, 105), (165, 208, 120))
        barn(d, 540, 1100, 0.7)
        fence(d, 1110, (250, 240, 225), 0, 300, 120); fence(d, 1110, (250, 240, 225), 780, W, 120)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- FARM FRIENDS fence strip (top device)
STX = [220, 395, 570, 745]
SY = 322

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    for px in (150, 930):
        d.rectangle([px - 14, SY - 96, px + 14, SY + 80], fill=(250, 245, 235))
        d.polygon([(px - 14, SY - 96), (px, SY - 112), (px + 14, SY - 96)], fill=(250, 245, 235))
    d.rounded_rectangle([110, SY - 66, 970, SY + 70], 22, fill=(200, 64, 56))
    d.rounded_rectangle([124, SY - 52, 956, SY + 56], 16, fill=(226, 92, 78))
    dts = [done_t(th) for th in THEMES]
    n = 4 if all_lit else sum(t >= x for x in dts)
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; got = k < n
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 46 * (1 + 0.15 * pul)
        hot = (k == cur and not got)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=(255, 250, 238) if got or hot else (240, 180, 170),
                  outline=YEL if hot else WHITE, width=6 if hot else 5)
        if got:
            ic = head_icon(THEMES[k], int(78 * (1 + 0.15 * pul)))
            img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2 + 2)))
            d = ImageDraw.Draw(img)
        else:
            outlined(d, (x, SY + 2), "?", font(int(56 * (1 + 0.12 * math.sin(t * 8))) if hot else 52, True),
                     YEL if hot else WHITE, stroke=DEEP, sw=6, anchor="mm")
    np_ = int(80 * (1 + 0.25 * (pulse(t, dts, 0.4) if not all_lit else 0)))
    outlined(d, (872, SY - 12), f"{n}/4", font(min(np_, 96) - 6, True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (872, SY + 40), "FRIENDS", font(24, True), WHITE, stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(104 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TANS[th] if t >= reveal_t(th) else "Who is hiding? Can you guess?"
    outlined(d, (540, 190), sub, fit_font(d, sub, 54, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
PIGC, DUCKC, ROOC, DONC = (255, 130, 170), (255, 180, 30), (255, 110, 70), (160, 150, 210)
COLW = {"oink": PIGC, "curly": PIGC, "tail": PIGC, "pinky": PIGC, "snout": PIGC, "piggy": PIGC, "out": YEL,
        "who": YEL, "be": YEL, "someone's": YEL, "hiding": YEL, "see": YEL,
        "quack": DUCKC, "hear": ICE, "sound": ICE, "splishing": BLUE, "splashing": BLUE, "around": BLUE,
        "orange": ORANGE, "feet": ORANGE, "feathers": DUCKC, "duck": DUCKC, "hello": PINK, "you": PINK,
        "cock-a-doodle-doo": ROOC, "who's": YEL, "there": YEL, "singing": PINK, "loud": PINK, "air": ICE,
        "red": RED, "comb": RED, "bright": YEL, "rooster": ROOC, "morning": ORANGE, "light": YEL,
        "hee-haw": DONC, "noise": DONC, "loudest": DONC, "song": PINK, "girls": PINK, "boys": PIPC,
        "long": DONC, "ears": DONC, "wiggle": DONC, "donkey": DONC, "know": YEL,
        "farm": GREEN, "friends": PINK, "wave": PIPC, "goodbye": PIPC, "pip": PIPC, "sounds": GREEN}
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
PG = 1205
PX = 790
PIPX = 220

def hop_arc(t, times, dur=0.38, h=60):
    v = 0.0
    for st in times:
        if st - 0.08 <= t < st - 0.08 + dur: v = max(v, h * math.sin(math.pi * (t - st + 0.08) / dur))
    return v

def beat_hops(t, t0, t1, h=34):
    if not (t0 <= t < t1): return 0.0
    _, ph = beat_info(t)
    return h * abs(math.sin(math.pi * ph))

def shake_amt(t, times, dur=0.45):
    return pulse(t, times, dur)

def name_badge(img, t, th):
    rt = reveal_t(th)
    if not (rt <= t < verse_e(th)): return
    p = min(1.1, pop_in(t, rt, 0.4))
    d = ImageDraw.Draw(img)
    txt = ANIMAL_NAME[th]
    f = font(max(10, int(96 * p)), True)
    tw = d.textlength(txt, font=f)
    x, y = 540, 520
    if p > 0.2:
        d.rounded_rectangle([x - tw / 2 - 40, y - 62 * p, x + tw / 2 + 40, y + 62 * p], int(50 * p), fill=WHITE, outline=TCOL[th], width=8)
        outlined(d, (x, y + 4), txt, f, TCOL[th], stroke=DEEP, sw=9, anchor="mm")

def who_is_it(img, t, th, x, y):
    t0, t1 = line_e(th, 2) - 0.1, reveal_t(th)
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img)
    p = min(1, pop_in(t, t0, 0.3))
    outlined(d, (540, 540), "WHO IS IT?", font(int(92 * p) + 4, True), YEL, stroke=DEEP, sw=10, anchor="mm")
    outlined(d, (x, y - 40 * abs(math.sin(t * 6))), "?", font(int(130 * p) + 4, True), WHITE, stroke=DEEP, sw=10, anchor="mm")

def pip_listen(img, t, th, x=PIPX, extra_joy=False, s=0.92):
    rt = reveal_t(th)
    st = sound_times(th)
    flip, lean = None, 0
    if st[0] - 0.3 <= t < line_e(th, 1) + 0.3:
        flip = 150 if int(t / (2 * E)) % 2 == 0 else 120
        lean = 10 * window_amt(t, st[0] - 0.3, line_e(th, 1), 0.3)
    elif clue_t(th) - 0.1 <= t < rt:
        flip, lean = 60, 8
    elif t >= rt:
        flip = 120 if int(t / (2 * E)) % 2 == 0 else 150
    lift = hop_arc(t, [rt], 0.5, 70) + (beat_hops(t, rt + 0.5, verse_e(th), 26))
    draw_pip(img, t, x, PG, s, flip_override=flip, lean=lean, joy=t >= rt or extra_joy, lift=lift)
    if st[0] - 0.2 <= t < line_e(th, 1) + 0.4:
        d = ImageDraw.Draw(img)
        for k in range(3):
            q = ((t * 1.5 + k / 3) % 1)
            outlined(d, (x + 150 + 42 * k, 800 - 90 * q), "?", font(int(50 + 22 * q), True), TCOL[th], stroke=WHITE, sw=5, anchor="mm")

def common_fx(img, t, th, bx, by):
    st = sound_times(th)
    for k, s0 in enumerate(st):
        sound_bubble(img, t, s0, BUBBLE[th], bx + [-90, 90, -40][k % 3], by - [0, 60, 20][k % 3], TCOL[th], 0.7 if len(st) > 1 else 1.3, 74, (0, 1))
    ct = animal_call_t(th)
    sound_bubble(img, t, ct, BUBBLE[th], bx, by - 30, TCOL[th], 0.9, 80)
    notes_up(img, t, ct, bx, by + 60, 1.2, 4, 3, TCOL[th])
    burst(img, t, clue_t(th) - 0.05, "CLUE!", 540, 520, YEL, 0.8, 86)
    rt = reveal_t(th)
    confetti(img, t, rt, 1.8, 30, 3 + THEMES.index(th), 440)
    twinkles(img, t, rt, (PX - 260, 640, PX + 200, 1100), 10, 1.4, 5)
    name_badge(img, t, th)
    draw_label(img, t, th)

def scene_pig(img, t):
    th = "pig"
    st = sound_times(th); rt = reveal_t(th); ct = clue_t(th)
    hiding = wt1(th, 1, "hiding")
    sh = shake_amt(t, st + [hiding, animal_call_t(th)])
    dx = 10 * sh * math.sin(t * 50)
    d = ImageDraw.Draw(img)
    top = PG - 210
    # pig: hidden behind the bales, then jumps up on top
    if t < rt - 0.05:
        draw_animal(img, t, th, PX, PG + 80, 0.8, clip=PG + 2)
    q = smooth(prog(t, rt - 0.05, 0.45))
    if t >= ct - 0.1 and t < rt + 0.2:
        curly_tail(d, PX + 155 + dx, PG - 70, 1.8 * min(1, pop_in(t, ct - 0.1, 0.35)), t * 6)
    hay_bales(d, PX, PG, 1.0, dx)
    ring_hl(img, t, ct, line_e(th, 2) + 0.2, PX + 205, PG - 80, 90, PIGC)
    if t >= rt - 0.05:
        y0, y1 = PG + 40, top + 6
        yb = y0 + (y1 - y0) * q - 160 * math.sin(math.pi * q)
        hop = beat_hops(t, rt + 0.6, verse_e(th), 26)
        draw_animal(img, t, th, PX, yb - hop, 0.8, mouth=pulse(t, [rt + 0.35, rt + 0.6], 0.25) > 0.2, joy=True,
                    clip=None if q > 0.45 else top + 10, shad=False)
    who_is_it(img, t, th, PX, top - 110)
    pip_listen(img, t, th)
    common_fx(img, t, th, PX, top - 140)

def scene_duck(img, t):
    th = "duck"
    st = sound_times(th); rt = reveal_t(th); ct = clue_t(th)
    spl = word_times(th, 1, "splishing") + word_times(th, 1, "splashing")
    sh = shake_amt(t, st + spl + [animal_call_t(th)])
    d = ImageDraw.Draw(img)
    q = smooth(prog(t, rt - 0.05, 0.6))
    if t >= rt - 0.05:
        x = PX + (530 - PX) * q
        hop = hop_arc(t, [rt + 0.1, rt + 0.35], 0.25, 30) + beat_hops(t, rt + 0.7, verse_e(th), 24)
        wing = 1 if (t < rt + 0.7 or int(t / E) % 2 == 0) else 0
        draw_animal(img, t, th, x, PG - hop, 0.85, mouth=pulse(t, [rt + 0.35, rt + 0.6], 0.25) > 0.2, joy=True, extra=wing)
    reeds(d, PX, PG + 10, 1.0, t, sh)
    if ct - 0.1 <= t < rt - 0.05:
        duck_feet(d, PX - 20, PG + 44, 1.3, t * 9)
    for k, s0 in enumerate(spl):
        drops(img, t, s0, PX + [-60, 70][k % 2], PG - 230, 0.7, 10, 5 + k)
    ring_hl(img, t, ct, line_e(th, 2) + 0.2, PX - 20, PG + 20, 85, DUCKC)
    who_is_it(img, t, th, PX, PG - 380)
    pip_listen(img, t, th)
    common_fx(img, t, th, PX, PG - 400)

ROO_SKY = None
def scene_rooster(img, t):
    th = "rooster"
    st = sound_times(th); rt = reveal_t(th); ct = clue_t(th)
    sh = shake_amt(t, st + [animal_call_t(th)], 0.8)
    dx = 6 * sh * math.sin(t * 45)
    d = ImageDraw.Draw(img)
    peak = PG - 330
    hidden_b = PG - 30
    if t < rt - 0.05:
        rise = 70 * smooth(prog(t, ct - 0.1, 0.4)) * (1 if t < rt else 0)
        bob = 6 * math.sin(t * 8) if rise > 0 else 0
        draw_animal(img, t, th, PX, hidden_b - rise + bob, 0.78, shad=False)
    coop(d, PX, PG, 1.0, dx)
    ring_hl(img, t, ct, line_e(th, 2) + 0.2, PX, peak - 50, 70, RED)
    if t >= rt - 0.05:
        q = smooth(prog(t, rt - 0.05, 0.45))
        y0, y1 = hidden_b - 70, peak + 16
        yb = y0 + (y1 - y0) * q - 120 * math.sin(math.pi * q)
        hop = beat_hops(t, rt + 0.9, verse_e(th), 22)
        crow = window_amt(t, rt + 0.3, rt + 1.0, 0.1) > 0.3
        draw_animal(img, t, th, PX, yb - hop, 0.78, mouth=crow, joy=True, extra=1 if crow or int(t / E) % 2 == 0 else 0, shad=False)
        notes_up(img, t, rt + 0.35, PX, peak - 260, 1.4, 6, 8, ROOC)
        # Chick runs in to cheer
        cq = smooth(prog(t, rt + 0.2, 0.6))
        draw_chick(img, t, 1000 + (560 - 1000) * cq, PG, 0.6, int(t / E) % 2 == 0, hop_arc(t, [rt + 0.9, rt + 1.4], 0.35, 40))
    who_is_it(img, t, th, PX, peak - 120)
    pip_listen(img, t, th)
    common_fx(img, t, th, PX, peak - 150)

def scene_donkey(img, t):
    th = "donkey"
    st = sound_times(th); rt = reveal_t(th); ct = clue_t(th)
    loud = wt1(th, 1, "loudest")
    sh = shake_amt(t, st + [loud, animal_call_t(th)], 0.5)
    dx = 9 * sh * math.sin(t * 48)
    d = ImageDraw.Draw(img)
    S_ = 0.78
    for k, s0 in enumerate(st + [loud]):
        pass
    if t < rt - 0.05:
        rise = 150 * smooth(prog(t, ct - 0.1, 0.4))
        wig = int(round(3 * math.sin(t * 9))) if t >= ct - 0.1 else 0
        draw_animal(img, t, th, PX + dx * 0.5, PG + 110 - rise, S_, extra=wig, clip=PG + 4)
        haystack(d, PX, PG, 1.0, dx)
    else:
        q = smooth(prog(t, rt - 0.05, 0.6))
        x = PX + (500 - PX) * q
        b = PG + 20 + (0 - 20) * q - 50 * math.sin(math.pi * q)
        hop = beat_hops(t, rt + 0.8, verse_e(th), 22)
        bray = pulse(t, [rt + 0.35, rt + 0.95], 0.3) > 0.2
        draw_animal(img, t, th, x, b - hop, S_, mouth=bray, joy=True, extra=int(round(2 * math.sin(t * 7))),
                    clip=None if q > 0.35 else PG + 4)
        haystack(d, PX, PG, 1.0, 0)
    for k, s0 in enumerate(st + [loud]):
        straw_bits(img, t, s0, PX, PG - 300, 0.7, 10, 11 + k)
    ring_hl(img, t, ct, line_e(th, 2) + 0.2, PX, PG - 380, 105, DONC)
    who_is_it(img, t, th, PX, PG - 470)
    pip_listen(img, t, th, 210)
    common_fx(img, t, th, PX, PG - 500)

# ---------------------------------------------------------------- intro + outro
ICON_X = [300, 480, 660, 840]
BARN_DOOR = (660, 950, 880, 1150)
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 165), "WHO SAYS THAT?", fit_font(d, "WHO SAYS THAT?", int(132 * sc), 1000), (255, 200, 60), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 305), "FARM SOUNDS with PIP", fit_font(d, "FARM SOUNDS with PIP", int(104 * sc), 1000), WHITE, stroke=DEEP, sw=12, anchor="mm")
    outlined(d, (540, 425), "Guess the animal sound!", fit_font(d, "Guess the animal sound!", 62, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    o = smooth(prog(t, 0.05, 0.9))
    barn_doors(d, BARN_DOOR, o)
    # mystery "?" peeking from the dark barn doorway
    if o > 0.3:
        outlined(d, (770, 1060 - 10 * math.sin(t * 6)), "?", font(110, True), YEL, stroke=DEEP, sw=9, anchor="mm")
    for k, st in enumerate(TITLE_T):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 560
        r = 52 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 238), outline=TCOL[THEMES[k]], width=7)
        outlined(d, (x, y + 4), "?", font(max(10, int(66 * min(1.15, p))), True), TCOL[THEMES[k]], stroke=DEEP, sw=6, anchor="mm")
    draw_pip(img, t, 260, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3],
             lift=30 * pulse(t, [TITLE_T[0], TITLE_T[3]], 0.45))
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    fin = t >= oh["wave"]
    hb = lambda times: 40 * pulse(t, times, 0.4)
    fh = 22 * pulse(t, [oh["wave"], oh["goodbye"], oh["you"]], 0.45) if fin else 0
    draw_animal(img, t, "donkey", 900, PG - fh, 0.56, mouth=fin and int(t / E) % 2 == 0, joy=fin, extra=int(round(2 * math.sin(t * 6))))
    draw_animal(img, t, "rooster", 720, PG - hb([oh["cock"]]) - fh, 0.6, mouth=window_amt(t, oh["cock"], oh["cock"] + 0.7, 0.05) > 0.3, joy=fin or t >= oh["cock"], extra=1 if fin and int(t / E) % 2 == 0 else 0)
    draw_animal(img, t, "duck", 545, PG - hb([oh["quack"]]) - fh, 0.62, mouth=pulse(t, [oh["quack"]], 0.4) > 0.2, joy=fin or t >= oh["quack"], extra=1 if fin and int(t / E) % 2 == 1 else 0)
    draw_animal(img, t, "pig", 365, PG - hb([oh["oink"]]) - fh, 0.62, mouth=pulse(t, [oh["oink"]], 0.4) > 0.2, joy=fin or t >= oh["oink"])
    draw_pip(img, t, 150, PG, 0.8, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if fin else 120 if t >= oh["oink"] else None,
             joy=fin, lift=26 * pulse(t, [oh["farm"], oh["you"]], 0.45))
    sound_bubble(img, t, oh["oink"], "OINK!", 365, 860, PIGC, 0.6, 60)
    sound_bubble(img, t, oh["quack"], "QUACK!", 560, 820, DUCKC, 0.6, 60)
    sound_bubble(img, t, oh["cock"], "COCK-A-DOODLE-DOO!", 640, 780, ROOC, 1.0, 58)
    hearts_up(img, t, oh["wave"], 540, 820, 1.4, 6, 2)
    hearts_up(img, t, oh["you"], 260, 820, 1.4, 6, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "FARM FRIENDS!", fit_font(d, "FARM FRIENDS!", int(112 * (0.6 + 0.4 * q)), 1000), (255, 200, 60), stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"pig": scene_pig, "duck": scene_duck, "rooster": scene_rooster, "donkey": scene_donkey}
@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def sun_y(t):
    v0 = verse_t("rooster")
    return 1010 - 330 * smooth(prog(t, v0 + 0.2, (verse_e("rooster") - v0) * 0.8))

def scene_frame(theme, t):
    if theme == "rooster":
        img = bg_cached("rooster_sky").copy()
        sy = sun_y(t)
        glow(img, 300, sy, 210, (255, 240, 190), 130, 6)
        sun(ImageDraw.Draw(img), 300, sy, 80)
        img.alpha_composite(bg_cached("rooster"))
    else:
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
