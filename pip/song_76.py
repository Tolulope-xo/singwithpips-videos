"""Sing with Pip #76 — "Guess My Job! Dress Up with Pip!" — original GUESS-THE-JOB song about people who help us.
A mystery Pip (dark shape, only the clues are in colour) does a job in lines 1-2, line 3 asks "Who am I?", line 4 is the reveal in a
full outfit: FIREFIGHTER (engine + hose), BUILDER (yellow hat + bricks), BAKER (dough + oven), PILOT (silver plane).
NEW HAT RAIL strip: four pegs with "?" that fill up with the four hats. Original rhyme, original tune (Bb major, 74 BPM
"dress-up mambo": piano montuno, tumbao bass, congas, cowbell, guiro, trumpets). Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 74
E = 60 / BPM / 2
BAR = 8 * E
TOTAL_BARS = 21
DUR = TOTAL_BARS * BAR
SR = 44100
_FD = "/usr/share/fonts/truetype/google-fonts/"
FONT = _FD + "Poppins-Bold.ttf" if os.path.exists(_FD + "Poppins-Bold.ttf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_X = _FD + "Poppins-ExtraBold.ttf" if os.path.exists(_FD + "Poppins-ExtraBold.ttf") else "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
NAVY = (30, 42, 66)
ORANGE = (255, 150, 30)
DEEP = (30, 40, 110)
YEL = (255, 215, 40)
GOLD = (255, 190, 30)
PINK = (255, 120, 170)
PIPC = (90, 165, 255)
BUNC = (185, 130, 245)
RED = (232, 52, 60)
BLUE = (70, 140, 240)
GREEN = (40, 165, 85)
INK = (55, 35, 60)
WHITE = (255, 255, 255)
ICE = (120, 200, 255)
MINT = (80, 205, 165)
WARM = (255, 196, 90)
WOOD = (176, 116, 66)
SNOW = (246, 250, 255)
LAV = (175, 150, 255)
LEAF = (90, 200, 90)
THEMES = ["fire", "build", "bake", "pilot"]
TCOL = {"fire": (255, 84, 70), "build": (255, 170, 30), "bake": (255, 130, 165), "pilot": (80, 175, 255)}
AQUA = (110, 225, 235)
SIL = (98, 82, 196)
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (Bb major: Bb-Gm | Eb-F | Cm-F | F-Bb)
M1 = ["F5", "D5", "F5", "Bb5", "G5", "D5", "G5"]
M2 = ["Bb5", "G5", "Eb5", "G5", "A5", "C6", "A5"]
M3 = ["C5", "Eb5", "G5", "G5", "F5", "A5", "C6"]
M4 = ["C6", "A5", "F5", "A5", "Bb5", "D6", "Bb5"]
MEL = [M1, M2, M3, M4]
Q_ = "Who am I? Come take a guess!"
VERSES = [
    ("fire", ["Big red en-gine, flash-ing light,", "Spray the hose with all my might!", Q_, "Fire-fight-er Pip! Yes, yes, yes!"]),
    ("build", ["Yel-low hat up-on my head,", "Stack the bricks in rows of red!", Q_, "Build-er Pip! Oh yes, yes, yes!"]),
    ("bake", ["Squish the dough and roll it round,", "In the ov-en, warm and browned!", Q_, "Bak-er Pip! Oh yes, yes, yes!"]),
    ("pilot", ["Up a-bove the clouds I fly,", "Sil-ver wings a-cross the sky!", Q_, "Pi-lot Pip! Oh yes, yes, yes!"]),
]
OUTRO = ["Big or small, what will you be?", "Dream it, try it, just like me!"]
TITLE_WORDS = ["Guess", "my", "job", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL)): add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], M2, "outro", 0)
add_line(19, OUTRO[1], M4, "outro", 1)

def retime_default():
    for i, L in enumerate(LINES):
        L["t"] = L["bar"] * BAR
        L["end"] = LINES[i + 1]["bar"] * BAR if i + 1 < len(LINES) else 20 * BAR
        L["syl"] = [L["t"] + k * E for k in range(7)]
        wt, we, k = [], [], 0
        for w, n in L["words"]:
            wt.append(L["syl"][k]); k += n
            we.append(L["t"] + k * E - 0.05)
        L["wt"], L["we"] = wt, we
retime_default()

SCENES = [("intro", 0, 2), ("fire", 2, 6), ("build", 6, 10), ("bake", 10, 14), ("pilot", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def line_t(th, role): return line_of(th, role)["wt"][0]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def l2_t(th): return line_t(th, 1) - .12
def ask_t(th): return line_t(th, 2) - .15
def rev_t(th): return line_t(th, 3) - .04
def yes_t(th): return [wi(th, 3, k) for k in ((2, 3, 4) if th == "fire" else (3, 4, 5))]
def brick_ts(): a, b = wi("build", 1, 0), line_of("build", 1)["we"][-1]; return [a + (b - a) * k / 11 for k in range(12)]
INTRO_SW = [0.0, 0.28, 0.56, 0.84]

def sfx_events():
    ev = [(s + .02, ("pop", k)) for k, s in enumerate(INTRO_SW)] + [(0.0, ("tada", 0)), (TITLE_T[-1], ("tada", 1))]
    for k, th in enumerate(THEMES):
        ev += [(verse_t(th) + .02, ("whoosh", k)), (ask_t(th), ("roll", 0)), (rev_t(th), ("tada", k)), (rev_t(th) - .1, ("whoosh", k))] + [(y, ("pop", j + 1)) for j, y in enumerate(yes_t(th))]
        ev += [(wi(th, 2, 2), ("ding", 1)), (wi(th, 2, 6), ("ding", 3))]
    ev += [(wi("fire", 0, 0) + .42 * k, ("siren", k)) for k in range(5)] + [(wi("fire", 1, 0), ("spray", 0)), (wi("fire", 1, 6), ("hiss", 0))]
    ev += [(wi("build", 0, 1), ("clonk", 0)), (wi("build", 0, 2), ("boing", 1))] + [(b, ("clonk", 1 + k % 3)) for k, b in enumerate(brick_ts())]
    ev += [(wi("bake", 0, 0), ("squish", 0)), (wi("bake", 0, 2), ("squish", 1)), (wi("bake", 0, 4), ("whoosh", 1)), (wi("bake", 1, 0), ("clonk", 3)), (line_of("bake", 1)["we"][-1] - .05, ("ding", 2))]
    ev += [(wi("pilot", 0, 0), ("up", 0)), (wi("pilot", 1, 0), ("ding", 3)), (wi("pilot", 1, 2), ("whoosh", 2)), (wi("pilot", 1, 4), ("up", 1))]
    ev += [(wi("outro", 0, 0), ("boing", 0)), (wi("outro", 0, 2), ("pop", 2)), (wi("outro", 1, 0), ("up", 2)), (wi("outro", 1, 2), ("pop", 0)), (wi("outro", 1, 6), ("tada", 2))]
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
    def piano(m, d=0.55):
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0005 * k * k) * t) * np.exp(-t * (3.2 + 1.6 * k)) / k ** 1.15 for k in range(1, 8)) * np.minimum(1, t / .003) * np.clip((d - t) / .05, 0, 1)
    @functools.lru_cache(None)
    def bass(m, d=.5):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 7) + .25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)) * np.exp(-t * 4) * np.minimum(1, t / .005) * np.clip((d - t) / .05, 0, 1)
    @functools.lru_cache(None)
    def tpt(m, d):
        t = T(d); ph = 2 * np.pi * np.cumsum(midi_f(m) * (1 - .02 * np.exp(-t * 40) + .003 * np.sin(2 * np.pi * 5.5 * t))) / SR
        br = np.minimum(1, t / .03); return sum(np.sin(k * ph) / k ** (1.7 - .6 * br) for k in range(1, 10)) * np.minimum(1, t / .018) * np.clip((d - t) / .05, 0, 1)
    @functools.lru_cache(None)
    def conga(kind):
        t = T(.32); f0 = (230, 175, 330)[kind]; y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.exp(-t * 60))) / SR) * np.exp(-t * (13, 10, 34)[kind]); return y + noise(.32, 900, 3500, 90 + kind) * np.exp(-t * 90) * .4
    @functools.lru_cache(None)
    def bell(hi=0):
        t = T(.18); return (np.sign(np.sin(2 * np.pi * (560 + 80 * hi) * t)) + np.sign(np.sin(2 * np.pi * (845 + 120 * hi) * t))) * np.exp(-t * 24)
    @functools.lru_cache(None)
    def guiro(d):
        t = T(d); return noise(d, 2500, 7500, 41) * (np.sin(2 * np.pi * 42 * t) > .1) * np.sin(np.pi * np.minimum(1, t / d)) ** .5
    @functools.lru_cache(None)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 12)) * np.exp(-t * 5.2) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def marimba(m, d=.5):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)) * np.exp(-t * 9) * np.minimum(1, t / .003)
    @functools.lru_cache(None)
    def snap():
        t = T(.12); return noise(.12, 1400, 4200, 61) * np.exp(-t * 55)
    def slide(d, f0, f1):
        t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    CH = {"Bb": (62, 65, 70), "Gm": (62, 67, 70), "Eb": (63, 67, 70), "F": (60, 65, 69), "Cm": (60, 63, 67), "F7": (63, 65, 69)}
    ROOT = {"Bb": 46, "Gm": 43, "Eb": 39, "F": 41, "Cm": 48, "F7": 41}
    V = [["Bb", "Gm"], ["Eb", "F"], ["Cm", "F7"], ["F", "Bb"]]
    bars = [["Bb", "Eb"], ["F", "F7"]] + V * 4 + [["Eb", "F"], ["F7", "Bb"], ["Bb"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; inv = 2 <= b < 18; role = (b - 2) % 4 if inv else None; vi = (b - 2) // 4 if inv else None; half = BAR / 2
        if b == 20:
            for m in (58, 62, 65, 70, 74): add(piano(m, 1.8), t0, .1); add(tpt(m + 12 if m < 62 else m, .3), t0, .03)
            add(bass(34, 1.4), t0, .4); add(conga(1), t0, .3)
            for j, m in enumerate((70, 74, 77, 82, 86)): add(glock(m + 12, 1.2), t0 + .25 + j * .1, .06)
            for j in range(8): add(conga(j % 3), t0 + Q * 2 + j * S16, .12)
            continue
        if role == 2:          # suspense: snaps, low pizzicato, a drum roll that grows
            for ci, ch in enumerate(chs):
                for k in range(4): add(bass(ROOT[ch] + (0, 3, 7, 3 if ch == "Cm" else 4)[k] - (12 if ROOT[ch] > 46 else 0), .22), t0 + ci * half + k * Q / 2, .3)
                add(piano(CH[ch][1] + 12, .2), t0 + ci * half + Q * .75, .05)
            for k in (1, 3): add(snap(), t0 + k * Q, .22)
            for j in range(12): add(conga(1), t0 + BAR - 12 * S16 / 1.5 + j * S16 / 1.5, .02 + .012 * j)
        else:
            for ci, ch in enumerate(chs):
                cv, r = CH[ch], ROOT[ch]; h0 = t0 + ci * half
                add(bass(r), h0, .34); add(bass(r + 7 if r < 44 else r - 5, .4), h0 + 3 * S16, .26); add(bass(r + (12 if r < 40 else 0), .4), h0 + 6 * S16, .26)     # tumbao
                pat = [(0, (2, -1)), (2, (1,)), (3, (2, -1)), (5, (1,)), (6, (2, -1)), (7, (0,))]                        # montuno in octaves
                if vi == 2: pat = [(0, (0, 1)), (2, (2,)), (3, (1, 2)), (6, (0, 2))]
                for s, ns in pat:
                    for i in ns: add(piano(cv[i] + (12 if i >= 0 else 0)), h0 + s * S16, .06)
                if vi == 3:
                    for m in cv: t = T(half); add(sum(np.sin(2 * np.pi * midi_f(m + 12) * c * t) for c in (1, 1.004)) * np.sin(np.pi * t / half) ** .7, h0, .012)
            for s, k, g in ((0, 2, .1), (2, 2, .12), (3, 0, .2), (4, 2, .12), (6, 1, .24), (7, 1, .2)):
                for h in (0, 8): add(conga(k), t0 + (s + h) * S16, g)
            if vi != 2:
                for k in range(4): add(bell(k == 0), t0 + k * Q, .035)
            for k in range(2): add(guiro(Q * .9), t0 + k * half, .05); add(guiro(S16 * .8), t0 + k * half + Q, .05); add(guiro(S16 * .8), t0 + k * half + 1.5 * Q, .05)
            if vi == 1:
                for k in (1, 3): t = T(.2); add(np.sin(2 * np.pi * 1310 * t) * np.exp(-t * 28), t0 + k * Q, .06)
        if role in (1, 3) or b in (0, 1, 18, 19):       # trumpet answers at the end of a line
            cv = CH[chs[-1]]; seq = [(3, cv[0] + 12), (3.25, cv[1] + 12), (3.5, cv[2] + 12)] if role != 3 else [(0, cv[2]), (3, cv[1] + 12), (3.33, cv[2] + 12), (3.66, cv[1] + 12)]
            for s, m in seq: add(tpt(m, S16 * .9), t0 + s * Q, .05); add(tpt(m - 5 if m - 5 in cv else m - 12, S16 * .9), t0 + s * Q, .025)
    for L in LINES:
        for k, m in enumerate(L["mel"]): add(marimba(N[m]), L["bar"] * BAR + k * E, .2 if with_lead else .075)
    for k, m in enumerate(("F5", "Bb5", "D6", "C6", "Bb5")): add(glock(N[m] + 12), TITLE_T[k] + .02, .06)
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(0.55); add(noise(0.55, 350, 3200, 20 + a) * np.sin(np.pi * t / 0.55) ** 2, st, 0.08)
        elif kind == "boing": t = T(0.4); f = 260 + 70 * a + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, 0.1)
        elif kind == "siren": add(slide(.36, (740, 554)[a % 2], (738, 552)[a % 2]), st, .035)
        elif kind == "spray": d = 2.4; t = T(d); add(noise(d, 1200, 6500, 33) * np.minimum(1, t / .1) * np.clip((d - t) / .4, 0, 1), st, .055)
        elif kind == "hiss": t = T(.6); add(noise(.6, 3000, 9000, 35) * np.exp(-t * 6), st, .07)
        elif kind == "clonk": t = T(.14); add((np.sin(2 * np.pi * (420 + 70 * a) * t) + .5 * np.sin(2 * np.pi * (1010 + 90 * a) * t)) * np.exp(-t * 38), st, .13)
        elif kind == "squish": t = T(.3); f = 190 + 120 * np.sin(2 * np.pi * 3 * t) + 40 * a; add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .3) + .3 * noise(.3, 300, 900, 71) * np.sin(np.pi * t / .3), st, .1)
        elif kind == "pop": add(slide(0.09, 420 + 90 * a, 1000 + 180 * a), st, 0.09)
        elif kind == "roll":
            for j in range(10): add(snap(), st + j * .05, .012 + .004 * j)
        elif kind == "up": add(slide(0.45, 380 + 40 * a, 1100 + 80 * a), st, 0.045)
        elif kind == "ding": add(glock(N["Bb6"] + (0, 2, 5, 7)[a % 4], 1.0), st, 0.06)
        elif kind == "tada":
            for j, m in enumerate((70, 74, 77, 82, 86)): add(glock(m + 12, 1.2), st + j * 0.05, 0.045)
            for m in (70, 74, 77): add(tpt(m, .35), st, .035)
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




# ---------------------------------------------------------------- Bunny with moving ears + moods (same design as every video)
@functools.lru_cache(maxsize=96)
def bun_spr(arms, mood, droop10, k100):
    """260x400 bunny in a 500-wide canvas; droop10 0..10 folds the ears outwards; mood happy / sad / shut."""
    droop = droop10 / 10; k = k100 / 100
    def f(d, s0):
        s = s0 * k; cx = 250
        for sg in (-1, 1):
            px, py = cx + sg * 42, 138; a = math.radians(sg * (128 * droop))
            for rx, ry, off, col in ((24, 76, 0, BUN), (12, 59, 0, BUN_P)):
                pts = []
                for j in range(40):
                    b = j * 2 * math.pi / 40; x, y = rx * math.cos(b), -64 + ry * math.sin(b) - (droop * 14)
                    pts.append((px + x * math.cos(a) - y * math.sin(a), py + x * math.sin(a) + y * math.cos(a)))
                poly(d, s, pts, fill=col)
        ell(d, s, (cx - 30, 340, cx - 2, 395), fill=BUN); ell(d, s, (cx + 2, 340, cx + 30, 395), fill=BUN)
        ell(d, s, (cx - 80, 200, cx + 80, 385), fill=BUN); ell(d, s, (cx - 52, 240, cx + 52, 372), fill=BUN_L)
        for sg in (-1, 1):
            if arms == "up": ell(d, s, (cx + sg * 78 - 20, 150, cx + sg * 78 + 20, 250), fill=BUN)
            elif arms == "hold": ell(d, s, (cx + sg * 40 - 20, 228, cx + sg * 40 + 20, 300), fill=BUN)
            else: ell(d, s, (cx + sg * 78 - 18, 240, cx + sg * 78 + 18, 330), fill=BUN)
        ell(d, s, (cx - 85, 105, cx + 85, 255), fill=BUN); ell(d, s, (cx - 40, 175, cx + 40, 235), fill=BUN_L)
        for sg in (-1, 1):
            ex = cx + sg * 36
            if mood == "shut": d.arc([(ex - 13) * s, 150 * s, (ex + 13) * s, 172 * s], 200, 340, fill=INK, width=int(5 * s))
            else:
                ell(d, s, (ex - 12, 150, ex + 12, 176), fill=INK); ell(d, s, (ex - 4, 154, ex + 4, 162), fill=WHITE)
                if mood == "sad": line(d, s, [(ex + sg * 16, 146), (ex - sg * 10, 136)], INK, 5); ell(d, s, (ex - 7, 167, ex + 1, 173), fill=WHITE)
            ell(d, s, (cx + sg * 58 - 14, 188, cx + sg * 58 + 14, 204), fill=BUN_P)
        poly(d, s, [(cx - 10, 186), (cx + 10, 186), (cx, 198)], fill=BUN_P)
        if mood == "sad": d.arc([(cx - 18) * s, 206 * s, (cx + 18) * s, 232 * s], 200, 340, fill=INK, width=int(4 * s))
        else:
            d.arc([(cx - 22) * s, 190 * s, cx * s, 214 * s], 0, 180, fill=INK, width=int(4 * s)); d.arc([cx * s, 190 * s, (cx + 22) * s, 214 * s], 0, 180, fill=INK, width=int(4 * s))
    return aa_layer((int(500 * k), int(400 * k)), f)
def draw_bun(img, x, ground, s=1.0, arms="down", mood="happy", droop=0.0, hop=0.0, sh=True):
    spr = bun_spr(arms, mood, int(round(10 * max(0, min(1, droop)))), int(round(s * 100)))
    if sh: shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)
    return lambda px, py: (x + (px - 130) * s, ground - spr.height + 6 - hop + py * s)      # map 260x400 points to screen

# ---------------------------------------------------------------- the four outfits (drawn OVER the unchanged Pip sprite)
PADT = 120
JKT = (54, 78, 146)
def _wings(d, s, x, y, k, col=GOLD):
    for sg in (-1, 1): poly(d, s, [(x, y - 5 * k), (x + sg * 34 * k, y - 12 * k), (x + sg * 28 * k, y), (x + sg * 20 * k, y + 5 * k), (x, y + 7 * k)], fill=col)
    ell(d, s, (x - 9 * k, y - 9 * k, x + 9 * k, y + 9 * k), fill=(255, 226, 110))
def hat_draw(d, s, job, ox=0, oy=0):
    """hat in Pip sprite coordinates (centre x 190, brim ~ y 70) shifted by ox / oy."""
    X = lambda *b: tuple(v + (ox if i % 2 == 0 else oy) for i, v in enumerate(b)); Pp = lambda pts: [(x + ox, y + oy) for x, y in pts]
    if job == "fire":
        poly(d, s, seg_poly(X(104, -46, 276, 170), 180, 360), fill=(232, 52, 52)); poly(d, s, seg_poly(X(172, -58, 208, 180), 180, 360), fill=(255, 104, 92))
        ell(d, s, X(74, 50, 306, 88), fill=(190, 32, 42)); ell(d, s, X(84, 48, 296, 76), fill=(232, 52, 52))
        poly(d, s, Pp([(156, -14), (190, -28), (224, -14), (218, 36), (190, 56), (162, 36)]), fill=WHITE); poly(d, s, Pp([(163, -9), (190, -20), (217, -9), (212, 32), (190, 48), (168, 32)]), fill=GOLD)
        poly(d, s, Pp(star_pts(190, 14, 21)), fill=(232, 52, 52))
    elif job == "build":
        poly(d, s, seg_poly(X(104, -40, 276, 166), 180, 360), fill=(255, 206, 40))
        for x0, x1 in ((174, 206),): poly(d, s, seg_poly(X(x0, -52, x1, 170), 180, 360), fill=(255, 232, 120))
        for a in (136, 244): line(d, s, Pp([(a, -14 + 6), (a + (6 if a > 190 else -6), 52)]), (236, 172, 20), 7)
        ell(d, s, X(80, 46, 300, 86), fill=(236, 172, 20)); ell(d, s, X(90, 44, 290, 74), fill=(255, 214, 60))
    elif job == "bake":
        for x, y, r in ((126, -24, 49), (254, -24, 49), (190, -52, 63)): ell(d, s, X(x - r, y - r, x + r, y + r), fill=(216, 196, 208))
        poly(d, s, Pp([(111, 0), (269, 0), (263, 74), (117, 74)]), fill=(216, 196, 208))
        for x, y, r in ((126, -24, 44), (254, -24, 44), (190, -52, 58), (156, -30, 48), (224, -30, 48)): ell(d, s, X(x - r, y - r, x + r, y + r), fill=(255, 252, 248))
        poly(d, s, Pp([(116, -24), (264, -24), (258, 74), (122, 74)]), fill=(255, 252, 248)); poly(d, s, Pp([(118, 44), (262, 44), (258, 74), (122, 74)]), fill=(255, 130, 165))
        for x in (150, 190, 230): line(d, s, Pp([(x, -26), (x + (x - 190) * -.1, 24)]), (232, 222, 226), 5)
    else:
        poly(d, s, Pp([(84, 14), (130, -34), (250, -34), (296, 14), (264, 46), (116, 46)]), fill=(250, 251, 255)); poly(d, s, Pp([(84, 14), (296, 14), (264, 46), (116, 46)]), fill=(222, 230, 246))
        poly(d, s, Pp([(114, 34), (266, 34), (264, 66), (116, 66)]), fill=JKT); poly(d, s, seg_poly(X(112, 36, 268, 96), 0, 180), fill=(26, 28, 50)); line(d, s, Pp([(118, 64), (262, 64)]), GOLD, 7); _wings(d, s, 190 + ox, 24 + oy, 1.25)
def outfit_draw(d, s, job, oy):
    P = lambda pts: [(x, y + oy) for x, y in pts]
    if job == "fire":
        poly(d, s, P([(60, 226), (320, 226), (320, 420), (60, 420)]), fill=(214, 46, 48)); poly(d, s, P([(140, 222), (240, 222), (190, 262)]), fill=(252, 252, 255))
        for y in (296, 352): line(d, s, P([(60, y), (320, y)]), (255, 214, 60), 25); line(d, s, P([(60, y), (320, y)]), (240, 244, 250), 8)
        line(d, s, P([(190, 262), (190, 420)]), (150, 24, 34), 6)
        for y in (276, 324, 380): ell(d, s, (180, y - 9 + oy, 200, y + 11 + oy), fill=GOLD)
    elif job == "build":
        for sg in (-1, 1):
            m = lambda x: 190 + sg * x
            poly(d, s, P([(m(62), 215), (m(140), 215), (m(140), 420), (m(28), 420), (m(34), 300)]), fill=(255, 122, 36)); line(d, s, P([(m(84), 215), (m(76), 420)]), (255, 240, 90), 20); line(d, s, P([(m(30), 330), (m(140), 322)]), (255, 240, 90), 20)
    elif job == "bake":
        for sg in (-1, 1): line(d, s, P([(190 + sg * 60, 252), (190 + sg * 84, 212)]), (255, 130, 165), 15)
        poly(d, s, P([(122, 248), (258, 248), (276, 300), (300, 420), (80, 420), (104, 300)]), fill=(255, 176, 200))
        for x in (134, 162, 218, 246): line(d, s, P([(x, 250), (190 + (x - 190) * 1.5, 420)]), (255, 204, 220), 7)
        poly(d, s, P([(150, 312), (230, 312), (226, 368), (154, 368)]), fill=WHITE); 
        for x in (176, 204): ell(d, s, (x - 16, 322 + oy, x + 16, 352 + oy), fill=RED)
        poly(d, s, P([(161, 342), (219, 342), (190, 366)]), fill=RED)
        poly(d, s, P([(134, 214), (246, 214), (190, 250)]), fill=RED); ell(d, s, (179, 222 + oy, 201, 244 + oy), fill=(190, 30, 44))
    else:
        poly(d, s, P([(60, 220), (320, 220), (320, 420), (60, 420)]), fill=JKT); poly(d, s, P([(136, 214), (244, 214), (190, 322)]), fill=(252, 252, 255))
        for sg in (-1, 1): poly(d, s, P([(190 + sg * 54, 212), (190 + sg * 84, 240), (190 + sg * 40, 276), (190, 326)]), fill=(74, 102, 180))
        poly(d, s, P([(178, 222), (202, 222), (197, 238), (208, 296), (190, 314), (172, 296), (183, 238)]), fill=RED)
        line(d, s, P([(190, 326), (190, 420)]), (36, 54, 108), 5); _wings(d, s, 248, 292 + oy, .9)
        for y in (340, 374):
            for x in (166, 214): ell(d, s, (x - 9, y - 9 + oy, x + 9, y + 9 + oy), fill=GOLD)
@functools.lru_cache(None)
def outfit_img(job, k=1.0):
    size = (int(380 * k), int(560 * k)); body = aa_layer(size, lambda d, s: outfit_draw(d, s * k, job, PADT)); m = aa_layer(size, lambda d, s: ell(d, s * k, (71, 41 + PADT, 309, 414 + PADT), fill=WHITE))
    body.putalpha(ImageChops.multiply(body.getchannel("A"), m.getchannel("A"))); return body
@functools.lru_cache(None)
def hat_layer(job, k=1.0): return aa_layer((int(380 * k), int(560 * k)), lambda d, s: hat_draw(d, s * k, job, 0, PADT))
@functools.lru_cache(maxsize=160)
def job_sprite(job, flip=0, mouth=False, blink=False, joy=False, expr=None, sil=0, k=1.0, hat=True):
    """Pip (unchanged sprite) + outfit + hat. sil 0 = full colour, 1 = mystery shape, 2 = mystery shape with the hat in colour, 3 = shape, no hat."""
    base = Image.new("RGBA", (int(380 * k), int(560 * k)), (0, 0, 0, 0)); base.alpha_composite(pip_sprite(flip, mouth, blink, joy, k, None, expr), (0, int(PADT * k)))
    if sil == 0:
        if job:
            base.alpha_composite(outfit_img(job, k))
            if hat: base.alpha_composite(hat_layer(job, k))
        return base
    if sil == 1: base.alpha_composite(hat_layer(job, k))
    a = base.getchannel("A"); big = a.filter(ImageFilter.MaxFilter(9)); out = Image.new("RGBA", base.size, (255, 255, 255, 0)); out.putalpha(big.point(lambda v: int(v * .9)))
    body = Image.new("RGBA", base.size, SIL + (255,)); body.putalpha(a); out.alpha_composite(body)
    if sil == 2: out.alpha_composite(hat_layer(job, k))
    def f(d, s):
        s = s * k
        for ex in (150, 230):
            if blink: d.arc([(ex - 20) * s, (118 + PADT) * s, (ex + 20) * s, (148 + PADT) * s], 200, 340, fill=WHITE, width=int(7 * s))
            else: ell(d, s, (ex - 22, 105 + PADT, ex + 22, 155 + PADT), fill=WHITE); ell(d, s, (ex - 6, 118 + PADT, ex + 14, 144 + PADT), fill=SIL)
    out.alpha_composite(aa_layer(base.size, f)); d = ImageDraw.Draw(out); outlined(d, (190 * k, (300 + PADT) * k), "?", font(int(150 * k), True), YEL, stroke=(52, 38, 120), sw=int(8 * k), anchor="mm")
    return out
def tip(flip, side=1):
    a = math.radians(20 + flip) * side; x, y = side * 38, 145; return 190 + side * 105 + x * math.cos(a) + y * math.sin(a), 210 - x * math.sin(a) + y * math.cos(a)
def draw_job(img, t, job, cx, ground, scale=1.0, flip=None, sil=0, lift=0, joy=False, lean=0, bob_amp=12, sway=4, mouth=None, no_shadow=False, expr=None, ang=0, hat=True):
    beat, ph = beat_info(t); bob = -abs(math.sin(math.pi * ph)) * bob_amp; tilt = math.sin(math.pi * beat) * sway + lean + ang; lo = last_onset(t); sing = lo is not None and t - lo < .16
    fl = flip if flip is not None else (35 if (math.floor(beat) % 2 == 0 and ph < .5) else 5)
    if mouth is not None: sing = mouth
    if sil: sing = False
    if not no_shadow: shadow(img, cx, ground, 260 * scale, 1 + (bob - lift) / 300)
    spr = job_sprite(job, fl, sing, (t % 3.1) < .12 and expr is None, joy, expr, sil, 1.0, hat); bottom = ground + 8 + bob - lift; s = spr if scale == 1 else spr.resize((int(380 * scale), int(560 * scale)), Image.LANCZOS)
    r = s.rotate(tilt, resample=Image.BICUBIC, expand=True) if abs(tilt) > .05 else s; comp(img, r, cx - r.width / 2, bottom - s.height / 2 - r.height / 2)
    return lambda x, y: spr_pt(cx, bottom, 380 * scale, 560 * scale, tilt, x * scale, (y + PADT) * scale)
@functools.lru_cache(None)
def hat_img(job, k=100):
    """just the hat, 260 x 200 canvas, centred."""
    z = k / 100; return aa_layer((int(260 * z), int(210 * z)), lambda d, s: hat_draw(d, s * z, job, -60, 112))

# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def engine_img():
    def f(d, s):
        R = lambda b, r, c: d.rounded_rectangle([v * s for v in b], r * s, fill=c)
        for x in range(60, 500, 44): line(d, s, [(x, 62), (x, 96)], (214, 222, 236), 9)
        for y in (62, 96): line(d, s, [(20, y), (520, y)], (236, 240, 250), 12)
        R((10, 108, 540, 330), 22, (226, 44, 48)); R((500, 60, 740, 330), 40, (240, 58, 58)); R((560, 92, 712, 200), 22, (190, 232, 255)); poly(d, s, [(590, 92), (640, 92), (596, 200), (560, 200)], fill=(224, 246, 255)); line(d, s, [(640, 92), (640, 200)], (226, 44, 48), 12)
        R((10, 236, 740, 264), 0, (255, 214, 60)); R((10, 264, 740, 274), 0, WHITE)
        for x in (40, 196, 352): R((x, 130, x + 134, 222), 12, (198, 206, 222)); [line(d, s, [(x + 10, y), (x + 124, y)], (168, 178, 198), 5) for y in (150, 172, 194)]
        R((548, 212, 600, 226), 6, WHITE); ell(d, s, (694, 270, 736, 312), fill=(255, 244, 170)); R((0, 318, 756, 346), 12, (120, 128, 150))
        R((580, 26, 680, 62), 12, (90, 170, 255)); R((560, 54, 700, 66), 5, (120, 128, 150))
        for cx in (150, 600): ell(d, s, (cx - 66, 268, cx + 66, 400), fill=(46, 46, 66)); ell(d, s, (cx - 36, 298, cx + 36, 370), fill=(214, 222, 236)); ell(d, s, (cx - 12, 322, cx + 12, 346), fill=(120, 128, 150))
        for cx in (150, 600):
            for a in range(6): ell(d, s, (cx + 24 * math.cos(a * 1.047) - 5, 334 + 24 * math.sin(a * 1.047) - 5, cx + 24 * math.cos(a * 1.047) + 5, 334 + 24 * math.sin(a * 1.047) + 5), fill=(120, 128, 150))
    return aa_layer((760, 404), f)
def flame(img, x, y, k, t, face=True):
    if k <= .03: return
    glows(img, [(x, y - 90 * k, 260 * k, (255, 170, 60), 120)]); d = ImageDraw.Draw(img)
    for sc, c in ((1, (255, 110, 40)), (.72, (255, 176, 50)), (.44, (255, 236, 130))):
        w, h = 105 * k * sc, 270 * k * sc; pts = []
        for j in range(41):
            u = j / 40; a = math.pi * u; side = math.cos(a); up = math.sin(a) ** 1.5; pts.append((x + side * w * (1 - .35 * up) + math.sin(t * 9 + up * 4) * 16 * k * up, y - h * up * (1 + .08 * math.sin(t * 13 + u * 14))))
        d.polygon(pts + [(x - w * .8, y + 26 * k * sc), (x, y + 40 * k * sc), (x + w * .8, y + 26 * k * sc)], fill=c)
    if face:
        for sg in (-1, 1): d.ellipse([x + sg * 26 * k - 9 * k, y - 46 * k, x + sg * 26 * k + 9 * k, y - 22 * k], fill=INK)
        d.arc([x - 16 * k, y - 26 * k, x + 16 * k, y + 2 * k], 200 if k < .7 else 0, 340 if k < .7 else 180, fill=INK, width=max(2, int(6 * k)))
@functools.lru_cache(None)
def brick(c=0):
    def f(d, s): d.rounded_rectangle([2 * s, 2 * s, 126 * s, 62 * s], 9 * s, fill=(150, 44, 40)); d.rounded_rectangle([5 * s, 4 * s, 123 * s, 55 * s], 8 * s, fill=((222, 84, 66), (236, 104, 78), (208, 72, 60))[c]); d.rounded_rectangle([14 * s, 10 * s, 76 * s, 18 * s], 4 * s, fill=(250, 146, 118))
    return aa_layer((128, 64), f)
@functools.lru_cache(None)
def loaf(b10):
    b = b10 / 10; c = blend((255, 238, 204), (214, 134, 58), b); dk = blend((240, 214, 170), (166, 90, 34), b)
    def f(d, s):
        h = 70 + 60 * b; ell(d, s, (20, 170 - h, 300, 215), fill=dk); ell(d, s, (26, 164 - h, 294, 203), fill=c)
        for x in (90, 150, 210): line(d, s, [(x, 172 - h + 34), (x + 30, 172 - h + 72)], (255, 244, 216), 13)
        ell(d, s, (64, 180 - h, 116, 196 - h), fill=lighter(c, 30))
    return aa_layer((320, 220), f)
@functools.lru_cache(None)
def pin_img():
    def f(d, s):
        line(d, s, [(16, 50), (384, 50)], (208, 70, 80), 26); ell(d, s, (2, 34, 34, 66), fill=(208, 70, 80)); ell(d, s, (366, 34, 398, 66), fill=(208, 70, 80)); d.rounded_rectangle([62 * s, 12 * s, 338 * s, 88 * s], 24 * s, fill=(222, 160, 98)); d.rounded_rectangle([76 * s, 22 * s, 324 * s, 36 * s], 7 * s, fill=(244, 196, 142))
    return aa_layer((400, 100), f)
@functools.lru_cache(None)
def plane_back():
    def f(d, s): poly(d, s, [(60, 180), (20, 40), (100, 40), (190, 190)], fill=(232, 60, 66)); poly(d, s, [(36, 92), (112, 60), (136, 98), (46, 124)], fill=WHITE); poly(d, s, [(360, 180), (470, 70), (540, 70), (500, 190)], fill=(170, 182, 206))
    return aa_layer((800, 420), f)
@functools.lru_cache(None)
def plane_img():
    def f(d, s):
        poly(d, s, bez((40, 190), (120, 160), (240, 150), (300, 152)) + bez((300, 152), (330, 215), (450, 215), (478, 152)) + bez((478, 152), (640, 150), (716, 180), (722, 240)) + bez((722, 240), (716, 320), (600, 345), (440, 335)) + bez((440, 335), (260, 325), (90, 260), (40, 190)), fill=(214, 224, 240))
        poly(d, s, bez((52, 200), (200, 250), (500, 262), (722, 236)) + bez((720, 268), (520, 296), (220, 284), (82, 222)), fill=(232, 60, 66)); poly(d, s, bez((90, 180), (170, 162), (240, 158), (296, 160)) + bez((296, 172), (220, 174), (150, 184), (100, 196)), fill=WHITE)
        poly(d, s, [(476, 156), (500, 84), (520, 84), (520, 156)], fill=(190, 236, 255)); ell(d, s, (690, 206, 752, 276), fill=(255, 206, 60)); line(d, s, [(560, 330), (585, 372)], (120, 128, 150), 13); ell(d, s, (556, 348, 618, 410), fill=(46, 46, 66)); ell(d, s, (575, 367, 599, 391), fill=(214, 222, 236))
        poly(d, s, [(300, 250), (520, 250), (420, 396), (300, 396), (270, 380)], fill=(150, 164, 192)); poly(d, s, [(300, 244), (516, 244), (414, 384), (296, 384)], fill=(236, 242, 252)); poly(d, s, star_pts(388, 306, 38), fill=(232, 60, 66))
        ell(d, s, (570, 178, 602, 210), fill=(120, 200, 255)); ell(d, s, (624, 182, 656, 214), fill=(120, 200, 255))
    return aa_layer((800, 420), f)
def draw_plane(img, t, x, y, k=1.0, ang=0, pilot=1, flip=60, joy=False, spin=True):
    lay = Image.new("RGBA", (900, 760), (0, 0, 0, 0)); lay.alpha_composite(plane_back(), (30, 300)); draw_job(lay, t, "pilot", 420, 560, .66, flip=flip, sil=pilot, no_shadow=True, joy=joy, bob_amp=4, sway=2); lay.alpha_composite(plane_img(), (30, 300)); d = ImageDraw.Draw(lay)
    px, py = 772, 541; h = 116 * (abs(math.cos(t * 23)) * .6 + .4) if spin else 100; g = Image.new("RGBA", (60, 260), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([14, 6, 46, 254], fill=(255, 255, 255, 90)); lay.alpha_composite(g, (px - 30, py - 130)); d.ellipse([px - 11, py - h, px + 11, py + h], fill=(110, 84, 76)); d.ellipse([px - 17, py - 17, px + 17, py + 17], fill=GOLD)
    if k != 1: lay = lay.resize((int(900 * k), int(760 * k)), Image.BILINEAR)
    put(img, lay, x, y, ang)

# ---------------------------------------------------------------- places
def _up(fn, base): img = base.convert("RGBA"); img.alpha_composite(aa_layer((W, H), fn, 2)); return img
@functools.lru_cache(None)
def bg(th):
    if th == "fire":            # sunset town street with a fire station
        def f(d, s):
            rg = random.Random(4)
            for k in range(8):
                x, h = k * 150 - 30, rg.choice((330, 420, 500, 380)); c = ((150, 96, 160), (126, 84, 156), (170, 108, 160))[k % 3]; poly(d, s, [(x, 1130), (x, 1130 - h), (x + 72, 1130 - h - 70), (x + 145, 1130 - h), (x + 145, 1130)], fill=c)
                for yy in range(int(1130 - h) + 30, 1060, 92):
                    for xx in (x + 28, x + 84): d.rounded_rectangle([xx * s, yy * s, (xx + 34) * s, (yy + 48) * s], 6 * s, fill=(255, 224, 140) if rg.random() > .35 else (104, 70, 134))
            d.rectangle([0, 1120 * s, W * s, 1180 * s], fill=(214, 190, 206)); d.rectangle([0, 1180 * s, W * s, H * s], fill=(104, 96, 136))
            for x in range(-40, 1100, 190): d.rounded_rectangle([x * s, 1540 * s, (x + 110) * s, 1562 * s], 8 * s, fill=(250, 238, 200))
            d.rectangle([0, 1172 * s, W * s, 1188 * s], fill=(240, 226, 236))
        return _up(f, vgrad((112, 92, 190), (255, 178, 130)))
    if th == "build":
        def f(d, s):
            sun(d, 1760 if s == 2 else 880, 1080 if s == 2 else 540, 78 * s, (255, 236, 130))
            for x, y, z in ((180, 520, 1.0), (560, 620, .8)): cloud(d, x * s, y * s, z * s)
            for x, h in ((-20, 460), (840, 420)):
                d.rectangle([x * s, (1160 - h) * s, (x + 260) * s, 1160 * s], fill=(126, 196, 214))
                for yy in range(1160 - h + 30, 1130, 100): d.rectangle([(x + 24) * s, yy * s, (x + 236) * s, (yy + 56) * s], fill=(164, 220, 232))
            line(d, s, [(720, 1160), (720, 470)], (255, 160, 40), 30)
            for y in range(500, 1150, 60): line(d, s, [(707, y), (733, y + 55)], (214, 112, 20), 7)
            line(d, s, [(300, 480), (860, 480)], (255, 160, 40), 26); line(d, s, [(720, 420), (320, 474)], (214, 112, 20), 7); line(d, s, [(720, 420), (850, 474)], (214, 112, 20), 7); line(d, s, [(720, 480), (720, 415)], (255, 160, 40), 18); d.rectangle([810 * s, 480 * s, 870 * s, 550 * s], fill=(120, 128, 150)); d.rounded_rectangle([680 * s, 500 * s, 760 * s, 580 * s], 10 * s, fill=(255, 200, 70))
            ell(d, s, (-200, 1120, 700, 1500), fill=(236, 184, 112)); ell(d, s, (400, 1130, 1300, 1500), fill=(228, 172, 100)); d.rectangle([0, 1200 * s, W * s, H * s], fill=(236, 184, 112))
            rg = random.Random(3)
            for k in range(40): x, y, r = rg.uniform(0, W), rg.uniform(1260, 1900), rg.uniform(5, 13); ell(d, s, (x - r, y - r * .6, x + r, y + r * .6), fill=(210, 152, 86))
        return _up(f, vgrad((94, 190, 250), (214, 242, 255)))
    if th == "bake":
        def f(d, s):
            for x in range(0, W, 120): d.rectangle([x * s, 0, (x + 60) * s, 1200 * s], fill=(255, 226, 214))
            for y in (690, 900):
                d.rounded_rectangle([40 * s, y * s, 1040 * s, (y + 24) * s], 8 * s, fill=(190, 124, 72))
                rg = random.Random(y)
                for k in range(6):
                    x = 120 + k * 168; c = rg.choice(((224, 150, 74), (206, 128, 58), (240, 180, 100)))
                    if k % 3 == 2: ell(d, s, (x - 52, y - 92, x + 52, y), fill=c); ell(d, s, (x - 20, y - 62, x + 20, y - 28), fill=(255, 226, 214))
                    else: d.rounded_rectangle([(x - 64) * s, (y - 66) * s, (x + 64) * s, y * s], 34 * s, fill=c); [line(d, s, [(x + j, y - 54), (x + j + 14, y - 30)], (255, 236, 200), 8) for j in (-36, -4, 28)]
            for k in range(9): c = (255, 130, 165) if k % 2 == 0 else WHITE; d.rectangle([k * 120 * s, 430 * s, (k + 1) * 120 * s, 520 * s], fill=c); ell(d, s, (k * 120, 490, (k + 1) * 120, 560), fill=c)
            d.rectangle([0, 1130 * s, W * s, H * s], fill=(196, 128, 108))
            for r in range(8):
                for c in range(10): 
                    if (r + c) % 2: d.rectangle([c * 120 * s, (1140 + r * 100) * s, (c + 1) * 120 * s, (1240 + r * 100) * s], fill=(222, 158, 134))
        return _up(f, vgrad((255, 240, 224), (255, 214, 196)))
    if th == "pilot": return vgrad((52, 140, 236), (196, 236, 255)).convert("RGBA")
    if th == "field":           # airfield for the pilot reveal
        def f(d, s):
            for x, y, z in ((160, 560, 1.0), (900, 660, 1.1), (520, 500, .7)): cloud(d, x * s, y * s, z * s)
            ell(d, s, (-300, 980, 700, 1500), fill=(120, 206, 130)); ell(d, s, (400, 1000, 1400, 1500), fill=(100, 192, 118)); d.rectangle([0, 1170 * s, W * s, H * s], fill=(120, 126, 158)); d.rectangle([0, 1164 * s, W * s, 1178 * s], fill=WHITE)
            for x in range(-30, 1100, 210): d.rounded_rectangle([x * s, 1545 * s, (x + 130) * s, 1570 * s], 8 * s, fill=WHITE)
            d.rectangle([70 * s, 800 * s, 150 * s, 1100 * s], fill=(240, 232, 226)); poly(d, s, [(30, 720), (190, 720), (168, 810), (52, 810)], fill=(110, 190, 240)); d.rectangle([24 * s, 700 * s, 196 * s, 726 * s], fill=(232, 60, 66)); line(d, s, [(110, 700), (110, 630)], (232, 60, 66), 9)
        return _up(f, vgrad((70, 160, 244), (206, 240, 255)))
    # dressing room (intro / outro): two-tone sunburst + dressing-up trunk floor
    def f(d, s):
        for k in range(24):
            if k % 2: a0, a1 = k * math.pi / 12, (k + 1) * math.pi / 12; poly(d, s, [(540, 860), (540 + 2000 * math.cos(a0), 860 + 2000 * math.sin(a0)), (540 + 2000 * math.cos(a1), 860 + 2000 * math.sin(a1))], fill=(98, 208, 204))
        ell(d, s, (-260, 1130, 1340, 2300), fill=(255, 196, 96)); ell(d, s, (-200, 1160, 1280, 2300), fill=(255, 210, 122))
    return _up(f, Image.new("RGB", (W, H), (76, 190, 190)))
@functools.lru_cache(None)
def rays(th):
    c = TCOL[th]; img = Image.new("RGBA", (2000, 2000), darker(c, 60) + (255,)); 
    def f(d, s):
        for k in range(0, 20, 2): a0, a1 = k * math.pi / 10, (k + 1) * math.pi / 10; poly(d, s, [(1000, 1000), (1000 + 1500 * math.cos(a0), 1000 + 1500 * math.sin(a0)), (1000 + 1500 * math.cos(a1), 1000 + 1500 * math.sin(a1))], fill=darker(c, 25))
    img.alpha_composite(aa_layer((2000, 2000), f, 1)); return img
def ask_bg(th, t):
    r = rays(th).rotate(t * 14 % 360, resample=Image.BILINEAR); img = Image.new("RGBA", (W, H), darker(TCOL[th], 60) + (255,)); 
    r = r.crop((460, 160, 1540, 1400)); img.paste(r, (0, 0)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rectangle([0, 1200, W, H], fill=darker(TCOL[th], 95) + (255,)); d.ellipse([140, 1150, 940, 1300], fill=(255, 250, 214, 235)); img.alpha_composite(lay)
    glows(img, [(540, 820, 560, (255, 250, 214), 150)]); return img
def water(img, a, b, t, t0, t1):
    if not t0 <= t < t1 + .4: return
    d = ImageDraw.Draw(img); rg = random.Random(2)
    for k in range(80):
        ph = (t * 1.7 + k / 80) % 1; born = t - ph / 1.7
        if not t0 <= born < t1: continue
        off = rg.uniform(-1, 1) * 26 * ph; x = a[0] + (b[0] - a[0]) * ph; y = a[1] + (b[1] - a[1]) * ph - 230 * math.sin(math.pi * ph) + off; r = 12 + 11 * ph
        d.ellipse([x - r, y - r, x + r, y + r], fill=((120, 205, 255), (180, 230, 255), (240, 251, 255))[k % 3])

# ---------------------------------------------------------------- HAT RAIL strip: four pegs, "?" until the hat is won
def draw_strip(img, t, now=None):
    lay = Image.new("RGBA", (880, 158), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.rounded_rectangle([0, 0, 879, 157], 40, fill=(255, 255, 255, 190)); ld.rounded_rectangle([18, 10, 861, 38], 12, fill=WOOD + (255,)); ld.rounded_rectangle([26, 14, 853, 22], 5, fill=(214, 156, 100, 255)); comp(img, lay, 100, 250)
    i = 4 if now is None else THEMES.index(now)
    for k, th in enumerate(THEMES):
        x = 211 + k * 219; d = ImageDraw.Draw(img); d.ellipse([x - 12, 264, x + 12, 288], fill=(120, 76, 44)); won = k < i or (now == th and t >= rev_t(th))
        if won:
            z = 1.0 if k < i else ease_back(min(1, (t - rev_t(th)) / .4)); h = cached_scaled("hat", hat_img, (th, 50), max(.1, z)); put(img, h, x, 342, (6 * math.sin(t * 3 + k)) if k < i else 0)
        else:
            act = th == now; r = 48 + (5 * abs(math.sin(t * 5)) if act else 0); d.ellipse([x - r, 344 - r, x + r, 344 + r], fill=TCOL[th] if act else (208, 212, 230)); outlined(d, (x, 346), "?", font(68, True), WHITE, stroke=DEEP if act else (150, 156, 190), sw=6, anchor="mm")
JOBN = {"fire": "FIREFIGHTER!", "build": "BUILDER!", "bake": "BAKER!", "pilot": "PILOT!"}
JOBS = {"fire": "I help keep you safe!", "build": "I build houses!", "bake": "I make yummy bread!", "pilot": "I fly the plane!"}
CLUE = {"fire": ("Clue 1: a red engine", "Clue 2: a long hose"), "build": ("Clue 1: a hard hat", "Clue 2: lots of bricks"), "bake": ("Clue 1: squishy dough", "Clue 2: a hot oven"), "pilot": ("Clue 1: up in the sky", "Clue 2: silver wings")}
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(128 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
def draw_label(img, t, th):
    if t >= rev_t(th): headline(img, JOBN[th], JOBS[th], TCOL[th] if th != "build" else YEL, ease_back(min(1, (t - rev_t(th)) / .4)))
    else: headline(img, "WHO AM I?", "Say it out loud!" if t >= ask_t(th) else CLUE[th][t >= l2_t(th)], YEL if t >= ask_t(th) else TCOL[th], ease_back(min(1, (t - verse_t(th)) / .4 + .1)))
    draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"guess": YEL, "job": (255, 130, 90), "pip": PIPC, "big": ORANGE, "red": (255, 100, 90), "engine": (255, 100, 90), "flashing": YEL, "light": AQUA, "spray": AQUA, "hose": YEL, "might": ORANGE, "who": YEL, "i": PINK, "yes": LEAF, "firefighter": (255, 110, 90), "yellow": YEL, "hat": YEL, "head": PIPC, "stack": ORANGE, "bricks": (255, 120, 90), "rows": YEL, "builder": YEL,
        "squish": PINK, "dough": (255, 220, 150), "roll": ORANGE, "round": PINK, "oven": ORANGE, "warm": (255, 130, 90), "browned": (240, 170, 90), "baker": PINK, "up": YEL, "above": AQUA, "clouds": AQUA, "fly": YEL, "silver": (200, 220, 245), "wings": (200, 220, 245), "sky": (130, 200, 255), "pilot": (120, 200, 255), "small": PINK, "be": YEL, "dream": LAV, "try": LEAF, "me": PIPC}
def current_line(t): return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def wave_flip(t, on=True): return (120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60) if on else None

# ---------------------------------------------------------------- scenes
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")
def scene_intro(t):
    img = bg("room").copy(); glows(img, [(540, 850, 620, (255, 255, 230), 130)]); n = sum(t >= s for s in INTRO_SW) - 1; job = THEMES[n]; last = INTRO_SW[n]; done = TITLE_T[-1]
    if t > done: job = THEMES[int((t - done) / .5) % 4]; last = done + int((t - done) / .5) * .5
    q = min(1, (t - last) / .16); sq = 1 + .12 * math.sin(math.pi * q)
    for k, th in enumerate(THEMES):          # the other hats float around Pip
        a = t * .9 + k * math.pi / 2; x, y = 540 + 400 * math.cos(a), 760 + 150 * math.sin(a); put(img, hat_img(th, 75), x, y, 10 * math.sin(t * 3 + k))
    mystery = 1.0 <= t < done; draw_job(img, t, job, 540, 1255 , 1.12 * sq, flip=120 if t < 1 or t > done else 40, sil=1 if mystery else 0, joy=t > done, lift=hop_arc(t, [done], .4, 60)); d = ImageDraw.Draw(img)
    draw_bunny(img, t, 150, 1250, .9, arms="up" if t > done or t < 1 else "down", hop=hop_arc(t, [.2, done, done + .5], .35, 50)); draw_chick(img, t, 930, 1255, 1.1, wing=t > done or t < 1, hop=hop_arc(t, [.4, done + .2, done + .7], .35, 50)); d = ImageDraw.Draw(img)
    if t < .95: big_word(d, (540, 190), "WHO AM I?", int(215 * (.85 + .15 * ease_back(min(1, t / .2)))), YEL); outlined(d, (540, 380), "Guess Pip's job!", font(92, True), WHITE, stroke=DEEP, sw=11, anchor="mm")
    else:
        z = .5 + .5 * ease_back(min(1, (t - .95) / .4)); big_word(d, (540, 125), "GUESS MY JOB!", int(170 * z), YEL); big_word(d, (540, 290), "Dress up with Pip!", int(112 * z), PIPC); outlined(d, (540, 408), "Can you guess all 4?", font(int(66 * z), True), WHITE, stroke=DEEP, sw=9, anchor="mm")
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); confetti(img, t, done, 1.6, 26, 4, 430)
    return img
def q_marks(img, t, th):
    d = ImageDraw.Draw(img)
    for k in range(4): x = (110, 975, 225, 880)[k]; y = (540, 580, 690, 760)[k] + 22 * math.sin(t * 3 + k * 1.4); outlined(d, (x, y), "?", font((130, 110, 90)[k % 3] + int(10 * math.sin(t * 6 + k)), True), (YEL, WHITE, TCOL[th])[k % 3], stroke=DEEP, sw=9, anchor="mm")
def scene_ask(t, th):
    """line 3: the mystery shape in a spotlight, half hidden; friends think."""
    img = ask_bg(th, t); q = min(1, (t - ask_t(th)) / .35); z = .75 + .25 * ease_back(q); wobble = 7 * math.sin(t * 5)
    q_marks(img, t, th); draw_job(img, t, th, 540, 1240, 1.2 * z, flip=120 if t > wi(th, 2, 6) else 20, sil=1, lean=wobble * .5, lift=hop_arc(t, [wi(th, 2, 0), wi(th, 2, 2), wi(th, 2, 6)], .36, 46))
    cover(img, t, th, 0); draw_bunny(img, t, 165, 1290 - 40, .85, hop=0); draw_chick(img, t, 915, 1250, 1.05); d = ImageDraw.Draw(img)
    for x, y in ((165, 850), (915, 960)):
        if t > ask_t(th) + .3: r = 52; d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE); d.ellipse([x + (22 if x < 500 else -40), y + 50, x + (40 if x < 500 else -22), y + 68], fill=WHITE); [d.ellipse([x + j * 26 - 8, y - 8 - 9 * abs(math.sin(t * 5 + j)), x + j * 26 + 8, y + 8 - 9 * abs(math.sin(t * 5 + j))], fill=DEEP) for j in (-1, 0, 1)]
    draw_label(img, t, th); return img
def cover(img, t, th, q):
    """what hides the lower half of the mystery Pip; q 0..1 = flying away on the reveal."""
    if q >= 1: return
    if th == "build":
        for r in range(4):
            for c in range(5):
                x = 540 + (c - 2) * 122 + (30 if r % 2 else -30); y = 1218 - r * 60; vx, vy = (x - 540) * 2.2 + (40 if c % 2 else -40), -500 - 90 * r; put(img, brick((r * 2 + c) % 3), x + vx * q, y + vy * q + 1500 * q * q, 0 if q == 0 else 300 * q * (1 if c % 2 else -1))
        return
    col = {"fire": (226, 226, 238), "bake": (255, 250, 240), "pilot": (255, 255, 255)}[th]; lay = Image.new("RGBA", (W, 620), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); rg = random.Random(5); a = int(255 * (1 - q) ** .8)
    for k in range(18): x = 540 + (k - 8.5) * 42; y = 440 + rg.uniform(-60, 50); r = rg.uniform(56, 92) * (1 + .5 * q); x += (x - 540) * 1.6 * q + 8 * math.sin(t * 2 + k); y -= rg.uniform(0, 160) * q; ld.ellipse([x - r, y - r, x + r, y + r], fill=blend(col, (190, 200, 226), .25 * (k % 3) / 2) + (a,))
    comp(img, lay, 0, 700)
def reveal(img, t, th, x=540, scale=1.1, ground=1245):
    r0 = rev_t(th); ys = yes_t(th); hop = hop_arc(t, ys, .34, 70); q = min(1, (t - r0) / .55); z = .8 + .2 * ease_back(min(1, (t - r0) / .3)); k = sum(t >= y for y in ys)
    glows(img, [(x, 850, 560, (255, 250, 210), 150)]); draw_job(img, t, th, x, ground, scale * z, flip=120 if k % 2 or t < ys[0] else 60, joy=t > ys[0] and k >= 2, lift=hop); cover(img, t, th, q)
    d = ImageDraw.Draw(img); f = max(0, 1 - (t - r0) / .22)
    if f > 0: ov = Image.new("RGBA", (W, H), (255, 255, 255, int(130 * f))); img.alpha_composite(ov)
    twinkles(img, t, r0, (120, 460, 960, 1050), 16, 1.6, 3)
    for j, y in enumerate(ys): burst2(img, t, y, "YES!", (215, 850, 230)[j], (640, 700, 560)[j], (YEL, LEAF, PINK)[j], .75, 124, DEEP)
    confetti(img, t, ys[2], 1.6, 28, 6, 430)
def friends(img, t, th, lx=150, rx=930, g=1262):
    ys = yes_t(th); draw_bunny(img, t, lx, g, .92, arms="up" if t > ys[0] else "down", hop=hop_arc(t, ys, .34, 50)); draw_chick(img, t, rx, g, 1.12, wing=t > ys[0], hop=hop_arc(t, [y + .1 for y in ys], .34, 46))
def lights(img, t, x, y, k=1.0):
    on = int(t * 6) % 2; glows(img, [(x - 24 * k, y, (170 if on else 60) * k, (90, 170, 255), 200), (x + 24 * k, y, (60 if on else 170) * k, (255, 90, 90), 200)])
def scene_fire(t):
    th = "fire"; v0, l2, a, r = verse_t(th), l2_t(th), ask_t(th), rev_t(th)
    if a <= t < r: return scene_ask(t, th)
    img = bg(th).copy(); e = engine_img()
    if t < l2:                     # the engine roars in
        q = _sm((t - v0) / 1.1); x = -500 + 1040 * q; y = 1090 + 5 * math.sin(t * 22) * (1 - .6 * q); k = 1.22; es = cached_scaled("eng", engine_img, (), k); shadow(img, x, 1285, 900); put(img, es, x, y - 10, 1.5 * math.sin(t * 9) * (1 - q)); lights(img, t, x + (630 - 380) * k, y - 10 + (44 - 202) * k, 1.4); d = ImageDraw.Draw(img)
        # mystery driver behind the glass
        if q < .98:
            for j in range(4): yy = 900 + j * 85; d.rounded_rectangle([x - 640 - 40 * j, yy, x - 490, yy + 12], 6, fill=WHITE)
        w = wi(th, 0, 3); burst2(img, t, w, "NEE NAW!", 540, 620, (120, 190, 255), 1.4, 150, DEEP); burst2(img, t, wi(th, 0, 0), "BIG!", 540, 600, YEL, .8, 150, DEEP)
    elif t < a:
        s0, s1 = wi(th, 1, 0), wi(th, 1, 6); es = cached_scaled("eng", engine_img, (), .82); put(img, es, 130, 1040); lights(img, t, 130 + 250 * .82, 1040 - 158 * .82)
        fk = 1 - _sm((t - s0 - .5) / max(.5, s1 - s0 - .1)); d = ImageDraw.Draw(img)
        for sg in (-1, 1): d.line([(850 - sg * 100, 1250), (850 + sg * 100, 1215)], fill=(136, 86, 52), width=30)
        flame(img, 850, 1215, 1.25 * fk, t); fl = 70 if t < s0 + 3 else 60; mp = draw_job(img, t, th, 330, 1262, 1.0, flip=fl, sil=1, sway=1, bob_amp=5, lean=5 if t < s1 else 0); tx, ty = mp(*tip(fl)); d = ImageDraw.Draw(img)
        hose = bez((60, 1240), (260, 1330), (560, 1330), (tx - 20, ty + 10)); d.line(hose, fill=(120, 60, 20), width=36, joint="curve"); d.line(hose, fill=(255, 176, 50), width=24, joint="curve"); d.line([(tx - 24, ty + 14), (tx + 46, ty - 22)], fill=(190, 200, 220), width=42); d.line([(tx + 34, ty - 18), (tx + 64, ty - 34)], fill=(232, 60, 66), width=54)
        water(img, (tx + 66, ty - 36), (850, 1150), t, s0, s1 + .35)
        puffs(img, t, [(s0 + .7 + .25 * j, 850 + 50 * math.sin(j * 2), 1130) for j in range(9)], 1.0, 1.3, (-20, -240)); burst2(img, t, s0, "WHOOSH!", 620, 580, AQUA, 1.1, 140, DEEP); burst2(img, t, s1 + .1, "ALL OUT!", 720, 700, YEL, .9, 110, DEEP)
    else: es = cached_scaled("eng", engine_img, (), 1.15); put(img, es, 560, 1000); lights(img, t, 560 + 250 * 1.15, 1000 - 158 * 1.15, 1.3); reveal(img, t, th); friends(img, t, th)
    draw_label(img, t, th); return img
def scene_build(t):
    th = "build"; v0, l2, a, r = verse_t(th), l2_t(th), ask_t(th), rev_t(th)
    if a <= t < r: return scene_ask(t, th)
    img = bg(th).copy(); d = ImageDraw.Draw(img); bs = brick_ts(); land = wi(th, 0, 2)
    def crane(hx, hy): d.line([(hx, 490), (hx, hy)], fill=(80, 84, 110), width=7); d.arc([hx - 20, hy - 6, hx + 20, hy + 34], 330, 200, fill=(80, 84, 110), width=9)
    if t < l2:                     # the crane lowers a yellow hat
        q = _sm((t - v0) / max(.4, land - v0)); on = t >= land; sway = 14 * math.sin(t * 4) * (1 - q); sq = pulse(t, [land], .3); gx, gy, k = 480, 1262, 1.25
        mp = draw_job(img, t, th, gx, gy + 14 * sq, k, flip=120 if on else 60, sil=2 if on else 3, bob_amp=3 if not on else 10, sway=0 if not on else 4, lift=hop_arc(t, [wi(th, 0, 4)], .4, 60))
        hy = 560 + (780 - 560) * q if not on else 780 - 300 * _sm((t - land - .1) / .5); d = ImageDraw.Draw(img)
        if not on: h = cached_scaled("hatb", hat_img, (th, 125), 1.0); px, py = mp(190, 0); put(img, h, px + sway, 560 + (py - 560) * q ** 1.2, sway * .4); hy = 560 + (py - 560) * q ** 1.2 - 100
        crane(gx + sway, hy)
        cone(img, 170, 1262, 1.1); cone(img, 900, 1262, 1.1); burst2(img, t, land, "PLOP!", 800, 640, YEL, .9, 150, DEEP); draw_chick(img, t, 800, 1262, 1.1, wing=on, hop=hop_arc(t, [land, land + .5], .35, 50))
    elif t < a:
        draw_job(img, t, th, 225, 1265, .98, flip=60 if int(t * 7) % 2 else 100, sil=2, lean=-5); cnt = 0
        for k, b in enumerate(bs):
            z = (t - b + .22) / .22
            if z <= 0: continue
            rr, c = divmod(k, 4); x = 520 + c * 132 + (22 if rr % 2 else -22); y = 1225 - rr * 66; q = min(1, z); s = pulse(t, [b], .15); put(img, cached_scaled("br", brick, (k % 3,), 1.06), x, y - 420 * (1 - q) ** 1.5 + 5 * s, 40 * (1 - q)); cnt += z >= 1
        crane(700, 620 + 20 * math.sin(t * 3)); d = ImageDraw.Draw(img)
        for j, i in enumerate((1, 3, 5)): burst2(img, t, bs[4 * j], f"ROW {j + 1}!", 700, 760 - 30 * j, (ORANGE, YEL, PINK)[j], .85, 120, DEEP)
    else:
        for rr in range(6):
            for c in range(9): put(img, cached_scaled("br", brick, ((rr * 2 + c) % 3,), 1.06), c * 135 + (0 if rr % 2 else 60), 1210 - rr * 66)
        reveal(img, t, th); friends(img, t, th)
    draw_label(img, t, th); return img
def cone(img, x, g, k=1.0):
    d = ImageDraw.Draw(img); w = 70 * k; d.polygon([(x - 12 * k, g - 170 * k), (x + 12 * k, g - 170 * k), (x + w * .8, g - 14 * k), (x - w * .8, g - 14 * k)], fill=(255, 116, 40)); f = lambda h: 12 * k + (w * .8 - 12 * k) * h
    for h0, h1 in ((.3, .48), (.66, .84)): y = lambda h: g - 170 * k + 156 * k * h; d.polygon([(x - f(h0), y(h0)), (x + f(h0), y(h0)), (x + f(h1), y(h1)), (x - f(h1), y(h1))], fill=WHITE)
    d.rounded_rectangle([x - w * 1.1, g - 18 * k, x + w * 1.1, g + 4], 8, fill=(226, 92, 26))
def table(d, y=1130): d.rounded_rectangle([40, y, 1040, y + 40], 16, fill=(214, 150, 92)); d.rounded_rectangle([40, y, 1040, y + 14], 7, fill=(240, 188, 130)); d.rectangle([90, y + 40, 990, y + 400], fill=(176, 112, 66)); [d.rounded_rectangle([120 + 290 * k, y + 70, 380 + 290 * k, y + 380], 16, fill=(192, 128, 80)) for k in range(3)]
def scene_bake(t):
    th = "bake"; v0, l2, a, r = verse_t(th), l2_t(th), ask_t(th), rev_t(th)
    if a <= t < r: return scene_ask(t, th)
    img = bg(th).copy(); d = ImageDraw.Draw(img)
    if t < l2:
        s0, dg, ro, en = wi(th, 0, 0), wi(th, 0, 2), wi(th, 0, 4), wi(th, 0, 6); roll = t >= ro - .1; sq = pulse(t, [s0, dg], .45); draw_job(img, t, th, 540, 1185, 1.12, flip=20 if not roll else 28, sil=1, lean=9 * math.sin((t - ro) * 7) if roll else 0, bob_amp=6, lift=-22 * sq); d = ImageDraw.Draw(img); table(d); flat = _sm((t - ro) / max(.3, en - ro + .3)); w = 165 + 60 * sq + 190 * flat; h = 150 - 75 * sq - 86 * flat; wb = 6 * math.sin(t * 12) * (1 - flat)
        d.ellipse([540 - w - 12, 1118, 540 + w + 12, 1150], fill=(196, 132, 80)); poly_ = seg_poly((540 - w, 1140 - h - wb, 540 + w, 1140 + h + wb), 180, 360); d.polygon(poly_, fill=(250, 228, 186)); d.ellipse([540 - w, 1128, 540 + w, 1152], fill=(238, 208, 160)); 
        if flat < .7: hh = h * .55; [d.ellipse([540 + sg * 40 - 9, 1140 - hh - 14, 540 + sg * 40 + 9, 1140 - hh + 8], fill=INK) for sg in (-1, 1)]; d.arc([520, 1140 - hh - 4, 560, 1140 - hh + 26], 0, 180, fill=INK, width=6)
        if roll: put(img, pin_img(), 540 + 150 * math.sin((t - ro) * 7), 1140 - h - 34, 3 * math.sin(t * 9))
        dust = [(s0, 380, 1110), (s0, 700, 1110), (dg, 360, 1110), (dg, 720, 1110)]; puffs(img, t, dust, .8, .8, (0, -120)); burst2(img, t, s0, "SQUISH!", 270, 640, PINK, .75, 118, DEEP); burst2(img, t, dg, "SQUASH!", 790, 640, ORANGE, .75, 118, DEEP); burst2(img, t, ro, "ROLL!", 540, 560, YEL, .9, 140, DEEP); d = ImageDraw.Draw(img)
    elif t < a:                    # inside the glowing oven
        s0, bd = wi(th, 1, 0), wi(th, 1, 5); q = _sm((t - s0 - .1) / max(.5, bd + .3 - s0)); draw_job(img, t, th, 215, 1262, .98, flip=70, sil=1); d = ImageDraw.Draw(img); shadow(img, 710, 1275, 700); d = ImageDraw.Draw(img)
        d.rounded_rectangle([400, 560, 1020, 1270], 50, fill=(226, 84, 96)); d.rounded_rectangle([418, 574, 1002, 700], 34, fill=(246, 118, 124))
        for j in range(4): x = 490 + j * 100; d.ellipse([x - 32, 606, x + 32, 670], fill=WHITE); an = t * 2 * (j == 3) + j; d.line([(x, 638), (x + 24 * math.cos(an), 638 + 24 * math.sin(an))], fill=DEEP, width=9)
        d.rounded_rectangle([890, 598, 984, 678], 14, fill=(40, 40, 70)); outlined(d, (937, 640), str(max(0, 3 - int(q * 3.05))), font(62, True), (120, 255, 160), stroke=(20, 60, 40), sw=2, anchor="mm")
        d.rounded_rectangle([440, 720, 980, 1220], 36, fill=(190, 58, 76)); d.rounded_rectangle([500, 750, 920, 776], 13, fill=(240, 240, 250)); d.rounded_rectangle([480, 810, 940, 1180], 30, fill=(70, 30, 34)); g = Image.new("RGBA", (460, 370), (0, 0, 0, 0)); glows(g, [(230, 230, 300, (255, 150, 50), 190 + 20 * math.sin(t * 6))]); m = Image.new("L", (460, 370), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 459, 369], 30, fill=255); g.putalpha(ImageChops.multiply(g.getchannel("A"), m)); comp(img, g, 480, 810); d = ImageDraw.Draw(img)
        for yy in (1110,): d.line([(490, yy), (930, yy)], fill=(200, 200, 214), width=8)
        lf = cached_scaled("loaf", loaf, (int(round(q * 10)),), 1.18); put(img, lf, 710, 985); d = ImageDraw.Draw(img); d.polygon([(520, 822), (580, 822), (510, 960), (510, 900)], fill=(255, 220, 190))
        puffs(img, t, [(s0 + .5 + .3 * j, 620 + 90 * (j % 3), 570) for j in range(9)], .7, 1.2, (20, -130)); burst2(img, t, wi(th, 1, 3), "SO WARM!", 300, 620, ORANGE, .8, 92, DEEP); burst2(img, t, line_of(th, 1)["we"][-1] - .05, "DING!", 710, 560, YEL, .8, 150, DEEP)
    else:
        reveal(img, t, th, ground=1235); d = ImageDraw.Draw(img); friends(img, t, th)
        ys = yes_t(th); 
        for k in range(3):          # loaves pop up around Pip
            if t >= ys[k] - .05: z = ease_back(min(1, (t - ys[k] + .05) / .3)); put(img, cached_scaled("loaf", loaf, (10,), max(.1, .62 * z)), (330, 750, 540)[k], (1215, 1215, 1250)[k])
    draw_label(img, t, th); return img
@functools.lru_cache(None)
def cloud_spr(k100, sh=0): z = k100 / 100; return aa_layer((int(260 * z), int(150 * z)), lambda d, s: cloud(d, 125 * z * s, 80 * z * s, z * s, (255, 255, 255) if not sh else (226, 242, 255)))
def sky_clouds(img, t, layer):
    for k in range(6 if layer == 0 else 4):
        rg = random.Random(k + 20 * layer); sp = (90, 260)[layer]; z = (rg.uniform(.7, 1.1), rg.uniform(1.7, 2.3))[layer]; x = (rg.uniform(0, 1500) - sp * t) % 1700 - 300; y = (rg.uniform(480, 1150), (1160, 1240, 1200, 1270)[k % 4])[layer]; put(img, cloud_spr(int(z * 100) // 10 * 10, 1 - layer), x, y)
def scene_pilot(t):
    th = "pilot"; v0, l2, a, r = verse_t(th), l2_t(th), ask_t(th), rev_t(th)
    if a <= t < r: return scene_ask(t, th)
    if t < l2:
        img = bg(th).copy(); d = ImageDraw.Draw(img); sun(d, 900, 560, 70); sky_clouds(img, t, 0); q = _sm((t - v0) / 1.5); draw_plane(img, t, 140 + 400 * q, 1130 - 330 * q + 14 * math.sin(t * 3), 1.0, 14 * (1 - q) + 3 * math.sin(t * 2.2), 1); sky_clouds(img, t, 1); burst2(img, t, wi(th, 0, 0), "UP!", 330, 620, YEL, .8, 160, DEEP); burst2(img, t, wi(th, 0, 5), "ZOOM!", 640, 560, WHITE, .9, 140, DEEP); draw_bird(img, t, 900 - 60 * (t - v0), 760)
    elif t < a:                    # loop + rainbow trail
        img = bg(th).copy(); sky_clouds(img, t, 0); s0, s1 = wi(th, 1, 0), wi(th, 1, 4); d = ImageDraw.Draw(img); u = (t - l2) / max(1, a - l2)
        def pos(u): return 150 + 760 * u, 900 - 230 * math.sin(math.pi * u) + 40 * math.cos(u * 9)
        for j, c in enumerate(((255, 96, 96), (255, 176, 60), (255, 230, 90), (110, 220, 130), (100, 180, 255))):
            pts = [(-60, 900 + j * 20)] + [(pos(v)[0] - 260, pos(v)[1] + 10 + j * 20) for v in np.linspace(0, u, 30)]; d.line(pts, fill=c, width=22, joint="curve")
        p0, p1 = pos(u), pos(u + .02); an = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])); draw_plane(img, t, p0[0], p0[1], .92, an * .6, 1, flip=120 if t > wi(th, 1, 2) else 60); sky_clouds(img, t, 1); twinkles(img, t, s0, (200, 480, 950, 1050), 14, 2.2, 9); burst2(img, t, wi(th, 1, 1), "WINGS!", 560, 1090, (200, 220, 250), .9, 130, DEEP)
        if t > s1: burst2(img, t, s1, "WHEEE!", 330, 560, PINK, .9, 140, DEEP)
    else:
        img = bg("field").copy(); img.alpha_composite(plane_back().resize((960, 504)), (60, 740)); img.alpha_composite(plane_img().resize((960, 504)), (60, 740)); d = ImageDraw.Draw(img); d.ellipse([943 - 14, 1029 - 130, 943 + 14, 1029 + 130], fill=(110, 84, 76)); reveal(img, t, th); friends(img, t, th)
    draw_label(img, t, th); return img
def draw_bird(img, t, x, y):
    d = ImageDraw.Draw(img); w = 26 * math.sin(t * 12)
    d.ellipse([x - 34, y - 22, x + 34, y + 22], fill=(255, 150, 90)); d.polygon([(x - 6, y - 4), (x + 22, y - 4), (x + 14, y - 40 - w)], fill=(232, 110, 60)); d.polygon([(x - 32, y - 4), (x - 54, y + 4), (x - 32, y + 10)], fill=GOLD); d.ellipse([x - 22, y - 10, x - 12, y + 2], fill=INK)
def hat_on(img, job, x, y, k, ang=0): put(img, cached_scaled("hatb", hat_img, (job, 125), k), x, y, ang)
def scene_outro(t):
    img = bg("room").copy(); glows(img, [(540, 850, 640, (255, 255, 230), 130)]); end_t = 20 * BAR; end = t >= end_t; b0 = 18 * BAR; l1 = line_t("outro", 1) - .1
    if end: n = int((t - end_t) / .7)
    elif t < l1: n = 0
    else: n = sum(t >= wi("outro", 1, k) for k in (0, 2, 4))
    J = [THEMES[(k + n) % 4] for k in range(4)]; sw = [l1, wi("outro", 1, 2), wi("outro", 1, 4)] + [end_t + .7 * k for k in range(5)]; hop = hop_arc(t, sw, .36, 50); bg_, sm = wi("outro", 0, 0), wi("outro", 0, 2); up = t > l1 and int(t * 3) % 2
    if t < l1:                     # big or small: Pip grows and shrinks
        s = .95 + .22 * _sm((t - bg_) / .25) - .5 * _sm((t - sm) / .25) + .28 * _sm((t - wi("outro", 0, 3)) / .3)
    else: s = 1.0
    hb = 0 if t < l1 else hop; draw_bunny(img, t, 185, 1262, 1.05, arms="up" if up or end else "down", hop=hb); hat_on(img, J[1], 185, 1262 - 400 * 1.05 + 78 - hb, .68); draw_chick(img, t, 900, 1262, 1.3, wing=bool(up) or end, hop=hb); hat_on(img, J[2], 893, 1262 - 210 * 1.3 - 4 - hb, .6)
    draw_job(img, t, J[0], 540, 1262, s, flip=wave_flip(t) if end else (120 if t > l1 else None), joy=t > l1, lift=hop if t >= l1 else 0); d = ImageDraw.Draw(img)
    if not end:
        if t < l1: headline(img, "WHAT WILL YOU BE?", "Tell us your dream job!", YEL, ease_back(min(1, (t - b0) / .4 + .1)))
        else: headline(img, "DREAM IT, TRY IT!", "You can be anything!", (255, 140, 180), ease_back(min(1, (t - l1) / .4)))
        draw_strip(img, t, None); burst2(img, t, bg_, "BIG!", 540, 530, ORANGE, .7, 150, DEEP); burst2(img, t, sm, "small!", 540, 700, PINK, .8, 84, DEEP); twinkles(img, t, l1, (150, 460, 930, 1000), 18, 2.4, 7)
    else:
        z = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "Thank you, helpers!", font(int(88 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1400), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1495), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 28, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "fire": scene_fire, "build": scene_build, "bake": scene_bake, "pilot": scene_pilot, "outro": scene_outro}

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

