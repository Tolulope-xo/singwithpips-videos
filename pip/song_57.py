"""Sing with Pip #57 — "Take a Breath with Pip!" — original ROUTINE song: a 4-step calm-down routine for big feelings.
Original rhyme, original tune (A major, 66 BPM, "kalimba lo-fi lullaby": up-down kalimba arpeggio ostinato, soft
Karplus-Strong ukulele strums on 2 + 4, warm tremolo e-piano pad, round sine bass, brushed shaker 8ths, half-time soft
kick, glockenspiel answer licks, singing bowl on each step, filtered-noise "breath" swells on the in/out lines).
Verses I-vi-ii-V (A-F#m-Bm-E), intro IV-V (D-E), outro IV-V-I.
Intro hook = Pip's giant breath (whoosh in, whoosh out, belly puffs up and down) + singing-bowl DONG + a block PLONKs on
top of a wobbly tower.
Routine (no refrain): 1. STOP! (the block tower crashes, hot cheeks + steam, CROSS; STOP sign, feet still, flippers on
tummy), 2. BREATHE IN! (eyes closed, belly + breathing balloon grow, sniff a flower: scent swirls), 3. BREATHE OUT!
(blow a breeze, Bunny's pinwheel spins, balloon + belly shrink, one more in/out), 4. HUG & CALM! (self-hug + hearts,
wiggle fingers & toes, calm glow, friends rebuild the tower, TA-DA). NEW CALM METER top device (cross face -> calm face),
NEW toy-block tower kit (fall + rebuild), breathing balloon, pinwheel, potted flower, STOP sign, Pip expressions
"cross" (brows + red cheeks) / "calm" (closed relaxed eyes) and poses "tummy" / "hug" — overlays only, Pip's sprite
is otherwise identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 66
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
CALMG = (70, 200, 120)
LAV = (175, 150, 255)
THEMES = ["stop", "in", "out", "hug"]
TNAME = {"stop": "1. STOP!", "in": "2. BREATHE IN!", "out": "3. BREATHE OUT!", "hug": "4. HUG & CALM!"}
TCOL = {"stop": (255, 120, 100), "in": (110, 225, 195), "out": LAV, "hug": (255, 165, 210)}
SUB = {"stop": ["Uh-oh! The tower fell!", "Big, hot, cross feelings!", "Stop! Feet still.", "Flippers on tummy!"],
       "in": ["Breathe in through your nose...", "Sniff the flower!", "Tummy fills up big!", "Like a big balloon!"],
       "out": ["Blow out slowly...", "Spin the pinwheel!", "Tummy goes small!", "In... and out!"],
       "hug": ["A big hug for me!", "Wiggle, wiggle!", "Calm inside!", "Let's build again!"]}
STEP = {"stop": "STOP", "in": "IN", "out": "OUT", "hug": "HUG"}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (A major; line chords A | F#m | Bm | E)
M1 = ["A4", "C#5", "E5", "E5", "F#5", "E5", "C#5"]
M2 = ["C#5", "C#5", "A4", "F#4", "A4", "C#5", "B4"]
M3 = ["D5", "F#5", "B5", "A5", "F#5", "D5", "E5"]
M4 = ["E5", "D5", "B4", "G#4", "B4", "C#5", "B4"]
MO1 = ["F#5", "E5", "D5", "A4", "D5", "F#5", "A5"]
MO2 = ["G#5", "F#5", "E5", "B4", "D5", "C#5", "A4"]
VERSES = [
    ("stop", ["Oh no, all my blocks fell down!", "My cheeks are hot, I feel cross.",
              "Stop, and keep my feet so still,", "hands on tum-my, here we go!"]),
    ("in", ["Breathe in slow-ly through my nose,", "smell a flow-er, sniff sniff sniff,",
            "feel my tum-my fill up big,", "like a round bal-loon, so wide!"]),
    ("out", ["Now blow out, slow as a breeze,", "spin the pin-wheel round and round,",
             "feel my tum-my shrink down small.", "Breathe in, breathe out, one more time!"]),
    ("hug", ["Give my-self a great big hug,", "wig-gle fin-gers, wig-gle toes,",
             "now I feel so calm in-side.", "Let's build up the blocks a-gain!"]),
]
OUTRO = ["When big feel-ings come to you,", "take a slow breath, just like me!"]
TITLE_WORDS = ["Take", "a", "breath", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("stop", 2, 6), ("in", 6, 10), ("out", 10, 14), ("hug", 14, 18), ("outro", 18, 21)]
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
def step_t(th): return line_e(th, 3)

def outro_hits():
    return dict(big=wt1("outro", 0, "big"), feelings=wt1("outro", 0, "feelings"), you=wt1("outro", 0, "you"),
                take=wt1("outro", 1, "take"), breath=wt1("outro", 1, "breath"), me=wt1("outro", 1, "me"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def kf(t, pts, before=None):
    """smooth keyframe interpolation over [(time, value), ...] (sorted)."""
    if t <= pts[0][0]: return pts[0][1] if before is None else before
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return va + (vb - va) * _sm((t - a) / max(1e-6, b - a))
    return pts[-1][1]

# ---------------------------------------------------------------- breathing + calm meter schedules
def belly(t):
    """Pip's tummy width factor (1.0 normal): fills on the in-breath, empties on the out-breath."""
    if t < verse_t("in") - 0.2 or t >= verse_e("out") + 0.5: return 1.0
    pts = [(line_t("in", 0) - 0.1, 1.0), (we1("in", 0, "nose"), 1.08), (line_e("in", 1), 1.09),
           (we1("in", 2, "big"), 1.16), (line_e("in", 3), 1.17),
           (wt1("out", 0, "blow") - 0.05, 1.17), (we1("out", 0, "breeze"), 1.08), (line_e("out", 1), 1.04),
           (we1("out", 2, "small"), 1.0), (wt1("out", 3, "breathe", 0), 1.0), (we1("out", 3, "in"), 1.12),
           (wt1("out", 3, "breathe", 1), 1.12), (we1("out", 3, "out"), 1.0)]
    v = kf(t, pts, 1.0)
    for k in range(3):
        st = wt1("in", 1, "sniff", k)
        if st <= t < st + 0.25: v += 0.012 * math.sin(math.pi * (t - st) / 0.25)
    return v

def meter_val(t):
    pts = [(wt1("stop", 0, "oh") - 0.05, 0.5), (we1("stop", 0, "down"), 0.25), (we1("stop", 1, "cross"), 0.05),
           (line_e("stop", 2), 0.15), (line_e("stop", 3), 0.25), (line_e("in", 3), 0.5), (line_e("out", 3), 0.75),
           (line_e("hug", 1), 0.85), (we1("hug", 2, "calm"), 1.0)]
    return kf(t, pts, 0.5)

