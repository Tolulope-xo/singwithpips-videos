"""Sing with Pip #88 — "Going Up! Count to 20 with Pip!" — original COUNTING song for the numbers 11 to 20.
A cut-open tower: Pip's lift climbs one floor per number and every floor shows ten things and some more.
Original rhyme + tune (74 BPM "lift-lounge pop" that climbs one semitone per verse, Eb to G). Pip is identical to video #1.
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
THEMES = ["low", "mid", "high", "roof"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody, written in C and lifted by KEY[verse] semitones (Cmaj7-Am7 | Dm7-G7 | Em7-A7 | Dm7-G7)
MEL = [["E5", "G5", "B5", "A5", "G5", "E5", "C5"], ["D5", "F5", "A5", "C6", "B5", "G5", "D5"],
       ["G5", "B5", "G5", "E5", "A5", "G5", "C#5"], ["F5", "A5", "F5", "D5", "G5", "B5", "G5"]]
MO = [["C5", "E5", "G5", "A5", "B5", "G5", "C6"], ["A5", "F5", "D5", "G5", "A5", "B5", "C6"]]
KEY = [3, 4, 5, 6, 7]
VERSES = [
    ("low", ["In the lift, the doors go ding!", "E-lev-en frogs start to sing!", "Twelve warm pies up on a tray!", "Thir-teen socks all dance and play!"]),
    ("mid", ["Up we go, the but-tons glow!", "Four-teen snails all in a row!", "Fif-teen fish swim round and round!", "Six-teen drums, a boom boom sound!"]),
    ("high", ["High-er still, we're near the top!", "Sev-en-teen balls bounce and hop!", "Eight-een bees buzz by the door!", "Nine-teen stars, and just one more!"]),
    ("roof", ["Twen-ty! Twen-ty! Here we are!", "On the roof, we see so far!", "Twen-ty pa-per planes fly by!", "Count them as they zoom up high!"]),
]
OUTRO = ["E-lev-en to twen-ty, yay!", "Count with Pip a-gain to-day!"]
TITLE_WORDS = ["Going", "Up!", "Count", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL)): add_line(2 + vi * 4 + li, txt, mel, th, li)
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

SCENES = [("intro", 0, 2), ("low", 2, 6), ("mid", 6, 10), ("high", 10, 14), ("roof", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 1.9, 2.4, 2.8]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
A_, B_, C_, D_ = THEMES
NUM_AT = {11: ("low", 1), 12: ("low", 2), 13: ("low", 3), 14: ("mid", 1), 15: ("mid", 2), 16: ("mid", 3), 17: ("high", 1), 18: ("high", 2), 19: ("high", 3), 20: ("roof", 0)}
def num_t(n): return wi(*NUM_AT[n], 0)
def item_t(n, j):                                          # thing j of n appears: the first ten in a quick run, then the extras one by one
    s, e = num_t(n) + .10, le(*NUM_AT[n]) - .75
    return s + j * .055 if j < 10 else s + .62 + (j - 10) * (e - s - .62) / max(1, n - 10)
def plane_t(j): a, b = wi(D_, 3, 0), wi(D_, 3, 4); return a + (j - 10) * (b - a) / 9
def step_t(j): a, b = wi("outro", 1, 0), END_T - .55; return a + j * (b - a) / 9

def sfx_events():
    ev = [(0, ("slide", 0)), (.4, ("ding", 0)), (TITLE_T[0], ("tada", 0)), (TITLE_T[1], ("rise", 0)), (TITLE_T[-1], ("shine", 0)), (wi(A_, 0, 6), ("ding", 0)), (wi(A_, 0, 6) + .22, ("ding", 2))]
    for n in range(11, 20):
        ev += [(num_t(n) - .1, ("rise", n - 11))] + [(item_t(n, j), ("tick", j)) for j in range(10)] + [(item_t(n, j), ("bell", j - 10)) for j in range(10, n)]
    ev += [(wi(A_, 1, 4), ("croak", 0)), (wi(A_, 1, 4) + .3, ("croak", 1)), (wi(A_, 3, 3), ("boing", 0)), (wi(A_, 3, 5), ("boing", 1))]
    ev += [(wi(B_, 0, 4) + .09 * j, ("bell", j)) for j in range(10)] + [(wi(B_, 2, 2), ("bubble", 0)), (wi(B_, 2, 3), ("bubble", 1)), (wi(B_, 2, 5), ("bubble", 2)), (wi(B_, 3, 3), ("boom", 0)), (wi(B_, 3, 4), ("boom", 0))]
    ev += [(lt(C_, 0), ("wind", 0)), (wi(C_, 1, 2), ("boing", 0)), (wi(C_, 1, 4), ("boing", 2)), (wi(C_, 2, 2), ("buzz", 0)), (wi(C_, 3, 4), ("shine", 0))]
    ev += [(num_t(20) - .1, ("rise", 9)), (num_t(20), ("tada", 0)), (wi(D_, 0, 1), ("tada", 0)), (lt(D_, 1), ("wind", 0)), (wi(D_, 2, 0), ("wind", 0)), (wi(D_, 2, 3), ("wind", 1)), (wi(D_, 3, 5), ("rise", 6))] + [(plane_t(j), ("bell", j - 10)) for j in range(10, 20)]
    ev += [(wi("outro", 0, 0), ("ding", 0)), (wi("outro", 0, 2), ("ding", 2)), (wi("outro", 0, 3), ("tada", 0))] + [(step_t(j), ("bell", j)) for j in range(10)] + [(END_T, ("tada", 0)), (DUR - .8, ("slide", 0))]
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
    def rhodes(m, d=.6):                                   # electric piano: soft FM tine
        t = T(d); f = midi_f(m); return np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t) + .25 * np.exp(-t * 18) * np.sin(2 * np.pi * f * 14 * t)) * np.exp(-t * 2.6) * env(t, d, .004, .1)
    @functools.lru_cache(None)
    def bass(m, d=.3): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + .3 * np.sin(6 * np.pi * f * t) * np.exp(-t * 12)) * np.exp(-t * 3) * env(t, d, .005, .05)
    @functools.lru_cache(None)
    def vibes(m, d=.8): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9)) * (1 + .22 * np.sin(2 * np.pi * 5.5 * t)) * np.exp(-t * 3.6) * env(t, d)
    @functools.lru_cache(None)
    def flute(m, d=.36): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + .12 * np.sin(2 * np.pi * 5 * t)) + .2 * np.sin(4 * np.pi * f * t) + .05 * noise(d, 2000, 6000, 3)) * env(t, d, .035, .08)
    @functools.lru_cache(None)
    def organ(m, d=.34): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * a for h, a in ((1, 1), (2, .6), (3, .35), (4, .2))) * (1 + .1 * np.sin(2 * np.pi * 6.5 * t)) * env(t, d, .012, .05)
    @functools.lru_cache(None)
    def horn(m, d=.34): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** (1.1 + .8 * np.exp(-1)) for h in range(1, 8)) * env(t, d, .03, .07)
    @functools.lru_cache(None)
    def pad(m, d): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * (1 + e) * h * t) / h ** 2 for h in (1, 2, 3) for e in (-.003, .003)) * env(t, d, .2, .25)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(50 + 75 * np.exp(-t * 42)) / SR) * np.exp(-t * 15)
    @functools.lru_cache(None)
    def hat(a=0): t = T(.06); return noise(.06, 6500, 13000, 11 + a) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def snap(): t = T(.1); return noise(.1, 1500, 3800, 9) * np.exp(-t * 60) + .4 * np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 80)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"C": ((64, 67, 71, 74), 36), "Am": ((64, 67, 69, 72), 33), "Dm": ((65, 69, 72, 76), 38), "G7": ((65, 69, 71, 74), 31), "Em": ((62, 67, 71, 74), 40), "A7": ((61, 67, 69, 73), 33), "F": ((64, 65, 69, 72), 41)}
    V = [["C", "Am"], ["Dm", "G7"], ["Em", "A7"], ["Dm", "G7"]]
    bars = [["C", "F"], ["Dm", "G7"]] + V * 4 + [["C", "F"], ["Dm", "Dm"], ["G7", "G7"], ["C"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else 4; K = KEY[vi if b >= 2 else 0]; half = BAR / 2; e = B4 / 2
        if b == 21:                                        # last floor: the chord rides up and rings
            [add(rhodes(m + K, 2.6), t0 + .09 * j, .16) for j, m in enumerate((48, 55, 60, 64, 67, 71, 74, 79))]; add(bass(36 + K, 1.2), t0, .4); add(kick(), t0, .35); continue
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; r += K; h0 = t0 + ci * half
            for x, m, g in ((0, r, .42), (1.5 * e, r + 12, .22), (2 * e, r + 7, .30), (3 * e, r + 12, .24)): add(bass(m, e * 1.1), h0 + x, g)
            for x, g in ((0, .085), (1.5 * e, .07), (3 * e, .06)): [add(rhodes(m + K, e * 2.4), h0 + x + .005 * j, g) for j, m in enumerate(cv)]
            add(kick(), h0, .34); add(kick(), h0 + 1.5 * e, .16); add(snap(), h0 + B4, .20); [add(hat(q % 2), h0 + q * e / 2, .035 + .03 * (q % 4 == 2)) for q in range(8)]
            if vi == 1: [add(flute(cv[j % 4] + 12 + K, e), h0 + x, .022) for j, x in enumerate((e, 2 * e, 3 * e))]
            if vi == 2: [add(organ(m + K, e * .7), h0 + x, .02) for x in (e, 3 * e) for m in cv]
            if vi >= 3 and b >= 14: [add(pad(m + K, half), h0, .022) for m in cv]
        if b in (1, 5, 9, 13, 17): [add(vibes(60 + KEY[min(4, vi + (b > 1))] + s, .5), t0 + BAR - B4 + j * B4 / 4, .10) for j, s in enumerate((0, 4, 7, 11))]   # run up into the next key
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 4
            fn = (vibes, flute, organ, horn, vibes)[v]; g = (.9, .7, .42, .40, .9)[v]; add(fn(N[m] + KEY[v] + (0 if v in (2, 3) else 0)), x, g * (.24 if with_lead else .07))
    for k, m in enumerate((67, 71, 72, 76, 79, 83, 84)): add(vibes(m + KEY[0], .7), k * B4 / 2 + .02, .11)
    SC = [72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89, 91, 93]
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "slide": t = T(.45); add(noise(.45, 300, 1600, 20) * np.sin(np.pi * t / .45) ** 2, st, .10)
        elif kind == "ding": add(bell(88 + 3 * (a > 0), 1.4), st, .15); add(bell(76, 1.2), st, .05)
        elif kind == "rise": f = 220 * 2 ** (a / 12); add(slide(.42, f, f * 2), st, .055); t = T(.42); add(noise(.42, 400, 1800, 24) * np.sin(np.pi * t / .42) ** 2, st, .05)
        elif kind == "tick": add(slide(.05, 700 + 60 * a, 1000 + 70 * a), st, .05)
        elif kind == "bell": add(bell(SC[min(a, 12)] + 12, .8), st, .07)
        elif kind == "croak": t = T(.22); add(np.sign(np.sin(2 * np.pi * (150 + 40 * a) * t)) * (.5 + .5 * np.sin(2 * np.pi * 34 * t)) * env(t, .22, .02, .06), st, .045)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "bubble": [add(slide(.08, 500 + 160 * j + 80 * a, 1100 + 240 * j), st + .09 * j, .07) for j in range(3)]
        elif kind == "boom": t = T(.5); add(np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 7), st, .5)
        elif kind == "buzz": t = T(.7); add(np.sign(np.sin(2 * np.pi * np.cumsum(190 + 25 * np.sin(2 * np.pi * 5 * t)) / SR)) * np.sin(np.pi * t / .7), st, .022)
        elif kind == "wind": t = T(.8); add(noise(.8, 400, 2400, 50 + a) * np.sin(np.pi * t / .8) ** 2, st, .10)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .04) for j in range(7)]
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .06) for j, m in enumerate((60, 64, 67, 72, 76))]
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
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(132 * (.6 + .4 * max(0, q))), 960); outlined(d, (540, 86), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 184), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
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

# ---------------------------------------------------------------- things to count (200 x 200 sprites)
MULTI = [(236, 84, 90), (255, 168, 50), (74, 176, 96), (70, 146, 240), (176, 116, 236)]
@functools.lru_cache(maxsize=200)
def item(kind, c=0, fr=0):
    l = Lay((0, 0, 200, 200)); X = 100; col = MULTI[c % 5]
    if kind == "frog":
        g, gd, gl = (104, 200, 92), (58, 150, 66), (206, 240, 170); l.ell(X, 172, 92, 20, (40, 140, 110)); l.ell(X, 168, 88, 17, (80, 190, 140))
        for s in (-1, 1): l.ell(X + s * 58, 150, 30, 24, gd); l.ell(X + s * 36, 52, 28, 28, gd); l.ell(X + s * 36, 52, 24, 24, g); l.ell(X + s * 36, 50, 16, 17, WHITE); l.ell(X + s * 34, 51, 9, 11, INK)
        l.ell(X, 112, 74, 58, gd); l.ell(X, 110, 70, 54, g); l.ell(X, 138, 44, 26, gl); [l.ell(X + s * 54, 104, 11, 8, PINK) for s in (-1, 1)]
        if fr: l.ell(X, 112, 24, 23, (150, 40, 70)); l.ell(X, 124, 15, 10, (255, 130, 150))
        else: l.arc(X, 92, 26, 20, 160, 6, INK)
    elif kind == "pie":
        l.poly([(20, 112), (180, 112), (154, 172), (46, 172)], (120, 130, 160)); l.poly([(30, 116), (170, 116), (146, 164), (54, 164)], (176, 188, 214)); l.ell(X, 106, 88, 40, (190, 116, 50)); l.ell(X, 100, 78, 33, (206, 60, 80)); [l.line([(X + x - 20, 74 + abs(x) * .16), (X + x + 20, 128 - abs(x) * .16)], 10, (244, 190, 110)) for x in (-44, -8, 28)]; [l.line([(X + x + 20, 74 + abs(x) * .16), (X + x - 20, 128 - abs(x) * .16)], 10, (250, 204, 130)) for x in (-28, 8, 44)]
        [l.ell(X + 84 * math.cos(a), 102 + 36 * math.sin(a), 13, 10, (240, 180, 96)) for a in (j * math.tau / 16 for j in range(16))]
    elif kind == "sock":
        def sk(w, cc): l.line([(82, 40), (82, 128), (134, 146)], w, cc); l.ell(82, 128, w / 2, w / 2, cc)
        sk(66, darker(col, 60)); sk(54, col); l.rr(50, 14, 114, 48, 10, darker(col, 60)); l.rr(55, 19, 109, 43, 8, WHITE); l.ell(140, 147, 24, 26, lighter(col, 70)); [l.rr(56, y, 108, y + 11, 3, lighter(col, 80)) for y in (62, 86)]; [l.ell(x, 122, 5, 7, INK) for x in (76, 98)]; l.arc(87, 126, 10, 20, 160, 4, INK)
    elif kind == "snail":
        b = (250, 206, 140); l.line([(28, 160), (150, 160), (168, 118)], 30, darker(b, 60)); l.line([(28, 160), (150, 160), (168, 118)], 22, b); [(l.line([(164 + s, 112), (164 + s * 2.2, 74)], 6, darker(b, 40)), l.ell(164 + s * 2.2, 72, 9, 9, INK)) for s in (-7, 9)]; l.ell(88, 104, 62, 60, darker(col, 60)); l.ell(88, 104, 55, 53, col); l.line([(88 + (6 + a * 5.6) * math.cos(a), 104 + (6 + a * 5.4) * math.sin(a)) for a in (j * .3 for j in range(27))], 9, lighter(col, 80)); l.arc(166, 124, 9, 10, 150, 4, INK)
    elif kind == "fish":
        o = darker(col, 60); l.poly([(56, 100), (8, 52), (18, 100), (8, 148)], o); l.poly([(56, 100), (17, 64), (26, 100), (17, 136)], lighter(col, 40)); l.poly([(80, 62), (112, 26), (138, 66)], o); l.ell(112, 100, 74, 50, o); l.ell(112, 100, 67, 43, col); l.line([(96, 64), (84, 100), (96, 136)], 12, WHITE); l.ell(146, 90, 15, 16, WHITE); l.ell(149, 91, 8, 10, INK); l.arc(158, 106, 12, 60, 170, 5, INK); l.ell(134, 116, 9, 6, PINK)
    elif kind == "drum":
        s = 8 if fr else 0; l.line([(18, 18 + s * 3), (76, 66)], 10, (170, 110, 60)); l.line([(182, 42 - s * 3), (124, 66)], 10, (170, 110, 60)); l.rr(28, 72, 172, 164, 8, darker(col, 60)); l.rr(35, 72, 165, 160, 6, col); l.ell(X, 164, 72, 18, darker(col, 60)); l.ell(X, 160, 65, 14, col)
        l.line([(36, 90), (64, 156), (92, 94), (120, 158), (146, 94), (164, 150)], 7, WHITE); l.ell(X, 76, 74, 24, GOLD); l.ell(X, 72 + s * .4, 64, 17, (255, 250, 236))
    elif kind == "ball":
        l.ell(X, X, 82, 82, darker(col, 60)); l.ell(X, X, 75, 75, col); l.poly(star_pts(X, X + 2, 50, .5), WHITE); l.ell(68, 58, 16, 10, lighter(col, 110))
    elif kind == "bee":
        for s in (-1, 1): l.ell(X + s * 30 - 6, 50 + 10 * fr, 26, 38 - 14 * fr, (150, 180, 220)); l.ell(X + s * 30 - 6, 50 + 10 * fr, 21, 33 - 14 * fr, (226, 242, 255))
        l.poly([(26, 108), (4, 116), (28, 124)], INK); l.ell(X, 114, 76, 54, INK); l.ell(X, 114, 69, 47, YEL); [l.line([(x, 114 - h), (x - 5, 114), (x, 114 + h)], 15, INK) for x, h in ((58, 24), (88, 38))]; l.ell(136, 104, 9, 11, INK); l.ell(133, 100, 3, 4, WHITE); l.ell(156, 106, 6, 9, INK); l.arc(144, 118, 11, 20, 160, 5, INK); l.ell(122, 124, 9, 6, (255, 150, 120))
    elif kind == "star":
        l.poly(star_pts(X, 106, 98, .55), (226, 140, 20)); l.poly(star_pts(X, 106, 84, .55), YEL); [l.ell(X + s * 20, 98, 7, 10, INK) for s in (-1, 1)]; l.arc(X, 108, 14, 15, 165, 5, INK); [l.ell(X + s * 36, 114, 8, 6, (255, 160, 90)) for s in (-1, 1)]
    elif kind == "plane":
        l.poly([(6, 60), (194, 92), (70, 110)], darker(col, 70)); l.poly([(12, 64), (186, 92), (72, 104)], WHITE); l.poly([(70, 108), (194, 92), (84, 156)], darker(col, 60)); l.poly([(76, 110), (184, 95), (88, 146)], col); l.poly([(70, 108), (84, 156), (100, 124)], darker(col, 30))
    return l.im.resize((200, 200), Image.LANCZOS)
def thing(img, kind, c, fr, x, y, size, ang=0, flip=False):
    if size < 8: return
    size = int(round(size / 2) * 2); k = ("it", kind, c, fr, size, flip)
    if k not in _SC:
        if len(_SC) > 900: _SC.clear()
        s = item(kind, c, fr).resize((size, size), Image.LANCZOS); _SC[k] = ImageOps.mirror(s) if flip else s
    put(img, _SC[k], x, y, ang)
def tag(img, x, y, s, r, col, q=1):
    if q > .05: r *= q; d = ImageDraw.Draw(img); d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE); d.ellipse([x - r, y - r, x + r, y + r], fill=col); outlined(d, (x, y + 1), s, font(max(8, int(r * 1.12)), True), WHITE, stroke=DEEP, sw=4, anchor="mm")

# ---------------------------------------------------------------- the tower: one room per number, PITCH px apart
PITCH, TOP = 880, 355                                      # the current room fills y = 395 .. 1235 on screen
ROOMC = {0: (255, 226, 178), 11: (176, 230, 222), 12: (255, 214, 176), 13: (222, 206, 250), 14: (206, 238, 176), 15: (74, 150, 226), 16: (250, 170, 170), 17: (255, 232, 140), 18: (255, 206, 100), 19: (52, 48, 116)}
LOWC = {0: (206, 140, 90), 11: (56, 164, 160), 12: (236, 146, 90), 13: (156, 128, 226), 14: (104, 184, 90), 15: (56, 112, 204), 16: (230, 106, 118), 17: (246, 184, 60), 18: (236, 154, 44), 19: (74, 64, 160)}
KIND = {11: "frog", 12: "pie", 13: "sock", 14: "snail", 15: "fish", 16: "drum", 17: "ball", 18: "bee", 19: "star"}
@functools.lru_cache(maxsize=16)
def room(n):
    c = ROOMC[n]; l = Lay((0, 0, W, PITCH)); l.rr(0, 0, W, PITCH, 0, c); a, b = lighter(c, 16), darker(c, 20); rng = random.Random(n)
    if n == 0:                                             # lobby
        [l.rr(x, 0, x + 60, 700, 0, a) for x in range(360, W, 120)]; l.rr(0, 700, W, 840, 0, (206, 140, 90)); l.rr(480, 90, 980, 330, 26, (170, 104, 64)); l.rr(496, 106, 964, 314, 18, (255, 250, 236)); [(l.rr(x - 44, 690, x + 44, 780, 12, (210, 100, 80)), [leaf(l, x, 700, -90 + g, 170, .3) for g in (-50, -22, 0, 22, 50)]) for x in (990,)]
    elif n == 11: [(l.line([(x, 840), (x + 8, 840 - h)], 9, (110, 180, 120)), l.ell(x + 8, 840 - h, 13, 36, (160, 110, 76))) for x, h in ((rng.uniform(370, 1070), rng.uniform(120, 260)) for _ in range(14))]; [l.arc(rng.uniform(380, 1060), rng.uniform(60, 640), 26, 200, 340, 7, a) for _ in range(26)]; l.rr(350, 790, W, 840, 0, (90, 180, 210))
    elif n == 12: [l.poly([(x, y), (x + 36, y + 36), (x, y + 72), (x - 36, y + 36)], a if (x // 72 + y // 72) % 2 else b) for y in range(0, 720, 72) for x in range(370, W + 60, 72)]; l.rr(350, 730, W, 840, 0, (190, 120, 76)); [l.rr(x, 750, x + 150, 830, 10, (214, 146, 96)) for x in range(370, W, 172)]
    elif n == 13: [l.rr(x + 4, y + 4, x + 86, y + 86, 8, a) for y in range(0, 840, 90) for x in range(360, W, 90)]; [(l.rr(x, 660, x + 170, 840, 18, (150, 160, 200)), l.rr(x + 6, 666, x + 164, 840, 14, WHITE), l.ell(x + 85, 765, 56, 56, (120, 130, 180)), l.ell(x + 85, 765, 44, 44, (140, 210, 246)), l.ell(x + 30, 690, 9, 9, PINK)) for x in (400, 860)]
    elif n == 14: [leaf(l, rng.uniform(380, 1040), rng.uniform(20, 700), rng.uniform(0, 360), 80, .4, a, c) for _ in range(30)]; l.rr(350, 770, W, 840, 0, (110, 180, 90)); [flower(l, x, 780, 26, cc) for x, cc in zip(range(390, 1080, 86), (PINK, WHITE, LAV) * 4)]
    elif n == 15: [l.line([(x, y + 12 * math.sin(x / 34 + y)) for x in range(350, W + 20, 16)], 8, a) for y in range(50, 760, 120)]; l.rr(350, 780, W, 840, 0, (240, 214, 150)); [l.line([(x + 16 * math.sin(k / 2 + x), 800 - 22 * k) for k in range(9)], 18, (60, 190, 130)) for x in (380, 1050)]
    elif n == 16: [l.rr(x, 0, x + 46, 800, 0, b) for x in range(350, W, 92)]; l.rr(350, 780, W, 840, 0, (170, 90, 70)); [note_l(l, rng.uniform(390, 1040), rng.uniform(40, 700), WHITE) for _ in range(9)]
    elif n == 17: [l.ell(x, y, 34, 34, a) for y in range(50, 760, 110) for x in range(400 + (y // 110 % 2) * 60, W, 120)]; l.rr(350, 760, W, 840, 0, (226, 160, 90)); l.line([(350, 800), (W, 800)], 8, WHITE)
    elif n == 18:
        for r_ in range(9):
            for q in range(8): x, y = 380 + q * 104 + (r_ % 2) * 52, 40 + r_ * 90; l.poly([(x + 54 * math.cos(math.radians(60 * k + 30)), y + 54 * math.sin(math.radians(60 * k + 30))) for k in range(6)], a if (q + r_) % 3 else lighter(c, 34))
        l.rr(350, 790, W, 840, 0, (214, 140, 50)); l.ell(960, 790, 66, 110, (150, 90, 40)); l.rr(894, 790, 1026, 840, 0, (150, 90, 40)); l.ell(960, 800, 48, 86, (90, 50, 40)); l.rr(912, 800, 1008, 840, 0, (90, 50, 40))
    elif n == 19: [l.ell(rng.uniform(360, W), rng.uniform(0, 800), 4, 4, (200, 210, 255)) for _ in range(70)]; l.ell(1010, 790, 90, 90, (240, 140, 120)); l.line([(890, 830), (1010, 790), (1130, 750)], 16, (255, 214, 150)); l.rr(350, 806, W, 840, 0, (110, 100, 190))
    l.rr(0, 0, 350, PITCH, 0, (70, 78, 120)); l.rr(26, 0, 344, PITCH, 0, (96, 106, 154)); [l.line([(x, 0), (x, PITCH)], 9, (60, 66, 104)) for x in (52, 318)]; [l.rr(70, y, 300, y + 12, 0, (84, 94, 140)) for y in range(40, PITCH, 220)]      # lift shaft
    l.rr(350, 0, 366, PITCH, 0, WHITE); l.rr(0, 840, W, PITCH, 0, (250, 250, 255)); l.rr(0, 866, W, PITCH, 0, (190, 198, 222)); return l.im.resize((W, PITCH), Image.LANCZOS).convert("RGBA")
def note_l(l, x, y, c): l.ell(x, y, 14, 10, c); l.line([(x + 11, y), (x + 11, y - 46), (x + 32, y - 34)], 6, c)
def cells(n):
    k = n - 10; ys = (140, 278, 478) if k <= 5 else (128, 256, 440, 568); out = []
    for j in range(n):
        r_, q = divmod(j, 5); m = min(5, n - 5 * r_) if j >= 10 and n != 19 else 5; out.append((715 + 132 * (q - (m - 1) / 2), ys[r_]))
    return out, ys
def fill_room(img, n, t, y0):
    """everything that is counted in room n (y0 = screen y of the room's top edge)."""
    kind = KIND[n]; P, ys = cells(n); w = lambda i: wi(*NUM_AT[n], i); k = n - 10; size = 132; l = Lay((350, int(y0), W, int(y0) + 840)); dark = n in (15, 19)
    q2 = eb(t, item_t(n, 10) - .12, .25); xe = 715
    if n == 15: l.ell(xe, y0 + 246, 340, 192, (40, 96, 180)); l.ell(xe, y0 + 246, 328, 180, (150, 216, 250)); q2 > .1 and (l.rr(xe - 340 * q2, y0 + 452, xe + 340 * q2, y0 + 586, 66, (40, 96, 180)), l.rr(xe - 328 * q2, y0 + 462, xe + 328 * q2, y0 + 576, 56, (255, 236, 150)))
    else:
        l.rr(380, y0 + ys[0] - 76, 1050, y0 + ys[1] + 74, 36, (255, 255, 255, 120 if not dark else 60)); hw = (66 * min(5, k) + 16) * min(1.06, q2); q2 > .1 and l.rr(xe - hw, y0 + ys[2] - 74, xe + hw, y0 + ys[-1] + 74, 36, (255, 236, 110, 200 if not dark else 110))
        if kind == "sock": [l.line([(x, y0 + y - 58 + 10 * math.sin(math.pi * (x - 372) / 690)) for x in range(372, 1064, 30)], 6, (120, 100, 150)) for y in ys]
        if kind in ("pie", "snail", "drum"): [l.rr(386 if r_ < 2 else xe - hw + 6, y0 + y + (54 if kind != "drum" else 50), 1044 if r_ < 2 else xe + hw - 6, y0 + y + 68, 7, (170, 110, 70)) for r_, y in enumerate(ys) if r_ < 2 or q2 > .5]
    l.flush(img); beat = beat_info(t)[0]; bp = beat - math.floor(beat)
    for j, (x, y) in enumerate(P):
        z = size * eb(t, item_t(n, j), .28) * (1.10 if j >= 10 and k <= 5 else 1); y += y0; a, fr, fl, c = 0, 0, False, j
        if z < 8: continue
        if kind == "frog": fr = int(t > w(4) - .05 and int(t * 5 + j) % 3 > 0); y -= 12 * abs(math.sin(math.pi * beat + j)) * (t > w(2)); c = 0
        elif kind == "pie": c = 0; a = 3 * math.sin(t * 5 + j)
        elif kind == "sock": a = (16 if t > w(3) else 5) * math.sin(t * (9 if t > w(3) else 4) + j)
        elif kind == "snail": x += 7 * math.sin(t * 2.4 + j % 5 * .5); y += 4
        elif kind == "fish":
            if j < 10: th_ = j * math.tau / 10 + t * .9; x, y = xe + 262 * math.cos(th_), y0 + 246 + 124 * math.sin(th_); fl = math.sin(th_) > 0; z *= .84; a = 0
            else: x += 9 * math.sin(t * 3 + j); y = y0 + 519 + 7 * math.sin(t * 4 + j); z *= .8
        elif kind == "drum": hit = pulse(t, [w(3), w(4)], .3); fr = int(int(t * 6 + j) % 2 == 0); z *= 1 + .16 * hit; y -= 14 * hit
        elif kind == "ball": h = 30 if t > w(2) - .1 else 8; y -= h * abs(math.sin(math.pi * beat + j * math.pi / 2)) - 8; a = 30 * math.sin(t * 3 + j); z *= .92
        elif kind == "bee": fr = int(t * 15 + j) % 2; g = 12 if t > w(2) else 6; x += g * math.sin(t * 5 + j * 1.3); y += g * math.sin(t * 7 + j); c = 0
        elif kind == "star": a = 8 * math.sin(t * 4 + j); c = 0; z *= 1 + .06 * math.sin(t * 6 + j * 2)
        thing(img, kind, c % 5, fr, x, y, z, a, fl)
        if j >= 10: tag(img, x + 46, y - 52, str(j + 1), 29, (235, 70, 110), eb(t, item_t(n, j) + .05, .25))
    tag(img, 402, y0 + ys[0] - 40 if n != 15 else y0 + 96, "10", 36, BLUE, eb(t, item_t(n, 9) + .08, .3))
    if n == 12: puffs(img, t, [(math.floor(t / .35) * .35 - .35 * j + .01, 450 + 132 * ((math.floor(t / .35) - j) * 3 % 5), y0 + (100, 240)[(int(t / .35) - j) % 2]) for j in range(4)], .55, 1.3, (10, -110))
    if n == 11 and t > w(4): [notes_up(img, t, w(4), x, y0 + 640, 1.4, 5, 3) for x in (480, 950)]
    if n == 19 and t > w(4) - .1:                          # one more: an empty place for number 20
        x, y = P[18][0] + 132 + 0, P[18][1] + y0; r = 56 * (1 + .1 * math.sin(t * 9)); d = ImageDraw.Draw(img); [d.arc([x - r, y - r, x + r, y + r], g, g + 22, fill=YEL, width=8) for g in range(int(t * 60) % 40, 320 + int(t * 60) % 40, 40)]; outlined(d, (x, y), "?", font(76, True), YEL, stroke=DEEP, sw=6, anchor="mm")
    pals = {11: "c", 12: "b", 13: "c", 14: "b", 15: "c", 16: "b", 17: "c", 18: "b", 19: "c"}[n]; hp = hop_arc(t, [w(2), w(4)], .4, 34); g = int(y0 + 838)
    if 380 < g < 1500: (chk(img, t, 700, g, .92, wing=t > w(2), hop=hp) if pals == "c" else bun(img, t, 700, g, .56, arms="up" if t > w(2) else "down", hop=hp))

def cabin(img, t, disp, back=True, x=185, top=690):
    """the glass lift, back part (behind Pip) or front part."""
    k = ("cab", back)
    if k not in _SC:
        l = Lay((0, 0, 330, 560))
        if back: l.line([(165, 0), (165, 40)], 14, (60, 66, 104)); l.rr(14, 24, 316, 556, 30, (214, 90, 100)); l.rr(30, 92, 300, 536, 18, (236, 246, 255)); [l.line([(x0, 96), (x0 - 46, 532)], 16, WHITE) for x0 in (130, 260)]; l.rr(30, 380, 300, 392, 5, (250, 200, 90)); l.rr(84, 36, 246, 84, 14, (40, 34, 66))
        else: l.rr(14, 528, 316, 556, 14, (214, 90, 100)); l.rr(20, 532, 310, 542, 5, (255, 150, 150)); l.rr(14, 90, 34, 540, 4, (214, 90, 100)); l.rr(296, 90, 316, 540, 4, (214, 90, 100))
        _SC[k] = l.im.resize((330, 560), Image.LANCZOS)
    comp(img, _SC[k], x - 165, top)
    if back: d = ImageDraw.Draw(img); d.text((x - 24, top + 61), disp, font=font(42, True), fill=(255, 214, 90), anchor="mm"); u = 6 * math.sin(t * 8); d.polygon([(x + 34, top + 72 + u * .4), (x + 66, top + 72 + u * .4), (x + 50, top + 46 + u * .4)], fill=(120, 240, 130))
def rider(img, t, n, th, role):
    """Pip in the lift with Chick on the floor of the room; Pip hops on the big words."""
    L = line_of(th, role); w = L["wt"]; hop = hop_arc(t, [w[0], w[2], w[-1]], .36, 26); mv = lt(th, role) - .12 <= t < lt(th, role) + .4; j = 5 * math.sin(t * 50) if mv else 0
    cabin(img, t, str(n) if n else "G", True, top=690 + j); pip(img, t, 185, int(1214 + j), .72, flip=120 if mv or t > w[-2] else None, lift=hop, bob_amp=8, no_shadow=True, joy=t > w[-1]); cabin(img, t, "", False, top=690 + j)

LIT = [(255, 196, 60), (120, 226, 110)]
def hud(img, t, s, sub, col, q, panel=True):
    d = ImageDraw.Draw(img)
    if panel: d.rounded_rectangle([-40, -60, W + 40, 398], 46, fill=(150, 162, 200)); d.rounded_rectangle([-40, -60, W + 40, 386], 42, fill=(206, 216, 240))
    else: d.rounded_rectangle([20, 244, W - 20, 376], 60, fill=(150, 162, 200)); d.rounded_rectangle([26, 250, W - 26, 370], 56, fill=(222, 230, 248))
    for j in range(10):                                    # lift buttons 11 .. 20
        n = 11 + j; x = 90 + 100 * j; age = t - num_t(n); on = age >= 0; r = 42 + (12 * math.sin(math.pi * age / .5) if 0 <= age < .5 else 0); cur = on and (n == 20 or t < num_t(n + 1)) and t < 18 * BAR
        d.ellipse([x - r - 5, 310 - r - 5, x + r + 5, 310 + r + 5], fill=WHITE if on else (150, 160, 190)); d.ellipse([x - r, 310 - r, x + r, 310 + r], fill=(LIT[0] if cur else LIT[1]) if on else (184, 194, 220))
        if on: outlined(d, (x, 311), str(n), font(48, True), WHITE, stroke=DEEP, sw=5, anchor="mm")
        else: d.text((x, 311), str(n), font=font(44, True), fill=(120, 130, 164), anchor="mm")
    headline(img, s, sub, col, q)

WORD = {11: "ELEVEN", 12: "TWELVE", 13: "THIRTEEN", 14: "FOURTEEN", 15: "FIFTEEN", 16: "SIXTEEN", 17: "SEVENTEEN", 18: "EIGHTEEN", 19: "NINETEEN", 20: "TWENTY"}
HC = [YEL, PINK, AQUA, ORANGE, LEAF, LAV]
ORDER = [0] + list(range(11, 20))
def tower(t, n, prev, th, role):
    """room n on screen; for the first .45 s the camera rides up from room prev."""
    T0 = lt(th, role) - .02; q = _sm((t - T0) / .5) if prev is not None else 1; img = Image.new("RGBA", (W, H), ROOMC[n] + (255,)); off = (1 - q) * PITCH
    below = ORDER[max(0, ORDER.index(n) - 1)]
    for m, y0 in ((n, TOP - off), (below if n else None, TOP + PITCH - off), (ORDER[max(0, ORDER.index(below) - 1)] if below else None, TOP + 2 * PITCH - off)):
        if m is None or y0 > H: continue
        comp(img, room(m), 0, y0)
    if n == 0 or (below == 0 and off > 0): lobby(img, t, TOP - off + (0 if n == 0 else PITCH))
    if n: fill_room(img, n, t, TOP - off)
    if below and off > 40: fill_room(img, below, min(t, T0 + .01), TOP + PITCH - off)
    ov = Image.new("RGBA", (W, H - 1275), LOWC[n] + (int(226 * (q if n else 1)),)); img.alpha_composite(ov, (0, 1275))
    return img
def lobby(img, t, y0):
    th = A_; w = lambda i: wi(th, 0, i); d = ImageDraw.Draw(img); outlined(d, (730, int(y0 + 168)), "PIP TOWER", font(80, True), YEL, stroke=DEEP, sw=8, anchor="mm"); d.text((730, int(y0 + 258)), "Floors 11 to 20", font=font(48, True), fill=(150, 90, 60), anchor="mm")
def lift_in(t):                                            # V1: walk into the lift
    th = A_; w = lambda i: wi(th, 0, i); img = tower(t, 0, None, th, 0); q = _sm((t - w(0)) / max(.3, w(4) - w(0))); x = 640 - 455 * q; cabin(img, t, "G", True); pip(img, t, x, 1228 - 14 * (q > .7), 1.0 - .28 * q, flip=60 if q < 1 else 120, lift=22 * abs(math.sin(q * math.pi * 4)) + hop_arc(t, [w(6)], .4, 30), bob_amp=6, no_shadow=q > .5, joy=t > w(6)); cabin(img, t, "", False)
    hp = hop_arc(t, [w(2), w(6)], .4, 44); bun(img, t, 700, 1228, 1.0, arms="up" if t > w(6) else "down", hop=hp); chk(img, t, 880, 1228, 1.1, wing=t > w(6), hop=hp); burst2(img, t, w(6), "DING!", 700, 775, YEL, 1.0, 120, DEEP); hud(img, t, "ALL ABOARD THE LIFT!", "Which numbers come after 10?", YEL, eb(t, lt(th, 0))); return img
def num_scene(t, n, prev):
    th, role = NUM_AT[n]; k = n - 10; img = tower(t, n, prev, th, role); rider(img, t, n, th, role); w = lambda i: wi(th, role, i)
    if n == 16: [burst2(img, t, w(3 + j), "BOOM!", 190, (620, 540)[j], (YEL, PINK)[j], .7, 88, DEEP) for j in (0, 1)]
    if n == 18: burst2(img, t, w(2), "BZZZZ!", 190, 610, YEL, .9, 82, DEEP)
    hud(img, t, WORD[n] + "!", f"10 and {k} more", HC[n % 6], eb(t, num_t(n) - .05)); return img

def buttons(t):                                            # V2: the big button panel
    th = B_; w = lambda i: wi(th, 0, i); img = vgrad((120, 206, 200), (70, 150, 176)).convert("RGBA"); l = Lay(); [l.poly([(x, 398), (x + 60, 398), (x - 240, 1240), (x - 300, 1240)], (150, 224, 216)) for x in range(80, 1500, 170)]; l.rr(0, 1235, W, H, 0, (54, 110, 150)); l.rr(0, 1235, W, 1256, 0, (220, 240, 250)); l.rr(500, 424, 1046, 1216, 50, (120, 132, 176)); l.rr(510, 432, 1036, 1204, 42, (232, 238, 250)); [l.ell(x, y, 9, 9, (160, 170, 200)) for x in (536, 1010) for y in (458, 1178)]; l.flush(img)
    for j in range(10):
        n = 11 + j; x = 652 + 244 * (j % 2); y = 1118 - 148 * (j // 2); gl = t > w(4) and t < w(5) + 9; q = pulse(t, [w(4) + .09 * j, w(5) + .05 * j], .4); on = n < 14 or t > w(4) + .09 * j; press = n == 14 and w(2) <= t < w(3); r = 60 * (1 + .14 * q) - 8 * press
        if on or q: glows(img, [(x, y, 120, (255, 220, 90), 90 + 110 * q)])
        d = ImageDraw.Draw(img); d.ellipse([x - r - 9, y - r - 5, x + r + 9, y + r + 13], fill=(120, 132, 176)); d.ellipse([x - r, y - r, x + r, y + r], fill=blend(LIT[1] if n < 14 else MULTI[j % 5], WHITE, .15) if on else (190, 200, 224)); outlined(d, (x, y), str(n), font(int(70 * r / 60), True), WHITE, stroke=DEEP, sw=6, anchor="mm")
    hp = hop_arc(t, [w(0), w(2), w(5)], .4, 60); pip(img, t, 250, 1232, 1.15, flip=120 if t > w(0) else 40, lift=hp, joy=t > w(5), lean=-6 if w(2) <= t < w(3) else 0); chk(img, t, 440, 1232, .95, wing=t > w(4), hop=hp); hud(img, t, "UP WE GO!", "What comes after 13?", AQUA, eb(t, lt(th, 0))); return img

@functools.lru_cache(None)
def sky(k):
    c = [((104, 92, 190), (255, 176, 150)), ((90, 180, 250), (255, 240, 214)), ((120, 206, 255), (230, 248, 255))][k]; return vgrad(*c).convert("RGBA")
def puffy(d, x, y, s, c=WHITE): cloud(d, x, y, s, c)
def outside(t):                                            # V3: the glass lift on the outside of the tower at sunset
    th = C_; w = lambda i: wi(th, 0, i); img = sky(0).copy(); d = ImageDraw.Draw(img); u = t - lt(th, 0); sc = 300 * _sm(u / 3.4) * 3; stars_field(d, 40, (0, 400, W, 900), 4)
    glows(img, [(150, 1000, 420, (255, 230, 150), 150)]); d = ImageDraw.Draw(img); [puffy(d, x, (y + sc * f) % 1700 + 250, s, cc) for x, y, s, f, cc in ((110, 200, 1.4, .5, (255, 214, 214)), (330, 900, 1.0, .35, (240, 190, 214)), (60, 1300, 1.2, .5, (255, 224, 220)))]
    l = Lay((0, 380, W, H)); l.rr(430, 380, W, H, 0, (236, 130, 120)); l.rr(430, 380, 456, H, 0, (255, 190, 170)); [l.line([(x, 380), (x, H)], 10, (110, 100, 160)) for x in (110, 370)]
    F = range(12, 24)
    for n in F:
        y = 1180 - (n - 15) * 300 + sc
        if not 200 < y < H + 300: continue
        l.rr(430, y + 118, W, y + 140, 0, (255, 206, 180))
        for q in (0, 1): x = 500 + 290 * q; l.rr(x, y - 100, x + 240, y + 84, 24, (170, 76, 90)); l.rr(x + 12, y - 88, x + 228, y + 72, 16, (255, 236, 150) if (n + q) % 2 else (150, 220, 250))
    l.flush(img)
    for n in F:
        y = 1180 - (n - 15) * 300 + sc
        if n in KIND and 330 < y < H + 60: thing(img, KIND[n], n % 5, 0, 910, y - 8, 140, 6 * math.sin(t * 4 + n)); outlined(ImageDraw.Draw(img), (620, y - 8), str(n), font(110, True), YEL, stroke=DEEP, sw=8, anchor="mm")
        elif n == 20 and 330 < y < H + 60: outlined(ImageDraw.Draw(img), (620, y - 8), "20", font(110, True), YEL, stroke=DEEP, sw=8, anchor="mm"); outlined(ImageDraw.Draw(img), (910, y - 8), "?", font(120, True), PINK, stroke=DEEP, sw=8, anchor="mm")
    hp = hop_arc(t, [w(1), w(5)], .4, 30); cabin(img, t, "UP", True, 240, 700 + 5 * math.sin(t * 9)); pip(img, t, 240, 1222, .76, flip=wave_flip(t), lift=hp, bob_amp=6, no_shadow=True, joy=t > w(5)); cabin(img, t, "", False, 240, 700 + 5 * math.sin(t * 9))
    ov = Image.new("RGBA", (W, H - 1275), (96, 70, 140, 150)); img.alpha_composite(ov, (0, 1275)); hud(img, t, "HIGHER, HIGHER!", "The next one is 17", ORANGE, eb(t, lt(th, 0))); return img

def roof_base(img, t, y=0):
    d = ImageDraw.Draw(img); [puffy(d, (x + t * v) % 1500 - 200, yy + y, s) for x, yy, s, v in ((100, 620, 1.1, 14), (700, 540, .9, 20), (1100, 900, 1.3, 10), (500, 980, 1.0, 17))]
    l = Lay((0, 1080, W, H)); l.rr(-20, 1235 + y, W + 20, H + 40, 0, (236, 130, 120)); l.rr(-20, 1222 + y, W + 20, 1262 + y, 8, (255, 214, 190)); [l.rr(x, 1530 + y, x + 200, 1760 + y, 24, (170, 76, 90)) or l.rr(x + 12, 1542 + y, x + 188, 1748 + y, 16, (255, 236, 150)) for x in (80, 440, 800)]; l.flush(img)
def arrive(t):                                             # V4: number 20 is the roof
    th = D_; w = lambda i: wi(th, 0, i); q = _sm((t - lt(th, 0) + .02) / .5); off = (1 - q) * PITCH; img = sky(1).copy(); roof_base(img, t, -int(off) if off > 1 else 0) if off < 1 else None
    if off >= 1: comp(img, room(19), 0, TOP + PITCH - off); d = ImageDraw.Draw(img); d.rectangle([0, 1222 - off, W, 1262 - off], fill=(255, 214, 190))
    hp = hop_arc(t, [w(0), w(1), w(4)], .4, 50); y = int(-0)
    n = 0
    l = Lay((350, 420, W, 860)); [l.rr(402 + 0, 432 + 210 * k, 1038, 622 + 210 * k, 30, (255, 255, 255, 170) if k == 0 else (255, 236, 110, 220)) for k in (0, 1) if t >= w(k) - .05]; l.flush(img)
    for j in range(20):
        k = j // 10; z = eb(t, w(k) + (j % 10) * .045, .25); r_, c_ = divmod(j % 10, 5); thing(img, "star", 0, 0, 492 + 118 * c_, 484 + 90 * r_ + 210 * k, 88 * z, 8 * math.sin(t * 4 + j))
    for k in (0, 1): tag(img, 420, 446 + 210 * k, "10", 40, (BLUE, (235, 70, 110))[k], eb(t, w(k) + .4, .3))
    rider(img, t, 20, th, 0); bun(img, t, 590, 1228, .92, arms="up", hop=hp); chk(img, t, 820, 1228, 1.25, wing=True, hop=hp); confetti(img, t, w(1), 2.0, 36, 5, 440); hud(img, t, "TWENTY!", "10 and 10 more", YEL, eb(t, w(0) - .05)); return img
@functools.lru_cache(None)
def wide():
    im = sky(1).copy(); l = Lay(); l.ell(860, 620, 90, 90, (255, 244, 180)); l.rr(0, 860, W, 1300, 0, (90, 180, 226)); [l.line([(x, y), (x + 60, y)], 6, (170, 224, 246)) for x, y in ((60, 900), (300, 930), (820, 890), (960, 940), (700, 950))]; l.poly([(780, 880), (850, 880), (838, 900), (794, 900)], (200, 90, 80)); l.poly([(815, 820), (815, 874), (856, 874)], WHITE)
    for y, f, p, c in ((980, 170, 0, (150, 214, 130)), (1050, 220, 2, (120, 194, 110)), (1130, 150, 4, (96, 176, 96))): l.poly([(0, H)] + [(x, y + 34 * math.sin(x / f + p)) for x in range(0, W + 41, 30)] + [(W, H)], c)
    for x, y, c in ((120, 1090, RED), (210, 1120, YEL), (800, 1100, PIPC), (900, 1070, PINK), (990, 1120, ORANGE)): l.rr(x - 30, y - 40, x + 30, y, 0, WHITE); l.poly([(x - 38, y - 38), (x, y - 76), (x + 38, y - 38)], c); l.rr(x - 9, y - 26, x + 9, y, 0, (130, 90, 80))
    [l.ell(x, y, 26, 34, (60, 150, 80)) for x, y in ((60, 1160), (290, 1190), (730, 1180), (1030, 1190), (840, 1190), (170, 1200))]
    l.poly([(-40, H), (300, 1230), (420, 1230), (260, H)], (240, 220, 170)); l.rr(425, 740, 655, 1240, 10, (170, 76, 90)); l.rr(432, 746, 648, 1236, 6, (236, 130, 120)); [l.rr(x, 772 + 78 * r_, x + 72, 822 + 78 * r_, 8, (255, 236, 150) if (r_ + q) % 2 else (150, 220, 250)) for r_ in range(5) for q, x in enumerate((452, 556))]; l.rr(412, 724, 668, 750, 6, (255, 214, 190)); l.rr(508, 1170, 572, 1236, 8, (120, 60, 70)); l.flush(im); return im
def far(t):                                                # zoom out: how high we are
    th = D_; w = lambda i: wi(th, 1, i); img = wide().copy(); hp = hop_arc(t, [w(2), w(5), w(6)], .4, 24); d = ImageDraw.Draw(img); [puffy(d, (x + t * v) % 1400 - 160, y, s) for x, y, s, v in ((60, 560, .9, 26), (820, 760, .7, 34), (1200, 500, 1.0, 20))]
    pip(img, t, 540, 726, .50, flip=20 if t < w(5) else 120, lift=hp, bob_amp=5, joy=t > w(5)); bun(img, t, 450, 726, .36, arms="up", hop=hp); chk(img, t, 628, 726, .44, wing=True, hop=hp)
    z = 1.7 - .7 * _sm((t - lt(th, 1)) / max(.5, w(6) - lt(th, 1)))
    if z > 1.004: cw, ch = W / z, H / z; x0 = 540 - cw / 2; y0 = 640 - (640 / z) - 0; img = img.resize((W, H), Image.BICUBIC, (x0, y0, x0 + cw, y0 + ch))
    hud(img, t, "SO, SO HIGH!", "We can see the sea!", PINK, eb(t, lt(th, 1)), False); return img
def planes(t, r):                                          # V4: 20 paper planes, then count the second ten
    th = D_; w = lambda i: wi(th, r, i); img = sky(2).copy(); roof_base(img, t); up = max(0, t - wi(th, 3, 5)) if r == 3 else 0
    if r == 3 and t < w(5) + .2: l = Lay((60, 400, W, 960)); l.rr(100, 424, 1040, 664, 40, (255, 255, 255, 110)); l.rr(100, 684, 1040, 926, 40, (255, 236, 110, 150)); l.flush(img)
    for j in range(20):
        r_, c_ = divmod(j, 5); x1 = 200 + 185 * c_; y1 = (486, 602, 746, 864)[r_]; q = 1 if r == 3 else _sm((t - lt(th, 2) - .06 * (4 - c_) - (.25 if j >= 10 else 0)) / 1.1); x = x1 - 1250 * (1 - q); y = y1 + 120 * math.sin(math.pi * q) * (1 if j % 2 else -1) + 8 * math.sin(t * 4 + j)
        if up: k = max(0, up - .02 * j); x += 500 * k * k * 1.6; y -= 1500 * k * k
        thing(img, "plane", j, 0, x, y, 150 + (24 * pulse(t, [plane_t(j)], .3) if r == 3 and j >= 10 else 0), 5 * math.sin(t * 3 + j) + 12 * (up > 0))
        if r == 3 and j >= 10: tag(img, x - 6, y - 38, str(j + 1), 30, (235, 70, 110), eb(t, plane_t(j) - .03, .2))
    if r == 3 and t < w(5) + .2: tag(img, 112, 440, "10", 42, BLUE, 1)
    hp = hop_arc(t, [w(0), w(3), w(4)], .4, 40); pip(img, t, 540, 1230, .66, flip=wave_flip(t), lift=hp, joy=t > w(4), bob_amp=8); bun(img, t, 300, 1230, .66, arms="up", hop=hp); chk(img, t, 760, 1230, 1.0, wing=True, hop=hp)
    if r == 2: hud(img, t, "PAPER PLANES!", "Two groups of ten", AQUA, eb(t, lt(th, 2)), False)
    else: n = max(10, sum(t >= plane_t(j) for j in range(10, 20)) + 10); hud(img, t, f"{n}!" if up == 0 else "ZOOOOM!", "Ten and count on", YEL, eb(t, lt(th, 3)), False)
    return img

# ---------------------------------------------------------------- lyrics
COLW = {"lift": AQUA, "ding": YEL, "eleven": YEL, "frogs": LEAF, "sing": PINK, "twelve": YEL, "warm": ORANGE, "pies": ORANGE, "tray": PIPC, "thirteen": YEL, "socks": PINK, "dance": AQUA, "play": LAV, "up": YEL, "buttons": PINK, "glow": YEL, "fourteen": YEL, "snails": ORANGE, "row": AQUA, "fifteen": YEL, "fish": PIPC, "round": AQUA, "sixteen": YEL, "drums": RED, "boom": ORANGE, "higher": AQUA, "top": YEL, "seventeen": YEL, "balls": PINK, "bounce": AQUA, "hop": LEAF, "eighteen": YEL, "bees": ORANGE, "buzz": PINK, "nineteen": YEL, "stars": AQUA, "one": PINK, "more": PINK, "twenty": YEL, "here": PINK, "roof": ORANGE, "far": AQUA, "paper": AQUA, "planes": PIPC, "fly": PINK, "count": PINK, "zoom": AQUA, "high": YEL, "yay": PINK, "pip": PIPC, "today": ORANGE, "going": AQUA}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)

# ---------------------------------------------------------------- intro + outro
def big_lift(img, t, gap, fn):
    """a big lift seen from the front; gap 0 = doors shut, 1 = open; fn draws what is inside."""
    l = Lay(); [l.rr(x, 0, x + 70, 1235, 0, (255, 236, 200)) for x in range(20, W, 140)]; l.rr(0, 1235, W, H, 0, (206, 140, 90)); [l.poly([(540 + (x - 540) * .7, 1235), (540 + (x + 90 - 540) * .7, 1235), (540 + (x + 90 - 540) * 1.5, H), (540 + (x - 540) * 1.5, H)], (222, 160, 110)) for x in range(-700, 1800, 180)]; l.rr(70, 440, 1010, 1240, 30, (170, 60, 80)); l.rr(96, 466, 984, 1240, 14, (236, 246, 255)); [l.line([(x, 480), (x - 90, 1230)], 26, WHITE) for x in (400, 800)]; l.flush(img); fn(img)
    dw = int(444 * (1 - gap)); d = Lay((90, 460, 990, 1244))
    if dw > 14:
        for a, b, h in ((96, 96 + dw, 96 + dw - 40), (984 - dw, 984, 984 - dw + 40)): d.rr(a, 466, b, 1240, 0, (110, 122, 170)); d.rr(a + 6, 472, b - 6, 1240, 0, (186, 198, 232)); dw > 90 and (d.rr(a + 40, 520, b - 40, 1180, 24, (206, 216, 244)), d.poly(star_pts((a + b) / 2, 850, min(110, dw * .3), .5), (255, 214, 90)))
        d.flush(img)
def scene_intro(t):
    P = TITLE_T[0] - .1; g = TITLE_T[2] - .05; img = Image.new("RGBA", (W, H), (255, 224, 180, 255)); hop = hop_arc(t, [.45, TITLE_T[1], g, TITLE_T[4]], .4, 46); gap = .22 + .78 * _sm(t / .45)
    def inside(im):
        [outlined(ImageDraw.Draw(im), (x, y + 10 * math.sin(t * 4 + x)), s, font(110, True), c, stroke=DEEP, sw=9, anchor="mm") for x, y, s, c in ((200, 600, "11", PINK), (400, 555, "14", AQUA), (680, 555, "17", LEAF), (880, 600, "20", YEL))]
        bun(im, t, 230, 1228, 1.0, arms="up", hop=hop); chk(im, t, 855, 1228, 1.35, wing=True, hop=hop); pip(im, t, 540, 1228, 1.25, flip=wave_flip(t), lift=hop, joy=t > g, mouth=True if t < P else None)
    big_lift(img, t, gap, inside); confetti(img, t, TITLE_T[4], 1.6, 28, 4, 440); d = ImageDraw.Draw(img)
    if t < P: big_word(d, (540, 130), "WHICH", 190, YEL); big_word(d, (540, 325), "FLOOR?!", 190, WHITE)
    else:
        big_word(d, (540, 140), "GOING UP!", int(190 * ease_back(min(1, (t - P) / .35))), YEL)
        if t > g: big_word(d, (540, 330), "Count to 20 with Pip!", int(110 * eb(t, g)), WHITE)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
def scene_outro(t):
    if t < END_T:                                          # number stairs 11 .. 20
        o0 = lambda i: wi("outro", 0, i); l2 = lt("outro", 1); img = sky(1).copy(); d = ImageDraw.Draw(img); sun(d, 600, 520, 58); [puffy(d, (x + t * v) % 1500 - 200, y, s) for x, y, s, v in ((420, 520, 1.0, 14), (900, 480, .8, 18))]; l = Lay((0, 600, W, H)); st = lambda j: 1150 - 46 * j; age = lambda j: t - step_t(j)
        for j in range(10): x = 20 + 104 * j; on = age(j) >= 0; c = MULTI[j % 5] if on else blend(MULTI[j % 5], (235, 240, 250), .62); dy = 10 * pulse(t, [step_t(j)], .3); l.rr(x, st(j) + dy, x + 104, H + 30, 10, darker(c, 30)); l.rr(x + 3, st(j) + 5 + dy, x + 101, H + 30, 8, c); l.rr(x, st(j) + dy, x + 104, st(j) + 20 + dy, 8, lighter(c, 60))
        l.flush(img); d = ImageDraw.Draw(img)
        for j in range(10): outlined(d, (72 + 104 * j, st(j) + 66 + 10 * pulse(t, [step_t(j)], .3)), str(11 + j), font(int(62 * (1 + .3 * pulse(t, [step_t(j)], .4))), True), WHITE, stroke=DEEP, sw=6, anchor="mm")
        if t < l2:
            hp = hop_arc(t, [o0(0), o0(2), o0(3)], .4, 60); z1, z2 = eb(t, o0(0) - .05), eb(t, o0(2) - .05); z1 > .05 and big_word(d, (195, 775), "11", int(230 * z1), PINK); z2 > .05 and big_word(d, (800, 600), "20", int(230 * z2), YEL); pip(img, t, 72, 1150, .52, flip=120, lift=hp, joy=t > o0(3), no_shadow=True); chk(img, t, 384, 1012, .8, wing=True, hop=hp); bun(img, t, 592, 920, .5, arms="up", hop=hp); confetti(img, t, o0(3), 1.5, 30, 5, 440); hud(img, t, "11 TO 20!", "You can count them all", YEL, eb(t, 18 * BAR), False)
        else:
            j = max(0, sum(age(k) >= 0 for k in range(10)) - 1); a = step_t(j); q = _sm((t - a + .0) / .26) if j else 1; f = j - 1 + q if j else 0; pip(img, t, 72 + 104 * f, int(1150 - 46 * f), .56, flip=120 if q < 1 else 50, lift=70 * math.sin(math.pi * q) if q < 1 else 0, joy=j == 9, no_shadow=True, bob_amp=6); pass
            lay = ImageDraw.Draw(img); bun(img, t, 130, 640, .54, arms="up", hop=pulse(t, [step_t(k) for k in range(10)], .3) * 22, ); chk(img, t, 236, 640, .74, wing=True, hop=pulse(t, [step_t(k) for k in range(10)], .3) * 22); cloud(lay, 180, 650, 1.3); hud(img, t, WORD[11 + j] + "!", "Hop up the number stairs", HC[(11 + j) % 6], eb(t, a - .02, .2), False)
        ov = Image.new("RGBA", (W, H - 1262), (70, 80, 150, 90)); img.alpha_composite(ov, (0, 1262)); return img
    img = Image.new("RGBA", (W, H), (255, 224, 180, 255)); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); gap = 1 - .78 * _sm((t - DUR + .85) / .8)
    def inside(im): bun(im, t, 230, 1228, 1.0, arms="up", hop=hy); chk(im, t, 855, 1228, 1.35, wing=True, hop=hy); pip(im, t, 540, 1228, 1.4, flip=wave_flip(t), lift=hy, joy=True); hearts_up(im, t, END_T + .2, 540, 700, 2.2, 8, 5)
    big_lift(img, t, gap, inside); d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 330), "Which floor do you like best?", font(int(66 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

def v_low(t): r = role_at(t, A_); return lift_in(t) if r == 0 else num_scene(t, 10 + r, 0 if r == 1 else 9 + r)
def v_mid(t): r = role_at(t, B_); return buttons(t) if r == 0 else num_scene(t, 13 + r, 12 + r)
def v_high(t): r = role_at(t, C_); return outside(t) if r == 0 else num_scene(t, 16 + r, 15 + r)
def v_roof(t): r = role_at(t, D_); return arrive(t) if r == 0 else far(t) if r == 1 else planes(t, r)
SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "low": v_low, "mid": v_mid, "high": v_high, "roof": v_roof}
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

