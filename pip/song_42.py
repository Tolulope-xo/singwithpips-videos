"""Sing with Pip #42 — "Check-Up Time with Pip!" — original ROUTINE song: Pip's visit to the doctor, step by step.
Original rhyme, original tune (Eb major, 72 BPM, "Afrobeat-lite clinic groove": pitched log-drum bass with a downward
glide on a syncopated 16th pattern, Karplus-Strong highlife guitar picking chord tones in 8ths, kalimba answer licks,
shaker 16ths, rim clicks, soft claps on 2+4, kick on 1+3 with a ghost on the "a" of 3, talking-drum pitch-bend fills;
intro hook = talking-drum "doo-DUN" call + two wooden door knocks + kalimba run).
Verses I-iii-IV-V (Eb-Gm-Ab-Bb); intro Ab-Bb, outro Ab-Bb-Eb.
Format: ROUTINE song in 4 STEPS ("STEP n: ..." labels), no refrain. Step 1 HOW BIG?: knock knock, Doctor Bunny comes in
(NEW white coat + stethoscope), Pip hops on a column scale (dial swings) and stands against a rainbow height chart, the
head marker slides down, BEFORE / TODAY lines show he has grown. Step 2 THUMP, THUMP!: stethoscope on Pip's chest, a heart
monitor beats on every "thump", Pip takes a big deep breath (puffs up) and breathes out long. Step 3 SAY AHH!: a little
penlight, Pip opens wide, light peeks in ear 1 and ear 2, a gentle tummy check, giggles. Step 4 BRAVE STAR!: a rubber
reflex hammer taps, Pip's leg kicks, "hi hi hi" hops, ALL DONE confetti, Chick claps, a gold BRAVE star sticker flies
onto Pip's chest. NEW device: CHECK-UP CARD clipboard strip (scale / heart / light / star icons light up and get a heart
sticker as each step ends, "n/4").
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
THEMES = ["measure", "heart", "ahh", "brave"]
TNAME = {"measure": "STEP 1: HOW BIG?", "heart": "STEP 2: THUMP, THUMP!", "ahh": "STEP 3: SAY AHH!", "brave": "STEP 4: BRAVE STAR!"}
TFACT = {"measure": "stand up tall and see you grow", "heart": "listen to your heartbeat",
         "ahh": "open wide, peek in the ears", "brave": "tap, kick and a sticker!"}
TCOL = {"measure": (120, 230, 190), "heart": (255, 120, 150), "ahh": (255, 215, 60), "brave": (255, 180, 60)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["G4", "Bb4", "Eb5", "G5", "F5", "Eb5", "Bb4"]
M2 = ["Bb4", "D5", "G5", "F5", "D5", "Bb4", "D5"]
M3 = ["C5", "Eb5", "Ab5", "G5", "F5", "Eb5", "C5"]
M4 = ["D5", "F5", "Bb5", "Ab5", "F5", "D5", "Eb5"]
MO1 = ["Eb5", "F5", "Ab5", "C6", "Ab5", "F5", "Eb5"]
MO2 = ["F5", "G5", "Bb5", "D6", "C6", "Bb5", "G5"]

# "~" = a printed hyphen that also marks a syllable break ("Check~up" -> "Check-up", 2 syllables)
VERSES = [
    ("measure", ["Knock, knock! Doc-tor Bun-ny's here,", "Check~up time, no need to fear!",
                 "On the scale and stand up tall,", "Wow, I'm grow-ing big, not small!"]),
    ("heart", ["Cold and shi-ny, on my chest,", "Lis-ten to my heart-beat, yes!",
               "Thump, thump, thump, it's beat-ing strong,", "Big deep breath, now breathe out long."]),
    ("ahh", ["Lit-tle light is shin-ing bright,", "O-pen wide, say Ahh, all right!",
             "Peek in-side my ears, one, two,", "Ears look good, my tum-my too!"]),
    ("brave", ["Tap my knee, it kicks up high!", "Boing! My leg says hi, hi, hi!",
               "All done! You were brave to-day,", "Here's a stick-er! Hip hoo-ray!"]),
]
OUTRO = ["Doc-tors help us grow up strong,", "Thank you, Doc-tor! Sing a-long!"]
TITLE_WORDS = ["Check-up", "time", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("measure", 2, 6), ("heart", 6, 10), ("ahh", 10, 14), ("brave", 14, 18), ("outro", 18, 21)]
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
def done_t(th): return min(line_e(th, 3) + 0.2, verse_e(th) - 0.5)

def outro_hits():
    return dict(doctors=wt1("outro", 0, "doctors"), grow=wt1("outro", 0, "grow"), strong=wt1("outro", 0, "strong"),
                thank=wt1("outro", 1, "thank"), doctor=wt1("outro", 1, "doctor"), sing=wt1("outro", 1, "sing"),
                along=wt1("outro", 1, "along"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "measure"
    ev += [(st, "knock") for st in word_times(th, 0, "knock")] + [(wt1(th, 0, "doctor"), "door"), (wt1(th, 0, "here"), "chimes")]
    ev += [(wt1(th, 1, "check-up"), "pop"), (wt1(th, 1, "fear"), "chime")]
    ev += [(wt1(th, 2, "scale"), "boing"), (wt1(th, 2, "scale") + 0.15, "ratchet"), (wt1(th, 2, "tall"), "stretch")]
    ev += [(wt1(th, 3, "wow"), "chimes"), (wt1(th, 3, "big"), "pop"), (wt1(th, 3, "small"), "giggle")]
    th = "heart"
    ev += [(wt1(th, 0, "cold"), "brr"), (wt1(th, 0, "shiny"), "tink"), (wt1(th, 0, "chest"), "pop")]
    ev += [(wt1(th, 1, "heartbeat"), "beat"), (wt1(th, 1, "yes"), "chime")]
    ev += [(st, "beat") for st in word_times(th, 2, "thump")] + [(wt1(th, 2, "strong"), "chimes")]
    ev += [(wt1(th, 3, "breath"), "inhale"), (wt1(th, 3, "out"), "exhale")]
    th = "ahh"
    ev += [(wt1(th, 0, "light"), "click"), (wt1(th, 0, "bright"), "chimes")]
    ev += [(wt1(th, 1, "open"), "pop"), (wt1(th, 1, "ahh"), "ahh"), (wt1(th, 1, "right"), "chime")]
    ev += [(wt1(th, 2, "peek"), "boop"), (wt1(th, 2, "one"), "num1"), (wt1(th, 2, "two"), "num2")]
    ev += [(wt1(th, 3, "good"), "chime"), (wt1(th, 3, "tummy"), "giggle")]
    th = "brave"
    ev += [(wt1(th, 0, "tap"), "tok"), (wt1(th, 0, "kicks"), "boing"), (wt1(th, 0, "high"), "swoopup")]
    ev += [(wt1(th, 1, "boing"), "bigboing")] + [(st, f"hi{k}") for k, st in enumerate(word_times(th, 1, "hi"))]
    ev += [(wt1(th, 2, "done"), "chimes"), (wt1(th, 2, "brave"), "chime")]
    ev += [(wt1(th, 3, "here's"), "whoosh"), (wt1(th, 3, "sticker"), "pop"), (wt1(th, 3, "hooray"), "chimes")]
    for th in THEMES: ev.append((done_t(th), "stamp"))
    oh = outro_hits()
    ev += [(oh["grow"], "pop"), (oh["strong"], "chime"), (oh["doctor"], "chimes"), (oh["along"], "chimes")]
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

    CH = {"Eb": (55, 58, 63), "Gm": (55, 58, 62), "Ab": (56, 60, 63), "Bb": (53, 58, 62)}
    RT = {"Eb": 39, "Gm": 43, "Ab": 44, "Bb": 46}
    prog_ = ["Ab", "Bb"] + ["Eb", "Gm", "Ab", "Bb"] * 4 + ["Ab", "Bb", "Eb"]
    S16 = E / 2
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # log-drum bass on a syncopated 16th pattern (root / octave / fifth)
            for pos, iv, g in ((0, 0, 0.5), (3, 0, 0.32), (6, 7, 0.3), (10, 12, 0.3), (12, 0, 0.36), (14, 7, 0.26)):
                if b == 0 and pos < 8: continue
                add(logdrum(rt + iv), t0 + pos * S16, g)
            # highlife guitar picking (chord tones, 8ths)
            gt = [cm[0] + 12, cm[2] + 12, cm[1] + 12, cm[2] + 12, cm[0] + 12, cm[2] + 12, cm[1] + 12, cm[0] + 24]
            for k in range(8):
                add(ks(gt[k], 0.5, 0.6), t0 + k * E + (0.012 if k % 2 else 0), 0.11 if k % 2 == 0 else 0.08)
            if b >= 1:
                for j in range(16): add(shaker(j % 2 == 1), t0 + j * S16, 0.05 if j % 2 else 0.028)
                add(kick(), t0, 0.32); add(kick(), t0 + 8 * S16, 0.26); add(kick(), t0 + 11 * S16, 0.12)
                for p in (4, 12): add(clap(), t0 + p * S16, 0.14)
                for p in (3, 6, 10, 14): add(rim(), t0 + p * S16, 0.05)
            if role == 3 or b in (1, 19):
                # talking-drum fill at the bar end
                add(talk(170, 1.45), t0 + 12 * S16, 0.12); add(talk(200, 1.35), t0 + 14 * S16, 0.1); add(talk(150, 1.6, 0.4), t0 + 15 * S16, 0.1)
            if role in (1, 3) or b == 18:
                # kalimba answer lick in the gap after the sung line
                lick = [cm[2] + 24, cm[1] + 24, cm[0] + 24, cm[1] + 24]
                for j, m in enumerate(lick): add(kalimba(m, 0.7), t0 + 6 * E + j * S16, 0.06)
            if role == 0:
                add(bell(N["Bb6"], 1.2), t0 - 0.05, 0.045); add(bell(N["Eb7"], 1.2), t0 + 0.22, 0.035)
        else:
            for j, m in enumerate((51, 55, 58, 63, 67, 70, 75, 79)): add(kalimba(m, 1.4), t0 + j * 0.04, 0.09)
            for m in (cm[0] + 12, cm[1] + 12, cm[2] + 12): add(ks(m, 1.4, 0.7), t0 + 0.02, 0.12)
            add(logdrum(rt, 0.8), t0, 0.5); add(kick(), t0, 0.4)
    # intro hook: talking-drum "doo-DUN" call, two wooden knocks, kalimba run
    add(talk(150, 1.5, 0.35), 0.05, 0.16); add(talk(190, 1.6, 0.45), 0.4, 0.16)
    add(knock(190), 1.0, 0.25); add(knock(170), 1.3, 0.25)
    for j, m in enumerate((63, 67, 70, 75, 79, 82, 87)): add(kalimba(m, 0.6), 1.55 + j * 0.06, 0.07)
    for k in range(len(TITLE_T)):
        add(glock(N["Eb6"] + [0, 4, 7, 12][k], 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.15)
        elif kind == "tink": add(bell(N["Bb6"] + 12, 0.6), st, 0.08)
        elif kind == "chime": add(bell(N["Eb7"], 0.8), st, 0.08); add(bell(N["Bb7"], 0.8), st + 0.07, 0.05)
        elif kind == "chimes": chimes_up(st, 0.035)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "bigboing": add(boing(150, 0.6), st, 0.16)
        elif kind.startswith("hi"):
            k = int(kind[2:]); add(boing(240 + 60 * k, 0.3), st, 0.08); add(glock(N["Eb6"] + [0, 4, 7][k % 3], 0.5), st, 0.05)
        elif kind == "knock": add(knock(190), st, 0.3); add(knock(175), st + 0.14, 0.22)
        elif kind == "door": add(slidew(380, 520, 0.45), st, 0.025); add(whoosh(0.4, 6), st + 0.1, 0.08)
        elif kind == "ratchet":
            for j in range(6): add(rim(), st + j * 0.06, 0.06)
        elif kind == "stretch": add(slidew(300, 900, 0.5), st, 0.05)
        elif kind == "giggle":
            for j in range(4): add(bloop(700 + 120 * j, 950 + 120 * j, 0.07), st + j * 0.085, 0.08)
        elif kind == "brr":
            for j in range(6): add(bell(N["Eb7"] + (j % 2) * 3, 0.25), st + j * 0.05, 0.03)
        elif kind == "beat": add(heartbeat(), st, 0.45); add(heartbeat(), st + 0.17, 0.3)
        elif kind == "inhale": add(breath(0.7, True), st, 0.22)
        elif kind == "exhale": add(breath(1.0, False), st, 0.22)
        elif kind == "click": add(rim(), st, 0.12); add(bell(N["Bb6"] + 12, 0.4), st + 0.04, 0.05)
        elif kind == "ahh": add(slidew(500, 760, 0.45), st, 0.03)
        elif kind == "boop": add(bloop(900, 600, 0.12), st, 0.1)
        elif kind.startswith("num"):
            k = int(kind[3:]) - 1; add(glock(N["Eb6"] + [0, 4][k], 0.8), st, 0.09); add(bell(N["Eb7"] + [0, 4][k], 0.6), st + 0.05, 0.04)
        elif kind == "tok": add(knock(420), st, 0.2)
        elif kind == "swoopup": add(slidew(400, 1200, 0.35), st, 0.04)
        elif kind == "whoosh": add(whoosh(0.5, 6), st, 0.12)
        elif kind == "stamp":
            add(bloop(600, 1300, 0.12), st, 0.12); add(bell(N["Eb7"], 0.9), st + 0.06, 0.06)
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


# ---------------------------------------------------------------- Doctor Bunny (NEW: white coat + stethoscope)
COAT, COAT_S = (252, 252, 255), (196, 206, 230)
STETH = (88, 98, 128)
STEEL = (205, 212, 225)

@functools.lru_cache(None)
def docbun_img(arms="down", steth=True):
    w, h = 260, 400
    def f(d, s):
        cx = 130
        for k in (-1, 1):
            ell(d, s, (cx + k * 42 - 24, 0, cx + k * 42 + 24, 150), fill=BUN)
            ell(d, s, (cx + k * 42 - 12, 18, cx + k * 42 + 12, 135), fill=BUN_P)
        ell(d, s, (cx - 30, 340, cx - 2, 395), fill=BUN); ell(d, s, (cx + 2, 340, cx + 30, 395), fill=BUN)
        ell(d, s, (cx - 82, 203, cx + 82, 388), fill=COAT, outline=COAT_S, width=3)
        poly(d, s, [(cx - 34, 222), (cx + 34, 222), (cx, 300)], fill=BUN_L)
        line(d, s, [(cx - 36, 220), (cx, 302)], COAT_S, 4); line(d, s, [(cx + 36, 220), (cx, 302)], COAT_S, 4)
        line(d, s, [(cx, 302), (cx, 386)], COAT_S, 3)
        for yy in (318, 348): ell(d, s, (cx - 6, yy, cx + 6, yy + 12), fill=COAT_S)
        d.rectangle([(cx + 26) * s, 300 * s, (cx + 62) * s, 338 * s], outline=COAT_S, width=3 * s)
        d.rectangle([(cx + 34) * s, 286 * s, (cx + 41) * s, 306 * s], fill=BLUE)
        d.rectangle([(cx + 46) * s, 290 * s, (cx + 53) * s, 306 * s], fill=RED)
        for k in (-1, 1):
            if arms == "up":
                ell(d, s, (cx + k * 78 - 20, 150, cx + k * 78 + 20, 250), fill=COAT, outline=COAT_S, width=3)
                ell(d, s, (cx + k * 78 - 16, 144, cx + k * 78 + 16, 176), fill=BUN)
            elif arms == "reach" and k == -1:
                ell(d, s, (cx - 128, 222, cx - 48, 260), fill=COAT, outline=COAT_S, width=3)
                ell(d, s, (cx - 130, 225, cx - 100, 257), fill=BUN)
            else:
                ell(d, s, (cx + k * 78 - 18, 240, cx + k * 78 + 18, 330), fill=COAT, outline=COAT_S, width=3)
                ell(d, s, (cx + k * 78 - 15, 304, cx + k * 78 + 15, 336), fill=BUN)
        if steth:
            line(d, s, [(cx - 40, 226), (cx - 47, 262), (cx - 32, 294)], STETH, 6)
            line(d, s, [(cx + 40, 226), (cx + 45, 258)], STETH, 6)
            ell(d, s, (cx - 44, 290, cx - 20, 314), fill=STEEL, outline=STETH, width=3)
        ell(d, s, (cx - 85, 105, cx + 85, 255), fill=BUN)
        ell(d, s, (cx - 40, 175, cx + 40, 235), fill=BUN_L)
        for k in (-1, 1):
            ell(d, s, (cx + k * 36 - 12, 150, cx + k * 36 + 12, 176), fill=INK)
            ell(d, s, (cx + k * 36 - 4, 154, cx + k * 36 + 4, 162), fill=(255, 255, 255))
            ell(d, s, (cx + k * 58 - 14, 188, cx + k * 58 + 14, 204), fill=BUN_P)
        poly(d, s, [(cx - 10, 186), (cx + 10, 186), (cx, 198)], fill=BUN_P)
        d.arc([(cx - 22) * s, 190 * s, cx * s, 214 * s], 0, 180, fill=INK, width=4 * s)
        d.arc([cx * s, 190 * s, (cx + 22) * s, 214 * s], 0, 180, fill=INK, width=4 * s)
        # head mirror band
        d.arc([(cx - 70) * s, 92 * s, (cx + 70) * s, 170 * s], 200, 340, fill=(120, 130, 160), width=6 * s)
        ell(d, s, (cx - 18, 92, cx + 18, 128), fill=STEEL, outline=(120, 130, 160), width=4)
        ell(d, s, (cx - 7, 103, cx + 7, 117), fill=(250, 250, 255))
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def docbun_scaled(arms, steth, s):
    spr = docbun_img(arms, steth)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_docbun(img, t, x, ground, s=1.0, arms="down", hop=0.0, steth=True):
    spr = docbun_scaled(arms, steth, round(s, 3))
    shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)
    # paw position of the reaching (left) arm
    return x - 130 * s + 15 * s, ground + 6 - hop - 400 * s + 241 * s

# ---------------------------------------------------------------- props (original simple designs)
def doc_bag(d, x, ground, s=1.0):
    d.rounded_rectangle([x - 80 * s, ground - 110 * s, x + 80 * s, ground], int(26 * s), fill=(150, 90, 60))
    d.arc([x - 40 * s, ground - 150 * s, x + 40 * s, ground - 80 * s], 180, 360, fill=(110, 65, 45), width=int(12 * s))
    d.rectangle([x - 80 * s, ground - 84 * s, x + 80 * s, ground - 72 * s], fill=(120, 72, 50))
    heart(d, x, ground - 46 * s, 22 * s, (255, 110, 150))

def height_chart(d, x0=200, x1=460, y0=470, y1=1150):
    d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1], 24, fill=(255, 255, 255))
    cols = [(255, 160, 160), (255, 205, 140), (255, 235, 140), (170, 230, 160), (150, 210, 255), (200, 170, 250)]
    hh = (y1 - y0) / 6
    for k in range(6):
        d.rectangle([x0, y0 + k * hh, x1, y0 + (k + 1) * hh], fill=lighter(cols[k], 30))
    for yy in range(int(y0), int(y1), 28):
        L = 34 if (yy - y0) % 112 < 28 else 18
        d.line([(x0, yy), (x0 + L, yy)], fill=(120, 110, 150), width=4)
    # little smiling sun on top
    d.ellipse([(x0 + x1) / 2 - 34, y0 - 74, (x0 + x1) / 2 + 34, y0 - 6], fill=YEL)
    cx = (x0 + x1) / 2
    d.ellipse([cx - 14, y0 - 48, cx - 6, y0 - 38], fill=INK); d.ellipse([cx + 6, y0 - 48, cx + 14, y0 - 38], fill=INK)
    d.arc([cx - 14, y0 - 44, cx + 14, y0 - 22], 20, 160, fill=INK, width=4)

def scale_base(d, x, ground):
    d.rounded_rectangle([x - 150, ground - 44, x + 150, ground], 14, fill=(236, 240, 250), outline=(170, 180, 205), width=4)
    d.rectangle([x - 120, ground - 44, x + 120, ground - 34], fill=(120, 200, 180))

def scale_dial(d, x, ground, needle, top=690):
    d.rectangle([x - 9, top, x + 9, ground - 10], fill=(170, 180, 205))
    d.ellipse([x - 70, top - 70, x + 70, top + 70], fill=(236, 240, 250), outline=(120, 200, 180), width=10)
    for k in range(9):
        a = math.radians(-210 + k * 30)
        d.line([(x + 46 * math.cos(a), top + 46 * math.sin(a)), (x + 58 * math.cos(a), top + 58 * math.sin(a))], fill=(120, 110, 150), width=4)
    a = math.radians(-210 + 240 * needle)
    d.line([(x, top), (x + 50 * math.cos(a), top + 50 * math.sin(a))], fill=RED, width=7)
    d.ellipse([x - 9, top - 9, x + 9, top + 9], fill=RED)

def door(img, x0, x1, y0, y1, o, shake=0.0):
    d = ImageDraw.Draw(img)
    d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1], fill=(255, 250, 240))
    d.rectangle([x0, y0, x1, y1], fill=(250, 232, 210))
    d.rectangle([x0, y1 - 60, x1, y1], fill=(235, 215, 195))
    if o < 1.0:
        w2 = (x1 - x0) * (1 - 0.85 * o)
        L = x1 - w2 + shake
        pts = [(L, y0 - 8 * o), (x1 + shake * 0.3, y0), (x1 + shake * 0.3, y1), (L, y1 + 8 * o)]
        d.polygon(pts, fill=(110, 170, 210))
        if o < 0.6:
            d.rounded_rectangle([L + 0.18 * w2, y0 + 60, L + 0.82 * w2, y0 + 220], 10, fill=(140, 195, 230))
            d.rounded_rectangle([L + 0.18 * w2, y0 + 270, L + 0.82 * w2, y1 - 70], 10, fill=(140, 195, 230))
            d.ellipse([L + 18, (y0 + y1) / 2 - 14, L + 46, (y0 + y1) / 2 + 14], fill=GOLD)

def tiles(d, y, c1, c2, sz=70):
    d.rectangle([0, y, W, H], fill=c1)
    for j, yy in enumerate(range(y, H, sz)):
        for i, xx in enumerate(range(-sz // 2 * (j % 2), W, sz)):
            if (i + j) % 2 == 0: d.rectangle([xx, yy, xx + sz, yy + sz], fill=c2)

def exam_bed(d, x0=40, x1=560, top=990):
    for x in (x0 + 40, x1 - 40): d.rectangle([x - 10, top + 40, x + 10, 1150], fill=(170, 180, 205))
    d.rounded_rectangle([x0, top, x1, top + 54], 20, fill=(120, 200, 180))
    d.rectangle([x0 + 70, top + 4, x1 - 40, top + 20], fill=(255, 255, 255))
    d.rounded_rectangle([x0, top - 40, x0 + 120, top + 10], 18, fill=(150, 215, 195))

def monitor(img, t, x0, y0, x1, y1, beats, amt=1.0):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], 26, fill=(200, 210, 230))
    d.rounded_rectangle([x0, y0, x1, y1], 18, fill=(30, 45, 80))
    if amt <= 0: return
    mid = y0 + (y1 - y0) * 0.68
    pts = []
    span = 2.4
    for i in range(121):
        xx = x0 + 20 + (x1 - x0 - 40) * i / 120
        tt = t - span + span * i / 120
        v = 0.0
        for st in beats:
            dt = tt - st
            if 0 <= dt < 0.2: v += math.sin(dt / 0.2 * 2 * math.pi) * (1 - dt / 0.2) * 1.0
            dt2 = tt - st - 0.17
            if 0 <= dt2 < 0.16: v += math.sin(dt2 / 0.16 * 2 * math.pi) * 0.5
        pts.append((xx, mid - v * 60 * amt))
    d.line(pts, fill=(120, 255, 170), width=5)
    p = pulse(t, beats, 0.3)
    hx, hy = x0 + 70, y0 + 62
    heart(d, hx, hy, 30 * (1 + 0.45 * p), (255, 90, 130))

def penlight(img, x, y, ang, on=0.0, target=None, beam_w=60):
    """small penlight held at (x, y), pointing at angle ang (deg, 0 = right). Returns tip."""
    d = ImageDraw.Draw(img)
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    L = 120; r = 13
    tip = (x + c * L * 0.75, y + s_ * L * 0.75); tail = (x - c * L * 0.25, y - s_ * L * 0.25)
    if on > 0 and target is not None:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        tx, ty = target
        nx, ny = -(ty - tip[1]), (tx - tip[0]); nl = math.hypot(nx, ny) or 1
        nx, ny = nx / nl * beam_w, ny / nl * beam_w
        gd.polygon([tip, (tx + nx, ty + ny), (tx - nx, ty - ny)], fill=(255, 245, 160, int(120 * on)))
        gd.ellipse([tx - beam_w, ty - beam_w, tx + beam_w, ty + beam_w], fill=(255, 250, 190, int(90 * on)))
        img.alpha_composite(g); d = ImageDraw.Draw(img)
    pn = (-s_ * r, c * r)
    d.polygon([(tail[0] + pn[0], tail[1] + pn[1]), (tip[0] + pn[0], tip[1] + pn[1]), (tip[0] - pn[0], tip[1] - pn[1]), (tail[0] - pn[0], tail[1] - pn[1])], fill=(90, 150, 230))
    d.ellipse([tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r], fill=(255, 250, 200) if on > 0 else STEEL)
    d.line([(x - c * 10 + pn[0] * 1.3, y - s_ * 10 + pn[1] * 1.3), (x + c * 30 + pn[0] * 1.3, y + s_ * 30 + pn[1] * 1.3)], fill=STEEL, width=5)
    return tip

def reflex_hammer(img, x, y, ang):
    d = ImageDraw.Draw(img)
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    L = 140
    hx, hy = x + c * L, y + s_ * L
    d.line([(x - c * 20, y - s_ * 20), (hx, hy)], fill=(170, 180, 205), width=10)
    # triangular rubber head, perpendicular to the handle
    pn = (-s_, c)
    pts = [(hx + pn[0] * 42, hy + pn[1] * 42), (hx - pn[0] * 34 + c * 16, hy - pn[1] * 34 + s_ * 16), (hx - pn[0] * 34 - c * 16, hy - pn[1] * 34 - s_ * 16)]
    d.polygon(pts, fill=ORANGE, outline=(200, 100, 20))
    return hx, hy

def sticker(img, x, y, r, rot=0.0):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)
    d.polygon(star_pts(x, y - r * 0.12, r * 0.62, 0.48, rot), fill=YEL, outline=(205, 130, 20))
    if r > 26:
        f = font(max(10, int(r * 0.36)), True)
        outlined(d, (x, y + r * 0.62), "BRAVE", f, WHITE, stroke=(205, 120, 20), sw=max(2, int(r * 0.07)), anchor="mm")

def sticker_jar(d, x, ground):
    d.rounded_rectangle([x - 60, ground - 130, x + 60, ground], 20, fill=(220, 240, 255), outline=(170, 200, 230), width=5)
    d.rounded_rectangle([x - 52, ground - 150, x + 52, ground - 126], 8, fill=(255, 130, 160))
    for k, (dx, dy) in enumerate(((-26, -30), (12, -40), (-10, -72), (28, -90), (-30, -104))):
        d.ellipse([x + dx - 16, ground + dy - 16, x + dx + 16, ground + dy + 16], fill=[GOLD, PINK, PIPC, MINT, YEL][k])

def wall_frame(d, box, inner, deco=None):
    d.rounded_rectangle(box, 14, fill=(255, 250, 240))
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=inner)
    if deco == "heart": heart(d, (x0 + x1) / 2, (y0 + y1) / 2 - 6, (x1 - x0) * 0.22, (255, 110, 150))
    if deco == "shapes":
        cx = (x0 + x1) / 2
        rows = [(1, 54), (2, 36), (3, 24), (4, 16)]
        yy = y0 + 50
        for n, r in rows:
            for i in range(n):
                xx = cx + (i - (n - 1) / 2) * r * 2.6
                k = (i + n) % 3
                c = [RED, BLUE, GREEN][k]
                if k == 0: d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=c)
                elif k == 1: d.rectangle([xx - r, yy - r, xx + r, yy + r], fill=c)
                else: d.polygon([(xx, yy - r), (xx + r, yy + r), (xx - r, yy + r)], fill=c)
            yy += r * 2 + 26

def clinic(d, x0, x1, top, ground, wall=(255, 245, 235), roof=(110, 200, 180)):
    d.rectangle([x0, top, x1, ground], fill=wall)
    d.rounded_rectangle([x0 - 30, top - 40, x1 + 30, top + 20], 20, fill=roof)
    cx = (x0 + x1) / 2
    d.ellipse([cx - 66, top - 120, cx + 66, top + 12], fill=WHITE, outline=roof, width=10)
    heart(d, cx, top - 60, 40, (255, 100, 140))
    d.rounded_rectangle([cx - 80, ground - 230, cx + 80, ground], 16, fill=(110, 170, 210))
    d.rectangle([cx - 4, ground - 225, cx + 4, ground], fill=(90, 140, 185))
    for wx in (x0 + 90, x1 - 90):
        d.rounded_rectangle([wx - 70, top + 80, wx + 70, top + 200], 14, fill=(200, 235, 255), outline=WHITE, width=8)
        d.rectangle([wx - 74, top + 200, wx + 74, top + 222], fill=roof)
    for bx in (x0 + 40, x1 - 40):
        for dx, r in ((-30, 40), (10, 50), (45, 36)):
            d.ellipse([bx + dx - r, ground - r * 1.4, bx + dx + r, ground + 10], fill=(110, 190, 120))

# ---------------------------------------------------------------- backgrounds
def background(theme):
    if theme == "intro":
        bg = vgrad((180, 225, 255), (235, 248, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 200, 600, 0.7); cloud(d, 900, 560, 0.6)
        d.rectangle([0, 1100, W, H], fill=(150, 210, 130))
        clinic(d, 380, 1000, 760, 1150)
        d.rectangle([0, 1150, W, H], fill=(140, 205, 120))
        d.polygon([(600, 1150), (780, 1150), (900, 1400), (480, 1400)], fill=(240, 225, 200))
        flowers(d, 18, 1170, 1240, 4)
        return bg
    if theme == "measure":
        bg = vgrad((205, 242, 228), (226, 250, 240)).convert("RGBA"); d = ImageDraw.Draw(bg)
        d.rectangle([0, 900, W, 916], fill=(255, 255, 255))
        height_chart(d)
        wall_frame(d, (560, 470, 720, 620), (255, 235, 240), "heart")
        tiles(d, 1150, (235, 230, 245), (222, 216, 236))
        return bg
    if theme == "heart":
        bg = vgrad((255, 228, 212), (255, 240, 228)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x in range(30, W, 90): d.line([(x, 420), (x, 1150)], fill=(255, 220, 202), width=24)
        wall_frame(d, (80, 520, 300, 760), (220, 245, 255), "shapes")
        exam_bed(d)
        tiles(d, 1150, (240, 225, 215), (228, 210, 200))
        return bg
    if theme == "ahh":
        bg = vgrad((228, 218, 252), (240, 234, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for yy in range(470, 1150, 120):
            for xx in range(60 + (yy // 120 % 2) * 60, W, 120): heart(d, xx, yy, 10, (240, 228, 255))
        wall_frame(d, (60, 470, 260, 830), (255, 255, 255), "shapes")
        d.rounded_rectangle([780, 560, 1010, 600], 10, fill=(200, 170, 130))
        sticker_jar(d, 840, 560)
        d.rounded_rectangle([905, 470, 975, 560], 10, fill=(130, 210, 190))
        tiles(d, 1150, (232, 226, 245), (220, 212, 238))
        return bg
    if theme == "brave":
        bg = vgrad((190, 228, 255), (225, 242, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        rng = random.Random(8)
        for k in range(22):
            x, y = rng.uniform(40, 1040), rng.uniform(450, 1100)
            d.polygon(star_pts(x, y, 14, 0.45, rng.uniform(0, 1)), fill=(210, 236, 255))
        d.rounded_rectangle([60, 600, 340, 640], 10, fill=(200, 170, 130))
        sticker_jar(d, 140, 600)
        doc_bag(d, 270, 600, 0.6)
        tiles(d, 1150, (226, 236, 250), (212, 226, 245))
        return bg
    if theme == "outro":
        bg = vgrad((255, 205, 215), (215, 205, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 540, 640, 260, (255, 240, 210), 110, 6); d = ImageDraw.Draw(bg)
        clinic(d, 300, 780, 760, 1150, (255, 240, 245), (190, 160, 245))
        d.rectangle([0, 1150, W, H], fill=(160, 215, 140))
        flowers(d, 22, 1165, 1240, 9)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- CHECK-UP CARD strip (top device: a clipboard)
STX = [220, 395, 570, 745]
SY = 322

def mini_icon(img, k, x, y, lit):
    d = ImageDraw.Draw(img)
    a = 1.0 if lit else 0.4
    def c(col): return blend((180, 175, 200), col, a)
    if k == 0:
        d.rounded_rectangle([x - 32, y + 6, x + 32, y + 26], 6, fill=c((120, 200, 180)))
        d.ellipse([x - 22, y - 34, x + 22, y + 10], fill=c((236, 240, 250)), outline=c((120, 200, 180)), width=5)
        d.line([(x, y - 12), (x + 12, y - 24)], fill=c(RED), width=4)
    elif k == 1:
        heart(d, x, y - 8, 28, c((255, 90, 130)))
        d.line([(x - 26, y - 6), (x - 10, y - 6), (x - 4, y - 20), (x + 4, y + 8), (x + 10, y - 6), (x + 26, y - 6)], fill=c(WHITE), width=4)
    elif k == 2:
        d.rounded_rectangle([x - 30, y - 10, x + 18, y + 6], 6, fill=c((90, 150, 230)))
        d.ellipse([x + 12, y - 12, x + 32, y + 8], fill=c((255, 240, 150)))
        d.polygon([(x + 30, y - 4), (x + 44, y - 22), (x + 44, y + 14)], fill=c((255, 230, 120)))
    else:
        d.ellipse([x - 30, y - 34, x + 30, y + 26], fill=c(GOLD))
        d.polygon(star_pts(x, y - 4, 22, 0.48), fill=c(YEL))

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([110, SY - 70, 970, SY + 72], 30, fill=(185, 130, 85))
    d.rounded_rectangle([126, SY - 56, 954, SY + 60], 20, fill=(255, 253, 246))
    d.rounded_rectangle([480, SY - 86, 600, SY - 50], 14, fill=(200, 205, 220), outline=(140, 150, 175), width=4)
    dts = [done_t(th) for th in THEMES]
    n = 4 if all_lit else sum(t >= x for x in dts)
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; lit = k < n or k == cur
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 46 * (1 + 0.15 * pul)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=(240, 250, 255) if lit else (236, 232, 244), outline=(120, 200, 180) if lit else (205, 200, 220), width=5)
        mini_icon(img, k, x, SY + 2, lit); d = ImageDraw.Draw(img)
        if k < n:
            p = pop_in(t, dts[k], 0.4) if not all_lit else 1.0
            if p > 0:
                heart(d, x + 36, SY - 30, 18 * min(1.15, p), (255, 100, 150))
    np_ = int(80 * (1 + 0.25 * (pulse(t, dts, 0.4) if not all_lit else 0)))
    outlined(d, (872, SY - 12), f"{n}/4", font(min(np_, 96) - 6, True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (872, SY + 40), "CHECK-UP", font(24, True), (120, 200, 180), stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(104 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TFACT[th]
    outlined(d, (540, 190), sub, fit_font(d, sub, 54, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def big_number(img, t, st, num, x, y, col=YEL, dur=0.9, size=150):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    sc = ease_back(min(1, q / 0.3))
    d = ImageDraw.Draw(img)
    outlined(d, (x, y - 40 * q), str(num), font(max(10, int(size * sc)), True), col, stroke=WHITE, sw=10, anchor="mm")

# ---------------------------------------------------------------- lyrics
HC = (255, 110, 150)
LC = (255, 200, 60)
COLW = {"knock": (200, 150, 100), "doctor": MINT, "bunny's": BUNC, "check-up": MINT, "fear": PIPC, "scale": MINT,
        "tall": MINT, "wow": YEL, "growing": (130, 220, 120), "big": (130, 220, 120), "small": (130, 220, 120),
        "cold": ICE, "shiny": ICE, "chest": HC, "listen": HC, "heartbeat": HC, "yes": PIPC, "thump": HC, "beating": HC,
        "strong": HC, "breath": ICE, "breathe": ICE, "out": ICE, "long": ICE, "light": LC, "shining": LC, "bright": LC,
        "open": (255, 150, 60), "wide": (255, 150, 60), "ahh": (255, 150, 60), "peek": LC, "ears": PIPC, "one": YEL,
        "two": YEL, "good": (130, 220, 120), "tummy": PINK, "tap": ORANGE, "knee": ORANGE, "kicks": ORANGE,
        "high": ORANGE, "boing": ORANGE, "leg": ORANGE, "hi": PIPC, "done": YEL, "brave": GOLD, "sticker": GOLD,
        "hip": YEL, "hooray": YEL, "doctors": MINT, "help": MINT, "grow": (130, 220, 120), "thank": PINK, "you": PINK,
        "sing": PIPC, "along": PIPC, "pip": PIPC, "time": MINT}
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

def hop_arc(t, times, dur=0.38, h=60):
    v = 0.0
    for st in times:
        if st - 0.08 <= t < st - 0.08 + dur: v = max(v, h * math.sin(math.pi * (t - st + 0.08) / dur))
    return v

def scene_measure(img, t):
    th = "measure"
    kn = word_times(th, 0, "knock"); doc, bun = wt1(th, 0, "doctor"), wt1(th, 0, "bunny's")
    scale_t, stand, tall = wt1(th, 2, "scale"), wt1(th, 2, "stand"), wt1(th, 2, "tall")
    wow, big, small = wt1(th, 3, "wow"), wt1(th, 3, "big"), wt1(th, 3, "small")
    fear = wt1(th, 1, "fear")
    # door + Doctor Bunny walking in
    o = smooth(prog(t, doc - 0.1, 0.45))
    sh = 6 * math.sin((t - kn[0]) * 60) * pulse(t, kn, 0.25) if kn else 0
    door(img, 770, 1000, 600, 1150, o, sh)
    for k, st in enumerate(kn):
        burst(img, t, st, "KNOCK!", 885, 560 - 0 * k, (200, 130, 70), 0.55, 76)
    d = ImageDraw.Draw(img)
    # Pip: walks to the scale on "scale"
    PX0, PX1 = 330, 330
    on_scale = t >= scale_t
    hop = hop_arc(t, [scale_t], 0.4, 80)
    ground = PG - (44 if on_scale else 0)
    scale_base(d, 330, PG)
    nd = smooth(prog(t, scale_t + 0.1, 0.5)) * (0.62 + 0.04 * math.sin(t * 9) * (1 - prog(t, scale_t + 0.6, 0.8)))
    scale_dial(d, 105, PG - 10, nd, 760)
    stretch = 0.05 * window_amt(t, tall, line_e(th, 2) + 0.2, 0.25)
    sc = 0.92 * (1 + stretch)
    flip = None
    if t >= wow: flip = 120 if int(t / (2 * E)) % 2 == 0 else 60
    elif t >= fear - 0.1 and t < scale_t: flip = 60
    ret, tilt = draw_pip(img, t, PX0, ground, sc, bob_amp=6 if on_scale else 22, flip_override=flip,
                         joy=(fear <= t < fear + 1.0) or t >= wow, lift=hop)
    # head marker slides down to the top of Pip's head
    head_y = ground + 8 + ret - 400 * sc
    my = 470 + (head_y - 470) * smooth(prog(t, stand, max(0.3, tall - stand + 0.2)))
    if t >= stand - 0.1:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([180, my - 12, 520, my + 6], 6, fill=(190, 130, 80))
        d.rectangle([176, my - 26, 206, my + 20], fill=(160, 105, 65))
    if t >= wow - 0.2:
        d = ImageDraw.Draw(img)
        a = smooth(prog(t, wow - 0.2, 0.4))
        by = head_y + 70
        for x in range(200, 470, 26): d.line([(x, by), (x + 14, by)], fill=(150, 140, 180), width=5)
        outlined(d, (488, by), "BEFORE", font(36, True), (170, 160, 200), stroke=WHITE, sw=5, anchor="lm")
        outlined(d, (530, my - 4), "TODAY!", font(int(46 * (0.7 + 0.3 * pop_in(t, big, 0.35))) if t >= big else 34, True), (90, 200, 120), stroke=WHITE, sw=6, anchor="lm")
        # arrow up between the lines
        if t >= big:
            q = pop_in(t, big, 0.35)
            ax = 470
            d.line([(ax, by - 6), (ax, by - 6 - (by - my - 24) * min(1, q))], fill=(90, 200, 120), width=8)
            d.polygon([(ax - 16, my + 26), (ax + 16, my + 26), (ax, my + 6)], fill=(90, 200, 120))
    burst(img, t, wow, "WOW!", 780, 600, YEL, 0.8, 110)
    burst(img, t, small, "SO BIG!", 760, 600, (90, 200, 120), 1.0, 84)
    # Doctor Bunny
    if t >= doc:
        p = pop_in(t, doc, 0.4)
        bx = 885 - 70 * smooth(prog(t, doc + 0.2, 0.8))
        hop_b = hop_arc(t, [bun, fear], 0.4, 30)
        arms = "up" if (bun <= t < bun + 0.9) or (wow <= t < wow + 1.2) else "down"
        draw_docbun(img, t, bx, PG - 4, 0.95 * max(0.3, min(1, p)), arms, hop_b)
    twinkles(img, t, wow, (150, 600, 560, 1050), 10, 1.4, 4)
    burst(img, t, fear, "NO FEAR!", 640, 900, PIPC, 0.9, 72)
    draw_label(img, t, th)

def scene_heart(img, t):
    th = "heart"
    cold, shiny, chest = wt1(th, 0, "cold"), wt1(th, 0, "shiny"), wt1(th, 0, "chest")
    hb, yes = wt1(th, 1, "heartbeat"), wt1(th, 1, "yes")
    thumps = word_times(th, 2, "thump"); strong = wt1(th, 2, "strong")
    breath, out_, long_ = wt1(th, 3, "breath"), wt1(th, 3, "out"), wt1(th, 3, "long")
    beats = [hb] + thumps + [strong + 0.1, strong + 0.75]
    mon = smooth(prog(t, line_t(th, 1) - 0.2, 0.4))
    monitor(img, t, 620, 450, 1000, 720, beats, mon)
    PX = 320
    # big breath: puff up, then breathe out slowly
    inh = smooth(prog(t, breath - 0.25, 0.6)); exh = smooth(prog(t, out_, max(0.6, long_ - out_ + 0.5)))
    sc = 0.92 * (1 + 0.09 * inh * (1 - exh))
    flip = 60 if t < breath - 0.3 else (120 if inh * (1 - exh) > 0.5 else None)
    ret, tilt = draw_pip(img, t, PX, PG, sc, bob_amp=10, flip_override=flip, joy=(yes <= t < yes + 0.8) or (strong <= t < strong + 1.0),
                         mouth=True if (out_ <= t < long_ + 0.4) else None)
    if out_ <= t:
        bx, by = pip_pt(PX, PG, sc, ret, tilt, 190, 200)
        ems = [(out_ + j * 0.18, bx - 10, by) for j in range(int(min(6, (t - out_) / 0.18 + 1)))]
        puffs(img, t, ems, 0.55, 1.0, (-260, -60))
    # Doctor Bunny with the stethoscope on Pip's chest
    BX = 610
    in_use = cold - 0.2 <= t < out_ - 0.2
    paw = draw_docbun(img, t, BX, PG - 4, 0.95, "reach" if in_use else "down", 0, steth=not in_use)
    d = ImageDraw.Draw(img)
    if in_use:
        cxp, cyp = pip_pt(PX, PG, sc, ret, tilt, 222, 268)
        a = smooth(prog(t, cold - 0.2, 0.4))
        px_, py_ = paw[0] + (cxp - paw[0]) * a, paw[1] + (cyp - paw[1]) * a
        neck = (BX - 30, PG - 4 + 6 - 400 * 0.95 + 232 * 0.95)
        pts = bez(neck, (neck[0] - 20, neck[1] + 120), (px_ + 60, py_ + 110), (px_, py_), 30)
        d.line(pts, fill=STETH, width=7)
        d.ellipse([px_ - 18, py_ - 18, px_ + 18, py_ + 18], fill=STEEL, outline=STETH, width=4)
        if t >= shiny: sparkle4(d, px_ + 16, py_ - 20, 16 * (0.6 + 0.4 * math.sin(t * 8)) ** 2 if t < shiny + 1.0 else 0.1)
        hp = pulse(t, beats, 0.3)
        if t >= hb - 0.1:
            heart(d, px_ - 46, py_ - 6, 22 * (1 + 0.6 * hp), (255, 90, 130))
    burst(img, t, cold, "BRRR!", 520, 760, ICE, 0.6, 72)
    for k, st in enumerate(thumps):
        burst2(img, t, st, "THUMP!", [700, 860, 760][k % 3], 800, WHITE, 0.55, 82, stroke=(255, 90, 130))
    burst(img, t, strong, "STRONG!", 810, 860, HC, 0.9, 80)
    burst(img, t, breath, "BIG BREATH IN...", 610, 790, ICE, 1.0, 64)
    burst(img, t, out_, "...AND OUT!", 640, 790, PIPC, 1.1, 64)
    hearts_up(img, t, strong, 330, 760, 1.3, 6, 3)
    draw_label(img, t, th)

def scene_ahh(img, t):
    th = "ahh"
    light, bright = wt1(th, 0, "light"), wt1(th, 0, "bright")
    open_, ahh, right = wt1(th, 1, "open"), wt1(th, 1, "ahh"), wt1(th, 1, "right")
    peek, one, two = wt1(th, 2, "peek"), wt1(th, 2, "one"), wt1(th, 2, "two")
    good, tummy = wt1(th, 3, "good"), wt1(th, 3, "tummy")
    PX, sc = 360, 1.08
    joy = t >= tummy or (right <= t < right + 0.7)
    lean = 6 * math.sin((t - tummy) * 18) * (1 - prog(t, tummy, 1.4)) if t >= tummy else 0
    ret, tilt = draw_pip(img, t, PX, PG, sc, bob_amp=10, mouth=True if open_ - 0.05 <= t < right + 0.3 else None,
                         joy=joy, flip_override=60 if t < open_ else None, lean=lean)
    beak = pip_pt(PX, PG, sc, ret, tilt, 190, 188)
    earR = pip_pt(PX, PG, sc, ret, tilt, 300, 140); earL = pip_pt(PX, PG, sc, ret, tilt, 80, 140)
    belly = pip_pt(PX, PG, sc, ret, tilt, 190, 300)
    BX = 790
    use = light - 0.3 <= t < good
    paw = draw_docbun(img, t, BX, PG - 4, 0.95, "reach" if use else ("up" if t >= good and int(t / (2 * E)) % 2 == 0 else "down"))
    if use:
        on = smooth(prog(t, light, 0.25))
        if t < peek: tgt = beak
        elif t < two: tgt = earR
        else: tgt = earL
        ang = math.degrees(math.atan2(tgt[1] - paw[1], tgt[0] - paw[0]))
        bw = 60 if t < peek else 40
        penlight(img, paw[0], paw[1], ang, on, (tgt[0], tgt[1]), bw)
    if t >= tummy - 0.1:
        # gentle tummy check: Bunny's paw pats Pip's tummy
        d = ImageDraw.Draw(img)
        q = smooth(prog(t, tummy - 0.1, 0.25)) * (1 - smooth(prog(t, tummy + 1.1, 0.3)))
        if q > 0:
            r = 26 + 4 * math.sin(t * 20)
            d.ellipse([belly[0] - r, belly[1] - r, belly[0] + r, belly[1] + r], fill=BUN)
    burst(img, t, light, "CLICK!", 700, 760, LC, 0.6, 72)
    twinkles(img, t, bright, (500, 650, 900, 950), 8, 1.2, 6)
    burst2(img, t, ahh, "AHH!", 560, 650, WHITE, 1.0, 120, stroke=(255, 150, 60))
    big_number(img, t, one, 1, earR[0] + 90, earR[1] - 110, YEL, 0.9, 140)
    big_number(img, t, two, 2, max(110, earL[0] - 30), earL[1] - 110, YEL, 0.9, 140)
    burst(img, t, good, "ALL GOOD!", 720, 770, (90, 200, 120), 0.9, 80)
    burst(img, t, tummy, "HEE HEE!", 640, 880, PINK, 1.0, 80)
    draw_label(img, t, th)

def scene_brave(img, t):
    th = "brave"
    tap, kicks, high = wt1(th, 0, "tap"), wt1(th, 0, "kicks"), wt1(th, 0, "high")
    boing = wt1(th, 1, "boing"); his = word_times(th, 1, "hi")
    done, brave = wt1(th, 2, "done"), wt1(th, 2, "brave")
    heres, stk, hooray = wt1(th, 3, "here's"), wt1(th, 3, "sticker"), wt1(th, 3, "hooray")
    PX, sc = 320, 0.92
    lift = hop_arc(t, [kicks], 0.5, 60) + hop_arc(t, [boing], 0.45, 70) + hop_arc(t, his, 0.36, 50) + hop_arc(t, [hooray], 0.5, 60)
    lean = -14 * window_amt(t, kicks - 0.05, kicks + 0.35, 0.12)
    flip = None
    if his and his[0] - 0.1 <= t < line_e(th, 1) + 0.3: flip = 120
    if t >= done: flip = 120 if int(t / (2 * E)) % 2 == 0 else 150
    ret, tilt = draw_pip(img, t, PX, PG, sc, flip_override=flip, joy=t >= done or (boing <= t < boing + 0.6), lift=lift, lean=lean)
    d = ImageDraw.Draw(img)
    # kick motion lines near Pip's feet
    if kicks <= t < kicks + 0.5:
        q = (t - kicks) / 0.5
        for k in range(3):
            d.arc([PX + 40 + k * 22, PG - 120 - lift, PX + 170 + k * 22, PG - 10 - lift], 300, 360, fill=(255, 160, 60), width=6)
    # Doctor Bunny with the reflex hammer
    BX = 610
    use = tap - 0.5 <= t < done
    paw = draw_docbun(img, t, BX, PG - 4, 0.95, "reach" if use else ("up" if t >= done and int(t / (2 * E)) % 2 == 1 else "down"))
    if use:
        sw = window_amt(t, tap - 0.12, tap + 0.05, 0.12)
        reflex_hammer(img, paw[0], paw[1], -150 + 60 * sw)
    # Chick hops in to clap at "All done!"
    if t >= done - 0.3:
        cx = 860 - 0 * smooth(prog(t, done - 0.3, 0.5))
        p = pop_in(t, done - 0.3, 0.4)
        draw_chick(img, t, cx, PG + 6, 0.85 * max(0.2, min(1, p)), int(t / E) % 2 == 0, hop_arc(t, [done, brave, hooray], 0.4, 40))
    # the BRAVE star sticker flies from Bunny's paw onto Pip's chest
    chestp = pip_pt(PX, PG, sc, ret, tilt, 190, 290)
    if t >= heres:
        q = smooth(prog(t, heres, max(0.3, stk - heres + 0.15)))
        sx0, sy0 = BX - 60, PG - 330
        x = sx0 + (chestp[0] - sx0) * q; y = sy0 + (chestp[1] - sy0) * q - 140 * math.sin(math.pi * q)
        r = 54 - 16 * q + 6 * pulse(t, [stk + 0.15], 0.3)
        sticker(img, x, y, r, t * 2 * (1 - q))
    burst(img, t, tap, "TAP!", 520, 820, ORANGE, 0.5, 70)
    burst2(img, t, boing, "BOING!", 560, 700, WHITE, 0.7, 110, stroke=ORANGE)
    for k, st in enumerate(his):
        burst(img, t, st, "HI!", [470, 600, 730][k % 3], 760, PIPC, 0.5, 80)
    if t >= done:
        d = ImageDraw.Draw(img)
        q = ease_back(min(1, (t - done) / 0.4))
        if t < heres:
            outlined(d, (560, 610), "ALL DONE!", font(int(96 * q) + 4, True), YEL, stroke=DEEP, sw=10, anchor="mm")
    confetti(img, t, done, 2.2, 30, 5, 450)
    burst(img, t, brave, "SO BRAVE!", 640, 760, GOLD, 0.9, 82)
    burst2(img, t, hooray, "HOORAY!", 600, 620, YEL, 1.1, 110, stroke=DEEP)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [300, 480, 660, 840]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 165), "CHECK-UP TIME!", fit_font(d, "CHECK-UP TIME!", int(132 * sc), 1000), MINT, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 310), "with PIP", fit_font(d, "with PIP", int(118 * sc), 1000), WHITE, stroke=DEEP, sw=13, anchor="mm")
    outlined(d, (540, 430), "a visit to the doctor", fit_font(d, "a visit to the doctor", 60, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    # four check-up icons pop on the title words
    for k, st in enumerate(TITLE_T):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 560
        r = 52 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=(120, 200, 180), width=6)
        tmp = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        mini_icon(tmp, k, 70, 72, True)
        if p != 1.0:
            sz = max(1, int(140 * min(1.15, p)))
            tmp = tmp.resize((sz, sz), Image.LANCZOS)
        img.alpha_composite(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)))
        d = ImageDraw.Draw(img)
    doc_bag(d, 470, 1210, 0.9)
    k1, k2 = 1.0, 1.3
    draw_pip(img, t, 250, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3],
             lift=30 * pulse(t, [TITLE_T[0], TITLE_T[3]], 0.45))
    for k, st in enumerate((k1, k2)):
        burst2(img, t, st, "KNOCK!", [640, 860][k], 900, WHITE, 0.5, 70, stroke=(200, 130, 70))
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    fin = t >= oh["thank"]
    hop = 22 * pulse(t, [oh["grow"], oh["strong"], oh["doctor"], oh["along"]], 0.45)
    draw_docbun(img, t, 560, PG, 0.85, "up" if fin and int(t / (2 * E)) % 2 == 0 else "down", hop * 0.8)
    draw_chick(img, t, 760, PG + 6, 0.85, fin and int(t / E) % 2 == 0, hop)
    ret, tilt = draw_pip(img, t, 290, PG, 0.92, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if fin else 120 if t >= oh["grow"] else None,
                         joy=fin, lift=26 * pulse(t, [oh["strong"], oh["along"]], 0.45))
    cp = pip_pt(290, PG, 0.92, ret, tilt, 190, 290)
    sticker(img, cp[0], cp[1], 38, 0)
    hearts_up(img, t, oh["thank"], 560, 820, 1.4, 6, 2)
    hearts_up(img, t, oh["along"], 300, 820, 1.4, 6, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "CHECK-UP TIME!", fit_font(d, "CHECK-UP TIME!", int(112 * (0.6 + 0.4 * q)), 1000), MINT, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"measure": scene_measure, "heart": scene_heart, "ahh": scene_ahh, "brave": scene_brave}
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