def fall_t(): return wt1("stop", 0, "oh") - 0.1
def rebuild_t(k): return wt1("hug", 3, "build") - 0.1 + k * 0.2

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((step_t(th), ("step", THEMES.index(th))))
    for k in range(6):
        ev.append((fall_t() + (5 - k) * 0.07 + 0.5, ("clack", k)))
    ev.append((wt1("stop", 1, "hot"), ("sizzle", 0)))
    ev.append((wt1("stop", 1, "cross"), ("stomp", 0)))
    ev.append((wt1("stop", 2, "stop"), ("boop", 0)))
    ev.append((wt1("stop", 2, "still"), ("chimes", 0)))
    ev.append((wt1("stop", 3, "tummy"), ("pat", 0)))
    ev.append((wt1("in", 0, "breathe"), ("inhale", we1("in", 0, "nose") - wt1("in", 0, "breathe"))))
    for k in range(3):
        ev.append((wt1("in", 1, "sniff", k), ("sniff", k)))
    ev.append((wt1("in", 2, "fill"), ("inhale", we1("in", 2, "big") - wt1("in", 2, "fill"))))
    ev.append((wt1("in", 3, "wide"), ("pop", 0)))
    ev.append((wt1("out", 0, "blow"), ("exhale", we1("out", 0, "breeze") - wt1("out", 0, "blow"))))
    ev.append((wt1("out", 1, "spin"), ("whirr", line_e("out", 1) - wt1("out", 1, "spin") + 0.4)))
    ev.append((wt1("out", 2, "shrink"), ("exhale", 1.0)))
    ev.append((wt1("out", 3, "breathe", 0), ("inhale", 0.7)))
    ev.append((wt1("out", 3, "breathe", 1), ("exhale", 0.8)))
    ev.append((wt1("hug", 0, "hug"), ("chimes", 1)))
    ev.append((wt1("hug", 1, "wiggle", 0), ("trill", 0)))
    ev.append((wt1("hug", 1, "wiggle", 1), ("trill", 1)))
    ev.append((wt1("hug", 2, "calm"), ("bowl", 0)))
    for k in range(6):
        ev.append((rebuild_t(k) + 0.35, ("clack", k)))
    ev.append((line_e("hug", 3), ("tada", 0)))
    oh = outro_hits()
    ev += [(oh["breath"], ("exhale", 0.9)), (oh["me"], ("tada", 1))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(57)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def kalimba(m, d=1.1):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4) + 0.22 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 20)
        y += 0.12 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
        return y * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def uke(m, d=0.9):
        f = midi_f(m); P = max(2, int(SR / f)); L = int(d * SR)
        buf = list(np.random.default_rng(m).uniform(-1, 1, P))
        y = np.zeros(L)
        for i in range(L):
            j = i % P; v = buf[j]; y[i] = v
            buf[j] = 0.497 * (v + buf[(j + 1) % P])
        y = np.convolve(y, np.ones(3) / 3, "same")
        return y * np.clip((d - np.arange(L) / SR) / 0.05, 0, 1)
    def strum(ms, t0, g, up=False):
        seq = list(ms)[::-1] if up else list(ms)
        for j, m in enumerate(seq): add(uke(m), t0 + j * 0.016, g * (0.8 if up else 1.0))
    @functools.lru_cache(None)
    def bass(m, d=0.8):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)) * env_ad(t, d, 0.012, 0.1)
    @functools.lru_cache(None)
    def shaker(k=0):
        t = T(0.07); x = np.random.default_rng(300 + k).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(5) / 5, "same")
        return x * np.exp(-t * 55) * np.minimum(1, t / 0.006)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 48 + 50 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
    @functools.lru_cache(None)
    def epad(ms, d):
        t = T(d); y = np.zeros(len(t))
        for j, m in enumerate(ms):
            f = midi_f(m)
            y += np.sin(2 * np.pi * f * t + j) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 2)
        trem = 1 + 0.22 * np.sin(2 * np.pi * 4.2 * t)
        return y / len(ms) * trem * np.minimum(1, t / 0.25) * np.clip((d - t) / 0.35, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 4.0 * f * t) * np.exp(-t * 9)) * np.exp(-t * 4.5) * np.minimum(1, t * 900)
    @functools.lru_cache(None)
    def bowl(m, d=3.2):
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) + 0.5 * np.sin(2 * np.pi * 2.72 * f * t) * np.exp(-t * 1.5)
             + 0.25 * np.sin(2 * np.pi * 5.1 * f * t) * np.exp(-t * 3))
        return y * 0.4 * np.exp(-t * 1.1) * np.minimum(1, t / 0.01)
    def noise_lp(d, k=12):
        return np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    def breath(d, up=True):
        d = max(0.25, d); t = T(d); x = noise_lp(d, 7) - noise_lp(d, 60)
        q = t / d; env = (np.sin(np.pi * q) ** 1.5) * ((0.4 + 0.6 * q) if up else (1.0 - 0.6 * q))
        return x * env * 2.2
    def clack(k=0):
        t = T(0.16); f = [980, 1120, 860, 1250, 1040, 900][k % 6]
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 45) + noise_lp(0.16, 3) * np.exp(-t * 90) * 1.5
    def sizzle():
        t = T(0.6); x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(4) / 4, "same")
        return x * np.exp(-t * 4) * np.minimum(1, t / 0.05) * 0.8
    def thump():
        t = T(0.25); f = 60 + 40 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    def boop():
        t = T(0.4); f = 330 * (1 - 0.25 * np.minimum(1, t / 0.3))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.4, 0.01, 0.15)
    def pop_s():
        t = T(0.12); f = 300 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def whirr(d):
        t = T(d); x = noise_lp(d, 6) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t)) * np.sin(np.pi * t / d) ** 0.8
        return x * 1.4
    def chimes_up(st, g=0.03):
        for j, m in enumerate([81, 85, 88, 93, 97]): add(glock(m, 0.8), st + j * 0.07, g)

    # A major: I-vi-ii-V per verse
    CH = {"A": (57, 61, 64), "F#m": (54, 57, 61), "Bm": (59, 62, 66), "E": (56, 59, 64), "D": (57, 62, 66)}
    RT = {"A": 45, "F#m": 42, "Bm": 47, "E": 40, "D": 38}
    prog_ = ["D", "E"] + ["A", "F#m", "Bm", "E"] * 4 + ["D", "E", "A"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; rt = RT[ch]; cv = CH[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            pat = [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 24, cv[2] + 12, cv[1] + 12, cv[0] + 24, cv[2] + 12]
            for k, m in enumerate(pat):
                if b == 0 and k < 4: continue
                add(kalimba(m), t0 + k * E, 0.075 if k in (0, 4) else 0.05)
            add(epad(tuple(cv), BAR + 0.3), t0, 0.03)
            if b >= 1:
                add(bass(rt, 1.2), t0, 0.3); add(bass(rt + 7, 0.6), t0 + 4 * E, 0.2); add(bass(rt + 12, 0.3), t0 + 7 * E, 0.12)
                add(kick(), t0, 0.15); add(kick(), t0 + 5 * E, 0.08)
                strum(cv, t0 + 2 * E, 0.05); strum(cv, t0 + 6 * E, 0.05); strum(cv, t0 + 7 * E, 0.03, True)
                for k in range(8): add(shaker(k % 3), t0 + k * E, 0.05 if k % 2 else 0.025)
            if role in (1, 3) or b == 18:
                lick = [cv[2] + 24, cv[1] + 24, cv[0] + 24, cv[1] + 24] if role == 1 else [cv[0] + 24, cv[2] + 12, cv[1] + 12, cv[0] + 12]
                for j, m in enumerate(lick): add(glock(m), t0 + 6 * E + j * (E * 0.5), 0.04)
        else:
            for j, m in enumerate((57, 61, 64, 69, 73, 76, 81)): add(kalimba(m, 1.6), t0 + j * 0.06, 0.07)
            add(bass(33, 1.6), t0, 0.3); add(kick(), t0, 0.15); add(bowl(69), t0 + 0.2, 0.06)
    # intro hook: Pip's giant breath (in, out), singing bowl, kalimba run, PLONK on the tower
    add(breath(0.55, True), 0.02, 0.10); add(breath(0.6, False), 0.6, 0.10)
    add(bowl(57, 3.0), 0.05, 0.09)
    for j, m in enumerate(("A4", "C#5", "E5", "A5")): add(kalimba(N[m], 1.2), 0.75 + j * 0.1, 0.08)
    add(clack(0), 1.25, 0.25); add(thump(), 1.25, 0.15)
    for k in range(len(TITLE_T)):
        add(glock(N["A5"] + [0, 2, 4, 7, 12][k], 0.8), TITLE_T[k], 0.03)
    for st, (kind, arg) in sfx_events():
        if kind == "step": add(bowl(69 + [0, 4, 7, 12][arg], 2.0), st, 0.04)
        elif kind == "clack": add(clack(arg), st, 0.13)
        elif kind == "sizzle": add(sizzle(), st, 0.06)
        elif kind == "stomp": add(thump(), st, 0.18); add(thump(), st + 0.2, 0.14)
        elif kind == "boop": add(boop(), st, 0.10)
        elif kind == "pat": add(thump(), st, 0.10); add(thump(), st + 0.16, 0.08)
        elif kind == "inhale": add(breath(arg, True), st, 0.06)
        elif kind == "exhale": add(breath(arg, False), st, 0.06)
        elif kind == "sniff": add(breath(0.22, True), st, 0.06)
        elif kind == "pop": add(pop_s(), st, 0.12); chimes_up(st + 0.05, 0.02)
        elif kind == "whirr": add(whirr(arg), st, 0.05)
        elif kind == "chimes": chimes_up(st, 0.022)
        elif kind == "trill":
            for j in range(6): add(glock(N["A5"] + (j % 2) * 4, 0.3), st + j * 0.07, 0.025)
        elif kind == "bowl": add(bowl(64, 3.0), st, 0.08)
        elif kind == "tada":
            for j, m in enumerate((69, 73, 76, 81)): add(glock(m, 0.9 if j == 3 else 0.3), st + j * 0.09, 0.05)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(kalimba(N[m], 0.8), L["syl"][k], 0.12)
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

# ---------------------------------------------------------------- Calm kit (NEW original designs)
BLOCK_COLS = [RED, ORANGE, YEL, GREEN, BLUE, BUNC]
BLOCK_ICON = ["star", "heart", "circle", "tri", "diamond", "dot"]
BS = 100
TX = 780
def tower_xy(k, tx=TX, ground=GROUND): return tx, ground - BS / 2 - BS * k
SCAT = [(590, 1188, -12), (705, 1198, 18), (830, 1186, -30), (950, 1196, 24), (655, 1212, 40), (885, 1214, -8)]

@functools.lru_cache(None)
def block_img(k, size=BS):
    pad = 8
    def f(d, s):
        col = BLOCK_COLS[k]; a, b = pad, pad + size
        d.rounded_rectangle([a * s, a * s, b * s, b * s], 14 * s, fill=darker(col, 40))
        d.rounded_rectangle([(a + 5) * s, (a + 5) * s, (b - 5) * s, (b - 5) * s], 11 * s, fill=col)
        d.rounded_rectangle([(a + 16) * s, (a + 16) * s, (b - 16) * s, (b - 16) * s], 8 * s, fill=lighter(col, 35))
        c = pad + size / 2; r = size * 0.22; ic = BLOCK_ICON[k]
        if ic == "star": poly(d, s, star_pts(c, c, r * 1.2, 0.45), fill=WHITE)
        elif ic == "heart": heart(d, c * s, (c - 3) * s, r * s, WHITE)
        elif ic == "circle": ell(d, s, (c - r, c - r, c + r, c + r), fill=WHITE)
        elif ic == "tri": poly(d, s, [(c, c - r * 1.1), (c + r * 1.1, c + r * 0.8), (c - r * 1.1, c + r * 0.8)], fill=WHITE)
        elif ic == "diamond": poly(d, s, [(c, c - r * 1.2), (c + r, c), (c, c + r * 1.2), (c - r, c)], fill=WHITE)
        else:
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): ell(d, s, (c + dx * r * 0.6 - r * 0.32, c + dy * r * 0.6 - r * 0.32, c + dx * r * 0.6 + r * 0.32, c + dy * r * 0.6 + r * 0.32), fill=WHITE)
    return aa_layer((size + 2 * pad, size + 2 * pad), f)

def put_block(img, k, x, y, ang=0, sc=1.0):
    spr = block_img(k)
    if sc != 1.0: spr = cached_scaled(("blk", k), block_img, (k,), sc)
    put(img, spr, x, y, ang)

def tower_wobble(t, t0, t1, amp=4.0):
    if t < t0: return 0.0
    q = min(1, (t - t0) / max(0.01, t1 - t0))
    return amp * q * math.sin((t - t0) * 9)

def draw_tower(img, t, n=6, tx=TX, ground=GROUND, wob=0.0):
    for k in range(n):
        x, y = tower_xy(k, tx, ground)
        x += wob * k * 2.2
        put_block(img, k, x, y, -wob * k * 0.6)

def octagon(d, x, y, r, txt="STOP"):
    pts = [(x + r * math.cos(math.radians(22.5 + 45 * j)), y + r * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)]
    pts2 = [(x + r * 0.88 * math.cos(math.radians(22.5 + 45 * j)), y + r * 0.88 * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)]
    d.polygon(pts, fill=WHITE); d.polygon(pts2, fill=(225, 45, 50))
    if txt: d.text((x, y + 2), txt, font=font(max(8, int(r * 0.52)), True), fill=WHITE, anchor="mm")

def stop_sign(img, t, st, x, y, r=120, until=1e9):
    p = pop_in(t, st, 0.4)
    if p <= 0 or t > until + 0.3: return
    a = 1 - smooth(prog(t, until, 0.3))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rr = r * min(1.15, p)
    d.rectangle([x - 9, y, x + 9, y + r * 2.1], fill=(170, 175, 190))
    octagon(d, x, y, rr)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)

