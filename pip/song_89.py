"""Sing with Pip #89 — "Day and Night! Sing with Pip!" — original ROUTINE song about day and night.
Pip lives downstairs in a big tree and Olive Owl lives upstairs: when Pip gets up, Olive goes to bed, and at sunset they swap.
Original rhyme + tune (75 BPM, D major by day / B minor by night). Pip is identical to video #1.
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
THEMES = ["morn", "day", "dusk", "night"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies: a sunny D major tune for the day and its B minor "mirror" for the night
MEL_D = [["D5", "F#5", "A5", "F#5", "G5", "B5", "G5"], ["F#5", "D5", "F#5", "B5", "A5", "E5", "C#5"],
         ["B5", "G5", "B5", "D6", "A5", "F#5", "D5"], ["E5", "G5", "B5", "G5", "A5", "C#6", "A5"]]
MEL_N = [["B5", "F#5", "D5", "F#5", "G5", "D5", "B4"], ["D5", "F#5", "A5", "F#5", "E5", "C#5", "E5"],
         ["G5", "E5", "G5", "B5", "F#5", "D5", "B4"], ["B4", "D5", "G5", "B5", "A5", "E5", "A5"]]
MO = [["F#5", "A5", "F#5", "D5", "B5", "F#5", "D5"], ["B5", "D6", "B5", "G5", "A5", "C#6", "A5"]]
VERSES = [
    ("morn", ["Sun is up, the sky is bright!", "Ol-ive Owl has flown all night!", "Pip says, \"Morn-ing! Time to play!\"", "Owl says, \"Good night! Sleep all day!\""]),
    ("day", ["Day-time! Day-time! Hear the bees!", "Squir-rels run up in the trees!", "Pip and Bun-ny run and run!", "Owl just snores till day is done!"]),
    ("dusk", ["Sun goes down, the sky turns red!", "Pip is yawn-ing, time for bed!", "Owl wakes up and stretch-es wide!", "Break-fast time! Then fly out-side!"]),
    ("night", ["Night-time! Night-time! Moon is high!", "Owl and bats are in the sky!", "Hedge-hog snuf-fles on the ground!", "Pip is sleep-ing, safe and sound!"]),
]
OUTRO = ["Day for me and night for you!", "Day and night, we love you too!"]
TITLE_WORDS = ["Day", "and", "Night!", "Sing", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL_D if vi < 2 else MEL_N)): add_line(2 + vi * 4 + li, txt, mel, th, li)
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

SCENES = [("intro", 0, 2), ("morn", 2, 6), ("day", 6, 10), ("dusk", 10, 14), ("night", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.1, 1.3, 2.2, 2.5, 2.8]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
A_, B_, C_, D_ = THEMES

def sfx_events():
    w = wi
    ev = [(.05, ("snore", 0)), (TITLE_T[0], ("tada", 0)), (TITLE_T[2], ("shine", 0)), (TITLE_T[2] + .05, ("hoo", 0)), (TITLE_T[-1], ("tada", 0))]
    ev += [(w(A_, 0, 0), ("rise", 0)), (w(A_, 0, 2), ("tweet", 0)), (w(A_, 0, 6), ("tweet", 1)), (w(A_, 1, 1), ("flap", 0)), (w(A_, 1, 3), ("flap", 0)), (w(A_, 1, 5), ("flap", 0)), (w(A_, 2, 0), ("boing", 0)), (w(A_, 2, 2), ("tada", 0)), (w(A_, 2, 5), ("boing", 1)), (w(A_, 3, 2), ("hoo", 1)), (w(A_, 3, 4), ("snore", 0))]
    ev += [(w(B_, 0, 0), ("buzz", 0)), (w(B_, 0, 1), ("buzz", 1)), (w(B_, 0, 4), ("buzz", 0))] + [(w(B_, 1, 1) + .16 * j, ("tick", j)) for j in range(11)] + [(w(B_, 2, 0) + .2 * j, ("step", j)) for j in range(12)] + [(w(B_, 3, 2), ("snore", 0)), (w(B_, 3, 4), ("snore", 1))]
    ev += [(w(C_, 0, 1), ("fall", 0)), (w(C_, 1, 2), ("yawn", 0)), (w(C_, 2, 1), ("boing", 1)), (w(C_, 2, 4), ("rise", 5)), (w(C_, 2, 5), ("hoo", 0)), (w(C_, 3, 0), ("crunch", 0)), (w(C_, 3, 1), ("crunch", 1)), (w(C_, 3, 3), ("flap", 0)), (w(C_, 3, 4), ("wind", 0))]
    ev += [(w(D_, 0, 0), ("shine", 0)), (w(D_, 0, 4), ("shine", 1)), (w(D_, 1, 0), ("hoo", 0)), (w(D_, 1, 2), ("squeak", 0)), (w(D_, 1, 2) + .2, ("squeak", 1)), (w(D_, 1, 6), ("flap", 0)), (w(D_, 2, 1), ("snuffle", 0)), (w(D_, 2, 4), ("snuffle", 1)), (w(D_, 3, 2), ("snore", 1)), (w(D_, 3, 5), ("shine", 0))]
    ev += [(w("outro", 0, 0), ("tweet", 0)), (w("outro", 0, 4), ("hoo", 0)), (w("outro", 1, 4), ("tada", 0)), (END_T, ("tada", 0)), (DUR - 1.0, ("hoo", 1))]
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
    def strum(m, d=.5):                                    # small bright guitar: many decaying partials
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0002 * h * h) * t) * np.exp(-t * (4 + 2.2 * h)) * abs(math.sin(h * .61)) / h ** .8 for h in range(1, 11)) * env(t, d, .002, .08)
    @functools.lru_cache(None)
    def bass(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 7) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)) * np.exp(-t * 4) * env(t, d, .006, .06)
    @functools.lru_cache(None)
    def whistle(m, d=.34): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + .25 * np.sin(2 * np.pi * 6 * t)) + .03 * noise(d, 2500, 7000, 3)) * env(t, d, .03, .08)
    @functools.lru_cache(None)
    def clar(m, d=.36): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.25 for h in (1, 3, 5, 7)) * env(t, d, .03, .08)
    @functools.lru_cache(None)
    def cel(m, d=1.1): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .35 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 10) + .1 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20)) * env(t, d, .003)
    @functools.lru_cache(None)
    def pad(m, d): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * (1 + e) * h * t) / h ** 2 for h in (1, 2, 3) for e in (-.003, .003)) * env(t, d, .25, .3)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(50 + 70 * np.exp(-t * 40)) / SR) * np.exp(-t * 16)
    @functools.lru_cache(None)
    def shk(a=0): t = T(.07); return noise(.07, 4500, 10000, 11 + a) * np.sin(np.pi * t / .07)
    @functools.lru_cache(None)
    def brush(d=.24): t = T(d); return noise(d, 1800, 6500, 5) * np.sin(np.pi * t / d) ** 1.5
    @functools.lru_cache(None)
    def clap(): t = T(.12); return noise(.12, 900, 3200, 9) * np.exp(-t * 38)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"D": ((62, 66, 69, 74), 38), "G": ((62, 67, 71, 74), 31), "Bm": ((62, 66, 71, 74), 35), "A": ((61, 64, 69, 73), 33), "Em": ((64, 67, 71, 76), 40)}
    VD = [["D", "G"], ["Bm", "A"], ["G", "D"], ["Em", "A"]]; VN = [["Bm", "G"], ["D", "A"], ["Em", "Bm"], ["G", "A"]]
    bars = [["D", "G"], ["Em", "A"]] + VD * 2 + VN * 2 + [["D", "Bm"], ["G", "G"], ["A", "A"], ["D"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else 1; half = BAR / 2; e = B4 / 2
        if b == 21: [add(strum(m, 2.2), t0 + .05 * j, .22) for j, m in enumerate((50, 57, 62, 66, 69, 74, 78))]; add(bass(38, 1.2), t0, .4); [add(cel(m, 1.6), t0 + .5 + .16 * j, .09) for j, m in enumerate((74, 78, 81, 86))]; continue
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half
            if vi < 2:                                     # day: skiffle strum, two-beat bass, shaker, claps
                add(bass(r), h0, .42); add(bass(r + 7), h0 + B4, .34)
                for x, g in ((e, .15), (1.5 * e, .07), (3 * e, .15), (3.5 * e, .08)): [add(strum(m, .3), h0 + x + .006 * j, g) for j, m in enumerate(cv)]
                add(kick(), h0, .32); add(clap(), h0 + B4, .11 + .05 * (vi == 1)); [add(shk(q % 2), h0 + q * e / 2, .05 + .035 * (q % 2)) for q in range(8)]
                if vi == 1: [add(whistle(cv[(j * 2 + ci) % 4] + 12, .16), h0 + x, .035) for j, x in enumerate((2.5 * e, 3 * e, 3.5 * e))]
            else:                                          # night: celesta ripples, soft pad, slow bass, brushes
                add(bass(r, .9), h0, .36); add(bass(r + (12 if vi == 2 else 7), .5), h0 + 3 * e, .18)
                [add(cel(cv[j % 4] + 12 * (1 + (j > 3))), h0 + x * e / 2, .055) for j, x in enumerate((0, 2, 3, 5, 6))]
                [add(pad(m, half + .1), h0, .02 + .006 * (vi == 3)) for m in cv]
                add(brush(), h0 + B4 - .03, .10); add(brush(.12), h0 + 3 * e, .05)
                if vi == 2: add(kick(), h0, .2); [add(strum(m, .5), h0 + (2 + j) * e / 2, .08) for j, m in enumerate(cv)]
                if vi == 3: [add(np.sin(2 * np.pi * 4300 * T(.04)) * np.sin(np.pi * T(.04) / .04), h0 + B4 * 1.5 + .06 * j, .018) for j in range(3)]      # crickets
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 0
            fn = (whistle, whistle, clar, cel)[v]; g = (.8, .8, .42, 1.0)[v]; add(fn(N[m]), x, g * (.24 if with_lead else .065))
    for k, m in enumerate((74, 78, 81, 86, 83, 78, 74, 71)): add((strum if k < 4 else cel)(m, .7), k * B4 / 2 + .02, .16 if k < 4 else .11)      # intro hook: up for the day, down for the night
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(cel(m + 12, .9), st + j * .05, .06) for j, m in enumerate((62, 66, 69, 74))]
        elif kind == "shine": [add(cel(m + 12, .6), st + j * .06, .05) for j, m in enumerate((74, 76, 78, 81, 83, 86))]
        elif kind == "rise": add(slide(.45, 260 * 2 ** (a / 12), 620 * 2 ** (a / 12)), st, .05)
        elif kind == "fall": add(slide(1.1, 700, 210), st, .045)
        elif kind == "hoo":                                # owl call: hoo, hoo-hoo
            for j, (dt, d) in enumerate(((0, .2), (.28, .13), (.43, .34)) if a == 0 else ((0, .2), (.26, .36))): t = T(d); f = 392 * (1 - .06 * t / d); add((np.sin(2 * np.pi * np.cumsum(f * np.ones(len(t)) if np.isscalar(f) else f) / SR) + .06 * noise(d, 300, 900, 31)) * np.sin(np.pi * t / d) ** .7, st + dt, .15)
        elif kind == "snore": t = T(.75); add(noise(.75, 120, 420, 33 + a) * np.sin(np.pi * t / .75) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * t)), st, .15); add(slide(.4, 900, 520), st + .78, .025)
        elif kind == "tweet": [add(slide(.09, 2300 + 250 * a, 3100 + 200 * j), st + .12 * j, .045) for j in range(3)]
        elif kind == "flap": [add(noise(.16, 200, 1100, 40) * np.sin(np.pi * T(.16) / .16) ** 2, st + .2 * j, .15) for j in range(2)]
        elif kind == "buzz": t = T(.55); add(np.sign(np.sin(2 * np.pi * np.cumsum(200 + 30 * a + 22 * np.sin(2 * np.pi * 5 * t)) / SR)) * np.sin(np.pi * t / .55), st, .022)
        elif kind == "tick": add(slide(.05, 600 + 70 * a, 900 + 90 * a), st, .05)
        elif kind == "step": add(noise(.06, 200, 900, 60 + a % 3) * np.exp(-T(.06) * 45), st, .13)
        elif kind == "yawn": t = T(.8); f = 330 + 170 * np.sin(np.pi * t / .8); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .8), st, .06)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .12)
        elif kind == "crunch": [add(noise(.05, 1200, 5000, 70 + j) * np.exp(-T(.05) * 50), st + .07 * j, .12) for j in range(3)]
        elif kind == "squeak": add(slide(.09, 3000 + 400 * a, 3900), st, .03)
        elif kind == "snuffle": [add(noise(.07, 700, 2600, 80 + j) * np.sin(np.pi * T(.07) / .07), st + .11 * j, .11) for j in range(4)]
        elif kind == "wind": t = T(.8); add(noise(.8, 400, 2400, 50) * np.sin(np.pi * t / .8) ** 2, st, .10)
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

# ---------------------------------------------------------------- Olive Owl + the other neighbours (original designs)
OW, OW_D, OW_L, OW_C = (156, 106, 84), (116, 74, 66), (192, 142, 110), (255, 238, 210)
@functools.lru_cache(maxsize=120)
def owl(eyes="open", wing=None, beak=False, k=1.0):
    """480 x 480 owl, feet at y 440. eyes: open / half / shut / wide. wing: None = folded, else angle in degrees (up is positive)."""
    l = Lay((0, 0, 480, 480)); X = 240
    if wing is not None:
        for s in (-1, 1):
            sx, sy = X + s * 88, 236
            for j in (4, 3, 2, 1, 0):                      # feathers fanned from the shoulder
                a = math.radians(wing - 13 * j); L = 150 - 13 * j; dx, dy = s * math.cos(a), -math.sin(a); nx, ny = -dy, dx
                f = lambda u, v: (sx + dx * L * u + nx * v, sy + dy * L * u + ny * v); sh = [(u / 14, 31 * math.sin(math.pi * min(1, (u / 14) * .86 + .12)) ** .6) for u in range(15)]
                l.poly([f(u, v) for u, v in sh] + [f(u, -v) for u, v in sh[::-1]], (OW_D, OW, OW_L, OW, OW_D)[j])
    for s in (-1, 1): l.poly([(X + s * 118, 150), (X + s * 112, 48), (X + s * 40, 88)], OW_D); [l.ell(X + s * (44 + 22 * j), 438, 14, 12, ORANGE) for j in (-1, 0, 1)]
    l.ell(X, 300, 128, 140, OW_D); l.ell(X, 298, 122, 134, OW); l.ell(X, 162, 136, 106, OW_D); l.ell(X, 160, 130, 100, OW); l.ell(X, 330, 84, 98, OW_C)
    for r, (y, xs) in enumerate(((286, (-42, 0, 42)), (326, (-54, -18, 18, 54)), (366, (-36, 0, 36)))): [l.arc(X + x, y, 15, 10, 170, 6, OW_L) for x in xs]
    if wing is None: [l.poly([(X + s * 112, 226), (X + s * 146, 292), (X + s * 126, 392), (X + s * 92, 350), (X + s * 88, 262)], OW_D) for s in (-1, 1)]
    for s in (-1, 1): l.ell(X + s * 58, 164, 68, 70, OW_L); l.ell(X + s * 58, 164, 60, 62, OW_C)
    for s in (-1, 1):
        x = X + s * 56
        if eyes == "shut": l.arc(x, 156, 32, 25, 155, 9, INK)
        else:
            r = 46 if eyes == "wide" else 42; l.ell(x, 164, r, r, (255, 200, 50)); l.ell(x, 164, r * .62, r * .66, INK); l.ell(x - 9, 152, 11, 11, WHITE); l.ell(x + 10, 178, 5, 5, WHITE)
            if eyes == "half": l.poly([(x + (r + 4) * math.cos(math.radians(a)), 166 + (r + 6) * math.sin(math.radians(a))) for a in range(180, 361, 12)], OW_L); l.line([(x - r - 2, 166), (x + r + 2, 166)], 7, OW_D)
        l.ell(X + s * 104, 214, 17, 11, (255, 150, 150))
    if beak: l.poly([(X - 20, 192), (X + 20, 192), (X, 212)], ORANGE); l.ell(X, 220, 15, 16, (170, 40, 60)); l.poly([(X - 14, 228), (X + 14, 228), (X, 242)], ORANGE)
    else: l.poly([(X - 20, 194), (X + 20, 194), (X, 236)], ORANGE)
    return l.im.resize((int(480 * k), int(480 * k)), Image.LANCZOS)
def put_owl(img, x, base, s=1.0, eyes="open", wing=None, beak=False, ang=0, blink=0):
    if eyes == "open" and blink and (blink % 3.1) < .12: eyes = "shut"
    o = cached_scaled("owl", owl, (eyes, wing, beak), s); put(img, o, x, base - 200 * s, ang)
def flying(t, sp=9): return round((22 + 38 * math.sin(t * sp)) / 6) * 6

@functools.lru_cache(maxsize=40)
def crit(kind, fr=0):
    """300 x 300 helpers: bee, squirrel (runs to the right), bat, hedgehog (faces left)."""
    l = Lay((0, 0, 300, 300)); X = 150
    if kind == "bee":
        for s in (-1, 1): l.ell(X - 6 + s * 34, 88 + 12 * (fr if s > 0 else 1 - fr), 34, 46, (214, 240, 255))
        l.ell(X, 168, 88, 62, INK); l.ell(X, 168, 82, 56, YEL); [l.poly([(X + x, 114 + d), (X + x + 24, 113 + d), (X + x + 24, 223 - d), (X + x, 222 - d)], INK) for x, d in ((-8, 0), (-52, 12))]
        eye(l, X + 48, 152, 10); l.arc(X + 50, 170, 14, 20, 150, 5, INK); l.ell(X + 26, 182, 9, 7, PINK); [l.line([(X + 40 + 14 * j, 118), (X + 52 + 22 * j, 84)], 5, INK) for j in (0, 1)]
    elif kind == "squirrel":
        c, cd, cl = (222, 120, 56), (176, 84, 40), (255, 226, 190)
        l.ell(62, 130, 52, 74, cd); l.ell(66, 126, 45, 67, c); l.ell(44, 78, 34, 34, c); l.ell(48, 80, 17, 17, (240, 160, 100))
        for x, a in ((116, 24), (196, -22)): d = a if fr else -a; l.line([(x, 206), (x + d, 246)], 24, cd); l.line([(x + 18, 206), (x + 18 - d, 246)], 22, c)
        l.ell(154, 188, 78, 46, c); l.ell(166, 202, 54, 28, cl); l.poly([(208, 96), (214, 62), (236, 92)], cd); l.poly([(236, 96), (250, 66), (264, 104)], cd); l.ell(236, 136, 50, 46, c); l.ell(258, 150, 24, 20, cl); l.ell(280, 142, 8, 7, INK); eye(l, 244, 126, 10); l.ell(228, 152, 10, 7, PINK)
    elif kind == "bat":
        c, cd = (150, 118, 200), (110, 84, 164); u = -34 if fr else 26
        for s in (-1, 1): l.poly([(X + s * 26, 130), (X + s * 80, 96 + u), (X + s * 142, 116 + u * 1.3), (X + s * 118, 168 + u * .5), (X + s * 92, 154 + u * .3), (X + s * 66, 188), (X + s * 26, 180)], cd); l.poly([(X + s * 34, 78), (X + s * 26, 116), (X + s * 6, 104)], cd); l.poly([(X + s * 34, 80), (X + s * 38, 124), (X + s * 6, 106)], c)
        l.ell(X, 156, 46, 54, c); l.ell(X, 172, 27, 30, (206, 184, 236))
        for s in (-1, 1): eye(l, X + s * 17, 138, 9); l.ell(X + s * 32, 156, 8, 6, PINK); l.poly([(X + s * 9, 161), (X + s * 3, 161), (X + s * 6, 170)], WHITE)
        l.arc(X, 152, 11, 20, 160, 4, INK)
    elif kind == "hedgehog":
        c, cd, cl = (128, 92, 80), (92, 62, 60), (244, 214, 178)
        l.poly([(168 + (118 if j % 2 else 92) * math.cos(a), 206 + (124 if j % 2 else 98) * math.sin(a)) for j, a in ((j, math.pi + j * math.pi / 22) for j in range(23))] + [(262, 236), (80, 236)], cd); l.poly([(172 + (98 if j % 2 else 76) * math.cos(a), 210 + (100 if j % 2 else 78) * math.sin(a)) for j, a in ((j, math.pi + j * math.pi / 18) for j in range(19))] + [(240, 230), (96, 230)], c)
        [l.ell(x + (5 if (fr + i) % 2 else -5), 244, 18, 10, (206, 160, 130)) for i, x in enumerate((110, 160, 226))]; l.ell(170, 226, 88, 20, cl); l.ell(92, 196, 50, 42, cl); l.poly([(66, 170), (18, 200), (66, 226)], cl); l.ell(18, 200 + 3 * fr, 13, 12, INK); eye(l, 82, 184, 10); l.ell(112, 208, 12, 8, PINK); l.ell(122, 160, 15, 15, (206, 160, 130)); l.arc(52, 200, 14, 40, 140, 4, INK)
    return l.im.resize((300, 300), Image.BOX)
def cr(img, kind, x, y, s=1.0, fr=0, ang=0, flip=False):
    spr = cached_scaled("crit", crit, (kind, fr), s); spr = ImageOps.mirror(spr) if flip else spr; put(img, spr, x, y, ang)

def zzz(img, t, x, y, s=1.0, col=WHITE, n=3):
    d = ImageDraw.Draw(img)
    for j in range(n): q = (t * .55 + j / n) % 1; z = int((40 + 62 * q) * s * min(1, 6 * (1 - q), 6 * q + .3)); z > 8 and outlined(d, (x + (70 * q + 14 * math.sin(q * 7 + j)) * s, y - 210 * q * s), "Z", font(z, True), col, stroke=DEEP, sw=max(3, int(7 * s)), anchor="mm")

# ---------------------------------------------------------------- sky, sun, moon, land. k: 0 sunrise, 1 day, 2 sunset, 3 night
SKYC = [((120, 170, 240), (255, 214, 160)), ((86, 180, 250), (226, 246, 255)), ((150, 74, 150), (255, 150, 90)), ((22, 26, 80), (74, 80, 160))]
LANDC = [((150, 206, 140), (120, 186, 116), (92, 164, 96)), ((150, 220, 130), (116, 200, 104), (84, 178, 88)), ((160, 110, 120), (124, 82, 110), (92, 62, 98)), ((58, 80, 130), (42, 62, 112), (30, 46, 92))]
def kmix(C, k): i = min(2, int(k)); q = k - i; return [blend(a, b, q) for a, b in zip(C[i], C[i + 1])]
@functools.lru_cache(maxsize=60)
def _sky(kq): a, b = kmix(SKYC, kq / 20); im = vgrad(a, b, W, 1300); o = Image.new("RGBA", (W, H), b + (255,)); o.paste(im, (0, 0)); return o
def sky(k): return _sky(round(max(0, min(3, k)) * 20)).copy()
@functools.lru_cache(maxsize=60)
def _hills(kq, y0):
    l = Lay(); c = kmix(LANDC, kq / 20); g = max(0, 1 - abs(kq / 20 - 1.5) * 2) * .55; c = [blend(cc, w2, g) for cc, w2 in zip(c, ((214, 160, 90), (190, 130, 76), (160, 104, 66)))]
    for (dy, amp, f, p), cc in zip(((0, 46, 190, .4), (90, 38, 150, 2.4), (190, 24, 230, 4.4)), c): l.poly([(0, H)] + [(x, y0 + dy + amp * math.sin(x / f + p)) for x in range(0, W + 31, 30)] + [(W, H)], cc)
    rng = random.Random(3); [l.poly([(x - 10, y), (x - 14, y - 26), (x - 2, y - 6), (x + 2, y - 34), (x + 8, y - 6), (x + 18, y - 24), (x + 12, y)], lighter(c[2], 22)) for x, y in ((rng.uniform(20, 1060), rng.uniform(y0 + 270, H - 40)) for _ in range(34))]
    return l.im.resize((W, H), Image.BOX)
def hills(img, k, y0=1000): img.alpha_composite(_hills(round(k * 20), y0))
def sunface(img, x, y, r, t, sleepy=False):
    glows(img, [(x, y, r * 2.4, (255, 236, 150), 130)]); l = Lay((int(x - r * 1.7), int(y - r * 1.7), int(x + r * 1.7), int(y + r * 1.7)))
    for j in range(14): a = j * math.tau / 14 + t * .35; b = .13; L = r * (1.42 + .1 * math.sin(t * 5 + j * 2)); l.poly([(x + r * 1.08 * math.cos(a - b), y + r * 1.08 * math.sin(a - b)), (x + L * math.cos(a), y + L * math.sin(a)), (x + r * 1.08 * math.cos(a + b), y + r * 1.08 * math.sin(a + b))], (255, 180, 50))
    l.ell(x, y, r, r, (255, 190, 50)); l.ell(x, y, r * .93, r * .93, (255, 220, 80))
    for s in (-1, 1): l.arc(x + s * r * .36, y - r * .14, r * .15, 20, 160, r * .06, INK) if sleepy else eye(l, x + s * r * .36, y - r * .12, r * .12); l.ell(x + s * r * .58, y + r * .2, r * .13, r * .09, (255, 150, 110))
    l.arc(x, y + r * .1, r * .3, 20, 160, r * .06, INK); l.flush(img)
def moonface(img, x, y, r, t, sleepy=False):
    glows(img, [(x, y, r * 2.3, (240, 240, 255), 100)]); l = Lay((int(x - r - 6), int(y - r - 6), int(x + r + 6), int(y + r + 6))); l.ell(x, y, r, r, (226, 226, 214)); l.ell(x - r * .04, y - r * .04, r * .93, r * .93, (255, 250, 226))
    [l.ell(x + a * r, y + b * r, c * r, c * r, (236, 230, 204)) for a, b, c in ((-.5, -.55, .15), (.52, -.5, .11), (.1, .72, .13), (-.68, .42, .09), (.66, .4, .12))]
    for s in (-1, 1): l.arc(x + s * r * .3, y - r * .14, r * .13, 20, 160, r * .055, INK) if sleepy else eye(l, x + s * r * .3, y - r * .1, r * .1); l.ell(x + s * r * .5, y + r * .16, r * .11, r * .07, (255, 190, 180))
    l.arc(x, y + r * .08, r * .22, 20, 160, r * .055, INK); l.flush(img)
def stars(img, t, q=1.0, y1=1150, n=44):
    if q <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(8)
    for j in range(n):
        x, y, r = rng.uniform(20, 1060), rng.uniform(20, y1), rng.uniform(5, 13); z = eb(q * 1.6, j / n * 1.3, .3) * r * (.75 + .25 * math.sin(t * 3 + j * 2)) if q < 1 else r * (.75 + .25 * math.sin(t * 3 + j * 2))
        if z > 1.5: sparkle4(d, x, y, z, (255, 246, 200))
def clouds(img, t, c=WHITE, ys=((100, 480, 1.1, 14), (820, 620, .9, 20), (1250, 440, 1.0, 11))): d = ImageDraw.Draw(img); [cloud(d, (x + t * v * 2) % 1500 - 200, y, s, c) for x, y, s, v in ys]

# ---------------------------------------------------------------- the tree: Olive's hollow upstairs, Pip's room downstairs
WOODS = [(214, 160, 112), (196, 140, 96), (170, 116, 82), (138, 90, 70)]
@functools.lru_cache(maxsize=24)
def owl_room_bg(kq):
    k = kq / 5; dark = .0 if k < 1.6 else .28 * min(1, (k - 1.6)); m = lambda c: blend(c, (40, 34, 90), dark); l = Lay(); l.rr(0, 0, W, H, 0, m(WOODS[1]))
    for j, r in enumerate(range(1300, 120, -130)): l.ell(500, 760, r, r * .82, m(blend(WOODS[1], WOODS[0], (j % 2) * .55 + .1)))
    a, b = kmix(SKYC, k); l.ell(830, 660, 196, 196, m(WOODS[3])); l.ell(830, 660, 172, 172, blend(a, b, .5))
    l.rr(60, 610, 420, 640, 10, m(WOODS[3])); [l.rr(x, 610 - h, x + 40, 610, 6, m(c)) for x, h, c in ((90, 110, (226, 90, 96)), (134, 128, (90, 160, 230)), (178, 100, (250, 190, 60)), (222, 120, (110, 190, 110)))]; l.ell(340, 566, 42, 44, m((150, 220, 230))); l.rr(312, 510, 368, 530, 8, m((226, 90, 96)))
    l.rr(0, 1200, W, H, 0, m(WOODS[2])); l.rr(0, 1200, W, 1222, 0, m(WOODS[0])); [l.line([(x, 1240), (x + 60 * ((x % 3) - 1), H)], 7, m(WOODS[3])) for x in range(40, W, 175)]
    return l.im.resize((W, H), Image.BOX)
def nest(img, x=430, y=1150, front=True, s=1.0):
    l = Lay((int(x - 330 * s), int(y - 130 * s), int(x + 330 * s), int(y + 110 * s))); rng = random.Random(5)
    if not front: l.ell(x, y - 20 * s, 268 * s, 62 * s, (120, 84, 60)); l.flush(img); return
    l.poly([(x - 280 * s, y - 34 * s)] + [(x + 280 * s * math.cos(a), y - 20 * s + 100 * s * math.sin(a)) for a in (math.pi - j * math.pi / 24 for j in range(25))] + [(x + 280 * s, y - 34 * s)], (166, 118, 74))
    for j in range(46): u = rng.uniform(-1, 1); yy = y - 34 * s + rng.uniform(0, 96) * s * math.sqrt(max(.02, 1 - u * u)); l.line([(x + u * 262 * s - 38 * s, yy + rng.uniform(-9, 9) * s), (x + u * 262 * s + 38 * s, yy)], 7 * s, ((206, 156, 98), (140, 96, 62), (228, 184, 120))[j % 3])
    for j in range(7): leaf(l, x + (-240 + 80 * j) * s, y - 28 * s, -60 + 20 * j, 76 * s, .36, (LF, (240, 180, 70), (130, 200, 110))[j % 3])
    l.flush(img)
def owl_room(t, k, eyes="shut", wing=None, x=430, dy=0, snore=True, inn=True, s=1.0, ang=0, beak=False, draw=True):
    img = owl_room_bg(round(k * 5)).copy()
    if k > 2.2: stars_in = ImageDraw.Draw(img); [sparkle4(stars_in, 830 + a, 660 + b, 13 + 4 * math.sin(t * 4 + a), (255, 246, 200)) for a, b in ((-90, -60), (40, -100), (90, 20), (-30, 60), (-110, 70))]
    else: cloud(ImageDraw.Draw(img), 830 + 30 * math.sin(t * .6), 690, .8, blend(WHITE, (255, 190, 170), max(0, min(1, k - 1))))
    nest(img, front=False)
    if draw: put_owl(img, x, 1160 - dy, s, eyes, wing, beak, ang, t)
    nest(img)
    if draw and eyes == "shut" and snore: zzz(img, t, x + 150, 800, 1.2)
    return img

@functools.lru_cache(maxsize=24)
def pip_room_bg(kq):
    k = kq / 5; dark = 0 if k < 1.8 else .42 * min(1, (k - 1.8) / 1.2); m = lambda c: blend(c, (36, 40, 110), dark); l = Lay(); l.rr(0, 0, W, H, 0, m((255, 226, 190)))
    [l.ell(x + (y // 120 % 2) * 60, y, 12, 12, m((255, 206, 160))) for y in range(420, 1200, 120) for x in range(30, W + 60, 120)]
    a, b = kmix(SKYC, k); l.rr(700, 470, 1010, 790, 150, m(WOODS[2])); l.rr(722, 492, 988, 768, 130, blend(a, b, .5)); l.line([(855, 492), (855, 768)], 12, m(WOODS[2])); l.line([(722, 630), (988, 630)], 12, m(WOODS[2]))
    l.rr(0, 1200, W, H, 0, m((214, 150, 104))); l.rr(0, 1186, W, 1210, 0, m((240, 190, 140))); [l.line([(x, 1212), (540 + (x - 540) * 1.6, H)], 6, m((190, 126, 86))) for x in range(-300, 1500, 150)]
    l.ell(800, 1262, 250, 34, m((120, 200, 200))); l.ell(800, 1258, 200, 24, m((160, 226, 220)))
    l.rr(812, 1010, 990, 1200, 14, m(WOODS[1])); l.rr(796, 994, 1006, 1024, 10, m(WOODS[2])); l.rr(840, 1060, 962, 1120, 8, m(WOODS[0])); l.ell(901, 1090, 9, 9, m(YEL)); l.rr(893, 930, 909, 998, 4, m(WOODS[3]))
    return l.im.resize((W, H), Image.BOX)
def lamp(img, on):
    if on: glows(img, [(901, 900, 330, (255, 220, 130), 150)])
    l = Lay((800, 830, 1000, 960)); l.poly([(860, 850), (942, 850), (976, 940), (826, 940)], (255, 232, 140) if on else (190, 170, 170)); l.flush(img)
def bed(img, part, k=1, lift=0):
    m = lambda c: blend(c, (36, 40, 110), 0 if k < 1.8 else .25 * min(1, (k - 1.8) / 1.2)); l = Lay((60, 680, 780, 1300))
    if part == "back": l.rr(110, 720, 730, 1230, 70, m(WOODS[2])); l.rr(134, 746, 706, 1230, 54, m(WOODS[1])); l.poly(star_pts(420, 790, 30, .5), m(YEL)); l.rr(190, 840, 650, 1010, 66, m((255, 255, 255))); l.rr(206, 856, 634, 994, 56, m((236, 240, 255)))
    else:
        y = 1010 + lift; l.rr(120, y, 720, 1262, 46, m((60, 150, 180))); l.rr(120, y, 720, y + 66, 32, m((250, 250, 255))); [l.poly(star_pts(x, yy, 24, .5), m((255, 226, 120))) for x, yy in ((200, 1130), (330, 1190), (460, 1125), (600, 1185), (660, 1110)) if yy > y + 80]; [l.rr(x, 1236, x + 44, 1286, 10, m(WOODS[3])) for x in (120, 676)]
    l.flush(img)
def pip_room(t, k, mode="bed", x=420, hop=0, joy=False, flip=None, lampon=False, mouth=None, expr=None):
    img = pip_room_bg(round(k * 5)).copy(); d = ImageDraw.Draw(img)
    if k > 2.2: [sparkle4(d, 855 + a, 630 + b, 12 + 4 * math.sin(t * 4 + a), (255, 246, 200)) for a, b in ((-80, -60), (50, -80), (70, 60), (-60, 70))]
    lamp(img, lampon); bed(img, "back", k)
    if mode == "bed": br = 5 * math.sin(t * 2.2); draw_pip(img, 0, 420, 1204, 1.0, bob_amp=0, sway=0, flip_override=5, mouth=False, expr=expr or "calm", no_shadow=True, lift=0); bed(img, "front", k, int(br))
    elif mode == "sit": draw_pip(img, t, 420, 1130, 1.0, bob_amp=8, sway=3, flip_override=flip, mouth=mouth, expr=expr, joy=joy, no_shadow=True); bed(img, "front", k, 0)
    else: bed(img, "front", k, 0); pip(img, t, x, 1236, 1.0, flip=flip, lift=hop, joy=joy, mouth=mouth)
    return img

@functools.lru_cache(maxsize=30)
def tree_front(kq):
    """the big tree with two holes (transparent) for the rooms."""
    k = kq / 5; dk = 0 if k < 1.4 else .5 * min(1, (k - 1.4) / 1.4); m = lambda c: blend(c, (30, 34, 96), dk); l = Lay()
    for x, y, r, c in ((120, 470, 190, 1), (960, 470, 200, 1), (300, 380, 200, 0), (780, 370, 210, 0), (540, 330, 220, 0), (60, 640, 120, 1), (1020, 650, 130, 1)): l.ell(x, y, r, r, m(((104, 190, 96), (78, 164, 84))[c]))
    [l.ell(x, y, 46, 46, m((140, 214, 120))) for x, y in ((140, 400), (330, 300), (560, 260), (780, 290), (950, 400), (60, 600), (1010, 600))]
    l.poly([(178, 470), (902, 470), (890, 900), (930, 1160), (1050, 1262), (30, 1262), (150, 1160), (190, 900)], m(WOODS[3])); l.poly([(196, 470), (884, 470), (872, 900), (910, 1160), (990, 1250), (90, 1250), (170, 1160), (208, 900)], m(WOODS[2]))
    for y0, y1 in ((478, 822), (872, 1216)): l.rr(236, y0 - 14, 844, y1 + 14, 84, m(WOODS[3]))
    im = l.im.resize((W, H), Image.BOX); d = ImageDraw.Draw(im); [d.rounded_rectangle([254, y0, 826, y1], 70, fill=(0, 0, 0, 0)) for y0, y1 in ((478, 822), (872, 1216))]; return im
@functools.lru_cache(None)
def room_mask(): m = Image.new("L", (1144, 688), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 1143, 687], 144, fill=255); return m.resize((572, 344), Image.LANCZOS)
def tree_view(img, t, k, top, bottom, y=0):
    for im, y0 in ((top, 478), (bottom, 872)): r = im.crop((0, 590, 1080, 1240)).resize((572, 344), Image.LANCZOS); lay = Image.new("RGBA", (572, 344), (0, 0, 0, 0)); lay.paste(r, (0, 0), room_mask()); comp(img, lay, 254, y0 + y)
    comp(img, tree_front(round(k * 5)), 0, y)

# ---------------------------------------------------------------- "who is awake?" strip
@functools.lru_cache(None)
def face_ic(who, up):
    if who == "pip": return pip_sprite(5, False, False, False, 1.0, None, None if up else "calm").crop((62, 8, 318, 212)).resize((128, 102), Image.LANCZOS)
    return owl("open" if up else "shut").crop((92, 40, 388, 276)).resize((128, 102), Image.LANCZOS)
def strip(img, t, pw, ow, chg=()):
    l = Lay((30, 236, 1050, 366))
    for x, up in ((290, pw), (790, ow)): l.rr(x - 236, 246, x + 236, 356, 55, WHITE); l.rr(x - 228, 254, x + 228, 348, 47, (255, 206, 60) if up else (62, 70, 150))
    l.flush(img); d = ImageDraw.Draw(img); z = 1 + .25 * pulse(t, chg, .45)
    for x, up, who in ((290, pw, "pip"), (790, ow, "owl")): put(img, face_ic(who, up), x - 146, 300); outlined(d, (x + 62, 302), "AWAKE!" if up else "ASLEEP", font(int(58 * z), True), WHITE, stroke=DEEP, sw=7, anchor="mm")
def hud(img, t, s, sub, col, q, pw, ow, chg=()): headline(img, s, sub, col, q); strip(img, t, pw, ow, chg)

# ---------------------------------------------------------------- verse 1: morning
def sunrise(t):
    w = lambda i: wi(A_, 0, i); q = _sm((t - lt(A_, 0)) / 1.9); k = .15 + .85 * q; img = sky(k); stars(img, t, 0); clouds(img, t, blend((255, 214, 200), WHITE, q))
    sunface(img, 330, 1120 - 430 * q, 170, t, sleepy=q < .45); hills(img, k, 960); top = owl_room(t, 0, draw=False); small = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tree_view(small, t, .6, top, pip_room(t, .6)); s2 = small.resize((540, 960), Image.LANCZOS); comp(img, s2, 530, 594)
    hp = hop_arc(t, [w(2), w(6)], .4, 40); chk(img, t, 180, 1228, 1.0, wing=t > w(2), hop=hp); bun(img, t, 380, 1236, .85, arms="up" if t > w(6) else "down", hop=hp)
    burst2(img, t, w(2), "TWEET!", 250, 900, YEL, .8, 90, DEEP); hud(img, t, "GOOD MORNING!", "Here comes the sun", YEL, eb(t, lt(A_, 0)), False, True); return img
def flown(t):
    w = lambda i: wi(A_, 1, i); u = t - lt(A_, 1); q = _sm(u / 2.3); img = sky(1); clouds(img, t * 4); sunface(img, 170, 520, 90, t); hills(img, 1, 1040)
    l = Lay((560, 0, W, 1300)); l.poly([(1080, 300), (900, 300), (860, 900), (780, 1262), (1080, 1262)], WOODS[2]); l.ell(1000, 720, 130, 150, WOODS[3]); l.ell(1004, 724, 108, 128, (70, 46, 52)); l.poly([(1080, 860), (650, 880), (640, 905), (1080, 920)], WOODS[3]); [l.ell(x, y, r, r, c) for x, y, r, c in ((980, 420, 150, (104, 190, 96)), (880, 380, 120, (120, 204, 110)), (1060, 520, 90, (90, 176, 90)), (1050, 300, 130, (120, 204, 110)))]; [leaf(l, x, 886, a, 70) for x, a in ((680, -130), (730, -50), (800, 40))]; l.flush(img)
    x, y = lerp((-120, 900), (560, 760), q); y -= 150 * math.sin(math.pi * q); y += 14 * math.sin(t * 9); d = ImageDraw.Draw(img); [d.ellipse([a - r, b - r, a + r, b + r], fill=(255, 255, 255, 255)) for a, b, r in ((x - 230 - 70 * j, y + 40 * math.sin(t * 5 + j), 13 - 3 * j) for j in range(3))]
    put_owl(img, x, y + 200, 1.05, "half" if t > w(4) else "open", flying(t), t > w(5), -10 + 10 * q); burst2(img, t, w(5), "*yawn*", 520, 500, AQUA, 1.0, 92, DEEP)
    chk(img, t, 200, 1236, 1.1, wing=True, hop=hop_arc(t, [w(1), w(5)], .4, 40)); hud(img, t, "WELCOME HOME, OLIVE!", "She was awake all night", AQUA, eb(t, lt(A_, 1)), False, True); return img
def morning(t):
    w = lambda i: wi(A_, 2, i); out = t >= w(0) - .02; j = t - w(0); img = sky(1); clouds(img, t); hills(img, 1, 1080); q = _sm(j / .5); hp = hop_arc(t, [w(2), w(5)], .42, 90)
    pr = pip_room(t, 1, "sit" if t < w(1) else "out", x=420 + 330 * _sm((t - w(1)) / .45), hop=hp + (150 * math.sin(math.pi * min(1, max(0, (t - w(1)) / .45)))), joy=t > w(5), flip=120 if t > w(2) else 60)
    if t < w(5) - .1:
        z = 1; img = pr; burst2(img, t, w(2), "MORNING!", 420, 560, YEL, 1.1, 130, DEEP)
    else: tree_view(img, t, 1, owl_room(t, 1, "half", snore=False), pr); chk(img, t, 90, 1240, .9, wing=True, hop=hp); 
    hud(img, t, "WAKE UP, PIP!", "Time to play", ORANGE, eb(t, lt(A_, 2)), True, True, [w(0)]); return img
def goodnight(t):
    w = lambda i: wi(A_, 3, i); sl = t >= w(4) - .05; e = "shut" if sl else "half"; sq = 12 * _sm((t - w(4)) / .5); img = owl_room(t, 1, e, dy=-sq + hop_arc(t, [w(0)], .35, 26), beak=w(2) <= t < w(4), ang=6 * math.sin(t * 2) if not sl else 7, s=1.12)
    burst2(img, t, w(2), "GOOD NIGHT!", 430, 455, LAV, 1.0, 116, DEEP); hud(img, t, "SLEEP TIGHT, OLIVE!", "Many owls sleep in the day", LAV, eb(t, lt(A_, 3)), True, not sl, [w(4)]); return img

# ---------------------------------------------------------------- verse 2: daytime
def bees(t):
    w = lambda i: wi(B_, 0, i); img = sky(1); clouds(img, t); sunface(img, 900, 520, 105, t); hills(img, 1, 960); l = Lay((0, 380, W, 1300)); l.poly([(-20, 470), (560, 440), (560, 466), (-20, 520)], WOODS[3])
    for j, (rw, y) in enumerate(((70, 520), (112, 566), (134, 618), (134, 670), (108, 722), (66, 766))): l.rr(300 - rw, y - 30, 300 + rw, y + 30, 30, ((250, 190, 70), (240, 170, 50))[j % 2])
    l.line([(300, 455), (300, 500)], 12, WOODS[3]); l.ell(300, 680, 34, 36, (110, 66, 40)); [leaf(l, x, 460, a, 80) for x, a in ((60, 60), (150, 110), (470, 70), (540, -20), (400, 120))]
    [(l.line([(x, y), (x, y + 70)], 7, STEM), flower(l, x, y, 34, c)) for x, y, c in ((130, 1120, PINK), (520, 1080, WHITE), (960, 1110, LAV), (850, 1060, (255, 160, 80)))]; l.flush(img)
    hp = hop_arc(t, [w(0), w(1), w(4)], .4, 54); pip(img, t, 660, 1236, .95, flip=wave_flip(t), lift=hp, joy=t > w(4)); chk(img, t, 320, 1240, 1.05, wing=True, hop=hp)
    for j in range(5): a = t * 2.1 + j * math.tau / 5; q = _sm((t - lt(B_, 0)) / .8); x = 300 + (240 + 200 * q + 40 * j) * math.cos(a) * .8 + 130 * q; y = 660 + 190 * math.sin(a * 1.3 + j); cr(img, "bee", x, y, .5, int(t * 15) % 2, 8 * math.sin(t * 6 + j), math.sin(a) > 0)
    burst2(img, t, w(4), "BZZZ!", 640, 560, YEL, .9, 120, DEEP); hud(img, t, "DAYTIME!", "Bees are awake", YEL, eb(t, lt(B_, 0)), True, False); return img
def squirrels(t):
    w = lambda i: wi(B_, 1, i); u = t - lt(B_, 1); cam = 520 * _sm(u / 2.6); img = sky(1); clouds(img, t); off = int(cam)
    l = Lay(); l.rr(300, 0, 780, H, 0, WOODS[3]); l.rr(320, 0, 760, H, 0, WOODS[2]); [l.arc(540 + a, (y + off) % 1700 + 200, 60, 100, 250, 9, WOODS[3]) for a, y in ((-120, 200), (60, 500), (-60, 900), (120, 1200), (0, 1500))]
    for y, s in ((560, 1), (860, -1), (120, -1), (-160, 1), (1240, 1)):
        yy = y + off; x0 = 540 + s * 200
        if 200 < yy < 2000: l.poly([(x0, yy - 34), (x0 + s * 400, yy - 70), (x0 + s * 400, yy - 48), (x0, yy + 26)], WOODS[3]); [l.ell(x0 + s * (190 + a), yy - 70 + b, r, r, c) for a, b, r, c in ((60, -40, 84, (78, 164, 84)), (0, 0, 70, (104, 190, 96)), (120, 10, 78, (120, 204, 110)))]
    l.flush(img)
    for j, (x, d0, f) in enumerate(((430, 0, 0), (640, .45, 1), (530, .95, 0))): q = max(0, u - d0 * .6) / 2.2; y = 1330 - 740 * min(1, q) + 10 * math.sin(t * 20 + j); q > 0 and cr(img, "squirrel", x, y, .82, int(t * 11 + j) % 2 if q < 1 else 0, 90, bool(0))
    g = Image.new("RGBA", (W, H - 1262), (70, 44, 60, 110)); img.alpha_composite(g, (0, 1262)); hud(img, t, "UP, UP, UP!", "Squirrels are awake", ORANGE, eb(t, lt(B_, 1)), True, False); return img
def running(t):
    w = lambda i: wi(B_, 2, i); u = t - lt(B_, 2); img = sky(1); clouds(img, t * 5); sunface(img, 180, 500, 90, t); hills(img, 1, 1000); d = ImageDraw.Draw(img); sc = u * 760
    [tree(d, (x - sc * .5) % 1500 - 200, 1080, s) for x, s in ((200, .9), (800, 1.1), (1300, .8))]; l = Lay((0, 1180, W, H)); l.rr(0, 1190, W, 1290, 0, (244, 214, 156)); [l.rr((x - sc) % 1320 - 120, y, (x - sc) % 1320 - 20, y + 10, 5, (226, 188, 124)) for x, y in ((0, 1216), (260, 1262), (520, 1226), (780, 1270), (1040, 1236))]; l.flush(img)
    h1, h2, h3 = (70 * abs(math.sin(math.pi * u * 2.4 + p)) for p in (0, .9, 1.8)); puffs(img, t, [(lt(B_, 2) + .22 * j, 230 - 20 * (j % 2), 1220) for j in range(13)], .5, .5, (-260, -60))
    pip(img, t, 700 + 40 * math.sin(u * 2), 1244, .95, flip=60 if int(t * 5) % 2 else 20, lift=h1, lean=-9, joy=t > w(5), bob_amp=0); bun(img, t, 400 + 40 * math.sin(u * 2 + 1), 1244, 1.0, arms="up", hop=h2); chk(img, t, 180, 1248, .95, wing=True, hop=h3)
    [burst2(img, t, w(i), "ZOOM!", x, 640, c, .7, 110, DEEP) for i, x, c in ((3, 420, AQUA), (5, 700, PINK))]; hud(img, t, "RUN, PIP, RUN!", "We play in the day", PINK, eb(t, lt(B_, 2)), True, False); return img
def snoring(t):
    w = lambda i: wi(B_, 3, i); br = 1 + .035 * math.sin(t * 3); img = owl_room(t, 1.0, "shut", s=round(1.12 * br, 2), ang=6)
    q = _sm((t - lt(B_, 3)) / .5); chk(img, t, 1130 - 200 * q, 1238, 1.0, wing=False, hop=0); burst2(img, t, w(3) + .1, "Shhh!", 850, 940, WHITE, 1.3, 96, DEEP); burst2(img, t, w(2) - .1, "SNOOORE!", 430, 455, AQUA, 1.2, 120, DEEP); hud(img, t, "SHHH! OWL IS ASLEEP", "Who else sleeps in the day?", AQUA, eb(t, lt(B_, 3)), True, False); return img

# ---------------------------------------------------------------- verse 3: sunset
def sunset(t):
    w = lambda i: wi(C_, 0, i); q = _sm((t - lt(C_, 0)) / 2.5); k = 1 + 1.15 * q; img = sky(k); clouds(img, t, blend(WHITE, (255, 170, 170), q)); stars(img, t, max(0, q - .75) * 1.6, 700, 20); sunface(img, 540, 610 + 480 * q, 190, t, sleepy=q > .5); hills(img, k, 980)
    pip(img, t, 420, 1238, .8, flip=120 if t < w(2) else 20, lift=hop_arc(t, [w(0)], .4, 30)); bun(img, t, 690, 1238, .8, arms="up" if t < w(2) else "down"); burst2(img, t, w(6), "RED!", 800, 600, (255, 120, 90), .9, 140, DEEP)
    hud(img, t, "SUNSET!", "The day is ending", ORANGE, eb(t, lt(C_, 0)), True, False); return img
def bedtime(t):
    w = lambda i: wi(C_, 1, i); s = t >= w(5); img = pip_room(t, 2.1 if not s else 2.6, "sit" if not s else "bed", flip=95 if w(2) <= t < w(3) else 20, lampon=t < w(5) + .1, mouth=True if w(2) <= t < w(3) else False, expr="calm" if t >= w(2) else None)
    burst2(img, t, w(2), "YAAAWN!", 420, 600, AQUA, 1.0, 124, DEEP); s and zzz(img, t, 590, 800, 1.1); hud(img, t, "GOOD NIGHT, PIP!", "Time to sleep", LAV, eb(t, lt(C_, 1)), not s, False, [w(5)]); return img
def wakeup(t):
    w = lambda i: wi(C_, 2, i); up = t >= w(1); st = t >= w(4) - .05; q = _sm((t - w(4)) / .5); eyes = "shut" if not up else "half" if t < w(2) else "wide"; img = owl_room(t, 2.5, eyes, wing=round((-30 + 60 * q + 5 * math.sin(t * 7)) / 5) * 5 if st else None, dy=hop_arc(t, [w(2)], .4, 60) + 46 * q, s=1.12 + .1 * round(q, 1), beak=t > w(5), snore=t < w(1))
    burst2(img, t, w(2), "POP!", 760, 940, YEL, .7, 110, DEEP); burst2(img, t, w(5), "SO WIDE!", 540, 470, PINK, 1.0, 110, DEEP); hud(img, t, "WAKE UP, OLIVE!", "Her day starts at night", YEL, eb(t, lt(C_, 2)), False, up, [w(1)]); return img
def breakfast(t):
    w = lambda i: wi(C_, 3, i); go = _sm((t - w(3)) / .95); img = owl_room(t, 3, draw=False)
    munch = w(0) <= t < w(2) and int(t * 7) % 2 == 0; x, y = lerp((400, 1150), (830, 850), go); s = 1.05 * (1 - .62 * go); fl = t >= w(2)
    if go < .999: put_owl(img, x, y - 120 * math.sin(math.pi * go) * .5, round(s, 2), "open", flying(t, 16) if fl else None, munch, -8 * go)
    l = Lay((120, 960, 700, 1290)); l.rr(150, 1096, 670, 1130, 16, WOODS[0]); [l.rr(x_, 1126, x_ + 30, 1236, 8, WOODS[3]) for x_ in (190, 600)]; n = 6 - min(5, max(0, int((t - w(0)) / .28)))
    l.ell(410, 1080, 130, 22, (220, 236, 250)); [l.ell(340 + 28 * j, 1052 - 12 * (j % 2), 20, 20, ((150, 80, 190), (226, 70, 96))[j % 2]) for j in range(n)]; l.poly([(280, 1060), (540, 1060), (500, 1100), (320, 1100)], (110, 190, 230)); l.rr(580, 1030, 640, 1098, 12, (250, 190, 80)); l.arc(644, 1062, 18, -90, 90, 9, (250, 190, 80)); l.flush(img)
    [burst2(img, t, w(i), s_, x_, 700, c, .65, 100, DEEP) for i, s_, x_, c in ((0, "MUNCH!", 300, PINK), (1, "MUNCH!", 460, YEL))]; burst2(img, t, w(3) + .3, "WHOOSH!", 800, 1040, AQUA, .9, 120, DEEP); hud(img, t, "OWL'S BREAKFAST!", "She eats at night", PINK, eb(t, lt(C_, 3)), False, True); return img

# ---------------------------------------------------------------- verse 4: night
def moonrise(t):
    w = lambda i: wi(D_, 0, i); u = t - lt(D_, 0); q = _sm(u / 2.0); img = sky(2.6 + .4 * q); stars(img, t, min(1, .3 + q)); moonface(img, 560, 1050 - 400 * q, 190 + 18 * pulse(t, [w(4)], .5), t); hills(img, 3, 1000)
    top = owl_room(t, 3, draw=False); small = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tree_view(small, t, 3, top, pip_room(t, 3)); comp(img, small.resize((432, 768), Image.LANCZOS), -20, 744)
    put_owl(img, 830, 1110 - 40 * q + 12 * math.sin(t * 3), .8, "open", flying(t, 7), False, 6 * math.sin(t * 2), t); hud(img, t, "NIGHTTIME!", "The moon and stars are out", YEL, eb(t, lt(D_, 0)), False, True); return img
def bats(t):
    w = lambda i: wi(D_, 1, i); u = t - lt(D_, 1); img = sky(3); stars(img, t); moonface(img, 830, 560, 130, t); clouds(img, t * 2, (96, 100, 176)); hills(img, 3, 1100); put_owl(img, 480 + 90 * math.sin(u * 1.5 - .6), 1080 + 40 * math.sin(u * 2.4), 1.25, "wide" if t > w(6) else "open", flying(t, 8), w(0) <= t < w(1), 8 * math.sin(u * 1.5), t)
    for j, (x, y) in enumerate(((190, 520), (930, 850), (170, 1010), (520, 480), (880, 1090))):
        q = eb(t, w(2) + .16 * j - .1, .45); q > .02 and cr(img, "bat", x + (1 - q) * (700 if x > 500 else -500) + 34 * math.sin(t * 2.4 + j * 2), y + 26 * math.sin(t * 3.3 + j), .82, int(t * 9 + j) % 2, 6 * math.sin(t * 3 + j))
    hud(img, t, "FLAP, FLAP, FLAP!", "Bats are awake", LAV, eb(t, lt(D_, 1)), False, True); return img
def hedgehog(t):
    w = lambda i: wi(D_, 2, i); u = t - lt(D_, 2); img = sky(3); stars(img, t, 1, 800); moonface(img, 200, 520, 90, t); hills(img, 3, 900); l = Lay((0, 380, W, H)); rng = random.Random(6)
    for x, y, s, c in ((960, 1130, 1.3, (214, 72, 72)), (1040, 1180, .8, (240, 150, 70)), (70, 1150, 1.0, (214, 72, 72))): l.rr(x - 26 * s, y - 60 * s, x + 26 * s, y + 60 * s, 18, (240, 226, 214)); l.poly([(x + 100 * s * math.cos(a), y - 50 * s + 90 * s * math.sin(a)) for a in (math.pi + j * math.pi / 20 for j in range(21))], c); [l.ell(x + a * s, y + b * s, 12 * s, 12 * s, WHITE) for a, b in ((-44, -76), (4, -108), (48, -74))]
    [leaf(l, rng.uniform(20, 1060), rng.uniform(1215, 1262), rng.uniform(-40, 220), rng.uniform(50, 84), .4, c, lighter(c, 40)) for c in ((190, 104, 70), (200, 140, 70), (150, 80, 90)) for _ in range(8)]; l.flush(img)
    x = 860 - 330 * _sm(u / 2.7); sn = max(pulse(t, [w(1), w(1) + .25, w(4), w(4) + .25], .22), 0); cr(img, "hedgehog", x, 1040 + 14 * sn, 1.55, int(t * 7) % 2, 5 * sn); cr(img, "hedgehog", x + 300, 1150, .75, int(t * 9) % 2)
    for j in range(9): a = t * (1 + .1 * j) + j * 2; xx, yy = 120 + 105 * j + 30 * math.sin(a), 800 + 130 * math.sin(j * 2.2) + 40 * math.cos(a * 1.3); g = .5 + .5 * math.sin(t * 4 + j * 1.7); glows(img, [(xx, yy, 46, (255, 250, 130), 150 * g)]); ImageDraw.Draw(img).ellipse([xx - 7, yy - 7, xx + 7, yy + 7], fill=(255, 250, 170))
    [burst2(img, t, w(i), "SNUFFLE!", x_, 700, c, .85, 104, DEEP) for i, x_, c in ((1, 420, PINK), (4, 640, YEL))]; hud(img, t, "SNUFFLE, SNUFFLE!", "Hedgehogs are awake", ORANGE, eb(t, lt(D_, 2)), False, True); return img
def safe(t):
    w = lambda i: wi(D_, 3, i); z = _sm((t - w(3) + .1) / .9); img = pip_room(t, 3)
    zzz(img, t, 590, 800, 1.1)
    if z > 0:
        base = sky(3); stars(base, t); hills(base, 3, 1080); tree_view(base, t, 3, owl_room(t, 3, "open", s=1.05), img); s = 1080 / (572 + 508 * z); cx, cy = 540, 1044 - 0; sc = s
        cw, ch = W / sc, H / sc; x0 = cx - cw / 2; ty = (915 / H) * (1 - z) + (cy / H) * z; y0 = cy - ch * ty; img = base.resize((W, H), Image.BICUBIC, (max(0, x0), max(0, y0), min(W, max(0, x0) + cw), min(H, max(0, y0) + ch)))
    hearts_up(img, t, w(5), 540, 800, 1.2, 6, 3); hud(img, t, "SWEET DREAMS, PIP!", "Olive is close by", LAV, eb(t, lt(D_, 3)), False, True); return img

# ---------------------------------------------------------------- lyrics
COLW = {"sun": YEL, "up": ORANGE, "bright": YEL, "olive": PINK, "owl": PINK, "night": LAV, "pip": PIPC, "morning": YEL, "play": ORANGE, "good": LAV, "sleep": AQUA, "day": YEL, "daytime": YEL, "bees": ORANGE, "squirrels": ORANGE, "trees": LEAF, "bunny": BUNC, "run": AQUA, "snores": AQUA, "down": ORANGE, "red": (255, 110, 100), "yawning": AQUA, "bed": LAV, "wakes": YEL, "wide": PINK, "breakfast": PINK, "fly": AQUA, "outside": LEAF, "nighttime": LAV, "moon": YEL, "high": AQUA, "bats": BUNC, "sky": PIPC, "hedgehog": ORANGE, "snuffles": PINK, "ground": LEAF, "sleeping": AQUA, "safe": YEL, "sound": PINK, "me": PIPC, "you": PINK, "love": PINK, "sing": PINK}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)

# ---------------------------------------------------------------- intro + outro
def branch(img, y=1010):
    l = Lay((0, y - 140, W, y + 170)); l.poly([(-20, y - 10), (1100, y - 50), (1100, y + 40), (-20, y + 50)], WOODS[3]); l.poly([(-20, y - 2), (1100, y - 42), (1100, y + 12), (-20, y + 24)], WOODS[2]); [leaf(l, x, y + 10, a, 110) for x, a in ((60, 60), (170, 110), (900, 70), (1010, 110), (990, -50), (50, -120))]; l.flush(img)
def porch(t, k, eyes, wing=None, joy=False, hop=0, beak=False, dz=True, ang=0):
    img = sky(k); 
    if k > 2: stars(img, t); moonface(img, 890, 560, 110, t)
    else: clouds(img, t); sunface(img, 890, 560, 110, t)
    hills(img, k, 1090); branch(img, 1030); put_owl(img, 540, 1010 + 14, 1.2, eyes, wing, beak, ang, 0); 
    if eyes == "shut" and dz: zzz(img, t, 720, 640, 1.2)
    bun(img, t, 800, 1238, .8, arms="up", hop=hop); chk(img, t, 940, 1240, .8, wing=True, hop=hop); pip(img, t, 205, 1238, .92, flip=wave_flip(t), lift=hop, joy=joy); return img
def scene_intro(t):
    P, G, S_ = TITLE_T[0] - .1, TITLE_T[2] - .05, TITLE_T[3] - .05; nt = t >= G; hp = hop_arc(t, [.4, P, G, TITLE_T[5]], .4, 50)
    img = porch(t, 3 if nt else 1, "wide" if nt else "shut", wing=round((30 + 20 * math.sin(t * 8)) / 5) * 5 if nt else None, joy=nt, hop=hp, ang=0 if nt else 5 * math.sin(t * 3)); confetti(img, t, TITLE_T[5], 1.5, 28, 4, 440); d = ImageDraw.Draw(img)
    if G <= t < G + .16: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(190 * (1 - (t - G) / .16)))))
    if t < P: big_word(d, (540, 130), "WHO SLEEPS", 170, YEL); big_word(d, (540, 320), "ALL DAY?!", 180, WHITE)
    else:
        z = eb(t, P); big_word(d, (190, 140), "DAY", int(140 * z), YEL); t > TITLE_T[1] and big_word(d, (415, 150), "and", int(84 * eb(t, TITLE_T[1])), WHITE); nt and big_word(d, (760, 140), "NIGHT!", int(140 * eb(t, G)), LAV)
        if t > S_: big_word(d, (540, 325), "Sing with Pip!", int(130 * eb(t, S_)), WHITE)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
@functools.lru_cache(None)
def half_mask(): m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(W, 0), (W, H), (470, H), (640, 0)], fill=255); return m
def me_you(t):
    w = lambda i: wi("outro", 0, i); a = sky(1); clouds(a, t); sunface(a, 230, 530, 130 + 16 * pulse(t, [w(0)], .5), t); hills(a, 1, 1040); b = sky(3); stars(b, t); moonface(b, 850, 530, 120 + 16 * pulse(t, [w(4)], .5), t); hills(b, 3, 1040); a.paste(b, (0, 0), half_mask()); d = ImageDraw.Draw(a); d.line([(640, 0), (470, H)], fill=WHITE, width=12)
    h1, h2 = hop_arc(t, [w(0), w(2)], .4, 70), hop_arc(t, [w(4), w(6)], .4, 60); pip(a, t, 260, 1240, 1.0, flip=120 if t < w(3) else 60, lift=h1, joy=t < w(3)); put_owl(a, 810, 1225 - h2, 1.0, "wide" if t > w(4) else "open", 30 if w(4) <= t else None, w(4) <= t < w(5)); bun(a, t, 470, 1240, .52, arms="up", hop=h1); cr(a, "bat", 620, 830 + 20 * math.sin(t * 4), .5, int(t * 9) % 2); cr(a, "bee", 420, 800 + 20 * math.sin(t * 5), .42, int(t * 15) % 2)
    hud(a, t, "DAY OR NIGHT?", "Someone is always awake", YEL, eb(t, 18 * BAR), True, True); return a
def together(t):
    w = lambda i: wi("outro", 1, i); u = t - lt("outro", 1); k = 2.1; img = sky(k); stars(img, t, 1, 600, 16); clouds(img, t, (255, 176, 176)); sunface(img, 170, 700, 80, t, True); moonface(img, 920, 640, 80, t, False); hills(img, k, 960); hp = hop_arc(t, [w(0), w(2), w(4), w(6)], .42, 60)
    put_owl(img, 700, 1215 - hp, 1.05, "shut" if w(4) <= t < w(4) + .8 else "open", 24 if t > w(3) else None, False, 0, t); pip(img, t, 390, 1238, 1.05, flip=120, lift=hp, joy=t > w(4)); bun(img, t, 130, 1240, .82, arms="up", hop=hp); chk(img, t, 215, 1246, .7, wing=True, hop=hp); cr(img, "hedgehog", 940, 1155, .82, int(t * 7) % 2); [cr(img, "bat", x, y + 22 * math.sin(t * 3 + x), .6, int(t * 9) % 2) for x, y in ((330, 520), (740, 480))]
    hearts_up(img, t, w(4), 540, 800, 2.0, 12, 5); confetti(img, t, w(4), 1.8, 30, 3, 440); hud(img, t, "WE LOVE YOU!", "Day and night", PINK, eb(t, lt("outro", 1)), True, True); return img
def scene_outro(t):
    if t < END_T: return me_you(t) if t < lt("outro", 1) else together(t)
    hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); sl = t > DUR - .9
    img = porch(t, 1, "shut" if sl else "open" if t < DUR - 1.5 else "half", wing=(round((20 + 26 * math.sin(t * 9)) / 5) * 5) if t < DUR - 1.7 else None, joy=True, hop=hy); hearts_up(img, t, END_T + .2, 300, 800, 2.0, 8, 5); d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 330), "Do you wake in the day or night?", fit_font(d, "Do you wake in the day or night?", int(62 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm")
    outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {A_: (sunrise, flown, morning, goodnight), B_: (bees, squirrels, running, snoring), C_: (sunset, bedtime, wakeup, breakfast), D_: (moonrise, bats, hedgehog, safe)}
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

