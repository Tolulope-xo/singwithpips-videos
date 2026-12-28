"""Sing with Pip #84 — "Pack My Bag! School Day with Pip!" — original ROUTINE song: pack the school bag, get dressed, walk, goodbye hug.
A big red bag with a see-through pocket shows each thing going in; a packing list on top gets a tick for every step.
V4 is about feeling shy at the gate: one hug, and "you'll come back" (Granny is there again in the last shot).
Original rhyme + tune (B major, 76 BPM "backpack strut"). Pip's sprite is identical to video #1.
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
THEMES = ["kitchen", "bedroom", "hall", "school"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (B-G#m | E-F#7 | G#m-E | C#m-F#7)
MEL = [["F#4", "B4", "B4", "D#5", "C#5", "B4", "G#4"], ["B4", "C#5", "E5", "E5", "C#5", "A#4", "F#4"],
       ["D#5", "D#5", "B4", "G#4", "B4", "E5", "E5"], ["G#4", "C#5", "E5", "C#5", "F#5", "E5", "C#5"]]
MO = [["E5", "G#5", "E5", "B4", "D#5", "F#5", "D#5"], ["C#5", "E5", "G#5", "F#5", "E5", "C#5", "B4"]]
VERSES = [
    ("kitchen", ["O-pen up my big red bag!", "Here's my name, it's on the tag!", "In goes lunch, a snack for me!", "Crunch-y car-rots, one, two, three!"]),
    ("bedroom", ["Wa-ter bot-tle, glug, glug, glug!", "For my nap, a blan-ket snug!", "Sto-ry book with pag-es bright!", "Zip, zip, zip! I shut it tight!"]),
    ("hall", ["Left shoe, right shoe, wig-gle toes!", "Do my but-tons up in rows!", "Put my bag up on my back!", "Down the path, go clack, clack, clack!"]),
    ("school", ["Here's my school! I hold your hand!", "Feel-ing shy? I un-der-stand!", "One big hug and off I go!", "You'll come back, I know, I know!"]),
]
OUTRO = ["Lunch, book, bot-tle, hug and cheer!", "School is fun when friends are here!"]
TITLE_WORDS = ["Pack", "My", "Bag!", "School", "Day", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("kitchen", 2, 6), ("bedroom", 6, 10), ("hall", 10, 14), ("school", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 1.7, 2.8, 3.2, 3.5, 3.8]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def le(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
END_T = 21 * BAR
K, B_, H_, S_ = THEMES
# the moment each thing on the packing list is done (tick)
def ticks(): return [le(K, 3) + .1, lt(B_, 1) + .15, lt(B_, 2) + .15, lt(B_, 3) + .15, wi(H_, 0, 4), wi(H_, 1, 5) + .1, wi(H_, 2, 6), wi(S_, 2, 2)]

def sfx_events():
    ev = [(.0, ("zip", 1)), (.3, ("pop", 0)), (.45, ("pop", 1)), (.6, ("pop", 2)), (TITLE_T[0], ("tada", 0)), (TITLE_T[3], ("bell", 5)), (TITLE_T[-1], ("shine", 0))]
    ev += [(x, ("bell", 3 + j)) for j, x in enumerate(ticks())]
    k, b, h, s = THEMES
    ev += [(wi(k, 0, 0), ("zip", 1)), (wi(k, 0, 3), ("pop", 0)), (lt(k, 1), ("whoosh", 0))] + [(wi(k, 1, 4 + j) + .02, ("write", j)) for j in range(3)] + [(wi(k, 1, 6) + .1, ("shine", 0))]
    ev += [(wi(k, 2, 2), ("pop", 0)), (wi(k, 2, 4), ("pop", 1)), (wi(k, 2, 6), ("pop", 2))] + [(wi(k, 3, j), ("crunch", 0)) for j in (0, 1)] + [(wi(k, 3, 2 + j), ("pop", j)) for j in range(3)] + [(le(k, 3), ("whoosh", 1))]
    ev += [(wi(b, 0, 2 + j), ("glug", j)) for j in range(3)] + [(lt(b, 1), ("whoosh", 1)), (wi(b, 1, 4), ("whoosh", 0)), (lt(b, 2), ("whoosh", 1)), (wi(b, 2, 0), ("flip", 0)), (wi(b, 2, 3), ("flip", 1)), (wi(b, 2, 3) + .3, ("flip", 0)), (wi(b, 2, 4), ("shine", 0)), (lt(b, 3), ("whoosh", 1))]
    ev += [(wi(b, 3, j), ("zip", j)) for j in range(3)] + [(wi(b, 3, 6), ("clack", 0)), (wi(b, 3, 6) + .1, ("shine", 0))]
    ev += [(wi(h, 0, 0), ("clack", 0)), (wi(h, 0, 2), ("clack", 1)), (wi(h, 0, 4), ("boing", 0)), (wi(h, 0, 5), ("boing", 1))] + [(wi(h, 1, j), ("pop", j - 2)) for j in (2, 3, 4, 5)] + [(wi(h, 2, 0), ("whoosh", 0)), (wi(h, 2, 6), ("clack", 0)), (wi(h, 2, 6) + .1, ("tada", 0))] + [(wi(h, 3, 4 + j), ("clack", j % 2)) for j in range(3)]
    ev += [(wi(s, 0, 2), ("bell", 7)), (wi(s, 0, 6), ("shine", 0)), (wi(s, 1, 3), ("pop", 1)), (wi(s, 2, 2), ("shine", 0)), (wi(s, 2, 4), ("whoosh", 0)), (wi(s, 3, 2), ("shine", 0)), (wi(s, 3, 4), ("bell", 5)), (wi(s, 3, 6), ("bell", 8))]
    ev += [(wi("outro", 0, j), ("pop", j)) for j in range(4)] + [(wi("outro", 0, 5), ("tada", 0)), (wi("outro", 1, 2), ("boing", 0)), (wi("outro", 1, 4), ("shine", 0)), (END_T, ("tada", 0))]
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
    def bass(m, d=.3):                                     # round, funky finger bass
        t = T(d); f = midi_f(m); return np.tanh(1.5 * sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (3 + 5 * h)) for h in range(1, 6))) * env(t, d, .003, .04)
    @functools.lru_cache(None)
    def clav(m, d=.16):                                    # clavinet: thin, clipped string
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * abs(math.sin(h * .42)) / h ** .7 * np.exp(-t * (7 + 1.4 * h)) for h in range(1, 13)) * env(t, d, .001, .03)
    @functools.lru_cache(None)
    def epno(m, d=1.2): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)) + .12 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 20)) * np.exp(-t * 2.2) * env(t, d, .004, .1)
    @functools.lru_cache(None)
    def whis(m, d=.3): t = T(d); f = midi_f(m) * (1 + .008 * np.sin(2 * np.pi * 5.6 * t) - .05 * np.exp(-t * 45)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .05 * noise(d, 2000, 5000, 5)) * env(t, d, .025, .06)
    @functools.lru_cache(None)
    def mar(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 28)) * env(t, d, .002)
    @functools.lru_cache(None)
    def brass(m, d=.16): t = T(d); f = midi_f(m); br = np.minimum(1, t / .05); return sum(np.sin(2 * np.pi * f * h * t) / h * br ** (h * .3) for h in range(1, 9)) * env(t, d, .015, .05)
    @functools.lru_cache(None)
    def strg(m, d=1.7): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * dt * h * t + h * dt * 9) / h ** 1.4 for h in range(1, 6) for dt in (.997, 1.003)) * env(t, d, .25, .3)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(54 + 80 * np.exp(-t * 45)) / SR) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def snare(): t = T(.14); return (noise(.14, 1300, 7500, 61) + .5 * np.sin(2 * np.pi * 185 * t)) * np.exp(-t * 26)
    @functools.lru_cache(None)
    def hat(): t = T(.05); return noise(.05, 7000, 13000, 8) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def step(a=0): t = T(.07); return (np.sin(2 * np.pi * (880 - 190 * a) * t) + .5 * np.sin(2 * np.pi * (1490 - 250 * a) * t)) * np.exp(-t * 75)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)
    # chord: (voicing, root)
    CH = {"B": ((63, 66, 71), 35), "G#m": ((63, 68, 71), 44), "E": ((64, 68, 71), 40), "F#7": ((64, 66, 70), 42), "C#m": ((64, 68, 73), 37), "B7": ((63, 69, 71), 35)}
    V = [["B", "G#m"], ["E", "F#7"], ["G#m", "E"], ["C#m", "F#7"]]
    bars = [["B", "E"], ["C#m", "F#7"]] + V * 4 + [["E", "B"], ["C#m", "C#m"], ["F#7", "F#7"], ["B"]]
    S2 = Q / 2; s4 = Q / 4                                 # four quick beats per half bar, straight 16ths
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((59, 63, 66, 71, 75, 78, 83)): add(epno(m, 1.8), t0 + j * .05, .10); add(clav(m, .3), t0 + BAR * .5 + (j % 3) * .02, .03)
            [add(brass(m, .5), t0, .025) for m in (63, 66, 71)]; add(bass(35, .8), t0, .4); add(kick(), t0, .5); add(bell(107), t0 + .4, .05); add(bass(35, .4), t0 + BAR * .5, .35); add(kick(), t0 + BAR * .5, .4); continue
        soft = vi == 3 and role in (1, 2)                  # shy moment: only e-piano, strings and a soft heartbeat
        for ci, ch in enumerate(chs):
            cv, r = CH[ch]; h0 = t0 + ci * half
            if soft:
                for q, m in enumerate((cv[0], cv[2], cv[1], cv[2])): add(epno(m), h0 + q * S2, .075)
                [add(strg(m), h0, .018) for m in cv]; add(epno(r + 12, 1.6), h0, .13)
                for q in (0, 2): add(kick(), h0 + q * S2, .2); add(kick(), h0 + q * S2 + .16, .12)
                continue
            stop = vi == 2 and role == 3 and ci == 1       # leave room for clack, clack, clack
            for q, off, dur, a in ((0, 0, .22, .36), (0, .75, .1, .2), (1, .5, .16, .26), (2, 0, .2, .3), (2, .75, .1, .2), (3, .5, .18, .28)):
                if not stop or q < 1: add(bass(r + (12 if (q, off) in ((0, .75), (2, .75)) else 7 if q == 3 else 0), dur), h0 + (q + off) * S2, a)
            if stop: add(kick(), h0, .4); continue
            for q in range(4):
                x = h0 + q * S2; q in (0, 2) and add(kick(), x, .42); q in (1, 3) and add(snare(), x, .13)
                for j in range(4): add(hat(), x + j * S2 / 4, .05 if j == 2 else .025)
                if q == 2: add(kick(), x + S2 * .75, .2)
            for p in (1, 3, 6, 7, 10, 13, 14):             # clavinet chatter
                [add(clav(m, .1), h0 + p * S2 / 4, .030 if vi != 1 else .016) for m in cv]
            if vi in (1,):
                for q, m in enumerate((cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24, cv[2] + 12, cv[1] + 12)): add(mar(m), h0 + q * S2 / 2, .06)
            if vi == 2 or b >= 18:
                for p, a in ((0, .1), (3, .1), (10, .2)): [add(brass(m, a), h0 + p * S2 / 4, .028) for m in cv]
                for q in range(4): add(step(q % 2), h0 + q * S2, .07)
            if vi == 3 or b >= 18: [add(strg(m, half * 1.1), h0, .012) for m in cv]
        if role == 3 and vi != 3 or b in (1, 20):
            for j in range(4): add(snare(), t0 + BAR - s4 * (4 - j), .06 + .03 * j)
    for L in LINES:
        for k, m in enumerate(L["mel"]):
            x = L["bar"] * BAR + k * E * L["span"]; vi = THEMES.index(L["theme"]) if L["theme"] in THEMES else 4
            fn = (whis, mar, whis, epno, whis)[vi]; add(fn(N[m] + (12 if fn is not epno else 0)), x, (.2 if with_lead else .06))
    for k, m in enumerate(("F#5", "B5", "D#6", "C#6", "D#6", "F#6", "B6")): add(bell(N[m]), TITLE_T[k] + .02, .06)
    SC = [71, 73, 75, 78, 80, 83, 85, 87, 90, 92, 95, 97, 99]
    for st, (kind, a) in sfx_events():
        st = max(0, st)
        if kind == "whoosh": t = T(.42); add(noise(.42, 700, 4500, 20 + a) * np.sin(np.pi * t / .42) ** 2, st, .09)
        elif kind == "zip":                                # teeth clicking past, faster and higher
            for j in range(16): add(noise(.02, 1800 + 160 * j, 5200 + 200 * j, j) * np.exp(-T(.02) * 120), st + .26 * (j / 16) ** .8, .16)
        elif kind == "glug":
            for j in range(3): add(slide(.09, 210 + 45 * a + 40 * j, 430 + 60 * a + 50 * j), st + .11 * j, .17)
        elif kind == "pop": add(slide(.09, 420 + 90 * max(0, a), 980 + 130 * max(0, a)), st, .13)
        elif kind == "write": add(noise(.14, 2500, 6000, 40 + a) * np.sin(np.pi * T(.14) / .14), st, .07)
        elif kind == "crunch": [add(noise(.04, 900, 5000, 50 + j) * np.exp(-T(.04) * 70), st + .05 * j, .2) for j in range(3)]
        elif kind == "flip": t = T(.22); add(noise(.22, 1500, 6500, 70 + a) * np.sin(np.pi * t / .22) ** 3, st, .12)
        elif kind == "clack": add(step(a), st, .4); add(noise(.05, 600, 3000, 80 + a) * np.exp(-T(.05) * 80), st, .16)
        elif kind == "boing": t = T(.3); add(np.sin(2 * np.pi * np.cumsum(260 + 60 * a + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)) / SR) * np.exp(-t * 9), st, .13)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .04) for j in range(7)]
        elif kind == "bell": add(bell(SC[min(a, 12)] + 12, .9), st, .06)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .06) for j, m in enumerate((71, 75, 78, 83, 87))]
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
BAGC, TEAL, VEST = (232, 62, 70), (30, 180, 170), (255, 205, 60)

# ---------------------------------------------------------------- things for the bag (original, drawn in a 300 x 300 box)
def carrot(l, x, y, s=1.0):
    for dx, a in ((-13, -14), (0, 0), (13, 14)): l.line([(x, y - 34 * s), (x + dx * s, y - 66 * s)], 11 * s, (80, 180, 80))
    l.poly([(x - 24 * s, y - 34 * s), (x + 24 * s, y - 34 * s), (x + 5 * s, y + 52 * s), (x - 5 * s, y + 52 * s)], (255, 140, 40)); l.ell(x, y - 34 * s, 24 * s, 11 * s, (255, 160, 70))
    l.line([(x - 13 * s, y - 14 * s), (x + 2 * s, y - 12 * s)], 5 * s, (225, 110, 25)); l.line([(x, y + 10 * s), (x + 9 * s, y + 9 * s)], 5 * s, (225, 110, 25))
@functools.lru_cache(maxsize=160)
def item(kind, fr=0, size=300):
    l = Lay((0, 0, 300, 300))
    if kind == "lunch":
        l.arc(150, 104, 46, 180, 360, 15, (30, 130, 125)); l.rr(36, 96, 264, 252, 34, (30, 150, 142)); l.rr(36, 90, 264, 240, 34, TEAL); l.rr(36, 90, 264, 146, 28, (90, 220, 205)); l.rr(36, 138, 264, 150, 0, (30, 150, 142)); l.rr(132, 126, 168, 166, 8, YEL)
        l.ell(108, 186, 9, 12, INK); l.ell(192, 186, 9, 12, INK); l.arc(150, 188, 22, 25, 155, 7, INK)
    elif kind == "open":                                   # open lunch box from above: fr = things inside (apple, sandwich, 3 carrots)
        l.rr(6, 30, 294, 270, 40, (30, 150, 142)); l.rr(14, 34, 286, 258, 34, TEAL); l.rr(30, 50, 146, 242, 22, (238, 252, 248)); l.rr(156, 50, 270, 142, 22, (238, 252, 248)); l.rr(156, 152, 270, 242, 22, (238, 252, 248))
        if fr > 0: l.ell(202, 100, 27, 31, (232, 60, 70)); l.ell(224, 100, 27, 31, (232, 60, 70)); l.line([(213, 74), (219, 60)], 6, (120, 80, 50)); l.ell(232, 66, 12, 7, (90, 190, 90)); l.ell(196, 88, 6, 9, (255, 170, 170))
        if fr > 1: l.poly([(166, 232), (262, 232), (214, 160)], (200, 140, 80)); l.poly([(178, 227), (250, 227), (214, 172)], (255, 236, 200)); l.rr(172, 222, 256, 229, 3, (120, 200, 90)); l.rr(174, 229, 254, 236, 3, (255, 205, 60))
        for j in range(max(0, fr - 2)): carrot(l, 54 + 34 * j, 150, .82)
    elif kind == "carrot": carrot(l, 150, 150, 1.9)
    elif kind == "bottle":                                 # fr 0..12 water level
        l.rr(88, 66, 212, 276, 30, (60, 120, 210)); l.rr(96, 74, 204, 268, 24, (226, 244, 255)); lv = 268 - 178 * fr / 12
        if fr: l.rr(96, lv, 204, 268, 22 if fr > 2 else 8, (90, 185, 250)); l.ell(150, lv + 4, 54, 9, (160, 218, 255)); [l.ell(x, y, 6, 6, (215, 240, 255)) for x, y in ((122, 246), (176, 226), (140, 190)) if y > lv + 14]
        l.poly(star_pts(150, 176, 27), YEL); l.rr(106, 92, 116, 210, 5, WHITE)
    elif kind == "lid": l.rr(82, 58, 218, 92, 12, (60, 120, 210)); l.rr(104, 34, 196, 66, 12, (90, 150, 235)); l.rr(134, 10, 166, 44, 10, (255, 150, 180))
    elif kind == "full": return Image.alpha_composite(item("bottle", 12, size), item("lid", 0, size))
    elif kind == "blanket":
        for j, (y, c) in enumerate(((214, (120, 95, 205)), (162, (150, 125, 235)), (110, (175, 150, 255)))): l.rr(40, y, 260, y + 56, 27, darker(c, 22)); l.rr(40, y - 4, 260, y + 48, 25, c); l.ell(246, y + 22, 9, 16, darker(c, 30))
        [l.poly(star_pts(x, 130, 13), YEL) for x in (90, 150, 206)]; [l.poly(star_pts(x, y, 9), WHITE) for x, y in ((120, 184), (180, 184), (90, 236), (150, 236), (210, 236))]
    elif kind == "book":
        l.rr(56, 40, 250, 266, 14, (50, 90, 190)); l.rr(66, 48, 252, 258, 8, WHITE); l.rr(50, 34, 240, 258, 14, PIPC); l.rr(50, 34, 76, 258, 10, (60, 120, 220)); l.poly(star_pts(158, 120, 50), YEL); l.ell(143, 116, 6, 8, INK); l.ell(173, 116, 6, 8, INK); l.arc(158, 120, 12, 25, 155, 5, INK); l.rr(104, 194, 212, 208, 6, WHITE); l.rr(122, 218, 194, 230, 6, WHITE)
    elif kind == "tick": l.ell(150, 150, 140, 140, WHITE); l.ell(150, 150, 122, 122, (50, 180, 90)); l.line([(92, 154), (134, 198), (212, 106)], 34, WHITE)
    elif kind == "shoe":                                   # from above, toes up; fr 0 left / 1 right
        m = (lambda x: 300 - x) if fr else (lambda x: x)
        out = [(150 + (68 - 11 * math.sin(a)) * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), 150 + 122 * math.copysign(abs(math.sin(a)) ** .85, math.sin(a))) for a in (j * math.tau / 50 for j in range(50))]; l.poly([(m(x + 14 * _sm((200 - y) / 130)), y) for x, y in out], WHITE); l.poly([(m(150 + (x - 150) * .86 + 14 * _sm((200 - y) / 130)), 150 + (y - 150) * .91) for x, y in out], TEAL)
        l.ell(m(152), 206, 38, 46, (20, 110, 110)); l.ell(m(162), 70, 40, 28, (240, 255, 252)); [l.rr(112, y, 196, y + 17, 8, YEL) for y in (108, 138)]
    elif kind == "vest":
        l.poly([(60, 40), (118, 40), (150, 110), (182, 40), (240, 40), (252, 262), (48, 262)], VEST); l.line([(150, 110), (150, 262)], 6, (225, 160, 30)); [l.ell(x, y, 11, 11, PIPC) for x in (126, 174) for y in (140, 182, 224)]
    elif kind == "bag": sp = bag_img("front", 2, 12).resize((222, 266), Image.LANCZOS); bg = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); bg.alpha_composite(sp, (39, 22)); return bg.resize((size, size), Image.LANCZOS)
    elif kind == "heart":
        d = lambda g, c: l.poly([(150 + g * .0625 * 16 * math.sin(a) ** 3, 142 - g * .0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (j * math.tau / 60 for j in range(60))], c); d(124, (225, 50, 95)); d(110, (255, 105, 140)); l.ell(104, 96, 20, 13, (255, 205, 220))
    return l.im.resize((size, size), Image.LANCZOS)
LIST = ["lunch", "full", "blanket", "book", "shoe", "vest", "bag", "heart"]

PICS = [("sun", (255, 240, 190)), ("boat", (190, 232, 255)), ("flower", (222, 250, 205)), ("fish", (205, 225, 255)), ("star", (225, 210, 255)), ("tree", (255, 228, 215))]
def pic(l, k, x, y):
    nm = PICS[k % 6][0]
    if nm == "sun": [l.line([(x + 62 * math.cos(a), y + 62 * math.sin(a)), (x + 86 * math.cos(a), y + 86 * math.sin(a))], 11, ORANGE) for a in (j * math.tau / 10 for j in range(10))]; l.ell(x, y, 50, 50, (255, 190, 40)); l.ell(x - 16, y - 6, 6, 8, INK); l.ell(x + 16, y - 6, 6, 8, INK); l.arc(x, y + 2, 16, 20, 160, 6, INK)
    elif nm == "boat": l.poly([(x - 80, y + 26), (x + 80, y + 26), (x + 52, y + 70), (x - 52, y + 70)], RED); l.line([(x, y + 26), (x, y - 78)], 9, (140, 95, 60)); l.poly([(x + 9, y - 74), (x + 9, y + 12), (x + 70, y + 12)], WHITE); l.poly([(x - 9, y - 50), (x - 9, y + 12), (x - 54, y + 12)], YEL); l.rr(x - 100, y + 66, x + 100, y + 84, 9, BLUE)
    elif nm == "flower": l.line([(x, y), (x, y + 92)], 11, GREEN); l.ell(x + 26, y + 60, 26, 12, GREEN); [l.ell(x + 40 * math.cos(a), y - 14 + 40 * math.sin(a), 27, 27, PINK) for a in (j * math.tau / 6 for j in range(6))]; l.ell(x, y - 14, 25, 25, YEL)
    elif nm == "fish": l.poly([(x + 44, y), (x + 98, y - 46), (x + 98, y + 46)], (255, 120, 40)); l.ell(x, y, 72, 48, ORANGE); l.ell(x - 34, y - 12, 9, 11, INK); l.arc(x - 40, y + 6, 14, 20, 120, 6, INK); [l.ell(x - 92, y - 40 - 28 * j, 8 - j, 8 - j, WHITE) for j in range(3)]
    elif nm == "star": l.poly(star_pts(x, y, 84), YEL); l.ell(x - 17, y - 2, 6, 9, INK); l.ell(x + 17, y - 2, 6, 9, INK); l.arc(x, y + 6, 15, 20, 160, 6, INK)
    else: l.rr(x - 13, y + 10, x + 13, y + 92, 4, (140, 95, 60)); [l.ell(x + dx, y + dy, 46, 44, (80, 180, 95)) for dx, dy in ((-34, 0), (34, 0), (0, -42))]; [l.ell(x + dx, y + dy, 9, 9, RED) for dx, dy in ((-34, 4), (26, -12), (0, -52))]
@functools.lru_cache(maxsize=80)
def open_book(k, f):                                       # spread k -> k+1 while the page turns, f 0..8
    l = Lay((0, 0, 640, 440)); l.rr(16, 40, 624, 424, 20, (60, 120, 220)); L_, R_ = 2 * k, 2 * k + 1
    if f: R_ += 2
    for s, x0, x1, q in ((0, 30, 320, L_), (1, 320, 610, R_)): l.rr(x0, 28, x1, 408, 12, PICS[q % 6][1]); pic(l, q, (x0 + x1) / 2, 206)
    l.rr(314, 28, 326, 408, 0, (180, 190, 220))
    if 0 < f < 8:
        a = math.pi * f / 8; dx = 288 * math.cos(a); lift = 56 * math.sin(a); l.poly([(320, 30), (320 + dx, 30 - lift), (320 + dx, 408 - lift), (320, 408)], (255, 252, 244)); l.poly([(320, 30), (320 + dx, 30 - lift), (320 + dx, 42 - lift), (320, 42)], (225, 225, 238))
    return l.im.resize((640, 440), Image.LANCZOS)

# ---------------------------------------------------------------- the big red bag (600 x 720; opening round x=300 y=250)
BW, BH = 600, 720
def dome(rx, ry, y0=250, a0=180, a1=360): return [(300 + rx * math.cos(math.radians(a0 + (a1 - a0) * j / 40)), y0 + ry * math.sin(math.radians(a0 + (a1 - a0) * j / 40))) for j in range(41)]
def zpath(u):                                              # zip runs up the left side, over the top, down the right side
    u = max(0, min(1, u))
    if u < .18: return 88, 380 - 130 * u / .18
    if u > .82: return 512, 250 + 130 * (u - .82) / .18
    a = math.radians(180 + 180 * (u - .18) / .64); return 300 + 212 * math.cos(a), 250 + 172 * math.sin(a)
@functools.lru_cache(maxsize=60)
def bag_img(part, win=1, zq=0):
    """part back/open-front ('mouth') or closed 'front'. win 1 see-through pocket, 2 normal pocket. zq 0..12 = zipped so far."""
    l = Lay((0, 0, BW, BH)); D = darker(BAGC, 40); LI = lighter(BAGC, 26)
    if part == "back":
        l.arc(300, 60, 52, 180, 360, 22, D); l.poly([(300 + (x - 300) * 1.05, y - 6) for x, y in dome(232, 214)], D); l.poly(dome(232, 206), LI); l.poly(dome(206, 180), (255, 196, 150)); l.rr(68, 236, 532, 420, 20, D); l.ell(300, 256, 222, 50, (110, 24, 44)); return l.im.resize((BW, BH), Image.LANCZOS)
    for s in (-1, 1): l.rr(300 + s * 262 - 34, 400, 300 + s * 262 + 34, 640, 28, D)
    if part == "front": l.arc(300, 60, 52, 180, 360, 22, D); l.poly(dome(240, 196) + [(540, 330), (60, 330)], D); l.poly(dome(230, 186) + [(530, 330), (70, 330)], BAGC)
    y0 = 262 if part == "mouth" else 250
    l.rr(58, y0, 542, 704, 84, D); l.rr(70, y0 + 6, 530, 690, 76, BAGC); part == "front" and l.rr(70, 240, 530, 400, 0, BAGC)
    if part == "front": pass
    else: l.poly([(70, 258)] + [(300 + 230 * math.cos(a), 258 + 52 * math.sin(a)) for a in (math.pi - j * math.pi / 30 for j in range(31))] + [(530, 340), (70, 340)], BAGC); l.line([(300 + 226 * math.cos(a), 258 + 50 * math.sin(a)) for a in (math.pi - j * math.pi / 30 for j in range(31))], 12, YEL)
    l.rr(108, 372, 492, 668, 50, D)
    if win == 1: l.rr(118, 382, 482, 658, 42, (255, 246, 232)); l.poly([(140, 420), (176, 390), (150, 640), (128, 620)], (255, 253, 247))
    else: l.rr(118, 382, 482, 658, 42, LI); l.rr(118, 382, 482, 442, 30, BAGC); l.rr(118, 436, 482, 446, 0, D); l.poly(star_pts(300, 552, 74), YEL); l.ell(284, 548, 7, 10, INK); l.ell(316, 548, 7, 10, INK); l.arc(300, 556, 15, 20, 160, 6, INK)
    if part == "front":
        l.line([zpath(j / 60) for j in range(61)], 26, (110, 24, 44)); n = int(60 * zq / 12)
        if n: l.line([zpath(j / 60) for j in range(n + 1)], 18, YEL); [l.ell(*zpath(j / 60), 4, 4, (200, 140, 20)) for j in range(0, n + 1, 2)]
    return l.im.resize((BW, BH), Image.LANCZOS)
SLOT = [(218, 450), (382, 450), (218, 590), (382, 590)]
def draw_bag(img, x, base, s, have=(), mode="open", zq=0, win=1, fly=None, rot=0, pop=()):
    """bottom centre x/base. have = names seen through the pocket. fly = (sprite, sx, sy) passes between the back and the front."""
    shadow(img, x, base, 560 * s); w, h = int(BW * s), int(BH * s); X, Y = x - w / 2, base - h + 14 * s
    def lay(sp): sp = sp.resize((w, h), Image.LANCZOS); comp(img, sp.rotate(rot, Image.BICUBIC) if rot else sp, X, Y)
    if mode == "open": lay(bag_img("back"))
    if fly: put(img, *fly)
    if mode == "open": lay(bag_img("mouth", win))
    else: lay(bag_img("front", win, zq))
    if win == 1:
        for j, nm in enumerate(have): z = pop[j] if j < len(pop) else 1; z > .05 and put(img, item(nm, 0, max(4, int(150 * s * z))), X + SLOT[j][0] * s, Y + SLOT[j][1] * s)
def mouth(x, base, s): return x, base - (BH - 14 - 250) * s

# ---------------------------------------------------------------- Pip dressed for school (drawn over / behind the unchanged sprite)
PX, PY, PB = 90, 20, 14
@functools.lru_cache(maxsize=90)
def dpip_sprite(flip, mouth_, blink, joy, pose, expr, shoes, vest, bag):
    bw, bh = 380 + 2 * PX, 440 + PY + PB; base = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); box = (0, 0, bw, bh); X = PX + 190; Y = PY
    if bag: l = Lay(box); l.rr(X - 156, Y + 176, X + 156, Y + 384, 44, darker(BAGC, 40)); l.rr(X - 148, Y + 180, X + 148, Y + 376, 40, BAGC); l.flush(base)
    base.alpha_composite(pip_sprite(flip, mouth_, blink, joy, 1.0, pose, expr), (PX, PY)); l = Lay(box)
    if vest is not None:
        def bx(y): return 123 * math.sqrt(max(0, 1 - ((y - 227.5) / 190) ** 2))
        for g, c in ((3, (225, 165, 30)), (0, VEST)):
            ys = [228 + 9 * j for j in range(17)]; l.poly([(X - bx(y) - g, Y + y) for y in ys] + [(X + bx(y) + g, Y + y + (g if y == ys[-1] else 0)) for y in ys[::-1]] + [(X + 44, Y + 226), (X, Y + 272), (X - 44, Y + 226)], c)
        l.line([(X, Y + 272), (X, Y + 370)], 4, (225, 165, 30))
        for r in range(vest): [l.ell(X + dx, Y + 288 + 31 * r, 11, 11, WHITE) or l.ell(X + dx, Y + 288 + 31 * r, 8.5, 8.5, PIPC) for dx in (-19, 19)]
    if bag:
        for s in (-1, 1): l.line([(X + s * 74, Y + 216), (X + s * 66, Y + 262), (X + s * 70, Y + 318), (X + s * 94, Y + 350)], 25, darker(BAGC, 40)); l.line([(X + s * 74, Y + 216), (X + s * 66, Y + 262), (X + s * 70, Y + 318), (X + s * 94, Y + 350)], 17, BAGC); l.rr(X + s * 68 - 14, Y + 290, X + s * 68 + 14, Y + 304, 4, YEL)
    if shoes:
        for s in (-1, 1): x = X + s * 55; l.ell(x, Y + 416, 50, 27, (20, 130, 125)); l.ell(x, Y + 412, 47, 25, TEAL); l.rr(x - 50, Y + 424, x + 50, Y + 443, 9, WHITE); l.ell(x, Y + 398, 24, 8, YEL)
    l.flush(base); return base
def dpip(img, t, cx, ground, scale=.84, flip=None, lift=0, lean=0, joy=False, mouth=None, pose=None, expr=None, shoes=True, vest=3, bag=True, bob_amp=12, sway=5, no_shadow=False):
    beat, ph = beat_info(t); bob = -abs(math.sin(math.pi * ph)) * bob_amp; tilt = math.sin(math.pi * beat) * sway + lean; lo = last_onset(t)
    sing = mouth if mouth is not None else lo is not None and t - lo < .16
    if flip is None: flip = 35 if (math.floor(beat) % 2 == 0 and ph < .5) else 5
    if not no_shadow: shadow(img, cx, ground, 260 * scale, 1 + (bob - lift) / 300)
    paste_rot(img, dpip_sprite(int(round(flip / 5) * 5), bool(sing), (t % 3.7) < .12 and expr is None, joy and expr is None, pose, expr, shoes, vest, bag), cx, ground + 8 + bob - lift + PB * scale, tilt, scale); return bob - lift, tilt
@functools.lru_cache(maxsize=8)
def sbag(c, z):
    l = Lay((0, 0, 300, 300)); l.arc(150, 62, 32, 180, 360, 14, darker(c)); l.rr(30, 60, 270, 280, 60, darker(c)); l.rr(38, 66, 262, 270, 54, c); return l.im.resize((z, z), Image.LANCZOS)
def straps(img, x0, x1, y0, y1, c, w): d = ImageDraw.Draw(img); [d.line([(x, y0), (x, y1)], fill=darker(c, 20), width=w) for x in (x0, x1)]
def bun(img, t, x, s=.92, arms="down", hop=0, ground=1232, bag=True):
    if bag: put(img, sbag((90, 165, 255), int(235 * s)), x, ground - 105 * s - hop)
    draw_bunny(img, t, x, ground, s, arms, hop, no_shadow=bag); bag and straps(img, int(x - 48 * s), int(x + 48 * s), int(ground - 146 * s - hop), int(ground - 58 * s - hop), (90, 165, 255), int(15 * s))
def chk(img, t, x, s=1.2, wing=False, hop=0, ground=1234, bag=True, **kw):
    if bag: put(img, sbag((130, 210, 110), int(205 * s)), x, ground - 98 * s - hop)
    draw_chick(img, t, x, ground, s, wing, hop, no_shadow=bag, **kw)
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60

# ---------------------------------------------------------------- places
def window(l, x0, y0, x1, y1, fr=(255, 255, 255)):
    l.rr(x0 - 16, y0 - 16, x1 + 16, y1 + 16, 18, fr); l.rr(x0, y0, x1, y1, 8, (170, 224, 250)); [l.poly([(x0 + (x1 - x0) * u / 24, y1) for u in (0, 24)][::-1] + [(x0 + (x1 - x0) * u / 24, y1 - h_ - 26 * math.sin(u / 24 * 5 + p_)) for u in range(25)], c_) for h_, p_, c_ in ((74, 1.2, (160, 218, 140)), (44, 3.4, (140, 206, 130)))]; l.rr((x0 + x1) / 2 - 6, y0, (x0 + x1) / 2 + 6, y1, 0, fr); l.rr(x0 - 28, y1 + 10, x1 + 28, y1 + 32, 8, (240, 232, 220))
def building(l, x, base, w, h, c, roof, seed=0):
    l.rr(x, base - h, x + w, base, 0, c); l.poly([(x - 18, base - h + 4), (x + w + 18, base - h + 4), (x + w / 2, base - h - 110)], roof); m = x + w / 2
    for wx in (x + w * .27, x + w * .73): l.rr(wx - 34, base - h + 50, wx + 34, base - h + 138, 14, WHITE); l.rr(wx - 26, base - h + 58, wx + 26, base - h + 130, 9, (150, 215, 245))
    l.rr(m - 40, base - 134, m + 40, base, 32, darker(roof, 24)); l.ell(m + 22, base - 62, 6, 6, YEL)
@functools.lru_cache(None)
def backdrop(k):
    if k == 0:                                             # sunny kitchen
        g = vgrad((255, 236, 196), (255, 246, 222)).convert("RGBA"); l = Lay()
        for x in range(0, W, 108): l.rr(x, 380, x + 54, 1090, 0, (255, 230, 182))
        window(l, 70, 500, 380, 760); l.rr(430, 560, 1050, 584, 6, (190, 130, 86))
        for x, c, h_ in ((480, RED, 90), (580, PIPC, 116), (680, LEAF, 80)): l.rr(x - 38, 560 - h_, x + 38, 560, 14, lighter(c, 40)); l.rr(x - 42, 560 - h_ - 18, x + 42, 560 - h_ + 6, 8, c); l.ell(x, 560 - h_ / 2, 18, 18, WHITE)
        l.rr(0, 846, W, 1100, 0, (112, 196, 186)); [l.rr(x + 14, 890, x + 256, 1080, 16, (140, 214, 202)) or l.rr(x + 100, 914, x + 170, 928, 7, WHITE) for x in range(0, W, 270)]; l.rr(-10, 826, W + 10, 860, 10, (250, 250, 252))
        
        l.rr(0, 1096, W, H, 0, (236, 190, 146))
        for r in range(9): [l.rr(x + (90 if r % 2 else 0) + 3, 1102 + 94 * r, x + 177 + (90 if r % 2 else 0), 1190 + 94 * r, 8, (246, 208, 166) if (x // 180 + r) % 2 else (240, 198, 154)) for x in range(-180, W, 180)]
        l.flush(g); return g
    if k == 1:                                             # Pip's bedroom, daytime
        g = vgrad((206, 226, 255), (232, 240, 255)).convert("RGBA"); l = Lay()
        for r in range(8):
            for c in range(8): l.ell(70 + 150 * c + 75 * (r % 2), 440 + 92 * r, 15, 15, (186, 210, 250))
        l.rr(0, 1080, W, 1112, 0, WHITE); l.rr(0, 1110, W, H, 0, (206, 158, 118)); [l.line([(0, y), (W, y)], 5, (186, 138, 100)) for y in range(1180, H, 86)]
        l.rr(-30, 800, 430, 1110, 26, (150, 100, 70)); l.rr(-30, 910, 470, 1120, 26, (250, 250, 255)); l.rr(-30, 960, 470, 1150, 30, (255, 150, 170)); [l.poly(star_pts(x, y, 17), WHITE) for x, y in ((60, 1010), (170, 1080), (290, 1010), (400, 1080))]; l.rr(10, 850, 210, 950, 40, WHITE)
        l.rr(620, 690, 1060, 716, 6, (170, 116, 80)); [l.rr(650 + 46 * j, 690 - h_, 690 + 46 * j, 690, 5, c) for j, (h_, c) in enumerate(((130, RED), (150, YEL), (112, LEAF), (140, PIPC)))]; l.ell(950, 640, 50, 50, ORANGE); l.arc(950, 640, 50, 20, 160, 7, WHITE); l.arc(950, 640, 50, 200, 340, 7, WHITE)
        l.ell(620, 1560, 560, 190, (120, 190, 240)); l.ell(620, 1560, 460, 150, (160, 214, 250)); l.flush(g); return g
    if k == 2:                                             # hall by the front door
        g = vgrad((190, 236, 214), (222, 246, 232)).convert("RGBA"); l = Lay(); l.rr(0, 860, W, 1100, 0, (250, 252, 250)); [l.rr(x, 890, x + 150, 1070, 10, (232, 242, 238)) for x in range(-40, W, 190)]; l.rr(0, 846, W, 868, 4, (220, 236, 230))
        l.rr(670, 430, 1010, 1106, 24, WHITE); l.rr(696, 458, 984, 1106, 14, (255, 150, 70)); l.rr(736, 510, 944, 740, 104, (180, 230, 252)); l.rr(834, 510, 846, 740, 0, (255, 150, 70)); l.rr(736, 800, 944, 1040, 16, (240, 128, 50)); l.ell(730, 770, 15, 15, YEL)
        l.rr(110, 500, 400, 780, 16, (150, 100, 70)); l.rr(128, 518, 382, 762, 8, (255, 250, 236)); l.ell(255, 660, 56, 68, NAVY); l.ell(255, 676, 38, 48, WHITE); l.ell(238, 630, 14, 18, WHITE); l.ell(272, 630, 14, 18, WHITE); l.ell(240, 632, 6, 8, INK); l.ell(270, 632, 6, 8, INK); l.poly([(244, 650), (266, 650), (255, 664)], ORANGE)
        l.rr(0, 1100, W, H, 0, (222, 176, 132)); [l.line([(x, 1100), (540 + (x - 540) * 2.1, H)], 5, (202, 154, 110)) for x in range(-20, 1120, 95)]; l.ell(540, 1246, 470, 70, (90, 160, 210)); l.ell(540, 1246, 430, 58, (130, 194, 236)); l.flush(g); return g
    if k in (4, 6):                                             # school with its gate
        g = (vgrad((120, 206, 250), (224, 245, 255)) if k == 4 else vgrad((255, 150, 110), (255, 232, 170))).convert("RGBA"); d = ImageDraw.Draw(g); [cloud(d, x, y, s) for x, y, s in ((170, 520, .9), (930, 470, 1.0))]; l = Lay()
        l.rr(150, 700, 930, 1130, 0, (255, 206, 130)); l.poly([(110, 706), (970, 706), (840, 590), (240, 590)], (216, 84, 78)); l.rr(410, 560, 670, 1130, 0, (255, 220, 156)); l.poly([(380, 566), (700, 566), (540, 440)], (216, 84, 78)); l.ell(540, 640, 48, 48, WHITE); l.poly(star_pts(540, 641, 36), YEL)
        for x in (220, 320, 760, 860): l.rr(x - 38, 760, x + 38, 880, 16, WHITE); l.rr(x - 29, 769, x + 29, 871, 10, (150, 215, 245)); l.rr(x - 38, 940, x + 38, 1050, 16, WHITE); l.rr(x - 29, 949, x + 29, 1041, 10, (150, 215, 245))
        l.rr(452, 850, 628, 1130, 88, WHITE); l.rr(466, 864, 614, 1130, 74, (60, 140, 200)); l.rr(536, 864, 544, 1130, 0, WHITE); l.ell(520, 1010, 7, 7, YEL); l.ell(560, 1010, 7, 7, YEL)
        l.rr(424, 716, 656, 806, 16, (60, 110, 190)); l.rr(0, 1120, W, H, 0, (140, 208, 112)); l.poly([(440, 1120), (640, 1120), (1010, H), (70, H)], (246, 222, 180))
        for x0, x1 in ((-20, 300), (780, 1100)):
            for j, x in enumerate(range(x0, x1, 46)): l.rr(x, 1030, x + 32, 1176, 8, CONF_COLS[j % 6]); l.poly([(x, 1034), (x + 32, 1034), (x + 16, 1006)], CONF_COLS[j % 6])
            [l.rr(x0, y, x1, y + 13, 0, WHITE) for y in (1070, 1130)]
        l.flush(g); d = ImageDraw.Draw(g); d.text((540, 762), "SCHOOL", font=font(54, True), fill=WHITE, anchor="mm"); flowers(d, 26, 1520, 1880, 5); return g
    # classroom
    g = vgrad((255, 240, 214), (255, 248, 232)).convert("RGBA"); l = Lay(); l.rr(210, 520, 870, 860, 20, (190, 130, 86)); l.rr(230, 540, 850, 840, 10, (52, 128, 104)); [l.rr(x - 50, 868, x + 10, 880, 5, c) for x, c in ((420, WHITE), (520, YEL), (620, PINK))]
    for x, c in ((100, PIPC), (980, PINK)): l.rr(x - 80, 560, x + 80, 770, 12, WHITE); l.rr(x - 66, 574, x + 66, 756, 6, lighter(c, 70)); l.poly(star_pts(x, 664, 48), c)
    l.rr(0, 1090, W, 1120, 0, WHITE); l.rr(0, 1118, W, H, 0, (150, 206, 226)); l.ell(540, 1540, 620, 250, (255, 214, 120)); l.ell(540, 1540, 500, 196, (255, 232, 170)); l.ell(540, 1540, 380, 144, (255, 150, 130)); l.flush(g); d = ImageDraw.Draw(g)
    for j, ch in enumerate("ABC"): outlined(d, (360 + 180 * j, 690), ch, font(150, True), (YEL, WHITE, PINK)[j], stroke=(30, 90, 74), sw=6, anchor="mm")
    return g
SW_ = 2360
@functools.lru_cache(None)
def street():
    im = Image.new("RGBA", (SW_, H), (0, 0, 0, 0)); im.paste(vgrad((130, 212, 250), (236, 248, 240), SW_, H)); d = ImageDraw.Draw(im); [cloud(d, x, 500 + 60 * (j % 2), 1.0) for j, x in enumerate(range(120, SW_, 430))]; l = Lay((0, 0, SW_, H))
    for j, (x, w, h, c, r) in enumerate(((40, 290, 400, (255, 200, 170), (210, 90, 90)), (470, 260, 330, (180, 226, 240), (80, 120, 200)), (900, 310, 420, (255, 230, 150), (70, 160, 130)), (1370, 270, 350, (232, 196, 244), (150, 90, 190)), (1810, 300, 410, (196, 236, 180), (225, 130, 60)))): building(l, x, 1120, w, h, c, r)
    for x in (398, 806, 1290, 1720, 2200): l.rr(x - 13, 920, x + 13, 1120, 5, (140, 95, 60)); [l.ell(x + dx, 880 + dy, 66, 62, (84, 180, 100)) for dx, dy in ((-38, 0), (38, 0), (0, -58))]
    l.rr(0, 1110, SW_, 1160, 0, (130, 204, 110)); l.rr(0, 1150, SW_, 1700, 0, (240, 218, 186)); [l.line([(x, 1150), (x - 60, 1700)], 6, (214, 188, 152)) for x in range(0, SW_ + 100, 180)]; l.rr(0, 1700, SW_, 1730, 0, (200, 200, 210)); l.rr(0, 1730, SW_, H, 0, (120, 126, 146)); [l.rr(x, 1815, x + 110, 1832, 6, WHITE) for x in range(30, SW_, 220)]; l.flush(im); return im
@functools.lru_cache(None)
def floor_top():                                           # looking down at the shoe mat
    g = vgrad((226, 182, 138), (214, 166, 122)).convert("RGBA"); l = Lay(); [l.line([(x, 0), (x, H)], 6, (200, 150, 106)) for x in range(80, W, 160)]
    l.rr(110, 470, 970, 1200, 60, (60, 120, 190)); l.rr(136, 496, 944, 1174, 46, (120, 184, 236)); l.rr(156, 516, 924, 1154, 36, (150, 206, 246))
    for s in (0, 1):
        x = (340, 740)[s]; sp = item("shoe", s, 560); a = np.array(sp); a[..., :3] = (96, 160, 216); a[..., 3] = (a[..., 3] * .8).astype(np.uint8); l_ = Image.fromarray(a); l.flush(g) if s == 0 else None; put(g, l_, x, 800)
    return g

# ---------------------------------------------------------------- packing list on top + headline
def strip(img, t):
    tk = ticks(); l = Lay((0, 236, W, 400)); l.rr(26, 252, 1054, 388, 26, (214, 200, 170)); l.rr(26, 246, 1054, 380, 26, (255, 253, 244)); l.rr(26, 246, 1054, 268, 14, BAGC); [l.ell(90 + 128 * j, 257, 7, 7, WHITE) for j in range(8)]; nx = next((j for j in range(8) if t < tk[j]), 8)
    if nx < 8: l.rr(30 + 128 * nx, 276, 154 + 128 * nx, 374, 20, (255, 226, 130))
    l.flush(img)
    for j, nm in enumerate(LIST):
        x = 92 + 128 * j; z = 88 + int(20 * pulse(t, [tk[j]], .35)); put(img, item(nm, 0, z), x, 325)
        if t >= tk[j]: put(img, item("tick", 0, max(4, int(50 * eb(t, tk[j])))), x + 36, 350)
def headline(img, s, sub, col, q=1):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(132 * (.6 + .4 * max(0, q))), 960); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 192), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
def big_word(d, xy, s, size, col): f = fit_font(d, s, max(12, size), 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
def arc_to(img_spr_fn, p, a, b, z0, z1, h=170):            # flying sprite on an arc, p 0..1
    e = _sm(p); x, y = lerp(a, b, e); return img_spr_fn(int(z0 + (z1 - z0) * e)), x, y - h * math.sin(math.pi * e)

# ---------------------------------------------------------------- verse 1 kitchen, verse 2 bedroom
GX, GS = 770, .86
def kitchen(t):
    r = role_at(t, K); w = lambda ro, i: wi(K, ro, i); img = backdrop(0).copy(); m = mouth(GX, 1236, GS)
    if r == 0:
        o = w(0, 1); z = GS * (1 + .10 * pulse(t, [w(0, 3)], .4)) * eb(t, lt(K, 0) - .3, .35); hop = hop_arc(t, [w(0, 5)], .35, 40)
        op = t >= o; draw_bag(img, GX, 1236 - hop, max(.1, z), mode="open" if op else "closed", win=2, rot=0 if op else 3 * math.sin(t * 30) * (t > w(0, 0)))
        if op: twinkles(img, t, o, (GX - 200, 480, GX + 200, 740), 10, 1.3, 4); burst2(img, t, o, "OPEN!", GX - 40, 520, YEL, .7, 110, DEEP)
        pip_std(img, t, 290, 1232, .9, flip=110 if op else None, joy=t > w(0, 5), lift=hop); headline(img, "PACK MY BAG!", "A big red bag for school", YEL, eb(t, lt(K, 0)))
    elif r == 1:                                           # the name tag swings right up to us
        img = img.resize((W // 8, H // 8)).resize((W, H), Image.BICUBIC); q = eb(t, lt(K, 1), .4); a = 7 * math.sin((t - w(1, 0)) * 4) * math.exp(-(t - w(1, 0)) * .7); l = Lay((0, 0, 860, 640)); l.line([(430, 0), (430, 130)], 16, BAGC); l.poly([(430, 60), (570, 170), (820, 170), (820, 600), (40, 600), (40, 170), (290, 170)], (222, 160, 30)); l.poly([(430, 84), (562, 188), (800, 188), (800, 582), (60, 582), (60, 188), (298, 188)], YEL); l.ell(430, 140, 24, 24, (222, 160, 30)); l.ell(430, 140, 14, 14, BAGC); l.rr(96, 250, 764, 540, 28, WHITE); l.rr(130, 500, 730, 508, 4, (190, 200, 225))
        sp = l.im.resize((860, 640), Image.LANCZOS); d = ImageDraw.Draw(sp)
        for j, c in enumerate("PIP"):
            tt = w(1, 4 + j) - .1; t > tt and outlined(d, (250 + 180 * j, 395), c, font(max(8, int(225 * eb(t, tt, .25))), True), (RED, PIPC, GREEN)[j], stroke=DEEP, sw=9, anchor="mm")
        put(img, sp, 540, 690 - 700 * (1 - q), a); pip_std(img, t, 200, 1240, .62, flip=100, joy=t > w(1, 6)); chk(img, t, 880, 1.1, wing=True, bag=False); headline(img, "MY NAME!", "P - I - P spells Pip!", AQUA, eb(t, lt(K, 1))); twinkles(img, t, w(1, 6), (140, 460, 940, 960), 14, 1.2, 8)
    else:
        n = 0 if r == 2 and t < w(2, 2) + .1 else 1 if r == 2 and t < w(2, 4) + .1 else 2 if t < w(3, 2) + .16 else 3 if t < w(3, 3) + .16 else 4 if t < w(3, 4) + .16 else 5; bx, by = 375, 735; jt = le(K, 3); q = (t - jt) / .42; done = q > 1
        flyer = arc_to(lambda z: item("lunch", 0, z), q, (bx, by), (m[0], m[1] + 60), 330, 200, 210) if 0 < q < 1 else None; inb = q > .5
        draw_bag(img, GX, 1236, GS * (1 + .06 * pulse(t, [jt + .4], .3)), have=("lunch",) if done else (), fly=flyer if inb else None, pop=(eb(t, jt + .42),))
        pip_std(img, t, 250, 1236, .74, flip=110 if r == 3 else 60, joy=t > w(3, 4), lift=hop_arc(t, [w(3, 2), w(3, 3), w(3, 4)], .3, 26))
        if q <= 0:
            z = max(6, int(430 * eb(t, lt(K, 2), .4) * (1 + .05 * pulse(t, [w(2, 2) + .1, w(2, 4) + .1] + [w(3, 2 + j) + .14 for j in range(3)], .25)))); put(img, item("open", n, z), bx, by, 3 * math.sin(t * 3))
            for j in range(3):
                a = w(3, 2 + j) - .16; p = (t - a) / .3; d = ImageDraw.Draw(img)
                if r == 3 and p < 0: put(img, item("carrot", 0, 150), 110 + 118 * j, 474 + 8 * math.sin(t * 8 + j), 8 * math.sin(t * 5 + j))
                elif 0 <= p < 1: sp, x, y = arc_to(lambda z_: item("carrot", 0, z_), p, (110 + 118 * j, 474), (bx - 138 + 49 * j, by), 150, 112, 40); put(img, sp, x, y)
                if t > a + .3 and r == 3 and t < a + .9: big_word(d, (bx + 150, by - 232), str(j + 1), int(150 * eb(t, a + .3, .2)), (YEL, AQUA, PINK)[j])
        elif not inb: put(img, *flyer)
        if r == 2: headline(img, "MY LUNCH!", "An apple and a sandwich", AQUA, eb(t, lt(K, 2)))
        else: headline(img, "CRUNCHY CARROTS!", "Let's count: 1, 2, 3!", ORANGE, eb(t, lt(K, 3)))
    strip(img, t); return img

def bedroom(t):
    r = role_at(t, B_); w = lambda ro, i: wi(B_, ro, i); img = backdrop(1).copy(); m = mouth(GX, 1236, GS); names = ["lunch", "full", "blanket", "book"]
    if r < 3:
        jt = [lt(B_, 1) - .05, lt(B_, 2) - .05, lt(B_, 3) - .05]; big = ((370, 700), (360, 700), (350, 700)); flyer = None; k = None
        for j in range(3):
            q = (t - jt[j] + .38) / .42
            if 0 < q < 1: k = j; flyer = arc_to(lambda z, j=j: item(names[j + 1], 0, z), q, big[j], (m[0], m[1] + 60), 360, 190, 200); fq = q
        have = names[:1 + sum(t >= x + .04 for x in jt)]; draw_bag(img, GX, 1236, GS * (1 + .06 * pulse(t, [x + .02 for x in jt], .3)), have=have, fly=flyer if flyer and fq > .5 else None, pop=[1] + [eb(t, x + .04) for x in jt])
        if r == 0:
            pip_std(img, t, 230, 1236, .76, flip=70, joy=t > w(0, 4), lift=hop_arc(t, [w(0, 2), w(0, 3), w(0, 4)], .3, 24))
            if k is None:
                fr = sum(int(4 * rng01(t, w(0, 2 + j) - .05, w(0, 2 + j) + .3)) for j in range(3)); q = eb(t, lt(B_, 0), .4); x, y = big[0]; pour = any(w(0, 2 + j) - .1 < t < w(0, 2 + j) + .26 for j in range(3))
                if pour or fr < 12:                        # a jug pours
                    l = Lay((0, 400, 760, 1000)); a = 1 if pour else 0; jx = 560
                    if pour: l.line(bez((478, 500), (430, 480), (372, 500), (370, 560), 14) + [(370, y + 190 - 225 * fr / 12)], 22, (90, 185, 250))
                    l.flush(img); lj = Lay((0, 0, 260, 240)); lj.arc(196, 120, 52, -80, 80, 20, (120, 130, 200)); lj.rr(50, 40, 200, 210, 26, (150, 165, 235)); lj.rr(62, 90, 188, 200, 20, (90, 185, 250)); lj.poly([(50, 44), (14, 34), (50, 84)], (150, 165, 235)); put(img, lj.im.resize((260, 240), Image.LANCZOS), jx, 480, 38 if pour else 8)
                put(img, item("bottle", fr, int(470 * max(.05, q))), x, y + 20)
                if fr >= 12: put(img, item("lid", 0, 470), x, y + 20 - 120 * (1 - rng01(t, w(0, 4) + .3, w(0, 4) + .46)))
                for j in range(3): sound_bubble(img, t, w(0, 2 + j), "GLUG!", 130 + 40 * j, 480 + 50 * (j % 2), (PIPC, AQUA, PINK)[j], .42, 64)
            headline(img, "WATER BOTTLE!", "Fill it to the top", AQUA, eb(t, lt(B_, 0)))
        elif r == 1:
            snug = t < w(1, 4) + .5; cx, cy = 340, 1130
            if k is None and t > jt[0] + .1:
                if snug:
                    chk(img, t, cx, 1.9, ground=cy, bag=False, eyes_closed=t > w(1, 2)); q = eb(t, lt(B_, 1) + .1, .4); l = Lay((60, 560, 660, 1240)); X, Y = cx, cy + 10
                    top = Y - 158 * q; l.rr(X - 192, Y - 60, X + 192, Y + 40, 46, (175, 150, 255)); l.poly([(X - 190, Y - 10)] + [(X - 176 + 352 * j / 20, top - 26 * math.sin(math.pi * j / 20) + 7 * math.sin(j * 1.9)) for j in range(21)] + [(X + 190, Y - 10)], (175, 150, 255)); l.line([(X - 176 + 352 * j / 20, top - 26 * math.sin(math.pi * j / 20) + 7 * math.sin(j * 1.9)) for j in range(21)], 20, (205, 188, 255)); [l.poly(star_pts(X + dx, Y - 20 - dy * q, 17), YEL if i % 2 else WHITE) for i, (dx, dy) in enumerate(((-120, 24), (-40, 66), (46, 20), (122, 62), (-100, 92), (60, 96)))]; l.flush(img)
                    d = ImageDraw.Draw(img); t > w(1, 2) and [outlined(d, (480 + 46 * j, 700 - 54 * j + 8 * math.sin(t * 4 + j)), "z", font(54 + 14 * j, True), WHITE, stroke=DEEP, sw=6, anchor="mm") for j in range(3) if t > w(1, 2) + .15 * j]
                else: put(img, item("blanket", 0, int(360 * eb(t, w(1, 4) + .5, .25))), 360, 700); chk(img, t, 200, 1.2, wing=True, bag=False)
                if snug: hearts_up(img, t, w(1, 5), cx, 800, 1.0, 5, 3)
            else: chk(img, t, 200, 1.2, wing=True, bag=False)
            headline(img, "SNUGGLY BLANKET!", "Soft and warm for nap time", LAV, eb(t, lt(B_, 1)))
        else:
            pip_std(img, t, 200, 1236, .74, flip=100, joy=t > w(2, 4))
            if k is None and t > jt[1] + .1:
                a, b2 = w(2, 3) - .05, w(2, 3) + .32; kk = 0 if t < b2 else 1; f = int(8 * _sm((t - a) / .36)) if t < b2 else int(8 * _sm((t - b2) / .36)); q = eb(t, lt(B_, 2) + .1, .4); glows(img, [(370, 690, 420, (255, 246, 170), 150)]); sp = open_book(kk, min(8, max(0, f))); put(img, sp.resize((max(4, int(620 * q)), max(4, int(426 * q))), Image.LANCZOS), 360, 690, 2 * math.sin(t * 3)); twinkles(img, t, w(2, 4), (80, 460, 660, 900), 12, .9, 6)
            headline(img, "STORY BOOK!", "Lots of bright pages", YEL, eb(t, lt(B_, 2)))
        if flyer and fq <= .5: put(img, *flyer)
    else:
        u = sum(rng01(t, w(3, j), w(3, j) + .3) for j in range(3)) / 3; tight = t > w(3, 6); x = 540; s = 1.12 * (1 - .05 * pulse(t, [w(3, 4), w(3, 6)], .3)); draw_bag(img, x, 1240, s, names, "closed", int(12 * u + .01), 2 if tight else 1); X, Y = x - 300 * s, 1240 - 706 * s; px, py = zpath(u); l = Lay(); px, py = X + px * s, Y + py * s; l.line([(px, py), (px + 6, py + 62)], 20, (200, 140, 20)); l.ell(px, py, 25, 25, (255, 235, 150)); l.ell(px + 6, py + 72, 25, 25, (200, 140, 20)); l.ell(px + 6, py + 72, 13, 13, (255, 235, 150)); l.flush(img)
        hop = hop_arc(t, [w(3, 0), w(3, 1), w(3, 2), w(3, 6)], .3, 40); pip_std(img, t, 145, 1236, .66, flip=110 if tight else 80, lift=hop, joy=tight); chk(img, t, 965, 1.0, wing=tight, hop=hop, bag=False)
        for j in range(3): sound_bubble(img, t, w(3, j), "ZIP!", (150, 540, 930)[j], (560, 470, 560)[j], (YEL, AQUA, PINK)[j], .5, 84)
        tight and twinkles(img, t, w(3, 6), (260, 480, 820, 1150), 16, 1.2, 9); headline(img, "ZIP, ZIP, ZIP!", "All shut, nice and tight!" if tight else "Everything is inside", YEL, eb(t, lt(B_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- verse 3 get dressed + walk
def hall(t):
    r = role_at(t, H_); w = lambda ro, i: wi(H_, ro, i)
    if r == 0 and t < w(0, 4) - .12:
        img = floor_top().copy(); d = ImageDraw.Draw(img)
        for s in (0, 1):
            a = w(0, 2 * s) - .05; q = min(1, max(0, (t - a) / .28)); x = (340, 740)[s]
            if q > 0: put(img, item("shoe", s, int(560 * (1.45 - .45 * _sm(q)) * (1 - .05 * pulse(t, [a + .28], .2)))), x, 800 - 500 * (1 - _sm(q)), (12 if s else -12) * (1 - q)); big_word(d, (x, 1130), ("LEFT", "RIGHT")[s], int(110 * eb(t, a, .3)), (YEL, PINK)[s])
        headline(img, "MY SHOES!", "Left foot, right foot", AQUA, eb(t, lt(H_, 0)))
    elif r == 0:
        img = backdrop(2).copy(); wig = t - w(0, 4); dpip(img, t, 540, 1236, 1.62, flip=60, vest=None, bag=False, joy=t > w(0, 5), sway=0, lean=7 * math.sin(wig * 17), lift=14 * abs(math.sin(wig * 17)), bob_amp=0); d = ImageDraw.Draw(img)
        for s in (-1, 1): [d.arc([540 + s * 190 - r_, 1130 - r_, 540 + s * 190 + r_, 1130 + r_], 300 if s > 0 else 180, 360 + 60 * (s > 0) if s > 0 else 240, fill=WHITE, width=10) for r_ in (50, 80)]
        burst2(img, t, w(0, 4), "WIGGLE!", 540, 520, YEL, .9, 130, DEEP); headline(img, "WIGGLE TOES!", "Shoes are on!", AQUA, eb(t, w(0, 4)))
    elif r == 1:
        img = backdrop(2).copy(); n = sum(t >= w(1, i) for i in (3, 4, 5)); z = eb(t, lt(H_, 1), .35); s = 1.6; ret, tl = dpip(img, t, 540, 1236, s, flip=55 if t < w(1, 5) + .25 else 100, vest=n, bag=False, joy=t > w(1, 5) + .2, sway=0, bob_amp=0, lift=hop_arc(t, [w(1, 5) + .2], .4, 50)); d = ImageDraw.Draw(img)
        for j in range(3):
            tt = w(1, 3 + j)
            if t >= tt: y = 1236 + 8 + ret - (440 - 288 - 31 * j) * s; [ring_hl(img, t, tt, tt + .3, 540 + dx * s, y, 34) for dx in (-19, 19)]
        [badge(img, t, w(1, 3 + j), 870, 640 + 120 * j, 2 * (j + 1), (PINK, PIPC, GREEN)[j]) for j in range(3)]; t < w(1, 3) and burst2(img, t, w(1, 0), "BUTTONS!", 540, 520, YEL, .9, 110, DEEP); headline(img, "MY BUTTONS!", "2... 4... 6 buttons!" if n else "Rows of blue buttons", YEL, eb(t, lt(H_, 1)))
    elif r == 2:
        img = backdrop(2).copy(); on = w(2, 6); q = (t - w(2, 0)) / (on - w(2, 0)); d = ImageDraw.Draw(img)
        if t < on:
            e = _sm(q); x, y = lerp((900, 1236), (540, 1180), e); y -= 300 * math.sin(math.pi * e); s = .62 - .06 * e
            if e < .5: pip_std; dpip(img, t, 540, 1236, 1.35, flip=80, bag=False); draw_bag(img, x, y, s, mode="closed", zq=12, win=2, rot=0)
            else: draw_bag(img, x, y, s, mode="closed", zq=12, win=2); dpip(img, t, 540, 1236, 1.35, flip=30, bag=False)
        else: glows(img, [(540, 860, 520, (255, 244, 170), 170)]); dpip(img, t, 540, 1236, 1.35, flip=wave_flip(t), joy=True, lift=hop_arc(t, [on], .4, 70)); twinkles(img, t, on, (200, 480, 880, 1150), 16, 1.2, 3); burst2(img, t, on, "READY!", 540, 520, YEL, .9, 130, DEEP)
        headline(img, "BAG ON MY BACK!" , "One arm, two arms!" if t < on else "Ready for school!", PINK, eb(t, lt(H_, 2)))
    else:
        a = lt(H_, 3); off = 60 + 350 * (t - a); img = street().crop((int(off), 0, int(off) + W, H)); st = [w(3, 4 + j) for j in range(3)]; ph = (t - a) * 2 * math.pi * (BPM / 60) * 1.0; hop = 30 * abs(math.sin(ph)); draw_granny(img, t, 270, 1236, 1.08, joy=t > st[0], arms=20, lean=4 * math.sin(ph), lift=hop * .5, bob_amp=0); dpip(img, t, 610, 1240, .86, flip=30 + 25 * math.sin(ph), lift=hop, lean=8 * math.sin(ph) + 3, sway=0, bob_amp=0, joy=t > st[2]); bun(img, t, 900, .86, arms="up" if t > st[2] else "down", hop=30 * abs(math.sin(ph + .9)))
        for j in range(3): sound_bubble(img, t, st[j], "CLACK!", (270, 610, 860)[j], (650, 700, 520)[j], (YEL, AQUA, PINK)[j], .6, 76)
        headline(img, "OFF WE GO!", "Clack, clack, clack!", AQUA, eb(t, a))
    strip(img, t); return img

# ---------------------------------------------------------------- verse 4: the goodbye hug
def cloud_bubble(img, x, y, q, fn):
    if q <= .05: return
    l = Lay((0, 380, W, 1240)); [l.ell(x + dx * q, y + dy * q, r * q + 8, r * q + 8, PIPC) for dx, dy, r in CB]; [l.ell(x + dx * q, y + dy * q, r * q, r * q, WHITE) for dx, dy, r in CB]; l.flush(img); q > .5 and fn()
CB = ((-150, 0, 120), (0, -40, 160), (150, 0, 120), (-70, 70, 110), (80, 70, 110), (180, 205, 34), (222, 262, 20))
def school(t):
    r = role_at(t, S_); w = lambda ro, i: wi(S_, ro, i); img = backdrop(4).copy(); d = ImageDraw.Draw(img)
    if r == 0:
        q = rng01(t, lt(S_, 0), w(0, 3)); x = -260 * (1 - q); hop = 22 * abs(math.sin(t * 8)) * (1 - q); on = t > w(0, 4); draw_granny(img, t, 330 + x, 1240, 1.12, joy=t > w(0, 6), arms=45, lift=hop * .5); dpip(img, t, 650 + x, 1240, .92, flip=45, lift=hop, joy=t > w(0, 6)); hx, hy = 512 + x, 1052
        if on: hearts_up(img, t, w(0, 6), hx, hy - 60, 1.0, 5, 2); ring_hl(img, t, w(0, 4), w(0, 6) + .5, hx, hy, 74, PINK)
        chk(img, t, 910, 1.1, wing=True, hop=hop_arc(t, [w(0, 2), w(0, 6)], .4, 40)); headline(img, "MY SCHOOL!", "Holding hands at the gate", YEL, eb(t, lt(S_, 0)))
    elif r == 1:                                           # closer: feeling shy is OK
        z = 1.35; img = img.crop((int(540 - 540 / z), int(1240 - 1240 / z), int(540 + 540 / z), int(1240 + (H - 1240) / z))).resize((W, H), Image.BICUBIC); un = t > w(1, 3); draw_granny(img, t, 270, 1240, 1.42, joy=un, arms=30, lean=-5 if un else 0, bob_amp=4); dpip(img, t, 690, 1240, 1.22, flip=-10, expr="worry" if not un else None, mouth=None if un else False, sway=2, bob_amp=4, lean=5, lift=0)
        if un: cloud_bubble(img, 560, 545, eb(t, w(1, 3), .3) * .64, lambda: put(img, item("heart", 0, int(150 + 12 * math.sin(t * 9))), 560, 545))
        headline(img, "FEELING SHY?", "That's OK! Everybody does" if un else "First day back is a big day", LAV, eb(t, lt(S_, 1)))
    elif r == 2:
        off = t > w(2, 4) - .1
        if not off:
            z = 1 + .12 * rng01(t, lt(S_, 2), w(2, 2)); glows(img, [(540, 860, 560, (255, 200, 215), 190)]); hug = t > w(2, 1); draw_granny(img, t, 460 + (0 if hug else -120), 1240, 1.42 * z, joy=hug, arms=0 if hug else 80, lean=-4 if hug else 0, bob_amp=5); dpip(img, t, 590 + (0 if hug else 160), 1246, 1.06 * z, flip=80 if not hug else 0, pose="hug" if hug else None, joy=hug, lean=8 if hug else 0, sway=2, bob_amp=5); hearts_up(img, t, w(2, 2), 540, 820, 1.4, 12, 4); burst2(img, t, w(2, 2), "HUG!", 820, 520, YEL, .9, 150, DEEP)
        else:
            q = rng01(t, w(2, 4) - .1, lt(S_, 3)); hop = 46 * abs(math.sin((t - w(2, 4)) * 7)); draw_granny(img, t, 220, 1240, 1.12, arms=int(80 + 30 * math.sin(t * 9))); x, y = lerp((520, 1240), (700, 1200), q); bun(img, t, 900 - 10 * q, .8, arms="up", hop=hop * .7, ground=1190); dpip(img, t, x, y, .92 - .1 * q, flip=wave_flip(t), lift=hop, joy=t > w(2, 6))
        headline(img, "ONE BIG HUG!", "Then off I go!" if off else "Squeeze!", PINK, eb(t, lt(S_, 2)))
    else:
        nod = 26 * pulse(t, [w(3, 4), w(3, 6)], .35); dpip(img, t, 800, 1236, .96, flip=wave_flip(t) if t > w(3, 4) else 40, joy=t > w(3, 4), lift=nod); chk(img, t, 160, 1.1, wing=True, hop=nod); bun(img, t, 450, .84, arms="up", hop=nod)
        def inside():
            q = rng01(t, w(3, 0), w(3, 2)); l = Lay((0, 400, 900, 900)); l.ell(230, 645, 44, 44, (255, 190, 40)); [l.line([(230 + 56 * math.cos(a), 645 + 56 * math.sin(a)), (230 + 72 * math.cos(a), 645 + 72 * math.sin(a))], 8, (255, 190, 40)) for a in (j * math.tau / 10 for j in range(10))]; l.line([(306, 645), (356, 645)], 14, DEEP); l.poly([(352, 619), (352, 671), (388, 645)], DEEP); l.flush(img); sp = granny_img(True, False, True, 80); draw = sp.resize((int(380 * .54), int(440 * .54)), Image.LANCZOS); comp(img, draw, 398 + 60 * (1 - q), 545)
        cloud_bubble(img, 400, 655, eb(t, w(3, 0) - .1, .35) * 1.12, inside); t > w(3, 2) and hearts_up(img, t, w(3, 2), 520, 560, 1.4, 5, 6); headline(img, "YOU'LL COME BACK!", "Grown-ups always come back" if t < w(3, 3) else "I know, I know!", YEL, eb(t, lt(S_, 3)))
    strip(img, t); return img

# ---------------------------------------------------------------- lyrics
COLW = {"bag": (255, 110, 115), "red": (255, 110, 115), "big": YEL, "open": YEL, "name": AQUA, "tag": YEL, "lunch": AQUA, "snack": YEL, "crunchy": YEL, "carrots": ORANGE, "one": YEL, "two": AQUA, "three": PINK, "water": AQUA, "bottle": AQUA, "glug": PIPC, "nap": LAV, "blanket": LAV, "snug": PINK, "story": YEL, "book": PIPC, "pages": AQUA, "bright": YEL, "zip": YEL, "tight": PINK, "left": YEL, "right": PINK, "shoe": AQUA, "wiggle": YEL, "toes": ORANGE, "buttons": PIPC, "rows": YEL, "back": YEL, "path": LEAF, "clack": YEL, "school": YEL, "hand": PINK, "shy": LAV, "understand": PINK, "hug": PINK, "off": AQUA, "go": AQUA, "come": YEL, "know": AQUA, "cheer": YEL, "fun": ORANGE, "friends": PINK, "pack": YEL, "day": AQUA, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- intro + outro
OUT4 = [("lunch", 175, 560, -10), ("full", 385, 470, -5), ("blanket", 700, 470, 6), ("book", 910, 570, 10)]
def scene_intro(t):
    P = TITLE_T[0] - .1; img = backdrop(1).copy(); d = ImageDraw.Draw(img); done = TITLE_T[3]; hy = hop_arc(t, [.3, TITLE_T[2], TITLE_T[6]], .4, 46); x, base, s = 540, 1250, 1.0; w, h = 600, 720; Y = base - 706; shadow(img, x, base, 560)
    comp(img, bag_img("back"), 240, Y); up = 235 + 80 * _sm(t / .3 + .5)                 # Pip pops out of the open bag
    pip_std(img, t, x, Y + 300 + 440 * .98 - up - 60, .98, flip=120 if t > done else 100, lift=hy, joy=t < .5 or t > TITLE_T[6], no_shadow=True); comp(img, bag_img("mouth", 2), 240, Y)
    for j, (nm, X_, Y_, a) in enumerate(OUT4):
        q = eb(t, .06 * j - .4, .4); X, Yy = lerp((540, 760), (X_, Y_ + 190), min(1.05, q)); put(img, item(nm, 0, max(6, int(230 * q))), X, Yy - 24 * pulse(t, [TITLE_T[2] + .1 * j], .35) + 8 * math.sin(t * 3 + j), a + 5 * math.sin(t * 4 + j))
    bun(img, t, 140, .84, arms="up", hop=hy); chk(img, t, 950, 1.1, wing=True, hop=hy); confetti(img, t, P, 1.8, 30, 4, 480)
    if t < P: big_word(d, (540, 120), "WHAT'S IN", 185, YEL); big_word(d, (540, 300), "MY BAG?", 185, AQUA)
    else:
        z = ease_back(min(1, (t - P) / .35)); big_word(d, (540, 120), "PACK MY BAG!", int(180 * z), YEL)
        if t > done: big_word(d, (540, 280), "School Day with Pip!", int(100 * eb(t, done)), WHITE)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 62); return img
def table(img, t):
    l = Lay((0, 980, W, 1330)); l.rr(150, 1130, 190, 1300, 8, (190, 130, 86)); l.rr(890, 1130, 930, 1300, 8, (190, 130, 86)); l.rr(70, 1090, 1010, 1150, 28, (225, 165, 110)); l.rr(70, 1080, 1010, 1130, 26, (250, 200, 140)); l.flush(img)
def scene_outro(t):
    b = lt("outro", 1); w0 = [wi("outro", 0, j) for j in range(6)]; ks = [wi("outro", 1, j) for j in range(7)]; d_ = ("lunch", "book", "full", "heart")
    if t < b:
        img = backdrop(5).copy(); hop = hop_arc(t, w0[:4] + [w0[5]], .32, 60); bun(img, t, 190, .98, arms="up", hop=hop); dpip(img, t, 540, 1236, 1.06, flip=wave_flip(t) if t > w0[5] else 100, bag=False, lift=hop, joy=t > w0[5]); chk(img, t, 890, 1.3, wing=True, hop=hop)
        for j, nm in enumerate(d_):
            q = eb(t, w0[j] - .05); q > .05 and put(img, item(nm, 0, int(235 * q * (1 + .1 * pulse(t, [w0[5]], .4)))), 150 + 260 * j, 400 + 8 * math.sin(t * 4 + j), 5 * math.sin(t * 4 + j))
        headline(img, "ALL READY!", "Lunch, book, bottle, hug!", YEL, 1); confetti(img, t, w0[5], 1.6, 40, 6, 480); return img
    if t < END_T:                                          # friends at the classroom table
        img = backdrop(5).copy(); hop = hop_arc(t, [ks[0], ks[2], ks[4], ks[6]], .4, 50); bun(img, t, 240, .98, arms="up", hop=hop, bag=False, ground=1200); dpip(img, t, 540, 1200, 1.0, flip=wave_flip(t), bag=False, lift=hop, joy=t > ks[4]); chk(img, t, 850, 1.35, wing=True, hop=hop, bag=False, ground=1170); table(img, t); put(img, item("open", 5, 170), 250, 1070); put(img, open_book(int((t - b) / .9) % 2, 0).resize((260, 179), Image.LANCZOS), 540, 1065); put(img, item("full", 0, 180), 830, 1030); hearts_up(img, t, ks[4], 540, 800, 1.8, 10, 4)
        headline(img, "SCHOOL IS FUN!", "Friends, stories and snacks", AQUA, 1); confetti(img, t, ks[2], 2.4, 30, 8, 420); return img
    img = backdrop(6).copy(); d = ImageDraw.Draw(img); hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4));   # home time: Granny is back
    draw_granny(img, t, 330, 1240, 1.2, joy=True, arms=80); dpip(img, t, 650, 1240, 1.0, flip=wave_flip(t), lift=hy, joy=True); chk(img, t, 930, 1.1, wing=True, hop=hy); hearts_up(img, t, END_T + .2, 490, 800, 2.4, 10, 5); d = ImageDraw.Draw(img)
    big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 325), "Granny came back!", font(int(84 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "kitchen": kitchen, "bedroom": bedroom, "hall": hall, "school": school}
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

