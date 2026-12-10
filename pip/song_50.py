"""Sing with Pip #50 — "Wrap the Presents! Count with Pip!" — original COUNTING song about wrapping gifts for friends.
Original rhyme, original tune (G major, 72 BPM, "nutcracker-ish pizzicato parade": Karplus-Strong pizzicato string
arpeggios in 8ths, pizz bass on 1 + 3, bowed string pad, soft timpani on 1 + 3, sleigh-bell shaker 8ths, triangle on 4&,
double-reed (oboe-like) answer licks; intro hook = paper rustle + two scissor snips + pizz run G-B-D-G + a bow "boing").
Verses I-iii-IV-V (G-Bm-C-D), intro IV-V, outro IV-V-I.
Format: COUNTING — each verse decorates one present (paper + fold + tape / ribbon + bow / Bunny's green paper + star
sticker / yellow paper + gift tag) and line 4 counts that colour: 2 red, 3 blue, 4 green, 5 yellow = 14 presents.
On every number word a present pops into the row on the table, hops and gets a number badge; the GIFT COUNT strip at the
top fills one mini present per number and the running total climbs 2 -> 5 -> 9 -> 14. Teaches counting 1-5, colours,
and giving to friends.
NEW original smiling presents (gift_img), paper roll, ribbon spool, tape strips, gift tags, wrapping table.
Pip identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
THEMES = ["red", "blue", "green", "yellow"]
COUNT = {"red": 2, "blue": 3, "green": 4, "yellow": 5}
TNAME = {"red": "RED PRESENTS!", "blue": "BLUE RIBBONS!", "green": "GREEN & SPARKLY!", "yellow": "YELLOW GIFTS!"}
PAPER = {"red": (230, 60, 70), "blue": (110, 170, 250), "green": (60, 175, 100), "yellow": (255, 205, 50)}
RIB = {"red": (255, 205, 60), "blue": (35, 80, 205), "green": (255, 200, 60), "yellow": (255, 110, 160)}
TCOL = {"red": (255, 95, 95), "blue": (120, 185, 255), "green": (110, 215, 130), "yellow": (255, 215, 60)}
SUB = {"red": "Fold it and tape it!", "blue": "Wrap it, tie a bow!", "green": "Pop on a shiny star!", "yellow": "Gifts for our friends!"}
CNAME = {"red": "red presents", "blue": "blue gifts", "green": "green gifts", "yellow": "yellow gifts"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["D5", "G5", "B5", "A5", "G5", "A5", "B5"]
M2 = ["B5", "F#5", "D5", "F#5", "B5", "A5", "F#5"]
M3 = ["E5", "E5", "G5", "E5", "C5", "D5", "E5"]
M4 = ["D5", "E5", "F#5", "A5", "F#5", "E5", "D5"]
MO1 = ["C5", "E5", "G5", "E5", "C5", "B4", "C5"]
MO2 = ["D5", "F#5", "A5", "C6", "B5", "A5", "G5"]

VERSES = [
    ("red", ["Pip has pa-per, red and bright,", "Fold it round the box just right,",
             "Stick it with a lit-tle tape,", "One, two! Two red pre-sents, great!"]),
    ("blue", ["Here are rib-bons, blue and long,", "Wrap them while we sing our song,",
              "Tie a bow on top, hoo-ray!", "One, two, three blue gifts to-day!"]),
    ("green", ["Bun-ny brings some pa-per green,", "Shi~ni~est we've ev-er seen,",
               "Pop a star on top, so fine,", "One, two, three, four green ones shine!"]),
    ("yellow", ["Yel-low pa-per, sun-ny gold,", "Gifts for friends, both young and old,",
                "Write a tag for each one too,", "One, two, three, four, five for you!"]),
]
OUTRO = ["Pre-sents wrapped with love and care,", "Lots of gifts for all to share!"]
TITLE_WORDS = ["Wrap", "the", "presents,", "count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("red", 2, 6), ("blue", 6, 10), ("green", 10, 14), ("yellow", 14, 18), ("outro", 18, 21)]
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

NUMW = ("one", "two", "three", "four", "five")
def count_times(th):
    L = line_of(th, 3)
    v = [st for (w, n), st in zip(L["words"], L["wt"]) if _key(w) in NUMW]
    return v[:COUNT[th]]
def total_t(th):
    """the word right after the last count word: the 'n!' burst."""
    L = line_of(th, 3)
    k = [i for i, (w, n) in enumerate(L["words"]) if _key(w) in NUMW][COUNT[th] - 1]
    return L["wt"][min(k + 1, len(L["wt"]) - 1)]
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)
def count_before(th):
    return sum(COUNT[x] for x in THEMES[:THEMES.index(th)])

def outro_hits():
    return dict(presents=wt1("outro", 0, "presents"), love=wt1("outro", 0, "love"), care=wt1("outro", 0, "care"),
                lots=wt1("outro", 1, "lots"), gifts=wt1("outro", 1, "gifts"), share=wt1("outro", 1, "share"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        ev += [(st, ("count", count_before(th) + k)) for k, st in enumerate(count_times(th))]
        ev.append((total_t(th), ("total", th)))
    ev.append((wt1("red", 0, "paper") - 0.1, ("unroll", 0)))
    ev.append((wt1("red", 1, "fold"), ("rustle", 0)))
    ev.append((wt1("red", 1, "box"), ("rustle", 1)))
    ev += [(wt1("red", 2, "stick"), ("tape", 0)), (wt1("red", 2, "tape"), ("tape", 1))]
    ev.append((wt1("blue", 0, "ribbons") - 0.1, ("whoosh", 0)))
    ev.append((wt1("blue", 1, "wrap"), ("whoosh", 1)))
    ev.append((wt1("blue", 2, "bow"), ("boing", 0)))
    ev.append((wt1("blue", 2, "hooray"), ("chimes", 0)))
    ev.append((wt1("green", 0, "bunny") - 0.2, ("hop", 0)))
    ev.append((wt1("green", 0, "green"), ("rustle", 2)))
    ev.append((wt1("green", 1, "shiniest"), ("chimes", 1)))
    ev.append((wt1("green", 2, "star"), ("pop", 0)))
    ev.append((wt1("yellow", 0, "yellow"), ("rustle", 3)))
    ev.append((wt1("yellow", 1, "friends"), ("chimes", 2)))
    ev.append((wt1("yellow", 2, "tag"), ("snip", 0)))
    oh = outro_hits()
    ev += [(oh["love"], ("chimes", 3)), (oh["share"], ("chimes", 4))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(50)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def pizz(m, d=0.45, bright=0.5):
        # Karplus-Strong pluck (string) with a soft finger attack, short decay = pizzicato
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(m).uniform(-1, 1, L)
        buf = np.convolve(buf, np.ones(3) / 3, "same") * (1 - bright) + buf * bright
        y = np.zeros(nn); damp = 0.992 if m < 50 else 0.985
        for i in range(nn):
            y[i] = buf[i % L]
            buf[i % L] = damp * 0.5 * (buf[i % L] + buf[(i + 1) % L])
        t = T(d)
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def spad(m, d):
        # bowed string pad: additive saw with 3 detuned voices, slow swell
        t = T(d); y = np.zeros(len(t))
        for det in (-0.004, 0.0, 0.005):
            f = midi_f(m) * (1 + det)
            for k in range(1, 9):
                y += np.sin(2 * np.pi * f * k * t + k * det * 50) / k * (0.85 ** k)
        vib = 1 + 0.03 * np.sin(2 * np.pi * 5.2 * t)
        return y * vib / 3 * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def timp(m, d=0.7):
        t = T(d); f = midi_f(m) * (1 + 0.06 * np.exp(-t * 20))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.5 * np.sin(1.5 * ph) * np.exp(-t * 6) + 0.25 * np.sin(1.98 * ph) * np.exp(-t * 4)) * np.exp(-t * 4.5)
        hit = np.convolve(np.random.default_rng(m).standard_normal(len(t)), np.ones(12) / 12, "same") * np.exp(-t * 60) * 0.6
        return y + hit
    @functools.lru_cache(None)
    def jingle(acc=False):
        t = T(0.16); r = np.random.default_rng(5 + acc); x = r.standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        y = x * np.exp(-t * 35)
        for f in (5200, 6900, 8100): y += 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 28)
        return y * np.minimum(1, t / 0.004) * (1.0 if acc else 0.6)
    @functools.lru_cache(None)
    def triangle():
        t = T(1.2)
        return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((4100, 1), (6300, 0.6), (8800, 0.35))) * np.exp(-t * 2.8) * np.minimum(1, t * 900)
    def reed(m, d):
        # double-reed (oboe-ish): odd + even harmonics, nasal formant, delayed vibrato
        t = T(d); vib = 1 + 0.008 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.2)
        ph = 2 * np.pi * np.cumsum(midi_f(m) * vib) / SR
        y = sum(np.sin(k * ph) * a for k, a in ((1, 0.6), (2, 0.9), (3, 0.7), (4, 0.45), (5, 0.3), (6, 0.15)))
        return y / 2.5 * env_ad(t, d, 0.04, 0.06)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def rustle(d=0.55, seed=1):
        t = T(d); r = np.random.default_rng(40 + seed); x = r.standard_normal(len(t))
        x = x - np.convolve(x, np.ones(4) / 4, "same")
        crk = (r.random(len(t)) < 0.004) * r.uniform(0.5, 1.5, len(t))
        crk = np.convolve(crk, np.exp(-np.arange(60) / 8), "same")
        am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t + seed))
        return (x * 0.5 * am + crk * 0.5) * np.sin(np.pi * t / d)
    def tape_rip(d=0.4):
        t = T(d); x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(2) / 2, "same")
        buzz = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (60 + 140 * t / d) * t)))
        return x * buzz * np.sin(np.pi * t / d) ** 0.5 * np.exp(-t * 2) * 0.8
    def snip():
        t = T(0.06); x = np.random.default_rng(61).standard_normal(len(t)); x = x - np.convolve(x, np.ones(2) / 2, "same")
        return x * np.exp(-t * 140) + np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 90) * 0.4
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    def pop_s():
        t = T(0.12); f = 300 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def chimes_up(st, g=0.035):
        for j, m in enumerate([86, 91, 95, 98, 103]): add(bell(m, 1.1), st + j * 0.06, g)

    # chords (pad voicings) and bass roots — G major, I-iii-IV-V
    CH = {"G": (55, 59, 62, 67), "Bm": (54, 59, 62, 66), "C": (55, 60, 64, 67), "D": (57, 62, 66, 69)}
    RT = {"G": 43, "Bm": 47, "C": 48, "D": 50}
    ARP = {"G": (67, 71, 74, 79), "Bm": (66, 71, 74, 78), "C": (67, 72, 76, 79), "D": (66, 69, 74, 78)}
    prog_ = ["C", "D"] + ["G", "Bm", "C", "D"] * 4 + ["C", "D", "G"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]; ar = ARP[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            # pizzicato arpeggio 8ths: root-5-8-5-3-5-8-5 shape, accents on 1 and 3
            pat = (0, 2, 3, 2, 1, 2, 3, 2)
            for k in range(8):
                if b == 0 and k < 4: continue
                g = 0.11 if k in (0, 4) else 0.075
                add(pizz(ar[pat[k]] - 12 if k % 2 else ar[pat[k]] - 12, 0.4), t0 + k * E, g)
            if b >= 1:
                add(pizz(rt - 12, 0.8, 0.3), t0, 0.3); add(pizz(rt - 5, 0.8, 0.3), t0 + 4 * E, 0.24)
                add(timp(rt - 12), t0, 0.16); add(timp(rt - 5), t0 + 4 * E, 0.11)
                for k in range(8): add(jingle(k % 2 == 1), t0 + k * E, 0.04)
                add(triangle(), t0 + 7 * E, 0.02)
            for j, m in enumerate(cm): add(spad(m - 12 if j == 0 else m, BAR + 0.25), t0, 0.018)
            # oboe answer licks at the ends of lines 1 + 3 (and outro line 1)
            if role in (0, 2) or b == 18:
                ans = [ar[1] + 12, ar[2] + 12, ar[3] + 12] if role == 0 else [ar[3] + 12, ar[2] + 12, ar[1] + 12, ar[2] + 12]
                for j, m in enumerate(ans): add(reed(m - 12, E * 0.46), t0 + 6 * E + j * (E * 0.5), 0.05)
            if role == 2:   # timpani roll-up into the count line
                for j in range(6): add(timp(rt - 12 + (j % 2) * 7, 0.25), t0 + 7 * E + j * E / 6, 0.05 + 0.01 * j)
        else:
            for j, m in enumerate((55, 59, 62, 67, 71, 74, 79)): add(pizz(m, 0.6), t0 + j * 0.05, 0.1)
            add(timp(31, 1.2), t0, 0.25); add(triangle(), t0, 0.04)
            chimes_up(t0 + 0.4, 0.03)
    # intro hook: paper rustle, two scissor snips, pizz run G-B-D-G, bow boing
    add(rustle(0.6, 9), 0.0, 0.3)
    add(snip(), 0.55, 0.35); add(snip(), 0.75, 0.35)
    for j, m in enumerate(("G4", "B4", "D5", "G5")):
        add(pizz(N[m], 0.6), 1.0 + j * 0.13, 0.15)
    add(boing(260, 0.5), 1.55, 0.07)
    for k in range(len(TITLE_T)):
        add(bell(N["G6"] + [0, 2, 4, 7, 9, 12][k], 0.5), TITLE_T[k], 0.028)
    CNT = [N[x] for x in ("G5", "A5", "B5", "C6", "D6")]
    for st, (kind, arg) in sfx_events():
        if kind == "count":
            th = next(x for x in THEMES if count_before(x) <= arg < count_before(x) + COUNT[x])
            k = arg - count_before(th)
            add(bell(CNT[k] + 12, 0.9), st, 0.06); add(pizz(CNT[k], 0.4), st, 0.08)
        elif kind == "total":
            add(boing(320, 0.4), st, 0.05); chimes_up(st + 0.05, 0.03)
        elif kind == "unroll": add(rustle(1.0, 3), st, 0.22)
        elif kind == "rustle": add(rustle(0.5, arg), st, 0.25)
        elif kind == "tape": add(tape_rip(0.38), st, 0.18)
        elif kind == "whoosh": add(whoosh(0.5), st, 0.18)
        elif kind == "boing": add(boing(220, 0.5), st, 0.08)
        elif kind == "chimes": chimes_up(st, 0.028)
        elif kind == "hop": add(boing(300, 0.3), st, 0.04)
        elif kind == "pop": add(pop_s(), st, 0.2)
        elif kind == "snip": add(snip(), st, 0.3); add(snip(), st + 0.18, 0.3)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                d = E * (2 if k == 6 else 1)
                add(reed(N[m] - 12, d * 0.95), L["syl"][k], 0.09)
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


# ---------------------------------------------------------------- Presents kit (NEW original designs)
CARD = (210, 165, 115)
@functools.lru_cache(maxsize=600)
def gift_img(col, rib, w, h, bow=0.0, star=False, tag=False, tape=0, joy=False, blink=False, face=True, ribbon=1.0):
    """smiling present: box w x h (bottom-centre anchor = (cw/2, ch-4)); col None = plain cardboard box."""
    bh = h * 0.55 if bow > 0 else 0
    cw, ch = int(w + 40), int(h + bh + 14)
    def f(d, s):
        cx = cw / 2; by = ch - 4; top = by - h
        body = col if col else CARD
        dk = darker(body, 40)
        d.rounded_rectangle([(cx - w / 2) * s, (top + h * 0.2) * s, (cx + w / 2) * s, by * s], int(10 * s), fill=body)
        d.rounded_rectangle([(cx - w / 2 - 8) * s, top * s, (cx + w / 2 + 8) * s, (top + h * 0.24) * s], int(9 * s), fill=lighter(body, 12))
        d.rectangle([(cx - w / 2) * s, (top + h * 0.24) * s, (cx + w / 2) * s, (top + h * 0.27) * s], fill=dk)
        if col is None:
            d.line([(cx * s, top * s), (cx * s, (top + h * 0.24) * s)], fill=dk, width=int(3 * s))
            d.rectangle([(cx - 14) * s, (top + h * 0.27) * s, (cx + 14) * s, (top + h * 0.55) * s], fill=(235, 205, 160))
        elif ribbon > 0:
            rw = max(8, w * 0.13)
            d.rectangle([(cx - rw / 2) * s, top * s, (cx + rw / 2) * s, (top + (by - top) * ribbon) * s], fill=rib)
            if ribbon >= 0.5:
                q = min(1, (ribbon - 0.5) * 2)
                d.rectangle([(cx - w / 2 * q) * s, (top + h * 0.62 - rw / 2) * s, (cx + w / 2 * q) * s, (top + h * 0.62 + rw / 2) * s], fill=rib)
        if col is not None and face:
            ey = top + h * 0.47; ex = w * 0.2; er = max(4, w * 0.045)
            for k in (-1, 1):
                x = cx + k * ex + (k * -w * 0.06 if ribbon > 0 else 0)
                if joy or blink:
                    d.arc([(x - er * 1.4) * s, (ey - er) * s, (x + er * 1.4) * s, (ey + er * 1.6) * s], 200, 340, fill=INK, width=max(2, int(er * 0.7 * s)))
                else:
                    d.ellipse([(x - er) * s, (ey - er * 1.25) * s, (x + er) * s, (ey + er * 1.25) * s], fill=INK)
                    d.ellipse([(x - er * 0.2) * s, (ey - er * 0.9) * s, (x + er * 0.6) * s, (ey - er * 0.1) * s], fill=WHITE)
                d.ellipse([(x + k * er * 0.6 - er * 1.3) * s, (ey + er * 1.8) * s, (x + k * er * 0.6 + er * 1.3) * s, (ey + er * 2.8) * s], fill=(255, 150, 170))
            mx = cx + (w * 0.0); my = top + h * 0.78 - (h * 0.06 if ribbon >= 0.5 else 0)
            if ribbon >= 0.5: my = top + h * 0.86
            mw = w * (0.13 if joy else 0.1)
            if joy:
                d.chord([(mx - mw) * s, (my - mw * 0.7) * s, (mx + mw) * s, (my + mw * 0.9) * s], 0, 180, fill=(170, 40, 60))
            else:
                d.arc([(mx - mw) * s, (my - mw * 0.8) * s, (mx + mw) * s, (my + mw * 0.6) * s], 20, 160, fill=INK, width=max(2, int(w * 0.025 * s)))
        for k in range(tape):
            tx = cx + (-w * 0.32 if k == 0 else w * 0.32)
            d.rectangle([(tx - w * 0.06) * s, (top + h * 0.15) * s, (tx + w * 0.06) * s, (top + h * 0.42) * s], fill=(250, 248, 230))
            d.line([((tx - w * 0.06) * s, (top + h * 0.42) * s), ((tx + w * 0.06) * s, (top + h * 0.42) * s)], fill=(220, 215, 190), width=max(1, int(2 * s)))
        if bow > 0:
            bq = bow; r = w * 0.2 * bq
            for k in (-1, 1):
                pts = [(cx, top + 2), (cx + k * r * 1.6, top - r * 1.3), (cx + k * r * 1.9, top - r * 0.2)]
                d.polygon([(x * s, y * s) for x, y in pts], fill=rib)
                d.ellipse([(cx + k * r * 1.05 - r * 0.85) * s, (top - r * 1.35) * s, (cx + k * r * 1.05 + r * 0.85) * s, (top + r * 0.1) * s], fill=rib)
                d.ellipse([(cx + k * r * 1.05 - r * 0.4) * s, (top - r * 0.95) * s, (cx + k * r * 1.05 + r * 0.4) * s, (top - r * 0.35) * s], fill=darker(rib, 35))
            d.ellipse([(cx - r * 0.45) * s, (top - r * 0.6) * s, (cx + r * 0.45) * s, (top + r * 0.25) * s], fill=lighter(rib, 20))
        if star:
            sx, sy = cx + w * 0.3, top + h * 0.12
            d.polygon([(x * s, y * s) for x, y in star_pts(sx, sy, w * 0.16, 0.45, -0.2)], fill=GOLD, outline=WHITE)
        if tag:
            gx, gy = cx - w * 0.36, top + h * 0.5
            d.line([((cx - w * 0.05) * s, (top + h * 0.05) * s), ((gx + w * 0.04) * s, (gy - h * 0.08) * s)], fill=(250, 250, 250), width=max(1, int(3 * s)))
            d.polygon([(x * s, y * s) for x, y in ((gx - w * 0.14, gy - h * 0.08), (gx + w * 0.1, gy - h * 0.12), (gx + w * 0.13, gy + h * 0.14), (gx - w * 0.11, gy + h * 0.18))], fill=(255, 250, 235), outline=(200, 170, 120))
            heart(d, gx * s, (gy + h * 0.03) * s, w * 0.05 * s, PINK)
    return aa_layer((cw, ch), f)

def put_gift(img, th, cx, base, w, h, **kw):
    w, h = int(w / 2) * 2, int(h / 2) * 2
    col = PAPER[th] if th else None
    spr = gift_img(col, RIB.get(th, YEL), w, h, **kw)
    comp(img, spr, cx - spr.width / 2, base - spr.height + 4)
    return spr

def wrap_gift(img, th, cx, base, w, h, q, **kw):
    """cardboard box being wrapped: the paper closes in from both sides (q 0..1)."""
    if q <= 0: return put_gift(img, None, cx, base, w, h)
    if q >= 1: return put_gift(img, th, cx, base, w, h, **kw)
    w, h = int(w / 2) * 2, int(h / 2) * 2
    a = gift_img(None, YEL, w, h); b = gift_img(PAPER[th], RIB[th], w, h, ribbon=0, face=False)
    cw = a.width; half = int(cw * q / 2)
    m = Image.new("L", a.size, 0); md = ImageDraw.Draw(m)
    md.rectangle([0, 0, half, a.height], fill=255); md.rectangle([cw - half, 0, cw, a.height], fill=255)
    comb = a.copy(); comb.paste(b, (0, 0), Image.composite(b.getchannel("A"), Image.new("L", a.size, 0), m))
    comp(img, comb, cx - comb.width / 2, base - comb.height + 4)

def paper_roll(d, x, y, length, col, ang=0.0, r=26):
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = ca * length / 2, sa * length / 2
    px, py = -sa * r, ca * r
    d.polygon([(x - hx + px, y - hy + py), (x + hx + px, y + hy + py), (x + hx - px, y + hy - py), (x - hx - px, y - hy - py)], fill=col)
    for k in range(5):
        q = (k + 0.5) / 5
        cx_, cy_ = x - hx + 2 * hx * q, y - hy + 2 * hy * q
        d.ellipse([cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7], fill=lighter(col, 50))
    d.ellipse([x + hx - r * 0.6, y + hy - r, x + hx + r * 0.6, y + hy + r], fill=darker(col, 30))
    d.ellipse([x + hx - r * 0.25, y + hy - r * 0.45, x + hx + r * 0.25, y + hy + r * 0.45], fill=(235, 215, 180))

def spool(d, x, y, col, r=46):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 225, 200))
    d.ellipse([x - r + 10, y - r + 10, x + r - 10, y + r - 10], fill=col)
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(240, 225, 200))

def ribbon_strand(img, t, x0, y0, x1, y1, col, q, wav=40, width=18):
    if q <= 0: return
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(41):
        u = i / 40 * q
        x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + wav * math.sin(u * 9 + t * 6) * math.sin(math.pi * u)
        pts.append((x, y))
    d.line(pts, fill=col, width=width, joint="curve")
    d.line([(x, y - width * 0.25) for x, y in pts], fill=lighter(col, 60), width=max(2, width // 5))

TABLE_X0, TABLE_X1, TABLE_TOP = 370, 1050, 1000
HERO_X, HERO_W, HERO_H = 715, 230, 170
def table(d, col=(196, 140, 90)):
    d.rectangle([TABLE_X0 + 30, TABLE_TOP + 50, TABLE_X0 + 60, 1240], fill=darker(col, 40))
    d.rectangle([TABLE_X1 - 60, TABLE_TOP + 50, TABLE_X1 - 30, 1240], fill=darker(col, 40))
    d.rounded_rectangle([TABLE_X0, TABLE_TOP - 14, TABLE_X1, TABLE_TOP + 22], 12, fill=lighter(col, 20))
    d.rectangle([TABLE_X0 + 6, TABLE_TOP + 22, TABLE_X1 - 6, TABLE_TOP + 54], fill=col)
    for k in range(8):
        x = TABLE_X0 + 40 + k * 84
        d.line([(x, TABLE_TOP + 26), (x + 30, TABLE_TOP + 26)], fill=lighter(col, 12), width=3)

def row_slots(n):
    w = {2: 180, 3: 150, 4: 118, 5: 96}[n]
    xs = [HERO_X] if n == 1 else list(np.linspace(500, 935, n)) if n > 2 else [585, 855]
    if n == 3: xs = [520, 717, 915]
    return xs, w, int(w * 0.76)

def badge(img, t, st, x, y, num, col):
    p = pop_in(t, st, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img)
    r = 34 * min(1.2, p)
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    outlined(d, (x, y + 2), str(num), font(max(8, int(46 * min(1.2, p))), True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def count_row(img, t, th, hero_kw=None):
    """line 4: the hero present glides into slot 1, the others pop in on the number words; each hops + gets a badge."""
    n = COUNT[th]; ct = count_times(th)
    xs, w, h = row_slots(n)
    st0 = line_t(th, 3) - 0.45
    q = smooth(prog(t, st0, 0.4))
    kw = dict(hero_kw or {})
    joy = t >= total_t(th)
    hops = ct + [total_t(th)]
    for k in range(n):
        if k == 0:
            x = HERO_X + (xs[0] - HERO_X) * q
            ww = HERO_W + (w - HERO_W) * q; hh = HERO_H + (h - HERO_H) * q
            if q < 1:
                put_gift(img, th, x, TABLE_TOP, ww, hh, joy=False, **kw); continue
        else:
            if t < ct[k] - 0.05: continue
            x, ww, hh = xs[k], w, h
        p = pop_in(t, ct[k] - 0.05, 0.3) if k > 0 else 1
        hop = hop_arc(t, [ct[k]] + ([total_t(th)] if t >= total_t(th) - 0.1 else []), 0.38, 55)
        sc = min(1.15, p)
        put_gift(img, th, x, TABLE_TOP - hop, ww * sc, hh * sc, joy=joy or (ct[k] <= t < ct[k] + 0.4), **kw)
        badge(img, t, ct[k], x, TABLE_TOP - hh - hop - 70 - (20 if kw.get("bow") else 0), k + 1, TCOL[th])
    if t >= total_t(th):
        burst2(img, t, total_t(th), f"{n}!", 760, 640, TCOL[th], 1.1, 170, DEEP)
        confetti(img, t, total_t(th), 1.8, 26, THEMES.index(th) + 3, 520)
    if ct and ct[-1] <= t:
        twinkles(img, t, total_t(th), (440, 760, 1010, 1000), 10, 1.4, 3)

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def room_bg(top, bot, floor, seed=1):
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 1080, W, H], fill=floor)
    d.rectangle([0, 1070, W, 1090], fill=darker(floor, 25))
    for k in range(7):
        y = 1110 + k * 70 + k * k * 6
        d.line([(0, y), (W, y)], fill=darker(floor, 10), width=3)
    return bg

def window(d, x, y, w=300, h=260, night=False, seed=1):
    sky = (40, 60, 120) if night else (170, 215, 255)
    d.rounded_rectangle([x - w / 2 - 18, y - h / 2 - 18, x + w / 2 + 18, y + h / 2 + 18], 16, fill=(250, 245, 235))
    pane = Image.new("RGB", (int(w), int(h)), sky); pd = ImageDraw.Draw(pane)
    pd.ellipse([-w * 0.2, h * 0.75, w * 0.6, h * 1.4], fill=(245, 250, 255))
    pd.ellipse([w * 0.4, h * 0.8, w * 1.3, h * 1.45], fill=(235, 245, 255))
    pd.rectangle([0, h * 0.92, w, h], fill=(240, 248, 255))
    rng = random.Random(seed)
    for k in range(18):
        fx, fy = rng.uniform(8, w - 8), rng.uniform(8, h * 0.85)
        r = rng.uniform(3, 6); pd.ellipse([fx - r, fy - r, fx + r, fy + r], fill=WHITE)
    d._image.paste(pane, (int(x - w / 2), int(y - h / 2)))
    d.line([(x, y - h / 2), (x, y + h / 2)], fill=(250, 245, 235), width=12)
    d.line([(x - w / 2, y), (x + w / 2, y)], fill=(250, 245, 235), width=12)
    d.rectangle([x - w / 2 - 26, y + h / 2 + 10, x + w / 2 + 26, y + h / 2 + 30], fill=(250, 245, 235))

def bunting(d, y, cols, x0=0, x1=W, n=11, sag=40):
    pts = [(x0 + (x1 - x0) * k / n, y + sag * math.sin(math.pi * k / n)) for k in range(n + 1)]
    d.line(pts, fill=(250, 245, 235), width=4)
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        d.polygon([(ax + 6, ay + 2), (bx - 6, by + 2), (mx, my + 52)], fill=cols[k % len(cols)])

def xmas_tree(d, x, base, s=1.0, lights=True, seed=3):
    d.rectangle([x - 22 * s, base - 70 * s, x + 22 * s, base], fill=(140, 95, 60))
    for k, (wd, y0, y1) in enumerate(((210, -330, -60), (170, -470, -220), (120, -590, -380))):
        d.polygon([(x - wd * s, base + y1 * s), (x + wd * s, base + y1 * s), (x, base + y0 * s)], fill=(50, 150, 90) if k % 2 == 0 else (60, 165, 100))
    d.polygon(star_pts(x, base - 600 * s, 40 * s, 0.45, -math.pi / 2), fill=GOLD)
    if lights:
        rng = random.Random(seed)
        for k in range(16):
            yy = rng.uniform(-560, -90); half = 210 * (yy + 600) / 540 * 0.85
            xx = rng.uniform(-half, half)
            c = [RED, YEL, PIPC, PINK, WHITE][k % 5]
            d.ellipse([x + xx * s - 9 * s, base + yy * s - 9 * s, x + xx * s + 9 * s, base + yy * s + 9 * s], fill=c)

def shelf(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 18], fill=WOOD); d.rectangle([x0 + 10, y + 18, x1 - 10, y + 26], fill=WOOD_D)

def fireplace(d, x, base, w=360, h=330):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(205, 105, 85))
    for r in range(6):
        for c in range(6):
            bx = x - w / 2 + c * w / 6 + (w / 12 if r % 2 else 0); by = base - h + r * h / 6
            d.rectangle([bx + 3, by + 3, min(x + w / 2, bx + w / 6) - 3, by + h / 6 - 3], fill=(220, 125, 100))
    d.rounded_rectangle([x - w / 2 - 30, base - h - 30, x + w / 2 + 30, base - h + 6], 10, fill=(250, 240, 225))
    d.rounded_rectangle([x - w * 0.3, base - h * 0.62, x + w * 0.3, base], 40, fill=(70, 40, 40))
    for k, c in enumerate(((255, 120, 40), (255, 190, 60), (255, 230, 120))):
        r = 70 - k * 20
        d.polygon([(x - r, base - 10), (x, base - 10 - (150 - k * 40)), (x + r, base - 10)], fill=c)

def polka(d, box, col, step=90, r=10):
    x0, y0, x1, y1 = box
    for j, y in enumerate(range(int(y0), int(y1), step)):
        for x in range(int(x0) + (step // 2 if j % 2 else 0), int(x1), step):
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def stripes(d, box, col, step=80, wd=30):
    x0, y0, x1, y1 = box
    for x in range(int(x0), int(x1), step):
        d.rectangle([x, y0, x + wd, y1], fill=col)

def background(theme):
    if theme == "intro":
        bg = room_bg((255, 200, 210), (255, 232, 220), (215, 160, 120))
        d = ImageDraw.Draw(bg)
        stripes(d, (0, 430, W, 1070), (255, 215, 222), 90, 34)
        xmas_tree(d, 880, 1110, 0.9)
        window(d, 190, 720, 260, 230)
        bunting(d, 440, [RED, PIPC, GREEN, YEL], 0, W, 11, 40)
        return bg
    if theme == "red":
        bg = room_bg((255, 214, 190), (255, 238, 222), (205, 150, 110))
        d = ImageDraw.Draw(bg)
        stripes(d, (0, 430, W, 1070), (255, 226, 205), 80, 30)
        window(d, 720, 690, 330, 270, False, 2)
        bunting(d, 440, [RED, (255, 160, 160), WHITE], 0, W, 9, 30)
        table(d)
        return bg
    if theme == "blue":
        bg = room_bg((200, 205, 250), (235, 236, 255), (170, 140, 120))
        d = ImageDraw.Draw(bg)
        polka(d, (0, 440, W, 1070), (215, 220, 255), 95, 12)
        window(d, 260, 690, 300, 260, True, 4)
        shelf(d, 560, 1000, 760)
        for k, c in enumerate((PINK, YEL, MINT, BUNC)):
            x = 610 + k * 110
            d.rounded_rectangle([x - 30, 690, x + 30, 760], 10, fill=c); d.rectangle([x - 22, 676, x + 22, 692], fill=lighter(c, 30))
        table(d, (150, 110, 85))
        return bg
    if theme == "green":
        bg = room_bg((200, 240, 220), (236, 250, 240), (200, 160, 120))
        d = ImageDraw.Draw(bg)
        stripes(d, (0, 430, W, 1070), (215, 246, 228), 120, 14)
        xmas_tree(d, 150, 1090, 0.85, True, 5)
        garland_y = 460
        bunting(d, garland_y, [GREEN, (150, 220, 160), GOLD], 300, W, 7, 26)
        table(d, (200, 150, 100))
        return bg
    if theme == "yellow":
        bg = room_bg((255, 225, 160), (255, 244, 215), (190, 140, 100))
        d = ImageDraw.Draw(bg)
        polka(d, (0, 440, W, 1070), (255, 235, 185), 110, 9)
        fireplace(d, 720, 1070, 380, 330)
        bunting(d, 445, [YEL, ORANGE, PINK], 0, W, 9, 34)
        table(d, (205, 145, 95))
        return bg
    if theme == "outro":
        bg = room_bg((255, 175, 160), (255, 226, 200), (210, 150, 110))
        d = ImageDraw.Draw(bg)
        stripes(d, (0, 430, W, 1070), (255, 190, 175), 90, 30)
        xmas_tree(d, 540, 1100, 1.0, True, 8)
        bunting(d, 440, [RED, PIPC, GREEN, YEL], 0, W, 11, 40)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- GIFT COUNT strip (top device)
SY = 322
SLOT_X = [150 + k * 52 for k in range(14)]
SLOT_TH = [th for th in THEMES for _ in range(COUNT[th])]
ALL_CT = []
def all_count_times():
    return [st for th in THEMES for st in count_times(th)]

@functools.lru_cache(None)
def _mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

def counted(all_lit, t):
    return 14 if all_lit else sum(1 for st in all_count_times() if t >= st)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 70, 984, SY + 70], 34, fill=(170, 70, 80))
    d.rounded_rectangle([108, SY - 58, 972, SY + 58], 26, fill=(255, 240, 225))
    for k in range(12):   # candy-stripe edge
        x = 130 + k * 72
        d.line([(x, SY + 58), (x + 22, SY + 70)], fill=WHITE, width=6)
    n = counted(all_lit, t)
    cts = all_count_times()
    for k in range(14):
        x = SLOT_X[k]; th = SLOT_TH[k]
        got = all_lit or t >= cts[k]
        pul = pulse(t, [cts[k]], 0.4) if not all_lit else 0
        if got:
            spr = gift_img(PAPER[th], RIB[th], 40, 34, bow=1.0, face=False)
            sc = 1 + 0.35 * pul
            if sc != 1: spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.LANCZOS)
            comp(img, spr, x - spr.width / 2, SY + 30 - spr.height - 14 * pul)
        else:
            d.rounded_rectangle([x - 20, SY - 12, x + 20, SY + 26], 6, outline=(210, 180, 170), width=3)
    d = ImageDraw.Draw(img)
    pul = pulse(t, cts, 0.4) if not all_lit else 0
    r = 50 * (1 + 0.15 * pul)
    d.ellipse([900 - r, SY - r, 900 + r, SY + r], fill=GOLD, outline=WHITE, width=6)
    outlined(d, (900, SY + 3), str(n), font(int(58 * (1 + 0.15 * pul)), True), WHITE, stroke=DEEP, sw=6, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    if t >= total_t(th): sub = f"{COUNT[th]} {CNAME[th]}!"
    elif t >= line_t(th, 3) - 0.4: sub = "Let's count together!"
    else: sub = SUB[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"wrap": RED, "presents": RED, "count": YEL, "pip": PIPC, "paper": ORANGE, "red": (255, 90, 90), "bright": YEL,
        "fold": ORANGE, "box": (230, 180, 120), "right": YEL, "stick": (230, 230, 200), "tape": (230, 230, 200),
        "one": YEL, "two": YEL, "three": YEL, "four": YEL, "five": YEL, "great": PINK, "ribbons": (120, 170, 255),
        "blue": (120, 170, 255), "long": (120, 170, 255), "sing": PINK, "song": PINK, "tie": (120, 170, 255),
        "bow": (120, 170, 255), "hooray": PINK, "gifts": PINK, "today": PINK, "bunny": BUNC, "green": (110, 215, 130),
        "shiniest": YEL, "seen": YEL, "pop": ORANGE, "star": GOLD, "fine": YEL, "ones": (110, 215, 130),
        "shine": YEL, "yellow": YEL, "sunny": YEL, "gold": GOLD, "friends": PINK, "young": PIPC, "old": PIPC,
        "write": ORANGE, "tag": ORANGE, "you": PINK, "love": PINK, "care": PINK, "lots": YEL, "share": PINK, "with": WHITE}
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
def pip_sing(img, t, th, x=PIP_X, flip=None, lift=0, lean=0):
    ct = count_times(th)
    cnt = line_t(th, 3) - 0.1 <= t < done_t(th) + 0.4
    if cnt and flip is None:
        k = sum(1 for st in ct if t >= st)
        flip = 150 if t >= total_t(th) else (120 if k % 2 == 1 else 60)
    hp = hop_arc(t, ct + [total_t(th)], 0.4, 40) if cnt else 0
    return draw_pip(img, t, x, GROUND, 0.7, bob_amp=10, flip_override=flip, lift=lift + hp, lean=lean, joy=cnt and t >= total_t(th))

def verse_common(img, t, th):
    draw_label(img, t, th)

def tape_strip(img, x, y, ang, q=1.0, ln=90):
    if q <= 0: return
    lay = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    L = ln * q
    ld.rectangle([80 - L / 2, 66, 80 + L / 2, 94], fill=(255, 255, 240, 200))
    ld.line([(80 - L / 2, 94), (80 + L / 2, 94)], fill=(210, 205, 180, 220), width=2)
    put(img, lay, x, y, ang)

# verse 1: red paper unrolls, the box gets folded into it, two pieces of tape, then count 1-2
def scene_red(img, t):
    th = "red"
    d = ImageDraw.Draw(img)
    pap = wt1(th, 0, "paper") - 0.15
    uq = smooth(prog(t, pap, 0.9))
    fold = wt1(th, 1, "fold"); fq = smooth(prog(t, fold, max(0.6, wt1(th, 1, "right") - fold)))
    cnt0 = line_t(th, 3) - 0.45
    # the paper sheet spreads across the table, then vanishes as the box is wrapped
    if t < fold + 0.8:
        sheet_a = 1 - smooth(prog(t, fold + 0.2, 0.6))
        x0 = TABLE_X0 + 50; x1 = x0 + (TABLE_X1 - 60 - x0) * uq
        if uq > 0 and sheet_a > 0:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.polygon([(x0, TABLE_TOP - 6), (x1, TABLE_TOP - 6), (x1 + 20, TABLE_TOP + 14), (x0 - 20, TABLE_TOP + 14)], fill=PAPER[th] + (int(255 * sheet_a),))
            for k in range(int((x1 - x0) / 60)):
                xx = x0 + 30 + k * 60
                ld.ellipse([xx - 6, TABLE_TOP - 2, xx + 6, TABLE_TOP + 8], fill=(255, 220, 220, int(255 * sheet_a)))
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img)
            paper_roll(d, x1, TABLE_TOP - 26, 120, PAPER[th], math.pi / 2, 26)
    # the hero box
    ta = wt1(th, 2, "stick"); tb = wt1(th, 2, "tape")
    tapes = (1 if t >= ta else 0) + (1 if t >= tb else 0)
    if t < cnt0:
        hop = hop_arc(t, [wt1(th, 0, "bright"), wt1(th, 1, "right")], 0.38, 30)
        wrap_gift(img, th, HERO_X, TABLE_TOP - hop, HERO_W, HERO_H, fq, tape=tapes, blink=False, joy=t >= wt1(th, 1, "right"))
        for k, st in enumerate((ta, tb)):
            if st <= t < st + 0.5:
                q = smooth(prog(t, st, 0.3))
                tx = HERO_X + (-HERO_W * 0.32 if k == 0 else HERO_W * 0.32)
                tape_strip(img, tx, TABLE_TOP - HERO_H * 0.72 - 120 * (1 - q), 90, 1.0)
            sound_bubble(img, t, st, "STICK!" if k == 0 else "TAPE!", [560, 900][k], [700, 640][k], (200, 150, 90), 0.6, 58)
    else:
        count_row(img, t, th, dict(tape=2))
    sound_bubble(img, t, fold, "FOLD!", 560, 700, RED, 0.6, 60)
    if fq >= 1 and wt1(th, 1, "right") <= t < wt1(th, 1, "right") + 0.8:
        twinkles(img, t, wt1(th, 1, "right"), (HERO_X - 160, TABLE_TOP - 260, HERO_X + 160, TABLE_TOP), 8, 0.9, 2)
    lean = -8 if fold - 0.3 <= t < cnt0 else 0
    flip = 60 if fold - 0.3 <= t < cnt0 else None
    pip_sing(img, t, th, flip=flip, lean=lean)
    verse_common(img, t, th)

# verse 2: a blue ribbon rolls out from a spool, wraps the box (cross), bow pops on, hooray, then count 1-2-3
def scene_blue(img, t):
    th = "blue"
    d = ImageDraw.Draw(img)
    rb = wt1(th, 0, "ribbons") - 0.2
    wr = wt1(th, 1, "wrap"); bw = wt1(th, 2, "bow"); hr = wt1(th, 2, "hooray")
    cnt0 = line_t(th, 3) - 0.45
    rq = smooth(prog(t, wr, max(0.8, line_e(th, 1) - wr)))
    bq = ease_back(prog(t, bw - 0.05, 0.4))
    if t < cnt0:
        # spool on the table, ribbon strand flying out during line 1 + 2
        spool(d, 470, TABLE_TOP - 48, RIB[th])
        sq = smooth(prog(t, rb, 0.8)) * (1 - smooth(prog(t, wr + 0.6, 0.5)))
        ribbon_strand(img, t, 500, TABLE_TOP - 60, HERO_X + 40, 640, RIB[th], sq, 50, 18)
        hop = hop_arc(t, [wt1(th, 0, "long"), wt1(th, 1, "song"), hr], 0.38, 34)
        put_gift(img, th, HERO_X, TABLE_TOP - hop, HERO_W, HERO_H, ribbon=rq, bow=bq if t >= bw - 0.05 else 0.0,
                 joy=t >= hr)
        if t >= bw - 0.05: sound_bubble(img, t, bw, "A BOW!", 900, 600, RIB[th], 0.8, 60)
        burst2(img, t, hr, "HOORAY!", 620, 560, PINK, 0.9, 92, DEEP)
        confetti(img, t, hr, 1.2, 18, 4, 520)
        if wr <= t < wr + 1.2:
            sound_bubble(img, t, wr, "WRAP, WRAP!", 900, 700, RIB[th], 1.0, 54)
    else:
        count_row(img, t, th, dict(bow=1.0))
    notes_up(img, t, wt1(th, 1, "sing"), PIP_X + 20, GROUND - 330, 1.0, 3, 2)
    pip_sing(img, t, th, flip=150 if hr <= t < hr + 0.5 else None)
    verse_common(img, t, th)

# verse 3: Bunny hops in with green paper, the box turns green + sparkles, a star sticker pops on, count 1-4
def scene_green(img, t):
    th = "green"
    bun = wt1(th, 0, "bunny") - 0.4
    gr = wt1(th, 0, "green"); sh = wt1(th, 1, "shiniest"); stt = wt1(th, 2, "star"); pp = wt1(th, 2, "pop")
    cnt0 = line_t(th, 3) - 0.45
    # Bunny hops in from the right holding a green roll, hands it over, steps back to the table end
    bq = smooth(prog(t, bun, 0.6)); back = smooth(prog(t, gr + 0.3, 0.5))
    bx = 1200 - (1200 - 930) * bq + 60 * back
    hop = hop_arc(t, [bun + 0.2, bun + 0.5], 0.3, 40) + hop_arc(t, count_times(th) + [total_t(th)], 0.38, 30)
    if t >= bun:
        draw_bunny(img, t, bx, GROUND, 0.5, "hold" if t < gr + 0.3 else ("up" if t >= total_t(th) else "down"), hop)
        if t < gr + 0.3:
            d = ImageDraw.Draw(img)
            paper_roll(d, bx, GROUND - 100 - hop, 150, PAPER[th], 0, 22)
    gq = smooth(prog(t, gr, 0.5))
    if t < cnt0:
        put_gift(img, None, HERO_X, TABLE_TOP, HERO_W, HERO_H) if gq <= 0 else wrap_gift(img, th, HERO_X, TABLE_TOP, HERO_W, HERO_H, gq, star=t >= stt, joy=t >= stt)
        if sh - 0.1 <= t < line_e(th, 1) + 0.6:
            ring_hl(img, t, sh - 0.1, line_e(th, 1) + 0.6, HERO_X, TABLE_TOP - HERO_H / 2, 170, YEL)
            twinkles(img, t, sh - 0.1, (HERO_X - 200, TABLE_TOP - 300, HERO_X + 200, TABLE_TOP), 12, 1.4, 6)
        if stt - 0.35 <= t < stt:
            q = smooth(prog(t, stt - 0.35, 0.35))
            d = ImageDraw.Draw(img)
            d.polygon(star_pts(HERO_X + HERO_W * 0.3 - 300 * (1 - q), TABLE_TOP - HERO_H * 0.88 - 260 * (1 - q), 40, 0.45, q * 4), fill=GOLD, outline=WHITE)
        sound_bubble(img, t, pp, "POP!", 900, 640, ORANGE, 0.7, 64)
        burst2(img, t, sh, "SHINY!", 640, 600, YEL, 0.9, 88, DEEP)
    else:
        count_row(img, t, th, dict(star=True))
    pip_sing(img, t, th)
    verse_common(img, t, th)

# verse 4: yellow paper, friends (Chick) peek in, gift tags with hearts, count 1-5
def scene_yellow(img, t):
    th = "yellow"
    yl = wt1(th, 0, "yellow"); gd = wt1(th, 0, "gold"); fr = wt1(th, 1, "friends"); tg = wt1(th, 2, "tag")
    cnt0 = line_t(th, 3) - 0.45
    gq = smooth(prog(t, yl, 0.6))
    if t < cnt0:
        hop = hop_arc(t, [gd, wt1(th, 1, "old")], 0.38, 30)
        wrap_gift(img, th, HERO_X, TABLE_TOP - hop, HERO_W, HERO_H, gq, tag=t >= tg, joy=t >= fr)
        if gd - 0.1 <= t < gd + 1.2:
            glow(img, HERO_X, TABLE_TOP - HERO_H / 2, 200, (255, 230, 120), 60)
            burst2(img, t, gd, "GOLDEN!", 640, 600, GOLD, 1.0, 88, DEEP)
        if tg - 0.3 <= t < tg + 0.9:
            sound_bubble(img, t, tg, "FOR YOU!", 900, 660, PINK, 0.9, 58)
    else:
        count_row(img, t, th, dict(tag=True))
    # friends: Chick (young) hops in at the table end, hearts float up
    if t >= fr - 0.3:
        cq = smooth(prog(t, fr - 0.3, 0.5))
        hop = hop_arc(t, [fr, wt1(th, 1, "young")] + count_times(th) + [total_t(th)], 0.36, 34)
        draw_chick(img, t, 1180 - 210 * cq, GROUND, 0.5, t >= total_t(th) or fr <= t < fr + 0.5, hop)
        hearts_up(img, t, fr, 960, 1000, 1.4, 5, 3)
    pip_sing(img, t, th)
    verse_common(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 140), "WRAP THE", fit_font(d, "WRAP THE", int(130 * sc), 1000), (255, 120, 120), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 272), "PRESENTS!", fit_font(d, "PRESENTS!", int(150 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 395), "Count with PIP!", fit_font(d, "Count with PIP!", int(76 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k, st in enumerate(TITLE_T[1:5]):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        th = THEMES[k]
        s = min(1.15, p)
        hop = hop_arc(t, [st], 0.35, 30)
        put_gift(img, th, ICON_X[k], 640 - hop, 120 * s, 92 * s, bow=1.0, joy=True)
    # paper snips: a red roll rolls in along the floor on the hook
    rq = smooth(prog(t, 0.0, 0.9))
    d = ImageDraw.Draw(img)
    paper_roll(d, -120 + 330 * rq, 1205, 150, PAPER["red"], 0.0, 26)
    jump = 70 * pulse(t, [TITLE_T[5]], 0.5)
    draw_pip(img, t, 600, 1225, 0.85, flip_override=120 if t >= TITLE_T[2] else 60, joy=t >= TITLE_T[5], lift=jump)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

PILE = [(r, c) for r in range(4) for c in range(5 - r)]
def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 30 * pulse(t, [oh["love"], oh["lots"], oh["share"]], 0.45)
    # the 14 presents stack into a pile (yellow 5, green 4, blue 3, red 2), each drops in, all jump on "share"
    gw, gh = 84, 64; cx0 = 760
    order = THEMES[::-1]
    t0 = 18 * BAR - 0.2
    for i, (r, c) in enumerate(PILE):
        th = order[r]
        st = t0 + i * 0.13
        if t < st: continue
        x = cx0 + (c - (4 - r) / 2) * (gw + 6)
        base = 1228 - r * (gh + 2)
        drop = (1 - smooth(prog(t, st, 0.3))) * 260
        jump = hop_arc(t, [oh["share"] + 0.04 * i, oh["gifts"] + 0.03 * i], 0.4, 26)
        put_gift(img, th, x, base - drop - jump, gw, gh, bow=0.0 if r < 3 else 0.0, joy=t >= oh["love"], blink=False)
    draw_chick(img, t, cx0, 1228 - 4 * (gh + 2) + 4, 0.38, t >= oh["share"], hb * 0.6)
    draw_bunny(img, t, 120, 1235, 0.46, "up" if t >= oh["share"] else "down", hb * 0.6)
    wave = t >= oh["share"]
    draw_pip(img, t, 360, 1225, 0.76, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if wave or oh["love"] <= t < oh["care"] + 0.4 else 60,
             joy=t >= oh["love"], lift=hb)
    hearts_up(img, t, oh["love"], 400, 860, 1.4, 6, 9)
    confetti(img, t, oh["share"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE WRAPPED 14!", fit_font(d, "WE WRAPPED 14!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"red": scene_red, "blue": scene_blue, "green": scene_green, "yellow": scene_yellow}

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
