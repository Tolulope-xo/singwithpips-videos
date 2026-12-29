"""Sing with Pip #87 — "Alphabet Soup! Cook with Pip!" — original SING-ALONG for the letters A to Z.
Four bowls of soup: every noodle letter pops up exactly when it is sung, then four letters turn into pictures.
Original rhyme + tune (C major, 72 BPM "jug-band shuffle"). Pip's sprite is identical to video #1.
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
THEMES = ["tomato", "pea", "pumpkin", "beet"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (C-A7 | Dm-G7 | F-Fm | G7-C)
MEL = [["E5", "G5", "E5", "C5", "C#5", "E5", "A5"], ["A5", "F5", "D5", "F5", "G5", "D5", "B4"],
       ["C5", "F5", "A5", "F5", "G#5", "F5", "C5"], ["D5", "F5", "D5", "B4", "C5", "E5", "C5"]]
MO = [["A5", "F5", "A5", "G5", "E5", "G5", "C6"], ["F5", "A5", "F5", "D5", "B4", "D5", "G5"]]
VERSES = [
    ("tomato", ["A, B, C, D, E, F, G!", "Drop them in the pot with me!", "Ap-ple, ball and cat and duck!", "Stir them round and wish them luck!"]),
    ("pea", ["H, I, J, K, L, M, N!", "Blow it, cool it, count to ten!", "Hat and jel-ly, kite and moon!", "Fish them out with one big spoon!"]),
    ("pumpkin", ["O, P, Q, R, S, T, U!", "Can you see them? I can too!", "Owl and pen-guin, queen and sun!", "Slurp the let-ters, yum yum yum!"]),
    ("beet", ["V, W--, X, Y, Z!", "All the let-ters, you and me!", "Van and wag-on, yak and zoo!", "A to Z, and we are through!"]),
]
OUTRO = ["Twen-ty six, we know them all!", "Big and lit-tle, short and tall!"]
TITLE_WORDS = ["Alphabet", "Soup!", "Cook", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("tomato", 2, 6), ("pea", 6, 10), ("pumpkin", 10, 14), ("beet", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 2.0, 2.5, 2.9]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
A_, B_, C_, D_ = THEMES
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GROUPS = ["ABCDEFG", "HIJKLMN", "OPQRSTU", "VWXYZ"]
PICS = [("apple", "ball", "cat", "duck"), ("hat", "jelly", "kite", "moon"), ("owl", "penguin", "queen", "sun"), ("van", "wagon", "yak", "zoo")]
PICW = [(0, 1, 3, 5), (0, 2, 3, 5), (0, 2, 3, 5), (0, 2, 3, 5)]       # word index of each picture word
def sung(): return [x for th in THEMES for x in line_of(th, 0)["wt"]]     # when each of the 26 letters is sung
def pic_t(v): return [wi(THEMES[v], 2, j) for j in PICW[v]]

def sfx_events():
    A, B, C, D = THEMES
    ev = [(0, ("splash", 0)), (.25, ("pop", 1)), (.45, ("pop", 3)), (TITLE_T[0], ("tada", 0)), (TITLE_T[2], ("spoon", 0)), (TITLE_T[-1], ("shine", 0))]
    ev += [(x, ("pop", j % 7)) for j, x in enumerate(sung())] + [(x, ("bell", j % 7)) for j, x in enumerate(sung())]
    for th in THEMES: ev += [(lt(th, r), ("whoosh", r)) for r in range(4)]
    for v in range(4): ev += [(x, ("flip", j)) for j, x in enumerate(pic_t(v))]
    ev += [(wi(A, 1, 0) + .24 * j + .45, ("drip", j % 4)) for j in range(7)] + [(wi(A, 3, 0) + .5 * j, ("stir", j)) for j in range(4)] + [(wi(A, 3, 6), ("shine", 0))]
    ev += [(wi(B, 1, 0), ("blow", 0)), (wi(B, 1, 2), ("blow", 1))] + [(lt(B, 1) + .15 + j * (le(B, 1) - lt(B, 1) - .15) / 10, ("tick", j)) for j in range(10)] + [(wi(B, 3, 0), ("splash", 1)), (wi(B, 3, 6), ("tada", 0))]
    ev += [(wi(C, 1, 2), ("shine", 0)), (wi(C, 1, 6), ("boing", 0)), (wi(C, 3, 0), ("slurp", 0))] + [(wi(C, 3, 3 + j), ("pop", 2 * j)) for j in range(3)]
    ev += [(wi(D, 1, 3), ("bell", 5)), (wi(D, 1, 5), ("bell", 8))] + [(wi(D, 3, 0) + j * (wi(D, 3, 6) - wi(D, 3, 0)) / 26, ("tick", j % 13)) for j in range(26)] + [(wi(D, 3, 6), ("tada", 0))]
    ev += [(wi("outro", 0, 0), ("splash", 0)), (wi("outro", 0, 5), ("tada", 0)), (wi("outro", 1, 0), ("boing", 0)), (wi("outro", 1, 2), ("drip", 2)), (wi("outro", 1, 3), ("boing", 1)), (wi("outro", 1, 5), ("grow", 0)), (END_T, ("tada", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); B4 = BAR / 4                       # B4 = one beat; off-beats are swung to 2/3 of a beat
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
    def jug(m, d=.34):                                     # blown jug: a breathy "whoomp" that scoops up to the note
        t = T(d); f = midi_f(m) * (1 - .22 * np.exp(-t * 30)); p = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(p) + .45 * np.sin(2 * p) + .18 * np.sin(3 * p) + .10 * noise(d, 200, 900, 2)) * np.exp(-t * 4) * env(t, d, .012, .08)
    @functools.lru_cache(None)
    def ks(m, d=.4, br=.985):                              # plucked banjo / guitar string
        p = int(SR / midi_f(m)); b = np.random.default_rng(m).uniform(-1, 1, p); b = (b + np.roll(b, 1)) / 2; k = int(d * SR) // p + 1; o = []
        for _ in range(k): o.append(b); b = .5 * (b + np.roll(b, 1)) * br
        t = T(d); return np.concatenate(o)[:len(t)] * env(t, d, .001, .08)
    @functools.lru_cache(None)
    def harm(m, d=.4): t = T(d); f = midi_f(m); tr = 1 + .22 * np.sin(2 * np.pi * 6 * t); return sum(np.sin(2 * np.pi * f * h * t) * a for h, a in ((1, 1), (2, .7), (3, .6), (4, .3), (5, .25), (7, .1))) * tr * env(t, d, .03, .08)
    @functools.lru_cache(None)
    def clar(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h for h in (1, 3, 5, 7)) * env(t, d, .02, .06)
    @functools.lru_cache(None)
    def piano(m, d=.5): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) / h * np.exp(-t * (3 + 2 * h)) for h in range(1, 7)) * env(t, d, .002, .06)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def kick(): t = T(.18); return np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t * 45)) / SR) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def scr(a=0): t = T(.09); return noise(.09, 2600, 7500, 30 + a) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 95 * t))) * np.sin(np.pi * t / .09)
    @functools.lru_cache(None)
    def spoon(a=0): t = T(.08); return (np.sin(2 * np.pi * (2350 + 330 * a) * t) + .6 * np.sin(2 * np.pi * (3710 + 400 * a) * t)) * np.exp(-t * 75)
    @functools.lru_cache(None)
    def clap(): t = T(.12); return noise(.12, 900, 4200, 9) * (np.exp(-t * 40) + .6 * np.exp(-np.abs(t - .018) * 260))
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"C": ((64, 67, 72), 36), "A7": ((64, 67, 73), 45), "Dm": ((65, 69, 74), 38), "G7": ((65, 67, 71), 43), "F": ((65, 69, 72), 41), "Fm": ((65, 68, 72), 41), "D7": ((66, 69, 72), 38)}
    V = [["C", "A7"], ["Dm", "G7"], ["F", "Fm"], ["G7", "C"]]
    bars = [["C", "A7"], ["D7", "G7"]] + V * 4 + [["F", "C"], ["Dm", "Dm"], ["G7", "G7"], ["C"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else 4; role = (b - 2) % 4 if vi < 4 else None; half = BAR / 2; sw = B4 * 2 / 3
        if b == 21:                                        # "shave and a haircut" style own tag: jug + piano, then a strum
            for x, m in ((0, 36), (sw, 43), (B4, 48)): add(jug(m), t0 + x, .4); add(spoon(0), t0 + x, .12); [add(piano(k), t0 + x, .08) for k in (60, 64, 67, 72)]
            [add(ks(m, 1.6, .996), t0 + 2 * B4 + .05 * j, .2) for j, m in enumerate((48, 55, 60, 64, 67, 72, 76))]; continue
        stop = role == 0                                   # letter bars: stop-time, so that every letter stands alone
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half
            if stop:
                add(jug(r), h0, .42); add(kick(), h0, .3); [add(ks(m, .35), h0 + .012 * j, .17) for j, m in enumerate(cv)]; add(spoon(0), h0 + B4, .09); add(spoon(1), h0 + B4 + sw, .07); add(clap(), h0 + B4, .10); add(jug(r + 7, .2), h0 + B4 + sw, .18)
                continue
            add(jug(r), h0, .42); add(jug(r + 7, .26), h0 + B4, .3); add(jug(r + 4 if ch not in ("Dm", "Fm") else r + 3, .18), h0 + B4 + sw, .16); add(kick(), h0, .32)
            for q in (0, 1): add(scr(q), h0 + q * B4, .06); add(scr(2), h0 + q * B4 + sw, .10); add(spoon(q), h0 + q * B4 + sw, .05)
            add(clap(), h0 + B4, .12)
            for q in (0, 1): [add(ks(m, .2), h0 + q * B4 + sw + .006 * j, .11) for j, m in enumerate(cv)]
            if vi in (0, 4): [add(ks(cv[j % 3] + 12, .3), h0 + x, .10) for j, x in enumerate((0, B4 / 3, sw, B4, B4 * 4 / 3, B4 + sw))]          # banjo rolls
            if vi == 1: [add(harm(m, half * .8), h0, .018) for m in cv]; add(harm(cv[2] + 12, .2), h0 + B4 + sw, .03)
            if vi == 2: [add(clar(m, .2), h0 + x, .035) for x, m in ((0, cv[0] + 12), (sw, cv[1] + 12), (B4, cv[2] + 12), (B4 + sw, cv[1] + 12))]
            if vi == 3 or b >= 18: [add(piano(m), h0 + x, .06) for x, k in ((sw, 0), (B4 + sw, 12)) for m in (cv[0] + k, cv[2] + k)]; add(piano(cv[1] + 12), h0 + B4, .08)
        if role == 3 or b in (1, 20): [add(spoon(j % 2), t0 + BAR - (6 - j) * B4 / 3, .05 + .02 * j) for j in range(6)]
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 4
            fn, up = ((ks, 12), (harm, 0), (clar, 0), (piano, 12), (piano, 12))[v]; g = (.8, .45, .5, .8, .8)[v]; add(fn(N[m] + up), x, g * (.24 if with_lead else .07))
    for k, m in enumerate(("G5", "E5", "G5", "A5", "C6", "A5", "G5")): add(harm(N[m], .2), (k // 2) * B4 + (k % 2) * B4 * 2 / 3 + .02, .05)
    SC = [72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89, 91, 93]
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "whoosh": t = T(.35); add(noise(.35, 700, 4500, 20 + a) * np.sin(np.pi * t / .35) ** 2, st, .07)
        elif kind == "blow": t = T(.6); add(noise(.6, 500, 2600, 70 + a) * np.sin(np.pi * t / .6), st, .14)
        elif kind == "stir": t = T(.4); add(noise(.4, 400, 1800, 80 + a % 2) * np.sin(np.pi * t / .4) ** 2, st, .10)
        elif kind == "splash": t = T(.5); add(noise(.5, 500, 5000, 60 + a) * np.minimum(1, t / .02) * np.exp(-t * 9), st, .16); [add(slide(.07, 600 + 150 * j, 1300 + 200 * j), st + .12 + .07 * j, .06) for j in range(4)]
        elif kind == "slurp": t = T(1.0); f = 380 * 2 ** (1.5 * t); add((np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + noise(1.0, 900, 3600, 90) * .6) * (.6 + .4 * np.sin(2 * np.pi * 26 * t)) * env(t, 1.0, .08, .06), st, .13)
        elif kind == "drip": add(slide(.1, 900 + 160 * a, 1900 + 240 * a), st, .10); add(slide(.07, 1500, 2500), st + .11, .04)
        elif kind == "spoon": add(spoon(a), st, .16); add(spoon(1), st + .12, .12)
        elif kind == "tick": add(bell(72 + a, .2), st, .05)
        elif kind == "flip": t = T(.1); add(noise(.1, 1500, 6000, 40) * np.sin(np.pi * t / .1), st, .08); add(bell(SC[2 * a + 1] + 12, .6), st + .05, .07)
        elif kind == "grow": t = T(.6); f = 300 * 2 ** (1.6 * t / .6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .6, .03, .1), st, .10)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 980 + 130 * a), st, .10)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .04) for j in range(7)]
        elif kind == "bell": add(bell(SC[min(a, 12)], .8), st, .06)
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

# ---------------------------------------------------------------- noodle letters
LCOL = [(255, 214, 70), (255, 132, 120), (130, 214, 255), (150, 226, 120), (255, 160, 215), (255, 176, 80), (196, 170, 255)]
def lcol(ch): return LCOL[AZ.index(ch.upper()) % 7]
_NC = {}
def noodle(ch, size, col=None):
    """puffy pasta letter, cached; size = height of the font in px."""
    size = max(8, int(round(size / 4) * 4)); col = col or lcol(ch); key = (ch, size, col)
    if key not in _NC:
        if len(_NC) > 900: _NC.clear()
        s2 = size * 2; f = font(s2, True); P = int(s2 * 1.5); c = (P // 2, P // 2); sw = max(2, s2 // 11); im = Image.new("RGBA", (P, P), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((c[0] + s2 * .02, c[1] + s2 * .05), ch, font=f, fill=darker(col, 120), stroke_width=sw, stroke_fill=darker(col, 120), anchor="mm"); d.text(c, ch, font=f, fill=darker(col, 95), stroke_width=sw, stroke_fill=darker(col, 95), anchor="mm")
        def mask(dx, dy, w): m = Image.new("L", (P, P), 0); ImageDraw.Draw(m).text((c[0] + dx, c[1] + dy), ch, font=f, fill=255, stroke_width=w, stroke_fill=255, anchor="mm"); return m
        m0 = mask(0, 0, sw // 3); hi = ImageChops.subtract(m0, mask(s2 * .03, s2 * .035, sw // 3)); im.paste(col + (255,), (0, 0), m0); im.paste(lighter(col, 90) + (255,), (0, 0), hi); _NC[key] = im.resize((P // 2, P // 2), Image.LANCZOS)
    return _NC[key]
def let(img, ch, x, y, size, ang=0, col=None):
    if size >= 10: put(img, noodle(ch, size, col), x, y, ang)

def tracker(img, t):
    """A to Z on two shelves: a letter lights up when it is sung and stays lit."""
    img.alpha_composite(_shelf(), (0, 226)); d = ImageDraw.Draw(img); T_ = sung()
    for i, ch in enumerate(AZ):
        x, y = 84 + 76 * (i % 13), 268 + 78 * (i // 13); age = t - T_[i]
        if age >= 0: z = 62 + 40 * max(0, 1 - age / .5) * math.sin(math.pi * min(1, age / .5) + .2); let(img, ch, x, y, z)
        else: d.text((x, y), ch, font=font(46, True), fill=(176, 160, 150), anchor="mm")
@functools.lru_cache(None)
def _shelf():
    l = Lay((0, 226, W, 390)); l.rr(30, 228, 1050, 386, 34, (150, 96, 62)); l.rr(38, 234, 1042, 378, 28, (255, 246, 226)); l.line([(60, 307), (1020, 307)], 5, (232, 210, 176)); return l.im.resize((W, 164), Image.LANCZOS)

# ---------------------------------------------------------------- soups, bowls, backgrounds
SOUP = [(236, 88, 58), (134, 190, 84), (250, 164, 52), (176, 66, 140)]
BOWL = [(70, 150, 236), (250, 128, 170), (50, 176, 176), (255, 204, 70)]
def swirl(l, cx, cy, rx, ry, c, a0=0, n=3, w=12):
    for j in range(n): q = .35 + .25 * j; l.line([(cx + rx * q * math.cos(a0 + j * 2 + k * .14), cy + ry * q * math.sin(a0 + j * 2 + k * .14)) for k in range(16)], w, c)
@functools.lru_cache(maxsize=8)
def bowl_top(k, veg=False):
    l = Lay((0, 0, 900, 900)); c, s = BOWL[k], SOUP[k]; l.ell(462, 470, 424, 420, (70, 50, 60, 90)); l.ell(450, 450, 424, 424, darker(c, 40)); l.ell(450, 446, 416, 414, c); l.ell(450, 450, 372, 372, darker(c, 30)); l.ell(450, 454, 364, 362, darker(s, 26)); l.ell(450, 460, 356, 352, s); swirl(l, 450, 455, 356, 350, lighter(s, 26)); rng = random.Random(k)
    [l.ell(450 + 394 * math.cos(a), 448 + 392 * math.sin(a), 11, 11, WHITE) for a in (j * math.tau / 24 for j in range(24))]
    for _ in range(26): a, r = rng.uniform(0, math.tau), rng.uniform(40, 330); l.ell(450 + r * math.cos(a), 455 + r * math.sin(a), 7, 4, (90, 160, 70))
    return l.im.resize((900, 900), Image.LANCZOS)
@functools.lru_cache(maxsize=8)
def cloth(k):
    """table cloth seen from above."""
    l = Lay()
    if k == 0:
        l.rr(0, 0, W, H, 0, (255, 250, 244)); [l.rr(x, 0, x + 60, H, 0, (250, 190, 186)) for x in range(0, W, 120)]; [l.poly([(0, y), (W, y), (W, y + 60), (0, y + 60)], (240, 120, 120, 150)) for y in range(0, H, 120)]
    elif k == 1:
        [l.rr(0, y, W, y + 152, 0, c) for y, c in zip(range(0, H, 150), [(206, 158, 108), (196, 146, 98), (214, 168, 118)] * 5)]; rng = random.Random(2); [l.line([(x, y), (x + n, y + 3)], 4, (176, 128, 84)) for x, y, n in ((rng.uniform(-60, W), rng.uniform(0, H), rng.uniform(60, 300)) for _ in range(90))]; [l.line([(0, y), (W, y)], 5, (160, 112, 74)) for y in range(0, H, 150)]
    elif k == 2:
        l.rr(0, 0, W, H, 0, (90, 196, 190)); [l.poly([(x, 0), (x + 70, 0), (x + 70 - 700, H), (x - 700, H)], (120, 214, 206)) for x in range(0, W + 900, 150)]; [l.ell(x + (y // 160 % 2) * 80, y, 15, 15, (255, 236, 150)) for y in range(60, H, 160) for x in range(40, W, 160)]
    else:
        l.rr(0, 0, W, H, 0, (56, 52, 120)); rng = random.Random(6); [l.poly(star_pts(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(12, 30), .5, rng.random()), c) for c in ((255, 224, 120), (150, 170, 250), (110, 110, 200)) for _ in range(34)]
    im = Image.new("RGBA", (W, H), (255, 250, 244, 255)); l.flush(im); return im
@functools.lru_cache(maxsize=8)
def room(k):
    """side view: everybody is tiny and stands on the table."""
    if k == 0:                                             # cosy cottage with a window
        im = vgrad((255, 226, 170), (255, 206, 150)).convert("RGBA"); l = Lay(); [l.ell(x + (y // 90 % 2) * 60, y, 10, 10, (255, 238, 200)) for y in range(420, 1160, 90) for x in range(0, W + 60, 120)]
        l.rr(560, 430, 1010, 830, 24, (170, 110, 70)); l.rr(582, 452, 988, 808, 12, (150, 214, 250)); [l.ell(x, 830, 170, 110, WHITE) for x in (650, 900)]; l.rr(560, 806, 1010, 836, 8, (170, 110, 70)); l.rr(776, 452, 794, 808, 0, (170, 110, 70)); l.rr(582, 620, 988, 636, 0, (170, 110, 70)); l.poly([(540, 420), (680, 420), (610, 640), (540, 700)], (240, 110, 110)); l.poly([(1030, 420), (890, 420), (960, 640), (1030, 700)], (240, 110, 110))
        [(l.line([(x, 400), (x, 500)], 7, (120, 90, 80)), l.ell(x, 550, 54, 54, c), l.ell(x, 550, 38, 38, lighter(c, 26))) for x, c in ((110, (210, 120, 70)), (260, (110, 130, 160)), (400, (210, 120, 70)))]
    elif k == 1:                                           # snowy camp in the hills
        im = vgrad((130, 200, 250), (232, 246, 255)).convert("RGBA"); l = Lay(); [l.poly([(x - w, 1190), (x, y), (x + w, 1190)], c) for x, y, w, c in ((180, 560, 420, (150, 180, 220)), (800, 500, 500, (166, 194, 230)))]; [l.poly([(x - w, y + h), (x, y), (x + w, y + h), (x + w * .4, y + h * .8), (x, y + h * 1.15), (x - w * .5, y + h * .8)], WHITE) for x, y, w, h in ((180, 560, 74, 112), (800, 500, 94, 130))]
        [(l.rr(x - 9, 1080, x + 9, 1200, 0, (120, 84, 60)), [l.poly([(x - 80 + 14 * j, 1130 - 70 * j), (x, 1010 - 70 * j), (x + 80 - 14 * j, 1130 - 70 * j)], (60 + 12 * j, 140 + 12 * j, 110 + 10 * j)) for j in range(3)]) for x in (60, 420, 1010)]
    elif k == 2:                                           # golden evening terrace
        im = vgrad((255, 150, 120), (255, 226, 150)).convert("RGBA"); l = Lay(); l.ell(800, 900, 190, 190, (255, 240, 170)); [l.poly([(0, 1200)] + [(x, y - 40 * math.sin(x / f + p)) for x in range(0, W + 41, 40)] + [(W, 1200)], c) for y, f, p, c in ((960, 160, 1, (236, 130, 120)), (1060, 200, 3, (190, 100, 120)))]; [(l.rr(x, 1000, x + 26, 1200, 8, (255, 246, 226)), l.ell(x + 13, 1080, 24, 40, (255, 246, 226))) for x in range(10, W, 96)]; l.rr(0, 980, W, 1010, 0, (255, 246, 226))
    else:                                                  # starry garden with string lights
        im = vgrad((34, 34, 96), (110, 84, 170)).convert("RGBA"); l = Lay(); stars = random.Random(3); [l.ell(stars.uniform(0, W), stars.uniform(400, 1000), 4, 4, (255, 250, 220)) for _ in range(60)]; pts = [(x, 430 + 90 * math.sin(math.pi * ((x % 540) / 540))) for x in range(0, W + 1, 20)]; l.line(pts, 6, (60, 50, 90)); [l.ell(x, y + 24, 19, 24, c) for (x, y), c in zip(pts[2::5], [YEL, PINK, AQUA, LEAF, ORANGE] * 3)]
        [l.ell(x, 1190, 150, 130, c) for x, c in ((40, (40, 90, 100)), (300, (50, 104, 110)), (820, (40, 90, 100)), (1040, (50, 104, 110)))]
    l.flush(im); g = cloth(k).crop((0, 0, W, H - 1180)); im.paste(g, (0, 1180)); d = ImageDraw.Draw(im); d.rectangle([0, 1174, W, 1190], fill=lighter(BOWL[k], 40)); return im

def bowl_parts(img, k, cx, ry_, rx, part, base=1222, t=0):
    """giant bowl from the side: part back = rim + soup, front = body with a pattern."""
    c, s = BOWL[k], SOUP[k]; e = rx * .20; key = ("bowl", k, rx, ry_, part, base); box_ = (int(cx - rx - 20), int(ry_ - e - 20), int(cx + rx + 20), base + 30)
    if key not in _SC:
        l = Lay(box_)
        if part == "back": l.ell(cx, ry_, rx, e, darker(c, 40)); l.ell(cx, ry_, rx * .97, e * .92, c); l.ell(cx, ry_ + 4, rx * .90, e * .80, darker(s, 30)); l.ell(cx, ry_ + 9, rx * .88, e * .74, s); swirl(l, cx, ry_ + 8, rx * .88, e * .72, lighter(s, 30), 1, 3, 9)
        else:
            arc = [(cx + rx * math.cos(a), ry_ + e * math.sin(a)) for a in (j * math.pi / 40 for j in range(41))]; bot = base - 24; side = lambda sg, f: quad((cx + sg * rx * f, ry_), (cx + sg * rx * f * .96, ry_ + (bot - ry_) * .7), (cx + sg * rx * .6 * f, bot), (cx + sg * rx * .4 * f, bot))
            l.rr(cx - rx * .42, bot - 26, cx + rx * .42, base, 14, darker(c, 50)); l.poly(arc + side(-1, 1) + side(1, 1)[::-1], darker(c, 34)); l.poly([(x, y + 3) for x, y in arc] + [(x - rx * .02, y - 8) for x, y in side(-1, .98)] + [(x - rx * .05, y - 10) for x, y in side(1, .95)[::-1]], c)
            for j in range(9): a = math.pi * (j + 1) / 10; x = cx + rx * .86 * math.cos(a); y = ry_ + e * math.sin(a) + (bot - ry_) * .30; l.ell(x, y, 17 * (.55 + .45 * math.sin(a)), 17, WHITE)
            l.line([(x * .985 + cx * .015, y + 16) for x, y in arc], 9, lighter(c, 46))
        if len(_SC) > 380: _SC.clear()
        _SC[key] = l.im.resize((box_[2] - box_[0], box_[3] - box_[1]), Image.LANCZOS)
    if part == "back": shadow(img, cx, base, rx * 1.6)
    comp(img, _SC[key], box_[0], box_[1])
def steam(img, t, x, y, w=200, n=5):
    puffs(img, t, [(math.floor(t / .5) * .5 - .5 * j + .02, x + w * math.sin(3 * (math.floor(t / .5) - j) * 2.1), y) for j in range(n)], .9, 2.2, (30, -260))
def drops(img, t, t0, x, y, c, n=12, dur=.7):
    q = (t - t0) / dur
    if 0 <= q < 1: d = ImageDraw.Draw(img); rng = random.Random(int(t0 * 100)); [d.ellipse([a - r, b - r, a + r, b + r], fill=c) for a, b, r in ((x + rng.uniform(-150, 150) * q, y - rng.uniform(120, 320) * q * (1 - q) * 2.6, rng.uniform(8, 17) * (1 - .5 * q)) for _ in range(n))]
def ladle(img, x0, y0, x1, y1):
    l = Lay((int(min(x0, x1) - 60), int(min(y0, y1) - 40), int(max(x0, x1) + 60), int(max(y0, y1) + 50))); l.line([(x0, y0), (x1, y1)], 24, (150, 96, 60)); l.line([(x0, y0), (x1, y1)], 13, (206, 150, 100)); l.ell(x0, y0, 20, 20, (150, 96, 60)); l.flush(img)

# ---------------------------------------------------------------- picture cards (original simple drawings, 300 x 300)
@functools.lru_cache(maxsize=20)
def pic(name):
    l = Lay((0, 0, 300, 300)); X = 150
    if name == "apple": l.ell(118, 170, 72, 86, RED); l.ell(182, 170, 72, 86, RED); l.ell(96, 134, 18, 26, (255, 150, 150)); l.line([(150, 100), (160, 48)], 13, (130, 86, 56)); leaf(l, 162, 74, -25, 80)
    elif name == "ball": l.ell(X, X, 124, 124, (40, 90, 190)); [l.poly([(X, X)] + seg_poly((34, 34, 266, 266), a, a + 61), c) for a, c in ((0, RED), (60, YEL), (120, (70, 190, 110)), (180, RED), (240, YEL), (300, (90, 170, 255)))]; l.ell(X, X, 26, 26, WHITE); l.ell(104, 90, 22, 14, WHITE)
    elif name == "cat":
        for s in (-1, 1): l.poly([(X + s * 96, 40), (X + s * 98, 150), (X + s * 14, 96)], (240, 150, 60)); l.poly([(X + s * 84, 66), (X + s * 86, 126), (X + s * 40, 98)], PINK)
        l.ell(X, 170, 106, 92, (250, 166, 76)); [l.line([(X + 26 * j, 84), (X + 22 * j, 118)], 11, (222, 126, 40)) for j in (-1, 0, 1)]; [eye(l, X + s * 42, 158, 16) for s in (-1, 1)]; l.ell(X, 212, 44, 30, (255, 236, 210)); l.poly([(136, 190), (164, 190), (150, 206)], PINK); l.arc(138, 206, 12, 0, 180, 5, INK); l.arc(162, 206, 12, 0, 180, 5, INK); [l.line([(X + s * 60, 200 + 12 * j), (X + s * 124, 192 + 20 * j)], 4, INK) for s in (-1, 1) for j in (0, 1)]
    elif name == "duck": l.ell(168, 200, 100, 66, YEL); l.poly([(240, 190), (288, 140), (262, 224)], YEL); l.ell(104, 112, 62, 60, YEL); l.poly([(56, 108), (6, 126), (12, 144), (60, 142)], ORANGE); eye(l, 90, 100, 13); l.ell(186, 196, 52, 32, GOLD); [l.arc(60 + 60 * j, 268, 30, 200, 340, 8, PIPC) for j in range(4)]
    elif name == "hat": l.ell(X, 222, 128, 34, (70, 60, 150)); l.rr(78, 74, 222, 222, 18, (96, 84, 196)); l.ell(X, 80, 72, 20, (130, 118, 230)); l.rr(78, 166, 222, 204, 4, YEL); l.poly(star_pts(150, 184, 27), RED)
    elif name == "jelly": l.ell(X, 250, 126, 22, WHITE); l.poly([(48, 244), (76, 110), (224, 110), (252, 244)], (236, 60, 110)); [l.ell(76 + 37 * j, 108, 24, 26, (255, 110, 150)) for j in range(5)]; [l.line([(100 + 34 * j - (1.5 - j) * -6, 124), (84 + 44 * j, 232)], 9, (255, 130, 165)) for j in range(4)]; eye(l, 122, 176, 13); eye(l, 178, 176, 13); l.arc(150, 188, 16, 20, 160, 6, INK); l.ell(150, 72, 20, 20, RED)
    elif name == "kite": l.poly([(150, 18), (240, 118), (150, 236), (60, 118)], RED); l.poly([(150, 18), (240, 118), (150, 118)], YEL); l.poly([(60, 118), (150, 118), (150, 236)], PIPC); l.line(quad((150, 236), (200, 250), (110, 270), (180, 292)), 7, INK); [l.poly([(x - 20, y - 12), (x + 20, y + 12), (x + 20, y - 12), (x - 20, y + 12)], PINK) for x, y in ((160, 252), (150, 280))]
    elif name == "moon": l.ell(X, X, 130, 130, (60, 60, 140)); l.poly([(150 + 100 * math.cos(math.radians(a)), 150 + 100 * math.sin(math.radians(a))) for a in range(50, 311, 6)] + [(196 + 78 * math.cos(math.radians(a)), 150 + 86 * math.sin(math.radians(a))) for a in range(292, 67, -6)], (255, 232, 120)); eye(l, 92, 140, 10, True); l.arc(96, 168, 14, 20, 160, 5, INK); [l.poly(star_pts(x, y, 15), WHITE) for x, y in ((200, 110), (230, 170), (180, 200))]
    elif name == "owl":
        [l.poly([(X + s * 88, 34), (X + s * 90, 120), (X + s * 22, 74)], (130, 88, 60)) for s in (-1, 1)]; l.ell(X, 164, 98, 112, (150, 104, 72)); l.ell(X, 206, 62, 62, (240, 214, 170)); [l.arc(120 + 30 * (j % 3), 190 + 26 * (j // 3), 12, 10, 170, 6, (190, 140, 100)) for j in range(6)]; [l.ell(X + s * 40, 122, 42, 42, WHITE) for s in (-1, 1)]; [eye(l, X + s * 38, 122, 20) for s in (-1, 1)]; l.poly([(134, 136), (166, 136), (150, 166)], ORANGE); [l.ell(X + s * 94, 180, 20, 60, (120, 80, 54)) for s in (-1, 1)]
    elif name == "queen":
        l.ell(X, 172, 104, 104, (110, 66, 46)); l.ell(X, 176, 74, 78, (160, 104, 72)); l.poly([(70, 98), (58, 16), (106, 58), (150, 4), (194, 58), (242, 16), (230, 98)], GOLD); l.rr(68, 84, 232, 108, 8, (240, 160, 20)); [l.ell(x, 96, 10, 9, c) for x, c in ((104, RED), (150, BLUE), (196, RED))]; [eye(l, X + s * 30, 166, 12) for s in (-1, 1)]; l.arc(150, 192, 22, 20, 160, 7, (120, 30, 50)); [l.ell(X + s * 48, 194, 13, 9, (226, 120, 110)) for s in (-1, 1)]; l.rr(70, 262, 230, 298, 16, (200, 60, 150))
    elif name == "sun": [l.poly([(X + 84 * math.cos(a - .16), X + 84 * math.sin(a - .16)), (X + 142 * math.cos(a), X + 142 * math.sin(a)), (X + 84 * math.cos(a + .16), X + 84 * math.sin(a + .16))], ORANGE) for a in (j * math.tau / 12 for j in range(12))]; l.ell(X, X, 90, 90, YEL); [eye(l, X + s * 30, 140, 12) for s in (-1, 1)]; l.arc(150, 160, 30, 20, 160, 8, INK); [l.ell(X + s * 54, 168, 14, 10, (255, 160, 110)) for s in (-1, 1)]
    elif name == "van": l.rr(18, 76, 270, 224, 30, (80, 190, 180)); l.poly([(210, 76), (240, 76), (288, 156), (288, 224), (210, 224)], (80, 190, 180)); l.rr(18, 150, 288, 172, 0, WHITE); l.poly([(206, 94), (234, 94), (264, 146), (206, 146)], (200, 236, 255)); [l.rr(x, 94, x + 66, 146, 10, (200, 236, 255)) for x in (40, 122)]; [(l.ell(x, 226, 36, 36, INK), l.ell(x, 226, 17, 17, (220, 220, 230))) for x in (86, 222)]; l.ell(280, 194, 11, 13, YEL)
    elif name == "wagon": l.line([(226, 176), (284, 70)], 12, (90, 90, 110)); l.line([(268, 62), (296, 78)], 14, INK); l.rr(22, 124, 238, 212, 12, RED); l.rr(12, 116, 248, 142, 10, (255, 100, 100)); [(l.ell(x, 226, 36, 36, INK), l.ell(x, 226, 18, 18, WHITE)) for x in (74, 188)]; l.ell(90, 94, 36, 34, (160, 116, 84)); l.ell(66, 68, 13, 13, (160, 116, 84)); l.ell(114, 68, 13, 13, (160, 116, 84)); eye(l, 80, 90, 6); eye(l, 102, 90, 6)
    elif name == "yak":
        [l.line(quad((X + s * 60, 90), (X + s * 130, 90), (X + s * 134, 50), (X + s * 112, 20)), 20, (196, 160, 110)) for s in (-1, 1)]; l.ell(X, 168, 100, 100, (110, 72, 54)); [l.ell(70 + 23 * j, 240 + 14 * math.sin(j * 2.1), 18, 36, (92, 58, 44)) for j in range(8)]; [l.ell(98 + 21 * j, 88 + 8 * abs(j - 2.5), 18, 38, (134, 90, 66)) for j in range(6)]; l.ell(X, 210, 56, 42, (230, 190, 160)); [l.ell(X + s * 20, 206, 7, 9, INK) for s in (-1, 1)]; l.arc(150, 220, 18, 20, 160, 6, INK); [eye(l, X + s * 44, 154, 14) for s in (-1, 1)]
    elif name == "zoo":
        [(l.rr(x - 17, 90, x + 17, 284, 6, (170, 116, 70)), l.ell(x, 84, 23, 23, (120, 190, 90))) for x in (34, 266)]; l.line([(170, 284), (170, 150)], 30, (250, 200, 90)); l.ell(156, 144, 36, 26, (250, 200, 90)); [l.line([(x, 126), (x, 104)], 8, (190, 130, 60)) for x in (162, 180)]; [l.ell(x, y, 8, 10, (200, 130, 50)) for x, y in ((164, 190), (178, 220), (166, 250))]; eye(l, 150, 138, 7); l.rr(14, 34, 286, 98, 16, GREEN)
        im = l.im.resize((300, 300), Image.LANCZOS); outlined(ImageDraw.Draw(im), (150, 66), "ZOO", font(56, True), YEL, stroke=DEEP, sw=5, anchor="mm"); return im
    im = l.im.resize((300, 300), Image.LANCZOS)
    if name == "penguin": p = pip_sprite(35, False, False, False, 1.0); p = p.resize((259, 300), Image.LANCZOS); im.alpha_composite(p, (20, 0))
    return im
@functools.lru_cache(maxsize=48)
def card(k, j, on):
    """a plate (0), napkin (1), wooden board (2) or hanging flag (3) with the letter, then letter + picture."""
    l = Lay((0, 0, 350, 390)); c = BOWL[k]
    if k == 0: l.ell(175, 195, 172, 188, darker(c, 40)); l.ell(175, 192, 166, 182, c); l.ell(175, 192, 146, 162, WHITE)
    elif k == 1: l.poly([(175, 2), (346, 60), (340, 384), (12, 388), (4, 50)], darker(c, 30)); l.poly([(175, 12), (334, 66), (328, 372), (24, 376), (16, 58)], (255, 250, 236)); [l.ell(x, y, 8, 8, c) for x in (44, 306) for y in (90, 160, 230, 300, 350)]
    elif k == 2: l.rr(4, 30, 346, 388, 46, (170, 112, 70)); l.rr(14, 38, 336, 376, 38, (255, 234, 200)); l.rr(130, 2, 220, 40, 14, (170, 112, 70)); l.ell(175, 20, 12, 10, (90, 60, 40))
    else: l.poly([(4, 4), (346, 4), (346, 386), (175, 346), (4, 386)], darker(c, 60)); l.poly([(14, 14), (336, 14), (336, 370), (175, 332), (14, 370)], (255, 248, 226)); l.rr(0, 0, 350, 26, 10, (150, 96, 60))
    im = l.im.resize((350, 390), Image.LANCZOS); name = PICS[k][j]; ch = name[0].upper()
    if on: p = pic(name).resize((218, 218), Image.LANCZOS); im.alpha_composite(p, (92, 112)); n = noodle(ch, 116); im.alpha_composite(n, (int(98 - n.width / 2), int(92 - n.height / 2)))
    else: n = noodle(ch, 230); im.alpha_composite(n, (int(175 - n.width / 2), int(195 - n.height / 2)))
    return im

# ---------------------------------------------------------------- the four things that happen in each verse
def letters_scene(t, v):                                    # letters pop up in the soup exactly when they are sung
    th = THEMES[v]; g = GROUPS[v]; ts = line_of(th, 0)["wt"]; img = cloth(v).copy(); comp(img, bowl_top(v), 90, 350); hop = hop_arc(t, ts, .3, 26)
    pos = [(275, 690), (452, 676), (628, 676), (805, 690), (330, 910), (540, 925), (750, 910)] if len(g) == 7 else [(310, 690), (540, 676), (770, 690), (420, 915), (660, 915)]
    d = ImageDraw.Draw(img); cur = max([j for j in range(len(g)) if t >= ts[j] - .03] or [-1])
    for j, ch in enumerate(g):
        x, y = pos[j]; y += 8 * math.sin(t * 3 + j)
        if t < ts[j] - .03: r = 34 + 6 * math.sin(t * 5 + j); d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=lighter(SOUP[v], 40)); d.ellipse([x - r * .5, y - r * .5, x - r * .1, y - r * .2], fill=WHITE); continue
        rr = 60 + 260 * min(1, (t - ts[j]) / .6); q = 1 - min(1, (t - ts[j]) / .6)
        if q > 0: d.ellipse([x - rr * .55, y - rr * .45, x + rr * .55, y + rr * .45], outline=WHITE, width=max(1, int(12 * q)))
        let(img, ch, x, y, 172 * eb(t, ts[j] - .03, .25) + (46 if j == cur and t < le(th, 0) + .2 else 0), 6 * math.sin(t * 3 + j)); drops(img, t, ts[j], x, y - 30, lighter(SOUP[v], 20), 8, .55)
    pip(img, t, 165, 1236, .70, flip=120 if cur % 2 == 0 else 50, lift=hop, joy=t > le(th, 0), mouth=None); chk(img, t, 935, 1236, 1.05, wing=cur % 2 == 1, hop=hop)
    headline(img, ("SING THE LETTERS!", "WHAT COMES NEXT?", "SING WITH ME!", "THE LAST ONES!")[v], f"{g[0]} to {g[-1]}", (YEL, AQUA, PINK, YEL)[v], eb(t, lt(th, 0))); tracker(img, t); return img

def cards_scene(t, v):                                      # four letters turn into pictures on their words
    th = THEMES[v]; ts = pic_t(v); img = cloth(v).copy(); cur = max([j for j in range(4) if t >= ts[j] - .03] or [-1]); hop = hop_arc(t, ts, .36, 50)
    if v == 3: d = ImageDraw.Draw(img); [d.line([(0, y), (W, y)], fill=(230, 220, 200), width=8) for y in (424, 834)]
    for j in range(4):
        x, y = (196, 884)[j % 2], (620, 1030)[j // 2]; q = (t - ts[j] + .1) / .26; on = q >= .5; sx = 1 if q <= 0 or q >= 1 else max(.04, abs(math.cos(math.pi * q))); z = eb(t, lt(th, 2) + .05 * j, .25) * (1 + .10 * pulse(t, [ts[j]], .4)); sp = card(v, j, on)
        if z > .05: put(img, sp.resize((max(2, int(sp.width * z * sx)), max(2, int(sp.height * z))), Image.LANCZOS), x, y, 3 * math.sin(t * 3 + j) if j == cur else 0)
    lean = 0 if cur < 0 else (-9 if cur % 2 == 0 else 9); pip(img, t, 540, 1232, .92, flip=120 if cur % 2 == 0 else 60, lift=hop, lean=lean, joy=t > ts[3]); 
    if cur >= 0: nm = PICS[v][cur]; headline(img, nm.upper() + "!", f"{nm[0].upper()} is for {nm}", lcol(nm[0]), eb(t, ts[cur] - .03, .2))
    else: headline(img, "LETTERS TO WORDS!", "What starts with this letter?", YEL, eb(t, lt(th, 2)))
    twinkles(img, t, ts[3], (380, 460, 700, 900), 9, 1.2, v + 3); tracker(img, t); return img

def ring_letters(img, t, letters, cx, cy, rx, ry, spd, size, front=None):
    for j, ch in enumerate(letters):
        a = t * spd + j * math.tau / len(letters); f = math.sin(a) > 0
        if front is None or f == front: let(img, ch, cx + rx * math.cos(a), cy + ry * math.sin(a) - 24 + 5 * math.sin(t * 6 + j), size * (.86 + .14 * math.sin(a)), 8 * math.sin(t * 4 + j))

def drop_in(t):                                             # V1: Pip throws the letters into the pot
    th = THEMES[0]; w = lambda i: wi(th, 1, i); img = room(0).copy(); G = 1225; cx, ry_ = 690, 900; T0 = [w(0) + j * (w(6) - w(0) + .1) / 7 for j in range(7)]; steam(img, t, cx, 860, 150); l = Lay((60, 1000, 330, 1240)); [(l.rr(76 + 14 * j, 1152 - 72 * j, 316 - 14 * j, 1222 - 72 * j, 12, darker(c, 40)), l.rr(82 + 14 * j, 1156 - 72 * j, 310 - 14 * j, 1214 - 72 * j, 10, c), l.rr(100 + 14 * j, 1176 - 72 * j, 180, 1190 - 72 * j, 5, WHITE)) for j, c in enumerate((BLUE, GREEN, RED))]; l.flush(img)
    bowl_parts(img, 0, cx, ry_, 350, "back"); landed = [j for j in range(7) if t > T0[j] + .5]
    for j in range(7):
        x1 = cx - 210 + 70 * j; y1 = ry_ - 10 + 24 * (j % 2); q = (t - T0[j]) / .5
        if q < 0: continue
        if q < 1: let(img, "ABCDEFG"[j], 230 + (x1 - 230) * q, 760 + (y1 - 760) * q - 300 * math.sin(math.pi * q), 110, -240 * q)
        else: let(img, "ABCDEFG"[j], x1, y1 - 18 + 8 * math.sin(t * 4 + j), 102, 8 * math.sin(t * 3 + j)); drops(img, t, T0[j] + .5, x1, y1, lighter(SOUP[0], 20), 9)
    bowl_parts(img, 0, cx, ry_, 350, "front"); act = any(0 <= t - x < .22 for x in T0); pip(img, t, 196, 1016, .86, flip=130 if act else 50, bob_amp=6, joy=len(landed) == 7); hp = hop_arc(t, [w(4), w(6)], .4, 40); chk(img, t, 985, G, 1.0, wing=True, hop=hp)
    burst2(img, t, w(4), "PLOP!", 700, 620, YEL, .8, 130, DEEP); headline(img, "PLOP, PLOP, PLOP!", "In go the letters", AQUA, eb(t, lt(th, 1))); tracker(img, t); return img
def stir(t):
    th = THEMES[0]; w = lambda i: wi(th, 3, i); img = room(0).copy(); cx, ry_ = 540, 930; a = t * 3.2; hop = hop_arc(t, [w(6)], .4, 40); bun(img, t, 130, 1225, .84, arms="up" if t > w(4) else "down", hop=hop); pip(img, t, cx, 1030, 1.1, flip=60, lean=7 * math.cos(a), bob_amp=6, joy=t > w(4), lift=hop); bowl_parts(img, 0, cx, ry_, 400, "back")
    ring_letters(img, t, "ABCDEFG", cx, ry_ + 8, 270, 44, 1.9, 128, False); ladle(img, cx + 160 + 30 * math.cos(a), 740, cx + 190 * math.cos(a), ry_ + 14 + 30 * math.sin(a)); ring_letters(img, t, "ABCDEFG", cx, ry_ + 8, 270, 44, 1.9, 128, True); bowl_parts(img, 0, cx, ry_, 400, "front"); chk(img, t, 985, 1225, 1.0, wing=t > w(4), hop=hop); steam(img, t, 860, 850, 40, 4)
    if t > w(4):
        l = Lay((0, 400, W, 900))
        for j, (x, y) in enumerate(((150, 720), (300, 540), (790, 540), (930, 700))):
            z = 50 * eb(t, w(4) + .1 * j, .3); yy = y + 12 * math.sin(t * 4 + j); [l.ell(x + z * .62 * dx, yy + z * .62 * dy, z * .62, z * .62, (60, 180, 90)) for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1))]; l.line([(x, yy), (x + z * .5, yy + z * 1.9)], 9, (50, 150, 76))
        l.flush(img)
    burst2(img, t, w(6), "GOOD LUCK!", 540, 520, YEL, 1.1, 120, DEEP); headline(img, "STIR, STIR, STIR!", "Round and round we go", YEL, eb(t, lt(th, 3))); tracker(img, t); return img

def blow(t):                                                # V2: blow on the hot soup and count to ten
    th = THEMES[1]; w = lambda i: wi(th, 1, i); img = room(1).copy(); G = 1225; cx, ry_ = 720, 930; t0 = lt(th, 1) + .15; n = min(10, 1 + int((t - t0) / ((le(th, 1) - t0) / 10))); blowing = w(0) <= t < w(4) - .05
    l = Lay((420, 1150, W, 1290)); [l.line([(cx - 200 + 60 * j, 1250), (cx + 40 + 60 * j, 1200)], 34, c) for j, c in enumerate(((130, 84, 56), (156, 104, 70), (130, 84, 56)))]; l.flush(img)
    bowl_parts(img, 1, cx, ry_, 330, "back"); [let(img, ch, cx - 215 + 72 * j, ry_ - 24 + 20 * (j % 2) + 7 * math.sin(t * 4 + j), 98, 8 * math.sin(t * 3 + j)) for j, ch in enumerate("HIJKLMN")]; bowl_parts(img, 1, cx, ry_, 330, "front")
    r = pip(img, t, 215, G, 1.12, flip=20, lean=-9 if blowing else 4, mouth=blowing or None, bob_amp=6, joy=t > w(6))
    if blowing:
        l = Lay((300, 560, W, 960))
        for j in range(5): q = (t * 1.6 + j * .2) % 1; x = 330 + 560 * q; y = 880 - 34 * (j - 2) - 70 * q; l.line([(x + 6 * k, y + 13 * math.sin(k / 3 + j)) for k in range(24)], 11, WHITE)
        l.flush(img)
    puffs(img, t, [(math.floor(t / .3) * .3 - .3 * j + .01, cx - 130 + 90 * ((math.floor(t / .3) - j) % 4), 850) for j in range(5)], .8, 1.4, (190 if blowing else 20, -190)); chk(img, t, 985, G, .95, wing=t > w(4), hop=hop_arc(t, [w(6)], .4, 40))
    if t >= t0: age = ((t - t0) / ((le(th, 1) - t0) / 10)) % 1 if n < 10 else 1; big_word(ImageDraw.Draw(img), (720, 610), str(n), int(270 * (1 + .12 * (1 - age))), LCOL[n % 7])
    headline(img, "BLOW, BLOW, BLOW!" if t < w(4) else "COUNT TO TEN!", "Hot soup needs to cool down", AQUA, eb(t, lt(th, 1))); tracker(img, t); return img
def spoon_up(t):                                            # Pip gets fished out too
    th = THEMES[1]; w = lambda i: wi(th, 3, i); img = room(1).copy(); cx, ry_ = 540, 1090; up = _sm((t - w(0)) / max(.3, w(5) - w(0))); sy = 1130 - 260 * up + 8 * math.sin(t * 4); sx = 470; tilt = 0
    bowl_parts(img, 1, cx, ry_, 500, "back", 1400); l = Lay((60, 380, W, 1330)); l.line(quad((sx + 300, sy - 6), (sx + 420, sy - 60), (sx + 500, sy - 300), (sx + 560, sy - 480)), 50, (150, 160, 184)); l.line(quad((sx + 300, sy - 10), (sx + 420, sy - 64), (sx + 500, sy - 304), (sx + 560, sy - 480)), 34, (206, 214, 230)); l.ell(sx, sy, 330, 74, (150, 160, 184)); l.ell(sx, sy + 4, 304, 58, darker(SOUP[1], 10)); l.flush(img)
    P = [(-250, -20), (-172, -80), (190, -84), (262, -14)]; [let(img, ch, sx + x, sy + y - 12 + 5 * math.sin(t * 5 + j), 118, 8 * math.sin(t * 3 + j)) for j, (ch, (x, y)) in enumerate(zip("HIMN", P))]
    pip(img, t, sx, int(sy + 60), .92, flip=120 if t > w(4) else 50, bob_amp=8, no_shadow=True, joy=t > w(5)); [let(img, ch, sx + x, sy + 34 + 5 * math.sin(t * 5 + j), 118, 8 * math.sin(t * 3 + j + 2)) for j, (ch, x) in enumerate(zip("JKL", (-130, 0, 130)))]
    l = Lay((60, int(sy) - 90, 900, int(sy) + 300)); l.poly([(sx + 330 * math.cos(a), sy + 74 * math.sin(a)) for a in (j * math.pi / 30 for j in range(31))] + [(sx + 330 * math.cos(a), sy + 190 * math.sin(a)) for a in (math.pi - j * math.pi / 30 for j in range(31))], (184, 194, 214)); l.line([(sx + 326 * math.cos(a), sy + 74 * math.sin(a)) for a in (j * math.pi / 30 for j in range(31))], 12, (232, 238, 248)); l.arc(sx - 40, sy + 40, 90, 60, 130, 14, WHITE); l.flush(img)
    d = ImageDraw.Draw(img); [d.ellipse([x - 9, y - 13, x + 9, y + 13], fill=SOUP[1]) for j in range(4) for x, y in ((sx - 150 + 100 * j, sy + 185 + ((t * 1.8 + j * .27) % 1) * 120),)]
    bowl_parts(img, 1, cx, ry_, 500, "front", 1400); [drops(img, t, w(0), x_, 1080, SOUP[1], 10, .8) for x_ in (170, 800)]; burst2(img, t, w(6), "HELLO, PIP!", 470, 480, YEL, 1.1, 110, DEEP); headline(img, "ONE BIG SPOON!", "Look who else is in the soup!", YEL, eb(t, lt(th, 3))); tracker(img, t); return img

def crouton(l, x, y, r, a): f = lambda u, v: (x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a))); l.poly([f(-1.06, -1.06), f(1.06, -1.0), f(1.0, 1.06), f(-1, 1)], (170, 104, 50)); l.poly([f(-.9, -.9), f(.9, -.86), f(.84, .9), f(-.86, .84)], (240, 186, 110)); [l.ell(*f(u, v), r * .1, r * .08, (214, 150, 80)) for u, v in ((-.4, -.3), (.3, .2), (-.2, .5), (.5, -.5))]
def seek(t):                                                # V3: letters hide under bread
    th = THEMES[2]; w = lambda i: wi(th, 1, i); img = cloth(2).copy(); comp(img, bowl_top(2), 90, 350); P = [(275, 690), (452, 640), (640, 650), (805, 700), (350, 895), (530, 880), (745, 905)]; l = Lay((90, 440, 990, 1200)); top = []
    for j, ((x, y), ch) in enumerate(zip(P, "OPQRSTU")):
        q = _sm((t - w(2) - .07 * j) / .35); let(img, ch, x, y + 6 * math.sin(t * 3 + j), 150 + 22 * q, 6 * math.sin(t * 3 + j)); a = j * 1.3; ox, oy = (math.cos(math.atan2(y - 790, x - 540)) * 150 * q, math.sin(math.atan2(y - 790, x - 540)) * 150 * q); q < .98 and crouton(l, x + 26 + ox, y + 26 + oy + 5 * math.sin(t * 3 + j), 72 * (1 - .75 * q), a + q * 2)
    l.flush(img); hop = hop_arc(t, [w(2), w(4), w(6)], .4, 46); [ring_hl(img, t, w(4) + .06 * j, le(th, 1) + .5, x, y, 96, WHITE) for j, (x, y) in enumerate(P)]; pip(img, t, 150, 1238, .70, flip=60 if t < w(4) else 120, lift=hop, joy=t > w(4)); bun(img, t, 920, 1238, .78, arms="up" if t > w(4) else "down", hop=hop)
    burst2(img, t, w(4), "I SEE THEM!", 540, 500, YEL, 1.0, 110, DEEP); headline(img, "CAN YOU SEE THEM?", "Who is under the bread?", PINK, eb(t, lt(th, 1))); tracker(img, t); return img
def slurp(t):                                               # V3: one long noodle of letters goes into Pip
    th = THEMES[2]; w = lambda i: wi(th, 3, i); img = room(2).copy(); y1 = w(3); q = min(1, max(0, (t - w(0)) / (y1 - w(0)))); z = 1.5; r = pip(img, t, 400, 1236, z, flip=30 if t < y1 else wave_flip(t), bob_amp=8, sway=2, mouth=True if t < y1 else None, joy=t > y1, lift=hop_arc(t, [w(3), w(4), w(5)], .36, 46)); bx, by = beak_xy(400, 1236, z, r[0]); by += 14
    cx, ry_ = 850, 1040; bowl_parts(img, 2, cx, ry_, 205, "back"); path = quad((bx, by), (bx + 150, by - 230), (bx + 420, by - 260), (cx, ry_), 60)
    if q < 1:
        i0 = 0; seg = path[:]; l = Lay((int(bx) - 30, 380, W, 1130)); end = int(60 * (1 - max(0, q - .6) / .4)); end > 1 and (l.line(seg[:end + 1], 24, (214, 160, 60)), l.line(seg[:end + 1], 15, (255, 224, 130))); l.flush(img)
        for j, ch in enumerate("OPQRSTU"):
            u = .16 + j * .13 - 1.15 * q + .0
            if .03 < u < 1: a = path[min(60, int(u * 60))]; let(img, ch, a[0], a[1], 122 * min(1, u / .3), 14 * math.sin(t * 9 + j))
    bowl_parts(img, 2, cx, ry_, 205, "front")
    for j in range(3): burst2(img, t, w(3 + j), "YUM!", (760, 860, 800)[j], (700, 860, 560)[j], (YEL, PINK, AQUA)[j], .7, 130, DEEP)
    hearts_up(img, t, y1, 400, 760, 1.6, 8, 3); headline(img, "SLUUURP!" if t < y1 else "YUM, YUM, YUM!", "Bye bye, noodle letters", ORANGE if t < y1 else YEL, eb(t, y1 if t >= y1 else lt(th, 3))); tracker(img, t); return img

def together(t):                                            # V4: a rainbow of all the letters over three friends
    th = THEMES[3]; w = lambda i: wi(th, 1, i); img = room(3).copy(); G = 1225; hop = hop_arc(t, [w(3), w(5)], .42, 56); T0 = lt(th, 1)
    glows(img, [(540, 900, 420, (255, 230, 170), 90)])
    for j, ch in enumerate(AZ):
        row = j // 13; a = math.radians(195 + (j % 13) * 150 / 12); R = (470, 372)[row]; z = eb(t, T0 + .035 * j, .25); let(img, ch, 540 + R * math.cos(a), 930 + R * 1.05 * math.sin(a) + 7 * math.sin(t * 5 + j * .7), (92, 78)[row] * z, 8 * math.sin(t * 3 + j))
    bun(img, t, 235, G, 1.0, arms="up", hop=hop); chk(img, t, 850, G, 1.4, wing=True, hop=hop); pip(img, t, 540, G, 1.05, flip=60 if t < w(3) else 90 if t < w(5) else 120, lift=hop, joy=t > w(5)); burst2(img, t, w(3), "YOU!", 540, 690, AQUA, .5, 120, DEEP); burst2(img, t, w(5), "ME!", 540, 690, YEL, .8, 130, DEEP); hearts_up(img, t, w(5), 540, 760, 1.4, 7, 6)
    headline(img, "ALL THE LETTERS!", "You can sing them all", PINK, eb(t, lt(th, 1))); tracker(img, t); return img
def a_to_z(t):                                              # A walks round the big table to Z
    th = THEMES[3]; w = lambda i: wi(th, 3, i); img = cloth(3).copy(); T0, T1 = w(0), w(6) - .05; n = min(26, max(0, (t - T0) / (T1 - T0) * 26 + 1)); glows(img, [(540, 830, 380, (150, 150, 255), 120)]); d = ImageDraw.Draw(img); P = []
    per = [(110 + 143.3 * j, 480) for j in range(7)] + [(970, 480 + 116 * j) for j in range(1, 7)] + [(970 - 143.3 * j, 1176) for j in range(1, 7)] + [(110, 1176 - 116 * j) for j in range(1, 6)]
    per = [(110 + 143.3 * j, 470) for j in range(7)] + [(970, 470 + 100 * j) for j in range(1, 7)] + [(970 - 143.3 * j, 1180) for j in range(0, 7)] + [(110, 1080 - 100 * j) for j in range(0, 6)]
    d.line([per[j] for j in range(26)], fill=(120, 120, 210), width=18, joint="curve")
    for j, ch in enumerate(AZ):
        if j < int(n): age = min(1, (n - j) / 3); let(img, ch, per[j][0], per[j][1] + 5 * math.sin(t * 6 + j), 84 + 60 * (1 - age) + (26 if t > T1 and ch in "AZ" else 0), 6 * math.sin(t * 4 + j))
        else: x, y = per[j]; d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(150, 150, 236))
    hop = hop_arc(t, [w(6), w(6) + .45], .42, 60); pip(img, t, 540, 1110, 1.12, flip=wave_flip(t), lift=hop, joy=t > T1); chk(img, t, 290, 1110, .9, wing=True, hop=hop); bun(img, t, 790, 1110, .74, arms="up", hop=hop); confetti(img, t, w(6), 1.8, 36, 4, 460)
    headline(img, "A TO Z!" if t < T1 else "YOU DID IT!", "All twenty-six letters", YEL, eb(t, T1 if t >= T1 else lt(th, 3))); tracker(img, t); return img
def verse(v, r1, r3):
    def fn(t): r = role_at(t, THEMES[v]); return letters_scene(t, v) if r == 0 else r1(t) if r == 1 else cards_scene(t, v) if r == 2 else r3(t)
    return fn

# ---------------------------------------------------------------- lyrics
COLW = {"drop": AQUA, "pot": ORANGE, "me": YEL, "apple": RED, "ball": PIPC, "cat": ORANGE, "duck": YEL, "stir": AQUA, "round": YEL, "luck": LEAF, "blow": AQUA, "cool": PIPC, "count": PINK, "ten": YEL, "hat": LAV, "jelly": PINK, "kite": ORANGE, "moon": YEL, "fish": AQUA, "big": YEL, "spoon": AQUA, "see": YEL, "too": PINK, "owl": ORANGE, "penguin": PIPC, "queen": PINK, "sun": YEL, "slurp": ORANGE, "letters": YEL, "yum": PINK, "all": PINK, "van": AQUA, "wagon": RED, "yak": ORANGE, "zoo": LEAF, "through": YEL, "twenty": AQUA, "six": YEL, "know": PINK, "little": PINK, "short": ORANGE, "tall": YEL, "alphabet": AQUA, "soup": ORANGE, "cook": YEL, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): k = _key(w); return lcol(k) if len(k) == 1 else COLW.get(k, (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 78 if len(L["words"][0][0]) == 2 and L["role"] == 0 else 74)

# ---------------------------------------------------------------- intro + outro
def scene_intro(t):
    P = TITLE_T[0] - .1; g = TITLE_T[2] - .05; img = room(0).copy(); cx, ry_ = 540, 960; up = ease_back(min(1, t / .35 + .55)); hop = hop_arc(t, [TITLE_T[1], g, TITLE_T[4]], .4, 40); bowl_parts(img, 0, cx, ry_, 440, "back"); steam(img, t, 540, 900, 260, 4)
    pip(img, t, 540, int(1180 - 60 * up), 1.12, flip=120 if t < P or t > g else 60, lift=hop, joy=t > g, mouth=True if t < P else None, no_shadow=True, bob_amp=10)      # Pip pops up out of the bowl
    for j, ch in enumerate("ABCXYZ"):                      # letters jump out like a fountain, then stay around Pip
        x1, y1 = ((150, 760), (215, 560), (330, 880), (750, 880), (865, 560), (930, 760))[j]; q = min(1, (t + .62) / .85); let(img, ch, 540 + (x1 - 540) * q, 950 + (y1 - 950) * q - 150 * math.sin(math.pi * q) + 10 * math.sin(t * 4 + j), 170, 12 * math.sin(t * 3 + j) + 200 * (1 - q))
    bowl_parts(img, 0, cx, ry_, 440, "front"); [drops(img, t, -.12, x_, 960, lighter(SOUP[0], 40), 12, .8) for x_ in (250, 830)]; chk(img, t, 985, 1225, 1.05, wing=True, hop=hop); d = ImageDraw.Draw(img); confetti(img, t, TITLE_T[4], 1.6, 28, 4, 440)
    if t < P: big_word(d, (540, 130), "LETTERS", 190, YEL); big_word(d, (540, 325), "IN MY SOUP?!", 160, WHITE)
    else:
        big_word(d, (540, 140), "ALPHABET SOUP!", int(150 * ease_back(min(1, (t - P) / .35))), YEL)
        if t > g: big_word(d, (540, 310), "Cook with Pip!", int(124 * eb(t, g)), WHITE)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74); return img
def scene_outro(t):
    d0 = 18 * BAR; l2 = lt("outro", 1)
    if t < l2:                                             # 26!
        o = lambda i: wi("outro", 0, i); img = cloth(2).copy(); q0 = t - d0; d = ImageDraw.Draw(img)
        for j, ch in enumerate(AZ): x = 60 + (j * 197) % 960; y = 420 + ((j * 263) + 210 * t) % 840; let(img, ch, x, y, 88, 20 * math.sin(t * 3 + j))
        glows(img, [(540, 800, 420, (255, 255, 230), 200)]); hop = hop_arc(t, [o(0), o(1), o(3), o(5)], .4, 54); bun(img, t, 200, 1232, 1.0, arms="up", hop=hop); chk(img, t, 890, 1232, 1.4, wing=True, hop=hop); pip(img, t, 540, 1232, 1.15, flip=wave_flip(t), lift=hop, joy=t > o(3)); z = eb(t, o(0) - .05, .3); headline(img, "HOW MANY LETTERS?", "In the whole alphabet", YEL, eb(t, d0))
        if z > .05: big_word(d, (540, 480), "26", int(330 * z * (1 + .06 * pulse(t, [o(1), o(5)]))), YEL)
        confetti(img, t, o(5), 1.6, 36, 6, 440); return img
    if t < END_T:                                          # big / little, short / tall
        o = lambda i: wi("outro", 1, i); img = room(3).copy(); G = 1225; now = max([j for j, i in enumerate((0, 2, 3, 5)) if t >= o(i) - .05] or [0]); st = o((0, 2, 3, 5)[now]); q = eb(t, st - .05, .3); hop = hop_arc(t, [o(0), o(2), o(3), o(5), o(5) + .5, o(5) + 1], .4, 44)
        tall = 1 + .22 * q if now == 3 else 1; sh = now == 2
        if now < 2: let(img, "A", 235, 880, 430 + (50 * pulse(t, [o(0)], .4)), 4 * math.sin(t * 3)); now == 1 and let(img, "a", 880, 1050, 200 * q, 6 * math.sin(t * 4), LCOL[4]); pip(img, t, 560, G, 1.1 if now == 0 else .8, flip=120 if now == 0 else 20, lift=hop, joy=True); now == 0 and chk(img, t, 880, G, 1.0, wing=True, hop=hop)
        else:
            pip(img, t, 540, G, (.62 if sh else .62 + .72 * q), flip=10 if sh else 120, lift=hop, joy=True); let(img, "i", 205, 1080, 210, 5 * math.sin(t * 4), LCOL[4]); let(img, "T", 862, 870 if now == 3 else 960, (300 + 130 * q) if now == 3 else 260, 3 * math.sin(t * 3)); now == 3 and confetti(img, t, st, 2, 36, 9, 440)
        headline(img, ("BIG!", "LITTLE!", "SHORT!", "TALL!")[now], ("Capital A", "Small a", "Get down low like Pip", "Stretch up to the sky")[now], (YEL, PINK, ORANGE, AQUA)[now], eb(t, st - .05, .2)); tracker(img, t); return img
    img = room(2).copy(); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); [let(img, ch, x, y + 12 * math.sin(t * 4 + j), 210, 10 * math.sin(t * 3 + j)) for j, (ch, x, y) in enumerate((("A", 150, 560), ("B", 160, 830), ("C", 920, 560), ("Z", 925, 830)))]; bun(img, t, 150, 1225, .74, arms="up", hop=hy); chk(img, t, 930, 1225, 1.2, wing=True, hop=hy); pip(img, t, 540, 1225, 1.45, flip=wave_flip(t), lift=hy, joy=True); hearts_up(img, t, END_T + .2, 540, 640, 2.4, 9, 5); d = ImageDraw.Draw(img)
    big_word(d, (540, 140), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 310), "Which letter do you like best?", font(int(68 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "tomato": verse(0, drop_in, stir), "pea": verse(1, blow, spoon_up), "pumpkin": verse(2, seek, slurp), "beet": verse(3, together, a_to_z)}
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

