"""Sing with Pip #48 — "Whose Footprints? Guess with Pip!" — original GUESS-THE-ANIMAL song: guess who made the tracks.
Original rhyme, original tune (G major, 72 BPM, "a cappella body-percussion pop": vocal "bm-bm" bass, formant-synth "doo"
choir stabs on the off-beats + a soft "ooh" pad, finger snaps on 2 + 4, thigh pats, chest thumps on 1, tongue-click 8ths,
phrase-end hand claps and whistled answer licks; intro hook = four crunchy leaf footsteps, three "bm" bass notes and a
rising whistle G-B-D-G). Verses I-IV-vi-V (G-C-Em-D), intro IV-V, outro IV-V-I.
Format: GUESS-THE-ANIMAL from FOOTPRINTS (no refrain). Each verse: a trail of prints appears ON EACH SUNG SYLLABLE of lines
1-2 and leads to a hiding spot; line 3 = "Who...?" with a clue peeking out (+ a TRACK CARD with the print shape); line 4 =
reveal + name badge. True track facts: fox = 4 toes, neat prints in ONE LINE; squirrel = hopping prints in pairs that go up the
tree; mouse = tiny dots + a thin tail line; raccoon = prints like little hands with 5 long toes.
NEW original Fox, Squirrel (with acorn), Mouse, Raccoon; NEW top device: TRACK BOOK board (4 print slots → animal face + star).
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
THEMES = ["fox", "squirrel", "mouse", "raccoon"]
TNAME = {"fox": "TRACKS 1: IN THE MUD", "squirrel": "TRACKS 2: HOP, HOP!", "mouse": "TRACKS 3: DOTS & A LINE",
         "raccoon": "TRACKS 4: LITTLE HANDS"}
TCOL = {"fox": (255, 140, 50), "squirrel": (215, 150, 90), "mouse": (200, 170, 235), "raccoon": (150, 200, 255)}
ANAME = {"fox": "FOX", "squirrel": "SQUIRREL", "mouse": "MOUSE", "raccoon": "RACCOON"}
CLUE = {"fox": "4 toes, in a line!", "squirrel": "Hops in pairs!", "mouse": "Dots + a tail line!", "raccoon": "5 long toes!"}
REVEAL_WORD = {"fox": "fox", "squirrel": "squirrel's", "mouse": "mouse", "raccoon": "raccoon"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["G4", "B4", "D5", "B4", "D5", "E5", "D5"]
M2 = ["E5", "C5", "E5", "G5", "E5", "D5", "C5"]
M3 = ["E5", "E5", "G5", "B5", "A5", "G5", "F#5"]
M4 = ["A5", "F#5", "D5", "F#5", "A5", "B5", "A5"]
MO1 = ["C5", "E5", "G5", "E5", "G5", "A5", "G5"]
MO2 = ["A5", "F#5", "D5", "E5", "F#5", "A5", "G5"]

VERSES = [
    ("fox", ["Foot-prints in the mud to-day,", "Four soft toes lead far a-way,",
             "Who has foot-steps in a line?", "Or-ange fox with tail so fine!"]),
    ("squirrel", ["Ti-ny prints go hop, hop, hop,", "Up the tree they climb and stop!",
                  "Who has nuts and bush-y tail?", "Squir-rel's tail is like a sail!"]),
    ("mouse", ["Dot, dot, dot and one thin line,", "Through the leaves they twist and twine,",
               "Who has whisk-ers, small and grey?", "Lit-tle mouse! Squeak, squeak, hoo-ray!"]),
    ("raccoon", ["Prints like hands, with five long toes,", "To the hol-low log it goes,",
                 "Who has stripes and mask-y eyes?", "Rac-coon! Oh, what a sur-prise!"]),
]
OUTRO = ["Foot-prints tell us who walked by,", "Look and guess, then wave good-bye!"]
TITLE_WORDS = ["Whose", "footprints?", "Guess", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("fox", 2, 6), ("squirrel", 6, 10), ("mouse", 10, 14), ("raccoon", 14, 18), ("outro", 18, 21)]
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
def reveal_t(th): return wt1(th, 3, REVEAL_WORD[th])
def done_t(th): return min(line_e(th, 3) + 0.3, verse_e(th) - 0.4)

def print_times(th):
    """one footprint per sung syllable of lines 1 + 2."""
    return line_of(th, 0)["syl"] + line_of(th, 1)["syl"]

def outro_hits():
    return dict(foot=wt1("outro", 0, "footprints"), who=wt1("outro", 0, "who"), by=wt1("outro", 0, "by"),
                look=wt1("outro", 1, "look"), guess=wt1("outro", 1, "guess"), wave=wt1("outro", 1, "wave"),
                bye=wt1("outro", 1, "goodbye"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    for th in THEMES:
        ev += [(st, "print") for st in print_times(th)]
        ev.append((line_t(th, 2), "rustle"))
        ev.append((line_e(th, 2) - 0.1, "question"))
        ev.append((reveal_t(th) - 0.05, "reveal"))
        ev.append((done_t(th), "tick"))
    ev += [(st, "squeak") for st in word_times("mouse", 3, "squeak")]
    ev += [(wt1("squirrel", 1, "climb"), "boing"), (wt1("raccoon", 3, "surprise"), "chimes"),
           (wt1("fox", 3, "fine"), "chimes"), (wt1("mouse", 3, "hooray"), "chimes"), (wt1("squirrel", 3, "sail"), "chimes")]
    oh = outro_hits()
    ev += [(oh["foot"], "print"), (oh["who"], "print"), (oh["by"], "print"), (oh["guess"], "question"), (oh["bye"], "chimes")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(48)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    def formant_tone(f0, t, forms, vib=0.0):
        """additive voice: harmonics weighted by vowel formants (F, bandwidth, gain)."""
        f = f0 * (1 + vib * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.25))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.zeros(len(t))
        for h in range(1, int(4200 / f0) + 1):
            fh = f0 * h
            g = sum(gn * math.exp(-((fh - F) / bw) ** 2) for F, bw, gn in forms) + 0.02 / h
            if g > 0.004: y += np.sin(ph * h) * g
        return y
    DOO = ((320, 160, 1.0), (850, 220, 0.45), (2300, 400, 0.08))
    OOH = ((300, 140, 1.0), (700, 200, 0.3))
    MM = ((240, 120, 1.0), (600, 200, 0.12))
    @functools.lru_cache(None)
    def doo(m, d=0.26):
        t = T(d); y = formant_tone(midi_f(m), t, DOO)
        cl = np.random.default_rng(m).standard_normal(len(t)) * np.exp(-t * 400) * 0.25
        return (y + cl) * np.minimum(1, t / 0.012) * np.clip((d - t) / 0.06, 0, 1) * np.exp(-t * 2.5)
    @functools.lru_cache(None)
    def ooh(m, d):
        t = T(d); y = formant_tone(midi_f(m), t, OOH, 0.004)
        return y * np.minimum(1, t / 0.25) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def bm(m, d=0.32):
        # vocal bass: lip "b" pop + hummed "mm" body with a slight pitch scoop
        t = T(d); f0 = midi_f(m)
        y = formant_tone(f0, t, MM) * 1.4 + np.sin(2 * np.pi * f0 * t) * 0.8
        pop = np.convolve(np.random.default_rng(5).standard_normal(len(t)), np.ones(30) / 30, "same") * np.exp(-t * 160) * 1.5
        return (y + pop) * np.minimum(1, t / 0.008) * np.exp(-t * 4.5) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def snap():
        t = T(0.09); x = np.random.default_rng(11).standard_normal(len(t)); x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * 90) * 0.9 + np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 70) * 0.5
    @functools.lru_cache(None)
    def pat():
        t = T(0.16); x = np.convolve(np.random.default_rng(12).standard_normal(len(t)), np.ones(24) / 24, "same") * 4
        return (x * np.exp(-t * 40) + np.sin(2 * np.pi * 115 * t) * np.exp(-t * 28)) * 0.8
    @functools.lru_cache(None)
    def thump():
        t = T(0.3); fr = 62 + 30 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11) + np.convolve(np.random.default_rng(13).standard_normal(len(t)), np.ones(40) / 40, "same") * np.exp(-t * 30) * 2
    @functools.lru_cache(None)
    def clap():
        t = T(0.2); y = np.zeros(len(t)); r = np.random.default_rng(14)
        for k in range(3):
            i = int(k * 0.011 * SR); x = r.standard_normal(len(t) - i); x = x - np.convolve(x, np.ones(4) / 4, "same")
            y[i:] += x * np.exp(-np.arange(len(x)) / SR * (60 if k < 2 else 26))
        return y * 0.6
    @functools.lru_cache(None)
    def tclick(f=2600):
        t = T(0.03)
        return np.sin(2 * np.pi * f * t) * np.exp(-t * 160)
    def whistle(m, d, glide=0.0):
        t = T(d); f = midi_f(m) * (1 + glide * t / d) * (1 + 0.008 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(f) / SR
        br = np.convolve(rng.standard_normal(len(t)), np.ones(4) / 4, "same") * 0.05
        return (np.sin(ph) + 0.05 * np.sin(2 * ph) + br) * env_ad(t, d, 0.03, 0.06)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def crunch(d=0.18, seed=0):
        t = T(d); r = np.random.default_rng(100 + seed); x = r.standard_normal(len(t))
        grit = (r.random(len(t)) < 0.02) * r.standard_normal(len(t)) * 6
        x = x - np.convolve(x, np.ones(5) / 5, "same") + grit
        return x * np.exp(-t * 18) * 0.5
    def rustle(d=0.6):
        t = T(d); x = rng.standard_normal(len(t)); x = x - np.convolve(x, np.ones(3) / 3, "same")
        am = 0.5 + 0.5 * np.sin(2 * np.pi * 13 * t) ** 2
        return x * am * np.sin(np.pi * t / d) ** 2 * 0.3
    def chimes_up(st, g=0.035):
        for j, m in enumerate([86, 90, 93, 98, 102]): add(bell(m, 1.1), st + j * 0.06, g)

    CH = {"G": (55, 59, 62), "C": (55, 60, 64), "Em": (55, 59, 64), "D": (54, 57, 62)}
    RT = {"G": 43, "C": 36, "Em": 40, "D": 38}
    prog_ = ["C", "D"] + ["G", "C", "Em", "D"] * 4 + ["C", "D", "G"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            if b >= 1:
                # vocal bass "bm-bm": 1, 2&, 3, 4& (root, root, fifth, octave pickup)
                for k, iv, d in ((0, 0, 0.42), (3, 0, 0.2), (4, 7, 0.4), (7, 12, 0.18)):
                    add(bm(rt + 12 + iv if rt < 40 else rt + iv, d), t0 + k * E, 0.2)
                add(thump(), t0, 0.28)
                for k in (2, 6): add(snap(), t0 + k * E, 0.18)
                for k in (0, 3, 4, 5): add(pat(), t0 + k * E, 0.11)
                for k in range(8): add(tclick(2600 if k % 2 else 2900), t0 + k * E + E * 0.5, 0.025)
                if role == 3 or b in (1, 17):
                    for k in (5, 6, 7): add(clap(), t0 + k * E, 0.12)
            # "doo" choir stabs on the off-beats + soft "ooh" pad
            if b >= 1:
                for k in (1, 3, 5, 7):
                    for j, m in enumerate(cm): add(doo(m, 0.26), t0 + k * E + j * 0.004, 0.032)
            add(ooh(cm[0] - 12, BAR + 0.3), t0, 0.03); add(ooh(cm[2] - 12, BAR + 0.3), t0, 0.02)
            if role in (1, 3) or b == 18:
                ans = [cm[0] + 24, cm[1] + 24, cm[2] + 24, cm[1] + 36] if role == 1 else [cm[2] + 24, cm[1] + 24, cm[2] + 24]
                for j, m in enumerate(ans): add(whistle(m, E * 0.45), t0 + 6 * E + j * (E * 0.5), 0.045)
        else:
            for j, m in enumerate((55, 59, 62, 67, 71)): add(ooh(m, 1.8), t0 + j * 0.03, 0.04)
            add(bm(43, 0.8), t0, 0.25); add(thump(), t0, 0.3); add(clap(), t0, 0.12)
            for j, m in enumerate((79, 83, 86, 91)): add(whistle(m, 0.3 if j < 3 else 0.8), t0 + 0.1 + j * 0.12, 0.05)
    # intro hook: four crunchy leaf footsteps, three "bm" notes, rising whistle G-B-D-G
    for k in range(4): add(crunch(0.18, k), 0.05 + k * 0.22, 0.35)
    for k, m in enumerate((43, 43, 50)): add(bm(m, 0.25), 0.95 + k * 0.2, 0.25)
    for j, m in enumerate(("G5", "B5", "D6", "G6")):
        add(whistle(N[m], 0.2 if j < 3 else 0.55), 1.55 + j * 0.15, 0.06)
    for k in range(len(TITLE_T)):
        add(bell(N["G6"] + [0, 4, 7, 12, 16][k], 0.5), TITLE_T[k], 0.03)
    pr = 0
    for st, kind in sfx_events():
        if kind == "print":
            pr += 1
            add(pat(), st, 0.09); add(bloop(700 + 60 * (pr % 7), 1000 + 60 * (pr % 7), 0.08), st, 0.03)
        elif kind == "tick":
            add(bell(N["G6"], 0.8), st, 0.06); add(bell(N["D7"], 0.9), st + 0.09, 0.06)
        elif kind == "rustle": add(rustle(0.7), st, 0.5)
        elif kind == "question": add(whistle(N["D6"], 0.35, 0.33), st, 0.05)
        elif kind == "reveal":
            for j, m in enumerate((67, 71, 74, 79)): add(doo(m, 0.5), st + j * 0.05, 0.05)
            add(boing(220, 0.4), st, 0.05)
        elif kind == "squeak":
            for j in range(2): add(whistle(N["E7"], 0.07, 0.2), st + j * 0.09, 0.04)
        elif kind == "boing": add(boing(260, 0.4), st, 0.06)
        elif kind == "chimes": chimes_up(st, 0.028)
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



# ---------------------------------------------------------------- Woodland friends (NEW original designs)
FOXC, FOXD, CREAM = (238, 128, 48), (92, 52, 40), (255, 248, 236)
SQC, SQL, SQD = (178, 110, 64), (242, 214, 176), (130, 78, 44)
MSC, MSL, MSP = (172, 168, 188), (228, 226, 238), (255, 165, 185)
RCC, RCD, RCL = (150, 152, 164), (58, 56, 70), (238, 238, 244)
BLUSH = (255, 160, 170)

def chain(d, s, pts, r0, r1, cols, tipcol=None, tipn=0):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        u = i / max(1, n - 1)
        r = r0 + (r1 - r0) * math.sin(math.pi * min(1, u * 1.25)) if r1 else r0
        c = cols[(i // 2) % len(cols)] if len(cols) > 1 else cols[0]
        if tipcol and i >= n - tipn: c = tipcol
        ell(d, s, (x - r, y - r, x + r, y + r), fill=c)

def face(d, s, cx, ey, sp, joy, blink, mouth, my, er=17, dark=INK, sclera=False):
    for k in (-1, 1):
        ex = cx + k * sp
        if joy or blink:
            d.arc([(ex - 16) * s, (ey - 8) * s, (ex + 16) * s, (ey + 16) * s], 200, 340, fill=WHITE if sclera else dark, width=6 * s)
        else:
            if sclera: ell(d, s, (ex - er - 4, ey - er - 4, ex + er + 4, ey + er + 4), fill=WHITE)
            ell(d, s, (ex - er, ey - er, ex + er, ey + er), fill=dark)
            ell(d, s, (ex - 3, ey - 11, ex + 8, ey), fill=WHITE)
    if mouth:
        ell(d, s, (cx - 13, my - 2, cx + 13, my + 22), fill=(170, 40, 60))
        ell(d, s, (cx - 7, my + 10, cx + 7, my + 21), fill=(255, 120, 140))
    else:
        d.arc([(cx - 18) * s, (my - 10) * s, cx * s, (my + 8) * s], 0, 180, fill=dark, width=4 * s)
        d.arc([cx * s, (my - 10) * s, (cx + 18) * s, (my + 8) * s], 0, 180, fill=dark, width=4 * s)

def fox_tail_pts():
    return bez((205, 318), (290, 330), (318, 230), (288, 140), 12)
def sq_tail_pts():
    return bez((190, 330), (330, 320), (330, 120), (225, 70), 14)
def rc_tail_pts():
    return bez((200, 325), (300, 330), (330, 220), (300, 120), 12)

@functools.lru_cache(None)
def animal_img(kind, joy=False, blink=False, mouth=False, part="all", k=1.0):
    SW, SH = 370, 360
    def f(d, s):
        if kind == "fox":
            cx = 150
            if part in ("all", "tail"): chain(d, s, fox_tail_pts(), 22, 46, [FOXC], CREAM, 3)
            if part == "tail": return
            for kk in (-1, 1): ell(d, s, (cx + kk * 40 - 22, 318, cx + kk * 40 + 22, 356), fill=FOXD)
            ell(d, s, (cx - 75, 195, cx + 75, 345), fill=FOXC)
            ell(d, s, (cx - 44, 212, cx + 44, 335), fill=CREAM)
            for kk in (-1, 1):
                poly(d, s, [(cx + kk * 92, 120), (cx + kk * 72, 14), (cx + kk * 22, 82)], fill=FOXC)
                poly(d, s, [(cx + kk * 80, 92), (cx + kk * 72, 36), (cx + kk * 44, 82)], fill=(255, 205, 170))
                poly(d, s, [(cx + kk * 80, 48), (cx + kk * 72, 14), (cx + kk * 62, 42)], fill=FOXD)
            ell(d, s, (cx - 96, 62, cx + 96, 222), fill=FOXC)
            ell(d, s, (cx - 96, 132, cx - 4, 222), fill=CREAM); ell(d, s, (cx + 4, 132, cx + 96, 222), fill=CREAM)
            ell(d, s, (cx - 40, 150, cx + 40, 214), fill=CREAM)
            for kk in (-1, 1): ell(d, s, (cx + kk * 64 - 14, 168, cx + kk * 64 + 14, 184), fill=BLUSH)
            face(d, s, cx, 128, 38, joy, blink, mouth, 188, dark=FOXD)
            ell(d, s, (cx - 15, 160, cx + 15, 182), fill=FOXD)
        elif kind == "squirrel":
            cx = 140
            if part in ("all", "tail"):
                chain(d, s, sq_tail_pts(), 30, 58, [SQC])
                chain(d, s, sq_tail_pts()[2:-1], 14, 30, [lighter(SQC, 28)])
            if part == "tail": return
            for kk in (-1, 1): ell(d, s, (cx + kk * 38 - 24, 320, cx + kk * 38 + 24, 354), fill=SQD)
            ell(d, s, (cx - 70, 190, cx + 70, 346), fill=SQC)
            ell(d, s, (cx - 44, 214, cx + 44, 336), fill=SQL)
            ell(d, s, (cx - 20, 236, cx + 20, 280), fill=(150, 95, 50))
            ell(d, s, (cx - 25, 226, cx + 25, 248), fill=(105, 66, 36))
            line(d, s, [(cx, 228), (cx + 4, 216)], (105, 66, 36), 6)
            for kk in (-1, 1): ell(d, s, (cx + kk * 26 - 15, 244, cx + kk * 26 + 15, 272), fill=SQC)
            for kk in (-1, 1):
                ell(d, s, (cx + kk * 54 - 20, 46, cx + kk * 54 + 20, 112), fill=SQC)
                ell(d, s, (cx + kk * 54 - 10, 62, cx + kk * 54 + 10, 104), fill=(255, 190, 190))
                poly(d, s, [(cx + kk * 54 - 6, 52), (cx + kk * 60, 30), (cx + kk * 54 + 8, 52)], fill=SQD)
            ell(d, s, (cx - 82, 76, cx + 82, 222), fill=SQC)
            ell(d, s, (cx - 42, 146, cx + 42, 210), fill=SQL)
            for kk in (-1, 1): ell(d, s, (cx + kk * 60 - 14, 166, cx + kk * 60 + 14, 182), fill=BLUSH)
            face(d, s, cx, 132, 36, joy, blink, mouth, 182, er=18, dark=INK)
            ell(d, s, (cx - 10, 160, cx + 10, 174), fill=(120, 60, 60))
            if not mouth: d.rectangle([(cx - 7) * s, 192 * s, (cx + 7) * s, 204 * s], fill=WHITE)
        elif kind == "mouse":
            cx = 160
            if part in ("all", "tail"):
                line(d, s, bez((210, 300), (300, 320), (320, 230), (280, 200), 16), MSP, 8)
            if part == "tail": return
            for kk in (-1, 1):
                ell(d, s, (cx + kk * 70 - 46, 30, cx + kk * 70 + 46, 122), fill=MSC)
                ell(d, s, (cx + kk * 70 - 32, 44, cx + kk * 70 + 32, 108), fill=MSP)
            for kk in (-1, 1): ell(d, s, (cx + kk * 34 - 20, 316, cx + kk * 34 + 20, 344), fill=MSP)
            ell(d, s, (cx - 68, 180, cx + 68, 334), fill=MSC)
            ell(d, s, (cx - 42, 204, cx + 42, 326), fill=MSL)
            for kk in (-1, 1): ell(d, s, (cx + kk * 52 - 16, 222, cx + kk * 52 + 16, 262), fill=MSC)
            ell(d, s, (cx - 80, 82, cx + 80, 226), fill=MSC)
            ell(d, s, (cx - 40, 150, cx + 40, 214), fill=MSL)
            for kk in (-1, 1): ell(d, s, (cx + kk * 56 - 14, 168, cx + kk * 56 + 14, 184), fill=BLUSH)
            face(d, s, cx, 138, 32, joy, blink, mouth, 190, er=15)
            ell(d, s, (cx - 13, 164, cx + 13, 184), fill=(240, 110, 140))
            for kk in (-1, 1):
                for dy in (-14, 2, 18):
                    line(d, s, [(cx + kk * 22, 178), (cx + kk * 92, 172 + dy * 1.2)], (110, 100, 120), 3)
        elif kind == "raccoon":
            cx = 150
            if part in ("all", "tail"):
                chain(d, s, rc_tail_pts(), 30, 36, [RCC, RCD], RCD, 1)
            if part == "tail": return
            for kk in (-1, 1): ell(d, s, (cx + kk * 40 - 24, 318, cx + kk * 40 + 24, 354), fill=RCD)
            ell(d, s, (cx - 75, 195, cx + 75, 345), fill=RCC)
            ell(d, s, (cx - 44, 214, cx + 44, 334), fill=RCL)
            for kk in (-1, 1): ell(d, s, (cx + kk * 50 - 17, 240, cx + kk * 50 + 17, 282), fill=RCD)
            for kk in (-1, 1):
                ell(d, s, (cx + kk * 64 - 28, 50, cx + kk * 64 + 28, 110), fill=RCC)
                ell(d, s, (cx + kk * 64 - 15, 62, cx + kk * 64 + 15, 100), fill=RCD)
            ell(d, s, (cx - 96, 70, cx + 96, 222), fill=RCC)
            for kk in (-1, 1): ell(d, s, (cx + kk * 46 - 34, 92, cx + kk * 46 + 34, 112), fill=RCL)
            ell(d, s, (cx - 84, 108, cx - 6, 162), fill=RCD); ell(d, s, (cx + 6, 108, cx + 84, 162), fill=RCD)
            d.rectangle([(cx - 20) * s, 120 * s, (cx + 20) * s, 146 * s], fill=RCD)
            ell(d, s, (cx - 40, 146, cx + 40, 214), fill=RCL)
            for kk in (-1, 1): ell(d, s, (cx + kk * 68 - 13, 176, cx + kk * 68 + 13, 190), fill=BLUSH)
            face(d, s, cx, 134, 40, joy, blink, mouth, 190, er=13, dark=(25, 22, 32), sclera=True)
            ell(d, s, (cx - 14, 156, cx + 14, 176), fill=(30, 28, 38))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

HEAD_BOX = {"fox": (45, 8, 255, 228), "squirrel": (40, 26, 240, 226), "mouse": (50, 26, 270, 230), "raccoon": (45, 40, 255, 226)}
@functools.lru_cache(None)
def head_icon(kind, size, joy=True):
    spr = animal_img(kind, joy, False, False, "all", 1.0)
    hd = spr.crop(HEAD_BOX[kind])
    return hd.resize((size, int(size * hd.height / hd.width)), Image.LANCZOS)

BODYX = {"fox": 150, "squirrel": 140, "mouse": 160, "raccoon": 150}
def anim_spr(kind, s, joy=False, blink=False, mouth=False, part="all"):
    return cached_scaled("an", animal_img, (kind, joy, blink, mouth, part), s)

def draw_animal(img, t, kind, cx, bottom, s, joy=False, mouth=False, clip_y=None, ang=0, sh=True):
    blink = (t * 1.3 + hash(kind) % 7) % 3.3 < 0.12
    spr = anim_spr(kind, s, joy, blink, mouth)
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
    x0, y0 = cx - BODYX[kind] * s, bottom - spr.height
    if clip_y is not None:
        hgt = int(clip_y - y0)
        if hgt <= 0: return
        if hgt < spr.height: spr = spr.crop((0, 0, spr.width, hgt))
    elif sh:
        shadow(img, cx, bottom, 200 * s)
    comp(img, spr, x0, y0)

# ---------------------------------------------------------------- footprints (simple original glyphs)
def rot_pts(pts, x, y, ang, s):
    c, sn = math.cos(ang), math.sin(ang)
    return [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts]

def oval(d, x, y, rx, ry, ang, col):
    pts = [(rx * math.cos(a), ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    d.polygon(rot_pts(pts, x, y, ang, 1.0), fill=col)

def print_glyph(d, kind, x, y, s, ang, col):
    """ang = walking direction (radians, 0 = up the screen). Footprint drawn pointing that way."""
    def at(px, py): return rot_pts([(px, py)], x, y, ang, s)[0]
    if kind == "fox":
        oval(d, *at(0, 10), 15 * s, 13 * s, ang, col)
        for px, py in ((-15, -12), (-5, -22), (5, -22), (15, -12)):
            oval(d, *at(px, py), 6 * s, 8 * s, ang, col)
    elif kind == "squirrel":
        for side in (-1, 1):
            oval(d, *at(side * 13, 8), 7 * s, 10 * s, ang, col)
            for j in range(4):
                oval(d, *at(side * 13 + (j - 1.5) * 5, -6 - abs(j - 1.5) * -2), 2.6 * s, 4 * s, ang, col)
    elif kind == "mouse":
        oval(d, *at(0, 3), 4.5 * s, 4.5 * s, ang, col)
        for px, py in ((-6, -5), (-2, -9), (2, -9), (6, -5)):
            oval(d, *at(px, py), 2.2 * s, 2.2 * s, ang, col)
    elif kind == "raccoon":
        oval(d, *at(0, 10), 12 * s, 14 * s, ang, col)
        for j, px in enumerate((-15, -8, 0, 8, 15)):
            ln = 18 if j in (1, 2, 3) else 13
            p0 = at(px * 0.6, -2); p1 = at(px, -2 - ln)
            d.line([p0, p1], fill=col, width=max(2, int(5 * s)))
            oval(d, *p1, 3.6 * s, 3.6 * s, ang, col)

def sample_path(way, n):
    seg = [math.dist(way[i], way[i + 1]) for i in range(len(way) - 1)]
    tot = sum(seg); out = []
    for j in range(n):
        u = (j + 0.5) / n * tot; k = 0
        while k < len(seg) - 1 and u > seg[k]: u -= seg[k]; k += 1
        q = u / seg[k]
        x = way[k][0] + (way[k + 1][0] - way[k][0]) * q; y = way[k][1] + (way[k + 1][1] - way[k][1]) * q
        ang = math.atan2(way[k + 1][0] - way[k][0], -(way[k + 1][1] - way[k][1]))
        out.append((x, y, ang))
    return out

PATHS = {"fox": [(340, 1255), (950, 1188)],
         "squirrel": [(320, 1235), (540, 1160), (790, 1115), (840, 1085), (840, 800)],
         "mouse": [(320, 1238), (460, 1175), (570, 1185), (700, 1125), (770, 1110)],
         "raccoon": [(330, 1250), (700, 1235), (900, 1192), (760, 1152), (560, 1118)]}
PCOL = {"fox": (120, 78, 50), "squirrel": (125, 82, 48), "mouse": (110, 76, 52), "raccoon": (92, 80, 88)}

@functools.lru_cache(None)
def print_layout(th):
    pts = sample_path(PATHS[th], 14)
    out = []
    for j, (x, y, ang) in enumerate(pts):
        side = (1 if j % 2 else -1)
        off = {"fox": 0, "squirrel": 0, "mouse": 9, "raccoon": 16}[th]
        nx, ny = math.cos(ang), math.sin(ang)
        s = 1.25 - 0.55 * (1230 - y) / 330 if y > 900 else 0.75
        if th == "mouse": s *= 1.25
        if th == "squirrel" and y < 1060: s = 0.85
        out.append((x + side * off * nx * s, y + side * off * ny * s, ang, s * (1.25 if th == "raccoon" else 1.0)))
    return out

KMUL = {"fox": 0.95, "squirrel": 1.45, "mouse": 1.3, "raccoon": 0.9}
def draw_prints(img, t, th, times, col=None, alpha=255):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    col = col or PCOL[th]
    lay_out = print_layout(th)
    shown = [k for k, st in enumerate(times) if t >= st - 0.02]
    if th == "mouse" and len(shown) > 1:
        # thin tail-drag line wiggling between the prints
        pts = []
        for k in shown:
            x, y, ang, s = lay_out[k]
            pts.append((x - math.sin(ang) * 14 * s, y + math.cos(ang) * 14 * s))
        if len(pts) > 1:
            fine = []
            for i in range(len(pts) - 1):
                for u in np.linspace(0, 1, 8, endpoint=False):
                    fine.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u + 5 * math.sin(u * math.pi * 2)))
            fine.append(pts[-1])
            ld.line(fine, fill=col + (alpha,), width=4)
    for k in shown:
        x, y, ang, s = lay_out[k]
        q = ease_back(prog(t, times[k] - 0.02, 0.22))
        print_glyph(ld, th, x, y, s * 1.15 * KMUL[th] * max(0.05, q), ang, col + (alpha,))
    img.alpha_composite(lay)
    # little splash ring on the newest print
    d = ImageDraw.Draw(img)
    for k in shown:
        if t - times[k] < 0.3:
            x, y, ang, s = lay_out[k]; q = (t - times[k]) / 0.3
            r = 20 + 40 * q
            d.ellipse([x - r, y - r * 0.45, x + r, y + r * 0.45], outline=(255, 255, 255), width=max(1, int(5 * (1 - q))))

# ---------------------------------------------------------------- hiding spots + woodland props
def bush(d, x, base, s=1.0, shake=0.0, col=(70, 160, 85), berries=True):
    dx = shake * 8
    for ox, oy, r, c in ((-120, -70, 80, darker(col, 15)), (110, -75, 85, darker(col, 15)), (-60, -150, 95, col), (55, -160, 100, col),
                         (0, -90, 110, lighter(col, 10)), (-140, -30, 60, col), (140, -30, 62, col)):
        xx = x + (ox + dx * (1 if oy < -100 else 0.4)) * s
        d.ellipse([xx - r * s, base + oy * s - r * s, xx + r * s, base + oy * s + r * s], fill=c)
    d.rectangle([x - 190 * s, base - 30 * s, x + 190 * s, base], fill=darker(col, 15))
    if berries:
        rng = random.Random(3)
        for k in range(9):
            bx, by = x + rng.uniform(-150, 150) * s + dx, base + rng.uniform(-220, -40) * s
            d.ellipse([bx - 9 * s, by - 9 * s, bx + 9 * s, by + 9 * s], fill=(220, 60, 70))

def leaf(d, x, y, r, ang, col):
    pts = [(0, -r), (r * 0.55, -r * 0.2), (0, r), (-r * 0.55, -r * 0.2)]
    d.polygon(rot_pts(pts, x, y, ang, 1.0), fill=col)

LEAF_COLS = [(235, 120, 50), (250, 180, 50), (210, 80, 60), (240, 150, 40), (190, 110, 60)]
def leaf_pile(d, x, base, w, h, seed=1):
    rng = random.Random(seed)
    d.ellipse([x - w / 2, base - h, x + w / 2, base + h * 0.25], fill=(205, 110, 50))
    for k in range(150):
        u = rng.uniform(-1, 1); v = rng.uniform(0, 1)
        yy = base - h * v * math.sqrt(max(0, 1 - u * u)) * 0.95
        leaf(d, x + u * w / 2 * 0.95, yy + 10, rng.uniform(14, 24), rng.uniform(0, 6.3), LEAF_COLS[k % 5])

def ground_leaves(d, n, y0, y1, seed=2):
    rng = random.Random(seed)
    for k in range(n):
        leaf(d, rng.uniform(0, W), rng.uniform(y0, y1), rng.uniform(9, 16), rng.uniform(0, 6.3), LEAF_COLS[k % 5])

def autumn_tree(d, x, base, s=1.0, cols=((235, 140, 50), (250, 190, 60), (215, 95, 55))):
    d.rectangle([x - 18 * s, base - 210 * s, x + 18 * s, base], fill=(130, 85, 55))
    for j, (dx, dy, r) in enumerate(((-60, -230, 80), (50, -240, 85), (0, -310, 95), (-20, -200, 70), (40, -190, 70))):
        c = cols[j % len(cols)]
        d.ellipse([x + (dx - r) * s, base + (dy - r) * s, x + (dx + r) * s, base + (dy + r) * s], fill=c)

def trunk(img, x, base, top, s=1.0):
    d = ImageDraw.Draw(img)
    d.polygon([(x - 62, base), (x - 46, top), (x + 46, top), (x + 62, base)], fill=(140, 92, 58))
    for j in range(6):
        yy = top + (base - top) * (j + 0.5) / 6
        d.arc([x - 30, yy - 18, x + 10, yy + 18], 90, 270, fill=(112, 72, 44), width=5)
    d.ellipse([x - 22, top + 160, x + 22, top + 215], fill=(80, 50, 32))

def canopy(d, x, y):
    for dx, dy, r, c in ((-150, 30, 110, (230, 130, 45)), (110, 20, 120, (245, 180, 55)), (-20, -50, 140, (240, 150, 50)),
                         (-210, 120, 80, (215, 95, 55)), (170, 120, 85, (235, 140, 50)), (30, 110, 100, (250, 190, 60))):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=c)

def branch(d, x0, y, x1):
    d.polygon([(x0, y - 16), (x1, y - 8), (x1, y + 8), (x0, y + 22)], fill=(140, 92, 58))
    leaf(d, x1 + 10, y - 12, 22, 0.8, (240, 150, 40)); leaf(d, x1 + 30, y + 4, 20, 2.2, (235, 120, 50))

LOG = (720, 1100)   # opening centre-left x, ground
def log_body(d, x, base):
    d.rounded_rectangle([x - 200, base - 150, x + 180, base], 30, fill=(150, 98, 60))
    for j in range(4):
        d.line([(x - 150 + j * 10, base - 120 + j * 30), (x + 150, base - 125 + j * 30)], fill=(122, 78, 46), width=5)
    d.ellipse([x + 120, base - 150, x + 230, base], fill=(205, 160, 105))
    for r in (40, 26, 12):
        d.ellipse([x + 175 - r * 0.7, base - 75 - r, x + 175 + r * 0.7, base - 75 + r], outline=(160, 112, 70), width=4)
    d.ellipse([x - 250, base - 150, x - 140, base], fill=(205, 160, 105))
    d.ellipse([x - 238, base - 136, x - 152, base - 14], fill=(55, 36, 26))
    leaf(d, x - 60, base - 150, 24, 0.4, (90, 170, 80)); leaf(d, x - 30, base - 152, 20, 1.6, (110, 185, 90))

def q_marks(img, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(img)
    for j, (dx, dy, sz) in enumerate(((-60, 0, 70), (0, -40, 90), (60, 0, 70))):
        q = pop_in(t, t0 + j * 0.12, 0.3)
        if q <= 0: continue
        outlined(d, (x + dx, y + dy + 8 * math.sin(t * 6 + j)), "?", font(max(8, int(sz * q)), True), YEL, stroke=DEEP, sw=7, anchor="mm")

def track_card(img, t, th, x, y, t0, rev, r=105):
    """round TRACK CARD: big print shape + clue text, flips to the animal's face at the reveal."""
    if t < t0: return
    q = pop_in(t, t0, 0.4)
    flip = prog(t, rev - 0.15, 0.3)
    sx = abs(math.cos(math.pi * flip)) if flip < 1 else 1
    face_side = flip >= 0.5
    rr = r * min(1.1, q)
    card = Image.new("RGBA", (int(rr * 2 + 20), int(rr * 2 + 20)), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    c = card.width / 2
    cd.ellipse([c - rr, c - rr, c + rr, c + rr], fill=(255, 250, 235), outline=TCOL[th], width=9)
    if face_side:
        ic = head_icon(th, int(rr * 1.45))
        card.alpha_composite(ic, (int(c - ic.width / 2), int(c - ic.height / 2)))
    else:
        print_glyph(cd, th, c, c + 4, rr / {"fox": 34, "squirrel": 24, "mouse": 11, "raccoon": 38}[th], 0, PCOL[th])
    if sx < 1: card = card.resize((max(1, int(card.width * sx)), card.height), Image.LANCZOS)
    img.alpha_composite(card, (int(x - card.width / 2), int(y - card.height / 2)))
    d = ImageDraw.Draw(img)
    lab = ANAME[th] + "!" if face_side else CLUE[th]
    f = fit_font(d, lab, 50, 420)
    outlined(d, (x, y + rr + 42), lab, f, TCOL[th] if face_side else WHITE, stroke=DEEP, sw=7, anchor="mm")

def leaves_fly(img, t, t0, x, y, dur=1.2, n=12, seed=4):
    if not (t0 <= t < t0 + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - t0) / dur
    for k in range(n):
        a = rng.uniform(-2.6, -0.5); v = rng.uniform(250, 520)
        px = x + math.cos(a) * v * q; py = y + math.sin(a) * v * q + 500 * q * q
        leaf(d, px, py, 16 * (1 - 0.4 * q), q * 8 + k, LEAF_COLS[k % 5])

def fireflies(img, t, n=12, box=(40, 560, 1040, 1150), seed=8):
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        x = rng.uniform(box[0], box[2]) + 30 * math.sin(t * 0.8 + k); y = rng.uniform(box[1], box[3]) + 20 * math.cos(t * 1.1 + k * 2)
        a = 0.5 + 0.5 * math.sin(t * 3 + k * 1.9)
        if a > 0.25:
            r = 4 + 6 * a
            d.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=(255, 250, 170, 40))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 150))

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def woods_bg(top, bot, grass, mud, seed=1, tree_cols=None, hills=None):
    bg = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(bg)
    hc = hills or (lighter(grass, 25), grass)
    d.ellipse([-400, 760, 700, 1150], fill=hc[0]); d.ellipse([300, 740, 1500, 1150], fill=hc[0])
    rng = random.Random(seed)
    for k in range(6):
        x = 60 + k * 190 + rng.uniform(-30, 30)
        autumn_tree(d, x, 960 + rng.uniform(-10, 20), 0.75 + rng.uniform(-0.1, 0.1), tree_cols or ((235, 140, 50), (250, 190, 60), (215, 95, 55), (120, 180, 90)))
    d.rectangle([0, 950, W, H], fill=grass)
    # muddy trail band (where the prints show)
    d.polygon([(0, 1290), (0, 1180), (500, 1080), (1080, 1040), (1080, 1180), (600, 1230)], fill=mud)
    d.polygon([(0, H), (0, 1270), (600, 1215), (1080, 1170), (1080, H)], fill=darker(grass, 10))
    flowers(d, 10, 1560, 1900, seed + 3)
    return bg

