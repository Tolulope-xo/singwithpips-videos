"""Sing with Pip #77 — "Dino Eggs! Count with Pip!" — original COUNTING song: ten eggs hatch one by one, 1 to 10.
V1 NEST: ten eggs, a hug, 1 + 2 hatch (peekaboo); V2 CANYON: 3 spikes, 4 wobble-crack, 5 stomps, 6 spins; V3 LAGOON: 7 tall neck,
8 tiny, 9 flies; V4 NIGHT: the last sleepy egg, tiptoe, 10 hatches, then all ten are counted again.
NEW EGG TRAY strip: ten numbered eggs that crack open and show each baby. Original rhyme, original tune (A mixolydian, 74 BPM
"jungle stomp": log drums, toms, tuba, kalimba, pan flute, shaker). Pip's sprite is identical to video #1.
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
THEMES = ["nest", "canyon", "lagoon", "night"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (A mixolydian: A-G | D-A | F#m-G | E-A)
M1 = ["Db5", "E5", "A5", "E5", "D5", "G5", "B5"]
M2 = ["A5", "Gb5", "D5", "Gb5", "E5", "A5", "Db6"]
M3 = ["Db6", "A5", "Gb5", "A5", "B5", "G5", "D5"]
M4 = ["E5", "Ab5", "B5", "Ab5", "A5", "Db6", "A5"]
MEL = [M1, M2, M3, M4]
VERSES = [
    ("nest", ["Ten big eggs, all warm and snug,", "Give the nest a gen-tle hug!", "Crack goes one, and crack goes two,", "Ba-by di-nos, peek-a-boo!"]),
    ("canyon", ["Three has spikes a-long its back,", "Four goes wob-ble, wob-ble, crack!", "Five can stomp and shake the ground,", "Num-ber six spins round and round!"]),
    ("lagoon", ["Sev-en has a neck so tall,", "Eight is ti-ny, eight is small,", "Nine has wings to flap and fly,", "Up a-bove us in the sky!"]),
    ("night", ["One more egg is still a-sleep,", "Tip-toe close and take a peep!", "Crack! Here comes our num-ber ten,", "Now let's count them all a-gain!"]),
]
OUTRO = ["Ten small di-nos, stomp with me,", "Stomp, stomp, roar! One, two, and three!"]
TITLE_WORDS = ["Dino", "eggs!", "Count", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL)): add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], M2, "outro", 0)
add_line(19, OUTRO[1], M4, "outro", 1, 2)

def retime_default():
    for i, L in enumerate(LINES):
        L["t"] = L["bar"] * BAR; L["end"] = (L["bar"] + L["span"]) * BAR
        L["syl"] = [L["t"] + k * E * L["span"] for k in range(7)]
        wt, we, k = [], [], 0
        for w, n in L["words"]: wt.append(L["syl"][k]); k += n; we.append(L["t"] + k * E * L["span"] - .05)
        L["wt"], L["we"] = wt, we
retime_default()

SCENES = [("intro", 0, 2), ("nest", 2, 6), ("canyon", 6, 10), ("lagoon", 10, 14), ("night", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E for k in range(5)]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def wend(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def hatch_ts():
    """moment each egg 1..10 opens."""
    return [wi("nest", 2, 2), wi("nest", 2, 6), wi("canyon", 0, 0), wi("canyon", 1, 4), wi("canyon", 2, 0), wi("canyon", 3, 1), wi("lagoon", 0, 0), wi("lagoon", 1, 0), wi("lagoon", 2, 0), wi("night", 2, 0)]
def recount_ts(): a, b = wi("night", 3, 0), wend("night", 3) + .15; return [a + (b - a) * k / 9 for k in range(10)]
def stomp_ts(): return [wi("canyon", 2, 2), wi("canyon", 2, 4), wi("canyon", 2, 6)]
CRACK0 = .42
def outro_beats(): return [wi("outro", 0, 0), wi("outro", 0, 1), wi("outro", 0, 2), wi("outro", 0, 3), wi("outro", 0, 5), wi("outro", 1, 0), wi("outro", 1, 1)]

def sfx_events():
    ev = [(.02, ("creak", 0)), (CRACK0, ("crack", 0)), (CRACK0 + .05, ("tada", 0)), (TITLE_T[-1], ("tada", 1))]
    for k in range(4): ev.append((verse_t(THEMES[k]) + .02, ("whoosh", k)))
    for k, h in enumerate(hatch_ts()): ev += [(h - .03, ("crack", k)), (h + .1, ("ding", k)), (h + .04, ("pop", k % 5))]
    ev += [(wi("nest", 0, 0) + .1 * k, ("pop", k % 5)) for k in range(10)] + [(wi("nest", 1, 5), ("squeak", 0)), (wi("nest", 2, 0), ("crack", 3)), (wi("nest", 2, 4), ("crack", 5)), (wi("nest", 3, 2), ("boing", 1))]
    ev += [(wi("canyon", 0, 2) + .13 * k, ("ding", k)) for k in range(5)] + [(wi("canyon", 1, 2), ("creak", 0)), (wi("canyon", 1, 3), ("creak", 1))] + [(s, ("stomp", 0)) for s in stomp_ts()] + [(wi("canyon", 3, 2), ("up", 0)), (wi("canyon", 3, 5), ("up", 2))]
    ev += [(wi("lagoon", 0, 3), ("stretch", 0)), (wi("lagoon", 1, 2), ("squeak", 0)), (wi("lagoon", 1, 5), ("squeak", 1)), (wi("lagoon", 2, 4), ("flap", 0)), (wi("lagoon", 2, 4) + .3, ("flap", 0)), (wi("lagoon", 2, 6), ("flap", 0)), (wi("lagoon", 3, 0), ("up", 1)), (wi("lagoon", 3, 5), ("ding", 3))]
    ev += [(wi("night", 0, 5), ("snore", 0))] + [(wi("night", 1, 0) + .33 * k, ("tip", k)) for k in range(5)] + [(wi("night", 2, 5), ("tada", 2))] + [(r, ("ding", k)) for k, r in enumerate(recount_ts())]
    ev += [(s, ("stomp", 0)) for s in outro_beats()] + [(wi("outro", 1, 2), ("roar", 0)), (wi("outro", 1, 3), ("clap", 0)), (wi("outro", 1, 4), ("clap", 0)), (wi("outro", 1, 6), ("clap", 0)), (wi("outro", 1, 6) + .3, ("tada", 0)), (21 * BAR, ("tada", 1))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 4; S16 = Q / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def noise(d, lo, hi, seed=0):
        m = int(d * SR); X = np.fft.rfft(np.random.default_rng(seed).standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR)
        X *= np.exp(-np.maximum(0, lo - f) / (lo * 0.2)) * np.exp(-np.maximum(0, f - hi) / (hi * 0.2))
        y = np.fft.irfft(X, m); return y / (np.abs(y).max() + 1e-9)
    @functools.lru_cache(None)
    def tuba(m, d=.42):
        t = T(d); ph = 2 * np.pi * midi_f(m) * t; return sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 8)) * np.minimum(1, t / .025) * np.clip((d - t) / .08, 0, 1) * np.exp(-t * 1.5)
    @functools.lru_cache(None)
    def kalimba(m, d=.8):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .22 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30) + .12 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5.5) * np.minimum(1, t / .002)
    @functools.lru_cache(None)
    def logd(m):
        t = T(.26); f = midi_f(m); return (np.sin(2 * np.pi * np.cumsum(f * (1 + .06 * np.exp(-t * 80))) / SR) + .4 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 45)) * np.exp(-t * 17)
    @functools.lru_cache(None)
    def tom(f0, d=.45):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + .7 * np.exp(-t * 28))) / SR) * np.exp(-t * 8) + noise(d, 200, 1400, 9) * np.exp(-t * 60) * .3
    @functools.lru_cache(None)
    def shaker(): t = T(.09); return noise(.09, 5000, 11000, 3) * np.sin(np.pi * t / .09)
    @functools.lru_cache(None)
    def flute(m, d):
        t = T(d); f = midi_f(m) * (1 + .004 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / .2)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .1 * noise(d, 900, 4000, 5)) * np.minimum(1, t / .05) * np.clip((d - t) / .08, 0, 1)
    @functools.lru_cache(None)
    def pad(m, d):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) + .3 * np.sin(4 * np.pi * f * t)) * np.sin(np.pi * t / d) ** .6
    @functools.lru_cache(None)
    def clap():
        t = T(.16); return noise(.16, 900, 4500, 61) * (np.exp(-t * 40) + .6 * np.exp(-np.abs(t - .018) * 200))
    def slide(d, f0, f1):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"A": (57, 61, 64), "G": (55, 59, 62), "D": (57, 62, 66), "Gbm": (57, 61, 66), "E": (56, 59, 64)}
    ROOT = {"A": 45, "G": 43, "D": 38, "Gbm": 42, "E": 40}
    V = [["A", "G"], ["D", "A"], ["Gbm", "G"], ["E", "A"]]
    bars = [["A", "G"], ["E", "E"]] + V * 4 + [["D", "A"], ["Gbm", "G"], ["E", "E"], ["A"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((57, 61, 64, 69, 73, 76, 81)): add(kalimba(m + 12, 1.6), t0 + j * .07, .12)
            add(tuba(33, 1.2), t0, .3); add(tom(80), t0, .4)
            for m in (69, 73, 76): add(flute(m, 1.6), t0, .04)
            continue
        quiet = vi == 3 and role in (0, 1); airy = vi == 2 and role in (0, 2, 3); heavy = vi == 1 or b >= 18
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half
            if quiet:                                   # tiptoe: plucked low kalimba + soft pad
                for m in cv: add(pad(m + 12, half), h0, .022)
                for k in range(4): add(kalimba((r + 12, cv[1], cv[2], cv[1])[k] + 12, .3), h0 + k * Q / 2, .1)
                continue
            add(tuba(r), h0, .22); add(tuba(r + 7 if r < 43 else r - 5, .34), h0 + Q, .17)
            if airy:
                for m in cv: add(pad(m + 12, half), h0, .025)
                for k in range(8): add(kalimba(cv[(0, 1, 2, 1, 2, 0, 2, 1)[k]] + (24 if k in (2, 5, 6) else 12), .6), h0 + k * S16, .06)
            else:
                for k, i in ((0, 0), (1.5, 1), (3, 2), (4, 1), (5.5, 2), (7, 0)): add(logd(cv[i] + 12), h0 + k * S16, .12); add(logd(cv[(i + 1) % 3] + 12), h0 + k * S16, .06)
        if quiet:
            for k in range(8): add(shaker(), t0 + k * Q / 2, .02)
        else:
            for k in range(16): add(shaker(), t0 + k * S16, .05 if k % 4 == 2 else .025)
            for s, f0, g in ((0, 82, .34), (3, 120, .12), (6, 120, .16), (8, 82, .3), (11, 150, .12), (12, 120, .16), (14, 150, .14)):
                if heavy or s in (0, 8, 6, 14): add(tom(f0), t0 + s * S16, g * (1 if heavy else .7))
            if vi == 0 or b in (0, 1, 18, 19, 20): add(clap(), t0 + Q, .1); add(clap(), t0 + 3 * Q, .1)
        if role in (1, 3) or b in (0, 1, 18, 20):     # pan-flute answer
            cv = CH[chs[-1]]
            for s, m in ((3, cv[1] + 24), (3.33, cv[2] + 24), (3.66, cv[1] + 24)): add(flute(m, Q * .3), t0 + s * Q, .035)
        if role == 3 or b == 1:
            for j in range(6): add(tom(90 + 18 * j, .25), t0 + BAR - (6 - j) * S16, .1 + .02 * j)
    for L in LINES:
        for k, m in enumerate(L["mel"]): add(kalimba(N[m]), L["bar"] * BAR + k * E * L["span"], .22 if with_lead else .08)
    for k, m in enumerate(("A5", "Db6", "E6", "D6", "A6")): add(kalimba(N[m]), TITLE_T[k] + .02, .1)
    SC = [69, 71, 73, 74, 76, 78, 79, 81, 83, 85]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.55); add(noise(.55, 350, 3200, 20 + a) * np.sin(np.pi * t / .55) ** 2, st, .08)
        elif kind == "crack":
            for j, (dt, g) in enumerate(((0, .22), (.035, .14), (.075, .17), (.12, .08))): t = T(.05); add(noise(.05, 1800, 8000, 40 + j + a) * np.exp(-t * 90), st + dt, g)
        elif kind == "creak": t = T(.3); f = 300 + 60 * a + 90 * np.sin(2 * np.pi * 9 * t); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .3), st, .07)
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "stomp": add(tom(58, .6), st, .55); t = T(.3); add(noise(.3, 90, 500, 77) * np.exp(-t * 14), st, .2)
        elif kind == "roar": t = T(.95); f = 170 + 60 * np.sin(np.pi * t / .95) + 9 * np.sin(2 * np.pi * 27 * t); ph = 2 * np.pi * np.cumsum(f) / SR; add(sum(np.sin(k * ph) / k for k in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * 27 * t)) * np.sin(np.pi * t / .95) ** .7, st, .09)
        elif kind == "clap": add(clap(), st, .3); add(tom(120, .3), st, .2)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .07)
        elif kind == "squeak": add(slide(.13, 900 + 200 * a, 1700 + 200 * a), st, .05); add(slide(.1, 1200, 1900), st + .16, .04)
        elif kind == "stretch": add(slide(1.0, 220, 880), st, .06)
        elif kind == "flap": t = T(.22); add(noise(.22, 250, 1200, 15) * np.sin(np.pi * t / .22) ** 2, st, .14)
        elif kind == "snore": add(slide(.6, 150, 230), st, .05); add(slide(.6, 900, 500), st + .7, .03)
        elif kind == "tip": add(kalimba(81 + (0, 2, 4, 7, 9)[a % 5], .2), st, .07)
        elif kind == "up": add(slide(.45, 380 + 40 * a, 1100 + 80 * a), st, .045)
        elif kind == "ding": add(kalimba(SC[a % 10] + 12, 1.0), st, .13)
        elif kind == "tada":
            for j, m in enumerate((69, 73, 76, 81, 85)): add(kalimba(m + 12, 1.2), st + j * .05, .09)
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
@functools.lru_cache(None)
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0, pose=None, expr=None):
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
        if mouth:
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


# ---------------------------------------------------------------- the ten baby dinos (original designs)
#        kind     body             accent
DINO = {1: ("rex", (104, 200, 104), (60, 150, 80)), 2: ("trike", (255, 140, 172), (255, 205, 90)), 3: ("stego", (255, 158, 72), (130, 92, 220)), 4: ("anky", (66, 192, 188), (255, 214, 80)),
        5: ("rex", (86, 140, 245), (46, 84, 190)), 6: ("para", (255, 206, 66), (236, 84, 76)), 7: ("long", (168, 136, 248), (112, 84, 206)), 8: ("tiny", (255, 112, 100), (255, 200, 120)),
        9: ("ptero", (222, 112, 206), (255, 196, 80)), 10: ("star", (250, 246, 255), (255, 120, 170))}
DW, DH, DCX = 560, 580, 280
RAINB = [(255, 100, 100), (255, 170, 60), (255, 222, 70), (100, 210, 120), (90, 170, 255), (180, 130, 245)]
def dino_draw(d, s, n, mouth, blink, tail, flap, spikes=5):
    kind, c, ac = DINO[n]; dk = darker(c, 34); lt_ = blend(c, (255, 255, 246), .68); cx = DCX; by, hy = 432, 250; E_ = lambda x, y, rx, ry, col: ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)
    if tail:
        poly(d, s, bez((cx + 40, 500), (cx + 170, 530), (cx + 210, 470), (cx + 222, 380)) + bez((cx + 222, 380), (cx + 170, 440), (cx + 120, 420), (cx + 60, 390)), fill=dk)
        if kind == "anky": E_(cx + 220, 376, 36, 32, ac)
    if kind == "ptero":
        for sg in (-1, 1):
            up = -150 * flap; poly(d, s, [(cx + sg * 50, 360), (cx + sg * 150, 330 + up * .55), (cx + sg * 268, 372 + up), (cx + sg * 206, 424 + up * .5), (cx + sg * 170, 412 + up * .4), (cx + sg * 130, 470 + up * .2), (cx + sg * 56, 480)], fill=dk)
            line(d, s, [(cx + sg * 50, 360), (cx + sg * 150, 330 + up * .55), (cx + sg * 268, 372 + up)], c, 26); E_(cx + sg * 150, 330 + up * .55, 13, 13, c)
        poly(d, s, [(cx + 10, 190), (cx + 150, 84), (cx + 90, 230)], fill=ac)
    if kind in ("stego", "star"):                        # plates over the head and down the sides
        for k in range(7):
            if kind == "stego" and k >= spikes + 2: continue
            a = math.radians(-172 + k * 27.3); px, py = cx + 112 * math.cos(a), hy + 4 + 98 * math.sin(a); ux, uy = math.cos(a), math.sin(a); z = 58 if 1 < k < 5 else 46
            poly(d, s, [(px - uy * 32, py + ux * 32), (px + ux * z, py + uy * z), (px + uy * 32, py - ux * 32)], fill=ac if kind == "stego" else RAINB[k % 6])
    if kind == "trike":
        for k in range(9): a = math.radians(-200 + k * 27.5); E_(cx + 136 * math.cos(a), hy - 12 + 118 * math.sin(a), 24, 24, ac)
        E_(cx, hy - 12, 142, 124, dk)
    if kind == "para": poly(d, s, bez((cx - 30, 170), (cx + 40, 90), (cx + 130, 60), (cx + 190, 74)) + bez((cx + 190, 74), (cx + 176, 140), (cx + 120, 190), (cx + 70, 220)), fill=ac)
    if kind == "anky":
        for k in range(7): a = math.radians(-180 + k * 30); E_(cx + 108 * math.cos(a), hy + 94 * math.sin(a), 22, 22, ac)
    for sg in (-1, 1):                                   # feet, arms
        E_(cx + sg * 52, 540, 48, 26, dk); [E_(cx + sg * 52 + j * 24, 550, 9, 8, (255, 250, 230)) for j in (-1, 0, 1)]
        if kind != "ptero": line(d, s, [(cx + sg * 82, 392), (cx + sg * (120 if mouth else 112), 372 if mouth else 430)], dk, 34); E_(cx + sg * (120 if mouth else 112), 372 if mouth else 430, 17, 17, dk)
    E_(cx, by, 102, 112, c); E_(cx, by + 14, 70, 88, lt_)
    for k in range(3): d.arc([(cx - 60) * s, (by - 20 + k * 34) * s, (cx + 60) * s, (by + 18 + k * 34) * s], 30, 150, fill=blend(c, lt_, .55), width=int(6 * s))
    E_(cx, hy, 116, 102, c)
    if n == 5:
        for sg in (-1, 1): [poly(d, s, [(cx + sg * 114, hy - 30 + k * 34), (cx + sg * 72, hy - 22 + k * 34), (cx + sg * 113, hy - 8 + k * 34)], fill=ac) for k in range(2)]
        poly(d, s, [(cx - 24, hy - 100), (cx + 24, hy - 100), (cx, hy - 58)], fill=ac)
    if n == 1: [E_(cx + x, hy + y, r, r * .8, ac) for x, y, r in ((-62, -66, 15), (-24, -82, 11), (66, -62, 13))]
    if kind == "tiny": [line(d, s, [(cx, hy - 96), (cx + j * 26, hy - 134)], ac, 13) for j in (-1, 0, 1)]
    if kind == "star": poly(d, s, star_pts(cx, by + 10, 46, .5), fill=GOLD)
    if kind == "ptero": poly(d, s, [(cx - 52, hy + 22), (cx + 52, hy + 22), (cx, hy + 116)], fill=ac)
    else: E_(cx, hy + 42, 78, 52, lt_); [E_(cx + sg * 20, hy + 14, 6, 5, dk) for sg in (-1, 1)]
    for sg in (-1, 1):
        ex = cx + sg * 54
        if blink: d.arc([(ex - 24) * s, (hy - 32) * s, (ex + 24) * s, (hy + 10) * s], 20, 160, fill=INK, width=int(8 * s))
        else: E_(ex, hy - 14, 29, 33, WHITE); E_(ex + (-4 * sg), hy - 11, 20, 25, INK); E_(ex + 4 - 4 * sg, hy - 21, 8, 9, WHITE)
        E_(cx + sg * 88, hy + 30, 17, 11, (255, 130, 150))
    if kind == "trike":
        for sg in (-1, 1): poly(d, s, [(cx + sg * 34, hy - 72), (cx + sg * 72, hy - 58), (cx + sg * 78, hy - 142)], fill=(255, 250, 230))
        poly(d, s, [(cx - 16, hy + 22), (cx + 16, hy + 22), (cx, hy - 16)], fill=(255, 250, 230))
    if kind == "ptero":
        if mouth: E_(cx, hy + 52, 20, 22, (170, 40, 60))
        else: line(d, s, [(cx - 34, hy + 40), (cx, hy + 50), (cx + 34, hy + 40)], darker(ac, 60), 5)
    elif mouth:
        poly(d, s, seg_poly((cx - 44, hy - 4, cx + 44, hy + 90), 0, 180), fill=(170, 40, 60)); E_(cx, hy + 76, 24, 11, (255, 120, 140))
        if kind == "rex": [poly(d, s, [(cx + x - 10, hy + 43), (cx + x + 10, hy + 43), (cx + x, hy + 58)], fill=WHITE) for x in (-26, 0, 26)]
    else: d.arc([(cx - 34) * s, (hy + 14) * s, (cx + 34) * s, (hy + 66) * s], 15, 165, fill=INK, width=int(6 * s))
@functools.lru_cache(maxsize=400)
def dino_img(n, mouth=False, blink=False, tail=True, flap=0, spikes=5): return aa_layer((DW, DH), lambda d, s: dino_draw(d, s, n, mouth, blink, tail, flap / 4, spikes))
def draw_dino(img, t, n, x, g, k=.8, mouth=None, blink=None, tail=True, flap=0, spikes=5, lift=0, ang=0, sx=1.0, sway=3, mirror=False, sh=True, bob=8):
    if k <= .03: return
    beat, ph = beat_info(t + n * .13); b = abs(math.sin(math.pi * ph)) * bob * k; lo = last_onset(t); m = (lo is not None and t - lo < .16) if mouth is None else mouth
    bl = ((t + n * .7) % 3.3) < .12 if blink is None else blink
    if sh: shadow(img, x, g, 250 * k, max(.3, 1 - lift / 500))
    spr = dino_img(n, m, bl, tail, flap, spikes)
    if mirror ^ (sx < 0): spr = ImageOps.mirror(spr)
    spr = spr.resize((max(4, int(DW * k * abs(sx))), max(4, int(DH * k))), Image.LANCZOS); a = ang + sway * math.sin(math.pi * beat)
    r = spr.rotate(a, resample=Image.BICUBIC, expand=True); comp(img, r, x - r.width / 2, g + 18 * k - b - lift - DH * k / 2 - r.height / 2)
@functools.lru_cache(maxsize=24)
def long_img(nk, mouth=False, blink=False):
    """dino 7 with a stretching neck: nk 0..20 -> head height; canvas 620 x 1000, feet on 980."""
    _, c, ac = DINO[7]; lt_ = blend(c, (255, 255, 246), .68); hx, hy = 340, 690 - nk * 28
    def f(d, s):
        E_ = lambda x, y, rx, ry, col: ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col); poly(d, s, bez((330, 930), (480, 960), (560, 920), (600, 800)) + bez((600, 800), (520, 870), (440, 850), (360, 800)), fill=darker(c, 34))
        for x in (190, 390): d.rounded_rectangle([(x - 40) * s, 860 * s, (x + 40) * s, 985 * s], 34 * s, fill=darker(c, 34))
        E_(290, 848, 170, 112, c); pts = bez((300, 860), (230, 800 - nk * 8), (400, hy + 180), (hx - 10, hy + 20), 30); line(d, s, pts, c, 96); [E_(x, y, 48, 48, c) for x, y in pts]
        for x in (230, 330): d.rounded_rectangle([(x - 40) * s, 870 * s, (x + 40) * s, 990 * s], 34 * s, fill=c); [E_(x + j * 22, 980, 9, 8, (255, 250, 230)) for j in (-1, 0, 1)]
        for k in range(2, 28, 5): E_(pts[k][0] - 16, pts[k][1], 13, 11, ac)
        for x, y in ((200, 810), (250, 780), (370, 810), (180, 870)): E_(x, y, 18, 14, ac)
        for sg in (-1, 1): line(d, s, [(hx + sg * 30, hy - 60), (hx + sg * 40, hy - 100)], ac, 14); E_(hx + sg * 40, hy - 102, 14, 14, ac)
        E_(hx, hy, 98, 82, c); E_(hx, hy + 34, 66, 42, lt_)
        for sg in (-1, 1):
            ex = hx + sg * 46
            if blink: d.arc([(ex - 20) * s, (hy - 28) * s, (ex + 20) * s, (hy + 6) * s], 20, 160, fill=INK, width=int(7 * s))
            else: E_(ex, hy - 14, 25, 28, WHITE); E_(ex - 3 * sg, hy - 11, 17, 21, INK); E_(ex + 3, hy - 20, 7, 8, WHITE)
            E_(hx + sg * 74, hy + 24, 15, 10, (255, 130, 150)); E_(hx + sg * 16, hy + 14, 5, 4, darker(c, 40))
        if mouth: poly(d, s, seg_poly((hx - 34, hy, hx + 34, hy + 72), 0, 180), fill=(170, 40, 60))
        else: d.arc([(hx - 28) * s, (hy + 12) * s, (hx + 28) * s, (hy + 56) * s], 15, 165, fill=INK, width=int(6 * s))
    return aa_layer((620, 1000), f)

# ---------------------------------------------------------------- eggs (300 x 380 canvas)
EW, EH = 300, 380
def egg_pts(m=6):
    out = []
    for j in range(80):
        a = 2 * math.pi * j / 80; y = -math.cos(a); w = (EW / 2 - m) * math.sin(a) * (1 + .13 * y); out.append((EW / 2 + w * .93, EH / 2 + y * (EH / 2 - m)))
    return out
ZIG = [(0, 196), (38, 170), (76, 208), (114, 172), (150, 206), (188, 168), (226, 210), (262, 174), (300, 200)]
@functools.lru_cache(None)
def egg_img(n, crack=0, face=None, part=None):
    kind, c, ac = DINO[n]; base = blend(c, (255, 253, 244), .72) if n != 10 else (255, 246, 214); spot = blend(c, base, .25) if n != 10 else GOLD
    def f(d, s):
        poly(d, s, egg_pts(2), fill=darker(base, 52)); P = [(EW / 2 + (x - EW / 2) * .955 - 4, EH / 2 + (y - EH / 2) * .96 - 4) for x, y in egg_pts(2)]; poly(d, s, P, fill=base)
        for k, (x, y, r) in enumerate(((78, 118, 26), (200, 84, 20), (228, 178, 28), (70, 262, 24), (164, 316, 26), (236, 276, 18), (128, 60, 13))):
            if n == 10: poly(d, s, star_pts(x, y, r * 1.25, .5), fill=RAINB[k % 6])
            elif n % 3 == 0: line(d, s, [(x - r, y), (x + r, y)], spot, r * .7)
            else: ell(d, s, (x - r, y - r * .9, x + r, y + r * .9), fill=spot)
        ell(d, s, (84, 34, 118, 78), fill=lighter(base, 26))
        if crack: line(d, s, ZIG[(3, 2, 0)[min(crack, 3) - 1]:(6, 7, 9)[min(crack, 3) - 1]], (96, 70, 80), 8)
        if face == "sleep":
            for sg in (-1, 1): d.arc([(150 + sg * 48 - 22) * s, 206 * s, (150 + sg * 48 + 22) * s, 236 * s], 20, 160, fill=INK, width=int(7 * s)); ell(d, s, (150 + sg * 80 - 15, 240, 150 + sg * 80 + 15, 258), fill=(255, 150, 165))
            d.arc([132 * s, 236 * s, 168 * s, 262 * s], 20, 160, fill=INK, width=int(6 * s))
    im = aa_layer((EW, EH), f)
    if part:
        pts = ZIG + ([(300, 380), (0, 380)] if part == "bot" else [(300, 0), (0, 0)]); m = aa_layer((EW, EH), lambda d, s: poly(d, s, pts, fill=WHITE)); im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), m.getchannel("A")))
    return im
def put_egg(img, n, x, g, k=1.0, ang=0, crack=0, face=None, part=None, hop=0, sh=True):
    if sh: shadow(img, x, g, 230 * k)
    e = cached_scaled("egg", egg_img, (n, crack, face, part), k)
    if ang:                               # rock around the bottom of the egg
        a = math.radians(ang); r = e.height / 2 - 20 * k; r2 = e.rotate(-ang, resample=Image.BICUBIC, expand=True); comp(img, r2, x + r * math.sin(a) - r2.width / 2, g - 20 * k - r * math.cos(a) - hop - r2.height / 2)
    else: comp(img, e, x - e.width / 2, g - e.height - hop)
def lid(img, t, t0, n, x, g, k):
    q = (t - t0) / .8
    if 0 <= q < 1: e = cached_scaled("egg", egg_img, (n, 0, None, "top"), k); sg = 1 if n % 2 or n == 4 else -1; put(img, e, x + sg * 330 * q, g - EH * k / 2 - 620 * q + 900 * q * q, -sg * 320 * q)
def shards(img, t, t0, x, y, col=(255, 250, 230), n=12, r=1.0):
    q = (t - t0) / .7
    if not 0 <= q < 1: return
    d = ImageDraw.Draw(img); rg = random.Random(int(x))
    for k in range(n): a = rg.uniform(-math.pi, 0); v = rg.uniform(180, 420) * r; px, py = x + math.cos(a) * v * q, y + math.sin(a) * v * q + 420 * q * q; z = 17 * (1 - q * .5); b = q * 9 + k; d.polygon([(px + z * math.cos(b), py + z * math.sin(b)), (px + z * math.cos(b + 2), py + z * math.sin(b + 2)), (px + z * math.cos(b + 4.2), py + z * math.sin(b + 4.2))], fill=col)
def hatch(img, t, t0, n, x, g, k=1.0, wob=(), duck=0.0, mouth=None):
    """egg n: rocks, cracks, opens at t0 and the baby pops up inside the shell. duck 0..1 hides it again."""
    if t < t0:
        a = 3 * math.sin(t * 7 + n)
        for w in wob:
            if w <= t < w + .5: a += 17 * math.sin((t - w) * 4 * math.pi) * (1 - (t - w))
        cr = 0 if t < t0 - 1.0 else (1 if t < t0 - .55 else 2 if t < t0 - .2 else 3); put_egg(img, n, x, g, k, a, cr); return
    q = ease_back(min(1, (t - t0) / .32)); shadow(img, x, g, 230 * k); s = k * .66; off = 250 * k * (1 - q) + 200 * k * duck
    lay = Image.new("RGBA", (int(700 * k), int(900 * k)), (0, 0, 0, 0)); draw_dino(lay, t, n, 350 * k, 850 * k - 60 * k + off, s, mouth=mouth, tail=False, sh=False, sway=3)
    ImageDraw.Draw(lay).rectangle([0, 850 * k - 40 * k, 700 * k, 900 * k], fill=(0, 0, 0, 0)); comp(img, lay, x - 350 * k, g - 850 * k); put_egg(img, n, x, g, k, part="bot", sh=False)
    lid(img, t, t0, n, x, g, k); shards(img, t, t0, x, g - EH * k / 2); glows(img, [(x, g - 260 * k, 330 * k, (255, 250, 200), 150 * max(0, 1 - (t - t0) / .5))])
def num_pop(img, t, t0, n, x, y, size=230, dur=1.5):
    if not t0 <= t < t0 + dur: return
    q = t - t0; z = ease_back(min(1, q / .3)) * (1 - _sm((q - dur + .25) / .25)); d = ImageDraw.Draw(img); fs = int(size * z)
    if fs > 12: outlined(d, (x, y), str(n), font(fs, True), DINO[n][1] if n != 10 else YEL, stroke=WHITE, sw=20, anchor="mm"); outlined(d, (x, y), str(n), font(fs, True), DINO[n][1] if n != 10 else YEL, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- places
def _up(fn, base): img = base.convert("RGBA"); img.alpha_composite(aa_layer((W, H), fn, 2)); return img
def fern(d, s, x, y, k, col, lean=0):
    for a in range(-75, 90, 30):
        r = math.radians(a + lean); L = 230 * k * (1 - abs(a) / 300); tx, ty = x + L * math.sin(r), y - L * math.cos(r) + abs(a) * .6 * k; mx, my = (x + tx) / 2, (y + ty) / 2 - 30 * k; nx, ny = math.cos(r) * 24 * k, math.sin(r) * 24 * k
        poly(d, s, [(x, y), (mx - nx, my - ny), (tx, ty), (mx + nx, my + ny)], fill=col); line(d, s, [(x, y), (mx, my), (tx, ty)], lighter(col, 26), 4 * k)
def palm(d, s, x, g, h, col, trunk=(168, 116, 78), lean=40):
    pts = bez((x, g), (x + lean * .2, g - h * .4), (x + lean, g - h * .7), (x + lean, g - h)); 
    for k in range(len(pts) - 1): line(d, s, [pts[k], pts[k + 1]], trunk if k % 4 else darker(trunk, 25), 40 - k * .6)
    tx, ty = pts[-1]
    for a in (-160, -125, -52, -20, 10, 190):
        r = math.radians(a); ex, ey = tx + 210 * math.cos(r), ty + 130 * math.sin(r) + 70; poly(d, s, bez((tx, ty), (tx + 90 * math.cos(r), ty + 150 * math.sin(r) - 40), (ex, ey - 80), (ex, ey), 12) + bez((ex, ey), (ex - 40 * math.cos(r), ey - 40), (tx + 80 * math.cos(r), ty + 70 * math.sin(r) + 20), (tx, ty + 16), 12), fill=col)
@functools.lru_cache(None)
def bg(th):
    rg = random.Random(7)
    if th == "nest":
        def f(d, s):
            for k in range(9): a = .25 + k * .27; poly(d, s, [(900, 380), (900 + 2000 * math.cos(a + .6), 380 + 2000 * math.sin(a + .6)), (900 + 2000 * math.cos(a + .7), 380 + 2000 * math.sin(a + .7))], fill=(214, 246, 170))
            for x, y, r in ((-40, 760, 260), (260, 700, 190), (820, 720, 230), (1100, 800, 260), (560, 780, 210)): ell(d, s, (x - r, y - r * .8, x + r, y + r), fill=(120, 206, 130))
            ell(d, s, (-300, 960, 700, 1500), fill=(92, 188, 108)); ell(d, s, (400, 980, 1400, 1500), fill=(80, 176, 100)); d.rectangle([0, 1200 * s, W * s, H * s], fill=(80, 176, 100))
            palm(d, s, 60, 1130, 560, (46, 150, 92)); palm(d, s, 1010, 1120, 620, (40, 140, 88), lean=-50)
            for x, y, k in ((40, 1180, 1.0), (1050, 1190, 1.1), (300, 1090, .6), (800, 1080, .6)): fern(d, s, x, y, k, (56, 164, 96))
            for k in range(16): x, y = rg.uniform(20, 1060), rg.uniform(1520, 1890); fern(d, s, x, y, .32, (62, 156, 90))
        return _up(f, vgrad((150, 226, 214), (230, 250, 190)))
    if th == "canyon":
        def f(d, s):
            poly(d, s, [(300, 1120), (490, 620), (600, 620), (820, 1120)], fill=(176, 86, 92)); poly(d, s, [(490, 620), (600, 620), (622, 690), (580, 668), (548, 730), (516, 664), (470, 690)], fill=(255, 196, 80)); ell(d, s, (486, 604, 604, 638), fill=(255, 226, 130))
            for sg in (-1, 1): ell(d, s, (546 + sg * 50 - 15, 830, 546 + sg * 50 + 15, 868), fill=INK)
            d.arc([510 * s, 850 * s, 582 * s, 906 * s], 15, 165, fill=INK, width=8 * s)
            for x, w, h in ((-60, 260, 480), (900, 300, 520), (170, 130, 300), (820, 120, 280)): 
                for j in range(5): d.rounded_rectangle([(x - 6 * (j % 2)) * s, (1140 - h + j * h / 5) * s, (x + w + 6 * (j % 2)) * s, (1140 - h + (j + 1) * h / 5 + 8) * s], 16 * s, fill=((222, 122, 82), (238, 146, 96))[j % 2])
            ell(d, s, (-300, 1040, 760, 1500), fill=(246, 190, 122)); ell(d, s, (380, 1060, 1400, 1500), fill=(240, 178, 108)); d.rectangle([0, 1220 * s, W * s, H * s], fill=(240, 178, 108))
            for k in range(26): x, y, r = rg.uniform(0, W), rg.uniform(1300, 1890), rg.uniform(8, 26); ell(d, s, (x - r, y - r * .5, x + r, y + r * .5), fill=(222, 152, 86))
            for x, y in ((70, 1180), (1010, 1190)): d.rounded_rectangle([(x - 22) * s, (y - 150) * s, (x + 22) * s, y * s], 22 * s, fill=(90, 176, 120)); d.rounded_rectangle([(x + 12) * s, (y - 100) * s, (x + 60) * s, (y - 72) * s], 14 * s, fill=(90, 176, 120)); d.rounded_rectangle([(x + 36) * s, (y - 140) * s, (x + 62) * s, (y - 72) * s], 13 * s, fill=(90, 176, 120))
        return _up(f, vgrad((255, 150, 120), (255, 226, 160)))
    if th == "lagoon":
        def f(d, s):
            for x, y, z in ((170, 540, 1.0), (900, 620, 1.1), (560, 470, .7)): cloud(d, x * s, y * s, z * s)
            poly(d, s, [(-60, 980), (130, 760), (330, 980)], fill=(120, 170, 220)); poly(d, s, [(700, 980), (930, 700), (1160, 980)], fill=(110, 160, 214))
            d.rectangle([0, 970 * s, W * s, 1200 * s], fill=(50, 190, 214))
            for k in range(26): x, y = rg.uniform(0, W), rg.uniform(985, 1120); d.rounded_rectangle([x * s, y * s, (x + rg.uniform(40, 130)) * s, (y + 8) * s], 4 * s, fill=(130, 226, 236))
            ell(d, s, (-200, 1120, 1300, 1700), fill=(255, 232, 170)); d.rectangle([0, 1400 * s, W * s, H * s], fill=(255, 226, 156))
            palm(d, s, 40, 1200, 620, (60, 180, 120)); palm(d, s, 1060, 1210, 560, (52, 170, 112), lean=-60)
            for k in range(22): x, y, r = rg.uniform(20, 1060), rg.uniform(1540, 1890), rg.uniform(8, 16); poly(d, s, star_pts(x, y, r * 1.6, .5, k), fill=(255, 190, 140)) if k % 3 == 0 else ell(d, s, (x - r, y - r * .7, x + r, y + r * .7), fill=(240, 204, 128))
        return _up(f, vgrad((70, 176, 250), (206, 244, 255)))
    if th == "night":
        def f(d, s):
            stars_field(d, 120, (0, 0, W * s, 900 * s), 5, 4 * s)
            for x, h in ((-30, 620), (180, 480), (800, 520), (980, 660)): ell(d, s, (x - 30, 1130 - h, x + 190, 1200), fill=(54, 52, 124))
            ell(d, s, (-300, 1000, 760, 1500), fill=(62, 72, 150)); ell(d, s, (380, 1020, 1400, 1500), fill=(54, 64, 140)); d.rectangle([0, 1220 * s, W * s, H * s], fill=(54, 64, 140))
            for x, y, k, c in ((110, 1190, 1.2, (255, 130, 190)), (980, 1180, 1.4, (120, 230, 230)), (240, 1130, .7, (255, 210, 110)), (850, 1120, .8, (190, 150, 255))):
                d.rounded_rectangle([(x - 18 * k) * s, (y - 100 * k) * s, (x + 18 * k) * s, y * s], 14 * k * s, fill=(236, 232, 255)); poly(d, s, seg_poly((x - 80 * k, y - 190 * k, x + 80 * k, y - 20 * k), 180, 360), fill=c); [ell(d, s, (x + a * k - 12 * k, y - 150 * k + b * k, x + a * k + 12 * k, y - 130 * k + b * k), fill=WHITE) for a, b in ((-38, 14), (6, -14), (42, 18))]
            for k in range(14): fern(d, s, rg.uniform(20, 1060), rg.uniform(1540, 1890), .36, (70, 84, 168))
        return _up(f, vgrad((34, 26, 92), (112, 84, 180)))
    def f(d, s):                             # rainbow meadow (intro / outro / big count)
        for k, c in enumerate(RAINB): r = 760 - k * 48; ell(d, s, (540 - r, 1180 - r, 540 + r, 1180 + r), fill=blend(c, (255, 255, 255), .35))
        ell(d, s, (540 - 472, 1180 - 472, 540 + 472, 1180 + 472), fill=(206, 240, 255))
        for x, y, z in ((110, 1000, 1.2), (960, 1000, 1.2)): cloud(d, x * s, y * s, z * s)
        ell(d, s, (-300, 1010, 760, 1500), fill=(150, 216, 96)); ell(d, s, (380, 1030, 1400, 1500), fill=(136, 206, 88)); d.rectangle([0, 1200 * s, W * s, H * s], fill=(136, 206, 88))
        for k in range(30):
            x, y = rg.uniform(20, 1060), rg.uniform(1530, 1890); [ell(d, s, (x + 11 * math.cos(j * 1.257) - 8, y + 11 * math.sin(j * 1.257) - 8, x + 11 * math.cos(j * 1.257) + 8, y + 11 * math.sin(j * 1.257) + 8), fill=(WHITE, (255, 170, 200), (255, 226, 110))[k % 3]) for j in range(5)]; ell(d, s, (x - 6, y - 6, x + 6, y + 6), fill=GOLD)
    return _up(f, vgrad((96, 190, 255), (206, 240, 255)))
def nest_back(d, x, y, w): d.ellipse([x - w, y - 70, x + w, y + 70], fill=(126, 82, 50))
@functools.lru_cache(None)
def nest_front(w=440):
    def f(d, s):
        rg = random.Random(3); poly(d, s, seg_poly((20, -110, 2 * w - 20, 170), 0, 180), fill=(176, 122, 70))
        for k in range(120): a = rg.uniform(.02, .98) * math.pi; r = rg.uniform(.72, 1.0); x, y = w - (w - 26) * math.cos(a) * r, 30 + 132 * math.sin(a) * r; an = rg.uniform(-.45, .45); L = rg.uniform(40, 80); line(d, s, [(x - L * math.cos(an), y - L * math.sin(an)), (x + L * math.cos(an), y + L * math.sin(an))], rg.choice(((214, 160, 92), (236, 190, 116), (150, 100, 58), (196, 140, 80))), 9)
    return aa_layer((2 * w, 200), f)

# ---------------------------------------------------------------- EGG TRAY strip: ten numbered eggs crack open
@functools.lru_cache(None)
def tray_img(n, opened):
    im = Image.new("RGBA", (220, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if opened:
        s = dino_img(n, True, False, False).resize((int(DW * .5), int(DH * .5)), Image.LANCZOS); im.alpha_composite(s.crop((30, 0, 250, 240)), (0, 14 if n != 7 else 20)); e = egg_img(n, 0, None, "bot").resize((190, 241), Image.LANCZOS); im.alpha_composite(e, (15, 55)); col = DINO[n][1] if n != 10 else YEL
    else:
        e = egg_img(n).convert("L"); g = Image.merge("RGBA", (e.point(lambda v: min(255, v + 20)),) * 3 + (egg_img(n).getchannel("A"),)).resize((190, 241), Image.LANCZOS); im.alpha_composite(g, (15, 55)); col = WHITE
    outlined(d, (110, 236 if opened else 185), str(n), font(96 if opened else 118, True), col, stroke=DEEP, sw=11, anchor="mm"); return im
def draw_strip(img, t, all_=False, hot=None):
    lay = Image.new("RGBA", (960, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.rounded_rectangle([0, 0, 959, 149], 40, fill=(255, 255, 255, 205)); ld.rounded_rectangle([16, 112, 943, 138], 13, fill=(196, 140, 80, 255)); comp(img, lay, 60, 256); hs = hatch_ts()
    for n in range(1, 11):
        x = 540 + (n - 5.5) * 92; op = all_ or t >= hs[n - 1]; z = 1.0
        if op and not all_: z = 1 + .35 * pulse(t, [hs[n - 1]], .5)
        if hot is not None and n == hot: z = 1.3
        spr = cached_scaled("tray", tray_img, (n, op), round(.46 * z, 2)); comp(img, spr, x - spr.width / 2, 390 - spr.height)
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(128 * (.6 + .4 * max(0, q))), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {("nest", 0): ("TEN EGGS!", "Who is inside?", YEL), ("nest", 1): ("GENTLE HUG!", "Shh... be soft and kind", PINK), ("nest", 2): ("1 ... 2!", "Two eggs go crack!", LEAF), ("nest", 3): ("PEEKABOO!", "Hello, 1 and 2!", PINK),
       ("canyon", 0): ("NUMBER 3!", "Look at the spikes!", ORANGE), ("canyon", 1): ("NUMBER 4!", "Wobble, wobble...", (90, 225, 220)), ("canyon", 2): ("NUMBER 5!", "Can you stomp too?", (120, 175, 255)), ("canyon", 3): ("NUMBER 6!", "Spin round and round!", YEL),
       ("lagoon", 0): ("NUMBER 7!", "Stretch up tall!", (200, 175, 255)), ("lagoon", 1): ("NUMBER 8!", "Make yourself tiny!", (255, 140, 125)), ("lagoon", 2): ("NUMBER 9!", "Flap your wings!", (245, 150, 230)), ("lagoon", 3): ("UP, UP, UP!", "Wave to number 9!", YEL),
       ("night", 0): ("ONE MORE EGG!", "Shh... it is asleep", (255, 220, 130)), ("night", 1): ("TIPTOE...", "Walk softly with Pip", AQUA), ("night", 2): ("NUMBER 10!", "Hello, little star!", YEL), ("night", 3): ("COUNT TO 10!", "Point and count with Pip!", YEL)}
def label(img, t, th, r):
    a, b, c = LAB[(th, r)]; hot = None
    if (th, r) == ("night", 3): hot = max(1, sum(t >= x for x in recount_ts()))
    headline(img, a, b, c, ease_back(min(1, (t - lt(th, r)) / .35 + .15))); draw_strip(img, t, hot is not None, hot)

# ---------------------------------------------------------------- lyrics
COLW = {"dino": LEAF, "dinos": LEAF, "eggs": YEL, "egg": YEL, "count": PINK, "pip": PIPC, "warm": ORANGE, "snug": PINK, "nest": (240, 190, 116), "hug": PINK, "crack": YEL, "peekaboo": PINK, "baby": AQUA, "spikes": LAV, "wobble": AQUA, "stomp": ORANGE, "shake": (255, 130, 90), "round": YEL, "spins": YEL, "neck": LAV, "tall": LAV, "tiny": (255, 140, 125), "small": (255, 140, 125), "wings": PINK, "flap": AQUA, "fly": AQUA, "up": YEL, "sky": (130, 200, 255), "asleep": LAV, "tiptoe": AQUA, "peep": YEL, "roar": (255, 110, 90), "me": PIPC, "again": LEAF}
COLW.update({w: (DINO[k + 1][1] if k < 9 else YEL) for k, w in enumerate("one two three four five six seven eight nine ten".split())})
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60

# ---------------------------------------------------------------- scenes
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
def shake(img, t, times, amp=20):
    v = sum(math.exp(-(t - s) * 9) * math.sin((t - s) * 55) for s in times if 0 <= t - s < .5) * amp
    if abs(v) < 1: return img
    out = Image.new("RGBA", img.size); out.paste(img, (0, int(v))); 
    if v > 0: out.paste(img.crop((0, 0, W, int(v) + 1)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    else: out.paste(img.crop((0, H + int(v) - 1, W, H)), (0, H + int(v) - 1))
    return out
def scene_intro(t):
    img = bg("party").copy(); glows(img, [(540, 900, 620, (255, 255, 230), 140)]); done = TITLE_T[-1]
    x = 540; hatch(img, t, CRACK0, 1, x, 1262, 1.32, wob=(0,), mouth=True if t < 1.2 else None)
    draw_pip(img, t, 205, 1262, .86, flip_override=120 if t < 1.1 or t > done else None, joy=t > done, lift=hop_arc(t, [CRACK0, done, done + .5], .4, 80), bob_amp=12); draw_bunny(img, t, 900, 1262, .95, arms="up" if t < 1.1 or t > done else "down", hop=hop_arc(t, [CRACK0 + .1, done + .1], .4, 70))
    d = ImageDraw.Draw(img)
    if t < 1.0: big_word(d, (540, 190), "WHAT'S INSIDE?" if t < CRACK0 else "A BABY DINO!", 200, YEL if t < CRACK0 else LEAF); outlined(d, (540, 370), "Crack... crack..." if t < CRACK0 else "CRACK!", font(100, True), WHITE, stroke=DEEP, sw=11, anchor="mm")
    else:
        z = .5 + .5 * ease_back(min(1, (t - 1.0) / .4)); big_word(d, (540, 130), "DINO EGGS!", int(190 * z), YEL); big_word(d, (540, 300), "Count with Pip!", int(120 * z), PIPC); outlined(d, (540, 425), "1 to 10!", font(int(80 * z), True), WHITE, stroke=DEEP, sw=9, anchor="mm")
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); confetti(img, t, done, 1.6, 26, 4, 480)
    return img
NESTP = [(150, 0), (290, 0), (430, 0), (570, 0), (710, 0), (220, -120), (360, -120), (500, -120), (640, -120), (430, -235)]
def scene_nest(t):
    th = "nest"; r = role_at(t, th); img = bg(th).copy(); h = hatch_ts(); d = ImageDraw.Draw(img)
    if r == 0:
        t0 = wi(th, 0, 0); q = _sm((t - verse_t(th)) / 3); draw_pip(img, t, 215, 1010, .72, flip_override=60, lift=hop_arc(t, [t0], .4, 40)); draw_bunny(img, t, 870, 1010, .85); d = ImageDraw.Draw(img); nest_back(d, 540, 1150, 440)
        for k in range(9, -1, -1):
            x, y = NESTP[k]; s0 = t0 + .1 * k; z = 1 + .16 * pulse(t, [s0], .4); a = 5 * math.sin(t * 5 + k * 1.3) * (t > s0 + .5); put_egg(img, k + 1, 110 + x, 1195 + y, .56 * z, a, sh=False, hop=26 * pulse(t, [s0], .4))
        comp(img, nest_front(), 100, 1115); num_pop(img, t, t0 + .1, 10, 540, 620, 250, 2.3)
    elif r == 1:
        hg = wi(th, 1, 5); on = _sm((t - hg + .25) / .3); lean = 6 * math.sin(t * 3); draw_pip(img, t, 540, 1085, 1.12, pose='none', joy=on > .5, lean=lean * .5, bob_amp=4, sway=1); d = ImageDraw.Draw(img); nest_back(d, 540, 1160, 400)
        put_egg(img, 2, 260, 1200, .74, 3 * math.sin(t * 4), sh=False); put_egg(img, 5, 820, 1200, .74, -3 * math.sin(t * 4), sh=False); put_egg(img, 1, 540, 1225, 1.05 - .05 * on, lean * .6, sh=False, face="sleep"); d = ImageDraw.Draw(img)
        for sg in (-1, 1):
            a, b = (540 + sg * 122, 845), (540 + sg * (165 - 80 * on), 1065 - 20 * on); m = (540 + sg * 182, 960); d.line([a, m, b], fill=NAVY, width=54, joint="curve"); [d.ellipse([x - 27, y - 27, x + 27, y + 27], fill=NAVY) for x, y in (a, m, b)]
        comp(img, nest_front(), 100, 1135); hearts_up(img, t, hg - .1, 540, 850, 1.6, 9, 3); hearts_up(img, t, hg + .5, 400, 900, 1.4, 6, 8, RED); draw_chick(img, t, 945, 1262, 1.0)
    else:
        dk = 0.0
        if r == 3: pk = wi(th, 3, 2); dk = _sm((t - lt(th, 3)) / .25) * (1 - _sm((t - pk) / .16))
        cr = [wi(th, 2, 0), wi(th, 2, 4)]; draw_pip(img, t, 540, 1180, .8, flip_override=(120 if r == 3 and t > pk else 60), lift=hop_arc(t, h[:2] + ([pk] if r == 3 else []), .4, 80), joy=r == 3 and t > pk, mouth=True if any(0 < t - x < .5 for x in h[:2]) else None)
        hatch(img, t, h[0], 1, 235, 1262, 1.12, wob=(cr[0],), duck=dk, mouth=True if r == 3 and t > pk else None); hatch(img, t, h[1], 2, 845, 1262, 1.12, wob=(cr[1],), duck=dk, mouth=True if r == 3 and t > pk else None)
        num_pop(img, t, h[0], 1, 235, 620, 250, 1.4); num_pop(img, t, h[1], 2, 845, 600, 250, .75)
        for k in range(2): burst2(img, t, cr[k], "CRACK!", (260, 820)[k], (760, 760)[k], YEL, .5, 110, DEEP)
        if r == 3: burst2(img, t, pk, "PEEKABOO!", 540, 600, PINK, 1.2, 150, DEEP); twinkles(img, t, pk, (120, 480, 960, 1000), 14, 1.5, 3)
    label(img, t, th, r); return img
def shell(img, n, x, g, k=.8): put_egg(img, n, x, g, k, part="bot")
def jump_out(t, t0): q = min(1, max(0, (t - t0) / .4)); return max(.05, ease_back(q)), 170 * math.sin(math.pi * q)
def volcano(img, t): puffs(img, t, [(math.floor(t / .55) * .55 - .55 * j, 546, 596) for j in range(4)], .8, 2.0, (50, -170))
def scene_canyon(t):
    th = "canyon"; r = role_at(t, th); img = bg(th).copy(); h = hatch_ts(); volcano(img, t)
    if r == 0:
        z, l = jump_out(t, h[2]); s0 = wi(th, 0, 2); k = min(5, max(0, int((t - s0) / .13) + 1)) if t >= s0 else 0; shell(img, 3, 190, 1200, .8); draw_dino(img, t, 3, 640, 1262, 1.1 * z, spikes=k, lift=l + hop_arc(t, [s0 + .7, wi(th, 0, 5)], .36, 50), sway=5); draw_pip(img, t, 215, 1262, .86, flip_override=wave_flip(t) if t > s0 else 60, joy=t > s0 + .7)
        num_pop(img, t, h[2], 3, 250, 660, 260, 1.3); burst2(img, t, s0 + .1, "SPIKES!", 330, 700, LAV, 1.3, 130, DEEP); twinkles(img, t, s0, (420, 620, 900, 900), 14, 1.6, 5); lid(img, t, h[2], 3, 190, 1200, .8)
    elif r == 1:
        w1, w2 = wi(th, 1, 2), wi(th, 1, 3); draw_pip(img, t, 200, 1262, .86, lean=8 * math.sin((t - w1) * 12) if w1 < t < h[3] else 0, flip_override=60, mouth=True if 0 < t - h[3] < .8 else None, lift=hop_arc(t, [h[3]], .4, 90)); draw_dino(img, t, 3, 930, 1230, .62, mirror=True); hatch(img, t, h[3], 4, 570, 1262, 1.4, wob=(w1, w2))
        for k, w in enumerate((w1, w2)): burst2(img, t, w, "wobble", (340, 800)[k], 640, AQUA, .55, 110, DEEP)
        num_pop(img, t, h[3], 4, 210, 640, 260, 1.2); burst2(img, t, h[3], "CRACK!", 760, 560, YEL, .8, 140, DEEP)
    elif r == 2:
        st = stomp_ts(); z, l = jump_out(t, h[4]); lift = sum(60 * math.sin(math.pi * (t - s + .3) / .3) for s in st if s - .3 < t < s); air = hop_arc(t, [s + .1 for s in st], .36, 130); shell(img, 5, 890, 1190, .8); draw_dino(img, t, 5, 560, 1262, 1.28 * z, lift=l + lift, ang=9 * math.sin(math.pi * (t - st[0]) / max(.2, st[1] - st[0])) if t > st[0] - .3 else 0, sway=0, bob=0, mouth=t > st[0] or None)
        draw_pip(img, t, 185, 1262, .74, flip_override=120 if air else 40, lift=air, mouth=True if air else None); draw_dino(img, t, 4, 930, 1262, .52, lift=air * .8)
        puffs(img, t, [(s, 560 + sg * (100 + 60 * j), 1255) for s in st for sg in (-1, 1) for j in range(2)], .9, .7, (0, -70)); num_pop(img, t, h[4], 5, 900, 640, 260, 1.0)
        for k, s in enumerate(st): burst2(img, t, s, ("STOMP!", "SHAKE!", "BOOM!")[k], (260, 800, 540)[k], (650, 680, 520)[k], (ORANGE, YEL, (255, 120, 100))[k], .75, 140, DEEP)
        img = shake(img, t, st, 26)
    else:
        z, l = jump_out(t, h[5]); s0 = wi(th, 3, 2); a = (t - s0) * 8.5 if t > s0 else 0; sx = math.cos(a); sx = (abs(sx) * .85 + .15) * (1 if sx >= 0 else -1); shell(img, 6, 880, 1190, .8); d = ImageDraw.Draw(img)
        if t > s0:
            for k in range(3): rr = 270 + 40 * k; y = 1190 - 230 * k; b = math.degrees(a) + k * 90; d.arc([540 - rr, y - 50, 540 + rr, y + 50], b, b + 150, fill=WHITE, width=13); d.arc([540 - rr, y - 50, 540 + rr, y + 50], b + 190, b + 300, fill=YEL, width=10)
        draw_dino(img, t, 6, 540, 1262, 1.22 * z, lift=l, sx=sx, sway=0, bob=5, mouth=t > s0 or None); pa = math.cos(a * .5); draw_pip(img, t, 170, 1262, .74, flip_override=120 if t > s0 else 60, lean=14 * math.sin(a * .5), joy=t > s0); draw_dino(img, t, 5, 930, 1262, .56)
        num_pop(img, t, h[5], 6, 880, 640, 260, 1.2); burst2(img, t, wi(th, 3, 3), "WHEEE!", 270, 620, YEL, 1.1, 140, DEEP)
    label(img, t, th, r); return img
def ripple(img, t):
    d = ImageDraw.Draw(img)
    for k in range(7): x = (k * 190 + t * 40) % 1200 - 80; y = 1000 + (k % 4) * 30; d.arc([x, y, x + 80, y + 26], 200, 340, fill=WHITE, width=6)
def scene_lagoon(t):
    th = "lagoon"; r = role_at(t, th); img = bg(th).copy(); h = hatch_ts(); ripple(img, t)
    if r == 0:
        z = min(1, max(.05, ease_back(min(1, (t - h[6]) / .35)))) if t >= h[6] else 0; s0 = wi(th, 0, 3); nk = int(round(20 * ease_back(min(1, max(0, (t - s0) / 1.1))) * .72)); lo = last_onset(t); shell(img, 7, 880, 1190, .8)
        if z: sp = long_img(min(15, max(0, nk)), lo is not None and t - lo < .16, (t % 3.1) < .12); sp = sp.resize((int(620 * z), int(1000 * z)), Image.LANCZOS) if z < 1 else sp; shadow(img, 630, 1262, 420); comp(img, sp, 640 - sp.width / 2, 1280 - sp.height)
        draw_pip(img, t, 200, 1262, .84, flip_override=150 if t > s0 else 60, lift=hop_arc(t, [s0, wi(th, 0, 5)], .4, 60), joy=t > s0 + .8); num_pop(img, t, h[6], 7, 250, 640, 260, 1.2); burst2(img, t, wi(th, 0, 5), "SO TALL!", 280, 640, LAV, 1.1, 125, DEEP)
    elif r == 1:
        z, l = jump_out(t, h[7]); s0 = wi(th, 1, 3); up = t >= s0 - .1; draw_dino(img, t, 1, 900, 1235, .95, mouth=False); draw_dino(img, t, 2, 165, 1235, .85, mouth=False)
        ret, tilt = draw_pip(img, t, 540, 1262, 1.2, flip_override=60, joy=up, sway=2, bob_amp=8)
        if up: q = _sm((t - s0 + .1) / .35); hx, hy = pip_pt(540, 1262, 1.2, ret, tilt, 190, 42); draw_dino(img, t, 8, 540 + (hx - 540) * q, 1262 + (hy - 1262) * q - 200 * math.sin(math.pi * q), .33, sh=q < .2, mouth=True)
        else: draw_dino(img, t, 8, 540, 1290, .34 * z, lift=l * .4, mouth=True)
        num_pop(img, t, h[7], 8, 250, 600, 260, 1.1); burst2(img, t, wi(th, 1, 2), "tiny!", 760, 1100, (255, 140, 125), .7, 80, DEEP); burst2(img, t, wi(th, 1, 5), "so small!", 800, 600, (255, 140, 125), .9, 84, DEEP)
        d = ImageDraw.Draw(img)
    elif r == 2:
        z, l = jump_out(t, h[8]); f0 = wi(th, 2, 2); fl = int(round(2 + 2 * math.sin((t - f0) * 11))) if t > f0 else 0; rise = 190 * _sm((t - wi(th, 2, 6) + .15) / .6); shell(img, 9, 190, 1190, .8); draw_dino(img, t, 9, 610, 1255, 1.15 * z, flap=fl, lift=l + rise + (18 * math.sin((t - f0) * 11) if t > f0 else 0)); draw_pip(img, t, 175, 1262, .78, flip_override=(120 if int((t - f0) * 3.5) % 2 else 20) if t > f0 else 60, lift=30 * abs(math.sin((t - f0) * 5.5)) if t > f0 else 0)
        num_pop(img, t, h[8], 9, 230, 640, 260, 1.1); burst2(img, t, wi(th, 2, 4), "FLAP! FLAP!", 330, 620, AQUA, 1.1, 110, DEEP)
    else:
        s0 = lt(th, 3); u = (t - s0) / 3; img = vgrad_c().copy()
        for k in range(7): rg = random.Random(k); put(img, cloud_spr(int(rg.uniform(8, 16)) * 10), (rg.uniform(0, 1300) - 130 * (t - s0)) % 1400 - 150, rg.uniform(470, 1050) + 40 * u)
        x = 300 + 480 * _sm(u); y = 1010 - 150 * math.sin(u * 3); draw_dino(img, t, 9, x, y + 60, 1.05, flap=int(round(2 + 2 * math.sin(t * 9))), sh=False, ang=-10 + 14 * math.sin(t * 2), mouth=True)
        for k, n in enumerate((4, 2, 6, 3, 5)):
            if k != 2: draw_dino(img, t, n, 120 + 210 * k, 1330, .55, sh=False, mouth=k % 2 == int(t * 3) % 2)
        draw_pip(img, t, 540, 1330, .72, flip_override=wave_flip(t), no_shadow=True, joy=True); burst2(img, t, wi(th, 3, 0), "UP!", 780, 560, YEL, .8, 160, DEEP); burst2(img, t, wi(th, 3, 5), "HOORAY!", 300, 560, PINK, .9, 130, DEEP); twinkles(img, t, s0 + .5, (150, 470, 930, 1000), 14, 2, 6)
    label(img, t, th, r); return img
@functools.lru_cache(None)
def vgrad_c(): img = vgrad((60, 150, 246), (206, 240, 255)).convert("RGBA"); img.alpha_composite(aa_layer((W, H), lambda d, s: (ell(d, s, (-300, 1230, 1380, 2300), fill=(255, 226, 156))))); return img
@functools.lru_cache(None)
def cloud_spr(k100): z = k100 / 100; return aa_layer((int(260 * z), int(150 * z)), lambda d, s: cloud(d, 125 * z * s, 80 * z * s, z * s))
def fireflies(img, t):
    it = []
    for k in range(12): rg = random.Random(k); it.append((rg.uniform(60, 1020) + 40 * math.sin(t * .8 + k), rg.uniform(470, 1150) + 30 * math.cos(t * 1.1 + k), 34, (255, 240, 130), 130 + 120 * math.sin(t * 3 + k)))
    glows(img, it)
def scene_night(t):
    th = "night"; r = role_at(t, th); h = hatch_ts()
    if r == 3:                   # the big recount, 1 .. 10
        img = bg("party").copy(); rc = recount_ts(); cnt = sum(t >= x for x in rc); cloud(ImageDraw.Draw(img), 535, 800, 1.5); draw_pip(img, t, 540, 800, .62, flip_override=wave_flip(t), joy=True, no_shadow=True)
        for n in (6, 7, 8, 9, 10, 1, 2, 3, 4, 5):
            row = 0 if n <= 5 else 1; i = (n - 1) % 5; x = 124 + i * 208; g = 1010 if row == 0 else 1262; g = 1000 if row == 0 else 1255; on = pulse(t, [rc[n - 1]], .42); draw_dino(img, t, n, x, g, (.42 if n != 8 else .34) * (1 + .18 * on), lift=60 * on, mouth=on > 0, sway=2, flap=int(on * 4))
            if t >= rc[n - 1]: badge(img, t, rc[n - 1], x + 66, g - 26, n, DINO[n][1] if n != 10 else GOLD)
        n = max(1, cnt); d = ImageDraw.Draw(img); z = 1 + .2 * pulse(t, [rc[n - 1]], .3); big_word(d, (250 if n < 11 else 0, 560), str(n), int(210 * z), DINO[n][1] if n < 10 else YEL); label(img, t, th, r); return img
    img = bg(th).copy(); fireflies(img, t); ex, eg = 700, 1262
    if r == 0:
        z = 1 + .03 * math.sin(t * 2.4); glows(img, [(ex - 100, 1050, 420, (255, 236, 170), 120)]); put_egg(img, 10, 600, 1262, 1.35 * z, 3 * math.sin(t * 1.6), face="sleep"); draw_pip(img, t, 185, 1262, .8, flip_override=-10, bob_amp=5, sway=2); draw_bunny(img, t, 945, 1262, .85, eyes_closed=True); d = ImageDraw.Draw(img)
        for k in range(3): p = ((t * .5 + k / 3) % 1); outlined(d, (730 + 130 * p + 14 * math.sin(p * 9), 790 - 240 * p), "Z", font(int(50 + 60 * p), True), WHITE, stroke=(90, 80, 180), sw=7, anchor="mm")
        num_pop(img, t, wi(th, 0, 0), 1, 230, 640, 230, 1.4)
    elif r == 1:
        s0 = lt(th, 1); q = min(1, (t - s0) / 2.1); st = (t - s0) / .33; x = 130 + 310 * q; pk = wi(th, 1, 5); glows(img, [(ex, 1050, 430, (255, 236, 170), 130)]); put_egg(img, 10, ex, eg, 1.35, 2 * math.sin(t * 1.6) + (7 * math.sin(t * 26) if t > pk else 0), face="sleep")
        draw_pip(img, t, x, 1262, .92, flip_override=60, lift=34 * abs(math.sin(math.pi * st)) if q < 1 else 0, lean=(6 if int(st) % 2 else -6) if q < 1 else -10, bob_amp=0, sway=0, mouth=None); d = ImageDraw.Draw(img)
        for k in range(int(min(st, 6)) if t < pk else 0): burst2(img, t, s0 + .33 * k + .05, "tip" if k % 2 == 0 else "toe", 150 + 52 * k, 760 - 25 * (k % 2), AQUA, .55, 74, DEEP)
        burst2(img, t, pk, "peep!", 420, 640, YEL, .8, 120, DEEP); draw_chick(img, t, 965, 1262, .9)
    else:
        glows(img, [(540, 960, 600 + 40 * math.sin(t * 4), (255, 236, 170), 190)]); d = ImageDraw.Draw(img); a0 = t * .5
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for k in range(12): a = a0 + k * math.pi / 6; ld.polygon([(540, 900), (540 + 1100 * math.cos(a), 900 + 1100 * math.sin(a)), (540 + 1100 * math.cos(a + .2), 900 + 1100 * math.sin(a + .2))], fill=(255, 240, 180, 60))
        if t > h[9]: img.alpha_composite(lay)
        hatch(img, t, h[9], 10, 540, 1262, 1.45, wob=(h[9] - .4,), mouth=True if 0 < t - h[9] < 1 else None); draw_pip(img, t, 170, 1262, .82, flip_override=wave_flip(t), joy=t > h[9] + .6, lift=hop_arc(t, [h[9], wi(th, 2, 5)], .4, 80)); draw_bunny(img, t, 920, 1262, .95, arms="up", hop=hop_arc(t, [h[9] + .1, wi(th, 2, 5) + .1], .4, 70))
        burst2(img, t, h[9], "CRACK!", 540, 540, YEL, .8, 160, DEEP); num_pop(img, t, wi(th, 2, 5) - .05, 10, 540, 560, 270, 2.0); confetti(img, t, wi(th, 2, 5), 1.6, 28, 6, 440)
    label(img, t, th, r); return img
def scene_outro(t):
    img = bg("party").copy(); end_t = 21 * BAR; end = t >= end_t; b = outro_beats(); hop = hop_arc(t, [x - .2 for x in b], .3, 46); rr = wi("outro", 1, 2); c3 = [wi("outro", 1, k) for k in (3, 4, 6)]; roar = rr <= t < c3[0] - .1; cl = hop_arc(t, c3 + [c3[-1] + .5, c3[-1] + 1.0], .36, 60); up = t >= c3[0] and int(t * 4) % 2; y = hop + cl
    glows(img, [(540, 850, 600, (255, 255, 230), 110)])
    for i, n in enumerate((7, 5, 9, 6)): draw_dino(img, t, n, 130 + i * 273, 960, .52, lift=y, mouth=True if roar or end else None, flap=int(2 + 2 * math.sin(t * 9)) if n == 9 else 0)
    for i, n in enumerate((3, 2, 1, 4)): draw_dino(img, t, n, (110, 300, 780, 970)[i], 1130, .52, lift=y, mouth=True if roar or end else None)
    draw_pip(img, t, 540, 1262, 1.0, flip_override=wave_flip(t) if end or up else 120 if roar else 40, joy=t > c3[0] and not end, lift=y, mouth=True if roar else None); draw_bunny(img, t, 215, 1275, .72, arms="up" if up or roar or end else "down", hop=y); draw_chick(img, t, 330, 1282, .75, wing=bool(up or end), hop=y); draw_dino(img, t, 8, 760, 1275, .38, lift=y, mouth=True if roar else None); draw_dino(img, t, 10, 905, 1275, .52, lift=y, mouth=True if roar or end else None)
    puffs(img, t, [(x, xx, 1262) for x in b for xx in (420, 660)], .6, .5, (0, -50)); d = ImageDraw.Draw(img)
    if not end:
        if t < lt("outro", 1): headline(img, "TEN DINOS!", "Stomp with me!", YEL, ease_back(min(1, (t - 18 * BAR) / .4 + .1)))
        elif t < rr - .05: headline(img, "STOMP! STOMP!", "Big, big feet!", ORANGE, 1)
        elif t < c3[0] - .05: headline(img, "ROAR!", "Your biggest roar!", (255, 120, 100), ease_back(min(1, (t - rr) / .3)))
        else: k = sum(t >= x for x in c3); headline(img, ("1!", "1, 2!", "1, 2, 3!")[max(0, k - 1)], "Clap, clap, clap!", LEAF, ease_back(min(1, (t - c3[max(0, k - 1)]) / .3)))
        draw_strip(img, t, True); burst2(img, t, rr, "ROOOAR!", 540, 540, (255, 120, 100), 1.1, 190, DEEP); confetti(img, t, c3[-1], 2.0, 30, 8, 430)
        for k, x in enumerate(c3): burst2(img, t, x, str(k + 1) + "!", (230, 850, 540)[k], (560, 560, 520)[k], (LEAF, PINK, ORANGE)[k], .8, 200, DEEP)
        img = shake(img, t, b + [rr], 18)
    else:
        z = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "You counted to 10!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1400), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1495), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 28, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "nest": scene_nest, "canyon": scene_canyon, "lagoon": scene_lagoon, "night": scene_night, "outro": scene_outro}

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    draw_lyrics(img, t)
    if t < 0.3 or t > DUR - 0.4:
        a = t / 0.3 if t < 0.3 else max(0, (DUR - t) / 0.4)
        if t < 0.3: a = max(a, 0.55)      # hook visible from the very first frame
        img = Image.blend(Image.new("RGBA", img.size, (255, 255, 255, 255)), img, a)
    return img.convert("RGB")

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

