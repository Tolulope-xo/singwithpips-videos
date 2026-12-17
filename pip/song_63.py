"""Sing with Pip #63 — "Christmas Moves with Pip!" — original SING-ALONG movement song (Christmas brain break):
4 festive moves, each with a refrain line everybody does together ("Move with Pip at Christmas time!").
V1 STRETCH like a tall pine tree (Pip stretches up, arms high, sways side to side; the tree grows + sways),
V2 WOBBLE like a jelly (squash & stretch wobble, SLOW then FAST), V3 TWINKLE like a star (flippers open/shut,
sparkles near and far), V4 SPIN like a toy top (Pip turns round, STOP!, then spins the other way).
Original rhyme, original tune (C major, 72 BPM swung, "jingle-bell swing shuffle": swung piano Charleston comping,
walking upright bass, sleigh bells on swung 8ths, brush snare 2+4, soft kick 1+3, clarinet answer licks,
muted-brass stabs + claps on every refrain, celesta sparkles in the star verse).
Verses I-IV-ii-V (C6-Fmaj7-Dm7-G7), intro IV-V, outro IV-V-I.
Intro hook = Pip does a quick spin with a sleigh-bell roll + "Can you move like Pip?" in the first second.
NEW kit: festive dance stage (red velvet curtains with gold tie-backs, scalloped garland with blinking bulbs,
wooden floor + round rug, wall colour per move), tree_img (pot + bow + face), jelly_img (wobbly dome on a plate,
cherry), star_img (face, hangs from a ribbon), top_img (striped spinning top with moving stripes, falls over on STOP),
squash/stretch/rotate-about-the-feet paste (paste_tf), Pip back view for spins (overlay of the same body shapes),
PIP'S MOVES strip (4 move cards fill on each refrain).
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
JELLY = (240, 55, 95)
THEMES = ["tree", "jelly", "star", "top"]
TNAME = {"tree": "1. STRETCH LIKE A TREE!", "jelly": "2. WOBBLE LIKE A JELLY!", "star": "3. TWINKLE LIKE A STAR!", "top": "4. SPIN LIKE A TOP!"}
TCOL = {"tree": (70, 200, 100), "jelly": (255, 95, 140), "star": YEL, "top": ORANGE}
SUB = {"tree": ["Stand up TALL!", "Arms up high!", "Sway... sway... sway!", "YOUR TURN! Everybody!"],
       "jelly": ["Wibble, wobble!", "From your head to your feet!", "Slow... then FAST!", "YOUR TURN! Everybody!"],
       "star": ["Sparkle, sparkle!", "Near... and far!", "Open! Shut!", "YOUR TURN! Everybody!"],
       "top": ["Spin around!", "Round and round... STOP!", "Now the other way!", "YOUR TURN! Everybody!"]}
WALL = {"intro": ((255, 222, 180), (255, 176, 150)), "tree": ((205, 242, 210), (135, 205, 165)),
        "jelly": ((255, 222, 230), (255, 168, 196)), "star": ((58, 66, 150), (112, 98, 205)),
        "top": ((222, 208, 255), (172, 150, 240)), "outro": ((255, 232, 160), (255, 184, 126))}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (C major; line chords C | F | Dm | G)
M1 = ["E5", "E5", "G5", "E5", "C5", "D5", "E5"]
M2 = ["F5", "A5", "G5", "F5", "E5", "D5", "C5"]
M3 = ["D5", "F5", "A5", "F5", "D5", "E5", "F5"]
M4 = ["G5", "G5", "A5", "G5", "F5", "D5", "D5"]
MO1 = ["A4", "C5", "F5", "C5", "A4", "C5", "F5"]
MO2 = ["G5", "F5", "E5", "D5", "E5", "D5", "C5"]
REFRAIN = "Move with Pip at Christ-mas time!"
VERSES = [
    ("tree", ["Stand up tall like a pine tree,", "Big and green for all to see!", "Wave your branch-es side to side,", REFRAIN]),
    ("jelly", ["Wob-ble like a jel-ly treat,", "Wob-ble from your head to feet!", "Shake and jig-gle, slow, then fast,", REFRAIN]),
    ("star", ["Twin-kle like a shin-ing star,", "Flash your fin-gers near and far!", "O-pen, shut, and twin-kle bright,", REFRAIN]),
    ("top", ["Spin a-round just like a top,", "Round and round, and then we stop!", "Turn a-round the oth-er way,", REFRAIN]),
]
OUTRO = ["Tree and jel-ly, star and top,", "Mer-ry Christ-mas, hop hop hop!"]
TITLE_WORDS = ["Christmas", "Moves", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("tree", 2, 6), ("jelly", 6, 10), ("star", 10, 14), ("top", 14, 18), ("outro", 18, 21)]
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

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- story events
def refrain_hits(th):
    return [wt1(th, 3, w) for w in ("move", "pip", "christmas", "time")]

def fill_t(th):
    return line_t(th, 3)

def sfx_events():
    ev = []
    for th in THEMES:
        for k, st in enumerate(refrain_hits(th)): ev.append((st, ("clap", k)))
        ev.append((wt1(th, 3, "time"), ("stab", 0)))
    ev.append((wt1("tree", 0, "tall"), ("stretch", 0)))
    ev.append((wt1("tree", 1, "see"), ("chimes", 0)))
    for k, w in enumerate(["side", "side"]): ev.append((wt1("tree", 2, w, k), ("swish", k)))
    for w, k in (("wobble", 0), ("treat", 0)): ev.append((wt1("jelly", 0, w, k), ("boing", 0)))
    for w, k in (("wobble", 0), ("head", 0), ("feet", 0)): ev.append((wt1("jelly", 1, w, k), ("boing", 1)))
    ev.append((wt1("jelly", 2, "slow"), ("slowboing", 0)))
    for k in range(4): ev.append((wt1("jelly", 2, "fast") + k * 0.12, ("boing", 2)))
    for r, words in ((0, ["twinkle", "shining", "star"]), (1, ["flash", "near", "far"]), (2, ["open", "shut", "twinkle", "bright"])):
        for k, w in enumerate(words): ev.append((wt1("star", r, w), ("ping", k + r)))
    ev.append((wt1("top", 0, "spin"), ("spin", 0)))
    for k in range(2): ev.append((wt1("top", 1, "round", k), ("spin", 1)))
    ev.append((wt1("top", 1, "stop"), ("stop", 0)))
    ev.append((wt1("top", 2, "turn"), ("spin", 2)))
    for k, w in enumerate(["tree", "jelly", "star", "top"]): ev.append((wt1("outro", 0, w), ("ping", k)))
    for k in range(3): ev.append((wt1("outro", 1, "hop", k), ("hop", k)))
    ev.append((wt1("outro", 1, "christmas"), ("tada", 0)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
SWING = 2 / 3

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(63)
    Q = 2 * E
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def piano(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + h * 1.8)) for h, a in ((1, 1), (2, 0.45), (3, 0.25), (4, 0.12), (5, 0.06)))
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def bass(m, d=0.6):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10)
        return y * np.minimum(1, t / 0.008) * np.exp(-t * 3.2) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def clar(m, d=0.3):
        t = T(d); f = midi_f(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(ph) + 0.4 * np.sin(3 * ph) + 0.18 * np.sin(5 * ph) + 0.07 * np.sin(7 * ph)
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.07, 0, 1)
    @functools.lru_cache(None)
    def brass(m, d=0.28):   # muted brass stab (FM)
        t = T(d); f = midi_f(m)
        idx = 2.0 * np.minimum(1, t / 0.03) * np.exp(-t * 6)
        y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
        return y * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.6):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def celesta(m, d=0.7):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 45 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def brush(k=0):
        t = T(0.22); return noise_lp(0.22, 3, 50 + k) * np.exp(-t * 16)
    @functools.lru_cache(None)
    def sleigh(k=0):
        t = T(0.18); x = noise_hp(0.18, 2, 80 + k)
        tone = sum(np.sin(2 * np.pi * fr * t + j) for j, fr in enumerate((4800, 5900, 7100, 8300))) * 0.14
        return (x * 0.5 + tone) * np.exp(-t * 24)
    @functools.lru_cache(None)
    def clap(k=0):
        d = 0.16; t = T(d); y = np.zeros(len(t))
        for j, off in enumerate((0, 0.011, 0.022)):
            i = int(off * SR); m_ = len(t) - i; seg = noise_hp(d, 3, 200 + 7 * k + j)[:m_] * np.exp(-np.arange(m_) / SR * (60 if j < 2 else 22))
            y[i:] += seg[: len(t) - i]
        return y * 0.7
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def whoosh(d=0.5, seed=None):
        t = T(d); return noise_lp(d, 7, seed) * np.sin(np.pi * t / d) ** 2 * 1.5
    def slide_up(d=0.7, f0=500, f1=1700):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2 + 14 * np.sin(2 * np.pi * 6 * t)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR)
        return y * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.1, 0, 1)
    def boing(d=0.4, up=1, base=220):
        t = T(d); f = base + 260 * up * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def thump():
        t = T(0.2); f = 90 + 60 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["C6"], N["E6"], N["G6"], N["C7"]]): add(glock(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("G4", "C5", "E5", "G5")): add(brass(N[m], 0.3 if j < 3 else 1.2), st + j * 0.08, 0.07)
        add(cymbal(1.3), st + 0.24, 0.04); chimes(st + 0.24, 0.025)

    CH = {"C": (60, 64, 67, 69), "F": (57, 60, 64, 65), "Dm": (60, 62, 65, 69), "G": (59, 62, 65, 67)}
    WALK = {"C": [36, 40, 43, 45], "F": [41, 45, 48, 45], "Dm": [38, 41, 45, 44], "G": [43, 41, 38, 35]}
    bars = ["F", "G"] + ["C", "F", "Dm", "G"] * 4 + ["F", "G", "C"]
    for b, ch in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        th = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        if b < 20:
            # walking bass
            if b >= 1 or True:
                for k, m in enumerate(WALK[ch]): add(bass(m, Q * 0.95), t0 + k * Q, 0.30 if b >= 1 else 0.18)
            # swung Charleston piano: beat 1 + the swung "and" of 2, plus a light stab on 4
            pg = 0.035 if b >= 1 else 0.025
            for m in CH[ch]:
                add(piano(m, 0.35), t0, pg); add(piano(m, 0.5), t0 + Q + SWING * Q, pg * 0.9)
                add(piano(m + 12, 0.2), t0 + 3 * Q, pg * 0.35)
            # sleigh bells on swung 8ths
            for k in range(4):
                add(sleigh(k), t0 + k * Q, 0.05 if k % 2 else 0.035)
                add(sleigh(k + 4), t0 + k * Q + SWING * Q, 0.03)
            if b >= 2:
                add(kick(), t0, 0.16); add(kick(), t0 + 2 * Q, 0.12)
                add(brush(0), t0 + Q, 0.10); add(brush(1), t0 + 3 * Q, 0.10)
            if role in (0, 2) or b in (18,):
                cv = CH[ch]
                lick = [cv[3] + 12, cv[2] + 12, cv[1] + 12, cv[3] + 12] if role == 0 else [cv[1] + 12, cv[2] + 12, cv[3] + 12, cv[2] + 24]
                for j, m in enumerate(lick):
                    add(clar(m, 0.26), t0 + 3 * Q + (j // 2) * Q * 0.5 + (j % 2) * SWING * Q * 0.5, 0.045)
            if role == 3:   # muted-brass stabs under the refrain
                for k in (0, 1.5 + SWING / 2):
                    for m in CH[ch]: add(brass(m, 0.22), t0 + k * Q, 0.02)
            if th == "star":
                for k in range(4): add(celesta(CH[ch][k % 4] + 24, 0.6), t0 + k * Q + SWING * Q, 0.02)
        else:
            for j, m in enumerate((48, 60, 64, 67, 69, 72)): add(piano(m, 2.4), t0 + j * 0.05, 0.05)
            add(bass(36, 2.0), t0, 0.4); add(cymbal(1.5), t0, 0.04); chimes(t0 + 0.1, 0.03)
    # intro hook: sleigh-bell roll + Pip's spin whoosh + glock run, then a bell per title word
    for k in range(10): add(sleigh(k % 8), 0.02 + k * 0.06, 0.05)
    add(whoosh(0.8, 5), 0.0, 0.08)
    for j, m in enumerate(("C6", "E6", "G6", "C7")): add(glock(N[m], 0.6), 0.1 + j * 0.12, 0.05)
    for k in range(4):
        add(glock(N["C6"] + [0, 4, 7, 12][k], 0.7), TITLE_T[k] + 0.03, 0.07); add(sleigh(k), TITLE_T[k], 0.04)
    for st, (kind, arg) in sfx_events():
        if kind == "clap": add(clap(arg), st, 0.10)
        elif kind == "stab":
            for m in (67, 71, 74): add(brass(m, 0.3), st + 0.05, 0.03)
        elif kind == "stretch": add(slide_up(0.8), st - 0.1, 0.04)
        elif kind == "chimes": chimes(st, 0.03)
        elif kind == "swish": add(whoosh(0.45, 30 + arg), st - 0.1, 0.06)
        elif kind == "boing": add(boing(0.35, 1, 200 + 40 * arg), st, 0.045)
        elif kind == "slowboing": add(boing(1.0, 0.7, 150), st, 0.05)
        elif kind == "ping": add(celesta(N["C6"] + [0, 4, 7, 12, 16, 19, 24][arg % 7], 0.8), st, 0.05)
        elif kind == "spin": add(whoosh(0.9, 40 + arg), st - 0.1, 0.08); add(slide_up(0.6, 400, 900), st, 0.02)
        elif kind == "stop": add(thump(), st, 0.12); add(cymbal(0.5), st, 0.03)
        elif kind == "hop": add(boing(0.3, 1, 260 + 40 * arg), st, 0.05)
        elif kind == "tada": tada(st)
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


# ---------------------------------------------------------------- Christmas-moves kit (NEW original designs)
PX, PS = 640, 0.92          # Pip's home spot + scale
PROP_X = 270
STRIP_Y = 330
FLOOR_Y = 1150

def paste_tf(img, spr, cx, bottom, scale=1.0, sx=1.0, sy=1.0, ang=0.0):
    """paste a sprite squashed/stretched (sx, sy) and rotated by ang degrees about its bottom-centre (the feet)."""
    w = max(1, int(spr.width * scale * sx)); h = max(1, int(spr.height * scale * sy))
    s2 = spr.resize((w, h), Image.LANCZOS) if (w, h) != spr.size else spr
    if abs(ang) > 0.2:
        r = s2.rotate(ang, resample=Image.BICUBIC, expand=True)
        th = math.radians(ang)
        ccx, ccy = cx - h / 2 * math.sin(th), bottom - h / 2 * math.cos(th)
        comp(img, r, ccx - r.width / 2, ccy - r.height / 2)
    else:
        comp(img, s2, cx - w / 2, bottom - h)
    return w, h

# --- background: festive stage
def garland_pts():
    xs = [70, 310, 540, 770, 1010]
    pts = []
    for i in range(4):
        for k in range(25):
            u = k / 24
            pts.append((xs[i] + (xs[i + 1] - xs[i]) * u, 432 + 62 * math.sin(math.pi * u)))
    return xs, pts

GXS, GPTS = garland_pts()
BULBS = [GPTS[i] for i in range(4, len(GPTS), 8)]
BULB_COL = [RED, YEL, BLUE, GREEN, PINK, ORANGE]

def curtain(d, left):
    xo = 0 if left else W
    sg = 1 if left else -1
    top, tie, bot = 395, 930, 1245
    pts = [(xo, top), (xo + sg * 118, top), (xo + sg * 96, 600), (xo + sg * 58, tie), (xo + sg * 82, bot), (xo, bot)]
    d.polygon(pts, fill=(178, 28, 52))
    for k, fx in enumerate((26, 54, 82)):
        d.line([(xo + sg * fx, top + 8), (xo + sg * (fx * 0.75), tie), (xo + sg * (fx * 0.9), bot - 6)], fill=(140, 18, 40), width=7)
    d.line([(xo + sg * 108, top + 10), (xo + sg * 88, 600), (xo + sg * 54, tie)], fill=(215, 60, 80), width=5)
    d.ellipse([xo + sg * 58 - 24, tie - 18, xo + sg * 58 + 24, tie + 18], fill=GOLD)
    d.line([(xo + sg * 58, tie + 14), (xo + sg * 50, tie + 76)], fill=GOLD, width=8)
    d.line([(xo + sg * 66, tie + 14), (xo + sg * 74, tie + 70)], fill=GOLD, width=8)
    d.rectangle([0 if left else W - 1060, 380, W if not left else 1060, 404], fill=(150, 20, 45)) if False else None

_BG = {}
def bg_img(key):
    if key in _BG: return _BG[key]
    img = vgrad(*WALL[key]).convert("RGBA")
    d = ImageDraw.Draw(img)
    rng = random.Random(hash(key) % 97)
    dark = key == "star"
    # wall decorations: paper snowflakes (or little stars on the night-blue wall)
    for k in range(14):
        x, y = rng.uniform(130, 950), rng.uniform(540, 1060)
        r = rng.uniform(14, 26)
        c = (255, 255, 255, 120) if not dark else (255, 230, 140, 170)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        if dark:
            ld.polygon(star_pts(x, y, r * 0.7, 0.45, rng.uniform(0, 1)), fill=c)
        else:
            for a in range(6):
                th = a * math.pi / 3 + rng.uniform(0, 1)
                ld.line([(x, y), (x + r * math.cos(th), y + r * math.sin(th))], fill=c, width=4)
            ld.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
        img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    # top valance (stage pelmet)
    d.rectangle([0, 380, W, 410], fill=(150, 20, 45))
    for x in range(0, W, 60):
        d.pieslice([x, 382, x + 60, 440], 0, 180, fill=(150, 20, 45))
    # wooden floor in perspective + round rug
    d.rectangle([0, FLOOR_Y, W, H], fill=(196, 136, 84))
    for k in range(-8, 9):
        x0 = 540 + k * 70; x1 = 540 + k * 190
        d.line([(x0, FLOOR_Y), (x1, H)], fill=(168, 110, 64), width=4)
    for k, y in enumerate((FLOOR_Y + 40, FLOOR_Y + 110, FLOOR_Y + 210, FLOOR_Y + 350, FLOOR_Y + 540)):
        d.line([(0, y), (W, y)], fill=(176, 118, 70), width=3)
    d.rectangle([0, FLOOR_Y - 14, W, FLOOR_Y], fill=(150, 98, 58))
    rug = {"intro": RED, "tree": (60, 160, 90), "jelly": (235, 90, 130), "star": (240, 190, 40), "top": (150, 110, 230), "outro": RED}[key]
    d.ellipse([170, 1180, 1010, 1300], fill=darker(rug, 25))
    d.ellipse([190, 1188, 990, 1290], fill=rug)
    d.ellipse([250, 1202, 930, 1276], outline=lighter(rug, 60), width=5)
    curtain(d, True); curtain(d, False)
    # garland
    for x, y in GPTS:
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(30, 120, 70))
    for i, (x, y) in enumerate(GPTS):
        if i % 2 == 0:
            d.ellipse([x - 9, y - 16, x + 7, y - 2], fill=(70, 170, 100))
    for x in GXS:
        y = 432
        d.polygon([(x, y), (x - 34, y - 22), (x - 34, y + 22)], fill=RED)
        d.polygon([(x, y), (x + 34, y - 22), (x + 34, y + 22)], fill=RED)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(200, 30, 40))
        d.line([(x - 4, y + 8), (x - 16, y + 46)], fill=RED, width=9); d.line([(x + 4, y + 8), (x + 16, y + 46)], fill=RED, width=9)
    _BG[key] = img
    return img

def draw_bulbs(img, t):
    beat = t / (2 * E)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    d = ImageDraw.Draw(img)
    for k, (x, y) in enumerate(BULBS):
        c = BULB_COL[k % len(BULB_COL)]
        on = (k + int(beat)) % 2 == 0
        by = y + 26
        if on:
            for j in range(4):
                r = 34 - j * 7
                ld.ellipse([x - r, by - r, x + r, by + r], fill=c + (40,))
        d.rectangle([x - 6, y + 8, x + 6, y + 16], fill=(90, 90, 100))
        d.ellipse([x - 10, y + 14, x + 10, y + 40], fill=c if on else darker(c, 70))
        if on: d.ellipse([x - 5, y + 18, x + 1, y + 26], fill=(255, 255, 255))
    img.alpha_composite(lay)

# --- props
@functools.lru_cache(None)
def tree_img():
    w, h = 380, 660
    def f(d, s):
        cx = 190
        poly(d, s, [(cx - 70, 570), (cx + 70, 570), (cx + 52, 656), (cx - 52, 656)], fill=(205, 60, 60))
        d.rectangle([(cx - 78) * s, 560 * s, (cx + 78) * s, 584 * s], fill=(230, 90, 80))
        d.rectangle([(cx - 22) * s, 520 * s, (cx + 22) * s, 566 * s], fill=(130, 85, 55))
        for (wd, y0, y1, col) in ((180, 300, 540, (40, 140, 80)), (150, 190, 400, (50, 155, 88)), (112, 80, 270, (60, 170, 96))):
            pts = [(cx, y0)]
            for k in range(7):
                u = k / 6
                pts.append((cx + wd - 2 * wd * u, y1 + (10 if k % 2 else 0)))
            poly(d, s, [(cx, y0), (cx + wd, y1)] + pts[1:] + [(cx - wd, y1)], fill=col)
        # garland sweeps + tiny lights
        for (y, wd) in ((350, 120), (470, 160)):
            d.arc([(cx - wd) * s, (y - 50) * s, (cx + wd) * s, (y + 40) * s], 20, 160, fill=(255, 215, 60), width=7 * s)
        for k, (x, y) in enumerate(((cx - 70, 250), (cx + 64, 236), (cx - 120, 470), (cx + 110, 488), (cx - 20, 512), (cx + 30, 160))):
            ell(d, s, (x - 11, y - 11, x + 11, y + 11), fill=[RED, YEL, BLUE, PINK, ORANGE, RED][k])
        # bow on top
        poly(d, s, [(cx, 84), (cx - 44, 52), (cx - 40, 104)], fill=RED)
        poly(d, s, [(cx, 84), (cx + 44, 52), (cx + 40, 104)], fill=RED)
        ell(d, s, (cx - 12, 72, cx + 12, 96), fill=(200, 30, 40))
        # friendly face
        for k in (-1, 1):
            ell(d, s, (cx + k * 34 - 12, 300, cx + k * 34 + 12, 328), fill=INK)
            ell(d, s, (cx + k * 34 - 4, 304, cx + k * 34 + 3, 312), fill=WHITE)
            ell(d, s, (cx + k * 60 - 15, 334, cx + k * 60 + 15, 348), fill=(255, 150, 170))
        d.arc([(cx - 24) * s, 318 * s, (cx + 24) * s, 356 * s], 20, 160, fill=INK, width=6 * s)
    return aa_layer((w, h), f)

@functools.lru_cache(None)
def jelly_img(blink=False):
    w, h = 320, 330
    def f(d, s):
        cx = 160
        pts = []
        for k in range(41):
            u = k / 40; a = math.pi * u
            x = cx - 140 * math.cos(a) * (0.82 + 0.18 * math.sin(a) ** 0.5)
            y = 320 - 250 * math.sin(a) ** 0.85
            pts.append((x, y))
        poly(d, s, pts + [(cx + 140, 324), (cx - 140, 324)], fill=JELLY)
        for k in range(-2, 3):
            x = cx + k * 52
            d.line([((x) * s, 316 * s), ((cx + k * 30) * s, 110 * s)], fill=(255, 110, 140), width=12 * s)
        ell(d, s, (cx - 100, 120, cx - 60, 210), fill=(255, 190, 205))
        d.line([(cx * s, 74 * s), ((cx + 18) * s, 30 * s)], fill=(60, 130, 60), width=6 * s)
        ell(d, s, (cx - 22, 50, cx + 22, 94), fill=(210, 20, 40))
        ell(d, s, (cx - 12, 58, cx - 2, 70), fill=(255, 170, 170))
        for k in (-1, 1):
            if blink:
                d.arc([(cx + k * 38 - 13) * s, 196 * s, (cx + k * 38 + 13) * s, 220 * s], 200, 340, fill=INK, width=6 * s)
            else:
                ell(d, s, (cx + k * 38 - 13, 192, cx + k * 38 + 13, 222), fill=INK)
                ell(d, s, (cx + k * 38 - 4, 196, cx + k * 38 + 4, 205), fill=WHITE)
            ell(d, s, (cx + k * 66 - 15, 226, cx + k * 66 + 15, 240), fill=(255, 190, 200))
        d.arc([(cx - 26) * s, 210 * s, (cx + 26) * s, 252 * s], 20, 160, fill=INK, width=6 * s)
    return aa_layer((w, h), f)

def plate(d, cx, base, s):
    d.ellipse([cx - 175 * s, base - 22 * s, cx + 175 * s, base + 22 * s], fill=(210, 225, 240))
    d.ellipse([cx - 160 * s, base - 16 * s, cx + 160 * s, base + 12 * s], fill=WHITE)

@functools.lru_cache(None)
def star_img(blink=False):
    w, h = 400, 400
    def f(d, s):
        cx, cy = 200, 210
        poly(d, s, star_pts(cx, cy, 190, 0.5), fill=(240, 170, 20))
        poly(d, s, star_pts(cx, cy, 168, 0.5), fill=(255, 214, 50))
        poly(d, s, star_pts(cx - 8, cy - 10, 90, 0.5), fill=(255, 236, 130))
        for k in (-1, 1):
            if blink:
                d.arc([(cx + k * 34 - 13) * s, 196 * s, (cx + k * 34 + 13) * s, 220 * s], 200, 340, fill=INK, width=6 * s)
            else:
                ell(d, s, (cx + k * 34 - 12, 190, cx + k * 34 + 12, 220), fill=INK)
                ell(d, s, (cx + k * 34 - 4, 194, cx + k * 34 + 4, 203), fill=WHITE)
            ell(d, s, (cx + k * 60 - 15, 226, cx + k * 60 + 15, 240), fill=(255, 150, 120))
        d.arc([(cx - 24) * s, 212 * s, (cx + 24) * s, 250 * s], 20, 160, fill=INK, width=6 * s)
    return aa_layer((w, h), f)

TOP_COLS = [(235, 70, 80), (255, 205, 50), (70, 150, 240), (80, 190, 110), (255, 140, 40), (170, 110, 230)]
@functools.lru_cache(None)
def top_img(q):
    """spinning top, stripe phase q in 0..23."""
    w, h = 320, 380
    ph = q / 24
    def f(d, s):
        cx = 160
        body = Image.new("L", (w * s, h * s), 0); bd = ImageDraw.Draw(body)
        bd.ellipse([20 * s, 96 * s, 300 * s, 250 * s], fill=255)
        bd.polygon([(28 * s, 186 * s), (292 * s, 186 * s), (cx * s, 352 * s)], fill=255)
        lay = Image.new("RGBA", (w * s, h * s), (255, 255, 255, 255)); ld = ImageDraw.Draw(lay)
        for k in range(12):
            a = 2 * math.pi * (ph + k / 12)
            xa, xb = math.sin(a), math.sin(a + 2 * math.pi / 24)
            if math.cos(a + math.pi / 24) < 0: continue
            col = TOP_COLS[k % len(TOP_COLS)]
            pts = [(cx + 140 * xa, 100), (cx + 140 * xb, 100), (cx + 140 * xb, 220), (cx + 20 * xb, 352), (cx + 20 * xa, 352), (cx + 140 * xa, 220)]
            ld.polygon([(x * s, y * s) for x, y in pts], fill=col)
        ld.ellipse([60 * s, 120 * s, 120 * s, 150 * s], fill=(255, 255, 255))
        d._image.paste(lay, (0, 0), body)
        d.line([(28 * s, 186 * s), (292 * s, 186 * s)], fill=(255, 255, 255), width=8 * s)
        d.rectangle([(cx - 12) * s, 30 * s, (cx + 12) * s, 104 * s], fill=(150, 95, 60))
        ell(d, s, (cx - 26, 6, cx + 26, 44), fill=RED)
        ell(d, s, (cx - 14, 12, cx - 2, 24), fill=(255, 180, 180))
        poly(d, s, [(cx - 8, 346), (cx + 8, 346), (cx, 376)], fill=(120, 120, 130))
    return aa_layer((w, h), f)

# --- Pip back view (same body shapes as video #1, face hidden) for the spin
@functools.lru_cache(None)
def pip_back(flip=0):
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
        ell(d, s, (cx - 60, 330, cx + 60, 420), fill=(44, 58, 86))
        poly(d, s, [(cx - 10, 45), (cx + 5, 10), (cx + 12, 48)], fill=NAVY)
    return aa_layer((SW, SH), f)

# --- moves
def role_at(th, t):
    r = -1
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def phase_int(t, segs):
    """integral of a piecewise-constant rate: segs = [(t_start, rate), ...] (sorted)."""
    ph = 0.0
    for i, (a, rate) in enumerate(segs):
        b = segs[i + 1][0] if i + 1 < len(segs) else 1e9
        if t <= a: break
        ph += rate * (min(t, b) - a)
    return ph

def jelly_segs():
    a = line_t("jelly", 0) - 0.2
    return [(a, 2.4), (wt1("jelly", 2, "slow"), 0.9), (wt1("jelly", 2, "fast"), 4.6), (line_t("jelly", 3) - 0.1, 2.4)]

def jelly_amp(t):
    if t < wt1("jelly", 2, "slow"): return 0.10
    if t < wt1("jelly", 2, "fast"): return 0.15
    if t < line_t("jelly", 3) - 0.1: return 0.08
    return 0.10

def spin_segs():
    st = wt1("top", 1, "stop")
    return [(line_t("top", 0) - 0.1, 0.9), (st, 0.0), (wt1("top", 2, "turn") - 0.05, -0.9), (line_t("top", 3) - 0.1, 0.9), (verse_e("top") - 0.6, 0.0)]

def star_open(t):
    L = line_of("star", role_at("star", t)) if role_at("star", t) >= 0 else None
    if L is None: return False
    if L["role"] == 2:
        if t < wt1("star", 2, "shut"): return t >= wt1("star", 2, "open") - 0.05
        if t < wt1("star", 2, "and"): return False
    idx = sum(1 for s in L["syl"] if s - 0.05 <= t)
    return idx % 2 == 1

def move_state(th, t):
    """squash/stretch + pose for whoever is doing this theme's move at time t."""
    st = dict(sx=1.0, sy=1.0, ang=0.0, lift=0.0, flip=None, back=False, joy=False)
    if th not in THEMES or t < line_t(th, 0) - 0.3 or t >= verse_e(th) - 0.35:
        return st
    beat = t / (2 * E)
    role = role_at(th, t)
    if th == "tree":
        p = _sm((t - wt1("tree", 0, "tall") + 0.25) / 0.6)
        st["sy"] = 1 + 0.16 * p; st["sx"] = 1 - 0.08 * p
        st["flip"] = 150 if p > 0.4 else None
        if role >= 2:
            b0 = line_t("tree", 2) / (2 * E)
            st["ang"] = 13 * math.sin(math.pi * (beat - b0)); st["flip"] = 120
        st["joy"] = t >= wt1("tree", 1, "see") - 0.1
    elif th == "jelly":
        ph = phase_int(t, jelly_segs()); a = jelly_amp(t)
        v = math.sin(2 * math.pi * ph)
        st["sy"] = 1 + a * v; st["sx"] = 1 - a * 0.9 * v
        st["ang"] = 5 * math.sin(math.pi * ph); st["flip"] = int(50 + 40 * v)
        st["joy"] = role == 3
    elif th == "star":
        op = star_open(t)
        st["flip"] = 150 if op else -15; st["lift"] = 14 if op else 0; st["joy"] = op
    elif th == "top":
        ph = phase_int(t, spin_segs())
        c = math.cos(2 * math.pi * ph)
        st["sx"] = max(0.14, abs(c)); st["back"] = c < 0; st["flip"] = 85
        sp = wt1("top", 1, "stop")
        if sp <= t < wt1("top", 2, "turn") - 0.05:
            st["ang"] = 7 * math.sin((t - sp) * 9) * math.exp(-(t - sp) * 1.5); st["flip"] = 120; st["joy"] = True
    return st

