"""Sing with Pip #91 — "What's Inside? Guess with Pip!" — original GUESS-THE-FRUIT song.
A clue from the outside, a silly guess, then POP: the fruit opens and the whole screen turns the colour of the inside.
Watermelon, kiwi, coconut, dragon fruit. Original rhyme + tune (75 BPM, F then G major, "fruit-stand soul stomp"). Pip is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 75
E = 60 / BPM / 2
BAR = 8 * E
TOTAL_BARS = 22
DUR = TOTAL_BARS * BAR
SR = 44100
_FD = "/usr/share/fonts/truetype/google-fonts/"
FONT = _FD + "Poppins-Bold.ttf" if os.path.exists(_FD + "Poppins-Bold.ttf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_X = _FD + "Poppins-ExtraBold.ttf" if os.path.exists(_FD + "Poppins-ExtraBold.ttf") else "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
NAVY, ORANGE, DEEP, YEL, GOLD = (30, 42, 66), (255, 150, 30), (30, 40, 110), (255, 215, 40), (255, 190, 30)
PINK, PIPC, BUNC, RED, BLUE = (255, 120, 170), (90, 165, 255), (185, 130, 245), (232, 52, 60), (70, 140, 240)
GREEN, INK, WHITE, AQUA, LAV, LEAF = (40, 165, 85), (55, 35, 60), (255, 255, 255), (110, 225, 235), (175, 150, 255), (90, 200, 90)
THEMES = ["melon", "kiwi", "coco", "dragon"]
KEY = [0, 0, 2, 2]                       # semitones above F per verse (outro stays in G)
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
OPEN = ["F5", "F5", "D6", "A#5", "G5", "C6", "E6"]                      # the "Open up!" call is the same every time
MEL_A = [["F5", "A5", "C6", "A5", "D5", "F5", "A5"], ["G5", "A#5", "D6", "A#5", "C6", "A#5", "G5"], OPEN, ["C6", "A5", "F5", "A5", "C6", "A5", "F5"]]
MEL_B = [["A5", "A5", "F5", "D5", "D5", "F5", "A#5"], ["A#5", "G5", "A#5", "D6", "E6", "C6", "A#5"], OPEN, ["A5", "F5", "A5", "C6", "E5", "G5", "C6"]]
MO = [["D6", "A#5", "F5", "A#5", "A5", "C6", "F5"], ["G5", "A#5", "D6", "A#5", "C6", "E6", "C6"]]
VERSES = [
    ("melon", ["Stri-py green and round and big!", "Ap-ple, mel-on, or a fig?", "O-pen up! It's red in-side!", "Wa-ter-mel-on! Slip and slide!"]),
    ("kiwi", ["Lit-tle, brown and fuz-zy too!", "Can you guess? It tick-les you!", "O-pen up! It's green in-side!", "Ki-wi, where the black seeds hide!"]),
    ("coco", ["Hard and hair-y! Knock, knock, knock!", "Is it just a fun-ny rock?", "O-pen up! It's white in-side!", "Co-co-nut, a boat to ride!"]),
    ("dragon", ["Pink and spik-y, what a sight!", "Is it drag-on? Does it bite?", "O-pen up! Spot-ty in-side!", "Drag-on fruit! Mouths o-pen wide!"]),
]
OUTRO = ["Fruits have seeds and fruits are sweet!", "Which one would you like to eat?"]
TITLE_WORDS = ["What's", "Inside?", "Guess", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL_B if vi % 2 else MEL_A)): add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], MO[0], "outro", 0)
add_line(19, OUTRO[1], MO[1], "outro", 1, 2)

def retime_default():
    for i, L in enumerate(LINES):
        L["t"] = L["bar"] * BAR; L["end"] = (L["bar"] + L["span"]) * BAR
        L["syl"] = [L["t"] + k * E * L["span"] for k in range(7)]
        wt, we, k = [], [], 0
        for w, n in L["words"]: wt.append(L["syl"][k]); k += n; we.append(L["t"] + k * E * L["span"] - .05)
        L["wt"], L["we"] = wt, we
retime_default()

SCENES = [("intro", 0, 2), ("melon", 2, 6), ("kiwi", 6, 10), ("coco", 10, 14), ("dragon", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 2.4, 2.7, 2.9]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
A_, B_, C_, D_ = THEMES
def pop_t(th): return wi(th, 2, 1)                              # the fruit pops open on "up!"

def sfx_events():
    w = wi
    ev = [(.02, ("shake", 0)), (.45, ("shake", 0)), (TITLE_T[0] - .1, ("pop", 0)), (TITLE_T[-1], ("tada", 0))]
    for j, th in enumerate(THEMES): ev += [(w(th, 2, 0) - .05, ("rise", 0)), (w(th, 2, 0), ("shake", 0)), (pop_t(th), ("pop", 0)), (w(th, 2, len(line_of(th, 2)["words"]) - 2), ("tada", j))]
    ev += [(w(A_, 0, 0) - .1, ("roll", 0)), (w(A_, 0, 3), ("boing", 0)), (w(A_, 0, 5), ("thud", 0))] + [(w(A_, 1, i), ("plink", j)) for j, i in enumerate((0, 1, 4))] + [(w(A_, 3, 1), ("fall", 0)), (w(A_, 3, 3), ("squish", 0))]
    ev += [(w(B_, 0, 0), ("plink", 3)), (w(B_, 0, 1), ("thud", 0)), (w(B_, 0, 3), ("rise", 3))] + [(w(B_, 1, 4) + .13 * j, ("giggle", j)) for j in range(9)] + [(w(B_, 3, 3) + .12 * j, ("plink", j)) for j in range(4)] + [(w(B_, 3, 5), ("fall", 0))]
    ev += [(w(C_, 0, 0) - .05, ("fall", 0)), (w(C_, 0, 0) + .2, ("thud", 0))] + [(w(C_, 0, i), ("knock", 0)) for i in (3, 4, 5)] + [(w(C_, 1, 4), ("boing", 0)), (w(C_, 1, 5), ("boing", 1)), (w(C_, 3, 0), ("squish", 0)), (w(C_, 3, 2), ("wave", 0)), (w(C_, 3, 4), ("wave", 0))]
    ev += [(w(D_, 0, 0), ("plink", 2)), (w(D_, 0, 2), ("boing", 0)), (w(D_, 0, 5), ("tada", 0)), (w(D_, 1, 2), ("roar", 0)), (w(D_, 1, 5), ("chomp", 0))] + [(w(D_, 3, 2) + .22 * j, ("chomp", j)) for j in range(5)]
    ev += [(w("outro", 0, i), ("plink", i)) for i in (0, 2, 4, 6)] + [(w("outro", 1, i), ("plink", i)) for i in (0, 1, 3, 4)] + [(w("outro", 1, 6), ("chomp", 0)), (END_T, ("tada", 0)), (DUR - .6, ("thud", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); B4 = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env(t, d, a=.004, r=.05): return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def noise(d, lo, hi, seed=0):
        m = int(d * SR); X = np.fft.rfft(np.random.default_rng(seed).standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR)
        X *= np.exp(-np.maximum(0, lo - f) / (lo * 0.2)) * np.exp(-np.maximum(0, f - hi) / (hi * 0.2))
        y = np.fft.irfft(X, m); return y / (np.abs(y).max() + 1e-9)
    @functools.lru_cache(None)
    def bass(m, d=.3): t = T(d); f = midi_f(m); return np.tanh(1.5 * sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + 3 * h)) / h for h in (1, 2, 3, 4))) * env(t, d, .005, .05)
    @functools.lru_cache(None)
    def piano(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (5 + 3 * h)) / h ** 1.2 for h in range(1, 8)) * env(t, d, .002, .05)
    @functools.lru_cache(None)
    def sax(m, d=.3, br=1.0):                                 # baritone / tenor section: buzzy harmonics that open up, small scoop
        t = T(d); f = midi_f(m) * (1 - .05 * np.exp(-t * 38)); ph = 2 * np.pi * np.cumsum(f) / SR; op = np.minimum(1, t / .05) * br
        return np.tanh(1.2 * sum(np.sin(h * ph) * (op ** (h - 1)) / h ** 1.05 for h in range(1, 9))) * (1 + .06 * np.sin(2 * np.pi * 27 * t)) * env(t, d, .014, .06)
    @functools.lru_cache(None)
    def organ(m, d=.34): t = T(d); f = midi_f(m); return sum(a * np.sin(2 * np.pi * f * h * t + .25 * np.sin(2 * np.pi * 6.6 * t)) for h, a in ((.5, .5), (1, 1), (1.5, .35), (2, .5), (4, .25))) * env(t, d, .006, .05)
    @functools.lru_cache(None)
    def glock(m, d=.6): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * np.exp(-t * 7) * env(t, d, .002)
    @functools.lru_cache(None)
    def kazoo(m, d=.34): t = T(d); f = midi_f(m); p = 2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 5.5 * t); return np.tanh(3 * np.sin(p) + .8 * np.sin(3 * p)) * env(t, d, .02, .06)
    @functools.lru_cache(None)
    def kick(): t = T(.24); return np.sin(2 * np.pi * np.cumsum(46 + 95 * np.exp(-t * 40)) / SR) * np.exp(-t * 13)
    @functools.lru_cache(None)
    def snare(): t = T(.18); return (.55 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) + noise(.18, 1200, 7000, 2) * np.exp(-t * 22))
    @functools.lru_cache(None)
    def clap(): t = T(.16); return noise(.16, 900, 4200, 8) * sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) * 45), 0) for o in (0, .012, .024))
    @functools.lru_cache(None)
    def tamb(a=0): t = T(.1); return noise(.1, 6000, 12500, 31 + a) * np.exp(-t * 34)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"F": ((60, 65, 69), 41), "Dm": ((62, 65, 69), 38), "Gm": ((58, 62, 67), 43), "C": ((58, 64, 67), 36), "Bb": ((58, 62, 65), 34)}
    VA = [["F", "Dm"], ["Gm", "C"], ["Bb", "C"], ["F", "F"]]; VB = [["Dm", "Bb"], ["Gm", "C"], ["Bb", "C"], ["F", "C"]]
    bars = [["F", "Bb"], ["Gm", "C"]] + VA + VB + VA + VB + [["Bb", "F"], ["Gm", "Gm"], ["C", "C"], ["F"]]
    e8 = B4 / 2; s16 = B4 / 4
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else -1; ln = (b - 2) % 4 if vi >= 0 else -1; k_ = KEY[vi] if vi >= 0 else (2 if b >= 18 else 0); half = BAR / 2
        if b == 21: [add(piano(m + k_, 1.6), t0, .12) for m in (53, 60, 65, 69, 77)]; [add(sax(m + k_, .5), t0, .06) for m in (53, 65, 69)]; add(kick(), t0, .5); [add(glock(m + k_), t0 + .4 + .12 * j, .1) for j, m in enumerate((77, 81, 84, 89, 84, 93))]; continue
        thin = ln == 1                                           # the guessing line: band drops to bass, snaps and tiptoe piano
        for x in ((0, 1, 2, 3) if not thin else (0, 2)): add(kick(), t0 + x * B4, .42)
        for x in (1, 3): add(clap(), t0 + x * B4, .16); thin or add(snare(), t0 + x * B4, .13)
        if ln == 2: [add(snare(), t0 + BAR - (4 - j) * s16, .06 + .03 * j) for j in range(4)]
        thin or [add(tamb(q % 2), t0 + q * e8, (.05, .085)[q % 2]) for q in range(8)]
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; cv = [m + k_ for m in cv]; r += k_; h0 = t0 + ci * half
            for x, d_, g in ((0, 0, .3), (1.5, 0, .2), (2, 7, .24), (3, 9 if ch in ("F", "Bb", "C") else 10, .22), (3.5, 7, .16)): add(bass(r + d_), h0 + x * e8, g)
            if thin: [add(piano(cv[j % 3] + 12, .12), h0 + j * e8, .08) for j in range(4)]
            else: [[add(piano(m, .2), h0 + q * e8, (.05, .035)[q % 2]) for m in cv] for q in range(4)]
            if vi in (0, 2, -1) and not thin: [add(sax(r + 12 + d_, l_), h0 + x * e8, .05) for x, d_, l_ in ((1, 0, .12), (1.5, 0, .12), (2.5, 3 if ch in ("Dm", "Gm") else 4, .16), (3, 7, .24))]
            if vi in (1, 3) and not thin: [add(organ(m, half * .9), h0, .022) for m in cv]
    for L in LINES:
        v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 0; k_ = KEY[v] if L["theme"] in THEMES else 2
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; fn = (glock, organ, kazoo, glock)[v]; g = (1.0, .45, .35, 1.0)[v]; add(fn(N[m] + k_), x, g * (.26 if with_lead else .075))
    for k, (x, m) in enumerate(((0, 53), (.5, 53), (1.5, 56), (2, 57), (3, 60), (4, 62), (4.5, 60), (5.5, 57), (6, 53))): add(sax(m, .2), x * e8 + .02, .17); add(sax(m + 12, .2), x * e8 + .02, .07)   # intro hook: stompy sax riff
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(glock(m + 12), st + j * .05, .09) for j, m in enumerate((65, 69, 72, 77))]
        elif kind == "pop":
            t = T(.14); add(np.sin(2 * np.pi * np.cumsum(260 + 900 * (t / .14) ** 2) / SR) * np.exp(-t * 14) * env(t, .14), st, .34); add(noise(.35, 700, 6000, 77) * np.exp(-T(.35) * 13), st + .05, .2); [add(glock(m), st + .07 + .04 * j, .06) for j, m in enumerate((84, 89, 93))]
        elif kind == "shake": [add(noise(.05, 2500, 8000, 60 + j) * np.sin(np.pi * T(.05) / .05), st + .07 * j, .1) for j in range(5)]
        elif kind == "rise": add(slide(.5, 260 * 2 ** (a / 12), 720 * 2 ** (a / 12)), st, .05)
        elif kind == "fall": add(slide(.7, 950, 230), st, .05)
        elif kind == "roll": t = T(1.3); add(noise(1.3, 60, 260, 12) * (.6 + .4 * np.sin(2 * np.pi * 6 * t)) * np.sin(np.pi * t / 1.3), st, .22)
        elif kind == "thud": t = T(.25); add(np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 13), st, .38)
        elif kind == "knock":
            t = T(.12); [add((np.sin(2 * np.pi * 420 * t) + .7 * np.sin(2 * np.pi * 710 * t)) * np.exp(-t * 48), st + o, .3) for o in (0, .11)]
        elif kind == "plink": add(glock(77 + (0, 4, 7, 12, 16, 19, 12)[a % 7]), st, .13)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "giggle": add(slide(.09, 700 + 90 * (a % 3), 980 + 90 * (a % 3)), st, .045)
        elif kind == "squish": t = T(.4); add(noise(.4, 300, 2600, 44) * np.sin(np.pi * t / .4) * (.6 + .4 * np.sin(2 * np.pi * 16 * t)), st, .13)
        elif kind == "wave": t = T(.9); add(noise(.9, 400, 2400, 50) * np.sin(np.pi * t / .9) ** 2, st, .08)
        elif kind == "roar": t = T(.5); add(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(150 + 50 * np.sin(np.pi * t / .5)) / SR)) * np.sin(np.pi * t / .5) * (.7 + .3 * np.sin(2 * np.pi * 24 * t)), st, .07)
        elif kind == "chomp": t = T(.1); [add(noise(.1, 500, 3000, 90 + a) * np.exp(-t * 40), st + o, .2) for o in (0, .1)]
    return out
def make_audio(path):
    n = int((DUR + 1.5) * SR); out = make_music(n, True); out /= np.abs(out).max() * 1.12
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
        if len(_SC) > 120: _SC.clear()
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


def badge(img, t, st, x, y, num, col):
    p = pop_in(t, st, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img)
    r = 34 * min(1.2, p)
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    outlined(d, (x, y + 2), str(num), font(max(8, int(46 * min(1.2, p))), True), WHITE, stroke=DEEP, sw=5, anchor="mm")

# ---------------------------------------------------------------- Pip with expression / pose overlays (base sprite = video #1)
@functools.lru_cache(maxsize=24)
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0, pose=None, expr=None, face=None):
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
            if face and face_eye(d, s, side, ex, face): continue
            if expr == "calm":
                d.arc([(ex - 20) * s, 116 * s, (ex + 20) * s, 146 * s], 20, 160, fill=NAVY, width=7 * s)
            elif blink or joy:
                d.arc([(ex - 20) * s, 120 * s, (ex + 20) * s, 150 * s], 200, 340, fill=NAVY, width=(7 if joy else 6) * s)
            else:
                ell(d, s, (ex - 22, 105, ex + 22, 155), fill=NAVY)
                ell(d, s, (ex - 4, 112, ex + 12, 128), fill="white")
                ell(d, s, (ex - 12, 136, ex - 4, 144), fill="white")
        if expr in ("sad", "worry"):          # inner brows up
            for side in (-1, 1): line(d, s, [(cx + side * 66, 104), (cx + side * 20, 86)], NAVY, 9)
        if expr == "cross":
            line(d, s, [(cx - 70, 90), (cx - 16, 104)], NAVY, 10)
            line(d, s, [(cx + 16, 104), (cx + 70, 90)], NAVY, 10)
            ell(d, s, (cx - 88, 156, cx - 44, 184), fill=(255, 95, 95))
            ell(d, s, (cx + 44, 156, cx + 88, 184), fill=(255, 95, 95))
        else:
            ell(d, s, (cx - 82, 160, cx - 50, 180), fill=(255, 160, 180))
            ell(d, s, (cx + 50, 160, cx + 82, 180), fill=(255, 160, 180))
        if face and face_mouth(d, s, cx, face, mouth): pass
        elif mouth:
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

@functools.lru_cache(maxsize=256)
def _glow_spr(r, col, a):
    r = max(4, r); n = 2 * r
    yy, xx = np.mgrid[0:n, 0:n]
    dd = np.sqrt((xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2) / r
    al = (np.clip(1 - dd, 0, 1) ** 1.8 * a).astype(np.uint8)
    arr = np.zeros((n, n, 4), np.uint8); arr[..., 0], arr[..., 1], arr[..., 2] = col; arr[..., 3] = al
    return Image.fromarray(arr, "RGBA")

def glows(img, items):
    """items: list of (x, y, r, col, a) -> soft radial glows."""
    for x, y, r, col, a in items:
        if a <= 2: continue
        spr = _glow_spr(int(r), tuple(int(c) for c in col[:3]), int(min(255, a * 1.4)))
        comp(img, spr, x - spr.width / 2, y - spr.height / 2)

class Lay:
    SS = 2
    def __init__(s, box=(0, 0, W, H)): s.b = box; s.im = Image.new("RGBA", ((box[2] - box[0]) * 2, (box[3] - box[1]) * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, x, y): return (x - s.b[0]) * 2, (y - s.b[1]) * 2
    def poly(s, pts, c): s.d.polygon([s.p(*q) for q in pts], fill=c)
    def ell(s, x, y, rx, ry, c): s.d.ellipse([*s.p(x - rx, y - ry), *s.p(x + rx, y + ry)], fill=c)
    def line(s, pts, w, c):
        s.d.line([s.p(*q) for q in pts], fill=c, width=int(w * 2), joint="curve")
        for x, y in (pts[0], pts[-1]): s.ell(x, y, w / 2, w / 2, c)
    def arc(s, x, y, r, a0, a1, w, c): s.line([(x + r * math.cos(math.radians(a0 + (a1 - a0) * j / 16)), y + r * math.sin(math.radians(a0 + (a1 - a0) * j / 16))) for j in range(17)], w, c)
    def rr(s, x0, y0, x1, y1, r, c): s.d.rounded_rectangle([*s.p(x0, y0), *s.p(x1, y1)], r * 2, fill=c)
    def flush(s, img): comp(img, s.im.resize((s.im.width // 2, s.im.height // 2), Image.BOX), s.b[0], s.b[1])

def rng01(t, a, b): return _sm((t - a) / max(.01, b - a))
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def qz(q, n=12): return round(max(0, min(1, q)) * n) / n
def eb(t, a, d=.3): return ease_back(min(1, max(0, (t - a) / d)))
STEM, STEM_D, LF, LF_L = (70, 165, 80), (45, 130, 65), (96, 196, 92), (150, 226, 130)
def leaf(l, x, y, a, n, w=.42, c=LF, cl=LF_L):                    # leaf from (x, y), angle a (deg, 0 = right, up is negative), length n
    if n < 3: return
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); f = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); sh = [(u / 16, math.sin(math.pi * (u / 16) ** .72)) for u in range(17)]
    l.poly([f(n * u, n * w * s / 1.0) for u, s in sh] + [f(n * u, -n * w * s) for u, s in sh[::-1]], darker(c, 34)); l.poly([f(n * (.03 + .93 * u), n * w * .87 * s) for u, s in sh] + [f(n * (.03 + .93 * u), -n * w * .87 * s) for u, s in sh[::-1]], c)
    l.line([f(n * .08, 0), f(n * .86, 0)], max(3, n * .035), cl); [l.line([f(n * u, 0), f(n * (u + .13), s * n * w * .5)], max(2, n * .024), cl) for u in (.28, .48) for s in (-1, 1)]
def flower(l, x, y, r, c=(250, 130, 190), rot=0):
    if r < 3: return
    [l.ell(x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), r * .5, r * .5, darker(c, 30)) for a in (rot + j * math.tau / 5 for j in range(5))]; [l.ell(x + r * .60 * math.cos(a), y + r * .60 * math.sin(a), r * .43, r * .43, c) for a in (rot + j * math.tau / 5 for j in range(5))]; l.ell(x, y, r * .36, r * .36, YEL)
def headline(img, s, sub, col, q=1):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(118 * (.6 + .4 * max(0, q))), 960); outlined(d, (540, 86), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 184), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
def big_word(d, xy, s, size, col): f = fit_font(d, s, max(12, size), 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
def bun(img, t, x, g, s=.92, arms="down", hop=0): draw_bunny(img, t, x, g, s, arms, hop, eyes_closed=((t + .9) % 3.9) < .12)
def chk(img, t, x, g, s=1.2, wing=False, hop=0): draw_chick(img, t, x, g, s, wing, hop, eyes_closed=((t + 2.1) % 3.3) < .12)
def pip(img, t, x, g, s=.9, **kw): return pip_std(img, t, x, g, s, **kw)
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def mix(t, a, d=.3): return rng01(t, a, a + d)

def quad(p0, p1, p2, p3, n=24): return bez(p0, p1, p2, p3, n)
def eye(l, x, y, r, joy=False):
    if joy: l.arc(x, y + r * .5, r * .95, 200, 340, r * .42, INK)
    else: l.ell(x, y, r, r * 1.12, INK); l.ell(x - r * .28, y - r * .38, r * .36, r * .4, WHITE)


# ---------------------------------------------------------------- the fruits (original drawings): 700 x 700, centre (350, 350)
def _out(l, k): return l.im.resize((int(700 * k), int(700 * k)), Image.LANCZOS)
def meridian(lon, rx, ry, n=30, x=350, y=350):
    return [(x + rx * math.sin(lon) * math.cos(a), y + ry * math.sin(a)) for a in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))]
def seed(l, x, y, a, n, c=(40, 28, 36), hl=True):              # teardrop seed pointing along a
    ca, sa = math.cos(a), math.sin(a); f = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    l.poly([f(-n, 0), f(-n * .2, -n * .42), f(n * .45, -n * .5), f(n * .9, -n * .25), f(n, 0), f(n * .9, n * .25), f(n * .45, n * .5), f(-n * .2, n * .42)], c); hl and l.ell(*f(n * .4, -n * .15), n * .16, n * .12, (150, 140, 160))
@functools.lru_cache(maxsize=12)
def whole(kind, k=1.0):
    l = Lay((0, 0, 700, 700)); rng = random.Random(4); X = Y = 350
    if kind == "melon":
        l.line([(X, 84), (X + 16, 50), (X + 48, 36)], 20, (120, 150, 60)); l.ell(X, Y, 300, 276, (24, 100, 52)); l.ell(X, Y, 290, 266, (142, 214, 92))
        for j in range(-3, 4):
            m = meridian(j * .47 + .02, 288, 264, 26); wd = 25 * math.cos(j * .47) + 6; z = [wd * abs(math.sin(math.pi * i / 26)) ** .5 * (1.25 if i % 2 else .7) for i in range(27)]
            l.poly([(x - a, y) for (x, y), a in zip(m, z)] + [(x + a, y) for (x, y), a in list(zip(m, z))[::-1]], (32, 128, 62))
        l.line([(x - 40, y) for x, y in meridian(-.72, 262, 236, 20)[3:9]], 24, (214, 246, 176))
    elif kind == "kiwi":
        for j in range(170): a = j * math.tau / 170 + rng.uniform(-.02, .02); r1 = rng.uniform(16, 30); l.line([(X + 268 * math.cos(a), Y + 236 * math.sin(a)), (X + (268 + r1) * math.cos(a + .05), Y + (236 + r1) * math.sin(a + .05))], 5, (120, 82, 42))
        l.ell(X, Y, 276, 244, (120, 82, 42)); l.ell(X, Y, 266, 234, (164, 118, 66)); l.ell(X - 50, Y - 62, 180, 130, (184, 138, 82))
        for _ in range(230):
            a, r = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1)); x, y = X + 246 * r * math.cos(a), Y + 214 * r * math.sin(a); l.line([(x, y), (x + rng.uniform(4, 13), y + rng.uniform(9, 20))], 4, rng.choice(((126, 86, 44), (206, 164, 106), (140, 98, 52))))
        l.ell(X + 262, Y, 17, 26, (92, 62, 34))
    elif kind == "coco":
        for j in range(90): a = j * math.tau / 90 + rng.uniform(-.03, .03); L = rng.uniform(6, 30); l.line([(X + 270 * math.cos(a), Y + 262 * math.sin(a)), (X + (276 + L) * math.cos(a + .1), Y + (268 + L) * math.sin(a + .1))], 6, (96, 60, 36))
        l.ell(X, Y, 284, 276, (86, 52, 32)); l.ell(X, Y, 274, 266, (142, 92, 54)); l.ell(X - 40, Y - 60, 190, 160, (160, 108, 66))
        for j in range(64):
            lon = rng.uniform(-1.35, 1.35); m = meridian(lon, 266, 258, 30); i0 = rng.randint(1, 20); l.line([(x + 3 * math.sin(i), y) for i, (x, y) in enumerate(m[i0:i0 + rng.randint(4, 9)])], rng.choice((4, 5, 7)), rng.choice(((104, 64, 38), (196, 146, 96), (120, 76, 44))))
        for x, y in ((X - 62, Y - 60), (X + 62, Y - 60), (X, Y + 34)): l.ell(x, y, 34, 36, (86, 52, 32)); l.ell(x, y + 3, 26, 28, (52, 32, 24))
    elif kind == "dragon":
        PK, PD, GT = (244, 62, 134), (196, 32, 104), (134, 206, 84)
        def scale_(x, y, a, n):
            ca, sa = math.cos(a), math.sin(a); f = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
            for g, c, cu in ((1.0, PD, 0), (.9, PK, 0), (.9, GT, .55)):
                w = n * .34 * g; b = [(-.3, 1), (.2, 1), (.6, .6), (1, 0)] if not cu else [(.56, .66), (.75, .42), (1, 0)]; l.poly([f(n * u * g, w * v) for u, v in b] + [f(n * u * g, -w * v) for u, v in b[::-1]], c)
        for j in range(9): a = -math.pi / 2 + (j - 4) * .2; scale_(X + 130 * math.sin((j - 4) * .3), 150, a, 128 - 7 * abs(j - 4))
        for j in range(14): a = j * math.tau / 14 + .2; scale_(X + 225 * math.cos(a), Y + 20 + 235 * math.sin(a), a * .6 + (-math.pi / 2) * .4 if a < math.pi / 2 else a - .25 * math.sin(a), 100)
        l.ell(X, Y + 20, 254, 256, PD); l.ell(X, Y + 20, 244, 246, PK); l.ell(X - 50, Y - 50, 140, 120, (255, 104, 164))
        for r, (yy, n_) in enumerate(((165, 3), (258, 4), (352, 5), (446, 4), (530, 3))):
            for j in range(n_): dx = (j - (n_ - 1) / 2) * 104; scale_(X + dx, yy + 46, -math.pi / 2 + dx / 330, 92)
    elif kind == "apple":
        l.line([(X, 150), (X + 12, 90), (X + 40, 56)], 24, (120, 78, 44)); leaf(l, X + 24, 104, -20, 150)
        for g, c in ((10, (170, 26, 40)), (0, RED)): [l.ell(X + s * 100, Y + 20, 172 + g, 220 + g, c) for s in (-1, 1)]; l.ell(X, Y + 70, 190 + g, 190 + g, c)
        l.ell(X - 160, Y - 60, 34, 66, (255, 150, 150)); l.ell(X, 172, 70, 22, (150, 24, 40))
    elif kind == "fig":
        for g, c in ((10, (62, 30, 84)), (0, (118, 66, 146))): l.ell(X, Y + 80, 200 + g, 200 + g, c); l.poly(quad((X - 190 - g, Y + 30), (X - 130, Y - 90), (X - 40, Y - 120), (X - 30 - g, 80 - g)) + quad((X + 30 + g, 80 - g), (X + 40, Y - 120), (X + 130, Y - 90), (X + 190 + g, Y + 30)), c)
        [l.line(quad((X + 8 * j, 130), (X + 26 * j, 230), (X + 66 * j, 320), (X + 56 * j, 560), 16), 7, (158, 104, 184)) for j in (-2, -1, 0, 1, 2)]; l.rr(X - 26, 50, X + 26, 104, 12, (120, 160, 76))
    elif kind == "rock":
        for g, c in ((0, (104, 108, 130)), (12, (156, 162, 184))): l.poly([(70 + g, 560 - g), (96 + g, 360), (210, 170 + g), (400, 120 + g), (560 - g, 230), (640 - g, 430), (610 - g, 580 - g), (340, 620 - g)], c)
        l.poly([(210, 200), (396, 146), (430, 260), (270, 330)], (188, 194, 212)); [l.ell(x, y, r, r * .7, (124, 130, 154)) for x, y, r in ((200, 470, 30), (470, 500, 40), (520, 330, 24))]
    return _out(l, k)
@functools.lru_cache(maxsize=12)
def inside(kind, k=1.0, seeds=True):
    """the cut face, radius 290."""
    l = Lay((0, 0, 700, 700)); rng = random.Random(7); X = Y = 350; C = lambda r, c: l.ell(X, Y, r, r, c)
    if kind == "melon":
        C(296, (24, 100, 52)); C(284, (70, 168, 80)); C(262, (196, 238, 160)); C(250, (255, 246, 232)); C(236, (255, 140, 140)); C(226, (246, 62, 76)); C(150, (255, 86, 96)); C(70, (255, 118, 122))
        if seeds:
            for j in range(12): a = j * math.tau / 12 + .13; seed(l, X + 172 * math.cos(a), Y + 172 * math.sin(a), a, 21)
            for j in range(7): a = j * math.tau / 7 + .4; seed(l, X + 100 * math.cos(a), Y + 100 * math.sin(a), a, 18)
    elif kind == "kiwi":
        C(296, (120, 82, 42)); C(282, (186, 140, 84)); C(274, (104, 176, 44)); C(262, (138, 206, 58))
        for j in range(36): a = j * math.tau / 36; l.poly([(X + 80 * math.cos(a), Y + 80 * math.sin(a)), (X + 250 * math.cos(a - .034), Y + 250 * math.sin(a - .034)), (X + 250 * math.cos(a + .034), Y + 250 * math.sin(a + .034))], (184, 232, 100))
        C(160, (172, 226, 92)); C(92, (246, 250, 206)); C(74, (255, 255, 232))
        if seeds:
            for j in range(26): a = j * math.tau / 26; r = 146 + (16 if j % 2 else -16); seed(l, X + r * math.cos(a), Y + r * math.sin(a), a + math.pi, 15)
    elif kind == "coco":
        C(296, (86, 52, 32)); C(282, (150, 98, 58)); C(266, (112, 70, 42)); C(256, (255, 255, 255)); C(186, (226, 236, 240)); C(176, (240, 248, 250)); l.ell(X, Y + 44, 160, 122, (212, 236, 244)); l.ell(X, Y + 50, 146, 106, (232, 248, 252)); l.arc(X, Y, 218, 200, 250, 14, (244, 246, 240))
        [l.ell(x, y, 16, 10, WHITE) for x, y in ((X - 60, Y + 30), (X + 40, Y + 76))]
    else:
        for j in range(12): a = j * math.tau / 12; f = lambda r, b: (X + r * math.cos(a + b), Y + r * math.sin(a + b)); l.poly([f(270, -.17), f(344, .06), f(270, .17)], (196, 32, 104)); l.poly([f(312, -.0), f(344, .06), f(306, .1)], (134, 206, 84))
        C(292, (196, 32, 104)); C(282, (244, 62, 134)); C(256, (255, 190, 216)); C(246, (255, 252, 252))
        if seeds:
            n_ = 0
            while n_ < 120:
                a, r = rng.uniform(0, math.tau), 232 * math.sqrt(rng.uniform(0, 1)); l.ell(X + r * math.cos(a), Y + r * math.sin(a), 7, 8, (40, 30, 44)); n_ += 1
    kind != "coco" and l.arc(X, Y, 206, 205, 238, 15, {"melon": (255, 186, 190), "kiwi": (226, 250, 170), "dragon": (232, 226, 236)}[kind]); return _out(l, k)
def fr(img, fn, kind, x, y, s, ang=0): put(img, cached_scaled(fn, {"whole": whole, "inside": inside}[fn], (kind,), s), x, y, ang)
def wh(img, kind, x, y, s, ang=0): fr(img, "whole", kind, x, y, s, ang)
def ins(img, kind, x, y, s, ang=0): fr(img, "inside", kind, x, y, s, ang)
def halfs(img, kind, x, y, s, side, ang=0): wh(img, kind, x + side * 62 * s, y + 6, s * .97, -side * 8); ins(img, kind, x, y, s, ang)   # shell peeps out behind the cut face

# ---------------------------------------------------------------- places
SKY = {"farm": ((108, 200, 252), (236, 250, 232)), "vine": ((255, 206, 150), (255, 246, 214)), "beach": ((70, 190, 236), (206, 246, 250)), "desert": ((116, 70, 170), (255, 164, 120)), "milk": ((255, 176, 190), (255, 236, 206))}
@functools.lru_cache(maxsize=8)
def _sky(k): a, b = SKY[k]; o = Image.new("RGBA", (W, H), b + (255,)); o.paste(vgrad(a, b, W, 1300), (0, 0)); return o
def sunface(img, x, y, r, t):
    glows(img, [(x, y, r * 2.4, (255, 236, 150), 130)]); l = Lay((int(x - r * 1.7), int(y - r * 1.7), int(x + r * 1.7), int(y + r * 1.7)))
    for j in range(12): a = j * math.tau / 12 + t * .3; L = r * (1.4 + .1 * math.sin(t * 5 + j * 2)); l.line([(x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a)), (x + L * math.cos(a), y + L * math.sin(a))], r * .17, (255, 176, 40))
    l.ell(x, y, r, r, (255, 186, 46)); l.ell(x, y, r * .93, r * .93, (255, 222, 84)); l.flush(img)
def clouds(img, t, c=WHITE): d = ImageDraw.Draw(img); [cloud(d, (x + t * v * 2) % 1500 - 200, y, s, c) for x, y, s, v in ((100, 480, 1.1, 14), (820, 620, .9, 20), (1250, 440, 1.0, 11))]
@functools.lru_cache(None)
def _place(k):
    img = _sky(k).copy(); l = Lay(); rng = random.Random(3)
    if k == "farm":
        l.poly([(0, H)] + [(x, 960 + 44 * math.sin(x / 190 + .4)) for x in range(0, W + 31, 30)] + [(W, H)], (156, 222, 136)); l.poly([(0, H), (0, 1080), (W, 1060), (W, H)], (150, 104, 66))
        for j in range(-6, 8): l.poly([(540 + j * 70, 1070), (540 + j * 70 + 34, 1070), (540 + j * 230 + 120, H), (540 + j * 230, H)], (170, 122, 78))
        for x, y, z in ((70, 1110, .8), (230, 1090, .6), (960, 1100, .8), (1040, 1140, .9), (820, 1086, .6)): [leaf(l, x, y, a, 110 * z, .5) for a in (-150, -95, -40)]
        l.rr(870, 760, 1040, 1000, 8, (214, 70, 66)); l.poly([(845, 770), (955, 660), (1065, 770)], (150, 40, 50)); l.rr(920, 880, 990, 1000, 6, WHITE)
    elif k == "vine":
        l.poly([(0, H), (0, 1060), (W, 1060), (W, H)], (150, 196, 104)); l.poly([(0, H), (0, 1160), (W, 1140), (W, H)], (124, 176, 88)); [l.rr(x, 440, x + 44, 1130, 6, (170, 116, 72)) for x in (40, 996)]; l.rr(0, 420, W, 474, 6, (186, 130, 82)); [l.rr(x, 392, x + 34, 500, 6, (150, 100, 62)) for x in range(20, 1080, 170)]
        for j in range(26): x = 20 + j * 42; leaf(l, x, 440 + rng.uniform(-24, 30), rng.uniform(20, 160), rng.uniform(80, 130), .56, *(((96, 176, 80), (150, 214, 120)) if j % 2 else ((74, 154, 74), (130, 200, 110))))
    elif k == "beach":
        l.rr(0, 930, W, 1200, 0, (54, 186, 214)); [l.line([(x + 14 * i, y + 5 * math.sin(i)) for i in range(9)], 7, (190, 240, 248)) for x, y in ((90, 970), (420, 990), (760, 965), (900, 1010))]; l.poly([(0, H)] + [(x, 1070 + 16 * math.sin(x / 140)) for x in range(0, W + 31, 30)] + [(W, H)], (252, 226, 164))
        [l.ell(rng.uniform(0, W), rng.uniform(1110, H), 5, 4, (232, 200, 134)) for _ in range(80)]; l.line(quad((930, 1130), (960, 900), (900, 700), (960, 520), 24), 50, (160, 112, 70)); [leaf(l, 958, 520, a, 330, .24, (60, 170, 90), (130, 220, 130)) for a in (-160, -120, -60, -20, 25, 155)]
        [l.ell(x, y, 34, 34, (120, 76, 46)) for x, y in ((925, 560), (990, 566))]
    elif k == "desert":
        l.ell(200, 640, 110, 110, (255, 214, 120)); l.poly([(0, H), (0, 960), (170, 880), (330, 960), (560, 900), (800, 1000), (W, 900), (W, H)], (196, 96, 110)); l.poly([(0, H)] + [(x, 1080 + 22 * math.sin(x / 210)) for x in range(0, W + 31, 30)] + [(W, H)], (240, 176, 118))
        for x, y, z in ((950, 1150, 1.0), (90, 1120, .7)):         # dragon-fruit cactus: long arms that flop over
            for a, b in ((-190, -300), (-90, -430), (30, -470), (130, -400), (210, -260)): l.line(quad((x, y), (x + a * .1 * z, y + b * 1.1 * z), (x + a * .8 * z, y + b * 1.25 * z), (x + a * z, y + b * .55 * z), 16), 42 * z, (56, 140, 96)); l.line(quad((x, y), (x + a * .1 * z, y + b * 1.1 * z), (x + a * .8 * z, y + b * 1.25 * z), (x + a * z, y + b * .55 * z), 16), 12 * z, (110, 190, 130))
    l.flush(img); return img
def place(k): return _place(k).copy()
RAY = {"melon": ((188, 236, 150), (160, 222, 124), (255, 120, 126), (255, 146, 146)), "kiwi": ((232, 204, 160), (220, 186, 136), (150, 214, 74), (172, 226, 98)), "coco": ((206, 170, 130), (190, 150, 108), (64, 190, 214), (96, 208, 226)), "dragon": ((255, 160, 200), (250, 136, 184), (150, 100, 226), (170, 122, 240))}
@functools.lru_cache(None)
def _dots(c):                                                   # counter with polka dots
    l = Lay((0, 1080, W, H)); l.rr(-40, 1100, W + 40, H + 50, 50, darker(c, 40)); l.rr(-40, 1122, W + 40, H + 60, 50, c); [l.ell(60 + 120 * i + 60 * (j % 2), 1190 + 96 * j, 17, 17, lighter(c, 30)) for i in range(9) for j in range(8)]; return l.im.resize((W, 840), Image.BOX)
def rays(img, t, c1, c2, cx=540, cy=720):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill=c1 + (255,))
    for j in range(12): a = j * math.tau / 12 + t * .22; d.polygon([(cx, cy), (cx + 1700 * math.cos(a), cy + 1700 * math.sin(a)), (cx + 1700 * math.cos(a + .262), cy + 1700 * math.sin(a + .262))], fill=c2 + (255,))
def studio(t, kind, st):
    a, b, c, e = RAY[kind]; img = Image.new("RGBA", (W, H)); r = 1650 * _sm((t - st) / .42)
    if r < 1640: rays(img, t, a, b)
    if r > 5:
        n = Image.new("RGBA", (W, H)); rays(n, t, c, e)
        if r < 1640: m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([540 - r, 720 - r, 540 + r, 720 + r], fill=255); img.paste(n, (0, 0), m)
        else: img = n
    img.alpha_composite(_dots(blend(c, DEEP, .38)), (0, 1080)); return img

# ---------------------------------------------------------------- the fruit shelf: four mystery plates that fill up
def shelf(img, t, at, th=None, done=0):
    l = Lay((160, 226, 920, 374)); l.rr(176, 238, 904, 366, 64, WHITE); X = [266 + 183 * j for j in range(4)]
    for j in range(4): l.ell(X[j], 302, 54, 54, YEL if j == at else (206, 214, 236)); l.ell(X[j], 302, 46, 46, (255, 246, 206) if j == at else (238, 242, 252))
    l.flush(img); d = ImageDraw.Draw(img)
    for j in range(4):
        if j < done: z = eb(t, pop_t(THEMES[j]) + .1, .4) if j == at and th else 1; z > .05 and ins(img, THEMES[j], X[j], 302, .155 * z)
        else: outlined(d, (X[j], 304), "?", font(int(66 * (1 + .1 * math.sin(t * 6) * (j == at)))), PINK if j == at else LAV, stroke=DEEP, sw=6, anchor="mm")
def hud(img, t, s, sub, col, th, role):
    headline(img, s, sub, col, eb(t, lt(th, role))); j = THEMES.index(th) if th in THEMES else 9; shelf(img, t, j, th, 4 if j == 9 else j + (role > 2 or (role == 2 and t > pop_t(th) + .1)))
def juice(img, t, st, x, y, c, s=1.0, dur=.8, n=20):
    u = (t - st) / dur
    if not 0 <= u < 1: return
    l = Lay((0, 380, W, 1300)); rng = random.Random(int(st * 100) % 997)
    for j in range(n): a = j * math.tau / n + rng.uniform(-.1, .1); v = rng.uniform(280, 620) * s; px, py = x + v * math.cos(a) * u, y + v * math.sin(a) * u + 420 * s * u * u; r = rng.uniform(10, 26) * s * (1 - .75 * u); l.ell(px, py, r + 4, r + 4, darker(c, 45)); l.ell(px, py, r, r, c)
    l.flush(img)
JC = {"melon": (255, 90, 104), "kiwi": (170, 226, 90), "coco": WHITE, "dragon": (255, 120, 180)}
def qmarks(img, t, pts, col=YEL):
    d = ImageDraw.Draw(img); [outlined(d, (x, y + 16 * math.sin(t * 4 + j)), "?", font(int(z + 12 * math.sin(t * 5 + j)), True), col, stroke=DEEP, sw=10, anchor="mm") for j, (x, y, z) in enumerate(pts)]

# ---------------------------------------------------------------- the big opening (one per verse, on "up!")
def crack(l, x, y, h, q, t):
    pts = [(x + (26 if i % 2 else -26) * (1 if 0 < i < 9 else 0), y - h + 2 * h * i / 9) for i in range(10)]; m = max(2, int(10 * q)); l.line(pts[:m], 26, (255, 250, 190)); l.line(pts[:m], 12, WHITE)
def opening(t, th, col, word, sub, who, wx):
    w = lambda i: wi(th, 2, i); P = pop_t(th); img = studio(t, th, P); S0 = 1.06 if th != "kiwi" else .92
    if t < P:
        q = (t - lt(th, 2)) / max(.1, P - lt(th, 2)); dx = 12 * q * math.sin(t * 62); s = S0 * (1 + .1 * _sm(q)); glows(img, [(540, 730, 460, (255, 246, 180), 170 * q)]); wh(img, th, 540 + dx, 730, s, 4 * q * math.sin(t * 50)); l = Lay((440, 380, 640, 1090)); crack(l, 540 + dx, 730, 262 * s, q, t); l.flush(img)
    else:
        q = ease_back(min(1, (t - P) / .45)); bp = pulse(t, [w(3 if th != "dragon" else 2)], .4) * .09; [halfs(img, th, 540 + sd * 252 * q, 720 - 26 * math.sin(math.pi * min(1, (t - P) / .45)), .80 + .06 * q + bp, sd, sd * (6 * math.sin(t * 2.4) + 200 * (1 - min(1, q)))) for sd in (-1, 1)]
        f = 1 - (t - P) / .16
        if f > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(210 * f))))
    hp = hop_arc(t, [P, w(3 if th != "dragon" else 2)], .42, 60)
    if who == 0: chk(img, t, 150, 1240, 1.2, t > P, hp); bun(img, t, 930, 1240, .95, "up" if t > P else "down", hp)
    elif who == 1: bun(img, t, 150, 1240, .95, "up" if t > P else "down", hp)
    elif who == 2: chk(img, t, 920, 1240, 1.25, t > P, hp)
    pip(img, t, 540, 1246, .82, flip=120 if t > P else 60, joy=t > P + .5, mouth=True if P < t < P + .5 else None, lift=hp); juice(img, t, P, 540, 730, JC[th])
    burst2(img, t, w(3 if th != "dragon" else 2), word, 540, 470, col, 1.5, 170, DEEP); hud(img, t, "OPEN UP!" if t < P else sub, "Ready? 3, 2, 1..." if t < P else {"melon": "Lots of black seeds", "kiwi": "Tiny seeds in a ring", "coco": "Sweet white coconut", "dragon": "Hundreds of tiny seeds!"}[th], YEL, th, 2); return img

# ---------------------------------------------------------------- verse 1: watermelon
def m_clue(t):
    w = lambda i: wi(A_, 0, i); u = t - lt(A_, 0); img = place("farm"); sunface(img, 150, 520, 84, t); clouds(img, t); q = _sm(u / 1.15); x = -320 + 1020 * q; b = pulse(t, [w(3), w(5)], .4); shadow(img, x, 1200, 520); wh(img, "melon", x, 930, (.9 + .1 * b), -300 * (1 - q)); pip(img, t, max(-120, x - 480), 1240, .95, flip=95 if q < 1 else wave_flip(t), joy=t > w(5), lean=-10 * (1 - q)); chk(img, t, 960, 1250, .9, t > w(5))
    [burst2(img, t, w(i), s, x_, y_, c, d_, z, DEEP) for i, s, x_, y_, c, d_, z in ((0, "STRIPY!", 560, 520, LEAF, .8, 120), (3, "ROUND!", 560, 520, YEL, .5, 130), (5, "BIG!", 560, 530, ORANGE, .9, 180))]; hud(img, t, "WHAT AM I?", "Clue: I grow on the ground", YEL, A_, 0); return img
def m_guess(t):
    w = lambda i: wi(A_, 1, i); img = place("farm"); clouds(img, t); img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 70)))
    for j, (k, nm, i, x) in enumerate((("apple", "APPLE", 0, 190), ("melon", "MELON", 1, 540), ("fig", "FIG", 4, 890))):
        z = eb(t, w(i) - .05, .32)
        if z < .05: continue
        c = Image.new("RGBA", (330, 430), (0, 0, 0, 0)); l = Lay((0, 0, 330, 430)); l.rr(4, 4, 326, 426, 44, DEEP); l.rr(14, 14, 316, 416, 36, WHITE); l.rr(26, 26, 304, 300, 28, ((255, 226, 226), (220, 246, 206), (236, 222, 248))[j]); l.flush(c); wh(c, k, 165, 164, .36); outlined(ImageDraw.Draw(c), (165, 356), nm, font(62, True), (RED, GREEN, BUNC)[j], stroke=WHITE, sw=2, anchor="mm"); c = c.resize((max(1, int(330 * z)), max(1, int(430 * z))), Image.BICUBIC); put(img, c, x, 680 - 20 * pulse(t, [w(i)], .4), 5 * math.sin(t * 3 + j))
    pip(img, t, 540, 1246, .82, flip=60, mouth=None); bun(img, t, 200, 1240, .9); chk(img, t, 890, 1240, 1.2); qmarks(img, t, ((360, 980, 110), (720, 980, 110))); hud(img, t, "WHICH ONE?", "Point to your guess!", PINK, A_, 1); return img
def slice_ramp(img, cx, cy, R, ang):
    k = 2; o = Lay((0, 0, 2 * R + 20, R + 20)); X = R + 10
    for r, c in ((R, (24, 100, 52)), (R - 22, (76, 174, 84)), (R - 56, (206, 242, 170)), (R - 76, (255, 246, 232)), (R - 98, (250, 72, 86)), (R - 260, (255, 96, 106))): o.d.pieslice([*o.p(X - r, 10 - r), *o.p(X + r, 10 + r)], 0, 180, fill=c)
    rng = random.Random(8)
    for j in range(17): a = math.radians(14 + 152 * j / 16); r = (R - 170) if j % 2 else (R - 290); seed(o, X + r * math.cos(a), 10 + r * math.sin(a), a, 24)
    spr = o.im.resize((2 * R + 20, R + 20), Image.LANCZOS); full = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0)); full.paste(spr, (0, R)); return full.rotate(-ang, resample=Image.BICUBIC, expand=False)
@functools.lru_cache(None)
def _ramp(): return slice_ramp(None, 0, 0, 720, 24)
def m_slide(t):
    w = lambda i: wi(A_, 3, i); u = t - lt(A_, 3); img = Image.new("RGBA", (W, H)); rays(img, t, (120, 206, 250), (146, 218, 252), 540, 500); clouds(img, t); sunface(img, 900, 520, 84, t); r = _ramp(); comp(img, r, 540 - r.width / 2, 900 - r.height / 2)
    for j, (who, dl) in enumerate((("pip", 0), ("bun", .62), ("chk", 1.15))):
        q = (u - .15 - dl) / 1.75
        if not 0 <= q <= 1.1: continue
        d_ = -720 + 1440 * q ** 1.5; a = math.radians(24); x, y = 540 + d_ * math.cos(a), 900 + d_ * math.sin(a) + 8
        if who == "pip": pip(img, t, x, y, .92, flip=120, joy=True, lean=-24, no_shadow=True, bob_amp=5)
        elif who == "bun": o = bunny_scaled("up", .85); put(img, o, x + 60, y - 160, -24)
        else: o = chick_scaled(True, 1.1); put(img, o, x + 40, y - 108, -24)
        l = Lay((0, 380, W, 1400)); [l.ell(x - 70 - 40 * k_ - 20 * math.sin(t * 20 + k_), y - 60 - 34 * k_ + 26 * math.sin(t * 17 + k_ * 2), 13 - 2 * k_, 13 - 2 * k_, JC["melon"]) for k_ in range(5)]; l.flush(img)
    burst2(img, t, w(1), "WHEEE!", 640, 520, YEL, 1.3, 150, DEEP); hud(img, t, "WATERMELON!", "Red, juicy and sweet", (255, 110, 120), A_, 3); return img

# ---------------------------------------------------------------- verse 2: kiwi
def k_clue(t):
    w = lambda i: wi(B_, 0, i); img = place("vine"); T0 = w(0) + .15; f = min(1, max(0, (t - lt(B_, 0)) / .35)); g = _sm((t - w(3) + .1) / .35)
    [wh(img, "kiwi", x, 600 + 8 * math.sin(t * 2 + x), .17, 90 + 5 * math.sin(t * 2 + x)) for x in (180, 420, 900)]
    pip(img, t, 300, 1244, 1.05, flip=60 if g < .5 else 120, joy=g > .9); bun(img, t, 930, 1240, .85); hy = 560 + 220 * f * f
    x, y = (300, 762 - hop_arc(t, [w(1)], .4, 70)) if g <= 0 else (300 + 340 * g, 762 + 60 * g); wh(img, "kiwi", x, y if f >= 1 else hy, .26 + .62 * g, 14 * math.sin(t * 3) * g)
    [burst2(img, t, w(i), s, x_, y_, c, .75, z, DEEP) for i, s, x_, y_, c, z in ((0, "LITTLE!", 690, 760, YEL, 96), (1, "BROWN!", 690, 760, (214, 160, 96), 130), (3, "FUZZY!", 640, 520, ORANGE, 150))]; hud(img, t, "WHAT AM I?", "Clue: I grow on a vine", YEL, B_, 0); return img
def k_guess(t):
    w = lambda i: wi(B_, 1, i); img = place("vine"); tk = t > w(4) - .1; dx = 70 * math.sin(t * 13) if tk else 0; wg = 7 * math.sin(t * 26) if tk else 0; pip(img, t, 420 + wg, 1246, 1.35, flip=(110 if int(t * 9) % 2 else 80) if tk else 60, joy=tk, lean=wg); wh(img, "kiwi", 640 + dx * .8 - (90 if tk else 0) + (90 if not tk else 0), 1060 + 26 * math.cos(t * 13) * tk, .5, dx * .4)
    chk(img, t, 960, 1246, 1.0, tk); tk or qmarks(img, t, ((800, 640, 150), (930, 800, 110), (150, 640, 120)))
    [burst2(img, t, w(4) + dl, s, x_, y_, c, .55, z, DEEP) for dl, s, x_, y_, c, z in ((0, "HEE HEE!", 780, 620, PINK, 104), (.4, "HA HA!", 250, 560, YEL, 104), (.8, "TICKLE!", 780, 700, AQUA, 110))]; hud(img, t, "CAN YOU GUESS?", "It feels so fuzzy!", PINK, B_, 1); return img
def k_hide(t):
    w = lambda i: wi(B_, 3, i); u = t - lt(B_, 3); img = Image.new("RGBA", (W, H)); rays(img, t, (255, 226, 130), (255, 216, 100), 540, 820); hd = _sm((t - w(5)) / .25); z = eb(t, lt(B_, 3), .4); pip(img, t, 540, 740, .8, flip=120, joy=t > w(0) + .3, no_shadow=True, bob_amp=8); bun(img, t, 190, 850, .95); chk(img, t, 905, 850, 1.3, True); put(img, cached_scaled("kiwi_ns", inside, ("kiwi", 1.0, False), 1.2 * (.7 + .3 * z)), 540, 900, 8 * u)
    l = Lay((60, 380, 1020, 1330))
    for j in range(14):
        a = j * math.tau / 14 + math.radians(-8 * u) * 0 + t * .1; up = eb(t, w(2) + .05 * j, .3) if t < w(5) else 1; r = 204 - 50 * hd; n_ = (36 if j % 2 else 32) * max(.1, up) * (1 - .45 * hd); x, y = 540 + r * math.cos(a), 900 + r * math.sin(a) - 12 * abs(math.sin(t * 5 + j)) * (1 - hd)
        l.ell(x, y, n_ * .86, n_ * 1.12, (30, 24, 36)); l.ell(x - n_ * .3, y - n_ * .55, n_ * .16, n_ * .2, (120, 116, 140))
        for s in (-1, 1):
            if hd > .5 or (t + j * .37) % 2.6 < .1: l.line([(x + s * n_ * .34 - 6, y), (x + s * n_ * .34 + 6, y)], 4, WHITE)
            else: l.ell(x + s * n_ * .34, y - 2, n_ * .27, n_ * .31, WHITE); l.ell(x + s * n_ * .34, y, n_ * .14, n_ * .17, INK)
    l.flush(img); burst2(img, t, w(3), "HELLO!", 540, 915, YEL, .8, 84, DEEP); burst2(img, t, w(5), "PEEKABOO!", 540, 915, PINK, 1.0, 100, DEEP); hud(img, t, "IT'S A KIWI!", "Can you see the seeds?", LEAF, B_, 3); return img

# ---------------------------------------------------------------- verse 3: coconut
def googly(img, x, y, s, t, smile=True):
    l = Lay((int(x - 200 * s), int(y - 200 * s), int(x + 200 * s), int(y + 200 * s)))
    for sd in (-1, 1): l.ell(x + sd * 62 * s, y - 60 * s, 56 * s, 60 * s, WHITE); l.ell(x + sd * 62 * s + 16 * s * math.cos(t * 6), y - 60 * s + 18 * s * math.sin(t * 6), 27 * s, 30 * s, INK)
    if smile: l.poly([(x + 62 * s * math.cos(math.radians(a)), y + 22 * s + 66 * s * math.sin(math.radians(a))) for a in range(0, 181, 12)], (150, 34, 60)); l.ell(x, y + 66 * s, 32 * s, 18 * s, (255, 130, 150))
    l.flush(img)
def c_clue(t):
    w = lambda i: wi(C_, 0, i); u = t - lt(C_, 0); img = place("beach"); clouds(img, t); f = min(1, u / .3); kn = [w(3), w(4), w(5)]; p = pulse(t, kn, .2); shadow(img, 640, 1210, 440); wh(img, "coco", 640 + 14 * p, 960 - 700 * (1 - f * f) - hop_arc(t, [lt(C_, 0) + .38], .3, 50), .88, 5 * p)
    pip(img, t, 240 + 46 * p, 1244, 1.05, flip=95 if t > w(3) - .1 else 20, lean=-9 * p); chk(img, t, 950, 1250, .95, t > w(3))
    [burst2(img, t, w(i), s, x, y, c, .6, z, DEEP) for i, s, x, y, c, z in ((0, "HARD!", 560, 530, YEL, 130), (2, "HAIRY!", 560, 530, ORANGE, 130), (3, "KNOCK!", 330, 540, YEL, 100), (4, "KNOCK!", 560, 620, PINK, 100), (5, "KNOCK!", 780, 520, AQUA, 100))]; hud(img, t, "WHAT AM I?", "Clue: I grow on a palm tree", YEL, C_, 0); return img
def c_guess(t):
    w = lambda i: wi(C_, 1, i); img = place("beach"); clouds(img, t); fun = t > w(4) - .05; h = hop_arc(t, [w(4), w(5)], .4, 70); [wh(img, "rock", x, y, z, a) for x, y, z, a in ((190, 1010, .46, 0), (900, 1020, .5, 8))]; shadow(img, 540, 1110, 380); wh(img, "coco", 540, 890 - h, .78, 9 * math.sin(t * 8) * fun); fun and googly(img, 540, 890 - h, .78, t)
    pip(img, t, 240, 1250, .85, flip=60, mouth=True if t > w(5) else None); bun(img, t, 860, 1246, .92, "up" if fun else "down", h * .6); fun or qmarks(img, t, ((300, 600, 130), (780, 600, 130))); burst2(img, t, w(5), "NOT A ROCK!", 540, 520, YEL, .95, 112, DEEP); hud(img, t, "A FUNNY ROCK?", "It has three little dots", PINK, C_, 1); return img
def cream(img, t, y, c, v, p, amp=18):
    pts = [(x, y + amp * math.sin(x / 120 + p + t * v)) for x in range(-20, W + 41, 20)]; l = Lay((0, int(y - 40), W, int(y + 60))); l.poly([(W + 60, y + 60), (-40, y + 60)] + pts, c); l.line(pts, 9, WHITE); l.flush(img); ImageDraw.Draw(img).rectangle([0, int(y + 59), W, H], fill=c + (255,))
@functools.lru_cache(None)
def _boat():
    l = Lay((0, 0, 700, 420)); l.d.pieslice([*l.p(40, -270), *l.p(660, 390)], 0, 180, fill=(86, 52, 32)); l.d.pieslice([*l.p(52, -258), *l.p(648, 378)], 0, 180, fill=(142, 92, 54)); rng = random.Random(2)
    for _ in range(46): a = math.radians(rng.uniform(12, 168)); r = rng.uniform(90, 300); x, y = 350 + r * math.cos(a), 66 + r * math.sin(a); l.line([(x, y), (x + rng.uniform(10, 40), y + rng.uniform(-6, 8))], 5, rng.choice(((104, 64, 38), (196, 146, 96))))
    l.rr(34, 40, 666, 78, 19, (86, 52, 32)); l.rr(46, 44, 654, 72, 14, WHITE); return l.im.resize((700, 420), Image.LANCZOS)
def c_boat(t):
    w = lambda i: wi(C_, 3, i); u = t - lt(C_, 3); img = _sky("milk").copy(); sunface(img, 870, 540, 90, t); clouds(img, t, (255, 246, 240)); cream(img, t, 1010, (255, 232, 222), 1.2, 0); x = 1240 - 700 * _sm(u / 1.1) - 40 * math.sin(u); b = 12 * math.sin(t * 3.2); a = 5 * math.sin(t * 2.6)
    l = Lay((max(-100, int(x - 100)), 400, int(x + 420), 1160)); l.line([(x + 190, 1040 + b), (x + 190, 560 + b)], 18, (160, 112, 70)); leaf(l, x + 196, 1000 + b, -78, 440, .34, (76, 186, 96), (150, 230, 140)); l.flush(img)
    pip(img, t, x - 10, 1130 + b, 1.0, flip=wave_flip(t), joy=t > w(2), no_shadow=True, bob_amp=6); chk(img, t, x - 190, 1060 + b, .95, True); put(img, _boat(), x, 1210 + b, a); cream(img, t, 1240, (255, 246, 240), -1.6, 2.0); juice(img, t, w(2), x - 300, 1180, WHITE, .6)
    burst2(img, t, w(2), "ALL ABOARD!", 460, 480, YEL, 1.0, 112, DEEP); hud(img, t, "COCONUT!", "Half a shell floats like a boat", AQUA, C_, 3); return img

# ---------------------------------------------------------------- verse 4: dragon fruit
def d_clue(t):
    w = lambda i: wi(D_, 0, i); img = place("desert"); twinkle_field(img, t, .35); z = eb(t, lt(D_, 0), .4); b = pulse(t, [w(0), w(2), w(5)], .4); glows(img, [(560, 850, 460, (255, 180, 220), 140)]); wh(img, "dragon", 580, 850, (.8 + .06 * b) * max(.1, z), 5 * math.sin(t * 3)); [wh(img, "dragon", x, y + 6 * math.sin(t * 2 + x), .17, 170) for x, y in ((860, 740), (1010, 800))]
    pip(img, t, 190, 1246, .95, flip=120 if t > w(5) else 60, joy=t > w(5)); bun(img, t, 900, 1246, .85, "up" if t > w(5) else "down"); [burst2(img, t, w(i), s, 540, 480, c, d_, q, DEEP) for i, s, c, d_, q in ((0, "PINK!", PINK, .7, 140), (2, "SPIKY!", LEAF, .9, 140), (5, "WOW!", YEL, .8, 170))]; hud(img, t, "WHAT AM I?", "Clue: I grow on a cactus", YEL, D_, 0); return img
@functools.lru_cache(None)
def _wing():
    l = Lay((0, 0, 360, 360))
    for g, c in ((0, (120, 60, 180)), (14, (176, 116, 240))): l.poly([(350, 250 - g / 2), (230, 40 + g), (20 + g, 60 + g), (90, 140), (50 + g, 220), (130, 226), (140, 310 - g), (220, 270), (350, 290 - g)], c)
    [l.line([(340, 266), p], 9, (120, 60, 180)) for p in ((60, 80), (76, 212), (146, 290))]; return l.im.resize((360, 360), Image.LANCZOS)
def d_guess(t):
    w = lambda i: wi(D_, 1, i); img = place("desert"); twinkle_field(img, t, .35); q = eb(t, w(2) - .05, .35); f = 16 * math.sin(t * 9); y = 800 + 18 * math.sin(t * 4); no = t > w(5) + .25
    if q > .05: wg = _wing().resize((max(1, int(360 * q)), max(1, int(360 * q)))); put(img, wg, 540 - 330 * q, y - 60, f); put(img, ImageOps.mirror(wg), 540 + 330 * q, y - 60, -f)
    wh(img, "dragon", 540, y, .78, 0 if q > .05 else 4 * math.sin(t * 6)); q > .05 and googly(img, 540, y + 40, .8, t, True)
    if q > .05: l = Lay((400, 700, 680, 1000)); [l.poly([(540 + s * 22 - 11, y + 60), (540 + s * 22 + 11, y + 60), (540 + s * 22, y + 80)], WHITE) for s in (-1, 1)]; l.flush(img)
    pip(img, t, 250, 1250, .85, flip=80 if not no else 120, mouth=True if w(2) < t < w(5) else None, joy=no); chk(img, t, 850, 1250, 1.15, no); q > .05 or qmarks(img, t, ((220, 700, 140), (860, 700, 140)))
    burst2(img, t, w(2), "ROAR?", 540, 480, ORANGE, .9, 140, DEEP); burst2(img, t, w(5), "NO BITING!", 540, 480, YEL, 1.0, 120, DEEP); hud(img, t, "IS IT A DRAGON?", "It's a friendly one!", PINK, D_, 1); return img
@functools.lru_cache(None)
def cube(): l = Lay((0, 0, 120, 120)); l.rr(8, 8, 112, 112, 24, (214, 190, 210)); l.rr(12, 12, 108, 104, 22, WHITE); rng = random.Random(5); [l.ell(rng.uniform(26, 94), rng.uniform(26, 92), 5, 6, (40, 30, 44)) for _ in range(13)]; return l.im.resize((120, 120), Image.LANCZOS)
def mouth_o(img, x, y, s): l = Lay((int(x - 60), int(y - 60), int(x + 60), int(y + 60))); l.ell(x, y, 24 * s, 27 * s, (170, 40, 60)); l.ell(x, y + 11 * s, 14 * s, 9 * s, (255, 130, 150)); l.flush(img)
def d_eat(t):
    w = lambda i: wi(D_, 3, i); img = Image.new("RGBA", (W, H)); rays(img, t, (255, 140, 190), (255, 160, 202), 540, 800); img.alpha_composite(_dots((150, 100, 226)), (0, 1080)); op = t > w(2) - .1; end = w(4) + .55; ch = op and t > end
    ins(img, "dragon", 200, 590, .5, 10 * math.sin(t * 2)); ins(img, "dragon", 880, 590, .5, -10 * math.sin(t * 2)); bun(img, t, 170, 1246, 1.15); chk(img, t, 910, 1250, 1.55, op); pip(img, t, 540, 1256, 1.45, flip=120, mouth=(True if op and not ch else None), joy=ch, bob_amp=0, sway=0)
    if op and not ch: mouth_o(img, 170, 1246 - 460 + 6 + 246, 1.15); mouth_o(img, 910, 1254 - 325 + 200 * 0 + 188, 1.1)
    for j in range(9):
        st = w(2) + .02 + .15 * j; u = (t - st) / .55; tx, ty = ((540, 905), (170, 1030), (910, 1115))[j % 3]; sx = (tx + (-1) ** j * 160, 420)
        if 0 <= u < 1: x, y = lerp(sx, (tx, ty), u); y -= 150 * math.sin(math.pi * u); put(img, cube(), x, y, 300 * u)
    [burst2(img, t, w(2) + dl, s, x, 480, c, .55, 110, DEEP) for dl, s, x, c in ((.35, "YUM!", 540, YEL), (.85, "MUNCH!", 540, AQUA))]; hearts_up(img, t, end, 540, 800, 1.2, 8, 3); hud(img, t, "DRAGON FRUIT!", "Say AAAH!", PINK, D_, 3); return img

# ---------------------------------------------------------------- lyrics
COLW = {"what's": AQUA, "inside": YEL, "guess": PINK, "pip": PIPC, "stripy": LEAF, "green": LEAF, "round": YEL, "big": ORANGE, "apple": (255, 110, 100), "melon": LEAF, "fig": LAV, "open": YEL, "up": ORANGE, "red": (255, 100, 100), "watermelon": (255, 110, 120), "slip": AQUA, "slide": PIPC, "little": PINK, "brown": (224, 166, 104), "fuzzy": ORANGE, "tickles": PINK, "kiwi": LEAF, "black": (170, 176, 210), "seeds": AQUA, "hide": YEL, "hard": YEL, "hairy": ORANGE, "knock": AQUA, "funny": PINK, "rock": (180, 190, 220), "white": AQUA, "coconut": (224, 166, 104), "boat": AQUA, "ride": YEL, "pink": PINK, "spiky": LEAF, "sight": YEL, "dragon": PINK, "bite": ORANGE, "spotty": AQUA, "fruit": LEAF, "fruits": LEAF, "mouths": ORANGE, "wide": YEL, "sweet": PINK, "which": AQUA, "you": YEL, "eat": ORANGE}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)

# ---------------------------------------------------------------- intro + outro
NAMES = ("WATERMELON", "KIWI", "COCONUT", "DRAGON FRUIT"); NCOL = ((255, 110, 120), LEAF, (236, 180, 120), PINK)
def scene_intro(t):
    P = TITLE_T[0] - .1; img = Image.new("RGBA", (W, H)); rays(img, t, (92, 88, 200), (112, 106, 220)) if t < P else rays(img, t, (255, 196, 70), (255, 210, 100)); img.alpha_composite(_dots((230, 90, 130)), (0, 1080)); d = ImageDraw.Draw(img)
    if t < P:
        glows(img, [(600, 860, 520, (255, 246, 180), 150 + 60 * math.sin(t * 20))]); wh(img, "melon", 600 + 14 * math.sin(t * 60), 860, 1.0, 4 * math.sin(t * 47)); l = Lay((480, 500, 720, 1200)); crack(l, 600 + 14 * math.sin(t * 60), 860, 262, .3 + .7 * t / P, t); l.flush(img); pip(img, t, 180, 1246, .85, flip=60, mouth=True); big_word(d, (540, 130), "WHAT'S", 170, YEL); big_word(d, (540, 320), "INSIDE?!", 190, WHITE); return img
    for j, (x, y) in enumerate(((205, 650), (875, 650), (205, 1010), (875, 1010))): z = eb(t, P + .07 * j, .4); z > .05 and halfs(img, THEMES[j], x, y - 16 * abs(math.sin(math.pi * beat_info(t)[0])), .52 * z, -1 if j % 2 == 0 else 1, 8 * math.sin(t * 2 + j))
    hp = hop_arc(t, [P, TITLE_T[4]], .45, 70); pip(img, t, 540, 1246, 1.25, flip=120, joy=t > TITLE_T[4], lift=hp); juice(img, t, P, 540, 800, JC["melon"]); confetti(img, t, TITLE_T[4], 1.5, 28, 4, 440)
    d = ImageDraw.Draw(img); big_word(d, (540, 140), "WHAT'S INSIDE?", int(150 * eb(t, P)), YEL)
    if t > TITLE_T[2] - .05: big_word(d, (540, 310), "Guess with Pip!", int(120 * eb(t, TITLE_T[2] - .05)), WHITE)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
def o_seeds(t):
    w = lambda i: wi("outro", 0, i); img = Image.new("RGBA", (W, H)); rays(img, t, (92, 196, 240), (118, 208, 246), 540, 700); img.alpha_composite(_dots((250, 150, 60)), (0, 1080)); hp = hop_arc(t, [w(0), w(2), w(4), w(6)], .42, 60)
    for j in range(4): x = 150 + 260 * j; z = 1 + .16 * pulse(t, [w(2) + .1 * j, w(6) + .06 * j], .45); ins(img, THEMES[j], x, 660 + (50 if j % 2 else -50) - hp * .5, .43 * z, 25 * t * (1 if j % 2 else -1))
    chk(img, t, 150, 1244, 1.3, True, hp * .8); pip(img, t, 420, 1248, 1.05, flip=120, joy=t > w(4), lift=hp); bun(img, t, 760, 1244, 1.0, "up", hp * .9); hearts_up(img, t, w(6), 540, 900, 1.2, 8, 4); hud(img, t, "FRUITS HAVE SEEDS!", "Seeds grow new plants", LEAF, "outro", 0); return img
def o_pick(t):
    w = lambda i: wi("outro", 1, i); img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img); on = int((t - lt("outro", 1)) / .55) % 4
    for j, (x0, y0) in enumerate(((0, 380), (540, 380), (0, 820), (540, 820))): d.rectangle([x0, y0, x0 + 540, y0 + 440 if j < 2 else H], fill=tuple(RAY[THEMES[j]][2]) + (255,))
    d.rectangle([0, 0, W, 380], fill=(92, 88, 200, 255)); d.rectangle([0, 376, W, 388], fill=WHITE + (255,)); d.rectangle([534, 380, 546, 1260], fill=WHITE + (255,)); d.rectangle([0, 814, W, 826], fill=WHITE + (255,)); d.rectangle([0, 1260, W, H], fill=(92, 88, 200, 255))
    for j, (x, y) in enumerate(((235, 570), (845, 570), (235, 1010), (845, 1010))): a = eb(t, lt("outro", 1) + .08 * j, .35); a > .05 and ins(img, THEMES[j], x, y, (.5 + .07 * (j == on)) * a, 8 * math.sin(t * 3 + j)); s = NAMES[j]; d = ImageDraw.Draw(img); outlined(d, ((222, 840)[j % 2], (766, 1212)[j // 2]), s, fit_font(d, s, 66 if j == on else 58, 350 if j == 0 else 440), YEL if j == on else WHITE, stroke=DEEP, sw=9, anchor="mm")
    pip(img, t, 540, 940, .6, flip=wave_flip(t), no_shadow=True, joy=t > w(6)); headline(img, "WHICH ONE?", "Tell Pip your favourite!", YEL, eb(t, lt("outro", 1))); shelf(img, t, 9, None, 4); return img
def scene_outro(t):
    if t < END_T: return o_seeds(t) if t < lt("outro", 1) else o_pick(t)
    img = Image.new("RGBA", (W, H)); rays(img, t, (92, 88, 200), (112, 106, 220)); img.alpha_composite(_dots((230, 90, 130)), (0, 1080)); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); q = _sm((t - DUR + 1.1) / .5); sh = t > DUR - .55
    if q < 1: [halfs(img, "melon", 660 + sd * 190 * (1 - q), 860, .74 + .12 * q, sd, 0) for sd in (-1, 1)]
    else: wh(img, "melon", 640 + 10 * math.sin(t * 60) * sh, 860, .95, 0)
    pip(img, t, 190, 1246, .95, flip=wave_flip(t), joy=not sh, lift=hy); d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); s = "What's inside next?"; outlined(d, (540, 330), s, fit_font(d, s, int(74 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {A_: (m_clue, m_guess, lambda t: opening(t, A_, (255, 110, 120), "RED!", "IT'S RED!", 0, 0), m_slide), B_: (k_clue, k_guess, lambda t: opening(t, B_, (190, 250, 110), "GREEN!", "IT'S GREEN!", 1, 0), k_hide),
         C_: (c_clue, c_guess, lambda t: opening(t, C_, WHITE, "WHITE!", "IT'S WHITE!", 2, 0), c_boat), D_: (d_clue, d_guess, lambda t: opening(t, D_, YEL, "SPOTTY!", "SO MANY SPOTS!", 0, 0), d_eat)}
SCENE_FN = {"intro": scene_intro, "outro": scene_outro, **{th: (lambda t, th=th: SHOTS[th][role_at(t, th)](t)) for th in THEMES}}
def scene_frame(theme, t):
    img = SCENE_FN[theme](t); draw_lyrics(img, t); return img.convert("RGB")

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

