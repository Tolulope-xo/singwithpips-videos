"""Sing with Pip #92 — "Mix the Colours! Paint with Pip!" — original colour-mixing SING-ALONG.
Paint friends Red, Yellow, Blue and White get stirred together ("Stir them, stir them!") and a white colouring-page world
fills with the new colour: orange, green, purple, pink. Original rhyme + tune (72 BPM, A minor -> C major "paint-pot tango").
Pip is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 72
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
THEMES = ["orange", "green", "purple", "pink"]
KEY = [0, 0, 2, 2]                       # semitones above A minor / C major per verse (outro stays up)
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
STIR = ["D5", "F5", "D5", "F5", "G5", "B5", "D6"]                       # the "Stir them" call climbs the same way every time
MEL_A = [["A5", "E5", "A5", "B5", "C6", "D6", "A5"], ["G#5", "G#5", "B5", "E5", "A5", "C6", "E5"], STIR, ["C6", "G5", "C6", "G5", "E6", "D6", "C6"]]
MEL_B = [["C6", "A5", "C6", "A5", "F5", "A5", "C6"], ["D6", "C6", "D6", "A5", "G#5", "B5", "E5"], STIR, ["E6", "E6", "E6", "D6", "C6", "G5", "C6"]]
MO = [["A5", "C6", "F5", "A5", "B5", "D6", "G5"], ["E6", "D6", "C6", "G5", "A5", "B5", "C6"]]
VERSES = [
    ("orange", ["Red paint goes drip, drip, drip, drop!", "Yel-low paint goes plip, plip, plop!", "Stir them, stir them, round they go!", "Or-ange! Or-ange! Look, hel-lo!"]),
    ("green", ["Yel-low jumps and Blue jumps too!", "Squish-y, squash-y, stick-y goo!", "Stir them, stir them! Have you seen?", "Green, green, green! A wig-gly green!"]),
    ("purple", ["Red and Blue roll down the hill!", "Splish and splash! They can't keep still!", "Stir them, stir them, one, two, three!", "Pur-ple! Pur-ple grapes for me!"]),
    ("pink", ["One last pot is white as snow!", "Tip it in the red, just so!", "Stir them, stir them! Do you think?", "Pink! Pink! Pink! It's pret-ty pink!"]),
]
OUTRO = ["Mix two col-ours, make one new!", "Paint a rain-bow, me and you!"]
TITLE_WORDS = ["Mix", "the", "Colours!", "Paint", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("orange", 2, 6), ("green", 6, 10), ("purple", 10, 14), ("pink", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 1.5, 2.4, 2.8, 3.1]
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
    ev = [(.05, ("rise", 0)), (TITLE_T[0] - .05, ("splat", 0)), (TITLE_T[-1], ("tada", 0))]
    for j, th in enumerate(THEMES): ev += [(w(th, 2, 0) + .42 * k, ("stir", k % 2)) for k in range(6)] + [(lt(th, 3) + .02, ("pour", 0)), (w(th, 3, 0), ("tada", j))]
    ev += [(w(A_, 0, i), ("drip", j)) for j, i in enumerate((3, 4, 5, 6))] + [(w(A_, 1, i), ("drip", j + 2)) for j, i in enumerate((3, 4, 5))] + [(w(A_, 3, 2), ("boing", 1))]
    ev += [(w(B_, 0, i), ("boing", j)) for j, i in enumerate((0, 1, 3, 4, 5))] + [(w(B_, 1, i), ("squish", 0)) for i in range(4)] + [(w(B_, 3, i), ("plink", i)) for i in (0, 1, 2, 5)]
    ev += [(w(C_, 0, 3), ("roll", 0)), (w(C_, 1, 0), ("splat", 0)), (w(C_, 1, 2), ("splat", 1))] + [(w(C_, 1, i), ("boing", i % 3)) for i in (4, 5, 6)] + [(w(C_, 2, i), ("plink", i)) for i in (4, 5, 6)] + [(w(C_, 3, 1) + .1 * k, ("drip", k)) for k in range(6)]
    ev += [(w(D_, 0, 2), ("tada", 1)), (w(D_, 1, 0), ("rise", 0)), (w(D_, 1, 2), ("pour", 0))] + [(w(D_, 3, i), ("boing", i)) for i in (0, 1, 2, 5)]
    ev += [(w("outro", 0, i), ("drip", i)) for i in (1, 2)] + [(w("outro", 0, 5), ("splat", 0)), (w("outro", 1, 0), ("rise", 0)), (w("outro", 1, 2), ("tada", 2)), (END_T, ("tada", 0)), (DUR - .5, ("drip", 0))]
    return ev

# ---------------------------------------------------------------- audio: "paint-pot tango"
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); B4 = BAR / 4; e8 = B4 / 2; s16 = B4 / 4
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
    def bass(m, d=.34): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (4 + 3 * h)) / h for h in (1, 2, 3, 4, 5)) * env(t, d, .006, .06)
    @functools.lru_cache(None)
    def accordion(m, d=.2): t = T(d); f = midi_f(m); return sum(np.sign(np.sin(2 * np.pi * f * x * t)) * .35 + np.sin(2 * np.pi * f * x * t) + .4 * np.sin(4 * np.pi * f * x * t) for x in (.996, 1.004)) * env(t, d, .018, .05)
    @functools.lru_cache(None)
    def pizz(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (11 + 5 * h)) / h for h in range(1, 7)) * env(t, d, .002)
    @functools.lru_cache(None)
    def clari(m, d=.3): t = T(d); f = midi_f(m); p = 2 * np.pi * f * t + .12 * np.sin(2 * np.pi * 5.2 * t); return (np.sin(p) + .45 * np.sin(3 * p) + .2 * np.sin(5 * p)) * env(t, d, .022, .06)
    @functools.lru_cache(None)
    def fiddle(m, d=.5): t = T(d); f = midi_f(m); p = 2 * np.pi * f * t + .22 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(1, t / .2); return sum(np.sin(h * p) / h for h in range(1, 9)) * env(t, d, .05, .09)
    @functools.lru_cache(None)
    def xylo(m, d=.3): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 20)) * np.exp(-t * 14) * env(t, d, .002)
    @functools.lru_cache(None)
    def block(f=900): t = T(.07); return np.sin(2 * np.pi * f * t) * np.exp(-t * 60)
    @functools.lru_cache(None)
    def brush(a=0): t = T(.12); return noise(.12, 3000, 9500, 21 + a) * np.sin(np.pi * t / .12)
    @functools.lru_cache(None)
    def castanet(): t = T(.05); return (np.sin(2 * np.pi * 2300 * t) + noise(.05, 2000, 6000, 5)) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def kick(): t = T(.24); return np.sin(2 * np.pi * np.cumsum(46 + 80 * np.exp(-t * 40)) / SR) * np.exp(-t * 13)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"Am": ((57, 60, 64), 45), "Dm": ((57, 62, 65), 38), "E7": ((56, 62, 64), 40), "G": ((59, 62, 67), 43), "C": ((60, 64, 67), 36), "F": ((57, 60, 65), 41)}
    VA = [["Am", "Dm"], ["E7", "Am"], ["Dm", "G"], ["C", "C"]]; VB = [["F", "Am"], ["Dm", "E7"], ["Dm", "G"], ["C", "C"]]
    bars = [["Am", "E7"], ["Dm", "G"]] + VA + VB + VA + VB + [["F", "G"], ["C", "Am"], ["F", "G"], ["C"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else -1; ln = (b - 2) % 4 if vi >= 0 else -1; k_ = KEY[vi] if vi >= 0 else (2 if b >= 18 else 0); half = BAR / 2
        if b == 21:
            for m in (48, 60, 64, 67, 72): add(accordion(m + k_, .9), t0, .05)
            add(kick(), t0, .5); [add(xylo(m + k_), t0 + .4 + .12 * j, .14) for j, m in enumerate((72, 76, 79, 84, 79, 88))]; continue
        major = ln == 3 or b >= 18                                # the new colour: tango opens into a sunny two-step
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; cv = [m + k_ for m in cv]; r += k_; h0 = t0 + ci * half
            if ln == 2:                                           # stirring: round-and-round pizzicato, no heavy beat
                [add(pizz(cv[(0, 1, 2, 1)[q % 4]] + 12 * (1 + ci), .22), h0 + q * s16, .13) for q in range(8)]
                add(bass(r, .5), h0, .3); add(bass(r + 7, .4), h0 + 2 * e8, .24); [add(brush(q % 2), h0 + q * e8, .10) for q in range(4)]
                continue
            for x, d_, g in (((0, 0, .36), (1.5, 7, .24), (2, 12, .28), (3, 7, .26)) if not major else ((0, 0, .36), (1, 12, .12), (2, 7, .3), (3, 12, .14))): add(bass(r + d_), h0 + x * e8, g)
            for q in range(4): [add(accordion(m + (12 if major else 0), .13 if not major else .1), h0 + q * e8, ((.030, .016, .026, .016) if not major else (.012, .032, .012, .032))[q]) for m in cv]
            add(kick(), h0, .4); add(kick(), h0 + 2 * e8, .24 if major else .15)
            if not major: [add(castanet(), h0 + x * e8, .09) for x in (1.5, 3, 3.25, 3.5)]
            else: [add(brush(0), h0 + x * e8, .11) for x in (1, 3)]; [add(block(700 + 250 * (q % 2)), h0 + q * e8, .07) for q in range(4)]
            if vi in (1, 3) and not major: add(fiddle(cv[2] + 12, half * .95), h0, .022); add(fiddle(cv[0] + 12, half * .95), h0, .018)
            if major and ln == 3: [add(pizz(cv[j % 3] + 24, .2), h0 + (4 + j) * s16, .08) for j in range(4)]
        if ln == 2:                                               # clarinet swirl up into the reveal
            run = (74, 76, 77, 79, 81, 83, 86, 89); [add(clari(m + k_, .1), t0 + BAR - (8 - j) * s16 / 2, .04 + .008 * j) for j, m in enumerate(run)]
    for L in LINES:
        v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 0; k_ = KEY[v] if L["theme"] in THEMES else 2; fn = (clari, xylo, accordion, fiddle)[v] if L["theme"] in THEMES else xylo; g = {clari: .6, xylo: 1.3, accordion: .28, fiddle: .32}[fn]
        for k, m in enumerate(L["mel"]): add(fn(N[m] + k_), L["bar"] * BAR + k * E * L["span"], g * (.26 if with_lead else .075))
    for x, m, d in ((0, 69, .3), (1, 68, .14), (1.5, 69, .14), (2, 76, .5), (4, 74, .14), (4.5, 72, .14), (5, 71, .3), (6, 64, .5), (8, 65, .3), (9, 69, .14), (9.5, 74, .14), (10, 77, .4), (12, 79, .14), (12.5, 77, .14), (13, 74, .2), (14, 71, .4)): add(accordion(m, d), x * e8 + .02, .085); add(fiddle(m + 12, d), x * e8 + .02, .035)   # intro hook: cheeky tango squeeze
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(xylo(m + 12), st + j * .05, .14) for j, m in enumerate((60, 64, 67, 72, 76))]
        elif kind == "drip": t = T(.13); add(np.sin(2 * np.pi * np.cumsum(420 + 90 * (a % 6) + 1100 * (t / .13) ** 2) / SR) * np.exp(-t * 22) * env(t, .13), st, .3)
        elif kind == "splat": t = T(.4); add(noise(.4, 200, 3200, 44 + a) * np.exp(-t * 15), st, .34); add(np.sin(2 * np.pi * np.cumsum(70 + 130 * np.exp(-t * 26)) / SR) * np.exp(-t * 14), st, .35)
        elif kind == "stir": t = T(.38); add(noise(.38, 500, 2600, 60 + a) * np.sin(np.pi * t / .38) ** 2, st, .10)
        elif kind == "pour": t = T(.9); add(noise(.9, 250, 1900, 50) * np.sin(np.pi * t / .9) * (.7 + .3 * np.sin(2 * np.pi * 11 * t)), st, .12)
        elif kind == "rise": add(slide(.6, 260, 760), st, .05)
        elif kind == "roll": t = T(1.3); add(noise(1.3, 60, 260, 12) * (.6 + .4 * np.sin(2 * np.pi * 6 * t)) * np.sin(np.pi * t / 1.3), st, .2)
        elif kind == "plink": add(xylo(79 + (0, 4, 7, 12, 16, 19, 12)[a % 7]), st, .16)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "squish": t = T(.34); add(noise(.34, 300, 2600, 44) * np.sin(np.pi * t / .34) * (.6 + .4 * np.sin(2 * np.pi * 16 * t)), st, .13)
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

# ---------------------------------------------------------------- paint: colours, friends, pots, swirls
CR, CY, CB, CW_ = (238, 62, 70), (255, 212, 48), (56, 132, 242), (252, 252, 255)
CO, CG, CP, CK = (255, 146, 36), (66, 188, 84), (152, 84, 214), (255, 136, 186)
PAIR = {A_: (CR, CY, CO), B_: (CY, CB, CG), C_: (CR, CB, CP), D_: (CR, CW_, CK)}
NAME = {CR: "RED", CY: "YELLOW", CB: "BLUE", CW_: "WHITE", CO: "ORANGE", CG: "GREEN", CP: "PURPLE", CK: "PINK"}
def dk(c, k=52): return darker(c, k) if c != CW_ else (176, 186, 214)
def lt_(c): return lighter(c, 60) if c != CW_ else WHITE
def blob(img, t, x, y, r, c, sx=1.0, sy=1.0, face="smile", look=0, ang=0, ph=0.0, arms=0):
    """a jelly paint friend; y = where it sits."""
    if r < 6: return
    B = int(r * 1.9); l = Lay((0, 0, 2 * B, 2 * B)); X, Y = B, B + r * .35
    f = lambda a, k: (X + k * r * sx * math.cos(a) * (1 + .03 * math.sin(3 * a + t * 6 + ph)), Y + k * r * sy * math.sin(a) * (1 + .03 * math.sin(2 * a + t * 5 + ph)) * (1 if math.sin(a) < 0 else .9))
    def body(k, col, up):
        tip = [(X - r * .34 * k, Y - r * .80 * sy * k), (X + r * .02, Y - r * (1.36 + up) * sy), (X + r * .24, Y - r * (1.52 + up) * sy), (X + r * .30 * k, Y - r * .80 * sy * k)]; l.poly(tip, col); l.ell(X + r * .22, Y - r * 1.44 * sy, r * (.10 + up), r * (.10 + up), col); l.poly([f(j * math.tau / 40, k) for j in range(40)], col)
    if arms:
        for s in (-1, 1): l.line([(X + s * r * .85 * sx, Y + r * .1), (X + s * r * 1.3 * sx, Y - r * (.45 if arms > 0 else -.3) + r * .12 * math.sin(t * 11 + s))], r * .30, dk(c)); l.line([(X + s * r * .85 * sx, Y + r * .1), (X + s * r * 1.3 * sx, Y - r * (.45 if arms > 0 else -.3) + r * .12 * math.sin(t * 11 + s))], r * .20, c)
    body(1.07, dk(c), .05); body(.99, c, 0); l.ell(X - r * .46 * sx, Y - r * .55 * sy, r * .17, r * .11, lt_(c)); l.ell(X - r * .66 * sx, Y - r * .32 * sy, r * .07, r * .07, lt_(c))
    bl = (t + .5 + ph * 1.3) % 3.3 < .12
    for s in (-1, 1):
        ex, ey = X + s * r * .33 * sx, Y - r * .12 * sy
        if face == "joy" or bl: l.arc(ex, ey + r * .1, r * .17, 200, 340, r * .075, INK)
        elif face == "dizzy": [l.arc(ex, ey, r * .16 * k, t * 500 + 90, t * 500 + 330, r * .05, INK) for k in (1, .45)]
        else: l.ell(ex, ey, r * .215, r * .25, WHITE if c != CW_ else (226, 232, 248)); l.ell(ex + r * .07 * look, ey + r * .03, r * .135, r * .165, INK); l.ell(ex + r * .07 * look - r * .05, ey - r * .04, r * .05, r * .055, WHITE)
        l.ell(X + s * r * .62 * sx, Y + r * .16 * sy, r * .12, r * .075, blend(c, (255, 120, 150), .55))
    if face in ("smile", "joy") and not bl or face == "dizzy": l.poly([(X + r * .24 * math.cos(a), Y + r * .17 * sy + r * .25 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (130, 26, 50)); l.ell(X, Y + r * .32 * sy, r * .12, r * .06, (255, 120, 140))
    else: l.ell(X, Y + r * .24 * sy, r * .11, r * .13, (130, 26, 50))
    spr = l.im.resize((2 * B, 2 * B), Image.LANCZOS)
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, center=(X, Y))
    comp(img, spr, x - X, y - (Y + r * .93 * sy if not ang else Y + r * .93))
@functools.lru_cache(None)
def pot(c, k=1.0):                                              # 460 x 460 paint pot, paint running over the rim
    l = Lay((0, 0, 460, 460)); tin = (206, 216, 236); d = (150, 162, 192)
    l.poly([(66, 110), (394, 110), (372, 430), (88, 430)], d); l.ell(230, 428, 143, 26, d); l.poly([(76, 110), (384, 110), (363, 424), (97, 424)], tin); l.ell(230, 424, 133, 22, tin); l.poly([(104, 130), (146, 130), (152, 424), (122, 424)], (236, 242, 252))
    l.rr(92, 214, 368, 340, 20, WHITE); l.ell(230, 277, 46, 46, dk(c)); l.ell(230, 277, 39, 39, c)
    l.ell(230, 108, 170, 44, d); l.ell(230, 106, 160, 37, dk(c)); l.ell(230, 109, 152, 31, c); [(l.line([(x, 128), (x, y)], 38, dk(c)), l.line([(x, 126), (x, y)], 28, c)) for x, y in ((120, 190), (172, 166), (330, 198), (288, 158))]
    l.ell(180, 100, 40, 7, lt_(c)); return l.im.resize((int(460 * k), int(460 * k)), Image.LANCZOS)
@functools.lru_cache(64)
def spoon(c, n=760):                                             # wooden spoon pointing down, 200 wide; handle top = (100, 30), bowl at the bottom
    l = Lay((0, 0, 200, n)); l.line([(100, 30), (100, n - 130)], 40, (150, 98, 54)); l.line([(100, 30), (100, n - 130)], 28, (222, 166, 104)); l.line([(94, 40), (94, n - 200)], 6, (244, 204, 148)); l.ell(100, n - 110, 84, 104, (150, 98, 54)); l.ell(100, n - 110, 76, 96, (222, 166, 104)); l.ell(100, n - 92, 66, 76, c); return l.im.resize((200, n), Image.LANCZOS)
def swirl(w, h, t, a, b, m, q, arms=3, tw=7.0, rot=1.0, s=2):
    """numpy paint swirl: two colours spiral together; q 0..1 -> the new colour wins."""
    W2, H2 = w // s, h // s; y, x = np.mgrid[0:H2, 0:W2].astype(np.float32); R = max(W2, H2) / 2; x = (x - W2 / 2) / R; y = (y - H2 / 2) / R; r = np.sqrt(x * x + y * y) + .02; th = np.arctan2(y, x)
    g = np.sin(arms * th + tw * (1 + q) * np.sqrt(r) * 1.6 - rot * t * 4.2 + .35 * np.sin(9 * r - t * 2)); f = .5 + .5 * np.tanh(5 * g); z = np.clip(1.7 * q - .35 + .35 * np.sin((arms + 1) * th + 11 * r - rot * t * 3.1), 0, 1) * min(1, q * 4)
    if q >= 1: z[:] = 1
    A, B, M = (np.array(c, np.float32) for c in (a, b, m)); col = A + (B - A) * f[..., None]; col = col + (M - col) * z[..., None]
    sh = np.exp(-((g - .55) / .12) ** 2) * (16 + 14 * (1 - z)) + np.sin(2 * (th + 4 * r) - rot * t * 4.2) * 7
    return Image.fromarray(np.clip(col + sh[..., None], 0, 255).astype(np.uint8), "RGB").resize((w, h), Image.BICUBIC).convert("RGBA")
def drops(img, t, st, x, y, cols, s=1.0, dur=.8, n=20):
    u = (t - st) / dur
    if not 0 <= u < 1: return
    l = Lay((0, 380, W, 1300)); rng = random.Random(int(st * 100) % 997)
    for j in range(n): a = j * math.tau / n + rng.uniform(-.1, .1); v = rng.uniform(280, 620) * s; px, py = x + v * math.cos(a) * u, y + v * math.sin(a) * u + 420 * s * u * u; r = rng.uniform(10, 28) * s * (1 - .75 * u); c = cols[j % len(cols)]; l.ell(px, py, r + 4, r + 4, dk(c)); l.ell(px, py, r, r, c)
    l.flush(img)
def splat(l, x, y, r, c, seed=1, n=13):                         # soft paint splat: a few uneven rounded lobes + loose droplets
    if r < 4: return
    rng = random.Random(seed * 7 + 1); K = 7; L = [(j * math.tau / K + rng.uniform(-.28, .28), rng.uniform(.12, .62), rng.uniform(.15, .24)) for j in range(K)]; P = []
    for k in range(160): a = k * math.tau / 160; P.append((x + r * math.cos(a) * (g := .80 + .05 * math.sin(3 * a + seed) + sum(A * math.exp(-((math.remainder(a - b, math.tau)) / w) ** 2) for b, A, w in L)), y + r * g * math.sin(a)))
    l.poly(P, c)
    for b, A, w in L[::2]: z = r * rng.uniform(.10, .17); d = r * (1.15 + A); l.ell(x + d * math.cos(b + .1), y + d * math.sin(b + .1), z, z * .9, c)
    if r < 300: l.ell(x - r * .3, y - r * .34, r * .16, r * .09, lighter(c, 50))

# ---------------------------------------------------------------- HUD: a colour sum instead of a shelf
def hud(img, t, s, sub, col, th, role):
    headline(img, s, sub, col, eb(t, lt(th, role))); a, b, m = PAIR[th]; d = ImageDraw.Draw(img); l = Lay((210, 226, 870, 372)); l.rr(226, 236, 854, 364, 64, WHITE); won = role == 3; stir = role == 2
    for j, (x, c) in enumerate(((318, a), (540, b), (762, m))):
        if j < 2 or won: z = 50 * (1 + (.10 * math.sin(t * 9 + j) if stir or j == 2 else 0)) * (eb(t, lt(th, 3) + .1) if j == 2 else 1); l.ell(x, 300, z + 5, z + 5, dk(c)); l.ell(x, 300, z, z, c); l.ell(x - z * .35, 300 - z * .4, z * .2, z * .14, lt_(c))
        else: l.ell(x, 300, 50, 50, (206, 214, 236)); l.ell(x, 300, 43, 43, (240, 244, 252))
    l.flush(img); [outlined(d, (x, 300), g, font(70, True), DEEP, stroke=WHITE, sw=1, anchor="mm") for x, g in ((429, "+"), (651, "="))]
    if not won: outlined(d, (762, 304), "?", font(int(66 * (1 + .12 * math.sin(t * 7))), True), PINK, stroke=DEEP, sw=6, anchor="mm")

# ---------------------------------------------------------------- places
@functools.lru_cache(None)
def _bg(k):
    rng = random.Random(4); l = Lay()
    if k == "studio":
        img = vgrad((196, 240, 236), (238, 252, 246)).convert("RGBA"); l.rr(-20, 1120, W + 20, H + 20, 0, (250, 216, 176)); [l.line([(0, y), (W, y)], 5, (236, 194, 148)) for y in range(1190, H, 92)]; l.rr(-20, 1106, W + 20, 1130, 0, WHITE)
        l.rr(60, 440, 330, 700, 26, WHITE); l.rr(78, 458, 312, 682, 16, (146, 214, 252)); l.ell(250, 520, 34, 34, (255, 226, 110)); l.line([(195, 458), (195, 682)], 12, WHITE)
        for x, y, c, n in ((880, 560, CP, 5), (960, 820, CG, 9), (150, 880, CK, 7)): splat(l, x, y, 54, blend(c, WHITE, .35), n)
    elif k == "yard":
        img = vgrad((120, 206, 255), (226, 248, 255)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s) for x, y, s in ((170, 500, 1.1), (860, 450, .9), (560, 620, .6))]
        for x in range(-10, W, 92): l.poly([(x, 1130), (x, 860), (x + 40, 820), (x + 80, 860), (x + 80, 1130)], (255, 255, 255)); l.poly([(x + 66, 1130), (x + 66, 850), (x + 80, 860), (x + 80, 1130)], (222, 230, 244))
        l.rr(-20, 930, W + 20, 962, 0, (238, 242, 250)); l.poly([(0, H)] + [(x, 1094 + 14 * math.sin(x / 90)) for x in range(0, W + 31, 30)] + [(W, H)], (150, 222, 130)); [l.poly([(x, y), (x + 9, y - 30), (x + 18, y)], (120, 200, 104)) for x, y in ((rng.uniform(0, W), rng.uniform(1130, H)) for _ in range(70))]
    elif k == "hill":
        img = vgrad((255, 214, 170), (255, 246, 222)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s, (255, 255, 250)) for x, y, s in ((820, 470, 1.1), (420, 430, .7))]
        l.poly([(0, H), (0, 900), (300, 820), (700, 880), (W, 800), (W, H)], (200, 226, 190)); l.poly([(0, H), (0, 610)] + [(x, hill_y(x)) for x in range(0, W + 31, 30)] + [(W, H)], (146, 208, 140)); [flower(l, x, hill_y(x) + dy, 17, WHITE) for x, dy in ((110, 190), (250, 250), (660, 190), (760, 120), (900, 90))]
    elif k == "pond":
        img = vgrad((255, 214, 170), (255, 246, 222)).convert("RGBA"); l.poly([(0, H), (0, 780), (260, 720), (640, 800), (W, 730), (W, H)], (146, 208, 140)); l.ell(540, 1130, 640, 250, (120, 184, 120)); l.ell(540, 1140, 610, 226, (196, 226, 250)); l.rr(-20, 1290, W + 20, H + 20, 0, (146, 208, 140)); [flower(l, x, y, 18, WHITE) for x, y in ((60, 860), (1010, 830), (240, 800), (830, 820))]
    elif k == "snow":
        img = vgrad((150, 176, 240), (226, 236, 255)).convert("RGBA"); l.poly([(0, H), (0, 860), (240, 740), (470, 850), (760, 700), (W, 840), (W, H)], (206, 220, 250)); l.poly([(0, H)] + [(x, 1060 + 26 * math.sin(x / 170)) for x in range(0, W + 31, 30)] + [(W, H)], (246, 250, 255))
        for x, y, s in ((90, 1060, 1.0), (1000, 1050, 1.15)): [l.poly([(x - 90 * s + 18 * j * s, y - 84 * j * s), (x + 90 * s - 18 * j * s, y - 84 * j * s), (x, y - 84 * j * s - 130 * s)], (236, 242, 255) if j % 2 else (190, 206, 242)) for j in range(3)]
    elif k == "table":
        img = Image.new("RGBA", (W, H), (255, 236, 200, 255)); [l.rr(x, 0, x + 90, H, 0, (255, 226, 178)) for x in range(0, W, 180)]
    l.flush(img); return img
def hill_y(x): return 640 + 560 * _sm(x / 1150)
def bg(k): return _bg(k).copy()

# ---------------------------------------------------------------- stirring: three different swirls
def smix(t, th): a = lt(th, 2); return _sm((t - a - .5) / max(.1, lt(th, 3) - a - .75))
def orbit(img, t, th, cx, cy, rx, ry, q, sp=3.1, z=80):           # the two friends ride round until they melt in
    a, b, m = PAIR[th]; k = 1 - _sm((q - .55) / .35)
    if k > .1:
        for j, c in enumerate((a, b)): g = t * sp + j * math.pi; blob(img, t, cx + rx * math.cos(g), cy + ry * math.sin(g) + z * .9, z * k, c, face="dizzy" if q > .15 else "smile", ph=j)
def stir_spoon(img, t, c, px, py, hx, hy, z=1.0):                # spoon from the bowl end (px, py) up to a hand (hx, hy)
    a = math.degrees(math.atan2(px - hx, py - hy)); D = max(160, math.hypot(px - hx, py - hy)); L = D + 20; s = spoon(c, max(330, int((L / z + 110) // 12 * 12))); s = s.resize((int(200 * z), int(s.height * z)), Image.LANCZOS); ux, uy = math.sin(math.radians(a)), math.cos(math.radians(a)); k = s.height / 2 - 110 * z; put(img, s, px - ux * k, py - uy * k, a)
def s_pot(t, th, tag, n_helpers=0):                              # V1 + V3: looking down into the round pot
    a, b, m = PAIR[th]; q = smix(t, th); img = bg("table"); cx, cy, R = 540, 780, 400; l = Lay((60, 340, 1020, 1270)); l.ell(cx, cy + 20, R + 46, R + 46, (214, 184, 140)); l.ell(cx, cy, R + 42, R + 42, (150, 162, 192)); l.ell(cx, cy, R + 32, R + 32, (226, 233, 246)); l.flush(img)
    s = swirl(2 * R, 2 * R, t, a, b, m, q, 3 if th == A_ else 5, 7 if th == A_ else 4, 1 if th == A_ else -1); mk = Image.new("L", (4 * R, 4 * R), 0); ImageDraw.Draw(mk).ellipse([4, 4, 4 * R - 4, 4 * R - 4], fill=255); img.paste(s, (cx - R, cy - R), mk.resize((2 * R, 2 * R), Image.LANCZOS)); orbit(img, t, th, cx, cy - 20, 220, 220, q, 3.1 if th == A_ else -3.1); g = t * 4.2
    c = blend(blend(a, b, .5), m, q)
    if not n_helpers: stir_spoon(img, t, c, cx + 150 * math.cos(g), cy + 90 * math.sin(g), 660, 1075, .80); chk(img, t, 120, 1250, 1.15, True); pip(img, t, 770, 1256, .84, flip=60 + 30 * math.sin(g), joy=q > .8, lean=5 * math.sin(g)); bun(img, t, 985, 1250, .74, "up")
    else:
        for j, (hx, hy) in enumerate(((190, 1090), (540, 1120), (900, 1090))): z = mix(t, wi(th, 2, 0) + .12 * j, .2); z > .05 and stir_spoon(img, t, c, cx + (j - 1) * 170 + 70 * math.cos(g + j), cy + 60 + 70 * math.sin(g + j), hx, hy, .72 * z)
        bun(img, t, 170, 1250, 1.0, "up"); pip(img, t, 540, 1256, .84, flip=75, lean=5 * math.sin(g)); chk(img, t, 920, 1250, 1.35, True)
        for j, i in enumerate((4, 5, 6)): burst2(img, t, wi(th, 2, i), str(j + 1), (250, 540, 830)[j], 700, (CR, YEL, CB)[j], .9, 250, DEEP)
    hud(img, t, "STIR, STIR, STIR!", tag, YEL if th == A_ else (206, 160, 255), th, 2); return img
def s_ride(t):                                                   # V2: whole screen is paint, Pip surfs the brush
    a, b, m = PAIR[B_]; q = smix(t, B_); img = swirl(W, H, t, a, b, m, q, 4, 10, 1.1, 3); orbit(img, t, B_, 540, 760, 360, 250, q, 2.6, 105); g = t * 2.6 + math.pi / 2; x, y = 480 + 130 * math.cos(g), 900 + 90 * math.sin(g); l = Lay((0, 380, W, 1300)); an = -8 + 6 * math.sin(t * 5); u = lambda k, v=0: (x + k * math.cos(math.radians(an)) - v * math.sin(math.radians(an)), y + 150 + k * math.sin(math.radians(an)) + v * math.cos(math.radians(an)))
    l.line([u(-330), u(130)], 46, (150, 60, 60)); l.line([u(-330), u(130)], 34, (236, 92, 92)); l.poly([u(110, -34), u(200, -44), u(200, 44), u(110, 34)], (206, 216, 236)); l.poly([u(196, -46), u(330, -62), u(420, 6), u(330, 62), u(196, 46)], dk(m)); l.poly([u(198, -38), u(326, -53), u(404, 6), u(326, 53), u(198, 38)], blend(a, m, q)); l.flush(img); pip(img, t, x - 70, y + 138, .86, flip=95, lean=8 * math.sin(t * 5), no_shadow=True, joy=q > .7); d = ImageDraw.Draw(img)
    hud(img, t, "STIR, STIR, STIR!", "What colour will it be?", YEL, B_, 2); return img
def s_heart(t):                                                  # V4: a heart-shaped bowl
    a, b, m = PAIR[D_]; q = smix(t, D_); img = bg("snow"); K = 900; P = [(450 + 25.5 * 16 * math.sin(u) ** 3, 420 - 25.5 * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))) for u in (j * math.tau / 90 for j in range(90))]; z = 1 + .03 * math.sin(t * 8); S = lambda k: [(450 + (x - 450) * k, 440 + (y - 440) * k) for x, y in P]
    l = Lay((0, 0, K, K)); l.poly(S(1.08), (150, 162, 192)); l.poly(S(1.05), (236, 241, 250)); c = l.im.resize((K, K), Image.LANCZOS); mk = Image.new("L", (K * 2, K * 2), 0); ImageDraw.Draw(mk).polygon([(x * 2, y * 2) for x, y in S(.97)], fill=255); c.paste(swirl(K, K, t, a, b, m, q, 2, 9, -1), (0, 0), mk.resize((K, K), Image.LANCZOS)); c = c.resize((int(K * z), int(K * z)), Image.BILINEAR); put(img, c, 540, 810); orbit(img, t, D_, 540, 720, 210, 130, q, -3.0, 84); g = -t * 4; cc = blend(blend(a, b, .5), m, q)
    stir_spoon(img, t, cc, 540 + 120 * math.cos(g), 760 + 80 * math.sin(g), 760, 1130, .8); pip(img, t, 800, 1256, .86, flip=70 + 20 * math.sin(g), expr=None, lean=-4); bun(img, t, 200, 1250, 1.0, "hold"); chk(img, t, 440, 1254, 1.0); d = ImageDraw.Draw(img)
    for j, (x, y) in enumerate(((120, 560), (960, 560), (300, 1010))): z2 = eb(t, wi(D_, 2, 4 + j)); z2 > .1 and outlined(d, (x, y + 12 * math.sin(t * 5 + j)), "?", font(int(130 * z2), True), YEL, stroke=DEEP, sw=10, anchor="mm")
    hud(img, t, "STIR, STIR, STIR!", "Red and white make...?", CK, D_, 2); return img

# ---------------------------------------------------------------- the reveal: a white colouring page fills with the new colour
def lineart(img):
    g = img.convert("RGB").filter(ImageFilter.GaussianBlur(1.2)).convert("L").filter(ImageFilter.FIND_EDGES); g = g.point(lambda v: 255 - min(150, v * 5 if v > 5 else 0)).filter(ImageFilter.MinFilter(3)); ImageDraw.Draw(g).rectangle([0, 0, W - 1, H - 1], outline=255, width=8); return Image.merge("RGB", (g, g, g)).convert("RGBA")
def fill_in(img, t, th):
    """paint pours down over the page with a drippy edge."""
    q = (t - lt(th, 3) - .05) / 1.0; m = PAIR[th][2]
    if q >= 1: return img
    f = lambda x, o: -260 + 2250 * max(0, q) ** 1.15 + 110 * math.sin(x / 74 + 1) * abs(math.sin(x / 190)) + 60 * math.sin(x / 41 + 2) + o; mk = Image.new("L", (W // 2, H // 2), 0); d = ImageDraw.Draw(mk); d.polygon([(0, -400)] + [(x / 2, f(x, 0) / 2) for x in range(0, W + 9, 8)] + [(W / 2, -400)], fill=255); out = lineart(img); e = mk.resize((W, H), Image.BILINEAR); mk2 = Image.new("L", (W // 2, H // 2), 0); ImageDraw.Draw(mk2).polygon([(0, -400)] + [(x / 2, f(x, 90) / 2) for x in range(0, W + 9, 8)] + [(W / 2, -400)], fill=255); out.paste(Image.new("RGBA", (W, H), m + (255,)), (0, 0), mk2.resize((W, H), Image.BILINEAR)); out.paste(img, (0, 0), e); return out
@functools.lru_cache(None)
def fox(arm=0):                                                   # 620 x 720, arm 0..3 = wave position
    l = Lay((0, 0, 620, 720)); o, o2, d, cr = (255, 150, 44), (255, 178, 82), (206, 98, 18), (255, 246, 228)
    T = quad((420, 640), (640, 660), (640, 420), (540, 350), 20); [l.ell(x, y, 62 - 26 * abs(j / 20 - .45) * 1.5, 62 - 26 * abs(j / 20 - .45) * 1.5, d) for j, (x, y) in enumerate(T)]; [l.ell(x, y, 54 - 26 * abs(j / 20 - .45) * 1.5, 54 - 26 * abs(j / 20 - .45) * 1.5, o if j < 15 else cr) for j, (x, y) in enumerate(T)]
    l.ell(300, 560, 150, 156, d); l.ell(300, 560, 142, 148, o); l.ell(300, 584, 92, 112, cr); [l.ell(300 + s * 74, 700, 58, 22, d) for s in (-1, 1)]
    an = math.radians(-150 + 14 * arm); ax, ay = 190, 500; l.line([(ax, ay), (ax + 190 * math.cos(an), ay + 190 * math.sin(an))], 66, d); l.line([(ax, ay), (ax + 190 * math.cos(an), ay + 190 * math.sin(an))], 52, o); l.ell(ax + 196 * math.cos(an), ay + 196 * math.sin(an), 34, 34, d); l.line([(420, 510), (440, 610)], 62, d); l.line([(420, 510), (440, 610)], 50, o)
    for s in (-1, 1): l.poly([(300 + s * 60, 190), (300 + s * 190, 40), (300 + s * 196, 270)], d); l.poly([(300 + s * 84, 190), (300 + s * 180, 66), (300 + s * 182, 250)], o); l.poly([(300 + s * 120, 180), (300 + s * 168, 108), (300 + s * 166, 220)], (120, 60, 40))
    l.ell(300, 300, 206, 168, d); l.ell(300, 300, 198, 160, o); [l.ell(300 + s * 104, 356, 92, 82, cr) for s in (-1, 1)]; l.ell(300, 392, 66, 60, cr); l.ell(300, 180, 60, 26, o2)
    for s in (-1, 1): l.ell(300 + s * 84, 292, 25, 30, INK); l.ell(300 + s * 84 - 8, 280, 9, 10, WHITE); l.ell(300 + s * 142, 346, 26, 16, (255, 150, 140))
    l.ell(300, 352, 27, 20, INK); l.poly([(300 + 38 * math.cos(a), 384 + 40 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (140, 34, 50)); l.ell(300, 410, 18, 9, (255, 130, 150)); return l.im.resize((620, 720), Image.LANCZOS)
@functools.lru_cache(None)
def _orange_bg():
    img = vgrad((255, 190, 92), (255, 232, 176)).convert("RGBA"); l = Lay(); l.ell(820, 620, 150, 150, (255, 158, 60)); l.ell(820, 620, 138, 138, (255, 206, 104)); l.poly([(0, H), (0, 900), (260, 830), (620, 920), (W, 840), (W, H)], (246, 164, 78)); l.poly([(0, H)] + [(x, 1080 + 18 * math.sin(x / 150)) for x in range(0, W + 31, 30)] + [(W, H)], (226, 122, 48))
    l.line([(140, 1110), (150, 700)], 64, (176, 96, 44)); [l.ell(x, y, 110, 100, (240, 150, 60)) for x, y in ((60, 640), (160, 560), (260, 650), (150, 690))]
    for x, y in ((50, 620), (150, 540), (250, 640), (130, 690), (210, 730)): l.ell(x, y, 36, 36, (206, 98, 18)); l.ell(x, y, 31, 31, CO); l.ell(x - 10, y - 11, 8, 6, (255, 216, 150))
    for x in (930, 1020): l.poly([(x - 34, 1130), (x + 34, 1130), (x, 1250)], (206, 98, 18)); l.poly([(x - 27, 1133), (x + 27, 1133), (x, 1236)], CO); [l.line([(x, 1130), (x + dx, 1070)], 15, (232, 176, 60)) for dx in (-26, 0, 26)]
    l.flush(img); return img
@functools.lru_cache(None)
def _green_bg():
    img = vgrad((176, 236, 170), (232, 252, 220)).convert("RGBA"); l = Lay(); l.poly([(0, H), (0, 880), (300, 780), (660, 900), (W, 800), (W, H)], (140, 216, 130)); l.poly([(0, H)] + [(x, 1076 + 18 * math.sin(x / 150)) for x in range(0, W + 31, 30)] + [(W, H)], (84, 180, 88))
    for x, y, a, n in ((-20, 520, 20, 300), (-20, 660, -10, 260), (1100, 500, 160, 320), (1100, 680, 190, 260), (0, 420, 50, 240), (1080, 400, 130, 240)): leaf(l, x, y, a, n, .46, (70, 176, 82), (150, 226, 130))
    for x, s in ((150, 1), (930, 1.1)): l.line([(x, 1100), (x, 940)], 15, (52, 140, 66)); [l.ell(x + 34 * s * math.cos(a), 920 + 34 * s * math.sin(a), 30 * s, 30 * s, (46, 150, 66)) for a in (0, 2.1, 4.2)]; [l.ell(x + 34 * s * math.cos(a), 920 + 34 * s * math.sin(a), 24 * s, 24 * s, (110, 212, 100)) for a in (0, 2.1, 4.2)]
    l.flush(img); return img
@functools.lru_cache(None)
def _purple_bg():
    img = vgrad((196, 160, 246), (240, 224, 255)).convert("RGBA"); l = Lay(); l.poly([(0, H), (0, 800), (200, 700), (460, 850), (800, 690), (W, 800), (W, H)], (176, 138, 232)); l.poly([(0, H)] + [(x, 1076 + 18 * math.sin(x / 150)) for x in range(0, W + 31, 30)] + [(W, H)], (138, 92, 204)); rng = random.Random(6)
    for j in range(15): x = 30 + 74 * j; h = rng.uniform(90, 190); l.line([(x, 1110), (x, 1110 - h)], 9, (104, 70, 170)); [l.ell(x + (7 if k % 2 else -7), 1110 - h + 16 * k, 13, 12, (206, 160, 255)) for k in range(6)]
    l.flush(img); return img
@functools.lru_cache(None)
def _pink_bg():
    img = vgrad((255, 186, 214), (255, 234, 242)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s, (255, 246, 250)) for x, y, s in ((200, 500, 1.2), (850, 470, 1.0), (520, 600, .7))]; l = Lay(); l.poly([(0, H), (0, 850), (300, 770), (640, 870), (W, 780), (W, H)], (255, 166, 202)); l.poly([(0, H)] + [(x, 1076 + 18 * math.sin(x / 150)) for x in range(0, W + 31, 30)] + [(W, H)], (244, 124, 174))
    for x in (90, 985): l.line([(x, 1100), (x, 800)], 34, (206, 110, 140)); [l.ell(x + dx, 760 + dy, 84, 78, c) for dx, dy, c in ((-60, 30, (255, 150, 192)), (60, 30, (255, 150, 192)), (0, -50, (255, 176, 208)))]; [flower(l, x + dx, 750 + dy, 20, (255, 236, 244)) for dx, dy in ((-60, 20), (50, 50), (0, -50))]
    l.flush(img); return img
def r_orange(t):
    w = lambda i: wi(A_, 3, i); img = _orange_bg().copy(); up = _sm((t - w(1) + .25) / .5); hp = hop_arc(t, [w(2), w(3)], .42, 40); k = int((math.sin(t * 13) + 1) * 1.99); f = fox(k); z = .98; f = cached_scaled("fox", fox, (k,), z); shadow(img, 470, 1150, 340); comp(img, f, 470 - f.width / 2, 1150 - f.height - hp + 330 * (1 - up) * 0); img = fill_in(img, t, A_)
    drops(img, t, w(0), 540, 760, [CO, (255, 190, 90)]); chk(img, t, 130, 1254, 1.1, True, hp); pip(img, t, 850, 1256, .90, flip=wave_flip(t) if t > w(3) else 100, joy=t > w(3), lift=hp)
    sound_bubble(img, t, w(3) - .05, "Hello!", 690, 470, CO, 1.3, 92); hud(img, t, "ORANGE!", "A bright orange fox", CO, A_, 3); return img
def r_green(t):
    w = lambda i: wi(B_, 3, i); img = _green_bg().copy(); l = Lay((0, 380, W, 1300)); wg = 1 + 1.1 * mix(t, w(3)); P = []
    for j in range(8): x = 190 + 88 * j; P.append((x, 900 - (26 + 20 * wg) * math.sin(t * 7 * 1.0 - j * .9) - 90 * max(0, (j - 5) / 2) ** 2, 78 + (22 if j == 7 else 0)))
    for x, y, r in P[:-1]: [l.line([(x + s * 24, y + r * .7), (x + s * 26 + 8 * math.sin(t * 12 + x), y + r + 26)], 20, (40, 124, 56)) for s in (-1, 1)]
    for j, (x, y, r) in enumerate(P): l.ell(x, y, r + 7, r + 7, (36, 124, 54)); l.ell(x, y, r, r, (74, 196, 88) if j % 2 else (128, 222, 100)); l.ell(x - r * .3, y - r * .45, r * .26, r * .16, (190, 246, 160))
    x, y, r = P[-1]; [(l.line(quad((x + s * 30, y - r + 6), (x + s * 36, y - r - 40), (x + s * 50, y - r - 70), (x + s * 70 + 8 * math.sin(t * 9), y - r - 80), 8), 11, (36, 124, 54)), l.ell(x + s * 70 + 8 * math.sin(t * 9), y - r - 82, 17, 17, YEL)) for s in (-1, 1)]
    for s in (-1, 1): l.ell(x + s * 36, y - 10, 24, 28, WHITE); l.ell(x + s * 36 + 4, y - 6, 15, 18, INK); l.ell(x + s * 36, y - 13, 5, 6, WHITE); l.ell(x + s * 66, y + 28, 15, 10, (255, 160, 150))
    l.poly([(x + 32 * math.cos(a), y + 30 + 32 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (20, 84, 40)); l.flush(img); img = fill_in(img, t, B_); hp = hop_arc(t, [w(0), w(1), w(2)], .4, 55)
    bun(img, t, 160, 1254, .9, "up", hp); pip(img, t, 540, 1256, .78, flip=120, lift=hp, lean=8 * math.sin(t * 9) * mix(t, w(4)), joy=t > w(4)); chk(img, t, 900, 1254, 1.25, True, hp)
    burst2(img, t, w(4), "WIGGLE!", 540, 560, YEL, 1.0, 140, DEEP); hud(img, t, "GREEN!", "A wiggly caterpillar", (150, 240, 120), B_, 3); return img
GR = [(x, y) for y, n in enumerate((5, 6, 5, 4, 3, 2, 1)) for x in [j - (n - 1) / 2 for j in range(n)]]
def r_purple(t):
    w = lambda i: wi(C_, 3, i); img = _purple_bg().copy(); l = Lay((0, 380, W, 1300)); sw = 10 * math.sin(t * 2.6); l.line([(540, 380), (540 + sw * .3, 480)], 30, (104, 70, 170)); leaf(l, 540, 440, 155, 230, .5, (176, 120, 236), (222, 190, 255)); leaf(l, 540, 440, 25, 230, .5, (176, 120, 236), (222, 190, 255))
    for j, (gx, gy) in enumerate(GR): x, y = 540 + gx * 92 + sw * (1 + gy) * .5, 520 + gy * 74; r = 52 + 5 * math.sin(t * 7 + j); l.ell(x, y, r + 6, r + 6, (84, 36, 140)); l.ell(x, y, r, r, CP if (j % 3) else (176, 104, 232)); l.ell(x - 17, y - 19, 13, 10, (226, 190, 255))
    for s in (-1, 1): l.ell(540 + s * 46 + sw * 2, 690, 25, 29, WHITE); l.ell(540 + s * 46 + sw * 2, 694, 15, 19, INK); l.ell(540 + s * 46 + sw * 2 - 5, 686, 5, 6, WHITE)
    l.poly([(540 + sw * 2 + 36 * math.cos(a), 742 + 34 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (84, 20, 70)); l.flush(img); img = fill_in(img, t, C_); hp = hop_arc(t, [w(2), w(4)], .42, 50); l = Lay((0, 380, W, 1300))
    for j, (x0, tx, ty) in enumerate(((430, 170, 905), (540, 400, 905), (650, 905, 1000))):
        u = (t - w(1) - .3 - .25 * j) / .5
        if 0 < u < 1.4: k = min(1, u); x, y = x0 + (tx - x0) * k, 900 + (ty - 900) * k - 160 * math.sin(math.pi * k); u < 1.15 and (l.ell(x, y, 42, 42, (84, 36, 140)), l.ell(x, y, 36, 36, CP), l.ell(x - 12, y - 13, 9, 7, (226, 190, 255)))
    bun(img, t, 170, 1254, 1.05, "up", hp); pip(img, t, 400, 1256, .84, flip=110, mouth=True if t > w(2) else None, lift=hp, joy=t > w(4)); chk(img, t, 905, 1254, 1.45, True, hp); l.flush(img)
    burst2(img, t, w(4), "YUM!", 800, 920, YEL, 1.0, 140, DEEP); hud(img, t, "PURPLE!", "A big bunch of grapes", (216, 170, 255), C_, 3); return img
@functools.lru_cache(None)
def pig(up=False):                                                # 420 x 520
    l = Lay((0, 0, 420, 520)); p, d, q = (255, 158, 196), (214, 92, 140), (255, 198, 220); [l.ell(210 + s * 62, 496, 42, 20, d) for s in (-1, 1)]; l.ell(210, 380, 130, 122, d); l.ell(210, 380, 123, 115, p); l.ell(210, 398, 78, 84, q)
    for s in (-1, 1): e = (210 + s * 176, 250) if up else (210 + s * 150, 420); l.line([(210 + s * 110, 340), e], 50, d); l.line([(210 + s * 110, 340), e], 38, p); l.poly([(210 + s * 60, 90), (210 + s * 150, 30), (210 + s * 156, 150)], d); l.poly([(210 + s * 76, 92), (210 + s * 142, 48), (210 + s * 145, 138)], q)
    l.ell(210, 190, 150, 130, d); l.ell(210, 190, 143, 123, p); l.ell(210, 220, 62, 44, d); l.ell(210, 219, 56, 38, q)
    for s in (-1, 1): l.ell(210 + s * 20, 220, 9, 14, d); l.ell(210 + s * 70, 156, 19, 23, INK); l.ell(210 + s * 70 - 6, 147, 7, 8, WHITE); l.ell(210 + s * 104, 212, 21, 13, (255, 110, 150))
    l.poly([(210 + 30 * math.cos(a), 268 + 26 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (150, 34, 70)); return l.im.resize((420, 520), Image.LANCZOS)
def r_pink(t):
    w = lambda i: wi(D_, 3, i); img = _pink_bg().copy(); hp = [hop_arc(t, [w(j), w(5)], .42, 90) for j in range(3)]
    for j, (x, z, gy) in enumerate(((210, .9, 1060), (540, 1.15, 1040), (870, .9, 1060))): u = t > w(j); s = cached_scaled("pig", pig, (u,), z); shadow(img, x, gy, 250 * z); a = 7 * math.sin(t * 7 + j) if t > w(3) else 0; put(img, s, x, gy - s.height / 2 - hp[j], a)
    img = fill_in(img, t, D_); h2 = hop_arc(t, [w(3), w(5)], .42, 50); bun(img, t, 170, 1254, .85, "up", h2); pip(img, t, 540, 1256, .68, flip=120, joy=t > w(3), lift=h2, lean=6 * math.sin(t * 7)); chk(img, t, 900, 1254, 1.15, True, h2); hearts_up(img, t, w(3), 540, 900, 1.6, 12, 4, (255, 90, 150)); hud(img, t, "PINK!", "Three dancing piglets", (255, 160, 200), D_, 3); return img

# ---------------------------------------------------------------- verses: meeting the paint friends
def drip_shot(t, role):
    w = lambda i: wi(A_, role, i); c = (CR, CY)[role]; img = bg("studio"); side = (-1, 1)[role]; X = 540; lip = 540 + side * 0; D = [w(i) for i in ((3, 4, 5, 6) if role == 0 else (3, 4, 5))]; tilt = mix(t, w(0), .5); hx = 540 - side * -190
    p = pot(c); put(img, p, 540 + side * 200, 590, side * (18 + 66 * tilt)); l = Lay((120, 380, 960, 1290)); l.ell(540, 1236, 262, 40, (226, 190, 150)); n = sum(t > d + .3 for d in D); lv = 60 + (56 * (n if role == 0 else 4) + (70 * n if role else 0)) * .62
    l.poly([(280, 890), (800, 890), (740, 1230), (340, 1230)], (150, 190, 226)); l.poly([(292, 896), (788, 896), (731, 1222), (349, 1222)], (226, 244, 255)); yt = 1222 - lv; f = lambda y: 57 * (1222 - y) / 326
    l.poly([(349 - f(yt), yt + 7 * math.sin(t * 9)), (731 + f(yt), yt - 7 * math.sin(t * 9)), (731, 1222), (349, 1222)], CR if role == 0 else CR)
    if role: y2 = 1222 - 60 - 56 * 4 * .62; l.poly([(349 - f(yt), yt + 7 * math.sin(t * 9)), (731 + f(yt), yt - 7 * math.sin(t * 9)), (731 + f(y2), y2 + 8 * math.sin(t * 7)), (540, y2 - 10 * math.sin(t * 7)), (349 - f(y2), y2)], CY)
    for d in D:
        u = (t - d + .02) / .32
        if 0 <= u < 1: y = 660 + (yt - 660) * u * u; l.ell(540, y, 40, 46, dk(c)); l.poly([(503, y - 12), (540, y - 96), (577, y - 12)], dk(c)); l.ell(540, y, 33, 39, c); l.poly([(510, y - 12), (540, y - 78), (570, y - 12)], c); l.ell(528, y - 8, 8, 12, lt_(c))
        v = (t - d - .3) / .4
        if 0 <= v < 1: [l.ell(540 + s * 150 * v, yt - 130 * math.sin(math.pi * v), 15 * (1 - v * .5), 15 * (1 - v * .5), c) for s in (-1, -.4, .4, 1)]
    l.flush(img); pk = eb(t, D[-1] + .3, .35)
    if pk > .05: blob(img, t, 540 if not role else 640, yt + 46, 96 * pk, c, face="joy" if t > D[-1] + .9 else "smile", arms=1, ph=1)
    if role: blob(img, t, 440, yt + 46, 92, CR, look=1 if t < D[-1] else 0, face="smile" if t < D[-1] + .4 else "joy")
    l = Lay((260, 860, 820, 1260)); l.line([(286, 892), (794, 892)], 16, (190, 222, 246)); l.line([(330, 940), (378, 1180)], 18, WHITE); l.flush(img); hp = hop_arc(t, D, .36, 46)
    pip(img, t, 170 if not role else 910, 1256, .84, flip=70 if t < D[0] else wave_flip(t), lift=hp, joy=t > D[-1]); (chk if not role else bun)(img, t, 930 if not role else 150, 1252, 1.2 if not role else .95, t > D[0] if not role else "up", hp)
    [burst2(img, t, d, s, 300 if j % 2 else 800, 720, c, .55, 96, DEEP) for j, (d, s) in enumerate(zip(D, ("DRIP!", "DRIP!", "DRIP!", "DROP!") if not role else ("PLIP!", "PLIP!", "PLOP!")))]
    hud(img, t, ("HERE COMES RED!", "HERE COMES YELLOW!")[role], ("Drip, drip, drip, drop!", "Plip, plip, plop!")[role], (255, 110, 110) if not role else YEL, A_, role); return img
def b_jump(t):
    w = lambda i: wi(B_, 0, i); img = bg("yard"); J1, J2 = [w(0), w(1)], [w(3), w(4)]; J = [w(5)]; h1 = hop_arc(t, J1, .55, 330) + hop_arc(t, J, .6, 330); h2 = hop_arc(t, J2, .55, 330) + hop_arc(t, J, .6, 330); dip = 40 * pulse(t, [a + .42 for a in J1 + J2 + J], .25); l = Lay((40, 980, 1040, 1290)); l.ell(540, 1262, 420, 22, (120, 196, 106)); [l.line([(x, 1120), (x + dx, 1250)], 22, (110, 120, 170)) for x, dx in ((170, -20), (910, 20), (400, 0), (680, 0))]
    l.ell(540, 1110, 440, 66, (90, 100, 160)); l.ell(540, 1104, 424, 56, (250, 150, 60)); l.ell(540, 1102, 376, 42, (60, 66, 110)); l.flush(img)
    for x, h, c, on, k in ((330, h1, CY, lt(B_, 0), 0), (750, h2, CB, w(3) - .5, 1)): z = eb(t, on, .3); sq = 1 - .25 * min(1, dip / 40) * (h < 30); blob(img, t, x, 1122 - h + dip * .3, 118 * z, c, 2 - sq, sq, "joy" if h > 90 else "smile", look=1 - 2 * k, arms=1, ang=(18 if k else -18) * math.sin(math.pi * min(1, h / 330)) if h > 20 else 0, ph=k)
    pip(img, t, 540, 1262, .66, flip=wave_flip(t), lift=(h1 + h2) * .12); chk(img, t, 130, 1262, .95, True, h1 * .15); bun(img, t, 975, 1262, .78, "up", h2 * .15)
    [burst2(img, t, a, s, x, 560, c, .7, 120, DEEP) for a, s, x, c in ((w(1), "BOING!", 330, YEL), (w(4), "BOING!", 740, (130, 190, 255)), (w(5), "WHEE!", 540, WHITE))]; hud(img, t, "JUMP, JUMP!", "Yellow and Blue want to play", YEL, B_, 0); return img
def b_squish(t):
    w = lambda i: wi(B_, 1, i); u = t - lt(B_, 1); img = bg("yard"); T = [w(i) for i in range(4)]; s = pulse(t, T[:3], .5); fin = _sm((t - T[3]) / .35); s = max(s, fin); gap = 250 - 128 * s; gx = 1 - .24 * s; gy = 1 + .18 * s; x1, x2 = 540 - gap, 540 + gap; g = min(1, .25 * sum(t > a + .2 for a in T)); l = Lay((0, 380, W, 1300)); rng = random.Random(3); l.ell(540, 1130, 400, 40, (110, 186, 100))
    if g > 0:                                                    # sticky green strings between the friends
        for j in range(6): y = 760 + 58 * j; sag = 46 * (1 - s) * (1 + .2 * math.sin(t * 9 + j)); l.line(quad((x1 + 110, y), (500, y + sag), (580, y + sag), (x2 - 110, y), 14), 40 * g + 12 * s + 8, dk(CG)); l.line(quad((x1 + 110, y), (500, y + sag), (580, y + sag), (x2 - 110, y), 14), 40 * g + 12 * s, CG)
    l.flush(img); blob(img, t, x1 - 20, 1130, 205, CY, gx, gy, "joy" if s > .4 else "smile", look=1, ph=0); blob(img, t, x2 + 20, 1130, 205, CB, gx, gy, "joy" if s > .4 else "smile", look=-1, ph=2)
    if g > 0: l = Lay((0, 380, W, 1300)); [splat(l, x, y, r * g, CG, n, 9) for x, y, r, n in ((540, 870, 84 * (.4 + .6 * s), 3), (x1 + 60, 1010, 30, 5), (x2 - 70, 720, 34, 8), (x1 + 40, 760, 24, 9), (x2 - 50, 1000, 26, 2))]; l.flush(img)
    hp = hop_arc(t, T, .36, 30); [drops(img, t, a + .18, 540, 860, [CG, CY, CB], .8, .7, 14) for a in T]; pip(img, t, 540, 1262, .62, flip=100, lift=hp, joy=t > T[2])
    [burst2(img, t, a, s_, 540, 520, c, .6, 130, DEEP) for a, s_, c in zip(T, ("SQUISH!", "SQUASH!", "STICKY!", "GOO!"), (YEL, (130, 190, 255), WHITE, (150, 240, 120)))]; hud(img, t, "SQUISH, SQUASH!", "What is in the middle?", (150, 240, 120), B_, 1); return img
def c_roll(t):
    w = lambda i: wi(C_, 0, i); img = bg("hill"); u0 = _sm((t - w(3) + .05) / (lt(C_, 1) - w(3) + .5)) ; l = Lay((0, 380, W, 1700)); xs = []
    for j, (c, on, x0) in enumerate(((CR, w(0), 380), (CB, w(2), 130))):
        x = x0 + 980 * u0 - j * 60 * u0; xs.append(x)
        if x > x0 + 90: P = [(q, hill_y(q) + 20 + 40 * j) for q in np.linspace(x0, min(x, W + 40), 30)]; l.line(P, 52, dk(c)); l.line(P, 42, c)
    l.flush(img)
    for j, (c, on, x0) in enumerate(((CR, w(0), 380), (CB, w(2), 130))):
        z = eb(t, on - .1, .35); x = xs[j]; roll = -(x - x0) * .55; hop = 40 * abs(math.sin((x - x0) / 90)) * (u0 > 0); blob(img, t, x, hill_y(x) + 34 + 34 * j - hop, 108 * z, c, face="joy" if u0 > .05 else "smile", look=1, ang=roll, ph=j, arms=0 if u0 > 0 else 1)
    pip(img, t, 310, 1262, .84, flip=wave_flip(t), joy=u0 > .3, lift=hop_arc(t, [w(3), w(6)], .45, 60)); bun(img, t, 500, 1262, .82, "up", hop_arc(t, [w(3), w(6)], .45, 50)); chk(img, t, 120, 1262, 1.0, True)
    burst2(img, t, w(3), "WHEEEE!", 640, 440, YEL, 1.5, 120, DEEP); hud(img, t, "HERE WE ROLL!", "Red and Blue on the hill", (255, 120, 130), C_, 0); return img
def c_splash(t):
    w = lambda i: wi(C_, 1, i); img = bg("pond"); S1, S2 = w(0), w(2); l = Lay((0, 380, W, 1400)); q1, q2 = _sm((t - S1) / .6), _sm((t - S2) / .6)
    if q1: l.ell(340, 1120, 300 * q1, 130 * q1, CR)
    if q2: l.ell(740, 1130, 300 * q2, 130 * q2, CB); l.ell(540, 1126, 130 * q2, 96 * q2, CP)
    for st, x, c in ((S1, 340, CR), (S2, 740, CB)):
        v = (t - st) / .8
        if 0 <= v < 1: [(l.line([(x + k * 34, 1110), (x + k * (34 + 60 * v), 1110 - (420 - abs(k) * 70) * math.sin(math.pi * v))], 52 - 6 * abs(k), dk(c)), l.line([(x + k * 34, 1110), (x + k * (34 + 60 * v), 1110 - (420 - abs(k) * 70) * math.sin(math.pi * v))], 40 - 6 * abs(k), c)) for k in (-3, -2, -1, 0, 1, 2, 3)]
    l.flush(img); hh = hop_arc(t, [w(i) for i in (4, 5, 6)], .42, 150)
    rng = random.Random(9); l = Lay((0, 380, W, 1300)); [splat(l, rng.uniform(40, 1040), rng.uniform(440, 760), rng.uniform(22, 44) * eb(t, (S1, S2)[j % 2] + .25 + .03 * j, .2), (CR, CB, CP)[j % 3], j, 9) for j in range(12) if t > (S1, S2)[j % 2] + .25 + .03 * j]; l.flush(img)
    for st, x, c, j in ((S1, 300, CR, 0), (S2, 780, CB, 1)):
        u = (t - st + .2) / .45
        if u > 0: y = 1140 - (1 - min(1, u)) * 640 - (hh if u >= 1 else 0); blob(img, t, x + 30 * math.sin(t * 9 + j) * (t > w(3)), y, 130, c, 1 + .12 * (hh < 10) * (u >= 1), 1 - .12 * (hh < 10) * (u >= 1), "joy" if t > w(3) else "smile", arms=1, ph=j, ang=10 * math.sin(t * 10 + j) if t > w(3) else 0)
    pip(img, t, 540, 1262, .80, flip=120 if t > S2 else 70, lift=hh * .4, joy=t > w(3)); chk(img, t, 110, 1262, 1.0, True, hh * .3); bun(img, t, 980, 1262, .82, "up", hh * .3)
    [burst2(img, t, a, s, x, 560, c, .8, 140, DEEP) for a, s, x, c in ((S1, "SPLISH!", 340, (255, 120, 120)), (S2, "SPLASH!", 730, (130, 190, 255)))]; hud(img, t, "SPLISH, SPLASH!", "Boing, boing, boing!", (130, 190, 255), C_, 1); return img
def snowfall(img, t): d = ImageDraw.Draw(img); rng = random.Random(2); [d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE) for x, y, r in (((rng.uniform(0, W) + 30 * math.sin(t + j)) % W, 390 + (rng.uniform(0, 860) + 90 * t) % 860, rng.uniform(5, 11)) for j in range(40))]
def d_pot(t):
    w = lambda i: wi(D_, 0, i); img = bg("snow"); snowfall(img, t); O = w(4); u = _sm((t - w(2)) / .5); sh = 8 * math.sin(t * 40) * (w(0) < t < w(2)); shadow(img, 540, 1236, 460); p = cached_scaled("pot", pot, (CW_,), 1.1); pk = eb(t, O - .1, .4)
    glows(img, [(540, 840, 420 * u, (255, 255, 255), 190)]); pk > .05 and blob(img, t, 540, 950 + 0 * pk, 150 * pk, CW_, face="joy" if t > w(6) else "smile", arms=1); comp(img, p, 540 - p.width / 2 + sh, 1240 - p.height + 24)
    pk > .05 and blob(img, t, 540, 940, 150 * pk, CW_, face="joy" if t > w(6) else "smile", arms=1, sy=1 + .06 * math.sin(t * 9))
    l = Lay((0, 380, W, 1300)); lx, ly, a = 540 + sh + 250 * u, 836 - 250 * math.sin(math.pi * .5 * u) + 380 * max(0, u - .8), -40 * u; f = lambda x, y: (lx + x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), ly + x * math.sin(math.radians(a)) + y * math.cos(math.radians(a))); l.poly([f(192 * math.cos(g), 46 * math.sin(g) + 16) for g in np.linspace(0, math.tau, 40)], (150, 162, 192)); l.poly([f(188 * math.cos(g), 42 * math.sin(g)) for g in np.linspace(0, math.tau, 40)], (226, 233, 246)); l.poly([f(40 * math.cos(g), -34 + 24 * math.sin(g)) for g in np.linspace(0, math.tau, 30)], CR); t < O + .3 and l.flush(img)
    hp = hop_arc(t, [O, w(6)], .42, 60); pip(img, t, 185, 1262, .92, flip=75 if t < w(2) else 120, lift=hp, joy=t > O); blob(img, t, 900, 1262, 105, CR, look=-1, arms=1, face="joy" if t > O else "smile", sy=1 + .1 * hp / 60)
    burst2(img, t, w(2), "POP!", 300, 620, YEL, .7, 150, DEEP); twinkles(img, t, O, (200, 480, 880, 1000), 14, 1.5, 3); hud(img, t, "ONE LAST POT!", "White as snow", WHITE, D_, 0); return img
def d_tip(t):
    w = lambda i: wi(D_, 1, i); img = bg("snow"); snowfall(img, t); q = _sm((t - w(0)) / .9); pr = _sm((t - w(1) - .1) / .45); l = Lay((0, 380, W, 1400)); l.ell(600, 1150, 440, 110, (190, 40, 52)); l.ell(600, 1142, 430, 102, CR); g = _sm((t - w(2)) / 2.2)
    if g: l.ell(620, 1142, 330 * g, 74 * g, blend(CR, CK, .55)); l.ell(620, 1142, 230 * g, 50 * g, CK); l.ell(620, 1142, 120 * g, 26 * g, CW_)
    if pr > 0: yb = 720 + 420 * pr; wv = lambda y: 9 * math.sin(y / 46 - t * 16); l.poly([(566 + wv(y), y) for y in range(700, int(yb), 14)] + [(674 + wv(y + 30), y) for y in range(int(yb), 700, -14)] or [(0, 0), (1, 1), (2, 2)], (176, 186, 214)) if yb > 740 else None; yb > 740 and l.poly([(574 + wv(y), y) for y in range(700, int(yb), 14)] + [(666 + wv(y + 30), y) for y in range(int(yb), 700, -14)], CW_)
    l.flush(img); put(img, pot(CW_, 1.0), 400, 640, -(8 + 84 * q)); rb = eb(t, w(4) - .1, .35); rb > .05 and blob(img, t, 860, 1150, 105 * rb, CR, look=-1, arms=1, face="joy" if t > w(5) else "smile"); wb = eb(t, w(5), .35); wb > .05 and blob(img, t, 620, 1150, 110 * wb, CW_, look=1, face="joy", arms=1)
    pip(img, t, 180, 1000 + 262, .90, flip=130 if t < w(5) else wave_flip(t), lift=0, lean=-8 * q * (t < w(5)), joy=t > w(5)); chk(img, t, 950, 1262, .9, True); drops(img, t, w(2) + .3, 620, 1060, [CW_, CK], .7, .9, 16)
    burst2(img, t, w(0), "TIP!", 800, 520, WHITE, .8, 150, DEEP); hud(img, t, "TIP IT IN!", "White goes into red", CK, D_, 1); return img

# ---------------------------------------------------------------- lyrics, intro, outro
COLW = {"mix": YEL, "colours": PINK, "paint": AQUA, "pip": PIPC, "red": (255, 100, 100), "yellow": YEL, "blue": (100, 170, 255), "drip": (255, 120, 120), "drop": (255, 120, 120), "plip": YEL, "plop": YEL, "stir": AQUA, "round": PINK, "orange": ORANGE, "hello": YEL, "jumps": ORANGE, "squishy": PINK, "squashy": AQUA, "sticky": YEL, "goo": LEAF, "seen": YEL, "green": (110, 225, 110), "wiggly": YEL, "roll": ORANGE, "hill": LEAF, "splish": (255, 120, 120), "splash": (100, 170, 255), "still": YEL, "one": PINK, "two": YEL, "three": AQUA, "purple": (196, 140, 255), "grapes": (196, 140, 255), "last": ORANGE, "pot": AQUA, "white": WHITE, "snow": AQUA, "tip": YEL, "so": AQUA, "think": YEL, "pink": PINK, "pretty": YEL, "new": YEL, "rainbow": ORANGE, "me": PINK, "you": YEL}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)
RB = [CR, CO, CY, CG, CB, CP, CK]
def splat_bg(t, st, c0, cols, x=540, y=800):                     # a splat grows until it fills the page
    img = Image.new("RGBA", (W, H), c0 + (255,)); l = Lay(); r = 1900 * _sm((t - st) / .4)
    if r > 1880: return Image.new("RGBA", (W, H), cols + (255,))
    splat(l, x, y, r, cols, 7, 15); l.flush(img); return img
def scene_intro(t):
    P = TITLE_T[0] - .05; d0 = (255, 246, 226)
    if t < P:
        img = Image.new("RGBA", (W, H), d0 + (255,)); l = Lay(); l.rr(-20, 1180, W + 20, H + 20, 0, (255, 226, 178)); u = max(0, t / P); g = 205 * (1 - u ** 3); l.flush(img); h = 60 * abs(math.sin(t * 9)) * (u < .8); blob(img, t, 540 - g - 130, 1130 - h, 175, CR, 1 - .2 * (u > .93), 1, "smile", 1, arms=1); blob(img, t, 540 + g + 130, 1130 - h, 175, CY, 1 - .2 * (u > .93), 1, "smile", -1, arms=1, ph=1); pip(img, t, 540, 1290, .62, flip=100, mouth=True); d = ImageDraw.Draw(img)
        big_word(d, (540, 150), "RED + YELLOW", 130, YEL); big_word(d, (540, 360), "= ?!", 220, WHITE); return img
    img = splat_bg(t, P, d0, CO); l = Lay(); [splat(l, x, y, r * eb(t, P + .1 + .06 * j, .3), c, j + 3) for j, (x, y, r, c) in enumerate(((150, 560, 74, CR), (930, 540, 78, CY), (140, 930, 66, CG), (950, 930, 70, CP), (540, 500, 50, CK), (90, 1640, 80, CB), (980, 1660, 90, CK), (520, 1740, 70, CY)))]; l.flush(img)
    hp = hop_arc(t, [P, TITLE_T[5]], .45, 70); blob(img, t, 200, 1250, 120 * eb(t, P + .15), CR, arms=1, face="joy"); blob(img, t, 885, 1250, 120 * eb(t, P + .25), CY, arms=1, face="joy", ph=1); drops(img, t, P, 540, 860, [CO, CR, CY], 1.2, .9, 26); pip(img, t, 540, 1256, 1.22, flip=120, joy=t > TITLE_T[5], lift=hp); confetti(img, t, TITLE_T[5], 1.5, 28, 4, 440); d = ImageDraw.Draw(img)
    big_word(d, (540, 140), "MIX THE COLOURS!", int(140 * eb(t, P)), YEL)
    if t > TITLE_T[3] - .05: big_word(d, (540, 300), "Paint with Pip!", int(120 * eb(t, TITLE_T[3] - .05)), WHITE)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
def o_sums(t):
    w = lambda i: wi("outro", 0, i); img = bg("studio"); l = Lay((0, 380, W, 1300)); l.rr(70, 400, 1010, 1010, 50, (120, 132, 176)); l.rr(84, 414, 996, 996, 40, WHITE); T = [lt("outro", 0) + .1 + .5 * j for j in range(4)]
    for j, th in enumerate(THEMES):
        a, b, m = PAIR[th]; y = 490 + 144 * j
        for i, (x, c) in enumerate(((220, a), (500, b), (820, m))): z = 54 * eb(t, T[j] + .16 * i, .3) * (1 + (.14 * pulse(t, [w(5) + .08 * j], .4) if i == 2 else 0)); z > 3 and (l.ell(x, y, z + 6, z + 6, dk(c)), l.ell(x, y, z, z, c), l.ell(x - z * .35, y - z * .4, z * .2, z * .14, lt_(c)))
    l.flush(img); d = ImageDraw.Draw(img); [outlined(d, (x, 490 + 144 * j), g, font(84, True), DEEP, stroke=WHITE, sw=1, anchor="mm") for j in range(4) if t > T[j] for x, g in ((360, "+"), (660, "="))]
    hp = hop_arc(t, [w(0), w(2), w(5)], .42, 50); pip(img, t, 540, 1262, .68, flip=120, lift=hp, joy=t > w(5)); [blob(img, t, x, 1262 - hp * .8, 78, c, arms=1, face="joy", ph=j) for j, (x, c) in enumerate(((130, CR), (310, CY), (770, CB), (950, CW_)))]; headline(img, "2 COLOURS MAKE 1 NEW!", "Which one is your favourite?", YEL, eb(t, lt("outro", 0))); return img
def rainbow(img, q, cx=540, cy=1130, R=520, wd=46):
    l = Lay((0, 380, W, 1300)); a1 = 180 + 180 * q
    for j, c in enumerate(RB): r = R - j * wd; q > .01 and l.d.polygon([l.p(*p) for p in seg_poly((cx - r, cy - r, cx + r, cy + r), 180, a1, 70) + seg_poly((cx - r + wd + 1, cy - r + wd + 1, cx + r - wd - 1, cy + r - wd - 1), 180, a1, 70)[::-1]], fill=c)
    l.flush(img)
def o_rain(t):
    w = lambda i: wi("outro", 1, i); img = bg("yard"); q = _sm((t - w(0)) / (w(3) - w(0))); rainbow(img, q, 540, 1110, 520, 44); a = math.radians(180 + 180 * q); bx, by = 540 + 388 * math.cos(a), 1110 + 388 * math.sin(a)
    if q < 1: l = Lay((0, 380, W, 1300)); nx, ny = -math.sin(a), math.cos(a); ux, uy = math.cos(a), math.sin(a); l.line([(bx - ux * 158, by - uy * 158), (bx + ux * 148, by + uy * 148)], 64, (236, 240, 250)); l.line([(bx - ux * 40, by - uy * 40), (540, 1100)], 24, (222, 166, 104)); l.flush(img)
    hp = hop_arc(t, [w(3), w(5)], .42, 60); [blob(img, t, x, 1262 - hp, 84 * eb(t, lt("outro", 1) + .1 * j), c, arms=1, face="joy", ph=j) for j, (x, c) in enumerate(((95, CR), (985, CB)))]; bun(img, t, 290, 1262, .95, "up", hp); pip(img, t, 540, 1262, .95, flip=120, lift=hp, joy=q >= 1); chk(img, t, 790, 1262, 1.3, True, hp); hearts_up(img, t, w(3), 540, 900, 1.5, 9, 4); confetti(img, t, w(3), 2.0, 34, 5, 440)
    headline(img, "PAINT A RAINBOW!", "Red, orange, yellow, green...", YEL, eb(t, lt("outro", 1))); return img
def scene_outro(t):
    if t < END_T: return o_sums(t) if t < lt("outro", 1) else o_rain(t)
    u = t - END_T; c = CO; back = _sm((t - DUR + .5) / .35); img = Image.new("RGBA", (W, H), blend(c, (255, 246, 226), back) + (255,)); l = Lay(); [splat(l, x, y, r * (1 - back), k, j + 3) for j, (x, y, r, k) in enumerate(((150, 560, 74, CR), (930, 540, 78, CY), (540, 560, 50, CK), (90, 1640, 80, CB), (980, 1660, 90, CK), (520, 1740, 70, CY)))]; l.flush(img); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, u / .4))
    for x, k, j in ((175, CR, 0), (905, CY, 1)): blob(img, t, x, 1250 - hy, 125, k, arms=1, face="joy" if not back else "smile", ph=j, look=1 - 2 * j)
    pip(img, t, 540, 1256, 1.1, flip=wave_flip(t), joy=True, lift=hy); d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); s = "What will you mix?"; outlined(d, (540, 330), s, fit_font(d, s, int(80 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {A_: (lambda t: drip_shot(t, 0), lambda t: drip_shot(t, 1), lambda t: s_pot(t, A_, "Round and round they go"), r_orange), B_: (b_jump, b_squish, s_ride, r_green),
         C_: (c_roll, c_splash, lambda t: s_pot(t, C_, "Count with us: 1, 2, 3!", 1), r_purple), D_: (d_pot, d_tip, s_heart, r_pink)}
SCENE_FN = {"intro": scene_intro, "outro": scene_outro, **{th: (lambda t, th=th: SHOTS[th][role_at(t, th)](t)) for th in THEMES}}
def scene_frame(theme, t):
    img = SCENE_FN[theme](t); draw_lyrics(img, t); return img.convert("RGB")

def frame_at(t):
    for name, b0, b1 in SCENES:
        if b0 * BAR <= t < b1 * BAR: return scene_frame(name, t)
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