def singing_now(t):
    lo = last_onset(t)
    return lo is not None and t - lo < 0.16

def pip_move(img, t, th, x, ground, s, st=None, sh=True):
    if st is None: st = move_state(th, t)
    beat, phs = beat_info(t)
    bob = -abs(math.sin(math.pi * phs)) * (10 if th in ("star", "top") else 14)
    flip = st["flip"] if st["flip"] is not None else (35 if (math.floor(beat) % 2 == 0 and phs < 0.5) else 5)
    flip = int(round(flip / 5) * 5)
    blink = (t % 3.7) < 0.12
    if sh: shadow(img, x, ground, 260 * s * st["sx"], 1.0)
    if st["back"]:
        spr = pip_back(flip)
    else:
        spr = pip_sprite(flip, singing_now(t), blink and not st["joy"], st["joy"])
    paste_tf(img, spr, x, ground + 8 + bob - st["lift"], s, st["sx"], st["sy"], st["ang"])
    return bob - st["lift"]

def friend_move(img, t, kind, th, x, ground, s, st=None, hop=0.0):
    if st is None: st = move_state(th, t - 0.1)
    up = st["flip"] is not None and st["flip"] >= 100
    if kind == "bunny":
        spr = bunny_img("up" if up else "down"); sh_w = 170
    else:
        spr = chick_img(up); sh_w = 130
    shadow(img, x, ground, sh_w * s * st["sx"], 1.0)
    paste_tf(img, spr, x, ground + 6 - hop - st["lift"] * 0.6, s, st["sx"], st["sy"], st["ang"])

