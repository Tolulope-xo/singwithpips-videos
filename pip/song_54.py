"""Sing with Pip #54 — "Ring the Bells! Count with Pip!" — original COUNTING song about bells.
Original rhyme, original tune (Ab major, 72 BPM, "bouncy ukulele + kazoo march": Karplus-Strong ukulele island strum
(D-DU-UDU), tuba oom-pah bass on 1 + 3, light march snare 2 + 4 with ghost notes, soft bass drum, kazoo answer licks,
glockenspiel sparkles; intro hook = one low tower-bell DONG + tiny jingle shake + ukulele strum run + kazoo ta-da).
Verses I-IV-V-IV (Ab-Db-Eb-Db), intro IV-V, outro IV-V-I.
Format: COUNTING — each verse brings a different kind of bell and line 4 counts them: 1 big gold tower bell (LOW pitch),
2 tiny silver bells on Bunny's hat (HIGH pitch), 3 bronze bells on Chick's jingle stick (LOUD and soft), 4 rainbow
handbells (red, yellow, green, blue) = 10 bells. Every counted bell gets a number badge and rings with its own sound;
the BELL COUNT beam at the top hangs one mini bell per number and the running total climbs 1 -> 3 -> 6 -> 10;
the outro stacks all 10 into a 1-2-3-4 bell triangle. Teaches counting 1-4 and to 10, high/low pitch, loud/soft, colours.
NEW original smiling bells (bell_img: tower bell with clapper, handbell with handle), tiny jingle bells, Bunny's
two-point bell hat, Chick's jingle stick, white bell tower, pitch sign (HIGH/LOW arrow), volume meter, curtain stage.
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
GOLDB = (250, 188, 40)
SILVER = (200, 212, 230)
BRONZE = (214, 138, 70)
HB_COLS = [(235, 70, 70), (255, 205, 40), (60, 185, 95), (70, 140, 240)]
THEMES = ["big", "tiny", "shake", "hand"]
COUNT = {"big": 1, "tiny": 2, "shake": 3, "hand": 4}
TNAME = {"big": "1 BIG BELL!", "tiny": "2 TINY BELLS!", "shake": "3 SHAKY BELLS!", "hand": "4 RAINBOW BELLS!"}
TCOL = {"big": (255, 200, 50), "tiny": (170, 215, 255), "shake": (255, 160, 90), "hand": (120, 220, 140)}
SUB = {"big": "Big bells sing LOW!", "tiny": "Little bells sing HIGH!", "shake": "Shake them LOUD... and soft!", "hand": "Ring them one by one!"}
CNAME = {"big": "1 big bell!", "tiny": "2 tiny bells!", "shake": "3 shaky bells!", "hand": "4 rainbow bells!"}
RINGW = {"big": "dong", "tiny": "tingaling", "shake": "shake", "hand": "ding"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["D#5", "C5", "D#5", "G#5", "G5", "F5", "D#5"]
M2 = ["F5", "C#5", "F5", "G#5", "F5", "D#5", "C#5"]
M3 = ["D#5", "G5", "A#5", "G5", "D#5", "F5", "G5"]
M4 = ["G#5", "F5", "D#5", "C#5", "C5", "A#4", "G#4"]
MO1 = ["C#5", "F5", "G#5", "F5", "C#5", "C5", "A#4"]
MO2 = ["D#5", "G5", "A#5", "G#5", "G5", "D#5", "G#5"]

VERSES = [
    ("big", ["Up in the tow-er so tall,", "hangs a big bell, gold and round.",
             "Big bells sing a low, low song:", "One big bell goes dong, dong, dong!"]),
    ("tiny", ["Bun-ny's hat has ti-ny bells,", "jin-gle, jin-gle, when she hops.",
              "Lit-tle bells sing high, high, high!", "Count them: one, two! Ting~a~ling!"]),
    ("shake", ["Chick has bells up-on a stick,", "shake them loud, then shake them soft.",
               "Loud and soft, now you try too!", "One, two, three bells! Shake, shake, shake!"]),
    ("hand", ["Pip has Hand~bells in a row,", "red and yel-low, green and blue.",
              "Ring them one by one with me:", "One, two, three, four! Ding, ding, ding!"]),
]
OUTRO = ["Big and lit-tle, loud and soft,", "ten bright bells! We count-ed all!"]
TITLE_WORDS = ["Ring", "the", "bells,", "count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("big", 2, 6), ("tiny", 6, 10), ("shake", 10, 14), ("hand", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.1 * E for k in range(6)]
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

NUMW = ("one", "two", "three", "four")
def count_times(th):
    L = line_of(th, 3)
    v = [st for (w, n), st in zip(L["words"], L["wt"]) if _key(w) in NUMW]
    return v[:COUNT[th]]
def ring_times(th):
    return word_times(th, 3, RINGW[th])
def total_t(th):
    """the 'n!' burst: first ring word of the count line (dong / tingaling / bells / ding)."""
    if th == "shake": return wt1(th, 3, "bells")
    return ring_times(th)[0]
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)
def count_before(th):
    return sum(COUNT[x] for x in THEMES[:THEMES.index(th)])

def outro_hits():
    return dict(big=wt1("outro", 0, "big"), little=wt1("outro", 0, "little"), loud=wt1("outro", 0, "loud"),
                soft=wt1("outro", 0, "soft"), ten=wt1("outro", 1, "ten"), bells=wt1("outro", 1, "bells"),
                counted=wt1("outro", 1, "counted"), all=wt1("outro", 1, "all"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        ev += [(st, ("count", (th, k))) for k, st in enumerate(count_times(th))]
        ev += [(st, ("ring", (th, k))) for k, st in enumerate(ring_times(th))]
        ev.append((total_t(th), ("total", th)))
    # verse 1: tower + big bell
    ev.append((wt1("big", 0, "up") - 0.1, ("whoosh", 0)))
    ev.append((wt1("big", 1, "hangs") - 0.15, ("whoosh", 1)))
    ev.append((wt1("big", 1, "gold"), ("chimes", 0)))
    ev += [(st, ("lowbell", k)) for k, st in enumerate(word_times("big", 2, "low"))]
    # verse 2: Bunny + hat
    ev.append((wt1("tiny", 0, "bunny's") - 0.3, ("hop", 0)))
    ev.append((wt1("tiny", 0, "hat"), ("pop", 0)))
    ev += [(st, ("jingle", k)) for k, st in enumerate(word_times("tiny", 1, "jingle"))]
    ev.append((wt1("tiny", 1, "hops"), ("hop", 1)))
    ev += [(st, ("ting", k)) for k, st in enumerate(word_times("tiny", 2, "high"))]
    # verse 3: Chick's stick, loud + soft
    ev.append((wt1("shake", 0, "stick"), ("jingle", 2)))
    ev.append((wt1("shake", 1, "loud"), ("shake_loud", 0)))
    ev.append((wt1("shake", 1, "soft"), ("shake_soft", 0)))
    ev.append((wt1("shake", 2, "loud"), ("shake_loud", 1)))
    ev.append((wt1("shake", 2, "soft"), ("shake_soft", 1)))
    ev.append((wt1("shake", 2, "you"), ("chimes", 1)))
    # verse 4: handbells
    ev.append((wt1("hand", 0, "handbells") - 0.05, ("pops4", 0)))
    for k, w in enumerate(("red", "yellow", "green", "blue")):
        ev.append((wt1("hand", 1, w), ("hbell", k)))
    ev += [(st, ("wiggle", k)) for k, st in enumerate(word_times("hand", 2, "one"))]
    oh = outro_hits()
    ev += [(oh["big"], ("lowbell", 9)), (oh["little"], ("ting", 9)), (oh["loud"], ("shake_loud", 9)),
           (oh["soft"], ("shake_soft", 9)), (oh["all"], ("chimes", 4))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(54)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def uke(m, d=0.38):
        # Karplus-Strong nylon pluck, bright attack, quick decay (ukulele)
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(m + 7).uniform(-1, 1, L)
        buf = np.convolve(buf, np.ones(2) / 2, "same")
        y = np.zeros(nn)
        for i in range(nn):
            y[i] = buf[i % L]
            buf[i % L] = 0.989 * 0.5 * (buf[i % L] + buf[(i + 1) % L])
        t = T(d)
        return y * np.minimum(1, t / 0.002) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def tuba(m, d=0.5):
        t = T(d); f = midi_f(m)
        ph = 2 * np.pi * f * t
        y = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph) + 0.08 * np.sin(4 * ph)
        return y * np.minimum(1, t / 0.03) * np.exp(-t * 2.2) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def snare(g=False):
        t = T(0.18); x = np.random.default_rng(3 + g).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)
        return (x * np.exp(-t * (30 if not g else 55)) * 0.8 + body * 0.5) * np.minimum(1, t * 900)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 55 + 80 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    def kazoo(m, d):
        # buzzy kazoo: bright saw with vibrato, a hummy formant + a little noise
        t = T(d); vib = 1 + 0.012 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.12)
        ph = 2 * np.pi * np.cumsum(midi_f(m) * vib) / SR
        y = sum(np.sin(k * ph) / k * (1.4 if k in (3, 4, 5) else 1.0) for k in range(1, 14))
        y += 0.08 * rng.standard_normal(len(t))
        return y / 3 * env_ad(t, d, 0.03, 0.05)
    @functools.lru_cache(None)
    def glock(m, d=0.8):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 12)) * np.exp(-t * 4) * np.minimum(1, t * 900)
    @functools.lru_cache(None)
    def tower_bell(m, d=3.0):
        # church-style bell partials: hum, prime, minor third, fifth, octave, upper partials
        t = T(d); f = midi_f(m)
        parts = ((0.5, 0.7, 0.8), (1.0, 1.0, 1.2), (1.183, 0.6, 1.6), (1.506, 0.35, 2.0), (2.0, 0.45, 2.4), (2.66, 0.25, 3.5), (3.01, 0.18, 4.5))
        y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dc) for r, a, dc in parts)
        strike = np.random.default_rng(m).standard_normal(len(t)) * np.exp(-t * 70) * 0.25
        return (y + strike) * np.minimum(1, t * 800)
    @functools.lru_cache(None)
    def jingle(acc=False):
        t = T(0.16); r = np.random.default_rng(5 + acc); x = r.standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        y = x * np.exp(-t * 35)
        for f in (5200, 6900, 8100): y += 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 28)
        return y * np.minimum(1, t / 0.004) * (1.0 if acc else 0.6)
    def shake(d=0.5, g=1.0, seed=0):
        for j in range(int(d / 0.045)):
            add(jingle(j % 2 == 0), st_shake[0] + j * 0.045 + 0.006 * ((j * 7 + seed) % 3), g * (0.7 + 0.3 * math.sin(j)))
    st_shake = [0.0]
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    @functools.lru_cache(None)
    def ting(m):
        t = T(0.9); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 8)) * np.exp(-t * 5) * np.minimum(1, t * 1500)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    def pop_s():
        t = T(0.12); f = 300 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def chimes_up(st, g=0.035):
        for j, m in enumerate([80, 84, 87, 92, 96]): add(bell(m, 1.1), st + j * 0.06, g)

    # chords + bass — Ab major, I-IV-V-IV
    CH = {"Ab": (56, 60, 63, 68), "Db": (56, 61, 65, 68), "Eb": (55, 58, 63, 67)}
    RT = {"Ab": 44, "Db": 49, "Eb": 51}
    STRUM = {"Ab": (60, 63, 68, 72), "Db": (61, 65, 68, 73), "Eb": (63, 67, 70, 75)}
    prog_ = ["Db", "Eb"] + ["Ab", "Db", "Eb", "Db"] * 4 + ["Db", "Eb", "Ab"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; rt = RT[ch]; st = STRUM[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # ukulele island strum D . D U . U D U (8ths), down = low->high, up = high->low
            for k, dirn in ((0, 1), (2, 1), (3, -1), (5, -1), (6, 1), (7, -1)):
                if b == 0 and k < 4: continue
                notes = st if dirn > 0 else st[::-1]
                g = 0.075 if k in (0, 6) else 0.05
                for j, m in enumerate(notes): add(uke(m), t0 + k * E + j * 0.012, g)
            if b >= 1:
                add(tuba(rt - 12, 0.55), t0, 0.32); add(tuba(rt - 5, 0.55), t0 + 4 * E, 0.26)
                add(kick(), t0, 0.22); add(kick(), t0 + 4 * E, 0.16)
                add(snare(), t0 + 2 * E, 0.11); add(snare(), t0 + 6 * E, 0.11)
                add(snare(True), t0 + 7 * E, 0.04); add(snare(True), t0 + 3 * E, 0.035)
            # kazoo answer licks at the ends of lines 1 + 3 (and outro line 1)
            if role in (0, 2) or b == 18:
                ans = [st[1] + 12, st[2] + 12, st[3] + 12] if role == 0 else [st[3] + 12, st[2] + 12, st[1] + 12, st[2] + 12]
                for j, m in enumerate(ans): add(kazoo(m - 12, E * 0.46), t0 + 6 * E + j * (E * 0.5), 0.045)
            if role == 2:   # snare roll-up into the count line
                for j in range(8): add(snare(True), t0 + 6 * E + j * E / 4, 0.03 + 0.008 * j)
            if role == 3 or b == 19:   # glock sparkle on the count line
                for j, m in enumerate((80, 84, 87, 92)): add(glock(m), t0 + 7 * E + j * 0.07, 0.025)
        else:
            for j, m in enumerate((60, 63, 68, 72, 75, 80)): add(uke(m, 0.8), t0 + j * 0.03, 0.08)
            add(tuba(32, 1.4), t0, 0.3); add(kick(), t0, 0.2)
            add(tower_bell(56, 3.0), t0 + 0.1, 0.05)
            chimes_up(t0 + 0.4, 0.03)
    # intro hook: a low tower-bell DONG, tiny jingle shake, ukulele strum run, kazoo ta-da
    add(tower_bell(44, 3.0), 0.0, 0.16)
    st_shake[0] = 0.45; shake(0.4, 0.05, 1)
    for j, m in enumerate((60, 63, 68, 72, 75, 80)): add(uke(m, 0.6), 0.95 + j * 0.035, 0.07)
    add(kazoo(N["D#4"], 0.16), 1.3, 0.05); add(kazoo(N["G#4"], 0.4), 1.48, 0.06)
    for k in range(len(TITLE_T)):
        add(ting(N["G#6"] + [0, 4, 7, 12, 16, 19][k]), TITLE_T[k], 0.02)
    HB = [N[x] for x in ("G#5", "C6", "D#6", "G#6")]
    for st, (kind, arg) in sfx_events():
        if kind == "count":
            th, k = arg
            if th == "big": add(tower_bell(44, 3.0), st, 0.12)
            elif th == "tiny": add(ting(N["G#6"] + [0, 4][k]), st, 0.06); add(jingle(True), st, 0.03)
            elif th == "shake": add(bell(N["C6"] + [0, 3, 7][k], 0.8), st, 0.05); st_shake[0] = st; shake(0.2, 0.03, k)
            else: add(bell(HB[k], 1.2), st, 0.08); add(glock(HB[k] + 12), st, 0.02)
        elif kind == "ring":
            th, k = arg
            if th == "big": add(tower_bell(44 - (k == 2) * 0, 3.0), st, 0.09)
            elif th == "tiny":
                for j in range(4): add(ting(N["G#6"] + [0, 4, 7, 12][j]), st + j * 0.08, 0.035)
            elif th == "shake": st_shake[0] = st; shake(0.35, 0.05, k)
            else:
                for j, m in enumerate(HB): add(bell(m, 1.2), st + j * 0.02, 0.035)
        elif kind == "total":
            add(boing(320, 0.4), st, 0.035); chimes_up(st + 0.05, 0.025)
        elif kind == "lowbell": add(tower_bell(44, 2.2), st, 0.06)
        elif kind == "ting": add(ting(N["G#6"] + [0, 4, 7, 12][arg % 4]), st, 0.05)
        elif kind == "jingle": st_shake[0] = st; shake(0.3, 0.045, arg)
        elif kind == "shake_loud": st_shake[0] = st; shake(0.55, 0.08, arg)
        elif kind == "shake_soft": st_shake[0] = st; shake(0.55, 0.018, arg)
        elif kind == "whoosh": add(whoosh(0.5), st, 0.16)
        elif kind == "chimes": chimes_up(st, 0.028)
        elif kind == "hop": add(boing(300, 0.3), st, 0.04)
        elif kind == "pop": add(pop_s(), st, 0.2)
        elif kind == "pops4":
            for j in range(4): add(pop_s(), st + j * 0.12, 0.14)
        elif kind == "hbell": add(bell(HB[arg], 1.0), st, 0.04)
        elif kind == "wiggle": add(glock(HB[arg % 4] + 12), st, 0.02)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                d = E * (2 if k == 6 else 1)
                add(kazoo(N[m] - 12, d * 0.95), L["syl"][k], 0.07)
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


# ---------------------------------------------------------------- Bells kit (NEW original designs)
def bell_geom(w, style):
    off = w * 0.15 if style == "tower" else w * 0.62
    return off, w * 1.0

def bell_prof(w, v):
    return w * (0.23 + 0.08 * v + 0.19 * v ** 3)

@functools.lru_cache(maxsize=700)
def bell_img(col, w, style="tower", face=True, joy=False, blink=False, clap=0, mouth=False):
    """smiling bell; canvas is square with the PIVOT (loop / handle top) at its centre, bell hanging below."""
    off, h = bell_geom(w, style)
    R = int(off + h + w * 0.22) + 4
    S = 2 * R
    def f(d, s):
        cx = cy = R
        y0 = cy + off; y1 = y0 + h
        dk = darker(col, 50); lt = lighter(col, 55)
        cxp = cx + clap * w * 0.05
        ell(d, s, (cxp - w * 0.085, y1 - w * 0.02, cxp + w * 0.085, y1 + w * 0.15), fill=darker(col, 85))
        if style == "tower":
            ell(d, s, (cx - w * 0.1, cy - w * 0.03, cx + w * 0.1, cy + w * 0.2), outline=dk, width=max(2, w * 0.05))
        else:
            cream = (250, 244, 228)
            d.rounded_rectangle([(cx - w * 0.07) * s, (cy + w * 0.08) * s, (cx + w * 0.07) * s, (y0 + w * 0.02) * s], int(w * 0.04 * s), fill=cream)
            ell(d, s, (cx - w * 0.15, cy - w * 0.04, cx + w * 0.15, cy + w * 0.18), fill=cream)
            ell(d, s, (cx - w * 0.11, cy - w * 0.0, cx + w * 0.11, cy + w * 0.14), fill=(232, 222, 200))
            ell(d, s, (cx - w * 0.13, y0 - w * 0.17, cx + w * 0.13, y0 - w * 0.07), fill=dk)
        ell(d, s, (cx - w * 0.23, y0 - w * 0.13, cx + w * 0.23, y0 + w * 0.14), fill=col)
        n = 22
        left = [(cx - bell_prof(w, i / n), y0 + i / n * h) for i in range(n + 1)]
        right = [(cx + bell_prof(w, i / n), y0 + i / n * h) for i in range(n, -1, -1)]
        poly(d, s, left + right, fill=col)
        vs = [0.08 + 0.72 * i / 10 for i in range(11)]
        hl = [(cx - bell_prof(w, v) * 0.74, y0 + v * h) for v in vs] + [(cx - bell_prof(w, v) * 0.52, y0 + v * h) for v in vs[::-1]]
        poly(d, s, hl, fill=lt)
        ell(d, s, (cx - w * 0.15, y0 - w * 0.08, cx - w * 0.02, y0 + w * 0.02), fill=lt)
        vb = [0.76 + 0.08 * i / 6 for i in range(7)]
        band = [(cx - bell_prof(w, v), y0 + v * h) for v in vb] + [(cx + bell_prof(w, v), y0 + v * h) for v in vb[::-1]]
        poly(d, s, band, fill=dk)
        ell(d, s, (cx - w * 0.52, y1 - w * 0.075, cx + w * 0.52, y1 + w * 0.075), fill=lighter(col, 18))
        ell(d, s, (cx - w * 0.43, y1 - w * 0.025, cx + w * 0.43, y1 + w * 0.068), fill=darker(col, 75))
        if face:
            ey = y0 + h * 0.4; ex = w * 0.13; er = max(3, w * 0.04)
            for k in (-1, 1):
                x = cx + k * ex
                if joy or blink:
                    d.arc([(x - er * 1.4) * s, (ey - er) * s, (x + er * 1.4) * s, (ey + er * 1.6) * s], 200, 340, fill=INK, width=max(2, int(er * 0.7 * s)))
                else:
                    ell(d, s, (x - er, ey - er * 1.25, x + er, ey + er * 1.25), fill=INK)
                    ell(d, s, (x - er * 0.2, ey - er * 0.9, x + er * 0.6, ey - er * 0.1), fill=WHITE)
                ell(d, s, (x + k * er * 0.9 - er * 1.3, ey + er * 1.7, x + k * er * 0.9 + er * 1.3, ey + er * 2.7), fill=(255, 150, 170))
            my = y0 + h * 0.6; mw = w * (0.075 if (joy or mouth) else 0.06)
            if mouth:
                ell(d, s, (cx - mw * 0.8, my - mw * 0.6, cx + mw * 0.8, my + mw * 1.2), fill=(170, 40, 60))
            elif joy:
                poly(d, s, seg_poly((cx - mw, my - mw * 0.8, cx + mw, my + mw * 0.9), 0, 180, 20), fill=(170, 40, 60))
            else:
                d.arc([(cx - mw) * s, (my - mw * 0.8) * s, (cx + mw) * s, (my + mw * 0.6) * s], 20, 160, fill=INK, width=max(2, int(w * 0.022 * s)))
    return aa_layer((S, S), f)

def draw_bell(img, col, w, px, py, ang=0.0, style="tower", sc=1.0, **kw):
    w = int(w / 2) * 2
    clap = max(-2, min(2, int(round(-ang / 8))))
    spr = bell_img(col, w, style, clap=clap, **kw)
    if sc != 1.0:
        if sc <= 0.02: return
        spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
    put(img, spr, px, py, ang)

def bell_center(px, py, w, style="tower", ang=0.0, sc=1.0, v=0.55):
    off, h = bell_geom(w, style)
    r = (off + h * v) * sc; a = math.radians(ang)
    return px + r * math.sin(a), py + r * math.cos(a)

def bell_bottom(w, style="tower"):
    off, h = bell_geom(w, style)
    return off + h + w * 0.07

def swing_angle(t, times, amp=22, dur=1.6, per=0.75):
    a = 0.0
    for st in times:
        if 0 <= t - st < dur:
            a += amp * math.sin(2 * math.pi * (t - st) / per) * math.exp(-(t - st) * 2.0)
    return a

def jbell(d, x, y, r, col):
    """tiny round jingle bell."""
    dk = darker(col, 70)
    d.ellipse([x - r * 0.3, y - r * 1.32, x + r * 0.3, y - r * 0.78], outline=dk, width=max(2, int(r * 0.14)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=darker(col, 45), width=max(1, int(r * 0.08)))
    d.ellipse([x - r * 0.62, y - r * 0.66, x - r * 0.08, y - r * 0.22], fill=lighter(col, 60))
    d.line([(x - r * 0.62, y + r * 0.3), (x + r * 0.62, y + r * 0.3)], fill=dk, width=max(2, int(r * 0.16)))
    for k in (-1, 1):
        d.ellipse([x + k * r * 0.62 - r * 0.14, y + r * 0.16, x + k * r * 0.62 + r * 0.14, y + r * 0.44], fill=dk)

def sound_rings(img, t, times, x, y, col, r0=60, dur=0.9, n=3, width=9, spread=160, alpha=1.0):
    live = [st for st in times if 0 <= t - st < dur]
    if not live: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for st in live:
        q = (t - st) / dur
        for j in range(n):
            qq = q * 1.3 - j * 0.2
            if not (0 < qq < 1): continue
            r = r0 + spread * qq; a = int(255 * (1 - qq) * alpha)
            for a0, a1 in ((145, 215), (-35, 35)):
                ld.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col + (a,), width=width)
    img.alpha_composite(lay)

def arrow(d, x, y, sz, up, col):
    k = -1 if up else 1
    d.rectangle([x - sz * 0.16, y - sz * 0.45, x + sz * 0.16, y + sz * 0.45], fill=col)
    d.polygon([(x - sz * 0.48, y + k * sz * 0.2), (x + sz * 0.48, y + k * sz * 0.2), (x, y + k * sz * 0.78)], fill=col)

def pitch_sign(img, t, t0, t1, x, y, up, col):
    if not (t0 <= t < t1 + 0.3): return
    s = min(1.1, pop_in(t, t0, 0.4)) * (1 - smooth(prog(t, t1, 0.3)))
    if s <= 0.05: return
    d = ImageDraw.Draw(img)
    bw, bh = 300 * s, 130 * s
    d.rounded_rectangle([x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2], int(34 * s) + 2, fill=WHITE, outline=col, width=7)
    outlined(d, (x - 40 * s, y + 4 * s), "HIGH" if up else "LOW", font(max(10, int(64 * s)), True), col, stroke=DEEP, sw=6, anchor="mm")
    bob = 10 * math.sin(t * 9) * s
    arrow(d, x + 95 * s, y + bob, 70 * s, up, col)

def vol_meter(img, x, y, level):
    d = ImageDraw.Draw(img)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x - 26, y - 168, x + 236, y + 22], 26, fill=(255, 255, 255, 200))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    cols = [GREEN, (150, 205, 70), YEL, ORANGE, RED]
    for k in range(5):
        bx = x + k * 44; hh = 34 + 28 * k
        lit = k < level
        d.rounded_rectangle([bx, y - hh, bx + 32, y], 8, fill=cols[k] if lit else (225, 225, 230), outline=darker(cols[k], 40) if lit else (200, 200, 210), width=3)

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

TABLE_X0, TABLE_X1, TABLE_TOP = 370, 1050, 1000
def table(d, col=(196, 140, 90)):
    d.rectangle([TABLE_X0 + 30, TABLE_TOP + 50, TABLE_X0 + 60, 1240], fill=darker(col, 40))
    d.rectangle([TABLE_X1 - 60, TABLE_TOP + 50, TABLE_X1 - 30, 1240], fill=darker(col, 40))
    d.rounded_rectangle([TABLE_X0, TABLE_TOP - 14, TABLE_X1, TABLE_TOP + 22], 12, fill=lighter(col, 20))
    d.rectangle([TABLE_X0 + 6, TABLE_TOP + 22, TABLE_X1 - 6, TABLE_TOP + 54], fill=col)
    for k in range(8):
        x = TABLE_X0 + 40 + k * 84
        d.line([(x, TABLE_TOP + 26), (x + 30, TABLE_TOP + 26)], fill=lighter(col, 12), width=3)

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
TOWER_X, PIV_Y, BIG_W = 750, 628, 186
def tower(d):
    x = TOWER_X
    d.rectangle([x - 150, 560, x + 150, 1240], fill=(246, 242, 236))
    d.rectangle([x - 150, 560, x - 128, 1240], fill=(228, 222, 214))
    d.polygon([(x - 185, 566), (x + 185, 566), (x, 418)], fill=(95, 120, 205))
    d.polygon([(x - 120, 520), (x + 120, 520), (x, 432)], fill=(245, 250, 255))
    d.polygon(star_pts(x, 408, 22, 0.45), fill=GOLD)
    d.rectangle([x - 165, 556, x + 165, 576], fill=(225, 220, 212))
    # belfry opening (arched)
    d.rectangle([x - 100, 650, x + 100, 890], fill=(70, 92, 150))
    d.ellipse([x - 100, 580, x + 100, 720], fill=(70, 92, 150))
    d.rectangle([x - 120, 888, x + 120, 908], fill=(225, 220, 212))
    d.rectangle([x - 124, 884, x + 124, 892], fill=(250, 252, 255))
    d.ellipse([x - 44, 950, x + 44, 1038], fill=(255, 215, 120), outline=(225, 220, 212), width=10)
    d.line([(x - 44, 994), (x + 44, 994)], fill=(225, 220, 212), width=6); d.line([(x, 950), (x, 1038)], fill=(225, 220, 212), width=6)
    d.rectangle([x - 55, 1110, x + 55, 1240], fill=(150, 95, 60)); d.ellipse([x - 55, 1060, x + 55, 1160], fill=(150, 95, 60))
    d.ellipse([x + 22, 1170, x + 34, 1182], fill=GOLD)
    d.line([(x, PIV_Y - 30), (x, PIV_Y)], fill=(90, 70, 60), width=10)
    d.rectangle([x - 70, PIV_Y - 34, x + 70, PIV_Y - 22], fill=(120, 85, 60))

def house(d, x, base, w, h, col, roof):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=col)
    d.polygon([(x - w / 2 - 20, base - h), (x + w / 2 + 20, base - h), (x, base - h - w * 0.55)], fill=roof)
    d.polygon([(x - w / 2 - 6, base - h - 8), (x + w / 2 + 6, base - h - 8), (x, base - h - w * 0.5)], fill=(245, 250, 255))
    d.polygon([(x - w / 2 + 10, base - h - 12), (x + w / 2 - 10, base - h - 12), (x, base - h - w * 0.36)], fill=roof)
    d.rectangle([x - 22, base - h + 30, x + 22, base - h + 70], fill=(255, 220, 130))

def background(theme):
    if theme == "intro":
        bg = vgrad((70, 160, 180), (175, 225, 230)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        stars_field(d, 30, (0, 420, W, 700), 3, 3)
        d.ellipse([110, 450, 200, 540], fill=(255, 250, 225)); d.ellipse([140, 442, 220, 522], fill=(85, 168, 186))
        d.ellipse([-200, 960, 600, 1260], fill=(225, 238, 248)); d.ellipse([400, 980, 1300, 1280], fill=(232, 243, 250))
        pine(d, 120, 1060, 0.75, (40, 120, 100)); pine(d, 960, 1080, 0.85, (35, 110, 95)); pine(d, 1040, 1100, 0.6, (45, 130, 105))
        snow_ground(d, 1090, (242, 248, 253), 2)
        return bg
    if theme == "big":
        bg = vgrad((150, 205, 250), (228, 242, 255)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        cloud(d, 200, 520, 0.9); cloud(d, 980, 690, 0.7)
        house(d, 120, 1110, 170, 170, (255, 200, 170), (200, 90, 80)); house(d, 330, 1110, 150, 140, (190, 220, 255), (90, 120, 190))
        snow_ground(d, 1090, (242, 248, 253), 4)
        tower(d)
        pine(d, 990, 1150, 0.6, (40, 125, 95))
        return bg
    if theme == "tiny":
        bg = vgrad((255, 160, 170), (255, 222, 200)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        d.ellipse([440, 870, 640, 1070], fill=(255, 220, 140))
        d.ellipse([-100, 980, 560, 1200], fill=(250, 232, 240)); d.ellipse([480, 990, 1200, 1210], fill=(246, 228, 238))
        for x, b, s in ((70, 1110, 0.8), (190, 1080, 0.6), (920, 1100, 0.85), (1040, 1120, 0.7), (350, 1060, 0.45)):
            pine(d, x, b, s, (60, 120, 110))
        snow_ground(d, 1100, (250, 244, 250), 6)
        return bg
    if theme == "shake":
        bg = vgrad((255, 232, 205), (255, 244, 228)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        rng = random.Random(9)
        for j, y in enumerate(range(470, 1060, 120)):
            for x in range(60 + (60 if j % 2 else 0), W, 120):
                c = (245, 210, 170)
                d.ellipse([x - 4, y - 22, x + 4, y - 14], outline=c, width=3)
                d.polygon([(x - 9, y - 14), (x + 9, y - 14), (x + 16, y + 10), (x - 16, y + 10)], fill=c)
                d.ellipse([x - 4, y + 8, x + 4, y + 16], fill=c)
        d.ellipse([650, 520, 930, 800], fill=(250, 245, 235)); d.ellipse([670, 540, 910, 780], fill=(45, 65, 125))
        stars_field(d, 14, (690, 560, 890, 760), 5, 3)
        d.line([(790, 540), (790, 780)], fill=(250, 245, 235), width=10); d.line([(670, 660), (910, 660)], fill=(250, 245, 235), width=10)
        d.rectangle([0, 1080, W, H], fill=(205, 150, 105))
        d.rectangle([0, 1070, W, 1090], fill=(180, 125, 85))
        for k in range(7):
            y = 1110 + k * 70 + k * k * 6
            d.line([(0, y), (W, y)], fill=(195, 140, 98), width=3)
        d.ellipse([520, 1180, 900, 1290], fill=(120, 170, 230)); d.ellipse([560, 1196, 860, 1274], fill=(255, 205, 90)); d.ellipse([610, 1212, 810, 1258], fill=(240, 110, 120))
        return bg
    if theme == "hand":
        bg = vgrad((85, 50, 125), (160, 95, 175)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        stars_field(d, 24, (180, 480, 900, 900), 8, 3)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(560, 420), (680, 420), (1000, 1040), (380, 1040)], fill=(255, 245, 200, 50))
        bg.alpha_composite(lay); d = ImageDraw.Draw(bg)
        d.rectangle([0, 1080, W, H], fill=(170, 110, 70)); d.rectangle([0, 1070, W, 1092], fill=(130, 80, 50))
        for k in range(12):
            d.line([(k * 100 + 40, 1092), (k * 100 - 60, H)], fill=(155, 98, 62), width=3)
        for side in (0, 1):
            for k in range(5):
                x = (k * 36) if side == 0 else (W - 160 + k * 36)
                d.rectangle([x, 420, x + 36, 1080], fill=(200, 40, 60) if k % 2 == 0 else (175, 30, 50))
        for k in range(14):
            x = k * 80
            d.ellipse([x - 10, 400, x + 90, 480], fill=(200, 40, 60))
        d.rectangle([0, 380, W, 440], fill=(200, 40, 60))
        for k in range(14):
            d.ellipse([k * 80 + 30, 446, k * 80 + 50, 466], fill=GOLD)
        table(d, (150, 95, 60))
        return bg
    if theme == "outro":
        bg = vgrad((35, 45, 105), (95, 110, 185)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        stars_field(d, 60, (0, 420, W, 1000), 11, 4)
        d.ellipse([110, 470, 230, 590], fill=(255, 248, 215))
        d.ellipse([-200, 1000, 600, 1260], fill=(215, 228, 245)); d.ellipse([450, 1010, 1300, 1270], fill=(225, 235, 250))
        pine(d, 1010, 1080, 0.6, (40, 100, 90))
        snow_ground(d, 1110, (236, 242, 252), 8)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- BELL COUNT beam (top device)
SY = 322
SLOT_X = [150 + k * 68 for k in range(10)]
SLOT_COL = [GOLDB, SILVER, SILVER, BRONZE, BRONZE, BRONZE] + HB_COLS
SLOT_STYLE = ["tower"] * 6 + ["hand"] * 4
def all_count_times():
    return [st for th in THEMES for st in count_times(th)]

def counted(all_lit, t):
    return 10 if all_lit else sum(1 for st in all_count_times() if t >= st)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 70, 984, SY + 70], 34, fill=WOOD_D)
    d.rounded_rectangle([108, SY - 58, 972, SY + 58], 26, fill=(255, 246, 228))
    d.rounded_rectangle([112, SY - 58, 968, SY - 40], 8, fill=WOOD)
    cts = all_count_times()
    for k in range(10):
        x = SLOT_X[k]
        got = all_lit or t >= cts[k]
        d.ellipse([x - 6, SY - 48, x + 6, SY - 36], fill=WOOD_D)
        if got:
            pul = pulse(t, [cts[k]], 0.5) if not all_lit else 0
            ang = 20 * math.sin((t - cts[k]) * 14) * math.exp(-(t - cts[k]) * 3) if (not all_lit and t - cts[k] < 1.5) else 0
            draw_bell(img, SLOT_COL[k], 46 if SLOT_STYLE[k] == "tower" else 38, x, SY - 42, ang, SLOT_STYLE[k], 1 + 0.3 * pul, face=False)
        else:
            d.ellipse([x - 17, SY - 12, x + 17, SY + 22], outline=(215, 190, 160), width=3)
            d = ImageDraw.Draw(img)
    d = ImageDraw.Draw(img)
    pul = pulse(t, cts, 0.4) if not all_lit else 0
    n = counted(all_lit, t)
    r = 50 * (1 + 0.15 * pul)
    d.ellipse([900 - r, SY - r, 900 + r, SY + r], fill=GOLD, outline=WHITE, width=6)
    outlined(d, (900, SY + 3), str(n), font(int(58 * (1 + 0.15 * pul)), True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    if t >= total_t(th): sub = CNAME[th]
    elif t >= line_t(th, 3) - 0.4: sub = "Let's count together!"
    else: sub = SUB[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"ring": GOLD, "bells": GOLD, "bell": GOLD, "count": YEL, "pip": PIPC, "up": PIPC, "tower": (200, 210, 230),
        "tall": PIPC, "hangs": WHITE, "big": GOLD, "gold": GOLD, "round": GOLD, "sing": PINK, "low": (120, 170, 255),
        "song": PINK, "one": YEL, "two": YEL, "three": YEL, "four": YEL, "dong": GOLD, "bunny's": BUNC, "hat": RED,
        "tiny": (190, 220, 255), "jingle": (190, 220, 255), "hops": BUNC, "little": (190, 220, 255),
        "high": (190, 220, 255), "tingaling": (190, 220, 255), "chick": YEL, "upon": WHITE, "stick": BRONZE,
        "shake": ORANGE, "loud": RED, "soft": (150, 220, 160), "you": PINK, "try": PINK, "handbells": (120, 220, 140),
        "row": (120, 220, 140), "red": (255, 100, 100), "yellow": YEL, "green": (110, 215, 130), "blue": (120, 170, 255),
        "ding": (120, 220, 140), "me": PINK, "ten": GOLD, "bright": YEL, "counted": YEL, "all": PINK, "with": WHITE}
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
PIP_X = 205
def pip_sing(img, t, th, x=PIP_X, flip=None, lift=0, lean=0, scale=0.7):
    ct = count_times(th)
    cnt = line_t(th, 3) - 0.1 <= t < done_t(th) + 0.4
    if cnt and flip is None:
        k = sum(1 for st in ct if t >= st)
        flip = 150 if t >= total_t(th) else (120 if k % 2 == 1 else 60)
    hp = hop_arc(t, ct + [total_t(th)], 0.4, 40) if cnt else 0
    return draw_pip(img, t, x, GROUND, scale, bob_amp=10, flip_override=flip, lift=lift + hp, lean=lean, joy=cnt and t >= total_t(th))

def total_fx(img, t, th, x=420, y=600):
    if t >= total_t(th):
        burst2(img, t, total_t(th), f"{COUNT[th]}!", x, y, TCOL[th], 1.1, 170, DEEP)
        confetti(img, t, total_t(th), 1.8, 26, THEMES.index(th) + 3, 520)

# verse 1: the white bell tower; a big gold bell drops into the belfry, sings LOW, then rings DONG x3
def scene_big(img, t):
    th = "big"
    hg = wt1(th, 1, "hangs"); gd = wt1(th, 1, "gold"); rd = wt1(th, 1, "round")
    lows = word_times(th, 2, "low"); ct = count_times(th); rings = ring_times(th)
    sc = min(1.15, pop_in(t, hg - 0.1, 0.45))
    ang = swing_angle(t, lows + rings + ct, 20, 1.6, 0.8) + 2.5 * math.sin(t * 2.2)
    ringing = any(0 <= t - st < 0.5 for st in lows + rings + ct)
    snowfall(img, t, 0.6, 2)
    if t >= gd - 0.1:
        glow(img, TOWER_X, PIV_Y + 120, 170, (255, 225, 130), 70 if t < rd + 1.0 else 35)
    draw_bell(img, GOLDB, BIG_W, TOWER_X, PIV_Y, ang, "tower", sc, joy=t >= gd and not ringing, mouth=ringing, blink=(t % 3.1) < 0.12)
    bx, by = bell_center(TOWER_X, PIV_Y, BIG_W, "tower", ang)
    sound_rings(img, t, lows + rings + ct, bx, by, (90, 130, 230), 120, 1.1, 3, 12, 170)
    sound_bubble(img, t, wt1(th, 0, "tall"), "SO TALL!", 470, 560, PIPC, 0.9, 60)
    if wt1(th, 0, "tall") <= t < wt1(th, 0, "tall") + 0.9:
        arrow(ImageDraw.Draw(img), 950, 560 - 20 * math.sin(t * 9), 80, True, PIPC)
    burst2(img, t, gd, "GOLD!", 450, 620, GOLD, 0.9, 92, DEEP)
    twinkles(img, t, gd, (TOWER_X - 140, PIV_Y, TOWER_X + 140, PIV_Y + 260), 10, 1.3, 3)
    if rd - 0.05 <= t < rd + 0.9:
        ring_hl(img, t, rd - 0.05, rd + 0.9, bx, by, 150, YEL)
    pitch_sign(img, t, line_t(th, 2) - 0.1, line_e(th, 2), 420, 700, False, (80, 120, 220))
    for k, st in enumerate(lows):
        notes_up(img, t, st, 470, 980, 0.9, 2, k + 3, (80, 120, 220))
    if ct:
        badge(img, t, ct[0], TOWER_X - 150, PIV_Y + 60, 1, TCOL[th])
    for k, st in enumerate(rings):
        sound_bubble(img, t, st, "DONG!", 400, [640, 740, 840][k % 3], (200, 140, 20), 0.75, 72)
    if t >= total_t(th):
        confetti(img, t, total_t(th), 1.8, 26, 3, 520)
        burst2(img, t, total_t(th) + 0.0, "1!", 560, 520, TCOL[th], 1.1, 150, DEEP)
    pip_sing(img, t, th, x=300, flip=120 if any(0 <= t - st < 0.4 for st in lows) else None)
    draw_label(img, t, th)

# verse 2: Bunny hops in, a two-point bell hat pops on, jingle on every hop, HIGH little bells, count the 2 bells
BUN_X, BUN_S = 700, 1.0
def bunny_hat(img, t, x, ground, s, hop, sc=1.0, wig=0.0):
    """two-point hat with a tiny silver bell on each tip; returns the two bell positions."""
    w, h = int(260 * s), int(400 * s)
    ox, oy = x - w / 2, ground - h + 6 - hop
    def P(sx, sy): return ox + sx * s, oy + sy * s
    if sc <= 0.02: return [P(-5, 170), P(265, 170)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = P(130, 118)
    def Q(px, py): return cx + (px - cx) * sc, cy + (py - cy) * sc
    tips = []
    for k, col in ((-1, RED), (1, (60, 170, 120))):
        sw = wig * k
        base1 = P(130 + k * 30, 100); base2 = P(130 + k * 82, 128)
        tip = P(130 + k * 150 + sw * 6, 175 + abs(sw) * 4)
        mid = P(130 + k * 120, 96 + sw * 3)
        pts = bez(Q(*base1), Q(*mid), Q(*mid), Q(*tip), 14) + [Q(*tip)] + bez(Q(*tip), Q(*P(130 + k * 112, 150)), Q(*P(130 + k * 95, 140)), Q(*base2), 14)
        d.polygon(pts, fill=col)
        tips.append(Q(*tip))
    a0, a1 = Q(*P(48, 70)), Q(*P(212, 170))
    d.pieslice([a0[0], a0[1], a1[0], a1[1]], 180, 360, fill=(235, 70, 80))
    b0, b1 = Q(*P(46, 112)), Q(*P(214, 138))
    d.rounded_rectangle([b0[0], b0[1], b1[0], b1[1]], int(12 * s * sc) + 1, fill=WHITE)
    img.alpha_composite(lay)
    return tips

def scene_tiny(img, t):
    th = "tiny"
    bun = wt1(th, 0, "bunny's") - 0.45; ht = wt1(th, 0, "hat"); tn = wt1(th, 0, "tiny")
    jing = word_times(th, 1, "jingle"); hops_t = wt1(th, 1, "hops"); highs = word_times(th, 2, "high")
    ct = count_times(th); rings = ring_times(th)
    snowfall(img, t, 0.5, 5)
    bq = smooth(prog(t, bun, 0.7))
    bx = 1250 - (1250 - BUN_X) * bq
    hop = hop_arc(t, [bun + 0.2, bun + 0.5] + jing + [hops_t] + highs + ct + rings, 0.36, 50)
    arms = "up" if (t >= total_t(th) or any(0 <= t - st < 0.4 for st in highs)) else "down"
    if t >= bun:
        draw_bunny(img, t, bx, GROUND, BUN_S, arms, hop)
        hsc = min(1.15, pop_in(t, ht - 0.05, 0.4))
        wig = 3 * math.sin(t * 16) * (hop / 50) + 2 * math.sin(t * 3)
        tips = bunny_hat(img, t, bx, GROUND, BUN_S, hop, hsc, wig)
        if hsc > 0.02:
            d = ImageDraw.Draw(img)
            for k, (x, y) in enumerate(tips):
                jbell(d, x, y + 18 * hsc, 30 * min(1, hsc) * (1 + 0.25 * pulse(t, jing + ct + rings + [tn], 0.3)), SILVER)
            for k, (x, y) in enumerate(tips):
                sound_rings(img, t, jing + highs + rings + [ct[k]] if len(ct) > k else jing, x, y + 16, (120, 160, 230), 30, 0.7, 2, 6, 70)
                if len(ct) > k: badge(img, t, ct[k], x, y - 50, k + 1, (110, 160, 240))
            twinkles(img, t, tn, (bx - 220, GROUND - 420, bx + 220, GROUND - 230), 8, 1.0, 4)
    for k, st in enumerate(jing):
        sound_bubble(img, t, st, "JINGLE!", [470, 520][k], [600, 700][k], (110, 160, 240), 0.6, 60)
    pitch_sign(img, t, line_t(th, 2) - 0.1, line_e(th, 2), 430, 620, True, (90, 150, 240))
    for k, st in enumerate(highs):
        notes_up(img, t, st, bx, 860 - 90 * k, 0.8, 2, k + 5, (110, 160, 240))
    for st in rings:
        sound_bubble(img, t, st, "TING-A-LING!", 540, 640, (110, 160, 240), 1.0, 66)
    if t >= total_t(th):
        burst2(img, t, total_t(th) + 0.25, "2!", 430, 800, TCOL[th], 1.1, 160, DEEP)
        confetti(img, t, total_t(th), 1.8, 26, 4, 520)
    pip_sing(img, t, th)
    draw_label(img, t, th)

# verse 3: Chick's jingle stick with 3 bronze bells — LOUD (big rings, meter full) and soft (tiny rings, meter low)
CH_X, CH_S = 650, 0.95
STICK_F = (0.5, 0.74, 0.98)
def chick_stick(img, t, x, ground, s, hop, ang, bang, sc=1.0, joy=False, ring_t=()):
    """a jingle 'bell tree': wooden handle with a crossbar, three bronze bells hanging from it; returns bell centres."""
    w, h = int(200 * s), int(210 * s)
    hx, hy = x - w / 2 + 178 * s, ground - h + 4 - hop + 92 * s
    a = math.radians(ang); L = 250 * s * sc
    ux, uy = math.sin(a), -math.cos(a); vx, vy = math.cos(a), math.sin(a)
    tx, ty = hx + L * ux, hy + L * uy
    d = ImageDraw.Draw(img)
    d.line([(hx - 30 * s * ux, hy - 30 * s * uy), (tx, ty)], fill=WOOD, width=int(18 * s))
    bw = 128 * s * sc
    d.line([(tx - bw * vx, ty - bw * vy), (tx + bw * vx, ty + bw * vy)], fill=WOOD_D, width=int(16 * s))
    for k in (-1, 1):
        ex, ey = tx + k * bw * vx, ty + k * bw * vy
        d.ellipse([ex - 13 * s, ey - 13 * s, ex + 13 * s, ey + 13 * s], fill=RED)
    d.ellipse([tx - 15 * s, ty - 15 * s, tx + 15 * s, ty + 15 * s], fill=RED)
    pts = []
    for k, off in enumerate((-100, 0, 100)):
        px, py = tx + off * s * sc * vx, ty + off * s * sc * vy + 8 * s
        pts.append((px, py))
    BW = int(76 * s)
    for k, (px, py) in enumerate(pts):
        draw_bell(img, BRONZE, BW, px, py, bang * (1 + 0.25 * (k - 1)), "tower", sc, joy=joy, blink=False)
    d = ImageDraw.Draw(img)
    d.ellipse([hx - 22 * s, hy - 22 * s, hx + 22 * s, hy + 22 * s], fill=(250, 200, 50))
    return [(px + 0, py + bell_geom(BW, "tower")[0] + BW * 0.55 * sc) for px, py in pts]

def scene_shake(img, t):
    th = "shake"
    ck = wt1(th, 0, "chick") - 0.4; sk = wt1(th, 0, "stick")
    loud = [wt1(th, 1, "loud"), wt1(th, 2, "loud")]; soft = [wt1(th, 1, "soft"), wt1(th, 2, "soft")]
    you = wt1(th, 2, "you"); ct = count_times(th); rings = ring_times(th)
    snowfall(img, t, 0.25, 9, 540, 790, 12)
    cq = smooth(prog(t, ck, 0.6))
    cx = 1220 - (1220 - CH_X) * cq
    loud_on = any(0 <= t - st < 0.75 for st in loud + rings + [total_t(th)])
    soft_on = any(0 <= t - st < 0.75 for st in soft)
    cnt_on = any(0 <= t - st < 0.4 for st in ct)
    amp = 24 if loud_on else (5 if soft_on else (14 if cnt_on else 0))
    shake_a = amp * math.sin(t * 2 * math.pi * 5)
    hop = hop_arc(t, [ck + 0.2] + ct + rings, 0.36, 36) + (6 * abs(math.sin(t * 20)) if loud_on else 0)
    wing = loud_on or cnt_on or t >= total_t(th)
    if t >= ck:
        draw_chick(img, t, cx, GROUND - 30, CH_S, wing, hop)
        ssc = min(1.1, pop_in(t, sk - 0.1, 0.4)) if t < sk + 0.5 else 1.0
        if t >= sk - 0.1:
            bells = chick_stick(img, t, cx, GROUND - 30, CH_S, hop, 8 + shake_a * 0.5, shake_a * 1.3, ssc, joy=t >= total_t(th))
            if loud_on:
                for (px, py) in bells: sound_rings(img, t, [st for st in loud + rings if 0 <= t - st < 0.9], px, py, (230, 90, 60), 50, 0.9, 3, 10, 150)
            if soft_on:
                for (px, py) in bells: sound_rings(img, t, [st for st in soft if 0 <= t - st < 0.9], px, py, (120, 190, 140), 30, 0.9, 2, 4, 40, 0.6)
            for k, st in enumerate(ct):
                if k < len(bells):
                    px, py = bells[k]
                    sound_rings(img, t, [st], px, py, (230, 140, 60), 36, 0.7, 2, 7, 70)
                    badge(img, t, st, px, py - 150, k + 1, (240, 140, 70))
            twinkles(img, t, sk, (cx - 60, GROUND - 560, cx + 260, GROUND - 260), 8, 1.0, 6)
    # volume meter: LOUD = 5 bars, soft = 1 bar
    if line_t(th, 1) - 0.2 <= t < line_e(th, 2) + 0.4:
        lvl = 5 if loud_on else (1 if soft_on else 2)
        vol_meter(img, 380, 900, lvl)
        d = ImageDraw.Draw(img)
        if loud_on and not soft_on:
            outlined(d, (480, 690), "LOUD!", font(96, True), RED, stroke=WHITE, sw=8, anchor="mm")
        elif soft_on:
            outlined(d, (480, 700), "soft...", font(52, True), (70, 160, 100), stroke=WHITE, sw=6, anchor="mm")
    if you - 0.1 <= t < line_e(th, 2) + 0.5:
        p = min(1.1, pop_in(t, you - 0.1, 0.4))
        d = ImageDraw.Draw(img)
        bw, bh = 520 * p, 110 * p
        d.rounded_rectangle([540 - bw / 2, 475 - bh / 2, 540 + bw / 2, 475 + bh / 2], int(40 * p) + 2, fill=PINK, outline=WHITE, width=7)
        outlined(d, (540, 479), "YOUR TURN!", font(max(10, int(70 * p)), True), WHITE, stroke=DEEP, sw=7, anchor="mm")
    for k, st in enumerate(rings):
        sound_bubble(img, t, st, "SHAKE!", [470, 540, 470][k % 3], [600, 700, 600][k % 3], ORANGE, 0.55, 64)
    if t >= total_t(th):
        burst2(img, t, total_t(th), "3!", 440, 820, TCOL[th], 1.1, 160, DEEP)
        confetti(img, t, total_t(th), 1.8, 26, 5, 520)
    pt = you - 0.1 <= t < line_e(th, 2) + 0.4
    pip_sing(img, t, th, flip=60 if pt else None, lean=-6 if pt else 0)
    draw_label(img, t, th)

# verse 4: four rainbow handbells pop onto the stage table; each colour hops; count 1-4, each lifts + rings
HB_X = [500, 640, 780, 920]
HB_W = 104
HB_NAMES = ["RED!", "YELLOW!", "GREEN!", "BLUE!"]
def scene_hand(img, t):
    th = "hand"
    hb = wt1(th, 0, "handbells") - 0.05; rw = wt1(th, 0, "row")
    cols_t = [wt1(th, 1, w) for w in ("red", "yellow", "green", "blue")]
    l3 = line_of(th, 2)["wt"]
    ct = count_times(th); rings = ring_times(th)
    base_py = TABLE_TOP - bell_bottom(HB_W, "hand") + 4
    for k in range(4):
        p = pop_in(t, hb + 0.12 * k, 0.35)
        if p <= 0: continue
        sc = min(1.12, p)
        lift = 0.0; ang = 0.0
        hop = hop_arc(t, [cols_t[k]], 0.4, 50)
        if l3:
            ang += swing_angle(t, [l3[i] for i in range(len(l3)) if i % 4 == k], 10, 0.9, 0.5)
        if len(ct) > k and t >= ct[k] - 0.1:
            lq = smooth(prog(t, ct[k] - 0.1, 0.25)) * (1 - smooth(prog(t, ct[k] + 0.75, 0.35)))
            lift = 120 * lq
            ang += swing_angle(t, [ct[k]], 24, 1.2, 0.55)
        ang += swing_angle(t, rings, 18, 1.0, 0.5)
        if rings and t >= rings[0] - 0.1:
            lift = max(lift, 60 * smooth(prog(t, rings[0] - 0.1, 0.2)) * (1 - smooth(prog(t, rings[-1] + 0.6, 0.4))))
        px, py = HB_X[k], base_py - lift - hop
        ringing = any(0 <= t - st < 0.5 for st in [cols_t[k]] + rings + ([ct[k]] if len(ct) > k else []))
        draw_bell(img, HB_COLS[k], HB_W, px, py - (1 - sc) * 0, ang, "hand", sc, joy=t >= total_t(th) and not ringing, mouth=ringing, blink=(t + k) % 3.3 < 0.12)
        bx, by = bell_center(px, py, HB_W, "hand", ang)
        sound_rings(img, t, [cols_t[k]] + rings + ([ct[k]] if len(ct) > k else []), bx, by, darker(HB_COLS[k], 20), 70, 0.8, 2, 8, 90)
        if cols_t[k] - 0.05 <= t < cols_t[k] + 0.6:
            sound_bubble(img, t, cols_t[k], HB_NAMES[k], px, 640, darker(HB_COLS[k], 20), 0.65, 52)
        if len(ct) > k:
            badge(img, t, ct[k], px, py - 50, k + 1, darker(HB_COLS[k], 10))
            notes_up(img, t, ct[k], px, py - 40, 0.9, 2, k + 1, HB_COLS[k])
    if rw <= t < rw + 1.0:
        twinkles(img, t, rw, (430, 760, 1000, 1000), 10, 1.0, 7)
    for k, st in enumerate(rings):
        sound_bubble(img, t, st, "DING!", [480, 600, 720][k % 3], 580, (60, 160, 90), 0.55, 64)
    if t >= total_t(th):
        burst2(img, t, total_t(th) + 0.4, "4!", 700, 720, TCOL[th], 1.1, 160, DEEP)
        confetti(img, t, total_t(th), 1.8, 26, 6, 520)
    l3on = line_t(th, 2) - 0.1 <= t < line_e(th, 2) + 0.3
    pip_sing(img, t, th, flip=60 if l3on else None, lean=-6 if l3on else 0)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    snowfall(img, t, 0.7, 1)
    beat, ph = beat_info(t)
    # hook: a big gold bell swings DONG at t=0, then shrinks up into the title
    if t < 1.3:
        sc = 1.0 - smooth(prog(t, 0.85, 0.45))
        ang = swing_angle(t, [0.0], 22, 1.6, 0.8)
        draw_bell(img, GOLDB, 280, 540, 520, ang, "tower", sc, mouth=t < 0.6, joy=t >= 0.6)
        if sc > 0.3:
            bx, by = bell_center(540, 520, 280, "tower", ang, sc)
            sound_rings(img, t, [0.0, 0.35], bx, by, (255, 255, 255), 170, 1.0, 3, 14, 200)
            burst2(img, t, 0.05, "DONG!", 830, 470, GOLD, 0.8, 110, DEEP)
    d = ImageDraw.Draw(img)
    if t >= 0.75:
        tq = t - 0.75
        sc = 0.5 + 0.5 * ease_back(min(1, tq / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 140), "RING THE", fit_font(d, "RING THE", int(130 * sc), 1000), (255, 200, 60), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 272), "BELLS!", fit_font(d, "BELLS!", int(160 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 395), "Count with PIP!", fit_font(d, "Count with PIP!", int(76 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k, st in enumerate(TITLE_T[1:5]):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        s = min(1.15, p)
        hop = hop_arc(t, [st], 0.35, 30)
        ang = swing_angle(t, [st], 16, 1.2, 0.5)
        if k == 0: draw_bell(img, GOLDB, 104, ICON_X[k], 560 - hop, ang, "tower", s, joy=True)
        elif k == 1:
            jbell(ImageDraw.Draw(img), ICON_X[k], 640 - hop, 42 * s, SILVER)
        elif k == 2: draw_bell(img, BRONZE, 96, ICON_X[k], 560 - hop, ang, "tower", s, joy=True)
        else: draw_bell(img, HB_COLS[0], 90, ICON_X[k], 520 - hop, ang, "hand", s, joy=True)
    jump = 70 * pulse(t, [TITLE_T[5]], 0.5)
    draw_pip(img, t, 600, 1225, 0.85, flip_override=120 if t >= TITLE_T[2] else 60, joy=t >= TITLE_T[5], lift=jump)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

# the 10 bells stack into a 1-2-3-4 triangle (handbells at the bottom, gold bell on top)
TRI_X, TRI_STEP = 735, 104
TRI = [(3, c, HB_COLS[c], "hand", 84) for c in range(4)] + [(2, c, BRONZE, "tower", 82) for c in range(3)] + \
      [(1, c, SILVER, "tower", 82) for c in range(2)] + [(0, 0, GOLDB, "tower", 96)]
def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 30 * pulse(t, [oh["big"], oh["little"], oh["loud"], oh["all"]], 0.45)
    snowfall(img, t, 0.5, 3)
    t0 = 18 * BAR - 0.2
    ring_all = [oh["ten"], oh["bells"], oh["all"]]
    for i, (r, c, col, sty, w) in enumerate(TRI):
        st = t0 + i * 0.14
        if t < st: continue
        x = TRI_X + (c - (3 - r) / 2) * TRI_STEP
        base = 1232 - (3 - r) * 118
        py = base - bell_bottom(w, sty) + 4
        drop = (1 - smooth(prog(t, st, 0.3))) * 260
        ang = swing_angle(t, [st + 0.3] + ring_all + ([oh["big"]] if r == 0 else []) + ([oh["little"]] if r == 1 else []) + ([oh["loud"], oh["soft"]] if r == 2 else []), 14, 1.0, 0.5)
        draw_bell(img, col, w, x, py - drop, ang, sty, joy=t >= oh["ten"], blink=False)
    for k, key in enumerate(("big", "little")):
        if oh[key] <= t < oh[key] + 0.9:
            bx = TRI_X; by = 1232 - 3 * 118 - 60 if key == "big" else 1232 - 2 * 118 - 50
            sound_rings(img, t, [oh[key]], bx, by, (255, 255, 255), 60, 0.9, 2, 8, 100)
    sound_bubble(img, t, oh["big"], "BIG!", 960, 640, GOLD, 0.6, 58)
    sound_bubble(img, t, oh["little"], "little!", 960, 740, (110, 160, 240), 0.6, 46)
    sound_bubble(img, t, oh["loud"], "LOUD!", 480, 640, RED, 0.6, 66)
    sound_bubble(img, t, oh["soft"], "soft...", 480, 740, (70, 160, 100), 0.6, 44)
    draw_chick(img, t, 470, 1240, 0.42, t >= oh["all"], hb * 0.6)
    draw_bunny(img, t, 105, 1240, 0.46, "up" if t >= oh["all"] else "down", hb * 0.6)
    tips = bunny_hat(img, t, 105, 1240, 0.46, hb * 0.6, 1.0, 2 * math.sin(t * 6))
    d = ImageDraw.Draw(img)
    for (x, y) in tips: jbell(d, x, y + 9, 13, SILVER)
    wave = t >= oh["all"]
    draw_pip(img, t, 300, 1228, 0.7, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if wave or oh["ten"] <= t < oh["bells"] + 0.5 else 60,
             joy=t >= oh["ten"], lift=hb)
    confetti(img, t, oh["all"], 2.4, 36, 7, 520)
    twinkles(img, t, oh["ten"], (520, 760, 960, 1230), 14, 1.6, 9)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE COUNTED 10!", fit_font(d, "WE COUNTED 10!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "1 + 2 + 3 + 4 = 10", fit_font(d, "1 + 2 + 3 + 4 = 10", 52, 900), WHITE, stroke=DEEP, sw=7, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"big": scene_big, "tiny": scene_tiny, "shake": scene_shake, "hand": scene_hand}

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