@functools.lru_cache(None)
def flower_img(k=1.0):
    w, h = 220, 400
    def f(d, s):
        cx = 110
        line(d, s, [(cx, 120), (cx - 6, 200), (cx + 4, 300)], (60, 160, 80), 12)
        ell(d, s, (cx - 70, 190, cx - 6, 226), fill=(80, 185, 95)); ell(d, s, (cx + 4, 240, cx + 70, 276), fill=(80, 185, 95))
        poly(d, s, [(cx - 62, 290), (cx + 62, 290), (cx + 46, 395), (cx - 46, 395)], fill=(215, 110, 70))
        d.rounded_rectangle([(cx - 72) * s, 282 * s, (cx + 72) * s, 316 * s], 10 * s, fill=(235, 135, 90))
        for j in range(8):
            a = j * math.pi / 4
            px, py = cx + 50 * math.cos(a), 110 + 50 * math.sin(a)
            ell(d, s, (px - 30, py - 30, px + 30, py + 30), fill=(255, 150, 200) if j % 2 else (255, 185, 220))
        ell(d, s, (cx - 32, 78, cx + 32, 142), fill=(255, 210, 60))
        for dx in (-12, 12): ell(d, s, (cx + dx - 5, 100, cx + dx + 5, 112), fill=INK)
        d.arc([(cx - 14) * s, 108 * s, (cx + 14) * s, 128 * s], 20, 160, fill=INK, width=4 * s)
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def pinwheel(img, x, y, r, ang, stick=0):
    d = ImageDraw.Draw(img)
    if stick: d.rounded_rectangle([x - 7, y, x + 7, y + stick], 6, fill=(200, 150, 90))
    cols = [RED, YEL, BLUE, GREEN]
    lay = Image.new("RGBA", (int(2 * r + 8), int(2 * r + 8)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    c = r + 4
    for j in range(4):
        a = math.radians(ang + 90 * j); b = a + math.radians(90)
        p_tip = (c + r * math.cos(a), c + r * math.sin(a))
        p_mid = (c + r * 0.72 * math.cos(b - math.radians(45)), c + r * 0.72 * math.sin(b - math.radians(45)))
        ld.polygon([(c, c), p_tip, p_mid], fill=cols[j])
        ld.polygon([(c, c), p_tip, (c + r * 0.45 * math.cos(a + 0.7), c + r * 0.45 * math.sin(a + 0.7))], fill=lighter(cols[j], 40))
    ld.ellipse([c - 11, c - 11, c + 11, c + 11], fill=WHITE, outline=(200, 150, 90), width=3)
    comp(img, lay, x - c, y - c)

def balloon(img, x, y, r, anchor, face=0.0, col=(255, 130, 175)):
    d = ImageDraw.Draw(img)
    by = y + r * 1.12
    pts = bez((x, by + 8), (x - 30, by + 80), (anchor[0] + 30, anchor[1] - 80), anchor, 20)
    d.line(pts, fill=(120, 110, 150), width=4)
    d.polygon([(x - 12, by + 12), (x + 12, by + 12), (x, by - 4)], fill=darker(col, 30))
    d.ellipse([x - r, y - r * 1.12, x + r, by], fill=col)
    d.ellipse([x - r * 0.62, y - r * 0.85, x - r * 0.22, y - r * 0.35], fill=lighter(col, 60))
    if face > 0:
        e = r * 0.12 * min(1, face)
        for dx in (-0.3, 0.3): d.ellipse([x + dx * r - e, y - e * 1.2, x + dx * r + e, y + e * 1.2], fill=INK)
        d.arc([x - r * 0.3, y - r * 0.05, x + r * 0.3, y + r * 0.42], 25, 155, fill=INK, width=max(3, int(r * 0.06)))
        d.ellipse([x - r * 0.55, y + r * 0.12, x - r * 0.35, y + r * 0.26], fill=(255, 90, 140))
        d.ellipse([x + r * 0.35, y + r * 0.12, x + r * 0.55, y + r * 0.26], fill=(255, 90, 140))

def bal_r(t): return 40 + (belly(t) - 1.0) * 900

def swirls(img, t, p0, p1, t0, t1, col=(255, 255, 255), n=3, amp=26, w=6, reverse=False):
    """moving air / scent lines from p0 to p1 between t0..t1 (dots travel along wavy paths)."""
    if not (t0 - 0.1 <= t < t1 + 0.3): return
    a = window_amt(t, t0 - 0.1, t1, 0.25)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(n):
        off = (j - (n - 1) / 2) * amp * 1.6
        pts = []
        for i in range(25):
            q = i / 24
            x = p0[0] + (p1[0] - p0[0]) * q; y = p0[1] + (p1[1] - p0[1]) * q
            y += off * math.sin(math.pi * q) + amp * 0.6 * math.sin(q * 9 + t * 6 + j)
            pts.append((x, y))
        for i in range(24):
            ph = (i / 24 + (t * 1.4 if not reverse else -t * 1.4) + j * 0.3) % 1.0
            if ph < 0.5:
                d.line([pts[i], pts[i + 1]], fill=col + (int(220 * a),), width=w)
    img.alpha_composite(lay)

def breeze(img, t, p0, t0, t1, length=420, ang=-15, n=4):
    if not (t0 - 0.05 <= t < t1 + 0.3): return
    a = window_amt(t, t0 - 0.05, t1, 0.2)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    th = math.radians(ang)
    for j in range(n):
        q = ((t - t0) * 1.6 + j / n) % 1.0
        ox = p0[0] + 30 + length * q * math.cos(th); oy = p0[1] + (j - n / 2) * 22 + length * q * math.sin(th)
        ln = 70 + 40 * math.sin(j)
        pts = [(ox + i * ln / 6, oy + 6 * math.sin(i * 1.2 + t * 8 + j)) for i in range(7)]
        d.line(pts, fill=(255, 255, 255, int(230 * a * (1 - q * 0.6))), width=7)
    img.alpha_composite(lay)

def steam(img, t, st, x, y):
    puffs(img, t, [(st, x - 50, y), (st + 0.18, x + 50, y), (st + 0.36, x - 10, y - 10), (st + 0.6, x + 30, y)], 0.7, 1.2, (0, -170))

def arrows_lr(img, t, x, y, gap, amt, inward=False, col=WHITE):
    if amt <= 0: return
    d = ImageDraw.Draw(img); s = 34 * amt
    for side in (-1, 1):
        bx = x + side * gap
        tipx = bx + side * s if not inward else bx - side * s
        bx0 = bx - side * s if not inward else bx + side * s
        d.line([(bx0, y), (tipx, y)], fill=DEEP, width=int(16 * amt) + 4)
        d.line([(bx0, y), (tipx, y)], fill=col, width=int(10 * amt) + 1)
        hd = 22 * amt; sgn = side if not inward else -side
        d.polygon([(tipx + sgn * hd, y), (tipx - sgn * 4, y - hd), (tipx - sgn * 4, y + hd)], fill=col, outline=DEEP)

def wiggle_marks(img, t, x, y, r=18):
    d = ImageDraw.Draw(img)
    for j in range(3):
        a = math.radians(-60 + j * 60 + 10 * math.sin(t * 20))
        d.arc([x - r - j * 9, y - r - j * 9, x + r + j * 9, y + r + j * 9], math.degrees(a) - 20, math.degrees(a) + 20, fill=WHITE, width=5)

# ---------------------------------------------------------------- calm-meter faces + step icons
def mface(d, x, y, r, kind):
    col = {"cross": (240, 85, 70), "ok": (255, 205, 60), "calm": CALMG}[kind]
    d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    e = r * 0.13
    if kind == "calm":
        for dx in (-0.35, 0.35): d.arc([x + dx * r - r * 0.2, y - r * 0.3, x + dx * r + r * 0.2, y - r * 0.02], 20, 160, fill=INK, width=max(2, int(r * 0.09)))
        d.arc([x - r * 0.38, y - r * 0.05, x + r * 0.38, y + r * 0.5], 20, 160, fill=INK, width=max(2, int(r * 0.1)))
    else:
        for dx in (-0.35, 0.35): d.ellipse([x + dx * r - e, y - r * 0.2 - e, x + dx * r + e, y - r * 0.2 + e], fill=INK)
        if kind == "cross":
            d.line([(x - r * 0.6, y - r * 0.58), (x - r * 0.15, y - r * 0.4)], fill=INK, width=max(2, int(r * 0.1)))
            d.line([(x + r * 0.15, y - r * 0.4), (x + r * 0.6, y - r * 0.58)], fill=INK, width=max(2, int(r * 0.1)))
            d.arc([x - r * 0.35, y + r * 0.2, x + r * 0.35, y + r * 0.62], 200, 340, fill=INK, width=max(2, int(r * 0.1)))
        else:
            d.line([(x - r * 0.3, y + r * 0.35), (x + r * 0.3, y + r * 0.35)], fill=INK, width=max(2, int(r * 0.1)))

def step_icon(img, k, x, y, s=1.0, t=0.0):
    d = ImageDraw.Draw(img)
    if k == 0:
        octagon(d, x, y, 46 * s, "STOP")
    elif k == 1:
        spr = cached_scaled("flw", flower_img, (), 0.3 * s)
        comp(img, spr, x - spr.width / 2, y - spr.height / 2 + 8 * s)
    elif k == 2:
        pinwheel(img, x, y, 44 * s, t * 120)
    else:
        heart(d, x, y - 6 * s, 40 * s, PINK)

SY = 322
MX0, MX1 = 250, 830
def draw_meter(img, t, val=None):
    v = meter_val(t) if val is None else val
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 66, 984, SY + 66], 40, fill=(40, 60, 120))
    d.rounded_rectangle([106, SY - 56, 974, SY + 56], 34, fill=(235, 242, 255))
    # gradient bar red -> yellow -> green
    for i in range(MX1 - MX0):
        q = i / (MX1 - MX0)
        col = blend((240, 85, 70), (255, 205, 60), q * 2) if q < 0.5 else blend((255, 205, 60), CALMG, (q - 0.5) * 2)
        d.line([(MX0 + i, SY - 18), (MX0 + i, SY + 18)], fill=col)
    d.rounded_rectangle([MX0 - 4, SY - 22, MX1 + 4, SY + 22], 20, outline=DEEP, width=4)
    mface(d, 170, SY, 40, "cross")
    mface(d, 910, SY, 40, "calm")
    x = MX0 + (MX1 - MX0) * v
    kind = "cross" if v < 0.33 else ("ok" if v < 0.7 else "calm")
    wob = 3 * math.sin(t * 12) if v < 0.3 else 0
    d.polygon([(x - 16 + wob, SY - 52), (x + 16 + wob, SY - 52), (x + wob, SY - 28)], fill=DEEP)
    mface(d, x + wob, SY, 30, kind)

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
    draw_meter(img, t)

