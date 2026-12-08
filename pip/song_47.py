"""Sing with Pip #47 — "Stop, Look, Listen with Pip!" — original ROUTINE song: crossing the road safely, in 4 steps.
Original rhyme, original tune (C major, 72 BPM, "toy marching band": parade bass drum on 1 + 3, snare with flams and
end-of-phrase rolls, light crash cymbals, baritone-horn oom-pah (root on 1 + 3, chord on 2 + 4), bell-lyre answer licks and
a fife counter-line; intro hook = crossing-guard whistle peeps, a snare roll crescendo, a friendly car "beep beep" and a
brass fanfare C-E-G-C). Verses I-IV-V-I (C-F-G-C, marching cadence); intro IV-V, outro IV-V-I.
Format: ROUTINE in 4 STEPS (no refrain). Step 1 hold Grandpa's hand + walk, don't run, on the path;
step 2 stop at the kerb (feet still, cars zoom past, wait until the road is clear, red WAIT hand);
step 3 look this way, look that way, look again, listen with your ears (sound rings), quiet road;
step 4 green man shines, walk across the zebra crossing steady and slow, keep looking, safe and sound
(Bunny is the crossing guard with a round STOP sign; a car waits at the line).
NEW top device: SAFETY STEPS zebra-stripe board with 4 road-sign icons (holding hands / stop hand / eye + ear / green
walking man) that light up and get a green tick as each step ends; a mini traffic light on the board turns red → amber → green.
Grandpa Penguin (from #41) is the grown-up. Pip identical to video #1.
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
ASPH, ASPH_D, KERB = (92, 98, 112), (78, 84, 98), (200, 196, 190)
PAVE, PAVE_D = (226, 214, 196), (205, 192, 172)
SIGG = (60, 220, 110)
THEMES = ["hold", "stop", "look", "cross"]
TNAME = {"hold": "STEP 1: HOLD HANDS", "stop": "STEP 2: STOP!", "look": "STEP 3: LOOK & LISTEN",
         "cross": "STEP 4: CROSS SAFELY"}
TSUB = {"hold": ("Hold a grown-up's hand!", "Walk, don't run!"), "stop": ("Stop at the kerb!", "Wait for the road to be clear!"),
        "look": ("Look left and right!", "Listen for cars!"), "cross": ("Green man? Let's go!", "Keep looking as you cross!")}
TCOL = {"hold": (255, 140, 190), "stop": (255, 90, 80), "look": (255, 200, 40), "cross": (80, 215, 120)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["C5", "E5", "G5", "E5", "G5", "A5", "G5"]
M2 = ["A5", "F5", "A5", "C6", "A5", "G5", "F5"]
M3 = ["D5", "G5", "B5", "D6", "B5", "A5", "G5"]
M4 = ["E5", "G5", "F5", "D5", "B4", "D5", "C5"]
MO1 = ["F5", "A5", "C6", "A5", "F5", "A5", "C6"]
MO2 = ["D6", "B5", "G5", "B5", "D6", "B5", "C6"]

VERSES = [
    ("hold", ["Time to cross the road to-day,", "Hold Grand-pa's hand, that's the way!",
              "Walk, don't run, and stay with me,", "On the path is where we'll be!"]),
    ("stop", ["At the kerb we stop, stop, stop!", "Feet stay still, no hop, hop, hop!",
              "Cars go zoom, so wait right here,", "Wait un-til the road is clear!"]),
    ("look", ["Look this way and look that way,", "Look once more, no cars? Hoo-ray!",
              "Lis-ten with your lit-tle ears,", "Qui-et road, no car is near!"]),
    ("cross", ["Green man shines, it's time to go,", "Walk a-cross, stead-y and slow,",
               "Keep on look-ing, side to side,", "Safe and sound, we cross with pride!"]),
]
OUTRO = ["Stop and look and lis-ten too,", "Safe-ty steps for me and you!"]
TITLE_WORDS = ["Cross", "the", "road", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("hold", 2, 6), ("stop", 6, 10), ("look", 10, 14), ("cross", 14, 18), ("outro", 18, 21)]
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
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)

def outro_hits():
    return dict(stop=wt1("outro", 0, "stop"), look=wt1("outro", 0, "look"), listen=wt1("outro", 0, "listen"),
                safety=wt1("outro", 1, "safety"), me=wt1("outro", 1, "me"), you=wt1("outro", 1, "you"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def hold_steps():
    a, b = wt1("hold", 2, "walk"), line_e("hold", 3)
    return [a + k * 2 * E for k in range(int((b - a) / (2 * E)) + 1)]

def cross_steps():
    a, b = wt1("cross", 1, "walk"), line_e("cross", 3) - 0.2
    return [a + k * 2 * E for k in range(int((b - a) / (2 * E)) + 1)]

def car_passes():
    """(start, dir, colour index, lane) for cars zooming past in step 2 (behind the kerb)."""
    z = wt1("stop", 2, "zoom")
    return [(wt1("stop", 2, "cars") - 0.5, 1, 0, 0), (z - 0.1, -1, 1, 1), (wt1("stop", 2, "wait") + 0.1, 1, 2, 0),
            (wt1("stop", 3, "wait") - 0.1, -1, 3, 1)]
CAR_DUR = 1.25

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((done_t(th), "tick"))
    ev += [(st, "step") for st in hold_steps()] + [(st, "step") for st in cross_steps()]
    ev += [(wt1("hold", 1, "hand"), "clasp"), (wt1("hold", 1, "way"), "chime"), (wt1("hold", 2, "run"), "whistle"),
           (wt1("hold", 3, "path"), "chimes")]
    ev += [(st, "stomp") for st in word_times("stop", 0, "stop")]
    ev += [(st, "hop") for st in word_times("stop", 1, "hop")]
    ev += [(st + CAR_DUR * 0.3, "vroom") for st, *_ in car_passes()]
    ev += [(wt1("stop", 2, "zoom") + 0.6, "horn"), (wt1("stop", 3, "clear"), "chime")]
    ev += [(wt1("look", 0, "look"), "swish"), (wt1("look", 0, "look", 1), "swish"), (wt1("look", 1, "look"), "swish"),
           (wt1("look", 1, "hooray"), "chimes"), (wt1("look", 2, "ears"), "rings"), (wt1("look", 3, "quiet"), "shh"),
           (wt1("look", 3, "near"), "chime")]
    ev += [(wt1("cross", 0, "green") - 0.15, "click"), (wt1("cross", 0, "shines"), "crossbeep"), (wt1("cross", 0, "go"), "whistle"),
           (wt1("cross", 2, "side"), "swish"), (wt1("cross", 2, "side", 1), "swish"), (wt1("cross", 3, "pride"), "chimes")]
    oh = outro_hits()
    ev += [(oh["stop"], "stomp"), (oh["look"], "swish"), (oh["listen"], "rings"), (oh["you"], "chimes")]
    return ev
# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(47)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def horn(m, d=0.3):
        # baritone horn: warm brassy additive tone, slow-ish attack with a brighter blat, gentle vibrato
        t = T(d); f = midi_f(m) * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(f) / SR
        br = 0.6 + 0.4 * np.exp(-t * 14)
        y = sum(np.sin(ph * h) * a * (br if h > 2 else 1) for h, a in ((1, 1.0), (2, 0.7), (3, 0.5), (4, 0.32), (5, 0.2), (6, 0.12)))
        return y * np.minimum(1, t / 0.025) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def lyre(m, d=0.9):
        # bell lyre (marching glockenspiel): bright bar + strong 2.76 partial
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)
                + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)) * np.exp(-t * 3.2) * np.minimum(1, t * 900)
    def fife(m, d):
        t = T(d); f = midi_f(m) * (1 + 0.006 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.2))
        ph = 2 * np.pi * np.cumsum(f) / SR
        br = np.convolve(rng.standard_normal(len(t)), np.ones(5) / 5, "same") * 0.08
        return (np.sin(ph) + 0.12 * np.sin(2 * ph) + br) * env_ad(t, d, 0.03, 0.05)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def pad(ms, d):
        t = T(d); y = np.zeros(len(t))
        for m in ms:
            f = midi_f(m)
            for dt in (-0.003, 0.003):
                ph = 2 * np.pi * f * (1 + dt) * t
                y += np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.2 + np.sin(3 * ph) * 0.1
        return y * np.minimum(1, t / 0.3) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def snare(acc=1.0):
        t = T(0.16); x = np.random.default_rng(31).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
        return (x * 0.8 * np.exp(-t * 22) + body * 0.6) * acc
    @functools.lru_cache(None)
    def bass_drum():
        t = T(0.45); fr = 48 + 40 * np.exp(-t * 18)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6) + np.random.default_rng(3).standard_normal(len(t)) * 0.05 * np.exp(-t * 40)
    @functools.lru_cache(None)
    def cymbal(d=1.2):
        t = T(d); x = np.random.default_rng(9).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def wblock(f=1300):
        t = T(0.08)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 60)
    def roll(st, d, g0, g1):
        k = int(d / (E / 4))
        for j in range(k):
            add(snare(1.0), st + j * E / 4, g0 + (g1 - g0) * j / max(1, k - 1))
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
        t = T(d); x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(6) / 6, "same")
        return x * np.sin(np.pi * t / d) ** 1.5 * 0.5
    def sq(f, d):
        t = T(d)
        return np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.015, 0, 1)
    def car_horn(st, g=0.05):
        for k in range(2):
            add(sq(370, 0.16) + sq(466, 0.16), st + k * 0.22, g)
    def vroom(d=0.9):
        # friendly toy-car pass: buzzy engine with a doppler pitch drop + tyre hiss
        t = T(d); fr = 95 + 45 * (1 - 1 / (1 + np.exp(-(t - d / 2) * 9)))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.3
        y = np.convolve(y, np.ones(6) / 6, "same")
        return (y + np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, "same") * 0.5) * np.sin(np.pi * t / d) ** 2
    def whistle(st, g=0.05, n_=2):
        for k in range(n_):
            t = T(0.16); f = 2600 * (1 + 0.05 * np.sign(np.sin(2 * np.pi * 28 * t)))
            add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.16, 0.01, 0.03), st + k * 0.22, g)
    def chimes_up(st, g=0.035):
        for j, m in enumerate([84, 88, 91, 96, 100]): add(bell(m, 1.1), st + j * 0.06, g)

    CH = {"C": (60, 64, 67), "F": (60, 65, 69), "G": (59, 62, 67)}
    RT = {"C": 36, "F": 41, "G": 43}
    prog_ = ["F", "G"] + ["C", "F", "G", "C"] * 4 + ["F", "G", "C"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # baritone-horn oom-pah: root on 1, fifth on 3, chord off-beats on 2 + 4
            for k, iv in ((0, 0), (4, 7)):
                if b == 0: continue
                add(horn(rt + 12 + iv, 0.42), t0 + k * E, 0.13)
            for k in (2, 6):
                for j, m in enumerate(cm): add(horn(m, 0.28), t0 + k * E + j * 0.006, 0.035)
            add(pad(cm, BAR + 0.3), t0, 0.008)
            if b >= 1:
                add(bass_drum(), t0, 0.32); add(bass_drum(), t0 + 4 * E, 0.24)
                # march snare: accents on 2 + 4, ghost 8ths, flam on 4
                for k in range(8):
                    g = 0.16 if k in (2, 6) else 0.045
                    add(snare(1.0), t0 + k * E, g)
                add(snare(1.0), t0 + 6 * E - 0.025, 0.06)
                if role == 3 or b in (1, 17):
                    roll(t0 + 6 * E, 2 * E, 0.03, 0.13)
                if role == 0 or b == 18:
                    add(cymbal(1.3), t0, 0.06)
            if role in (1, 3) or b == 18:
                ans = [cm[0] + 24, cm[1] + 24, cm[2] + 24, cm[1] + 36] if role == 1 else [cm[2] + 24, cm[1] + 24, cm[0] + 24]
                for j, m in enumerate(ans): add(lyre(m, 0.8), t0 + 6 * E + j * (E * 0.5), 0.05)
            if b >= 18 or role == 2:
                # fife counter-line held through the bar
                fl = [cm[2] + 12, cm[1] + 24, cm[2] + 12]
                for j, m in enumerate(fl): add(fife(m, E * 2.6), t0 + j * E * 2.67, 0.03)
        else:
            for j, m in enumerate((48, 52, 55, 60, 64, 67)): add(horn(m, 1.4), t0 + j * 0.03, 0.06)
            add(bass_drum(), t0, 0.35); add(cymbal(1.8), t0, 0.08)
            add(pad((60, 64, 67), 2.0), t0, 0.02)
            for j, m in enumerate((84, 88, 91, 96)): add(lyre(m, 1.2), t0 + 0.1 + j * 0.08, 0.05)
    # intro hook: crossing-guard whistle peeps, snare roll crescendo, friendly car beep beep, brass fanfare C-E-G-C
    whistle(0.05, 0.06, 2)
    roll(0.5, 0.6, 0.02, 0.14)
    car_horn(0.35, 0.035)
    for j, m in enumerate(("C4", "E4", "G4", "C5")):
        add(horn(N[m], 0.35 if j < 3 else 0.7), 1.15 + j * 0.16, 0.12)
        add(horn(N[m] + 12, 0.35 if j < 3 else 0.7), 1.15 + j * 0.16, 0.05)
    add(cymbal(1.2), 1.15 + 3 * 0.16, 0.06)
    for k in range(len(TITLE_T)):
        add(lyre(N["C6"] + [0, 4, 7, 12, 16][k], 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.1)
        elif kind == "tick":
            add(lyre(N["G6"], 0.8), st, 0.07); add(lyre(N["C7"], 0.9), st + 0.09, 0.07)
        elif kind == "step": add(wblock(900), st, 0.05)
        elif kind == "chime": add(bell(N["G6"], 0.8), st, 0.05); add(bell(N["C7"], 0.8), st + 0.07, 0.045)
        elif kind == "chimes": chimes_up(st, 0.03)
        elif kind == "clasp": add(bloop(400, 900, 0.14), st, 0.07); add(bell(N["E7"], 0.6), st + 0.08, 0.03)
        elif kind == "whistle": whistle(st, 0.035, 2)
        elif kind == "stomp": add(bass_drum(), st, 0.22); add(snare(1.0), st, 0.06)
        elif kind == "hop": add(boing(240, 0.35), st, 0.07)
        elif kind == "vroom": add(vroom(0.9), st - 0.3, 0.06)
        elif kind == "horn": car_horn(st, 0.03)
        elif kind == "swish": add(noise_sw(0.3, 5), st, 0.11)
        elif kind == "rings":
            for j in range(3): add(bell(N["E6"] + j * 5, 0.4), st + j * 0.12, 0.025)
        elif kind == "shh": add(hiss(0.6), st + 0.05, 0.05)
        elif kind == "click": add(wblock(2000), st, 0.06); add(wblock(1500), st + 0.05, 0.05)
        elif kind == "crossbeep":
            for j in range(6): add(sq(1750, 0.06), st + j * 0.16, 0.025)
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


# ---------------------------------------------------------------- Grandpa Penguin (same design as #41)
GPA, GPA_B, CAP = (108, 128, 168), (250, 246, 236), (160, 112, 72)

@functools.lru_cache(None)
def grandpa_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 90, 398, cx - 15, 436), fill=ORANGE)
        ell(d, s, (cx + 15, 398, cx + 90, 436), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(15 + (arms if side == -1 else 0)) * side
            px, py = cx + side * 105, 215
            base = [(0, 0), (side * 28, 20), (side * 50, 135), (side * 18, 145), (side * -5, 60)]
            pts = [(px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)) for x, y in base]
            poly(d, s, pts, fill=GPA)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GPA)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GPA_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GPA_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GPA_B)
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

def hand_clasp(img, x, y, s=1.0, glow_q=0.0):
    """joined flippers: Pip's navy flipper tip over Grandpa's blue-grey one + a tiny heart."""
    d = ImageDraw.Draw(img)
    if glow_q > 0: glow(img, x, y, 70 * s * (0.8 + 0.4 * glow_q), (255, 200, 220), int(120 * glow_q))
    d = ImageDraw.Draw(img)
    d.ellipse([x - 4 * s, y - 26 * s, x + 46 * s, y + 18 * s], fill=GPA)
    d.ellipse([x - 40 * s, y - 20 * s, x + 12 * s, y + 22 * s], fill=NAVY)

# ---------------------------------------------------------------- Bunny crossing guard (vest + round sign)
@functools.lru_cache(None)
def guard_bunny(arms="down"):
    spr = bunny_img(arms).copy()
    d = ImageDraw.Draw(spr)
    cx = 130
    vest = [(cx - 70, 262), (cx - 34, 236), (cx - 14, 300), (cx + 14, 300), (cx + 34, 236), (cx + 70, 262), (cx + 66, 372), (cx - 66, 372)]
    d.polygon(vest, fill=(255, 140, 30))
    d.rectangle([cx - 66, 318, cx + 66, 332], fill=(250, 250, 210))
    d.rectangle([cx - 66, 350, cx + 66, 362], fill=(250, 250, 210))
    d.line([(cx, 300), (cx, 372)], fill=(230, 110, 20), width=3)
    return spr

def draw_guard(img, t, x, ground, s=0.7, arms="down", hop=0.0, sign_up=1.0):
    spr = guard_bunny(arms)
    if s != 1.0: spr = cached_scaled("guard", guard_bunny, (arms,), s)
    shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)
    # round STOP sign on a pole held by the right paw
    px = x + 95 * s; top = ground - (520 + 60 * sign_up) * s - hop
    d = ImageDraw.Draw(img)
    d.rectangle([px - 6 * s, top, px + 6 * s, ground - 150 * s - hop], fill=(235, 235, 240), outline=(150, 150, 160))
    r = 70 * s
    d.ellipse([px - r, top - r, px + r, top + r], fill=WHITE, outline=(150, 150, 160), width=max(1, int(3 * s)))
    d.ellipse([px - r * 0.86, top - r * 0.86, px + r * 0.86, top + r * 0.86], fill=RED)
    d.text((px, top + 2), "STOP", font=font(max(8, int(38 * s)), True), fill=WHITE, anchor="mm")
    d.ellipse([px - 22 * s, ground - 250 * s - hop, px + 8 * s, ground - 220 * s - hop], fill=BUN)

# ---------------------------------------------------------------- cars (original, no faces)
CAR_COLS = [(240, 90, 80), (70, 150, 240), (255, 195, 50), (120, 200, 120), (190, 120, 240)]

@functools.lru_cache(None)
def car_side_img(ci, k=1.0):
    w, h = 380, 190
    col = CAR_COLS[ci % len(CAR_COLS)]
    def f(d, s):
        # body faces right
        d.rounded_rectangle([10 * s, 70 * s, 370 * s, 150 * s], 34 * s, fill=col)
        d.rounded_rectangle([80 * s, 18 * s, 280 * s, 100 * s], 36 * s, fill=col)
        d.rounded_rectangle([100 * s, 32 * s, 175 * s, 84 * s], 14 * s, fill=(200, 235, 255))
        d.rounded_rectangle([187 * s, 32 * s, 262 * s, 84 * s], 14 * s, fill=(200, 235, 255))
        d.line([(181 * s, 30 * s), (181 * s, 140 * s)], fill=darker(col, 30), width=4 * s)
        d.rectangle([150 * s, 104 * s, 170 * s, 110 * s], fill=darker(col, 50))
        d.ellipse([346 * s, 86 * s, 370 * s, 108 * s], fill=(255, 245, 170))
        d.rectangle([10 * s, 90 * s, 22 * s, 108 * s], fill=(240, 70, 70))
        d.rounded_rectangle([0, 128 * s, 380 * s, 146 * s], 9 * s, fill=(90, 90, 100))
        for wx in (90, 290):
            d.ellipse([(wx - 36) * s, 112 * s, (wx + 36) * s, 184 * s], fill=(45, 45, 55))
            d.ellipse([(wx - 16) * s, 132 * s, (wx + 16) * s, 164 * s], fill=(200, 200, 210))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

@functools.lru_cache(None)
def car_front_img(ci, k=1.0):
    w, h = 340, 240
    col = CAR_COLS[ci % len(CAR_COLS)]
    def f(d, s):
        for wx in (60, 280):
            d.rounded_rectangle([(wx - 30) * s, 170 * s, (wx + 30) * s, 236 * s], 14 * s, fill=(45, 45, 55))
        d.rounded_rectangle([60 * s, 10 * s, 280 * s, 110 * s], 40 * s, fill=col)
        d.rounded_rectangle([82 * s, 28 * s, 258 * s, 100 * s], 18 * s, fill=(200, 235, 255))
        d.polygon([(100 * s, 40 * s), (140 * s, 40 * s), (110 * s, 90 * s), (90 * s, 90 * s)], fill=(235, 250, 255))
        d.rounded_rectangle([14 * s, 92 * s, 326 * s, 200 * s], 40 * s, fill=col)
        for hx in (64, 276):
            d.ellipse([(hx - 30) * s, 118 * s, (hx + 30) * s, 162 * s], fill=(255, 250, 200))
            d.ellipse([(hx - 18) * s, 126 * s, (hx + 18) * s, 154 * s], fill=(255, 255, 240))
        d.rounded_rectangle([120 * s, 130 * s, 220 * s, 166 * s], 12 * s, fill=darker(col, 45))
        for j in range(3): d.line([(130 * s, (139 + j * 10) * s), (210 * s, (139 + j * 10) * s)], fill=darker(col, 75), width=3 * s)
        d.rounded_rectangle([20 * s, 176 * s, 320 * s, 200 * s], 12 * s, fill=(90, 90, 100))
        d.rounded_rectangle([130 * s, 178 * s, 210 * s, 196 * s], 4 * s, fill=(250, 250, 250))
    return aa_layer((int(w * k), int(h * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_car_side(img, ci, x, bottom, s=1.0, facing=1, bump=0.0):
    spr = cached_scaled("cs", car_side_img, (ci,), s)
    if facing < 0: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    shadow(img, x, bottom - 4, spr.width * 0.95, 1, 45)
    comp(img, spr, x - spr.width / 2, bottom - spr.height - bump)

def speed_lines(img, x, y, facing, s=1.0, a=1.0):
    d = ImageDraw.Draw(img)
    for j in range(3):
        L = (70 + 30 * j) * s
        x0 = x - facing * (200 * s + j * 18 * s)
        d.line([(x0, y - 50 * s + j * 32 * s), (x0 - facing * L, y - 50 * s + j * 32 * s)], fill=(255, 255, 255), width=max(2, int(8 * s * a)))

# ---------------------------------------------------------------- pedestrian signal + street props
def man_glyph(d, x, y, s, col, walking):
    d.ellipse([x - 9 * s, y - 40 * s, x + 9 * s, y - 22 * s], fill=col)
    if walking:
        d.line([(x, y - 20 * s), (x - 3 * s, y + 6 * s)], fill=col, width=int(10 * s))
        d.line([(x - 3 * s, y + 6 * s), (x - 15 * s, y + 30 * s)], fill=col, width=int(8 * s))
        d.line([(x - 3 * s, y + 6 * s), (x + 12 * s, y + 30 * s)], fill=col, width=int(8 * s))
        d.line([(x, y - 14 * s), (x + 14 * s, y - 2 * s)], fill=col, width=int(7 * s))
        d.line([(x, y - 14 * s), (x - 14 * s, y)], fill=col, width=int(7 * s))
    else:
        d.line([(x, y - 20 * s), (x, y + 8 * s)], fill=col, width=int(12 * s))
        d.line([(x - 5 * s, y + 8 * s), (x - 5 * s, y + 30 * s)], fill=col, width=int(8 * s))
        d.line([(x + 5 * s, y + 8 * s), (x + 5 * s, y + 30 * s)], fill=col, width=int(8 * s))
        d.line([(x - 10 * s, y - 16 * s), (x - 12 * s, y + 6 * s)], fill=col, width=int(7 * s))
        d.line([(x + 10 * s, y - 16 * s), (x + 12 * s, y + 6 * s)], fill=col, width=int(7 * s))

def ped_signal(img, x, top, base, green=0.0, s=1.0, flash=0.0):
    """pole + box with a red standing man (top) and a green walking man (bottom)."""
    d = ImageDraw.Draw(img)
    d.rectangle([x - 9 * s, top + 100 * s, x + 9 * s, base], fill=(90, 95, 110))
    d.rounded_rectangle([x - 50 * s, top, x + 50 * s, top + 190 * s], 16 * s, fill=(50, 55, 70))
    on_r = green < 0.5
    for j, (col, walk, on) in enumerate((((255, 70, 60), False, on_r), (SIGG, True, not on_r))):
        cy = top + (52 + j * 88) * s
        d.ellipse([x - 38 * s, cy - 38 * s, x + 38 * s, cy + 38 * s], fill=(25, 28, 38))
        if on:
            glow(img, x, cy, 70 * s * (1 + 0.15 * flash), col, 90)
            d = ImageDraw.Draw(img)
        man_glyph(d, x, cy + 2 * s, 0.95 * s, col if on else (70, 72, 85), walk)

def house(d, x, base, w, h, col, roof, door=(200, 90, 70), seed=1):
    d.rectangle([x, base - h, x + w, base], fill=col)
    d.polygon([(x - 18, base - h), (x + w / 2, base - h - w * 0.45), (x + w + 18, base - h)], fill=roof)
    d.rounded_rectangle([x + w / 2 - 28, base - 110, x + w / 2 + 28, base], 10, fill=door)
    for wx in (x + 22, x + w - 72):
        d.rounded_rectangle([wx, base - h + 40, wx + 50, base - h + 100], 8, fill=(205, 235, 255), outline=WHITE, width=5)

def shop(d, x, base, w, h, col, awn, sign, seed=1):
    d.rectangle([x, base - h, x + w, base], fill=col)
    d.rectangle([x - 6, base - h - 16, x + w + 6, base - h + 6], fill=darker(col, 30))
    for j in range(int(w // 40)):
        d.polygon([(x + j * 40, base - h + 56), (x + j * 40 + 40, base - h + 56), (x + j * 40 + 40, base - h + 96),
                   (x + j * 40 + 20, base - h + 110), (x + j * 40, base - h + 96)], fill=awn if j % 2 == 0 else WHITE)
    d.rectangle([x + 16, base - h + 120, x + w - 16, base - 20], fill=(205, 235, 255))
    d.rounded_rectangle([x + 20, base - h + 8, x + w - 20, base - h + 48], 10, fill=WHITE)
    d.text((x + w / 2, base - h + 28), sign, font=font(26, True), fill=darker(awn, 20), anchor="mm")

def road_band(d, top=980, kerb=1172, dash_off=0):
    d.rectangle([0, top, W, kerb], fill=ASPH)
    d.rectangle([0, top, W, top + 10], fill=KERB)
    mid = (top + kerb) / 2
    for x in range(-200 + dash_off % 160, W + 160, 160):
        d.rectangle([x, mid - 5, x + 80, mid + 5], fill=(250, 250, 250))
    d.rectangle([0, kerb, W, kerb + 22], fill=KERB)
    d.rectangle([0, kerb + 22, W, H], fill=PAVE)
    for x in range(0, W + 1, 135):
        d.line([(x, kerb + 22), (x - 30, H)], fill=PAVE_D, width=3)
    for y in (1260, 1360, 1480, 1620):
        d.line([(0, y), (W, y)], fill=PAVE_D, width=3)

# ---------------------------------------------------------------- backgrounds
GROUND = 1200
LANES = [(1078, 0.62), (1162, 0.72)]   # (car bottom y, scale): far lane, near lane

def street_bg(top, bot, houses=True, seed=1, shops=False):
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    if shops:
        x = -20
        for k, (c, a, s) in enumerate((((255, 225, 180), (240, 90, 80), "BAKERY"), ((200, 230, 255), (70, 140, 240), "BOOKS"),
                                       ((220, 245, 210), (80, 175, 100), "FRUIT"), ((255, 215, 230), (230, 100, 160), "TOYS"))):
            shop(d, x, 975, 250, 330 + 30 * (k % 2), c, a, s)
            x += 275
    elif houses:
        x = -30
        for k in range(5):
            w = rng.choice([190, 210, 230])
            col = [(255, 228, 190), (210, 230, 255), (255, 210, 215), (220, 245, 215), (255, 240, 200)][k]
            roof = [(220, 100, 85), (90, 120, 180), (170, 100, 160), (90, 150, 100), (200, 130, 70)][k]
            house(d, x, 975, w, 210 + rng.randint(0, 50), col, roof)
            x += w + 30
        d.rectangle([0, 960, W, 975], fill=(110, 185, 105))
    return bg

def park_bg():
    bg = vgrad((165, 220, 255), (235, 248, 255)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    cloud(d, 180, 540, 0.55); cloud(d, 820, 470, 0.45)
    d.ellipse([-300, 850, 700, 1250], fill=(150, 215, 120))
    d.ellipse([400, 820, 1400, 1250], fill=(135, 205, 110))
    d.rectangle([0, 1040, W, H], fill=(120, 195, 100))
    return bg

def persp_x(edge_top, edge_bot, y, hy=700, by=1920):
    return edge_top + (edge_bot - edge_top) * (y - hy) / (by - hy)

ROAD_T = (468, 612)      # road edges at the horizon (y=700)
ROAD_B = (-120, 1200)    # road edges at the bottom of the frame
ZEB = (1078, 1232)       # zebra crossing band
def cross_bg():
    bg = vgrad((140, 205, 255), (225, 242, 255), W, 720).convert("RGBA")
    full = Image.new("RGBA", (W, H), (120, 195, 100, 255))
    full.alpha_composite(bg, (0, 0))
    d = ImageDraw.Draw(full)
    cloud(d, 210, 470, 0.5); cloud(d, 760, 420, 0.42)
    # far town on the horizon
    for k, (x, w, h, c) in enumerate(((20, 120, 150, (255, 215, 190)), (150, 100, 200, (200, 220, 250)), (260, 150, 120, (255, 230, 170)),
                                      (650, 140, 170, (220, 240, 210)), (800, 110, 130, (255, 205, 215)), (920, 160, 190, (210, 225, 255)))):
        d.rectangle([x, 700 - h, x + w, 700], fill=c)
        for j in range(3):
            d.rectangle([x + 16 + j * (w - 30) / 3, 700 - h + 24, x + 16 + j * (w - 30) / 3 + 20, 700 - h + 50], fill=(205, 235, 255))
    d.rectangle([0, 690, W, 712], fill=(120, 190, 105))
    # pavements both sides (lighter strips along the road)
    for side in (0, 1):
        et, eb = ROAD_T[side], ROAD_B[side]
        off_t, off_b = (-40, -190) if side == 0 else (40, 190)
        d.polygon([(et, 700), (et + off_t, 700), (eb + off_b, H), (eb, H)], fill=PAVE)
    # road
    d.polygon([(ROAD_T[0], 700), (ROAD_T[1], 700), (ROAD_B[1], H), (ROAD_B[0], H)], fill=ASPH)
    for side in (0, 1):
        et, eb = ROAD_T[side], ROAD_B[side]
        d.line([(et, 700), (eb, H)], fill=KERB, width=10)
    # centre dashes (above the zebra)
    mt, mb = (ROAD_T[0] + ROAD_T[1]) / 2, (ROAD_B[0] + ROAD_B[1]) / 2
    for y0 in range(712, 1020, 52):
        y1 = y0 + 26
        d.polygon([(persp_x(mt, mb, y0) - 3, y0), (persp_x(mt, mb, y0) + 3, y0), (persp_x(mt, mb, y1) + 4, y1), (persp_x(mt, mb, y1) - 4, y1)], fill=WHITE)
    # stop line (far side, where the car waits)
    y = 1040
    d.rectangle([persp_x(mt, mb, y), y - 7, persp_x(ROAD_T[1], ROAD_B[1], y), y + 7], fill=WHITE)
    # zebra stripes: bars running along the road, side by side across it
    n = 9
    for j in range(n):
        u0, u1 = (j + 0.18) / n, (j + 0.82) / n
        pts = []
        for (u, yy) in ((u0, ZEB[0]), (u1, ZEB[0]), (u1, ZEB[1]), (u0, ZEB[1])):
            l, r = persp_x(ROAD_T[0], ROAD_B[0], yy), persp_x(ROAD_T[1], ROAD_B[1], yy)
            pts.append((l + (r - l) * u, yy))
        d.polygon(pts, fill=(250, 250, 250))
    # flowers on the grass verges
    flowers(d, 10, 1260, 1900, 4)
    return full

def background(theme):
    if theme == "intro":
        bg = street_bg((255, 200, 215), (255, 238, 220), True, 3)
        d = ImageDraw.Draw(bg); road_band(d)
        cloud(d, 170, 520, 0.5, (255, 245, 250)); cloud(d, 880, 470, 0.42, (255, 245, 250))
        return bg
    if theme == "hold":
        return park_bg()
    if theme == "stop":
        bg = street_bg((150, 210, 255), (225, 242, 255), True, 7)
        d = ImageDraw.Draw(bg); road_band(d)
        cloud(d, 200, 530, 0.5); cloud(d, 860, 600, 0.38)
        sun(d, 930, 470, 40)
        return bg
    if theme == "look":
        bg = street_bg((255, 225, 160), (255, 245, 215), False, 11, shops=True)
        d = ImageDraw.Draw(bg); road_band(d)
        cloud(d, 300, 500, 0.45, (255, 250, 235))
        return bg
    if theme == "cross":
        return cross_bg()
    if theme == "outro":
        bg = vgrad((255, 165, 120), (255, 225, 170)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        sun(d, 880, 650, 56, (255, 235, 140))
        d.ellipse([-300, 860, 700, 1260], fill=(150, 200, 110))
        d.ellipse([400, 830, 1400, 1260], fill=(130, 185, 95))
        d.rectangle([0, 1060, W, H], fill=(125, 185, 95))
        tree(d, 110, 1100, 0.9, (90, 165, 95)); tree(d, 960, 1080, 0.8, (100, 175, 100))
        flowers(d, 18, 1110, 1900, 9)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- SAFETY STEPS strip (top device)
STX = [210, 410, 610, 810]
SY = 322

@functools.lru_cache(None)
def step_icon(th, size):
    S_ = 120
    def f(d, s):
        if th == "hold":     # two flippers holding + heart
            d.ellipse([18 * s, 44 * s, 70 * s, 100 * s], fill=GPA)
            d.ellipse([50 * s, 50 * s, 102 * s, 104 * s], fill=NAVY)
            heart(d, 60 * s, 30 * s, 20 * s, PINK)
        elif th == "stop":   # red octagon with a white palm
            pts = [(60 * s + 52 * s * math.cos(math.radians(22.5 + 45 * j)), 60 * s + 52 * s * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)]
            d.polygon(pts, fill=(230, 55, 50))
            d.rounded_rectangle([42 * s, 50 * s, 78 * s, 92 * s], 12 * s, fill=WHITE)
            for j in range(4):
                d.rounded_rectangle([(42 + j * 9.5) * s, 26 * s, (49 + j * 9.5) * s, 60 * s], 4 * s, fill=WHITE)
            d.rounded_rectangle([28 * s, 56 * s, 46 * s, 72 * s], 7 * s, fill=WHITE)
        elif th == "look":   # eye + ear sound arcs
            d.ellipse([10 * s, 34 * s, 80 * s, 80 * s], fill=WHITE, outline=INK, width=5 * s)
            d.ellipse([33 * s, 45 * s, 57 * s, 69 * s], fill=(80, 130, 220))
            d.ellipse([40 * s, 52 * s, 50 * s, 62 * s], fill=INK)
            for j in range(3):
                r = 14 + j * 11
                d.arc([(98 - r) * s, (58 - r) * s, (98 + r) * s, (58 + r) * s], 300, 60, fill=(255, 150, 30), width=5 * s)
        else:                # green walking man in a dark box
            d.rounded_rectangle([18 * s, 8 * s, 102 * s, 112 * s], 16 * s, fill=(45, 50, 65))
            man_glyph(d, 60 * s, 62 * s, 1.15 * s, SIGG, True)
    spr = aa_layer((S_, S_), f)
    return spr.resize((size, size), Image.LANCZOS)

def mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

@functools.lru_cache(None)
def _mini_pip(size): return mini_pip(size)

def light_state(t):
    """mini traffic light on the board: red during steps 1-3, green from 'green man' on."""
    g = wt1("cross", 0, "green") - 0.15
    if t >= g: return 2
    if t >= wt1("look", 3, "near"): return 1
    return 0

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([100, SY - 72, 975, SY + 72], 36, fill=(45, 50, 65))
    # zebra-stripe board
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([112, SY - 60, 963, SY + 60], 28, fill=(250, 250, 250))
    for x in range(124, 900, 56):
        ld.rectangle([x, SY - 60, x + 26, SY + 60], fill=(225, 228, 235))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    dts = [done_t(th) for th in THEMES]
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; th = THEMES[k]
        got = all_lit or t >= dts[k]
        hot = (k == cur and not got)
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 50 * (1 + 0.15 * pul + (0.05 * math.sin(t * 6) if hot else 0))
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=WHITE if got or hot else (215, 218, 226),
                  outline=YEL if hot else (TCOL[th] if got else (170, 175, 190)), width=7 if hot else 5)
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
            d.text((x - 38, SY - 40), str(k + 1), font=font(26, True), fill=(110, 115, 135), anchor="mm")
    # mini traffic light at the end of the board
    st = 2 if all_lit else light_state(t)
    lx = 915
    d.rounded_rectangle([lx - 26, SY - 62, lx + 26, SY + 62], 14, fill=(40, 44, 58))
    for j, col in enumerate(((240, 70, 60), (255, 190, 40), SIGG)):
        cy = SY - 38 + j * 38
        on = (j == 0 and st == 0) or (j == 1 and st == 1) or (j == 2 and st == 2)
        if on: glow(img, lx, cy, 34, col, 110); d = ImageDraw.Draw(img)
        d.ellipse([lx - 15, cy - 15, lx + 15, cy + 15], fill=col if on else (75, 78, 92))
    # mini Pip hops from sign to sign
    if not all_lit and cur is not None:
        px = STX[cur]
        if cur > 0:
            q = smooth(prog(t, verse_t(THEMES[cur]), 0.6))
            px = STX[cur - 1] + (STX[cur] - STX[cur - 1]) * q
        hop = 10 * abs(math.sin(t * math.pi / (2 * E)))
        mp = _mini_pip(50)
        img.alpha_composite(mp, (int(px - 42 - mp.width / 2), int(SY + 22 - mp.height / 2 - hop)))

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
HANDC, STOPC, LOOKC, GOC = (255, 130, 185), (255, 90, 80), (255, 200, 40), (80, 215, 120)
COLW = {"time": YEL, "cross": GOC, "road": (150, 200, 255), "today": YEL, "hold": HANDC, "grandpa's": (140, 170, 230),
        "hand": HANDC, "way": YEL, "walk": GOC, "don't": STOPC, "run": STOPC, "stay": HANDC, "me": PINK, "path": (255, 180, 90),
        "be": YEL, "kerb": STOPC, "stop": STOPC, "feet": ORANGE, "still": ORANGE, "no": STOPC, "hop": ORANGE, "cars": (120, 180, 255),
        "zoom": (120, 180, 255), "wait": STOPC, "here": STOPC, "until": STOPC, "clear": GOC, "look": LOOKC, "this": LOOKC,
        "that": LOOKC, "once": LOOKC, "more": LOOKC, "hooray": PINK, "listen": (255, 160, 60), "little": (255, 160, 60),
        "ears": (255, 160, 60), "quiet": (150, 200, 255), "car": (120, 180, 255), "near": GOC, "green": GOC, "man": GOC,
        "shines": GOC, "go": GOC, "across": GOC, "steady": GOC, "slow": GOC, "keep": LOOKC, "looking": LOOKC, "side": LOOKC,
        "safe": PINK, "sound": PINK, "pride": PINK, "too": YEL, "safety": GOC, "steps": GOC, "you": PINK, "with": WHITE,
        "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- shared helpers
def arrow(img, x, y, direction, s=1.0, col=YEL, q=1.0):
    if q <= 0: return
    d = ImageDraw.Draw(img); s = s * ease_back(min(1, q))
    pts = [(-70, -24), (10, -24), (10, -56), (78, 0), (10, 56), (10, 24), (-70, 24)]
    pts = [(x + direction * px * s, y + py * s) for px, py in pts]
    d.polygon(pts, fill=col, outline=DEEP, width=max(2, int(7 * s)))

def stop_hand(img, x, y, s=1.0, q=1.0):
    if q <= 0: return
    ic = step_icon("stop", max(4, int(120 * s * ease_back(min(1, q)))))
    img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))

def sound_rings(img, t, st, x, y, side, dur=1.2, col=(255, 160, 60)):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img)
    for j in range(3):
        q = (t - st) / dur * 1.6 - j * 0.25
        if 0 < q < 1:
            r = 30 + 110 * q
            a0, a1 = (300, 60) if side > 0 else (120, 240)
            d.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col, width=max(2, int(12 * (1 - q))))

def footprints(img, t, t0, x0, x1, y, n=6, col=(255, 200, 120)):
    if t < t0: return
    d = ImageDraw.Draw(img)
    for j in range(n):
        q = (t - t0) * 5 - j * 0.6
        if q <= 0: continue
        x = x0 + (x1 - x0) * j / (n - 1); yy = y + (12 if j % 2 else -12)
        r = 14 * min(1, q)
        d.ellipse([x - r * 1.3, yy - r, x + r * 1.3, yy + r], fill=col)

# ---------------------------------------------------------------- verse 1: hold Grandpa's hand, walk on the path
def scroll_x(t):
    a = wt1("hold", 2, "walk") - 0.1
    return max(0.0, t - a) * 120

def scene_hold(img, t):
    th = "hold"
    d = ImageDraw.Draw(img)
    sx = scroll_x(t)
    # trees + fence + path scroll by while they walk (they stay in the middle)
    for k in range(-1, 6):
        x = (k * 300 - sx * 0.6) % 1800 - 300
        tree(d, x, 1060, 0.8, (85, 170, 95) if k % 2 else (100, 185, 100))
    d.rectangle([0, 1100, W, 1112], fill=(225, 190, 140))
    for k in range(-1, 14):
        x = (k * 110 - sx) % 1540 - 110
        d.rectangle([x, 1040, x + 18, 1140], fill=(240, 220, 185))
    d.rectangle([0, 1060, W, 1074], fill=(240, 220, 185))
    d.rectangle([0, 1140, W, H], fill=(235, 205, 150))
    d.rectangle([0, 1140, W, 1152], fill=(215, 180, 125))
    for k in range(-1, 12):
        x = (k * 120 - sx) % 1440 - 120
        d.line([(x, 1152), (x - 40, H)], fill=(220, 188, 135), width=3)
    path_t = wt1(th, 3, "path")
    if t >= path_t:
        q = window_amt(t, path_t, verse_e(th), 0.3)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle([0, 1140, W, 1260], fill=(255, 240, 150, int(110 * q)))
        img.alpha_composite(lay)
        footprints(img, t, path_t, 120, 960, 1230, 8)
        sound_bubble(img, t, path_t, "STAY ON THE PATH!", 540, 700, (230, 140, 40), 1.3, 60)
    hand_t = wt1(th, 1, "hand")
    hold_t = wt1(th, 1, "hold") - 0.15
    walk_t = wt1(th, 2, "walk")
    steps = hold_steps()
    # Grandpa walks in from the right on line 1
    gq = smooth(prog(t, verse_t(th) + 0.2, line_e(th, 0) - verse_t(th) - 0.2))
    gx = 1250 + (650 - 1250) * gq
    px = 450
    hopg = hop_arc(t, [s for s in steps], 0.42, 14) if t >= walk_t else (abs(math.sin(t * 7)) * 12 if gq < 1 else 0)
    hopp = hop_arc(t, [s + E for s in steps], 0.42, 18) if t >= walk_t else 0
    reach = 40 * smooth(prog(t, hold_t, 0.3))
    run_t = wt1(th, 2, "run")
    lean_p = -4 if t >= walk_t else 0
    if run_t - 0.3 <= t < run_t + 0.5:
        lean_p = 12 * math.sin(math.pi * prog(t, run_t - 0.3, 0.8))
    draw_grandpa(img, t, gx, GROUND, 0.92, joy=t >= hand_t, smile=True, arms=reach, lift=hopg, bob_amp=6)
    ret = draw_pip(img, t, px, GROUND, 0.8, bob_amp=6, lift=hopp, lean=lean_p, flip_override=60 if t >= hold_t else None,
                   joy=t >= hand_t)
    if t >= hand_t - 0.1:
        hand_clasp(img, px + 128, GROUND - 190 + ret[0] * 0.5, 0.9, pulse(t, [hand_t], 0.7))
        hearts_up(img, t, hand_t, px + 120, GROUND - 240, 1.3, 5, 2)
    burst(img, t, hand_t, "HOLD HANDS!", 540, 700, HANDC, 0.9, 84)
    burst(img, t, wt1(th, 0, "time"), "LET'S GO OUT!", 540, 720, YEL, 0.9, 78)
    if run_t < 1e8:
        sound_bubble(img, t, run_t - 0.05, "WALK, DON'T RUN!", 540, 760, STOPC, 1.2, 62)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 2: stop at the kerb, cars zoom, wait
SIG_X = 960
def cars_on_road(img, t, passes, dur=CAR_DUR):
    for st, dr, ci, lane in passes:
        q = (t - st) / dur
        if not (0 <= q <= 1): continue
        yb, s = LANES[lane]
        x = (-260 + 1600 * q) if dr > 0 else (1340 - 1600 * q)
        draw_car_side(img, ci, x, yb, s, dr, 3 * abs(math.sin(t * 22)))
        speed_lines(img, x, yb - 60 * s, dr, s)

def scene_stop(img, t):
    th = "stop"
    d = ImageDraw.Draw(img)
    kerb_t = wt1(th, 0, "kerb")
    stops = word_times(th, 0, "stop")
    hops = word_times(th, 1, "hop")
    ped_signal(img, SIG_X - 40, 600, 1180, 0.0, 0.85, pulse(t, word_times(th, 2, "wait") + word_times(th, 3, "wait"), 0.5))
    cars_on_road(img, t, car_passes())
    # kerb glows red on "stop"
    if t >= stops[0] - 0.1:
        q = window_amt(t, stops[0] - 0.1, line_e(th, 1), 0.3)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle([0, 1168, W, 1198], fill=(255, 80, 60, int(200 * q)))
        img.alpha_composite(lay)
    # Pip + Grandpa walk in from the left holding hands and stop at the kerb
    wq = smooth(prog(t, verse_t(th), max(0.4, stops[0] - verse_t(th))))
    px = -120 + (520 - -120) * wq
    gx = px - 230
    walking = wq < 1
    hp = abs(math.sin(t * 8)) * 14 if walking else 0
    stomp = 10 * pulse(t, stops, 0.25)
    draw_grandpa(img, t, gx, GROUND, 0.92, joy=t >= wt1(th, 3, "clear"), smile=True, arms=40, lift=hp * 0.7, bob_amp=0 if not walking else 6)
    still = stops[0] <= t < line_e(th, 1) + 0.2
    ret = draw_pip(img, t, px, GROUND, 0.8, bob_amp=0 if still else 6, sway=0 if still else 5, lift=hp - stomp * 0,
                   flip_override=-15 if still else 60, joy=t >= wt1(th, 3, "clear"))
    hand_clasp(img, px - 128, GROUND - 190 + ret[0] * 0.5, 0.9) if not still else None
    if still:
        hand_clasp(img, px - 112, GROUND - 150, 0.9)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        q = window_amt(t, wt1(th, 1, "feet"), line_e(th, 1) + 0.1, 0.2)
        if q > 0:
            ImageDraw.Draw(lay).ellipse([px - 110, GROUND - 14, px + 110, GROUND + 34], outline=(255, 215, 40, int(255 * q)), width=8)
            img.alpha_composite(lay)
    for k, st in enumerate(stops):
        stop_hand(img, 300 + k * 240, 720, 1.0, pop_in(t, st, 0.35) if t < line_e(th, 0) + 0.5 else 0)
    for k, st in enumerate(hops):
        if st <= t < line_e(th, 1) + 0.4:
            x, y = 330 + k * 210, 760
            d = ImageDraw.Draw(img)
            outlined(d, (x, y), "hop", font(int(58 * ease_back(prog(t, st, 0.3)) + 4), True), ORANGE, stroke=DEEP, sw=6, anchor="mm")
            d.line([(x - 70, y + 30), (x + 70, y - 30)], fill=RED, width=12)
    burst(img, t, wt1(th, 1, "still"), "FEET STILL!", 540, 640, ORANGE, 0.9, 80)
    zoom = wt1(th, 2, "zoom")
    sound_bubble(img, t, zoom, "ZOOM!", 300, 760, (70, 140, 240), 0.8, 84)
    sound_bubble(img, t, zoom + 0.6, "BEEP BEEP!", 760, 700, (240, 90, 80), 0.8, 64)
    burst(img, t, wt1(th, 2, "wait"), "WAIT HERE!", 540, 640, STOPC, 0.9, 80)
    cl = wt1(th, 3, "clear")
    burst(img, t, wt1(th, 3, "wait"), "WAIT...", 540, 660, STOPC, 0.8, 72)
    if t >= cl:
        twinkles(img, t, cl, (0, 980, 1080, 1160), 10, 1.4, 6)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 3: look this way, that way, again; listen
def scene_look(img, t):
    th = "look"
    d = ImageDraw.Draw(img)
    ped_signal(img, 120, 600, 1180, 0.0, 0.8)
    looks = [(wt1(th, 0, "look"), -1), (wt1(th, 0, "look", 1), 1), (wt1(th, 1, "look"), -1)]
    cur_dir, cur_q = 0, 0.0
    for st, dr in looks:
        if st - 0.1 <= t:
            cur_dir = dr; cur_q = prog(t, st - 0.1, 0.25)
    look_end = wt1(th, 1, "cars")
    if t >= look_end: cur_q = 1 - prog(t, look_end, 0.3)
    px, gx = 560, 820
    lean = cur_dir * 14 * cur_q
    hoo = wt1(th, 1, "hooray")
    ears = wt1(th, 2, "listen")
    hp = hop_arc(t, [hoo, done_t(th)], 0.45, 46)
    draw_grandpa(img, t, gx, GROUND, 0.92, joy=t >= hoo, smile=True, arms=10, lean=lean * 0.6, lift=hp * 0.6, bob_amp=4)
    ret = draw_pip(img, t, px, GROUND, 0.8, bob_amp=5, sway=1, lean=lean, lift=hp,
                   flip_override=120 if t >= hoo and t < hoo + 0.8 else (60 if t < ears else 35), joy=hoo <= t < ears)
    # look arrows + scanning beams over the road
    for st, dr in looks:
        if st - 0.1 <= t < st + 1.0:
            q = prog(t, st - 0.1, 0.3)
            ax = 540 + dr * 330
            arrow(img, ax, 1010, dr, 1.0, LOOKC, q)
            d = ImageDraw.Draw(img)
            outlined(d, (ax - dr * 10, 900), "LOOK!", font(60, True), LOOKC, stroke=DEEP, sw=7, anchor="mm")
    nc = wt1(th, 1, "cars")
    if nc <= t < line_e(th, 1) + 0.4:
        sound_bubble(img, t, nc, "NO CARS!", 540, 690, GREEN, 1.0, 74)
    burst(img, t, hoo, "HOORAY!", 540, 600, PINK, 0.8, 84)
    # listen: rings from Pip's head, ear icon
    if t >= ears - 0.1:
        hx, hy = px, GROUND - 300 + ret[0]
        for st in (ears, wt1(th, 2, "little"), wt1(th, 2, "ears")):
            sound_rings(img, t, st, hx - 150, hy, -1)
            sound_rings(img, t, st, hx + 150, hy, 1)
        if t < line_e(th, 2) + 0.4:
            q = pop_in(t, ears, 0.35)
            ic = step_icon("look", max(4, int(150 * q)))
            img.alpha_composite(ic, (int(300 - ic.width / 2), int(700 - ic.height / 2)))
            d = ImageDraw.Draw(img)
            outlined(d, (720, 700), "LISTEN!", font(int(70 * q) + 4, True), (255, 160, 60), stroke=DEEP, sw=7, anchor="mm")
    qt = wt1(th, 3, "quiet")
    sound_bubble(img, t, qt, "Shhh... quiet!", 540, 690, (120, 170, 255), 1.0, 64)
    nr = wt1(th, 3, "near")
    burst(img, t, nr, "ALL CLEAR!", 540, 640, GREEN, 0.9, 84)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- verse 4: green man, walk across the zebra crossing
def scene_cross(img, t):
    th = "cross"
    green_t = wt1(th, 0, "green") - 0.15
    walk_t = wt1(th, 1, "walk") - 0.1
    end_t = line_e(th, 3) - 0.2
    pride = wt1(th, 3, "pride")
    green = 1.0 if t >= green_t else 0.0
    # waiting car behind the stop line (front view), engine purr wobble
    spr = cached_scaled("cf", car_front_img, (1,), 0.5)
    comp(img, spr, 690 - spr.width / 2, 1030 - spr.height + 1.5 * math.sin(t * 30))
    # Bunny the crossing guard, holding up her STOP sign towards the car
    bhop = hop_arc(t, [pride], 0.45, 30)
    draw_guard(img, t, 450, 1055, 0.56, "up" if t >= green_t else "down", bhop, 1.0 if t >= green_t else 0.4)
    ped_signal(img, 930, 560, 1210, green, 0.9, pulse(t, [wt1(th, 0, "shines")], 0.6))
    # Pip + Grandpa cross left -> right, steady and slow
    q = smooth(prog(t, walk_t, end_t - walk_t))
    px = 270 + (800 - 270) * q
    gx = px - 210
    walking = walk_t <= t < end_t
    steps = cross_steps()
    hp = hop_arc(t, steps, 0.4, 14) if walking else 0
    side = [wt1(th, 2, "side"), wt1(th, 2, "side", 1)]
    lean = 0
    for k, st in enumerate(side):
        if st - 0.15 <= t < st + 0.6: lean = (-1 if k == 0 else 1) * 12 * math.sin(math.pi * prog(t, st - 0.15, 0.75))
    if wt1(th, 2, "looking") - 0.1 <= t < side[0] - 0.15:
        lean = 8 * math.sin((t - wt1(th, 2, "looking")) * 9)
    hpp = hop_arc(t, [pride], 0.45, 50)
    draw_grandpa(img, t, gx, GROUND, 0.92, joy=t >= pride, smile=True, arms=40, lean=lean * 0.6, lift=hp + hpp * 0.6, bob_amp=4)
    ret = draw_pip(img, t, px, GROUND, 0.8, bob_amp=4, lean=lean, lift=hp + hpp, flip_override=60 if t < pride else 120,
                   joy=t >= pride)
    hand_clasp(img, px - 128, GROUND - 190 + ret[0] * 0.5, 0.9)
    for k, st in enumerate(side):
        if st - 0.1 <= t < st + 0.8:
            arrow(img, px + (-1 if k == 0 else 1) * 200, 760, -1 if k == 0 else 1, 0.8, LOOKC, prog(t, st - 0.1, 0.3))
    if t >= green_t:
        ring_hl(img, t, green_t, wt1(th, 0, "go") + 0.4, 930, 560 + 0.9 * 140, 95, GREEN)
    burst(img, t, wt1(th, 0, "go"), "GREEN MAN = GO!", 540, 640, GREEN, 1.0, 74)
    sound_bubble(img, t, wt1(th, 1, "steady"), "Steady and slow...", 540, 690, (80, 170, 110), 1.0, 60)
    burst(img, t, pride, "SAFE AND SOUND!", 540, 640, PINK, 1.0, 80)
    confetti(img, t, pride, 2.0, 30, 3, 520)
    step_done_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
INTRO_CARS = [(0.2, 1, 0, 0), (1.6, -1, 2, 1), (3.0, 1, 4, 0), (4.2, -1, 3, 1)]
def scene_intro(img, t):
    ped_signal(img, 960, 600, 1180, 0.0, 0.8)
    cars_on_road(img, t, INTRO_CARS, 1.6)
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 140), "STOP, LOOK,", fit_font(d, "STOP, LOOK,", int(140 * sc), 1000), STOPC, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 268), "LISTEN!", fit_font(d, "LISTEN!", int(140 * sc), 1000), LOOKC, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 385), "with PIP", fit_font(d, "with PIP", int(80 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k, st in enumerate(TITLE_T[:4]):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 520
        r = 56 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=TCOL[THEMES[k]], width=7)
        ic = step_icon(THEMES[k], max(4, int(80 * min(1.15, p))))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
    jump = 70 * pulse(t, [TITLE_T[4]], 0.5)
    draw_grandpa(img, t, 700, 1200, 0.92, joy=t >= TITLE_T[4], smile=True, arms=40 if t >= TITLE_T[2] else 0)
    draw_pip(img, t, 400, 1200, 0.85, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[4], lift=jump)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 34 * pulse(t, [oh["safety"], oh["me"], oh["you"]], 0.45)
    draw_grandpa(img, t, 200, 1210, 0.85, joy=t >= oh["stop"], smile=True, arms=40, lift=hb * 0.6)
    draw_guard(img, t, 790, 1210, 0.62, "up" if t >= oh["safety"] else "down", hb, 1.0)
    draw_chick(img, t, 950, 1210, 0.6, t >= oh["safety"], hb)
    draw_pip(img, t, 470, 1210, 0.82, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if t >= oh["safety"] else 60,
             joy=t >= oh["stop"], lift=hb)
    # the three words light up as signs
    for k, (key, ic, lab) in enumerate((("stop", "stop", "STOP"), ("look", "look", "LOOK"), ("listen", "look", "LISTEN"))):
        st = oh[key]
        if st > 1e8 or t < st: continue
        x = 250 + k * 290; y = 640
        q = pop_in(t, st, 0.35)
        d = ImageDraw.Draw(img)
        r = 62 * min(1.1, q)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=[STOPC, LOOKC, (255, 160, 60)][k], width=7)
        spr = step_icon(ic, max(4, int(90 * min(1.1, q))))
        img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
        d = ImageDraw.Draw(img)
        outlined(d, (x, y + 100), lab, font(48, True), [STOPC, LOOKC, (255, 160, 60)][k], stroke=DEEP, sw=6, anchor="mm")
    confetti(img, t, oh["safety"], 2.4, 36, 7, 520)
    hearts_up(img, t, oh["you"], 540, 860, 1.4, 6, 9)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE CROSSED SAFELY!", fit_font(d, "WE CROSSED SAFELY!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"hold": scene_hold, "stop": scene_stop, "look": scene_look, "cross": scene_cross}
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
