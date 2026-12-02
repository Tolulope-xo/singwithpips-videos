"""Sing with Pip #35 — "Pip's Card for Granny!" — original holiday-card story-song.
Original rhyme, original tune (A major, 72 BPM, "music-box post office": Karplus-Strong harp arpeggios, pizzicato bass,
music-box tines, soft kick + finger snaps + shaker, a friendly "postman whistle" intro hook + bar-end whistle answers).
Verses I-iii-IV-V (A-C#m-D-E); intro D-E, outro D-E-A.
Format: STORY-SONG in four steps (no refrain): MAKE the card (craft table: red + green crayon stripes, a star, a tree, Pip
signs his name), WRAP it (fold, slide into the envelope, close the flap, flip it over, stick the stamp, write the address),
POST it (Pip walks down the road to the red postbox, Bunny the mail carrier collects the letters in her mailbag and hops
off zig-zag), DELIVER it (knock-knock at Granny's door, Granny opens the card, smiles, hugs Pip).
NEW device: a POSTMARK STRIP of four postage stamps at the top (card / envelope / postbox / house); a red postmark slams
onto each stamp when its step is done ("n/4"). NEW character: Granny Penguin (lavender, glasses, pink shawl, white curls).
Pip identical to video #1; Bunny + Chick as in earlier videos (Bunny gets a mail cap + mailbag).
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
if not os.path.exists(FONT_X):
    FONT_X = FONT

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
PAPER = (255, 252, 244)
ENV = (250, 232, 196)
ENV_D = (232, 205, 160)
BOXRED = (220, 45, 45)
THEMES = ["make", "wrap", "post", "granny"]
TNAME = {"make": "MAKE IT!", "wrap": "WRAP IT!", "post": "POST IT!", "granny": "DELIVER IT!"}
TSUB = {"make": "Draw and colour a card!", "wrap": "Envelope, stamp, address!",
        "post": "Into the postbox it goes!", "granny": "Special delivery for Granny!"}
TCOL = {"make": (255, 140, 120), "wrap": (110, 170, 255), "post": (255, 110, 110), "granny": (255, 150, 200)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["E5", "C#5", "E5", "A5", "G#5", "F#5", "E5"]
M2 = ["C#5", "E5", "G#5", "E5", "F#5", "E5", "C#5"]
M3 = ["D5", "F#5", "A5", "F#5", "E5", "D5", "F#5"]
M4 = ["E5", "G#5", "B5", "A5", "G#5", "F#5", "E5"]
MO1 = ["F#5", "A5", "F#5", "D5", "E5", "F#5", "A5"]
MO2 = ["G#5", "B5", "G#5", "E5", "F#5", "G#5", "A5"]

VERSES = [
    ("make", ["Pip will make a card to-day,", "Red and green, hoo-ray, hoo-ray!", "Draw a star and draw a tree,", "Sign it: Pip! That's me, that's me!"]),
    ("wrap", ["Fold it, slide it, tuck it in,", "Close the flap, a great big grin!", "Stick the stamp on, press it down,", "Write the ad-dress: Gran-ny's town!"]),
    ("post", ["Down the road and round the bend,", "To the post-box, off we send!", "Bun-ny brings her big mail-bag,", "Hop-ping off with zig and zag!"]),
    ("granny", ["Knock, knock, knock! Who's at the door?", "Here's the card you're wait-ing for!", "Gran-ny o-pens, smiles so wide,", "Love and hugs from Pip in-side!"]),
]
OUTRO = ["Make a card for some-one dear,", "Send them love and lots of cheer!"]
TITLE_WORDS = ["Pip's", "Card", "for", "Granny!"]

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

SCENES = [("intro", 0, 2), ("make", 2, 6), ("wrap", 6, 10), ("post", 10, 14), ("granny", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E * 1.2 for k in range(4)]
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
def nidx(th): return THEMES.index(th) + 1
def done_t(th): return min(line_e(th, 3) + 0.12, verse_e(th) - 0.3)
def done_times(): return [done_t(th) for th in THEMES]
def done_count(t): return sum(t >= s for s in done_times())

def outro_hits():
    return dict(make=wt1("outro", 0, "make"), card=wt1("outro", 0, "card"), dear=wt1("outro", 0, "dear"),
                send=wt1("outro", 1, "send"), love=wt1("outro", 1, "love"), cheer=wt1("outro", 1, "cheer"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = [(wt1("make", 0, "card"), "pop"), (wt1("make", 1, "red"), "scribble"), (wt1("make", 1, "green"), "scribble")]
    ev += [(st, "twinkle") for st in word_times("make", 1, "hooray")]
    ev += [(wt1("make", 2, "star"), "scribble"), (wt1("make", 2, "star") + 0.62, "ding"),
           (wt1("make", 2, "tree"), "scribble"), (wt1("make", 2, "tree") + 0.62, "ding"),
           (wt1("make", 3, "pip"), "scribble")] + [(st, "pop") for st in word_times("make", 3, "me")]
    ev += [(wt1("wrap", 0, "fold"), "paper"), (wt1("wrap", 0, "slide"), "swish"), (wt1("wrap", 0, "in"), "pat"),
           (wt1("wrap", 1, "flap"), "swish"), (wt1("wrap", 1, "flap") + 0.4, "pat"), (wt1("wrap", 1, "grin"), "twinkle"),
           (line_t("wrap", 2) - 0.35, "paper"), (wt1("wrap", 2, "stamp"), "swish"), (wt1("wrap", 2, "press"), "thunk"),
           (wt1("wrap", 3, "address"), "scribble"), (wt1("wrap", 3, "town"), "pop")]
    walk0, walk1 = verse_t("post") + 0.1, line_e("post", 0)
    k = 0
    while walk0 + k * E < walk1:
        ev.append((walk0 + k * E, "step")); k += 1
    ev += [(wt1("post", 0, "bend"), "boing"), (wt1("post", 1, "send"), "swish"), (wt1("post", 1, "send") + 0.42, "clunk"),
           (line_t("post", 2) - 0.1, "boing"), (wt1("post", 2, "mailbag"), "swish"), (wt1("post", 2, "mailbag") + 0.3, "swish"),
           (wt1("post", 3, "hopping"), "boing"), (wt1("post", 3, "zig"), "boing"), (wt1("post", 3, "zag"), "boing")]
    ev += [(st, "knock") for st in word_times("granny", 0, "knock")]
    ev += [(line_t("granny", 1) - 0.05, "creak"), (wt1("granny", 1, "card"), "swish"), (wt1("granny", 2, "opens"), "paper"),
           (wt1("granny", 2, "opens") + 0.1, "rise"), (wt1("granny", 2, "smiles"), "twinkle"), (wt1("granny", 3, "hugs"), "chime"),
           (wt1("granny", 3, "inside"), "twinkle")]
    for st in done_times(): ev.append((st, "postmark"))
    oh = outro_hits()
    ev += [(oh["card"], "pop"), (oh["dear"], "chime"), (oh["love"], "twinkle"), (oh["cheer"], "rise")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(35)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def harp(m, d=1.2, damp=0.998):
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.convolve(np.random.default_rng(m + 11).uniform(-1, 1, L), np.ones(3) / 3, "same")
        y = np.zeros(nn); idx = 0
        for i in range(nn):
            y[i] = buf[idx]
            nxt = (idx + 1) % L
            buf[idx] = damp * 0.5 * (buf[idx] + buf[nxt])
            idx = nxt
        t = T(d)
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def pizz(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
        return y * np.minimum(1, t / 0.004) * np.exp(-t * 6.5)
    @functools.lru_cache(None)
    def tine(m, d=0.9):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.28 * np.sin(2 * np.pi * f * 4.07 * t) * np.exp(-t * 11)
        return y * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def whistle(m, d, slide_from=None):
        t = T(d); f = midi_f(m)
        f0 = midi_f(slide_from) if slide_from else f
        fr = f + (f0 - f) * np.exp(-t * 22)
        fr = fr * (1 + 0.012 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t * 3))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.06 * np.sin(2 * ph)
        br = np.convolve(np.random.default_rng(m + 3).standard_normal(len(t)), np.ones(4) / 4, "same") * 0.04
        return (y + br) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 52 + 70 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 13)
    @functools.lru_cache(None)
    def snap():
        t = T(0.08); x = np.random.default_rng(13).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return (x * 0.8 + np.sin(2 * np.pi * 2100 * t) * 0.5) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def shaker():
        t = T(0.07); x = np.random.default_rng(17).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.minimum(1, t / 0.01) * np.exp(-t * 55)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def noise(d, smooth_n=1, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return np.convolve(x, np.ones(smooth_n) / smooth_n, "same") if smooth_n > 1 else x
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same") * 3
        return x * np.sin(np.pi * t / d) ** 2 * 0.35
    def scribble(d=0.6, seed=31):
        t = T(d); x = noise(d, 2, seed)
        x = x - np.convolve(x, np.ones(6) / 6, "same")
        return x * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t))) * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.05, 0, 1) * 0.8
    def paper(d=0.35):
        t = T(d); x = noise(d, 3, 41)
        crk = (np.random.default_rng(6).uniform(0, 1, len(t)) > 0.996).astype(float) * 2.5
        return (x * 0.6 + crk) * np.sin(np.pi * t / d)
    def thunk():
        t = T(0.22); return np.sin(2 * np.pi * 110 * t) * np.exp(-t * 22) + noise(0.22, 4, 2) * np.exp(-t * 40) * 0.5
    def pat():
        t = T(0.12); return np.sin(2 * np.pi * 180 * t) * np.exp(-t * 35) * 0.7 + noise(0.12, 6, 4) * np.exp(-t * 45) * 0.4
    def knock():
        t = T(0.18); fr = 260 + 80 * np.exp(-t * 60)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 32) + noise(0.18, 3, 8) * np.exp(-t * 80) * 0.6
    def creak(d=0.7):
        t = T(d); fr = 210 + 140 * t / d + 25 * np.sin(2 * np.pi * 7 * t)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sign(np.sin(ph)) * 0.3 + np.sin(ph)
        return y * np.sin(np.pi * t / d) * 0.25
    def clunk():
        t = T(0.4); return (np.sin(2 * np.pi * 150 * t) + 0.5 * np.sin(2 * np.pi * 377 * t) + 0.3 * np.sin(2 * np.pi * 611 * t)) * np.exp(-t * 14)
    def step():
        t = T(0.1); return np.sin(2 * np.pi * 420 * t) * np.exp(-t * 45) + noise(0.1, 3, 9) * np.exp(-t * 70) * 0.3

    CH = {"A": (57, 61, 64, 69), "C#m": (56, 61, 64, 68), "D": (57, 62, 66, 69), "E": (56, 59, 64, 68)}
    RT = {"A": 45, "C#m": 49, "D": 50, "E": 52}
    prog_ = ["D", "E"] + ["A", "C#m", "D", "E"] * 4 + ["D", "E", "A"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            add(pizz(rt, 0.6), t0, 0.36); add(pizz(rt + 7, 0.5), t0 + 4 * E, 0.3)
            add(pizz(rt + 12, 0.35), t0 + 7 * E, 0.16)
            arp = [cm[0], cm[1], cm[2], cm[3], cm[2] + 12, cm[3], cm[2], cm[1]]
            for k, m in enumerate(arp):
                add(harp(m + 12, 1.1), t0 + k * E, 0.07 if k % 2 == 0 else 0.055)
            for k in (3, 7):
                add(tine(cm[3] + 24, 0.8), t0 + k * E, 0.035); add(tine(cm[2] + 24, 0.8), t0 + k * E + E / 2, 0.028)
            if b >= 1:
                for k in (0, 4): add(kick(), t0 + k * E, 0.34)
                for k in (2, 6): add(snap(), t0 + k * E, 0.16)
                for k in range(8): add(shaker(), t0 + k * E + E / 2, 0.05 if k % 2 else 0.035)
            if role in (0, 1, 2) or b in (18, 19):
                ans = [(cm[3] + 12, 6, 0.5, None), (cm[2] + 12, 6.5, 0.5, None), (cm[3] + 14, 7, 0.9, cm[3] + 12)]
                for m, k, dd, sl in ans: add(whistle(m, dd * 2 * E, sl), t0 + k * E, 0.045)
            if role == 3:
                for j, m in enumerate((69, 73, 76, 81)): add(tine(m + 12, 0.7), t0 + 6 * E + j * E / 2, 0.04)
        else:
            for j, m in enumerate((45, 52, 57, 61, 64, 69, 73, 76, 81)): add(harp(m + 12, 2.0), t0 + j * 0.05, 0.07)
            add(pizz(45, 1.0), t0, 0.36); add(kick(), t0, 0.32)
            add(whistle(N["A5"], 1.3, N["G#5"]), t0 + 0.2, 0.06)
    hook = [("E5", 0, 1), ("A5", 1, 1), ("C#6", 2, 2), ("B5", 4, 1), ("A5", 5, 1), ("F#5", 6, 2),
            ("E5", 8, 1), ("G#5", 9, 1), ("B5", 10, 2), ("A5", 12, 1), ("G#5", 13, 1), ("E5", 14, 2)]
    for m, k, dd in hook:
        add(whistle(N[m], dd * E * 0.95, N[m] - 2 if dd == 2 else None), k * E, 0.075)
    for k in range(4):
        add(bell(N["A6"] + [0, 4, 7, 12][k], 0.6), TITLE_T[k], 0.06)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["A6"], 0.8), st, 0.09); add(bell(N["E7"], 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((69, 73, 76, 81)): add(bell(m + 12, 0.6), st + j * 0.06, 0.08)
        elif kind == "twinkle":
            for j in range(6): add(bell(N["A6"] + [0, 2, 4, 7, 9, 12][j], 0.5), st + j * 0.045, 0.05)
        elif kind == "scribble": add(scribble(0.6, int(st * 10) % 50), st, 0.09)
        elif kind == "ding": add(bell(N["E7"], 0.7), st, 0.07)
        elif kind == "paper": add(paper(), st, 0.12)
        elif kind == "swish": add(whoosh(0.35), st, 0.12)
        elif kind == "pat": add(pat(), st, 0.22)
        elif kind == "thunk": add(thunk(), st, 0.24)
        elif kind == "step": add(step(), st, 0.08)
        elif kind == "boing": add(boing(220, 0.4), st, 0.1)
        elif kind == "clunk": add(clunk(), st, 0.12)
        elif kind == "knock": add(knock(), st, 0.3)
        elif kind == "creak": add(creak(), st, 0.1)
        elif kind == "postmark":
            add(thunk(), st, 0.22)
            for j, m in enumerate((76, 81)): add(bell(m + 12, 0.6), st + 0.05 + j * 0.07, 0.06)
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

# ---------------------------------------------------------------- props (original simple designs)
def crayon(img, x, y, ang, col, s=1.0):
    """tip at (x, y); body goes away from the tip in direction ang (degrees)."""
    d = ImageDraw.Draw(img)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    w = 16 * s
    def P(u, v): return (x + ux * u + px * v, y + uy * u + py * v)
    d.polygon([P(0, 0), P(34 * s, -w), P(150 * s, -w), P(150 * s, w), P(34 * s, w)], fill=col)
    d.polygon([P(34 * s, -w), P(48 * s, -w), P(48 * s, w), P(34 * s, w)], fill=darker(col, 50))
    d.polygon([P(60 * s, -w), P(130 * s, -w), P(130 * s, w), P(60 * s, w)], fill=lighter(col, 70))
    d.polygon([P(0, 0), P(12 * s, -w * 0.35), P(12 * s, w * 0.35)], fill=darker(col, 30))

CARD_W, CARD_H = 380, 440
STAR_C = (-85, -60, 64)     # dx, dy, r (card coords, scale 1)
TREE_C = (88, -40)
def star_path(cx, cy, s, p):
    pts = star_pts(cx + STAR_C[0] * s, cy + STAR_C[1] * s, STAR_C[2] * s, 0.45)
    pts = pts + [pts[0]]
    k = p * 10; i = min(9, int(k)); f = k - i
    return pts[: i + 1] + [(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)]

def tree_tiers(cx, cy, s):
    tx, ty = cx + TREE_C[0] * s, cy + TREE_C[1] * s
    out = []
    for k, (w, top, bot) in enumerate(((120, 10, 90), (95, -45, 30), (70, -100, -25))):
        out.append([(tx - w / 2 * s * 1.3, ty + bot * s), (tx + w / 2 * s * 1.3, ty + bot * s), (tx, ty + top * s - 30 * s)])
    return out

def draw_card(img, cx, cy, s, st):
    """st: red, green, star, tree (0..1), name (0..3 letters), heart (0..1), inside (bool)."""
    d = ImageDraw.Draw(img)
    w, h = CARD_W * s, CARD_H * s
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle([x0 + 8 * s, y0 + 10 * s, x1 + 8 * s, y1 + 10 * s], max(2, int(18 * s)), fill=(0, 0, 0, 40) if img.mode == "RGBA" else (200, 200, 200))
    d.rounded_rectangle([x0, y0, x1, y1], max(2, int(18 * s)), fill=PAPER, outline=(205, 190, 175), width=max(1, int(4 * s)))
    if st.get("inside"):
        d.rectangle([x0 + 18 * s, y0 + 18 * s, x1 - 18 * s, y0 + 40 * s], fill=RED)
        d.rectangle([x0 + 18 * s, y1 - 40 * s, x1 - 18 * s, y1 - 18 * s], fill=GREEN)
        f = font(max(8, int(62 * s)), True)
        d.text((cx, cy - 80 * s), "Love &", font=f, fill=RED, anchor="mm")
        d.text((cx, cy - 5 * s), "hugs!", font=f, fill=RED, anchor="mm")
        d.text((cx, cy + 85 * s), "from Pip", font=font(max(8, int(50 * s)), True), fill=BLUE, anchor="mm")
        heart(d, cx, cy + 150 * s, 24 * s, PINK)
        return
    r, g = st.get("red", 0), st.get("green", 0)
    if r > 0: d.rectangle([x0 + 18 * s, y0 + 18 * s, x0 + 18 * s + (w - 36 * s) * r, y0 + 52 * s], fill=RED)
    if g > 0: d.rectangle([x0 + 18 * s, y1 - 52 * s, x0 + 18 * s + (w - 36 * s) * g, y1 - 18 * s], fill=GREEN)
    sp = st.get("star", 0)
    if sp >= 1:
        d.polygon(star_pts(cx + STAR_C[0] * s, cy + STAR_C[1] * s, STAR_C[2] * s, 0.45), fill=YEL, outline=GOLD)
        d.line(star_path(cx, cy, s, 1.0), fill=GOLD, width=max(1, int(7 * s)), joint="curve")
    elif sp > 0:
        d.line(star_path(cx, cy, s, sp), fill=GOLD, width=max(1, int(8 * s)), joint="curve")
    tp = st.get("tree", 0)
    if tp > 0:
        tx, ty = cx + TREE_C[0] * s, cy + TREE_C[1] * s
        d.rectangle([tx - 12 * s, ty + 85 * s, tx + 12 * s, ty + 120 * s], fill=(150, 100, 60))
        tiers = tree_tiers(cx, cy, s)
        for k, tri in enumerate(tiers):
            q = max(0, min(1, tp * 3 - k))
            if q <= 0: continue
            if q < 1:
                bx = (tri[0][0] + tri[1][0]) / 2; by = tri[0][1]
                tri = [(bx + (px - bx) * q, by + (py - by) * q) for px, py in tri]
            d.polygon(tri, fill=(45, 150, 80))
        if tp >= 1:
            for k, (dx, dy, c) in enumerate(((-30, 50, RED), (28, 30, YEL), (-15, -5, BLUE), (18, -45, PINK), (0, 75, YEL))):
                d.ellipse([tx + (dx - 8) * s, ty + (dy - 8) * s, tx + (dx + 8) * s, ty + (dy + 8) * s], fill=c)
    n = int(st.get("name", 0))
    if n > 0:
        f = font(max(8, int(84 * s)), True)
        full = "Pip"
        tw = d.textlength(full, font=f)
        d.text((cx - tw / 2 - 20 * s, cy + 112 * s), full[:n], font=f, fill=BLUE, anchor="lm")
    hp = st.get("heart", 0)
    if hp > 0:
        heart(d, cx + 95 * s, cy + 108 * s, 26 * s * ease_back(hp), PINK)

def name_tip(cx, cy, s, p):
    f = font(max(8, int(84 * s)), True)
    tw = ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength("Pip", font=f)
    return cx - tw / 2 - 20 * s + tw * p, cy + 130 * s

ENV_W, ENV_H = 420, 280
LAY_W, LAY_H = 560, 1040
def env_layer(flap=0.0, card=None, front=False, stamp=None, addr=0.0, house=0.0, seal=0.0):
    """envelope centred at (LAY_W/2, LAY_H/2) of an RGBA layer (scale 1).
    card = (dy, sy): card drawn with its centre dy above the envelope centre, vertical scale sy (folding)."""
    lay = Image.new("RGBA", (LAY_W, LAY_H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = LAY_W / 2, LAY_H / 2
    x0, y0, x1, y1 = cx - ENV_W / 2, cy - ENV_H / 2, cx + ENV_W / 2, cy + ENV_H / 2
    if front:
        d.rounded_rectangle([x0, y0, x1, y1], 10, fill=ENV, outline=ENV_D, width=4)
        if stamp is not None:
            sx, sy, ssc = stamp
            postage(d, sx, sy, ssc)
        if addr > 0:
            f = font(40, True)
            txt = "To: Granny"
            tw = d.textlength(txt, font=f)
            m = Image.new("L", lay.size, 0)
            ImageDraw.Draw(m).rectangle([x0 + 60, cy - 40, x0 + 60 + (tw + 10) * min(1, addr * 1.6), cy + 20], fill=255)
            tl = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            ImageDraw.Draw(tl).text((x0 + 60, cy - 10), txt, font=f, fill=(60, 70, 150), anchor="lm")
            lay.paste(tl, (0, 0), Image.composite(tl, Image.new("RGBA", lay.size, (0, 0, 0, 0)), m).split()[3])
            q = max(0, min(1, addr * 1.6 - 0.6))
            for k in range(2):
                yy = cy + 45 + k * 42
                pts = [(x0 + 60 + j * 8, yy + 6 * math.sin(j * 0.9)) for j in range(int(32 * q) + 1)]
                if len(pts) > 1: d.line(pts, fill=(90, 100, 170), width=5)
        if house > 0:
            hs = 0.9 * ease_back(house); hx, hy = x1 - 85, y1 - 70
            d.rectangle([hx - 34 * hs, hy - 22 * hs, hx + 34 * hs, hy + 30 * hs], fill=(255, 200, 120), outline=(160, 90, 60), width=3)
            d.polygon([(hx - 46 * hs, hy - 20 * hs), (hx + 46 * hs, hy - 20 * hs), (hx, hy - 60 * hs)], fill=RED)
            d.rectangle([hx - 9 * hs, hy + 2 * hs, hx + 9 * hs, hy + 30 * hs], fill=(150, 90, 60))
        return lay
    # back view: open flap behind, card, pockets in front, closed flap on top
    apex = y0 - ENV_H * 0.62 + ENV_H * 1.2 * flap
    if apex < y0:
        d.polygon([(x0, y0), (x1, y0), (cx, apex)], fill=lighter(ENV, 3), outline=ENV_D)
    d.rectangle([x0, y0, x1, y1], fill=(225, 200, 160))
    if card is not None:
        dy, sy = card
        cs = 0.72
        cl = Image.new("RGBA", (int(CARD_W * cs) + 30, int(CARD_H * cs) + 30), (0, 0, 0, 0))
        draw_card(cl, cl.width / 2 - 6, cl.height / 2 - 6, cs, FULL_CARD)
        hh = max(1, int(cl.height * sy))
        cl = cl.resize((cl.width, hh), Image.LANCZOS)
        lay.alpha_composite(cl, (int(cx - cl.width / 2), int(cy - dy + CARD_H * cs / 2 - hh)))
        d = ImageDraw.Draw(lay)
    d.polygon([(x0, y0), (cx, cy + 20), (x0, y1)], fill=ENV, outline=ENV_D)
    d.polygon([(x1, y0), (cx, cy + 20), (x1, y1)], fill=ENV, outline=ENV_D)
    d.polygon([(x0, y1), (cx, cy - 5), (x1, y1)], fill=lighter(ENV, 4), outline=ENV_D)
    if apex >= y0:
        d.polygon([(x0, y0), (x1, y0), (cx, apex)], fill=ENV_D, outline=darker(ENV_D, 25))
    if seal > 0:
        heart(d, cx, apex - 6, 30 * ease_back(seal), RED)
    return lay

STAMP_POS = (LAY_W / 2 + ENV_W / 2 - 55, LAY_H / 2 - ENV_H / 2 + 60, 1.0)
FULL_CARD = dict(red=1, green=1, star=1, tree=1, name=3, heart=1)

def paste_env(img, cx, cy, s, sx=1.0, rot=0.0, **kw):
    lay = env_layer(**kw)
    w, h = max(1, int(LAY_W * s * sx)), max(1, int(LAY_H * s))
    lay = lay.resize((w, h), Image.LANCZOS)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    comp(img, lay, cx - w / 2, cy - h / 2)

def postage(d, x, y, s=1.0, col=(120, 190, 255)):
    w, h = 64 * s, 78 * s
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=WHITE)
    r = 5 * s
    for k in range(7):
        for (px, py) in ((x - w / 2 + k * w / 6, y - h / 2), (x - w / 2 + k * w / 6, y + h / 2)):
            d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)
    for k in range(8):
        for (px, py) in ((x - w / 2, y - h / 2 + k * h / 7), (x + w / 2, y - h / 2 + k * h / 7)):
            d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)
    d.rectangle([x - w / 2 + 8 * s, y - h / 2 + 8 * s, x + w / 2 - 8 * s, y + h / 2 - 8 * s], fill=col)
    heart(d, x, y - 4 * s, 15 * s, RED)

def postbox(img, x, base, s=1.0, wig=0.0, door=0.0):
    lay = Image.new("RGBA", (int(300 * s), int(440 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx = lay.width / 2
    def R(*v): return [q * s for q in v]
    d.rectangle(R(40, 400, 260, 440), fill=(60, 60, 70))
    d.rounded_rectangle(R(60, 90, 240, 410), int(20 * s), fill=BOXRED)
    d.ellipse(R(55, 20, 245, 160), fill=BOXRED)
    d.rectangle(R(48, 82, 252, 110), fill=darker(BOXRED, 40))
    d.ellipse(R(130, 4, 170, 34), fill=darker(BOXRED, 20))
    d.rounded_rectangle(R(95, 140, 205, 162), int(8 * s), fill=(40, 30, 40))
    d.rounded_rectangle(R(100, 195, 200, 245), int(8 * s), fill=WHITE)
    d.text((cx, 220 * s), "POST", font=font(max(8, int(36 * s)), True), fill=BOXRED, anchor="mm")
    dw = 1 - 0.85 * door
    d.rounded_rectangle([(150 - 60 * dw) * s, 270 * s, (150 + 60 * dw) * s, 380 * s], int(10 * s), fill=darker(BOXRED, 25) if door < 0.5 else (60, 30, 30))
    heart(d, cx, 120 * s, 0.1, BOXRED)
    paste_rot(img, lay, x, base, 4 * math.sin(wig * 18) * max(0, 1 - wig) if wig > 0 else 0)

def mail_cap(img, x, ground, s, hop=0.0):
    d = ImageDraw.Draw(img)
    top = ground - 400 * s + 6 - hop
    box = (x - 72 * s, top + 92 * s, x + 72 * s, top + 168 * s)
    d.polygon(seg_poly(box, 180, 360), fill=(50, 90, 190))
    d.ellipse([x - 10 * s, top + 120 * s, x + 95 * s, top + 142 * s], fill=(35, 65, 150))
    d.ellipse([x - 12 * s, top + 98 * s, x + 12 * s, top + 118 * s], fill=YEL)

def mailbag(img, x, ground, s, hop=0.0, letters=0):
    d = ImageDraw.Draw(img)
    top = ground - 400 * s + 6 - hop
    d.line([(x - 62 * s, top + 228 * s), (x + 70 * s, top + 318 * s)], fill=(120, 75, 45), width=max(2, int(12 * s)))
    bx0, by0, bx1, by1 = x + 20 * s, top + 290 * s, x + 135 * s, top + 385 * s
    for k in range(min(letters, 3)):
        lx = bx0 + (22 + k * 30) * s
        d.rectangle([lx, by0 - 30 * s, lx + 40 * s, by0 + 10 * s], fill=[WHITE, ENV, (200, 230, 255)][k], outline=(170, 150, 120))
    d.rounded_rectangle([bx0, by0, bx1, by1], int(16 * s), fill=(175, 115, 65))
    d.polygon([(bx0, by0), (bx1, by0), (bx1 - 8 * s, by0 + 40 * s), (bx0 + 8 * s, by0 + 40 * s)], fill=(150, 95, 50))
    d.ellipse([(bx0 + bx1) / 2 - 9 * s, by0 + 28 * s, (bx0 + bx1) / 2 + 9 * s, by0 + 46 * s], fill=YEL)

# ---------------------------------------------------------------- Granny Penguin (NEW original character)
GRAN, GRAN_B, SHAWL = (125, 115, 175), (250, 244, 232), (255, 140, 175)
@functools.lru_cache(None)
def granny_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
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
            poly(d, s, pts, fill=GRAN)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GRAN)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GRAN_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GRAN_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GRAN_B)
        for dx, dy, r in ((-34, 52, 24), (0, 38, 28), (34, 52, 24)):
            ell(d, s, (cx + dx - r, dy - r, cx + dx + r, dy + r), fill=(245, 245, 252))
        # shawl
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 60, 290), (cx, 335), (cx - 60, 290)], fill=SHAWL)
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 110, 232), (cx - 110, 232)], fill=(235, 100, 145))
        for j in range(9):
            x = cx - 56 + j * 14
            line(d, s, [(x, 300 + 30 * (1 - abs(j - 4) / 4)), (x, 318 + 30 * (1 - abs(j - 4) / 4))], (235, 100, 145), 4)
        ell(d, s, (cx - 14, 222, cx + 14, 250), fill=YEL)
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 18) * s, 122 * s, (ex + 18) * s, 150 * s], 200, 340, fill=NAVY, width=6 * s)
            else:
                ell(d, s, (ex - 18, 110, ex + 18, 152), fill=NAVY)
                ell(d, s, (ex - 3, 116, ex + 9, 128), fill="white")
            d.ellipse([(ex - 32) * s, 100 * s, (ex + 32) * s, 162 * s], outline=(200, 150, 40), width=5 * s)
        line(d, s, [(cx - 8, 128), (cx + 8, 128)], (200, 150, 40), 5)
        ell(d, s, (cx - 82, 165, cx - 52, 183), fill=(255, 160, 180))
        ell(d, s, (cx + 52, 165, cx + 82, 183), fill=(255, 160, 180))
        poly(d, s, [(cx - 22, 162), (cx + 22, 162), (cx, 188)], fill=ORANGE)
        if smile:
            d.arc([(cx - 30) * s, 172 * s, (cx + 30) * s, 206 * s], 20, 160, fill=(170, 40, 60), width=6 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_granny(img, t, cx, ground, scale=0.9, joy=False, smile=False, arms=0, lean=0, lift=0, bob_amp=10):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    blink = ((t + 1.3) % 4.1) < 0.12
    shadow(img, cx, ground, 250 * scale)
    paste_rot(img, granny_img(joy, blink, smile, arms), cx, ground + 8 + bob - lift, math.sin(math.pi * beat) * 3 + lean, scale)

def house_icon(d, x, y, s, wall=(255, 205, 130), roof=RED):
    d.rectangle([x - 40 * s, y - 20 * s, x + 40 * s, y + 40 * s], fill=wall)
    d.polygon([(x - 54 * s, y - 18 * s), (x + 54 * s, y - 18 * s), (x, y - 66 * s)], fill=roof)
    d.rectangle([x - 11 * s, y + 6 * s, x + 11 * s, y + 40 * s], fill=(150, 90, 60))
    d.rectangle([x + 18 * s, y - 6 * s, x + 32 * s, y + 8 * s], fill=(130, 200, 255))

def mini_icon(img, kind, x, y, s=1.0):
    d = ImageDraw.Draw(img)
    if kind == "card":
        d.rounded_rectangle([x - 30 * s, y - 36 * s, x + 30 * s, y + 36 * s], int(6 * s), fill=PAPER, outline=(190, 175, 160), width=2)
        d.rectangle([x - 24 * s, y - 30 * s, x + 24 * s, y - 22 * s], fill=RED)
        d.rectangle([x - 24 * s, y + 22 * s, x + 24 * s, y + 30 * s], fill=GREEN)
        d.polygon(star_pts(x - 8 * s, y - 2 * s, 13 * s), fill=YEL)
        d.polygon([(x + 6 * s, y + 16 * s), (x + 26 * s, y + 16 * s), (x + 16 * s, y - 14 * s)], fill=(45, 150, 80))
    elif kind == "env":
        d.rectangle([x - 40 * s, y - 26 * s, x + 40 * s, y + 26 * s], fill=ENV, outline=ENV_D, width=2)
        d.polygon([(x - 40 * s, y - 26 * s), (x + 40 * s, y - 26 * s), (x, y + 6 * s)], fill=ENV_D)
        heart(d, x, y + 2 * s, 8 * s, RED)
    elif kind == "box":
        d.rounded_rectangle([x - 22 * s, y - 20 * s, x + 22 * s, y + 40 * s], int(5 * s), fill=BOXRED)
        d.ellipse([x - 23 * s, y - 40 * s, x + 23 * s, y - 2 * s], fill=BOXRED)
        d.rectangle([x - 14 * s, y - 14 * s, x + 14 * s, y - 9 * s], fill=(40, 30, 40))
    elif kind == "house":
        house_icon(d, x, y + 8 * s, 0.62 * s)

# ---------------------------------------------------------------- backgrounds
def ground(d, y, col):
    d.rectangle([0, y, W, H], fill=col)

def wood_floor(d, y, col=(205, 150, 100)):
    d.rectangle([0, y, W, H], fill=col)
    for yy in range(y + 40, H, 60): d.line([0, yy, W, yy], fill=darker(col, 25), width=4)

def day_window(bg, box, frame=WHITE, seed=1):
    x0, y0, x1, y1 = box
    sky = vgrad((120, 190, 255), (200, 232, 255), x1 - x0, y1 - y0).convert("RGBA")
    sd = ImageDraw.Draw(sky)
    cloud(sd, (x1 - x0) * 0.35, (y1 - y0) * 0.35, 0.7)
    sd.ellipse([(x1 - x0) * 0.72 - 32, (y1 - y0) * 0.22 - 32, (x1 - x0) * 0.72 + 32, (y1 - y0) * 0.22 + 32], fill=(255, 225, 90))
    sd.ellipse([-80, (y1 - y0) * 0.78, (x1 - x0) + 80, (y1 - y0) * 1.5], fill=(120, 200, 120))
    bg.alpha_composite(sky, (x0, y0))
    d = ImageDraw.Draw(bg)
    d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], outline=frame, width=18)
    d.rectangle([(x0 + x1) / 2 - 5, y0, (x0 + x1) / 2 + 5, y1], fill=frame)
    d.rectangle([x0, (y0 + y1) / 2 - 5, x1, (y0 + y1) / 2 + 5], fill=frame)

def garland(d, y, sag=40, step=95):
    pts = [(x, y + sag * math.sin(math.pi * x / W)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(150, 120, 120), width=4)
    cols = (RED, YEL, GREEN, PIPC, PINK)
    for k, x in enumerate(range(40, W, step)):
        yy = y + sag * math.sin(math.pi * x / W) + 28
        if k % 2: d.polygon(star_pts(x, yy, 26), fill=cols[k % 5])
        else: heart(d, x, yy - 6, 22, cols[k % 5])

def house_row(d, y_base, seed=3):
    rng = random.Random(seed)
    x = -30
    cols = [(255, 200, 150), (180, 215, 255), (255, 235, 160), (200, 235, 190), (255, 190, 200)]
    k = 0
    while x < W:
        w = rng.uniform(170, 230); h = rng.uniform(170, 260)
        c = cols[k % len(cols)]; k += 1
        d.rectangle([x, y_base - h, x + w, y_base], fill=c)
        d.polygon([(x - 12, y_base - h), (x + w + 12, y_base - h), (x + w / 2, y_base - h - 90)], fill=[(190, 80, 70), (110, 90, 140), (90, 120, 160)][k % 3])
        for j in range(2):
            wx = x + w * (0.22 + 0.42 * j)
            d.rectangle([wx, y_base - h + 50, wx + 46, y_base - h + 105], fill=(255, 240, 190), outline=WHITE, width=5)
        d.rectangle([x + w * 0.4, y_base - 85, x + w * 0.6, y_base], fill=darker(c, 70))
        x += w + rng.uniform(8, 30)

@functools.lru_cache(None)
def background(theme):
    if theme == "intro":
        bg = vgrad((255, 185, 205), (255, 232, 205)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for k in range(5): cloud(d, [120, 480, 860, 300, 980][k], [420, 520, 430, 640, 700][k], 0.8 + 0.1 * (k % 2), (255, 245, 248))
        d.ellipse([-260, 1050, 1340, 1320], fill=(150, 215, 140))
        ground(d, 1180, (130, 200, 125))
    elif theme == "make":
        bg = vgrad((255, 212, 188), (255, 228, 206)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(0, W, 120): d.rectangle([x, 380, x + 50, 1090], fill=(255, 222, 200))
        garland(d, 400)
        d.rounded_rectangle([70, 520, 450, 790], 14, fill=(205, 155, 100), outline=(160, 110, 65), width=10)
        for k, (x, y, c) in enumerate(((100, 548, (255, 255, 255)), (250, 560, (200, 230, 255)), (150, 660, (255, 240, 180)), (300, 670, (255, 210, 230)))):
            d.rectangle([x, y, x + 120, y + 95], fill=c)
            d.ellipse([x + 48, y - 8, x + 62, y + 6], fill=RED)
        d.ellipse([125, 570, 175, 620], fill=YEL)
        heart(d, 310, 600, 24, PINK)
        d.polygon([(190, 740), (240, 680), (290, 740)], fill=GREEN)
        d.ellipse([340, 690, 390, 740], outline=BLUE, width=6)
        wood_floor(d, 1100, (210, 160, 110))
        d.rectangle([430, 1060, W, 1096], fill=(190, 130, 80))
        d.rectangle([450, 1096, W, 1112], fill=(150, 100, 60))
        d.rectangle([470, 1112, 500, 1240], fill=(150, 100, 60)); d.rectangle([1010, 1112, 1040, 1240], fill=(150, 100, 60))
    elif theme == "wrap":
        bg = vgrad((200, 225, 252), (220, 236, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for y in range(420, 1080, 70):
            for x in range(((y - 420) // 70) % 2 * 45, W, 90): d.ellipse([x + 38, y + 30, x + 50, y + 42], fill=(180, 208, 245))
        day_window(bg, (100, 470, 400, 760))
        d = ImageDraw.Draw(bg)
        d.rectangle([600, 520, 1000, 540], fill=(150, 100, 65))
        for k, (c, hh) in enumerate(((RED, 90), (GREEN, 110), (BLUE, 80), (YEL, 100), (PINK, 95))):
            d.rectangle([630 + k * 52, 520 - hh, 672 + k * 52, 520], fill=c)
        d.ellipse([900, 445, 980, 520], fill=(120, 190, 120)); d.rectangle([915, 490, 965, 520], fill=(200, 120, 80))
        wood_floor(d, 1110, (195, 150, 110))
        d.rectangle([420, 1070, W, 1104], fill=(120, 85, 60))
        d.rectangle([440, 1104, W, 1118], fill=(95, 65, 45))
        d.rectangle([460, 1118, 490, 1240], fill=(95, 65, 45)); d.rectangle([1010, 1118, 1040, 1240], fill=(95, 65, 45))
    elif theme == "post":
        bg = vgrad((140, 200, 255), (215, 236, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 200, 470, 0.9); cloud(d, 760, 420, 0.75)
        d.ellipse([-200, 760, 700, 1060], fill=(150, 210, 140)); d.ellipse([400, 780, 1300, 1080], fill=(130, 200, 125))
        house_row(d, 1000)
        tree(d, 990, 1010, 0.7, (90, 175, 100))
        d.rectangle([0, 1000, W, 1230], fill=(225, 220, 210))
        for x in range(0, W, 140): d.line([x, 1000, x - 40, 1230], fill=(200, 195, 185), width=4)
        d.rectangle([0, 1228, W, 1246], fill=(180, 175, 170))
        d.rectangle([0, 1246, W, H], fill=(110, 115, 125))
        for x in range(0, W, 160): d.rectangle([x + 20, 1560, x + 110, 1576], fill=WHITE)
    elif theme == "granny":
        bg = vgrad((150, 205, 255), (210, 235, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        d.rectangle([0, 470, W, 1210], fill=(255, 236, 175))
        for y in range(500, 1210, 46): d.line([0, y, W, y], fill=(245, 222, 160), width=3)
        d.polygon([(-40, 480), (W + 40, 480), (W + 40, 420), (-40, 420)], fill=(170, 85, 70))
        d.rectangle([-40, 470, W + 40, 490], fill=(140, 65, 55))
        # doorway (interior glow) + frame
        d.rectangle([560, 700, 800, 1200], fill=(255, 205, 140))
        d.rectangle([560, 1060, 800, 1200], fill=(220, 150, 110))
        d.rectangle([540, 680, 820, 700], fill=WHITE); d.rectangle([540, 680, 560, 1200], fill=WHITE); d.rectangle([800, 680, 820, 1200], fill=WHITE)
        # window with flower box
        d.rectangle([860, 740, 1020, 920], fill=(170, 215, 255), outline=WHITE, width=14)
        d.line([940, 740, 940, 920], fill=WHITE, width=8)
        d.polygon([(866, 746), (905, 746), (880, 914), (866, 914)], fill=(255, 170, 190))
        d.polygon([(1014, 746), (975, 746), (1000, 914), (1014, 914)], fill=(255, 170, 190))
        d.rectangle([850, 920, 1030, 960], fill=(170, 110, 70))
        for k in range(5):
            x = 870 + k * 36
            d.ellipse([x - 14, 896, x + 14, 924], fill=[RED, YEL, PINK, (255, 255, 255), RED][k])
        # lantern left
        d.line([150, 490, 150, 560], fill=(70, 60, 60), width=5)
        d.rounded_rectangle([120, 560, 180, 640], 10, fill=(255, 225, 130), outline=(70, 60, 60), width=6)
        d.rectangle([500, 1195, 860, 1228], fill=(185, 185, 195))
        d.rectangle([0, 1210, W, H], fill=(140, 200, 120))
        for x in range(20, W, 120): d.ellipse([x, 1230, x + 80, 1260], fill=(200, 200, 205))
        for x in (40, 980):
            for dx, dy, r in ((0, 0, 60), (55, 15, 50), (-45, 20, 45)):
                d.ellipse([x + dx - r, 1170 + dy - r, x + dx + r, 1170 + dy + r], fill=(80, 165, 90))
    elif theme == "outro":
        bg = vgrad((235, 215, 255), (250, 235, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for y in range(420, 1100, 90):
            for x in range(((y - 420) // 90) % 2 * 60, W, 120):
                for j in range(4):
                    a = j * math.pi / 2
                    d.ellipse([x + 10 * math.cos(a) - 7, y + 10 * math.sin(a) - 7, x + 10 * math.cos(a) + 7, y + 10 * math.sin(a) + 7], fill=(225, 200, 250))
        garland(d, 405, 30)
        day_window(bg, (110, 560, 400, 860), seed=5)
        d = ImageDraw.Draw(bg)
        d.rectangle([675, 515, 865, 665], fill=(255, 250, 240), outline=(190, 140, 90), width=12)
        heart(d, 770, 585, 38, PINK)
        wood_floor(d, 1110, (200, 150, 110))
        d.ellipse([60, 1150, 1020, 1300], fill=(255, 175, 200)); d.ellipse([120, 1168, 960, 1282], fill=(255, 200, 220))
    return bg

# ---------------------------------------------------------------- label + postmark strip
STRIP_Y = 318
STRIP_X = [330, 460, 590, 720]
STRIP_KIND = ["card", "env", "box", "house"]

def draw_strip(img, t):
    d = ImageDraw.Draw(img)
    pan = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle([250, STRIP_Y - 66, 900, STRIP_Y + 66], 30, fill=(255, 255, 255, 120))
    img.alpha_composite(pan)
    d = ImageDraw.Draw(img)
    for k, (x, kind) in enumerate(zip(STRIP_X, STRIP_KIND)):
        dt = done_times()[k]
        w, h = 100, 112
        d.rectangle([x - w / 2, STRIP_Y - h / 2, x + w / 2, STRIP_Y + h / 2], fill=WHITE)
        r = 6
        for j in range(8):
            for (px, py) in ((x - w / 2 + j * w / 7, STRIP_Y - h / 2), (x - w / 2 + j * w / 7, STRIP_Y + h / 2)):
                d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)
        for j in range(9):
            for (px, py) in ((x - w / 2, STRIP_Y - h / 2 + j * h / 8), (x + w / 2, STRIP_Y - h / 2 + j * h / 8)):
                d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)
        d.rectangle([x - w / 2 + 9, STRIP_Y - h / 2 + 9, x + w / 2 - 9, STRIP_Y + h / 2 - 9], fill=(200, 230, 255) if t >= dt else (225, 228, 238))
        mini_icon(img, kind, x, STRIP_Y, 0.85)
        d = ImageDraw.Draw(img)
        if t >= dt:
            q = min(1, (t - dt) / 0.22)
            sc = 1.7 - 0.7 * q
            rr = 40 * sc
            pm = Image.new("RGBA", img.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(pm)
            a = int(215 * min(1, q * 1.5))
            pd.ellipse([x + 4 - rr, STRIP_Y + 6 - rr, x + 4 + rr, STRIP_Y + 6 + rr], outline=(220, 40, 60, a), width=max(2, int(6 * sc)))
            pd.text((x + 4, STRIP_Y + 6), "DONE", font=font(max(8, int(24 * sc)), True), fill=(220, 40, 60, a), anchor="mm")
            img.alpha_composite(pm)
            d = ImageDraw.Draw(img)
    n = done_count(t)
    outlined(d, (840, STRIP_Y), f"{n}/4", font(46, True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    n = nidx(th)
    if t >= done_t(th):
        q = ease_back(min(1, (t - done_t(th)) / 0.35)); txt, col, size = ["CARD DONE!", "READY TO GO!", "POSTED!", "DELIVERED!"][n - 1], YEL, 116
        sub = f"Step {n} of 4 · stamped!"
    else:
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); txt, col, size = TNAME[th], lighter(TCOL[th], 20), 120
        sub = f"STEP {n} of 4 · {TSUB[th]}"
    f = fit_font(d, txt, int(size * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 104), txt, f, col, stroke=DEEP, sw=11, anchor="mm")
    outlined(d, (540, 196), sub, fit_font(d, sub, 46, 990), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"card": (255, 150, 200), "granny": (255, 150, 200), "granny's": (255, 150, 200), "pip": (150, 205, 255),
        "bunny": (200, 170, 255), "red": (255, 120, 120), "green": (120, 230, 140), "star": (255, 235, 110),
        "tree": (120, 230, 140), "stamp": (130, 210, 255), "postbox": (255, 120, 120), "mailbag": (240, 180, 120),
        "love": (255, 150, 200), "hugs": (255, 150, 200), "knock": (240, 180, 120), "fold": (130, 210, 255),
        "slide": (130, 210, 255), "flap": (130, 210, 255), "address": (130, 210, 255), "hooray": (255, 235, 110)}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lambda w: COLW.get(_key(w), YEL))

# ---------------------------------------------------------------- verse scenes
PX, PG, PS = 215, 1205, 0.9
CARD1 = (765, 840, 0.95)    # make scene card (cx, cy, s): bottom ~ 1049

def card_state(t):
    th = "make"
    st = dict(red=prog(t, wt1(th, 1, "red"), 0.6), green=prog(t, wt1(th, 1, "green"), 0.6),
              star=prog(t, wt1(th, 2, "star"), 0.6), tree=prog(t, wt1(th, 2, "tree"), 0.6))
    pt = wt1(th, 3, "pip")
    st["name"] = min(3, int(prog(t, pt, 0.5) * 3 + (0.999 if t >= pt else 0)))
    st["heart"] = prog(t, word_times(th, 3, "me")[-1], 0.35)
    return st

def crayon_pose(t):
    """(tip x, tip y, colour) of the active crayon, or None."""
    th = "make"; cx, cy, s = CARD1
    w, h = CARD_W * s, CARD_H * s
    x0, y0, y1 = cx - w / 2, cy - h / 2, cy + h / 2
    jig = 6 * math.sin(t * 40)
    for word, role, col, fn in (("red", 1, RED, lambda p: (x0 + 18 * s + (w - 36 * s) * p, y0 + 35 * s + jig)),
                                ("green", 1, GREEN, lambda p: (x0 + 18 * s + (w - 36 * s) * p, y1 - 35 * s + jig)),
                                ("star", 2, GOLD, lambda p: star_path(cx, cy, s, p)[-1]),
                                ("tree", 2, (45, 150, 80), lambda p: tree_tiers(cx, cy, s)[min(2, int(p * 3))][2]),
                                ("pip", 3, BLUE, lambda p: name_tip(cx, cy, s, p))):
        st = wt1(th, role, word)
        if st - 0.3 <= t < st + 0.85:
            p = prog(t, st, 0.6)
            x, y = fn(p)
            if t < st: x, y = x + 120 * (st - t) / 0.3, y - 80 * (st - t) / 0.3
            return x, y, col
    return None

def scene_make(img, t):
    th = "make"; cx, cy, s = CARD1
    ct = wt1(th, 0, "card")
    q = pop_in(t, ct, 0.4)
    # crayon cup
    d = ImageDraw.Draw(img)
    pose = crayon_pose(t)
    for k, c in enumerate((RED, GREEN, GOLD, BLUE, PINK)):
        if pose and pose[2] == c: continue
        if c == (45, 150, 80): continue
        x = 505 + k * 16
        crayon(img, x, 960 + (k % 2) * 12, 80 + k * 4, c, 0.7)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([490, 990, 590, 1064], 12, fill=(110, 170, 240))
    d.rectangle([490, 1000, 590, 1010], fill=(80, 140, 220))
    if q > 0.01:
        cl = Image.new("RGBA", (int(CARD_W * s) + 40, int(CARD_H * s) + 40), (0, 0, 0, 0))
        draw_card(cl, cl.width / 2 - 8, cl.height / 2 - 8, s, card_state(t))
        sc = min(1.08, q)
        cl2 = cl.resize((max(1, int(cl.width * sc)), max(1, int(cl.height * sc))), Image.LANCZOS)
        comp(img, cl2, cx - cl2.width / 2, cy - cl2.height / 2)
    if pose:
        crayon(img, pose[0], pose[1], -50, pose[2], 0.9)
    # Pip
    flip, joy, lift, lean = None, False, 0, 0
    hs = word_times(th, 1, "hooray")
    if pulse(t, hs, 0.5) > 0: flip, joy, lift = 150, True, 40 * pulse(t, hs, 0.45)
    if pose: flip, lean = 60, -6
    mes = word_times(th, 3, "me")
    if t >= mes[0] - 0.1 and t < verse_e(th): flip, joy, lift = 60 if pulse(t, mes, 0.5) > 0 else 120, True, 30 * pulse(t, mes, 0.45)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)
    for k, st in enumerate(hs):
        burst(img, t, st, "HOORAY!", [560, 760][k], 600, YEL, 0.7, 76)
    burst(img, t, wt1(th, 1, "red"), "RED!", 660, 540, (255, 110, 110), 0.8, 80)
    burst(img, t, wt1(th, 1, "green"), "GREEN!", 860, 540, (110, 220, 130), 0.8, 80)
    burst(img, t, wt1(th, 2, "star") + 0.6, "STAR!", 640, 560, YEL, 0.8, 80)
    burst(img, t, wt1(th, 2, "tree") + 0.6, "TREE!", 860, 560, (110, 220, 130), 0.8, 80)
    for st in mes: burst(img, t, st, "THAT'S ME!", 300, 720, (150, 205, 255), 0.6, 72)
    twinkles(img, t, word_times(th, 3, "me")[-1], (560, 580, 980, 1060), 12, 1.4, 31)
    burst(img, t, ct, "A CARD!", 765, 560, (255, 150, 200), 0.9, 84)
    draw_label(img, t, th)

ENVC = (765, 928, 0.95)
def scene_wrap(img, t):
    th = "wrap"; cx, cy, s = ENVC
    d = ImageDraw.Draw(img)
    fold, slide, tuck, tin = wt1(th, 0, "fold"), wt1(th, 0, "slide"), wt1(th, 0, "tuck"), wt1(th, 0, "in")
    flap = wt1(th, 1, "flap"); grin = wt1(th, 1, "grin")
    turn = line_t(th, 2) - 0.35
    stamp, press = wt1(th, 2, "stamp"), wt1(th, 2, "press")
    addr, town = wt1(th, 3, "address"), wt1(th, 3, "town")
    # stamp sheet on the desk (left)
    if t < stamp + 0.05:
        postage(d, 540, 1040, 0.9)
    # card: fold (sy 1 -> 0.5), slide (rise above then into pocket), tuck/in (fully inside)
    sy = 1 - 0.5 * smooth(prog(t, fold, 0.45))
    lift_card = 300 - 170 * smooth(prog(t, slide, 0.45)) - 120 * smooth(prog(t, tuck, 0.5))
    fp = smooth(prog(t, flap, 0.4))
    tp = prog(t, turn, 0.4)
    if tp <= 0.5:
        sx = 1 - 2 * tp if tp > 0 else 1.0
        paste_env(img, cx, cy, s, sx=max(0.02, sx), flap=fp, card=(lift_card, sy), seal=prog(t, flap + 0.4, 0.3))
    else:
        sp = smooth(prog(t, stamp, 0.4))
        x0, y0 = LAY_W / 2 + ENV_W / 2 - 55, LAY_H / 2 - ENV_H / 2 + 60
        if t >= stamp:
            squash = 1 - 0.25 * pulse(t, [press], 0.3)
            stp = (x0, y0, squash)
        else:
            stp = None
        paste_env(img, cx, cy, s, sx=max(0.02, 2 * tp - 1), front=True, stamp=stp if sp >= 1 else None,
                  addr=prog(t, addr, 1.0), house=prog(t, town, 0.4))
        if t >= stamp and sp < 1:
            fx = 540 + (cx + (x0 - LAY_W / 2) * s - 540) * sp
            fy = 1040 + (cy + (y0 - LAY_H / 2) * s - 1040) * sp - 160 * math.sin(math.pi * sp)
            postage(ImageDraw.Draw(img), fx, fy, 0.9 * (1 + 0.4 * math.sin(math.pi * sp)))
    # pencil while writing the address
    if addr - 0.2 <= t < addr + 1.0:
        p = prog(t, addr, 1.0)
        px = cx - ENV_W / 2 * s + 60 * s + 330 * s * p; py = cy + (25 + 45 * int(p * 2.99 > 1.6)) * s + 6 * math.sin(t * 40)
        crayon(img, px, py, -50, BLUE, 0.85)
    # Pip
    flip, joy, lift, lean = None, False, 0, 0
    if fold - 0.1 <= t < tin + 0.4: flip, lean = 60, -5
    if t >= grin - 0.1 and t < turn: flip, joy, lift = 120, True, 30 * pulse(t, [grin], 0.5)
    if press - 0.1 <= t < press + 0.5: flip, lean = 60, -8
    if t >= town: flip, joy, lift = 150 if pulse(t, [town], 0.6) > 0 else 120, True, 34 * pulse(t, [town], 0.5)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean)
    burst(img, t, fold, "FOLD!", 640, 520, (130, 210, 255), 0.6, 76)
    burst(img, t, slide, "SLIDE!", 880, 520, (130, 210, 255), 0.6, 76)
    burst(img, t, tin, "IN!", 765, 560, YEL, 0.6, 84)
    burst(img, t, flap + 0.3, "CLOSED!", 765, 560, (255, 150, 200), 0.8, 78)
    burst(img, t, grin, "BIG GRIN!", 330, 700, YEL, 0.8, 70)
    burst(img, t, turn + 0.1, "FLIP IT OVER!", 765, 560, WHITE, 0.9, 64)
    burst(img, t, press, "PRESS!", 900, 600, (130, 210, 255), 0.7, 76)
    burst(img, t, town, "GRANNY'S TOWN!", 700, 580, (255, 150, 200), 1.0, 70)
    twinkles(img, t, grin, (100, 760, 420, 1100), 8, 1.2, 41)
    draw_label(img, t, th)

BOX_X, BOX_B = 690, 1215
def scene_post(img, t):
    th = "post"
    v0 = verse_t(th)
    walk_e = line_e(th, 0)
    bend, send = wt1(th, 0, "bend"), wt1(th, 1, "send")
    bun_t, bag = line_t(th, 2), wt1(th, 2, "mailbag")
    hop, zig, zag = wt1(th, 3, "hopping"), wt1(th, 3, "zig"), wt1(th, 3, "zag")
    d = ImageDraw.Draw(img)
    # road sign with a bend arrow
    q = pop_in(t, bend, 0.4)
    if q > 0.01:
        sx, sy = 975, 880
        d.rectangle([sx - 7, sy, sx + 7, sy + 330], fill=(120, 120, 130))
        r = 62 * min(1.1, q)
        d.polygon([(sx, sy - r), (sx + r, sy), (sx, sy + r), (sx - r, sy)], fill=(255, 200, 40), outline=(60, 50, 40))
        pts = [(sx - 18 * q, sy + 32 * q), (sx - 18 * q, sy), (sx + 6 * q, sy - 14 * q), (sx + 6 * q, sy - 30 * q)]
        d.line(pts, fill=(40, 40, 40), width=max(2, int(9 * q)), joint="curve")
        d.polygon([(sx - 8 * q, sy - 24 * q), (sx + 20 * q, sy - 24 * q), (sx + 6 * q, sy - 44 * q)], fill=(40, 40, 40))
    # letters collected into the bag
    letters = sum(t >= bag + k * 0.15 + 0.3 for k in range(3))
    postbox(img, BOX_X, BOX_B, 0.92, wig=prog(t, send + 0.4, 0.5) if t >= send + 0.4 else 0, door=smooth(prog(t, bag - 0.2, 0.3)) * (1 - smooth(prog(t, bag + 0.9, 0.3))))
    # flying letters (postbox -> bag)
    bx_, by_ = bunny_pos(t)
    for k in range(3):
        st = bag + k * 0.15 - 0.15
        if st <= t < st + 0.45:
            p = (t - st) / 0.45
            fx = BOX_X + (bx_ + 80 - BOX_X) * p; fy = 1080 + (by_ - 80 - 1080) * p - 120 * math.sin(math.pi * p)
            paste_env(img, fx, fy, 0.16, front=True, rot=20 * p)
    # Bunny the mail carrier
    if t >= bun_t - 0.6:
        bs = bunny_scale(t)
        hp = bunny_hop(t)
        if bs > 0.05:
            draw_bunny(img, t, bx_, by_, bs, "up" if pulse(t, [zig, zag], 0.4) > 0 else "down", hp)
            mail_cap(img, bx_, by_, bs, hp)
            mailbag(img, bx_, by_, bs, hp, letters)
    # Pip walks down the road holding the letter
    px = 150 + (400 - 150) * smooth(prog(t, v0 + 0.1, walk_e - v0 - 0.1))
    walking = v0 <= t < walk_e
    flip, joy, lift, lean = (25 if walking else None), False, 0, (4 * math.sin(t * 9) if walking else 0)
    if send - 0.1 <= t < send + 0.4: flip, lean = 120, -6
    if t >= send + 0.4 and t < bun_t: flip, joy = 120, True
    if t >= hop: flip, joy = (150 if int(t * 3) % 2 else 120), True
    bob, tilt = draw_pip(img, t, px, PG, PS, flip_override=flip, joy=joy, lift=lift, lean=lean, bob_amp=30 if walking else 22)
    if t < send:
        paste_env(img, px + 120, PG - 230 + bob, 0.22, front=True, rot=-12, addr=1, stamp=STAMP_POS)
    elif t < send + 0.45:
        p = (t - send) / 0.45
        fx = px + 120 + (BOX_X - px - 120) * p; fy = PG - 230 + (BOX_B - 300 - PG + 230) * p - 140 * math.sin(math.pi * p)
        paste_env(img, fx, fy, 0.22 * (1 - 0.5 * p), front=True, rot=-12 + 60 * p)
    burst(img, t, bend, "ROUND THE BEND!", 640, 760, YEL, 0.9, 64)
    burst(img, t, send + 0.4, "IN IT GOES!", 640, 700, (255, 120, 120), 0.9, 76)
    burst(img, t, bun_t, "MAIL CARRIER!", 760, 640, (200, 170, 255), 1.0, 70)
    burst(img, t, zig, "ZIG!", 560, 700, YEL, 0.6, 90)
    burst(img, t, zag, "ZAG!", 900, 700, YEL, 0.6, 90)
    draw_label(img, t, th)

def bunny_pos(t):
    th = "post"
    bun_t, hop = line_t(th, 2), wt1(th, 3, "hopping")
    zig, zag = wt1(th, 3, "zig"), wt1(th, 3, "zag")
    x = 1180 + (880 - 1180) * smooth(prog(t, bun_t - 0.6, 0.6))
    y = 1215
    if t >= hop:
        # zig-zag away up the road
        p = prog(t, hop, verse_e(th) - 0.2 - hop)
        y = 1215 - 230 * p
        x = 880 + 110 * math.sin(p * math.pi * 3)
    return x, y

def bunny_scale(t):
    th = "post"
    hop = wt1(th, 3, "hopping")
    if t < hop: return 0.82
    p = prog(t, hop, verse_e(th) - 0.2 - hop)
    return 0.82 - 0.45 * p

def bunny_hop(t):
    th = "post"
    if t < line_t(th, 2) - 0.6: return 0
    if t < line_t(th, 2): return 40 * abs(math.sin(t * 10))
    if t >= wt1(th, 3, "hopping"): return 50 * bunny_scale(t) * abs(math.sin(t * 9))
    return 0

GX, GG = 680, 1205
def scene_granny(img, t):
    th = "granny"
    knocks = word_times(th, 0, "knock")
    door_w = wt1(th, 0, "door")
    open_t = line_t(th, 1) - 0.05
    card_t = wt1(th, 1, "card")
    opens, smiles, wide = wt1(th, 2, "opens"), wt1(th, 2, "smiles"), wt1(th, 2, "wide")
    love, hugs, pipw = wt1(th, 3, "love"), wt1(th, 3, "hugs"), wt1(th, 3, "pip")
    d = ImageDraw.Draw(img)
    op = smooth(prog(t, open_t, 0.5))
    shake = 7 * pulse(t, knocks, 0.2)
    # Granny in the doorway (behind the door panel)
    hug = smooth(prog(t, hugs - 0.25, 0.45))
    gx = GX - 110 * hug
    if op > 0.05:
        draw_granny(img, t, gx, GG, 0.86, joy=t >= smiles, smile=t >= smiles, arms=(70 if hug > 0 else (40 if t >= card_t + 0.45 else 0)), lean=-8 * hug)
    # door panel (hinged on the right)
    d = ImageDraw.Draw(img)
    x0, x1 = 560 + shake, 800 + shake
    pw = (x1 - x0) * (1 - 0.82 * op)
    dx1 = x1; dx0 = x1 - pw
    d.polygon([(dx0, 700 - 14 * op), (dx1, 700), (dx1, 1200), (dx0, 1200 + 14 * op)], fill=(60, 150, 150), outline=(40, 110, 110))
    if op < 0.6:
        d.rectangle([dx0 + pw * 0.2, 760, dx1 - pw * 0.2, 860], fill=(170, 220, 255), outline=(40, 110, 110), width=5)
        d.ellipse([dx0 + pw * 0.12 - 10, 950, dx0 + pw * 0.12 + 10, 970], fill=YEL)
        heart(d, (dx0 + dx1) / 2, 1030, 24 * (1 - op), RED)
    # Bunny (mail carrier) left of Pip
    bx = 110
    draw_bunny(img, t, bx, 1215, 0.7, "up" if pulse(t, [smiles, hugs], 0.6) > 0 else "down", 30 * pulse(t, [hugs], 0.5))
    mail_cap(img, bx, 1215, 0.7, 30 * pulse(t, [hugs], 0.5))
    mailbag(img, bx, 1215, 0.7, 30 * pulse(t, [hugs], 0.5), 2 if t >= card_t else 3)
    # Pip knocks, then hugs
    px = 330 + 70 * hug
    flip, joy, lift, lean = None, False, 0, 0
    if knocks[0] - 0.2 <= t < door_w + 0.2: flip, lean = (60 if pulse(t, knocks, 0.25) > 0 else 20), 6 * pulse(t, knocks, 0.25)
    if t >= open_t: flip, joy = 120, True
    if hug > 0: flip, joy, lean = 60, True, 6 * hug
    draw_pip(img, t, px, PG, PS, flip_override=flip, joy=joy, lift=lift + 30 * pulse(t, [pipw], 0.45), lean=lean)
    # envelope flies from the bag to Granny
    if card_t <= t < card_t + 0.5:
        p = (t - card_t) / 0.5
        fx = bx + 70 + (gx - 60 - bx - 70) * p; fy = 1000 + (980 - 1000) * p - 180 * math.sin(math.pi * p)
        paste_env(img, fx, fy, 0.22, front=True, rot=15 - 30 * p)
    elif card_t + 0.5 <= t < opens:
        paste_env(img, gx - 70, 980, 0.22, front=True, house=1, addr=1, stamp=(LAY_W / 2 + ENV_W / 2 - 55, LAY_H / 2 - ENV_H / 2 + 60, 1.0))
    # the big card opens above
    if t >= opens:
        q = smooth(prog(t, opens, 0.45))
        inside = t >= love - 0.05
        fp = prog(t, love - 0.25, 0.3)
        sxx = abs(math.cos(math.pi * fp)) if fp < 1 else 1.0
        if fp > 0.5: inside = True
        elif fp > 0: inside = False
        cl = Image.new("RGBA", (int(CARD_W * 0.72) + 40, int(CARD_H * 0.72) + 40), (0, 0, 0, 0))
        st = dict(FULL_CARD); st["inside"] = inside
        draw_card(cl, cl.width / 2 - 8, cl.height / 2 - 8, 0.72, st)
        w = max(1, int(cl.width * q * sxx)); h = max(1, int(cl.height * (0.4 + 0.6 * q)))
        cl = cl.resize((w, h), Image.LANCZOS)
        comp(img, cl, 700 - w / 2, 570 - h / 2 + 30 * (1 - q))
    # fx
    for k, st in enumerate(knocks):
        burst(img, t, st, "KNOCK!", [660, 820, 700][k], [560, 620, 680][k] - 40, (240, 180, 120), 0.5, 70)
    if door_w <= t < open_t + 0.2:
        b = pop_in(t, door_w, 0.3)
        outlined(d, (690, 640), "?", font(max(10, int(120 * b)), True), WHITE, stroke=DEEP, sw=9, anchor="mm")
    burst(img, t, open_t + 0.05, "HELLO, GRANNY!", 640, 620, (255, 150, 200), 1.0, 70)
    burst(img, t, wide, "SO HAPPY!", 300, 760, YEL, 0.9, 72)
    twinkles(img, t, opens, (480, 400, 920, 760), 12, 1.4, 61)
    burst(img, t, hugs, "HUG!", 480, 760, (255, 150, 200), 0.9, 96)
    if t >= hugs: hearts_up(img, t, hugs, 470, 900, 1.5, 7, 63)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro / outro
ICONS = [("card", 650, 820), ("env", 905, 820), ("box", 650, 1070), ("house", 905, 1070)]
ICON_NAME = {"card": "MAKE", "env": "WRAP", "box": "POST", "house": "DELIVER"}
def draw_icon(img, t, kind, x, y, q):
    d = ImageDraw.Draw(img)
    r = 108 * q
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(255, 150, 190), width=max(1, int(7 * q)))
    if q < 0.6: return
    mini_icon(img, kind, x, y - 10, 1.5)
    outlined(ImageDraw.Draw(img), (x, y + 84), ICON_NAME[kind], font(30, True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def floaty_envs(img, t, n=6, seed=3):
    rng = random.Random(seed)
    for k in range(n):
        x = rng.uniform(80, 1000); y0 = rng.uniform(500, 1000)
        y = y0 - 18 * math.sin(t * 1.6 + k)
        if k % 2: paste_env(img, x, y, 0.13, front=True, rot=10 * math.sin(t + k), house=0)
        else: heart(ImageDraw.Draw(img), x, y, 20, [PINK, RED, (255, 170, 200)][k % 3])

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    floaty_envs(img, t, 6, 4)
    for k, (kind, x, y) in enumerate(ICONS):
        q = pop_in(t, 0.3 + k * 0.28, 0.4)
        if q > 0.01: draw_icon(img, t, kind, x, y - 12 * pulse(t, [TITLE_T[min(k, 3)]], 0.4), min(1.08, q))
    d = ImageDraw.Draw(img)
    outlined(d, (540, 190), "PIP'S CARD", fit_font(d, "PIP'S CARD", int(150 * sc), 1000), (140, 210, 255), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 345), "FOR GRANNY!", fit_font(d, "FOR GRANNY!", int(150 * sc), 1010), (255, 150, 200), stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 470), "a Sing with Pip story", fit_font(d, "a Sing with Pip story", 60, 900), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    flip = 120 if t >= TITLE_T[1] else None
    bob, tilt = draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=t >= TITLE_T[3], lift=30 * pulse(t, [TITLE_T[3]], 0.45))
    paste_env(img, PX + 130, PG - 260 + bob, 0.24, front=True, rot=-14, stamp=(LAY_W / 2 + ENV_W / 2 - 55, LAY_H / 2 - ENV_H / 2 + 60, 1.0))
    twinkles(img, t, TITLE_T[3], (120, 560, 960, 1000), 12, 1.6, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lambda w: COLW.get(_key(w), YEL))

def scene_outro(img, t):
    global CONF_COLS
    end_t = 20 * BAR
    oh = outro_hits()
    d = ImageDraw.Draw(img)
    # little round table with the card standing on it
    d.ellipse([650, 990, 900, 1030], fill=(180, 120, 75)); d.rectangle([760, 1010, 790, 1180], fill=(150, 95, 60))
    d.ellipse([700, 1165, 850, 1195], fill=(150, 95, 60))
    q = pop_in(t, oh["card"], 0.4)
    cs = 0.5 * (1 + 0.1 * pulse(t, [oh["card"], oh["dear"]], 0.4))
    cl = Image.new("RGBA", (int(CARD_W * cs) + 30, int(CARD_H * cs) + 30), (0, 0, 0, 0))
    draw_card(cl, cl.width / 2 - 6, cl.height / 2 - 6, cs, FULL_CARD)
    comp(img, cl, 775 - cl.width / 2, 1000 - cl.height + 10)
    hp = 36 * pulse(t, [oh["love"], oh["cheer"]], 0.45)
    draw_granny(img, t, 560, 1225, 0.78, joy=True, smile=True, arms=40 if t >= oh["cheer"] else 0, lift=hp * 0.5)
    draw_chick(img, t, 925, 1232, 0.62, t >= oh["cheer"], hp)
    fin = t >= oh["cheer"]
    draw_pip(img, t, 260, 1225, 0.88, flip_override=150 if fin and t < end_t + 2 else (120 if t >= end_t else None), joy=fin,
             lift=36 * pulse(t, [oh["make"], oh["send"], oh["cheer"]], 0.45))
    d = ImageDraw.Draw(img)
    CONF_COLS = [PINK, RED, YEL, GREEN, PIPC, WHITE]
    confetti(img, t, oh["cheer"], 2.6, 42, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    if t >= oh["dear"]: hearts_up(img, t, oh["dear"], 560, 900, 1.5, 6, 131, (255, 150, 190))
    twinkles(img, t, oh["love"], (500, 700, 1000, 1050), 12, 1.4, 121)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 130), "MAKE A CARD!", fit_font(d, "MAKE A CARD!", int(116 * (0.6 + 0.4 * q)), 1000), (255, 150, 200), stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 250), "Great singing!", fit_font(d, "Great singing!", int(76 * (0.6 + 0.4 * q)), 960), (150, 215, 255), stroke=DEEP, sw=9, anchor="mm")
        outlined(d, (540, 345), "make · wrap · post · deliver", fit_font(d, "make · wrap · post · deliver", 50, 980), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"make": scene_make, "wrap": scene_wrap, "post": scene_post, "granny": scene_granny}
def scene_frame(theme, t):
    img = background(theme).copy()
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