# ---------------------------------------------------------------- backgrounds: Pip's cosy room (wall colour = mood)
WALLS = {"intro": ((180, 225, 255), (225, 242, 255), (120, 180, 235)),
         "stop": ((255, 190, 160), (255, 225, 200), (240, 120, 100)),
         "in": ((170, 235, 215), (225, 250, 240), (90, 200, 170)),
         "out": ((200, 190, 255), (235, 228, 255), (150, 130, 240)),
         "hug": ((255, 220, 170), (255, 240, 215), (255, 170, 200)),
         "outro": ((255, 200, 220), (255, 235, 225), (255, 150, 190))}
FLOOR_Y = 1060
def background(theme):
    top, bot, acc = WALLS.get(theme, WALLS["intro"])
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = random.Random(hash(theme) % 97)
    # wallpaper dots
    for k in range(70):
        x, y = rng.uniform(0, W), rng.uniform(420, FLOOR_Y - 30)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=lighter(top, 25))
    # window (snowy day outside)
    wx0, wy0, wx1, wy1 = 70, 470, 330, 760
    night = theme == "outro"
    d.rounded_rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], 18, fill=(250, 250, 250))
    sky = vgrad((40, 50, 120), (110, 90, 170), wx1 - wx0, wy1 - wy0) if night else vgrad((150, 205, 250), (225, 240, 255), wx1 - wx0, wy1 - wy0)
    bg.paste(sky, (wx0, wy0))
    d = ImageDraw.Draw(bg)
    d.ellipse([wx0 - 40, wy1 - 60, wx0 + 140, wy1 + 60], fill=(240, 246, 255)); d.ellipse([wx0 + 90, wy1 - 45, wx1 + 40, wy1 + 70], fill=(240, 246, 255))
    d.rectangle([wx0, wy1 - 10, wx1, wy1], fill=(240, 246, 255))
    pine(d, wx0 + 190, wy1 - 20, 0.42, (50, 120, 100))
    if night: d.ellipse([wx0 + 40, wy0 + 30, wx0 + 90, wy0 + 80], fill=(255, 250, 220))
    for k in range(18):
        x, y = rng.uniform(wx0 + 8, wx1 - 8), rng.uniform(wy0 + 8, wy1 - 40)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WHITE)
    d.rectangle([(wx0 + wx1) / 2 - 6, wy0, (wx0 + wx1) / 2 + 6, wy1], fill=(250, 250, 250))
    d.rectangle([wx0, (wy0 + wy1) / 2 - 6, wx1, (wy0 + wy1) / 2 + 6], fill=(250, 250, 250))
    # bunting across the top of the wall
    pts = bez((0, 430), (300, 500), (780, 500), (W, 430), 40)
    d.line(pts, fill=(120, 100, 130), width=4)
    for j in range(1, 13):
        x, y = pts[int(j * 40 / 13)]
        c = [RED, YEL, BLUE, GREEN, PINK, ORANGE][j % 6]
        d.polygon([(x - 26, y + 2), (x + 26, y + 2), (x, y + 52)], fill=c)
    # shelf with a little plant + book (right wall)
    d.rounded_rectangle([760, 720, 1000, 740], 6, fill=WOOD)
    d.rounded_rectangle([800, 660, 840, 720], 6, fill=(90, 160, 230)); d.rounded_rectangle([846, 670, 880, 720], 6, fill=(255, 170, 60))
    d.polygon([(910, 720), (950, 720), (944, 690), (916, 690)], fill=(215, 110, 70))
    for a in (-0.6, 0, 0.6): d.ellipse([930 + 34 * math.sin(a) - 14, 650 - 18, 930 + 34 * math.sin(a) + 14, 650 + 18 + 14], fill=(80, 180, 100))
    # skirting + wooden floor
    d.rectangle([0, FLOOR_Y - 18, W, FLOOR_Y], fill=(250, 250, 250))
    d.rectangle([0, FLOOR_Y, W, H], fill=(214, 160, 110))
    for k in range(9):
        y = FLOOR_Y + 30 + k * 34 + k * k * 4
        d.line([(0, y), (W, y)], fill=(190, 136, 90), width=3)
    # round rug (mood colour)
    d.ellipse([90, 1150, 990, 1330], fill=darker(acc, 20))
    d.ellipse([110, 1160, 970, 1318], fill=acc)
    d.ellipse([200, 1185, 880, 1292], outline=lighter(acc, 50), width=6)
    return bg