def draw_prop(img, t, th, x, ground, s=1.0, st=None, act=True):
    """the theme's prop doing the move."""
    if th == "tree":
        stt = st or move_state("tree", t)
        gp = 0.55 + 0.45 * _sm((t - wt1("tree", 0, "tall") + 0.25) / 0.6) if act else 1.0
        sy = gp * (1 + 0.03 * math.sin(math.pi * t / (2 * E)))
        shadow(img, x, ground, 220 * s)
        paste_tf(img, tree_img(), x, ground + 4, s, 1.0, sy, stt["ang"] * 0.8 if act else 0)
    elif th == "jelly":
        stt = st or move_state("jelly", t)
        plate(ImageDraw.Draw(img), x, ground, s)
        blink = (t % 3.1) < 0.12
        paste_tf(img, jelly_img(blink), x, ground + 2, s, stt["sx"] if act else 1, stt["sy"] if act else 1, stt["ang"] * 0.6 if act else 0)
    elif th == "star":
        cy = ground - 210 * s + 12 * math.sin(t * 2.2)
        tw = 0
        for w_ in ("twinkle", "shining", "star", "flash", "near", "far", "open", "twinkle", "bright"):
            pass
        pul = pulse(t, [s_ for L in LINES if L["theme"] == "star" for s_ in L["syl"]], 0.3) if act else 0
        d = ImageDraw.Draw(img)
        d.line([(x, 460), (x, cy - 180 * s)], fill=(255, 235, 170), width=4)
        glow(img, x, cy, 230 * s * (1 + 0.15 * pul), (255, 230, 120), 110)
        sc = s * (1 + 0.08 * pul)
        spr = star_img((t % 2.9) < 0.12)
        paste_tf(img, spr, x, cy + 200 * sc, sc, 1, 1, 6 * math.sin(t * 1.7))
        if act and pul > 0.6:
            dd = ImageDraw.Draw(img)
            for k in range(6):
                a = k * math.pi / 3 + t
                sparkle4(dd, x + math.cos(a) * 230 * s, cy + math.sin(a) * 230 * s, 16 * pul)
    elif th == "top":
        tq, tilt, lift = top_state(t) if act else (0, 0, 0)
        shadow(img, x, ground, 150 * s)
        paste_tf(img, top_img(int(tq) % 24), x, ground + 4 - lift, s, 1, 1, tilt)

