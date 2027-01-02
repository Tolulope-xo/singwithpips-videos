"""Sing with Pip #94 — "Flip My Coat! Get Dressed with Pip!" — original ROUTINE song: getting dressed all by myself.
Scrunch and pull up socks, the lay-it-down coat flip, click and zip (and what to do when it sticks), match the half hearts to find
left and right shoes, stick the straps. A big zip across the top closes as the steps are done.
Original rhyme + tune (73 BPM, Bb / Db major "get-ready nu-disco"). Pip is identical to video #1 (clothes are overlays).
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 73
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
THEMES = ["sock", "coat", "zip", "shoe"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
MEL_A = [["F5", "D5", "F5", "D5", "F5", "G5", "A5"], ["G5", "G5", "G5", "A#5", "A5", "G5", "F5"], ["D5", "D5", "G5", "G5", "A#5", "A5", "G5"], ["F5", "G5", "A5", "C6", "D6", "C6", "A#5"]]
MEL_B = [["D5", "F5", "G5", "A#5", "A5", "F5", "D5"], ["D#5", "G5", "A#5", "A5", "G5", "F5", "D5"], ["C5", "D#5", "G5", "A5", "A#5", "C6", "D6"], ["F6", "D6", "C6", "A#5", "C6", "D6", "F6"]]
MO = [["D6", "D6", "A#5", "G5", "A#5", "C6", "D6"], ["A#5", "C6", "D6", "F6", "D6", "C6", "A#5"]]
VERSES = [
    ("sock", ["Wig-gle, wig-gle, lit-tle toes!", "Scrunch the sock and in it goes!", "Pull it, pull it, past my heel!", "Soft and co-zy! Feel, feel, feel!"]),
    ("coat", ["Lay my coat flat on the ground!", "Hood by toes, the wrong way round!", "Arms in sleeves, now lift up high!", "Flip it o-ver! Watch it fly!"]),
    ("zip", ["Hold the bot-tom, click it in!", "Zip it up, up to my chin!", "If it sticks, I take my time!", "Try a-gain and up we climb!"]),
    ("shoe", ["Half a heart is in each shoe!", "Match the halves, one heart from two!", "Push my foot in! Heel goes down!", "Stick the strap! Now stomp a-round!"]),
]
OUTRO = ["Socks, coat, zip and shoes! I'm done!", "I can do it! Out we run!"]
TITLE_WORDS = ["Flip", "My", "Coat!", "Get", "Dressed", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, (MEL_A, MEL_B, MEL_A, MEL_B)[vi])): add_line(2 + vi * 4 + li, txt, mel, th, li)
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

SCENES = [("intro", 0, 2), ("sock", 2, 6), ("coat", 6, 10), ("zip", 10, 14), ("shoe", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 1.6, 2.4, 2.7, 3.1, 3.4]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
KEY = [0, 3, 0, 3]                       # semitones above Bb major per verse (outro stays in Db)
STOMPS = lambda: [wi("shoe", 3, 4) + .33 * j for j in range(4)]
def sfx_events():
    w = wi
    ev = [(.12, ("whoosh", 0)), (TITLE_T[0] - .1, ("poof", 0)), (TITLE_T[0], ("tada", 0))]
    ev += [(w("sock", 0, i) + d, ("boing", i)) for i in (0, 1) for d in (0, .18)] + [(w("sock", 0, 3), ("pop", 5)), (w("sock", 1, 0), ("rustle", 0)), (w("sock", 1, 4), ("slide", 1))] + [(w("sock", 2, i), ("slide", 1)) for i in (0, 2)] + [(w("sock", 2, 6), ("pop", 8))] + [(w("sock", 3, i), ("bell", i)) for i in (3, 4, 5)]
    ev += [(w("coat", 0, 2), ("whoosh", 0)), (w("coat", 0, 3), ("poof", 0)), (w("coat", 1, 0), ("whirl", 2)), (w("coat", 1, 2), ("pop", 4))] + [(w("coat", 2, 0), ("rustle", 0)), (w("coat", 2, 2), ("pop", 6)), (w("coat", 2, 3), ("rise", 0))] + [(w("coat", 3, 0), ("whoosh", 0)), (w("coat", 3, 2) + .1, ("poof", 0)), (w("coat", 3, 3), ("whirl", 3)), (w("coat", 3, 5), ("tada", 0))]
    ev += [(w("zip", 0, 3), ("click", 0)), (w("zip", 0, 5), ("bell", 2)), (w("zip", 1, 0), ("zip", 0)), (w("zip", 1, 3), ("zip", 1)), (w("zip", 2, 2), ("boing", 0)), (w("zip", 2, 2) + .25, ("boing", 1)), (w("zip", 2, 4), ("breath", 0)), (w("zip", 3, 0), ("zip", 0)), (w("zip", 3, 3), ("zip", 2)), (w("zip", 3, 5) + .2, ("tada", 1))]
    ev += [(w("shoe", 0, 0), ("pop", 2)), (w("shoe", 0, 5), ("pop", 6)), (w("shoe", 1, 0), ("whirl", 1)), (w("shoe", 1, 2), ("click", 0)), (w("shoe", 1, 4), ("bell", 4)), (w("shoe", 1, 6), ("tada", 1)), (w("shoe", 2, 0), ("rustle", 0)), (w("shoe", 2, 6), ("poof", 0)), (w("shoe", 3, 0), ("rip", 0)), (w("shoe", 3, 2), ("click", 0))] + [(x, ("stomp", j)) for j, x in enumerate(STOMPS())]
    ev += [(w("outro", 0, i), ("bell", j)) for j, i in enumerate((0, 1, 2, 4))] + [(w("outro", 0, 6), ("tada", 1)), (w("outro", 1, 4), ("whoosh", 0)), (END_T, ("tada", 0)), (DUR - .6, ("whoosh", 0))]
    return ev

# ---------------------------------------------------------------- audio: "get-ready nu-disco"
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
    def bass(m, d=.17): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + 5 * h)) / h ** .9 for h in range(1, 8)) * env(t, d, .004, .04)
    @functools.lru_cache(None)
    def gtr(m, d=.09): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t + .7 * h) * np.exp(-t * (22 + 5 * h)) * (1 if h % 3 else .3) / h ** .6 for h in range(1, 11)) * env(t, d, .002, .03)
    @functools.lru_cache(None)
    def strings(m, d=.5): t = T(d); f = midi_f(m); return sum(sum(np.sin(2 * np.pi * f * (1 + dt) * h * t + h * 2 * dt * 900) / h ** 1.3 for h in range(1, 7)) for dt in (-.004, 0, .0045)) / 3 * env(t, d, .05, .12)
    @functools.lru_cache(None)
    def epiano(m, d=.5): t = T(d); f = midi_f(m); return np.sin(2 * np.pi * f * t + 1.4 * np.exp(-t * 7) * np.sin(2 * np.pi * f * 2 * t) + .3 * np.exp(-t * 25) * np.sin(2 * np.pi * f * 9 * t)) * np.exp(-t * 4) * env(t, d, .003, .08)
    @functools.lru_cache(None)
    def synth(m, d=.3): t = T(d); f = midi_f(m); p = 2 * np.pi * f * t + .12 * np.sin(2 * np.pi * 6 * t); return sum(np.sin(h * p) / h * np.exp(-t * h * .9) for h in (1, 3, 5, 7)) * env(t, d, .008, .06)
    @functools.lru_cache(None)
    def bell(m, d=.9): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9)) * np.exp(-t * 5) * env(t, d, .002, .1)
    @functools.lru_cache(None)
    def clap(): t = T(.16); y = noise(.16, 900, 4500, 70) * np.exp(-t * 30); return y * (.6 + .4 * (np.sin(2 * np.pi * 80 * t) > 0) * (t < .03) + .4 * (t >= .03))
    @functools.lru_cache(None)
    def hat(o=0): d = .16 if o else .04; t = T(d); return noise(d, 6500, 14000, 31 + o) * np.exp(-t * (20 if o else 90))
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(50 + 95 * np.exp(-t * 45)) / SR) * np.exp(-t * 15)
    @functools.lru_cache(None)
    def tom(f): t = T(.22); return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t * 20))) / SR) * np.exp(-t * 15)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    CH = {"Bb": ((58, 62, 65), 34), "Dm": ((57, 62, 65), 38), "Eb": ((58, 63, 67), 39), "F": ((57, 60, 65), 41), "Gm": ((58, 62, 67), 43), "Cm": ((60, 63, 67), 36)}
    VA = [["Bb", "Dm"], ["Eb", "Bb"], ["Gm", "Eb"], ["F", "Bb"]]; VB = [["Gm", "Dm"], ["Eb", "Bb"], ["Cm", "F"], ["Bb", "F"]]
    bars = [["Gm", "Eb"], ["Bb", "F"]] + VA + VB + VA + VB + [["Gm", "Eb"], ["Bb", "F"], ["Eb", "F"], ["Bb"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else -1; ln = (b - 2) % 4 if vi >= 0 else -1; k_ = KEY[vi] if vi >= 0 else (3 if b >= 18 else 0); half = BAR / 2
        if b == 21:
            for m in (46, 58, 62, 65, 70): add(strings(m + k_, 1.2), t0, .09); add(gtr(m + k_ + 12, .2), t0, .08)
            add(kick(), t0, .55); add(clap(), t0, .25); [add(bell(m + k_), t0 + .35 + .1 * j, .1) for j, m in enumerate((70, 74, 77, 82, 86, 82, 89))]; continue
        slow = vi == 2 and ln == 2                                # the zip is stuck: drums stop, soft keys only
        lift = vi == 1 and ln == 2                                # coat goes up: toms and rising strings
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; cv = [m + k_ for m in cv]; r += k_; h0 = t0 + ci * half
            if slow:
                [add(epiano(m + 12, 1.2), h0, .07) for m in cv]; add(bass(r, .5), h0, .3); add(hat(0), h0, .05); add(hat(0), h0 + 2 * e8, .05); continue
            for q in range(4):
                add(kick(), h0 + q * e8, .42); add(hat(1), h0 + q * e8 + s16, .085); add(hat(0), h0 + q * e8, .05)
                add(bass(r), h0 + q * e8, .27); add(bass(r + 12), h0 + q * e8 + s16, .25 if q != 3 else .15)   # octave bass
                if q % 2: add(clap(), h0 + q * e8, .17)
            for x in (0, 1.5, 3, 4, 6, 7.5) if vi != 2 else (1, 2.5, 4, 5.5, 7): [add(gtr(m + 12), h0 + x * s16, .07) for m in cv]   # 16th guitar chops
            if vi in (1, 3) or b in (0, 1, 18, 19, 20): [add(strings(m + 12, half * .96), h0, .030) for m in cv]
            if vi == 2: [add(epiano(m + 12, .3), h0 + x * s16, .035) for m in cv for x in (0, 3, 6)]
        if lift: [add(tom(90 + 14 * j), t0 + half + j * s16, .22) for j in range(8)]
        if ln == 1: [add(strings(m + k_ + 12, s16 * 1.5), t0 + BAR - (4 - j) * s16, .07) for j, m in enumerate((65, 67, 69, 70))]
        if ln == 3: [add(strings(m + k_ + 24, s16 * 1.4), t0 + BAR - (4 - j) * s16, .05) for j, m in enumerate((65, 62, 60, 58))]
    for L in LINES:
        v = THEMES.index(L["theme"]) if L["theme"] in THEMES else 3; fn = (epiano, synth, bell, synth)[v]; g = {epiano: .9, synth: .6, bell: .9}[fn]
        for k, m in enumerate(L["mel"]): add(fn(N[m] + KEY[v]), L["bar"] * BAR + k * E * L["span"], g * (.26 if with_lead else .075))
    for x, m, d in ((2, 67, .2), (3, 70, .2), (4, 74, .2), (5, 74, .12), (6, 75, .4), (8, 74, .2), (9, 72, .2), (10, 70, .3), (12, 69, .2), (13, 72, .2), (14, 77, .5)): add(strings(m + 12, d + .1), x * e8 + .02, .14); add(synth(m, d), x * e8 + .02, .09)   # intro hook: disco strings
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "tada": [add(bell(m + (3 if a else 0)), st + j * .05, .12) for j, m in enumerate((70, 74, 77, 82, 86))]
        elif kind == "bell": add(bell((74, 77, 82, 84, 86, 89)[a]), st, .2)
        elif kind == "pop": t = T(.09); add(np.sin(2 * np.pi * np.cumsum(380 + 50 * a + 900 * (t / .09)) / SR) * np.exp(-t * 34) * env(t, .09, .003, .02), st, .22)
        elif kind == "boing": t = T(.25); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 110 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 8)) / SR) * np.exp(-t * 11) * env(t, .25), st, .2)
        elif kind == "whoosh": t = T(.7); add(noise(.7, 700, 4000, 50) * np.sin(np.pi * t / .7) ** 2, st, .15)
        elif kind == "whirl": add(slide(.3, 500 + 130 * a, 1000 + 180 * a), st, .05); t = T(.35); add(noise(.35, 900, 3600, 52) * np.sin(np.pi * t / .35), st, .08)
        elif kind == "rise": add(slide(.9, 380, 1200), st, .05)
        elif kind == "slide": add(slide(.3, 420, 800), st, .05); t = T(.3); add(noise(.3, 600, 3000, 53) * np.sin(np.pi * t / .3), st, .09)
        elif kind == "poof": t = T(.35); add(noise(.35, 150, 1800, 47) * np.exp(-t * 11), st, .32)
        elif kind == "rustle": t = T(.35); add(noise(.35, 2000, 7000, 48) * np.abs(np.sin(2 * np.pi * 9 * t)) * np.clip((.35 - t) / .1, 0, 1), st, .09)
        elif kind == "click": t = T(.05); [add((np.sin(2 * np.pi * 1900 * t) + noise(.05, 2000, 8000, 49)) * np.exp(-t * 110), st + d, .2) for d in (0, .07)]
        elif kind == "zip": d = .75 if a == 2 else .5; t = T(d); ph = np.cumsum(38 + 60 * t / d) / SR; add(noise(d, 1500 , 7000, 54) * (.25 + .75 * ((ph % 1) < .4)) * np.linspace(.5, 1, len(t)) * np.clip((d - t) / .04, 0, 1), st, .16); add(slide(d, 300 + 120 * a, 800 + 300 * a), st, .04)
        elif kind == "rip": t = T(.4); add(noise(.4, 900, 8000, 55) * (.4 + .6 * ((t * 60 % 1) < .5)) * np.sin(np.pi * t / .4), st, .15)
        elif kind == "breath": t = T(1.3); add(noise(1.3, 300, 1600, 56) * np.sin(np.pi * t / 1.3) ** 2, st, .09)
        elif kind == "stomp": t = T(.2); add(np.sin(2 * np.pi * np.cumsum(60 + 70 * np.exp(-t * 30)) / SR) * np.exp(-t * 16) + .3 * noise(.2, 200, 1500, 57) * np.exp(-t * 30), st, .5)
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

def bounce(t, r=0, j=0, h=14): return h * abs(math.sin(math.pi * (beat_info(t)[0] + .5 * ((r + j) % 2))))
def ground(l, y, amp=16, c=(244, 249, 255), f=150, ph=0): l.poly([(0, H)] + [(x, y + amp * math.sin(x / f + ph)) for x in range(0, W + 31, 30)] + [(W, H)], c)

# ---------------------------------------------------------------- Pip's clothes (overlays on the unchanged sprite): stripy socks, teal coat, purple shoes
TEAL, TEAL_D, TEAL_L, LIN = (24, 178, 172), (12, 132, 134), (120, 226, 214), (255, 214, 92)
SOCK, SOCK2, SHOE, SHOE_D = (240, 74, 92), (255, 250, 244), (132, 86, 220), (96, 56, 176)
PD = 60                                                            # padding round the 380 x 440 sprite
def _hw(y): return 120 * math.sqrt(max(0, 1 - ((y - 227.5) / 187.5) ** 2))
def puller(l, x, y, s, ang=0):                                     # zip slider with an orange star tag
    a = math.radians(90 + ang); ex, ey = x + 34 * s * math.cos(a), y + 34 * s * math.sin(a); l.rr(x - 11 * s, y - 13 * s, x + 11 * s, y + 13 * s, 5 * s, (150, 160, 184)); l.line([(x, y), (ex, ey)], 6 * s, (120, 130, 156)); l.poly(star_pts(ex, ey + 6 * s, 21 * s, .5, math.radians(ang)), (214, 104, 10)); l.poly(star_pts(ex, ey + 6 * s, 16 * s, .5, math.radians(ang)), ORANGE)
@functools.lru_cache(maxsize=160)
def dspr(flip, mouth, blink, joy, expr, socks, coat, zq, shoes):   # 1000 x 1120 (2x); coat: None / "sleeves" / "on"
    X, Y = 190 + PD, PD; img = Image.new("RGBA", (1000, 1120), (0, 0, 0, 0))
    if coat == "on": l = Lay((0, 0, 500, 560)); l.ell(X, Y + 196, 140, 44, TEAL_D); l.ell(X, Y + 192, 130, 38, TEAL); img.alpha_composite(l.im)
    img.alpha_composite(pip_sprite(flip, mouth, blink, joy, 2, None, expr), (2 * PD, 2 * PD)); l = Lay((0, 0, 500, 560))
    for j, s in enumerate((-1, 1)):
        fx, fy = X + s * 55, Y + 415
        if socks > j:
            l.rr(fx - 31, fy - 46, fx + 31, fy - 4, 12, SOCK); l.ell(fx, fy, 46, 24, SOCK); l.rr(fx - 31, fy - 36, fx + 31, fy - 26, 2, SOCK2); l.rr(fx - 31, fy - 16, fx + 31, fy - 6, 2, SOCK2); l.ell(fx + s * 4, fy + 9, 22, 9, SOCK2)
        if shoes > j: l.ell(fx, fy + 15, 56, 17, WHITE); l.ell(fx, fy, 53, 29, SHOE_D); l.ell(fx, fy - 2, 50, 26, SHOE); l.rr(fx - 36, fy - 14, fx + 36, fy + 2, 7, YEL); l.ell(fx, fy + 13, 26, 9, lighter(SHOE, 50))
    if coat:
        for s in (-1, 1):
            a = math.radians(20 + flip) * s; f = lambda u, v: (X + s * 105 + u * s * math.cos(a) + v * math.sin(a), Y + 210 - u * s * math.sin(a) + v * math.cos(a)); sl = lambda e: [f(u, v) for u, v in ((-20 - e, -14 - e), (10, -18 - e), (42 + e, 12), (68 + e, 108 + e), (6 - e, 124 + e), (-20 - e, 60))]
            l.poly(sl(4), TEAL_D); l.poly(sl(0), TEAL); l.line([f(-10, 48), f(50, 42)], 5, TEAL_D); l.line([f(2, 116), f(66, 102)], 18, TEAL_L)
    if coat == "on":
        ys = np.linspace(206, 386, 30); zy = 378 - 156 * zq
        def gap(y): return 26 + (386 - y) * .17 if zq <= 0 else (0 if y >= zy else min(46, (zy - y) * .5))
        out = lambda y: max(_hw(y) + 10, 98 + (y - 300) * .1)
        for s in (-1, 1):
            for e, c in ((4, TEAL_D), (0, TEAL)): l.poly([(X + s * (out(y) + e), Y + y + (e if y > 380 else 0)) for y in ys] + [(X + s * (gap(y) - (e if zq <= 0 else 0)), Y + y + (e if y > 380 else 0)) for y in ys[::-1]], c)
            for y in (258, 312): l.line([(X + s * (out(y) - 4), Y + y), (X + s * (gap(y) + 8), Y + y + 5)], 5, TEAL_D)
            l.rr(*sorted((X + s * 44, X + s * 88))[:1], Y + 326, max(X + s * 44, X + s * 88), Y + 360, 9, TEAL_D); l.rr(min(X + s * 44, X + s * 88) + 1, Y + 326, max(X + s * 44, X + s * 88) - 1, Y + 338, 6, TEAL_L)
            l.line([(X + s * (out(y) - 6), Y + y) for y in (206,)] + [(X + s * (gap(222) + 46), Y + 224), (X + s * (gap(226) + 8), Y + 232)], 24, TEAL_L)
            l.line([(X + s * (gap(y) + 2), Y + y) for y in np.linspace(236, 384, 14)], 7, WHITE)
        for y in range(int(max(zy, 232)), 384, 9): l.line([(X - 6, Y + y), (X + 6, Y + y)], 4, (150, 160, 184))
        puller(l, X, Y + (zy if zq > 0 else 374), .62)
    img.alpha_composite(l.im); return img
def dp(img, t, x, g, s=.9, flip=None, lift=0, lean=0, joy=False, mouth=None, expr=None, socks=0, coat=None, zq=0, shoes=0, bob=12, sway=5, sx=1.0, sh=True):
    beat, ph = beat_info(t); bb = -abs(math.sin(math.pi * ph)) * bob; tilt = math.sin(math.pi * beat) * sway + lean; lo = last_onset(t); sing = mouth if mouth is not None else (lo is not None and t - lo < .16)
    if flip is None: flip = 35 if math.floor(beat) % 2 == 0 and ph < .5 else 5
    if sh: shadow(img, x, g, 260 * s * sx, 1 + (bb - lift) / 300)
    spr = dspr(int(round(flip / 5) * 5), bool(sing), (t % 3.7) < .12 and expr is None, bool(joy) and expr is None, expr, socks, coat, round(zq * 24) / 24, shoes); paste_rot(img, spr, x, g + 8 + bb - lift + PD * s, tilt, s / 2, sx)

# ---------------------------------------------------------------- the coat on its own, spread open (640 x 600): hood at the top
@functools.lru_cache(None)
def coat_flat(inside=True, sleeves=True):
    l = Lay((0, 0, 640, 600)); X = 320
    if sleeves:
        for s in (-1, 1): l.line([(X + s * 90, 220), (X + s * 222, 372)], 104, TEAL_D); l.line([(X + s * 90, 220), (X + s * 222, 372)], 94, TEAL); l.line([(X + s * 188, 410), (X + s * 264, 344)], 24, TEAL_L)
    l.ell(X, 104, 108, 98, TEAL_D); l.ell(X, 104, 102, 92, TEAL)
    if inside: l.ell(X, 112, 78, 72, darker(LIN, 30)); l.ell(X, 118, 74, 66, LIN)
    bd = lambda e: [(X - 112 - e, 170 - e), (X + 112 + e, 170 - e), (X + 128 + e, 300), (X + 152 + e, 560 + e), (X, 574 + e), (X - 152 - e, 560 + e), (X - 128 - e, 300)]
    l.poly(bd(5), TEAL_D); l.poly(bd(0), TEAL)
    if inside:
        l.poly([(X - 90, 176), (X + 90, 176), (X + 104, 300), (X + 122, 545), (X, 556), (X - 122, 545), (X - 104, 300)], LIN); rng = random.Random(4)
        for x, y, r in ((X - 50, 340, 15), (X + 40, 320, 12), (X - 8, 410, 16), (X + 70, 430, 14), (X - 74, 470, 13), (X + 14, 500, 13), (X, 250, 12)): l.poly(star_pts(x, y, r, .5, rng.random()), WHITE)
        for s in (-1, 1):
            l.ell(X + s * 78, 236, 30, 46, (176, 128, 30)); l.ell(X + s * 82, 238, 22, 38, (70, 56, 60))                 # armholes
            [l.rr(X + s * (126 + (y - 200) * .066) - 6, y, X + s * (126 + (y - 200) * .066) + 6, y + 9, 3, WHITE) for y in range(206, 548, 17)]
    else: [l.line([(X - 118 - j * 12, 290 + 90 * j), (X, 300 + 90 * j), (X + 118 + j * 12, 290 + 90 * j)], 6, TEAL_D) for j in range(3)]; l.poly(star_pts(X, 400, 78, .5), WHITE); l.poly(star_pts(X, 400, 64, .5), YEL); l.arc(X, 176, 92, 20, 160, 7, TEAL_D)
    return l.im
@functools.lru_cache(maxsize=300)
def _cf(inside, sleeves, w, h, ang, sq):                           # w x h after turning by ang; sq = floor squash
    im = coat_flat(inside, sleeves).resize((w, h), Image.LANCZOS)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    return im if sq == 1 else im.resize((im.width, max(2, int(im.height * sq))), Image.LANCZOS)
def put_coat(img, x, y, s=1.0, ang=0, sq=.6, inside=True): sp = _cf(inside, True, int(640 * s), int(600 * s), int(round(ang / 4) * 4), round(sq, 2)); comp(img, sp, x - sp.width / 2, y - sp.height / 2)
def hang_coat(img, x, y, s, sy, inside):                           # no sleeves, hung from the shoulder line y; sy 1 = hem down, -1 = hem up
    sy = round(sy, 2)
    if abs(sy) < .04: return
    sp = _cf(inside, False, int(640 * s), max(3, int(600 * s * abs(sy))), 0, 1); a = 200 * s * abs(sy)
    if sy < 0: sp = ImageOps.flip(sp); comp(img, sp, x - sp.width / 2, y - sp.height + a)
    else: comp(img, sp, x - sp.width / 2, y - a)
def flip_pip(img, t, x, g, s, phi, **kw):
    """the coat flip: phi 0 = coat in front on the floor, 1 = high over the head, 2 = on."""
    if phi >= 1.96: dp(img, t, x, g, s, coat="on", flip=kw.pop("flip", 90), **kw); return
    kw.pop("flip", 0); sy = math.cos(math.pi * phi); shy = g - kw.get("lift", 0) - 214 * s; fl = 10 + 120 * min(1, phi * 1.15) - 50 * max(0, phi - 1)
    if phi > .5: hang_coat(img, x, shy, s * .98, sy, False)
    dp(img, t, x, g, s, coat="sleeves", flip=fl, sway=0, bob=0, **kw)
    if phi <= .5: hang_coat(img, x, shy, s * .98, sy, True)

# ---------------------------------------------------------------- big foot + sock: a fat line along a path from the toes to the leg
def path(pts, r=80, n=90):                                         # polyline with rounded corner -> n even points
    a, b, c = pts; u = lambda p, q, d: lerp(p, q, d / max(1, math.dist(p, q))); b1, b2 = u(b, a, r), u(b, c, r); P = [lerp(a, b1, i / 30) for i in range(31)] + bez(b1, lerp(b1, b, .6), lerp(b2, b, .6), b2, 20) + [lerp(b2, c, i / 40) for i in range(41)]
    D = [0]; [D.append(D[-1] + math.dist(P[i], P[i + 1])) for i in range(len(P) - 1)]; o = []
    for i in range(n): d = D[-1] * i / (n - 1); k = next((m for m in range(len(D) - 1) if D[m + 1] >= d), len(D) - 2); o.append(lerp(P[k], P[k + 1], (d - D[k]) / max(1e-6, D[k + 1] - D[k])))
    return o
FOOT, FOOT_D = (255, 158, 44), (226, 122, 20)
def foot(l, P, w, wig=0, toes=True):
    for e, c in ((5, FOOT_D), (0, FOOT)):
        if toes:
            dx, dy = P[0][0] - P[3][0], P[0][1] - P[3][1]; m = math.hypot(dx, dy); dx, dy = dx / m, dy / m
            for k in (-1, 0, 1): r = w * .22; f = w * .46 + (w * .12 if k == 0 else 0) + wig * w * .13 * (1 if k % 2 else -1); l.ell(P[0][0] + dx * f - dy * k * w * .36, P[0][1] + dy * f + dx * k * w * .36, r + e, r + e, c)
        [l.ell(*p, w / 2 + e, w / 2 + e, c) for p in P]
def sock(l, P, w, q, ruck=0, smile=True):                          # covers the path from the toes up to fraction q
    n = max(1, int(q * (len(P) - 1))); r = w / 2 + 11
    [l.ell(*p, r + 5, r + 5, darker(SOCK, 50)) for p in P[:n + 1]]
    for i in range(n, -1, -1): l.ell(*P[i], r, r, SOCK if i < 12 or (i // 8) % 2 == 0 else SOCK2)
    a, b = P[min(n + 1, len(P) - 1)], P[max(0, n - 2)]; dx, dy = a[0] - b[0], a[1] - b[1]; m = max(.01, math.hypot(dx, dy)); nx, ny = -dy / m, dx / m
    for k in range(ruck + 1): z = r + 6 - 3 * k; cx, cy = P[n][0] + dx / m * (12 - 20 * k), P[n][1] + dy / m * (12 - 20 * k); l.line([(cx - nx * z, cy - ny * z), (cx + nx * z, cy + ny * z)], 32, darker(SOCK, 50)); l.line([(cx - nx * z, cy - ny * z), (cx + nx * z, cy + ny * z)], 23, lighter(SOCK, 40) if k % 2 == 0 else SOCK)
    if smile and q > .16: x, y = P[2]; [l.ell(x + s * r * .36, y - 6, 8, 11, INK) for s in (-1, 1)]; l.arc(x, y + 8, 17, 20, 160, 6, INK)

# ---------------------------------------------------------------- HUD: a long zip across the top closes past four badges
def icon(l, k, x, y, s):
    if k == 0: P = path([(x - 20 * s, y - 24 * s), (x - 20 * s, y + 16 * s), (x + 20 * s, y + 16 * s)], 12 * s, 24)[::-1]; [l.ell(*p, 13 * s, 13 * s, SOCK if (i // 5) % 2 == 0 else SOCK2) for i, p in enumerate(P)]
    elif k == 1: [l.line([(x + d * 12 * s, y - 12 * s), (x + d * 29 * s, y + 12 * s)], 14 * s, TEAL_D) for d in (-1, 1)]; l.ell(x, y - 20 * s, 15 * s, 13 * s, TEAL_D); l.rr(x - 20 * s, y - 18 * s, x + 20 * s, y + 30 * s, 8 * s, TEAL); l.line([(x, y - 14 * s), (x, y + 26 * s)], 4 * s, WHITE)
    elif k == 2: l.line([(x - 20 * s, y - 28 * s), (x, y), (x, y + 30 * s)], 9 * s, TEAL); l.line([(x + 20 * s, y - 28 * s), (x, y), (x, y + 30 * s)], 9 * s, TEAL); puller(l, x, y - 2 * s, .8 * s)
    else: shoe_side(l, x - 30 * s, y - 26 * s, .145 * s)
def shoe_side(l, x, y, s, strap=1.0):                              # 420 x 330, heel left, opening at the top left
    f = lambda a, b: (x + a * s, y + b * s); up = [f(*p) for p in bez((30, 120), (20, 190), (24, 250), (30, 290), 10) + bez((30, 290), (200, 300), (330, 300), (404, 290), 10) + bez((404, 290), (410, 200), (330, 170), (238, 148), 14) + bez((238, 148), (214, 130), (200, 110), (196, 84), 8) + [(40, 84)]]
    l.poly(up, SHOE); l.rr(*f(14, 276), *f(416, 326), 22 * s, WHITE); l.rr(*f(14, 306), *f(416, 326), 10 * s, (206, 212, 236)); l.ell(*f(344, 248), 46 * s, 34 * s, lighter(SHOE, 46)); l.rr(*f(30, 74), *f(206, 104), 15 * s, lighter(SHOE, 70))
    if strap is not None:                                          # 0 = flipped up, 1 = stuck down
        a = math.radians(-100 + 125 * strap); p0 = f(96, 158); n = 190 * s; p1 = (p0[0] + n * math.cos(a), p0[1] + n * math.sin(a)); l.line([p0, p1], 62 * s, darker(YEL, 50)); l.line([p0, p1], 52 * s, YEL); l.poly(star_pts(*lerp(p0, p1, .72), 20 * s, .5), WHITE)
def hud(img, t, s, sub, n, col=YEL, t0=None, prog=None):
    """n = steps finished (0-4); the slider runs from badge to badge with the verse."""
    headline(img, s, sub, col, eb(t, t0) if t0 else 1); q = prog if prog is not None else n; BX = [200, 440, 680, 920]; X = min(1016, 70 + 240 * q + (0 if q < 4 else 20)); l = Lay((20, 226, 1060, 386)); Yc = 304
    g = lambda x: 0 if x <= X else min(26, (x - X) * .16)
    for sd in (-1, 1): l.poly([(36, Yc)] + [(x, Yc + sd * g(x)) for x in range(36, 1040, 12)] + [(1040, Yc + sd * (g(1040) + 44))] + [(x, Yc + sd * (g(x) + 44)) for x in range(1032, 30, -12)], TEAL if sd > 0 else (20, 160, 160)); [l.rr(x, Yc + sd * g(x) - 7, x + 8, Yc + sd * g(x) + 7, 3, WHITE) for x in range(46 + (7 if sd > 0 else 0), 1034, 15)]
    for k, x in enumerate(BX):
        dn = k < n; now = k == n or (k == n - 1 and q < n + .01 and pulse(t, [t0 or 0], .4) > 0); r = 47 * (1.1 + .05 * math.sin(t * 6) if k == n else 1); l.ell(x, Yc, r + 6, r + 6, GREEN if dn else (YEL if k == n else (196, 214, 226))); l.ell(x, Yc, r, r, WHITE); icon(l, k, x, Yc, .98)
        if dn: l.ell(x + 36, Yc + 34, 21, 21, WHITE); l.ell(x + 36, Yc + 34, 18, 18, GREEN); l.line([(x + 27, Yc + 34), (x + 34, Yc + 42), (x + 46, Yc + 26)], 6, WHITE)
    puller(l, X, Yc, 1.15, 10 * math.sin(t * 5)); l.flush(img)
def vprog(t, v): a, b = lt(THEMES[v], 0), le(THEMES[v], 3); return v + rng01(t, a, b) * .5 + (.0 if t < b else .2)

# ---------------------------------------------------------------- places: a playful hallway, one colour per verse
@functools.lru_cache(None)
def _bg(k):
    wl, pt, fl = {"sock": ((255, 226, 204), (255, 208, 180), (240, 178, 140)), "coat": ((255, 240, 186), (255, 230, 150), (222, 170, 112)), "zip": ((206, 228, 255), (186, 214, 250), (150, 176, 226)), "shoe": ((232, 220, 255), (218, 202, 250), (186, 160, 224)), "done": ((255, 214, 226), (255, 196, 212), (232, 158, 180)), "intro": ((120, 214, 255), (100, 200, 246), (255, 214, 120))}[k]
    img = Image.new("RGBA", (W, H), wl + (255,)); l = Lay(); FY = 960
    if k == "sock": [l.ell(x + (45 if r % 2 else 0), 420 + 84 * r, 12, 12, pt) for r in range(7) for x in range(20, W + 40, 90)]
    elif k == "coat": [l.rr(x, 380, x + 54, FY, 0, pt) for x in range(0, W, 108)]
    elif k == "zip": [l.line([(x, 440 + 90 * r + (28 if (x // 60) % 2 else 0)) for x in range(-60, W + 61, 60)], 12, pt) for r in range(6)]
    elif k == "shoe": [l.poly(star_pts(x + (70 if r % 2 else 0), 440 + 100 * r, 24, .5, .3 * r), pt) for r in range(6) for x in range(30, W + 60, 140)]
    elif k == "done": [heart(l.d, 2 * (x + (60 if r % 2 else 0)), 2 * (440 + 96 * r), 36, pt) for r in range(6) for x in range(30, W + 60, 120)]
    else: [l.poly([(540, 1000), (540 + 1900 * math.cos(a), 1000 + 1900 * math.sin(a)), (540 + 1900 * math.cos(a + .13), 1000 + 1900 * math.sin(a + .13))], pt) for a in np.arange(0, math.tau, .26)]
    l.rr(-10, FY, W + 10, H + 10, 0, fl); l.rr(-10, FY - 26, W + 10, FY + 4, 0, WHITE)
    if k != "intro": [l.line([(540 + (x - 540) * .8, FY + 8), (540 + (x - 540) * 1.9, H)], 4, darker(fl, 16)) for x in range(-360, 1500, 130)]
    if k in ("sock", "zip"):                                       # round-top window with a frosty day
        x0 = 800 if k == "sock" else 60; l.rr(x0, 440, x0 + 220, 740, 100, WHITE); l.rr(x0 + 14, 454, x0 + 206, 726, 88, (150, 212, 250)); l.ell(x0 + 150, 530, 30, 30, (255, 226, 130)); l.rr(x0 + 104, 454, x0 + 116, 726, 0, WHITE); l.rr(x0 - 14, 730, x0 + 234, 756, 10, WHITE)
    if k == "coat":                                      # coat hooks
        l.rr(40, 430, 330, 462, 12, (190, 130, 80)); [(l.line([(x, 452), (x, 486), (x + 16, 480)], 10, (120, 84, 62))) for x in (90, 180, 270)]; l.arc(190, 530, 42, 180, 360, 12, (70, 110, 200)); l.rr(130, 530, 250, 650, 26, (90, 140, 235)); l.rr(146, 590, 234, 640, 14, (130, 176, 250)); l.ell(190, 616, 9, 9, YEL)
    if k == "shoe": l.rr(700, 560, 1040, 760, 18, (196, 138, 92)); l.rr(716, 576, 860, 744, 10, (150, 100, 66)); l.rr(876, 576, 1024, 744, 10, (150, 100, 66)); l.ell(950, 700, 52, 40, (255, 190, 60)); l.rr(736, 700, 836, 744, 12, (90, 180, 240))
    l.flush(img); return img
def bg(k): return _bg(k).copy()
def rug(img, x, y, rx, ry, c): l = Lay((int(x - rx - 24), int(y - ry - 24), int(x + rx + 24), int(y + ry + 24))); l.ell(x, y, rx + 16, ry + 12, darker(c, 30)); l.ell(x, y, rx + 8, ry + 6, WHITE); l.ell(x, y, rx, ry, c); l.ell(x, y, rx * .72, ry * .72, lighter(c, 26)); l.flush(img)
def zoom(img, cx, cy, z):
    if z <= 1.001: return img
    w, h = W / z, H / z; x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - h / 2), H - h); return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
def inset(img, t, x, y, r, z=1, **kw):                             # Pip in a round window
    if z < .05: return
    m = Image.new("RGBA", (2 * r, 2 * r), (255, 236, 180, 255)); s = r / 175; full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp(full, t, 540, 900, s, sh=False, **kw); m.alpha_composite(full.crop((540 - r, int(900 - 440 * s + 8 - r * .25), 540 + r, int(900 - 440 * s + 8 - r * .25) + 2 * r))); k = Image.new("L", (4 * r, 4 * r), 0); ImageDraw.Draw(k).ellipse([0, 0, 4 * r - 1, 4 * r - 1], fill=255); m.putalpha(k.resize((2 * r, 2 * r), Image.LANCZOS)); R = int(r * z)
    l = Lay((int(x - R - 20), int(y - R - 20), int(x + R + 20), int(y + R + 20))); l.ell(x, y, R + 12, R + 12, WHITE); l.flush(img); m = m.resize((max(2, 2 * R), max(2, 2 * R)), Image.LANCZOS); comp(img, m, x - R, y - R)
def arrow(img, x, y, ang, s, col):
    l = Lay((int(x - 130 * s), int(y - 130 * s), int(x + 130 * s), int(y + 130 * s))); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); f = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    for e, c in ((9, WHITE), (0, col)): l.poly([f(-60 - e, -18 - e), (f(10 - e, -18 - e)), f(10 - e, -50 - 1.8 * e), f(72 + 1.6 * e, 0), f(10 - e, 50 + 1.8 * e), f(10 - e, 18 + e), f(-60 - e, 18 + e)], c)
    l.flush(img)
def label(img, x, y, s, z, col, size=52):
    if z < .05: return
    d = ImageDraw.Draw(img); f = font(max(8, int(size * z)), True); tw = d.textlength(s, font=f); h = size * .78 * z; d.rounded_rectangle([x - tw / 2 - 30 * z, y - h, x + tw / 2 + 30 * z, y + h], int(h), fill=col, outline=WHITE, width=6); outlined(d, (x, y + 2), s, f, WHITE, stroke=DEEP, sw=5, anchor="mm")

# ---------------------------------------------------------------- V1 SOCKS
def sit(img, t, x, g, s, **kw):                                    # seated Pip: same sprite, his own little feet are hidden by the big ones in front
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp(tmp, t, x, g, s, sh=False, sway=0, bob=6, **kw); cut = int(g - 34 * s); tmp.paste((0, 0, 0, 0), (0, cut, W, H)); shadow(img, x, cut + 6, 300 * s); img.alpha_composite(tmp)
def a_toes(t):
    w = lambda i: wi("sock", 0, i); img = bg("sock"); rug(img, 540, 1150, 480, 90, (110, 190, 240)); sit(img, t, 540, 1140, 1.35, flip=60 if beat_info(t)[1] < .5 else 30, joy=t > w(3)); l = Lay((120, 780, 960, 1290)); wg = math.sin(t * 19) * (1 if t < le("sock", 0) + .1 else .3)
    for s in (-1, 1): x, y = 540 + s * 235, 1110; rk = 9 * math.sin(t * 9 + s); l.line([(540 + s * 90, 1110), (x, y + 20)], 110, FOOT_D); P = [(x + rk, y - 60), (x + rk * .8, y - 40), (x + rk * .5, y - 20), (x + rk * .3, y), (x, y + 30), (x, y + 60)]; foot(l, P, 190, wg * s); l.ell(x, y + 40, 62, 50, lighter(FOOT, 30)); [l.ell(x + k * 46 + rk, y - 50 - (16 if k == 0 else 0), 24, 22, lighter(FOOT, 30)) for k in (-1, 0, 1)]
    l.flush(img); chk(img, t, 130, 985, .9, True, bounce(t)); [burst2(img, t, w(i), "WIGGLE!", x, 520 + 30 * i, c, .55, 100, DEEP) for i, x, c in ((0, 300, YEL), (1, 760, PINK))]; hud(img, t, "1. SOCKS!", "Sit down and wiggle", 0, (255, 130, 140), lt("sock", 0), vprog(t, 0)); return img
LEGP = None
def legp():
    global LEGP
    if LEGP is None: LEGP = path([(810, 890), (810, 1120), (380, 1120)], 80, 110)
    return LEGP
def leg_scene(t, q, ruck, wig=0, air=None, joy=False, flip=60):
    img = bg("sock"); rug(img, 560, 1180, 490, 70, (110, 190, 240)); sit(img, t, 270, 1190, 1.25, flip=flip, joy=joy); l = Lay((250, 560, 1080, 1290)); P = legp(); foot(l, P, 130, wig, q < .03)
    if q > 0: sock(l, P, 130, q, ruck)
    if air: x, y, sq = air; [(l.ell(x, y - 26 * k, 92, 34 * sq, darker(SOCK, 50)), l.ell(x, y - 26 * k - 3, 88, 30 * sq, (SOCK, SOCK2, SOCK, SOCK2)[k])) for k in range(4)]; l.ell(x, y - 90, 62, 17, (150, 30, 50)); 
    l.flush(img); return img
def a_scrunch(t):
    w = lambda i: wi("sock", 1, i); q = _sm((t - w(4)) / .9) * .26; y = 640 - 30 * math.sin(t * 6)
    if t < w(4): z = eb(t, lt("sock", 1), .3); img = leg_scene(t, 0, 0, math.sin(t * 14), (810, 690 + 30 * pulse(t, [w(0), w(0) + .25], .25), .6 + .4 * abs(math.sin(t * 9)) * (t < w(2))))
    else: img = leg_scene(t, max(.03, q), 3, 0, None, t > w(6), 75)
    burst2(img, t, w(0), "SCRUNCH!", 660, 520, YEL, .8, 110, DEEP); burst2(img, t, w(5), "TOES IN!", 700, 600, PINK, .8, 100, DEEP); hud(img, t, "SCRUNCH IT!", "Make the sock small, toes in first", 0, (255, 130, 140), None, vprog(t, 0)); return img
def a_pull(t):
    w = lambda i: wi("sock", 2, i); q = .26 + .14 * _sm((t - w(0)) / .35) + .12 * _sm((t - w(2)) / .35) + .30 * _sm((t - w(4)) / (w(6) - w(4) + .15)); img = leg_scene(t, q, 2 if t < w(6) else 0, 0, None, t > w(6), 60 + 30 * pulse(t, [w(0), w(2)], .35)); img = zoom(img, 800, 1020, 1 + .28 * _sm((t - lt("sock", 2)) / .5))
    [burst2(img, t, w(i), "PULL!", x, y, c, .55, 120, DEEP) for i, x, y, c in ((0, 300, 500, YEL), (2, 400, 560, AQUA))]; burst2(img, t, w(6), "POP!", 800, 620, PINK, .8, 130, DEEP); t > w(5) and ring_hl(img, t, w(6) - .1, w(6) + .9, 770, 1090, 130); hud(img, t, "PULL IT UP!", "Over the heel", 0, (255, 130, 140), None, vprog(t, 0)); return img
def a_feel(t):
    w = lambda i: wi("sock", 3, i); img = bg("sock"); rug(img, 540, 1215, 470, 66, (110, 190, 240)); F = [w(3), w(4), w(5)]; x = 540 + 90 * math.sin((t - lt("sock", 3)) * 3.2); bun(img, t, 190, 1225, 1.0, "up" if t > w(3) else "down", 20 * pulse(t, F, .28)); chk(img, t, 905, 1225, 1.4, t > w(3), 24 * pulse(t, F, .28)); dp(img, t, x, 1225, 1.28, flip=90 if t > w(3) else 50, socks=2, joy=t > w(2), lean=6 * math.cos((t - lt("sock", 3)) * 3.2), lift=26 * pulse(t, F, .28))
    burst2(img, t, w(0), "SOFT!", 300, 500, PINK, .8, 110, DEEP); [hearts_up(img, t, s, 540 + 200 * (j - 1), 900, 1.1, 5, j) for j, s in enumerate(F)]; dn = t > w(5); hud(img, t, "SOCKS ON!", "Warm and cozy feet", 1 if dn else 0, (255, 130, 140), w(5) if dn else None, 1 if dn else vprog(t, 0)); return img

# ---------------------------------------------------------------- V2 COAT: the coat flip
def b_lay(t):
    w = lambda i: wi("coat", 0, i); img = bg("coat"); dp(img, t, 540, 905, .95, flip=60 if t < w(3) else 30, socks=2, joy=t > w(3)); q = min(1, max(0, (t - lt("coat", 0)) / (w(3) - lt("coat", 0)))); e = q * q; y = 640 + 430 * e; sq = 1 - .45 * _sm(e); put_coat(img, 540, y, 1.05, 180 + 14 * math.sin(q * 9) * (1 - q), sq)
    if q >= 1: puffs(img, t, [(w(3), x, 1190) for x in (180, 540, 900)], .8, .8, (0, -60))
    burst2(img, t, w(3), "FLAT!", 850, 560, YEL, .9, 130, DEEP); hud(img, t, "2. COAT!", "Lay it open on the floor", 1, (90, 230, 215), lt("coat", 0), vprog(t, 1)); return img
def b_hood(t):
    w = lambda i: wi("coat", 1, i); img = bg("coat"); dp(img, t, 540, 890, .95, flip=40, socks=2, joy=t > w(2), lift=hop_arc(t, [w(2)], .35, 30)); tr = _sm((t - w(0) + .05) / (w(2) - w(0) + .05)); put_coat(img, 540, 1075, 1.05, 180 * (1 - tr), .55)
    if t > w(0) + .1 and tr >= 1: arrow(img, 800, 912 + 8 * math.sin(t * 9), 180, .8, PINK); label(img, 940, 850, "HOOD", eb(t, w(2)), PINK); label(img, 175, 850, "TOES", eb(t, w(2) + .12), ORANGE); arrow(img, 300, 912 + 8 * math.sin(t * 9), 0, .8, ORANGE)
    burst2(img, t, w(4), "UPSIDE DOWN!", 540, 470, YEL, 1.0, 104, DEEP); hud(img, t, "HOOD BY TOES!", "It looks upside down", 1, (90, 230, 215), None, vprog(t, 1)); return img
def b_arms(t):
    w = lambda i: wi("coat", 2, i); img = bg("coat")
    if t < w(3) - .05:                                             # bend down, flippers slide into the armholes
        q = _sm((t - lt("coat", 2)) / .5); g = 890 + 46 * q; dp(img, t, 540, g, .95, flip=-5, socks=2, bob=0, sway=0, expr=None); put_coat(img, 540, 1075, 1.05, 0, .55); l = Lay((250, 560, 830, 1240)); u = _sm((t - w(0)) / max(.1, w(2) - w(0) + .2))
        for s in (-1, 1):
            a, b = (540 + s * 92, g - 195), (540 + s * 84, 1008); c = lerp(a, (b[0], b[1]), min(1, .5 + .5 * u)); l.line([a, (540 + s * 128, (a[1] + c[1]) / 2), c], 40, NAVY)
            if u > .5: v = (u - .5) * 2; p = (540 + s * 84, 1010); e = lerp(p, (540 + s * 205, 1090), v); l.line([p, e], 50, lighter(TEAL, 30)) if v > .1 else None
        l.flush(img); [ring_hl(img, t, w(0), w(2) + .2, 540 + s * 86, 1010, 62) for s in (-1, 1)]; burst2(img, t, w(2) - .1, "ARMS IN!", 540, 480, PINK, .8, 110, DEEP)
    else: phi = _sm((t - w(3) + .05) / (w(6) - w(3) + .1)); flip_pip(img, t, 540, 1215, 1.12, phi, socks=2, joy=phi > .9, lift=18 * phi); t > w(4) and [arrow(img, x, 700 - 60 * ((t * 1.6) % 1), -90, 1.0, YEL) for x in (130, 950)]
    hud(img, t, "ARMS IN!" if t < w(3) else "LIFT IT HIGH!", "Two arms, two sleeves" if t < w(3) else "Up over your head", 1, (90, 230, 215), None, vprog(t, 1)); return img
def b_flip(t):
    w = lambda i: wi("coat", 3, i); img = bg("coat"); q = min(1, max(0, (t - w(0)) / (w(2) - w(0) + .12))); phi = 1 + q * q * (3 - 2 * q) if q < 1 else 2; L_ = w(2) + .12; on = q >= 1; spin = _sm((t - w(3)) / .8); sx = math.cos(math.tau * spin) if 0 < spin < 1 else 1; sx = (1 if sx >= 0 else -1) * max(.18, abs(sx)); l = Lay((60, 400, 1020, 1240))
    if 0 < q and t < L_ + .5: [l.poly(star_pts(540 + 420 * math.sin(a) * (1 if j % 2 else -1), 800 - 340 * math.cos(a), 24 - 2 * j, .5, a * 3), (YEL, WHITE, PINK)[j % 3]) for j in range(8) for a in (max(0, min(1, q * 1.3 - .05 * j)) * 2.4,)]; l.flush(img)
    flip_pip(img, t, 540, 1215, 1.12, phi, socks=2, joy=True, lift=18 * (1 - q) + 80 * math.sin(math.pi * q) * (not on) + hop_arc(t, [w(5)], .4, 60), sx=abs(sx) if on else 1.0, flip=110 if t > w(5) else 80)
    bun(img, t, 170, 1225, .85, "up", bounce(t)); chk(img, t, 920, 1225, 1.2, True, bounce(t, 1)); burst2(img, t, w(0), "FLIP!", 540, 500, YEL, .9, 190, DEEP); burst2(img, t, w(5), "IT'S ON!", 540, 500, PINK, 1.1, 150, DEEP); confetti(img, t, w(5), 1.4, 30, 3); dn = t > w(5); hud(img, t, "FLIP IT OVER!", "Ta-da! The coat is on", 2 if dn else 1, (90, 230, 215), w(5) if dn else None, 2 if dn else vprog(t, 1)); return img

# ---------------------------------------------------------------- V3 ZIP
def zmac(img, t, G, zy=None, hem=1130, wob=0, box=True):           # giant zip: G(y) = half gap, closed below the slider zy
    l = Lay((0, 380, W, 1300)); ys = list(range(372, hem + 1, 20)) + [hem]; l.rr(0, 380, W, 1300, 0, (250, 250, 255))
    for s in (-1, 1):
        l.poly([(540 + s * 700, 372)] + [(540 + s * (G(y) + 46), y) for y in ys] + [(540 + s * 700, hem)], TEAL); [l.line([(540 + s * (G(y) + 84), y), (540 + s * 620, y + 14)], 9, TEAL_D) for y in range(470, hem - 60, 190)]; l.line([(540 + s * (G(hem) + 46), hem - 8), (540 + s * 700, hem - 8)], 26, TEAL_L)
        l.poly([(540 + s * (G(y) + 58), y) for y in ys] + [(540 + s * G(y), y) for y in ys[::-1]], (232, 238, 250)); [l.rr(min(540 + s * (G(y) + 26), 540 + s * (G(y) - 12)), y, max(540 + s * (G(y) + 26), 540 + s * (G(y) - 12)), y + 17, 6, (136, 148, 178)) for y in range(390 + (17 if s > 0 else 0), hem - 80, 34)]
    gl, gr = 540 - G(hem), 540 + G(hem); l.rr(gl - 30, hem - 84, gl + 24, hem + 8, 10, (108, 120, 152)) if box else None; l.rr(gr - 6, hem - 92, gr + 14, hem - 6, 7, (160, 170, 196)); 
    if zy: l.rr(496, zy - 52, 584, zy + 52, 22, (108, 120, 152)); l.rr(506, zy - 42, 574, zy + 42, 16, (176, 186, 210)); puller(l, 540, zy + 10, 3.0, wob)
    l.flush(img)
def paws(img, l_, r_):                                             # two flipper tips from the bottom corners
    l = Lay((0, 760, W, 1300))
    for s, (x, y) in ((-1, l_), (1, r_)): b = (x + s * 330, y + 190); l.line([(x, y), b], 150, (60, 78, 112)); l.line([(x, y), b], 138, NAVY); l.line([lerp((x, y), b, .5), b], 164, TEAL_D); l.line([lerp((x, y), b, .54), b], 152, TEAL); l.line([lerp((x, y), b, .5), lerp((x, y), b, .52)], 166, TEAL_L)
    l.flush(img)
def c_click(t):
    w = lambda i: wi("zip", 0, i); img = bg("zip"); q = ease_back(min(1, max(0, (t - w(2)) / max(.1, w(3) - w(2) + .05)))) if t > w(2) else 0; g0 = 120 * (1 - q) + 6; G = lambda y: g0 + (1130 - y) * .16; zmac(img, t, G, None); sh = 5 * math.sin(t * 20) * (t < w(3)); paws(img, (540 - g0 - 130, 1150 + sh), (540 + g0 + 130, 1150 - sh))
    if t > w(3): d = ImageDraw.Draw(img); [sparkle4(d, 540 + 150 * math.cos(a), 1090 + 120 * math.sin(a), 30 * max(0, 1 - (t - w(3)) / .8), YEL) for a in np.linspace(math.pi, math.tau, 6)]
    t < w(3) and ring_hl(img, t, w(0), w(3), 540, 1090, 190); burst2(img, t, w(3), "CLICK!", 540, 720, YEL, 1.1, 180, DEEP); hud(img, t, "3. ZIP!", "Hold the bottom, push it in", 2, (130, 190, 255), lt("zip", 0), vprog(t, 2)); return img
def c_zip(t):
    w = lambda i: wi("zip", 1, i); img = bg("zip"); q = .22 * _sm((t - w(0)) / .6) + .20 * _sm((t - w(3)) / .5) + .1 * _sm((t - w(6)) / .2); q += .012 * math.sin(t * 44) * (t > w(6) + .2); dp(img, t, 540, 1240, 1.62, flip=20, socks=2, coat="on", zq=max(.03, q), sway=1, bob=5, joy=w(2) < t < w(6)); [arrow(img, x, 900 - 90 * ((t * 1.4) % 1), -90, 1.0, YEL) for x in (130, 950)]; label(img, 870, 815, "CHIN", eb(t, w(6) - .1), PINK); burst2(img, t, w(0), "ZIP!", 270, 480, YEL, .6, 130, DEEP); burst2(img, t, w(3), "ZIP!", 810, 470, AQUA, .6, 130, DEEP)
    hud(img, t, "ZIP IT UP!", "Up, up to my chin", 2, (130, 190, 255), None, vprog(t, 2)); return img
def c_stuck(t):
    w = lambda i: wi("zip", 2, i); img = bg("zip"); zy = 800; slow = t > w(3) - .05; tug = 9 * math.sin(t * 38) * (not slow); G = lambda y: 0 if y > zy else min(190, (zy - y) * .5); zmac(img, t, G, zy + tug * .6, wob=tug * 2, box=False); l = Lay((380, 680, 720, 900)); k = 1 - _sm((t - w(5)) / .7)
    k > .05 and (l.poly([(560, 770), (560 + 120 * k, 720), (560 + 150 * k, 790), (560 + 100 * k, 850), (556, 820)], darker(LIN, 40)), l.poly([(562, 776), (560 + 108 * k, 732), (560 + 134 * k, 790), (560 + 92 * k, 838), (560, 812)], LIN)); l.flush(img)
    br = math.sin((t - w(3)) * 2.6) if slow else 0; inset(img, t, 225, 1040, int(165 + 10 * br), eb(t, lt("zip", 2)), coat="on", zq=.5, expr="calm" if slow else "worry", flip=10, bob=0, sway=0, mouth=None); burst2(img, t, w(2), "STUCK!", 540, 520, (255, 120, 120), 1.0, 160, DEEP)
    if slow: label(img, 790, 1010, "SLOW...", eb(t, w(4)), (80, 190, 120), 64); label(img, 790, 1130, "NO RUSH!", eb(t, w(6)), (80, 190, 120), 56)
    hud(img, t, "OH NO, STUCK!" if not slow else "TAKE YOUR TIME!", "That happens to everyone", 2, (130, 190, 255), None, vprog(t, 2)); return img
def c_climb(t):
    w = lambda i: wi("zip", 3, i); img = bg("zip"); q = .5 - .16 * _sm((t - w(0)) / .4) + .66 * _sm((t - w(1) - .3) / (w(5) + .15 - w(1) - .3)); dn = t > w(5) + .15; bun(img, t, 130, 1235, .95, "up" if t > w(3) else "down", bounce(t)); chk(img, t, 965, 1235, 1.3, t > w(3), bounce(t, 1)); dp(img, t, 540, 1240, 1.55, flip=110 if dn else 20, socks=2, coat="on", zq=q, sway=2, bob=6, joy=t > w(3), lift=hop_arc(t, [w(5) + .15], .4, 50))
    [burst2(img, t, s, "UP!", x, y, c, .5, 120, DEEP) for s, x, y, c in ((w(2), 180, 800, YEL), (w(3), 900, 680, PINK), (w(4), 180, 560, AQUA))]; twinkles(img, t, w(5), (200, 500, 880, 1100), 16, 1.4, 3); label(img, 540, 1190, "", 0, PINK); hud(img, t, "ALL ZIPPED!" if dn else "TRY AGAIN!", "You kept trying!" if dn else "Down a little, then up", 3 if dn else 2, (130, 190, 255), w(5) + .15 if dn else None, 3 if dn else vprog(t, 2)); return img

# ---------------------------------------------------------------- V4 SHOES: two half hearts make one
@functools.lru_cache(None)
def shoe_top(side):                                                # 260 x 440 from above, toes up; side -1 = left shoe; half heart on the inner edge
    l = Lay((0, 0, 260, 440)); X = 130; s = side; sh = lambda e: bez((X - s * (88 + e), 300), (X - s * (100 + e), 90 - e), (X - s * 30, 14 - e), (X + s * 40, 16 - e)) + bez((X + s * 40, 16 - e), (X + s * (110 + e), 40), (X + s * (98 + e), 200), (X + s * (84 + e), 300)) + bez((X + s * (84 + e), 300), (X + s * (84 + e), 440 + e), (X - s * (84 + e), 440 + e), (X - s * (88 + e), 300))
    l.poly(sh(0), WHITE); l.poly([(X + (x - X) * .9, 226 + (y - 226) * .93) for x, y in sh(0)], SHOE); l.ell(X, 306, 66, 108, SHOE_D); l.ell(X, 308, 58, 99, (255, 240, 214)); l.poly([(X + s * 90, 150), (X - s * 92, 168), (X - s * 92, 214), (X + s * 90, 196)], YEL); l.poly(star_pts(X - s * 50, 188, 15, .5), WHITE); l.ell(X + s * 10, 78, 46, 32, lighter(SHOE, 46))
    hx = X - s * 60                                                # inner edge of the insole
    tmp = Image.new("RGBA", l.im.size, (0, 0, 0, 0)); heart(ImageDraw.Draw(tmp), 2 * hx, 2 * 312, 2 * 56, RED); a = np.array(tmp); xx = np.arange(a.shape[1]); a[:, (xx < 2 * hx) if s > 0 else (xx > 2 * hx)] = 0
    l.im.alpha_composite(Image.fromarray(a)); return l.im.resize((260, 440), Image.LANCZOS)
SHOE_TOP = shoe_top
def d_base(t, sub_y=0):
    img = bg("shoe"); l = Lay((60, 620, 1020, 1300)); l.rr(90, 650, 990, 1290, 50, (90, 176, 130)); l.rr(112, 672, 968, 1290, 40, (120, 206, 156)); l.flush(img); return img
def d_feet(img, t): l = Lay((200, 1130, 880, 1300)); [(sock(l, [(540 + s * 150, 1215 + 1.5 * i + 5 * math.sin(t * 8 + s)) for i in range(60)], 110, 1, 0, False)) for s in (-1, 1)]; l.flush(img)
def d_half(t):
    w = lambda i: wi("shoe", 0, i); img = d_base(t); z = eb(t, lt("shoe", 0), .35); d_feet(img, t)
    for s in (-1, 1): sp = shoe_top(-s); hp = 24 * pulse(t, [w(5) + .1 * (s > 0), w(0)], .35); sp = cached_scaled("st", shoe_top, (-s,), 1.06); put(img, sp, 540 + s * (270 + 300 * (1 - z)), 930 - hp, -s * 8)
    [ring_hl(img, t, w(1), le("shoe", 0) + .2, 540 + s * (270 + 30), 1022, 84, PINK) for s in (-1, 1)]; inset(img, t, 540, 560, 128, eb(t, lt("shoe", 0) + .1), socks=2, coat="on", zq=1, flip=40, bob=6); burst2(img, t, w(5), "HMM?", 850, 560, YEL, .9, 110, DEEP); hud(img, t, "4. SHOES!", "Find the two half hearts", 3, (200, 165, 255), lt("shoe", 0), vprog(t, 3)); return img
def d_match(t):
    w = lambda i: wi("shoe", 1, i); img = d_base(t); q = _sm((t - lt("shoe", 1)) / (w(2) - lt("shoe", 1))); u = _sm((t - w(3)) / max(.1, w(4) - w(3))); on = t > w(4); d_feet(img, t)
    for s in (-1, 1):                                              # the shoes swap sides, then slide together
        x = 540 + s * (-math.cos(math.pi * q)) * 270 * 1.0; x = 540 + (x - 540) * (1 - .58 * u) if q >= 1 else x; y = 930 - s * 110 * math.sin(math.pi * q); sp = cached_scaled("st", shoe_top, (s,), 1.06); put(img, sp, x, y - 20 * pulse(t, [w(4)], .3), (s * 8 * math.cos(math.pi * q)) * (1 - u) * -1 if q < 1 else -s * -8 * (1 - u) * -1 * 0)
    if on: z = eb(t, w(4)); r = 74 * z * (1 + .06 * math.sin(t * 8)); cy = 1012 - 250 * _sm((t - w(6)) / .5) * 0; glows(img, [(540, cy, 260, (255, 240, 170), 170)]); d = ImageDraw.Draw(img); heart(d, 540, cy, r + 12, WHITE); heart(d, 540, cy, r, RED); d.ellipse([500, cy - 42, 522, cy - 24], fill=(255, 180, 190))
    inset(img, t, 540, 560, 128, 1, socks=2, coat="on", zq=1, flip=100 if on else 40, joy=on, bob=6); label(img, 250, 1190, "LEFT", eb(t, w(6)), BLUE, 54); label(img, 830, 1190, "RIGHT", eb(t, w(6) + .12), ORANGE, 54); hearts_up(img, t, w(6), 540, 860, 1.2, 8, 2)
    hud(img, t, "ONE HEART!" if on else "MATCH THEM!", "Now they are on the right feet" if on else "Swap the shoes round", 3, (200, 165, 255), w(4) if on else None, vprog(t, 3)); return img
def shoe_shot(img, t, off, tilt, strap, drop=0):
    """side view: stripy leg comes down into the shoe."""
    ox, oy = off; rot = lambda p: ((p[0] - 420) * math.cos(tilt) - (p[1] - 1040) * math.sin(tilt) + 420 + ox, (p[0] - 420) * math.sin(tilt) + (p[1] - 1040) * math.cos(tilt) + 1040 + oy); P = [rot(p) for p in path([(735, 1085), (400, 1085), (400, 260)], 90, 150)]; l = Lay((60, 380, 1060, 1300)); sock(l, P, 130, 1, 0, False); shoe_side(l, 250, 715, 1.55, strap); l.flush(img)
def d_push(t):
    w = lambda i: wi("shoe", 2, i); img = bg("shoe"); rug(img, 560, 1225, 470, 50, (120, 206, 156)); q = _sm((t - lt("shoe", 2) - .1) / (w(3) + .15 - lt("shoe", 2))); h = ease_back(min(1, max(0, (t - w(4)) / max(.1, w(6) - w(4) + .1)))) if t > w(4) else 0; wg = 8 * math.sin(t * 24) * (w(3) < t < w(5)); shoe_shot(img, t, (-40 * (1 - q) + wg - 20 * (1 - h), -250 * (1 - q) - 60 * (1 - h)), .30 * (1 - h) * 1.0, 0)
    inset(img, t, 870, 590, 145, 1, socks=2, coat="on", zq=1, flip=60, joy=h >= 1, bob=6); burst2(img, t, w(0), "PUSH!", 720, 860, YEL, .8, 130, DEEP); burst2(img, t, w(6), "HEEL IN!", 690, 860, PINK, .9, 110, DEEP); hud(img, t, "PUSH, PUSH!", "Toes first, then heel", 3, (200, 165, 255), None, vprog(t, 3)); return img
def d_stomp(t):
    w = lambda i: wi("shoe", 3, i); img = bg("shoe"); S = STOMPS()
    if t < w(4) - .12: q = _sm((t - w(0) - .1) / max(.1, w(2) - w(0))); rug(img, 560, 1225, 470, 50, (120, 206, 156)); shoe_shot(img, t, (0, 0), 0, q); inset(img, t, 870, 590, 145, 1, socks=2, coat="on", zq=1, flip=60, joy=q >= 1, bob=6); burst2(img, t, w(2), "STICK!", 700, 860, YEL, .7, 130, DEEP); hud(img, t, "STICK IT DOWN!", "Press the strap", 3, (200, 165, 255), None, vprog(t, 3)); return img
    k = max([j for j, s in enumerate(S) if t >= s - .05] or [0]); s_ = -1 if k % 2 else 1; hp = hop_arc(t, [x - .16 for x in S], .24, 50); l = Lay((60, 1120, 1020, 1300))
    for x in S:
        u = (t - x) / .45
        if 0 <= u < 1: l.ell(540, 1232, 150 + 330 * u, 18 + 40 * u, (255, 255, 255, int(200 * (1 - u)))); l.ell(540, 1232, 120 + 320 * u, 12 + 34 * u, (186, 160, 224, 255))
    l.flush(img); bun(img, t, 180, 1225, 1.0, "up", hp); chk(img, t, 910, 1225, 1.4, True, hp); dp(img, t, 540, 1232, 1.35, flip=90 if k % 2 else 40, socks=2, coat="on", zq=1, shoes=2, joy=True, lean=s_ * 9, lift=hp, bob=0, sway=0); [burst2(img, t, x, "STOMP!", (250, 820)[j % 2], 500 + 30 * (j % 2), (YEL, PINK, AQUA, ORANGE)[j], .33, 110, DEEP) for j, x in enumerate(S)]
    dn = t > S[1]; hud(img, t, "STOMP, STOMP!", "All strapped in", 4 if dn else 3, (200, 165, 255), S[1] if dn else None, 4 if dn else vprog(t, 3)); return img

# ---------------------------------------------------------------- lyrics, intro, outro
COLW = {"flip": YEL, "coat": (90, 235, 220), "pip": PIPC, "dressed": PINK, "wiggle": YEL, "toes": ORANGE, "scrunch": YEL, "sock": (255, 130, 145), "socks": (255, 130, 145), "pull": AQUA, "heel": PINK, "soft": PINK, "cozy": ORANGE, "feel": YEL, "lay": AQUA, "flat": YEL, "ground": ORANGE, "hood": PINK, "wrong": YEL, "arms": PINK, "sleeves": (90, 235, 220), "lift": ORANGE, "high": YEL, "over": AQUA, "fly": PINK, "hold": AQUA, "bottom": ORANGE, "click": YEL, "zip": (130, 190, 255), "up": YEL, "chin": PINK, "sticks": (255, 130, 130), "time": (120, 230, 150), "try": ORANGE, "again": ORANGE, "climb": PINK, "half": PINK, "heart": (255, 120, 140), "shoe": (200, 165, 255), "shoes": (200, 165, 255), "match": AQUA, "halves": PINK, "one": YEL, "two": YEL, "push": YEL, "down": AQUA, "stick": YEL, "strap": ORANGE, "stomp": PINK, "done": YEL, "can": YEL, "do": YEL, "out": AQUA, "run": PINK}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), (205, 215, 255))
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col, 74)
def scene_intro(t):
    P = TITLE_T[0] - .08; img = bg("intro"); q = max(0, (t - .12) / (P - .12)); phi = .75 + 1.25 * _sm(q) if t > .12 else .75 + .2 * math.sin(t * 20) * 0
    hp = 110 * math.sin(math.pi * min(1, q)) if t < P else hop_arc(t, [P, TITLE_T[6]], .45, 60); on = t >= P; flip_pip(img, t, 540, 1235, 1.3, 2 if on else min(1.9, phi), socks=2, shoes=2, joy=on, lift=hp, flip=wave_flip(t), mouth=True if not on else None); d = ImageDraw.Draw(img)
    if not on: big_word(d, (540, 150), "CAN YOU", 170, YEL); big_word(d, (540, 325), "FLIP IT?!", 170, WHITE); return img
    bun(img, t, 150, 1240, .95, "up", bounce(t)); chk(img, t, 945, 1240, 1.3, True, bounce(t, 1)); confetti(img, t, P, 1.8, 36, 4, 440); d = ImageDraw.Draw(img); big_word(d, (540, 140), "FLIP MY", int(170 * eb(t, P)), YEL); t > TITLE_T[2] - .08 and big_word(d, (540, 320), "COAT!", int(200 * eb(t, TITLE_T[2] - .08)), (90, 235, 220))
    if t > TITLE_T[3] - .05: z = eb(t, TITLE_T[3] - .05); label(img, 540, 480, "Get dressed with Pip!", z, PINK, 58)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 74)
    return img
def o_done(t):
    w = lambda i: wi("outro", 0, i); img = bg("done"); rug(img, 540, 1215, 470, 66, (255, 214, 120)); T4 = [w(0), w(1), w(2), w(4)]; dn = t > w(6) - .1; l = Lay((20, 380, 1060, 1240))
    for k, (x, y) in enumerate(((165, 960), (165, 640), (915, 640), (915, 960))): z = eb(t, T4[k]); z > .05 and (l.ell(x, y, 112 * z, 112 * z, (GREEN, TEAL, BLUE, SHOE)[k]), l.ell(x, y, 100 * z, 100 * z, WHITE), icon(l, k, x, y, 2.1 * z))
    l.flush(img); dp(img, t, 540, 1225, 1.4, flip=120 if dn else 60, socks=2, coat="on", zq=1, shoes=2, joy=dn, lift=hop_arc(t, T4 + [w(6)], .35, 36)); confetti(img, t, w(6), 1.5, 34, 6); hud(img, t, "ALL DONE!" if dn else "LOOK AT ME!", "I got dressed by myself", 4, YEL, w(6) - .1 if dn else None, 4); return img
@functools.lru_cache(None)
def _far(): img = vgrad((120, 204, 255), (226, 246, 255)).convert("RGBA"); d = ImageDraw.Draw(img); l = Lay(); l.ell(860, 540, 84, 84, (255, 226, 120)); l.flush(img); [cloud(d, x, y, s) for x, y, s in ((220, 520, 1.1), (620, 460, .7))]; l = Lay(); ground(l, 900, 50, (150, 214, 150), 170); l.flush(img); return img
def park(img, t, v):                                               # hills and trees run past
    d = ImageDraw.Draw(img); off = t * v
    for k in range(6): x = (k * 260 - off * .5) % 1560 - 200; tree(d, x, 1010, 1.0 - .1 * (k % 3), ((96, 184, 110), (70, 164, 110), (120, 196, 96))[k % 3])
    l = Lay((0, 940, W, H)); l.rr(0, 1000, W, H, 0, (116, 196, 104)); l.rr(0, 1120, W, 1290, 0, (246, 218, 160)); [l.ell((k * 220 - off) % 1320 - 100, 1262, 26, 8, (226, 192, 128)) for k in range(6)]; [l.rr((k * 200 - off) % 1200 - 60, 1050, (k * 200 - off) % 1200 - 40, 1124, 6, WHITE) for k in range(6)]; l.rr(0, 1066, W, 1082, 0, WHITE); l.flush(img)
def o_run(t):
    w = lambda i: wi("outro", 1, i); img = _far().copy(); run = t > w(4) - .1; park(img, t - w(4) if run else 0, 620 if run else 0); r = lambda o: 44 * abs(math.sin(t * 11 + o)) if run else bounce(t, 0, o, 16); le_ = 10 if run else 0
    bun(img, t, 140, 1235, .95, "up", r(1)); chk(img, t, 950, 1235, 1.2, True, r(2)); dp(img, t, 540, 1245, 1.2, flip=(100 if math.sin(t * 11) > 0 else 30) if run else 120, socks=2, coat="on", zq=1, shoes=2, joy=True, lift=r(0), lean=-le_ + 5 * math.sin(t * 11) * run, bob=0)
    if run: puffs(img, t, [(w(4) + .22 * j, 420 - 30 * (j % 2), 1240) for j in range(18)], .5, .5, (-260, -40))
    headline(img, "I CAN DO IT!", "All by myself!", YEL, eb(t, lt("outro", 1))); hearts_up(img, t, w(0), 540, 820, 1.3, 8, 4); burst2(img, t, w(4), "LET'S GO!", 540, 480, PINK, 1.0, 130, DEEP); return img
def scene_outro(t):
    if t < END_T: return o_done(t) if t < lt("outro", 1) else o_run(t)
    u = t - END_T; bk = _sm((t - DUR + .6) / .5); img = bg("intro") if bk else _far().copy(); bk or park(img, END_T - wi("outro", 1, 4), 620); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 50); z = .6 + .4 * ease_back(min(1, u / .4))
    if bk: flip_pip(img, t, 540, 1235, 1.3, 2 - 1.25 * bk if bk > .04 else 2, socks=2, shoes=2, mouth=False, joy=True, lift=60 * math.sin(math.pi * bk))
    else: bun(img, t, 135, 1235, .95, "up", bounce(t)); chk(img, t, 950, 1235, 1.2, True, bounce(t, 1)); dp(img, t, 540, 1240, 1.25, flip=wave_flip(t), socks=2, coat="on", zq=1, shoes=2, joy=True, lift=hy)
    d = ImageDraw.Draw(img); big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); s = "Can you flip your coat?"; outlined(d, (540, 330), s, fit_font(d, s, int(80 * z), 980), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1390), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1485), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SHOTS = {"sock": (a_toes, a_scrunch, a_pull, a_feel), "coat": (b_lay, b_hood, b_arms, b_flip), "zip": (c_click, c_zip, c_stuck, c_climb), "shoe": (d_half, d_match, d_push, d_stomp)}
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
