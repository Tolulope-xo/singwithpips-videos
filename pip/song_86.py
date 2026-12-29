"""Sing with Pip #86 — "Bird Beaks! Guess with Pip!" — original GUESS-THE-BEAK song for National Bird Day (5 Jan).
Only a giant beak pokes into the picture; two clues show what it is good for, then the whole bird pops out.
Pelican = bucket, hummingbird = straw, toucan = long grabber, and the last beak belongs to... Pip!
Original rhyme + tune (F major, 76 BPM "bird-band soca"). Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 76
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
THEMES = ["scoop", "sip", "pick", "neat"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (F-Dm | Bb-C7 | Gm-Bbm | C7-F)
MEL = [["C5", "A4", "C5", "F5", "D5", "F5", "D5"], ["D5", "F5", "D5", "A#4", "C5", "E5", "G5"],
       ["G5", "G5", "F5", "D5", "C#5", "F5", "C#5"], ["C5", "C5", "E5", "G5", "A5", "G5", "F5"]]
MO = [["A5", "F5", "G5", "E5", "F5", "D5", "C5"], ["D5", "D5", "F5", "G5", "A5", "G5", "F5"]]
VERSES = [
    ("scoop", ["Look, a beak that is so wide!", "Scoop! The wa-ter goes in-side!", "Can you guess it? Yes, you can!", "It's the big white pel-i-can!"]),
    ("sip", ["Like a straw, so long and thin!", "In the flow-er, dip it in!", "Fast-est wings you ev-er heard!", "It's a lit-tle hum-ming-bird!"]),
    ("pick", ["See this beak, so big and bright!", "Pick-ing ber-ries, left and right!", "Who can reach them? Guess, guess who!", "It's a tou-can! Peek-a-boo!"]),
    ("neat", ["One more beak, so small and neat!", "Or-ange beak and or-ange feet!", "Wad-dling up, who can it be?", "Look, it's Pip! It's me, it's me!"]),
]
OUTRO = ["Scoop and sip and pick and peck!", "Ev-ery beak is just the best!"]
TITLE_WORDS = ["Bird", "Beaks!", "Guess", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("scoop", 2, 6), ("sip", 6, 10), ("pick", 10, 14), ("neat", 14, 18), ("outro", 18, 22)]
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
def rev_t(): return [wi(A_, 3, 4), wi(B_, 3, 3), wi(C_, 3, 2), wi(D_, 3, 2)]       # the word that names the bird
def out_t(): return [wi("outro", 0, j) for j in (0, 2, 4, 6)]

def sfx_events():
    ev = [(.0, ("whoosh", 0)), (.3, ("chirp", 0)), (TITLE_T[0], ("tada", 0)), (TITLE_T[2], ("chirp", 1)), (TITLE_T[-1], ("shine", 0))]
    for th in THEMES[:3]: ev += [(lt(th, 0), ("whoosh", 1)), (lt(th, 2) + .1, ("rustle", 0)), (lt(th, 3), ("whoosh", 0))]
    ev += [(x, ("tada", 0)) for x in rev_t()] + [(x + .5, ("chirp", j)) for j, x in enumerate(rev_t()[:3])]
    ev += [(wi(A_, 0, 6), ("boing", 0)), (wi(A_, 1, 0), ("splash", 0)), (wi(A_, 1, 2), ("splash", 1)), (wi(A_, 1, 4), ("drip", 1)), (wi(A_, 2, 4), ("pop", 0)), (wi(A_, 2, 6), ("pop", 2))]
    ev += [(wi(B_, 0, 4), ("grow", 0)), (wi(B_, 1, 3), ("drip", 0)), (wi(B_, 1, 5), ("drip", 2)), (wi(B_, 2, 0), ("hum", 0)), (wi(B_, 3, 0), ("hum", 1))]
    ev += [(wi(C_, 0, 6), ("shine", 0)), (wi(C_, 1, 1), ("pop", 0)), (wi(C_, 1, 2), ("pop", 2)), (wi(C_, 1, 4), ("pop", 4)), (wi(C_, 2, 4), ("pop", 0)), (wi(C_, 2, 5), ("pop", 1)), (wi(C_, 3, 3), ("boing", 1))]
    ev += [(wi(D_, 0, 0), ("pop", 0)), (wi(D_, 0, 4), ("shine", 0)), (wi(D_, 1, 1), ("bell", 3)), (wi(D_, 1, 4), ("boing", 0))] + [(wi(D_, 2, 0) + BAR / 8 * j, ("tap", j % 2)) for j in range(6)] + [(wi(D_, 3, 2), ("splash", 2)), (wi(D_, 3, 4), ("bell", 5)), (wi(D_, 3, 6), ("bell", 8))]
    ev += [(x, ("bell", 2 * j)) for j, x in enumerate(out_t())] + [(out_t()[0], ("splash", 0)), (out_t()[1], ("drip", 1)), (out_t()[2], ("pop", 2)), (out_t()[3], ("tap", 0)), (wi("outro", 1, 5), ("tada", 0)), (wi("outro", 1, 0), ("chirp", 0)), (END_T, ("tada", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 16                       # Q = a sixteenth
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
    def bass(m, d=.3): t = T(d); f = midi_f(m); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9))) * np.exp(-t * 3) * env(t, d, .005, .05)
    @functools.lru_cache(None)
    def ks(m, d=.4):                                       # plucked nylon guitar
        p = int(SR / midi_f(m)); b = np.random.default_rng(m).uniform(-1, 1, p); b = (b + np.roll(b, 1) + np.roll(b, 2)) / 3; k = int(d * SR) // p + 1; o = []
        for _ in range(k): o.append(b); b = .5 * (b + np.roll(b, 1)) * .985
        t = T(d); return np.concatenate(o)[:len(t)] * env(t, d, .002, .08)
    @functools.lru_cache(None)
    def tuba(m, d=.3): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.6 for h in range(1, 6)) * env(t, d, .02, .08)
    @functools.lru_cache(None)
    def picc(m, d=.28): t = T(d); f = midi_f(m) * (1 + .012 * np.sin(2 * np.pi * 9 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .12 * np.sin(2 * p)) * env(t, d, .02, .06)
    @functools.lru_cache(None)
    def mar(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 28)) * env(t, d, .001)
    @functools.lru_cache(None)
    def bsn(m, d=.24): t = T(d); f = midi_f(m); return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, .6), (2, 1), (3, .7), (4, .35), (5, .2))) * env(t, d, .015, .05)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def brass(m, d=.16): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 8)) * env(t, d, .01, .05)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(52 + 80 * np.exp(-t * 45)) / SR) * np.exp(-t * 16)
    @functools.lru_cache(None)
    def snr(): t = T(.13); return (.6 * noise(.13, 1500, 7000, 3) + .5 * np.sin(2 * np.pi * 210 * t)) * np.exp(-t * 28)
    @functools.lru_cache(None)
    def shk(): t = T(.05); return noise(.05, 5000, 11000, 8) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def tap(a=0): t = T(.07); return np.sin(2 * np.pi * (980 - 240 * a) * t) * np.exp(-t * 70)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"F": ((65, 69, 72), 41), "Dm": ((65, 69, 74), 38), "Bb": ((65, 70, 74), 46), "C7": ((64, 70, 72), 36), "Gm": ((67, 70, 74), 43), "Bbm": ((65, 70, 73), 46)}
    V = [["F", "Dm"], ["Bb", "C7"], ["Gm", "Bbm"], ["C7", "F"]]
    bars = [["F", "Bb"], ["Gm", "C7"]] + V * 4 + [["Bb", "F"], ["Gm", "Gm"], ["C7", "C7"], ["F"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:                                        # last hit: two brass stabs + a rolling guitar chord
            for x, d in ((0, .16), (3 * Q, .5)): [add(brass(m, d), t0 + x, .05) for m in (53, 65, 69, 72, 77)]; add(kick(), t0 + x, .5); add(snr(), t0 + x, .2); add(bass(41, d + .3), t0 + x, .4)
            [add(ks(m, 1.6), t0 + 6 * Q + .06 * j, .2) for j, m in enumerate((53, 60, 65, 69, 72, 77, 81))]; continue
        guess = role == 2; tip = vi == 3 and role < 2
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half
            if guess:                                      # guessing bar: the band drops to a ticking clock
                [add(tap(q % 2), h0 + 2 * q * Q, .10) for q in range(4)]; add(bass(r, .5), h0, .3); [add(ks(m), h0 + j * .03, .12) for j, m in enumerate(cv)]
                if ci == 1: [add(snr(), h0 + (4 + q) * Q, .05 + .04 * q) for q in range(4)]
                continue
            for q, m, a in ((0, r, .34), (3, r, .24), (6, r + 7, .28)): add(bass(m), h0 + q * Q, a)
            [add(kick(), h0 + q * Q, .34) for q in (0, 4)]; [add(shk(), h0 + q * Q, .05 if q % 2 else .035) for q in range(8)]
            if not tip: [add(snr(), h0 + q * Q, g) for q, g in ((3, .10), (6, .15))]                            # soca 3-3-2 snare
            else: [add(tap(q % 2), h0 + 2 * q * Q, .07) for q in range(4)]
            for q in (2, 6): [add(ks(m, .22), h0 + q * Q + .008 * j, .15) for j, m in enumerate(cv)]
            [add(ks(cv[(q // 2) % 3] + 12, .3), h0 + q * Q, .07) for q in (1, 3, 5, 7)]
            if vi == 0: [add(tuba(r + (0 if q == 0 else 7), .26), h0 + q * Q, .11) for q in (0, 4)]
            if vi == 1: [add(picc(cv[q % 3] + 24, .08), h0 + q * Q, .02) for q in range(8)]
            if vi == 2: [add(mar(cv[(q * 2) % 3] + 12), h0 + q * Q, .07) for q in (0, 1, 3, 4, 6)]
            if vi == 3: [add(bsn(r + 12 + (0, 7)[q // 4], .2), h0 + q * Q, .06) for q in (0, 4)]
            if role == 3 or b >= 18: [add(brass(m, .12), h0 + q * Q, .022) for q in (3, 6) for m in cv]
        if role == 3 or b in (1, 20): [add(snr(), t0 + BAR - (4 - j) * Q, .07 + .03 * j) for j in range(4)]
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; vi = THEMES.index(L["theme"]) if L["theme"] in THEMES else 4
            fn, up = ((mar, 0), (picc, 12), (mar, 12), (bsn, 0), (picc, 12))[vi]; add(fn(N[m] + up), x, .2 if with_lead else .06)
    for k, m in enumerate(("F5", "A5", "C6", "A5", "D6", "C6", "F6")): add(picc(N[m], .24), k * BAR / 8 + .02, .06)
    SC = [77, 79, 81, 82, 84, 86, 88, 89, 91, 93, 94, 96, 98]
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "whoosh": t = T(.4); add(noise(.4, 700, 4500, 20 + a) * np.sin(np.pi * t / .4) ** 2, st, .10)
        elif kind == "rustle": [add(noise(.12, 2500, 8000, 50 + j) * np.sin(np.pi * T(.12) / .12), st + .15 * j, .06) for j in range(4)]
        elif kind == "splash": t = T(.5); add(noise(.5, 500, 5000, 60 + a) * np.minimum(1, t / .02) * np.exp(-t * 9), st, .2); [add(slide(.07, 600 + 150 * j, 1300 + 200 * j), st + .12 + .07 * j, .06) for j in range(4)]
        elif kind == "chirp": [add(slide(.07, 2300 + 200 * a, 3500 + 250 * a), st + dx, .05) for dx in (0, .1, .2, .42, .52)]
        elif kind == "hum": t = T(1.3); add(sum(np.sin(2 * np.pi * 92 * h * t) / h for h in (1, 2, 3, 4, 5)) * (.6 + .4 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / 1.3) ** .6, st, .05)
        elif kind == "drip": add(slide(.1, 900 + 160 * a, 1900 + 240 * a), st, .12); add(slide(.07, 1500, 2500), st + .11, .05)
        elif kind == "tap": add(tap(a), st, .16)
        elif kind == "grow": t = T(.6); f = 300 * 2 ** (1.6 * t / .6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .6, .03, .1), st, .10)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 980 + 130 * a), st, .13)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .04) for j in range(7)]
        elif kind == "bell": add(bell(SC[min(a, 12)] + 12, .9), st, .07)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .06) for j, m in enumerate((65, 69, 72, 77, 81))]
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

# ---------------------------------------------------------------- the birds (original designs, all face left on a 1000 x 1000 sheet)
BEAK_AT = {"pelican": (440, 300), "hummingbird": (365, 398), "toucan": (440, 290)}      # where the beak joins the face
def quad(p0, p1, p2, p3, n=24): return bez(p0, p1, p2, p3, n)
def eye(l, x, y, r, joy=False):
    if joy: l.arc(x, y + r * .5, r * .95, 200, 340, r * .42, INK)
    else: l.ell(x, y, r, r * 1.12, INK); l.ell(x - r * .28, y - r * .38, r * .36, r * .4, WHITE); l.ell(x + r * .3, y + r * .42, r * .17, r * .2, WHITE)
@functools.lru_cache(maxsize=80)
def bird(kind, part="all", a=0, wat=0, joy=False):
    """a = beak opening (pelican, toucan) in 0..4 or wing pose 0..3 (hummingbird); wat = water in the pouch 0..4."""
    l = Lay((0, 0, 1000, 1000)); full = part == "all"
    if kind == "pelican":
        W1, W2, W3 = (255, 255, 255), (222, 232, 244), (70, 78, 104)
        if full:
            [(l.rr(x - 13, 830, x + 13, 940, 10, ORANGE), l.poly([(x - 72, 958), (x + 18, 922), (x + 40, 958)], ORANGE)) for x in (600, 710)]
            l.poly([(800, 640), (985, 700), (960, 740), (985, 775), (790, 800)], W2); l.ell(655, 700, 232, 178, W2); l.ell(648, 690, 224, 168, W1)
            nk = quad((560, 720), (400, 610), (640, 470), (540, 300)); l.line(nk, 142, W2); l.line(nk, 128, W1)
            [l.poly([(590, 210 + 22 * j), (690 - 12 * j, 176 + 40 * j), (596, 256 + 22 * j)], W2) for j in range(3)]; l.ell(535, 290, 112, 108, W2); l.ell(533, 288, 105, 101, W1)
            wg = [(560, 640)] + quad((560, 640), (680, 540), (860, 600), (900, 760)) + quad((900, 760), (800, 790), (640, 800), (560, 640)); l.poly(wg, W2); [l.poly([(760 + 44 * j, 690 + 10 * j), (806 + 44 * j, 700 + 14 * j), (850 + 34 * j, 800 - 4 * j), (790 + 40 * j, 790)], W3) for j in range(3)]
        op = a / 4; dr = 95 * op; tip = (82, 432 + 58 * op); jaw = [(448, 330)] + quad((448, 330), (440, 470 + dr), (250, 545 + dr), tip)
        l.poly(jaw, (240, 150, 60)); inn = [(438, 336)] + quad((438, 336), (428, 455 + dr), (250, 524 + dr), (100, 434 + 58 * op)); l.poly(inn, (255, 205, 96))
        if wat: lv = 560 + dr - 42 * wat; l.poly([(x, max(y, lv - .12 * (x - 250))) for x, y in inn], (90, 180, 250)); [l.ell(x, lv + dy, 9, 9, WHITE) for x, dy in ((250, 34), (310, 22), (360, 42)) if wat > 1]
        up = [(446, 246)] + quad((446, 246), (320, 300), (180, 352), (70, 396)) + [(48, 420), (62, 462), (84, 440)] + quad((84, 440), (200, 412), (320, 370), (446, 342)); l.poly(up, (236, 128, 40)); l.poly([(440, 256)] + quad((440, 256), (320, 308), (190, 360), (92, 402)) + quad((92, 420), (200, 396), (320, 352), (440, 330)), (255, 168, 60)); l.line([(420, 296), (260, 352), (130, 402)], 9, (255, 206, 130)); l.ell(56, 440, 13, 24, RED)
        if full: l.ell(498, 268, 40, 38, (255, 222, 120)); eye(l, 500, 266, 25, joy); l.ell(560, 330, 26, 16, (255, 176, 190))
    elif kind == "hummingbird":
        G1, G2, G3 = (24, 150, 120), (52, 196, 150), (140, 236, 180)
        def wing(front):
            ang = (-118, -62, -20, 26)[a] + (0 if front else -16); L_ = 400 if a in (0, 1) else 370; leaf(l, 575 if front else 545, 520, ang, L_, .22, (150, 224, 240) if front else (120, 196, 224), (206, 246, 255))
        if part in ("all", "wings"): wing(False)
        if full:
            [l.poly([(690, 690), (720, 660), (890 - 34 * j, 880 + 40 * j), (840 - 44 * j, 900 + 40 * j)], (G1, G2, G1)[j]) for j in range(3)]
            bd = [(400, 450)] + quad((400, 450), (380, 640), (560, 780), (740, 740)) + quad((740, 740), (760, 600), (660, 440), (500, 380)); l.poly(bd, G1); l.poly([(412, 460)] + quad((412, 460), (400, 630), (560, 760), (724, 726)) + quad((724, 726), (740, 610), (650, 450), (500, 392)), G2)
            l.poly([(410, 500)] + quad((410, 500), (400, 640), (540, 750), (660, 734)) + quad((660, 734), (560, 680), (500, 600), (500, 500)), (240, 250, 240)); l.ell(455, 392, 104, 100, G1); l.ell(453, 390, 97, 93, G2)
            l.poly([(372, 440)] + quad((372, 440), (400, 560), (510, 560), (536, 440)), (236, 50, 110)); [l.ell(x, y, 11, 11, (255, 120, 170)) for x, y in ((420, 470), (460, 480), (500, 466), (440, 505), (480, 508))]; l.ell(470, 326, 50, 20, G3)
            [l.line([(560 + 40 * j, 700 + 6 * j), (552 + 40 * j, 742)], 9, INK) for j in range(2)]
        l.poly([(380, 374)] + quad((380, 374), (260, 384), (140, 396), (28, 420)) + quad((28, 428), (140, 412), (260, 412), (380, 424)), (40, 44, 70)); l.line(quad((372, 390), (260, 392), (150, 402), (60, 418)), 6, (110, 116, 150))
        if full: eye(l, 432, 376, 27, joy); l.ell(490, 420, 22, 14, (255, 176, 190))
        if part in ("all", "wings"): wing(True)
    else:
        K, K2 = (38, 40, 62), (64, 68, 98)
        if full:
            l.poly([(700, 740), (820, 700), (900, 985), (790, 995)], K2); l.ell(640, 630, 190, 238, K2); l.ell(636, 626, 182, 230, K)
            l.ell(545, 300, 140, 134, K2); l.ell(543, 300, 133, 127, K); l.poly([(440, 330)] + quad((440, 330), (400, 560), (520, 640), (620, 520)) + quad((620, 520), (650, 440), (610, 380), (560, 350)), (255, 244, 170)); l.poly([(476, 566)] + quad((476, 566), (520, 622), (590, 600), (612, 540)) + quad((612, 520), (580, 580), (520, 600), (470, 540)), RED)
            wg = [(640, 520)] + quad((640, 520), (800, 480), (860, 700), (780, 830)) + quad((780, 830), (690, 790), (620, 680), (640, 520)); l.poly(wg, K2); [l.line(quad((680 + 34 * j, 600), (740 + 26 * j, 640), (770 + 14 * j, 720), (762 + 8 * j, 780 - 20 * j)), 8, K) for j in range(3)]
            [(l.rr(x - 14, 840, x + 14, 900, 10, PIPC), [l.rr(x - 48 + 32 * j, 884, x - 22 + 32 * j, 926, 12, PIPC) for j in range(3)]) for x in (590, 690)]
        op = a / 4; lo = lambda x, y: (x, y + op * (440 - x) * .26)
        l.poly([lo(*p) for p in [(446, 318)] + quad((446, 318), (300, 330), (170, 350), (84, 420)) + quad((84, 420), (190, 420), (330, 408), (446, 392))], (228, 96, 40)); l.poly([lo(*p) for p in [(84, 420), (118, 384), (180, 366), (186, 414), (130, 420)]], (40, 40, 60))
        T = quad((446, 176), (300, 110), (90, 160), (40, 400)); Bt = quad((40, 400), (110, 330), (300, 326), (446, 338)); l.poly(T + Bt, (232, 110, 30)); l.poly(quad((440, 188), (300, 124), (106, 172), (54, 372)) + quad((70, 350), (130, 316), (300, 312), (440, 324)), (255, 160, 40)); l.poly(quad((440, 188), (300, 124), (150, 150), (92, 262)) + quad((92, 262), (170, 200), (300, 190), (440, 236)), (255, 222, 70))
        l.poly(T[19:] + Bt[:7] + [(120, 262), (104, 228)], (40, 40, 60)); l.poly([(x_, y_) for x_, y_ in ((250, 262), (330, 250), (420, 262), (420, 286), (330, 276), (250, 286))], (90, 200, 110)); l.poly([(430, 170), (462, 180), (462, 396), (430, 392)], (40, 40, 60))
        if full: l.ell(530, 262, 62, 60, (90, 190, 255)); l.ell(530, 262, 43, 42, (255, 170, 60)); eye(l, 530, 262, 26, joy); l.ell(590, 342, 24, 15, (255, 176, 190))
    return l.im.resize((1000, 1000), Image.LANCZOS)
_BC = {}
def bird_at(img, kind, x, y, s, ang=0, part="all", a=0, wat=0, joy=False, flip=False, ax=None):
    """paste the bird so that its beak root (or ax) sits at x, y, turned by ang around that point (+ = beak tip down)."""
    key = (kind, part, a, wat, joy, flip, round(s, 2)); bx, by = ax or BEAK_AT[kind]
    if key not in _BC:
        if len(_BC) > 40: _BC.clear()
        sp = bird(kind, part, a, wat, joy); sp = sp.transpose(Image.FLIP_LEFT_RIGHT) if flip else sp; _BC[key] = sp.resize((int(1000 * s), int(1000 * s)), Image.LANCZOS)
    sp = _BC[key]
    if flip: bx = 1000 - bx; ang = -ang
    vx, vy, th = (bx - 500) * s, (by - 500) * s, math.radians(ang); X = x - (vx * math.cos(th) + vy * math.sin(th)); Y = y - (-vx * math.sin(th) + vy * math.cos(th)); put(img, sp, X, Y, ang)
def tip_xy(kind, x, y, s, ang=0):
    tx, ty = {"pelican": (56, 440), "hummingbird": (28, 424), "toucan": (40, 400)}[kind]; bx, by = BEAK_AT[kind]; vx, vy, th = (tx - bx) * s, (ty - by) * s, math.radians(ang); return x + vx * math.cos(th) + vy * math.sin(th), y - vx * math.sin(th) + vy * math.cos(th)
def flap(t): return int(t * 15) % 4 if int(t * 15) % 8 < 4 else 3 - int(t * 15) % 4
def berry(l, x, y, r, c=(226, 40, 90)): l.ell(x, y, r, r, darker(c, 40)); l.ell(x, y, r * .9, r * .9, c); l.ell(x - r * .3, y - r * .35, r * .24, r * .2, WHITE); l.poly([(x, y - r * .8), (x - r * .5, y - r * 1.35), (x + r * .1, y - r * 1.1), (x + r * .6, y - r * 1.4)], STEM)

# ---------------------------------------------------------------- four bird homes
@functools.lru_cache(maxsize=8)
def place_bg(k):
    if k == 0:                                             # blue bay with a lighthouse
        im = vgrad((96, 190, 250), (222, 246, 255)).convert("RGBA"); l = Lay(); [l.ell(x, y, r, r * .55, WHITE) for x, y, r in ((140, 520, 90), (220, 505, 70), (80, 535, 60), (880, 470, 100), (970, 490, 80), (800, 492, 60))]
        l.rr(0, 860, W, H, 0, (60, 170, 215)); l.poly([(560, 866), (700, 800), (880, 770), (1080, 790), (1080, 866)], (150, 200, 130)); l.poly([(866, 780), (884, 560), (956, 560), (974, 780)], WHITE); [l.poly([(866 + 6 * j * 1.2, 760 - 70 * j), (974 - 6 * j * 1.2, 760 - 70 * j), (971 - 6 * j * 1.2, 726 - 70 * j), (869 + 6 * j * 1.2, 726 - 70 * j)], RED) for j in range(3)]; l.rr(890, 516, 950, 562, 6, YEL); l.poly([(876, 518), (964, 518), (920, 476)], RED)
        for y in range(890, 1240, 46): [l.arc(x + (y * 7 % 90), y, 34, 200, 340, 5, (130, 212, 240)) for x in range(0, W, 180)]
        l.rr(0, 1190, W, H, 0, (240, 214, 160)); l.poly([(0, 1200)] + [(x, 1186 + 12 * math.sin(x / 60)) for x in range(0, W + 21, 20)] + [(W, 1220), (0, 1220)], (255, 236, 190)); rng = random.Random(4); [l.ell(rng.uniform(0, W), rng.uniform(1240, H), rng.uniform(8, 26), rng.uniform(6, 14), rng.choice([(226, 194, 140), (255, 232, 190)])) for _ in range(50)]
    elif k == 1:                                           # misty flower valley
        im = vgrad((196, 176, 246), (255, 224, 226)).convert("RGBA"); l = Lay(); [l.poly([(0, 1300)] + [(x, y0 - 60 * math.sin(x / f + p) - 30 * math.sin(x / 90 + p)) for x in range(0, W + 41, 40)] + [(W, 1300)], c) for y0, f, p, c in ((760, 210, .5, (196, 190, 236)), (900, 170, 2.4, (170, 206, 220)), (1040, 240, 4.2, (140, 212, 184)))]
        l.rr(0, 1170, W, H, 0, (96, 190, 140)); rng = random.Random(8); [flower(l, rng.uniform(0, W), rng.uniform(1300, H), rng.uniform(18, 34), rng.choice([(255, 140, 190), (255, 200, 90), (190, 150, 255), WHITE]), rng.random()) for _ in range(40)]; [leaf(l, x, 1190, -90 + rng.uniform(-30, 30), rng.uniform(50, 100), .25, (76, 170, 120)) for x in range(0, W, 44)]
    elif k == 2:                                           # rainforest
        im = vgrad((40, 150, 130), (190, 236, 150)).convert("RGBA"); l = Lay(); rng = random.Random(5); [l.rr(x, 380, x + w, 1300, 10, c) for x, w, c in ((90, 60, (60, 140, 110)), (420, 44, (76, 156, 118)), (760, 70, (60, 140, 110)))]; [leaf(l, x, 440, 90 + rng.uniform(-50, 50), rng.uniform(140, 240), .3, rng.choice([(40, 140, 90), (56, 164, 96), (30, 120, 86)]), (110, 200, 120)) for x in range(-20, W + 40, 62)]
        l.rr(0, 1180, W, H, 0, (56, 130, 80)); [leaf(l, x, 1210, -90 + rng.uniform(-60, 60), rng.uniform(80, 170), .3, rng.choice([(48, 150, 90), (70, 176, 90)]), (130, 210, 120)) for x in range(-10, W + 30, 50)]; l.rr(0, 1206, W, H, 0, (70, 150, 86)); [l.ell(rng.uniform(0, W), rng.uniform(1260, H), 26, 12, (90, 172, 98)) for _ in range(40)]
    elif k == 3:                                           # icy shore
        im = vgrad((255, 190, 170), (255, 240, 214)).convert("RGBA"); l = Lay(); l.rr(0, 960, W, 1240, 0, (130, 200, 226)); [(l.poly([(x - w, 966), (x - w * .5, 966 - h * .7), (x, 966 - h), (x + w * .45, 966 - h * .6), (x + w, 966)], (232, 246, 255)), l.poly([(x, 966 - h), (x + w * .45, 966 - h * .6), (x + w, 966), (x + w * .1, 966)], (188, 216, 240))) for x, w, h in ((160, 170, 260), (900, 210, 330), (560, 110, 130))]; [l.arc(x, y, 30, 200, 340, 5, (176, 226, 242)) for y in (1010, 1070, 1120) for x in range(50 + y % 80, W, 190)]
        l.poly([(0, 1180)] + [(x, 1172 + 16 * math.sin(x / 120)) for x in range(0, W + 41, 40)] + [(W, H), (0, H)], (244, 250, 255)); [l.ell(x, y, 60, 9, (216, 230, 246)) for x, y in ((140, 1300), (820, 1340), (460, 1560), (900, 1700), (200, 1760))]
    else:                                                  # big sky with a rainbow
        im = vgrad((80, 170, 250), (214, 244, 255)).convert("RGBA"); l = Lay(); [l.arc(540, 1250, 640 - 44 * j, 180, 360, 46, c) for j, c in enumerate([(255, 110, 110), (255, 170, 70), (255, 224, 90), (120, 210, 120), (110, 180, 255), (180, 150, 255)])]; [l.ell(x, y, r, r * .6, WHITE) for x, y, r in ((60, 1230, 150), (240, 1250, 130), (840, 1250, 140), (1020, 1230, 150), (540, 1270, 220))]; l.rr(0, 1240, W, H, 0, (240, 250, 255))
    l.flush(im); return im

# ---------------------------------------------------------------- four nest boxes on top (? until the bird is known) + headline
KINDS = ["pelican", "hummingbird", "toucan", "pip"]
BOXC = [(80, 170, 240), (240, 110, 170), (255, 160, 50), (130, 120, 235)]
@functools.lru_cache(maxsize=60)
def box(k, on, size):
    l = Lay((0, 0, 300, 300)); c = BOXC[k]; l.rr(40, 100, 260, 288, 18, darker(c, 34)); l.rr(47, 106, 253, 281, 14, c); l.poly([(150, 6), (292, 122), (8, 122)], darker(c, 60)); l.poly([(150, 24), (262, 114), (38, 114)], lighter(c, 40)); l.ell(150, 192, 84, 84, darker(c, 60)); l.ell(150, 192, 76, 76, WHITE if on else (52, 48, 92)); im = l.im.resize((300, 300), Image.LANCZOS)
    if on:
        if k == 3: src = pip_sprite(5, False, False, False, 2).crop((130, 40, 630, 540))
        else: hx, hy, r = ((430, 340, 225), (400, 410, 200), (420, 310, 240))[k]; src = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); src.paste(bird(KINDS[k], "all", 0).crop((hx - r, hy - r, hx + r, hy + r)), (0, 0))
        src = src.resize((152, 152), Image.LANCZOS); m = aa_layer((152, 152), lambda d, s: d.ellipse([0, 0, 152 * s - 1, 152 * s - 1], fill=(0, 0, 0, 255))).getchannel("A"); src.putalpha(ImageChops.multiply(src.getchannel("A"), m)); im.alpha_composite(src, (74, 116))
    else: outlined(ImageDraw.Draw(im), (150, 194), "?", font(118, True), YEL, stroke=DEEP, sw=7, anchor="mm")
    return im.resize((size, size), Image.LANCZOS)
def strip(img, t):
    rs = rev_t(); now = max([k for k in range(4) if t >= lt(THEMES[k], 0)] or [0]); l = Lay((0, 380, W, 420)); l.line([(60, 398), (1020, 398)], 16, (150, 100, 66)); l.flush(img); glows(img, [(180 + 240 * now, 320, 120, (255, 250, 190), 150)])
    for k in range(4): on = t >= rs[k]; z = int((150 if k == now else 132) + 26 * pulse(t, [rs[k]], .45)); sp = box(k, on, z); put(img, sp, 180 + 240 * k, 402 - z / 2 + 4, 5 * math.sin(t * 7) if k == now and not on else 0)
def qmarks(img, t, t0, pts):
    d = ImageDraw.Draw(img)
    for j, (x, y) in enumerate(pts):
        q = eb(t, t0 + .3 * j); q > .05 and outlined(d, (x, y + 10 * math.sin(t * 5 + j)), "?", font(max(10, int(130 * q)), True), (YEL, PINK, AQUA)[j % 3], stroke=DEEP, sw=9, anchor="mm")
def slide_x(t, t0, a=1900, b=1130, d=.55): return a + (b - a) * ease_back(min(1, max(0, (t - t0) / d)))
def reveal(img, t, k, name, col): confetti(img, t, rev_t()[k], 1.7, 30, 5 + k, 460)
def drops_up(img, t, t0, x, y, n=12, dur=.9, c=(150, 215, 255)):
    q = (t - t0) / dur
    if 0 <= q < 1: d = ImageDraw.Draw(img); rng = random.Random(int(t0 * 10)); [d.ellipse([a - r, b - r, a + r, b + r], fill=c) for a, b, r in ((x + rng.uniform(-260, 260) * q, y - rng.uniform(220, 520) * q * (1 - q) * 2.2, rng.uniform(9, 20) * (1 - .5 * q)) for _ in range(n))]

# ---------------------------------------------------------------- V1 pelican = bucket
@functools.lru_cache(maxsize=4)
def bucket(full=True):
    l = Lay((0, 0, 300, 320)); l.arc(150, 120, 118, 180, 360, 12, (120, 130, 150)); l.ell(150, 120, 122, 30, (170, 30, 40)); full and l.ell(150, 122, 108, 22, (110, 200, 250)); l.poly([(28, 122), (272, 122), (236, 306), (64, 306)], (176, 34, 44)); l.poly([(36, 130), (264, 130), (228, 298), (72, 298)], RED); l.ell(150, 118, 122, 28, (236, 80, 84)); l.ell(150, 119, 106, 20, (110, 200, 250) if full else (130, 20, 30)); l.poly(star_pts(150, 216, 44), YEL); return l.im.resize((300, 320), Image.LANCZOS)
def rock(img, x, y, r, c=(150, 156, 176)):
    l = Lay((int(x - r - 60), int(y - r - 40), int(x + r + 60), 1300)); l.poly([(x + (r + 24 * math.sin(a * 3)) * math.cos(a), y + (r + 18 * math.cos(a * 4)) * math.sin(a)) for a in (j * math.tau / 60 for j in range(60))] , darker(c, 26)); l.poly([(x - 12 + (r * .93 + 22 * math.sin(a * 3)) * math.cos(a), y - 12 + (r * .92 + 16 * math.cos(a * 4)) * math.sin(a)) for a in (j * math.tau / 60 for j in range(60))], c); [l.ell(x + dx * r, y + dy * r, r * .1, r * .06, lighter(c, 26)) for dx, dy in ((-.4, -.4), (.2, -.6), (.45, -.1), (-.1, .1), (-.5, .2))]; l.flush(img)
def scoop(t):
    r = role_at(t, A_); w = lambda ro, i: wi(A_, ro, i); img = place_bg(0).copy(); G = 1225
    if r == 0:
        op = int(round(4 * min(1, max(0, eb(t, w(0, 5), .35))))); y = 590 + 12 * math.sin(t * 3); bird_at(img, "pelican", slide_x(t, lt(A_, 0)), y, 1.75, 3 * math.sin(t * 2), "beak", op); hop = hop_arc(t, [w(0, 0), w(0, 6)], .4, 40); pip(img, t, 215, G, 1.0, flip=60 if t < w(0, 5) else 120, lean=5, lift=hop, joy=t > w(0, 6)); chk(img, t, 440, G, 1.0, wing=t > w(0, 5), hop=hop); burst2(img, t, w(0, 6), "SO WIDE!", 300, 500, YEL, .9, 120, DEEP); headline(img, "WHOSE BEAK?", "Look, it opens so wide", YEL, eb(t, lt(A_, 0)))
    elif r == 1:
        dn, up = w(1, 0), w(1, 2); q = mix(t, dn - .1, .3) * (1 - mix(t, up, .4)); wat = 0 if t < up else min(4, 1 + int((t - up) * 6)); x, y = 1115, 600 + 50 * q; bird_at(img, "pelican", x, y, 1.6, 23 * q, "beak", 4, wat)
        sea = place_bg(0).crop((0, 1010, W, 1200)); sea.putalpha(205); img.alpha_composite(sea, (0, 1010)); l = Lay((0, 980, W, 1040)); [l.arc(x_ + 14 * math.sin(t * 3), 1022, 38, 200, 340, 9, WHITE) for x_ in range(30, W, 90)]; l.flush(img); drops_up(img, t, dn + .1, 480, 1010, 18); drops_up(img, t, up, 520, 1000, 14)
        if t > up: d = ImageDraw.Draw(img); [d.ellipse([x_ - 10, yy - 14, x_ + 10, yy + 14], fill=(140, 210, 255)) for j in range(3) for x_, yy in ((480 + 60 * j, 900 + ((t * 2.2 + j * .37) % 1) * 130),)]
        hop = hop_arc(t, [dn, up, w(1, 4)], .4, 40); pip(img, t, 170, G, .86, flip=wave_flip(t), joy=t > up, lift=hop); burst2(img, t, dn, "SCOOP!", 330, 560, YEL, .9, 140, DEEP); headline(img, "SCOOP!", "The pouch fills up with water", AQUA, eb(t, lt(A_, 1)))
    else:
        show = mix(t, rev_t()[0] - .25, .4) if r == 3 else 0; shake = 7 * math.sin(t * 30) * (r == 3 and show < .5)
        if show > 0: bird_at(img, "pelican", 600, 580 + 8 * math.sin(t * 3), .92, 2 * math.sin(t * 4), a=int(2 + 2 * math.sin(t * 6)) if t > rev_t()[0] + .3 else 0, joy=t > rev_t()[0] + .6, wat=2)
        else: bird_at(img, "pelican", 620 + shake, 760, 1.12, 4 * math.sin(t * 3), "beak", 1)
        if show < 1: rock(img, 800 + shake + 700 * show, 900, 320)
        if r == 2:
            q = eb(t, w(2, 0) + .1, .4); put(img, bucket().resize((max(4, int(250 * q)), max(4, int(267 * q))), Image.LANCZOS), 440, 1090, 5 * math.sin(t * 4)); pip(img, t, 185, G, .94, flip=70 if t < w(2, 4) else 120, joy=t > w(2, 4), mouth=None, lift=hop_arc(t, [w(2, 4), w(2, 6)], .4, 40)); qmarks(img, t, w(2, 0), ((680, 760), (840, 880), (960, 740))); headline(img, "CAN YOU GUESS?", "It scoops like a bucket!", PINK, eb(t, lt(A_, 2)))
        else: hop = hop_arc(t, [rev_t()[0], rev_t()[0] + .6], .4, 50); pip(img, t, 170, G, .8, flip=120, joy=show > .5, lift=hop); chk(img, t, 390, G, .9, wing=True, hop=hop); reveal(img, t, 0, "PELICAN!", YEL); headline(img, "PELICAN!" if show > .5 else "IT'S THE...", "A beak like a bucket" if show > .5 else "Here it comes...", YEL, eb(t, rev_t()[0] if show > .5 else lt(A_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- V2 hummingbird = straw
@functools.lru_cache(maxsize=2)
def cup():
    l = Lay((0, 0, 260, 460)); l.line([(120, 420), (170, 40), (236, 20)], 22, WHITE); [l.line([(124 + 6.6 * j, 390 - 50 * j), (127 + 6.6 * j, 367 - 50 * j)], 22, RED) for j in range(7)]; l.poly([(40, 200), (220, 200), (196, 444), (64, 444)], (255, 236, 150)); l.poly([(48, 250), (212, 250), (190, 436), (70, 436)], (255, 176, 50)); l.rr(30, 186, 230, 214, 12, WHITE); l.line([(70, 270), (82, 400)], 10, (255, 220, 130)); return l.im.resize((260, 460), Image.LANCZOS)
def trumpet(l, x, y, s, back):                             # big trumpet flower that opens to the right, mouth centre at x, y
    c, c2 = (255, 96, 130), (255, 150, 170)
    if back: l.line([(x - 420 * s, y - 230 * s), (x - 330 * s, y - 60 * s)], 24, STEM_D); leaf(l, x - 390 * s, y - 170 * s, 200, 170 * s); l.ell(x - 330 * s, y - 20 * s, 54 * s, 50 * s, STEM); l.poly([(x - 340 * s, y - 52 * s)] + quad((x - 340 * s, y - 52 * s), (x - 200 * s, y - 70 * s), (x - 120 * s, y - 100 * s), (x, y - 190 * s)) + quad((x, y + 190 * s), (x - 120 * s, y + 100 * s), (x - 200 * s, y + 66 * s), (x - 340 * s, y + 30 * s)), c); [l.ell(x + dx * s, y + dy * s, 62 * s, 58 * s, c2) for dx, dy in ((0, -170), (26, -92), (34, 0), (26, 92), (0, 170))]; l.ell(x, y, 60 * s, 176 * s, (196, 40, 90))
    else: l.poly([(x - 330 * s, y - 46 * s)] + quad((x - 330 * s, y - 46 * s), (x - 200 * s, y - 60 * s), (x - 130 * s, y - 90 * s), (x - 44 * s, y - 130 * s)) + quad((x - 44 * s, y + 130 * s), (x - 130 * s, y + 90 * s), (x - 200 * s, y + 56 * s), (x - 330 * s, y + 24 * s)), c); [l.line([(x - 290 * s, y - 10 * s + 14 * j * s), (x - 90 * s, y + 46 * j * s)], 8, c2) for j in (-1, 0, 1)]
def hum(img, t, x, y):                                     # wing-beat lines
    l = Lay((max(0, int(x - 260)), int(y - 260), min(W, int(x + 260)), int(y + 200)))
    for j in range(5): q = (t * 2 + j / 5) % 1; l.arc(x, y, 90 + 160 * q, 215, 325, 9 * (1 - q) + 1, WHITE)
    l.flush(img)
def sip(t):
    r = role_at(t, B_); w = lambda ro, i: wi(B_, ro, i); img = place_bg(1).copy(); G = 1225
    if r == 0:
        y = 620 + 10 * math.sin(t * 4); x = slide_x(t, lt(B_, 0), 1900, 1085); bird_at(img, "hummingbird", x, y, 2.15, 2 * math.sin(t * 3), "beak"); q = rng01(t, w(0, 3), w(0, 4) + .4); l = Lay((300, 700, W, 860)); x0 = 1060 - 700 * q
        if q > .02: l.line([(1060, 770), (x0, 770)], 14, WHITE); l.poly([(x0 - 34, 770), (x0 + 16, 740), (x0 + 16, 800)], WHITE); [l.line([(a, 750), (a, 790)], 8, PINK) for a in range(1020, int(x0) + 30, -80)]
        l.flush(img); put(img, cup(), 470, 1040, 4 * math.sin(t * 3)); hop = hop_arc(t, [w(0, 2), w(0, 6)], .4, 36); pip(img, t, 215, G, 1.0, flip=70, lift=hop, joy=t > w(0, 6)); chk(img, t, 880, G, 1.2, wing=t > w(0, 4), hop=hop); burst2(img, t, w(0, 4), "SO LONG!", 640, 500, YEL, .9, 115, DEEP); headline(img, "WHOSE BEAK?", "Long and thin like a straw", YEL, eb(t, lt(B_, 0)))
    elif r == 1:
        q = mix(t, w(1, 3), .35); dip = 30 * math.sin(t * 9) * (t > w(1, 5)); fx, fy = 470, 740; x = 1330 - 225 * q + abs(dip); l = Lay((0, 380, 700, 1110)); trumpet(l, fx, fy, 1.05, True); l.flush(img); bird_at(img, "hummingbird", x, fy - 6, 2.0, 0, "beak"); l = Lay((0, 380, 700, 1110)); trumpet(l, fx, fy, 1.05, False); l.flush(img); hop = hop_arc(t, [w(1, 3), w(1, 5)], .4, 40); pip(img, t, 470, G, .74, flip=wave_flip(t), lift=hop, joy=t > w(1, 5)); bun(img, t, 860, G, .9, arms="up", hop=hop); chk(img, t, 190, G, 1.0, wing=True, hop=hop)
        for j in range(3): sound_bubble(img, t, w(1, 5) + .02 + .28 * j, "sip!", (760, 880, 700)[j], (600, 520, 480)[j], PINK, .6, 72)
        headline(img, "DIP IT IN!", "It drinks sweet flower nectar", AQUA, eb(t, lt(B_, 1)))
    else:
        rv = rev_t()[1]; show = mix(t, rv - .3, .4) if r == 3 else 0; bx, by = 560, 640 + 14 * math.sin(t * 5)
        if show > 0: hum(img, t, bx + 190, by + 60); bird_at(img, "hummingbird", 440 + 20 * math.sin(t * 2.5), by - 20, .84, 3 * math.sin(t * 4), a=flap(t), joy=t > rv + .5)
        else: hum(img, t, bx + 200, by + 20); bird_at(img, "hummingbird", bx, by, 1.1, 0, "wings", flap(t)); bird_at(img, "hummingbird", bx, by, 1.1, 0, "beak")
        if show < 1:
            cy = by + 170 + 900 * show; l = Lay((400, 420, W, 1300)); [leaf(l, 740, cy + 90, a, 330, .42, c, LF_L) for a, c in ((-160, (70, 176, 90)), (-20, (70, 176, 90)), (200, LF), (-90, (84, 190, 96)), (-125, LF), (-52, LF), (150, LF), (25, LF))]; flower(l, 740, cy + 60, 150, (250, 130, 190), .2 * math.sin(t * 2)); l.flush(img)
        hop = hop_arc(t, [rv, rv + .6] if r == 3 else [w(2, 0), w(2, 4)], .4, 44)
        if r == 2: pip(img, t, 200, G, .96, flip=wave_flip(t), lift=hop, lean=4); qmarks(img, t, w(2, 0), ((330, 800), (470, 900), (960, 1090))); headline(img, "SUPER FAST WINGS!", "Can you flap like this?", PINK, eb(t, lt(B_, 2)))
        else: pip(img, t, 190, G, .84, flip=120, joy=show > .5, lift=hop); chk(img, t, 420, G, 1.0, wing=True, hop=hop); reveal(img, t, 1, "HUMMINGBIRD!", YEL); headline(img, "HUMMINGBIRD!" if show > .5 else "IT'S A LITTLE...", "A beak like a straw" if show > .5 else "Here it comes...", YEL, eb(t, rv if show > .5 else lt(B_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- V3 toucan = long grabber
def pick(t):
    r = role_at(t, C_); w = lambda ro, i: wi(C_, ro, i); img = place_bg(2).copy(); G = 1225
    if r == 0:
        glows(img, [(700, 640, 420, (255, 244, 150), 120 + 60 * math.sin(t * 5))]); bird_at(img, "toucan", slide_x(t, lt(C_, 0), 1900, 1120), 640 + 12 * math.sin(t * 3), 1.75, 3 * math.sin(t * 2), "beak", int(1.5 + 1.5 * math.sin(t * 8)) if t > w(0, 4) else 0); hop = hop_arc(t, [w(0, 4), w(0, 6)], .4, 40); pip(img, t, 215, G, 1.0, flip=120 if t > w(0, 4) else 60, lift=hop, joy=t > w(0, 6)); bun(img, t, 900, G, .8, arms="up", hop=hop); twinkles(img, t, w(0, 6) - .2, (420, 480, 1040, 980), 16, 1.3, 9); headline(img, "WHOSE BEAK?", "So big and so bright", YEL, eb(t, lt(C_, 0)))
    elif r == 1:
        tl, tr = w(1, 2), w(1, 4); l = Lay((0, 420, W, 860)); [l.line([(x0, 440), (x1, 600)], 18, STEM_D) for x0, x1 in ((130, 200), (950, 880))]; [leaf(l, x, y, a, 130) for x, y, a in ((140, 470, 20), (170, 530, 170), (940, 470, 160), (910, 530, 10))]
        B = [(170, 640), (240, 650), (205, 710), (840, 640), (910, 650), (875, 710)]; got = [(2, tl), (5, tr)]; [berry(l, x, y, 38) for j, (x, y) in enumerate(B) if not any(j == g and t >= T_ for g, T_ in got)]; l.flush(img)
        for side, T_, st in ((0, tl, w(1, 0) - .1), (1, tr, tl + .25)):
            q = mix(t, st, max(.15, T_ - st - .02)) * (1 - mix(t, T_ + .1, .35)); s = 1.35; reach = 1500 - 770 * q                        # tip arrives at the berry on the word
            if q > .01: x = reach if side == 0 else W - reach; bird_at(img, "toucan", x, 600, s, 0, "beak", 0 if t >= T_ - .04 else 2, flip=side == 1); sg = 1 - 2 * side; lv = Lay((0, 380, W, 900)); [leaf(lv, x - sg * 50 + sg * dx, 600 + dy, a if sg > 0 else 180 - a, n, .4, c) for dx, dy, a, n, c in ((0, -40, -62, 280, (44, 146, 88)), (0, 60, 62, 280, (44, 146, 88)), (20, -30, -24, 380, (66, 172, 92)), (20, 70, 24, 380, (66, 172, 92)), (-10, 20, 0, 420, LF))]; lv.flush(img)
            if t >= T_:
                p = min(1, (t - T_ - .12) / .4); x0, y0 = B[2 if side == 0 else 5]; x1, y1 = ((430, 1010), (650, 1010))[side]; l = Lay()
                if p < 1: berry(l, *(lerp((x0, y0), (x1, y1), max(0, p))[0], y0 + (y1 - y0) * max(0, p) ** 2), 38); l.flush(img)
        hop = hop_arc(t, [tl, tr], .4, 40); have = (t > tl + .5) + (t > tr + .5); pip(img, t, 540, G, 1.0, flip=60, lift=hop, joy=t > tr); l = Lay((370, 960, 710, 1200)); [berry(l, 480 + 110 * j, 1052, 38) for j in range(have)]; l.poly([(410, 1060), (670, 1060), (636, 1180), (444, 1180)], (196, 130, 70)); [l.line([(420 + 8 * j, 1090 + 30 * j), (660 - 8 * j, 1090 + 30 * j)], 8, (226, 166, 100)) for j in range(3)]; l.rr(396, 1044, 684, 1076, 14, (226, 166, 100)); l.flush(img); chk(img, t, 200, G, 1.0, wing=True, hop=hop); bun(img, t, 890, G, .84, hop=hop)
        lw = "RIGHT!" if t > tr else "LEFT!" if t > tl else "PICK, PICK!"; headline(img, lw, "It reaches far for berries", PINK if t > tr else AQUA, eb(t, tr if t > tr else tl if t > tl else lt(C_, 1), .2))
    else:
        rv = rev_t()[2]; pk = w(3, 3); show = mix(t, rv - .3, .4) if r == 3 else 0; duck = 0
        l = Lay((300, 1040, W, 1130)); l.line([(330, 1090), (700, 1076), (1090, 1096)], 40, (120, 82, 54)); l.line([(340, 1082), (700, 1068), (1090, 1088)], 14, (160, 114, 78)); 
        if show > 0: bird_at(img, "toucan", 560, 575 + 8 * abs(math.sin(t * 5)), .85, 3 * math.sin(t * 4), a=int(2 + 2 * math.sin(t * 9)) if t > rv + .2 else 0, joy=t > pk, ax=(440, 290))
        else: bird_at(img, "toucan", 590, 660, 1.15, 4 * math.sin(t * 3), "beak", 1 if t > w(2, 4) else 0)
        l.flush(img)
        if show < 1:
            l = Lay((330, 400, W, 1300)); [leaf(l, 800 + s * 90 + s * 600 * show, 1090, a, 640, .36, c, (120, 206, 120)) for s, a, c in ((1, -70, (44, 146, 88)), (-1, -112, (44, 146, 88)), (1, -84, (66, 172, 92)), (-1, -98, (66, 172, 92)), (-1, -124, (56, 160, 90)))]; l.flush(img)
        hop = hop_arc(t, [rv, pk] if r == 3 else [w(2, 4), w(2, 5)], .4, 46)
        if r == 2: pip(img, t, 200, G, .96, flip=60, lift=hop, lean=4); qmarks(img, t, w(2, 0), ((330, 880), (480, 960), (900, 720))); headline(img, "GUESS, GUESS WHO!", "It reaches like a long arm", PINK, eb(t, lt(C_, 2)))
        else: pip(img, t, 190, G, .84, flip=120, joy=show > .5, lift=hop); chk(img, t, 420, G, 1.0, wing=True, hop=hop); reveal(img, t, 2, "TOUCAN!", YEL); headline(img, "PEEKABOO!" if t > pk else "TOUCAN!" if show > .5 else "IT'S A...", "Big beak, but very light" if show > .5 else "Here it comes...", PINK if t > pk else YEL, eb(t, pk if t > pk else rv if show > .5 else lt(C_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- V4 the walking snowball is... Pip!
def snowball(img, x, y, R, ang=0, feet=0.0, step=0.0):
    l = Lay((int(max(0, x - R - 60)), int(y - R - 40), int(min(W, x + R + 60)), int(y + R + 90)))
    if feet > 0: [l.ell(x + s * R * .38, y + R * .96 + 18 * feet - max(0, s * step) * 34, 88 * feet, 34 * feet, ORANGE) for s in (-1, 1)]
    l.ell(x, y, R, R * .98, (196, 214, 238)); l.ell(x - R * .03, y - R * .03, R * .95, R * .93, (250, 253, 255)); ca = math.radians(ang)
    for dx, dy, rr in ((-.5, .38, .13), (.55, .3, .1), (.35, -.55, .12), (-.35, -.6, .08), (.1, .6, .1)): l.ell(x + R * (dx * math.cos(ca) - dy * math.sin(ca)), y + R * (dx * math.sin(ca) + dy * math.cos(ca)), R * rr * 1.4, R * rr, (224, 236, 250))
    b = R * .2; l.poly([(x - b - 8, y - 22), (x + b + 8, y - 22), (x, y + b * 1.18 + 2)], (224, 120, 10)); l.poly([(x - b, y - 16), (x + b, y - 16), (x, y + b * 1.05)], ORANGE); l.flush(img)
def neat(t):
    r = role_at(t, D_); w = lambda ro, i: wi(D_, ro, i); img = place_bg(3).copy(); G = 1225
    if r < 3:
        R = 290; ft = eb(t, w(1, 4), .35) if r == 1 else float(r == 2); up = 34 * min(1, ft); x, y, st, tl = 540, 905, 0, 0
        if r == 2: p = (t - lt(D_, 2)) / (le(D_, 2) - lt(D_, 2) + .3); st = math.sin(t * 11); x = 330 + 420 * min(1, p); tl = 9 * st; y -= 12 * abs(st)
        pop = eb(t, lt(D_, 0), .4) if r == 0 else 1; R = int(R * (.9 + .1 * pop)); shadow(img, x, 1210, 560); snowball(img, x, y - up, R, tl, ft, st)
        hop = hop_arc(t, [w(0, 0), w(0, 6)] if r == 0 else [w(1, 1), w(1, 4)] if r == 1 else [w(2, 2)], .4, 40)
        if r == 0: ring_hl(img, t, w(0, 4), le(D_, 0) + .5, x, y - up + 12, 116, YEL); burst2(img, t, w(0, 4), "SO SMALL!", 540, 560, YEL, 1.0, 120, DEEP); headline(img, "ONE MORE BEAK!", "So small... and where is Pip?", YEL, eb(t, lt(D_, 0)))
        if r == 1: ring_hl(img, t, w(1, 0), w(1, 2), x, y - up + 12, 116, YEL); burst2(img, t, w(1, 4), "FEET!", 540, 540, ORANGE, .8, 130, DEEP); headline(img, "ORANGE FEET!", "The snowball has feet!", ORANGE, eb(t, lt(D_, 1)))
        if r == 2: qmarks(img, t, w(2, 2), ((160, 560), (920, 560), (540, 500))); headline(img, "WHO CAN IT BE?", "Waddle, waddle, waddle", PINK, eb(t, lt(D_, 2)))
        if r < 2: bun(img, t, 130, G, .8, arms="up" if t > w(r, 4) else "down", hop=hop); chk(img, t, 965, G, 1.05, wing=t > w(r, 4), hop=hop)
        else: bun(img, t, 110, G, .7, hop=hop) if x > 560 else None; chk(img, t, 985, G, .95, wing=True, hop=hop) if x < 600 else None
    else:
        rv = rev_t()[3]; q = (t - rv + .06) / .7
        if q < 0: snowball(img, 540 + 9 * math.sin(t * 34), 871, 290, 0, 1); bun(img, t, 110, G, .72); chk(img, t, 985, G, .95); headline(img, "LOOK, IT'S...", "The snowball is shaking!", PINK, eb(t, lt(D_, 3)))
        else:
            glows(img, [(540, 860, 520, (255, 255, 230), 170)]); hop = hop_arc(t, [w(3, 2), w(3, 4), w(3, 6)], .42, 70); z = eb(t, rv - .06, .35); bun(img, t, 160, G, .98, arms="up", hop=hop * .7); chk(img, t, 930, G, 1.3, wing=True, hop=hop * .7); pip(img, t, 540, G, max(.2, 1.42 * z), flip=wave_flip(t), joy=t > w(3, 3), lift=hop); d = ImageDraw.Draw(img); rng = random.Random(2)
            if q < 1: [d.ellipse([a - s, b - s, a + s, b + s], fill=WHITE, outline=(206, 224, 244), width=4) for a, b, s in ((540 + (290 + 420 * q) * math.cos(an), 860 + (290 + 340 * q) * math.sin(an) + 260 * q * q, rng.uniform(26, 64) * (1 - .6 * q)) for an in (j * math.tau / 16 for j in range(16)))]
            burst2(img, t, w(3, 6), "IT'S ME!", 540, 490, YEL, 1.2, 110, DEEP); hearts_up(img, t, w(3, 3), 150, 800, 1.6, 5, 4); hearts_up(img, t, w(3, 3), 930, 860, 1.6, 5, 7); headline(img, "PIP THE PENGUIN!", "A small, neat beak", YEL, eb(t, rv)); confetti(img, t, rv, 1.8, 34, 9, 460)
    strip(img, t); return img

# ---------------------------------------------------------------- lyrics
COLW = {"look": YEL, "beak": ORANGE, "beaks": ORANGE, "bird": AQUA, "wide": YEL, "scoop": AQUA, "water": PIPC, "inside": PIPC, "guess": PINK, "yes": YEL, "white": (235, 245, 255), "big": YEL, "pelican": YEL, "straw": PINK, "long": YEL, "thin": YEL, "flower": PINK, "dip": AQUA, "fastest": YEL, "wings": AQUA, "heard": YEL, "little": PINK, "hummingbird": LEAF, "bright": YEL, "picking": YEL, "berries": PINK, "left": AQUA, "right": PINK, "who": YEL, "reach": AQUA, "toucan": ORANGE, "peekaboo": PINK, "one": YEL, "small": AQUA, "neat": YEL, "orange": ORANGE, "feet": ORANGE, "waddling": LAV, "pip": PIPC, "me": YEL, "sip": PINK, "pick": ORANGE, "peck": YEL, "every": YEL, "best": YEL, "just": AQUA}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- intro + outro
def scene_intro(t):
    P = TITLE_T[0] - .1; g = TITLE_T[2] - .05; img = place_bg(4).copy(); m = lambda j: int(1.5 + 1.5 * math.sin(t * 9 + j)); hop = hop_arc(t, [.3, TITLE_T[1], g, TITLE_T[4]], .4, 46); sl = 1 - .12 * math.exp(-t * 6)
    bird_at(img, "toucan", -20 + 14 * math.sin(t * 4), 620, 1.15 * sl, 3 * math.sin(t * 3), "beak", m(0), flip=True); bird_at(img, "pelican", 1100 - 14 * math.sin(t * 4 + 1), 640, 1.15 * sl, 3 * math.sin(t * 3 + 1), "beak", m(2)); bird_at(img, "hummingbird", 1090 + 26 * math.sin(t * 6), 1090, .82, 0, "beak")
    chk(img, t, 175, 1225, 1.1, wing=t > .3, hop=hop); pip(img, t, 540, 1225, 1.12, flip=60 if t < g else 120, lift=hop, lean=7 * math.sin(t * 4) if t < P else 0, joy=t > g); d = ImageDraw.Draw(img); confetti(img, t, TITLE_T[4], 1.6, 28, 4, 440)
    if t < P: big_word(d, (540, 130), "WHOSE", 200, YEL); big_word(d, (540, 330), "BEAK?", 230, AQUA)
    else:
        big_word(d, (540, 140), "BIRD BEAKS!", int(180 * ease_back(min(1, (t - P) / .35))), YEL)
        if t > g: big_word(d, (540, 310), "Guess with Pip!", int(120 * eb(t, g)), WHITE)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74); return img
def scene_outro(t):
    img = place_bg(4).copy(); d = ImageDraw.Draw(img)
    if t < END_T:
        ts = out_t(); l2 = wi("outro", 1, 0) - .1; bst = wi("outro", 1, 5); cheer = t > l2; hop = hop_arc(t, [bst, bst + .5, bst + 1.0], .42, 60); allh = 26 * abs(math.sin(math.pi * t / (2 * E))) if cheer else 0
        q = [eb(t, x - .06, .4) for x in ts]; dip = [pulse(t, [x, x + .3], .3) for x in ts]
        if q[0] > .02: bird_at(img, "pelican", 1080 - 270 * q[0] - 540 * 0, 650 - allh, .60, 14 * dip[0], a=int(4 * min(1, dip[0] * 1.2)), wat=2, joy=cheer, ax=(500, 400))
        if q[1] > .02: bird_at(img, "hummingbird", -200 + 440 * q[1], 650 - allh, .56, 10 * dip[1], a=flap(t), joy=cheer, flip=True, ax=(500, 450))
        if q[2] > .02: bird_at(img, "toucan", 1330 - 460 * q[2], 1010 - allh, .52, 12 * dip[2], a=int(4 * min(1, dip[2] * 1.2)), joy=cheer, ax=(560, 560))
        pip(img, t, 400, 1225, 1.12, flip=wave_flip(t) if cheer or t < ts[3] else 20, lean=-12 * dip[3], lift=hop, joy=cheer, mouth=None); chk(img, t, 130, 1225, 1.05, wing=True, hop=hop)
        now = max([j for j in range(4) if t >= ts[j] - .05] or [-1])
        if cheer: confetti(img, t, bst, 2.4, 38, 8, 460); headline(img, "EVERY BEAK", "is made for its own job", YEL, eb(t, l2)); t > bst and big_word(d, (540, 330), "THE BEST!", int(170 * eb(t, bst, .25)), YEL)
        else: headline(img, "BEAKS AT WORK!", "Do the moves with Pip", YEL, eb(t, 18 * BAR)); now >= 0 and big_word(d, (540, 330), ("SCOOP!", "SIP!", "PICK!", "PECK!")[now], int(190 * eb(t, ts[now] - .05, .2)), (AQUA, PINK, ORANGE, YEL)[now])
        return img
    hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); bird_at(img, "hummingbird", 170, 570, .46, 0, a=flap(t), joy=True, flip=True, ax=(500, 450)); bird_at(img, "pelican", 850, 600 - hy * .5, .5, 0, joy=True, ax=(500, 400)); bird_at(img, "toucan", 890, 1040 - hy * .5, .46, 0, joy=True, ax=(560, 560)); chk(img, t, 150, 1220, 1.2, wing=True, hop=hy); pip(img, t, 480, 1225, 1.25, flip=wave_flip(t), lift=hy, joy=True); hearts_up(img, t, END_T + .2, 480, 640, 2.4, 9, 5); d = ImageDraw.Draw(img)
    big_word(d, (540, 140), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 310), "Which beak do you like best?", font(int(66 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "scoop": scoop, "sip": sip, "pick": pick, "neat": neat}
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

