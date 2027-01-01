"""Sing with Pip #93 — "One Hundred Penguins! Count with Pip!" — original COUNTING song: count to 100 by tens.
Ten little fluffy penguins arrive at a time (each ten has its own hat colour): waddle, belly-slide, pop out of the snow, jump from
the sea, ride a whale, slide down its tail, parachute, tap, clap, hug. Then 10, 20, 30 ... 100 fills a 10 x 10 ice grandstand.
Original rhyme + tune (74 BPM, E major "snow-parade ska"). Pip is identical to video #1.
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
THEMES = ["snow", "sea", "sky", "grid"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
MEL_A = [["E5", "E5", "G#5", "B5", "G#5", "F#5", "B5"], ["A5", "A5", "C#6", "C#6", "B5", "D#6", "F#6"], ["C#6", "C#6", "B5", "G#5", "A5", "C#6", "E6"], ["D#6", "B5", "F#5", "A5", "B5", "D#6", "E6"]]
MEL_B = [["C#6", "A5", "C#6", "E6", "C#6", "B5", "G#5"], ["A5", "F#5", "A5", "C#6", "B5", "A5", "B5"], ["C#6", "B5", "G#5", "C#6", "D#6", "E6", "B5"], ["A5", "C#6", "E6", "B5", "D#6", "F#6", "E6"]]
MEL_C = [["E5", "G#5", "B5", "E6", "D#6", "C#6", "B5"], ["E5", "F#5", "F#5", "G#5", "G#5", "A5", "A5"], ["B5", "B5", "C#6", "C#6", "D#6", "D#6", "D#6"], ["E6", "E6", "F#6", "F#6", "G#6", "B6", "E6"]]
MO = [["E6", "D#6", "C#6", "B5", "C#6", "D#6", "E6"], ["G#6", "G#6", "F#6", "E6", "B5", "D#6", "E6"]]
VERSES = [
    ("snow", ["Ten small pen-guins wad-dle in!", "Ten more slide in, spin, spin, spin!", "Twen-ty pen-guins wave hel-lo!", "Thir-ty! Ten pop from the snow!"]),
    ("sea", ["Splash! Ten more jump from the sea!", "For-ty pen-guins drip on me!", "Fif-ty! Ten ride on a whale!", "Six-ty! Ten slide down its tail!"]),
    ("sky", ["Ten float down in par-a-chutes!", "Sev-en-ty in shi-ny boots!", "Eigh-ty! Ten come, tap, tap, tap!", "Nine-ty! Ten more! Clap, clap, clap!"]),
    ("grid", ["Ten more hug in! Count with me!", "Ten, twen-ty, thir-ty, for-ty!", "Fif-ty, six-ty, sev-en-ty!", "Eigh-ty, nine-ty, one hun-dred!"]),
]
OUTRO = ["One hun-dred friends sing with Pip!", "Big, big group hug! Flip, flap, flip!"]
TITLE_WORDS = ["One", "Hundred", "Penguins!", "Count", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, (MEL_A, MEL_B, MEL_A, MEL_C)[vi])): add_line(2 + vi * 4 + li, txt, mel, th, li)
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

SCENES = [("intro", 0, 2), ("snow", 2, 6), ("sea", 6, 10), ("sky", 10, 14), ("grid", 14, 18), ("outro", 18, 22)]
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
KEY = [0, 0, 2, 2]                       # semitones above E major per verse (outro stays up)
HC = [(238, 62, 70), (255, 146, 36), (255, 212, 48), (66, 188, 84), (30, 190, 190), (56, 132, 242), (152, 84, 214), (255, 122, 180), (166, 104, 60), (38, 54, 120)]   # one hat colour per ten
def grid_times(): return [wi("grid", 1, i) for i in range(4)] + [wi("grid", 2, i) for i in range(3)] + [wi("grid", 3, i) for i in (0, 1, 2)]
def ten_times():                         # when each new ten is counted on the way (the last one waits for the grandstand)
    return [wi("snow", 0, 0), wi("snow", 1, 6), wi("snow", 3, 0), wi("sea", 0, 6), wi("sea", 2, 0), wi("sea", 3, 0), wi("sky", 0, 4), wi("sky", 2, 0), wi("sky", 3, 0)]
BELL = [64, 66, 68, 69, 71, 73, 75, 76, 78, 80]
def sfx_events():
    w = wi
    ev = [(.05, ("rumble", 0)), (TITLE_T[0] - .1, ("poof", 0)), (TITLE_T[0], ("tada", 0))] + [(x, ("bell", j)) for j, x in enumerate(ten_times())] + [(x, ("bell", j)) for j, x in enumerate(grid_times())] + [(x + .012 * k, ("pop", k)) for x in grid_times() for k in range(0, 10, 3)]
    ev += [(lt("snow", 0) + .16 * j, ("pop", j)) for j in range(10)] + [(w("snow", 1, 2), ("whoosh", 0))] + [(w("snow", 1, i), ("whirl", i - 4)) for i in (4, 5, 6)] + [(w("snow", 2, 2), ("pop", 4))] + [(w("snow", 3, 2) + .07 * j, ("pop", j)) for j in range(10)]
    ev += [(w("sea", 0, 0), ("splash", 0))] + [(w("sea", 0, 1) + .13 * j, ("pop", j)) for j in range(10)] + [(lt("sea", 1) + .24 * j, ("drip", j)) for j in range(9)] + [(w("sea", 2, 2), ("whale", 0)), (w("sea", 2, 5), ("splash", 1))] + [(w("sea", 3, 2), ("slide", 0)), (w("sea", 3, 5), ("slide", 1))]
    ev += [(w("sky", 0, 1) - .2, ("slide", 1))] + [(w("sky", 1, 2) + .22 * j, ("tap", j)) for j in range(6)] + [(w("sky", 2, i) + d, ("tap", i)) for i in (3, 4, 5) for d in (0, .12)] + [(w("sky", 3, i), ("clap", i)) for i in (3, 4, 5)]
    ev += [(w("grid", 0, 0) + .1 * j, ("tap", j)) for j in range(6)] + [(w("grid", 0, 3), ("poof", 0)), (grid_times()[9], ("tada", 1)), (w("outro", 1, 3), ("poof", 0))] + [(w("outro", 1, i), ("clap", i)) for i in (4, 5, 6)] + [(END_T, ("tada", 0)), (DUR - .55, ("whoosh", 0))]
    return ev

# ---------------------------------------------------------------- audio: "snow-parade ska"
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
    def bass(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + 3 * h)) / h for h in (1, 2, 3, 4)) * env(t, d, .006, .05)
    @functools.lru_cache(None)
    def skank(m, d=.11): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (14 + 4 * h)) / h ** .8 for h in range(1, 9)) * env(t, d, .002, .03)
    @functools.lru_cache(None)
    def organ(m, d=.14): t = T(d); f = midi_f(m); return sum(g * np.sin(2 * np.pi * f * h * t) for h, g in ((.5, .5), (1, 1), (2, .6), (3, .4), (4, .25))) * env(t, d, .006, .03)
    @functools.lru_cache(None)
    def brass(m, d=.2): t = T(d); f = midi_f(m); p = 2 * np.pi * f * t + .1 * np.sin(2 * np.pi * 5.5 * t); b = np.minimum(1, t / .05); return sum(np.sin(h * p) / h * np.minimum(1, b * 9 / h) * b ** (h * .25) for h in range(1, 10)) * env(t, d, .014, .05)
    @functools.lru_cache(None)
    def bell(m, d=.9): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8) + .25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)) * np.exp(-t * 4.5) * env(t, d, .002, .1)
    @functools.lru_cache(None)
    def whistle(m, d=.3): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + .25 * np.sin(2 * np.pi * 6 * t)) + .04 * noise(d, 2000, 6000, 9)) * env(t, d, .03, .06)
    @functools.lru_cache(None)
    def snare(d=.13): t = T(d); return (noise(.13, 900, 7000, 3) * .8 + .5 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 30)
    @functools.lru_cache(None)
    def hat(a=0): t = T(.05); return noise(.05, 6000, 14000, 31 + a) * np.exp(-t * 80)
    @functools.lru_cache(None)
    def kick(): t = T(.24); return np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-t * 40)) / SR) * np.exp(-t * 13)
    @functools.lru_cache(None)
    def tap(f=900): t = T(.06); return (np.sin(2 * np.pi * f * t) + .6 * noise(.06, 1500, 6000, 8)) * np.exp(-t * 75)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"E": ((59, 64, 68), 40), "B": ((59, 63, 66), 35), "A": ((57, 61, 64), 45), "C#m": ((56, 61, 64), 37), "F#m": ((57, 61, 66), 42), "G#m": ((59, 63, 68), 44)}
    VA = [["E", "B"], ["A", "B"], ["C#m", "A"], ["B", "E"]]; VB = [["A", "E"], ["F#m", "B"], ["C#m", "G#m"], ["A", "B"]]; VC = [["E", "B"], ["E", "A"], ["C#m", "G#m"], ["A", "B"]]
    bars = [["E", "A"], ["B", "B"]] + VA + VB + VA + VC + [["E", "C#m"], ["A", "B"], ["E", "B"], ["E"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else -1; ln = (b - 2) % 4 if vi >= 0 else -1; k_ = KEY[vi] if vi >= 0 else (2 if b >= 18 else 0); half = BAR / 2
        if b == 21:
            for m in (52, 59, 64, 68, 71): add(brass(m + k_, .8), t0, .06)
            add(kick(), t0, .5); [add(bell(m + k_), t0 + .4 + .12 * j, .12) for j, m in enumerate((76, 80, 83, 88, 83, 92))]; continue
        count = vi == 3 and ln in (1, 2, 3)                       # counting to 100: marching drums build up
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; cv = [m + k_ for m in cv]; r += k_; h0 = t0 + ci * half
            [add(bass(r + d_), h0 + q * e8, g) for q, d_, g in ((0, 0, .36), (1, 4 if ch[-1] != "m" else 3, .24), (2, 7, .3), (3, 9 if ch[-1] != "m" else 10, .26))]   # walking bass
            for q in range(4):                                    # off-beat chop
                [add(skank(m + 12), h0 + q * e8 + s16, .075) for m in cv]
                if vi in (1, 2) or b >= 18: [add(organ(m + 12, .1), h0 + q * e8 + s16, .022) for m in cv]
                add(hat(q % 2), h0 + q * e8 + s16, .10); add(hat(1), h0 + q * e8, .05)
            add(kick(), h0, .4); add(snare(), h0 + 2 * e8, .2)
            if count: [add(snare(), h0 + q * s16, (.10, .04, .06, .05, .10, .04, .08, .08)[q] * (.7 + .3 * ln)) for q in range(8)]
            if (ln == 3 or b in (18, 20)) and not count: [add(brass(m, .12), h0 + x * e8, .05) for m in cv for x in (1.5, 3)]
            if count and ln == 3: [add(brass(m, half * .9), h0, .035) for m in cv]
        if ln == 1 and not count: [add(brass(m + k_, .14), t0 + BAR - (4 - j) * s16, .06) for j, m in enumerate((66, 68, 69, 71))]
    for L in LINES:
        v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 3; fn = (whistle, bell, whistle, bell)[v]; g = {whistle: .55, bell: 1.0}[fn]
        for k, m in enumerate(L["mel"]): add(fn(N[m] + KEY[v]), L["bar"] * BAR + k * E * L["span"], g * (.26 if with_lead else .075))
    for x, m, d in ((1, 64, .12), (1.5, 64, .12), (2, 68, .2), (3, 71, .2), (4, 76, .5), (6, 73, .2), (7, 71, .2), (8, 69, .2), (9, 73, .12), (9.5, 73, .12), (10, 78, .35), (12, 75, .2), (13, 73, .2), (14, 71, .45)): add(brass(m, d), x * e8 + .02, .11); add(brass(m - 12, d), x * e8 + .02, .07)   # intro hook: parade trumpets
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(bell(m + 12), st + j * .05, .12) for j, m in enumerate((64, 68, 71, 76, 80))]
        elif kind == "bell": add(bell(BELL[a] + 12 + (2 if st > 10 * BAR else 0)), st, .24)
        elif kind == "pop": t = T(.09); add(np.sin(2 * np.pi * np.cumsum(380 + 50 * a + 900 * (t / .09)) / SR) * np.exp(-t * 34) * env(t, .09, .003, .02), st, .2)
        elif kind == "drip": t = T(.13); add(np.sin(2 * np.pi * np.cumsum(520 + 90 * (a % 5) + 1100 * (t / .13) ** 2) / SR) * np.exp(-t * 22) * env(t, .13), st, .26)
        elif kind == "splash": t = T(.7); add(noise(.7, 400, 5000, 44 + a) * np.exp(-t * 7) * env(t, .7, .02), st, .26)
        elif kind == "whoosh": t = T(.7); add(noise(.7, 700, 4000, 50) * np.sin(np.pi * t / .7) ** 2, st, .13)
        elif kind == "whirl": add(slide(.3, 500 + 130 * a, 1000 + 180 * a), st, .05); t = T(.35); add(noise(.35, 900, 3600, 52) * np.sin(np.pi * t / .35), st, .07)
        elif kind == "poof": t = T(.35); add(noise(.35, 150, 1800, 47) * np.exp(-t * 11), st, .3)
        elif kind == "rumble": t = T(.9); add(noise(.9, 50, 200, 12) * (.6 + .4 * np.sin(2 * np.pi * 11 * t)) * np.sin(np.pi * t / .9), st, .3)
        elif kind == "whale": t = T(.9); add(np.sin(2 * np.pi * np.cumsum(190 + 130 * np.sin(np.pi * t / .9) + 6 * np.sin(2 * np.pi * 7 * t)) / SR) * np.sin(np.pi * t / .9), st, .13)
        elif kind == "slide": add(slide(.8, 1150, 420), st, .055)
        elif kind == "tap": add(tap(800 + 260 * (a % 2)), st, .2)
        elif kind == "clap": [add(noise(.12, 900, 4500, 70) * np.exp(-T(.12) * 38), st + d, .22) for d in (0, .012, .026)]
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

# ---------------------------------------------------------------- the hundred little ones: fluffy grey chick penguins in bobble hats
FLUFF, FLUFF_D, FLUFF_L = (150, 164, 192), (122, 136, 168), (214, 222, 238)
KW, KH = 220, 290
@functools.lru_cache(None)
def kid(c, pose="down", mouth=False, blink=False, boots=False):   # 220 x 290, stands on the bottom edge; centre x = 110
    l = Lay((0, 0, KW, KH)); X = 110
    for s in (-1, 1):
        if boots: l.rr(X + s * 34 - 27, 236, X + s * 34 + 27, 284, 14, (196, 26, 40)); l.rr(X + s * 34 - 22, 236, X + s * 34 + 20, 276, 12, (238, 48, 60)); l.ell(X + s * 34 - 8, 250, 7, 9, (255, 190, 196)); l.rr(X + s * 34 - 27, 230, X + s * 34 + 27, 244, 7, WHITE)
        else: l.ell(X + s * 32, 276, 30, 12, ORANGE)
    def wing(s, p):
        q = {"down": [(s * 62, 160), (s * 92, 232)], "up": [(s * 62, 172), (s * 98, 104)], "clap": [(s * 70, 206), (s * 14, 170)], "out": [(s * 62, 166), (s * 102, 160)]}[p]
        l.line([(X + x, y) for x, y in q], 34, FLUFF_D); l.line([(X + x, y) for x, y in q], 24, FLUFF)
    if pose != "clap": [wing(s, pose) for s in (-1, 1)]
    l.ell(X, 200, 78, 78, FLUFF_D); l.ell(X, 198, 73, 74, FLUFF); l.ell(X, 212, 52, 56, FLUFF_L)
    l.ell(X, 112, 76, 68, FLUFF_D); l.ell(X, 111, 72, 64, FLUFF)
    for s in (-1, 1): l.ell(X + s * 27, 120, 36, 40, WHITE)
    l.ell(X, 134, 36, 28, WHITE)
    for s in (-1, 1):
        if blink: l.arc(X + s * 28, 124, 13, 200, 340, 6, INK)
        else: l.ell(X + s * 28, 118, 13, 16, INK); l.ell(X + s * 28 + 4, 111, 5, 6, WHITE)
        l.ell(X + s * 47, 142, 11, 7, (255, 170, 190))
    if mouth: l.ell(X, 146, 13, 15, (160, 40, 60)); l.ell(X, 153, 8, 6, (255, 120, 140)); l.poly([(X - 17, 138), (X + 17, 138), (X, 130)], ORANGE)
    else: l.poly([(X - 16, 134), (X + 16, 134), (X, 152)], ORANGE)
    l.poly([(X + 73 * math.cos(a), 86 + 62 * math.sin(a)) for a in np.linspace(math.pi, math.tau, 30)], c); l.poly([(X + 73 * math.cos(a), 86 + 62 * math.sin(a)) for a in np.linspace(math.pi * 1.62, math.tau, 20)] + [(X + 34, 86)], darker(c, 22))
    l.rr(X - 80, 74, X + 80, 102, 14, darker(c, 40)); l.rr(X - 77, 76, X + 77, 98, 12, lighter(c, 70)); l.ell(X, 22, 21, 21, darker(c, 30)); l.ell(X, 21, 18, 18, WHITE)
    if pose == "clap": [wing(s, pose) for s in (-1, 1)]
    return l.im.resize((KW, KH), Image.LANCZOS)
_KS = {}
def kspr(c, pose, mouth, blink, boots, s, ang=0):
    k = (c, pose, mouth, blink, boots, round(s, 2), int(ang) % 360)
    if k not in _KS:
        if len(_KS) > 1500: _KS.clear()
        sp = kid(c, pose, mouth, blink, boots); sp = sp.resize((max(1, int(KW * k[5])), max(1, int(KH * k[5]))), Image.LANCZOS); _KS[k] = sp.rotate(k[6], resample=Image.BICUBIC, expand=True) if k[6] else sp
    return _KS[k]
def K(img, t, x, g, s, n, pose="down", hop=0, ang=0, mouth=None, boots=False, seed=0, sh=True):
    """little one of ten number n (0-9), feet at (x, g)."""
    if s < .05: return
    if mouth is None: lo = last_onset(t); mouth = lo is not None and t - lo < .18
    sp = kspr(HC[n], pose, mouth, (t + seed * .37 + n * .61) % 3.1 < .12, boots, s, round(ang / 3) * 3); sh and shadow(img, x, g, 130 * s, 1 - min(.5, hop / 300), 45)
    comp(img, sp, x - sp.width / 2, g - KH * s / 2 - hop - sp.height / 2 + 4 * s)
def crowd(img, t, rows, x0, dx, y0, dy, s, pose="down", hop=None, boots=False, cols=10, mouth=None):
    """whole tens, one colour a row; row 0 in front at y0, later rows further back."""
    for r in reversed(rows):
        for j in range(cols): K(img, t, x0 + dx * j, y0 - dy * r, s, r, pose(r, j) if callable(pose) else pose, hop(r, j) if hop else 0, boots=boots, seed=j, sh=False, mouth=mouth)
def bounce(t, r=0, j=0, h=14): return h * abs(math.sin(math.pi * (beat_info(t)[0] + .5 * ((r + j) % 2))))
def tag(img, x, y, s, size=54, col=WHITE): outlined(ImageDraw.Draw(img), (x, y), str(s), font(max(8, int(size)), True), col, stroke=DEEP, sw=6, anchor="mm")

# ---------------------------------------------------------------- HUD: ten hat-coloured lights, one for every ten
def hud(img, t, s, sub, n, t0, col=YEL, q0=None):
    lit = n if t >= t0 else n - 1; headline(img, s, sub, col, eb(t, t0 if t >= t0 else (q0 or t0 - 9))); l = Lay((20, 226, 1040, 376)); d = ImageDraw.Draw(img); z = {}
    l.rr(32, 240, 1028, 362, 61, (255, 255, 255, 235))
    for j in range(10):
        x = 94 + 98 * j; on = j < lit; k = 43 * (1 + (.28 * pulse(t, [t0], .5) if j == n - 1 else 0)); l.ell(x, 301, k + 4, k + 4, darker(HC[j], 40) if on else (190, 200, 224)); l.ell(x, 301, k, k, HC[j] if on else (232, 237, 248))
    l.flush(img)
    for j in range(10):
        on = j < lit; outlined(d, (94 + 98 * j, 302), str(10 * (j + 1)), font(36 if j < 9 else 31, True), WHITE if on else (160, 172, 204), stroke=DEEP if on else (232, 237, 248), sw=4 if on else 0, anchor="mm")

# ---------------------------------------------------------------- places
def ground(l, y, amp=16, c=(244, 249, 255), f=150, ph=0): l.poly([(0, H)] + [(x, y + amp * math.sin(x / f + ph)) for x in range(0, W + 31, 30)] + [(W, H)], c)
def pine(l, x, y, s, c=(62, 132, 122)): l.rr(x - 9 * s, y - 30 * s, x + 9 * s, y, 3, (120, 84, 62)); [(l.poly([(x - (84 - 20 * j) * s, y - (24 + 62 * j) * s), (x + (84 - 20 * j) * s, y - (24 + 62 * j) * s), (x, y - (150 + 62 * j) * s)], c), l.poly([(x - (34 - 8 * j) * s, y - (100 + 62 * j) * s), (x + (34 - 8 * j) * s, y - (100 + 62 * j) * s), (x, y - (150 + 62 * j) * s)], WHITE)) for j in range(3)]
def berg(l, x, y, s, c=(226, 242, 255)): l.poly([(x - 120 * s, y), (x - 80 * s, y - 110 * s), (x - 20 * s, y - 190 * s), (x + 40 * s, y - 120 * s), (x + 80 * s, y - 140 * s), (x + 130 * s, y)], c); l.poly([(x - 20 * s, y - 190 * s), (x + 40 * s, y - 120 * s), (x + 10 * s, y), (x - 50 * s, y)], darker(c, 22))
@functools.lru_cache(None)
def _bg(k):
    rng = random.Random(6); l = Lay()
    if k == "dawn":
        img = vgrad((255, 190, 170), (255, 240, 214)).convert("RGBA"); l.ell(820, 620, 120, 120, (255, 226, 130)); ground(l, 760, 60, (236, 214, 232), 210); [pine(l, x, y, s, (110, 140, 160)) for x, y, s in ((90, 780, .9), (250, 800, .7), (960, 800, .9))]; ground(l, 900, 40, (246, 234, 244), 260, 2); ground(l, 1150, 10)
    elif k == "rink":
        img = Image.new("RGBA", (W, H), (244, 249, 255, 255)); [pine(l, x, 486, s) for x, s in ((60, .6), (190, .45), (900, .5), (1020, .65))]; l.ell(540, 870, 600, 430, (196, 214, 240)); l.ell(540, 860, 580, 412, (176, 222, 246)); [l.line([(x, y), (x + 120, y - 34)], 6, (214, 240, 252)) for x, y in ((180, 760), (700, 620), (360, 1100), (760, 1060), (480, 860))]
    elif k == "noon":
        img = vgrad((110, 196, 250), (214, 240, 255)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s) for x, y, s in ((180, 480, 1.0), (880, 440, .8))]; ground(l, 640, 40, (206, 224, 248), 190); [pine(l, x, 680, s) for x, s in ((70, .8), (1000, .9))]; ground(l, 720, 16, (232, 242, 254), 300)
    elif k in ("sea", "coast"):
        img = vgrad((130, 214, 238), (228, 248, 250)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s) for x, y, s in ((230, 450, .9), (820, 500, 1.1))]; berg(l, 180, 720, 1.1); berg(l, 900, 720, .9); l.rr(-20, 716, W + 20, H + 20, 0, (58, 160, 206)); [l.arc(rng.uniform(40, 1040), y, 34, 200, 340, 6, (130, 206, 232)) for y in range(770, 1900, 46)]
        if k == "coast": l.poly([(0, H), (0, 1120), (300, 1100), (700, 1108), (W, 1094), (W, H)], (158, 204, 234)); l.poly([(0, H), (0, 1160), (W, 1136), (W, H)], (244, 249, 255))
    elif k == "ledges":
        img = vgrad((150, 222, 240), (206, 240, 250)).convert("RGBA")
        for r in (3, 2, 1, 0): y = 920 - 134 * r; l.rr(20 + 6 * r, y - 14, W - 20 - 6 * r, y + 150, 30, (160, 208, 236)); l.rr(20 + 6 * r, y - 14, W - 20 - 6 * r, y + 18, 16, WHITE); [l.poly([(x, y + 14), (x + 26, y + 14), (x + 13, y + 40 + 14 * ((x // 90) % 2))], (226, 244, 255)) for x in range(60 + 20 * r, W - 70, 90)]
        ground(l, 1060, 10)
    elif k == "sunset":
        img = vgrad((126, 104, 206), (255, 196, 180)).convert("RGBA"); d = ImageDraw.Draw(img); [cloud(d, x, y, s, (255, 226, 226)) for x, y, s in ((170, 600, 1.2), (900, 760, 1.4), (420, 980, .9))]; ground(l, 1130, 30, (216, 206, 240), 180); ground(l, 1200, 10)
    elif k == "march":
        img = vgrad((92, 84, 180), (236, 168, 206)).convert("RGBA"); stars_field(ImageDraw.Draw(img), 50, (0, 390, W, 560), 4); ground(l, 560, 26, (206, 200, 240), 160); ground(l, 620, 10, (240, 242, 255))
    elif k == "stage":
        img = vgrad((40, 34, 96), (92, 70, 160)).convert("RGBA"); [l.poly([(x, 380), (x + 30, 380), (x + dx + 190, 1180), (x + dx - 190, 1180)], (255, 250, 210, 40)) for x, dx in ((180, 190), (870, -160))]
        for x in range(0, W + 1, 120): l.poly([(x, 372), (x + 120, 372), (x + 60, 440)], HC[(x // 120) % 10])
        l.rr(-20, 1000, W + 20, 1290, 0, (150, 200, 240)); l.rr(-20, 1000, W + 20, 1024, 0, WHITE); l.rr(-20, 1282, W + 20, H + 20, 0, (70, 90, 170)); [l.ell(x, 1290, 20, 20, (255, 230, 130)) for x in range(50, W, 109)]
    elif k in ("night", "hug"):
        img = vgrad((18, 30, 84), (70, 84, 170)).convert("RGBA"); d = ImageDraw.Draw(img); stars_field(d, 90, (0, 380, W, 900), 8); l.ell(890, 520, 74, 74, (255, 244, 206)); ground(l, 860, 40, (150, 170, 226), 200); [pine(l, x, 900, s, (50, 84, 130)) for x, s in ((80, .9), (230, .6), (1000, .8))]; ground(l, 960, 12, (226, 234, 255))
    elif k == "stand":
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for r in range(9, -1, -1): y = GY(r); l.rr(222 - 0 * r, y - 6, W + 40, y + 84, 16, (164, 196, 236) if r % 2 else (176, 208, 244)); l.rr(222, y - 6, W + 40, y + 10, 8, WHITE)
        ground(l, 1250, 8)
    l.flush(img); return img
def bg(k): return _bg(k).copy()
def aurora(img, t, amt):
    if amt < .03: return
    l = Lay((0, 200, W, 800))
    for j, c in enumerate(((90, 240, 180), (120, 200, 255), (220, 140, 255))): f = lambda x: 420 + 66 * j + 46 * math.sin(x / 150 + t * .9 + j * 1.4) + 20 * math.sin(x / 61 - t); l.poly([(x, f(x)) for x in range(0, W + 31, 30)] + [(x, f(x) - 130) for x in range(W + 20, -30, -30)], c + (int(70 * amt),))
    l.im = l.im.filter(ImageFilter.GaussianBlur(26)); l.flush(img)
def snowfall(img, t, n=36): d = ImageDraw.Draw(img); rng = random.Random(2); [d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE) for x, y, r in (((rng.uniform(0, W) + 30 * math.sin(t + j)) % W, 390 + (rng.uniform(0, 860) + 90 * t) % 860, rng.uniform(4, 9)) for j in range(n))]
def spray(img, t, st, x, y, c=WHITE, n=14, s=1.0, dur=.7, seed=1):
    if not st <= t < st + dur: return
    q = (t - st) / dur; d = ImageDraw.Draw(img); rng = random.Random(seed)
    for _ in range(n): a = rng.uniform(-2.7, -.45); v = rng.uniform(90, 230) * s; r = rng.uniform(8, 20) * s * (1 - q); px, py = x + v * math.cos(a) * q * 1.3, y + v * math.sin(a) * q * 1.6 + 190 * s * q * q; d.ellipse([px - r, py - r, px + r, py + r], fill=c)

# ---------------------------------------------------------------- V1 SNOW: 10, 20, 30
def a_waddle(t):
    w = lambda i: wi("snow", 0, i); a = lt("snow", 0); img = bg("dawn"); pip(img, t, 870, 1010, .74, flip=wave_flip(t), joy=t > w(4)); x8 = [90 + 100 * j for j in range(10)]
    for j in range(10):
        q = min(1, max(0, (t - a + .25 - .05 * j) / 1.55)); x = -950 + 100 * j + 950 * (1 - (1 - q) ** 1.6) + 90; mv = q < 1; K(img, t, x, 1236, .50, 0, "out" if mv else "up", abs(math.sin(t * 11 + j)) * (10 if mv else 0) + (0 if mv else bounce(t, 0, j, 20)), ang=9 * math.sin(t * 11 + j) * mv, seed=j)
        c = w(3) + .085 * j; t > c and tag(img, x8[j], 1062 - 14 * pulse(t, [c], .25), j + 1, 52 * eb(t, c, .2), YEL if j < 9 else (255, 150, 150))
    hud(img, t, "10!", "One line of ten", 1, w(0), (255, 130, 130)); return img
def a_spin(t):
    w = lambda i: wi("snow", 1, i); img = bg("rink"); S = [w(4), w(5), w(6)]
    chk(img, t, 130, 520 + 40, .7, True); bun(img, t, 960, 590, .55, "up")
    for j in range(10):
        r, k = divmod(j, 5); tx, ty = 210 + 165 * k, 790 + 250 * r; q = min(1, max(0, (t - w(1) + .1 - .05 * k - .1 * r) / (w(4) - w(1) - .12))); e = 1 - (1 - q) ** 2; x = (W + 200 + 165 * k) * (1 - e) + tx * e; turn = sum(_sm((t - s + .04) / .36) for s in S); sl = q < 1
        K(img, t, x, ty, .72, 1, "up" if sl else "out", 0, ang=(78 if sl else 0) + (360 * turn if not sl else 0), seed=j)
        if sl: d = ImageDraw.Draw(img); [d.line([(x + 110, ty - 60 + 26 * m), (x + 190, ty - 60 + 26 * m)], fill=WHITE, width=6) for m in range(3)]
    pip(img, t, 540, 600, .52, flip=wave_flip(t), sx=1, lean=10 * math.sin(6.28 * sum(_sm((t - s) / .36) for s in S)), joy=t > S[2])
    [burst2(img, t, s, "SPIN!", x, 1165, c, .5, 120, DEEP) for s, x, c in zip(S, (260, 540, 820), (YEL, PINK, AQUA))]; hud(img, t, "20!" if t >= S[2] else "TEN MORE!", "10 and 10 more", 2, S[2], ORANGE); return img
def a_wave(t):
    w = lambda i: wi("snow", 2, i); img = bg("noon"); P = lambda r, j: "up" if math.floor(t * 4.2 + j + r) % 2 else "out"; on = t > w(2) - .1
    crowd(img, t, [0, 1], 94, 99, 950, 184, .60, P if on else "down", lambda r, j: bounce(t, r, j, 16)); bun(img, t, 200, 1268, .8, "up" if on else "down"); pip(img, t, 540, 1268, .78, flip=wave_flip(t) if on else 20); chk(img, t, 870, 1268, 1.15, on)
    tag(img, 540, 484, "10 + 10 = 20", 104 * eb(t, w(0)), YEL); sound_bubble(img, t, w(3), "Hello!", 860, 985, PINK, 1.0, 80); hud(img, t, "20!", "Two lines of ten", 2, w(0), ORANGE); return img
def a_pop(t):
    w = lambda i: wi("snow", 3, i); img = bg("noon"); snowfall(img, t); l = Lay((0, 380, W, 1320)); pos = [(130 + 205 * (j % 5) + (0 if j < 5 else 0), 790 if j < 5 else 975) for j in range(10)]
    for row in (0, 1):
        for j in range(5 * row, 5 * row + 5):
            x, y = pos[j]; c = w(2) + .07 * j; z = eb(t, c, .3); up = z > .02; wob = 5 * math.sin(t * 34 + j) * (t < c and t > w(0))
            if up: sp = kspr(HC[2], "up", True, False, False, .74); h = int(sp.height * min(1, .86 * max(0, z))); h > 4 and comp(img, sp.crop((0, 0, sp.width, h)), x - sp.width / 2, y - h + 8 - bounce(t, 0, j, 10) * (t > c + .4))
            l = Lay((int(x) - 130, y - 90, int(x) + 130, y + 60)); k = 1 - .3 * min(1, max(0, z)); l.ell(x + wob, y + 10, 92, 46 * k + 8, (198, 216, 244)); l.ell(x + wob, y + 4, 88, 44 * k + 6, WHITE); not up and l.ell(x + wob, y - 42, 15, 15, WHITE); l.flush(img); spray(img, t, c, x, y - 20, WHITE, 9, .7, .6, j)
    hp = hop_arc(t, [w(2)], .5, 90); pip(img, t, 540, 1268, .60, flip=120, lift=hp * .4, joy=t > w(3)); hud(img, t, "30!", "Ten pop out of the snow", 3, w(0), YEL); return img

# ---------------------------------------------------------------- V2 SEA: 40, 50, 60
def waves(img, t, y, c=(58, 160, 206), a=12, lam=70, h=None):
    l = Lay((0, int(y) - 40, W, min(H, int(h or H)))); l.poly([(-10, h or H)] + [(x, y + a * math.sin(x / lam + t * 3)) for x in range(-10, W + 21, 15)] + [(W + 20, h or H)], c); l.line([(x, y + a * math.sin(x / lam + t * 3)) for x in range(-10, W + 21, 15)], 7, (206, 240, 250)); l.flush(img)
def b_jump(t):
    w = lambda i: wi("sea", 0, i); img = bg("coast"); D_ = .95
    for j in reversed(range(10)):
        st = w(1) - .05 + .13 * j; tx = 90 + 100 * j; sx = 60 + 106 * j; q = (t - st) / D_
        if 0 <= q < 1: x = sx + (tx - sx) * q; y = 1010 + 226 * q - 620 * math.sin(math.pi * q) * (.72 + .07 * (j % 3)); K(img, t, x, y + 60 * (1 - q), .56, 3, "up", 0, ang=-50 * (q - .5) * 2, mouth=True, sh=False, seed=j)
        elif q >= 1: K(img, t, tx, 1236, .50, 3, "up" if t > w(6) else "down", bounce(t, 0, j, 18), seed=j)
        spray(img, t, st - .05, sx, 1010, (206, 240, 250), 12, .9, .7, j)
    l = Lay((0, 380, W, 1120)); l.ell(905, 905, 130, 30, (158, 204, 234)); l.ell(905, 897, 130, 28, WHITE); l.flush(img); pip(img, t, 905, 905, .62, flip=120, joy=t > w(6))
    burst2(img, t, w(0), "SPLASH!", 540, 620, AQUA, .95, 190, DEEP); hud(img, t, "40!" if t >= w(6) else "TEN MORE!", "Out of the cold blue sea", 4, w(6), (120, 230, 130)); return img
def b_drip(t):
    w = lambda i: wi("sea", 1, i); img = bg("ledges"); a = lt("sea", 1); crowd(img, t, [0, 1, 2, 3], 94, 99, 918, 134, .43, lambda r, j: "up" if r == 3 else "down", lambda r, j: bounce(t, r, j, 8)); d = ImageDraw.Draw(img)
    for k in range(26):
        x = 130 + (k * 197) % 820; ph = ((t - a) * 1.25 + k * .137) % 1; y = 950 + 270 * ph ** 1.6; near = abs(x - 540) < 130; y = min(y, 1000) if near and y > 1000 else y; r = 9; d.polygon([(x - r * .8, y - 2), (x + r * .8, y - 2), (x, y - 24)], fill=(70, 160, 235)); d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 160, 235))
    l = Lay((240, 1190, 840, 1310)); l.ell(540, 1256, 110 + 150 * rng01(t, a, a + 2), 26, (150, 210, 240)); l.flush(img); sk = 10 * math.sin(t * 30) * (t > w(4)); pip(img, t, 540, 1262, .74, flip=90 if t > w(4) else 30, lean=sk, joy=t > w(4)); t > w(4) and [spray(img, t, w(4) + .25 * m, 540, 1010, (110, 190, 245), 12, 1.1, .6, m) for m in range(5)]
    [burst2(img, t, s, x_, px, 1060, AQUA, .7, 88, DEEP) for s, x_, px in ((w(2), "DRIP!", 210), (w(4), "DROP!", 860))]; hud(img, t, "40!", "Four lines of ten", 4, w(0), (120, 230, 130)); return img
@functools.lru_cache(None)
def whale(blink=False):                                           # 1060 x 560, looks left, back top at (430, 90)
    l = Lay((0, 0, 1060, 560)); c, c2, b = (64, 104, 190), (46, 80, 158), (214, 230, 250)
    l.poly(bez((700, 200), (900, 260), (930, 220), (960, 90)) + bez((1000, 110), (1000, 330), (880, 430), (640, 440)), c2); l.poly(bez((975, 110), (900, 100), (860, 50), (850, 10)) + bez((850, 10), (930, 10), (970, 50), (980, 70)) + bez((980, 70), (1000, 30), (1030, 10), (1055, 20)) + bez((1055, 20), (1050, 90), (1010, 120), (975, 110)), c2)
    l.ell(430, 310, 410, 222, c2); l.ell(430, 304, 406, 214, c); l.poly([(430 + 396 * math.cos(a), 310 + 205 * math.sin(a)) for a in np.linspace(.18, math.pi - .05, 40)], b); [l.arc(330 + 74 * j, 330, 150, 60, 130, 6, (176, 198, 232)) for j in range(4)]
    if blink: l.arc(160, 292, 20, 200, 340, 8, INK)
    else: l.ell(160, 286, 22, 26, INK); l.ell(154, 276, 8, 9, WHITE)
    l.ell(210, 326, 26, 15, (255, 150, 180)); l.arc(100, 306, 56, 30, 110, 9, INK); l.poly([(430, 400), (520, 380), (620, 470), (560, 500), (470, 470)], c2); return l.im.resize((1060, 560), Image.LANCZOS)
def b_whale(t):
    w = lambda i: wi("sea", 2, i); a = lt("sea", 2); img = bg("sea"); e = 1 - (1 - min(1, max(0, (t - a) / 1.5))) ** 2; ox = 10 + 900 * (1 - e); oy = 660 + 16 * math.sin(t * 2.4); rk = 0
    for j in range(10): x = 120 + 69 * j; K(img, t, ox + x, oy + 304 - 212 * math.sqrt(1 - ((x - 430) / 408) ** 2) + 14, .50, 4, "up" if (t > w(5)) else "out", bounce(t, 0, j, 14), seed=j, sh=False)
    comp(img, whale((t + .5) % 3 < .12), ox, oy); q = (t - w(5)) / 1.2
    if 0 < q < 1: d = ImageDraw.Draw(img); rng = random.Random(3); [d.ellipse([px - r, py - r, px + r, py + r], fill=(206, 240, 250)) for px, py, r in ((ox + 60 + (rng.uniform(-90, 90)) * u, oy + 150 - 330 * math.sin(math.pi * min(1, u)), rng.uniform(8, 15)) for u in ((q * 1.3 - rng.uniform(0, .5)) for _ in range(34)) if 0 < u < 1)]
    waves(img, t, 1090); l = Lay((640, 1150, 1060, 1300)); l.ell(865, 1236, 165, 30, (158, 204, 234)); l.ell(865, 1228, 165, 27, WHITE); l.flush(img); pip(img, t, 865, 1226, .58, flip=wave_flip(t), joy=t > w(5), no_shadow=True)
    hud(img, t, "50!", "Ten ride on a whale", 5, w(0), (90, 230, 230)); return img
TAIL = bez((215, 470), (200, 900), (380, 1130), (800, 1120), 60)
def tail_at(u): u = max(0, min(1, u)) * 60; i = min(59, int(u)); return lerp(TAIL[i], TAIL[i + 1], u - i)
def b_tail(t):
    w = lambda i: wi("sea", 3, i); img = bg("sea"); wv = 6 * math.sin(t * 2.5); l = Lay((0, 370, W, 1300)); c, c2 = (64, 104, 190), (46, 80, 158); waves(img, t, 980)
    wd = lambda u: 46 + 130 * u ** 1.3
    def body(k, col): up = []; dn = []; [(up.append((x + nx * wd(u) * k, y + ny * wd(u) * k)), dn.append((x - nx * wd(u) * .0 - 0 * k, y))) for u, (x, y), (nx, ny) in ((i / 60, TAIL[i], (-(TAIL[min(60, i + 1)][1] - TAIL[max(0, i - 1)][1]) / max(1, math.dist(TAIL[min(60, i + 1)], TAIL[max(0, i - 1)])), (TAIL[min(60, i + 1)][0] - TAIL[max(0, i - 1)][0]) / max(1, math.dist(TAIL[min(60, i + 1)], TAIL[max(0, i - 1)])))) for i in range(61))]; l.poly(up + dn[::-1], col)
    body(1.06, c2); body(1, c); l.poly(bez((235, 520), (120, 520), (30, 470), (20, 400)) + bez((20, 400), (110, 390), (180, 410), (212, 450)) + bez((212, 450), (250, 400), (340, 384), (430, 400)) + bez((430, 400), (400, 480), (320, 520), (235, 520)), c2); l.flush(img)
    l = Lay((0, 1100, W, H)); l.poly([(-10, H), (-10, 1210), (60, 1170), (1040, 1150), (1090, 1180), (1090, H)], (158, 204, 234)); l.poly([(-10, H), (-10, 1230), (60, 1188), (1040, 1168), (1090, 1200), (1090, H)], WHITE); l.flush(img)
    for j in range(10):
        st = w(1) - .1 + .12 * j; u = (t - st) / .95; fx = 985 - 98 * j
        if u < 0: continue
        if u < 1: x, y = tail_at(u ** 1.25); x2, y2 = tail_at(min(1, u ** 1.25 + .03)); K(img, t, x + 26, y + 6, .50, 5, "up", 0, ang=-math.degrees(math.atan2(y2 - y, x2 - x + .01)) * .5 if u < .9 else 0, mouth=True, seed=j, sh=False)
        else: v = min(1, (u - 1) / .45); K(img, t, 826 + (fx - 826) * v, 1130 + 112 * v, .50, 5, "up" if v >= 1 else "out", 90 * math.sin(math.pi * v) + bounce(t, 0, j, 14) * (v >= 1), seed=j)
    l = Lay((600, 560, W, 960)); l.ell(870, 850, 170, 34, (158, 204, 234)); l.ell(870, 842, 170, 30, WHITE); l.flush(img); pip(img, t, 870, 850, .70, flip=120 if t > w(1) else 60, joy=t > w(5)); burst2(img, t, w(2), "WHEEE!", 620, 560, YEL, .9, 130, DEEP); hud(img, t, "60!", "Slide, slide, slide!", 6, w(0), (130, 190, 255)); return img

# ---------------------------------------------------------------- V3 SKY: 70, 80, 90
@functools.lru_cache(None)
def chute(c):                                                     # 240 x 300
    l = Lay((0, 0, 240, 300)); dome = [(120 + 112 * math.cos(a), 116 + 104 * math.sin(a)) for a in np.linspace(math.pi, math.tau, 40)]; [l.line([(x, 112), (120, 292)], 3, (250, 250, 255)) for x in (12, 66, 120, 174, 228)]; l.poly(dome, darker(c, 36))
    for j in range(6): f = lambda q, a: (120 + (112 * (-1 + q / 3)) * math.cos(a), 114 - 98 * math.sin(a)); l.poly([f(j, a) for a in np.linspace(0, math.pi / 2, 16)] + [f(j + 1, a) for a in np.linspace(math.pi / 2, 0, 16)], lighter(c, 20) if j % 2 else WHITE)
    [l.ell(31 + 36 * j, 114, 18, 9, darker(c, 36)) for j in range(6)]; return l.im.resize((240, 300), Image.LANCZOS)
def c_float(t):
    w = lambda i: wi("sky", 0, i); a = lt("sky", 0); img = bg("sunset"); pip(img, t, 540, 1268, .58, flip=120, mouth=True if t < w(1) else None); bun(img, t, 250, 1268, .74, "up"); chk(img, t, 820, 1268, 1.05, True)
    for j in reversed(range(10)):
        r, k = divmod(j, 5); q = 1 - (1 - min(1, max(0, (t - a + .55 - .05 * k) / 2.2))) ** 1.7; x = 124 + 205 * k + (0 if r else 0) + 14 * math.sin(t * 2 + j); y = -260 + (940 if r else 1010 - 0) * q; y = (705 if r == 0 else 995) - 1000 * (1 - q); an = 7 * math.sin(t * 2 + j * .9); sp = cached_scaled("chute", chute, (HC[6],), .74); put(img, sp, x, y - 196, an); K(img, t, x, y, .50, 6, "up", 0, ang=an, seed=j, sh=False)
    hud(img, t, "70!" if t >= w(4) else "TEN MORE!", "Floating down, soft and slow", 7, w(4), (206, 160, 255)); return img
def pip_boots(img, t, x, g, z, **kw):                             # big shiny red boots over Pip's feet
    bob, tilt = pip(img, t, x, g, z, **kw); l = Lay((0, 380, W, 1400))
    for sd in (-1, 1): bx, by = pip_pt(x, g, z, bob, tilt, 190 + sd * 56, 440); up = -5 * max(0, math.sin(math.pi * 2 * beat_info(t)[0] + (0 if sd > 0 else math.pi))); k = z; l.rr(bx - 46 * k, by - 86 * k + up, bx + 44 * k, by + up, 22 * k, (190, 24, 38)); l.ell(bx + sd * 20 * k, by - 20 * k + up, 56 * k, 24 * k, (190, 24, 38)); l.rr(bx - 40 * k, by - 82 * k + up, bx + 38 * k, by - 8 * k + up, 20 * k, (240, 50, 62)); l.ell(bx + sd * 20 * k, by - 22 * k + up, 50 * k, 19 * k, (240, 50, 62)); l.rr(bx - 50 * k, by - 98 * k + up, bx + 48 * k, by - 74 * k + up, 11 * k, WHITE); l.ell(bx - 18 * k, by - 50 * k + up, 8 * k, 15 * k, (255, 196, 200))
    l.flush(img)
def c_boots(t):
    w = lambda i: wi("sky", 1, i); img = bg("march"); st = lambda r, j: 12 * max(0, math.sin(math.pi * 2 * beat_info(t)[0] + math.pi * ((r + j) % 2))); crowd(img, t, list(range(7)), 94, 99, 940, 75, .36, "down", st, True); pip_boots(img, t, 540, 1262, .78, flip=60 if beat_info(t)[1] < .5 else 20); bun(img, t, 200, 1262, .78, "up" if t > w(3) else "down", st(0, 0)); chk(img, t, 870, 1262, 1.1, t > w(3), st(0, 1)); d = ImageDraw.Draw(img)
    for k in range(9): ph = (t * 1.7 + k * .31) % 1; x, y = (440 + 25 * k, 1215 + 22 * (k % 3)) if k % 2 else (94 + 99 * ((k * 7) % 10), 912); t > w(2) and sparkle4(d, x, y, 30 * math.sin(math.pi * ph), WHITE)
    hud(img, t, "70!", "Seven lines of ten, in red boots", 7, w(0), (206, 160, 255)); return img
def c_tap(t):
    w = lambda i: wi("sky", 2, i); img = bg("stage"); T3 = [w(3), w(4), w(5)]; n = sum(t >= x for x in T3)
    for j in range(10):
        r, k = divmod(j, 5); s = -1 if k < 2 or (k == 2 and r) else 1; q = 1 - (1 - min(1, max(0, (t - w(1) + .25 - .04 * k) / .9))) ** 2; tx = 130 + 205 * k; x = tx + s * 800 * (1 - q); g = 1060 if r == 0 else 1250
        K(img, t, x, g, .72, 7, "out" if n else "down", 34 * pulse(t, T3, .26) + (1 - q > .01) * 10 * abs(math.sin(t * 12 + j)), ang=(12 if n % 2 else -12) * (n > 0), seed=j)
    pip(img, t, 540, 850, .60, flip=90 if n else 30, lift=40 * pulse(t, T3, .28), lean=(10 if n % 2 else -10) * (n > 0), joy=n > 2); [burst2(img, t, s, "TAP!", x, 490, c, .5, 120, DEEP) for s, x, c in zip(T3, (190, 540, 890), (YEL, PINK, AQUA))]; hud(img, t, "80!", "Ten come to dance", 8, w(0), (255, 150, 200)); return img
def c_clap(t):
    w = lambda i: wi("sky", 3, i); img = bg("stage"); T3 = [w(3), w(4), w(5)]; cl = any(x - .02 <= t < x + .2 for x in T3); on = t > w(3) - .25
    for j in range(10):
        r, k = divmod(j, 5); z = eb(t, w(1) - .15 + .03 * j, .3); K(img, t, 130 + 205 * k, 1040 if r == 0 else 1262, .84 * z, 8, "clap" if cl else ("out" if on else "up"), 20 * pulse(t, T3, .26) + bounce(t, r, k, 8), seed=j)
    pip(img, t, 540, 812, .58, flip=-15 if cl else 100, lift=24 * pulse(t, T3, .26)); d = ImageDraw.Draw(img)
    for s, x, c in zip(T3, (190, 540, 890), (YEL, PINK, AQUA)): burst2(img, t, s, "CLAP!", x, 490, c, .5, 100, DEEP)
    hud(img, t, "90!", "Nearly at one hundred!", 9, w(0), (255, 190, 130)); return img

# ---------------------------------------------------------------- V4 GRID: the last ten, then 10, 20, 30 ... 100
def d_hug(t):
    w = lambda i: wi("grid", 0, i); img = bg("hug"); aurora(img, t, .8); HX = w(2); P = [(300, 1060), (460, 1030), (620, 1030), (780, 1060), (205, 1160), (875, 1160), (130, 1262), (320, 1268), (760, 1268), (950, 1262)]; q = lambda j: 1 - (1 - min(1, max(0, (t - w(0) + .2 - .05 * (j % 5)) / (HX - w(0) + .2)))) ** 2
    def one(j): x, y = P[j]; s = -1 if x < 540 else 1; u = q(j); hp = bounce(t, 0, j, 12); K(img, t, x + s * 720 * (1 - u), y, .80, 9, "up" if u >= 1 else "out", hp + 16 * abs(math.sin(t * 12 + j)) * (u < 1), ang=-s * 8 * (u >= 1), seed=j)
    [one(j) for j in range(6)]; pip(img, t, 540, 1262, 1.0, flip=70 if t < HX else 100, joy=t > HX); [one(j) for j in range(6, 10)]; hearts_up(img, t, HX, 540, 900, 1.5, 9, 3); hud(img, t, "TEN MORE!", "How many is that? Count with me!", 10, 1e9, WHITE, lt("grid", 0)); return img
GX0, GDX = 270, 82
def GY(r): return 1218 - 84 * r
@functools.lru_cache(None)
def _dusk(k): return Image.blend(vgrad((120, 200, 250), (226, 244, 255)), vgrad((24, 34, 96), (120, 104, 196)), k / 12).convert("RGBA")
def d_grid(t):
    G = grid_times(); n = sum(t >= g - .03 for g in G); img = _dusk(int(qz(rng01(t, G[0], G[9])) * 12)).copy(); k = rng01(t, G[4], G[9]); aurora(img, t, k); k > .3 and twinkle_field(img, t, k); comp(img, _bg("stand"), 0, 0)
    for r in range(9, -1, -1):
        if r >= n: continue
        for j in range(10): z = eb(t, G[r] - .03 + .022 * j, .28); K(img, t, GX0 + GDX * j, GY(r) + 6, .35 * z, r, "up" if t < G[r] + .6 or n == 10 else "down", bounce(t, r, j, 7) + 24 * pulse(t, [G[r]], .4), seed=j, sh=False)
    hi = sum(ease_back(min(1, max(0, (t - g + .06) / .3))) for g in G); top = 1256 - 84 * hi; l = Lay((10, 300, 240, 1420)); l.rr(30, top, 216, 1278, 22, (140, 180, 226)); l.rr(36, top, 210, 1272, 20, (196, 226, 250)); l.rr(30, top - 8, 216, top + 16, 12, WHITE); l.flush(img)
    for r in range(n): on = r == n - 1; y = GY(r) - 22 + 28; y > top + 20 and outlined(ImageDraw.Draw(img), (123, y), str(10 * (r + 1)), font(int((66 if r < 9 else 60) * (1 + .3 * pulse(t, [G[r]], .4))), True), lighter(HC[r], 40) if r < 9 else YEL, stroke=DEEP, sw=7, anchor="mm")
    pip(img, t, 123, top, .40, flip=120, no_shadow=True, lift=0, joy=n == 10)
    if n == 10: confetti(img, t, G[9], 2.6, 46, 5, 300); twinkles(img, t, G[9], (240, 300, 1040, 900), 16, 1.8, 2)
    c = HC[max(0, n - 1)]; s = f"{10 * n}!" if n else "READY?"; big_word(ImageDraw.Draw(img), (620, 140), s, int((250 if n == 10 else 210) * (1 + .22 * pulse(t, G, .35))), YEL if n in (0, 10) else lighter(c, 50)); return img

# ---------------------------------------------------------------- lyrics, intro, outro
COLW = {"one": PINK, "hundred": YEL, "penguins": AQUA, "count": ORANGE, "pip": PIPC, "ten": YEL, "waddle": ORANGE, "slide": AQUA, "spin": PINK, "twenty": ORANGE, "wave": AQUA, "hello": YEL, "thirty": YEL, "pop": ORANGE, "snow": AQUA, "splash": AQUA, "jump": ORANGE, "sea": (100, 170, 255), "forty": (120, 230, 120), "drip": AQUA, "me": PINK, "fifty": (90, 230, 225), "whale": (120, 180, 255), "sixty": (120, 180, 255), "tail": AQUA, "float": PINK, "parachutes": (206, 160, 255), "seventy": (206, 160, 255), "shiny": YEL, "boots": (255, 120, 120), "eighty": PINK, "tap": ORANGE, "ninety": (255, 190, 120), "clap": PINK, "hug": PINK, "friends": PINK, "sing": ORANGE, "group": AQUA, "flip": YEL, "flap": ORANGE, "big": AQUA}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)
def title_words(d, t, P):
    big_word(d, (540, 140), "ONE HUNDRED", int(150 * eb(t, P)), YEL); t > TITLE_T[2] - .08 and big_word(d, (540, 300), "PENGUINS!", int(160 * eb(t, TITLE_T[2] - .08)), WHITE)
def scene_intro(t):
    P = TITLE_T[0] - .08; img = bg("noon"); d = ImageDraw.Draw(img)
    if t < P:                                                     # Pip all alone ... a hundred bobble hats bob up behind the hill
        u = _sm(t / .55); sh = 6 * math.sin(t * 60)
        for r in (2, 1, 0): [K(img, t, 40 + 112 * j + (56 if r % 2 else 0), 940 - 74 * r + 200 * (1 - u) + sh + bounce(t, r, j, 14), .58, (3 * r + j) % 10, "up", seed=j, sh=False, mouth=True) for j in range(10)]
        l = Lay((0, 700, W, H)); ground(l, 900, 20, (232, 242, 254), 240); ground(l, 1160, 10); l.flush(img); pip(img, t, 540, 1262, .95, flip=100, mouth=True, lift=30 * math.sin(math.pi * min(1, t / .5))); big_word(d, (540, 150), "HOW MANY", 170, YEL); big_word(d, (540, 330), "PENGUINS?!", 160, WHITE); return img
    for r in range(8, -1, -1):
        y = 1180 - 82 * r; z = eb(t, P + .03 * r, .3); [K(img, t, (10 if r % 2 else 60) + 108 * j, y + 60 * (1 - z), .56 * max(.3, z), (r * 3 + j) % 10, "up" if (j + r) % 2 else "out", bounce(t, r, j, 18), seed=j, sh=False) for j in range(11)]
    l = Lay((0, 1150, W, H)); ground(l, 1210, 10); l.flush(img); hp = hop_arc(t, [P, TITLE_T[5]], .45, 60); pip(img, t, 540, 1268, 1.15, flip=120, joy=t > TITLE_T[5], lift=hp); confetti(img, t, TITLE_T[5], 1.5, 28, 4, 440); d = ImageDraw.Draw(img); title_words(d, t, P)
    if t > TITLE_T[3] - .05: z = eb(t, TITLE_T[3] - .05); l = Lay((140, 372, 940, 500)); l.rr(540 - 360 * z, 436 - 54 * z, 540 + 360 * z, 436 + 54 * z, 50, PINK); l.flush(img); outlined(ImageDraw.Draw(img), (540, 438), "Count to 100 with Pip!", font(max(8, int(56 * z)), True), WHITE, stroke=DEEP, sw=7, anchor="mm")
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
def o_sing(t):
    w = lambda i: wi("outro", 0, i); img = bg("night"); aurora(img, t, 1); sw = 10 * math.sin(math.pi * beat_info(t)[0])
    for r in range(9, -1, -1): [K(img, t, 90 + 100 * j + sw * (1 if r % 2 else -1), 1080 - 62 * r, .46, r, "up" if (beat_info(t)[0] // 1 + r) % 2 else "out", bounce(t, r, j, 8), ang=sw * .6 * (1 if r % 2 else -1), seed=j, sh=False) for j in range(10)]
    l = Lay((0, 1070, W, H)); ground(l, 1110, 10, (226, 234, 255)); l.flush(img); bun(img, t, 220, 1268, .84, "up"); pip(img, t, 540, 1268, .90, flip=wave_flip(t)); chk(img, t, 850, 1268, 1.2, True); [notes_up(img, t, w(2) + .5 * k, 250 + 290 * (k % 3), 900, 1.2, 4, k) for k in range(5)]
    headline(img, "100 FRIENDS!", "Ten lines of ten", YEL, eb(t, lt("outro", 0))); return img
def huddle(img, t, hp=0, pose="up", k=1.0):
    P = [(x, y) for y, xs in ((800, range(70, 1080, 118)), (880, range(20, 1100, 118)), (965, range(70, 1080, 118)), (1055, range(20, 1100, 118))) for x in xs]
    for i, (x, y) in enumerate(P): K(img, t, x + (1 - k) * (x - 540) * 1.6, y + 300 * (1 - k), .66, (i * 3) % 10, pose, hp * .7 + bounce(t, i % 2, 0, 10), ang=-(x - 540) / 60, seed=i, sh=False)
def o_hug(t):
    w = lambda i: wi("outro", 1, i); img = bg("night"); aurora(img, t, 1); q = _sm((t - lt("outro", 1)) / (w(3) - lt("outro", 1))); F = [w(4), w(5), w(6)]; hp = hop_arc(t, [w(3)], .4, 30) + 40 * pulse(t, F, .3); fl = next((f for f, x in zip((130, 20, 130), F) if x - .03 <= t < x + .34), 100 if q >= 1 else 60); huddle(img, t, hp, "up" if fl > 60 else "down", q)
    l = Lay((0, 1070, W, H)); ground(l, 1130, 10, (226, 234, 255)); l.flush(img); bun(img, t, 250 - 200 * (1 - q), 1266, 1.0, "up" if fl > 60 else "down", hp); chk(img, t, 820 + 200 * (1 - q), 1266, 1.45, fl > 60, hp); pip(img, t, 540, 1266, 1.05, flip=fl, lift=hp, joy=q >= 1)
    hearts_up(img, t, w(3), 540, 900, 1.5, 10, 4); confetti(img, t, w(6), 2, 34, 5, 440); [burst2(img, t, s, x_, px, 560, c, .5, 130, DEEP) for s, x_, px, c in zip(F, ("FLIP!", "FLAP!", "FLIP!"), (220, 540, 860), (YEL, PINK, AQUA))]; headline(img, "GROUP HUG!", "Flap your arms like Pip!", PINK, eb(t, lt("outro", 1))); return img
def scene_outro(t):
    if t < END_T: return o_sing(t) if t < lt("outro", 1) else o_hug(t)
    u = t - END_T; back = _sm((t - DUR + .55) / .45); img = bg("noon"); huddle(img, t, 0, "up" if math.floor(t * 4) % 2 else "out"); 
    if back: img = bg("noon"); [K(img, t, 40 + 112 * j + (56 if r % 2 else 0), 940 - 74 * r + 330 * back, .58, (3 * r + j) % 10, "up", seed=j, sh=False) for r in (2, 1, 0) for j in range(10)]
    l = Lay((0, 700, W, H)); back and ground(l, 900, 20, (232, 242, 254), 240); ground(l, 1160, 10); l.flush(img); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, u / .4)); pip(img, t, 540, 1262, 1.05, flip=wave_flip(t), joy=True, lift=hy); d = ImageDraw.Draw(img)
    big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); s = "Can you count to 100?"; outlined(d, (540, 330), s, fit_font(d, s, int(80 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1360), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1455), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {"snow": (a_waddle, a_spin, a_wave, a_pop), "sea": (b_jump, b_drip, b_whale, b_tail), "sky": (c_float, c_boots, c_tap, c_clap), "grid": (d_hug, d_grid, d_grid, d_grid)}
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
