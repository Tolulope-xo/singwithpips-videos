"""Sing with Pip #85 — "Seven Days! Grow a Bean with Pip!" — original STORY-SONG: the days of the week in order while ONE bean grows.
The garden is cut open so we see above AND below the soil; seven letter pots (M T W T F S S) on top fill up day by day.
Original rhyme + tune (D major, 74 BPM "garden cha-cha"). Pip's sprite is identical to video #1.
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
THEMES = ["dig", "roots", "climb", "bloom"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (D-F#m | G-A7 | Bm-G | Em-A7)
MEL = [["A4", "D5", "D5", "F#5", "E5", "C#5", "A4"], ["B4", "B4", "D5", "G5", "E5", "C#5", "E5"],
       ["F#5", "F#5", "D5", "B4", "D5", "B4", "G4"], ["G4", "B4", "E5", "G5", "E5", "C#5", "A4"]]
MO = [["G5", "F#5", "D5", "B4", "A4", "D5", "F#5"], ["E5", "E5", "G5", "G5", "F#5", "E5", "D5"]]
VERSES = [
    ("dig", ["Mon-day, dig a lit-tle bed!", "Pop the bean in, sleep-y-head!", "Tues-day, wa-ter, drip, drip, drop!", "Wait and wait, no green on top!"]),
    ("roots", ["Wednes-day, down the small roots creep!", "Shh, the bean is not a-sleep!", "Thurs-day, look, a ti-ny shoot!", "Hel-lo, green one! You are cute!"]),
    ("climb", ["Fri-day, sun is shin-ing bright!", "Two new leaves stretch to the light!", "Sat-ur-day, it climbs up tall!", "Up the stick, it will not fall!"]),
    ("bloom", ["Sun-day, see the flow-ers grow!", "Sev-en days, all in a row!", "Beans for me and beans for you!", "Plant one more and watch it too!"]),
]
OUTRO = ["Mon-day, Tues-day, Wednes-day, grow!", "Thurs-day, Fri-day, week-end, whoa!"]
TITLE_WORDS = ["Seven", "Days!", "Grow", "a", "Bean", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("dig", 2, 6), ("roots", 6, 10), ("climb", 10, 14), ("bloom", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.7, 2.6, 3.0, 3.2, 3.5, 3.8]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
D_, R_, C_, B_ = THEMES
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAYC = [(255, 105, 105), (255, 155, 50), (250, 205, 40), (85, 195, 100), (70, 170, 245), (140, 120, 240), (240, 115, 185)]
def day_t(): return [wi(D_, 0, 0), wi(D_, 2, 0), wi(R_, 0, 0), wi(R_, 2, 0), wi(C_, 0, 0), wi(C_, 2, 0), wi(B_, 0, 0)]
def row_t(): a, b = wi(B_, 1, 0), wi(B_, 1, 5); return [a + (b - a) * j / 6 for j in range(7)]
def out_t(): return [wi("outro", 0, 0), wi("outro", 0, 1), wi("outro", 0, 2), wi("outro", 1, 0), wi("outro", 1, 1), wi("outro", 1, 2), wi("outro", 1, 2) + .35]

def sfx_events():
    ev = [(.0, ("pop", 0)), (.25, ("pop", 2)), (TITLE_T[0], ("tada", 0)), (TITLE_T[2], ("grow", 0)), (TITLE_T[-1], ("shine", 0))]
    ev += [(x, ("bell", j)) for j, x in enumerate(day_t())] + [(x, ("bell", j)) for j, x in enumerate(row_t())] + [(x, ("bell", j)) for j, x in enumerate(out_t())]
    ev += [(wi(D_, 0, j), ("dig", j)) for j in (1, 3, 4)] + [(wi(D_, 1, 0), ("whoosh", 0)), (wi(D_, 1, 3), ("pop", 1)), (wi(D_, 1, 4) + .1, ("dig", 5))] + [(wi(D_, 2, j), ("drip", j - 2)) for j in (2, 3, 4)] + [(wi(D_, 3, j), ("tick", j % 2)) for j in range(7)]
    ev += [(wi(R_, 0, 1), ("grow", 1)), (wi(R_, 1, 5), ("boing", 0)), (wi(R_, 2, 1), ("grow", 0)), (wi(R_, 2, 4), ("pop", 3)), (wi(R_, 2, 4) + .1, ("shine", 0)), (wi(R_, 3, 0), ("boing", 1)), (wi(R_, 3, 5), ("shine", 0))]
    ev += [(wi(C_, 0, 1), ("shine", 0)), (wi(C_, 1, 0), ("pop", 0)), (wi(C_, 1, 2), ("pop", 2)), (wi(C_, 1, 3), ("grow", 0)), (wi(C_, 2, 2), ("grow", 0)), (wi(C_, 3, 0), ("grow", 2)), (wi(C_, 3, 6), ("tada", 0))]
    ev += [(wi(B_, 0, 1) + .22 * j, ("pop", j)) for j in range(6)] + [(wi(B_, 2, 0), ("pop", 0)), (wi(B_, 2, 2), ("shine", 0)), (wi(B_, 2, 4), ("whoosh", 1)), (wi(B_, 2, 6), ("shine", 0)), (wi(B_, 3, 0), ("dig", 2)), (wi(B_, 3, 2), ("pop", 1)), (wi(B_, 3, 6), ("boing", 0))]
    ev += [(wi("outro", 0, 3), ("grow", 0)), (wi("outro", 1, 3), ("tada", 0)), (END_T, ("tada", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 8                        # Q = one cha-cha beat (4 per half bar chord = 8 per bar)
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
    def upr(m, d=.42):                                     # warm upright bass
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.5 * np.exp(-t * (2.5 + 3 * h)) for h in range(1, 6)) * env(t, d, .006, .06)
    @functools.lru_cache(None)
    def pno(m, d=.34): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) / h ** 1.25 * np.exp(-t * (3 + 1.6 * h)) for h in range(1, 9)) * env(t, d, .002, .05)
    @functools.lru_cache(None)
    def pizz(m, d=.35): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (8 + 5 * h)) for h in range(1, 7)) * env(t, d, .002)
    @functools.lru_cache(None)
    def clar(m, d=.32): t = T(d); f = midi_f(m) * (1 + .004 * np.sin(2 * np.pi * 5 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return sum(np.sin(p * h) / h ** 1.2 for h in (1, 3, 5, 7)) * env(t, d, .03, .07)
    @functools.lru_cache(None)
    def trum(m, d=.28): t = T(d); f = midi_f(m); br = np.minimum(1, t / .04); return sum(np.sin(2 * np.pi * f * h * t) / h ** .9 * br ** (h * .3) for h in range(1, 9)) * env(t, d, .012, .06)
    @functools.lru_cache(None)
    def flut(m, d=.32): t = T(d); f = midi_f(m) * (1 + .006 * np.sin(2 * np.pi * 5.4 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .22 * np.sin(2 * p) + .05 * noise(d, 2500, 6000, 5)) * env(t, d, .03, .07)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def conga(a=0): d = .2; t = T(d); f0 = (190, 255, 330)[a]; return (np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.exp(-t * 60))) / SR) * np.exp(-t * (16, 20, 34)[a]) + (.1, .1, .5)[a] * noise(d, 1200, 5000, 31) * np.exp(-t * 70))
    @functools.lru_cache(None)
    def guiro(long=0): d = .2 if long else .07; t = T(d); return noise(d, 2600, 7000, 12) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (75 + 90 * t / d) * t))) * env(t, d, .01, .03)
    @functools.lru_cache(None)
    def cow(): t = T(.12); return (np.sin(2 * np.pi * 587 * t) + .7 * np.sin(2 * np.pi * 845 * t)) * np.exp(-t * 34)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(54 + 70 * np.exp(-t * 45)) / SR) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def block(a=0): t = T(.07); return np.sin(2 * np.pi * (1050 - 260 * a) * t) * np.exp(-t * 75)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"D": ((62, 66, 69), 38), "F#m": ((61, 66, 69), 42), "G": ((62, 67, 71), 43), "A7": ((61, 67, 69), 45), "Bm": ((62, 66, 71), 35), "Em": ((64, 67, 71), 40)}
    V = [["D", "F#m"], ["G", "A7"], ["Bm", "G"], ["Em", "A7"]]
    bars = [["G", "D"], ["Em", "A7"]] + V * 4 + [["G", "D"], ["Em", "Em"], ["A7", "A7"], ["D"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:                                        # cha-cha-CHA ending
            for q, g in ((0, .8), (1, .6), (2, 1.0)):
                x = t0 + q * Q * .75; [add(pno(m, .5 if q < 2 else 1.6), x, .07 * g) for m in (50, 62, 66, 69, 74)]; add(upr(38, .4 if q < 2 else 1.2), x, .4 * g); add(conga(q), x, .25); add(kick(), x, .4 * g)
            [add(bell(m + 12, 1.4), t0 + 1.5 * Q + .07 * j, .05) for j, m in enumerate((62, 66, 69, 74, 78, 81))]; continue
        waits = vi == 0 and role == 3; hush = vi == 1 and role in (0, 1)
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half
            if waits:                                      # waiting: clock blocks + one soft chord
                [add(pizz(m), h0 + j * .04, .05) for j, m in enumerate(cv)]; add(upr(r, .6), h0, .3); [add(block(q % 2), h0 + q * Q, .10) for q in range(4)]; continue
            if hush:                                       # underground: tiptoe bass + pizzicato only
                for q, m in enumerate((r, r + 7, r + 12, r + 7)): add(upr(m, .25), h0 + q * Q, .34); add(pizz(cv[q % 3] + 12), h0 + (q + .5) * Q, .06)
                add(guiro(1), h0 + Q, .02); continue
            for q, m, a in ((0, r, .34), (1.5, r + 7, .26), (3, r + 12, .26)): add(upr(m), h0 + q * Q, a)      # tumbao
            add(kick(), h0, .3); add(kick(), h0 + 2 * Q, .24)
            for q in range(4):
                x = h0 + q * Q; add(cow(), x, .035 if q % 2 else .05); add(guiro(1), x, .045) if q % 2 == 0 else [add(guiro(0), x + k * Q / 2, .045) for k in (0, 1)]
            for q, a, g in ((1, 2, .15), (2.5, 1, .12), (3, 0, .17), (3.5, 0, .17)): add(conga(a), h0 + q * Q, g)
            for p, ms in ((0, (0,)), (.5, (1, 2)), (1.5, (0,)), (2, (1, 2)), (2.5, (0,)), (3.5, (1, 2))): [add(pno(cv[i] + 12, .26), h0 + p * Q, .05) for i in ms]
            if vi == 2 or b >= 18: [add(trum(m, a), h0 + p * Q, .018) for p, a in ((1.5, .1), (2, .2)) for m in cv]
            if vi == 3: [add(pizz(m + 12), h0 + (.5 + q) * Q, .035) for q in range(4) for m in (cv[q % 3],)]
        if role == 3 and vi in (1, 2) or b in (1, 17, 20):
            for j, a in enumerate((0, 0, 1, 1, 2, 2)): add(conga(a), t0 + BAR - Q / 3 * (6 - j), .12 + .02 * j)
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; vi = THEMES.index(L["theme"]) if L["theme"] in THEMES else 4
            fn = (pizz, clar, trum, flut, flut)[vi]; add(fn(N[m] + (12 if fn in (pizz, flut) else 0)), x, (.2 if with_lead else .055) * (.6 if fn is trum else 1))
    for k, m in enumerate(("D5", "F#5", "A5", "B5", "A5", "F#5", "D6")): add(flut(N[m] + 12, .3), k * BAR / 8 + .02, .05)
    SC = [74, 76, 78, 79, 81, 83, 85, 86, 88, 90, 91, 93, 95]
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "whoosh": t = T(.42); add(noise(.42, 700, 4500, 20 + a) * np.sin(np.pi * t / .42) ** 2, st, .09)
        elif kind == "dig": t = T(.2); add(noise(.2, 500, 2600, 40 + a) * np.sin(np.pi * t / .2) ** .7 * np.exp(-t * 7), st, .22)
        elif kind == "drip": add(slide(.1, 900 + 160 * a, 1900 + 240 * a), st, .12); add(slide(.07, 1500, 2500), st + .11, .05)
        elif kind == "tick": add(block(a), st, .12)
        elif kind == "grow": t = T(.6); f = np.array([(330, 300, 440)[a] * 2 ** ((1.5, -.8, 1.7)[a] * u) for u in t / .6]) * (1 + .03 * np.sin(2 * np.pi * 11 * t)); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .6, .03, .1), st, .10)
        elif kind == "pop": add(slide(.09, 420 + 90 * max(0, a), 980 + 130 * max(0, a)), st, .13)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .04) for j in range(7)]
        elif kind == "bell": add(bell(SC[min(a, 12)] + 12, .9), st, .07)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .06) for j, m in enumerate((62, 66, 69, 74, 78))]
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

# ---------------------------------------------------------------- Granny (as in #64)
GRAN, GRAN_B, SHAWL = (125, 115, 175), (250, 244, 232), (255, 140, 175)
@functools.lru_cache(maxsize=32)
def granny_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 90, 398, cx - 15, 436), fill=ORANGE)
        ell(d, s, (cx + 15, 398, cx + 90, 436), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(15 + arms) * side
            px, py = cx + side * 105, 215
            base = [(0, 0), (side * 28, 20), (side * 50, 135), (side * 18, 145), (side * -5, 60)]
            pts = [(px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)) for x, y in base]
            poly(d, s, pts, fill=GRAN)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GRAN)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GRAN_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GRAN_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GRAN_B)
        for dx, dy, r in ((-34, 52, 24), (0, 38, 28), (34, 52, 24)):
            ell(d, s, (cx + dx - r, dy - r, cx + dx + r, dy + r), fill=(245, 245, 252))
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 60, 290), (cx, 335), (cx - 60, 290)], fill=SHAWL)
        poly(d, s, [(cx - 122, 215), (cx + 122, 215), (cx + 110, 232), (cx - 110, 232)], fill=(235, 100, 145))
        for j in range(9):
            x = cx - 56 + j * 14
            line(d, s, [(x, 300 + 30 * (1 - abs(j - 4) / 4)), (x, 318 + 30 * (1 - abs(j - 4) / 4))], (235, 100, 145), 4)
        ell(d, s, (cx - 14, 222, cx + 14, 250), fill=YEL)
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 18) * s, 122 * s, (ex + 18) * s, 150 * s], 200, 340, fill=NAVY, width=6 * s)
            else:
                ell(d, s, (ex - 18, 110, ex + 18, 152), fill=NAVY)
                ell(d, s, (ex - 3, 116, ex + 9, 128), fill="white")
            d.ellipse([(ex - 32) * s, 100 * s, (ex + 32) * s, 162 * s], outline=(200, 150, 40), width=5 * s)
        line(d, s, [(cx - 8, 128), (cx + 8, 128)], (200, 150, 40), 5)
        ell(d, s, (cx - 82, 165, cx - 52, 183), fill=(255, 160, 180))
        ell(d, s, (cx + 52, 165, cx + 82, 183), fill=(255, 160, 180))
        poly(d, s, [(cx - 22, 162), (cx + 22, 162), (cx, 188)], fill=ORANGE)
        if smile:
            d.arc([(cx - 30) * s, 172 * s, (cx + 30) * s, 206 * s], 20, 160, fill=(170, 40, 60), width=6 * s)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_granny(img, t, cx, ground, scale=0.9, joy=False, smile=True, arms=0, lean=0, lift=0, bob_amp=8, no_shadow=False):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    blink = ((t + 1.3) % 4.1) < 0.12
    if not no_shadow: shadow(img, cx, ground, 250 * scale)
    paste_rot(img, granny_img(joy, blink, smile, int(round(arms / 5) * 5)), cx, ground + 8 + bob - lift, math.sin(math.pi * beat) * 3 + lean, scale)


def rng01(t, a, b): return _sm((t - a) / max(.01, b - a))
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def qz(q, n=12): return round(max(0, min(1, q)) * n) / n
def eb(t, a, d=.3): return ease_back(min(1, max(0, (t - a) / d)))
# ---------------------------------------------------------------- the bean, its plant and the letter pots (original designs)
STEM, STEM_D, LF, LF_L = (70, 165, 80), (45, 130, 65), (96, 196, 92), (150, 226, 130)
SOIL, SOIL_D, SOIL_L = (140, 94, 66), (112, 74, 54), (168, 118, 82)
BEANC, BEAN_L, BEAN_D = (232, 104, 128), (255, 158, 172), (190, 70, 98)
@functools.lru_cache(maxsize=60)
def bean(mood="open", size=300):
    l = Lay((0, 0, 300, 300))
    def shape(g, dx=0, dy=0):
        o = []
        for j in range(80):
            a = j * math.tau / 80; dent = 1 - .20 * math.exp(-(((a - 1.5 * math.pi)) / .38) ** 2); o.append((150 + dx + (118 + g) * math.cos(a) * (1 + .06 * math.sin(a)), 158 + dy + (90 + g) * math.sin(a) * dent))
        return o
    l.poly(shape(8), BEAN_D); l.poly(shape(0), BEANC); l.ell(78, 122, 26, 17, BEAN_L); l.ell(222, 116, 13, 9, BEAN_L)
    for x, y in ((236, 190), (218, 212), (76, 204), (96, 222)): l.ell(x, y, 6, 6, BEAN_L)
    for i, x in enumerate((112, 188)):
        if mood == "sleep" or mood == "peek" and i == 0: l.arc(x, 146, 17, 20, 160, 7, INK)
        elif mood == "joy": l.arc(x, 160, 17, 200, 340, 7, INK)
        else: l.ell(x, 152, 17, 21, INK); l.ell(x + 5, 144, 6, 7, WHITE); l.ell(x - 5, 160, 3, 4, WHITE)
        l.ell(x + (-24 if i == 0 else 24), 182, 14, 9, (255, 176, 186))
    if mood == "sleep": l.ell(150, 188, 7, 6, INK)
    elif mood == "joy": l.poly([(150 + 22 * math.cos(a), 180 + 24 * math.sin(a)) for a in (j * math.pi / 14 for j in range(15))], (130, 30, 60)); l.ell(150, 197, 10, 6, (255, 130, 150))
    else: l.arc(150, 174, 17, 25, 155, 7, INK)
    return l.im.resize((size, size), Image.LANCZOS)
def leaf(l, x, y, a, n, w=.42, c=LF, cl=LF_L):                    # leaf from (x, y), angle a (deg, 0 = right, up is negative), length n
    if n < 3: return
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); f = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); sh = [(u / 16, math.sin(math.pi * (u / 16) ** .72)) for u in range(17)]
    l.poly([f(n * u, n * w * s / 1.0) for u, s in sh] + [f(n * u, -n * w * s) for u, s in sh[::-1]], darker(c, 34)); l.poly([f(n * (.03 + .93 * u), n * w * .87 * s) for u, s in sh] + [f(n * (.03 + .93 * u), -n * w * .87 * s) for u, s in sh[::-1]], c)
    l.line([f(n * .08, 0), f(n * .86, 0)], max(3, n * .035), cl); [l.line([f(n * u, 0), f(n * (u + .13), s * n * w * .5)], max(2, n * .024), cl) for u in (.28, .48) for s in (-1, 1)]
def flower(l, x, y, r, c=(250, 130, 190), rot=0):
    if r < 3: return
    [l.ell(x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), r * .5, r * .5, darker(c, 30)) for a in (rot + j * math.tau / 5 for j in range(5))]; [l.ell(x + r * .60 * math.cos(a), y + r * .60 * math.sin(a), r * .43, r * .43, c) for a in (rot + j * math.tau / 5 for j in range(5))]; l.ell(x, y, r * .36, r * .36, YEL)
def vine_x(x, u, amp): return x + amp * math.sin(u * 7.2)
def vine(l, x, base, h, w=16, amp=26, lf=100, flw=(), stick=0, t=0, face=False):
    """bean vine h px tall; leaves appear every 110 px as it passes them; flw = growth 0..1 of each flower."""
    if stick: l.rr(x - 9, base - stick, x + 9, base + 8, 8, (190, 130, 80)); l.rr(x - 9, base - stick, x - 2, base + 8, 4, (220, 165, 110))
    if h <= 4: return
    pts = [(vine_x(x, u * h / 24 / 170, amp), base - u * h / 24) for u in range(25)]; l.line(pts, w + 7, STEM_D); l.line(pts, w, STEM); k = 0; y = 120
    while y < h + 60:
        g = max(0, min(1, (h - y + 60) / 110)); s = -1 if k % 2 else 1; X = vine_x(x, min(y, h) / 170, amp); leaf(l, X, base - min(y, h), (-28 if s > 0 else 208) + 5 * math.sin(t * 3 + k), lf * g); k += 1; y += 112
    leaf(l, *pts[-1], -62 + 6 * math.sin(t * 3), lf * .52 * min(1, h / 200)); leaf(l, *pts[-1], -118 + 6 * math.sin(t * 3), lf * .52 * min(1, h / 200))
    for j, g in enumerate(flw): Y = 105 + 112 * j; flower(l, vine_x(x, Y / 170, amp) + (-62 if j % 2 == 0 else 62), base - Y - 40, 44 * g, ((250, 130, 190), (190, 140, 250), (255, 170, 90))[j % 3], .3 * j)
def sprout(l, x, base, h, t=0, op=0.0, face=None, w=22, L_=120):
    """young shoot: hooked while op = 0, two leaves unfold as op -> 1."""
    if h < 3: return
    sw = 8 * math.sin(t * 3); top = (x + sw, base - h)
    if op <= 0:
        r = min(46, h * .3); pts = [(x + sw * u / 10, base - (h - r) * u / 10) for u in range(11)] + [(x + sw + r - r * math.cos(a), base - (h - r) - r * math.sin(a)) for a in (j * math.pi / 10 for j in range(1, 11))]; l.line(pts, w + 7, STEM_D); l.line(pts, w, (120, 205, 100)); hx, hy = pts[-1]; R = r * .95
        l.ell(hx, hy + R * .45, R * 1.12, R * .92, STEM_D); l.ell(hx, hy + R * .45, R, R * .8, (165, 228, 120))
        if face: d = R / 46; [(l.ell(hx + s * 16 * d, hy + 16 * d, 5.5 * d, 7.5 * d, INK) if face == "open" else l.arc(hx + s * 16 * d, hy + 21 * d, 7 * d, 200, 340, 4.5 * d, INK)) for s in (-1, 1)]; l.arc(hx, hy + 24 * d, 9 * d, 20, 160, 4.5 * d, INK); [l.ell(hx + s * 28 * d, hy + 28 * d, 6 * d, 4 * d, (255, 160, 170)) for s in (-1, 1)]
        return
    l.line([(x, base), (x + sw * .4, base - h * .5), top], w + 7, STEM_D); l.line([(x, base), (x + sw * .4, base - h * .5), top], w, STEM)
    for s in (-1, 1): a = -90 + s * (12 + 58 * op); leaf(l, *top, a + 3 * math.sin(t * 4), L_ * (.55 + .45 * op), .22 + .24 * op)
@functools.lru_cache(maxsize=400)
def pot(k, on=True, size=140):                                     # letter pot for day k (0..6) with that day's plant
    l = Lay((0, 0, 300, 440)); c = DAYC[k] if on else (205, 205, 214); x = 150; b = 262
    if on:
        if k == 5: vine(l, x, b, 205, 11, 12, 58, stick=236)
        elif k == 6: vine(l, x, b, 205, 11, 12, 58, (1, 1), stick=236)
        elif k == 4: sprout(l, x, b, 100, 0, 1, w=14, L_=88)
        elif k == 3: sprout(l, x - 16, b, 88, 0, 0, "open", w=15)
    l.ell(x, 262, 96, 22, SOIL if on else (170, 170, 180))
    if on and k == 1: l.poly([(150, 160), (176, 208), (124, 208)], PIPC); l.ell(150, 212, 28, 26, PIPC); l.ell(141, 214, 7, 10, WHITE)
    l.poly([(48, 280), (252, 280), (224, 430), (76, 430)], darker(c, 32)); l.poly([(56, 280), (244, 280), (217, 422), (83, 422)], c); l.rr(34, 256, 266, 304, 14, darker(c, 32)); l.rr(40, 260, 260, 298, 11, lighter(c, 26))
    if on and k == 0: im = Image.new("RGBA", l.im.size, (0, 0, 0, 0)); im.alpha_composite(bean("sleep", 300), (150, 260)); l.im.alpha_composite(im); l.d = ImageDraw.Draw(l.im)
    if on and k == 2: [l.line([(x, 236), (x + dx * .5, 244), (x + dx, 262)], 8, (255, 240, 215)) for dx in (-50, 0, 50)]; l.im.alpha_composite(bean("open", 280), (160, 180)); l.d = ImageDraw.Draw(l.im)
    im = l.im.resize((300, 440), Image.LANCZOS); outlined(ImageDraw.Draw(im), (150, 362), "MTWTFSS"[k], font(104, True), WHITE, stroke=DEEP if on else (130, 130, 145), sw=8, anchor="mm")
    return im.resize((size, int(size * 440 / 300)), Image.LANCZOS)

# ---------------------------------------------------------------- the cut-open garden: sky + hills above, soil below
SKY = [((132, 212, 250), (236, 250, 236)), ((172, 196, 246), (255, 226, 226)), ((255, 206, 92), (255, 246, 204)), ((255, 150, 150), (255, 226, 180)), ((90, 176, 250), (206, 240, 255))]
@functools.lru_cache(maxsize=12)
def garden(k, gy, x0=540):
    g = vgrad(*SKY[k], h=gy + 60).convert("RGBA"); im = Image.new("RGBA", (W, H), SOIL + (255,)); im.paste(g, (0, 0)); l = Lay(); rng = random.Random(k * 7 + gy)
    hill = lambda h, p, f, c: l.poly([(0, gy + 40)] + [(x, gy - h - 34 * math.sin(x / f + p)) for x in range(0, W + 41, 40)] + [(W, gy + 40)], c)
    if k == 0:
        hill(170, .4, 210, (178, 226, 160)); hill(90, 2.2, 160, (142, 208, 128))
        l.poly([(740, gy - 250), (890, gy - 350), (1040, gy - 250)], (120, 190, 200)); l.rr(740, gy - 252, 1040, gy, 0, (214, 244, 244)); [l.rr(x - 5, gy - 252, x + 5, gy, 0, WHITE) for x in (745, 815, 890, 965, 1035)]; l.rr(740, gy - 150, 1040, gy - 140, 0, WHITE); l.line([(740, gy - 250), (890, gy - 350), (1040, gy - 250)], 12, WHITE); [leaf(l, x, gy - 20, a, 80) for x in (780, 850, 930, 1000) for a in (-60, -120)]
    elif k == 1:
        hill(230, 1.2, 250, (196, 200, 236)); hill(140, 3.0, 190, (170, 204, 208)); hill(60, .2, 150, (146, 206, 160)); [(l.rr(x - 9, gy - 160, x + 9, gy, 4, (150, 120, 120)), l.ell(x, gy - 210, 62, 84, (128, 190, 160))) for x in (70, 1010)]
    elif k == 2:
        hill(300, .0, 260, (232, 214, 110)); hill(200, 2.0, 230, (190, 214, 100)); hill(100, 4.0, 170, (140, 206, 106))
    elif k == 3:
        hill(230, 2.6, 240, (226, 150, 160)); hill(130, .6, 190, (176, 170, 130)); hill(60, 3.3, 150, (130, 190, 110)); [l.line([(x0_, 470 + dy), (x0_ + 180, 540 + dy), (x0_ + 360, 470 + dy)], 5, (150, 90, 90)) for x0_, dy in ((0, 0), (360, 0), (720, 0))]; [(l.ell(x, y, 17, 21, c), l.ell(x - 5, y - 6, 5, 6, WHITE)) for (x, y), c in zip([(x_ + 60 + 60 * j, 470 + (62 - abs(j - 2) * 22) + 16) for x_ in (0, 360, 720) for j in range(5)], CONF_COLS * 3)]
    else: hill(120, 1.0, 230, (150, 214, 150)); hill(50, 3.0, 170, (120, 200, 120))
    l.rr(0, gy - 6, W, H, 0, SOIL); l.rr(0, gy + 200, W, H, 0, (126, 84, 60)); l.poly([(0, gy + 230)] + [(x, gy + 196 + 16 * math.sin(x / 70)) for x in range(0, W + 31, 30)] + [(W, gy + 230)], (126, 84, 60)); l.rr(0, gy - 16, W, gy + 16, 0, (104, 190, 92)); [l.poly([(x, gy + 10), (x + 26, gy + 10), (x + 13, gy + 26 + rng.uniform(0, 14))], (104, 190, 92)) for x in range(0, W, 26)]; [l.poly([(x, gy - 12), (x + 14, gy - 12), (x + rng.uniform(-6, 20), gy - 40)], (84, 172, 80)) for x in range(0, W, 38)]
    for _ in range(46):
        x, y, r = rng.uniform(0, W), rng.uniform(gy + 60, H), rng.uniform(7, 22); l.ell(x, y, r * 1.25, r, rng.choice([SOIL_L, SOIL_D, (186, 160, 140), (160, 134, 120)]))
    l.poly([(x0 - 190, gy + 4), (x0 - 130, gy - 26), (x0 + 130, gy - 26), (x0 + 190, gy + 4), (x0 + 150, gy + 40), (x0 - 150, gy + 40)], SOIL); l.flush(im); d = ImageDraw.Draw(im); 
    if k in (0, 1, 4): [cloud(d, x, y, s, blend(WHITE, SKY[k][0], .12)) for x, y, s in ((180, 470, .9), (880, 440 if k else 470, .8))]
    return im
def panned(k, gy, off):                                            # camera going up: the garden sinks by off px
    g = garden(k, gy); off = int(off)
    if off <= 0: return g.copy()
    im = Image.new("RGBA", (W, H), SKY[k][0] + (255,)); im.paste(g.crop((0, 0, W, H - off)), (0, off)) if off < H else None; return im
def zoomed(img, z, cx, cy): return img.crop((int(cx - cx / z), int(cy - cy / z), int(cx + (W - cx) / z), int(cy + (H - cy) / z))).resize((W, H), Image.BICUBIC)
def zzz(img, t, x, y):
    d = ImageDraw.Draw(img)
    for j in range(3): q = (t * .55 + j / 3) % 1; outlined(d, (x + 26 * math.sin(q * 6) + 60 * q, y - 130 * q), "z", font(int(34 + 34 * q), True), WHITE, stroke=(110, 90, 190), sw=5, anchor="mm")
def worm(img, t, x, y, s=1.0, up=1.0, eyes=True):                  # friendly worm in its tunnel
    l = Lay((max(0, int(x - 150)), int(y - 190), min(W, int(x + 150)), int(y + 90))); l.ell(x, y + 30, 82 * s, 42 * s, SOIL_D); n = 6
    for j in range(n + 1): u = j / n; l.ell(x + 14 * math.sin(t * 4 + u * 4) * u, y + 30 - 120 * s * u * up, 32 * s, 28 * s, (255, 150, 140) if j % 2 else (255, 172, 158))
    hx, hy = x + 14 * math.sin(t * 4 + 4), y + 30 - 120 * s * up; [(l.ell(hx + e * 13 * s, hy - 6, 6 * s, 8 * s, INK)) for e in (-1, 1)]; l.arc(hx, hy + 5, 10 * s, 20, 160, 4, INK); l.flush(img)
@functools.lru_cache(maxsize=4)
def can_img():
    l = Lay((0, 0, 400, 300)); l.arc(262, 150, 88, -80, 80, 22, (40, 120, 200)); l.poly([(110, 220), (40, 110), (62, 96), (150, 170)], (60, 145, 230)); l.poly([(10, 112), (70, 70), (82, 92), (26, 134)], (40, 120, 200)); l.rr(100, 90, 270, 260, 26, (60, 145, 230)); l.rr(100, 90, 270, 122, 16, (100, 180, 250)); l.arc(185, 96, 60, 180, 360, 18, (40, 120, 200)); flower(l, 186, 186, 42, YEL); l.ell(186, 186, 15, 15, WHITE); return l.im.resize((400, 300), Image.LANCZOS)
@functools.lru_cache(maxsize=2)
def trowel(): l = Lay((0, 0, 120, 300)); l.rr(42, 6, 78, 120, 17, RED); l.rr(53, 110, 67, 170, 4, (150, 160, 180)); l.poly([(24, 160), (96, 160), (92, 236), (60, 292), (28, 236)], (190, 200, 216)); l.line([(60, 176), (60, 262)], 7, (225, 232, 242)); return l.im.resize((120, 300), Image.LANCZOS)
def drops(img, t, times, x, y0, y1):
    l = Lay((int(x - 170), int(y0 - 40), int(x + 170), int(y1 + 60)))
    for st in times:
        q = (t - st) / .34
        if 0 <= q < 1: y = y0 + (y1 - y0) * q * q; l.poly([(x, y - 58), (x + 27, y - 4), (x - 27, y - 4)], PIPC); l.ell(x, y, 29, 28, PIPC); l.ell(x - 9, y + 2, 7, 10, WHITE)
        elif 1 <= q < 2: [l.ell(x + (q - 1) * 120 * math.cos(a), y1 - (q - 1) * 80 * math.sin(a), 11 * (2 - q), 11 * (2 - q), (150, 205, 255)) for a in (.4, 1.0, 1.57, 2.1, 2.7)]
    l.flush(img)
def roots(l, x, y, q, sc=1.0, t=0):
    for j, (dx, dy, d0) in enumerate(((0, 330, 0), (-150, 250, .12), (150, 250, .16), (-250, 150, .3), (250, 150, .34))):
        g = _sm((q - d0) / (1 - d0)); n = max(1, int(22 * g))
        if g <= .02: continue
        pts = [(x + sc * (dx * (u / 22) ** .8 + 12 * math.sin(u * .7 + j)), y + sc * dy * u / 22) for u in range(n + 1)]; l.line(pts, (17 - 2 * j) * sc + 4, (214, 186, 150)); l.line(pts, (17 - 2 * j) * sc, (255, 242, 216))
        for u in (7, 12, 17):
            if n > u + 3: a, b = pts[u]; s = 1 if (u + j) % 2 else -1; l.line([(a, b), (a + s * 34 * sc, b + 30 * sc)], 6 * sc, (255, 242, 216))
def sunface(img, x, y, r, t, wink=False):
    glows(img, [(x, y, r * 2.5, (255, 240, 160), 150)]); l = Lay((max(0, int(x - r * 1.7)), max(0, int(y - r * 1.7)), min(W, int(x + r * 1.7)), int(y + r * 1.7)))
    for j in range(14): a = j * math.tau / 14 + t * .35; k = 1.5 if j % 2 else 1.32; l.poly([(x + r * 1.08 * math.cos(a - .15), y + r * 1.08 * math.sin(a - .15)), (x + r * k * math.cos(a), y + r * k * math.sin(a)), (x + r * 1.08 * math.cos(a + .15), y + r * 1.08 * math.sin(a + .15))], (255, 176, 40))
    l.ell(x, y, r, r, (255, 196, 30)); l.ell(x, y, r * .92, r * .92, (255, 220, 70)); [(l.arc(x + s * r * .34, y - r * .02, r * .14, 200, 340, 9, INK)) for s in (-1, 1)]; [l.ell(x + s * r * .56, y + r * .24, r * .14, r * .09, (255, 160, 110)) for s in (-1, 1)]; l.arc(x, y + r * .14, r * .3, 20, 160, 10, INK); l.flush(img)
def butterfly(img, t, x, y, c, s=1.0):
    l = Lay((int(max(0, x - 80)), int(max(0, y - 70)), int(min(W, x + 80)), int(y + 70))); f = .35 + .65 * abs(math.sin(t * 9)); [(l.ell(x + e * 26 * f * s, y - 14 * s, 27 * f * s, 26 * s, c), l.ell(x + e * 20 * f * s, y + 18 * s, 19 * f * s, 18 * s, lighter(c, 50))) for e in (-1, 1)]; l.rr(x - 5 * s, y - 28 * s, x + 5 * s, y + 30 * s, 5, INK); l.flush(img)
@functools.lru_cache(maxsize=8)
def podimg(n):                                                    # open pod with 5 places, n beans still inside from the left
    l = Lay((0, 0, 900, 300)); l.poly([(20, 150)] + [(450 + 420 * math.cos(a), 150 - 128 * math.sin(a)) for a in (math.pi - j * math.pi / 40 for j in range(41))] + [(450 + 420 * math.cos(a), 150 + 128 * math.sin(a)) for a in (j * math.pi / 40 for j in range(41))], STEM_D); l.ell(450, 150, 404, 112, LF); l.ell(450, 154, 372, 84, (196, 240, 160)); l.line([(860, 150), (892, 118)], 18, STEM_D); im = l.im.resize((900, 300), Image.LANCZOS)
    for j in range(3): (n >> j) & 1 and put(im, bean("joy", 210), 220 + 230 * j, 146)
    return im

# ---------------------------------------------------------------- seven letter pots on top + headline
def strip(img, t):
    ts = day_t(); now = max([j for j in range(7) if t >= ts[j]] or [-1]); l = Lay((0, 236, W, 412)); l.rr(20, 386, 1060, 404, 9, (176, 118, 76)); l.rr(20, 382, 1060, 396, 7, (222, 164, 110)); l.flush(img)
    if now >= 0: glows(img, [(95 + 148 * now, 320, 100, (255, 250, 190), 170)])
    for j in range(7):
        q = pulse(t, [ts[j]], .4); z = int((122 if j != now else 136) + 12 * q); sp = pot(j, t >= ts[j], z); comp(img, sp, 95 + 148 * j - z / 2, 388 - sp.height * .985 - 14 * q)
def headline(img, s, sub, col, q=1):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(132 * (.6 + .4 * max(0, q))), 960); outlined(d, (540, 86), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 184), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
def big_word(d, xy, s, size, col): f = fit_font(d, s, max(12, size), 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
def bun(img, t, x, g, s=.92, arms="down", hop=0): draw_bunny(img, t, x, g, s, arms, hop, eyes_closed=((t + .9) % 3.9) < .12)
def chk(img, t, x, g, s=1.2, wing=False, hop=0): draw_chick(img, t, x, g, s, wing, hop, eyes_closed=((t + 2.1) % 3.3) < .12)
def pip(img, t, x, g, s=.9, **kw): return pip_std(img, t, x, g, s, **kw)
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def mix(t, a, d=.3): return rng01(t, a, a + d)

# ---------------------------------------------------------------- V1 Monday + Tuesday
GY = 880
def hole(l, x, gy, dep, w=150): l.poly([(x + w * math.cos(a) * (1.12 if math.sin(a) < .1 else 1), gy - 26 + (dep + 26) * math.sin(a) ** .7) for a in (j * math.pi / 30 for j in range(31))], SOIL_D)
def dig(t):
    r = role_at(t, D_); w = lambda ro, i: wi(D_, ro, i); X = 640
    if r == 0:
        img = garden(0, GY, X).copy(); ds = [w(0, 1), w(0, 3), w(0, 4)]; n = sum(mix(t, x + .05, .2) for x in ds); l = Lay((400, GY - 60, 1060, GY + 330)); hole(l, X, GY, 92 * n) if n > .05 else None
        n > .05 and l.poly([(850, GY - 8), (900, GY - 8 - 40 * n), (955, GY - 12 - 44 * n), (1030, GY - 8)], SOIL_L)
        if t > w(0, 4): q = eb(t, w(0, 4) + .1); leaf(l, X - 100, GY + 226, 0, 200 * q, .24)              # leaf bed
        l.flush(img); sw = max([math.sin(math.pi * min(1, max(0, (t - x + .12) / .36))) for x in ds]); d = ImageDraw.Draw(img); rng = random.Random(3)
        for x in ds:
            q = (t - x - .05) / .5
            if 0 < q < 1: [d.ellipse([a - 11, b - 11, a + 11, b + 11], fill=SOIL) for a, b in ((X + 60 + rng.uniform(120, 300) * q, GY - 40 - rng.uniform(200, 420) * q * (1 - q) * 1.6) for _ in range(9))]
        pip(img, t, 330, GY, 1.02, flip=60 + 30 * sw, lean=-7 * sw, joy=t > w(0, 4)); put(img, trowel(), 500 + 70 * sw, GY - 150 + 120 * sw, 24 + 30 * sw); chk(img, t, 130, GY, 1.0, wing=t > w(0, 4), hop=hop_arc(t, [w(0, 4)], .4, 40)); headline(img, "MONDAY!", "Dig a cosy little bed", DAYC[0], eb(t, lt(D_, 0)))
    else:
        zz = r == 3; m = 0; img = garden(0, GY, X).copy(); by = GY + 196; fall = w(1, 3); q = (t - w(1, 0)) / max(.2, fall - w(1, 0)); cov = _sm((t - w(1, 4) - .1) / .5) if r == 1 else 1
        if r >= 2:                                         # wet soil spreads with each drip
            m = sum(mix(t, w(2, j) + .3, .3) for j in (2, 3, 4)) / 3; m > .02 and glows(img, [(X, GY + 110, 330 * (.5 + .5 * m), (70, 44, 40), 185 * m)]); comp(img, garden(0, GY, X).crop((0, 0, W, GY + 2)), 0, 0)
        l = Lay((400, GY - 60, 900, GY + 330)); hole(l, X, GY, 276) if cov < 1 else None
        if cov > 0: wet = SOIL if r < 2 else blend(SOIL, SOIL_D, .3 + .4 * m); l.poly([(X + 156 * math.cos(a), GY - 26 + 312 * cov * math.sin(a) ** .7) for a in (j * math.pi / 30 for j in range(31))], wet); l.ell(X, by + 6, 138, 100, SOIL_D); l.ell(X, GY - 22, 176, 24 * cov, wet)
        leaf(l, X - 100, GY + 252, 0, 200, .24); l.flush(img); asleep = r == 1 and t > w(1, 4) or r > 1
        if q < 1 and r == 1: p = _sm(q); x, y = lerp((430, 590), (X, by), p); put(img, bean("open", 200), x, y - 160 * math.sin(math.pi * p), -240 * (1 - p))
        else: put(img, bean("sleep" if asleep and not (r == 2 and t > w(2, 2)) else "joy", 206), X, by + 5 * math.sin(t * 3))
        if asleep and r != 2: zzz(img, t, X + 95, by - 10)
        if r == 1:
            pip(img, t, 330, GY, 1.02, flip=110 if t < fall else 50, joy=t > w(1, 4)); bun(img, t, 930, GY, .95, arms="up" if t < fall else "down", hop=hop_arc(t, [fall], .4, 40)); burst2(img, t, fall, "PLOP!", X + 20, 640, YEL, .7, 110, DEEP); headline(img, "IN YOU GO!", "Night night, little bean", PINK, eb(t, lt(D_, 1)))
        elif r == 2:
            ts = [w(2, j) for j in (2, 3, 4)]; tip = mix(t, w(2, 1), .3); drops(img, t, ts, X, 640, GY - 30); pip(img, t, 260, GY, 1.02, flip=100, joy=t > ts[2]); put(img, can_img().transpose(Image.FLIP_LEFT_RIGHT), 470, 610 + 8 * math.sin(t * 5), -26 * tip); chk(img, t, 960, GY, 1.15, wing=True, hop=hop_arc(t, ts, .3, 44)); [burst2(img, t, x, s, (720, 930, 760)[j], (480, 500, 575)[j], AQUA, .6, 88, DEEP) for j, (x, s) in enumerate(zip(ts, ("DRIP!", "DRIP!", "DROP!")))]; headline(img, "TUESDAY!", "Give it a little drink", DAYC[1], eb(t, lt(D_, 2)))
        else:                                              # the sun crosses the sky while everybody waits
            p = min(1, max(0, (t - lt(D_, 3)) / 3)); sunface(img, 140 + 620 * p, 570 - 60 * math.sin(math.pi * p), 62, t); lk = 6 * math.sin(t * 2); pip(img, t, 300, GY, .98, flip=-5, lean=-9, mouth=None, sway=1, bob_amp=3, expr="worry" if t > w(3, 3) else None); bun(img, t, 930, GY, .95); chk(img, t, 480, GY, .82); d = ImageDraw.Draw(img)
            for j, x in enumerate((480, 625, 770)): q = eb(t, w(3, (3, 4, 6)[j])); q > .05 and outlined(d, (x, 675 - 30 * (j % 2) + 8 * math.sin(t * 5 + j)), "?", font(max(10, int(120 * q)), True), (YEL, PINK, AQUA)[j], stroke=DEEP, sw=9, anchor="mm")
            headline(img, "WAIT AND WAIT...", "Growing takes time", AQUA, eb(t, lt(D_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- V2 Wednesday + Thursday
def rootsc(t):
    r = role_at(t, R_); w = lambda ro, i: wi(R_, ro, i)
    if r < 2:
        gy = 690; img = garden(1, gy).copy(); l = Lay((180, gy, 900, 1290)); q = rng01(t, w(0, 1), le(R_, 0) + .2) if r == 0 else 1; roots(l, 540, 960, q, .8, t); 
        if r == 1: g = rng01(t, w(1, 4), le(R_, 1)); g > .02 and sprout(l, 500, 850, 118 * g, t, 0, None, 24)
        l.flush(img); jig = 7 * math.sin(t * 9) * (1 if r == 1 and t > w(1, 3) else .25); mood = "sleep" if r == 0 else "sleep" if t < w(1, 3) else "peek" if t < w(1, 5) else "joy"; put(img, bean(mood, 330), 540, 910 + 4 * math.sin(t * 3), jig)
        if r == 0: zzz(img, t, 690, 850)
        worm(img, t, 190, 1080, 1.1, .5 + .5 * eb(t, lt(R_, 0) + .5) if r == 0 else 1); worm(img, t + 1, 905, 1010, .9, mix(t, w(0, 4), .4) if r == 0 else 1)
        if r == 0: pip(img, t, 260, gy, .62, flip=20, lean=-6); bun(img, t, 860, gy, .62); [ring_hl(img, t, w(0, 3) + .1 * j, le(R_, 0) + .4, x, y, 44, AQUA) for j, (x, y) in enumerate(((540, 1205), (420, 1158), (660, 1158)))]; headline(img, "WEDNESDAY!", "Roots go down to drink", DAYC[2], eb(t, lt(R_, 0)))
        else: pip(img, t, 330, gy, .62, flip=80, lean=-10, expr="calm" if t < w(1, 3) else None, mouth=False if t < w(1, 1) else None); chk(img, t, 800, gy, .8, wing=t > w(1, 5)); burst2(img, t, w(1, 0), "SHHH!", 540, 500, WHITE, 1.1, 120, DEEP); burst2(img, t, w(1, 5), "AWAKE!", 260, 790, YEL, .8, 100, DEEP); headline(img, "SHHH... LISTEN!", "Something is waking up", LAV, eb(t, lt(R_, 1)))
    else:
        gy = 1040; img = garden(1, gy).copy(); up = w(2, 4) - .05; l = Lay((330, 600, 760, 1290)); roots(l, 540, 1175, 1, .4); h = 250 * eb(t, up, .45) if r == 2 else 250 + 20 * pulse(t, [w(3, 0), w(3, 5)], .4); wob = 1 if r == 2 and w(2, 1) < t < up else 0; sprout(l, 520, gy - 16, h if t > up else 0, t, 0, "open" if r == 2 or t < w(3, 5) else "joy", 26)
        l.ell(540 + 5 * wob * math.sin(t * 40), gy - 22, 170, 24 + 18 * wob * abs(math.sin(t * 14)), SOIL); l.flush(img); put(img, bean("joy", 130), 540, gy + 110)
        if r == 2:
            hop = hop_arc(t, [w(2, 4)], .45, 70); pip(img, t, 220, gy, 1.0, flip=60 if t < up else 120, joy=t > up, lift=hop, lean=-6 if t < up else 0); bun(img, t, 890, gy, 1.0, arms="up" if t > up else "down", hop=hop); twinkles(img, t, up, (380, 640, 760, 1000), 14, 1.3, 4); burst2(img, t, w(2, 1), "LOOK!", 560, 700, YEL, .7, 120, DEEP); burst2(img, t, up, "POP!", 600, 610, YEL, .8, 150, DEEP); headline(img, "THURSDAY!", "Up pops a tiny shoot", DAYC[3], eb(t, lt(R_, 2)))
        else:
            img = zoomed(img, 1.32, 540, 1040); nod = 30 * pulse(t, [w(3, 0), w(3, 5)], .4); pip(img, t, 215, 1055, 1.12, flip=wave_flip(t) if t < w(3, 3) else 100, joy=t > w(3, 5), lift=nod, lean=-4); chk(img, t, 900, 1055, 1.5, wing=True, hop=nod); hearts_up(img, t, w(3, 5), 790, 820, 1.4, 9, 3); sound_bubble(img, t, w(3, 0), "HELLO!", 540, 520, PIPC, 1.0, 90); burst2(img, t, w(3, 5), "SO CUTE!", 580, 520, PINK, .9, 110, DEEP); headline(img, "HELLO, GREEN ONE!", "Say hello to the baby plant", LF_L, eb(t, lt(R_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- V3 Friday + Saturday
def climb(t):
    r = role_at(t, C_); w = lambda ro, i: wi(C_, ro, i)
    if r == 0:
        gy = 1130; img = garden(2, gy).copy(); q = eb(t, w(0, 1) - .2, .6); img2 = img; sunface(img2, 770, 960 - 310 * q, 150, t); fg = garden(2, gy); comp(img, fg.crop((420, gy - 130, W, gy + 60)), 420, gy - 130) if q < .5 else None; l = Lay((330, 700, 760, 1290)); sprout(l, 520, gy - 16, 250, t, .12); l.ell(540, gy - 22, 170, 24, SOIL); l.flush(img); pip(img, t, 230, gy, 1.02, flip=110, joy=t > w(0, 3)); chk(img, t, 930, gy, 1.25, wing=True, hop=hop_arc(t, [w(0, 1), w(0, 4)], .4, 44)); headline(img, "FRIDAY!", "Good morning, sunshine", DAYC[4], eb(t, lt(C_, 0)))
    elif r == 1:
        gy = 1190; img = garden(2, gy).copy(); op = .12 + .88 * eb(t, w(1, 2), .45); st = eb(t, w(1, 3), .6); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); [ld.polygon([(870, 560), (360 + 150 * j, 1190), (440 + 150 * j, 1190)], fill=(255, 250, 190, int(70 + 40 * math.sin(t * 4 + j)))) for j in range(3)]; img.alpha_composite(lay); sunface(img, 870, 560, 120, t)
        l = Lay((120, 420, 960, 1290)); sprout(l, 540, gy - 16, 280 + 120 * st, t, op, None, 34, 270 + 40 * st); l.ell(540, gy - 22, 190, 28, SOIL); l.flush(img); pip(img, t, 170, gy, .84, flip=120, joy=t > w(1, 3)); bun(img, t, 940, gy, .84, arms="up", hop=20 * pulse(t, [w(1, 3)], .4)); d = ImageDraw.Draw(img); [badge(img, t, w(1, 2 * j) + .04, 330 + 420 * j, 640, j + 1, (PINK, PIPC)[j]) for j in (0, 1)]; twinkles(img, t, w(1, 6), (200, 560, 880, 980), 14, 1.2, 5); headline(img, "TWO NEW LEAVES!", "They drink up the sunlight", YEL, eb(t, lt(C_, 1)))
    else:
        g = rng01(t, w(2, 2), le(C_, 2) + .1) if r == 2 else 1; off = 0 if r == 2 else 560 * rng01(t, lt(C_, 3), w(3, 2) + .3); top = 640 + 520 * (rng01(t, w(3, 0), w(3, 3)) if r == 3 else 0); h = 230 + (top - 230) * g; gy = 1190; img = panned(2, gy, off); d = ImageDraw.Draw(img); [cloud(d, x, y + off * .8, s) for x, y, s in ((200, 40, 1.2), (900, -60, 1.3), (560, -130, .9))] if off else None
        base = gy + off; l = Lay((330, 400, 760, 1300)); vine(l, 540, base - 16, h, 20, 30, 140, stick=720 + 480 * (r == 3), t=t); l.ell(540, base - 22, 170, 24, SOIL); l.flush(img)
        if r == 2: pip(img, t, 200, gy, .98, flip=120 if t > w(2, 3) else 60, joy=t > w(2, 4), lift=hop_arc(t, [w(2, 4)], .4, 60)); chk(img, t, 910, gy, 1.3, wing=True, hop=hop_arc(t, [w(2, 2), w(2, 4)], .4, 40)); burst2(img, t, w(2, 4), "SO TALL!", 800, 620, YEL, .8, 105, DEEP); headline(img, "SATURDAY!", "Up, up, up it climbs", DAYC[5], eb(t, lt(C_, 2)))
        else:                                              # Pip up the ladder ties a bow round the stick
            l = Lay((60, 400, 460, 1420)); lx = 250; Y0 = 960 + (560 - off); [l.line([(lx + s * 105, Y0 - 60), (lx + s * 125, 1420)], 20, (206, 120, 60)) for s in (-1, 1)] if Y0 < 1400 else None; [l.line([(lx - 108, y), (lx + 108, y)], 18, (232, 150, 84)) for y in range(int(Y0), 1420, 95)]; l.flush(img); pip(img, t, lx, Y0, 1.0, flip=70, joy=t > w(3, 6), lift=10 * pulse(t, [w(3, 6)], .4), sway=2, bob_amp=6, no_shadow=True); b = eb(t, w(3, 3), .4)
            if b > .05: l = Lay((400, 600, 700, 1000)); X, Y = 540, 800; [(l.poly([(X, Y), (X + s * 74 * b, Y - 46 * b), (X + s * 74 * b, Y + 40 * b)], RED), l.line([(X, Y), (X + s * 40 * b, Y + 88 * b)], 14, darker(RED, 20))) for s in (-1, 1)]; l.ell(X, Y, 20 * b, 20 * b, (255, 110, 110)); l.flush(img)
            butterfly(img, t, 850 + 60 * math.sin(t * 1.5), 640 + 40 * math.sin(t * 2.3), LAV, 1.3); butterfly(img, t + 1, 800 + 70 * math.cos(t * 1.2), 1010 + 30 * math.sin(t * 2), (255, 140, 90), 1.1); headline(img, "UP THE STICK!", "A bow helps it stand tall", PINK, eb(t, lt(C_, 3))); twinkles(img, t, w(3, 6), (420, 560, 900, 1050), 12, 1.2, 6)
    strip(img, t); return img

# ---------------------------------------------------------------- V4 Sunday, the row, sharing, planting again
def shelf(img, y):
    l = Lay((0, y - 10, W, y + 320)); [l.rr(x, y + 20, x + 44, y + 320, 6, (170, 108, 70)) for x in (90, 946)]; l.rr(0, y + 18, W, y + 60, 0, (186, 122, 80)); l.rr(0, y, W, y + 40, 0, (232, 172, 116)); l.flush(img)
def bloom(t):
    r = role_at(t, B_); w = lambda ro, i: wi(B_, ro, i)
    if r == 0:
        gy = 1190; img = garden(3, gy).copy(); l = Lay((330, 420, 760, 1290)); fl = tuple(eb(t, w(0, 1) + .22 * j, .35) for j in range(6)); vine(l, 540, gy - 16, 690, 20, 30, 135, fl, 740, t); l.ell(540, gy - 22, 170, 24, SOIL); l.flush(img); hop = hop_arc(t, [w(0, 3), w(0, 4)], .4, 50); pip(img, t, 200, gy, 1.02, flip=wave_flip(t), joy=t > w(0, 3), lift=hop); bun(img, t, 900, gy, 1.02, arms="up", hop=hop); butterfly(img, t, 780 + 50 * math.sin(t * 2), 610 + 40 * math.sin(t * 3), (255, 170, 60), 1.3); butterfly(img, t + 2, 280 + 50 * math.cos(t * 1.7), 580 + 30 * math.sin(t * 2.5), PIPC, 1.2); confetti(img, t, w(0, 4), 1.5, 24, 3, 460); headline(img, "SUNDAY!", "Flowers, flowers, flowers", DAYC[6], eb(t, lt(B_, 0)))
    elif r == 1:
        img = garden(4, 1000).copy(); ts = row_t(); now = max([j for j in range(7) if t >= ts[j]] or [0]); hop = hop_arc(t, [ts[0], ts[2], ts[4], ts[6]], .3, 36); bun(img, t, 190, 960, 1.0, arms="up", hop=hop); pip(img, t, 540, 960, 1.06, flip=wave_flip(t), lift=hop, joy=t > ts[6]); chk(img, t, 890, 930, 1.45, wing=True, hop=hop); shelf(img, 1190)
        for j in range(7): q = pulse(t, [ts[j]], .35); z = int(150 + 22 * q); sp = pot(j, t >= ts[j], z); comp(img, sp, 540 + 148 * (j - 3) - z / 2, 1196 - sp.height - 34 * q)
        d = ImageDraw.Draw(img); big_word(d, (540, 330), DAYS[now], int(150 * eb(t, ts[now], .18)), DAYC[now]); headline(img, "7 DAYS IN A ROW!", "Say them with Pip", YEL, eb(t, lt(B_, 1))); confetti(img, t, ts[6], 1.4, 30, 6, 430); return img
    elif r == 2:
        gy = 1210; img = garden(3, gy).copy(); me, yo = w(2, 2), w(2, 6); fly = [(0, w(2, 0) + .15, me, (260, 850)), (2, w(2, 4), yo, (820, 860))]; have = 7
        for j, a, b, _ in fly: have &= ~(1 << j) if t >= a else 7
        q = eb(t, lt(B_, 2), .4); sp = podimg(have); put(img, sp.resize((max(9, int(860 * q)), max(3, int(287 * q))), Image.LANCZOS), 540, 610 + 8 * math.sin(t * 3), 2 * math.sin(t * 2)); pip(img, t, 260, gy, 1.12, flip=100 if t < me else 60, joy=t > me, lift=30 * pulse(t, [me], .35)); bun(img, t, 820, gy, 1.12, arms="up" if t < yo else "hold", hop=30 * pulse(t, [yo], .35)); chk(img, t, 540, gy, 1.1, wing=True)
        for j, a, b, (x1, y1) in fly:
            if t >= a: p = _sm((t - a) / (b - a)); x, y = lerp((540 + 220 * (j - 1), 605), (x1, y1 + 175 if j == 0 else y1 + 185), p); put(img, bean("joy", int(200 - 40 * p)), x, y - 60 * math.sin(math.pi * p), 200 * (1 - p) * (1 if j else -1) if p < 1 else 0)
        hearts_up(img, t, me, 260, 800, 1.0, 5, 2); hearts_up(img, t, yo, 820, 800, 1.2, 6, 3); headline(img, "BEANS TO SHARE!", "One for me and one for you", LF_L, eb(t, lt(B_, 2)))
    else:
        gy = 1210; img = garden(3, gy).copy(); dr = w(3, 2); q = (t - w(3, 0)) / max(.2, dr - w(3, 0)); l = Lay((300, 700, 780, 1230)); X = 540; l.ell(X, 900, 170, 40, SOIL_D); l.flush(img)
        if q < 1: p = _sm(q); put(img, bean("open", 210), X, 560 + 290 * p, 200 * (1 - p))
        else: up = 26 * eb(t, w(3, 6), .3); put(img, bean("sleep" if t < w(3, 6) else "peek", 210), X, 846 - up)
        l = Lay((300, 840, 780, 1230)); l.poly([(X - 190, 915), (X + 190, 915), (X + 140, 1205), (X - 140, 1205)], (200, 96, 60)); l.poly([(X - 178, 915), (X + 178, 915), (X + 130, 1196), (X - 130, 1196)], (236, 128, 84)); l.rr(X - 212, 890, X + 212, 960, 20, (200, 96, 60)); l.rr(X - 204, 896, X + 204, 952, 16, (250, 156, 108)); d_ = (X, 1070); l.poly([(d_[0] + 3.1 * 16 * math.sin(a) ** 3, d_[1] - 3.1 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (j * math.tau / 60 for j in range(60))], (255, 236, 200)); l.flush(img)
        hop = 26 * pulse(t, [dr, w(3, 6)], .35); pip(img, t, 205, gy, .94, flip=60, lean=-5, lift=hop, joy=t > w(3, 6)); bun(img, t, 890, gy, 1.0, hop=hop); chk(img, t, 735, gy + 20, .8, wing=t > dr, hop=hop); burst2(img, t, dr, "PLOP!", 560, 640, YEL, .7, 120, DEEP); headline(img, "PLANT ONE MORE!", "Real beans take a few weeks", AQUA, eb(t, lt(B_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- lyrics
COLW = {**{d.lower(): blend(c, WHITE, .12) for d, c in zip(DAYS, DAYC)}, "bed": YEL, "pop": YEL, "bean": PINK, "beans": PINK, "sleepyhead": LAV, "water": AQUA, "drip": PIPC, "drop": PIPC, "wait": LAV, "green": LEAF, "roots": YEL, "creep": YEL, "shh": LAV, "asleep": LAV, "look": YEL, "shoot": LEAF, "hello": YEL, "cute": PINK, "sun": YEL, "bright": YEL, "two": PINK, "leaves": LEAF, "light": YEL, "climbs": LEAF, "tall": YEL, "up": YEL, "stick": ORANGE, "fall": AQUA, "flowers": PINK, "grow": LEAF, "seven": YEL, "days": AQUA, "row": ORANGE, "me": PIPC, "you": YEL, "plant": LEAF, "one": YEL, "more": YEL, "watch": AQUA, "weekend": DAYC[6], "whoa": YEL, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- intro + outro
def bigpot(img, x, top, k=1.0):
    l = Lay((int(x - 300 * k), int(top - 20), int(x + 300 * k), int(top + 400 * k))); l.poly([(x - 230 * k, top + 40 * k), (x + 230 * k, top + 40 * k), (x + 170 * k, top + 380 * k), (x - 170 * k, top + 380 * k)], (30, 110, 190)); l.poly([(x - 216 * k, top + 40 * k), (x + 216 * k, top + 40 * k), (x + 158 * k, top + 370 * k), (x - 158 * k, top + 370 * k)], (70, 160, 245)); l.rr(x - 262 * k, top, x + 262 * k, top + 84 * k, 24, (30, 110, 190)); l.rr(x - 252 * k, top + 8 * k, x + 252 * k, top + 74 * k, 20, (120, 195, 255)); [l.poly(star_pts(x + dx * k, top + dy * k, 34 * k), YEL) for dx, dy in ((-100, 180), (0, 240), (100, 180))]; l.flush(img)
def scene_intro(t):
    P = TITLE_T[0] - .1; gr = TITLE_T[2] - .05; img = garden(4, 1230).copy(); X = 540; hop = hop_arc(t, [.25, TITLE_T[1], gr, TITLE_T[6]], .4, 50); h = 440 * eb(t, gr, .7); l = Lay((300, 380, 800, 960)); l.ell(X, 905, 232, 40, SOIL)
    if h > 4: vine(l, X, 900, h, 22, 26, 150, tuple(eb(t, TITLE_T[4] + .15 * j, .3) for j in range(3)), t=t)
    l.flush(img)
    if t < gr: put(img, bean("open" if t > .12 else "open", int(400 + 26 * pulse(t, [.25, TITLE_T[0], TITLE_T[1]], .3))), X, 745 - hop * .6, 5 * math.sin(t * 6))
    bigpot(img, X, 890, .92); pip(img, t, 190, 1230, .94, flip=120 if t > .2 else 80, lift=hop, joy=t > gr); bun(img, t, 920, 1230, 1.0, arms="up", hop=hop); twinkles(img, t, gr, (280, 420, 820, 860), 14, 1.3, 5); confetti(img, t, TITLE_T[6], 1.6, 28, 4, 440); d = ImageDraw.Draw(img)
    if t < P: big_word(d, (540, 130), "WHAT WILL", 180, YEL); big_word(d, (540, 310), "GROW?", 210, AQUA)
    else:
        z = ease_back(min(1, (t - P) / .35)); big_word(d, (540, 120), "SEVEN DAYS!", int(180 * z), YEL)
        if t > gr: big_word(d, (540, 280), "Grow a Bean with Pip!", int(100 * eb(t, gr)), WHITE)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 62); return img
def scene_outro(t):
    ts = out_t(); wh = wi("outro", 1, 3); gw = wi("outro", 0, 3)
    if t < END_T:                                          # Pip rides a giant beanstalk leaf, one step higher for every day
        k = sum(eb(t, x, .4) for x in ts) + .3 * mix(t, gw, .4) + 1.2 * mix(t, wh, .8); off = 215 * k; sky = min(1, off / 1500); img = panned(4, 1150, off); d = ImageDraw.Draw(img); rng = random.Random(5)
        for j in range(9): cloud(d, rng.uniform(80, 1000), 300 - 260 * j + off * .9, rng.uniform(.8, 1.4)) if -100 < 300 - 260 * j + off * .9 < 1300 else None
        l = Lay((160, 380, 920, 1300)); sx = lambda y: 540 + 34 * math.sin((y - off) / 170); pts = [(sx(y), y) for y in range(900, min(1301, int(1160 + off)), 25)]; l.line(pts, 54, STEM_D); l.line(pts, 42, STEM); tags = []
        for j in range(12):
            y = 865 - 215 * j + off
            if 930 < y < 1300: s = 1 if j % 2 else -1; leaf(l, sx(y), y, -14 if s > 0 else 194, 300, .36); tags.append((j, sx(y) + s * 160, y + s * 0 - 38))
        leaf(l, 540, 912, 172, 270, .30); leaf(l, 540, 912, 8, 270, .30); l.flush(img); d = ImageDraw.Draw(img); [outlined(d, (x, y), DAYS[j][:3].upper(), font(64, True), DAYC[j], stroke=WHITE, sw=8, anchor="mm") for j, x, y in tags if j < 7]
        wob = 12 * math.sin(t * 10) * (t > wh); hop = hop_arc(t, ts + [gw, wh], .36, 54); pip(img, t, 540, 905, .98, flip=120 if t > gw else wave_flip(t), lift=hop, joy=t > wh or gw < t < ts[3], lean=wob, no_shadow=True); chk(img, t, 330, 890, .95, wing=True, hop=hop); bun(img, t, 770, 895, .74, arms="up", hop=hop)
        now = max([j for j in range(7) if t >= ts[j]] or [-1])
        if now >= 0 and not (t > gw and now == 2 or t > wh): big_word(d, (540, 330), DAYS[now] if now < 5 else "Weekend", int(170 * eb(t, ts[min(now, 5)], .2)), DAYC[now])
        if now == 2 and t > gw: big_word(d, (540, 330), "GROW!", int(210 * eb(t, gw, .25)), LF_L)
        if t > wh: big_word(d, (540, 330), "WHOA!", int(230 * eb(t, wh, .25)), YEL); confetti(img, t, wh, 2.2, 36, 8, 460)
        headline(img, "SEVEN DAYS!", "Sing the week with Pip", YEL, 1); return img
    img = vgrad((90, 176, 250), (232, 246, 255)).convert("RGBA"); sunface(img, 850, 560, 105, t); d = ImageDraw.Draw(img); [cloud(d, x, y, s, (246, 251, 255)) for x, y, s in ((170, 560, 1.0), (560, 520, .7))]; [cloud(d, x, 1230, 2.6) for x in (120, 440, 760, 1030)]; d.rectangle([0, 1270, W, H], fill=WHITE); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4))
    bun(img, t, 200, 1200, 1.05, arms="up", hop=hy); pip(img, t, 540, 1220, 1.2, flip=wave_flip(t), lift=hy, joy=True); chk(img, t, 880, 1200, 1.4, wing=True, hop=hy); hearts_up(img, t, END_T + .2, 540, 760, 2.4, 9, 5); d = ImageDraw.Draw(img)
    big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 325), "What day is it today?", font(int(76 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "dig": dig, "roots": rootsc, "climb": climb, "bloom": bloom}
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

