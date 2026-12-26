"""Sing with Pip #81 — "Playground Zoom! Guess with Pip!" — original GUESS-THE-CLOSE-UP song: what is it when we zoom out?
V1 SLIDE (ladder rungs 1-2-3, shiny yellow); V2 SWING (chains, red seat, kicking feet); V3 SPRING HORSE (bouncy coil, wobble);
V4 MERRY-GO-ROUND (red / blue / green spots, fast then slow); outro = 2x2 split screen, then friends take turns.
NEW real camera: every item is drawn in world coordinates and a camera pulls back in 3 steps, one per "zoom out, zoom out, it's a...".
NEW lens strip (4 little magnifying glasses: ? -> close-up -> whole thing) + zoom bar. Ends by zooming into Pip's eye = first frame (loops).
Original rhyme + tune (G major, 76 BPM "clapping game": stomp-clap, plucked bass, vibes; whistle / harp / banjo + jaw harp / spinning flute).
Pip's sprite is identical to video #1.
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
THEMES = ["slide", "swing", "horse", "round"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (G-Em | C-D | Em-C | Am-D)
MEL = [["G4", "B4", "D5", "B4", "G5", "E5", "D5"], ["C5", "E5", "G5", "E5", "D5", "Gb5", "A5"],
       ["B5", "G5", "B5", "G5", "E5", "G5", "C6"], ["A5", "E5", "C5", "E5", "Gb5", "A5", "D5"]]
MO = [["E5", "G5", "C5", "E5", "D5", "G5", "B5"], ["C6", "B5", "A5", "E5", "Gb5", "A5", "G5"]]
VERSES = [
    ("slide", ["Climb the lad-der, one, two, three,", "What's so shi-ny? Can you see?", "Zoom out, zoom out, it's a slide!", "Feet go first and down we glide!"]),
    ("swing", ["Two long chains and one red seat,", "Hold on tight and kick your feet!", "Zoom out, zoom out, it's a swing!", "Up so high, we laugh and sing!"]),
    ("horse", ["See the spring go up and down,", "Bounce and wob-ble all a-round!", "Zoom out, zoom out, bounc-y horse!", "Boing, boing, boing! A-gain, of course!"]),
    ("round", ["Spots of red and blue and green,", "Fast-est spin you've ev-er seen!", "Zoom out, zoom out, round we go!", "Hold the bar and spin it slow!"]),
]
OUTRO = ["Slide and swing and bounce and spin,", "Take your turn and all join in!"]
TITLE_WORDS = ["Playground", "Zoom!", "Guess", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("slide", 2, 6), ("swing", 6, 10), ("horse", 10, 14), ("round", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9, 1.7, 2.2, 2.6, 3.0]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def wend(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def reveal_t(k): return wi(THEMES[k], 2, 4)                     # the camera arrives: whole thing visible
def noun_t(k): return line_of(THEMES[k], 2)["wt"][-1]
END_T = 21 * BAR

def sfx_events():
    ev = [(.02, ("ding", 4)), (.55, ("ding", 7)), (TITLE_T[1], ("zoom", 0)), (TITLE_T[-1], ("tada", 0)), (DUR - .75, ("zoom", 1))]
    for k, th in enumerate(THEMES):
        ev += [(lt(th, 0), ("shutter", 0)), (lt(th, 1), ("whoosh", 1)), (wi(th, 2, 0), ("zoom", 0)), (wi(th, 2, 2), ("zoom", 1)), (wi(th, 2, 4), ("zoom", 2)), (noun_t(k), ("tada", 0)), (noun_t(k) + .05, ("shutter", 0))]
    ev += [(wi("slide", 0, k), ("ding", 2 * (k - 3) + 2)) for k in (3, 4, 5)] + [(wi("slide", 0, 0), ("boing", 0)), (wi("slide", 1, 2), ("shine", 0)), (wi("slide", 3, 0), ("up", 0)), (wi("slide", 3, 4) - .1, ("wheee", 0)), (wi("slide", 3, 6) + .3, ("boing", 1))]
    ev += [(wi("swing", 0, 2), ("clink", 0)), (wi("swing", 0, 2) + .18, ("clink", 1)), (wi("swing", 0, 6), ("boing", 0)), (wi("swing", 1, 0), ("pop", 1)), (wi("swing", 1, 4), ("swish", 0)), (wi("swing", 1, 6), ("swish", 1))] + [(lt("swing", 3) + BAR / 4 + k * BAR / 2, ("swish", k % 2)) for k in range(2)]
    ev += [(wi("horse", 0, k), ("spring", k)) for k in (2, 4, 6)] + [(wi("horse", 1, k), ("spring", k)) for k in (0, 2, 4)] + [(wi("horse", 3, k), ("spring", k + 4)) for k in range(3)] + [(wi("horse", 3, 3), ("clop", 0)), (wi("horse", 3, 5), ("clop", 0))]
    ev += [(wi("round", 0, k), ("pop", j)) for j, k in enumerate((2, 4, 6))] + [(lt("round", 1) + .22 * k, ("swish", k % 2)) for k in range(9)] + [(wi("round", 3, 4), ("down", 0)), (wi("round", 3, 6), ("ding", 5))]
    ev += [(wi("outro", 0, k), ("pop", j)) for j, k in enumerate((0, 2, 4, 6))] + [(wi("outro", 1, k), ("boing", 0)) for k in (0, 1, 2)] + [(wi("outro", 1, 6), ("tada", 0)), (END_T, ("tada", 0))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 4; S16 = Q / 4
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
    def pluck(m, d=.7, bright=.5):                       # Karplus-Strong string
        p = int(SR / midi_f(m)); L = int(d * SR); b = np.random.default_rng(m).uniform(-1, 1, p); y = np.zeros(L)
        for i in range(0, L, p):
            k = min(p, L - i); y[i:i + k] = b[:k]; b = .994 * (bright * b + (1 - bright) * np.roll(b, 1))
        return y * env(np.arange(L) / SR, d, .002, .08)
    @functools.lru_cache(None)
    def bass(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 16)) * np.exp(-t * 5) * env(t, d, .005)
    @functools.lru_cache(None)
    def vibes(m, d=.9): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * (1 + .25 * np.sin(2 * np.pi * 5.5 * t)) + .25 * np.sin(8 * np.pi * f * t) * np.exp(-t * 18)) * np.exp(-t * 3.2) * env(t, d, .003, .1)
    @functools.lru_cache(None)
    def whistle(m, d): t = T(d); f = midi_f(m) * (1 + .008 * np.sin(2 * np.pi * 5.5 * t) - .05 * np.exp(-t * 40)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, d, .03, .06) + noise(d, 1500, 5000, 5) * .04 * env(t, d, .02, .05)
    @functools.lru_cache(None)
    def flute(m, d): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * env(t, d, .015, .04)
    @functools.lru_cache(None)
    def jaw(m, d=.45): t = T(d); f = midi_f(m); w = 3 + 6 * np.abs(np.sin(2 * np.pi * 3.2 * t)); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-((k - w) / 2) ** 2) for k in range(1, 14)) * np.exp(-t * 3) * env(t, d, .003)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def stomp(): t = T(.24); return np.sin(2 * np.pi * np.cumsum(62 + 80 * np.exp(-t * 45)) / SR) * np.exp(-t * 15) + noise(.24, 100, 700, 4) * np.exp(-t * 40) * .4
    @functools.lru_cache(None)
    def clap(s=0): t = T(.18); e = sum(np.where(t >= o, np.exp(-(t - o) * 60), 0) for o in (0, .011, .021)) + .3 * np.exp(-t * 22); return noise(.18, 900 + 350 * s, 4200 + 900 * s, 61 + s) * e * .6
    @functools.lru_cache(None)
    def shake(): t = T(.07); return noise(.07, 4500, 11000, 8) * np.sin(np.pi * t / .07)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"G": (62, 67, 71), "Em": (64, 67, 71), "C": (64, 67, 72), "D": (62, 66, 69), "Am": (64, 69, 72)}
    ROOT = {"G": 43, "Em": 40, "C": 48, "D": 38, "Am": 45}
    V = [["G", "Em"], ["C", "D"], ["Em", "C"], ["Am", "D"]]
    bars = [["G", "C"], ["Am", "D"]] + V * 4 + [["C", "G"], ["Am", "C"], ["D", "D"], ["G"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2; sneaky = role in (0, 1)
        if b == 21:
            for j, m in enumerate((55, 59, 62, 67, 71, 74, 79)): add(pluck(m, 1.8), t0 + j * .06, .2); add(vibes(m + 12, 1.6), t0 + j * .06, .07)
            add(bass(43, 1.2), t0, .35); add(stomp(), t0, .5); add(clap(), t0, .2); continue
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half
            add(bass(r), h0, .34); add(bass(r + 12), h0 + .75 * Q, .16); add(bass(r + 7 if r < 45 else r - 5), h0 + Q, .26)
            if not sneaky: add(bass(r + (3 if ch in ("Em", "Am") else 4)), h0 + 1.5 * Q, .2)
            for k in ((.5, 1.5) if sneaky else (.5, 1, 1.5, 1.75)):
                for j, m in enumerate(cv): add(vibes(m, .5), h0 + k * Q, .05)
            if vi == 0 and not sneaky:
                for k, i in ((0, 2), (.75, 1), (1, 2)): add(whistle(cv[i] + 12, .3), h0 + k * Q, .045)
            elif vi == 1:                                  # harp rocks up and down like a swing
                for k in range(8): add(pluck((cv + (cv[0] + 12, cv[1] + 12))[(0, 1, 2, 3, 4, 3, 2, 1)[k]], .8, .45), h0 + k * S16, .085)
            elif vi == 2:
                for k in (0, .75, 1.5): add(jaw(r + (12 if r < 44 else 0)), h0 + k * Q, .07)
                if not sneaky:
                    for k in range(8): add(pluck((cv[0], cv[2], cv[1], cv[2], cv[0] + 12, cv[2], cv[1], cv[2])[k] + 12, .25, .85), h0 + k * S16, .075)
            elif vi == 3:
                for k in range(8): add(flute(cv[k % 3] + 12 + 12 * (k in (3, 4)), S16 * .9), h0 + k * S16, .028 if sneaky else .042)
        for q, g in ((0, .5), (2, .45), (2.5, .22)): add(stomp(), t0 + q * Q, g)              # stomp-stomp-clap game
        for q, s in ((1, 0), (3, 0), (3.5, 1)): add(clap(s), t0 + q * Q, .16 if not sneaky else .1)
        if not sneaky: add(clap(1), t0 + 1.5 * Q, .1); add(clap(1), t0 + 1.75 * Q, .08)
        for k in range(8): add(shake(), t0 + k * Q / 2, .045 if k % 2 else .025)
        if role == 1:                                      # tension before the zoom out
            for j in range(8): add(pluck(62 + j, .2, .5), t0 + 2 * Q + j * S16, .05 + .008 * j)
    for L in LINES:
        for k, m in enumerate(L["mel"]): x = L["bar"] * BAR + k * E * L["span"]; add(vibes(N[m], .7), x, .2 if with_lead else .1); add(pluck(N[m], .5, .6), x, .16 if with_lead else .08)
    for k, m in enumerate(("G4", "D5", "B4", "E5", "G5")): add(vibes(N[m] + 12), TITLE_T[k] + .02, .09)
    SC = [67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91, 93, 95]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.45); add(noise(.45, 350, 3000, 20 + a) * np.sin(np.pi * t / .45) ** 2, max(0, st - .1), .06)
        elif kind == "zoom": add(slide(.38, 300 + 110 * a, 760 + 260 * a), st, .06); t = T(.4); add(noise(.4, 500, 4000, 25 + a) * np.sin(np.pi * t / .4) ** 2, st, .08)
        elif kind == "shutter": [add(noise(.03, 1500, 8000, 44 + j) * np.exp(-T(.03) * 90), st + .07 * j, .22) for j in range(2)]
        elif kind == "shine": [add(bell(SC[j + 5] + 12, .5), st + j * .05, .05) for j in range(7)]
        elif kind == "clink": [add(bell(100 + 3 * a + 5 * j, .25), st + .05 * j, .06) for j in range(3)]
        elif kind == "swish": t = T(.5); add(noise(.5, 400 + 200 * a, 2200, 70 + a) * np.sin(np.pi * t / .5) ** 2, st, .07)
        elif kind == "spring": t = T(.5); f = 190 + 25 * a + 90 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4); add((np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 6), st, .13)
        elif kind == "clop": [add(slide(.05, 900 - 200 * (j % 2), 600), st + .13 * j, .12) for j in range(3)]
        elif kind == "wheee": add(slide(.75, 1500, 420), st, .05)
        elif kind == "down": add(slide(.7, 700, 260), st, .05)
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .1)
        elif kind == "up": add(slide(.45, 380, 1100), st, .045)
        elif kind == "ding": add(bell(SC[a] + 12, 1.0), st, .08)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .075) for j, m in enumerate((67, 71, 74, 79, 83))]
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




# ---------------------------------------------------------------- camera: world point (cx, cy) shown at screen (540, 760), zoom z
SS = 2
class Cam:
    def __init__(s, z=1.0, cx=540, cy=760): s.z, s.cx, s.cy = z, cx, cy
    def P(s, x, y): return (x - s.cx) * s.z + 540, (y - s.cy) * s.z + 760
FULL = Cam()
def cam_mix(a, b, q):                                    # log zoom, crop window moves linearly (stays inside the frame)
    if q >= 1: return b
    z = math.exp(math.log(a.z) * (1 - q) + math.log(b.z) * q); p = q if abs(a.z - b.z) < 1e-6 else (1 / z - 1 / b.z) / (1 / a.z - 1 / b.z)
    return Cam(z, b.cx + (a.cx - b.cx) * p, b.cy + (a.cy - b.cy) * p)
class Lay:
    """anti-aliased vector layer in world coordinates; xf = optional extra world transform (swing, wobble...)."""
    def __init__(s, c, xf=None): s.c, s.xf = c, xf; s.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, x, y):
        if s.xf: x, y = s.xf(x, y)
        x, y = s.c.P(x, y); return x * SS, y * SS
    def poly(s, pts, col): s.d.polygon([s.p(*q) for q in pts], fill=col)
    def ell(s, x, y, rx, ry, col, ang=0, n=44): ca, sa = math.cos(ang), math.sin(ang); s.poly([(x + rx * math.cos(a) * ca - ry * math.sin(a) * sa, y + rx * math.cos(a) * sa + ry * math.sin(a) * ca) for a in (k * 2 * math.pi / n for k in range(n))], col)
    def line(s, pts, w, col):
        q = [s.p(*a) for a in pts]; ww = max(1, int(w * s.c.z * SS)); s.d.line(q, fill=col, width=ww, joint="curve"); r = ww / 2
        for x, y in (q[0], q[-1]): s.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def rr(s, x0, y0, x1, y1, r, col):
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): pts += [(cx + r * math.cos(math.radians(a0 + j * 15)), cy + r * math.sin(math.radians(a0 + j * 15))) for j in range(7)]
        s.poly(pts, col)
    def flush(s, img):
        bb = s.im.getbbox()
        if not bb: return
        x0, y0 = bb[0] // SS * SS, bb[1] // SS * SS; x1, y1 = min(W * SS, (bb[2] + SS) // SS * SS), min(H * SS, (bb[3] + SS) // SS * SS)
        cr = s.im.crop((x0, y0, x1, y1)); img.alpha_composite(cr.resize((cr.width // SS, cr.height // SS), Image.BOX), (x0 // SS, y0 // SS))
def wspr(img, c, fn, bw, bh, x, y, s, ang=0, ks=(1, 2, 3, 4)):   # sprite standing at world (x, y), rotates round its feet
    S = s * c.z; k = next((k for k in ks if k >= S * .95), ks[-1]); sp = fn(k)
    if S > 4 and not ang:                                # extreme close-up: only resize the visible part
        px, py = c.P(x, y); x0, y0 = px - bw * S / 2, py - bh * S; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + bw * S), min(H, y0 + bh * S); f = sp.width / (bw * S)
        if a1 - a0 > 2 and b1 - b0 > 2: comp(img, sp.resize((int(a1 - a0), int(b1 - b0)), Image.BICUBIC, box=((a0 - x0) * f, (b0 - y0) * f, min(sp.width, (a1 - x0) * f), min(sp.height, (b1 - y0) * f))), a0, b0)
        return
    sp = sp.resize((max(2, int(bw * S)), max(2, int(bh * S))), Image.BILINEAR if S > 2 else Image.LANCZOS)
    if ang: sp = sp.rotate(ang, resample=Image.BICUBIC, expand=True)
    a = math.radians(ang); px, py = c.P(x, y); comp(img, sp, px - math.sin(a) * bh * S / 2 - sp.width / 2, py - math.cos(a) * bh * S / 2 - sp.height / 2)
def singing(t): lo = last_onset(t); return lo is not None and t - lo < .16
def pip_w(img, c, t, x, y, s, ang=0, flip=20, joy=False, blink=None, mouth=None, ks=(1, 2, 3, 4)):
    m = singing(t) if mouth is None else mouth; b = (t % 3.7) < .12 if blink is None else blink
    wspr(img, c, lambda k: pip_sprite(flip, m, b, joy, k), 380, 440, x, y + 6 * s, s, ang, ks)
def bun_w(img, c, x, y, s, arms="down", ang=0): wspr(img, c, lambda k: bunny_img(arms), 260, 400, x, y + 6, s, ang)
def chk_w(img, c, x, y, s, wing=False, ang=0): wspr(img, c, lambda k: chick_img(wing), 200, 210, x, y + 4, s, ang)
def shad(l, x, y, rx, a=60): l.ell(x, y, rx, rx * .11, (40, 60, 90, a))

# ---------------------------------------------------------------- four parks (original simple designs)
@functools.lru_cache(None)
def park(k):
    big = Image.new("RGBA", (W * 2, H * 2)); sky = [((96, 190, 255), (222, 244, 255)), ((255, 196, 170), (255, 240, 214)), ((150, 226, 214), (228, 250, 222)), ((150, 140, 240), (255, 214, 170)), ((90, 196, 250), (236, 250, 230))][k]
    big.paste(vgrad(*sky, W * 2, H * 2)); d = ImageDraw.Draw(big); s = 2
    def el(x, y, rx, ry, c): d.ellipse([(x - rx) * s, (y - ry) * s, (x + rx) * s, (y + ry) * s], fill=c)
    def rc(x0, y0, x1, y1, c, r=0): d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=c)
    def cl(x, y, q, c=WHITE): [el(x + dx * q, y + dy * q, r * q, r * q, c) for dx, dy, r in ((-60, 10, 40), (-20, -15, 52), (35, -5, 45), (75, 12, 34))]; rc(x - 60 * q, y + 10 * q, x + 75 * q, y + 46 * q, c)
    def tr(x, b, q, c, trunk=(150, 104, 70)): rc(x - 14 * q, b - 190 * q, x + 14 * q, b, trunk); [el(x + dx * q, b + dy * q, r * q, r * q, cc) for dx, dy, r, cc in ((-55, -220, 78, darker(c, 14)), (55, -225, 80, darker(c, 14)), (0, -300, 92, c), (-15, -215, 74, c), (40, -250, 40, lighter(c, 22)))]
    if k == 0:
        el(880, 560, 74, 74, (255, 220, 90)); cl(210, 500, 1.1); cl(620, 460, .8); el(180, 1180, 560, 260, (150, 218, 130)); el(900, 1200, 620, 300, (130, 206, 118)); [tr(x, y, q, (86, 180, 100)) for x, y, q in ((60, 1010, .9), (1010, 985, 1.0), (760, 960, .6))]; rc(0, 1040, W, H, (122, 204, 104)); el(540, 1250, 640, 120, (246, 218, 160)); el(540, 1246, 590, 98, (252, 230, 182))
    elif k == 1:
        cl(200, 470, .9, (255, 250, 240)); cl(880, 520, 1.1, (255, 250, 240)); el(540, 1250, 900, 300, (196, 222, 140)); [tr(x, y, q, (255, 168, 196), (140, 100, 90)) for x, y, q in ((40, 1010, 1.1), (300, 975, .7), (800, 975, .75), (1040, 1015, 1.15))]; rc(0, 1050, W, H, (170, 212, 120)); rc(60, 1150, 1020, 1290, (240, 128, 110), 60); rc(84, 1164, 996, 1276, (250, 150, 128), 50)
        rg = random.Random(3); [el(rg.uniform(20, 1060), rg.uniform(1300, 1880), 9, 6, (255, 190, 210)) for _ in range(50)]
    elif k == 2:
        for x, q in ((50, 1.0), (230, .8), (420, .65), (650, .7), (850, .85), (1040, 1.05)): d.polygon([((x - 130 * q) * s, 1040 * s), (x * s, (1040 - 520 * q) * s), ((x + 130 * q) * s, 1040 * s)], fill=(84, 176, 140)); d.polygon([((x - 95 * q) * s, (1040 - 200 * q) * s), (x * s, (1040 - 560 * q) * s), ((x + 95 * q) * s, (1040 - 200 * q) * s)], fill=(108, 198, 156))
        el(540, 1300, 1000, 300, (140, 206, 130)); rc(0, 1080, W, H, (150, 212, 134)); el(540, 1230, 560, 130, (222, 170, 116)); rg = random.Random(5)
        for _ in range(170):
            a, r = rg.uniform(0, 6.28), rg.random() ** .5; x, y = 540 + 540 * r * math.cos(a), 1230 + 118 * r * math.sin(a); rc(x - 13, y - 4, x + 13, y + 4, rg.choice([(200, 146, 94), (236, 190, 140), (184, 130, 84)]), 3)
    elif k == 3:
        el(180, 760, 90, 90, (255, 236, 170)); cl(780, 500, 1.0, (255, 236, 240))
        for j, (x, h, c) in enumerate(((0, 260, (255, 150, 140)), (190, 320, (255, 200, 110)), (380, 240, (140, 210, 220)), (560, 330, (250, 170, 200)), (750, 270, (160, 220, 150)), (930, 310, (255, 180, 120)))):
            rc(x, 1060 - h, x + 170, 1070, c); d.polygon([((x - 14) * s, (1064 - h) * s), ((x + 85) * s, (964 - h) * s), ((x + 184) * s, (1064 - h) * s)], fill=darker(c, 60)); [rc(x + xx, 1100 - h, x + xx + 42, 1156 - h, (255, 246, 190), 6) for xx in (28, 100)]
        rc(0, 1050, W, H, (94, 190, 200)); [el(x, y, 46, 16, c) for x, y, c in ((90, 1130, (255, 214, 90)), (980, 1120, (255, 150, 170)), (150, 1290, (255, 150, 170)), (930, 1300, (255, 214, 90)), (300, 1620, (255, 214, 90)), (800, 1700, (255, 150, 170)))]
    else:
        cl(180, 520, 1.0); cl(860, 480, 1.1); el(540, 1260, 980, 300, (140, 214, 120)); [tr(x, y, q, (96, 190, 110)) for x, y, q in ((70, 1010, 1.0), (1000, 1005, 1.0))]; rc(0, 1060, W, H, (128, 208, 110)); el(540, 1240, 500, 92, (255, 206, 110)); el(540, 1238, 440, 74, (255, 222, 146))
        for y0, x0 in ((430, 0),): d.line([(x * s, (y0 + 90 * math.sin(math.pi * x / W)) * s) for x in range(0, W + 1, 20)], fill=(120, 130, 180), width=8); [d.polygon([((x - 26) * s, (y0 + 90 * math.sin(math.pi * x / W)) * s), ((x + 26) * s, (y0 + 90 * math.sin(math.pi * x / W)) * s), (x * s, (y0 + 62 + 90 * math.sin(math.pi * x / W)) * s)], fill=CONF_COLS[j % 6]) for j, x in enumerate(range(40, W, 77))]
    return big
def bg(k, c):
    z = c.z; bx = [2 * (c.cx - 540 / z), 2 * (c.cy - 760 / z), 2 * (c.cx + 540 / z), 2 * (c.cy + 1160 / z)]
    dx = max(0, -bx[0]) - max(0, bx[2] - 2 * W); dy = max(0, -bx[1]) - max(0, bx[3] - 2 * H); bx = [bx[0] + dx, bx[1] + dy, bx[2] + dx, bx[3] + dy]
    return park(k).resize((W, H), Image.BICUBIC if z > 1.7 else Image.BOX, box=tuple(max(0, v) for v in bx))

# ---------------------------------------------------------------- SLIDE
CHUTE = bez((405, 700), (610, 700), (590, 1130), (860, 1150), 40) + [(900, 1151), (945, 1151)]
def chute_at(u):
    f = max(0, min(1, u)) * (len(CHUTE) - 1); i = min(len(CHUTE) - 2, int(f)); a, b = CHUTE[i], CHUTE[i + 1]; return lerp(a, b, f - i), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
def offs(pts, o):
    r = []
    for i, (x, y) in enumerate(pts): a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; r.append((x - (b[1] - a[1]) / n * o, y + (b[0] - a[0]) / n * o))
    return r
RUNG = [1130 - 88 * k for k in range(5)]
def w_slide(img, c, t, u=0.0, pip=True, joy=False, chick=None, bunny=True, cheer=0):
    l = Lay(c); shad(l, 300, 1196, 150); shad(l, 860, 1200, 190)
    for x, y in ((400, 1190), (700, 1190)): l.line([(x, 720 if x < 500 else 1060), (x, y)], 18, (96, 110, 170))
    for y in RUNG: l.line([(210, y), (310, y)], 20, (255, 120, 150)); l.line([(214, y - 4), (306, y - 4)], 5, (255, 180, 196))
    for x in (205, 315): l.line([(x, 1190), (x, 600)], 20, (70, 130, 230)); l.line([(x - 4, 1180), (x - 4, 606)], 5, (140, 184, 255))
    l.line([(205, 600), (260, 566), (315, 600)], 18, (70, 130, 230)); l.rr(190, 690, 425, 722, 12, (70, 130, 230)); l.flush(img)
    if chick: chk_w(img, c, *chick)
    if pip: (x, y), a = chute_at(u); x = 330 if u <= 0 else x; pip_w(img, c, t, x, y + 4, .62, 0 if u <= 0 else min(38, 14 + a * .5) if u < .97 else 6, 115 if u > 0 or joy else 60, joy)
    l = Lay(c); up, lo = offs(CHUTE, -4), offs(CHUTE, 58); l.poly(up + lo[::-1], (255, 206, 50)); l.poly(offs(CHUTE, 12) + offs(CHUTE, 26)[::-1], (255, 238, 150)); l.line(offs(CHUTE, 58), 12, (238, 90, 84)); l.line(up, 12, (238, 90, 84))
    g = (t * .55) % 1.2                                 # moving gleam
    if g < 1:
        i = int(g * 38); q0, q1 = offs(CHUTE, 6), offs(CHUTE, 48); l.poly(q0[i:i + 2] + q1[i:i + 2][::-1], (255, 250, 215))
    l.flush(img)
    if bunny: bun_w(img, c, 480, 1212 - cheer, .62, "up" if cheer else "down"); 
    if not chick and c.z < 1.4: chk_w(img, c, 100, 1225 - cheer, .85, cheer > 0)
# ---------------------------------------------------------------- SWING
PV = (540, 520)
def rot(px, py, a): ca, sa = math.cos(a), math.sin(a); return lambda x, y: (px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca)
def w_swing(img, c, t, a=0.0, pip=True, kick=0.0, joy=False, cheer=0, friends=True):
    l = Lay(c); [shad(l, x, 1206, 60) for x in (110, 290, 790, 970)]; shad(l, 540 + 470 * math.sin(-a), 1210, 130)
    for x in (200, 880):
        for e in (-90, 90): l.line([(x, 516), (x + e, 1200)], 26, (60, 170, 150)); l.line([(x - 5, 520), (x + e - 5, 1190)], 6, (130, 216, 196))
    l.line([(170, 510), (910, 510)], 34, (255, 190, 60)); l.line([(180, 502), (900, 502)], 8, (255, 224, 140)); l.flush(img); f = rot(*PV, a)
    if pip: x, y = f(540, 1034); pip_w(img, c, t, x, y, .74, -math.degrees(a), 62, joy)
    l = Lay(c, f)
    for sx in (-122, 122):                               # real chain links
        l.ell(540 + sx, 524, 15, 15, (90, 96, 120)); y = 548
        for j in range(18):
            yy = y + j * 26
            if j % 2: l.line([(540 + sx, yy - 13), (540 + sx, yy + 13)], 9, (120, 130, 156))
            else: l.ell(540 + sx, yy, 11, 19, (150, 160, 186)); l.ell(540 + sx, yy, 4.5, 11, (222, 228, 240))
    l.rr(398, 1006, 682, 1046, 18, (226, 48, 58)); l.rr(410, 1011, 670, 1021, 5, (255, 130, 130)); [l.ell(540 + sx, 1026, 9, 9, (150, 30, 44)) for sx in (-122, 122)]
    if pip:
        for sd in (-1, 1): k = kick * math.sin(t * 9 + (sd > 0) * .8); l.line([(540 + sd * 42, 1046), (540 + sd * 42 + 10 * k, 1066 - 10 * abs(k))], 22, (240, 130, 20)); l.ell(540 + sd * 44 + 20 * k, 1078 - 16 * abs(k), 32, 19, ORANGE, -.35 * k)
    l.flush(img)
    if friends: bun_w(img, c, 105, 1235 - cheer, .62, "up" if cheer else "down"); chk_w(img, c, 970, 1240 - cheer, .9, cheer > 0)
# ---------------------------------------------------------------- SPRING HORSE
HB, HP, HC = 1192, 190, (90, 196, 214)
def hxf(a, k):                                           # spring squashes + bends, the horse on top stays rigid
    def f(x, y):
        h = HB - y; hh = h * (1 + k) if h < HP else HP * (1 + k) + (h - HP); w = min(1, max(0, h / HP)); return rot(540, HB, a * w)(x, HB - hh)
    return f
def w_horse(img, c, t, a=0.0, k=0.0, pip=True, joy=False, cheer=0, friends=True):
    f = hxf(a, k); l = Lay(c, f)
    l0 = Lay(c); shad(l0, 540, 1206, 210); l0.rr(430, 1184, 650, 1208, 12, (110, 116, 150)); [l0.ell(x, 1194, 8, 6, (190, 196, 216)) for x in (452, 628)]; l0.flush(img)
    nC = 4; R = 60
    def coil(front):
        for j in range(nC):
            y0 = 1182 - j * 44; pts = []
            for m in range(13): th = math.pi * m / 12; pts.append((540 - R * math.cos(th) if front else 540 + R * math.cos(th), (y0 if front else y0 - 22) - 22 * m / 12 + (13 if front else -13) * math.sin(th)))
            l.line(pts, 19, (236, 96, 120) if front else (170, 60, 90))
            if front: l.line([(x, y - 4) for x, y in pts[2:-2]], 5, (255, 178, 190))
    coil(False); coil(True); l.rr(470, 986, 610, 1012, 10, (110, 116, 150))
    # tail + far neck
    for j in range(5): l.ell(330 - j * 18, 850 + j * 26, 30 - j * 2, 26, (255, 130, 180)); 
    l.flush(img)
    if pip: x, y = f(490, 872); pip_w(img, c, t, x, y, .74, -math.degrees(a), 72, joy)
    l = Lay(c, f)
    for j in range(6): l.ell(668 + j * 13, 850 - j * 36, 34, 30, (255, 130, 180))                # mane
    l.poly([(610, 900), (690, 780), (748, 650), (846, 690), (800, 800), (745, 960), (640, 985)], HC); l.ell(530, 915, 212, 92, HC); l.ell(530, 955, 165, 46, (150, 226, 236))
    l.poly([(748, 662), (752, 588), (792, 640)], HC); l.poly([(758, 648), (760, 610), (780, 640)], (255, 170, 200)); l.ell(822, 690, 92, 56, HC, .35); l.ell(880, 716, 44, 40, (150, 226, 236), .35); l.ell(896, 704, 6, 8, INK); l.line([(862, 738), (884, 746), (904, 738)], 6, INK); l.ell(812, 668, 14, 18, INK); l.ell(817, 661, 5, 6, WHITE); l.ell(790, 706, 15, 10, (255, 150, 180))
    [l.ell(752 - j * 6, 640 + j * 20, 24, 20, (255, 130, 180)) for j in range(3)]
    for x, y, r in ((380, 900, 20), (420, 950, 14), (690, 910, 18), (640, 960, 13)): l.ell(x, y, r, r * .9, WHITE)
    l.rr(384, 846, 596, 888, 20, (255, 196, 50)); l.rr(398, 850, 582, 860, 5, (255, 232, 150)); l.rr(470, 880, 520, 985, 14, (255, 196, 50)); l.ell(495, 990, 40, 13, (110, 116, 150))
    l.line([(640, 770), (724, 756)], 20, (110, 80, 200)); l.ell(640, 770, 15, 15, (255, 196, 50)); l.flush(img)
    if friends: bun_w(img, c, 140, 1236 - cheer, .74, "up" if cheer else "down"); chk_w(img, c, 965, 1236 - cheer, .95, cheer > 0)
# ---------------------------------------------------------------- MERRY-GO-ROUND
RC, RX, RY, RH = (540, 1012), 430, 118, 60
SPOT = [RED, (50, 120, 240), (40, 180, 90)]
def spin_speed(t):
    a, b, c, d = lt("round", 0), lt("round", 1), lt("round", 2), lt("round", 3); s = wi("round", 3, 4)
    if t < b: return .75
    if t < c: return .75 + 2.6 * _sm((t - b) / .5)
    if t < d: return 3.35 - 1.6 * _sm((t - c) / 1.0)
    return 1.75 - 1.35 * _sm((t - d) / (s + .9 - d))
_TH = {}
def spin(t):
    if "a" not in _TH or _TH["k"] != lt("round", 0): x = np.arange(0, DUR + 1, 1 / 60); _TH["a"] = np.cumsum([spin_speed(v) for v in x]) / 60; _TH["k"] = lt("round", 0)
    return float(np.interp(t * 60, np.arange(len(_TH["a"])), _TH["a"]))
def w_round(img, c, t, th=0.0, joy=False, riders=True):
    cx, cy = RC; l = Lay(c); shad(l, cx, cy + RY + RH + 6, 450, 70)
    band = [(cx + RX * math.cos(a), cy + RY * math.sin(a)) for a in (math.pi * j / 48 for j in range(49))]; l.poly(band + [(x, y + RH) for x, y in band[::-1]], (255, 246, 226)); l.line([(x, y + RH) for x, y in band], 10, (120, 90, 210))
    for j in range(18):                                  # spots run round the rim
        a = (th + j * 2 * math.pi / 18) % (2 * math.pi)
        if .06 < a < math.pi - .06: sn = math.sin(a); l.ell(cx + RX * math.cos(a), cy + RY * sn + RH / 2 + 1, 22 * max(.12, sn), 20, SPOT[j % 3])
    l.ell(cx, cy, RX, RY, (120, 90, 210))
    for j in range(12): a0 = th + j * math.pi / 6; l.poly([(cx, cy)] + [(cx + (RX - 14) * math.cos(a0 + m * math.pi / 36), cy + (RY - 5) * math.sin(a0 + m * math.pi / 36)) for m in range(7)], [(255, 214, 90), (255, 168, 120), (255, 240, 190)][j % 3])
    l.flush(img); items = [(0, "post", 0)]
    for j in range(3): items.append((math.sin(th + j * 2.094), "bar", th + j * 2.094)); riders and items.append((math.sin(th + 1.047 + j * 2.094), "pbc"[j], th + 1.047 + j * 2.094))
    for dep, kd, a in sorted(items, key=lambda i: i[0]):
        x, y = cx + RX * .68 * math.cos(a), cy + RY * .68 * math.sin(a); q = 1 + .13 * dep
        if kd == "post": l = Lay(c); l.rr(cx - 22, cy - 300, cx + 22, cy + 8, 14, (255, 120, 150)); [l.line([(cx - 20, cy - 40 - 70 * m), (cx + 20, cy - 66 - 70 * m)], 12, WHITE) for m in range(4)]; l.ell(cx, cy - 318, 36, 36, (255, 200, 60)); l.ell(cx - 10, cy - 328, 9, 9, WHITE); l.flush(img)
        elif kd == "bar":
            l = Lay(c); p0, p1 = (cx + RX * .3 * math.cos(a), cy + RY * .3 * math.sin(a)), (cx + RX * .92 * math.cos(a), cy + RY * .92 * math.sin(a)); up = 165 * q; pts = [p0, (p0[0], p0[1] - up * .8), (lerp(p0, p1, .15)[0], lerp(p0, p1, .15)[1] - up), (lerp(p0, p1, .85)[0], lerp(p0, p1, .85)[1] - up), (p1[0], p1[1] - up * .8), p1]; l.line(pts, 17 * q, (60, 150, 230)); l.line([(u - 3, v - 4) for u, v in pts[2:4]], 5, (160, 210, 255)); l.flush(img)
        elif kd == "p": pip_w(img, c, t, x, y + 14, .68 * q, 5 * math.sin(t * 4), 95 if joy else 45, joy)
        elif kd == "b": bun_w(img, c, x, y + 12, .66 * q, "up" if joy else "down", -4 * math.sin(t * 4))
        else: chk_w(img, c, x, y + 12, .92 * q, joy)

# ---------------------------------------------------------------- strip of lenses, zoom bar, headlines
STC = [YEL, (255, 130, 120), LAV, AQUA]
CLOSE = [Cam(6.4, 640, 925), Cam(3.0, 540, 985), Cam(3.7, 540, 1092), Cam(3.5, 540, 1160)]
THUMB_T = [0, 0, 0, .9]
def world(k, img, c, t, **kw): [w_slide, w_swing, w_horse, w_round][k](img, c, t, **kw)
@functools.lru_cache(None)
def lens_img(k, full, R=57):
    c = FULL if full else CLOSE[k]; im = bg(k, c); kw = [dict(u=.45, joy=True, bunny=False, chick=(-300, 0, 1)), dict(a=-.35, joy=True, friends=False, pip=full), dict(friends=False, joy=True, a=.05), dict(th=.45, joy=True)][k]; world(k, im, c, 1.0, **kw)
    sq = im.crop((90, 440, 990, 1240) if full else (240, 460, 840, 1060)).resize((R * 4, R * 4), Image.LANCZOS); m = Image.new("L", (R * 4, R * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, R * 4 - 1, R * 4 - 1], fill=255); sq.putalpha(m); return sq.resize((R * 2, R * 2), Image.LANCZOS)
def draw_strip(img, t, mode=None):
    lay = Image.new("RGBA", (W * 2, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); zs = []
    for k in range(4):
        nt = noun_t(k); on = t >= nt or mode == "all"; cur = lt(THEMES[k], 0) <= t < nt; z = 1 + .25 * pulse(t, [nt], .5) + (.05 * math.sin(t * 8) if cur else 0) + (.1 * max(0, math.sin(t * 6 - k * 1.2)) if mode == "all" else 0); zs.append((on, cur, z)); x, y, R = (240 + k * 190) * 2, 136, 66 * z * 2
        d.line([(x + R * .72, y + R * .72), (x + R * 1.12, y + R * 1.12)], fill=DEEP, width=34); d.line([(x + R * .72, y + R * .72), (x + R * 1.1, y + R * 1.1)], fill=STC[k], width=22); d.ellipse([x - R - 6, y - R - 6, x + R + 6, y + R + 6], fill=DEEP); d.ellipse([x - R, y - R, x + R, y + R], fill=STC[k] if on or cur else (206, 214, 232))
    comp(img, lay.resize((W, 170), Image.LANCZOS), 0, 262); d = ImageDraw.Draw(img)
    for k, (on, cur, z) in enumerate(zs):
        x, y = 240 + k * 190, 330
        if on or cur: sp = lens_img(k, on); sp = sp.resize((int(sp.width * z), int(sp.height * z)), Image.BICUBIC); comp(img, sp, x - sp.width / 2, y - sp.height / 2)
        if not on: outlined(d, (x, y + 4), "?", font(70, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
def zoom_bar(img, z, zmax=5.5):
    lay = Image.new("RGBA", (160, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle([40, 0, 120, 999], 40, fill=(255, 255, 255, 235)); d.rounded_rectangle([72, 100, 88, 900], 8, fill=(190, 200, 226))
    for y, v in ((52, 0), (948, 1)): d.rounded_rectangle([56, y - 7, 104, y + 7], 6, fill=DEEP); v or d.rounded_rectangle([73, y - 24, 87, y + 24], 6, fill=DEEP)
    y = 880 - 760 * max(0, min(1, math.log(z) / math.log(zmax))); d.rounded_rectangle([72, y, 88, 900], 8, fill=ORANGE); d.ellipse([40, y - 40, 120, y + 40], fill=DEEP); d.ellipse([50, y - 30, 110, y + 30], fill=ORANGE); comp(img, lay.resize((80, 500), Image.LANCZOS), 14, 520)
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(140 * (.6 + .4 * max(0, q))), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {("slide", 0): ("1, 2, 3!", "Climb up, one at a time", YEL), ("slide", 1): ("WHAT IS IT?", "It's shiny and yellow...", YEL), ("slide", 2): ("ZOOM OUT!", "Say your guess!", AQUA), ("slide", 3): ("FEET FIRST!", "Sit down, then... wheee!", LEAF),
       ("swing", 0): ("LOOK CLOSE!", "2 chains and 1 red seat", (255, 140, 130)), ("swing", 1): ("HOLD ON!", "Kick your feet with Pip!", ORANGE), ("swing", 2): ("ZOOM OUT!", "Say your guess!", AQUA), ("swing", 3): ("SO HIGH!", "Swing side to side!", YEL),
       ("horse", 0): ("UP AND DOWN!", "It's a curly spring...", PINK), ("horse", 1): ("WOBBLE!", "Wobble like jelly!", LAV), ("horse", 2): ("ZOOM OUT!", "Say your guess!", AQUA), ("horse", 3): ("BOING, BOING!", "Bounce with Pip!", ORANGE),
       ("round", 0): ("SPOT THE SPOTS!", "Red, blue and green", LEAF), ("round", 1): ("SO FAST!", "What spins round and round?", ORANGE), ("round", 2): ("ZOOM OUT!", "Say your guess!", AQUA), ("round", 3): ("NICE AND SLOW", "Hold on to the bar", LAV)}
FOUND = [("IT'S A SLIDE!", YEL), ("IT'S A SWING!", ORANGE), ("BOUNCY HORSE!", PINK), ("MERRY-GO-ROUND!", LEAF)]
def label(img, t, k, r):
    th = THEMES[k]; L = LAB[(th, r)]; t0 = lt(th, r)
    if r == 2 and t >= noun_t(k): L = (FOUND[k][0], "Did you guess it?", FOUND[k][1]); t0 = noun_t(k)
    headline(img, *L, ease_back(min(1, (t - t0) / .35 + .15))); draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"climb": LEAF, "ladder": PINK, "one": YEL, "two": YEL, "three": YEL, "shiny": YEL, "see": AQUA, "zoom": AQUA, "out": AQUA, "slide": YEL, "feet": ORANGE, "first": LEAF, "down": PINK, "glide": YEL, "chains": (200, 210, 235), "red": (255, 110, 110), "seat": (255, 110, 110), "hold": LEAF, "tight": YEL, "kick": ORANGE, "swing": ORANGE, "high": YEL, "laugh": PINK, "sing": AQUA, "spring": PINK, "up": YEL, "bounce": ORANGE, "wobble": LAV, "around": AQUA,
        "bouncy": PINK, "horse": AQUA, "boing": YEL, "course": LEAF, "spots": YEL, "blue": PIPC, "green": LEAF, "fastest": ORANGE, "spin": YEL, "seen": AQUA, "round": LEAF, "go": YEL, "bar": PIPC, "slow": LAV, "take": YEL, "turn": PINK, "all": AQUA, "join": LEAF, "in": LEAF, "playground": YEL, "guess": PINK, "pip": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- Pip the guesser (big in front of the close-up, holds a magnifying glass)
@functools.lru_cache(None)
def magni(): return aa_layer((220, 320), lambda d, s: (RR(d, s, 96, 180, 124, 312, 14, ORANGE), E_(d, s, 110, 105, 100, 100, DEEP), E_(d, s, 110, 105, 90, 90, YEL), E_(d, s, 110, 105, 74, 74, (214, 240, 255)), E_(d, s, 84, 78, 20, 12, WHITE)))
def E_(d, s, x, y, rx, ry, col): ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)
def RR(d, s, x0, y0, x1, y1, r, col, **kw): d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=col, **kw)
def fpip(img, t, q=1.0, x=835, joy=False, flip=70, glass=True):
    if q <= 0: return
    lay = Image.new("RGBA", (800, 640), (0, 0, 0, 0)); b = 12 * abs(math.sin(math.pi * beat_info(t)[0])); sp = pip_sprite(flip, singing(t), (t % 3.7) < .12, joy, 2).resize((418, 484), Image.LANCZOS); comp(lay, sp, 310, 130 - b)
    if glass: a = math.radians(20 + flip); m = magni().rotate(18 + 6 * math.sin(t * 4), resample=Image.BICUBIC, expand=True); m = m.resize((int(m.width * .85), int(m.height * .85)), Image.BICUBIC); gx, gy = 310 + 1.1 * (190 - 105 - (40 * math.cos(a) + 132 * math.sin(a))), 130 - b + 1.1 * (210 - 40 * math.sin(a) + 132 * math.cos(a)); comp(lay, m, gx - m.width / 2 - 20, gy - m.height * .80)
    al = lay.getchannel("A").resize((400, 320)).filter(ImageFilter.MaxFilter(9)).resize((800, 640), Image.BICUBIC); o = Image.new("RGBA", lay.size, (255, 255, 255, 0)); o.putalpha(al); o.alpha_composite(lay); comp(img, o, x - 519, 1240 - 620 + 760 * (1 - q))

# ---------------------------------------------------------------- scenes
ST = [Cam(3.6, 262, 938), Cam(3.5, 545, 720), Cam(4.2, 540, 1092), Cam(3.5, 540, 1160)]     # verse opening shots
def cam_at(k, t):
    th = THEMES[k]; r = role_at(t, th)
    if r == 0:
        if k == 1: return cam_mix(ST[1], Cam(3.1, 560, 1000), _sm((t - wi(th, 0, 3)) / (wi(th, 0, 6) - wi(th, 0, 3))))
        c = ST[k]; e = 1 + .06 * _sm((t - lt(th, 0)) / BAR); return Cam(c.z * e, c.cx, c.cy)
    if r == 1:
        a = Cam(3.1, 560, 1000) if k == 1 else Cam(ST[k].z * 1.06, ST[k].cx, ST[k].cy); return cam_mix(a, CLOSE[k], _sm((t - lt(th, 1)) / .55))
    if r == 2: q = sum(w * _sm((t - wi(th, 2, i) + d) / .34) for i, w, d in ((0, .34, .02), (2, .33, .02), (4, .33, .16))); return cam_mix(CLOSE[k], FULL, q)
    return FULL
def cheer_at(t, k): n = noun_t(k); return hop_arc(t, [n, n + 2 * E, lt(THEMES[k], 3) + 4 * E], .4, 40)
def question(img, t, t0, items):
    d = ImageDraw.Draw(img)
    for j, (x, y, s, c) in enumerate(items):
        p = pop_in(t, t0 + .12 * j, .35)
        if p > .05: outlined(d, (x, y + 12 * math.sin(t * 4 + j)), "?", font(max(12, int(s * p)), True), c, stroke=WHITE, sw=10, anchor="mm")
def verse(k, t):
    th = THEMES[k]; r = role_at(t, th); c = cam_at(k, t); img = bg(k, c); ch = cheer_at(t, k); nt = noun_t(k); found = t >= nt; fq = _sm((t - lt(th, 0)) / .35 + (0 if k else .25))
    if k == 0:
        u = 0; chick = None
        if r == 0:
            n = [wi(th, 0, i) for i in (3, 4, 5)]; j = sum(t >= v - .16 for v in n); ys = [1130, 1042, 954, 866]; y = ys[j] if j == 0 else ys[j - 1] + (ys[j] - ys[j - 1]) * _sm((t - n[j - 1] + .16) / .2); chick = (258, y - 8 - hop_arc(t, n, .3, 14), .33, True)
        if r == 3: a, b = wi(th, 3, 4) - .12, wi(th, 3, 6) + .28; u = max(0.001, ((t - a) / (b - a)) ** 1.35 if t > a else 0); u = min(1, u)
        w_slide(img, c, t, u=u, joy=found, chick=chick, cheer=ch if found else 0, pip=r >= 1, bunny=c.z < 1.4)
        d = ImageDraw.Draw(img)
        if r == 0:
            for j in range(3):
                p = pop_in(t, n[j], .3)
                if p > 0: x, y = c.P(170, ys[j + 1]); outlined(d, (x, y), str(j + 1), font(max(10, int(150 * p)), True), (PINK, YEL, LEAF)[j], stroke=DEEP, sw=12, anchor="mm")
        if r == 1: twinkles(img, t, wi(th, 1, 2) - .1, (150, 480, 900, 1000), 14, 1.6, 4); burst2(img, t, wi(th, 1, 2), "SHINY!", 420, 560, YEL, .9, 130, DEEP); question(img, t, wi(th, 1, 3), ((260, 640, 190, PINK), (520, 520, 150, AQUA)))
        if r == 3:
            burst2(img, t, wi(th, 3, 0), "SIT DOWN...", 740, 640, AQUA, .9, 96, DEEP); burst2(img, t, wi(th, 3, 4), "WHEEE!", 720, 620, YEL, 1.1, 150, DEEP)
            if 0 < u < 1 and u > .02: (x, y), a = chute_at(u); [d.line([(x - 60 - 26 * j, y - 210 + 44 * j), (x - 170 - 26 * j, y - 270 + 44 * j)], fill=(255, 255, 255), width=10) for j in range(3)]
    elif k == 1:
        A = .05 * math.sin(t * 2.6) if r < 2 else 0
        if r == 2: A = .07 * math.sin(t * 2.6)
        if r == 3: A = .50 * _sm((t - lt(th, 3)) / 1.0) * math.sin(2 * math.pi * (t - lt(th, 3)) / (BAR * .75))
        w_swing(img, c, t, a=A, pip=r >= 1, kick=1.0 if r != 2 else .5, joy=found, cheer=ch if found else 0)
        if r == 0: burst2(img, t, wi(th, 0, 0), "TWO!", 700, 560, YEL, .7, 140, DEEP); burst2(img, t, wi(th, 0, 4), "ONE!", 560, 560, AQUA, .6, 140, DEEP); burst2(img, t, wi(th, 0, 5), "RED!", 560, 560, (255, 90, 90), .9, 160, DEEP)
        if r == 1: burst2(img, t, wi(th, 1, 2), "TIGHT!", 540, 1150, YEL, .7, 120, DEEP); burst2(img, t, wi(th, 1, 4), "KICK! KICK!", 540, 1160, ORANGE, 1.1, 130, DEEP)
        if r == 3: notes_up(img, t, wi(th, 3, 4), 300, 760, 1.2, 4, 3); notes_up(img, t, wi(th, 3, 6), 780, 760, 1.2, 4, 5); burst2(img, t, wi(th, 3, 2), "WEEE!", 540, 620, YEL, .9, 140, DEEP)
    elif k == 2:
        hits = [wi(th, 0, i) for i in (2, 4, 6)] + [wi(th, 1, i) for i in (0, 2, 4)] + [wi(th, 2, 0), wi(th, 2, 2), nt] + [wi(th, 3, i) for i in (0, 1, 2, 3, 5)]; kk = aa = 0
        for j, v in enumerate(hits):
            if 0 <= t - v < 1.4: e = math.exp(-(t - v) * 3.0); kk += -.26 * e * math.cos((t - v) * 15); aa += .24 * (1 if j % 2 else -1) * e * math.sin((t - v) * 9) * (1 if v >= wi(th, 1, 0) - .01 else .25)
        kk = max(-.34, min(.34, kk)); hop = 0; w_horse(img, c, t, a=aa, k=kk, joy=found, cheer=ch if found else 0)
        if r == 0: [burst2(img, t, wi(th, 0, i), s, x, y, cc, .6, 130, DEEP) for i, s, x, y, cc in ((4, "UP!", 330, 560, YEL), (6, "DOWN!", 330, 980, AQUA))]
        if r == 1: burst2(img, t, wi(th, 1, 0), "BOING!", 380, 540, YEL, .7, 130, DEEP); burst2(img, t, wi(th, 1, 2), "WOBBLE!", 400, 540, LAV, .7, 130, DEEP); question(img, t, wi(th, 1, 4), ((250, 600, 190, ORANGE), (330, 960, 130, AQUA)))
        if r == 3: [burst2(img, t, wi(th, 3, i), "BOING!", x, y, cc, .5, 110, DEEP) for i, x, y, cc in ((0, 200, 620, YEL), (1, 860, 500, PINK), (2, 200, 520, LEAF))]; burst2(img, t, wi(th, 3, 3), "AGAIN!", 840, 500, ORANGE, .9, 120, DEEP)
    else:
        sp = spin_speed(t); w_round(img, c, t, spin(t), joy=found, riders=r >= 2)
        d = ImageDraw.Draw(img)
        if sp > 2.2 and c.z > 1.2: [d.rounded_rectangle([x := ((j * 337 + t * 2600) % 1500) - 300, y, x + 230, y + 12], 6, fill=WHITE) for j, y in enumerate((520, 610, 700, 1050, 1120))]
        if r == 0: [burst2(img, t, wi(th, 0, i), s, x, 540, cc, .8, 130, DEEP) for i, s, x, cc in ((2, "RED!", 340, (255, 90, 90)), (4, "BLUE!", 460, PIPC), (6, "GREEN!", 400, LEAF))]
        if r == 1: burst2(img, t, wi(th, 1, 0), "ZOOOM!", 430, 560, YEL, .8, 140, DEEP); question(img, t, wi(th, 1, 2), ((220, 580, 190, PINK), (470, 540, 150, LAV)))
        if r == 3: burst2(img, t, wi(th, 3, 0), "HOLD ON!", 540, 480, YEL, .8, 100, DEEP); burst2(img, t, wi(th, 3, 6), "S L O W", 540, 480, LAV, 1.0, 110, DEEP)
    if r < 2 and not (k == 1 and r == 1): fpip(img, t, fq, glass=k > 0 or r > 0)
    elif r == 1: fpip(img, t, 1 - _sm((t - lt(th, 1)) / .3))
    elif r == 2 and k != 1: fpip(img, t, 1 - _sm((t - lt(th, 2) - .05) / .35))
    if r < 2 or t < nt: zoom_bar(img, c.z)
    if r == 2:
        fl = max(0, 1 - abs(t - nt - .02) / .09)          # soft camera flash when the picture is complete
        if fl > 0: img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), .45 * fl)
        confetti(img, t, nt, 1.5, 26, 3 + k, 460)
    label(img, t, k, r); return img

PX, PG, PS = 540, 1212, 1.42                               # intro/outro Pip; eye = the very first and last picture
EYE = Cam(11.5, PX + 40 * PS + 3, PG + 6 * PS - 440 * PS + 130 * PS)
def intro_world(c, t, joy=False, blink=False, flip=20, mouth=None, hop=0):
    img = bg(4, c)
    if c.z < 3: l = Lay(c); shad(l, PX, PG, 200); shad(l, 160, 1226, 90); shad(l, 935, 1226, 80); l.flush(img); bun_w(img, c, 160, 1225 - hop, .95, "up"); chk_w(img, c, 935, 1230 - hop, 1.2, True)
    pip_w(img, c, t, PX, PG, PS, 0, flip, joy, blink, mouth, ks=(2, 6)); return img
def scene_intro(t):
    z0 = TITLE_T[1] - .05; q = _sm((t - z0) / .6); done = TITLE_T[-1]
    if t < z0:
        img = intro_world(Cam(EYE.z * (1 - .09 * t), EYE.cx, EYE.cy), t, blink=.86 < t % 1.3 < .98, mouth=False); d = ImageDraw.Draw(img); z = 1 + .04 * math.sin(t * 9); big_word(d, (540, 150), "WHAT IS THIS?", int(150 * z), YEL)
        outlined(d, (540, 300), "Guess before we zoom out!", font(64, True), WHITE, stroke=DEEP, sw=10, anchor="mm")
    else:
        img = intro_world(cam_mix(Cam(EYE.z * (1 - .09 * z0), EYE.cx, EYE.cy), FULL, q), t, joy=t > done, flip=20 if q < 1 else wave_flip(t), hop=hop_arc(t, [TITLE_T[2], done], .4, 50)); d = ImageDraw.Draw(img); z = .5 + .5 * ease_back(min(1, (t - z0) / .4)); big_word(d, (540, 120), "PLAYGROUND", int(160 * z), YEL); big_word(d, (540, 285), "ZOOM!", int(180 * z), AQUA)
        if t > TITLE_T[2]: big_word(d, (540, 425), "Guess with Pip!", int(100 * ease_back(min(1, (t - TITLE_T[2]) / .3 + .2))), PINK)
        confetti(img, t, done, 1.6, 26, 4, 520)
    draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); return img
def panel(k, t):
    img = bg(k, FULL); s = 2 * math.pi * t / (BAR * .5)
    if k == 0: u = ((t - wi("outro", 0, 0)) / 1.1) % 1.25; w_slide(img, FULL, t, u=min(1, max(.001, u) ** 1.3), joy=True, bunny=False)
    elif k == 1: w_swing(img, FULL, t, a=.42 * math.sin(s), joy=True, kick=1, friends=False)
    elif k == 2: w_horse(img, FULL, t, a=.13 * math.sin(s), k=.2 * math.sin(2 * s), joy=True, friends=False)
    else: w_round(img, FULL, t, 2.2 * t, joy=True)
    return img.crop((60, 440, 1020, 1240)).resize((492, 410), Image.LANCZOS)
def scene_outro(t):
    b = lt("outro", 1)
    if t < b:
        img = vgrad((120, 110, 230), (90, 190, 240)).convert("RGBA"); d = ImageDraw.Draw(img)
        for k, i in enumerate((0, 2, 4, 6)):
            p = ease_back(min(1, max(0, (t - wi("outro", 0, i) + .06) / .32)))
            x, y = 36 + (k % 2) * 516, 426 + (k // 2) * 430
            if p <= .05: d.rounded_rectangle([x, y, x + 492, y + 410], 40, fill=(255, 255, 255)); outlined(d, (x + 246, y + 210), "?", font(200, True), STC[k], stroke=DEEP, sw=10, anchor="mm"); continue
            sp = panel(k, t); m = Image.new("L", sp.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 491, 409], 40, fill=255); sp.putalpha(m); d.rounded_rectangle([x - 10, y - 10, x + 502, y + 420], 48, fill=STC[k])
            sp = sp.resize((max(2, int(492 * p)), max(2, int(410 * p))), Image.BICUBIC) if p != 1 else sp; comp(img, sp, x + 246 - sp.width / 2, y + 205 - sp.height / 2)
        headline(img, "WE FOUND 4!", "Which one is YOUR favourite?", YEL, 1); draw_strip(img, t, "all"); return img
    ks = [wi("outro", 1, k) for k in range(7)]; end = t >= END_T; zq = _sm((t - (DUR - .7)) / .66); c = cam_mix(FULL, EYE, zq); hy = hop_arc(t, [ks[4], ks[6], END_T, END_T + BAR * .25], .4, 55)
    img = bg(4, c)
    if zq < .7:
        l = Lay(c); [shad(l, x, 1226, r) for x, r in ((160, 90), (935, 80), (540, 200))]; l.flush(img)
        bun_w(img, c, 160, 1225 - hy - hop_arc(t, [ks[1]], .4, 120), .95, "up"); chk_w(img, c, 935, 1230 - hy - hop_arc(t, [ks[2]], .4, 120), 1.2, True)
    pip_w(img, c, t, PX, PG - (hop_arc(t, [ks[0]], .4, 90) + hy * .6) * (1 - zq), PS, 0, 20 if zq > 0 else wave_flip(t), t > ks[6] and not end, False if zq > 0 else None, False if zq > .3 else None, ks=(2, 6)); d = ImageDraw.Draw(img)
    if not end:
        [burst2(img, t, ks[j], s, x, 620 if j else 510, cc, .4, 100, DEEP) for j, s, x, cc in ((0, "PIP!", 540, PIPC), (1, "BUNNY!", 240, BUNC), (2, "CHICK!", 860, YEL))]; headline(img, "TAKE TURNS!", "Then everyone can play!", PINK, 1); draw_strip(img, t, "all"); hearts_up(img, t, ks[4], 540, 700, 1.5, 9, 4)
    elif zq < .15:
        z = .6 + .4 * ease_back(min(1, (t - END_T) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "See you soon!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1370), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1465), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    if zq < .1: confetti(img, t, ks[6], 1.8, 30, 8, 440); confetti(img, t, END_T, 2.0, 28, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "outro": scene_outro, **{th: functools.partial(verse, k) for k, th in enumerate(THEMES)}}

def scene_frame(theme, t):                                # no fade in / out: last frame = first frame, the Short loops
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