# ---------------------------------------------------------------- lyrics
COLW = {"oh": RED, "no": RED, "all": WHITE, "my": WHITE, "blocks": ORANGE, "fell": RED, "down": RED,
        "cheeks": PINK, "are": WHITE, "hot": RED, "i": WHITE, "feel": WHITE, "cross": RED,
        "stop": RED, "and": WHITE, "keep": WHITE, "feet": ORANGE, "so": WHITE, "still": ICE,
        "hands": PIPC, "on": WHITE, "tummy": PINK, "here": YEL, "we": YEL, "go": YEL,
        "breathe": MINT, "in": MINT, "slowly": MINT, "through": WHITE, "nose": ORANGE,
        "smell": PINK, "a": WHITE, "flower": PINK, "sniff": PINK, "fill": MINT, "up": MINT, "big": ORANGE,
        "like": WHITE, "round": PINK, "balloon": PINK, "wide": ORANGE,
        "now": WHITE, "blow": LAV, "out": LAV, "slow": LAV, "as": WHITE, "breeze": ICE,
        "spin": YEL, "the": WHITE, "pinwheel": YEL, "shrink": LAV, "small": LAV, "one": YEL, "more": YEL, "time": YEL,
        "give": PINK, "myself": PINK, "great": PINK, "hug": PINK, "wiggle": YEL, "fingers": ORANGE, "toes": ORANGE,
        "calm": CALMG, "inside": CALMG, "let's": YEL, "build": YEL, "again": YEL,
        "when": WHITE, "feelings": PINK, "come": WHITE, "to": WHITE, "you": WHITE,
        "take": MINT, "breath": MINT, "just": WHITE, "me": PIPC, "with": WHITE, "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- verse 1: STOP!
PX = 330
def scene_stop(img, t):
    th = "stop"
    t0 = fall_t(); fell = we1(th, 0, "down")
    hot = wt1(th, 1, "hot"); cross = wt1(th, 1, "cross"); l1 = line_t(th, 1)
    stp = wt1(th, 2, "stop"); feet = wt1(th, 2, "feet"); still = wt1(th, 2, "still")
    hands = wt1(th, 3, "hands"); here = wt1(th, 3, "here")
    # blocks: the tower tips and tumbles (top first), then lie scattered on the rug
    for k in range(6):
        st = t0 + (5 - k) * 0.07; x0, y0 = tower_xy(k); x1, y1, a1 = SCAT[k]
        if t < st:
            put_block(img, k, x0 + tower_wobble(t, verse_t(th), t0, 5) * k * 2.2, y0); continue
        q = prog(t, st, 0.55)
        x = x0 + (x1 - x0) * q + 40 * math.sin(math.pi * q) * (1 if k % 2 else -1)
        y = y0 + (y1 - y0) * q * q - 120 * math.sin(math.pi * q) * (k / 5)
        bnc = 14 * math.sin(math.pi * prog(t, st + 0.55, 0.2)) if q >= 1 else 0
        put_block(img, k, x, y - bnc, a1 * q + (200 if k % 2 else -160) * q * (1 - q))
    # STOP sign on its pole (right)
    stop_sign(img, t, stp - 0.05, 800, 700, 115, line_e(th, 3))
    # Pip: shocked -> cross -> freeze -> flippers on tummy
    expr = "cross" if l1 - 0.2 <= t < hands - 0.2 else None
    pose = "tummy" if t >= hands - 0.1 else None
    frozen = t >= stp - 0.05
    flip = 150 if t < l1 - 0.2 else (60 if t < stp else -15)
    lift = 0
    if cross <= t < cross + 0.5: lift = 30 * pulse(t, [cross, cross + 0.22], 0.2)
    shake = 5 * math.sin(t * 40) if expr and t < stp else 0
    ret, tilt = draw_pip(img, t, PX + shake, GROUND, 0.7, bob_amp=0 if frozen else 14, sway=0 if frozen else 5,
                         flip_override=flip, lift=lift, pose=pose, expr=expr,
                         mouth=(True if t0 <= t < l1 - 0.3 and t < fell else None))
    hx, hy = head_top(PX, GROUND, 0.7, ret)
    if hot - 0.1 <= t < hot + 2.0: steam(img, t, hot - 0.05, hx, hy - 20)
    if frozen and t < line_e(th, 3) + 0.2:
        d = ImageDraw.Draw(img); a = 0.5 + 0.5 * math.sin(t * 8)
        if t >= feet - 0.1:
            for side in (-1, 1):
                fx = PX + side * 38
                rr = 50 + 8 * a
                d.ellipse([fx - rr, GROUND - 22 - rr * 0.35, fx + rr, GROUND - 22 + rr * 0.35], outline=WHITE, width=6)
    if t >= hands - 0.1:
        g = 0.5 + 0.5 * math.sin(t * 5)
        glow(img, PX, GROUND - 95, 70 + 10 * g, (255, 160, 190), 110)
        d = ImageDraw.Draw(img); heart(d, PX, GROUND - 100, 24 + 4 * g, PINK)
    burst2(img, t, wt1(th, 0, "fell"), "CRASH!", 800, 820, ORANGE, 0.9, 110, DEEP)
    burst2(img, t, wt1(th, 0, "oh"), "OH NO!", 330, 720, RED, 0.9, 90, WHITE)
    burst2(img, t, hot, "HOT!", 560, 760, RED, 0.8, 96, WHITE)
    burst2(img, t, cross, "GRRR!", 560, 760, RED, 0.8, 104, WHITE)
    burst2(img, t, still, "STILL!", 300, 760, ICE, 0.9, 96, DEEP)
    sound_bubble(img, t, here, "Here we go!", 640, 820, PINK, 1.1, 64)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 2: BREATHE IN!
BX_IN, BY_IN = 830, 760
def scene_in(img, t):
    th = "in"
    br = wt1(th, 0, "breathe"); nose = we1(th, 0, "nose"); l1 = line_t(th, 1); smell = wt1(th, 1, "smell")
    sniffs = [wt1(th, 1, "sniff", k) for k in range(3)]
    fill = wt1(th, 2, "fill"); big = wt1(th, 2, "big"); l3 = line_t(th, 3); wide = wt1(th, 3, "wide")
    for k in range(6):
        if k != 2: x, y, a = SCAT[k]; put_block(img, k, x, y, a)
    # breathing balloon tied to the yellow block
    bx, by, ba = SCAT[2]
    r = bal_r(t)
    balloon(img, BX_IN, BY_IN, r, (bx, by - 40), face=prog(t, wide - 0.1, 0.3))
    put_block(img, 2, bx, by, ba)
    # flower pops up in its pot (sniff the flower)
    fp = pop_in(t, l1 - 0.35, 0.45)
    if fp > 0:
        spr = cached_scaled("flw", flower_img, (), round(0.7 * min(1.1, fp), 2))
        comp(img, spr, 560 - spr.width / 2, GROUND + 10 - spr.height)
    sx = belly(t)
    calm = br - 0.2 <= t < line_e(th, 3) + 0.4
    ret, tilt = draw_pip(img, t, PX, GROUND, 0.7, bob_amp=6, sway=2, flip_override=-15 if t < l3 else 60,
                         expr="calm" if calm else None, sx=sx, mouth=False if calm else None)
    bxk, byk = beak_xy(PX, GROUND, 0.7, ret)
    # air drifting in towards the nose
    swirls(img, t, (BX_IN - 120, 900), (bxk + 30, byk), br, nose, (255, 255, 255), 3, 24, 6)
    if fp > 0:
        swirls(img, t, (560, 1000 - 140 * 0.7), (bxk + 30, byk), smell, line_e(th, 1), (255, 120, 180), 2, 22, 7)
    # tummy grows: arrows out
    if fill - 0.1 <= t < line_e(th, 2) + 0.4:
        arrows_lr(img, t, PX, GROUND - 120, 150 * sx, window_amt(t, fill - 0.1, line_e(th, 2), 0.25), False, MINT)
    for k, st in enumerate(sniffs):
        burst2(img, t, st, "SNIFF!", [230, 410, 590][k], 780 - 40 * k, PINK, 0.7, 70, WHITE)
    sound_bubble(img, t, br, "IN... through your nose", 420, 760, MINT, nose - br + 0.4, 54)
    burst2(img, t, big, "BIG!", 330, 760, ORANGE, 0.9, 110, WHITE)
    burst2(img, t, wide, "SO WIDE!", BX_IN, 560, PINK, 0.9, 90, WHITE)
    twinkles(img, t, wide, (BX_IN - 200, 560, BX_IN + 150, 960), 10, 1.4, 4)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 3: BREATHE OUT!
BX_OUT, BY_OUT = 850, 720
PWX, PWY = 610, 930
def pin_ang(t):
    sp = wt1("out", 1, "spin"); e1 = line_e("out", 1)
    a = 40 * t
    a += 500 * _sm(prog(t, wt1("out", 0, "blow"), we1("out", 0, "breeze") - wt1("out", 0, "blow") + 0.6))
    a += 1500 * _sm(prog(t, sp - 0.1, e1 - sp + 0.8))
    a += 400 * _sm(prog(t, wt1("out", 3, "breathe", 1), 1.2))
    return a

def scene_out(img, t):
    th = "out"
    blow = wt1(th, 0, "blow"); breeze_e = we1(th, 0, "breeze"); sp = wt1(th, 1, "spin"); l1e = line_e(th, 1)
    shrink = wt1(th, 2, "shrink"); small = wt1(th, 2, "small")
    bi = wt1(th, 3, "breathe", 0); bo = wt1(th, 3, "breathe", 1); bo_e = we1(th, 3, "out"); l3e = line_e(th, 3)
    for k in range(6):
        if k != 3: x, y, a = SCAT[k]; put_block(img, k, x, y, a)
    bx, by, ba = SCAT[3]
    balloon(img, BX_OUT, BY_OUT, bal_r(t), (bx, by - 40), face=1.0)
    put_block(img, 3, bx, by, ba)
    # Bunny holds up the pinwheel
    draw_bunny(img, t, 640, GROUND + 8, 0.5, "up", hop_arc(t, [sp], 0.4, 26))
    pinwheel(img, PWX, PWY, 62, pin_ang(t), 120)
    sx = belly(t)
    exh = (blow - 0.05 <= t < breeze_e + 0.2) or (sp - 0.1 <= t < l1e + 0.2) or (shrink <= t < small + 0.3) or (bo - 0.05 <= t < bo_e + 0.2)
    inh = bi - 0.05 <= t < bo - 0.1
    ret, tilt = draw_pip(img, t, PX, GROUND, 0.7, bob_amp=6, sway=2, flip_override=-15,
                         expr="calm" if (inh or exh or t < blow) else None, sx=sx, mouth=True if exh else (False if inh else None))
    bxk, byk = beak_xy(PX, GROUND, 0.7, ret)
    breeze(img, t, (bxk + 20, byk + 10), blow, breeze_e, 300, -14)
    breeze(img, t, (bxk + 20, byk + 10), sp - 0.1, l1e, 260, -14)
    breeze(img, t, (bxk + 20, byk + 10), bo, bo_e, 260, -14)
    swirls(img, t, (BX_OUT - 160, 900), (bxk + 30, byk), bi, we1(th, 3, "in"), (255, 255, 255), 2, 20, 6)
    if shrink - 0.1 <= t < small + 0.5:
        arrows_lr(img, t, PX, GROUND - 120, 175, window_amt(t, shrink - 0.1, small + 0.2, 0.2), True, LAV)
    sound_bubble(img, t, blow, "OUT... slowly", 380, 760, LAV, breeze_e - blow + 0.4, 58)
    burst2(img, t, sp, "WHIRR!", PWX, 740, YEL, 1.0, 96, DEEP)
    burst2(img, t, small, "SMALL", 300, 780, LAV, 0.9, 90, WHITE)
    sound_bubble(img, t, bi, "IN...", 300, 760, MINT, 0.9, 70)
    sound_bubble(img, t, bo, "OUT...", 520, 760, LAV, 0.9, 70)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 4: HUG & CALM!
BUN_X, CHK_X = 660, 960
REB_X = 840
def scene_hug(img, t):
    th = "hug"
    hug = wt1(th, 0, "give"); l0e = line_e(th, 0); w1 = wt1(th, 1, "wiggle", 0); w2 = wt1(th, 1, "wiggle", 1)
    toes = wt1(th, 1, "toes"); l1e = line_e(th, 1); calm = wt1(th, 2, "calm"); l2 = line_t(th, 2)
    l3 = line_t(th, 3); bld = wt1(th, 3, "build"); l3e = line_e(th, 3)
    # blocks: scattered, then fly back into a tower (friends help)
    for k in range(6):
        st = rebuild_t(k); x0, y0, a0 = SCAT[k]; x1, y1 = tower_xy(k, REB_X)
        q = _sm(prog(t, st, 0.45))
        x = x0 + (x1 - x0) * q; y = y0 + (y1 - y0) * q - 150 * math.sin(math.pi * q)
        put_block(img, k, x, y, a0 * (1 - q))
    wig = w1 - 0.1 <= t < l1e + 0.2
    hop_b = hop_arc(t, [w1, w2, bld, l3e], 0.35, 30)
    draw_bunny(img, t, BUN_X, GROUND + 6, 0.5, "up" if (wig and int(t * 8) % 2) or t >= l3e else "down", hop_b)
    draw_chick(img, t, CHK_X, GROUND + 4, 0.45, (wig and int(t * 8) % 2 == 0) or t >= l3e, hop_arc(t, [w1 + 0.1, w2 + 0.1, l3e], 0.35, 30))
    if t >= calm - 0.1:
        g = 0.5 + 0.5 * math.sin(t * 3)
        glow(img, PX, GROUND - 160, 200 + 20 * g, (150, 240, 180), 90 * window_amt(t, calm - 0.1, 99, 0.5))
    pose = "hug" if hug - 0.1 <= t < l0e + 0.3 else None
    flip = None
    if wig: flip = 120 if int(t * 9) % 2 else 20
    calm_on = calm - 0.1 <= t < l3 - 0.1
    ret, tilt = draw_pip(img, t, PX, GROUND, 0.7, bob_amp=10 if not pose else 4, sway=9 if wig else 4,
                         flip_override=flip if flip is not None else (120 if t >= l3e else None), pose=pose,
                         expr="calm" if calm_on else None, joy=t >= l3 or pose is not None,
                         lift=hop_arc(t, [l3e], 0.4, 40))
    if pose: hearts_up(img, t, hug + 0.2, PX, GROUND - 200, 1.8, 7, 3)
    if wig:
        for side in (-1, 1):
            wiggle_marks(img, t, PX + side * 125, GROUND - 170, 22)
            wiggle_marks(img, t, PX + side * 50, GROUND - 4, 14)
    twinkles(img, t, calm, (PX - 230, 640, PX + 230, 1000), 12, 1.6, 6)
    burst2(img, t, hug, "HUG!", 560, 760, PINK, 1.0, 110, WHITE)
    burst2(img, t, w1, "WIGGLE!", 560, 760, YEL, 0.9, 96, DEEP)
    burst2(img, t, toes, "WIGGLE!", 560, 760, ORANGE, 0.8, 96, DEEP)
    burst2(img, t, calm, "CALM!", 560, 720, CALMG, 1.2, 110, WHITE)
    burst2(img, t, l3e, "TA-DA!", REB_X, 560, YEL, 1.0, 110, DEEP)
    confetti(img, t, l3e, 1.8, 30, 5, 520)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [250, 430, 650, 830]
def scene_intro(img, t):
    # hook: Pip's giant breath (belly puffs up, then whooshes out), a block PLONKs on the tower, the tower wobbles
    sx = 1.0 + 0.16 * math.sin(math.pi * prog(t, 0.0, 1.15))
    for k in range(5):
        x, y = tower_xy(k)
        put_block(img, k, x + tower_wobble(t, 4.0, 2 * BAR, 4) * k * 2.2, y)
    if t >= 0.95:
        q = prog(t, 0.95, 0.3); x5, y5 = tower_xy(5)
        y = 300 + (y5 - 300) * q * q
        put_block(img, 5, x5 + tower_wobble(t, 4.0, 2 * BAR, 4) * 11, y)
        burst2(img, t, 1.25, "PLONK!", TX, 760, ORANGE, 0.8, 80, DEEP)
    jump = 50 * pulse(t, [TITLE_T[4]], 0.5)
    ret, tilt = draw_pip(img, t, PX, GROUND, 0.8, flip_override=-15 if t < 1.2 else (120 if t >= TITLE_T[1] else 60),
                         expr="calm" if t < 1.15 else None, sx=sx, mouth=(t > 0.62 and t < 1.15) or None,
                         joy=t >= TITLE_T[4], lift=jump)
    bxk, byk = beak_xy(PX, GROUND, 0.8, ret)
    breeze(img, t, (bxk + 20, byk + 10), 0.62, 1.1, 240, -12)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        tq = t - 0.75
        sc = 0.5 + 0.5 * ease_back(min(1, tq / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 140), "TAKE A BREATH", fit_font(d, "TAKE A BREATH", int(130 * sc), 1000), (110, 225, 195), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 280), "WITH PIP!", fit_font(d, "WITH PIP!", int(160 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 400), "A calm-down song", fit_font(d, "A calm-down song", int(64 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    else:
        outlined(d, (540, 300), "Big feelings?", font(int(96 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), True), (255, 120, 100), stroke=DEEP, sw=12, anchor="mm")
    for k in range(4):
        st = TITLE_T[0] + 0.25 + k * 0.32
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        hop = hop_arc(t, [st], 0.35, 30)
        dd = ImageDraw.Draw(img)
        x, y = ICON_X[k], 540 - hop
        r = 68 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        step_icon(img, k, x, y, 0.85 * min(1.15, p), t)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    waving = t >= oh["take"]
    hb = 26 * pulse(t, [oh["big"], oh["feelings"], oh["breath"], oh["me"]], 0.45)
    draw_tower(img, t, 6, REB_X, GROUND)
    draw_bunny(img, t, 660, GROUND + 6, 0.5, "up" if waving else "down", hb * 0.6)
    draw_chick(img, t, 965, GROUND + 4, 0.45, waving and int(t * 6) % 2 == 0, hb * 0.7)
    def wflip(ph): return 120 if (math.floor(t / (2 * E) + ph) % 2 == 0) else 70
    inbr = oh["breath"] - 0.1 <= t < oh["breath"] + 0.7
    draw_pip(img, t, PX, GROUND, 0.74, flip_override=(wflip(0) if waving and not inbr else (60 if not waving else -15)),
             joy=t >= oh["me"], lift=hb, expr="calm" if inbr else None, sx=1.0 + 0.1 * math.sin(math.pi * prog(t, oh["breath"] - 0.1, 0.8)))
    for k in range(4):
        st = 18 * BAR + 0.1 + k * 0.25
        p = pop_in(t, st, 0.4)
        if p <= 0 or t >= end_t: continue
        x, y = 200 + k * 227, 560 - hop_arc(t, [st, oh["feelings"] + k * 0.1], 0.35, 24)
        dd = ImageDraw.Draw(img); r = 68 * min(1.15, p)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=8)
        step_icon(img, k, x, y, 0.78 * min(1.15, p), t)
        outlined(dd, (x, y + r + 28), STEP[THEMES[k]], font(42, True), TCOL[THEMES[k]], stroke=DEEP, sw=5, anchor="mm")
    hearts_up(img, t, oh["you"], PX, 920, 1.5, 6, 5)
    confetti(img, t, oh["me"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 110), "BIG FEELINGS?", fit_font(d, "BIG FEELINGS?", int(96 * (0.6 + 0.4 * q)), 1000), (255, 150, 120), stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "Stop, breathe in, breathe out, hug!", fit_font(d, "Stop, breathe in, breathe out, hug!", 52, 940), WHITE, stroke=DEEP, sw=7, anchor="mm")
        draw_meter(img, t, 1.0)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"stop": scene_stop, "in": scene_in, "out": scene_out, "hug": scene_hug}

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
