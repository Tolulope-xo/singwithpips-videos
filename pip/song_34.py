"""Sing with Pip #34 — "Happy Hanukkah with Pip!" — original Hanukkah sing-along.
Original rhyme, original tune (D minor with a bright D-major refrain, 72 BPM, "klezmer-lite": Karplus-Strong cimbalom
off-beat chords + tremolo, upright bass oom-pah, frame drum + tambourine, clarinet intro hook + bar-end clarinet answers
with little bends). Verses i-iv-V7-I (Dm-Gm-A7-D); intro Gm-A7, outro Gm-A7-D.
Format: sing-along with a call-back refrain that ENDS every verse ("Happy, happy Hanukkah!"). NEW device: a MENORAH
METER at the top: the helper light (shamash) is lit on "tonight" in verse 1, and each refrain lights TWO more lights
(one on each "happy", added right to left) so all 8 are lit by the end ("n/8").
Verses: LIGHTS (dusk living room, big menorah in the window mirrors the meter, 8-night strip), DREIDEL (yellow playroom,
spinning dreidel with Hebrew letters wobbles and lands on gimel, chocolate coins hop to Pip, Bunny watches), LATKES
(mint kitchen, latkes sizzle in a pan, flip, flip, slide to a plate, applesauce dollop), DOUGHNUTS (blue dining room
with bunting, jelly doughnuts, sugar dust, Bunny + Chick arrive, doughnuts shared). Outro "HAPPY HANUKKAH!" with the
fully lit menorah. Pip identical to video #1; Bunny + Chick as in earlier videos.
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
FONT_HE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (30, 42, 66)
ORANGE = (255, 150, 30)
DEEP = (30, 40, 110)
YEL = (255, 215, 40)
GOLD = (255, 190, 30)
PINK = (255, 120, 170)
PIPC = (90, 165, 255)
BUNC = (185, 130, 245)
RED = (235, 70, 70)
BLUE = (70, 140, 240)
GREEN = (60, 190, 110)
INK = (55, 35, 60)
WHITE = (255, 255, 255)
SILVER = (215, 225, 240)
MGOLD = (238, 180, 60)
THEMES = ["lights", "dreidel", "latkes", "doughnuts"]
TNAME = {"lights": "THE LIGHTS!", "dreidel": "THE DREIDEL!", "latkes": "LATKES!", "doughnuts": "DOUGHNUTS!"}
TSUB = {"lights": "Hanukkah has 8 nights!", "dreidel": "A dreidel is a spinning top!",
        "latkes": "Latkes are potato pancakes!", "doughnuts": "Jelly doughnuts to share!"}
TCOL = {"lights": (255, 200, 80), "dreidel": (110, 170, 255), "latkes": (240, 170, 70), "doughnuts": (255, 140, 180)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["A4", "D5", "F5", "A5", "G5", "F5", "D5"]
M2 = ["G4", "A#4", "D5", "G5", "F5", "D5", "A#4"]
M3 = ["A4", "C#5", "E5", "G5", "F5", "E5", "C#5"]
M4 = ["A4", "D5", "A4", "F#5", "E5", "F#5", "D5"]
MO1 = ["D5", "G5", "A#5", "A5", "G5", "F5", "D5"]
MO2 = ["E5", "C#5", "A4", "C#5", "E5", "F#5", "D5"]

REFRAIN = "Hap-py, hap-py Ha-nuk-kah!"
VERSES = [
    ("lights", ["Ha-nuk-kah is here to-night,", "Fes-ti-val of shin-ing light!", "One more light for each new night,", REFRAIN]),
    ("dreidel", ["Spin the drei-del round and round,", "Twirl-ing, whirl-ing on the ground!", "Wob-ble, wob-ble, down it lands,", REFRAIN]),
    ("latkes", ["Lat-kes siz-zle in the pan,", "Flip them, flip them, yes we can!", "Ap-ple-sauce goes on the top,", REFRAIN]),
    ("doughnuts", ["Jel-ly dough-nuts, su-gar sweet,", "Friends all gath-er, time to eat!", "Share with Bun-ny, share with Chick,", REFRAIN]),
]
OUTRO = ["Eight bright lights all shin-ing through,", "Hap-py Ha-nuk-kah to you!"]
TITLE_WORDS = ["Happy", "Hanukkah", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("lights", 2, 6), ("dreidel", 6, 10), ("latkes", 10, 14), ("doughnuts", 14, 18), ("outro", 18, 21)]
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

def refrain_t(th): return line_t(th, 3)
def happy_times(th): return word_times(th, 3, "happy")
def hanuk_t(th): return wt1(th, 3, "hanukkah")
def shamash_t(): return wt1("lights", 0, "tonight")

def light_times():
    """time each of the 8 lights is lit (index 0 = rightmost)."""
    out = []
    for th in THEMES: out += happy_times(th)[:2]
    return out

def lit_count(t): return sum(t >= s for s in light_times())

def outro_hits():
    return dict(eight=wt1("outro", 0, "eight"), lights=wt1("outro", 0, "lights"), shining=wt1("outro", 0, "shining"),
                happy=wt1("outro", 1, "happy"), hanukkah=wt1("outro", 1, "hanukkah"), you=wt1("outro", 1, "you"))

# per-verse beats
def spin_t(): return wt1("dreidel", 0, "spin")
def wobble_times(): return word_times("dreidel", 2, "wobble")
def lands_t(): return wt1("dreidel", 2, "lands")
def sizzle_t(): return wt1("latkes", 0, "sizzle")
def flip_times(): return word_times("latkes", 1, "flip")
def plate_t(): return line_t("latkes", 2)
def top_t(): return wt1("latkes", 2, "top")
def friends_t(): return wt1("doughnuts", 1, "friends")
def share_times(): return [wt1("doughnuts", 2, "bunny"), wt1("doughnuts", 2, "chick")]
def sugar_t(): return wt1("doughnuts", 0, "sugar")

def sfx_events():
    ev = [(shamash_t(), "light"), (wt1("lights", 1, "shining"), "twinkle")]
    L = line_of("lights", 2)
    ev += [(st, "nightdot%d" % k) for k, st in enumerate(L["wt"])]
    ev += [(spin_t(), "whirr"), (wt1("dreidel", 1, "twirling"), "swish"), (wt1("dreidel", 1, "whirling"), "swish")]
    ev += [(st, "wobble") for st in wobble_times()] + [(lands_t(), "thunk"), (lands_t() + 0.35, "coins")]
    ev += [(sizzle_t(), "sizzle")] + [(st, "flip") for st in flip_times()] + [(wt1("latkes", 1, "can"), "ding")]
    ev += [(plate_t(), "swish"), (top_t(), "plop")]
    ev += [(sugar_t(), "twinkle"), (friends_t(), "pop"), (friends_t() + 0.2, "pop")]
    ev += [(st, "whoosh") for st in share_times()] + [(st + 0.45, "chime") for st in share_times()]
    for k, st in enumerate(light_times()): ev.append((st, "light%d" % k))
    for th in THEMES: ev.append((hanuk_t(th), "twinkle"))
    oh = outro_hits()
    ev += [(oh["eight"], "rise"), (oh["lights"], "twinkle"), (oh["happy"], "pop"), (oh["you"], "rise")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(34)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def cimbalom(m, d=0.5):
        # bright hammered string: Karplus-Strong with little smoothing + a metallic partial
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(m + 5).uniform(-1, 1, L)
        y = np.zeros(nn); idx = 0
        for i in range(nn):
            y[i] = buf[idx]
            nxt = (idx + 1) % L
            buf[idx] = 0.996 * 0.5 * (buf[idx] + buf[nxt])
            idx = nxt
        t = T(d)
        y = y + 0.25 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 9)
        return y * np.clip((d - t) / 0.03, 0, 1)
    @functools.lru_cache(None)
    def ubass(m, d):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10)
        return y * env_ad(t, d, 0.006, 0.05) * (0.5 + 0.5 * np.exp(-t * 3.5))
    @functools.lru_cache(None)
    def clar(m, d, slide_from=None):
        t = T(d); f = midi_f(m)
        f0 = midi_f(slide_from) if slide_from else f
        fr = f + (f0 - f) * np.exp(-t * 18)
        fr = fr * (1 + 0.01 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 2.5))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.42 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph) + 0.08 * np.sin(7 * ph) + 0.05 * np.sin(2 * ph)
        br = np.convolve(np.random.default_rng(m).standard_normal(len(t)), np.ones(5) / 5, "same") * 0.05
        return (y + br) * np.minimum(1, t / 0.035) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def frame_drum(low=True):
        t = T(0.3); fr = (75 if low else 160) + 40 * np.exp(-t * 25)
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * (11 if low else 18))
        x = np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 60) * 0.25
        return y + x
    @functools.lru_cache(None)
    def tamb():
        t = T(0.16); x = np.random.default_rng(8).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        jing = np.sin(2 * np.pi * 6200 * t) * 0.3 + np.sin(2 * np.pi * 7900 * t) * 0.2
        return (x + jing) * np.minimum(1, t / 0.004) * np.exp(-t * 26)
    @functools.lru_cache(None)
    def clap():
        t = T(0.12); x = np.random.default_rng(11).standard_normal(len(t))
        x = np.convolve(x, np.ones(2) / 2, "same")
        e = np.exp(-t * 40) + 0.6 * np.exp(-np.maximum(0, t - 0.012) * 40) * (t > 0.012)
        return x * e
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
    def whirr(d=1.4):
        t = T(d); x = noise(d, 6, 21) * 2
        return x * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * np.minimum(1, t / 0.1) * np.clip((d - t) / 0.4, 0, 1) * 0.5
    def sizzle(d=2.2):
        t = T(d); x = noise(d, 1, 23)
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        crack = (np.random.default_rng(5).uniform(0, 1, len(t)) > 0.9993).astype(float) * 3
        return (x * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t) ** 2) + crack) * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.6, 0, 1)
    def thunk():
        t = T(0.2); return np.sin(2 * np.pi * 120 * t) * np.exp(-t * 25) + noise(0.2, 4, 2) * np.exp(-t * 40) * 0.5
    def fwip():
        t = T(0.18); x = noise(0.18, 3, 9)
        return x * np.sin(np.pi * t / 0.18) * 0.6

    CH = {"Dm": (50, 53, 57, 62), "Gm": (50, 55, 58, 62), "A7": (52, 55, 57, 61), "D": (50, 54, 57, 62)}
    RT = {"Dm": 38, "Gm": 43, "A7": 45, "D": 38}
    prog = ["Gm", "A7"] + ["Dm", "Gm", "A7", "D"] * 4 + ["Gm", "A7", "D"]
    for b, ch in enumerate(prog):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # oom-pah bass: root on 1, fifth on 3, walk notes on the 4th beat of refrain bars
            for off, iv in ((0, 0), (4, 7)):
                add(ubass(rt + iv, E * 1.8), t0 + off * E, 0.34)
            if role == 3:
                add(ubass(rt + 9, E * 0.9), t0 + 6 * E, 0.25); add(ubass(rt + 11, E * 0.9), t0 + 7 * E, 0.25)
            # cimbalom off-beat chords ("pah") on beats 2 and 4, light upbeats between
            for off in (2, 6):
                for j, m in enumerate(cm): add(cimbalom(m + 12, 0.4), t0 + off * E + j * 0.01, 0.055)
            for off in (1, 3, 5, 7):
                add(cimbalom(cm[(off // 2) % 4] + 24, 0.25), t0 + off * E, 0.035)
            if b >= 1:
                for k in (0, 4): add(frame_drum(True), t0 + k * E, 0.3)
                for k in (3,): add(frame_drum(False), t0 + k * E + E / 2, 0.12)
                for k in (2, 6): add(tamb(), t0 + k * E, 0.13)
                for k in range(8): add(tamb(), t0 + k * E + E / 2, 0.035)
            if role in (0, 1, 2) or b in (18, 19):
                ans = [(cm[3] + 12, 6, 0.5, None), (cm[2] + 12, 6.5, 0.5, None), (cm[3] + 12, 7, 0.9, cm[3] + 11)]
                for m, k, dd, sl in ans: add(clar(m, dd * 2 * E, sl), t0 + k * E, 0.05)
            if role == 3:
                # refrain: claps on every beat + rising cimbalom tremolo at the end of the bar
                for k in (0, 2, 4, 6): add(clap(), t0 + k * E, 0.12)
                for j in range(12):
                    m = [62, 66, 69, 74][j // 3] + 12
                    add(cimbalom(m, 0.18), t0 + 6 * E + j * E * 2 / 12, 0.04)
        else:
            for j, m in enumerate((50, 54, 57, 62, 66, 69, 74)): add(cimbalom(m + 12, 1.4), t0 + j * 0.045, 0.06)
            add(ubass(38, 1.6), t0, 0.32); add(frame_drum(True), t0, 0.3); add(tamb(), t0, 0.15)
            add(clar(N["D5"], 1.4, N["C#5"]), t0 + 0.15, 0.06)
    hook = [("D5", 0, 1), ("G5", 1, 1), ("A#5", 2, 2), ("A5", 4, 1), ("G5", 5, 1), ("A#5", 6, 1), ("A5", 7, 1),
            ("G5", 8, 1), ("F5", 9, 1), ("E5", 10, 2), ("C#5", 12, 1), ("E5", 13, 1), ("A5", 14, 2)]
    for m, k, dd in hook:
        add(clar(N[m], dd * E * 0.95, N[m] - 1 if dd == 2 else None), k * E, 0.08)
    for k in range(4):
        add(bell(N["D6"] + [0, 4, 7, 12][k], 0.6), TITLE_T[k], 0.07)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.16)
        elif kind == "chime": add(bell(N["A6"], 0.8), st, 0.09); add(bell(N["D7"], 0.8), st + 0.07, 0.07)
        elif kind == "rise":
            for j, m in enumerate((62, 66, 69, 74)): add(bell(m + 12, 0.6), st + j * 0.06, 0.08)
        elif kind == "twinkle":
            for j in range(6): add(bell(N["D7"] + [0, 2, 4, 7, 9, 12][j], 0.5), st + j * 0.045, 0.05)
        elif kind == "light":
            add(fwip(), st, 0.12); add(bell(N["A6"], 1.0), st + 0.03, 0.09)
        elif kind.startswith("light"):
            k = int(kind[5:])
            add(fwip(), st, 0.1); add(bell(N["D6"] + [0, 2, 4, 5, 7, 9, 11, 12][k], 0.9), st + 0.03, 0.09)
        elif kind.startswith("nightdot"):
            k = int(kind[8:]); add(bell(N["D6"] + [0, 2, 4, 5, 7, 9, 11][k], 0.4), st, 0.045)
        elif kind == "whirr": add(whirr(1.6), st, 0.12)
        elif kind == "swish": add(whoosh(0.35), st, 0.12)
        elif kind == "wobble": add(boing(200, 0.45), st, 0.12)
        elif kind == "thunk": add(thunk(), st, 0.22)
        elif kind == "coins":
            for j in range(5): add(bell(N["E7"] + [0, 3, 1, 4, 2][j], 0.25), st + j * 0.09, 0.05)
        elif kind == "sizzle": add(sizzle(2.4), st, 0.07)
        elif kind == "flip": add(whoosh(0.25), st, 0.12); add(boing(320, 0.3), st + 0.25, 0.08)
        elif kind == "ding": add(bell(N["A6"], 0.8), st, 0.08)
        elif kind == "plop": add(bloop(900, 300, 0.18), st, 0.18)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.13)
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

def flame(d, x, y, s, t, seed=0):
    fl = 1 + 0.13 * math.sin(t * 13 + seed * 2.1) + 0.06 * math.sin(t * 29 + seed)
    h = 36 * s * fl; w = 12 * s; tip = x + 3 * s * math.sin(t * 9 + seed)
    d.ellipse([x - w, y - w * 1.9, x + w, y], fill=(255, 140, 30))
    d.polygon([(x - w * 0.98, y - w * 1.05), (x + w * 0.98, y - w * 1.05), (tip, y - h)], fill=(255, 140, 30))
    w2 = w * 0.6
    d.ellipse([x - w2, y - w2 * 2.0, x + w2, y - 1], fill=(255, 225, 80))
    d.polygon([(x - w2 * 0.95, y - w2 * 1.2), (x + w2 * 0.95, y - w2 * 1.2), (tip, y - h * 0.72)], fill=(255, 225, 80))
    d.ellipse([x - w2 * 0.45, y - w2 * 1.3, x + w2 * 0.45, y - w2 * 0.2], fill=(255, 255, 230))

def slot_x(cx, sp, i):
    """i = 0..7, lit right to left."""
    k = [4, 3, 2, 1, -1, -2, -3, -4][i]
    return cx + k * sp

def draw_menorah(img, t, cx, top, sp, ltimes, sham_t, glow_on=True, col=MGOLD):
    """ltimes: 8 ignite times (index 0 = rightmost); sham_t: helper light time."""
    if glow_on:
        lit = [i for i in range(8) if t >= ltimes[i]]
        n = len(lit) + (1 if t >= sham_t else 0)
        if n: glow(img, cx, top - sp * 0.6, sp * (2.2 + 0.35 * n), (255, 205, 110), 22 + 9 * n)
    d = ImageDraw.Draw(img)
    w = max(3, int(sp * 0.17)); dk = darker(col, 50)
    for k in range(4, 0, -1):
        d.arc([cx - k * sp, top - k * sp, cx + k * sp, top + k * sp], 0, 180, fill=dk, width=w + 2)
        d.arc([cx - k * sp, top - k * sp, cx + k * sp, top + k * sp], 0, 180, fill=col, width=w)
    sy = top - sp * 0.9
    d.rectangle([cx - w * 0.6, sy, cx + w * 0.6, top + sp * 4.45], fill=col)
    d.polygon([(cx - sp * 0.35, top + sp * 4.3), (cx + sp * 0.35, top + sp * 4.3), (cx + sp * 1.7, top + sp * 4.95), (cx - sp * 1.7, top + sp * 4.95)], fill=col)
    d.rectangle([cx - sp * 1.75, top + sp * 4.9, cx + sp * 1.75, top + sp * 5.05], fill=dk)
    cups = [(slot_x(cx, sp, i), top, i) for i in range(8)] + [(cx, sy, -1)]
    for x, y, i in cups:
        d.polygon([(x - sp * 0.3, y - sp * 0.22), (x + sp * 0.3, y - sp * 0.22), (x + sp * 0.18, y + sp * 0.08), (x - sp * 0.18, y + sp * 0.08)], fill=lighter(col, 20))
        d.rectangle([x - sp * 0.32, y - sp * 0.27, x + sp * 0.32, y - sp * 0.2], fill=dk)
    for x, y, i in cups:
        st = sham_t if i < 0 else ltimes[i]
        if t >= st:
            q = ease_back(min(1, (t - st) / 0.3))
            flame(d, x, y - sp * 0.24, sp / 40 * 1.15 * q, t, i + 3)

# ---------------------------------------------------------------- dreidel
LETTERS = ["נ", "ג", "ה", "ש"]   # nun, gimel, hei, shin
LET_NAME = ["NUN", "GIMEL", "HEI", "SHIN"]
DCOL_A, DCOL_B, DCOL_P = (80, 145, 240), (55, 105, 205), (60, 118, 220)

@functools.lru_cache(None)
def he_glyph(i, size=110):
    f = ImageFont.truetype(FONT_HE, size)
    im = Image.new("RGBA", (size + 20, size + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text(((size + 20) / 2, (size + 40) / 2), LETTERS[i], font=f, fill=WHITE, anchor="mm",
                             stroke_width=4, stroke_fill=(30, 50, 130))
    return im.crop(im.getbbox())

def dreidel_img(ph):
    """dreidel standing upright on its point; point at (110, 320) of a 220x330 sprite. ph = face phase."""
    i = int(math.floor(ph)) % 4; p = ph - math.floor(ph)
    im = Image.new("RGBA", (220, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 35, 185, 72, 232
    xs = x0 + (x1 - x0) * (1 - p)
    d.polygon([(x0, y1), (x1, y1), (110, 322)], fill=DCOL_P)
    d.polygon([(xs, y1), (x1, y1), (110, 322)] if xs < 110 else [(xs, y1), (x1, y1), (110, 322)], fill=darker(DCOL_P, 25))
    d.rectangle([98, 12, 122, 76], fill=(235, 185, 70)); d.ellipse([92, 2, 128, 26], fill=(245, 200, 90))
    d.rectangle([x0, y0, xs, y1], fill=DCOL_A)
    d.rectangle([xs, y0, x1, y1], fill=DCOL_B)
    d.rectangle([x0, y0, x1, y0 + 10], fill=(245, 200, 90)); d.rectangle([x0, y1 - 10, x1, y1], fill=(245, 200, 90))
    for (a, b, li) in ((x0, xs, i), (xs, x1, (i + 1) % 4)):
        fw = b - a
        if fw > 14:
            g = he_glyph(li)
            gw = max(1, int(g.width * fw / (x1 - x0)))
            g2 = g.resize((gw, g.height), Image.LANCZOS)
            im.alpha_composite(g2, (int((a + b) / 2 - gw / 2), int((y0 + y1) / 2 - g.height / 2)))
    return im

def paste_dreidel(img, ph, x, floor, scale=1.0, tilt=0.0):
    spr = dreidel_img(ph)
    if scale != 1.0: spr = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.LANCZOS)
    px, py = 110 * scale, 322 * scale
    cv = Image.new("RGBA", (int(800 * scale), int(800 * scale)), (0, 0, 0, 0))
    ox, oy = cv.width / 2 - px, cv.height / 2 - py
    cv.alpha_composite(spr, (int(ox), int(oy)))
    if tilt: cv = cv.rotate(-tilt, resample=Image.BICUBIC, center=(cv.width / 2, cv.height / 2))
    comp(img, cv, x - cv.width / 2, floor - cv.height / 2)

def coin(d, x, y, r=22):
    d.ellipse([x - r, y - r * 0.9, x + r, y + r * 0.9], fill=(200, 140, 30))
    d.ellipse([x - r * 0.85, y - r * 0.8, x + r * 0.85, y + r * 0.7], fill=(250, 200, 60))
    d.ellipse([x - r * 0.5, y - r * 0.45, x + r * 0.5, y + r * 0.35], outline=(215, 160, 40), width=3)

# ---------------------------------------------------------------- latkes / pan / plate
def latke(d, x, y, rx=46, ry=16, done=False, squash=1.0):
    ry2 = max(2, ry * squash)
    base = (205, 140, 55) if done else (235, 195, 105)
    d.ellipse([x - rx - 3, y - ry2 - 2, x + rx + 3, y + ry2 + 3], fill=darker(base, 40))
    d.ellipse([x - rx, y - ry2, x + rx, y + ry2], fill=base)
    if ry2 > 6:
        rng = random.Random(int(x))
        for k in range(7):
            a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.3, 0.8)
            px, py = x + rx * r * math.cos(a), y + ry2 * r * math.sin(a)
            d.line([px - 7, py, px + 7, py + 1], fill=darker(base, 35), width=3)

def pan(d, x, y):
    d.rectangle([x + 150, y - 10, x + 320, y + 12], fill=(60, 55, 60))
    d.rounded_rectangle([x + 260, y - 14, x + 330, y + 16], 10, fill=(170, 60, 50))
    d.ellipse([x - 172, y - 54, x + 172, y + 54], fill=(70, 70, 80))
    d.ellipse([x - 158, y - 44, x + 158, y + 42], fill=(45, 45, 55))

def plate(d, x, y, rx=95, ry=26):
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(250, 250, 255), outline=(170, 190, 230), width=4)
    d.ellipse([x - rx * 0.65, y - ry * 0.6, x + rx * 0.65, y + ry * 0.6], outline=(200, 215, 245), width=3)

def apple(d, x, y, r=26):
    d.ellipse([x - r, y - r * 0.9, x + r, y + r * 0.9], fill=(225, 55, 60))
    d.line([x, y - r * 0.8, x + 4, y - r * 1.3], fill=(110, 70, 40), width=5)
    d.ellipse([x + 4, y - r * 1.4, x + r * 0.9, y - r * 0.95], fill=(90, 180, 80))

def sauce_dollop(d, x, y, s=1.0):
    d.ellipse([x - 30 * s, y - 14 * s, x + 30 * s, y + 10 * s], fill=(245, 222, 150))
    d.ellipse([x - 16 * s, y - 24 * s, x + 16 * s, y - 4 * s], fill=(250, 232, 170))

# ---------------------------------------------------------------- doughnuts (jelly doughnuts)
def doughnut(d, x, y, r=42):
    d.ellipse([x - r, y - r * 0.82, x + r, y + r * 0.82], fill=(190, 120, 55))
    d.ellipse([x - r * 0.96, y - r * 0.8, x + r * 0.96, y + r * 0.62], fill=(222, 155, 75))
    d.ellipse([x - r * 0.9, y - r * 0.15, x + r * 0.9, y + r * 0.25], fill=(245, 220, 170))
    rng = random.Random(int(x * 7 + y))
    d.ellipse([x - r * 0.85, y - r * 0.82, x + r * 0.85, y - r * 0.12], fill=(255, 252, 248))
    for k in range(8):
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0.2, 0.75)
        px, py = x + r * rr * math.cos(a), y - r * 0.45 + r * 0.3 * rr * math.sin(a)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(235, 230, 235))
    d.ellipse([x + r * 0.2, y - r * 0.18, x + r * 0.62, y + r * 0.2], fill=(210, 30, 60))
    d.ellipse([x + r * 0.3, y - r * 0.14, x + r * 0.44, y - r * 0.02], fill=(255, 120, 140))

# ---------------------------------------------------------------- backgrounds
def ground(d, y, col):
    d.rectangle([0, y, W, H], fill=col)

def wood_floor(d, y, col=(205, 150, 100)):
    d.rectangle([0, y, W, H], fill=col)
    for yy in range(y + 40, H, 60): d.line([0, yy, W, yy], fill=darker(col, 25), width=4)

def window_dusk(d, box, seed=1, frame=WHITE):
    x0, y0, x1, y1 = box
    sky = vgrad((40, 50, 140), (240, 150, 150), int(x1 - x0), int(y1 - y0))
    return sky

def paste_window(bg, box, seed=1, frame=WHITE, roofs=True):
    x0, y0, x1, y1 = box
    sky = vgrad((35, 45, 135), (235, 145, 150), x1 - x0, y1 - y0).convert("RGBA")
    sd = ImageDraw.Draw(sky)
    stars_field(sd, 26, (10, 10, x1 - x0 - 10, (y1 - y0) * 0.55), seed, 3.2)
    if roofs:
        rng = random.Random(seed)
        x = -20
        while x < x1 - x0:
            w = rng.uniform(90, 150); h = rng.uniform(60, 130)
            yb = y1 - y0
            sd.rectangle([x, yb - h, x + w, yb], fill=(70, 60, 120))
            sd.polygon([(x - 8, yb - h), (x + w + 8, yb - h), (x + w / 2, yb - h - 50)], fill=(60, 50, 105))
            if rng.random() < 0.8:
                sd.rectangle([x + w * 0.35, yb - h * 0.6, x + w * 0.6, yb - h * 0.3], fill=(255, 215, 120))
            x += w + rng.uniform(5, 20)
    bg.alpha_composite(sky, (x0, y0))
    d = ImageDraw.Draw(bg)
    d.rectangle([x0 - 18, y0 - 18, x1 + 18, y1 + 18], outline=frame, width=20)
    d.rectangle([(x0 + x1) / 2 - 6, y0, (x0 + x1) / 2 + 6, y1], fill=frame)

def bunting(d, y, cols=((70, 130, 235), (255, 255, 255)), sag=50, step=80):
    pts = [(x, y + sag * math.sin(math.pi * x / W)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(120, 120, 160), width=4)
    for k, x in enumerate(range(20, W, step)):
        yy = y + sag * math.sin(math.pi * x / W)
        d.polygon([(x - 30, yy), (x + 30, yy), (x, yy + 60)], fill=cols[k % len(cols)], outline=(150, 160, 200))

MEN_V1 = (745, 1000, 48)   # cx, base y, sp of the window menorah (top = base - 4.95 sp)
def men_top(base, sp): return base - sp * 4.95

@functools.lru_cache(None)
def background(theme):
    if theme == "intro":
        bg = vgrad((50, 75, 180), (150, 190, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        stars_field(d, 60, (0, 0, W, 1000), 3, 4)
        d.ellipse([-200, 1060, 1280, 1300], fill=(195, 210, 255))
        ground(d, 1150, (185, 200, 250))
        bunting(d, 560, sag=40)
    elif theme == "lights":
        bg = vgrad((195, 190, 240), (225, 215, 250)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(0, W, 90): d.line([x, 380, x, 1030], fill=(210, 205, 248), width=24)
        paste_window(bg, (495, 520, 1000, 980), 4)
        d = ImageDraw.Draw(bg)
        d.rectangle([470, 990, 1030, 1022], fill=(165, 110, 75)); d.rectangle([470, 1018, 1030, 1032], fill=(130, 85, 55))
        wood_floor(d, 1032)
        d.ellipse([60, 1150, 1020, 1300], fill=(120, 150, 230)); d.ellipse([110, 1165, 970, 1285], fill=(150, 180, 245))
    elif theme == "dreidel":
        bg = vgrad((255, 224, 150), (255, 238, 190)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(0, W, 120):
            for y in range(420, 900, 120):
                d.ellipse([x + 52, y + 52, x + 68, y + 68], fill=(255, 210, 120))
        paste_window(bg, (640, 540, 960, 800), 7)
        d = ImageDraw.Draw(bg)
        for sg, x in ((-1, 640), (1, 960)):
            d.polygon([(x, 520), (x - sg * 70, 520), (x - sg * 45, 840), (x, 820)], fill=(90, 140, 235))
        d.rectangle([600, 505, 1000, 525], fill=(150, 100, 65))
        d.rectangle([0, 900, W, 1090], fill=(120, 170, 240)); d.rectangle([0, 900, W, 925], fill=WHITE)
        # toy shelf
        d.rectangle([60, 640, 400, 660], fill=(160, 105, 65))
        for k, c in enumerate(((235, 80, 80), (80, 190, 120), (90, 140, 240))):
            d.rounded_rectangle([90 + k * 105, 560, 160 + k * 105, 640], 10, fill=c)
            d.text((125 + k * 105, 600), "ABC"[k], font=font(44, True), fill=WHITE, anchor="mm")
        wood_floor(d, 1090, (215, 170, 120))
        d.ellipse([170, 1105, 1000, 1290], fill=(70, 120, 225))
        for k in range(5):
            d.ellipse([170 + k * 50, 1105 + k * 22, 1000 - k * 50, 1290 - k * 22], outline=WHITE if k % 2 == 0 else (110, 160, 240), width=10)
    elif theme == "latkes":
        bg = vgrad((205, 240, 228), (220, 246, 236)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(0, W, 64): d.line([x, 380, x, 1000], fill=(185, 225, 212), width=3)
        for y in range(380, 1000, 64): d.line([0, y, W, y], fill=(185, 225, 212), width=3)
        paste_window(bg, (110, 500, 420, 760), 9)
        d = ImageDraw.Draw(bg)
        for x0 in range(560, W, 170):
            d.rounded_rectangle([x0, 430, x0 + 160, 650], 12, fill=(110, 160, 230), outline=(80, 125, 200), width=5)
            d.ellipse([x0 + 125, 600, x0 + 141, 616], fill=(240, 200, 90))
        # counter + cabinets + stove
        d.rectangle([380, 1000, W, 1250], fill=(110, 160, 230))
        for x0 in range(380, 600, 110): d.rectangle([x0 + 8, 1045, x0 + 102, 1240], outline=(80, 125, 200), width=5)
        d.rectangle([600, 1000, 1010, 1250], fill=(250, 250, 252))
        d.rounded_rectangle([640, 1085, 970, 1225], 16, fill=(60, 60, 75)); d.rounded_rectangle([660, 1100, 950, 1205], 12, fill=(255, 160, 80, 255))
        d.rounded_rectangle([660, 1100, 950, 1205], 12, fill=(90, 70, 80))
        for k in range(4): d.ellipse([650 + k * 90, 1040, 680 + k * 90, 1070], fill=(80, 80, 95))
        d.rectangle([370, 990, W, 1012], fill=(235, 235, 240))
        d.rectangle([0, 1250, W, H], fill=(240, 245, 255))
        for y in range(1250, H, 80):
            for x in range(((y - 1250) // 80) % 2 * 80, W, 160): d.rectangle([x, y, x + 80, y + 80], fill=(150, 185, 240))
    elif theme == "doughnuts":
        bg = vgrad((190, 215, 252), (215, 232, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(30, W, 110): d.rectangle([x, 380, x + 40, 1200], fill=(205, 225, 255))
        paste_window(bg, (90, 590, 380, 860), 11)
        d = ImageDraw.Draw(bg)
        bunting(d, 440, sag=60)
        wood_floor(d, 1200, (190, 140, 100))
        # table with blue cloth
        for x in (590, 1040): d.rectangle([x, 1080, x + 24, 1225], fill=(140, 95, 60))
        d.rectangle([540, 1012, W, 1045], fill=(90, 140, 230))
        for x in range(540, W, 60): d.ellipse([x, 1020, x + 60, 1100], fill=(90, 140, 230))
        for x in range(540, W, 60): d.ellipse([x + 22, 1070, x + 38, 1086], fill=WHITE)
        d.rectangle([540, 1005, W, 1018], fill=(110, 160, 240))
    elif theme == "outro":
        bg = vgrad((95, 105, 200), (190, 200, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        paste_window(bg, (230, 480, 850, 960), 13)
        d = ImageDraw.Draw(bg)
        d.rectangle([200, 965, 880, 995], fill=(165, 110, 75))
        bunting(d, 405, sag=30)
        wood_floor(d, 1100, (200, 150, 105))
        d.ellipse([40, 1150, 1040, 1300], fill=(120, 150, 230))
    return bg

# ---------------------------------------------------------------- label + menorah meter
MCX, MTOP, MSP = 540, 305, 36

def draw_meter(img, t):
    draw_menorah(img, t, MCX, MTOP, MSP, light_times(), shamash_t(), glow_on=True)
    d = ImageDraw.Draw(img)
    n = lit_count(t)
    outlined(d, (MCX + 250, MTOP + 90), f"{n}/8", font(46, True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    n = nidx(th); rf = refrain_t(th) - 0.1
    if t >= rf:
        q = ease_back(min(1, (t - rf) / 0.4)); txt, col, size = "HAPPY HANUKKAH!", YEL, 116
        lit = sum(1 for s in light_times() if s <= max(t, happy_times(th)[-1] + 0.01))
        sub = f"Light two more! {lit} of 8 lights"
    else:
        q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); txt, col, size = TNAME[th], lighter(TCOL[th], 20), 120
        sub = f"HANUKKAH FUN {n} of 4 · {TSUB[th]}"
    f = fit_font(d, txt, int(size * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 104), txt, f, col, stroke=DEEP, sw=11, anchor="mm")
    outlined(d, (540, 196), sub, fit_font(d, sub, 46, 990), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_meter(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"hanukkah": (255, 185, 60), "happy": (130, 210, 255), "dreidel": (255, 150, 200), "latkes": (255, 150, 200),
        "doughnuts": (255, 150, 200), "applesauce": (255, 150, 200), "bunny": (200, 170, 255), "chick": (255, 235, 110),
        "pip": (150, 205, 255), "light": (255, 245, 170), "lights": (255, 245, 170), "tonight": (255, 245, 170),
        "night": (255, 245, 170), "shining": (255, 245, 170), "eight": (255, 245, 170)}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lambda w: COLW.get(_key(w), YEL))

# ---------------------------------------------------------------- verse scenes
PX, PG, PS = 215, 1205, 0.9

def pip_refrain(t, th):
    """flip / joy / lift for Pip during the refrain."""
    hs = happy_times(th)
    flip = 150 if pulse(t, hs, 0.5) > 0 else (120 if t >= refrain_t(th) else None)
    return flip, t >= refrain_t(th), 45 * pulse(t, hs + [hanuk_t(th)], 0.45)

def refrain_fx(img, t, th, x=540, y=820):
    for k, st in enumerate(happy_times(th)):
        burst(img, t, st, "HAPPY!", x + [-160, 160][k % 2], y, (130, 210, 255), 0.7, 74)
    burst(img, t, hanuk_t(th), "HANUKKAH!", x, y - 80, YEL, 1.0, 96)
    twinkles(img, t, hanuk_t(th), (60, 560, 1020, 1150), 16, 1.6, 50 + nidx(th))
    for k, st in enumerate(light_times()):
        if st in happy_times(th):
            twinkles(img, t, st, (MCX - 200, MTOP - 80, MCX + 200, MTOP + 80), 6, 0.8, 70 + k)

def scene_lights(img, t):
    th = "lights"; cx, base, sp = MEN_V1; top = men_top(base, sp)
    lt = light_times(); sh = shamash_t()
    # warm room glow grows with each light
    n = lit_count(t) + (1 if t >= sh else 0)
    if n: glow(img, cx, top, 360 + 25 * n, (255, 200, 120), 18 + 6 * n)
    draw_menorah(img, t, cx, top, sp, lt, sh, glow_on=True)
    d = ImageDraw.Draw(img)
    # 8 nights strip on the left wall
    L = line_of(th, 2)
    tms = L["wt"] + [L["we"][-1] + 0.05]
    for k in range(8):
        x, y = 105 + (k % 4) * 92, 575 + (k // 4) * 100
        q = pop_in(t, tms[k], 0.35)
        if q <= 0.01:
            d.ellipse([x - 38, y - 38, x + 38, y + 38], outline=(170, 160, 220), width=4)
            continue
        r = 38 * min(1.15, q)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(60, 70, 160), outline=WHITE, width=4)
        d.ellipse([x - r * 0.55, y - r * 0.6, x + r * 0.45, y + r * 0.4], fill=(255, 235, 140))
        d.ellipse([x - r * 0.3, y - r * 0.75, x + r * 0.7, y + r * 0.25], fill=(60, 70, 160))
        outlined(d, (x + r * 0.35, y + r * 0.35), str(k + 1), font(max(10, int(34 * min(1, q))), True), WHITE, stroke=DEEP, sw=4, anchor="mm")
    burst(img, t, L["we"][-1] + 0.1, "8 NIGHTS!", 250, 740, YEL, 0.8, 72)
    # Pip
    flip, joy, lift = None, False, 0
    if pulse(t, [sh], 0.9) > 0: flip, joy = 120, True
    if t >= refrain_t(th): flip, joy, lift = pip_refrain(t, th)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift)
    burst(img, t, sh, "TONIGHT!", 760, 640, YEL, 0.9, 80)
    for st in word_times(th, 1, "shining"):
        twinkles(img, t, st, (500, 560, 1000, 980), 14, 1.4, 21)
        burst(img, t, st, "SHINE!", 760, 640, (255, 245, 170), 0.9, 80)
    burst(img, t, wt1(th, 1, "festival"), "FESTIVAL OF LIGHTS!", 560, 1120, WHITE, 1.6, 62)
    refrain_fx(img, t, th, 700, 790)
    draw_label(img, t, th)

DX, DF, DS = 575, 1172, 0.85
def dreidel_state(t):
    s0, ln = spin_t(), lands_t()
    wb = wobble_times(); w0 = wb[0] if wb else ln - 1
    def ph_raw(tt):
        if tt <= s0: return 0.0
        a = min(tt, w0) - s0; ph = 7.0 * a
        if tt > w0:
            b = min(tt, ln) - w0; dur = max(0.1, ln - w0)
            ph += 7.0 * b - 0.5 * (7.0 - 1.2) * b * b / dur
        return ph
    pl = ph_raw(ln); target = math.ceil((pl - 1) / 4) * 4 + 1
    off = target - pl
    ph = ph_raw(t) + (off if t > s0 else 1.0)
    x, y = DX, DF
    a = window_amt(t, s0 + 0.25, line_e("dreidel", 1), 0.4)
    if a > 0:
        w = (t - s0) * 2.2
        x += 85 * math.sin(w) * a; y += 16 * math.cos(w) * a
    if t < s0: tilt = 0.0
    elif t < w0: tilt = 3.5 * math.sin(t * 22)
    elif t < ln: tilt = (6 + 20 * (t - w0) / max(0.1, ln - w0)) * math.sin(t * 9)
    else: tilt = 78 * smooth((t - ln) / 0.3) + 6 * pulse(t, [ln + 0.3], 0.35)
    return ph, x, y, tilt

COIN_POT = [(612, 1258), (650, 1252), (690, 1260), (632, 1236), (672, 1238)]
COIN_PIP = [(375, 1262), (412, 1262), (393, 1240), (393, 1218), (393, 1196)]
def scene_dreidel(img, t):
    th = "dreidel"
    s0, ln = spin_t(), lands_t()
    ph, x, y, tilt = dreidel_state(t)
    spinning = s0 <= t < ln
    shadow(img, x, y + 4, 120, 1.0)
    if spinning:
        d = ImageDraw.Draw(img)
        for k in range(3):
            a0 = (t * 720 + k * 120) % 360
            d.arc([x - 140, y - 250, x + 140, y - 120], a0, a0 + 70, fill=(255, 255, 255), width=6)
    paste_dreidel(img, ph, x, y, DS, tilt)
    d = ImageDraw.Draw(img)
    # chocolate coins (gelt): pot in front, hop to Pip after the dreidel lands on gimel
    c0 = ln + 0.35
    for k in range(5):
        (sx, sy), (ex, ey) = COIN_POT[k], COIN_PIP[k]
        q = smooth((t - c0 - k * 0.09) / 0.45)
        cx_ = sx + (ex - sx) * q; cy_ = sy + (ey - sy) * q - 170 * math.sin(math.pi * q)
        coin(d, cx_, cy_)
    # Bunny watches from the rug
    bh = 30 * pulse(t, [ln, *happy_times(th)], 0.45)
    draw_bunny(img, t, 935, 1215, 0.78, "up" if (t >= ln and t < ln + 1.0) or t >= refrain_t(th) else "down", bh)
    flip, joy, lift = None, False, 0
    if pulse(t, [s0], 0.6) > 0: flip = 60
    if ln <= t < ln + 1.0: flip, joy = 150, True
    if t >= refrain_t(th): flip, joy, lift = pip_refrain(t, th)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift)
    burst(img, t, s0, "SPIN!", 580, 760, PIPC, 0.8, 90)
    for w, txt in (("round", "ROUND!"), ("twirling", "TWIRL!"), ("whirling", "WHIRL!")):
        for k, st in enumerate(word_times(th, 0, w) + word_times(th, 1, w)):
            burst(img, t, st, txt, 560 + (k % 2) * 180 - 90, 720, (255, 150, 200), 0.7, 72)
    for k, st in enumerate(wobble_times()):
        burst(img, t, st, "WOBBLE!", 470 + k * 230, 760, (255, 180, 80), 0.7, 70)
    if t >= ln + 0.2:
        q = ease_back(min(1, (t - ln - 0.2) / 0.35))
        if t < refrain_t(th) + 1.8:
            outlined(d, (730, 975), "GIMEL!", font(max(10, int(80 * q)), True), YEL, stroke=DEEP, sw=9, anchor="mm")
            g = he_glyph(1, 90)
            comp(img, g, 535 - g.width / 2, 975 - g.height / 2)
    refrain_fx(img, t, th, 600, 800)
    draw_label(img, t, th)

PAN = (790, 990)
LAT_PAN = [(715, 990), (800, 978), (865, 1000)]
PLATE = (480, 1000)
LAT_PLATE = [(480, 990), (482, 972), (478, 954)]
def scene_latkes(img, t):
    th = "latkes"
    d = ImageDraw.Draw(img)
    sz, pt, tp = sizzle_t(), plate_t(), top_t()
    plate(d, *PLATE)
    apple(d, 400, 975, 22)
    # burner glow under the pan
    g = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([PAN[0] - 120, PAN[1] + 20, PAN[0] + 120, PAN[1] + 52], fill=(255, int(120 + 40 * g), 60))
    pan(d, *PAN)
    flips = flip_times() + [wt1(th, 1, "yes")]
    for k in range(3):
        sx, sy = LAT_PAN[k]; ex, ey = LAT_PLATE[k]
        done = t >= flips[k] + 0.3 if k < len(flips) else False
        m0 = pt + k * 0.18
        if t >= m0:
            q = smooth((t - m0) / 0.5)
            x = sx + (ex - sx) * q; y = sy + (ey - sy) * q - 200 * math.sin(math.pi * q)
            latke(d, x, y, 46, 16, True)
            continue
        y = sy; sq = 1.0
        if k < len(flips) and flips[k] <= t < flips[k] + 0.6:
            q = (t - flips[k]) / 0.6
            y = sy - 230 * math.sin(math.pi * q); sq = abs(math.cos(math.pi * q * 1.0))
            done = q > 0.5
        latke(d, sx, y, 46, 16, done, sq)
    # sizzle: oil bubbles + steam while frying
    if sz <= t < pt:
        rng = random.Random(int(t * 12))
        for k in range(10):
            bx, by = PAN[0] + rng.uniform(-140, 140), PAN[1] + rng.uniform(-30, 30)
            r = rng.uniform(3, 7); d.ellipse([bx - r, by - r, bx + r, by + r], outline=(255, 240, 200), width=2)
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            sx = PAN[0] - 80 + k * 80 + 18 * math.sin(t * 3 + k); sy = PAN[1] - 60 - 200 * ph
            r = 22 + 20 * ph
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, int(110 * (1 - ph))))
            img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
    burst(img, t, sz, "SIZZLE!", 760, 760, (255, 170, 60), 1.0, 84)
    for k, st in enumerate(flips[:2]): burst(img, t, st, "FLIP!", 700 + k * 170, 700, (255, 150, 200), 0.7, 80)
    # applesauce: spoon appears over the plate and drops a dollop on "top"
    if pt + 0.5 <= t < tp + 0.9:
        a = window_amt(t, pt + 0.5, tp + 0.6, 0.2)
        tilt = smooth((t - tp + 0.15) / 0.2) if t >= tp - 0.15 else 0
        sx, sy = PLATE[0] + 40, 790
        ang = -0.4 - 0.9 * tilt
        ex, ey = sx + 130 * math.cos(ang), sy + 130 * math.sin(ang)
        if a > 0:
            d.line([sx, sy, ex, ey], fill=(190, 195, 210), width=12)
            d.ellipse([sx - 34, sy - 18, sx + 34, sy + 18], fill=(200, 205, 220))
            if tilt < 0.6: sauce_dollop(d, sx, sy - 6, 0.8)
    if t >= tp + 0.05:
        q = min(1, (t - tp - 0.05) / 0.25)
        y = 800 + (LAT_PLATE[2][1] - 14 - 800) * q * q
        sauce_dollop(d, PLATE[0], y, 1.0)
    burst(img, t, tp + 0.3, "YUM!", 520, 760, YEL, 0.9, 84)
    flip, joy, lift = None, False, 0
    cn = wt1(th, 1, "can")
    if cn <= t < cn + 0.8: flip, joy, lift = 150, True, 30 * pulse(t, [cn], 0.45)
    if tp + 0.3 <= t < tp + 1.0: joy = True
    if t >= refrain_t(th): flip, joy, lift = pip_refrain(t, th)
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift)
    burst(img, t, cn, "YES WE CAN!", 330, 700, (130, 210, 255), 0.9, 66)
    refrain_fx(img, t, th, 640, 780)
    draw_label(img, t, th)

DN = [(650, 990), (720, 990), (790, 990), (720, 935)]
BUNX, CHX = 935, 470
def scene_doughnuts(img, t):
    th = "doughnuts"
    d = ImageDraw.Draw(img)
    plate(d, 720, 1010, 135, 30)
    fr = friends_t(); sh = share_times(); hs = happy_times(th)
    flights = {2: (sh[0], (BUNX, 1100)), 0: (sh[1], (CHX + 8, 1215 - 0.72 * 210 * 0.5)),
               3: (hs[0] - 0.1, (PX + 110, PG - 215))}
    held = []
    for k in (0, 1, 2, 3):
        x, y = DN[k]
        if k in flights and t >= flights[k][0]:
            t0, (ex, ey) = flights[k]
            q = smooth((t - t0) / 0.45)
            if q >= 1: held.append((ex, ey)); continue
            x, y = x + (ex - x) * q, y + (ey - y) * q - 160 * math.sin(math.pi * q)
            held.append((x, y)); continue
        doughnut(d, x, y)
    # sugar dust
    sg = sugar_t()
    if sg <= t < sg + 1.4:
        rng = random.Random(5); q = (t - sg) / 1.4
        for k in range(30):
            px = 720 + rng.uniform(-150, 150); py = 760 + rng.uniform(0, 120) + 260 * q
            r = rng.uniform(2, 5); d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))
    burst(img, t, sg, "SWEET!", 760, 740, (255, 150, 200), 0.9, 84)
    # friends arrive
    if t >= fr:
        q = smooth((t - fr) / 0.5)
        bx = 1180 + (BUNX - 1180) * q
        hop = 34 * abs(math.sin(math.pi * min(1, (t - fr) / 0.5) * 2)) + 30 * pulse(t, hs, 0.45)
        draw_bunny(img, t, bx, 1215, 0.8, "hold" if t >= sh[0] + 0.4 else ("up" if t >= refrain_t(th) else "down"), hop)
    if t >= fr + 0.2:
        q = pop_in(t, fr + 0.2, 0.4)
        draw_chick(img, t, CHX, 1218, 0.72 * min(1.1, q), t >= refrain_t(th), 26 * pulse(t, [fr + 0.2] + hs, 0.45))
    flip, joy, lift = None, False, 0
    if t >= hs[0] + 0.3: flip = 60
    if t >= refrain_t(th):
        flip, joy, lift = pip_refrain(t, th)
        if t >= hs[0] + 0.3 and pulse(t, hs, 0.5) == 0: flip = 60
    r0, _ = draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=joy, lift=lift)
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(held):
        if i == len(held) - 1 and len(held) == 3 and t >= hs[0] + 0.35:
            y = PG - 215 + r0
        doughnut(d, x, y, 34)
    burst(img, t, fr, "FRIENDS!", 760, 720, (200, 170, 255), 0.9, 80)
    burst(img, t, wt1(th, 1, "eat"), "TIME TO EAT!", 600, 760, YEL, 0.9, 72)
    for k, st in enumerate(sh):
        burst(img, t, st + 0.3, "FOR YOU!", [870, 480][k], 760, (255, 150, 200), 0.8, 70)
        if t >= st + 0.45: hearts_up(img, t, st + 0.45, [BUNX, CHX][k], 1050, 1.2, 4, 80 + k)
    refrain_fx(img, t, th, 640, 760)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro / outro
ICONS = [("menorah", 650, 800), ("dreidel", 905, 800), ("latkes", 650, 1060), ("doughnut", 905, 1060)]
ICON_NAME = {"menorah": "LIGHTS", "dreidel": "DREIDEL", "latkes": "LATKES", "doughnut": "DOUGHNUTS"}
def draw_icon(img, t, kind, x, y, q):
    d = ImageDraw.Draw(img)
    r = 108 * q
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(120, 160, 240), width=max(1, int(7 * q)))
    if q < 0.6: return
    if kind == "menorah":
        draw_menorah(img, t, x, y - 30, 20, [0] * 8, 0, glow_on=False)
    elif kind == "dreidel":
        paste_dreidel(img, 1 + 6 * t, x, y + 58, 0.45, 6 * math.sin(t * 5))
    elif kind == "latkes":
        plate(d, x, y + 25, 80, 22)
        for k in range(3): latke(d, x, y + 15 - k * 16, 40, 14, True)
        sauce_dollop(d, x, y - 30, 0.7)
    elif kind == "doughnut":
        doughnut(d, x - 30, y + 20, 36); doughnut(d, x + 30, y + 20, 36); doughnut(d, x, y - 25, 36)
    outlined(ImageDraw.Draw(img), (x, y + 88), ICON_NAME[kind], font(30, True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    twinkle_field(img, t, 0.7)
    for k, (kind, x, y) in enumerate(ICONS):
        q = pop_in(t, 0.3 + k * 0.28, 0.4)
        if q > 0.01: draw_icon(img, t, kind, x, y - 12 * pulse(t, [TITLE_T[min(k, 3)]], 0.4), min(1.08, q))
    d = ImageDraw.Draw(img)
    outlined(d, (540, 190), "HAPPY", fit_font(d, "HAPPY", int(150 * sc), 1000), (140, 210, 255), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 345), "HANUKKAH!", fit_font(d, "HANUKKAH!", int(175 * sc), 1010), YEL, stroke=DEEP, sw=15, anchor="mm")
    outlined(d, (540, 480), "with Pip!", fit_font(d, "with Pip!", 70, 900), WHITE, stroke=(40, 60, 160), sw=8, anchor="mm")
    flip = 120 if t >= TITLE_T[1] else None
    draw_pip(img, t, PX, PG, PS, flip_override=flip, joy=t >= TITLE_T[3], lift=30 * pulse(t, [TITLE_T[3]], 0.45))
    twinkles(img, t, TITLE_T[3], (120, 560, 960, 1000), 12, 1.6, 5)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lambda w: COLW.get(_key(w), YEL))

OUT_MEN = (540, 960, 44)
def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    cx, base, sp = OUT_MEN; top = men_top(base, sp)
    glow(img, cx, top, 420 + 40 * pulse(t, [oh["eight"], oh["lights"]], 0.6), (255, 205, 120), 80)
    draw_menorah(img, t, cx, top, sp, [-1] * 8, -1, glow_on=False)
    d = ImageDraw.Draw(img)
    if t >= oh["eight"] and t < end_t:
        q = ease_back(min(1, (t - oh["eight"]) / 0.35))
        outlined(d, (cx + 330, top + 30), "8", font(max(10, int(150 * q)), True), YEL, stroke=DEEP, sw=12, anchor="mm")
    hp = 36 * pulse(t, [oh["happy"], oh["hanukkah"], oh["you"]], 0.45)
    draw_chick(img, t, 560, 1232, 0.75, t >= oh["happy"], hp)
    draw_bunny(img, t, 835, 1225, 0.82, "up" if t >= oh["happy"] else "down", hp)
    fin = t >= oh["happy"]
    draw_pip(img, t, 280, 1225, 0.88, flip_override=150 if fin and t < end_t + 2 else (120 if t >= end_t else None), joy=fin,
             lift=36 * pulse(t, [oh["eight"], oh["happy"], oh["you"]], 0.45))
    d = ImageDraw.Draw(img)
    CONF = [(90, 150, 255), WHITE, (255, 205, 60), (190, 210, 255)]
    global CONF_COLS
    CONF_COLS = CONF
    confetti(img, t, oh["happy"], 2.6, 42, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    twinkles(img, t, oh["lights"], (200, 500, 880, 960), 16, 1.6, 121)
    if t >= oh["you"]: hearts_up(img, t, oh["you"], 540, 1050, 1.5, 6, 131, (255, 150, 190))
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 130), "HAPPY HANUKKAH!", fit_font(d, "HAPPY HANUKKAH!", int(116 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 250), "Great singing!", fit_font(d, "Great singing!", int(76 * (0.6 + 0.4 * q)), 960), (150, 215, 255), stroke=DEEP, sw=9, anchor="mm")
        outlined(d, (540, 345), "lights · dreidel · latkes · doughnuts", fit_font(d, "lights · dreidel · latkes · doughnuts", 50, 980), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"lights": scene_lights, "dreidel": scene_dreidel, "latkes": scene_latkes, "doughnuts": scene_doughnuts}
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