def background(theme):
    if theme == "intro":
        bg = woods_bg((255, 195, 205), (255, 236, 215), (150, 200, 110), (196, 150, 105), 3)
        d = ImageDraw.Draw(bg); cloud(d, 170, 560, 0.5, (255, 245, 250)); cloud(d, 900, 520, 0.42, (255, 245, 250))
        return bg
    if theme == "fox":
        bg = woods_bg((160, 215, 255), (232, 245, 255), (120, 190, 100), (170, 122, 84), 5)
        d = ImageDraw.Draw(bg); cloud(d, 220, 560, 0.5); cloud(d, 880, 620, 0.38)
        sun(d, 940, 470, 38)
        return bg
    if theme == "squirrel":
        bg = woods_bg((255, 210, 140), (255, 240, 205), (175, 175, 95), (180, 130, 85), 7,
                      ((250, 190, 60), (235, 140, 50), (250, 210, 90)))
        d = ImageDraw.Draw(bg); ground_leaves(d, 40, 980, 1900, 5)
        return bg
    if theme == "mouse":
        bg = woods_bg((220, 190, 240), (255, 225, 205), (165, 170, 110), (175, 128, 88), 9,
                      ((215, 95, 55), (235, 140, 50), (200, 120, 160)))
        d = ImageDraw.Draw(bg); ground_leaves(d, 46, 980, 1900, 8)
        # low stone wall behind
        for k in range(12):
            x = k * 95 + (k % 2) * 20
            d.rounded_rectangle([x, 900, x + 88, 958], 18, fill=(185, 180, 190), outline=(150, 145, 160), width=3)
        return bg
    if theme == "raccoon":
        bg = woods_bg((70, 90, 170), (175, 160, 220), (95, 140, 110), (120, 96, 80), 11,
                      ((90, 120, 150), (110, 140, 120), (130, 110, 150)), hills=((90, 120, 130), (80, 110, 120)))
        d = ImageDraw.Draw(bg)
        stars_field(d, 40, (0, 420, W, 760), 3, 3)
        d.ellipse([860, 470, 960, 570], fill=(255, 245, 205)); d.ellipse([890, 460, 985, 555], fill=(70, 90, 170))
        # little stream with ripples
        d.polygon([(0, 1010), (1080, 960), (1080, 1030), (0, 1080)], fill=(110, 160, 220))
        for k in range(9):
            x = 60 + k * 120; y = 1040 - x * 0.046
            d.line([(x, y), (x + 50, y - 2)], fill=(200, 225, 255), width=4)
        return bg
    if theme == "outro":
        bg = vgrad((255, 165, 120), (255, 225, 170)).convert("RGBA")
        d = ImageDraw.Draw(bg)
        sun(d, 880, 650, 56, (255, 235, 140))
        d.ellipse([-300, 860, 700, 1260], fill=(170, 190, 100))
        d.ellipse([400, 830, 1400, 1260], fill=(150, 180, 90))
        d.rectangle([0, 1060, W, H], fill=(150, 185, 95))
        autumn_tree(d, 110, 1100, 0.9); autumn_tree(d, 970, 1080, 0.8)
        ground_leaves(d, 30, 1100, 1900, 12)
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- TRACK BOOK strip (top device)
STX = [205, 385, 565, 745]
SY = 322

def mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

@functools.lru_cache(None)
def _mini_pip(size): return mini_pip(size)

@functools.lru_cache(None)
def slot_print(th, size):
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    print_glyph(d, th, size / 2, size / 2 + 3, size / {"fox": 60, "squirrel": 45, "mouse": 28, "raccoon": 66}[th], 0, PCOL[th])
    return lay

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([100, SY - 74, 980, SY + 74], 36, fill=(92, 140, 80))
    d.rounded_rectangle([112, SY - 62, 968, SY + 62], 28, fill=(120, 170, 100))
    outlined(d, (880, SY - 22), "TRACK", font(30, True), YEL, stroke=DEEP, sw=4, anchor="mm")
    outlined(d, (880, SY + 18), "BOOK", font(30, True), YEL, stroke=DEEP, sw=4, anchor="mm")
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; th = THEMES[k]
        got = all_lit or t >= reveal_t(th)
        hot = (k == cur and not got)
        pul = pulse(t, [reveal_t(th)], 0.45) if not all_lit else 0
        r = 52 * (1 + 0.15 * pul + (0.05 * math.sin(t * 6) if hot else 0))
        d.rounded_rectangle([x - r * 0.9, SY - r, x + r * 0.9, SY + r], 18, fill=(255, 250, 235) if got or hot else (215, 220, 200),
                            outline=YEL if hot else (TCOL[th] if got else (160, 175, 150)), width=7 if hot else 5)
        if got:
            ic = head_icon(th, int(84 * (1 + 0.15 * pul)))
            img.alpha_composite(ic, (int(x - ic.width / 2), int(SY - ic.height / 2)))
            d = ImageDraw.Draw(img)
            d.polygon(star_pts(x + 38, SY + 38, 20, 0.45), fill=GOLD, outline=WHITE)
        else:
            ic = slot_print(th, 70)
            if not hot:
                ic = ic.copy(); ic.putalpha(ic.getchannel("A").point(lambda v: v * 0.45))
            img.alpha_composite(ic, (int(x - 35), int(SY - 35)))
            d = ImageDraw.Draw(img)
            d.text((x + 34, SY - 34), "?", font=font(30, True), fill=(120, 130, 110), anchor="mm")
    if not all_lit and cur is not None:
        px = STX[cur]
        if cur > 0:
            q = smooth(prog(t, verse_t(THEMES[cur]), 0.6))
            px = STX[cur - 1] + (STX[cur] - STX[cur - 1]) * q
        hop = 10 * abs(math.sin(t * math.pi / (2 * E)))
        mp = _mini_pip(48)
        img.alpha_composite(mp, (int(px - 40 - mp.width / 2), int(SY + 30 - mp.height / 2 - hop)))

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(92 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    if t >= reveal_t(th) - 0.1: sub = f"It's a {ANAME[th].lower()}!"
    elif t >= line_t(th, 2) - 0.2: sub = "Who is it? Can you guess?"
    else: sub = "Whose footprints are these?"
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def found_fx(img, t, th):
    dt = done_t(th)
    twinkles(img, t, dt, (200, 560, 1000, 1100), 12, 1.5, 5)

# ---------------------------------------------------------------- lyrics
COLW = {"whose": YEL, "footprints?": (255, 180, 90), "footprints": (255, 180, 90), "guess": YEL, "mud": (200, 140, 90),
        "today": YEL, "four": ORANGE, "soft": PINK, "toes": ORANGE, "far": YEL, "away": YEL, "who": YEL, "footsteps": (255, 180, 90),
        "line": ORANGE, "orange": ORANGE, "fox": ORANGE, "tail": ORANGE, "fine": PINK, "tiny": (220, 170, 120), "prints": (255, 180, 90),
        "hop": (220, 170, 120), "tree": GREEN, "climb": GREEN, "stop": (255, 120, 90), "nuts": (200, 140, 90), "bushy": (220, 170, 120),
        "squirrel's": (220, 170, 120), "sail": ICE, "dot": BUNC, "thin": BUNC, "leaves": ORANGE, "twist": BUNC, "twine": BUNC,
        "whiskers": BUNC, "small": BUNC, "grey": (200, 200, 215), "little": PINK, "mouse": BUNC, "squeak": PINK, "hooray": PINK,
        "hands": ICE, "five": ICE, "long": ICE, "hollow": (200, 140, 90), "log": (200, 140, 90), "goes": YEL, "stripes": ICE,
        "masky": ICE, "eyes": ICE, "raccoon": ICE, "surprise": PINK, "tell": YEL, "walked": (255, 180, 90), "by": YEL,
        "look": YEL, "wave": PINK, "goodbye": PINK, "with": WHITE, "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- generic verse: Pip follows the trail, clue, reveal
PIP_X0, PIP_X1 = 130, 215
def pip_follow(img, t, th, joy_t):
    """Pip tiptoes along the start of the trail and leans to look; question marks; jumps at the reveal."""
    pts = print_times(th)
    q = smooth(prog(t, pts[0], pts[-1] - pts[0]))
    px = PIP_X0 + (PIP_X1 - PIP_X0) * q
    rev = reveal_t(th)
    hp = hop_arc(t, [rev, rev + 4 * E], 0.45, 60)
    walking = pts[0] <= t < pts[-1]
    tip = abs(math.sin(t * 6)) * 10 if walking else 0
    lean = -10 if walking else (-6 if line_t(th, 2) <= t < rev else 0)
    flip = 120 if t >= rev and t < rev + 1.6 else (60 if t < rev else None)
    ret = draw_pip(img, t, px, GROUND, 0.72, bob_amp=8, lean=lean, lift=tip + hp, flip_override=flip, joy=t >= rev)
    q_marks(img, t, px, GROUND - 355, line_t(th, 2), rev - 0.1)
    return px, ret

def verse_common(img, t, th, card_xy=(310, 600)):
    rev = reveal_t(th)
    pts = print_times(th)
    track_card(img, t, th, card_xy[0], card_xy[1], pts[-1] + 0.25, rev)
    if line_t(th, 2) - 0.1 <= t < rev - 0.1:
        sound_bubble(img, t, line_t(th, 2) - 0.1, "WHO IS IT?", 760, 640, TCOL[th], rev - line_t(th, 2), 64)
    burst2(img, t, rev, ANAME[th] + "!", 760, 570, TCOL[th], 1.1, 96, DEEP)
    confetti(img, t, rev, 1.8, 26, THEMES.index(th) + 2, 520)
    found_fx(img, t, th)
    draw_label(img, t, th)

def rise(t, rev, dur=0.45):
    return ease_back(prog(t, rev - 0.1, dur))

# verse 1: fox behind a berry bush
BUSH = (830, 1150)
def comp_clip(img, spr, x, y, clip_y):
    hgt = int(clip_y - y)
    if hgt <= 0: return
    if hgt < spr.height: spr = spr.crop((0, 0, spr.width, hgt))
    comp(img, spr, x, y)

def scene_fox(img, t):
    th = "fox"; rev = reveal_t(th)
    draw_prints(img, t, th, print_times(th))
    r = rise(t, rev)
    clue_t = line_t(th, 2)
    shake = math.sin(t * 30) * window_amt(t, clue_t, clue_t + 0.6, 0.1)
    # clue: the white-tipped tail wags out of the bush's left side
    if clue_t <= t < rev:
        tq = smooth(prog(t, clue_t + 0.3, 0.4))
        spr = anim_spr("fox", 0.8, part="tail").transpose(Image.FLIP_LEFT_RIGHT)
        spr2 = spr.rotate(8 * math.sin(t * 9), resample=Image.BICUBIC, expand=False)
        cxs = BUSH[0] + 40 - 110 * tq
        comp(img, spr2, cxs - spr2.width / 2, 850)
    draw_animal(img, t, th, BUSH[0] - 10, 975 + 285 * (1 - r), 0.8, joy=t >= rev + 0.4, mouth=rev <= t < rev + 0.5, clip_y=BUSH[1])
    d = ImageDraw.Draw(img)
    bush(d, BUSH[0], BUSH[1], 0.95, shake)
    pip_follow(img, t, th, rev)
    verse_common(img, t, th)

# verse 2: squirrel: hop prints up to the tree, then up the trunk; squirrel pops out onto a branch
TREE_X = 840
def scene_squirrel(img, t):
    th = "squirrel"; rev = reveal_t(th)
    d = ImageDraw.Draw(img)
    canopy(d, TREE_X, 600)
    branch(d, TREE_X - 30, 880, TREE_X - 230)
    r = rise(t, rev, 0.5)
    clue_t = line_t(th, 2)
    if clue_t <= t < rev:
        tq = smooth(prog(t, clue_t + 0.3, 0.4))
        spr = anim_spr("squirrel", 0.75, part="tail")
        spr2 = spr.rotate(8 * math.sin(t * 8), resample=Image.BICUBIC, expand=False)
        comp(img, spr2, TREE_X - 40 + 70 * tq - spr2.width / 2, 760 - spr2.height / 2)
    sx = TREE_X - 10 + (TREE_X - 150 - (TREE_X - 10)) * r
    if t >= rev - 0.1:
        draw_animal(img, t, th, sx, 880 - 12, 0.62, joy=t >= rev + 0.4, mouth=t >= rev and t < rev + 0.5, sh=False)
    trunk(img, TREE_X, 1120, 640)
    d = ImageDraw.Draw(img)
    canopy_front = [(TREE_X - 10, 660, 70, (245, 170, 55)), (TREE_X + 70, 690, 60, (235, 140, 50))]
    for x, y, rr, c in canopy_front: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)
    draw_prints(img, t, th, print_times(th))
    if wt1(th, 1, "stop") <= t < rev:
        sound_bubble(img, t, wt1(th, 1, "stop"), "Up the tree!", 600, 760, (190, 120, 60), 0.9, 56)
    pip_follow(img, t, th, rev)
    verse_common(img, t, th)

# verse 3: mouse: dots + tail line into a leaf pile; whiskers twitch out; mouse pops up with leaves flying
PILE = (830, 1150)
def scene_mouse(img, t):
    th = "mouse"; rev = reveal_t(th)
    draw_prints(img, t, th, print_times(th))
    r = rise(t, rev, 0.4)
    clue_t = line_t(th, 2)
    draw_animal(img, t, th, PILE[0], PILE[1] - 140 + 270 * (1 - r), 0.62, joy=t >= rev + 0.4,
                mouth=any(st <= t < st + 0.25 for st in word_times(th, 3, "squeak")) or (rev <= t < rev + 0.4),
                clip_y=PILE[1] + 20)
    d = ImageDraw.Draw(img)
    leaf_pile(d, PILE[0], PILE[1], 330, 190, 6)
    if clue_t <= t < rev:
        tq = smooth(prog(t, clue_t + 0.3, 0.35)); tw = math.sin(t * 25) * 4
        nx, ny = PILE[0] - 150 - 30 * tq, PILE[1] - 70
        for dy in (-14, 0, 14):
            d.line([(nx + 10, ny), (nx - 55, ny + dy * 1.4 + tw)], fill=(90, 80, 100), width=4)
            d.line([(nx + 10, ny), (nx + 70, ny + dy * 1.4 - tw)], fill=(90, 80, 100), width=4)
        d.ellipse([nx - 13, ny - 11, nx + 13, ny + 11], fill=(240, 110, 140))
        leaf_pile_bits = random.Random(int(t * 4))
        for k in range(3): leaf(d, nx + 20 + k * 18, ny - 6 + k * 6, 20, leaf_pile_bits.uniform(0, 6), LEAF_COLS[k])
    leaves_fly(img, t, rev - 0.1, PILE[0], PILE[1] - 160, 1.2, 14, 6)
    for k, st in enumerate(word_times(th, 3, "squeak")):
        sound_bubble(img, t, st, "SQUEAK!", 640 + k * 160, 760 - k * 70, BUNC, 0.6, 56)
    pip_follow(img, t, th, rev)
    verse_common(img, t, th)

# verse 4: raccoon: hand-like prints to a hollow log; striped tail out of the far end; raccoon pops up on top
def scene_raccoon(img, t):
    th = "raccoon"; rev = reveal_t(th)
    fireflies(img, t)
    lx, lb = LOG
    draw_prints(img, t, th, print_times(th))
    clue_t = line_t(th, 2)
    r = rise(t, rev, 0.45)
    if clue_t <= t < rev:
        tq = smooth(prog(t, clue_t + 0.3, 0.4))
        spr = anim_spr("raccoon", 0.7, part="tail")
        spr2 = spr.rotate(6 * math.sin(t * 8), resample=Image.BICUBIC, expand=False)
        comp_clip(img, spr2, lx + 40 - spr2.width / 2, lb - 150 + 60 - 240 * tq - 59, lb)
    draw_animal(img, t, th, lx - 10, lb - 130 + 250 * (1 - r), 0.66, joy=t >= rev + 0.4, mouth=rev <= t < rev + 0.5, clip_y=lb)
    d = ImageDraw.Draw(img)
    log_body(d, lx, lb)
    # two shining eyes in the dark log opening during the question
    if clue_t + 0.6 <= t < rev:
        bl = (t % 1.6) < 0.12
        for k in (-1, 1):
            ex, ey = lx - 195 + k * 14, lb - 85
            if bl: d.line([(ex - 6, ey), (ex + 6, ey)], fill=(255, 240, 150), width=3)
            else: d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 240, 150))
    pip_follow(img, t, th, rev)
    verse_common(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 140), "WHOSE", fit_font(d, "WHOSE", int(140 * sc), 1000), (255, 180, 90), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 268), "FOOTPRINTS?", fit_font(d, "FOOTPRINTS?", int(130 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 385), "Guess with PIP!", fit_font(d, "Guess with PIP!", int(76 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    for k, st in enumerate(TITLE_T[:4]):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 530
        r = 56 * min(1.15, p)
        d.rounded_rectangle([x - r * 0.9, y - r, x + r * 0.9, y + r], 18, fill=(255, 250, 235), outline=TCOL[THEMES[k]], width=7)
        ic = slot_print(THEMES[k], max(4, int(80 * min(1.15, p))))
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
        d.text((x + 36, y - 36), "?", font=font(30, True), fill=(120, 130, 110), anchor="mm")
    # a mixed trail of prints marches across the mud behind Pip
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(12):
        st = 0.15 + j * 0.2
        if t < st: continue
        kind = THEMES[(j // 3) % 4]
        x = 80 + j * 82; y = 1170 - j * 9 + (8 if j % 2 else -8)
        q = ease_back(prog(t, st, 0.2))
        print_glyph(ld, kind, x, y, 1.5 * max(0.05, q) * (1.3 if kind == "mouse" else 1), math.pi / 2, PCOL[kind] + (255,))
    img.alpha_composite(lay)
    jump = 70 * pulse(t, [TITLE_T[4]], 0.5)
    draw_pip(img, t, 540, 1225, 0.85, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[4], lift=jump)
    q_marks(img, t, 540, 790, TITLE_T[2], TITLE_T[4] + 0.6)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    hb = 34 * pulse(t, [oh["foot"], oh["guess"], oh["wave"]], 0.45)
    # prints trail across the front on "footprints tell us who walked by"
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(12):
        st = oh["foot"] + j * 0.18
        if t < st or st > 1e8: continue
        kind = THEMES[j % 4]
        x = 70 + j * 85; y = 1215 + (10 if j % 2 else -10)
        print_glyph(ld, kind, x, y, 1.4 * max(0.05, ease_back(prog(t, st, 0.2))) * (1.3 if kind == "mouse" else 1), math.pi / 2, PCOL[kind] + (255,))
    img.alpha_composite(lay)
    xs = [130, 320, 760, 950]
    for k, th in enumerate(THEMES):
        st = 18 * BAR + k * 0.25
        q = rise(t, st + 0.1, 0.45)
        if q <= 0: continue
        sc = {"fox": 0.5, "squirrel": 0.48, "mouse": 0.48, "raccoon": 0.5}[th]
        draw_animal(img, t, th, xs[k], 1120 + 30 * (1 - q) - hb * (0.5 + 0.5 * (k % 2)), sc * min(1, q + 0.2), joy=t >= oh["guess"],
                    mouth=oh["bye"] <= t < oh["bye"] + 0.5)
    draw_bunny(img, t, 790, 1225, 0.52, "up" if t >= oh["wave"] else "down", hb * 0.6)
    draw_chick(img, t, 300, 1225, 0.5, t >= oh["wave"], hb * 0.6)
    wave = t >= oh["wave"]
    draw_pip(img, t, 540, 1225, 0.78, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 120) if wave else 60,
             joy=t >= oh["foot"], lift=hb)
    confetti(img, t, oh["guess"], 2.4, 36, 7, 520)
    hearts_up(img, t, oh["bye"], 540, 860, 1.4, 6, 9)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE FOUND THEM ALL!", fit_font(d, "WE FOUND THEM ALL!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"fox": scene_fox, "squirrel": scene_squirrel, "mouse": scene_mouse, "raccoon": scene_raccoon}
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
