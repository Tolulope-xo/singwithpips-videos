"""Sing with Pip #83 — "New Year Countdown! Pop with Pip!" — original COUNT-DOWN song, 10 to 1, with numbered balloons.
Lines 1-3 of a verse: a big number floats in, then the balloon turns see-through and shows a party surprise; line 4 pops all three.
Every pop moves the party clock one minute, 11:50 -> 12:00. V4: ONE gold balloon, hold your breath, POP, balloons rain down on the town.
Original rhyme + tune (Ab major, 75 BPM "rock'n'roll twist"). Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 75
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
THEMES = ["garden", "roof", "orangery", "square"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (Ab-Ab7 | Db-Dbm | Ab-F7 | Bb7-Eb7)
MEL = [["Eb5", "C5", "Ab4", "C5", "Eb5", "Gb5", "Eb5"], ["F5", "Db5", "Ab4", "Db5", "E5", "Db5", "Ab4"],
       ["C5", "Eb5", "Ab5", "Eb5", "F5", "Eb5", "C5"], ["D5", "F5", "Ab5", "F5", "G5", "Bb4", "Eb5"]]
MO = [["F5", "Ab5", "F5", "Db5", "Eb5", "C5", "Ab4"], ["D5", "F5", "Ab5", "F5", "G5", "Bb5", "Eb5"]]
VERSES = [
    ("garden", ["Ten! A spark-ly par-ty hat!", "Nine! A drum goes rat tat tat!", "Eight! A rib-bon, twirl it round!", "Pop, pop, pop! Oh, what a sound!"]),
    ("roof", ["Sev-en! Stream-ers, pink and blue!", "Six! A big ka-zoo for you!", "Five! Con-fet-ti in the air!", "Pop, pop, pop! It's ev-ery-where!"]),
    ("orangery", ["Four! A horn goes toot, toot, toot!", "Three! A bowl of yum-my fruit!", "Two! A hug for you and me!", "Pop, pop, pop! One left, I see!"]),
    ("square", ["One! The last one, big and gold!", "Take a breath and hold, hold, hold!", "Pop! Look up! Bal-loons fall down!", "Hap-py New Year all through town!"]),
]
OUTRO = ["Ten to one, hip hip hoo-ray!", "What a hap-py New Year's Day!"]
TITLE_WORDS = ["New", "Year", "Countdown!", "Pop", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("garden", 2, 6), ("roof", 6, 10), ("orangery", 10, 14), ("square", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.3, 1.7, 2.8, 3.4, 3.7]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def pop_t(n): return wi(THEMES[3], 2, 0) if n == 1 else wi(THEMES[(10 - n) // 3], 3, (10 - n) % 3)   # moment balloon n pops
END_T = 21 * BAR

ITEMS = {10: "hat", 9: "drum", 8: "ribbon", 7: "streamers", 6: "kazoo", 5: "confetti", 4: "horn", 3: "fruit", 2: "heart"}
def sfx_events():
    ev = [(.0, ("up", 1)), (.42, ("burst", 0)), (.5, ("tada", 0)), (TITLE_T[3], ("burst", 1)), (TITLE_T[-1], ("ding", 7))]
    for n in range(10, 0, -1): ev += [(pop_t(n), ("burst", n % 3)), (pop_t(n) + .16, ("tick", 0))]
    for k, th in enumerate(THEMES[:3]):
        for r in range(3): ev += [(lt(th, r) - .1, ("up", r)), (wi(th, r, 1), ("ding", 4 + r))]
    g, r, o, q = THEMES
    ev += [(wi(g, 1, j), ("tom", 0)) for j in (4, 5, 6)] + [(wi(g, 1, 6) + .12, ("tom", 1)), (wi(g, 2, 3), ("whoosh", 0)), (wi(g, 2, 5), ("whoosh", 1)), (wi(g, 0, 2), ("shine", 0))]
    ev += [(wi(r, 0, 2), ("whoosh", 0)), (wi(r, 0, 4), ("whoosh", 1)), (wi(r, 1, 3), ("kaz", 0)), (wi(r, 1, 5), ("kaz", 1)), (wi(r, 2, 1), ("shine", 0)), (wi(r, 3, 4), ("shine", 0))]
    ev += [(wi(o, 0, j), ("toot", int(j == 6))) for j in (4, 5, 6)] + [(wi(o, 1, 4), ("ding", 5)), (wi(o, 1, 5), ("ding", 7)), (wi(o, 2, 2), ("shine", 0)), (wi(o, 3, 6), ("ding", 9))]
    ev += [(lt(q, 0), ("up", 0)), (wi(q, 0, 6), ("shine", 0))] + [(wi(q, 1, 4) + .1 * j, ("tick", 0)) for j in range(16)] + [(wi(q, 1, 4), ("up", 2)), (pop_t(1) + .02, ("burst", 0)), (pop_t(1) + .1, ("tada", 0)), (wi(q, 2, 3), ("shine", 0)), (wi(q, 3, 0), ("tada", 0)), (wi(q, 3, 2), ("toot", 1))]
    ev += [(wi("outro", 0, j), ("ding", 2 * j)) for j in range(6)] + [(wi("outro", 0, 5), ("toot", 1)), (lt("outro", 1), ("up", 0)), (wi("outro", 1, 5), ("shine", 0)), (END_T, ("tada", 0))]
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
    def bass(m, d=.34): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 16)) * np.exp(-t * 5) * env(t, d, .004)
    @functools.lru_cache(None)
    def pno(m, d=.45):                                     # bright rock'n'roll piano
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t + h) * np.exp(-t * (4 + 2.2 * h)) / h ** 1.1 for h in range(1, 8)) * env(t, d, .002)
    @functools.lru_cache(None)
    def twang(m, d=.4):                                    # tremolo guitar
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * h * t) * abs(math.sin(h * .55)) / h * np.exp(-t * (3 + h)) for h in range(1, 12)) * (1 + .5 * np.sin(2 * np.pi * 7 * t)) * env(t, d, .002)
    @functools.lru_cache(None)
    def sax(m, d=.2):
        t = T(d); f = midi_f(m) * (1 - .04 * np.exp(-t * 40) + .006 * np.sin(2 * np.pi * 5.5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(ph * h) * math.exp(-((midi_f(m) * h - 750) / 700) ** 2) for h in range(1, 14)); return np.tanh(1.6 * y) * env(t, d, .012, .05)
    @functools.lru_cache(None)
    def organ(m, d=.2): t = T(d); f = midi_f(m); return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((.5, .5), (1, 1), (1.5, .4), (2, .5), (3, .2), (4, .25))) * (1 + .15 * np.sin(2 * np.pi * 6.5 * t)) * env(t, d, .006, .04)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(56 + 70 * np.exp(-t * 40)) / SR) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def tom(f=130): t = T(.24); return (np.sin(2 * np.pi * np.cumsum(f + f * .5 * np.exp(-t * 30)) / SR) + .15 * noise(.24, 800, 4000, 3)) * np.exp(-t * 13)
    @functools.lru_cache(None)
    def snare(): t = T(.14); return (noise(.14, 1200, 7000, 61) + .5 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 28)
    @functools.lru_cache(None)
    def clap(): t = T(.12); return noise(.12, 900, 3200, 17) * (np.exp(-t * 45) + .6 * np.exp(-((t - .012) / .004) ** 2))
    @functools.lru_cache(None)
    def ride(): t = T(.16); return noise(.16, 6000, 12000, 8) * np.exp(-t * 26)
    @functools.lru_cache(None)
    def ticktock(): t = T(.03); return np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 160)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    # chord: (three-note voicing, root, walking-bass offsets)
    CH = {"Ab": ((60, 63, 68), 44, (0, 4, 7, 9)), "Ab7": ((60, 63, 66), 44, (0, 4, 7, 10)), "Db": ((61, 65, 68), 37, (0, 4, 7, 9)), "Dbm": ((61, 64, 68), 37, (0, 3, 7, 9)),
          "F7": ((60, 63, 69), 41, (0, 4, 7, 10)), "Bb7": ((62, 65, 68), 46, (0, -2, -5, -8)), "Eb7": ((61, 63, 67), 39, (0, 4, 7, 5)), "Fm": ((60, 65, 68), 41, (0, 3, 7, 10))}
    V = [["Ab", "Ab7"], ["Db", "Dbm"], ["Ab", "F7"], ["Bb7", "Eb7"]]
    bars = [["Ab", "Fm"], ["Bb7", "Eb7"]] + V * 4 + [["Db", "Ab"], ["Bb7", "Bb7"], ["Eb7", "Eb7"], ["Ab"]]
    SW = 2 / 3; S2 = Q / 2                                 # twist beat: swung quavers at double time
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((56, 60, 63, 68, 72, 75, 80)): add(pno(m, 1.2), t0 + j * .04, .11); add(organ(m, .9), t0 + .25, .02)
            for q, m in enumerate((56, 60, 63, 66, 68)): add(sax(m - 12 if q < 4 else m, .16 if q < 4 else .5), t0 + BAR * .5 + q * S2 * SW, .06)
            add(bass(44, 1.0), t0, .35); add(kick(), t0, .5); add(bell(104), t0 + .35, .05); continue
        if vi == 3 and role == 1:                          # hold your breath: drum roll and a rising organ, nothing else
            for ci in range(2):
                for m in CH[chs[ci]][0]: add(organ(m, half), t0 + ci * half, .02 + .02 * ci)
            for j in range(48): add(snare(), t0 + j * BAR / 48, .02 + .10 * (j / 48) ** 2)
            for q in range(4): add(bass(37 + q, .3), t0 + q * Q, .2)
            continue
        stop = role == 3 and vi < 3 or (vi == 3 and role == 2)
        for ci, ch in enumerate(chs):
            cv, r, walk = CH[ch]; h0 = t0 + ci * half
            if stop and ci == 0:                           # stop-time: the band leaves room for POP POP POP
                add(bass(r), h0, .34); [add(sax(m - 12, .18), h0, .035) for m in cv]; [add(pno(m), h0, .07) for m in cv]
                for q in range(1, 4): add(ticktock(), h0 + q * S2, .1)
                continue
            for q in range(4):
                x = h0 + q * S2; add(bass(r + walk[q]), x, .3); add(bass(r + walk[q], .12), x + SW * S2, .1)
                add(ride(), x, .05); add(ride(), x + SW * S2, .035)
                if q in (0, 2): add(kick(), x, .42)
                else: add(snare(), x, .11); add(clap(), x, .1)
                if q == 1: add(kick(), x + SW * S2, .2)
                for m in cv:
                    if vi in (0, None): add(pno(m + 12, .16), x + SW * S2, .035); add(pno(m + 12, .14), x, .02)
                    elif vi == 1: add(twang(m, .2), x + SW * S2, .03)
                    elif vi == 2: add(organ(m, .1), x + SW * S2, .02)
                    else: add(pno(m + 12, .13), x, .03); add(pno(m + 12, .13), x + S2 / 3, .018); add(pno(m + 12, .13), x + SW * S2, .025)
            if vi == 0:
                for q, m in enumerate((r + 24, r + 28 if ch != "Dbm" else r + 27, r + 31, r + 33)): add(pno(m, .25), h0 + q * S2, .06)
            elif vi == 1:
                for q in (0, 1, 2, 3): add(twang(r + 12 + (0, 7, 10, 7)[q], .35), h0 + q * S2, .07)
            elif vi == 2:
                for q, a in ((0, .3), (1 + SW, .12), (2 + SW, .14)): add(sax(cv[0] - 12, a), h0 + q * S2, .06); add(sax(cv[2] - 12, a), h0 + q * S2, .045)
            elif vi == 3 or b >= 18:
                for q, a in ((0, .12), (SW, .3)): [add(sax(m, a), h0 + q * S2, .03) for m in cv]
        if role == 2 and vi != 3 or b in (1, 20):          # fill into the pops
            for j in range(4): add(tom((190, 160, 130, 105)[j]), t0 + BAR - S2 * (4 - j) / 2, .22)
    for L in LINES:
        for k, m in enumerate(L["mel"]): x = L["bar"] * BAR + k * E * L["span"]; add(pno(N[m], .5), x, .22 if with_lead else .09); add(sax(N[m] - 12, .26), x, .07 if with_lead else .025)
    for k, m in enumerate(("Ab5", "C6", "Eb6", "F6", "Eb6", "Ab6")): add(bell(N[m]), TITLE_T[k] + .02, .06)
    SC = [68, 70, 72, 75, 77, 80, 82, 84, 87, 89, 92, 94, 96]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.45); add(noise(.45, 700, 4500, 20 + a) * np.sin(np.pi * t / .45) ** 2, max(0, st), .09)
        elif kind == "tick": add(ticktock(), st, .14)
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .045) for j in range(7)]
        elif kind == "burst": t = T(.12); add(noise(.12, 500, 6500, 33 + a) * np.exp(-t * 48), st, .32); add(slide(.1, 950 + 120 * a, 280), st, .12)
        elif kind == "tom": add(tom(210 - 60 * a), st, .3); add(snare(), st, .08)
        elif kind == "kaz": t = T(.26); f = 520 + 90 * a + 40 * np.sin(2 * np.pi * 6 * t); ph = 2 * np.pi * np.cumsum(f) / SR; add(sum(np.sin(ph * h) / h ** .5 for h in range(1, 8)) * env(t, .26, .02, .05), st, .022)
        elif kind == "toot": [add(sax(m, .16 + .22 * a), st, .06) for m in (68, 72, 75)]
        elif kind == "up": add(slide(.4, 340 + 90 * a, 900 + 160 * a), max(0, st), .045)
        elif kind == "ding": add(bell(SC[min(a, 12)] + 12, .9), st, .07)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .06) for j, m in enumerate((68, 72, 75, 80, 84))]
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

# ---------------------------------------------------------------- balloons (original): opaque with a number -> see-through with a surprise
def rng01(t, a, b): return _sm((t - a) / max(.01, b - a))
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
BCOL = {10: (238, 74, 96), 9: (255, 150, 40), 8: (250, 196, 30), 7: (112, 196, 70), 6: (30, 180, 170), 5: (60, 140, 240), 4: (130, 105, 235), 3: (214, 90, 205), 2: (255, 105, 150), 1: (246, 184, 30)}
@functools.lru_cache(maxsize=60)
def bal(col, r, clear=0.0, tag=None):
    """balloon sprite of radius r (0 <= clear <= 1: see-through); the centre is the centre of the sprite."""
    S_ = int(r * 3); l = Lay((0, 0, S_, S_)); X = Y = S_ / 2; al = int(255 - 165 * clear)
    l.poly([(X - r * .13, Y + r * 1.26), (X + r * .13, Y + r * 1.26), (X, Y + r * 1.02)], darker(col, 30) + (255,))
    pts = [(X + r * .94 * math.sin(a) * (1 - .10 * (1 - math.cos(a)) / 2), Y - r * 1.06 * math.cos(a)) for a in (j * math.tau / 60 for j in range(60))]
    if clear > 0: l.poly([(X + (x - X) * 1.03, Y + (y - Y) * 1.03) for x, y in pts], darker(col, 25) + (255,)); l.poly(pts, blend(col, WHITE, .55 * clear) + (al if clear < .5 else 255,))
    else:
        l.poly(pts, darker(col, 28)); l.poly([(X - r * .03 + (x - X) * .95, Y - r * .03 + (y - Y) * .95) for x, y in pts], col)
    l.poly([(X - r * .5 + r * .13 * math.cos(a) - r * .10 * math.sin(a), Y - r * .5 + r * .28 * math.sin(a) + r * .03 * math.cos(a)) for a in (j * math.tau / 30 for j in range(30))], WHITE + (210,))
    l.ell(X - r * .56, Y - r * .1, r * .06, r * .06, WHITE + (200,))
    im = l.im.resize((S_, S_), Image.LANCZOS)
    if tag: outlined(ImageDraw.Draw(im), (X, Y + r * .04), tag, font(int(r * (1.12 if len(tag) == 1 else .98)), True), WHITE, stroke=DEEP, sw=max(3, int(r * .075)), anchor="mm")
    return im
def shards(img, t, st, x, y, r, col, dur=.5):
    q = (t - st) / dur
    if not 0 <= q < 1: return
    R = int(r * 3.4); l = Lay((int(x - R), int(y - R), int(x + R), int(y + R))); e = 1 - (1 - q) ** 2
    if q < .5: l.ell(x, y, r * (1 + 1.2 * e), r * (1 + 1.2 * e), WHITE + (int(170 * (1 - 2 * q)),))
    for j in range(13):
        a = j * math.tau / 13 + .3; d_ = r * (.75 + 1.9 * e); cx, cy = x + d_ * math.cos(a), y + d_ * math.sin(a) + 160 * q * q; z = r * .34 * (1 - q * .8); b = a + q * 7
        l.poly([(cx + z * math.cos(b), cy + z * math.sin(b)), (cx + z * .7 * math.cos(b + 1.9), cy + z * .7 * math.sin(b + 1.9)), (cx + z * .5 * math.cos(b + 3), cy + z * .5 * math.sin(b + 3)), (cx + z * .8 * math.cos(b + 4.4), cy + z * .8 * math.sin(b + 4.4))], col if j % 3 else lighter(col))
    l.flush(img)
def string(img, x, y0, x1, y1, t, c=(255, 255, 255)):
    pts = [(x + (x1 - x) * u + 12 * math.sin(u * 6 + t * 3) * math.sin(math.pi * u), y0 + (y1 - y0) * u) for u in (j / 14 for j in range(15))]
    ImageDraw.Draw(img).line(pts, fill=c, width=5, joint="curve")

# ---------------------------------------------------------------- party things (drawn in a 300 x 300 box, centre 150, 150)
@functools.lru_cache(maxsize=120)
def item(kind, fr=0, size=300):
    l = Lay((0, 0, 300, 300)); p = fr / 8 * math.tau
    if kind == "hat":
        A, B, C = (150, 34), (62, 250), (238, 250); l.poly([A, B, C], (70, 150, 245))
        for u0, u1 in ((.18, .34), (.52, .68), (.86, 1.0)): l.poly([lerp(A, B, u0), lerp(A, C, u0), lerp(A, C, u1), lerp(A, B, u1)], (255, 214, 60))
        for x, y in ((150, 122), (118, 196), (182, 200)): l.poly(star_pts(x, y, 15), WHITE)
        for j in range(9): l.ell(68 + 20.5 * j, 252, 15, 13, (255, 120, 170) if j % 2 else WHITE)
        for j in range(10): a = j * math.tau / 10; l.ell(150 + 17 * math.cos(a), 34 + 17 * math.sin(a), 13, 13, (255, 120, 170))
        l.ell(150, 34, 17, 17, (255, 160, 195))
    elif kind == "drum":
        l.rr(50, 130, 250, 236, 8, (232, 60, 70)); l.ell(150, 236, 100, 34, (232, 60, 70)); l.ell(150, 226, 100, 34, (255, 214, 60)); l.ell(150, 216, 100, 34, (232, 60, 70)); l.rr(50, 130, 250, 216, 0, (232, 60, 70))
        for j in range(6): x = 50 + 40 * j; l.line([(x, 140), (x + 20 if j < 5 else x, 236)], 5, WHITE); j < 5 and l.line([(x + 20, 236), (x + 40, 140)], 5, WHITE)
        l.ell(150, 130, 104, 38, (255, 214, 60)); l.ell(150, 126, 94, 32, (255, 250, 240)); u = fr % 2
        for sd in (-1, 1): h = 44 if (sd > 0) == (u > 0) else 0; tip = (150 + sd * 26, 118 - h); l.line([(150 + sd * 112, 46 - h * .4), tip], 11, (170, 110, 60)); l.ell(*tip, 14, 11, (210, 150, 90))
    elif kind == "ribbon":
        pts = [(150 + (16 + 74 * u) * math.sin(u * 15 + p), 70 + 190 * u) for u in (j / 60 for j in range(61))]
        l.line([(262, 26), (152, 70)], 12, (170, 110, 60)); l.line(pts, 24, (214, 60, 130)); l.line([(x, y - 4) for x, y in pts], 14, (255, 130, 185))
    elif kind == "streamers":
        for j, (c, x) in enumerate((((255, 120, 170), 80), ((70, 150, 245), 150), ((255, 120, 170), 220))):
            l.line([(x + 26 * math.sin(u * 13 + p + j * 2), 48 + 205 * u) for u in (m / 40 for m in range(41))], 19, darker(c, 30)); l.line([(x + 26 * math.sin(u * 13 + p + j * 2) - 2, 45 + 205 * u) for u in (m / 40 for m in range(41))], 12, c)
    elif kind == "kazoo":                                  # pointing right, mouthpiece at the left
        l.poly([(36, 128), (110, 108), (250, 122), (268, 136), (268, 164), (250, 178), (110, 192), (36, 172)], (40, 185, 175)); l.poly([(36, 128), (110, 108), (250, 122), (268, 136), (36, 146)], (90, 220, 205)); l.rr(252, 124, 280, 176, 8, (255, 214, 60)); l.rr(26, 124, 50, 176, 8, (255, 214, 60))
        l.ell(140, 112, 42, 16, (20, 130, 130)); l.ell(140, 100, 38, 26, (255, 150, 40)); l.ell(140, 95, 25, 14, (255, 236, 200))
    elif kind == "confetti":
        rng = random.Random(5)
        for j in range(40): a = rng.uniform(0, math.tau); r_ = 118 * math.sqrt(rng.random()); x, y = 150 + r_ * math.cos(a + .25 * p / 6), 150 + r_ * math.sin(a) + 9 * math.sin(p + j); c = CONF_COLS[j % 6]; b = p * (1 if j % 2 else -1) + j; l.poly([(x + 13 * math.cos(b + m), y + 13 * math.sin(b + m)) for m in (0, .9, math.pi, math.pi + .9)], c) if j % 3 else l.ell(x, y, 8, 8, c)
    elif kind == "horn":                                   # party horn: mouthpiece left, paper tongue rolls out to the right
        L = 40 + 100 * (fr % 2); l.rr(18, 136, 92, 164, 8, (255, 214, 60)); l.poly([(88, 128), (118, 118), (118, 182), (88, 172)], (232, 60, 70)); l.rr(114, 124, 114 + L, 176, 6, (130, 105, 235)); [l.rr(114 + 26 * j, 124, 126 + 26 * j, 176, 0, (255, 160, 200)) for j in range(int(L / 26))]; l.ell(114 + L, 142, 36 - L * .1, 36 - L * .1, (105, 80, 210)); l.ell(114 + L, 142, 18 - L * .05, 18 - L * .05, (255, 160, 200))
    elif kind == "fruit":
        l.ell(104, 128, 44, 44, (232, 60, 70)); l.line([(104, 88), (112, 70)], 7, (120, 80, 50)); l.ell(126, 74, 17, 9, (90, 190, 90)); l.ell(196, 130, 42, 42, (255, 150, 40)); l.ell(186, 118, 9, 7, (255, 200, 130))
        l.line([(72 + 7 * j, 120 - 3.2 * (j - 5) ** 2 * .3 - 44 + 4 * j * .4) for j in range(0)] or [(150, 60), (170, 96), (156, 136)], 34, (255, 218, 70))
        for x, y in ((140, 142), (164, 150), (128, 162), (152, 168), (176, 170), (224, 160), (78, 160)): l.ell(x, y, 17, 17, (140, 90, 200)); l.ell(x - 5, y - 5, 5, 5, (200, 170, 240))
        l.poly([(36, 164), (264, 164), (236, 226), (196, 252), (104, 252), (64, 226)], (70, 180, 235)); l.rr(28, 154, 272, 180, 13, (150, 220, 250)); [l.ell(x, 212, 12, 12, WHITE) for x in (90, 130, 170, 210)]
    elif kind == "heart":
        z = 1 + .09 * math.sin(p); c = (235, 60, 100); X, Y = 150, 150
        for g, cc in ((104 * z, c), (92 * z, (255, 105, 140))):
            l.poly([(X + g * .0625 * 16 * math.sin(a) ** 3, Y - 8 - g * .0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (j * math.tau / 60 for j in range(60))], cc)
        l.ell(110, 108, 20, 14, (255, 200, 215)); l.ell(120, 146, 9, 12, INK); l.ell(180, 146, 9, 12, INK); l.arc(150, 154, 20, 20, 160, 7, INK)
    return l.im.resize((size, size), Image.LANCZOS)
def frame_of(kind, t): return int(t * 11) % 8 if kind in ("ribbon", "streamers", "confetti", "heart") else 0

# ---------------------------------------------------------------- 4 places on the way to the party
def bunting(l, x0, x1, y, sag, n, seed=0):
    pts = [(x0 + (x1 - x0) * j / n, y + sag * 4 * (j / n) * (1 - j / n)) for j in range(n + 1)]; l.line(pts, 5, WHITE)
    for j in range(n): (xa, ya), (xb, yb) = pts[j], pts[j + 1]; l.poly([(xa + 5, ya), (xb - 5, yb), ((xa + xb) / 2, (ya + yb) / 2 + 54)], CONF_COLS[(j + seed) % 6])
def house(l, x0, x1, top, base, c, roof, seed=0):
    l.rr(x0, top, x1, base, 0, c); l.poly([(x0 - 14, top + 4), (x1 + 14, top + 4), ((x0 + x1) / 2, top - 100)], roof); m = (x0 + x1) / 2
    for y in range(int(top) + 50, int(base) - 200, 130):
        for x in (x0 + (x1 - x0) * .28, x0 + (x1 - x0) * .72): l.rr(x - 26, y, x + 26, y + 74, 12, WHITE); l.rr(x - 19, y + 7, x + 19, y + 67, 8, (150, 215, 245))
    l.rr(m - 38, base - 128, m + 38, base, 30, darker(roof, 20)); l.ell(m + 20, base - 62, 6, 6, YEL)
@functools.lru_cache(None)
def backdrop(k):
    if k == 0:                                             # morning garden
        g = vgrad((150, 222, 250), (236, 250, 238)).convert("RGBA"); d = ImageDraw.Draw(g); [cloud(d, x, y, s) for x, y, s in ((210, 480, 1.0), (850, 560, 1.2))]; l = Lay()
        for j in range(12): l.ell(j * 100, 940, 84, 74, (90, 178, 104)); l.ell(j * 100 + 46, 900, 56, 52, (112, 196, 120))
        l.rr(0, 940, W, 1160, 0, (90, 178, 104)); [l.rr(x, 990, x + 46, 1170, 6, WHITE) or l.poly([(x, 994), (x + 46, 994), (x + 23, 956)], WHITE) for x in range(-14, W, 78)]; [l.rr(0, y, W, y + 20, 0, WHITE) for y in (1040, 1110)]
        l.rr(0, 1150, W, H, 0, (134, 208, 110)); l.ell(540, 1420, 720, 230, (152, 222, 124)); bunting(l, -20, 1100, 418, 60, 11); l.flush(g); flowers(ImageDraw.Draw(g), 34, 1560, 1890, 3); return g
    if k == 1:                                             # rooftop terrace over the rooftops
        g = vgrad((120, 200, 245), (255, 238, 214)).convert("RGBA"); l = Lay(); rng = random.Random(8)
        for lay_, (c, y0) in enumerate((((176, 205, 236), 700), ((150, 178, 222), 800))):
            x = -30
            while x < W: w_ = rng.randint(90, 170); top = y0 + rng.randint(-70, 90); l.rr(x, top, x + w_, 1200, 6, c); [l.rr(x + a, b, x + a + 20, b + 28, 4, lighter(c, 34)) for a in range(18, w_ - 30, 38) for b in range(int(top) + 24, 1080, 58)]; x += w_ + 8
        l.rr(0, 1060, W, 1190, 0, (226, 120, 92)); [l.rr(x + (28 if r_ % 2 else 0), 1066 + 40 * r_, x + 58 + (28 if r_ % 2 else 0), 1100 + 40 * r_, 5, (240, 146, 112)) for r_ in range(3) for x in range(-60, W, 66)]; l.rr(-10, 1040, W + 10, 1070, 8, (255, 236, 210))
        l.rr(0, 1186, W, H, 0, (214, 168, 128)); [l.line([(0, y), (W, y)], 5, (190, 142, 104)) for y in range(1250, H, 74)]
        for x, c in ((60, RED), (1020, PINK)): l.poly([(x - 48, 1110), (x + 48, 1110), (x + 36, 1206), (x - 36, 1206)], (70, 130, 150)); [l.ell(x + dx, 1080 + dy, 30, 30, (80, 170, 95)) for dx, dy in ((-34, 0), (34, 0), (0, -22))]; [l.ell(x + dx, 1066 + dy, 13, 13, c) for dx, dy in ((-36, 0), (32, 4), (0, -28), (4, 14))]
        pts = [(-10 + 110 * j, 412 + 46 * abs(math.sin(j * math.pi / 5))) for j in range(11)]; l.line(pts, 5, (90, 80, 120)); [l.ell(x, y + 18, 13, 17, (255, 232, 130)) for x, y in pts]; l.flush(g); return g
    if k == 2:                                             # glass orangery with lemon trees
        g = vgrad((190, 236, 232), (240, 252, 226)).convert("RGBA"); l = Lay()
        for j in range(3): x = 180 + 360 * j; l.ell(x, 640, 156, 176, (226, 250, 255)); l.rr(x - 156, 640, x + 156, 1120, 0, (226, 250, 255)); l.ell(x - 60, 1040, 120, 90, (176, 224, 180)); l.ell(x + 70, 1060, 110, 90, (160, 214, 168)); [l.line([(x + o, 480), (x + o, 1120)], 9, (70, 150, 130)) for o in (-52, 52)]; [l.line([(x - 156, y), (x + 156, y)], 9, (70, 150, 130)) for y in (640, 860)]; l.arc(x, 640, 160, 180, 360, 18, (70, 150, 130)); [l.line([(x + s_ * 160, 640), (x + s_ * 160, 1120)], 20, (70, 150, 130)) for s_ in (-1, 1)]
        l.rr(0, 1110, W, 1180, 0, (255, 246, 226)); l.rr(0, 1170, W, H, 0, (250, 226, 196))
        for r_ in range(8):
            for c_ in range(7): (r_ + c_) % 2 and l.poly([(540 + (c_ * 180 - 630) * (1 + .12 * r_), 1180 + 95 * r_), (540 + (c_ * 180 - 450) * (1 + .12 * r_), 1180 + 95 * r_), (540 + (c_ * 180 - 450) * (1.12 + .12 * r_), 1275 + 95 * r_), (540 + (c_ * 180 - 630) * (1.12 + .12 * r_), 1275 + 95 * r_)], (240, 196, 160))
        for x in (20, 1060): l.rr(x - 11, 900, x + 11, 1110, 5, (140, 95, 60)); [l.ell(x + dx, 850 + dy, 70, 64, (66, 158, 92)) for dx, dy in ((-40, 0), (40, 0), (0, -52))]; [l.ell(x + dx, 850 + dy, 19, 23, (255, 224, 70)) for dx, dy in ((-52, 14), (40, 30), (8, -58), (-10, 20), (56, -24))]; l.poly([(x - 64, 1090), (x + 64, 1090), (x + 48, 1206), (x - 48, 1206)], (222, 116, 82)); l.rr(x - 72, 1076, x + 72, 1106, 8, (240, 140, 100))
        l.flush(g); return g
    g = vgrad((90, 186, 250), (206, 240, 255)).convert("RGBA"); d = ImageDraw.Draw(g); [cloud(d, x, y, s) for x, y, s in ((420, 620, .9), (880, 480, 1.1))]; l = Lay()      # town square at noon
    house(l, 270, 450, 850, 1160, (255, 196, 150), (222, 92, 82)); house(l, 456, 640, 800, 1160, (255, 226, 140), (90, 150, 210)); house(l, 646, 836, 860, 1160, (190, 226, 170), (216, 110, 150)); house(l, 842, 1090, 800, 1160, (240, 180, 210), (130, 105, 200))
    l.rr(30, 560, 262, 1160, 0, (250, 236, 214)); l.poly([(6, 566), (286, 566), (146, 420)], (210, 82, 88)); l.rr(14, 556, 278, 584, 8, (255, 214, 60)); l.rr(100, 1010, 192, 1160, 44, (150, 96, 66)); l.ell(146, 700, 106, 106, (255, 200, 60)); l.ell(146, 700, 92, 92, (255, 252, 240)); [l.rr(60 + 100 * j, 850, 132 + 100 * j - 0, 930, 14, (150, 215, 245)) for j in (0, 1)]
    for j in range(12): a = j * math.pi / 6; l.ell(146 + 76 * math.sin(a), 700 - 76 * math.cos(a), 7 if j % 3 == 0 else 4, 7 if j % 3 == 0 else 4, INK)
    l.rr(0, 1150, W, H, 0, (232, 206, 178)); rng = random.Random(2)
    for r_ in range(10): [l.rr(x + (50 if r_ % 2 else 0), 1160 + 78 * r_, x + 92 + (50 if r_ % 2 else 0), 1228 + 78 * r_, 20, rng.choice([(242, 220, 194), (224, 196, 168), (238, 212, 186)])) for x in range(-60, W, 100)]
    bunting(l, 262, 1100, 700, 50, 9, 2); l.flush(g); return g

# ---------------------------------------------------------------- party clock + balloons left
def clock_min(t): return 50 + sum(rng01(t, pop_t(n) + .12, pop_t(n) + .4) for n in range(1, 11))
def hands(l, x, y, r, m, w=9):
    a = m / 60 * math.tau; h = (11 + m / 60) / 12 * math.tau; l.line([(x, y), (x + r * .52 * math.sin(h), y - r * .52 * math.cos(h))], w * 1.25, INK); l.line([(x, y), (x + r * .82 * math.sin(a), y - r * .82 * math.cos(a))], w, (232, 60, 70)); l.ell(x, y, w, w, INK)
def strip(img, t):
    l = Lay((0, 236, W, 400)); m = clock_min(t); x, y, r = 92, 318, 64; l.rr(150, 268, 1052, 368, 50, (255, 255, 255, 150)); l.ell(x, y, r + 9, r + 9, DEEP); l.ell(x, y, r + 3, r + 3, YEL); l.ell(x, y, r - 6, r - 6, WHITE)
    for j in range(12): a = j * math.pi / 6; l.ell(x + 48 * math.sin(a), y - 48 * math.cos(a), 4, 4, INK)
    hands(l, x, y, 54, m, 6)
    for j in range(10): n = 10 - j; xx = 206 + 88 * j; t >= pop_t(n) and l.poly(star_pts(xx, 318, 20), (170, 180, 215))
    l.flush(img)
    cur = next((n for n in range(10, 0, -1) if t < pop_t(n) and t >= num_t(n)), None)
    for j in range(10):
        n = 10 - j; xx = 206 + 88 * j
        if t < pop_t(n): z = int(38 + (7 if n == cur or (cur is None and False) else 0)); put(img, bal(BCOL[n], z, 0.0, str(n)), xx, 316)
        shards(img, t, pop_t(n), xx, 316, 34, BCOL[n], .4)
def num_t(n): return lt(THEMES[(10 - n) // 3], (10 - n) % 3) if n > 1 else lt(THEMES[3], 0)
def headline(img, s, sub, col, q=1):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(132 * (.6 + .4 * max(0, q))), 960)
    outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=11, anchor="mm"); outlined(d, (540, 192), sub, fit_font(d, sub, 58, 940), WHITE, stroke=DEEP, sw=8, anchor="mm")
def big_word(d, xy, s, size, col): f = fit_font(d, s, max(12, size), 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
NAMES = {10: "TEN", 9: "NINE", 8: "EIGHT", 7: "SEVEN", 6: "SIX", 5: "FIVE", 4: "FOUR", 3: "THREE", 2: "TWO", 1: "ONE"}
WHAT = {10: "A party hat!", 9: "A drum!", 8: "A twirly ribbon!", 7: "Streamers!", 6: "A kazoo!", 5: "Confetti!", 4: "A party horn!", 3: "Yummy fruit!", 2: "A great big hug!", 1: "The very last balloon!"}
def left(n): return "1 balloon left!" if n == 1 else f"{n} balloons left!"

# ---------------------------------------------------------------- the friends
def hat_on(img, cx, by, s, ang=0): sp = item("hat").resize((int(300 * s), int(300 * s)), Image.LANCZOS).crop((0, 0, int(300 * s), int(268 * s))); paste_rot(img, sp, cx, by, ang)
def pip(img, t, x, s=.84, ground=1232, hat=True, **kw):
    ret, tilt = pip_std(img, t, x, ground, s, **kw)
    if hat: hx, hy = pip_pt(x, ground, s, ret, tilt, 190, 62); hat_on(img, hx, hy + 6, .46 * s / .84, tilt)
    return ret, tilt
def bun(img, t, x, s=.92, arms="down", hop=0, ground=1232, hat=True, **kw):
    draw_bunny(img, t, x, ground, s, arms, hop, **kw)
    if hat: hat_on(img, x, ground - 400 * s + 6 - hop + 122 * s, .27 * s / .9)
def chk(img, t, x, s=1.2, wing=False, hop=0, ground=1234, hat=True, **kw):
    draw_chick(img, t, x, ground, s, wing, hop, **kw)
    if hat: hat_on(img, x + 6 * s, ground - 210 * s + 4 - hop + 52 * s, .34 * s / 1.2)
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
BX = (200, 540, 880)
CAST = [("pip", "bun", "chk"), ("chk", "pip", "bun"), ("bun", "pip", "chk")]           # who stands under which balloon
def cast(img, k, t):
    th = THEMES[k]; r = role_at(t, th); w = lambda ro, i: wi(th, ro, i); pops = [w(3, j) for j in range(3)]; n0 = 10 - 3 * k
    for j, who in enumerate(CAST[k]):
        x = BX[j]; got = t - pops[j]; lines = [w(3, i) for i in range(3, 7) if i < len(line_of(th, 3)["words"])]
        hop = hop_arc(t, [w(j, 0)] + ([pops[j]] + lines[::2] if r == 3 else []), .4, 46); on = r == 3 and got > 0; hat = k > 0 or t > pops[0] + .5; up = r == j or on; kind = ITEMS[n0 - j]
        if who == "pip":
            A = dict(lift=hop, flip=110 if up else None, joy=on and got > .2); ret, tilt = pip(img, t, x, hat=hat, **A)
            if kind == "kazoo" and got > .4: bx, by = pip_pt(x, 1232, .84, ret, tilt, 190, 176); put(img, item("kazoo", 0, 150), bx + 52, by + 8, 6 * math.sin(t * 20)); notes_up(img, t, pops[j] + .45, x + 120, by - 20, 1.6, 4, 3)
        elif who == "bun":
            hold = kind == "drum" and got > .4; bun(img, t, x, arms="hold" if hold else "up" if up else "down", hop=hop, hat=hat)
            if hold: put(img, item("drum", int(t * 9) % 2, 210), x, 1150 - hop); notes_up(img, t, pops[j] + .5, x, 1010, 1.4, 4, 5)
            if kind == "horn" and got > .4: put(img, item("horn", int(t * 5) % 2, 190), x + 78, 1232 - 400 * .92 + 6 - hop + 196 * .92, 6)
        else:
            chk(img, t, x, wing=up, hop=hop, hat=hat)
            if kind == "ribbon" and got > .4: put(img, item("ribbon", frame_of("ribbon", t), 230), x - 128, 1000 - hop, 10 * math.sin(t * 6))
    if k == 2 and t > pops[1] + .4: put(img, item("fruit", 0, 250), 368, 1170)
def verse(k, t):
    th = THEMES[k]; r = role_at(t, th); w = lambda ro, i: wi(th, ro, i); n0 = 10 - 3 * k; img = backdrop(k).copy(); pops = [w(3, j) for j in range(3)]
    if k == 0: d = ImageDraw.Draw(img); sun(d, 930, 470, 52)
    if k == 1:                                             # streamers and confetti hang about after the pops
        q = t - pops[0]
        if q > .1:
            l = Lay((0, 380, W, 1240))
            for j in range(9): x = 60 + 120 * j; L = 560 * rng01(t, pops[0] + .06 * j, pops[0] + .7 + .06 * j); l.line([(x + 22 * math.sin(u * 14 + t * 3 + j), 384 + L * u) for u in (m / 40 for m in range(41))], 15, ((255, 120, 170), (70, 150, 245))[j % 2])
            l.flush(img)
    cast(img, k, t)
    for j in range(3):                                     # the three balloons
        n = n0 - j; a = lt(th, j) - .12; kind = ITEMS[n]; col = BCOL[n]
        if t < a: continue
        act_ = r == j; q = ease_back(min(1, (t - a) / .45)); z = 176 if act_ else int(176 - 34 * rng01(t, lt(th, j + 1), lt(th, j + 1) + .3)); rev = w(j, 1) + .04
        x = BX[j] + (30 if j == 0 else -30 if j == 2 else 0) * (z - 142) / 34; y = 612 + 640 * (1 - q) + 9 * math.sin(t * 2.6 + j * 2)
        if t < pops[j]:
            string(img, x, y + z * 1.2, BX[j] + 6, 1000, t); clear = 0 if t < rev else round(min(1, (t - rev) / .18) * 6) / 6
            wob = 5 * math.sin(t * 5 + j) if act_ else 2 * math.sin(t * 2 + j)
            if clear == 0: put(img, bal(col, z, 0.0, str(n)), x, y, wob)
            else:
                put(img, bal(col, z, clear), x, y, wob); fr = frame_of(kind, t)
                if kind == "drum": fr = 1 if any(0 <= t - w(1, m) < .13 for m in (4, 6)) or (0 <= t - w(1, 6) - .2 < .1) else 0
                if kind == "horn": fr = 1 if any(0 <= t - w(0, m) < .2 for m in (4, 5, 6)) or t - w(0, 6) > 0 and act_ else 0
                pz = 1 + .25 * pulse(t, [rev], .35) + (.05 * math.sin(t * 9) if act_ else 0); put(img, item(kind, fr, int(z * 1.36 * pz)), x, y - z * .03, 7 * math.sin(t * 6) if act_ and kind in ("hat", "kazoo", "fruit") else 0)
                bz = int(46 + 6 * pulse(t, [rev], .4)); d = ImageDraw.Draw(img); by = y + z * 1.12; d.ellipse([x - bz, by - bz, x + bz, by + bz], fill=WHITE); d.ellipse([x - bz + 6, by - bz + 6, x + bz - 6, by + bz - 6], fill=darker(col, 20)); outlined(d, (x, by + 2), str(n), font(int(bz * (1.2 if n > 9 else 1.4)), True), WHITE, stroke=DEEP, sw=5, anchor="mm")
        else:
            q = (t - pops[j]) / .45; shards(img, t, pops[j], x, y, z, col)
            tx, ty = {"hat": (BX[0], 930), "drum": (BX[1], 1150), "ribbon": (BX[2] - 128, 1000), "kazoo": (BX[1] + 52, 1020), "horn": (BX[0] + 78, 1050), "fruit": (368, 1170)}.get(kind, (x, y))
            if q < 1 and kind not in ("streamers", "confetti", "heart"): e = _sm(q); put(img, item(kind, 0, int(240 - (240 - {"hat": 138, "drum": 210, "ribbon": 230, "kazoo": 150, "horn": 190, "fruit": 250}[kind]) * e)), x + (tx - x) * e, y + (ty - y) * e - 90 * math.sin(math.pi * e), 360 * e if kind != "fruit" else 0)
            if kind == "heart":
                e = _sm(q); s = int(240 + 150 * e + 14 * math.sin(t * 8)); put(img, item("heart", 0, s), x + (640 - x) * e, y + (600 - y) * e); hearts_up(img, t, pops[j], 640, 900, 1.8, 12, 4)
            burst2(img, t, pops[j], "POP!", x, y - 40, (YEL, AQUA, PINK)[j], .5, 112, DEEP)
    if k == 1: confetti(img, t, pops[2], 2.6, 80, 9, 460)
    if k == 0 and r == 3: confetti(img, t, w(3, 3), 1.8, 24, 3, 440)
    strip(img, t); p = lambda t0: ease_back(min(1, max(0, (t - t0) / .3 + .2)))
    if r < 3: n = n0 - r; rev = w(r, 1); headline(img, NAMES[n] + "!", WHAT[n] if t > rev else "What's inside?", lighter(BCOL[n], 30), p(lt(th, r)))
    elif t < pops[2] + .55: c = sum(t >= x for x in pops); headline(img, " ".join(["POP!"] * max(1, c)), left(n0 + 1 - max(0, c) - (0 if c else 0) - 1 + 0) if c else left(n0), YEL, p(pops[max(0, c - 1)]))
    else: headline(img, ("OH, WHAT A SOUND!", "EVERYWHERE!", "ONE LEFT!")[k], left(n0 - 3), AQUA, p(pops[2] + .55))
    if k == 2 and r == 3 and t > pops[2] + .55: ring_hl(img, t, w(3, 3), w(3, 6) + .8, 206 + 88 * 9, 316, 56, RED)
    return img

# ---------------------------------------------------------------- number 1: hold your breath, POP, balloons rain down
RAIN = [(random.Random(k).uniform(40, 1040), random.Random(k + 50).uniform(0, 2.0), k) for k in range(40)]
PLAIN = [BCOL[n] for n in (10, 9, 8, 7, 6, 5, 4, 2)]
def rain(img, t, t0, front):
    for i, (x, dl, k) in enumerate(RAIN):
        if (i % 3 == 0) != front: continue
        row = i % 4; q = (t - t0 - .15 - dl) / (1.7 + .2 * (i % 3)); land = 1560 + 105 * row if not front else 1720 + 60 * (i % 2)
        if q <= 0: continue
        y = -120 + (land + 120) * min(1, q); y -= abs(math.sin((q - 1) * 9)) * 60 * math.exp(-(q - 1) * 4) if q > 1 else 0; r = 62 + 7 * (k % 3); put(img, bal(PLAIN[k % 8], r), x + 30 * math.sin(t * 1.6 + k) * max(0, 1 - q), y, 14 * math.sin(t * 1.8 + k) if q < 1 else (k * 47) % 60 - 30)
def tower_hands(img, t): l = Lay((40, 590, 260, 810)); hands(l, 146, 700, 84, clock_min(t), 9); l.flush(img)
def square(t):
    th = THEMES[3]; r = role_at(t, th); w = lambda ro, i: wi(th, ro, i); img = backdrop(3).copy(); tower_hands(img, t); pt = pop_t(1); hy = 0; gx, gy = 620, 610
    if t >= pt: glows(img, [(gx, gy, 620, (255, 244, 170), 150 * max(0, 1 - (t - pt) / 1.2))]); rain(img, t, pt, False)
    if r == 1: q = rng01(t, w(1, 0), w(1, 2)); arms, flip = "up", 20 + 50 * q
    elif r == 0: arms, flip = "up" if t > w(0, 4) else "down", 90 if t > w(0, 4) else None
    else: arms, flip = "up", wave_flip(t)
    if r >= 2: hy = hop_arc(t, [pt, w(2, 2), w(2, 5), w(3, 0), w(3, 1), w(3, 2), w(3, 5)], .4, 70)
    shut = r == 1 and t > w(1, 2)
    pip(img, t, 600, .9, lift=hy, flip=flip, joy=r == 3 or r == 2 and t < w(2, 1), mouth=False if shut else None, bob_amp=0 if shut else 12, sway=0 if shut else 5, lean=0); bun(img, t, 300, arms=arms if not shut else "hold", hop=hy, eyes_closed=shut); chk(img, t, 890, wing=arms == "up" and not shut, hop=hy, eyes_closed=shut)
    if t < pt:
        q = ease_back(min(1, (t - lt(th, 0) + .1) / .5)); hold = rng01(t, w(1, 4), pt); z = int((168 + 22 * hold) * (1 + .06 * pulse(t, [w(0, 4), w(0, 6)], .4)) / 2) * 2; sh = 5 * hold * math.sin(t * 46)
        glows(img, [(gx, gy, 330, (255, 240, 150), 190)]); string(img, gx, gy + z * 1.2 + 500 * (1 - q), 640, 960, t); put(img, bal(BCOL[1], z, 0.0, "1"), gx + sh, gy + 640 * (1 - q) + 8 * math.sin(t * 2.4), 3 * math.sin(t * 3)); twinkles(img, t, w(0, 6), (gx - 230, 430, gx + 230, 800), 12, 1.4, 5)
        if r == 1:                                         # push in slowly while we hold
            z_ = 1 + .10 * rng01(t, w(1, 0), pt); W2, H2 = W / z_, H / z_; x0, y0 = (W - W2) * .55, (H - H2) * .36; img = img.crop((int(x0), int(y0), int(x0 + W2), int(y0 + H2))).resize((W, H), Image.BICUBIC)
            d = ImageDraw.Draw(img)
            for j, i in enumerate((4, 5, 6)):
                if t >= w(1, i): p = ease_back(min(1, (t - w(1, i)) / .25)); outlined(d, (905 + 12 * j, 520 + 110 * j), "HOLD", font(int(66 * p) + 4, True), (AQUA, YEL, ORANGE)[j], stroke=DEEP, sw=8, anchor="mm")
    else:
        shards(img, t, pt, gx, gy, 200, BCOL[1], .8); rain(img, t, pt, True); burst2(img, t, pt, "POP!", gx, gy, YEL, .8, 290, DEEP); confetti(img, t, w(3, 0), 2.6, 46, 3, 420)
    strip(img, t); p = lambda t0: ease_back(min(1, max(0, (t - t0) / .3 + .2)))
    if r == 0: headline(img, "ONE!", WHAT[1], YEL, p(lt(th, 0)))
    elif r == 1: headline(img, "BREATHE IN..." if t < w(1, 3) else "...AND HOLD!", "Can you hold it too?", AQUA, p(w(1, 3) if t >= w(1, 3) else lt(th, 1)))
    elif r == 2: headline(img, "POP!" if t < w(2, 1) else "LOOK UP!", "0 balloons left... or are there?" if t < w(2, 3) else "Balloons, balloons, balloons!", YEL if t < w(2, 1) else AQUA, p(w(2, 1) if t >= w(2, 1) else pt))
    else: headline(img, "HAPPY NEW YEAR!", "It's twelve o'clock!", YEL, p(w(3, 0)))
    if r == 3: ring_hl(img, t, w(3, 0), w(3, 5), 146, 700, 124, RED)
    fl = max(0, 1 - (t - pt) / .12) if t >= pt else 0
    return Image.blend(img, Image.new("RGBA", img.size, WHITE + (255,)), .45 * fl) if fl > 0 else img

# ---------------------------------------------------------------- lyrics
COLW = {"ten": (255, 110, 125), "nine": ORANGE, "eight": YEL, "seven": LEAF, "six": AQUA, "five": PIPC, "four": LAV, "three": (240, 130, 230), "two": PINK, "one": YEL, "pop": YEL, "sparkly": YEL, "party": PINK, "hat": AQUA, "drum": YEL, "rat": AQUA, "tat": PINK, "ribbon": PINK, "twirl": AQUA, "round": YEL, "sound": AQUA, "streamers": YEL, "pink": PINK, "blue": PIPC, "big": YEL, "kazoo": ORANGE, "confetti": YEL, "air": AQUA, "everywhere": PINK, "horn": YEL, "toot": AQUA, "bowl": AQUA, "yummy": YEL, "fruit": ORANGE, "hug": PINK, "you": YEL, "me": AQUA, "left": PINK,
        "gold": YEL, "breath": AQUA, "hold": ORANGE, "look": AQUA, "up": AQUA, "balloons": PINK, "down": LEAF, "happy": YEL, "new": PINK, "year": AQUA, "year's": AQUA, "town": LEAF, "hip": YEL, "hooray": PINK, "day": YEL, "countdown": YEL, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- intro + outro
ARC = [(540 - 430 * math.cos(math.pi * j / 9), 850 - 330 * math.sin(math.pi * j / 9)) for j in range(10)]
def scene_intro(t):
    P = .42; img = backdrop(3).copy(); tower_hands(img, .0); d = ImageDraw.Draw(img); done = TITLE_T[3]; hy = hop_arc(t, [P, done, TITLE_T[5]], .4, 60)
    for j, (x, y) in enumerate(ARC):
        a = P + .05 * j; q = ease_back(min(1, max(0, (t - a) / .3)))
        if q > .05: string(img, x, y + 90, 540 + (x - 540) * .25, 1130, t); put(img, bal(BCOL[10 - j], int(74 * q / 2) * 2 + 2, 0.0, str(10 - j)), x, y + 8 * math.sin(t * 3 + j) - 26 * pulse(t, [TITLE_T[2] + .09 * j], .35))
    pip(img, t, 540, 1.0, lift=hy, flip=wave_flip(t), joy=t < .9 or t > TITLE_T[5]); bun(img, t, 235, arms="up", hop=hy); chk(img, t, 850, wing=True, hop=hy); confetti(img, t, P, 1.8, 40, 4, 420)
    if t < P + .8:                                         # first frame: one giant 10 balloon fills the screen, then POP
        if t < P: put(img, bal(BCOL[10], int(470 + 60 * t / P), 0.0, "10"), 540, 800 + 6 * math.sin(t * 60))
        shards(img, t, P, 540, 800, 420, BCOL[10], .6)
    if t < P: big_word(d, (540, 130), "READY TO POP?", 150, YEL)
    else:
        z = ease_back(min(1, (t - P) / .35)); big_word(d, (540, 100), "NEW YEAR", int(168 * z), YEL); big_word(d, (540, 250), "COUNTDOWN!", int(150 * z), AQUA)
        if t > done: big_word(d, (540, 376), "Pop with Pip!", int(94 * ease_back(min(1, (t - done) / .3 + .2))), WHITE)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col, 62); return img
def scene_outro(t):
    b = lt("outro", 1); w0 = [wi("outro", 0, j) for j in range(6)]; ks = [wi("outro", 1, j) for j in range(6)]; img = backdrop(3).copy(); tower_hands(img, t); rain(img, 99, 0, False); d = ImageDraw.Draw(img)
    if t < b:                                              # 10 -> 1 once more, one star per number
        hop = hop_arc(t, [w0[0], w0[3], w0[4], w0[5]], .38, 80); pip(img, t, 600, .9, lift=hop, flip=120 if t > w0[3] else 60, joy=t > w0[5]); bun(img, t, 300, arms="up", hop=hop); chk(img, t, 890, wing=True, hop=hop); rain(img, 99, 0, True)
        for j in range(10):
            a = w0[0] + (w0[2] + .25 - w0[0]) * j / 9; x, y = 150 + 195 * (j % 5), (345, 535)[j // 5]; p = ease_back(min(1, max(0, (t - a) / .25)))
            if p > .05: put(img, bal(BCOL[10 - j], int(84 * p / 2) * 2 + 2, 0.0, str(10 - j)), x, y + 6 * math.sin(t * 4 + j) - 30 * pulse(t, [w0[3], w0[4], w0[5]], .3))
        headline(img, "TEN TO ONE!" if t < w0[3] else "HIP HIP HOORAY!", "You counted all the way down!", YEL, 1); confetti(img, t, w0[5], 1.6, 40, 6, 420); return img
    if t < END_T:                                          # Pip floats up with a big bunch
        q = rng01(t, b, ks[5]); x = 540 + 60 * math.sin((t - b) * 1.1); g_ = 1232 - 230 * q - 10 * math.sin(t * 3); bun(img, t, 200, arms="up", hop=hop_arc(t, [ks[2], ks[5]], .4, 60)); chk(img, t, 900, wing=True, hop=hop_arc(t, [ks[3], ks[5]], .4, 60))
        for j, (dx, dy) in enumerate(((-190, -40), (190, -40), (-100, -150), (100, -150), (0, -30))): bx, by = x + dx + 8 * math.sin(t * 2 + j), g_ - 560 + dy; string(img, bx, by + 100, x + 92, g_ - 215, t); put(img, bal(PLAIN[(j * 3) % 8], 90), bx, by, 4 * math.sin(t * 2 + j))
        pip(img, t, x, .84, ground=int(g_), flip=100, joy=t > ks[5], no_shadow=True, bob_amp=0); rain(img, 99, 0, True); headline(img, "HAPPY NEW YEAR!", "Up, up and away with Pip!", YEL, 1); confetti(img, t, ks[2], 2.4, 60, 8, 460); return img
    hy = hop_arc(t, [END_T, END_T + BAR * .3], .42, 60); z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); pip(img, t, 600, 1.05, lift=hy, flip=wave_flip(t), joy=True); bun(img, t, 270, arms="up", hop=hy); chk(img, t, 920, wing=True, hop=hy); rain(img, 99, 0, True)
    big_word(d, (540, 150), "Bye bye!", int(190 * z), YEL); outlined(d, (540, 330), "Happy New Year!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, END_T, 2.0, 40, 5, 420); return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "square": square, **{THEMES[k]: functools.partial(verse, k) for k in range(3)}}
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

