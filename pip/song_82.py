"""Sing with Pip #82 — "Funny Faces! Copy Pip!" — original COPY-ME sing-along in a photo booth.
V1 PUFFY CHEEKS (pufferfish, POP + whizz); V2 TONGUE + WINK (puppy, tongue touches nose); V3 BIG EYES (bushbaby, look up / down / side, BOO!);
V4 GRUMPY BEAR (scrunched nose, messy wig, a smile grows with the flowers); outro = photo strip, then the photo book.
NEW photo booth: striped curtain opens on every verse, 3-2-1 viewfinder, flash, and a paper PHOTO STRIP on the booth wall fills up.
Original rhyme + tune (E major, 74 BPM "wind-up clown swing": plucked bass, finger snaps, off-beat reeds; bubble marimba / kazoo / theremin / bassoon).
Pip's sprite is identical to video #1; funny faces are overlays on top of it.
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
THEMES = ["puff", "tongue", "eyes", "bear"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (E-C#m | F#m-B | A-Am | B-E)
MEL = [["E5", "Ab5", "E5", "B4", "Db5", "E5", "Ab4"], ["A4", "Gb4", "A4", "Db5", "B4", "Eb5", "Gb5"],
       ["E5", "Db5", "A4", "C5", "E5", "C5", "A4"], ["B4", "Eb5", "Gb5", "A5", "Ab5", "Gb5", "E5"]]
MO = [["Db5", "E5", "A5", "Ab5", "Gb5", "E5", "Ab5"], ["A5", "Gb5", "E5", "Gb5", "B5", "Eb5", "E5"]]
P3 = "Three, two, one, now hold that pose!"
VERSES = [
    ("puff", ["Puff your cheeks up, big and round,", "Like a fish with-out a sound!", P3, "Pop! And out the big puff goes!"]),
    ("tongue", ["Stick your tongue out, long and pink,", "One eye shut, now wink, wink, wink!", P3, "Can your tongue tip touch your nose?"]),
    ("eyes", ["Make your eyes go big and wide,", "Look up, look down, side to side!", P3, "Boo! Sur-prise from head to toes!"]),
    ("bear", ["Scrunch your nose up, grump-y bear,", "Shake your mess-y, mess-y hair!", P3, "Now a smile, and there it grows!"]),
]
OUTRO = ["See our fac-es! Take a look!", "Stick them in our pho-to book!"]
TITLE_WORDS = ["Funny", "Faces!", "Copy", "Pip!"]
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

SCENES = [("intro", 0, 2), ("puff", 2, 6), ("tongue", 6, 10), ("eyes", 10, 14), ("bear", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 2.4, 3.0]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def snap_t(k): return wi(THEMES[k], 2, 6)                       # CLICK on "pose"
END_T = 21 * BAR

def sfx_events():
    ev = [(.02, ("up", 0)), (.33, ("boing", 0)), (.62, ("squeak", 0)), (TITLE_T[1], ("shutter", 0)), (TITLE_T[-1], ("tada", 0))]
    for k, th in enumerate(THEMES):
        ev += [(lt(th, 0) - .1, ("whoosh", k % 2)), (snap_t(k), ("shutter", 0)), (snap_t(k) + .12, ("tada", 0)), (snap_t(k) + .75, ("pop", 2))] + [(wi(th, 2, j), ("beep", j)) for j in range(3)]
    p, g, e, b = THEMES
    ev += [(wi(p, 0, 0), ("up", 0)), (wi(p, 0, 4), ("up", 1)), (wi(p, 1, 2), ("bubble", 0)), (wi(p, 1, 3), ("bubble", 2)), (wi(p, 3, 0), ("burst", 0)), (wi(p, 3, 1), ("rasp", 0)), (wi(p, 3, 6), ("boing", 1))]
    ev += [(wi(g, 0, 2), ("squeak", 0)), (wi(g, 0, 4), ("up", 0))] + [(wi(g, 1, j), ("ding", 2 * j - 4)) for j in (4, 5, 6)] + [(wi(g, 3, 2), ("up", 0)), (wi(g, 3, 6), ("ding", 7)), (wi(g, 3, 6) + .1, ("squeak", 1))]
    ev += [(wi(e, 0, 4), ("boing", 0)), (wi(e, 0, 6), ("boing", 1)), (wi(e, 1, 1), ("up", 0)), (wi(e, 1, 3), ("down", 0)), (wi(e, 1, 4), ("squeak", 0)), (wi(e, 1, 6), ("squeak", 1)), (wi(e, 3, 0), ("burst", 0)), (wi(e, 3, 3), ("ding", 5)), (wi(e, 3, 5), ("ding", 2))]
    ev += [(wi(b, 0, 0), ("growl", 0)), (wi(b, 0, 4), ("growl", 1))] + [(wi(b, 1, 0) + .2 * j, ("shake", 0)) for j in range(9)] + [(wi(b, 3, 2), ("shine", 0)), (wi(b, 3, 4), ("up", 0)), (wi(b, 3, 6), ("up", 1))]
    ev += [(wi("outro", 0, 0), ("whoosh", 0)), (wi("outro", 0, 5), ("ding", 4))] + [(wi("outro", 1, j), ("pop", q)) for q, j in enumerate((0, 2, 4, 5))] + [(wi("outro", 1, 5) + .5, ("tada", 0)), (END_T, ("tada", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 4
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
    def bass(m, d=.42): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(4 * np.pi * f * t) * np.exp(-t * 10) + .25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 18)) * np.exp(-t * 6) * env(t, d, .004)
    @functools.lru_cache(None)
    def reed(m, d=.13):                                  # soft clarinet-like stab (odd harmonics)
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.5 for h in (1, 3, 5, 7)) * env(t, d, .012, .05)
    @functools.lru_cache(None)
    def mar(m, d=.5): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(8 * np.pi * f * t) * np.exp(-t * 30)) * np.exp(-t * 9) * env(t, d, .002)
    @functools.lru_cache(None)
    def kazoo(m, d):
        t = T(d); f = midi_f(m) * (1 + .012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        return sum(np.sin(ph * h) * math.exp(-((midi_f(m) * h - 1300) / 900) ** 2) for h in range(1, 12)) * env(t, d, .02, .05)
    @functools.lru_cache(None)
    def ther(m, d): t = T(d); f = midi_f(m) * (1 + .018 * np.sin(2 * np.pi * 6 * t) - .08 * np.exp(-t * 14)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .15 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(t, d, .06, .1)
    @functools.lru_cache(None)
    def bsn(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * a for h, a in ((1, .7), (2, 1), (3, .8), (4, .45), (5, .25), (6, .12))) * env(t, d, .015, .06) * .5
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(56 + 70 * np.exp(-t * 40)) / SR) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def snap(): t = T(.09); return noise(.09, 1700, 3600, 61) * np.exp(-t * 70) + .4 * np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def brush(): t = T(.09); return noise(.09, 4000, 10000, 8) * np.sin(np.pi * t / .09) ** 2
    @functools.lru_cache(None)
    def ratchet(): t = T(.02); return noise(.02, 1800, 6000, 5) * np.exp(-t * 200)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"E": (64, 68, 71), "C#m": (61, 64, 68), "F#m": (61, 66, 69), "B7": (63, 66, 69), "A": (61, 64, 69), "Am": (60, 64, 69)}
    ROOT = {"E": 40, "C#m": 49, "F#m": 42, "B7": 47, "A": 45, "Am": 45}
    V = [["E", "C#m"], ["F#m", "B7"], ["A", "Am"], ["B7", "E"]]
    bars = [["E", "A"], ["F#m", "B7"]] + V * 4 + [["A", "E"], ["F#m", "B7"], ["Am", "B7"], ["E"]]
    SW = 2 / 3                                             # swung off-beat
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((52, 59, 64, 68, 71, 76)): add(mar(m + 12, .9), t0 + j * .05, .14); add(reed(m, .9), t0 + .3, .03)
            add(bass(40, 1.2), t0, .35); add(kick(), t0, .5); add(bell(100), t0 + .35, .06); continue
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half
            if role == 2:                                  # countdown: music tiptoes, wind-up clock clicks, then a held chord
                if ci == 0:
                    for q in (0, 1): add(bass(r), h0 + q * Q, .3); [add(ratchet(), h0 + (q + j / 4) * Q, .16) for j in range(4)]
                else:
                    for j in range(12): add(reed(cv[j % 3] + (12 if j % 6 > 2 else 0), .1), h0 + j * Q / 6, .02 + .003 * j)
                    add(bass(r, .8), h0, .3)
                continue
            add(bass(r), h0, .34); add(bass(r + 7 if r < 45 else r - 5), h0 + Q, .28); add(bass(r + (3 if ch in ("C#m", "F#m", "Am") else 4)), h0 + (1 + SW) * Q, .15)
            for q in (0, 1):
                for j, m in enumerate(cv): add(reed(m), h0 + (q + SW) * Q, .035); add(reed(m, .08), h0 + (q + .5 * SW) * Q, .012)
            seq = (0, 1, 2, 1)
            for j in range(4):
                x = h0 + (j // 2 + SW * (j % 2)) * Q; m = cv[seq[j]] + 12
                if vi == 0: add(mar(m), x, .1); add(mar(m + 12, .2), x + .08, .04)
                elif vi == 1: add(kazoo(m, .2), x, .035)
                elif vi == 3: add(bsn(m - 24, .2), x, .07)
                elif vi is None: add(mar(m), x, .06); add(kazoo(m, .18), x, .015)
            if vi == 2: add(ther(cv[2] + 12, half * .95), h0, .045); add(bell(cv[ci] + 24, .5), h0 + Q, .04)
            if vi == 3: add(kick(), h0 + SW * Q, .2)
        if role != 2:
            for q, g in ((0, .45), (2, .45), (2 + SW, .18)): add(kick(), t0 + q * Q, g)
            for q in (1, 3): add(snap(), t0 + q * Q, .2)
            for q in range(4): add(brush(), t0 + q * Q, .04); add(brush(), t0 + (q + SW) * Q, .06)
    for L in LINES:
        for k, m in enumerate(L["mel"]): x = L["bar"] * BAR + k * E * L["span"]; add(mar(N[m], .6), x, .24 if with_lead else .11); add(reed(N[m], .28), x, .1 if with_lead else .035)
    for k, m in enumerate(("E5", "Ab5", "B5", "E6")): add(bell(N[m]), TITLE_T[k] + .02, .09)
    SC = [64, 66, 68, 71, 73, 76, 78, 80, 83, 85, 88, 90, 92]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.5); add(noise(.5, 500, 3500, 20 + a) * np.sin(np.pi * t / .5) ** 2, max(0, st), .08)
        elif kind == "shutter": [add(noise(.04, 1500, 8000, 44 + j) * np.exp(-T(.04) * 80), st + .08 * j, .3) for j in range(2)]
        elif kind == "beep": t = T(.13); add(np.sin(2 * np.pi * (880 if a < 2 else 1180) * t) * env(t, .13, .005, .04), st, .07)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .05) for j in range(7)]
        elif kind == "bubble": [add(slide(.08, 350 + 120 * j, 800 + 160 * j), st + .11 * j, .07) for j in range(4)]
        elif kind == "burst": t = T(.12); add(noise(.12, 500, 6000, 33) * np.exp(-t * 45), st, .3); add(slide(.1, 900, 300), st, .1)
        elif kind == "rasp":                               # balloon whizz: buzzing pitch that wobbles down
            t = T(1.5); f = 420 * 2 ** (-t * .9) * (1 + .25 * np.sin(2 * np.pi * 3.1 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
            add(sum(np.sin(ph * h) / h for h in range(1, 7)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * t))) * env(t, 1.5, .02, .3), st, .05)
        elif kind == "squeak": t = T(.16); add(np.sin(2 * np.pi * np.cumsum(900 + 500 * a + 500 * np.sin(np.pi * t / .16)) / SR) * np.sin(np.pi * t / .16), st, .07)
        elif kind == "growl": t = T(.45); f = 95 + 12 * np.sin(2 * np.pi * 23 * t); ph = 2 * np.pi * np.cumsum(f) / SR; add(sum(np.sin(ph * h) / h ** .7 for h in range(1, 8)) * np.sin(np.pi * t / .45), st, .05)
        elif kind == "shake": add(brush(), st, .22)
        elif kind == "down": add(slide(.4, 800, 300), st, .05)
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .1)
        elif kind == "up": add(slide(.45, 340 + 120 * a, 1000 + 200 * a), st, .05)
        elif kind == "ding": add(bell(SC[a] + 12, 1.0), st, .08)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .07) for j, m in enumerate((64, 68, 71, 76, 80))]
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



# ---------------------------------------------------------------- funny faces: overlays on the unchanged sprite (sprite units, cx = 190)
def E_(d, s, x, y, rx, ry, col): ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)
def RR(d, s, x0, y0, x1, y1, r, col, **kw): d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=col, **kw)
def thick(d, s, pts, w, col):
    d.line([(x * s, y * s) for x, y in pts], fill=col, width=int(w * s), joint="curve")
    for x, y in (pts[0], pts[-1]): E_(d, s, x, y, w / 2, w / 2, col)
def face_eye(d, s, side, ex, f):
    """f = (kind, q, a, b); returns True when the eye was drawn here."""
    kind, q, a, b = f
    if kind == "tongue" and a and side == 1:                 # wink
        d.arc([(ex - 24) * s, 118 * s, (ex + 24) * s, 156 * s], 200, 340, fill=NAVY, width=9 * s); return True
    if kind == "wide":
        R = 24 + 16 * q; E_(d, s, ex + side * 8 * q, 126, R + 6, R + 6, NAVY); E_(d, s, ex + side * 8 * q, 126, R, R, WHITE); x, y, r = ex + side * 8 * q + a * 17 * q, 126 + b * 17 * q, 24
        E_(d, s, x, y, r, r, NAVY); E_(d, s, x + 5, y - 8, 8, 8, WHITE); E_(d, s, x - 8, y + 10, 4, 4, WHITE); return True
    if kind == "scrunch" and q > .5:                         # squeezed eyes > <
        thick(d, s, [(ex + side * 20, 112), (ex - side * 16, 130), (ex + side * 20, 148)], 9, NAVY); return True
    return False
def face_mouth(d, s, cx, f, mouth):
    kind, q, a, b = f; BP, TG = (255, 160, 180), (255, 104, 140)
    if kind == "puff":
        for sd in (-1, 1):
            r = 16 + 34 * q; x = cx + sd * (64 + 20 * q); E_(d, s, x, 176, r + 4, r + 2, (236, 122, 150)); E_(d, s, x, 176, r, r - 2, BP); E_(d, s, x - r * .3, 176 - r * .38, r * .24, r * .16, (255, 214, 224))
        z = 1 - .35 * q; poly(d, s, [(cx - 26 * z, 164), (cx + 26 * z, 164), (cx, 164 + 32 * z)], fill=ORANGE); return True
    if kind == "tongue":
        E_(d, s, cx, 186, 27, 19, (170, 40, 60)); poly(d, s, [(cx - 24, 200), (cx + 24, 200), (cx, 218)], fill=ORANGE)
        if b > 0:                                            # tongue tip curls round and up to the nose (top of the beak)
            pts = bez((cx, 192), (cx + 10, 250), (cx + 88, 236), (cx + 62, 186), 14) + bez((cx + 62, 186), (cx + 50, 150), (cx + 26, 142), (cx + 10, 154), 12)[1:]; n = max(3, int(len(pts) * b)); poly(d, s, [(cx - 30, 160), (cx + 30, 160), (cx, 180)], fill=ORANGE); thick(d, s, pts[:n], 28, (226, 72, 112)); thick(d, s, pts[:n], 22, TG)
        else:
            L = 12 + 66 * q; tip = (cx + 16 * math.sin(a * 0 + q * 9) * q, 190 + L); thick(d, s, [(cx, 190), (cx, 190 + L * .5), tip], 38, (226, 72, 112)); thick(d, s, [(cx, 190), (cx, 190 + L * .5), tip], 32, TG); thick(d, s, [(cx, 194), (cx, 190 + L * .5), lerp((cx, 190 + L * .5), tip, .6)], 4, (226, 72, 112)); poly(d, s, [(cx - 27, 160), (cx + 27, 160), (cx, 181)], fill=ORANGE)
        return True
    if kind == "wide":
        r = 11 + 9 * q; E_(d, s, cx, 194, r + 8, r + 9, ORANGE); E_(d, s, cx, 195, r, r + 2, (170, 40, 60)); poly(d, s, [(cx - 22, 166), (cx + 22, 166), (cx, 182)], fill=ORANGE); return True
    if kind == "scrunch":
        for sd in (-1, 1):
            thick(d, s, [(cx + sd * 74, 82 + 4 * q), (cx + sd * 16, 88 + 14 * q)], 12, NAVY); E_(d, s, cx + sd * 68, 172, 22, 15, (255, 96, 96))
            for j in range(2): thick(d, s, [(cx + sd * 8, 146 - 11 * j), (cx + sd * 22, 140 - 11 * j)], 5, (170, 176, 205))
        poly(d, s, [(cx - 30, 158), (cx + 30, 158), (cx, 182)], fill=ORANGE); thick(d, s, [(cx - 34 + 11.3 * j, 200 + (7 if j % 2 else -5)) for j in range(7)], 7, NAVY); return True
    if kind == "grin":
        pts = [(cx - 46 * q - 8, 178)] + [(cx + (46 * q + 8) * math.cos(v), 178 + (40 * q + 6) * math.sin(v)) for v in (math.pi - math.pi * j / 20 for j in range(21))]; poly(d, s, pts, fill=(170, 40, 60)); E_(d, s, cx, 178 + 28 * q, 22 * q + 2, 10 * q + 1, TG); poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 184)], fill=ORANGE); return True
    return False
def qz(v, n=16): return round(max(0, v) * n) / n
@functools.lru_cache(None)
def wig():                                                  # messy bear wig with ears (a photo-booth prop)
    def f(d, s):
        B, L_ = (150, 96, 56), (196, 136, 84)
        for sd in (-1, 1): E_(d, s, 200 + sd * 118, 96, 44, 44, B); E_(d, s, 200 + sd * 118, 98, 24, 24, (255, 178, 170))
        rng = random.Random(4)
        for j in range(17):
            a = math.pi + math.pi * j / 16; x, y = 200 + 120 * math.cos(a), 200 + 105 * math.sin(a); r = rng.uniform(52, 84); a2 = a + rng.uniform(-.35, .35); poly(d, s, [(x + 26 * math.sin(a), y - 26 * math.cos(a)), (x + r * math.cos(a2), y + r * math.sin(a2)), (x - 26 * math.sin(a), y + 26 * math.cos(a))], fill=B)
        poly(d, s, [(200 + 128 * math.cos(a), 204 + 118 * math.sin(a)) for a in (math.pi + math.pi * j / 30 for j in range(31))] + [(200 + 104 * math.cos(a), 204 + 74 * math.sin(a)) for a in (2 * math.pi - math.pi * j / 30 for j in range(31))], fill=B)
        for j in range(5): x = 130 + 35 * j; thick(d, s, [(x, 128 - 14 * math.sin(math.pi * j / 4)), (x + 14 * (-1) ** j, 96 - 14 * math.sin(math.pi * j / 4))], 7, L_)
    return aa_layer((800, 480), lambda d, s: f(d, s * 2), 2)
def big_pip(img, t, x=650, s=2.0, face=None, flip=20, joy=False, tilt=0, lift=0, bob=12, wigq=0, fy=750, mouth=None, dy=0):
    """Pip from the photo booth: his face stays at height fy whatever the size; dy pushes him down behind the counter."""
    bb = -abs(math.sin(math.pi * beat_info(t)[0])) * bob; m = (lambda lo: lo is not None and t - lo < .16)(last_onset(t)) if mouth is None else mouth
    bottom = fy + 290 * s + bb - lift + dy; k = 2 if s <= 2.1 else 3
    if face: face = (face[0], qz(face[1]), qz(face[2] + 2, 8) - 2 if face[0] == "wide" else face[2], qz(face[3] + 2, 8) - 2 if face[0] == "wide" else qz(face[3], 26))
    sp = pip_sprite(int(flip), m and not face, (t % 3.7) < .12 and not face, joy, k, None, None, face)
    if wigq > 0:
        sp = sp.copy(); w0 = wig(); ww = w0.resize((int(320 * k), int(192 * k)), Image.LANCZOS); cv = Image.new("RGBA", (sp.width, sp.height + 80 * k), (0, 0, 0, 0)); cv.alpha_composite(sp, (0, 80 * k)); comp(cv, ww, (190 - 160) * k, (80 - 38) * k - 700 * (1 - wigq)); sp = cv
    sp = sp.resize((int(sp.width * s / k), int(sp.height * s / k)), Image.LANCZOS)
    if tilt: h0 = sp.height; sp = sp.rotate(tilt, resample=Image.BICUBIC, expand=True); comp(img, sp, x - sp.width / 2, bottom - h0 / 2 - sp.height / 2)
    else: comp(img, sp, x - sp.width / 2, bottom - sp.height)

# ---------------------------------------------------------------- anti-aliased layer in screen coordinates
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

# ---------------------------------------------------------------- guests who copy the face (original simple designs)
def eye(l, x, y, r, gx=0, gy=0, c=INK): l.ell(x, y, r, r, c); l.ell(x + r * .25, y - r * .32, r * .34, r * .34, WHITE)
def g_fish(img, t, x, y, q=0, ang=0):                       # pufferfish: small and flat -> round ball with little spikes
    R = 74 + 58 * q; l = Lay((0, 0, 420, 420)); X = Y = 210; C, D_ = (255, 190, 70), (240, 150, 50)
    for j in range(16): a = j * math.pi / 8 + .2; l.poly([(X + R * math.cos(a - .1), Y + R * math.sin(a - .1)), (X + (R + 8 + 24 * q) * math.cos(a), Y + (R + 8 + 24 * q) * math.sin(a)), (X + R * math.cos(a + .1), Y + R * math.sin(a + .1))], D_)
    w = 10 * math.sin(t * 12)
    for sd in (-1, 1): l.poly([(X + sd * R * .85, Y - 6), (X + sd * (R + 46), Y - 34 + w), (X + sd * (R + 46), Y + 34 + w)], (255, 130, 90))
    l.ell(X, Y, R, R * (.86 + .14 * q), C); l.ell(X, Y + R * .42, R * .68, R * .46, (255, 240, 200))
    for sx, sy in ((-.5, -.55), (.1, -.7), (.55, -.5)): l.ell(X + sx * R, Y + sy * R, R * .12, R * .08, D_)
    for sd in (-1, 1): l.ell(X + sd * R * .42, Y - R * .14, 25, 27, WHITE); eye(l, X + sd * R * .42, Y - R * .14, 18); l.ell(X + sd * R * .68, Y + R * .22, 14 + 12 * q, 10 + 8 * q, (255, 140, 130))
    l.ell(X, Y + R * .26, 13, 12, (220, 90, 80)); l.ell(X, Y + R * .26, 6, 6, (130, 40, 50)); sp = l.im.resize((420, 420), Image.LANCZOS)
    put(img, sp, x, y, ang)
def g_pup(img, t, x, y, q=0, wink=False, up=0):
    l = Lay((0, 0, 420, 420)); X, Y = 210, 210; C, D_ = (240, 200, 150), (150, 98, 66); w = 8 * math.sin(t * 7)
    l.ell(X, Y + 170, 88, 90, C); l.ell(X, Y + 180, 52, 74, (255, 244, 226)); l.ell(X, Y, 112, 104, C); l.ell(X + 46, Y - 24, 42, 44, D_)
    for sd in (-1, 1): l.poly([(X + sd * 70, Y - 86), (X + sd * 112, Y - 70), (X + sd * (140 + w), Y + 56), (X + sd * (104 + w), Y + 74), (X + sd * 84, Y - 6)], D_); l.ell(X + sd * (122 + w), Y + 58, 21, 21, D_)
    l.ell(X, Y + 40, 58, 44, (255, 244, 226))
    if q > 0: l.ell(X, Y + 58, 24, 18, (160, 50, 70)); L = 20 + 52 * q; sw = 10 * math.sin(t * 8); l.line([(X, Y + 60), (X + sw, Y + 60 + L)], 34, (255, 112, 146)); l.line([(X, Y + 64), (X + sw * .6, Y + 50 + L)], 4, (226, 72, 112))
    else: l.arc(X - 14, Y + 46, 14, 0, 180, 6, INK); l.arc(X + 14, Y + 46, 14, 0, 180, 6, INK)
    eye(l, X - 42, Y - 18, 18)
    if wink: l.arc(X + 44, Y - 12, 18, 200, 340, 8, WHITE)
    else: eye(l, X + 44, Y - 18, 18)
    l.ell(X, Y + 18, 25, 18, INK); l.ell(X - 7, Y + 12, 8, 5, (150, 130, 160)); put(img, l.im.resize((420, 420), Image.LANCZOS), x, y)
def g_bush(img, t, x, y, q=0, gx=0, gy=0, boo=False):        # bushbaby: enormous eyes and ears
    l = Lay((0, 0, 460, 460)); X, Y = 230, 230; C, D_ = (170, 140, 200), (128, 98, 164); w = 6 * math.sin(t * 6)
    l.ell(X, Y + 175, 78, 92, C); l.ell(X, Y + 185, 46, 72, (238, 226, 246))
    for sd in (-1, 1): l.ell(X + sd * (116 + w * .3), Y - 72 - w, 54, 70, D_); l.ell(X + sd * (116 + w * .3), Y - 68 - w, 33, 48, (255, 176, 190))
    l.ell(X, Y, 122, 102, C); l.ell(X, Y + 48, 52, 36, (238, 226, 246)); R = 34 + 20 * q
    for sd in (-1, 1): l.ell(X + sd * 58, Y - 6, R + 6, R + 6, D_); l.ell(X + sd * 58, Y - 6, R, R, (255, 196, 70)); l.ell(X + sd * 58 + gx * R * .38, Y - 6 + gy * R * .38, R * .52, R * .52, INK); l.ell(X + sd * 58 + gx * R * .38 + 7, Y - 14 + gy * R * .38, 8, 8, WHITE)
    l.ell(X, Y + 34, 12, 9, (90, 60, 100)); r = 16 if boo else 9; l.ell(X, Y + 62, r, r * 1.1, (150, 50, 80)); put(img, l.im.resize((460, 460), Image.LANCZOS), x, y)
def g_bear(img, t, x, y, q=0, smile=0, ang=0):
    l = Lay((0, 0, 460, 460)); X, Y = 230, 240; C, D_ = (156, 104, 66), (118, 74, 44); w = 5 * math.sin(t * 5)
    l.ell(X, Y + 170, 104, 92, C); l.ell(X, Y + 184, 62, 72, (222, 178, 130))
    for sd in (-1, 1): l.ell(X + sd * 92, Y - 84, 38, 38, C); l.ell(X + sd * 92, Y - 82, 21, 21, (255, 176, 160))
    l.ell(X, Y, 126, 108, C); rng = random.Random(8)
    for j in range(11): a = -math.pi / 2 + (j - 5) * .2; r = rng.uniform(28, 74) * (1 - .35 * smile); a2 = a + rng.uniform(-.4, .4) + .03 * w; bx, by = X + 116 * math.cos(a), Y + 98 * math.sin(a); l.poly([(bx - 20, by + 16), (bx + r * math.cos(a2), by + r * math.sin(a2)), (bx + 20, by + 16)], D_)
    l.ell(X, Y + 42, 60, 46, (222, 178, 130)); l.ell(X, Y + 18, 24, 17, INK); l.ell(X - 7, Y + 12, 8, 5, (150, 130, 150))
    for sd in (-1, 1):
        if smile > .5: l.arc(X + sd * 50, Y - 14, 17, 200, 340, 8, INK); l.ell(X + sd * 82, Y + 22, 18, 13, (255, 140, 130))
        else: eye(l, X + sd * 50, Y - 18, 15); l.line([(X + sd * 80, Y - 56), (X + sd * 24, Y - 40)], 13, D_); q > .3 and [l.line([(X + sd * 8, Y - 6 - 13 * j), (X + sd * 24, Y - 12 - 13 * j)], 5, D_) for j in range(2)]
    if smile > .5: l.poly([(X + 36 * math.cos(a), Y + 48 + 30 * math.sin(a)) for a in (math.pi * j / 20 for j in range(21))], (150, 40, 60)); l.ell(X, Y + 68, 16, 8, (255, 120, 140))
    else: l.line([(X - 30 + 10 * j, Y + 62 + (6 if j % 2 else -4)) for j in range(7)], 7, INK)
    put(img, l.im.resize((460, 460), Image.LANCZOS), x, y, ang)

# ---------------------------------------------------------------- photo booth
WX0, WY0, WX1, WY1 = 214, 268, 1064, 1246                    # the booth window
BOOTH = [((40, 150, 200), (24, 104, 160)), ((236, 88, 130), (190, 52, 96)), ((250, 160, 40), (214, 112, 20)), ((60, 160, 110), (34, 116, 78))]
CURT = [((255, 112, 100), (255, 238, 214)), ((90, 200, 200), (255, 250, 232)), ((120, 96, 214), (236, 228, 255)), ((255, 206, 70), (255, 248, 220))]
@functools.lru_cache(None)
def backdrop(k):
    l = Lay()
    if k == 0:
        g = vgrad((70, 200, 230), (20, 110, 190)).convert("RGBA"); rng = random.Random(2)
        for x in (300, 560, 860): l.poly([(x - 40, 240), (x + 60, 240), (x + 260, 1250), (x - 60, 1250)], (255, 255, 255, 26))
        for x, h_, c in ((250, 330, (30, 160, 130)), (330, 230, (60, 190, 140)), (985, 380, (30, 160, 130)), (1040, 260, (60, 190, 140))): l.line([(x + 18 * math.sin(j * .9), 1250 - h_ * j / 14) for j in range(15)], 26, c)
        for x, y, r, c in ((880, 1230, 90, (255, 130, 150)), (780, 1245, 60, (255, 170, 110)), (440, 1240, 60, (190, 130, 240))): l.ell(x, y, r, r * .8, c); [l.ell(x + r * .5 * math.cos(a), y - r * .4 + r * .3 * math.sin(a), 8, 8, lighter(c, 40)) for a in (0, 1.2, 2.4, 3.6, 4.8)]
        for _ in range(26): r = rng.uniform(6, 20); x, y = rng.uniform(230, 1050), rng.uniform(280, 1100); l.ell(x, y, r, r, (255, 255, 255, 70)); l.ell(x - r * .3, y - r * .3, r * .25, r * .25, (255, 255, 255, 170))
    elif k == 1:
        g = Image.new("RGBA", (W, H), (255, 206, 222, 255)); [l.poly([(x, 240), (x + 80, 240), (x - 420, 1260), (x - 500, 1260)], (255, 232, 238)) for x in range(200, 1700, 160)]; rng = random.Random(3)
        for x, y, r, c in ((300, 420, 34, (255, 130, 170)), (980, 380, 40, (255, 170, 90)), (990, 720, 26, (120, 200, 230)), (270, 700, 26, (255, 170, 90)), (560, 330, 24, (120, 200, 230)), (980, 1060, 34, (255, 130, 170))): l.poly(star_pts(x, y, r + 8, .55, r), WHITE); l.poly(star_pts(x, y, r, .55, r), c)
    elif k == 2:
        g = Image.new("RGBA", (W, H), (255, 214, 90, 255)); [l.poly([(640, 740), (640 + 1300 * math.cos(a), 740 + 1300 * math.sin(a)), (640 + 1300 * math.cos(a + .131), 740 + 1300 * math.sin(a + .131))], (255, 232, 150)) for a in (j * math.pi / 12 for j in range(24))]
    else:
        g = vgrad((190, 234, 200), (120, 200, 140)).convert("RGBA"); [(l.rr(x - 15 * q, 1000, x + 15 * q, 1250, 6, (130, 90, 60)), [l.poly([(x - (150 - 26 * j) * q, 1090 - 150 * j * q), (x, 1090 - (150 * j + 260) * q), (x + (150 - 26 * j) * q, 1090 - 150 * j * q)], c if j % 2 else darker(c, 14)) for j in range(4)]) for x, q, c in ((420, .7, (96, 180, 130)), (900, .75, (96, 180, 130)), (255, 1.0, (54, 146, 100)), (1040, 1.05, (54, 146, 100)))]; l.ell(640, 1300, 640, 150, (90, 176, 100))
    l.flush(g); return g
@functools.lru_cache(None)
def front(k):                                               # booth wall with a hole for the window; covers everything outside it
    a, b = BOOTH[k]; l = Lay(); l.rr(-40, -40, W + 40, H + 40, 0, a); l.rr(0, WY1, W, H, 0, b); l.rr(-40, WY1 - 4, W + 40, WY1 + 26, 13, lighter(a, 50))
    for y in range(40, 240, 1): pass
    l.rr(16, 14, W - 16, 244, 40, b); l.rr(WX0 - 16, WY0 - 16, WX1 + 14, WY1 + 60, 50, (255, 244, 220)); l.rr(0, WY1 + 6, W, WY1 + 500, 0, b); l.rr(-40, WY1 - 6, W + 40, WY1 + 24, 12, lighter(a, 60))
    l.rr(60, 1580, 330, 1760, 34, a); [l.ell(x, 1670, 34, 34, darker(b, 20)) or l.ell(x, 1664, 32, 32, c) for x, c in ((130, RED), (260, YEL))]; l.rr(400, 1590, 680, 1750, 34, a); l.rr(440, 1650, 640, 1678, 12, darker(b, 60)); l.rr(750, 1580, 1020, 1760, 34, a); l.poly(star_pts(885, 1672, 64, .5), YEL)
    im = l.im; ImageDraw.Draw(im).rounded_rectangle([WX0 * 2, WY0 * 2, WX1 * 2, (WY1 - 6) * 2 - 1], 72, fill=(0, 0, 0, 0)); ImageDraw.Draw(im).rectangle([WX0 * 2, (WY1 - 100) * 2, WX1 * 2, (WY1 - 6) * 2 - 1], fill=(0, 0, 0, 0))
    return im.resize((W, H), Image.BOX)
def curtain(img, k, q):                                     # q = 0 closed, 1 open (bunched at the sides)
    if q >= 1: q = 1
    a, b = CURT[k]; l = Lay((WX0 - 20, WY0 - 20, WX1 + 20, WY1 + 10)); hw = (WX1 - WX0) / 2; ww = hw * (1 - .93 * q) + 4; n = 4
    for sd in (0, 1):
        for j in range(n * 2):
            x0 = ww * j / (n * 2); x1 = ww * (j + 1) / (n * 2) + 1; f = (lambda v: WX0 + v) if sd == 0 else (lambda v: WX1 - v); wv = lambda y: 7 * math.sin(y / 120 + j) * (1 - abs(2 * q - 1) * .6)
            l.poly([(f(x0 + wv(y) * (j > 0)), y) for y in range(WY0 - 10, WY1 + 10, 60)] + [(f(x1 + wv(y)), y) for y in range(WY1, WY0 - 20, -60)], (a if j % 2 == 0 else b))
            j % 2 == 0 and l.line([(f(x1 - 3 + wv(y)), y) for y in range(WY0 - 10, WY1 + 10, 60)], 5, darker(a, 28))
    l.flush(img)

# ---------------------------------------------------------------- acting: face state for verse k at time t
def rng01(t, a, b): return _sm((t - a) / max(.01, b - a))
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def act(k, t, snap=False):
    """returns dict for big_pip + guest call; snap=True gives the photo pose."""
    th = THEMES[k]; r = role_at(t, th); w = lambda ro, i: wi(th, ro, i); st = snap_t(k); A = dict(x=690, s=2.0, face=None, flip=20, joy=False, tilt=4 * math.sin(math.pi * beat_info(t)[0]), lift=0, bob=12, wigq=0, mouth=None); G = {}
    if r == 2 or snap: A.update(bob=0, tilt=0)
    if k == 0:
        q = .55 * rng01(t, w(0, 0), w(0, 0) + .35) + .45 * rng01(t, w(0, 4), w(0, 6)); G = dict(x=400, y=1050, q=rng01(t, w(1, 0), w(1, 2) + .2))
        if r <= 2 or snap:
            if snap: q = 1; G["q"] = 1
            A.update(face=("puff", q * (.96 + .04 * math.sin(t * 9)), 0, 0) if q > 0 else None, flip=20 + 40 * q, s=2.0 + .3 * rng01(t, w(0, 4), w(0, 6)) - .3 * rng01(t, w(1, 0), w(1, 0) + .3))
            G["y"] -= 40 * math.sin(t * 2.2) * (r == 1); 
        else:
            p = min(1, max(0, (t - w(3, 0) - .1) / (w(3, 6) + .1 - w(3, 0)))); A.update(joy=True, flip=100, fly=p, bob=12 * (p >= 1)); G.update(q=max(0, 1 - 4 * (t - w(3, 0))), fly=p)
    elif k == 1:
        q = rng01(t, w(0, 2), w(0, 2) + .3) * .6 + .4 * rng01(t, w(0, 4), w(0, 6)); wk = r == 1 and any(w(1, j) - .02 <= t < w(1, j) + .24 for j in (4, 5, 6)) or (r == 1 and w(1, 0) <= t < w(1, 3)); G = dict(x=385, y=1040, q=q, wink=wk)
        if snap or r == 2: q = 1; wk = True; G.update(q=1, wink=True)
        A.update(face=("tongue", q * (1 if r == 2 or snap else .9 + .1 * math.sin(t * 8)), wk, 0) if q > 0 else None, s=2.0 + (.45 * rng01(t, lt(th, 1), lt(th, 1) + .3) if r == 1 else 0), flip=30)
        if r == 3 and not snap:
            u = rng01(t, w(3, 1), w(3, 6) + .03); A.update(face=("tongue", 1, False, max(.04, u)), s=2.0 + .5 * rng01(t, w(3, 0), w(3, 3)), flip=30 + 80 * (t > w(3, 6))); G.update(wink=False, y=1040 - hop_arc(t, [w(3, 6)], .4, 50))
    elif k == 2:
        q = .35 * rng01(t, w(0, 2), w(0, 2) + .2) + .35 * rng01(t, w(0, 4), w(0, 4) + .2) + .3 * rng01(t, w(0, 6), w(0, 6) + .2); gx = gy = 0
        if r == 1: ks = [w(1, j) for j in (1, 3, 4, 6)]; tg = [(0, -1), (0, 1), (-1, 0), (1, 0)]; p = (0, 0); [p := lerp(p, tg[j], rng01(t, ks[j] - .05, ks[j] + .12)) for j in range(4)]; gx, gy = p
        if snap or r == 2: q = 1; gx = gy = 0
        A.update(face=("wide", q, gx, gy) if q > 0 else None, s=2.0 + .4 * (rng01(t, lt(th, 1), lt(th, 1) + .3) if r == 1 else 0), flip=20 + 50 * (snap or r == 2)); G = dict(x=405, y=1020, q=q, gx=gx, gy=gy)
        if r == 3 and not snap: jp = hop_arc(t, [w(3, 0), w(3, 1) + .2, w(3, 3), w(3, 5)], .42, 1); A.update(lift=150 * jp, dy=-60, s=1.75, flip=120, joy=t > w(3, 1), face=None if t > w(3, 1) else ("wide", 1, 0, 0)); G.update(boo=True, y=1010 - 60 * jp)
    else:
        q = rng01(t, w(0, 0), w(0, 0) + .25); g = rng01(t, w(0, 4) - .1, w(0, 4) + .25); G = dict(x=390, y=1020, q=q, ang=0); A.update(wigq=g, flip=15)
        if r == 1: sh = 13 * math.sin((t - lt(th, 1)) * 19); A.update(tilt=sh); G["ang"] = -sh
        if snap or r == 2: q = 1; A["wigq"] = 1; G["q"] = 1; A["flip"] = 60
        A["face"] = ("scrunch", q, 0, 0) if q > 0 else None
        if r == 3 and not snap: v = rng01(t, w(3, 2) - .05, w(3, 6)); A.update(face=("grin", v, 0, 0) if t > w(3, 2) - .05 else A["face"] or ("scrunch", 1, 0, 0), joy=t > w(3, 2) - .05, flip=60 + 60 * v, s=2.0 + .3 * v); A["wigq"] = 1; G.update(smile=1 if t > w(3, 3) else 0)
    return A, G
GUEST = [g_fish, g_pup, g_bush, g_bear]
FLY = [(690, 0, 0), (850, 260, -50), (460, 340, -140), (420, 150, -230), (800, 170, -300), (690, 0, -360)]
def cast(img, k, t, snap=False):
    A, G = act(k, t, snap); fl = A.pop("fly", None); fl2 = G.pop("fly", None)
    if fl is not None and 0 < fl < 1:                       # let go of the balloon: whizz round the booth
        u = fl * (len(FLY) - 1); i = min(len(FLY) - 2, int(u)); f = _sm(u - i); x, y, a = [FLY[i][j] + (FLY[i + 1][j] - FLY[i][j]) * f for j in range(3)]; z = 1.15 + .85 * abs(2 * fl - 1) ** 2
        sp = pip_sprite(100, False, False, True, 2); sp = sp.resize((int(380 * z), int(440 * z)), Image.LANCZOS).rotate(a, resample=Image.BICUBIC, expand=True); cy = 1320 - 220 * z - y; rad = math.radians(a)
        puffs(img, t, [(wi("puff", 3, 0) + .12 * j, 700 - 60 * j + 60 * (j % 3), 900 - 45 * j) for j in range(9)], .8, .7, (0, -60)); comp(img, sp, x - sp.width / 2, cy - sp.height / 2)
    else: big_pip(img, t, **A)
    if fl2 is not None and 0 < fl2 < 1: G["x"] = 400 + 500 * math.sin(fl2 * math.pi); G["y"] = 1050 + 40 * math.sin(fl2 * math.tau * 2); G["ang"] = fl2 * 720
    GUEST[k](img, t, **G)
@functools.lru_cache(None)
def photo(k):                                               # the real picture taken at the click
    im = backdrop(k).copy(); cast(im, k, snap_t(k), True); return im.crop((WX0 + 6, 430, WX1 - 6, 1234)).convert("RGB")
@functools.lru_cache(maxsize=80)
def print_img(k, w, border=10):
    h = int(w * 804 / 838); p = Image.new("RGBA", (w + 2 * border, h + 2 * border), WHITE + (255,)); p.paste(photo(k).resize((w, h), Image.LANCZOS), (border, border)); return p
SLOT = [(105, 372 + 206 * j) for j in range(4)]
def draw_strip(img, t, k):
    l = Lay((0, 250, 220, 1240)); l.rr(12, 262, 200, 1120, 16, darker(BOOTH[k][1], 26)); l.rr(8, 258, 196, 1114, 16, WHITE)
    for j, (x, y) in enumerate(SLOT):
        l.rr(18, y - 94, 186, y + 94, 12, (206, 214, 232))
    l.flush(img); d = ImageDraw.Draw(img)
    for j, (x, y) in enumerate(SLOT):
        a = snap_t(j) + .75
        if t >= a: sp = print_img(j, 160, 4); z = 1 + .16 * pulse(t, [a], .4); put(img, sp.resize((int(168 * z), int(sp.height * z)), Image.BICUBIC), x - 3, y)
        else: outlined(d, (x - 3, y), str(j + 1), font(96 if j != k else int(100 + 8 * math.sin(t * 8)), True), YEL if j == k else WHITE, stroke=DEEP, sw=7, anchor="mm")
def fly_photo(img, t, k):
    st = snap_t(k); p = (t - st - .12) / .63
    if 0 <= p < 1: q = _sm(max(0, (p - .35) / .65)); w = int(620 + (160 - 620) * q); sp = print_img(k, 620, 26); sp = sp.resize((w + 20, int(sp.height * (w + 20) / sp.width)), Image.BICUBIC); put(img, sp, 640 + (102 - 640) * q, 770 + (SLOT[k][1] - 770) * q, 6 * (1 - q))

def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(132 * (.6 + .4 * max(0, q))), 960)
    outlined(d, (540, 94), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 196), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {(0, 0): ("PUFF!", "Fill your cheeks with air", YEL), (0, 1): ("LIKE A FISH!", "Shhh... no sound!", AQUA), (0, 3): ("POP!", "Let all the air out!", ORANGE),
       (1, 0): ("TONGUE OUT!", "Can you do it too?", YEL), (1, 1): ("WINK, WINK!", "Close just one eye", AQUA), (1, 3): ("TOUCH YOUR NOSE!", "Stretch your tongue up high!", YEL),
       (2, 0): ("BIG EYES!", "Open them wide, wide, wide", WHITE), (2, 1): ("LOOK UP!", "Move only your eyes", AQUA), (2, 3): ("BOO!", "Surprise!", (255, 120, 120)),
       (3, 0): ("GRUMPY BEAR!", "Scrunch up your nose", YEL), (3, 1): ("SHAKE, SHAKE!", "Messy, messy hair!", ORANGE), (3, 3): ("NOW SMILE!", "Show your biggest smile", YEL)}
def label(img, t, k, r):
    th = THEMES[k]; t0 = lt(th, r)
    if r == 2:
        L = ("CLICK!", "What a face!", WHITE) if t >= snap_t(k) else ("HOLD THAT POSE!", "Don't move...", YEL) if t >= wi(th, 2, 3) else ("GET READY...", "Make your face!", AQUA); t0 = snap_t(k) if t >= snap_t(k) else wi(th, 2, 3) if t >= wi(th, 2, 3) else t0
    else: L = LAB[(k, r)]
    if (k, r) == (2, 1):
        for j, s in ((3, "LOOK DOWN!"), (4, "SIDE..."), (6, "...TO SIDE!")):
            if t >= wi(th, 1, j) - (.25 if j == 3 else .02): L = (s, L[1], L[2]); t0 = wi(th, 1, j)
    headline(img, *L, ease_back(min(1, max(0, (t - t0) / .3 + .2))))

# ---------------------------------------------------------------- lyrics
COLW = {"puff": YEL, "cheeks": PINK, "up": AQUA, "big": ORANGE, "round": YEL, "fish": ORANGE, "sound": AQUA, "three": YEL, "two": ORANGE, "one": PINK, "hold": LEAF, "pose": AQUA, "pop": ORANGE, "out": YEL, "goes": AQUA, "stick": YEL, "tongue": PINK, "long": ORANGE, "pink": PINK, "eye": AQUA, "shut": LAV, "wink": YEL, "tip": ORANGE, "touch": LEAF, "nose": YEL,
        "eyes": AQUA, "wide": YEL, "look": YEL, "down": PINK, "side": LEAF, "boo": (255, 120, 120), "surprise": YEL, "head": AQUA, "toes": ORANGE, "scrunch": ORANGE, "grumpy": (255, 120, 120), "bear": YEL, "shake": AQUA, "messy": PINK, "hair": YEL, "smile": YEL, "grows": LEAF, "see": AQUA, "faces": YEL, "photo": PINK, "book": AQUA, "funny": YEL, "copy": PINK, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- scenes
def verse(k, t):
    th = THEMES[k]; r = role_at(t, th); w = lambda ro, i: wi(th, ro, i); img = backdrop(k).copy(); d = ImageDraw.Draw(img); st = snap_t(k)
    if k == 0:                                              # rising bubbles
        l = Lay((214, 268, 1064, 1246))
        for j in range(14): x = 240 + (j * 173) % 800; y = 1240 - ((t * (90 + 13 * (j % 5)) + j * 97) % 960); rr = 9 + (j * 7) % 16; l.ell(x + 12 * math.sin(t * 2 + j), y, rr, rr, (255, 255, 255, 90)); l.ell(x + 12 * math.sin(t * 2 + j) - rr * .3, y - rr * .3, rr * .28, rr * .28, WHITE)
        l.flush(img)
    if k == 2:
        l = Lay((214, 268, 1064, 1246)); a0 = t * .12; [l.poly([(640, 740), (640 + 900 * math.cos(a), 740 + 900 * math.sin(a)), (640 + 900 * math.cos(a + .1), 740 + 900 * math.sin(a + .1))], (255, 190, 60, 130)) for a in (a0 + j * math.pi / 6 for j in range(12))]; l.flush(img)
    if k == 3 and r == 3: glows(img, [(660, 740, 560, (255, 240, 150), 170 * rng01(t, w(3, 2), w(3, 4)))])
    cast(img, k, t)
    if k == 2 and r == 3:                                   # friends jump out from under the counter
        p = ease_back(min(1, max(0, (t - w(3, 0) + .06) / .28))); jp = hop_arc(t, [w(3, 3), w(3, 5)], .4, 60); comp(img, bunny_scaled("up", 1.0), 785, 1290 - 400 * p - jp); comp(img, chick_scaled(True, 1.15), 560, 1270 - 235 * p - jp)
        confetti(img, t, w(3, 0), 1.6, 26, 4, 420)
    if k == 3 and r == 3:                                   # flowers grow with the smile
        l = Lay((214, 900, 1064, 1246))
        for j, x in enumerate((470, 560, 860, 950, 1030, 250)):
            g = ease_back(min(1, max(0, (t - w(3, 3) - .09 * j) / .5))); y = 1250 - (130 + 40 * (j % 2)) * g; c = CONF_COLS[j]
            if g > .02: l.line([(x, 1250), (x + 6 * math.sin(t * 3 + j), y)], 11, (50, 150, 80)); [l.ell(x + 24 * g * math.cos(a), y + 24 * g * math.sin(a), 18 * g, 18 * g, c) for a in (m * math.pi / 3 + t * .4 for m in range(6))]; l.ell(x, y, 16 * g, 16 * g, YEL if c != YEL else ORANGE)
        l.flush(img); hearts_up(img, t, w(3, 4), 640, 720, 1.6, 9, 3); twinkles(img, t, w(3, 2), (300, 480, 1000, 900), 14, 1.6, 4)
    if r == 2 and t < st:                                   # viewfinder
        l = Lay((214, 268, 1064, 1246)); x0, y0, x1, y1 = 282, 420, 1000, 1200
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): l.line([(cx + sx * 90, cy), (cx, cy), (cx, cy + sy * 90)], 14, WHITE)
        if math.sin(t * 9) > -.3: l.ell(970, 340, 20, 20, RED)
        l.flush(img); n = sum(t >= w(2, j) - .03 for j in range(3))
        if n and t < w(2, 3): p = ease_back(min(1, (t - w(2, n - 1) + .03) / .25)); R = 104 * p; l = Lay((214, 268, 660, 720)); l.ell(390, 520, R + 10, R + 10, DEEP); l.ell(390, 520, R, R, (YEL, ORANGE, PINK)[n - 1]); l.flush(img); outlined(d, (390, 526), str(4 - n), font(max(10, int(150 * p)), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
    v0 = line_of(th, 0)["bar"] * BAR; v1 = v0 + 4 * BAR; curtain(img, k, min(ease_back(min(1, (t - v0) / .45)) if t - v0 < .45 else 1, 1 - rng01(t, v1 - .2, v1 - .02)))
    img.alpha_composite(front(k)); draw_strip(img, t, k); label(img, t, k, r)
    if k == 0:
        if r == 1: outlined(d, (405, 620 + 8 * math.sin(t * 5)), "shhh...", font(74, True), WHITE, stroke=DEEP, sw=8, anchor="mm")
        if r == 3:
            burst2(img, t, w(3, 0), "POP!", 640, 480, YEL, .75, 210, DEEP); burst2(img, t, w(3, 4), "PFFFT!", 450, 460, WHITE, .9, 110, DEEP)
    if k == 1:
        if r == 1: [burst2(img, t, w(1, j), "WINK!", x, y, c, .3, 84, DEEP) for j, x, y, c in ((4, 400, 500, YEL), (5, 400, 560, AQUA), (6, 400, 500, PINK))]
        if r == 3: burst2(img, t, w(3, 6), "BOOP!", 420, 500, YEL, 1.1, 110, DEEP); confetti(img, t, w(3, 6), 1.2, 22, 5, 420)
    if k == 3 and r <= 1: burst2(img, t, w(0, 4), "GRRR!", 420, 500, (255, 120, 120), .9, 100, DEEP)
    if k == 2 and r == 3: burst2(img, t, w(3, 0), "BOO!", 425, 740, (255, 110, 110), 1.0, 130, DEEP); burst2(img, t, w(3, 3), "HEAD!", 420, 740, AQUA, .45, 90, DEEP); burst2(img, t, w(3, 5), "TOES!", 420, 740, ORANGE, .9, 100, DEEP)
    fly_photo(img, t, k)
    fl = max(0, 1 - abs(t - st - .02) / .1)
    if fl > 0: img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), .5 * fl)
    return img

@functools.lru_cache(None)
def pier():                                                 # outside: seaside pier with the booth
    g = vgrad((255, 190, 170), (255, 236, 200)).convert("RGBA"); l = Lay(); l.ell(860, 640, 90, 90, (255, 246, 200)); l.rr(0, 860, W, 1100, 0, (90, 190, 210)); [l.rr(x, y, x + 120, y + 9, 4, (190, 236, 240)) for x, y in ((40, 900), (900, 930), (120, 980), (820, 1010), (950, 880))]
    l.rr(0, 1040, W, H, 0, (214, 160, 110)); [l.line([(0, y), (W, y)], 5, (186, 132, 86)) for y in range(1090, H, 64)]; [l.line([(x, 0 + 1090 + 64 * j), (x, 1154 + 64 * j)], 4, (186, 132, 86)) for j in range(13) for x in ((j * 311) % 1080, (j * 311 + 540) % 1080)]
    [l.rr(x, 900, x + 18, 1050, 6, (250, 250, 245)) for x in range(20, W, 130)]; l.rr(0, 900, W, 922, 8, (250, 250, 245)); l.rr(0, 970, W, 984, 6, (250, 250, 245))
    l.rr(208, 500, 872, 1200, 40, (190, 52, 96)); l.rr(220, 500, 860, 1190, 36, (236, 88, 130)); l.rr(300, 660, 780, 1190, 30, (90, 40, 90)); l.rr(250, 520, 830, 640, 36, (255, 244, 220)); l.flush(g)
    d = ImageDraw.Draw(g); outlined(d, (540, 582), "PHOTO BOOTH", font(66, True), YEL, stroke=DEEP, sw=8, anchor="mm"); return g
def mini_curtain(img, q):
    l = Lay((290, 650, 790, 1200)); a, b = CURT[0]; n = 12; ww = 480 * (1 - .75 * q)
    for j in range(n): x0 = 300 + ww * j / n; wv = 6 * math.sin(j + q * 9); l.poly([(x0, 660), (x0 + ww / n + 1, 660), (x0 + ww / n + 1 + wv, 1130), (x0 + wv, 1130)], a if j % 2 == 0 else b)
    l.flush(img)
def scene_intro(t):
    T1 = TITLE_T[0] + .25
    if t < T1:                                              # three funny faces fill the screen straight away
        j = 0 if t < .34 else 1 if t < .66 else 2; t0 = (0, .34, .66)[j]; p = min(1, (t - t0) / .16 + (.6 if j == 0 else .3)); img = backdrop(j).copy().resize((W * 2, H * 2)).crop((560, 700, 560 + W, 700 + H)) if j == 0 else backdrop(j).crop((214, 268, 1064, 1246)).resize((1669, H)).crop((290, 0, 290 + W, H))
        big_pip(img, t, 540, 3.1, [("puff", p, 0, 0), ("tongue", p, True, 0), ("wide", p, 0, 0)][j], 40, tilt=(0, -7, 6)[j], fy=800, bob=0); d = ImageDraw.Draw(img); big_word(d, (540, 130), "CAN YOU", 170, WHITE); big_word(d, (540, 300), "DO THIS?", 190, YEL)
    else:
        img = pier().copy(); done = TITLE_T[-1]; q = ease_back(min(1, (t - T1) / .4)); mini_curtain(img, max(0, min(1, q))); d = ImageDraw.Draw(img); hy = hop_arc(t, [TITLE_T[2], done], .4, 60); jj = int((t - T1) / .5) % 3
        F = [("tongue", 1, True, 0), ("wide", 1, 0, 0), ("puff", 1, 0, 0)][jj] if t < done else None
        shadow(img, 575, 1222, 330); big_pip(img, t, 575, 1.45 * (.6 + .4 * min(1.1, q)), F, 60 if t < done else wave_flip(t), t >= done, fy=805, lift=hy, bob=8)
        draw_bunny(img, t, 150, 1230, .95, "up", hy); draw_chick(img, t, 935, 1235, 1.25, True, hy); z = .5 + .5 * ease_back(min(1, (t - T1) / .35)); big_word(d, (540, 125), "FUNNY FACES!", int(175 * z), YEL)
        if t > TITLE_T[2]: big_word(d, (540, 310), "Copy Pip!", int(165 * ease_back(min(1, (t - TITLE_T[2]) / .3 + .2))), AQUA)
        confetti(img, t, done, 1.6, 26, 4, 460)
        fl = max(0, 1 - (t - T1) / .15); img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), .5 * fl) if fl > 0 else img
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 62); return img
def scene_outro(t):
    b = lt("outro", 1); ks = [wi("outro", 1, j) for j in range(6)]; done = ks[5] + .5
    if t < b:                                               # the finished strip rolls out of the booth
        img = pier().copy(); mini_curtain(img, .2); w = [wi("outro", 0, j) for j in range(6)]; p = _sm((t - w[0] + .15) / .6); d = ImageDraw.Draw(img); sp = Image.new("RGBA", (330, 1010), (0, 0, 0, 0)); ImageDraw.Draw(sp).rounded_rectangle([0, 0, 329, 1009], 22, fill=WHITE)
        for j in range(4): sp.alpha_composite(print_img(j, 254, 0), (38, 12 + 249 * j))
        img.alpha_composite(Image.new("RGBA", (330 + 16, 1010), (60, 30, 80, 0))); put(img, sp, 775, 745 - 1100 * (1 - p), -4 + 1.5 * math.sin(t * 3))
        shadow(img, 300, 1226, 300); big_pip(img, t, 300, 1.42, None, 60 if t < w[3] else 110, t > w[2], fy=815, lift=hop_arc(t, [w[2], w[5]], .4, 60)); headline(img, "LOOK AT US!", "Which face is the funniest?", YEL, 1)
        [ring_hl(img, t, w[j], w[j] + .4, 775, y, 150) for j, y in ((2, 370), (3, 620), (5, 1000))]; return img
    if t < END_T:
        img = vgrad((150, 130, 235), (255, 190, 210)).convert("RGBA"); l = Lay(); l.rr(-20, 1130, W + 20, H + 20, 0, (222, 170, 120)); l.rr(-20, 1130, W + 20, 1150, 0, (240, 196, 150)); l.flush(img)
        big_pip(img, t, 540, 1.3, None, 120, t > done, fy=505, lift=hop_arc(t, [done], .4, 40)); draw_bunny(img, t, 150, 740, .9, "up", hop_arc(t, [ks[2]], .4, 40), no_shadow=True); draw_chick(img, t, 935, 740, 1.2, True, hop_arc(t, [ks[4]], .4, 40), no_shadow=True)
        l = Lay(); l.rr(40, 660, 1040, 1236, 30, (90, 70, 190)); l.rr(62, 676, 536, 1218, 16, (255, 252, 240)); l.rr(544, 676, 1018, 1218, 16, (255, 252, 240)); [l.line([(540 + o, 690), (540 + o, 1206)], 3, (210, 200, 190)) for o in (-12, 12)]; l.flush(img)
        for j, (i, x, y, a) in enumerate(((0, 205, 812, 7), (2, 385, 1065, -6), (4, 695, 1065, 5), (5, 880, 812, -7))):
            p = min(1, max(0, (t - ks[i] + .12) / .24))
            if p > 0: q = _sm(p); sp = print_img(j, 250, 12); z = 2.2 - 1.2 * q; put(img, sp.resize((int(sp.width * z), int(sp.height * z)), Image.BICUBIC), x, y - 260 * (1 - q), a + 30 * (1 - q)); d = ImageDraw.Draw(img); p >= 1 and heart(d, x, y - 128, 22, CONF_COLS[j])
        headline(img, "STICK, STICK!" if t < ks[4] else "PHOTO BOOK!", "Make your own funny face book!", YEL, 1); confetti(img, t, done, 2.0, 34, 8, 440); return img
    img = pier().copy(); mini_curtain(img, .9); d = ImageDraw.Draw(img); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4))
    shadow(img, 545, 1222, 330); big_pip(img, t, 545, 1.45, ("tongue", 1, True, 0) if t > END_T + 1.5 else None, wave_flip(t), t < END_T + 1.5, fy=805, lift=hy); draw_bunny(img, t, 150, 1230, .95, "up", hy); draw_chick(img, t, 935, 1235, 1.25, True, hy); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 330), "See you soon!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
    outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, END_T, 2.0, 28, 5, 420); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, **{th: functools.partial(verse, k) for k, th in enumerate(THEMES)}}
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

