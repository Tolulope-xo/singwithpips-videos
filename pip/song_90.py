"""Sing with Pip #90 — "Raindrop Trip! Sing with Pip!" — original STORY-SONG about the water cycle.
Pip follows Dot, a little drop with a pink bow: sea -> sun warms her -> cloud -> rain -> puddle -> stream -> river -> sea again.
Original rhyme + tune (74 BPM, A-flat major, "drip-drop afro-pop"). Pip is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 74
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
THEMES = ["sea", "cloud", "rain", "river"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies: MEL_A on the ground (sea, rain), MEL_B up in the air / on the move (cloud, river)
MEL_A = [["C5", "D#5", "G#5", "D#5", "C5", "F5", "G#5"], ["F5", "G#5", "F5", "C#5", "D#5", "G5", "A#5"],
         ["C#5", "F5", "A#5", "F5", "G#5", "F5", "C#5"], ["C5", "D#5", "G#5", "C6", "A#5", "G5", "D#5"]]
MEL_B = [["G#5", "C6", "G#5", "F5", "F5", "G#5", "C#6"], ["C6", "G#5", "D#5", "G#5", "G5", "A#5", "G5"],
         ["C#6", "A#5", "F5", "A#5", "C6", "G#5", "F5"], ["F5", "G#5", "C#6", "G#5", "A#5", "D#6", "A#5"]]
MO = [["F5", "G#5", "C#6", "G#5", "D#5", "G#5", "C6"], ["A#5", "C#6", "F5", "A#5", "G5", "A#5", "D#6"]]
VERSES = [
    ("sea", ["Lit-tle drop is in the sea!", "Splash and splash, and play with me!", "Sun-shine makes her warm and light!", "Up she floats, way out of sight!"]),
    ("cloud", ["Up so high, the air is cold!", "Lots of drops have hands to hold!", "Now they make a big gray cloud!", "Rum-ble, rum-ble! That was loud!"]),
    ("rain", ["Pit-ter, pat-ter, down they go!", "On the roof and grass be-low!", "Pip has boots and jumps right in!", "Splish and splash and spin, spin, spin!"]),
    ("river", ["Lit-tle stream runs down the hill!", "Round the rocks, it won't keep still!", "Now the riv-er, wide and free,", "Takes our drop back to the sea!"]),
]
OUTRO = ["Up and down and round a-gain!", "Thank you, sun, and thank you, rain!"]
TITLE_WORDS = ["Raindrop", "Trip!", "Sing", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("sea", 2, 6), ("cloud", 6, 10), ("rain", 10, 14), ("river", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.5, 2.2, 2.5, 2.8]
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
    ev = [(.02, ("fall", 0)), (TITLE_T[0] - .15, ("splash", 0)), (TITLE_T[-1], ("tada", 0))]
    ev += [(w(A_, 0, 1), ("splash", 1)), (w(A_, 0, 5), ("plip", 4)), (w(A_, 1, 0), ("splash", 0)), (w(A_, 1, 2), ("splash", 1)), (w(A_, 1, 4), ("boing", 0)), (w(A_, 2, 0), ("shine", 0)), (w(A_, 2, 3), ("rise", 0)), (w(A_, 3, 0), ("rise", 3)), (w(A_, 3, 2), ("rise", 7)), (w(A_, 3, 6), ("shine", 1))]
    ev += [(w(B_, 0, 2), ("wind", 0)), (w(B_, 0, 6), ("shiver", 0))] + [(w(B_, 1, 0) + .24 * j, ("plip", j)) for j in range(9)] + [(w(B_, 2, 2), ("rise", -5)), (w(B_, 2, 4), ("puff", 0)), (w(B_, 2, 6), ("puff", 0)), (w(B_, 3, 0), ("rumble", 0)), (w(B_, 3, 1), ("rumble", 1)), (w(B_, 3, 4), ("boing", 1))]
    ev += [(w(C_, 0, 0) + .13 * j, ("plip", (j * 5) % 9)) for j in range(16)] + [(w(C_, 1, 2), ("plink", 0)), (w(C_, 1, 2) + .35, ("plink", 1)), (w(C_, 1, 4), ("plip", 0)), (w(C_, 1, 5), ("rise", 2)), (w(C_, 2, 2), ("boing", 0)), (w(C_, 2, 4), ("boing", 1)), (w(C_, 2, 6), ("splash", 0)), (w(C_, 3, 0), ("splash", 1)), (w(C_, 3, 2), ("splash", 0))] + [(w(C_, 3, i), ("wind", 1)) for i in (4, 5, 6)]
    ev += [(w(D_, 0, 0), ("stream", 0)), (w(D_, 0, 2), ("fall", 2)), (w(D_, 1, 0), ("stream", 0)), (w(D_, 1, 2), ("boing", 0)), (w(D_, 1, 6), ("boing", 1)), (w(D_, 2, 0), ("stream", 0)), (w(D_, 2, 3), ("shine", 0)), (w(D_, 3, 3), ("rise", 0)), (w(D_, 3, 6), ("splash", 0)), (w(D_, 3, 6) + .1, ("tada", 0))]
    ev += [(w("outro", 0, 0), ("rise", 0)), (w("outro", 0, 2), ("fall", 0)), (w("outro", 0, 4), ("stream", 0)), (w("outro", 1, 2), ("shine", 0)), (w("outro", 1, 6), ("shine", 1)), (END_T, ("tada", 0)), (DUR - .8, ("rise", 0))]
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
    def drip(m, d=.16):                                    # tuned water drop: the pitch flicks up as it lands
        t = T(d); f = midi_f(m) * (1 + .5 * np.clip(t / d - .25, 0, 1) ** 2 - .12 * np.exp(-t * 90)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 24) * env(t, d, .002)
    @functools.lru_cache(None)
    def logd(m, d=.42): t = T(d); f = midi_f(m) * (1 + .5 * np.exp(-t * 45)); return np.tanh(1.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)) * env(t, d, .003, .06)
    @functools.lru_cache(None)
    def pan(m, d=.5): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .55 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 6) + .3 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 13)) * np.exp(-t * 6) * env(t, d, .003)
    @functools.lru_cache(None)
    def glass(m, d=.5): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 5 * t)) + .22 * np.sin(2 * np.pi * f * 2 * t)) * env(t, d, .05, .18)
    @functools.lru_cache(None)
    def mar(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26)) * np.exp(-t * 11) * env(t, d, .002)
    @functools.lru_cache(None)
    def flute(m, d=.36): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + .22 * np.sin(2 * np.pi * 5.5 * t)) + .3 * np.sin(4 * np.pi * f * t) + .05 * noise(d, 2000, 6000, 3)) * env(t, d, .035, .08)
    @functools.lru_cache(None)
    def gtr(m, d=.2): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (9 + 4 * h)) / h for h in range(1, 7)) * env(t, d, .002, .03)
    @functools.lru_cache(None)
    def pad(m, d): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * (1 + e) * h * t) / h ** 2 for h in (1, 2, 3) for e in (-.003, .003)) * env(t, d, .25, .3)
    @functools.lru_cache(None)
    def kick(): t = T(.22); return np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-t * 42)) / SR) * np.exp(-t * 14)
    @functools.lru_cache(None)
    def shek(a=0): t = T(.08); return noise(.08, 3800, 9000, 11 + a) * np.sin(np.pi * t / .08) ** .8
    @functools.lru_cache(None)
    def rim(): t = T(.06); return (np.sin(2 * np.pi * 1650 * t) + .6 * noise(.06, 1500, 5000, 5)) * np.exp(-t * 80)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"Ab": ((60, 63, 68, 72), 32), "Fm": ((60, 65, 68, 72), 29), "Db": ((61, 65, 68, 73), 37), "Eb": ((58, 63, 67, 70), 39), "Bbm": ((61, 65, 70, 73), 34)}
    VA = [["Ab", "Fm"], ["Db", "Eb"], ["Bbm", "Db"], ["Ab", "Eb"]]; VB = [["Fm", "Db"], ["Ab", "Eb"], ["Bbm", "Fm"], ["Db", "Eb"]]
    bars = [["Ab", "Db"], ["Bbm", "Eb"]] + VA + VB + VA + VB + [["Db", "Ab"], ["Bbm", "Bbm"], ["Eb", "Eb"], ["Ab"]]
    s16 = B4 / 4
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else 0; half = BAR / 2
        if b == 21: [add(pan(m, 1.8), t0 + .05 * j, .16) for j, m in enumerate((56, 63, 68, 72, 75, 80))]; add(logd(32, 1.2), t0, .4); [add(drip(m), t0 + .5 + .14 * j, .16) for j, m in enumerate((80, 84, 87, 92, 87, 96))]; continue
        for x, g in ((0, .42), (3, .22), (8, .38), (11, .2)): add(kick(), t0 + x * s16, g * (.6 if vi == 1 else 1))      # afro-pop kick + rim pattern
        for x in (4, 7, 12, 15) if vi != 1 else (4, 12): add(rim(), t0 + x * s16, .09)
        [add(shek(q % 2), t0 + q * s16 + (.012 if q % 2 else 0), (.075, .03, .05, .04)[q % 4]) for q in range(16)]
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half; r += 12 if r < 32 else 0
            for x, d, g in ((0, 0, .34), (3, 0, .24), (6, 7, .24)): add(logd(r + d), h0 + x * s16, g)
            for x in (2, 5, 7): [add(gtr(m + 12, .14), h0 + x * s16 + .005 * j, .045) for j, m in enumerate(cv[1:])]
            for j, x in enumerate((0, 1, 3, 4, 6)): add(drip(cv[(j * 3 + ci) % 4] + 12 * (1 + (j % 3 == 2))), h0 + x * s16, .10 if vi in (0, 2) else .06)
            if vi == 1: [add(pad(m, half + .1), h0, .03) for m in cv]
            if vi == 3: [add(mar(cv[j % 4], .3), h0 + j * s16, .07) for j in range(8)]                 # rolling stream
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 0
            fn = (pan, glass, mar, flute)[v]; g = (.8, .8, 1.1, .75)[v]; add(fn(N[m]), x, g * (.26 if with_lead else .07))
    for k, m in enumerate((92, 87, 84, 80, 75, 80, 84, 87)): add(drip(m, .2), k * B4 / 2 + .02, .2); add(pan(m - 12), k * B4 / 2 + .02, .09)      # intro hook: tumbling down, then up
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(pan(m + 12, .9), st + j * .05, .07) for j, m in enumerate((56, 60, 63, 68))]
        elif kind == "shine": [add(glass(m + 12, .4), st + j * .06, .035) for j, m in enumerate((68, 72, 75, 77, 80, 84))]
        elif kind == "rise": add(slide(.45, 280 * 2 ** (a / 12), 640 * 2 ** (a / 12)), st, .05)
        elif kind == "fall": add(slide(.75, 900, 240), st, .045)
        elif kind == "splash":
            t = T(.5); add(noise(.5, 500, 5200, 20 + a) * np.exp(-t * 9) * np.minimum(1, t / .01), st, .2); [add(drip(m + 5 * a), st + .1 + .07 * j, .12) for j, m in enumerate((78, 85, 81, 90))]
        elif kind == "plip": add(drip(80 + (0, 4, 7, 12, 16, 19, 12, 7, 4)[a % 9], .2), st, .16)
        elif kind == "plink": add(mar(92 + 5 * a, .3), st, .2)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .12)
        elif kind == "wind": d = .8 if a == 0 else .3; add(noise(d, 400, 2400, 50) * np.sin(np.pi * T(d) / d) ** 2, st, .10)
        elif kind == "shiver": t = T(.5); add(np.sin(2 * np.pi * (900 + 60 * np.sin(2 * np.pi * 18 * t)) * t) * np.sin(np.pi * t / .5), st, .03)
        elif kind == "puff": add(noise(.3, 200, 1400, 41) * np.sin(np.pi * T(.3) / .3) ** 2, st, .13)
        elif kind == "rumble": t = T(.8); add(noise(.8, 50, 210, 60 + a) * np.sin(np.pi * np.minimum(1, t / .8)) ** .8 * (.65 + .35 * np.sin(2 * np.pi * 11 * t)), st, .34)
        elif kind == "stream": t = T(1.6); add(noise(1.6, 700, 3200, 70) * np.sin(np.pi * t / 1.6) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)), st, .055); [add(drip(76 + (j * 7) % 17, .14), st + .15 * j, .06) for j in range(10)]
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


# ---------------------------------------------------------------- Pip's rain boots (accessory over the unchanged sprite)
_plain_pip, GEAR = pip_sprite, []
@functools.lru_cache(maxsize=48)
def _booted(args, k):
    s = _plain_pip(*args, k=k).copy(); l = Lay((0, 0, 380, 440))
    for sd in (-1, 1): x = 190 + sd * 56; l.rr(x - 38, 366, x + 38, 424, 14, (236, 160, 20)); l.rr(x - 34, 370, x + 34, 422, 12, YEL); l.ell(x + sd * 8, 416, 50, 23, (236, 160, 20)); l.ell(x + sd * 8, 413, 46, 19, YEL); l.rr(x - 40, 362, x + 40, 380, 9, (255, 236, 130)); l.ell(x + sd * 16, 407, 14, 6, (255, 246, 190))
    s.alpha_composite(l.im.resize(s.size, Image.LANCZOS)); return s
def pip_sprite(*a, k=1.0, **kw):
    if len(a) > 4: a, k = a[:4] + a[5:], a[4]
    if not GEAR: return _plain_pip(*a[:4], k, *a[4:], **kw)
    return _booted(tuple(a[:4]), k)
def booted(fn, *a, **kw):
    GEAR.append(1)
    try: return fn(*a, **kw)
    finally: GEAR.pop()

# ---------------------------------------------------------------- Dot the raindrop + friends (original designs)
DROPC = {"dot": ((96, 190, 255), (44, 124, 226), (200, 236, 255)), "teal": ((92, 214, 214), (34, 150, 170), (204, 248, 244)), "lilac": ((150, 168, 255), (92, 104, 220), (222, 226, 255)), "steam": ((226, 240, 255), (168, 200, 240), WHITE)}
def tear(x, y, r, n=40):                                    # teardrop outline: round body at (x, y), tip above
    pts = []
    for j in range(n + 1): a = math.radians(-35 + 250 * j / n); pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    lx, ly = pts[-1]; rx, ry = pts[0]; tip = (x + r * .12, y - r * 1.85)
    return pts + quad((lx, ly), (lx + r * .3, ly - r * .42), (x - r * .1, y - r * 1.25), tip, 10) + quad(tip, (x + r * .26, y - r * 1.25), (rx - r * .3, ry - r * .42), (rx, ry), 10)
@functools.lru_cache(maxsize=200)
def drop(kind="dot", mood="open", arms="down", k=1.0):
    """360 x 400 drop, body centre (180, 240). mood: open / joy / wow / cold / shut. arms: down / up / side / wave."""
    c, cd, cl = DROPC[kind]; l = Lay((0, 0, 360, 400)); X, Y, R = 180, 240, 104
    for s in (-1, 1): l.line([(X + s * 36, 330), (X + s * 40, 372)], 17, cd); l.ell(X + s * 48, 376, 25, 14, cd)
    for s in (-1, 1):
        a = arms if arms != "wave" else ("up" if s > 0 else "down"); hx, hy = {"down": (142, 60), "up": (138, -86), "side": (164, 4)}[a]; l.line([(X + s * 84, Y + 18), (X + s * hx, Y + hy)], 19, cd); l.ell(X + s * hx, Y + hy, 16, 16, cd)
    l.poly(tear(X, Y, R + 7), cd); l.poly(tear(X, Y, R), c); l.ell(X, Y + 38, 66, 50, blend(c, cl, .45)); l.line(quad((X - 74, Y - 20), (X - 66, Y - 58), (X - 40, Y - 88), (X - 24, Y - 116), 8), 13, cl)
    for s in (-1, 1):
        x = X + s * 38
        if mood in ("joy", "shut"): l.arc(x, Y + (12 if mood == "joy" else -12), 21, *((205, 335) if mood == "joy" else (25, 155)), 9, INK)
        else:
            r = 24 if mood == "wow" else 20; l.ell(x, Y - 4, r, r * 1.2, INK); l.ell(x - 6, Y - 13, 8, 9, WHITE); l.ell(x + 7, Y + 7, 4, 4, WHITE)
            if mood == "cold": l.line([(x - 20 * s - 4 * s, Y - 40), (x + 20 * s, Y - 30)], 8, INK)
        l.ell(X + s * 70, Y + 28, 16, 11, PINK if kind != "steam" else (255, 170, 190))
    if mood in ("open", "shut"): l.arc(X, Y + 22, 20, 15, 165, 8, INK)
    elif mood == "cold": l.line([(X - 26 + 13 * j, Y + 42 + 7 * (-1) ** j) for j in range(5)], 7, INK)
    else: l.poly([(X + 25 * math.cos(math.radians(a)), Y + 28 + (32 if mood == "joy" else 24) * math.sin(math.radians(a))) for a in (range(0, 181, 12) if mood == "joy" else range(0, 360, 12))], (170, 40, 60)); l.ell(X, Y + 46, 13, 8, (255, 130, 150))
    if kind in ("dot", "steam"):                           # her pink bow
        bx, by = X + 30, Y - 122
        for s in (-1, 1): l.poly([(bx, by), (bx + s * 50, by - 32), (bx + s * 56, by + 24)], (222, 60, 128)); l.poly([(bx, by), (bx + s * 43, by - 23), (bx + s * 48, by + 16)], PINK)
        l.ell(bx, by - 1, 14, 14, (222, 60, 128)); l.ell(bx - 1, by - 3, 9, 9, (255, 190, 215))
    return l.im.resize((int(360 * k), int(400 * k)), Image.LANCZOS)
def dot(img, x, y, s=1.0, mood="open", arms="down", ang=0, kind="dot", t=None, al=255):
    if t is not None and mood == "open" and (t % 2.9) < .12: mood = "shut"
    o = cached_scaled("drop", drop, (kind, mood, arms), s)
    if al < 255: o = o.copy(); o.putalpha(o.getchannel("A").point(lambda v: v * al // 255))
    put(img, o, x, y - 40 * s, ang)
def pal(img, j, x, y, s, mood="open", arms="down", ang=0, t=None): dot(img, x, y, s, mood, arms, ang, ("teal", "lilac")[j % 2], None if t is None else t + j * .7)

# ---------------------------------------------------------------- world: sky, sun, sea, clouds, rain, water bits
@functools.lru_cache(maxsize=80)
def _sky(a, b): o = Image.new("RGBA", (W, H), b + (255,)); o.paste(vgrad(a, b, W, 1300), (0, 0)); return o
SK = {"sea": ((70, 176, 250), (214, 244, 255)), "high": ((48, 104, 206), (150, 206, 250)), "grey": ((112, 134, 176), (196, 212, 232)), "rain": ((120, 152, 196), (206, 226, 240)), "land": ((96, 192, 250), (228, 248, 250))}
def sky(k, k2=None, q=0):
    a, b = SK[k]
    if k2: q = round(q * 20) / 20; a, b = blend(a, SK[k2][0], q), blend(b, SK[k2][1], q)
    return _sky(a, b).copy()
def sunface(img, x, y, r, t, joy=False):
    glows(img, [(x, y, r * 2.4, (255, 236, 150), 130)]); l = Lay((int(x - r * 1.7), int(y - r * 1.7), int(x + r * 1.7), int(y + r * 1.7)))
    for j in range(12): a = j * math.tau / 12 + t * .3; L = r * (1.4 + .1 * math.sin(t * 5 + j * 2)); l.line([(x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a)), (x + L * math.cos(a), y + L * math.sin(a))], r * .17, (255, 176, 40))
    l.ell(x, y, r, r, (255, 186, 46)); l.ell(x, y, r * .93, r * .93, (255, 222, 84))
    for s in (-1, 1): eye(l, x + s * r * .36, y - r * .12, r * .12, joy); l.ell(x + s * r * .6, y + r * .2, r * .14, r * .1, (255, 150, 110))
    l.arc(x, y + r * .08, r * .32, 15, 165, r * .07, INK); l.flush(img)
def clouds(img, t, c=WHITE, ys=((100, 480, 1.1, 14), (820, 620, .9, 20), (1250, 440, 1.0, 11))): d = ImageDraw.Draw(img); [cloud(d, (x + t * v * 2) % 1500 - 200, y, s, c) for x, y, s, v in ys]
SEAC = [(98, 206, 236), (62, 176, 226), (38, 142, 208), (26, 112, 184)]
def wave_layer(img, t, y, amp, f, p, v, c, foam=True, bottom=H):
    if y > H - amp * 2 - 30: return
    pts = [(x, y + amp * math.sin(x / f + p + t * v) + amp * .4 * math.sin(x / f * 2.3 + t * v * 1.4)) for x in range(-20, W + 41, 20)]; top = int(y - amp * 2 - 14); l = Lay((0, top, W, int(y + amp * 2 + 24)))
    l.poly([(W + 60, y + amp * 2 + 24)] + [(-40, y + amp * 2 + 24)] + pts, c); foam and l.line(pts, 9, blend(c, WHITE, .7)); l.flush(img); ImageDraw.Draw(img).rectangle([0, int(y + amp * 2 + 23), W, bottom], fill=c + (255,))
def sea_back(img, t, y=1020): wave_layer(img, t, y, 14, 130, .5, 1.2, SEAC[0]); wave_layer(img, t, y + 75, 17, 110, 2.0, -1.5, SEAC[1])
def sea_front(img, t, y=1190): wave_layer(img, t, y, 20, 120, 4.0, 1.9, SEAC[2]); wave_layer(img, t, y + 330, 14, 140, 1.0, -1.4, SEAC[3], False)
def ring(img, x, y, rx, ry, cols, front):
    l = Lay((int(x - rx - 50), int(y - ry - 50), int(x + rx + 50), int(y + ry + 50))); a0 = 0 if front else 180; P = lambda a: (x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a)))
    l.line([P(a0 + 7.5 * j) for j in range(25)], 70, darker(cols[0], 40)); [l.line([P(a) for a in range(a0 + 30 * j + 3, a0 + 30 * j + 28, 6)], 60, cols[j % 2]) for j in range(6)]
    front and l.line([P(a) for a in range(110, 156, 6)], 9, WHITE); l.flush(img)
def floaty(img, t, x, y, s=.95, cols=(RED, WHITE), who="pip", flip=None, joy=False, hop=0, arms="up", ang=0):
    """a friend in a swim ring; y = ring height (water line is a little below)."""
    y += 9 * math.sin(t * 2.6 + x) - hop; z = {"pip": 118, "bun": 86, "chk": 86}[who] * s; ring(img, x, y, z, z * .3, cols, False)
    if who == "pip": pip(img, t, x, y + 150 * s, s, flip=wave_flip(t) if flip is None else flip, joy=joy, no_shadow=True, bob_amp=0, lean=ang)
    elif who == "bun": draw_bunny(img, t, x, y + 110 * s, s, arms, 0, (t + .9) % 3.9 < .12, True)
    else: draw_chick(img, t, x, y + 60 * s, s * 1.2, arms == "up", 0, (t + 2.1) % 3.3 < .12, True)
    ring(img, x, y, z, z * .3, cols, True)
def splash(img, t, st, x, y, s=1.0, dur=.75, col=(190, 234, 255)):
    u = (t - st) / dur
    if not 0 <= u < 1: return
    l = Lay((max(0, int(x - 380 * s)), max(0, int(y - 430 * s)), min(W, int(x + 380 * s)), int(y + 60 * s))); rng = random.Random(int(st * 100) % 997)
    for j in range(15): a = math.radians(-160 + 140 * j / 14 + rng.uniform(-5, 5)); v = rng.uniform(260, 460) * s; px, py = x + v * math.cos(a) * u * .9, y + v * math.sin(a) * u * 1.7 + 520 * s * u * u; r = rng.uniform(10, 24) * s * (1 - .7 * u); l.ell(px, py, r + 4, r + 4, (64, 160, 232)); l.ell(px, py, r, r, col)
    for j in range(7): a = math.radians(-160 + 140 * j / 6); L = 170 * s * math.sin(math.pi * min(1, u * 1.35)); L > 8 and l.poly([(x + (60 * math.cos(a) - 24) * s, y), (x + (60 * math.cos(a) + 24) * s, y), (x + 60 * s * math.cos(a) + L * math.cos(a), y + L * math.sin(a))], col)
    l.flush(img)
def bubble(img, x, y, r):
    l = Lay((int(x - r - 8), int(y - r - 8), int(x + r + 8), int(y + r + 8))); l.ell(x, y, r, r, (255, 255, 255, 190)); l.ell(x, y, r - 7, r - 7, (196, 236, 255, 66)); l.arc(x, y, r * .8, 195, 250, r * .085, (255, 255, 255, 230)); l.ell(x + r * .5, y + r * .55, r * .07, r * .07, (255, 255, 255, 220)); l.flush(img)
def pip_bubble(img, t, x, y, r=190, **kw):
    s = r / 190 * .66; pip(img, t, x, y + 146 * s / .66 + 6 * math.sin(t * 3), s, no_shadow=True, bob_amp=6, **kw); bubble(img, x, y + 6 * math.sin(t * 3), r)
def bigcloud(img, x, y, s, g, t, face="joy", squash=0):
    """friendly storm cloud, g 0 white .. 1 grey, about 900 x 430 at s = 1."""
    c = blend((250, 252, 255), (150, 164, 196), g); cd = blend((206, 222, 244), (108, 120, 160), g); s2 = 1 + squash; hw, hh = int(500 * s), int(300 * s); l = Lay((max(-60, int(x - hw * 1.1)), int(y - hh * 1.15), min(img.width + 60, int(x + hw * 1.1)), int(y + hh * 1.05)))
    B = ((-330, 50, 130), (-190, -60, 160), (0, -110, 190), (200, -50, 165), (340, 60, 125), (-90, 60, 170), (110, 60, 170))
    for off, cc in ((12, cd), (0, c)): [l.ell(x + a * s * s2, y + (b + off * 1.6) * s / s2 + 5 * s * math.sin(t * 2 + j), r * s * (1 + off / 260), r * s * (1 + off / 260), cc) for j, (a, b, r) in enumerate(B)]
    [l.ell(x + a * s * s2, y + b * s, r * s, r * s * .6, blend(c, WHITE, .55)) for a, b, r in ((-210, -130, 70), (-10, -210, 84), (210, -130, 64))]
    if face:
        for sd in (-1, 1): eye(l, x + sd * 96 * s, y + 6 * s, 27 * s, face == "shut"); l.ell(x + sd * 170 * s, y + 66 * s, 38 * s, 25 * s, (255, 150, 175))
        if face == "loud": l.ell(x, y + 90 * s, 52 * s, 50 * s, (150, 44, 74)); l.ell(x, y + 116 * s, 30 * s, 20 * s, (255, 130, 150))
        else: l.arc(x, y + 48 * s, 38 * s, 15, 165, 13 * s, INK)
    l.flush(img)
def rain(img, t, n=46, y0=380, y1=1260, seed=5, q=1.0, sp=900):
    l = ImageDraw.Draw(img); rng = random.Random(seed)
    for j in range(int(n * q)):
        x, p, r = rng.uniform(0, W), rng.uniform(0, 1), rng.uniform(.7, 1.3); y = y0 + ((p * (y1 - y0) + t * sp * r) % (y1 - y0)); L = 34 * r
        l.line([(x + 5, y - L), (x, y)], fill=(224, 242, 255, 255), width=int(7 * r)); l.ellipse([x - 6 * r, y - 7 * r, x + 6 * r, y + 7 * r], fill=(92, 172, 240, 255))
def fish(img, x, y, s, c, ang=0, flip=False):
    l = Lay((0, 0, 240, 160)); l.poly([(66, 80), (14, 30), (26, 80), (14, 130)], darker(c, 40)); l.poly([(110, 40), (150, 12), (160, 46)], darker(c, 40)); l.ell(132, 80, 84, 48, darker(c, 40)); l.ell(132, 80, 78, 42, c); l.ell(140, 98, 54, 20, lighter(c, 50)); eye(l, 178, 68, 11); l.arc(186, 82, 14, 30, 140, 5, INK); l.ell(156, 92, 11, 7, PINK)
    o = l.im.resize((int(240 * s), int(160 * s)), Image.LANCZOS); put(img, ImageOps.mirror(o) if flip else o, x, y, ang)
@functools.lru_cache(None)
def _hills(cols, y0, seed):
    l = Lay()
    for (dy, amp, f, p), cc in zip(((0, 46, 190, .4 + seed), (90, 38, 150, 2.4 + seed), (200, 22, 230, 4.4)), cols): l.poly([(0, H)] + [(x, y0 + dy + amp * math.sin(x / f + p)) for x in range(0, W + 31, 30)] + [(W, H)], cc)
    rng = random.Random(3); [l.poly([(x - 10, y), (x - 14, y - 26), (x - 2, y - 6), (x + 2, y - 34), (x + 8, y - 6), (x + 18, y - 24), (x + 12, y)], lighter(cols[2], 22)) for x, y in ((rng.uniform(20, 1060), rng.uniform(y0 + 290, H - 40)) for _ in range(34))]
    return l.im.resize((W, H), Image.BOX)
GRASS, WET = ((150, 220, 140), (112, 200, 110), (78, 176, 92)), ((132, 190, 150), (96, 168, 122), (64, 144, 100))
def hills(img, cols=GRASS, y0=1000, seed=0): img.alpha_composite(_hills(cols, y0, seed))
def raft(img, x, y, s=1.0, ang=0): l = Lay((0, 0, 560, 240)); leaf(l, 30, 120, 0, 500, .17, (120, 206, 96), (190, 240, 150)); l.line([(30, 120), (4, 96)], 12, STEM_D); o = l.im.resize((int(560 * s), int(240 * s)), Image.LANCZOS); put(img, o, x, y, ang)

# ---------------------------------------------------------------- the trip strip: SEA -> CLOUD -> RAIN -> RIVER, Dot rides along
STOPS = ("SEA", "CLOUD", "RAIN", "RIVER")
def stop_icon(l, j, x, y):
    l.ell(x, y, 36, 36, ((60, 176, 228), (120, 150, 210), (90, 120, 200), (80, 184, 100))[j])
    if j == 0: [l.line([(x - 24 + 6 * i, y + dy + 6 * math.sin(i * 1.5)) for i in range(9)], 7, WHITE) for dy in (-9, 10)]
    elif j in (1, 2):
        dy = 0 if j == 1 else -8; [l.ell(x + a, y + b + dy, r, r, WHITE) for a, b, r in ((-12, 4, 11), (0, -4, 14), (13, 4, 10))]; l.rr(x - 20, y + 4 + dy, x + 21, y + 15 + dy, 5, WHITE)
        if j == 2: [l.line([(x + a, y + 14), (x + a - 3, y + 23)], 5, AQUA) for a in (-11, 1, 13)]
    else: l.line(quad((x + 10, y - 26), (x - 26, y - 8), (x + 26, y + 6), (x - 8, y + 27), 12), 12, (190, 236, 255))
def strip(img, t, at, frm=None, st=0, full=False):
    l = Lay((24, 230, 1056, 372)); l.rr(30, 246, 1050, 360, 57, WHITE); X = [42 + 251 * j for j in range(4)]
    for j in range(4):
        on = full or j == at; l.rr(X[j], 256, X[j] + 243, 350, 47, YEL if on else (186, 228, 252) if j < at else (226, 230, 240)); stop_icon(l, j, X[j] + 47, 303)
    l.flush(img); d = ImageDraw.Draw(img)
    for j in range(4): outlined(d, (X[j] + 160, 304), STOPS[j], font(int(38 * (1 + .18 * pulse(t, [st], .5) * (j == at)))), WHITE, stroke=DEEP, sw=5, anchor="mm")
def hud(img, t, s, sub, col, th, role, full=False):
    a = lt(th, role); at = 0 if th == D_ and role == 3 else THEMES.index(th) if th in THEMES else 0; headline(img, s, sub, col, eb(t, a)); strip(img, t, at if not (th == D_ and role == 3) else 0, st=a, full=full)

# ---------------------------------------------------------------- verse 1: the sea
def hello(t):
    w = lambda i: wi(A_, 0, i); img = sky("sea"); clouds(img, t); sunface(img, 920, 500, 90, t); sea_back(img, t); fq = ((t - lt(A_, 0)) / 1.3) % 1; fish(img, 960 + 90 * fq, 1040 - 170 * math.sin(math.pi * fq), .5, ORANGE, 60 - 120 * fq)
    q = _sm((t - w(1) + .1) / .45); floaty(img, t, 320, 1140, 1.0); dot(img, 760, 1400 - 400 * q + 14 * math.sin(t * 3) - hop_arc(t, [w(5)], .5, 110), 1.15, "joy" if t > w(5) else "open", "wave" if int(t * 5) % 2 else "up", 5 * math.sin(t * 4), t=t); sea_front(img, t); splash(img, t, w(1) - .05, 760, 1190, .9); hud(img, t, "MEET DOT!", "A little drop in the big sea", AQUA, A_, 0); return img
def play(t):
    w = lambda i: wi(A_, 1, i); img = sky("sea"); clouds(img, t + 3); sea_back(img, t, 960); h = hop_arc(t, [w(0), w(2), w(4), w(6)], .42, 80)
    [pal(img, j, x, 1070 - hop_arc(t, [w(i)], .5, 130) + 8 * math.sin(t * 3 + j), .62, "joy", "up", t=t) for j, (x, i) in enumerate(((110, 2), (960, 4), (560, 6)))]
    floaty(img, t, 250, 1165, .92, hop=h, joy=t > w(4)); floaty(img, t, 850, 1170, .9, (YEL, WHITE), "bun", hop=h * .7); dot(img, 555, 1090 - h, .95, "joy", "up", 8 * math.sin(t * 7)); sea_front(img, t); [splash(img, t, w(i), x, 1190, s) for i, x, s in ((0, 380, 1.0), (2, 720, 1.0), (4, 540, 1.25))]
    [burst2(img, t, w(i), "SPLASH!", x, 640, c, .75, 116, DEEP) for i, x, c in ((0, 330, AQUA), (2, 740, YEL))]; hud(img, t, "SPLISH, SPLASH!", "The sea is full of drops", PINK, A_, 1); return img
def warm(t):
    w = lambda i: wi(A_, 2, i); u = t - lt(A_, 2); q = _sm((t - w(3)) / 1.3); img = sky("sea"); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for j in range(7): a = math.radians(38 + 17 * j + 3 * math.sin(t * 2)); r = 1500; d.polygon([(540, 560), (540 + r * math.cos(a - .05), 560 + r * math.sin(a - .05)), (540 + r * math.cos(a + .05), 560 + r * math.sin(a + .05))], fill=(255, 240, 150, 105))
    img.alpha_composite(g); sunface(img, 540, 570, 165 + 14 * pulse(t, [w(0), w(3)], .5), t, True); sea_back(img, t, 1010); floaty(img, t, 220, 1145, .85, flip=20, joy=True); floaty(img, t, 930, 1140, .85, (LAV, WHITE), "chk"); y = 1085 - 70 * q + 10 * math.sin(t * 3); glows(img, [(580, y, 230, (255, 236, 130), 150 * q)])
    dot(img, 580, y, 1.1, "joy" if q > .3 else "open", "up" if q > .3 else "side", 5 * math.sin(t * 5), t=t); sea_front(img, t); puffs(img, t, [(w(3) + .18 * j, 430 + 75 * ((j * 3) % 5), 1130) for j in range(9)], .7, 1.2, (0, -260)); burst2(img, t, w(3), "WARM!", 850, 880, ORANGE, .95, 116, DEEP); hud(img, t, "SO WARM!", "The sun heats up the sea", YEL, A_, 2); return img
def floatup(t):
    w = lambda i: wi(A_, 3, i); u = t - lt(A_, 3); q = _sm(u / 2.8); img = sky("sea", "high", q * .8); d = ImageDraw.Draw(img); [cloud(d, x + 20 * math.sin(t + x), (y + 1000 * q * v) % 1500 + 200, s) for x, y, s, v in ((130, 200, 1.0, 1.2), (930, 520, 1.2, 1.5), (420, 900, .7, 1.0), (760, 1250, .9, 1.3))]
    y = 1080 + 760 * q
    if y < 1950: sea_back(img, t, y); sea_front(img, t, y + 170)
    s = 1.15 - .25 * q; [pal(img, j, x + 24 * math.sin(t * 2 + j), 1230 - 40 * j - 380 * _sm((u - .3 * j) / 2.4), .5, "joy", "up", 6 * math.sin(t * 3 + j)) for j, x in enumerate((120, 960, 540))]
    puffs(img, t, [(lt(A_, 3) + .16 * j, 690 + 60 * (-1) ** j, 1010 - 90 * q) for j in range(17)], .7, .9, (0, 240)); dot(img, 700 + 40 * math.sin(t * 2), 900 - 130 * q, s, "joy", "up", 9 * math.sin(t * 3)); pip_bubble(img, t, 310 + 24 * math.sin(t * 1.7), 980 - 90 * q, 200, flip=wave_flip(t), joy=t > w(3)); burst2(img, t, w(2), "WHEEE!", 640, 500, YEL, 1.0, 120, DEEP); hud(img, t, "UP SHE FLOATS!", "Big word: EVAPORATION", YEL, A_, 3); return img

# ---------------------------------------------------------------- verse 2: the cloud
def gust(img, t, n=6):
    l = Lay((0, 400, W, 1260))
    for j in range(n): x = (j * 271 + t * 620) % 1700 - 400; y = 470 + (j * 157) % 740; l.line([(x + 14 * i, y + 12 * math.sin(i * .5 + j)) for i in range(18)], 8, (226, 240, 255, 200))
    l.flush(img)
def cold(t):
    w = lambda i: wi(B_, 0, i); img = sky("high"); clouds(img, t * 3, (220, 234, 252), ((60, 560, 1.0, 14), (620, 1180, 1.3, 20), (1250, 760, .9, 11))); gust(img, t); br = t > w(4); sh = 6 * math.sin(t * 55) if br else 0
    dot(img, 700 + sh, 850 + 14 * math.sin(t * 2.4), 1.35, "cold" if br else "wow", "down" if br else "side", 3 * math.sin(t * 3)); l = Lay((520, 880, 900, 1160)); x, y = 700 + sh, 850 + 14 * math.sin(t * 2.4)
    if br: l.line(quad((x - 104, y + 78), (x - 50, y + 122), (x + 50, y + 122), (x + 104, y + 78)), 34, RED); [l.line([(x + 60, y + 104), (x + 78 + 10 * math.sin(t * 6), y + 190)], 32, darker(RED, 30))]; l.flush(img)
    pip_bubble(img, t, 290, 960, 215, joy=True, flip=wave_flip(t)); d = ImageDraw.Draw(img); rng = random.Random(4); [sparkle4(d, (rng.uniform(0, W) + t * 90) % W, rng.uniform(420, 1230), 9 + 7 * math.sin(t * 5 + j), WHITE) for j in range(16)]; burst2(img, t, w(6), "BRRR!", 660, 520, AQUA, .95, 130, DEEP); hud(img, t, "IT'S COLD UP HERE!", "The air is chilly in the sky", AQUA, B_, 0); return img
def hands(t):
    w = lambda i: wi(B_, 1, i); img = sky("high", "grey", .2); clouds(img, t, (206, 222, 246)); u = t - lt(B_, 1); hp = hop_arc(t, [w(4), w(6)], .45, 40)
    for r, (y, s, n, dl) in enumerate(((620, .66, 5, .7), (820, .74, 4, .35), (1060, .92, 3, 0))):
        for j in range(n):
            q = _sm((u - dl - .1 * j) / .5); x0 = (540 if r < 2 else 415) + (j - (n - 1) / 2) * 312 * s; x = x0 + (1 - q) * (900 if j >= n / 2 else -900); yy = y + 14 * math.sin(t * 3.4 + j * .9 + r) - hp
            if r == 2 and j == 1: dot(img, x, yy, s, "joy", "side", 4 * math.sin(t * 3.4 + j))
            else: pal(img, j + r, x, yy, s, "joy" if (j + r) % 3 else "open", "side", 4 * math.sin(t * 3.4 + j), t)
    pip_bubble(img, t, 905, 1085, 150, joy=t > w(4), flip=wave_flip(t)); hud(img, t, "HOLD HANDS!", "The drops stick together", PINK, B_, 1); return img
def makecloud(t):
    w = lambda i: wi(B_, 2, i); u = t - lt(B_, 2); g = _sm((t - w(5) + .1) / .5); z = .35 + .25 * _sm(u / 1.0) + .4 * eb(t, w(4), .45); img = sky("high", "grey", .2 + .8 * g); clouds(img, t, blend((206, 222, 246), (170, 184, 212), g)); bigcloud(img, 540, 850, z * 1.02, g, t, "joy" if t > w(6) else "open")
    for j in range(14): q = _sm((u - .09 * j) / .75); a = j * 2.4; q < .98 and dot(img, 540 + (1 - q) * 720 * math.cos(a), 850 + (1 - q) * 560 * math.sin(a), .55 * (1 - .5 * q), "joy", "side", 0, "dot" if j == 5 else ("teal", "lilac")[j % 2])
    if t > w(6): dot(img, 760, 600 + 10 * math.sin(t * 3), .6, "joy", "wave")
    pip_bubble(img, t, 215, 1130, 160, joy=t > w(4), flip=120 if t > w(4) else 30); [burst2(img, t, w(i), s, x, y, c, .6, z_, DEEP) for i, s, x, y, c, z_ in ((4, "BIG!", 830, 1130, YEL, 130), (5, "GRAY!", 830, 1130, LAV, 120))]; hud(img, t, "MAKE A CLOUD!", "Big word: CONDENSATION", LAV, B_, 2); return img
def rumble(t):
    w = lambda i: wi(B_, 3, i); r = max(pulse(t, [w(0), w(1)], .6), 0); img = sky("grey"); clouds(img, t, (170, 184, 212)); f = pulse(t, [w(0) + .05, w(1) + .05], .3)
    if f > .05: img.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 200, int(110 * f))))
    dx = 12 * r * math.sin(t * 60); loud = t < w(2) - .05; pip(img, t, 320 + dx, 800, .8, flip=20 if loud else 120, mouth=True if loud else None, joy=not loud, no_shadow=True, bob_amp=4); dot(img, 700 + dx, 690 - hop_arc(t, [w(0), w(1)], .4, 60), .82, "wow" if loud else "joy", "up"); bigcloud(img, 540 + dx, 940, 1.02, 1, t, "loud" if loud else "joy", .05 * r)
    if loud:
        l = Lay((0, 400, W, 1300)); [l.arc(540 + dx, 1000, 440 + 70 * j + 40 * r, a, a + 26, 13, YEL) for j in range(2) for a in (-14, 168)]; l.flush(img)
    [burst2(img, t, w(i), "RUMBLE!", x, y, c, .85, 118, DEEP) for i, x, y, c in ((0, 330, 1210, YEL), (1, 720, 1210, ORANGE))]; burst2(img, t, w(4), "THAT WAS LOUD!", 540, 1225, WHITE, 1.0, 88, DEEP); hud(img, t, "WHAT'S THAT NOISE?", "Clouds can rumble", ORANGE, B_, 3); return img

# ---------------------------------------------------------------- verse 3: the rain
def pitter(t):
    w = lambda i: wi(C_, 0, i); u = t - lt(C_, 0); q = _sm(u / 2.9); img = sky("rain"); hills(img, WET, int(1420 - 230 * q)); rain(img, t, 50); bigcloud(img, 540, 500 - 430 * _sm((u - .4) / 1.5), .9, 1, t, None)
    for j, (x, y) in enumerate(((140, 700), (930, 640), (170, 1120), (900, 1130), (520, 1165))): q2 = _sm((u - .15 * j) / .5); pal(img, j, x + 14 * math.sin(t * 3 + j), y - 300 * (1 - q2) + 22 * math.sin(t * 5 + j * 1.7), .55, "joy", "up", 8 * math.sin(t * 4 + j)) if u > .15 * j else None
    dot(img, 660, 870 - 330 * (1 - _sm(u / .6)) + 24 * math.sin(t * 4), 1.2, "joy", "up", 10 * math.sin(t * 5)); pip_bubble(img, t, 330, 960, 170, flip=120, joy=t > w(2)); [burst2(img, t, w(i), s, x, 480, c, .6, 104, DEEP) for i, s, x, c in ((0, "PITTER!", 330, YEL), (1, "PATTER!", 720, AQUA))]; hud(img, t, "HERE COMES THE RAIN!", "Big word: PRECIPITATION", AQUA, C_, 0); return img
def roof(t):
    w = lambda i: wi(C_, 1, i); img = sky("rain"); clouds(img, t, (178, 192, 216)); hills(img, WET, 1020); l = Lay((0, 480, W, 1300))
    l.rr(90, 860, 620, 1190, 10, (255, 236, 204)); l.poly([(30, 880), (355, 590), (680, 880)], (190, 50, 60)); l.poly([(66, 868), (355, 612), (644, 868)], (228, 78, 80)); [l.line([(355 - (r + 1) * 72 + 8, 640 + 62 * r + 26), (355 + (r + 1) * 72 - 8, 640 + 62 * r + 26)], 7, (190, 50, 60)) for r in range(3)]; l.line([(20, 884), (690, 884)], 22, (240, 246, 252)); l.line([(690, 884), (690, 1176), (730, 1196)], 22, (240, 246, 252))
    l.rr(300, 930, 540, 1110, 14, (150, 96, 70)); l.rr(314, 944, 526, 1096, 8, (255, 224, 130)); l.rr(130, 980, 250, 1190, 14, (70, 140, 200)); l.ell(230, 1092, 8, 8, YEL)
    gq = _sm((t - w(4) + .1) / .6); rng = random.Random(9)
    for j in range(26): x = rng.uniform(720, 1070); y = rng.uniform(1130, 1230); hh = (30 + 70 * gq) * rng.uniform(.7, 1.2); l.poly([(x - 9, y), (x + 6 * math.sin(t * 2 + j), y - hh), (x + 9, y)], ((110, 206, 110), (80, 184, 90))[j % 2])
    [(l.line([(x, 1200), (x, 1200 - 130 * gq)], 9, STEM), flower(l, x, 1200 - 130 * gq, 36 * gq, c)) for x, c in ((810, PINK), (930, YEL), (1025, LAV))]; l.flush(img); b = bunny_scaled("up", .56, False); win = Image.new("RGBA", (W, H), (0, 0, 0, 0)); comp(win, b, 420 - b.width / 2, 955); img.alpha_composite(win.crop((314, 944, 526, 1096)), (314, 944)); ImageDraw.Draw(img).line([(420, 944), (420, 960)], fill=(150, 96, 70), width=10)
    rain(img, t, 40); P = [(lt(C_, 1), 400, 380), (w(2), 390, 600), (w(2) + .35, 560, 760), (w(4), 860, 1130), (w(4) + .4, 860, 1130), (99, 860, 1130)]
    k = max([i for i in range(5) if t >= P[i][0]] or [0]); a, b2 = P[k], P[k + 1]; f = min(1, (t - a[0]) / max(.05, b2[0] - a[0])) if k < 4 else 0; x, y = a[1] + (b2[1] - a[1]) * f, a[2] + (b2[2] - a[2]) * (f * f if k == 0 else f) - (0, 90, 150, 60, 0)[k] * math.sin(math.pi * f)
    dot(img, x, y - 70, .85, "joy", "up", 12 * math.sin(t * 6)); splash(img, t, w(2), 390, 660, .5); splash(img, t, w(2) + .35, 560, 830, .5); splash(img, t, w(4), 860, 1190, .7); [burst2(img, t, w(2) + d_, s, x_, y_, c, .5, 92, DEEP) for d_, s, x_, y_, c in ((0, "PLINK!", 840, 500, YEL), (.4, "PLONK!", 880, 610, AQUA))]; burst2(img, t, w(4), "PLOP!", 850, 880, PINK, .8, 110, DEEP); hud(img, t, "PLINK, PLONK, PLOP!", "Rain helps the grass grow", LEAF, C_, 1); return img
def puddle(l, x, y, rx, ry): l.ell(x, y, rx, ry, (62, 140, 206)); l.ell(x, y - 4, rx * .95, ry * .88, (120, 200, 244)); l.ell(x - rx * .3, y - ry * .3, rx * .34, ry * .16, (206, 238, 255))
def boots(t):
    w = lambda i: wi(C_, 2, i); img = sky("rain", "land", .3); clouds(img, t, (200, 212, 232)); hills(img, WET, 960, 1.5); l = Lay((0, 1080, W, 1320)); puddle(l, 680, 1200, 330, 62); l.flush(img); rain(img, t, 34); j = _sm((t - w(4)) / max(.2, w(6) - w(4))); on = t > w(2) - .05
    chk(img, t, 990, 1130, .75, wing=t > w(6)); dot(img, 815, 1130 - hop_arc(t, [w(6)], .5, 190), .72, "wow" if w(4) < t < w(6) else "joy", "up"); x = 280 + 340 * j; g = 1235 - 30 * j; lift = 300 * math.sin(math.pi * j) + hop_arc(t, [w(2)], .35, 60)
    fn = lambda: pip(img, t, x, g, 1.12, flip=120 if t > w(2) else 30, lift=lift, joy=t > w(6) - .1, no_shadow=j > 0); booted(fn) if on else fn()
    if not on: d = Lay((60, 940, 520, 1260)); [(d.rr(x_ - 38, 1130, x_ + 38, 1226, 14, YEL), d.ell(x_ + 12, 1216, 50, 24, YEL), d.rr(x_ - 42, 1120, x_ + 42, 1142, 10, (255, 236, 130))) for x_ in (90 + 10, 470)]; d.flush(img)
    splash(img, t, w(6), 640, 1200, 1.4, .9); burst2(img, t, w(2), "BOOTS ON!", 420, 620, YEL, .9, 108, DEEP); burst2(img, t, w(6), "SPLASH!", 600, 560, AQUA, .9, 140, DEEP); hud(img, t, "PUDDLE JUMP!", "Boots on first!", YEL, C_, 2); return img
def spin(t):
    w = lambda i: wi(C_, 3, i); img = sky("land", "rain", .35); clouds(img, t, (220, 230, 244)); sunface(img, 130, 520, 80, t, True); hills(img, WET, 940, 3); l = Lay((0, 1080, W, 1330)); puddle(l, 540, 1212, 520, 80); l.flush(img); rain(img, t, 26); h = hop_arc(t, [w(0), w(2)], .42, 90); a = 1
    for i in (4, 5, 6):
        if w(i) <= t < w(i) + .42: a = math.cos(2 * math.pi * (t - w(i)) / .42); h = 46 * math.sin(math.pi * (t - w(i)) / .42)
    sx = max(.16, abs(a)); bun(img, t, 215, 1222, 1.0, arms="up", hop=h * .8); chk(img, t, 900, 1226, 1.25, wing=True, hop=h * .7); booted(lambda: pip(img, t, 540, 1246, 1.15, flip=120, lift=h, joy=True, sx=sx, bob_amp=6)); dot(img, 900, 730 - h * .5 + 14 * math.sin(t * 3), .72, "joy", "up", 360 * _sm((t - w(4)) / 1.2) if t > w(4) else 0); pal(img, 0, 190, 760 + 14 * math.sin(t * 3 + 1), .55, "joy", "up")
    [splash(img, t, w(i), x, 1210, 1.0) for i, x in ((0, 330), (2, 760), (6, 540))]; [burst2(img, t, w(i), s, x, 540, c, .36, 112, DEEP) for i, s, x, c in ((4, "SPIN!", 280, PINK), (5, "SPIN!", 540, YEL), (6, "SPIN!", 800, AQUA))]; hud(img, t, "SPLASH AND SPIN!", "Puddles are made of rain", PINK, C_, 3); return img

# ---------------------------------------------------------------- verse 4: the river
def trees(img, items): d = ImageDraw.Draw(img); [tree(d, x, y, s, c) for x, y, s, c in items]
STR = quad((700, 560), (240, 700), (1000, 800), (560, 960), 30) + quad((560, 960), (200, 1090), (560, 1180), (900, 1320), 30)[1:]
def stream(t):
    w = lambda i: wi(D_, 0, i); u = t - lt(D_, 0); img = sky("land"); clouds(img, t); sunface(img, 150, 500, 85, t); l = Lay()
    l.poly([(0, H), (0, 900)] + quad((0, 900), (300, 760), (560, 500), (720, 520)) + quad((720, 520), (900, 540), (1000, 720), (1080, 760)) + [(W, H)], (112, 204, 116)); l.poly([(0, H), (0, 1120)] + quad((0, 1120), (300, 1010), (700, 1180), (1080, 1090)) + [(W, H)], (86, 184, 98)); n = len(STR)
    for wd, c in ((22, (60, 150, 220)), (0, (120, 206, 248))): [l.line([STR[i], STR[i + 1]], 34 + 100 * i / n + wd, c) for i in range(n - 1)]
    for j in range(15): i = ((j / 15 + t * .3) % 1) * (n - 2); x, y = lerp(STR[int(i)], STR[int(i) + 1], i % 1); wd = 34 + 100 * i / n; x += (j % 3 - 1) * wd * .24; l.line([(x + wd * .05 * (m - 3), y + wd * .05 * math.sin(m * 1.6 + t * 6)) for m in range(7)], 3 + 4 * i / n, (232, 248, 255))
    l.flush(img); trees(img, [(150, 960, .75, (70, 160, 90)), (960, 860, .7, (90, 180, 100)), (330, 860, .5, (90, 180, 100))])
    for j in (3, 2, 1, 0):
        if u < .3 * j: continue
        i = max(0, _sm((u - .3 * j) / 2.7) * (n * .84 - 8 * j)); x, y = lerp(STR[int(i)], STR[int(i) + 1], i % 1); z = .34 + .5 * i / n; a = 10 * math.sin(t * 6 + j)
        if j == 0: dot(img, x, y - 60 * z, z * 1.2, "joy", "up", a)
        else: pal(img, j, x, y - 50 * z, z * .72, "joy", "up", a)
    pip(img, t, 210, 1240, .92, flip=wave_flip(t), joy=t > w(5), lift=hop_arc(t, [w(2), w(5)], .4, 50)); burst2(img, t, w(2), "WHEEE!", 440, 620, YEL, .9, 116, DEEP); hud(img, t, "DOWN THE HILL!", "Little drops make a stream", LEAF, D_, 0); return img
ROCKS = ((230, 0, 1.2), (820, 330, 1.35), (300, 700, 1.3), (790, 1040, 1.2), (250, 1400, 1.25), (830, 1750, 1.2), (270, 2100, 1.2))
def rocks(t):
    w = lambda i: wi(D_, 1, i); u = t - lt(D_, 1); sc = u * 400; img = Image.new("RGBA", (W, H), (96, 192, 244, 255)); l = Lay(); bank = lambda y, s: (80 if s < 0 else 1000) + 34 * math.sin((y + sc) / 130 + s)
    for s in (-1, 1): e = -20 if s < 0 else W + 20; l.poly([(e, -10)] + [(bank(y, s) - s * 22, y) for y in range(-10, H + 31, 30)] + [(e, H + 20)], (240, 220, 164)); l.poly([(e, -10)] + [(bank(y, s) + s * 10, y) for y in range(-10, H + 31, 30)] + [(e, H + 20)], (92, 190, 100))
    for j in range(22): y = (j * 173 - sc * 1.15) % 2100 - 100; x = 190 + (j * 311) % 720; l.line([(x + 8 * math.sin(i * .8), y + 14 * i) for i in range(8)], 9, (208, 238, 255))
    for x, y0, z in ROCKS:
        y = 620 + y0 - sc
        if -200 < y < 2050: l.ell(x, y + 16, 134 * z, 96 * z, (226, 246, 255)); l.ell(x, y + 6, 116 * z, 82 * z, (108, 112, 134)); l.ell(x - 6, y - 6, 104 * z, 70 * z, (150, 156, 178)); l.ell(x - 34 * z, y - 30 * z, 38 * z, 16 * z, (188, 194, 212)); l.ell(x + 50 * z, y + 22 * z, 26 * z, 13 * z, (110, 190, 110))
    l.flush(img);  an = 14 * math.sin((sc + 150) / 345 * math.pi + .25)
    xa = 540 - rock_x(695 + sc); xb = 540 - rock_x(1180 + sc); raft(img, xb, 1150, .84, -an * .5); pip(img, t, xb, 1160, .85, flip=95, joy=True, no_shadow=True, lean=an, bob_amp=8); dot(img, xa, 655 + 14 * math.sin(t * 5), .95, "joy", "side", an)
    [burst2(img, t, w(i), "SWISH!", x, y, c, .7, 108, DEEP) for i, x, y, c in ((2, 300, 480, YEL), (6, 760, 480, PINK))]; hud(img, t, "ROUND THE ROCKS!", "Swish left, swish right", YEL, D_, 1); return img
def rock_x(yy):                                             # x offset that keeps riders on the free side of the rocks (yy = river position)
    pts = [(-600, 200)] + [(y0 + 620, (x - 540) * .72) for x, y0, z in ROCKS] + [(4000, 0)]
    for (a, xa), (b, xb) in zip(pts, pts[1:]):
        if a <= yy < b: return xa + (xb - xa) * _sm((yy - a) / (b - a))
    return 0
def wide(t):
    w = lambda i: wi(D_, 2, i); u = t - lt(D_, 2); img = sky("land"); clouds(img, t); sunface(img, 870, 510, 90, t, t > w(5)); hills(img, GRASS, 860, 1); q = _sm((t - w(3) + .15) / .9); l = Lay((0, 860, W, H)); hw = 110 + 200 * q; bw = 420 + 420 * q
    l.poly([(540 - hw - 14, 960), (540 + hw + 14, 960), (540 + bw + 60, H), (540 - bw - 60, H)], (240, 220, 164)); l.poly([(540 - hw, 960), (540 + hw, 960), (540 + bw, H), (540 - bw, H)], (92, 190, 242)); [l.line([(x + 9 * i, y + 5 * math.sin(i)) for i in range(9)], 7, (206, 238, 255)) for j in range(12) for y in (980 + ((j * 97 + t * 160) % 620),) for x in (540 + ((j * 211) % 600 - 340) * (.35 + .65 * (y - 960) / 620) * (.6 + .4 * q),)]; l.flush(img)
    trees(img, [(90, 1030, .8, (70, 160, 90)), (990, 1020, .8, (90, 180, 100)), (230, 960, .5, (90, 180, 100))]);
    y = 8 * math.sin(t * 3); [pal(img, j, x, yy + 10 * math.sin(t * 3 + j), .5, "joy", "up", t=t) for j, (x, yy) in enumerate(((555, 1010),))]; raft(img, 340, 1215 + y, .95, 2 * math.sin(t * 2)); pip(img, t, 340, 1222 + y, .98, flip=wave_flip(t) if t < w(5) else 120, joy=t > w(5), no_shadow=True, bob_amp=8); dot(img, 730, 1080 + y, 1.1, "joy" if t > w(3) else "open", "up", 6 * math.sin(t * 4), t=t); bun(img, t, 975, 1246, .8, arms="up"); burst2(img, t, w(3), "SO WIDE!", 540, 620, AQUA, 1.0, 126, DEEP); hud(img, t, "THE BIG RIVER!", "Lots of streams join up", AQUA, D_, 2); return img
def back(t):
    w = lambda i: wi(D_, 3, i); img = sky("sea"); clouds(img, t); sunface(img, 170, 510, 90, t, True); l = Lay((0, 860, W, 1100)); l.poly([(1100, 880), (820, 930), (700, 1100), (1100, 1100)], (112, 204, 116)); l.poly([(1100, 940), (930, 960), (760, 1100), (980, 1100), (1100, 990)], (120, 206, 248)); l.flush(img); sea_back(img, t, 1020)
    q = _sm((t - w(3)) / max(.2, w(6) - w(3))); a = (930, 930); b = (600, 1130); x, y = lerp(a, b, q); y -= 330 * math.sin(math.pi * q); done = t > w(6); [pal(img, j, x_, 1130 - (hop_arc(t, [w(6) + .1 * j], .5, 120) if done else 0) + 8 * math.sin(t * 3 + j), .6, "joy", "up") for j, x_ in enumerate((110, 830, 960))]
    floaty(img, t, 300, 1160, .95, joy=done, hop=hop_arc(t, [w(6)], .45, 60)); dot(img, x, (y if not done else 1075 + 10 * math.sin(t * 3) - hop_arc(t, [w(6) + .25], .5, 90)), 1.05, "joy", "up", 360 * q if q < 1 else 0); sea_front(img, t); splash(img, t, w(6), 600, 1190, 1.3, .9); burst2(img, t, w(6), "HOME!", 600, 620, YEL, 1.1, 140, DEEP); confetti(img, t, w(6), 1.4, 24, 5, 440); hud(img, t, "BACK TO THE SEA!", "What a big trip!", PINK, D_, 3); return img

# ---------------------------------------------------------------- lyrics
COLW = {"raindrop": AQUA, "trip": YEL, "little": PINK, "drop": AQUA, "drops": AQUA, "sea": PIPC, "splash": AQUA, "splish": AQUA, "play": ORANGE, "me": PIPC, "sunshine": YEL, "warm": ORANGE, "light": YEL, "up": ORANGE, "floats": LAV, "high": AQUA, "air": LAV, "cold": AQUA, "hands": PINK, "hold": PINK, "big": YEL, "gray": (180, 190, 220), "cloud": LAV, "rumble": ORANGE, "loud": YEL, "pitter": AQUA, "patter": PIPC, "down": LAV, "roof": (255, 110, 100), "grass": LEAF, "pip": PIPC, "boots": YEL, "jumps": ORANGE, "spin": PINK, "stream": AQUA, "hill": LEAF, "rocks": LAV, "round": PINK, "still": ORANGE, "river": AQUA, "wide": YEL, "free": ORANGE, "back": PINK, "sun": YEL, "rain": AQUA, "thank": PINK, "sing": PINK}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)

# ---------------------------------------------------------------- intro + outro
def bay(t, hop=0, joy=False):
    img = sky("sea"); clouds(img, t); sunface(img, 170, 570, 90, t); sea_back(img, t); floaty(img, t, 290, 1150, 1.08, hop=hop, joy=joy); return img
def scene_intro(t):
    P = TITLE_T[0] - .15; hp = hop_arc(t, [P, TITLE_T[4]], .45, 60); img = bay(t, hp, t > P); fl = _sm(t / P) ** 2 if t < P else 1
    if t < P: dot(img, 720, 560 + 620 * (t / P) ** 2, 1.5, "wow", "up", 10 * math.sin(t * 9)); l = Lay((560, 380, 900, 1000)); y = 560 + 620 * (t / P) ** 2; [l.line([(720 + a, y - 330 - b), (720 + a, y - 240 - b)], 11, WHITE) for a, b in ((-80, 0), (0, 50), (80, 0))]; l.flush(img)
    else: dot(img, 720, 1040 - hop_arc(t, [P + .35, TITLE_T[4]], .5, 130) + 260 * (1 - _sm((t - P - .15) / .35)) + 10 * math.sin(t * 3), 1.3, "joy", "wave" if int(t * 5) % 2 else "up", 5 * math.sin(t * 4))
    sea_front(img, t); splash(img, t, P, 720, 1190, 1.5, .9); confetti(img, t, TITLE_T[4], 1.5, 28, 4, 440); d = ImageDraw.Draw(img)
    if t < P: big_word(d, (540, 130), "WHERE DOES", 160, YEL); big_word(d, (540, 320), "RAIN GO?!", 185, WHITE)
    else:
        big_word(d, (540, 140), "RAINDROP TRIP!" if t > TITLE_T[1] - .05 else "RAINDROP", int(150 * eb(t, P)), AQUA)
        if t > TITLE_T[2] - .05: big_word(d, (540, 310), "Sing with Pip!", int(130 * eb(t, TITLE_T[2] - .05)), YEL)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
CX, CY, CRX, CRY = 540, 830, 345, 300
def cycle_map(t):
    w = lambda i: wi("outro", 0, i); img = sky("land"); l = Lay((0, 380, W, H)); l.poly([(880, 540), (1160, 1040), (600, 1040)], (150, 160, 190)); l.poly([(880, 540), (1160, 1040), (930, 1040)], (128, 138, 172)); l.poly([(880, 540), (947, 660), (915, 640), (886, 690), (852, 640), (813, 660)], WHITE); l.poly(quad((480, H), (560, 1300), (420, 1120), (640, 1000)) + quad((640, 1000), (760, 900), (960, 900), (1100, 940)) + [(1100, H)], (100, 196, 108)); l.line(quad((890, 700), (800, 860), (980, 960), (500, 1190)), 50, (110, 200, 246)); l.flush(img); sunface(img, 130, 520, 80, t, True)
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wave_layer(s, t, 1110, 14, 110, 0, 1.6, SEAC[1]); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(0, 1000), (640, 1000), (585, 1060), (530, 1140), (530, 1300), (505, H), (0, H)], fill=255); img.paste(s, (0, 0), ImageChops.multiply(m, s.getchannel("A"))); bigcloud(img, 560, 495, .36, .6, t, "joy");
    l = Lay((100, 440, 1000, 1240))
    P = lambda a: (CX + CRX * math.cos(math.radians(a)), CY + CRY * math.sin(math.radians(a)))
    for a0, c in ((150, ORANGE), (-62, PIPC), (30, LEAF)):                       # up, down, round
        l.line([P(a0 + 4 * j) for j in range(14)], 40, WHITE); a1 = a0 + 54; x, y = P(a1); dx, dy = P(a1 + 3); n = math.hypot(dx - x, dy - y); ux, uy = (dx - x) / n, (dy - y) / n
        l.poly([(x - uy * 62 - ux * 8, y + ux * 62 - uy * 8), (x + ux * 86, y + uy * 86), (x + uy * 62 - ux * 8, y - ux * 62 - uy * 8)], WHITE); l.line([P(a0 + 4 * j) for j in range(14)], 24, c); l.poly([(x - uy * 44, y + ux * 44), (x + ux * 66, y + uy * 66), (x + uy * 44, y - ux * 44)], c)
    l.flush(img); T_ = [lt("outro", 0), w(0), w(2), w(4), le("outro", 0) + .3]; A = [135, 150, 262, 380, 500]; k = max(i for i in range(4) if t >= T_[i] or i == 0); f = _sm((t - T_[k]) / max(.05, T_[k + 1] - T_[k])); x, y = P(A[k] + (A[k + 1] - A[k]) * f); pip(img, t, 540, 1060, .78, flip=wave_flip(t), joy=t > w(4), lift=hop_arc(t, [w(0), w(2), w(4)], .4, 40), no_shadow=True); dot(img, x, y, .72, "joy", "up", 8 * math.sin(t * 5))
    [burst2(img, t, w(i), s_, x_, y_, c, .7, 100, DEEP) for i, s_, x_, y_, c in ((0, "UP!", 180, 700, ORANGE), (2, "DOWN!", 880, 480, PIPC), (4, "ROUND!", 800, 1200, LEAF))]; hud(img, t, "ROUND AND ROUND!", "Big word: WATER CYCLE", YEL, "outro", 0, True); return img
def thanks(t):
    w = lambda i: wi("outro", 1, i); img = sky("land"); sunface(img, 250, 620, 145 + 16 * pulse(t, [w(0), w(2)], .5), t, True); bigcloud(img, 770, 640, .56 * (1 + .06 * pulse(t, [w(4), w(6)], .5)), .35, t, "joy"); hills(img, GRASS, 1000, 2)
    l = Lay((0, 940, W, 1300)); [(l.line([(x, y), (x, y - 80 * z)], 9, STEM), flower(l, x, y - 80 * z, 34 * z, c)) for x, y, z, c in ((60, 1120, 1, PINK), (520, 1090, 1, YEL), (1020, 1130, 1, LAV), (650, 1110, .8, WHITE))]; l.flush(img); hp = hop_arc(t, [w(0), w(2), w(4), w(6)], .42, 60)
    bun(img, t, 130, 1238, .92, arms="up", hop=hp); pip(img, t, 390, 1240, 1.1, flip=120, lift=hp, joy=t > w(2)); dot(img, 690, 1100 - hp, 1.05, "joy", "up", 6 * math.sin(t * 5)); chk(img, t, 910, 1240, 1.2, wing=True, hop=hp); hearts_up(img, t, w(2), 530, 720, 1.3, 7, 3); hearts_up(img, t, w(6), 530, 720, 1.8, 9, 5); hud(img, t, "THANK YOU!", "Sun and rain help us grow", PINK, "outro", 1, True); return img
def scene_outro(t):
    if t < END_T: return cycle_map(t) if t < lt("outro", 1) else thanks(t)
    hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); q = _sm((t - DUR + .9) / .9); img = bay(t, hy, True); q > 0 and glows(img, [(720, 1000 - 420 * q, 220, (255, 236, 130), 140)]); dot(img, 720, 1040 - hy - 420 * q + 10 * math.sin(t * 3), 1.3, "joy", "wave" if int(t * 5) % 2 else "up", 5 * math.sin(t * 4)); sea_front(img, t)
    d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); s = "Where will Dot go next?"; outlined(d, (540, 330), s, fit_font(d, s, int(68 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {A_: (hello, play, warm, floatup), B_: (cold, hands, makecloud, rumble), C_: (pitter, roof, boots, spin), D_: (stream, rocks, wide, back)}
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