def top_state(t):
    ph = phase_int(t, spin_segs()) * 3.2
    q = (ph * 24) % 24
    sp = wt1("top", 1, "stop"); tn = wt1("top", 2, "turn")
    tilt = 4 * math.sin(t * 13) if abs(ph) > 0 else 0
    if sp <= t < tn - 0.05:
        p = _sm((t - sp - 0.2) / 0.5)
        tilt = 4 * math.sin(t * 13) * (1 - p) + 72 * p
    elif tn - 0.05 <= t < tn + 0.3:
        tilt = 72 * (1 - _sm((t - tn + 0.05) / 0.35))
    return q, tilt, 0

# --- PIP'S MOVES strip
SLOT_X = [300, 460, 620, 780]
@functools.lru_cache(None)
def icon(th, size):
    if th == "tree": spr = tree_img()
    elif th == "jelly": spr = jelly_img()
    elif th == "star": spr = star_img()
    else: spr = top_img(3)
    k = size / max(spr.width, spr.height)
    return spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.LANCZOS)

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(255, 240, 230))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, th in enumerate(THEMES):
        x = SLOT_X[k]
        if focus == th:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=TCOL[th])
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE, outline=(235, 200, 190), width=4)
        ft = fill_t(th)
        if t >= ft:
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
            outlined(d, (x, STRIP_Y + 2), str(k + 1), font(60, True), (240, 215, 205), stroke=(225, 190, 180), sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(84 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP if th != "star" else (40, 30, 90), sw=12, anchor="mm")
    role = max(0, role_at(th, t))
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"stand": YEL, "up": YEL, "tall": GREEN, "like": WHITE, "a": WHITE, "pine": GREEN, "tree": GREEN, "big": ORANGE,
        "and": WHITE, "green": GREEN, "for": WHITE, "all": WHITE, "to": WHITE, "see": YEL, "wave": ORANGE, "your": WHITE,
        "branches": GREEN, "side": ICE, "move": ORANGE, "with": WHITE, "pip": PIPC, "at": WHITE, "christmas": RED, "time": YEL,
        "wobble": PINK, "jelly": PINK, "treat": RED, "from": WHITE, "head": ICE, "feet": ICE, "shake": ORANGE, "jiggle": PINK,
        "slow": ICE, "then": WHITE, "fast": RED, "twinkle": YEL, "shining": YEL, "star": YEL, "flash": ORANGE,
        "fingers": PINK, "near": ICE, "far": ICE, "open": GREEN, "shut": RED, "bright": YEL, "spin": ORANGE, "around": LAV,
        "just": WHITE, "top": ORANGE, "round": LAV, "we": WHITE, "stop": RED, "turn": ORANGE, "the": WHITE, "other": LAV,
        "way": LAV, "merry": RED, "hop": GREEN, "moves": YEL}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def trio_q(th, t):
    """0..1: how far the refrain line-up (Bunny + Chick join, prop steps back) has come in."""
    a = line_t(th, 3) - 0.45
    return _sm((t - a) / 0.45) * (1 - _sm((t - (verse_e(th) - 0.3)) / 0.3))

def scene_verse(th, t):
    vi = THEMES.index(th)
    img = bg_img(th).copy()
    draw_bulbs(img, t)
    d = ImageDraw.Draw(img)
    q = trio_q(th, t)
    st = move_state(th, t)
    # prop: home spot on the left, steps back to the corner for the refrain
    if th == "star":
        draw_prop(img, t, th, PROP_X - 70 * q, 1000 - 60 * q, 0.95 - 0.35 * q, None)
    else:
        ps = {"tree": 0.95, "jelly": 0.95, "top": 1.0}[th]
        draw_prop(img, t, th, PROP_X - 140 * q, 1150 + 50 * (1 - q), ps - 0.4 * q, None)
    # friends hop in for the refrain
    if q > 0:
        bx = -150 + (300 + 150) * q; cx_ = -150 + (470 + 150) * q
        hop = 60 * math.sin(math.pi * min(1, q)) if q < 1 else 0
        friend_move(img, t, "bunny", th, bx, 1238, 0.72, None, hop)
        friend_move(img, t, "chick", th, cx_, 1240, 0.82, None, hop)
    pip_x = PX + 90 * q
    ret = pip_move(img, t, th, pip_x, GROUND, PS * (1 - 0.1 * q), st)
    d = ImageDraw.Draw(img)
    # ------- per-move effects
    if th == "tree":
        ring_hl(img, t, wt1("tree", 0, "tall"), wt1("tree", 0, "tall") + 0.9, pip_x, GROUND - 260, 120, GREEN)
        if line_t("tree", 0) - 0.2 <= t < line_t("tree", 2):
            a = _sm((t - wt1("tree", 0, "tall")) / 0.5)
            if a > 0:
                for sx_ in (-1, 1):
                    x0 = pip_x + sx_ * 230
                    d.line([(x0, 1100), (x0, 1100 - 380 * a)], fill=WHITE, width=14)
                    d.polygon([(x0 - 26, 1100 - 380 * a + 10), (x0 + 26, 1100 - 380 * a + 10), (x0, 1100 - 380 * a - 34)], fill=WHITE)
                    d.line([(x0, 1100), (x0, 1100 - 380 * a)], fill=GREEN, width=6)
        burst2(img, t, wt1("tree", 0, "tall"), "TALL!", 760, 560, GREEN, 0.9, 110, DEEP)
        twinkles(img, t, wt1("tree", 1, "see") - 0.1, (120, 520, 960, 900), 12, 1.6, 3)
        burst2(img, t, wt1("tree", 1, "big"), "BIG!", 450, 560, ORANGE, 0.8, 96, DEEP)
        burst2(img, t, wt1("tree", 1, "green"), "GREEN!", 760, 600, GREEN, 0.9, 96, DEEP)
        for k in range(2):
            sound_bubble(img, t, wt1("tree", 2, "side", k), ["SWAY LEFT!", "SWAY RIGHT!"][k], 380 + 400 * k, 600, ORANGE, 0.8, 58)
    elif th == "jelly":
        for k, w in enumerate(["wobble", "treat"]):
            sound_bubble(img, t, wt1("jelly", 0, w), ["WIBBLE!", "WOBBLE!"][k], 380 + 380 * k, 600, PINK, 0.75, 64)
        ring_hl(img, t, wt1("jelly", 1, "head"), wt1("jelly", 1, "head") + 0.55, pip_x, GROUND - 330, 95, ICE)
        ring_hl(img, t, wt1("jelly", 1, "feet"), wt1("jelly", 1, "feet") + 0.7, pip_x, GROUND - 10, 95, ICE)
        sl, fa = wt1("jelly", 2, "slow"), wt1("jelly", 2, "fast")
        if sl - 0.1 <= t < fa:
            sound_bubble(img, t, sl - 0.1, "S L O W . . .", 760, 600, ICE, fa - sl + 0.1, 62)
        sound_bubble(img, t, fa, "FAST!", 760, 600, RED, 1.0, 84)
        if fa <= t < fa + 1.2:
            for k in range(3):
                yy = 700 + 110 * k; xx = pip_x - 250 - 30 * k
                d.line([(xx, yy), (xx - 90, yy)], fill=WHITE, width=8)
                d.line([(xx + 500 + 60 * k, yy), (xx + 590 + 60 * k, yy)], fill=WHITE, width=8)
    elif th == "star":
        op = star_open(t)
        if op:
            for sd in (-1, 1):
                fx, fy = pip_x + sd * 190 * PS, GROUND - 370 * PS + ret
                for k in range(3):
                    a = t * 5 + k * 2.1
                    sparkle4(d, fx + 30 * math.cos(a), fy + 30 * math.sin(a) - 20 * k, 22 - 5 * k, (255, 240, 150))
        near = wt1("star", 1, "near"); far = wt1("star", 1, "far")
        twinkles(img, t, near, (pip_x - 260, GROUND - 520, pip_x + 260, GROUND - 120), 12, 1.2, 5)
        twinkles(img, t, far, (140, 480, 940, 620), 16, 1.6, 6)
        sound_bubble(img, t, near, "NEAR!", 820, 700, ICE, 0.8, 66)
        sound_bubble(img, t, far, "FAR!", 540, 560, LAV, 0.9, 66)
        sound_bubble(img, t, wt1("star", 2, "open"), "OPEN!", 440, 600, GREEN, 0.7, 72)
        sound_bubble(img, t, wt1("star", 2, "shut"), "SHUT!", 760, 600, RED, 0.7, 72)
        twinkles(img, t, wt1("star", 2, "bright"), (140, 480, 940, 1100), 18, 1.4, 7)
    elif th == "top":
        ph = phase_int(t, spin_segs())
        sp = wt1("top", 1, "stop")
        spinning = abs(ph) > 0 and not (sp <= t < wt1("top", 2, "turn") - 0.05) and t < verse_e("top") - 0.6
        if spinning:
            dirn = -1 if (wt1("top", 2, "turn") - 0.05 <= t < line_t("top", 3) - 0.1) else 1
            cx0, cy0 = pip_x, GROUND - 200
            for k in range(2):
                a0 = (t * 260 * dirn + k * 180) % 360
                box = [cx0 - 250, cy0 - 90, cx0 + 250, cy0 + 90]
                d.arc(box, a0, a0 + 70, fill=WHITE, width=10)
                ex = cx0 + 250 * math.cos(math.radians(a0 + (70 if dirn > 0 else 0)))
                ey = cy0 + 90 * math.sin(math.radians(a0 + (70 if dirn > 0 else 0)))
                d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=ORANGE)
        sound_bubble(img, t, wt1("top", 0, "spin"), "SPIN!", 760, 600, ORANGE, 0.9, 80)
        for k in range(2):
            sound_bubble(img, t, wt1("top", 1, "round", k), "ROUND!", 420 + 360 * k, 600, LAV, 0.6, 64)
        burst2(img, t, sp, "STOP!", 540, 620, RED, 1.1, 130, DEEP)
        tn = wt1("top", 2, "turn")
        sound_bubble(img, t, tn, "THE OTHER WAY!", 600, 600, ORANGE, 1.4, 60)
    # refrain: everybody together
    r3 = line_t(th, 3)
    sound_bubble(img, t, r3 - 0.05, "MOVE WITH PIP!", 540, 590, TCOL[th] if th != "star" else GOLD, 1.3, 66)
    for k, st_ in enumerate(refrain_hits(th)):
        if st_ <= t < st_ + 0.35:
            dd = ImageDraw.Draw(img)
            for sd in (-1, 1):
                xx = 540 + sd * (330 + 20 * k); yy = 760
                for j in range(4):
                    a = j * math.pi / 2 + math.pi / 4
                    r0 = 20 + 60 * (t - st_) / 0.35
                    dd.line([(xx + math.cos(a) * r0, yy + math.sin(a) * r0), (xx + math.cos(a) * (r0 + 26), yy + math.sin(a) * (r0 + 26))], fill=YEL, width=7)
    if t >= wt1(th, 3, "time"):
        twinkles(img, t, wt1(th, 3, "time"), (160, 520, 920, 1000), 12, 1.4, vi + 9)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("intro").copy()
    draw_bulbs(img, t)
    # the 4 props pop in on the title words
    pos = {"tree": (150, 1200, 0.5), "jelly": (310, 1215, 0.42), "star": (880, 1060, 0.42), "top": (900, 1215, 0.5)}
    for k, th in enumerate(THEMES):
        st = TITLE_T[k] - 0.05
        p = pop_in(t, st, 0.4)
        if p > 0.02:
            x, g, s = pos[th]
            if th == "star":
                cy = g - 210 * s * p
                glow(img, x, cy, 200 * s * p, (255, 230, 120), 90)
                paste_tf(img, star_img(), x, cy + 200 * s * p, s * p, 1, 1, 6 * math.sin(t * 1.7))
            elif th == "jelly":
                plate(ImageDraw.Draw(img), x, g, s * p)
                w_ = math.sin(t * 15) * 0.08 * max(0, 1 - (t - st))
                paste_tf(img, jelly_img(), x, g + 2, s * p, 1 - w_, 1 + w_)
            elif th == "top":
                paste_tf(img, top_img(int(t * 40) % 24), x, g + 4, s * p, 1, 1, 4 * math.sin(t * 13))
            else:
                paste_tf(img, tree_img(), x, g + 4, s * p)
    # Pip's hook spin in the first second, then dancing
    if t < 1.0:
        ph = _sm(t / 0.95) * 2.0
        c = math.cos(2 * math.pi * ph)
        st = dict(sx=max(0.14, abs(c)), sy=1.0, ang=0.0, lift=0.0, flip=85, back=c < 0, joy=False)
    else:
        st = dict(sx=1.0, sy=1.0, ang=0.0, lift=0.0, flip=120 if t >= TITLE_T[-1] else None, back=False, joy=t >= TITLE_T[-1])
    pip_move(img, t, None, 560, GROUND, 0.95, st)
    d = ImageDraw.Draw(img)
    if t < 1.0:
        for k in range(2):
            a0 = (t * 300 + k * 180) % 360
            d.arc([560 - 260, GROUND - 290, 560 + 260, GROUND - 110], a0, a0 + 70, fill=WHITE, width=10)
    sound_bubble(img, t, 0.0, "WHEEE!", 820, 640, RED, 0.9, 80)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        outlined(d, (540, 125), "CHRISTMAS MOVES", fit_font(d, "CHRISTMAS MOVES", int(116 * sc), 1000), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), "CHRISTMAS MOVES", fit_font(d, "CHRISTMAS MOVES", int(116 * sc), 1000), RED, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 255), "WITH PIP!", fit_font(d, "WITH PIP!", int(118 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Stretch! Wobble! Twinkle! Spin!"
        outlined(d, (540, 360), s3, fit_font(d, s3, int(60 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "Can you move like Pip?"
        outlined(d, (540, 250), s, fit_font(d, s, int(92 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("outro").copy()
    draw_bulbs(img, t)
    words = ["tree", "jelly", "star", "top"]
    marks = [wt1("outro", 0, w) for w in words]
    # props along the back of the stage, each bounces on its word
    px_ = {"tree": 160, "jelly": 400, "star": 690, "top": 920}
    for k, th in enumerate(THEMES):
        b = 30 * pulse(t, [marks[k]], 0.4)
        x = px_[th]
        if th == "star":
            cy = 820 - b
            glow(img, x, cy, 110, (255, 230, 120), 80)
            paste_tf(img, star_img(), x, cy + 200 * 0.42, 0.42, 1, 1, 6 * math.sin(t * 1.7))
        elif th == "jelly":
            plate(ImageDraw.Draw(img), x, 1140, 0.45)
            w_ = 0.1 * math.sin(t * 12) * pulse(t, [marks[k]], 0.6)
            paste_tf(img, jelly_img(), x, 1142 - b, 0.45, 1 - w_, 1 + w_)
        elif th == "top":
            paste_tf(img, top_img(int(t * 30) % 24), x, 1144 - b, 0.5, 1, 1, 4 * math.sin(t * 13))
        else:
            paste_tf(img, tree_img(), x, 1144 - b, 0.5)
    hops = word_times("outro", 1, "hop")
    hop = hop_arc(t, hops, 0.38, 80)
    joy = t >= wt1("outro", 1, "merry") - 0.1
    stp = dict(sx=1.0, sy=1.0, ang=0.0, lift=hop, flip=120 if joy else None, back=False, joy=joy)
    stf = dict(sx=1.0, sy=1.0, ang=0.0, lift=hop, flip=120 if joy else 0, back=False, joy=joy)
    friend_move(img, t, "bunny", None, 270, 1240, 0.72, stf, 0)
    friend_move(img, t, "chick", None, 830, 1242, 0.85, stf, 0)
    pip_move(img, t, None, 545, GROUND, 0.88, stp)
    for k, st in enumerate(marks):
        x = px_[THEMES[k]]
        badge(img, t, st, x, 560 + (90 if THEMES[k] == "star" else 0) * 0 + 40, k + 1, TCOL[THEMES[k]])
    for k, st in enumerate(hops): sound_bubble(img, t, st, "HOP!", [250, 540, 830][k], 780, GREEN, 0.45, 66)
    mc = wt1("outro", 1, "christmas")
    burst2(img, t, mc, "MERRY CHRISTMAS!", 540, 720, RED, 1.6, 92, DEEP)
    confetti(img, t, mc - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, None)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 105), "4 CHRISTMAS MOVES!", fit_font(d, "4 CHRISTMAS MOVES!", int(96 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Tree, jelly, star and top!"
        outlined(d, (540, 200), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro}
for _th in THEMES: SCENE_FN[_th] = functools.partial(scene_verse, _th)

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
