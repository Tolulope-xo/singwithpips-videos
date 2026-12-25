"""Sing with Pip #78 — "Haircut Day! Snip, Snip with Pip!" — original ROUTINE song: a calm, happy first haircut in 4 steps.
V1 HOP UP: windy street + barber shop, chair, cape, pump-pump-pump; V2 SPRITZ & COMB: spray, tickly drops, comb, tangles hop out;
V3 SNIP: feeling nervous + holding a paw, Grandpa snips, golden curls fall; V4 DRY: whoosh, fluffy poof, mirror, every curl shines.
NEW friend Leo the lion cub. NEW MIRROR strip: four round mirrors show Leo's hair change step by step. Original rhyme, original
tune (C major, 74 BPM "barbershop rag": tack piano, upright bass, humming quartet, scissors as hi-hat, finger snaps).
Pip's sprite is identical to video #1. Safety: only Grandpa (a grown-up) uses the scissors.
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
THEMES = ["hop", "spritz", "snip", "dry"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (C major ragtime turnaround: C-E7 | A7-D7 | F-C | D7-G7)
M1 = ["G5", "E5", "C5", "E5", "Ab5", "B5", "E5"]
M2 = ["A5", "G5", "E5", "Db5", "D5", "Gb5", "A5"]
M3 = ["A5", "F5", "A5", "C6", "G5", "E5", "G5"]
M4 = ["Gb5", "A5", "D5", "Gb5", "G5", "B5", "G5"]
MEL = [M1, M2, M3, M4]
VERSES = [
    ("hop", ["Le-o's mane is big and wild,", "Hop up on the chair and smile!", "Pop a cape on, nice and neat,", "Pump, pump, pump! Up goes the seat!"]),
    ("spritz", ["Spray the wa-ter, spritz, spritz, spritz,", "Cool-ing drops and tick-ly bits!", "Comb it gen-tly, comb it slow,", "Out the lit-tle tan-gles go!"]),
    ("snip", ["Feel-ing ner-vous? That's o-kay,", "Pip is here with you to-day!", "Snip, snip, snip! The curls fall down,", "Soft and gold-en, all a-round!"]),
    ("dry", ["Whoosh! The dry-er blows warm air,", "Fluf-fy, puf-fy, hap-py hair!", "Look! The mir-ror shows your face,", "Ev-ery curl is in its place!"]),
]
OUTRO = ["Thank you, Grand-pa! High five, Pip!", "Hair-cut day is fun! Snip, snip!"]
TITLE_WORDS = ["Haircut", "Day!", "Snip,", "snip", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role, span=1):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, span=span, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, MEL)): add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], M3, "outro", 0)
add_line(19, OUTRO[1], M4, "outro", 1, 2)

def retime_default():
    for i, L in enumerate(LINES):
        L["t"] = L["bar"] * BAR; L["end"] = (L["bar"] + L["span"]) * BAR
        L["syl"] = [L["t"] + k * E * L["span"] for k in range(7)]
        wt, we, k = [], [], 0
        for w, n in L["words"]: wt.append(L["syl"][k]); k += n; we.append(L["t"] + k * E * L["span"] - .05)
        L["wt"], L["we"] = wt, we
retime_default()

SCENES = [("intro", 0, 2), ("hop", 2, 6), ("spritz", 6, 10), ("snip", 10, 14), ("dry", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E for k in range(6)]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def wend(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
POP0 = .45
def snips(): return [wi("snip", 2, k) for k in range(3)]
def pumps(): return [wi("hop", 3, k) for k in range(3)]
def spritzes(): return [wi("spritz", 0, k) for k in (3, 4, 5)]
def tangle_ts(): a = wi("spritz", 3, 0); return [a + .1 + .42 * k for k in range(5)]
def curl_ts(): a = wi("dry", 3, 0); b = wend("dry", 3); return [a + (b - a) * k / 8 for k in range(9)]
def outro_snips(): return [wi("outro", 1, 4), wi("outro", 1, 5)]

def sfx_events():
    ev = [(.02, ("rustle", 0)), (POP0, ("boing", 0)), (POP0 + .05, ("tada", 0)), (TITLE_T[2], ("snip", 0)), (TITLE_T[3], ("snip", 1)), (TITLE_T[-1], ("tada", 1))]
    for k in range(4): ev.append((verse_t(THEMES[k]) + .02, ("whoosh", k)))
    ev += [(wi("hop", 0, 3), ("rustle", 1)), (wi("hop", 0, 5), ("boing", 1)), (wi("hop", 1, 0), ("up", 0)), (wi("hop", 1, 4), ("boing", 0)), (wi("hop", 1, 6), ("ding", 4)), (wi("hop", 2, 0), ("whoosh", 1)), (wi("hop", 2, 2), ("flap", 0)), (wi("hop", 2, 6), ("ding", 5))]
    ev += [(p, ("pump", k)) for k, p in enumerate(pumps())] + [(wi("hop", 3, 3), ("up", 1)), (wi("hop", 3, 6), ("ding", 7))]
    ev += [(s, ("spritz", k)) for k, s in enumerate(spritzes())] + [(wi("spritz", 0, 0), ("spritz", 3))] + [(wi("spritz", 1, 0) + .24 * k, ("drip", k)) for k in range(11)] + [(wi("spritz", 1, 3), ("giggle", 0)), (wi("spritz", 1, 4), ("giggle", 1))]
    ev += [(wi("spritz", 2, 0), ("comb", 0)), (wi("spritz", 2, 3), ("comb", 1))] + [(x, ("pop", k)) for k, x in enumerate(tangle_ts())]
    ev += [(wi("snip", 0, 0), ("wobble", 0)), (wi("snip", 1, 0), ("ding", 2)), (wi("snip", 1, 5), ("ding", 4))] + [(s, ("snip", k)) for k, s in enumerate(snips())] + [(snips()[-1] + .3, ("snip", 0)), (snips()[-1] + .6, ("snip", 1))]
    ev += [(wi("snip", 3, 0) + .3 * k, ("ding", 7 - k % 5)) for k in range(7)] + [(wi("dry", 0, 0), ("dryer", 0)), (wi("dry", 1, 0), ("pop", 1)), (wi("dry", 1, 1), ("boing", 1)), (wi("dry", 1, 2), ("tada", 1))]
    ev += [(wi("dry", 2, 0), ("up", 1)), (wi("dry", 2, 5), ("tada", 2))] + [(c, ("ding", k)) for k, c in enumerate(curl_ts())]
    ev += [(wi("outro", 0, 0), ("ding", 3)), (wi("outro", 0, 4), ("clap", 0)), (wi("outro", 0, 4) + .02, ("tada", 0))] + [(s, ("snip", k)) for k, s in enumerate(outro_snips())] + [(outro_snips()[1] + .3, ("tada", 1)), (21 * BAR, ("tada", 1))]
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
    def tack(m, d=.7):                                   # honky-tonk tack piano: two detuned strings + click
        t = T(d); y = 0
        for dt in (.9975, 1.0025):
            f = midi_f(m) * dt; y = y + sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.exp(-t * (3.2 + 1.5 * k)) for k in range(1, 9))
        return y * np.minimum(1, t / .002) * np.clip((d - t) / .05, 0, 1) + noise(d, 2500, 8000, 6) * np.exp(-t * 160) * .5
    @functools.lru_cache(None)
    def bass(m, d=.45):
        t = T(d); f = midi_f(m) * (1 + .02 * np.exp(-t * 60)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .45 * np.sin(2 * ph) * np.exp(-t * 7) + .2 * np.sin(3 * ph) * np.exp(-t * 14)) * np.exp(-t * 4.5) * np.minimum(1, t / .004) * np.clip((d - t) / .05, 0, 1)
    @functools.lru_cache(None)
    def voice(m, d, v="oo"):                             # humming quartet: harmonics shaped by vowel formants
        t = T(d); f0 = midi_f(m); ph = 2 * np.pi * np.cumsum(f0 * (1 + .006 * np.sin(2 * np.pi * 5.2 * t + m))) / SR; F = {"oo": ((330, 90, 1), (800, 120, .25)), "ah": ((720, 130, 1), (1150, 160, .6), (2500, 250, .15))}[v]; y = 0
        for k in range(1, 14):
            fk = f0 * k; a = sum(g * math.exp(-((fk - c) / (2 * b)) ** 2) for c, b, g in F) / k ** .4 + (.25 if k == 1 else 0); y = y + a * np.sin(k * ph)
        return y * np.minimum(1, t / .035) * np.clip((d - t) / .07, 0, 1)
    @functools.lru_cache(None)
    def snap(): t = T(.09); return noise(.09, 1500, 3800, 14) * np.exp(-t * 75) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 110) * .5
    @functools.lru_cache(None)
    def clip(k=0):                                       # one scissor click
        t = T(.07); return (noise(.07, 4500, 12000, 31 + k) + .6 * np.sin(2 * np.pi * (5200 + 700 * k) * t)) * np.exp(-t * 85)
    @functools.lru_cache(None)
    def brush(): t = T(.16); return noise(.16, 2500, 8000, 3) * np.sin(np.pi * t / .16) ** 1.5
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * np.exp(-t * 4.5) * np.minimum(1, t / .002)
    def slide(d, f0, f1):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"C": (60, 64, 67), "E7": (59, 62, 68), "A7": (61, 64, 67), "D7": (60, 62, 66), "F": (60, 65, 69), "G7": (59, 62, 65), "Am": (60, 64, 69), "C6": (60, 64, 69)}
    ROOT = {"C": 36, "E7": 40, "A7": 45, "D7": 38, "F": 41, "G7": 43, "Am": 45, "C6": 36}
    V = [["C", "E7"], ["A7", "D7"], ["F", "C"], ["D7", "G7"]]
    bars = [["C", "A7"], ["D7", "G7"]] + V * 4 + [["F", "C"], ["D7", "D7"], ["G7", "G7"], ["C6"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((48, 60, 64, 67, 72, 76, 81, 84)): add(tack(m, 1.8), t0 + j * .05, .1)
            for m in (55, 60, 64, 69): add(voice(m, 1.9, "ah"), t0, .06)
            add(bass(36, 1.3), t0, .35); add(clip(0), t0 + 2 * Q, .1); add(clip(1), t0 + 2.3 * Q, .1); continue
        calm = vi == 2 and role in (0, 1); wet = vi == 1; airy = vi == 3
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half
            if calm:                                     # only the humming quartet + soft bass: feeling nervous, then safe
                for m in cv: add(voice(m, half * .98, "oo"), h0, .055)
                add(voice(r + 12, half * .98, "oo"), h0, .07); add(bass(r, .9), h0, .2); add(bell(cv[1] + 24, .8), h0 + Q, .03); continue
            add(bass(r), h0, .3); add(bass(r + 7 if r < 42 else r - 5), h0 + Q, .24)
            if airy or b >= 18: add(bass(r + 4 if ch in ("C", "F") else r + 2, .3), h0 + 1.5 * Q, .16)
            for k in (.5, 1.5):                          # stride piano off-beats
                for m in cv: add(tack(m, .3), h0 + k * Q, .045)
            if wet:                                      # plinky raindrop arpeggio
                for k in range(8): add(bell(cv[(0, 2, 1, 2, 0, 1, 2, 1)[k]] + 24, .35), h0 + k * S16, .032)
            if airy or b >= 18 or b < 2:
                for s, L_ in ((0, .8), (.75, .22), (1, .8)):
                    for m in cv: add(voice(m, Q * L_ * .9, "ah" if s == 1 else "oo"), h0 + s * Q, .034)
        for k in range(8):
            if calm: add(brush(), t0 + k * Q / 2, .02)
            else: add(clip(k % 2), t0 + k * Q / 2 + (.02 if k % 2 else 0), .03 if k % 2 else .015)
        if not calm:
            for k in (1, 3): add(snap(), t0 + k * Q, .2); add(brush(), t0 + k * Q, .05)
        if role in (1, 3) or b in (0, 1, 18):            # quartet answers "doo-doo-ah"
            cv = CH[chs[-1]]
            for s, d, v in ((2.75, .2, "oo"), (3.0, .22, "oo"), (3.35, .5, "ah")):
                for m in cv: add(voice(m, Q * d * 1.3, v), t0 + s * Q, .04)
        if role == 3 or b == 1:
            for j, m in enumerate((67, 69, 71, 72, 74, 76)): add(tack(m, .2), t0 + BAR - (6 - j) * S16 * .9, .05)
    for L in LINES:
        for k, m in enumerate(L["mel"]): add(tack(N[m], .6), L["bar"] * BAR + k * E * L["span"], .16 if with_lead else .07)
    for k, m in enumerate(("G5", "E5", "A5", "Gb5", "B5", "C6")): add(tack(N[m]), TITLE_T[k] + .02, .09)
    SC = [72, 74, 76, 77, 79, 81, 83, 84, 86, 88]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.55); add(noise(.55, 350, 3200, 20 + a) * np.sin(np.pi * t / .55) ** 2, st, .08)
        elif kind == "rustle":
            for j in range(4): t = T(.1); add(noise(.1, 1800, 6500, 50 + j) * np.sin(np.pi * t / .1), st + j * .1, .09)
        elif kind == "snip": add(clip(a % 2), st, .4); add(clip(1), st + .07, .3)
        elif kind == "spritz": t = T(.24); add(noise(.24, 4500, 12000, 70 + a) * np.minimum(1, t / .01) * np.exp(-t * 11), st, .2)
        elif kind == "drip": add(slide(.07, 900 + 130 * (a * 3 % 7), 1700 + 160 * (a * 3 % 7)), st, .045)
        elif kind == "comb":
            for j in range(12): t = T(.03); add(noise(.03, 1500, 4000, 80 + j) * np.exp(-t * 120), st + j * .055, .1 - .004 * j)
        elif kind == "pump": t = T(.3); add(noise(.3, 300, 1600, 90) * np.sin(np.pi * t / .3) ** 2, st, .13); add(slide(.22, 180 + 50 * a, 300 + 80 * a), st, .12)
        elif kind == "dryer": t = T(2.3); add(noise(2.3, 350, 1900, 17) * np.minimum(1, t / .25) * np.clip((2.3 - t) / .5, 0, 1) * (1 + .15 * np.sin(2 * np.pi * 7 * t)), st, .09)
        elif kind == "giggle":
            for j in range(4): add(slide(.07, 900 + 80 * a, 1250 + 90 * a - 60 * j), st + j * .09, .035)
        elif kind == "wobble": t = T(.7); add(np.sin(2 * np.pi * np.cumsum(260 + 25 * np.sin(2 * np.pi * 7 * t) - 60 * t) / SR) * np.sin(np.pi * t / .7), st, .05)
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "clap": t = T(.16); add(noise(.16, 900, 4500, 61) * np.exp(-t * 35), st, .4)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .08)
        elif kind == "flap": t = T(.3); add(noise(.3, 250, 1200, 15) * np.sin(np.pi * t / .3) ** 2, st, .14)
        elif kind == "up": add(slide(.45, 380 + 40 * a, 1100 + 80 * a), st, .045)
        elif kind == "ding": add(bell(SC[a % 10] + 12, 1.0), st, .07)
        elif kind == "tada":
            for j, m in enumerate((60, 64, 67, 72, 76)): add(tack(m + 12, .9), st + j * .05, .07)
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



# ---------------------------------------------------------------- Grandpa Penguin (from #41/#47/#51)
GPA, GPA_B, CAP = (108, 128, 168), (250, 246, 236), (160, 112, 72)
def grandpa_img(joy=False, blink=False, smile=False, arms=0, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 90, 398, cx - 15, 436), fill=ORANGE)
        ell(d, s, (cx + 15, 398, cx + 90, 436), fill=ORANGE)
        for side in (-1, 1):
            ang = math.radians(15 + (arms if side == -1 else 0)) * side
            px, py = cx + side * 105, 215
            base = [(0, 0), (side * 28, 20), (side * 50, 135), (side * 18, 145), (side * -5, 60)]
            pts = [(px + x * math.cos(-ang) - y * math.sin(-ang), py + x * math.sin(-ang) + y * math.cos(-ang)) for x, y in base]
            poly(d, s, pts, fill=GPA)
        ell(d, s, (cx - 118, 50, cx + 118, 418), fill=GPA)
        ell(d, s, (cx - 86, 160, cx + 86, 408), fill=GPA_B)
        ell(d, s, (cx - 80, 78, cx - 2, 192), fill=GPA_B)
        ell(d, s, (cx + 2, 78, cx + 80, 192), fill=GPA_B)
        ell(d, s, (cx - 104, 26, cx + 104, 112), fill=CAP)
        ell(d, s, (cx - 30, 78, cx + 130, 108), fill=darker(CAP, 30))
        for j in range(4):
            line(d, s, [(cx - 80 + j * 40, 40), (cx - 90 + j * 40, 95)], darker(CAP, 18), 4)
        ell(d, s, (cx - 10, 22, cx + 10, 38), fill=darker(CAP, 30))
        for side, ex in ((-1, cx - 40), (1, cx + 40)):
            if blink or joy:
                d.arc([(ex - 18) * s, 124 * s, (ex + 18) * s, 152 * s], 200, 340, fill=NAVY, width=6 * s)
            else:
                ell(d, s, (ex - 18, 114, ex + 18, 154), fill=NAVY)
                ell(d, s, (ex - 3, 120, ex + 9, 132), fill="white")
            ell(d, s, (ex - 26, 100, ex + 26, 116), fill=(245, 245, 250))
        ell(d, s, (cx - 82, 166, cx - 52, 184), fill=(255, 160, 180))
        ell(d, s, (cx + 52, 166, cx + 82, 184), fill=(255, 160, 180))
        poly(d, s, [(cx - 22, 160), (cx + 22, 160), (cx, 186)], fill=ORANGE)
        ell(d, s, (cx - 42, 176, cx + 2, 198), fill=(245, 245, 250))
        ell(d, s, (cx - 2, 176, cx + 42, 198), fill=(245, 245, 250))
        if smile:
            d.arc([(cx - 24) * s, 190 * s, (cx + 24) * s, 216 * s], 20, 160, fill=(170, 40, 60), width=6 * s)
        poly(d, s, [(cx, 238), (cx - 40, 220), (cx - 40, 258)], fill=RED)
        poly(d, s, [(cx, 238), (cx + 40, 220), (cx + 40, 258)], fill=RED)
        ell(d, s, (cx - 11, 228, cx + 11, 248), fill=darker(RED, 40))
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

def draw_grandpa(img, t, cx, ground, scale=0.9, joy=False, smile=False, arms=0, lean=0, lift=0, bob_amp=10):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    blink = ((t + 1.3) % 4.1) < 0.12
    shadow(img, cx, ground, 250 * scale)
    paste_rot(img, grandpa_img(joy, blink, smile, arms), cx, ground + 8 + bob - lift, math.sin(math.pi * beat) * 3 + lean, scale)

# ---------------------------------------------------------------- Leo the lion cub (NEW friend, original design)
LW, LH, LCX, LCY = 760, 960, 380, 350           # canvas; head centre
FUR, FUR_D, FUR_L, CAPE, CAPE_D = (255, 204, 112), (232, 164, 74), (255, 240, 208), (40, 186, 180), (24, 146, 146)
HAIRC = ((226, 122, 44), (244, 150, 58), (204, 98, 36)); CURL = (250, 176, 66)
@functools.lru_cache(None)
def locks(style, cut):
    """mane = list of (angle, length, width, colour, tip radius)."""
    rg = random.Random(11); n, out = 30, []
    for k in range(n):
        a = math.radians(90 + 360 * (k + .5) / n); short = style in ("short", "fluff") or k / n < cut / 3
        if style == "wild": out.append((a + rg.uniform(-.12, .12), rg.uniform(195, 292), rg.uniform(46, 70), HAIRC[k % 3], rg.uniform(34, 50)))
        elif style == "fluff": out.append((a, 196, 78, HAIRC[k % 2], 47))
        elif short: out.append((a, 158, 66, HAIRC[k % 2], 38))
        else: out.append((a, 232 + 26 * (k % 2), 58, HAIRC[k % 3], 30))
    if style == "wild": out += [(math.radians(k * 45 + 20), 160, 90, HAIRC[(k + 1) % 3], 60) for k in range(8)]
    return out
def curl_mark(d, s, x, y, r, col, flip=1):
    pts = [(x + flip * r * (1 - j / 26) * math.cos(j * .42), y + r * (1 - j / 26) * math.sin(j * .42)) for j in range(24)]; line(d, s, pts, col, max(4, r * .2))
def leo_draw(d, s, style, cut, wind, droop, expr, mouth, blink, cape, arms, cover):
    E_ = lambda x, y, rx, ry, col: ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col); cx, cy = LCX, LCY
    # tail, legs, body
    if not cape: line(d, s, bez((cx + 90, 800), (cx + 230, 830), (cx + 250, 700), (cx + 220, 640)), FUR_D, 26); E_(cx + 220, 628, 36, 42, HAIRC[0])
    for sg in (-1, 1): E_(cx + sg * 66, 896, 58, 34, FUR_D); [E_(cx + sg * 66 + j * 26, 904, 9, 10, FUR_L) for j in (-1, 0, 1)]
    E_(cx, 700, 140, 190, FUR); E_(cx, 730, 92, 140, FUR_L)
    if cape:
        L, R = bez((cx - 80, 500), (cx - 170, 560), (cx - 200, 700), (cx - 226, 850)), bez((cx + 226, 850), (cx + 200, 700), (cx + 170, 560), (cx + 80, 500)); hem = [(cx - 226 + 452 * j / 12, 850 + (22 if j % 2 else 0)) for j in range(13)]
        poly(d, s, L + hem + R, fill=CAPE)
        for x, y in ((-120, 640), (-40, 610), (50, 640), (130, 660), (-150, 760), (-70, 730), (10, 750), (90, 760), (170, 790), (-110, 820), (-20, 830), (70, 835)): poly(d, s, star_pts(cx + x, y, 20, .5, x * .1), fill=(255, 236, 140))
        for sg in (-1, 1): line(d, s, [(cx + sg * 60, 620), (cx + sg * 96, 846)], CAPE_D, 5)
    else:
        for sg in (-1, 1):
            a = [(cx + sg * 118, 610), (cx + sg * 176, 560), (cx + sg * 214, 470)] if arms == "up" else [(cx + sg * 118, 610), (cx + sg * 158, 690), (cx + sg * 140, 770)]
            line(d, s, a, FUR, 54); [E_(x, y, 27, 27, FUR) for x, y in a]; E_(a[-1][0], a[-1][1], 33, 33, FUR_L if arms == "up" else FUR)
    # mane
    dk = .18 if droop > .3 else 0; tips = []
    for a, L_, w_, c, r in locks(style, cut):
        ca, sa = math.cos(a), math.sin(a); c = blend(c, (110, 60, 40), dk); tx = cx + ca * L_ * (1 - .16 * droop) + wind * 46 * (L_ / 200) * (1 if abs(ca) < .9 else .7); ty = cy + sa * L_ * (1 - .12 * droop) + droop * 74 * (1 - max(0, sa) * .7) + abs(wind) * 10 * math.sin(a * 5)
        mx, my = cx + ca * L_ * .55, cy + sa * L_ * .55; line(d, s, [(cx + ca * 60, cy + sa * 60), (mx, my), (tx, ty)], c, w_); E_(mx, my, w_ / 2, w_ / 2, c); E_(tx, ty, r * (1 - .3 * droop), r, c); tips.append((tx, ty, r, c, ca))
    if droop < .5:
        for tx, ty, r, c, ca in tips: curl_mark(d, s, tx, ty, r * .62, lighter(c, 34), 1 if ca > 0 else -1)
    else:
        for a in range(0, 360, 24): r_ = math.radians(a); line(d, s, [(cx + 128 * math.cos(r_), cy + 122 * math.sin(r_)), (cx + 176 * math.cos(r_), cy + 160 * math.sin(r_) + 26)], blend(HAIRC[1], WHITE, .15), 6)
    # ears + face
    for sg in (-1, 1): E_(cx + sg * 100, cy - 98, 42, 42, FUR); E_(cx + sg * 100, cy - 94, 24, 24, (255, 160, 150))
    E_(cx, cy, 134, 122, FUR)
    if style in ("short", "fluff") or cut >= 3:           # neat fringe with one happy curl
        for x, y, r in ((-52, -100, 34), (-8, -114, 40), (42, -104, 36)): E_(cx + x, cy + y, r, r, HAIRC[1])
        curl_mark(d, s, cx + 4, cy - 110, 26, lighter(HAIRC[1], 50))
    else:
        for x, a in ((-56, -.3), (-10, 0), (40, .35)): poly(d, s, [(cx + x - 30, cy - 118), (cx + x + 34, cy - 118), (cx + x + 40 * a, cy - 52 + droop * 16)], fill=blend(HAIRC[1], (110, 60, 40), dk))
    E_(cx, cy + 48, 72, 52, FUR_L)
    for sg in (-1, 1):
        ex, ey = cx + sg * 56, cy - 8
        if expr == "joy" or blink: d.arc([(ex - 24) * s, (ey - 14) * s, (ex + 24) * s, (ey + 26) * s], 200, 340, fill=INK, width=int(9 * s))
        elif expr == "tickle": line(d, s, [(ex - sg * -20, ey - 16), (ex - sg * 18, ey), (ex + sg * 20, ey + 16)], INK, 9)
        else: E_(ex, ey, 25, 30, INK); E_(ex + 7, ey - 11, 9, 10, WHITE); E_(ex - 8, ey + 11, 5, 5, WHITE)
        if expr == "worry": line(d, s, [(cx + sg * 88, cy - 44), (cx + sg * 34, cy - 60)], HAIRC[2], 10)
        E_(cx + sg * 98, cy + 36, 21, 14, (255, 146, 140)); [E_(cx + sg * (34 + 14 * j), cy + 50 + 10 * (j % 2), 4, 4, FUR_D) for j in range(3)]
    poly(d, s, [(cx - 22, cy + 18), (cx + 22, cy + 18), (cx, cy + 42)], fill=(190, 84, 84)); E_(cx, cy + 20, 22, 9, (190, 84, 84))
    if expr == "worry" and not mouth: line(d, s, [(cx - 30 + 10 * j, cy + 68 + (6 if j % 2 else -3)) for j in range(7)], INK, 7)
    elif mouth: poly(d, s, seg_poly((cx - 38, cy + 14, cx + 38, cy + 98), 0, 180), fill=(170, 40, 60)); E_(cx, cy + 86, 20, 9, (255, 120, 140))
    else: [d.arc([(cx + min(0, sg * 32)) * s, (cy + 36) * s, (cx + max(0, sg * 32)) * s, (cy + 72) * s], 0, 180, fill=INK, width=int(7 * s)) for sg in (-1, 1)]
    if cover:                                             # the big hair ball: only a nose pokes out
        rg = random.Random(4)
        for k in range(46): a, r = rg.uniform(0, 6.28), 150 * math.sqrt(rg.random()); x, y = cx + r * math.cos(a), cy + r * math.sin(a); c = HAIRC[k % 3]; E_(x, y, 56, 56, c); curl_mark(d, s, x, y, 34, lighter(c, 34), 1 if k % 2 else -1)
        E_(cx, cy + 30, 34, 24, (190, 84, 84)); E_(cx - 9, cy + 22, 9, 6, (240, 170, 160))
@functools.lru_cache(maxsize=260)
def leo_img(style="wild", cut=0, wind=0, droop=0, expr=None, mouth=False, blink=False, cape=False, arms="down", cover=False):
    return aa_layer((LW, LH), lambda d, s: leo_draw(d, s, style, cut, wind / 4, droop / 4, expr, mouth, blink, cape, arms, cover))
@functools.lru_cache(maxsize=260)
def leo_sc(k, args): return leo_img(*args).resize((int(LW * k), int(LH * k)), Image.LANCZOS)
def draw_leo(img, t, x, g, k=.6, style="wild", cut=0, wind=0, droop=0, expr=None, mouth=None, cape=False, arms="down", cover=False, lift=0, ang=0, sway=2, bob=6, sh=False, sxy=(1, 1)):
    """feet at g. Returns the head centre on screen."""
    beat, ph = beat_info(t + .1); b = abs(math.sin(math.pi * ph)) * bob; lo = last_onset(t); m = (lo is not None and t - lo < .16) if mouth is None else mouth; bl = ((t + 1.1) % 3.5) < .12
    if sh: shadow(img, x, g, 330 * k, max(.3, 1 - lift / 500))
    spr = leo_sc(round(k, 2), (style, cut, int(round(wind * 4)), int(round(droop * 4)), expr, m, bl, cape, arms, cover)); w, h = spr.size
    if sxy != (1, 1): spr = spr.resize((int(w * sxy[0]), int(h * sxy[1])), Image.BILINEAR); w, h = spr.size
    a = ang + sway * math.sin(math.pi * beat); r = spr.rotate(a, resample=Image.BICUBIC, expand=True); bot = g + 24 * k - b - lift; comp(img, r, x - r.width / 2, bot - h / 2 - r.height / 2)
    dy = -(h / 2 - LCY * k * sxy[1]); th = math.radians(a); return x + dy * math.sin(th), bot - h / 2 + dy * math.cos(th)

# ---------------------------------------------------------------- barber-shop props (original simple designs)
def spr(size): return lambda fn: functools.lru_cache(None)(lambda *a: aa_layer(size, lambda d, s: fn(d, s, *a)))
CHROME, CHR_D, LEATH, LEATH_D = (214, 224, 236), (150, 164, 186), (236, 84, 84), (192, 54, 66)
@spr((520, 640))
def chair_back(d, s):
    d.rounded_rectangle([110 * s, 120 * s, 410 * s, 560 * s], 70 * s, fill=LEATH_D); d.rounded_rectangle([126 * s, 134 * s, 394 * s, 550 * s], 60 * s, fill=LEATH)
@spr((520, 460))
def chair_front(d, s):                    # seat y=110; base handled separately
    for x in (40, 420): d.rounded_rectangle([x * s, 30 * s, (x + 60) * s, 70 * s], 20 * s, fill=LEATH); d.rounded_rectangle([(x + 20) * s, 66 * s, (x + 40) * s, 140 * s], 6 * s, fill=CHROME)
    d.rounded_rectangle([70 * s, 110 * s, 450 * s, 186 * s], 34 * s, fill=LEATH_D); d.rounded_rectangle([80 * s, 110 * s, 440 * s, 168 * s], 30 * s, fill=LEATH)
def draw_chair(img, x, g, up, part, k=1.0):
    """up = seat height above the floor (px)."""
    sy = g - up
    if part == "back": c = cached_scaled("cb", chair_back, (), k); comp(img, c, x - c.width / 2, sy - 560 * k)
    else:
        d = ImageDraw.Draw(img); shadow(img, x, g, 380 * k); d.rounded_rectangle([x - 26 * k, sy + 40 * k, x + 26 * k, g - 14], 6, fill=CHROME); d.rectangle([x - 26 * k, sy + 40 * k, x - 10 * k, g - 14], fill=CHR_D)
        d.ellipse([x - 150 * k, g - 40 * k, x + 150 * k, g + 12 * k], fill=CHR_D); d.ellipse([x - 150 * k, g - 50 * k, x + 150 * k, g + 2 * k], fill=CHROME); c = cached_scaled("cf", chair_front, (), k); comp(img, c, x - c.width / 2, sy - 110 * k)
def pole(img, t, x, y, h, w=80, spd=70):
    b = Image.new("RGB", (w, h), WHITE); d = ImageDraw.Draw(b); o = (t * spd) % 150
    for j in range(-3, h // 50 + 4):
        yy = j * 50 + o - 150; c = (RED, WHITE, BLUE)[j % 3]; d.polygon([(0, yy + 60), (w, yy), (w, yy + 34), (0, yy + 94)], fill=c)
    sh = np.array(b).astype(float); g = 1 - .32 * np.abs(np.linspace(-1, 1, w)) ** 2; b = Image.fromarray((sh * g[None, :, None]).astype(np.uint8)); img.paste(b, (int(x - w / 2), int(y))); d = ImageDraw.Draw(img)
    for yy in (y - 26, y + h - 8): d.rounded_rectangle([x - w / 2 - 14, yy, x + w / 2 + 14, yy + 34], 14, fill=CHROME, outline=CHR_D, width=4)
    d.ellipse([x - 34, y - 86, x + 34, y - 18], fill=(255, 226, 130), outline=CHR_D, width=4)
@spr((190, 260))
def spray_img(d, s, squeeze=False):
    d.rounded_rectangle([50 * s, 110 * s, 160 * s, 250 * s], 26 * s, fill=(120, 206, 250)); d.rounded_rectangle([50 * s, 160 * s, 160 * s, 250 * s], 26 * s, fill=(60, 160, 236)); d.rounded_rectangle([84 * s, 76 * s, 126 * s, 116 * s], 6 * s, fill=WHITE); d.rounded_rectangle([44 * s, 34 * s, 146 * s, 82 * s], 16 * s, fill=PINK); d.rounded_rectangle([18 * s, 44 * s, 50 * s, 66 * s], 6 * s, fill=(255, 226, 110)); line(d, s, [(66, 80), (74 if squeeze else 48, 126)], (214, 70, 130), 14); d.rounded_rectangle([66 * s, 124 * s, 80 * s, 200 * s], 7 * s, fill=(200, 238, 255))
@spr((420, 130))
def comb_img(d, s, col=(255, 120, 170)):
    d.rounded_rectangle([10 * s, 10 * s, 410 * s, 62 * s], 24 * s, fill=col); [d.rounded_rectangle([(26 + j * 24.5) * s, 40 * s, (38 + j * 24.5) * s, 122 * s], 6 * s, fill=col) for j in range(16)]; d.rounded_rectangle([30 * s, 20 * s, 390 * s, 30 * s], 5 * s, fill=lighter(col, 50))
@functools.lru_cache(maxsize=32)
def sciss_img(q):                         # q 0 closed .. 6 wide open; blades point right
    def f(d, s):
        cx, cy = 210, 150
        for sg in (-1, 1):
            a = math.radians(3 + q * 5) * sg; R = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)); poly(d, s, [R(-20, -14 * sg), R(210, -2 * sg), R(214, 6 * sg), R(-20, 16 * sg)], fill=CHROME if sg > 0 else (190, 204, 222)); b = R(-100, -34 * sg); line(d, s, [(cx, cy), b], (255, 150, 60), 24)
            ell(d, s, (b[0] - 60, b[1] - 40, b[0] + 28, b[1] + 40), outline=(255, 150, 60), width=20)
        ell(d, s, (cx - 13, cy - 13, cx + 13, cy + 13), fill=GOLD)
    return aa_layer((440, 300), f)
def sciss_q(t, ts):
    v = 5.0
    for x in ts:
        if x - .16 <= t < x + .16: v = min(v, 5 * abs(t - x) / .16)
    return int(round(v))
@spr((330, 260))
def dryer_img(d, s):
    d.rounded_rectangle([190 * s, 110 * s, 246 * s, 250 * s], 24 * s, fill=(150, 90, 220)); poly(d, s, [(20, 44), (130, 34), (130, 146), (20, 134)], fill=PINK); ell(d, s, (110, 10, 300, 176), fill=(176, 116, 244)); ell(d, s, (170, 50, 250, 134), fill=(210, 170, 255)); d.rounded_rectangle([10 * s, 38 * s, 34 * s, 142 * s], 10 * s, fill=(214, 70, 130)); ell(d, s, (208, 164, 230, 186), fill=(255, 110, 130))
@functools.lru_cache(maxsize=24)
def curl_img(col=CURL, r=44):
    def f(d, s): curl_mark(d, s, 60, 60, r, darker(col, 60)); pts = [(60 + r * (1 - j / 26) * math.cos(j * .42), 60 + r * (1 - j / 26) * math.sin(j * .42)) for j in range(24)]; line(d, s, pts, col, 17); [ell(d, s, (x - 8, y - 8, x + 8, y + 8), fill=col) for x, y in pts]
    return aa_layer((120, 120), f)
@spr((190, 190))
def tangle_img(d, s, c=0):                # a silly little hair knot with a face
    col = HAIRC[c % 3]; rg = random.Random(c); [d.arc([(20 + rg.uniform(0, 34)) * s, (20 + rg.uniform(0, 34)) * s, (140 + rg.uniform(0, 34)) * s, (140 + rg.uniform(0, 34)) * s], a, a + 250, fill=col if k % 2 else lighter(col, 30), width=int(13 * s)) for k, a in enumerate(range(0, 360, 36))]
    ell(d, s, (42, 42, 148, 148), fill=lighter(col, 18))
    for sg in (-1, 1): ell(d, s, (95 + sg * 24 - 14, 66, 95 + sg * 24 + 14, 98), fill=WHITE); ell(d, s, (95 + sg * 24 - 7, 76, 95 + sg * 24 + 9, 96), fill=INK)
    d.arc([74 * s, 92 * s, 116 * s, 128 * s], 10, 170, fill=INK, width=int(7 * s))
@spr((130, 420))
def broom_img(d, s):
    d.rounded_rectangle([57 * s, 0, 73 * s, 300 * s], 8 * s, fill=(196, 140, 84)); poly(d, s, [(40, 290), (90, 290), (124, 414), (6, 414)], fill=(255, 212, 90)); d.rounded_rectangle([36 * s, 284 * s, 94 * s, 312 * s], 8 * s, fill=RED); [line(d, s, [(48 + j * 11, 316), (24 + j * 27, 408)], (226, 170, 50), 4) for j in range(4)]
def drops(img, t, t0, x0, y0, dx, dy, n=16, dur=.7, seed=1, spread=200):
    if not t0 <= t < t0 + dur: return
    d = ImageDraw.Draw(img); rg = random.Random(seed); q = (t - t0) / dur
    for k in range(n): x = x0 + dx * rg.uniform(.35, 1.25) * q ** .6; y = y0 + (dy + rg.uniform(-spread, spread)) * q ** .7 + 90 * q * q; r = rg.uniform(9, 17) * (1 - .5 * q); drop(d, x, y, r)
def drop(d, x, y, r, col=(90, 180, 255)): d.polygon([(x - r * .9, y), (x + r * .9, y), (x, y - r * 2)], fill=col); d.ellipse([x - r, y - r, x + r, y + r], fill=col); d.ellipse([x - r * .5, y - r * .4, x, y + r * .1], fill=WHITE)
def flip_tip(flip, side=1):
    a = math.radians(20 + flip) * side; x, y = side * 40, 132; return 190 + side * 105 + x * math.cos(a) + y * math.sin(a), 210 - x * math.sin(a) + y * math.cos(a)

# ---------------------------------------------------------------- places
def _up(fn, base): im = base.convert("RGBA"); im.alpha_composite(aa_layer((W, H), fn, 2)); return im
def planks(d, s, y, a, b):
    d.rectangle([0, y * s, W * s, H * s], fill=a); d.rectangle([0, (y - 26) * s, W * s, y * s], fill=darker(b, 30))
    for k in range(-14, 15): x0, x1 = 540 + k * 62, 540 + k * 175; poly(d, s, [(x0 - 2, y), (x0 + 2, y), (x1 + 6, H), (x1 - 6, H)], fill=b)          # floorboards run away from us
    ell(d, s, (90, y + 330, 990, y + 610), fill=lighter(a, 26)); ell(d, s, (130, y + 345, 950, y + 595), fill=lighter(a, 12)); ell(d, s, (190, y + 368, 890, y + 572), fill=lighter(a, 34))
def portrait(d, s, x, y, c, kind):
    d.rounded_rectangle([(x - 78) * s, (y - 96) * s, (x + 78) * s, (y + 96) * s], 16 * s, fill=(190, 128, 72)); d.rounded_rectangle([(x - 62) * s, (y - 80) * s, (x + 62) * s, (y + 80) * s], 10 * s, fill=c); f = (255, 226, 110) if kind == 0 else (214, 196, 244) if kind == 1 else (200, 160, 120)
    if kind == 0: [ell(d, s, (x - 13 + j * 20 - 14, y - 66 + abs(j) * 10, x - 13 + j * 20 + 26, y - 14), fill=ORANGE) for j in (-1, 0, 1)]
    if kind == 1: [ell(d, s, (x + sg * 22 - 12, y - 72, x + sg * 22 + 12, y + 10), fill=f) for sg in (-1, 1)]; poly(d, s, [(x, y - 24), (x - 26, y - 42), (x - 26, y - 8)], fill=PINK); poly(d, s, [(x, y - 24), (x + 26, y - 42), (x + 26, y - 8)], fill=PINK)
    if kind == 2: [ell(d, s, (x + 52 * math.cos(j * .785) - 20, y + 16 + 46 * math.sin(j * .785) - 20, x + 52 * math.cos(j * .785) + 20, y + 16 + 46 * math.sin(j * .785) + 20), fill=HAIRC[j % 2]) for j in range(8)]
    ell(d, s, (x - 44, y - 26, x + 44, y + 58), fill=f)
    for sg in (-1, 1): ell(d, s, (x + sg * 17 - 6, y + 4, x + sg * 17 + 6, y + 18), fill=INK)
    d.arc([(x - 13) * s, (y + 16) * s, (x + 13) * s, (y + 38) * s], 10, 170, fill=INK, width=int(5 * s))
def bottle(d, s, x, g, h, c): d.rounded_rectangle([(x - 22) * s, (g - h) * s, (x + 22) * s, g * s], 10 * s, fill=c); d.rounded_rectangle([(x - 9) * s, (g - h - 22) * s, (x + 9) * s, (g - h + 4) * s], 4 * s, fill=WHITE); d.rounded_rectangle([(x - 22) * s, (g - h * .62) * s, (x + 22) * s, (g - h * .3) * s], 1, fill=lighter(c, 60))
@functools.lru_cache(None)
def bg(th):
    rg = random.Random(9)
    if th == "street":
        def f(d, s):
            cloud(d, 170 * s, 500 * s, 1.1 * s); cloud(d, 900 * s, 460 * s, .9 * s)
            d.rectangle([0, 760 * s, 150 * s, 1190 * s], fill=(255, 200, 150)); d.rectangle([930 * s, 700 * s, W * s, 1190 * s], fill=(180, 200, 250))
            d.rectangle([150 * s, 560 * s, 930 * s, 1190 * s], fill=(252, 238, 222)); d.rounded_rectangle([130 * s, 520 * s, 950 * s, 600 * s], 14 * s, fill=(60, 110, 200))
            for j in range(9): c = (RED, WHITE, (70, 130, 230))[j % 3]; x = 150 + j * 780 / 9; d.rectangle([x * s, 600 * s, (x + 87) * s, 690 * s], fill=c); ell(d, s, (x, 662, x + 87, 720), fill=c)
            d.rounded_rectangle([440 * s, 740 * s, 900 * s, 1080 * s], 24 * s, fill=(60, 110, 200)); d.rounded_rectangle([460 * s, 760 * s, 880 * s, 1060 * s], 16 * s, fill=(196, 236, 250)); poly(d, s, [(500, 1060), (600, 760), (680, 760), (580, 1060)], fill=(224, 246, 255))
            d.rounded_rectangle([190 * s, 750 * s, 390 * s, 1190 * s], 18 * s, fill=(232, 84, 84)); d.rounded_rectangle([222 * s, 790 * s, 358 * s, 1000 * s], 60 * s, fill=(196, 236, 250)); ell(d, s, (348, 1030, 372, 1054), fill=GOLD)
            d.rectangle([0, 1185 * s, W * s, 1330 * s], fill=(206, 204, 220)); d.rectangle([0, 1330 * s, W * s, 1356 * s], fill=(170, 168, 190)); d.rectangle([0, 1356 * s, W * s, H * s], fill=(112, 116, 142)); [d.rectangle([x * s, 1185 * s, (x + 5) * s, 1330 * s], fill=(182, 180, 202)) for x in range(60, W, 170)]; [d.rounded_rectangle([x * s, 1640 * s, (x + 170) * s, 1664 * s], 8 * s, fill=(255, 226, 130)) for x in range(40, W, 290)]
        im = _up(f, vgrad((120, 200, 255), (226, 246, 255))); sc = sciss_img(4).resize((290, 198), Image.LANCZOS); comp(im, sc, 540, 800); return im
    if th == "shop":
        def f(d, s):
            [d.rectangle([x * s, 0, (x + 54) * s, 940 * s], fill=(190, 240, 222)) for x in range(0, W, 108)]
            d.rectangle([0, 930 * s, W * s, 1200 * s], fill=(255, 250, 240)); d.rectangle([0, 920 * s, W * s, 944 * s], fill=(110, 200, 176)); [d.rounded_rectangle([(x + 14) * s, 966 * s, (x + 146) * s, 1156 * s], 10 * s, fill=(236, 246, 238)) for x in range(-20, W, 160)]
            d.rounded_rectangle([700 * s, 660 * s, 1060 * s, 684 * s], 8 * s, fill=(190, 128, 72)); [bottle(d, s, 740 + k * 56, 660, h, c) for k, (h, c) in enumerate(((96, PINK), (126, PIPC), (80, ORANGE), (110, LEAF), (132, LAV), (90, (255, 200, 60))))]
            portrait(d, s, 130, 600, (255, 226, 190), 1); portrait(d, s, 310, 560, (190, 226, 255), 0); planks(d, s, 1200, (232, 178, 120), (208, 150, 96))
        return _up(f, vgrad((168, 230, 210), (200, 244, 228)))
    if th == "wash":
        def f(d, s):
            for j in range(-1, 9): y = 420 + j * 100; [ell(d, s, (x + (j % 2) * 60 - 62, y - 40, x + (j % 2) * 60 + 62, y + 84), fill=((126, 190, 250), (146, 204, 255))[j % 2]) for x in range(0, W + 121, 120)]
            for k in range(22): x, y, r = rg.uniform(0, W), rg.uniform(430, 1130), rg.uniform(10, 34); ell(d, s, (x - r, y - r, x + r, y + r), outline=(224, 244, 255), width=5); ell(d, s, (x - r * .5, y - r * .5, x - r * .1, y - r * .1), fill=WHITE)
            planks(d, s, 1200, (120, 132, 214), (96, 106, 188))
        return _up(f, vgrad((120, 186, 250), (170, 220, 255)))
    if th == "cosy":
        def f(d, s):
            for k in range(24): a = k * math.pi / 12; poly(d, s, [(540, 860), (540 + 1500 * math.cos(a), 860 + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + .13), 860 + 1500 * math.sin(a + .13))], fill=(255, 206, 186))
            portrait(d, s, 120, 580, (255, 244, 200), 2); planks(d, s, 1200, (206, 120, 110), (180, 98, 92))
        return _up(f, vgrad((255, 186, 170), (255, 222, 196)))
    if th == "sunny":
        def f(d, s):
            for k in range(14): x, y = rg.uniform(20, 1060), rg.uniform(440, 1120); curl_mark(d, s, x, y, rg.uniform(34, 62), (255, 236, 150), rg.choice((-1, 1)))
            d.rectangle([0, 1080 * s, W * s, 1200 * s], fill=(255, 176, 90)); d.rectangle([0, 1070 * s, W * s, 1086 * s], fill=(236, 146, 60)); planks(d, s, 1200, (180, 126, 214), (156, 102, 192))
        return _up(f, vgrad((255, 214, 84), (255, 232, 140)))
    def f(d, s):                                         # party: soft barber stripes
        for j in range(-8, 14): c = ((255, 190, 200), (255, 244, 246), (186, 214, 255), (255, 244, 246))[j % 4]; x = j * 130; poly(d, s, [(x, 0), (x + 130, 0), (x + 130 - 700, 1300), (x - 700, 1300)], fill=c)
        planks(d, s, 1200, (120, 130, 220), (98, 106, 196))
        for j in range(22): x = j * 52; y = 462 + 46 * math.sin(math.pi * ((x % 540) / 540)); poly(d, s, [(x, y), (x + 46, y + 3), (x + 23, y + 56)], fill=(RED, YEL, BLUE, LEAF, PINK)[j % 5])
    return _up(f, vgrad((255, 244, 246), (255, 244, 246)))

# ---------------------------------------------------------------- MIRROR strip: four round mirrors, one per step
STEP = (("wild", 0, 0, True), ("wet", 0, 4, True), ("short", 3, 0, True), ("fluff", 3, 0, False))
@functools.lru_cache(None)
def mir_img(k, on):
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = (RED, BLUE, ORANGE, (160, 100, 230))[k]; d.ellipse([0, 0, 299, 299], fill=col if on else (150, 160, 190)); inner = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(inner).ellipse([0, 0, 259, 259], fill=((255, 246, 214), (214, 240, 255), (255, 230, 216), (255, 244, 190))[k] if on else (222, 230, 242))
    if on: st, cut, dr, cape = STEP[k]; z = leo_img("long" if st == "wet" else st, cut, 0, dr, "joy", True, False, cape).resize((int(LW * .4), int(LH * .4)), Image.LANCZOS); lay = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); comp(lay, z, 130 - LCX * .4, 134 - LCY * .4)
    else: z = (None, spray_img(), sciss_img(4), dryer_img())[k] or curl_img(); s_ = 175 / max(z.size); z = z.resize((int(z.width * s_), int(z.height * s_)), Image.LANCZOS); g = Image.new("RGBA", z.size, (140, 152, 186, 255)); g.putalpha(z.getchannel("A")); lay = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); comp(lay, g, 130 - z.width / 2, 130 - z.height / 2)
    m = Image.new("L", (260, 260), 0); ImageDraw.Draw(m).ellipse([2, 2, 257, 257], fill=255); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m)); inner.alpha_composite(lay); im.alpha_composite(inner, (20, 20)); return im
def draw_strip(img, t, all_=False):
    lay = Image.new("RGBA", (780, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.rounded_rectangle([0, 0, 779, 149], 60, fill=(255, 255, 255, 205)); comp(img, lay, 150, 256); d = ImageDraw.Draw(img); now = max([k for k in range(4) if t >= verse_t(THEMES[k]) + .1] or [-1])
    for k in range(4):
        x = 540 + (k - 1.5) * 188; on = all_ or k <= now
        if k < 3: d.line([(x + 66, 331), (x + 122, 331)], fill=GOLD if all_ or k < now else (190, 196, 214), width=10)
        z = 1 + (.22 * pulse(t, [verse_t(THEMES[k]) + .1], .5) if on else 0) + (.05 * math.sin(t * 6) if k == now and not all_ else 0); spr_ = cached_scaled("mir", mir_img, (k, on), round(.45 * z, 2)); comp(img, spr_, x - spr_.width / 2, 331 - spr_.height / 2)
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(128 * (.6 + .4 * max(0, q))), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {("hop", 0): ("MEET LEO!", "What a big, wild mane!", ORANGE), ("hop", 1): ("1. HOP UP!", "Sit in the special chair", YEL), ("hop", 2): ("CAPE ON!", "It keeps the hair off you", AQUA), ("hop", 3): ("PUMP! PUMP!", "Up, up, up goes the seat", YEL),
       ("spritz", 0): ("2. SPRITZ!", "Water makes hair soft", (140, 210, 255)), ("spritz", 1): ("TICKLY!", "Drip, drop, giggle!", PINK), ("spritz", 2): ("COMB, COMB!", "Gently, from top to tip", PINK), ("spritz", 3): ("BYE, TANGLES!", "Wave them goodbye!", YEL),
       ("snip", 0): ("FEELING NERVOUS?", "That's okay. Tell a grown-up", LAV), ("snip", 1): ("HOLD ON TO PIP!", "Take a slow, deep breath", PINK), ("snip", 2): ("3. SNIP SNIP!", "Only grown-ups use scissors", ORANGE), ("snip", 3): ("CURLS FALL!", "It doesn't hurt at all", YEL),
       ("dry", 0): ("4. WHOOSH!", "Warm air dries the hair", (205, 165, 255)), ("dry", 1): ("FLUFFY! PUFFY!", "Poof! So soft!", ORANGE), ("dry", 2): ("LOOK!", "Who is in the mirror?", AQUA), ("dry", 3): ("SO SMART!", "Every curl in its place", YEL)}
def label(img, t, th, r): a, b, c = LAB[(th, r)]; headline(img, a, b, c, ease_back(min(1, (t - lt(th, r)) / .35 + .15))); draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"haircut": YEL, "day": YEL, "snip": ORANGE, "pip": PIPC, "leo's": ORANGE, "mane": ORANGE, "big": YEL, "wild": ORANGE, "hop": YEL, "chair": (255, 120, 120), "smile": PINK, "cape": AQUA, "neat": AQUA, "pump": YEL, "up": YEL, "seat": (255, 120, 120), "spray": PIPC, "water": PIPC, "spritz": AQUA, "cooling": PIPC, "drops": PIPC, "tickly": PINK, "comb": PINK, "gently": PINK, "slow": LAV, "tangles": ORANGE, "nervous": LAV, "okay": LEAF, "here": PIPC, "you": PINK, "today": LEAF, "curls": YEL, "curl": YEL, "fall": AQUA, "down": AQUA, "soft": PINK, "golden": YEL,
        "whoosh": LAV, "dryer": LAV, "warm": ORANGE, "air": AQUA, "fluffy": ORANGE, "puffy": PINK, "happy": YEL, "hair": ORANGE, "look": YEL, "mirror": AQUA, "face": PINK, "place": LEAF, "thank": PINK, "grandpa": (170, 200, 255), "high": YEL, "five": YEL, "fun": LEAF}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- scenes
G = 1262
def sprite_at(img, sp, x, y, k=1.0, ang=0, mirror=False):
    if mirror: sp = ImageOps.mirror(sp)
    if k != 1.0: sp = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS)
    put(img, sp, x, y, ang)
def pip_hold(img, t, x, g, scale, flip, side, sp, k=1.0, ang=0, off=(0, 0), mirror=False, **kw):
    """Pip with a prop at one flipper tip."""
    ret, tilt = draw_pip(img, t, x, g, scale, flip_override=flip, **kw); fx, fy = flip_tip(flip, side); px, py = pip_pt(x, g, scale, ret, tilt, fx, fy); sprite_at(img, sp, px + off[0], py + off[1], k, ang, mirror); return px, py
def grandpa(img, t, x, g, k=.95, arms=0, lift=0, joy=False, sp=None, sk=.6, ang=0, off=(0, 0), mirror=False):
    draw_grandpa(img, t, x, g, k, joy=joy, smile=True, arms=arms, lift=lift, bob_amp=6)
    if sp is not None: a = math.radians(-(15 + arms)); fx, fy = 85 - 34 * math.cos(-a) - 130 * math.sin(-a), 215 + 34 * math.sin(-a) * -1 + 130 * math.cos(-a); sprite_at(img, sp, x + (fx - 190) * k + off[0], g + 8 - 440 * k + fy * k - lift + off[1], sk, ang, mirror)
def seated(img, t, x, up, k=.62, ck=.92, g=G, **kw):
    """Leo in the barber chair, seat `up` px above the floor. Returns his head centre."""
    draw_chair(img, x, g, up, "back", ck); hx = draw_leo(img, t, x, g - up + 46, k, **kw); draw_chair(img, x, g, up, "front", ck); return hx
def curls_fall(img, t, t0, box, n=14, seed=3, floor=1230, dur=1.5, k=.8):
    rg = random.Random(seed)
    for j in range(n):
        s0 = t0 + rg.uniform(0, .8); x0, y0 = rg.uniform(box[0], box[2]), rg.uniform(box[1], box[3]); vx = rg.uniform(-120, 120); fl = floor + rg.uniform(-26, 22); z = k * rg.uniform(.7, 1.1); a0 = rg.uniform(0, 360)
        if t < s0: continue
        q = min(1, (t - s0) / dur); sprite_at(img, curl_img(), x0 + vx * q + 34 * math.sin(q * 9 + j) * (1 - q), y0 + (fl - y0) * (q ** 1.5), z, a0 + 260 * q)
def air(img, t, x0, y0, x1, y1, n=5, col=(255, 255, 255)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(n):
        o = (t * 1.6 + k / n) % 1; pts = []
        for j in range(16): u = o * .7 + j * .02; pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + (k - n / 2) * 46 * (.4 + u) + 16 * math.sin(u * 16 + k)))
        d.line(pts, fill=col + (int(220 * math.sin(math.pi * o)),), width=11, joint="curve")
    img.alpha_composite(lay)
def scene_intro(t):
    img = bg("party").copy(); done = TITLE_T[-1]; pole(img, t, 92, 640, 470, 74); pole(img, t, 988, 640, 470, 74)
    q = (t - POP0) / .5; sq = 1 + .16 * math.sin(q * 16) * math.exp(-q * 4) if q > 0 else 1 + .03 * math.sin(t * 26); k = .86
    cover = t < POP0; draw_leo(img, t, 540, G, k, "wild", cover=cover, mouth=False if cover else (True if t < 1.3 else None), arms="up" if not cover and (t < 1.4 or t > done) else "down", ang=5 * math.sin(t * 24) if cover else 0, sxy=(round(2 - sq, 2), round(sq, 2)), sh=True, lift=hop_arc(t, [done, done + .5], .4, 60))
    draw_pip(img, t, 190, G, .8, flip_override=120 if t < 1.3 or t > done else None, joy=t > done, lift=hop_arc(t, [POP0, done + .1], .4, 80), mouth=True if .1 < t < .9 else None); draw_chick(img, t, 905, G, 1.05, wing=t < 1.3 or t > done, hop=hop_arc(t, [POP0 + .05, done], .4, 70)); d = ImageDraw.Draw(img)
    if t < 1.0: big_word(d, (540, 180), "WHO'S IN THERE?" if cover else "IT'S LEO!", 200, YEL if cover else ORANGE); outlined(d, (540, 350), "Sooo much hair!" if cover else "BOING!", font(100, True), WHITE, stroke=DEEP, sw=11, anchor="mm"); burst2(img, t, POP0, "POP!", 830, 640, YEL, .55, 130, DEEP)
    else:
        z = .5 + .5 * ease_back(min(1, (t - 1.0) / .4)); big_word(d, (540, 130), "HAIRCUT DAY!", int(180 * z), YEL); big_word(d, (540, 300), "Snip, snip with Pip!", int(110 * z), PIPC)
        sprite_at(img, sciss_img(sciss_q(t, TITLE_T[2:4])), 905, 545, .72, 200, False); draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); confetti(img, t, done, 1.6, 26, 4, 480)
    return img
UP0, UP1 = 88, 210
def chair_up(t):
    p = pumps(); v = 0
    for x in p: v += _sm((t - x) / .3) / 3
    return UP0 + (UP1 - UP0) * v
def scene_hop(t):
    th = "hop"; r = role_at(t, th)
    if r == 0:
        img = bg("street").copy(); pole(img, t, 60, 800, 330, 66); wd = wi(th, 0, 5); w = .45 + .35 * math.sin(t * 5); q = _sm((t - verse_t(th)) / .6); big = pulse(t, [wi(th, 0, 3), wd], .5)
        draw_leo(img, t, 620 + 300 * (1 - q), 1290, .9, "wild", wind=-w, arms="up" if t > wd else "down", mouth=True if t > wd else None, expr="joy" if t > wd else None, sh=True, sxy=(round(1 + .07 * big, 2), round(1 + .07 * big, 2)), lift=hop_arc(t, [wd], .4, 60)); draw_pip(img, t, 200, 1290, .84, flip_override=wave_flip(t)); air(img, t, 1080, 760, -60, 700, 4); burst2(img, t, wi(th, 0, 3), "BIG!", 300, 560, YEL, .6, 130, DEEP); burst2(img, t, wd, "WILD!", 330, 600, ORANGE, .9, 150, DEEP)
    else:
        img = bg("shop").copy(); pole(img, t, 990, 800, 260, 60) if r != 3 else None
        if r == 1:
            j0, j1 = wi(th, 1, 0), wi(th, 1, 4); q = min(1, max(0, (t - j0) / (j1 - j0))); sm = wi(th, 1, 6); draw_grandpa(img, t, 880, 1230, .84, smile=True, joy=t > sm)
            if q < 1: draw_chair(img, 540, G, UP0, "back", .92); x = 170 + 370 * q; draw_chair(img, 540, G, UP0, "front", .92); draw_leo(img, t, x, G - (UP0 - 46) * q, .62, "wild", lift=250 * math.sin(math.pi * q), arms="up", mouth=True, ang=-10 * math.sin(2 * math.pi * q), sh=q < .1); draw_pip(img, t, 190, G, .84, flip_override=60) if q > .4 else None
            else: b = 1 + .1 * math.sin((t - j1) * 18) * math.exp(-(t - j1) * 5); seated(img, t, 540, UP0, style="wild", expr="joy" if t > sm else None, mouth=True if t > sm else None, sxy=(round(2 - b, 2), round(b, 2))); draw_pip(img, t, 190, G, .84, flip_override=wave_flip(t) if t > sm else 60, joy=t > sm); twinkles(img, t, sm, (360, 640, 720, 1000), 8, 1.2, 4)
        elif r == 2:
            c0, c1 = wi(th, 2, 0), wi(th, 2, 3); q = _sm((t - c0) / (c1 - c0)); nt = wi(th, 2, 6); seated(img, t, 540, UP0, style="wild", cape=q >= 1, expr="joy" if t > nt else None, mouth=True if t > nt else None)
            if q < 1:                                   # the cape floats over from Pip
                wob = math.sin(t * 13); cw, ch = 400, 210; x, y = 250 + 290 * q, 760 + 210 * q - 200 * math.sin(math.pi * q); d = ImageDraw.Draw(img); top = [(x - cw / 2 + cw * j / 12, y + 16 * math.sin(j * .9 + t * 12)) for j in range(13)]; bot = [(x + cw / 2 + 26 - (cw + 52) * j / 12, y + ch + 22 * math.sin(j * .9 + t * 12 + 1)) for j in range(13)]; d.polygon(top + bot, fill=CAPE); [d.polygon(star_pts(x - 150 + 75 * j, y + 70 + 60 * (j % 2) + 8 * wob, 20, .5, j), fill=(255, 236, 140)) for j in range(5)]
            draw_pip(img, t, 190, G, .84, flip_override=120 if q < 1 else 60, joy=t > nt); draw_grandpa(img, t, 890, 1230, .84, smile=True); burst2(img, t, c1, "SWOOSH!", 540, 560, AQUA, .7, 130, DEEP); twinkles(img, t, nt, (380, 860, 700, 1150), 10, 1.2, 5)
        else:
            p = pumps(); st = wi(th, 3, 6); on = pulse(t, p, .3); hd = seated(img, t, 560, chair_up(t), style="wild", cape=True, expr="joy" if t > st else None, mouth=True if t > p[0] else None); d = ImageDraw.Draw(img); py = G - 70 + 44 * on; d.line([(470, G - 34), (345, py)], fill=CHR_D, width=20); d.rounded_rectangle([265, py - 14, 365, py + 14], 12, fill=RED); draw_pip(img, t, 300, py - 20, .74, flip_override=100 if on < .3 else 40, lift=70 * (1 - on) if p[0] - .3 < t < p[2] + .3 else 0, bob_amp=0, no_shadow=True, joy=t > st); draw_grandpa(img, t, 910, 1230, .84, smile=True)
            for k in range(3): burst2(img, t, p[k], ("PUMP!", "PUMP!", "PUMP!")[k], (240, 260, 240)[k], (720, 600, 480)[k], (YEL, ORANGE, PINK)[k], .42, 110, DEEP)
            u = wi(th, 3, 3); a = _sm((t - u) / .4); d = ImageDraw.Draw(img)
            if a > 0: y = 710 - 110 * ((t * 1.3) % 1); [d.polygon([(985, y + o), (1035, y + 56 + o), (935, y + 56 + o)], fill=YEL, outline=DEEP) for o in (0, 80)]
    label(img, t, th, r); return img
def head_close(img, t, cy_, k, **kw):
    """big close-up: Leo's head centred at y=cy_, the cape runs down behind the lyrics."""
    g = cy_ + (LH - LCY) * k - 24 * k; d = ImageDraw.Draw(img); d.rounded_rectangle([540 - 330 * k, cy_ - 120 * k, 540 + 330 * k, H + 80], int(90 * k), fill=LEATH_D); d.rounded_rectangle([540 - 306 * k, cy_ - 96 * k, 540 + 306 * k, H + 80], int(80 * k), fill=LEATH); d.polygon([(540 - 200 * k, cy_ + 380 * k), (540 + 200 * k, cy_ + 380 * k), (540 + 420 * k, H), (540 - 420 * k, H)], fill=CAPE)
    pos = draw_leo(img, t, 540, g, k, cape=True, bob=5, sway=1.2, **kw)
    top = cy_ + 392 * k; d = ImageDraw.Draw(img); d.polygon([(540 - 205 * k, top), (540 + 205 * k, top), (540 + 420 * k, H), (540 - 420 * k, H)], fill=CAPE); [d.polygon(star_pts(x, y, 22, .5, j), fill=(255, 236, 140)) for j, (x, y) in enumerate(((380, 1290), (520, 1330), (690, 1300), (300, 1560), (470, 1600), (640, 1550), (800, 1610), (250, 1740), (420, 1780), (600, 1730), (770, 1800), (900, 1760)))]; return pos
def scene_spritz(t):
    th = "spritz"; r = role_at(t, th); img = bg("wash").copy()
    if r == 0:
        sp = spritzes(); s0 = wi(th, 0, 0); al = [s0] + sp; wet = sum(t >= x for x in sp) / 3; hx, hy = seated(img, t, 420, UP1 - 40, style="wild" if wet < .3 else "long", droop=wet, cape=True, mouth=None, expr="tickle" if any(0 < t - x < .35 for x in al) else None); sq = any(0 < t - x < .2 for x in al); px, py = pip_hold(img, t, 855, G, .95, 78, -1, spray_img(sq), .85, 0, (-14, -40), lift=hop_arc(t, sp, .3, 30), bob_amp=6, sway=1)
        for k, x in enumerate(al): drops(img, t, x, px - 80, py - 100, -330, -70, 20, .75, k + 1, 190)
        for k, x in enumerate(sp): burst2(img, t, x, "SPRITZ!", (720, 760, 690)[k], (640, 560, 480)[k], (AQUA, PIPC, PINK)[k], .6, 100, DEEP)
    elif r == 1:
        tk = wi(th, 1, 3); gig = t > tk; head_close(img, t, 850, 1.12, style="long", droop=1, expr="tickle" if gig else None, mouth=True if gig else None, ang=4 * math.sin(t * 22) if gig else 0); d = ImageDraw.Draw(img); rg = random.Random(5)
        for k in range(26): x = rg.uniform(60, 1020); v = rg.uniform(.6, 1.0); y = 430 + ((t * v + rg.random()) % 1) * 800; drop(d, x, y, rg.uniform(10, 18))
        draw_chick(img, t, 130, G - 4, .95, wing=True, hop=hop_arc(t, [tk, tk + .5], .4, 60)); [burst2(img, t, tk + .28 * k, "hee hee!", (230, 850, 540)[k], (610, 640, 480)[k], (PINK, YEL, AQUA)[k], .8, 88, DEEP) for k in range(3)]
    elif r == 2:
        hx, hy = head_close(img, t, 850, 1.12, style="long", droop=1 if t < wi(th, 2, 3) else .75, expr="joy" if t > wi(th, 2, 5) else None); a, b = wi(th, 2, 0), wi(th, 2, 3); p = 0 if t < b else 1; q = _sm((t - (a, b)[p]) / (1.05, 1.3)[p]); sg = (-1, 1)[p]; x = 540 + sg * (150 + 150 * q); y = 590 + 380 * q
        d = ImageDraw.Draw(img); d.line([(540 + sg * 500, 1300), (x + sg * 200, y - 6)], fill=NAVY, width=96); sprite_at(img, comb_img(), x + sg * 30, y, .95, sg * -14, sg < 0); d = ImageDraw.Draw(img); d.ellipse([x + sg * 200 - 56, y - 60, x + sg * 200 + 56, y + 50], fill=NAVY)
        for k in range(4): z = (t * 1.6 + k * .25) % 1; sparkle4(d, x - 160 + 100 * k, y - 60 - 80 * z, 20 * math.sin(math.pi * z))
    else:
        head_close(img, t, 860, 1.0, style="long", droop=.5, expr="joy" if t > wi(th, 3, 4) else None, mouth=True if t > wi(th, 3, 4) else None); draw_pip(img, t, 160, G, .8, flip_override=wave_flip(t), joy=True); d = ImageDraw.Draw(img)
        for k, x0 in enumerate(tangle_ts()):
            if t < x0: continue
            q = (t - x0) / 1.5; hop = abs(math.sin(q * math.pi * 2.5)); x = 640 + 420 * q; y = (520 + 90 * (k % 3)) + 560 * q * q - 150 * hop * (1 - q * .4)
            if q < 1.2: sprite_at(img, tangle_img(k), x, min(y, 1210), .95 * min(1, .3 + q * 5), -200 * q); 
            burst2(img, t, x0 + .3, "bye!", (230, 330)[k % 2], (640, 520)[k % 2], (YEL, AQUA, PINK)[k % 3], .5, 84, DEEP)
    label(img, t, th, r); return img
def scene_snip(t):
    th = "snip"; r = role_at(t, th); img = bg("cosy").copy()
    if r == 0:
        ok = wi(th, 0, 2); hx, hy = seated(img, t, 540, UP1 - 40, style="long", droop=.25, cape=True, expr="worry" if t < ok + .6 else None, ang=1.6 * math.sin(t * 30) if t < ok else 0); draw_pip(img, t, 190, G, .84, flip_override=60, expr="worry" if t < ok else None); grandpa(img, t, 890, 1240, .84, sp=None); d = ImageDraw.Draw(img); z = ease_back(min(1, (t - lt(th, 0)) / .4))
        cx, cy = 830, 560; [d.ellipse([a - rr, b - rr, a + rr, b + rr], fill=WHITE) for a, b, rr in ((690, 700, 14), (725, 668, 22))]; d.ellipse([cx - 160 * z, cy - 100 * z, cx + 160 * z, cy + 100 * z], fill=WHITE)
        if t < ok: outlined(d, (cx, cy), "?", font(150, True), LAV, stroke=DEEP, sw=10, anchor="mm")
        else: heart(d, cx, cy + 4, 62 * (1 + .1 * math.sin(t * 8)), PINK)
        for k in range(2):
            if t < ok: w = 24 * math.sin(t * 9 + k); d.line([(hx + (-1, 1)[k] * 230 + 9 * math.sin(j * 1.6 + t * 16), hy - 90 + j * 22) for j in range(8)], fill=WHITE, width=9, joint="curve")
        burst2(img, t, ok, "IT'S OKAY!", 330, 560, LEAF, 1.1, 110, DEEP)
    elif r == 1:
        b = _sm((t - lt(th, 1)) / .5); gl = 170 * b; glows(img, [(480, 960, 560, (255, 236, 190), gl)]); hx, hy = seated(img, t, 640, UP1 - 40, k=.74, ck=1.04, style="long", droop=.25, cape=True, expr="joy" if t > wi(th, 1, 5) else None, sway=1); ret, tl = draw_pip(img, t, 260, G, 1.08, flip_override=70, joy=t > wi(th, 1, 5), bob_amp=5, sway=2); fx, fy = pip_pt(260, G, 1.08, ret, tl, *flip_tip(70, 1)); d = ImageDraw.Draw(img); px, py = fx - 6, fy - 4
        d.line([(px + 92, py + 24), (px + 8, py)], fill=FUR, width=62); d.ellipse([px - 42, py - 42, px + 42, py + 42], fill=FUR); [d.ellipse([px - 34 + 20 * j, py + 10 - 8, px - 20 + 20 * j, py + 26 - 8], fill=FUR_D) for j in range(3)]; hearts_up(img, t, wi(th, 1, 2), px, py - 40, 1.6, 8, 3); hearts_up(img, t, wi(th, 1, 4), px, py - 60, 1.6, 7, 9, RED)
    elif r == 2:
        sn = snips(); extra = [sn[-1] + .3, sn[-1] + .6, sn[-1] + .9, sn[-1] + 1.2]; c = sum(t >= x for x in sn); hx, hy = head_close(img, t, 850, 1.05, style="long" if c < 3 else "short", cut=c, droop=.25 if c < 3 else 0, expr="joy" if t > wi(th, 2, 4) else None); g = min(c, 2) if t < sn[2] + .2 else 2
        X = ((270, 1010), (290, 640), (800, 640)); tx, ty = X[0] if c == 0 else X[min(c, 2)]
        if c >= 3: tx, ty = 850, 900 + 60 * math.sin(t * 4)
        if c >= 1 and c < 3: a = X[c - 1]; q = _sm((t - sn[c - 1] - .08) / .22); tx, ty = a[0] + (X[c][0] - a[0]) * q, a[1] + (X[c][1] - a[1]) * q
        right = tx > 540; d = ImageDraw.Draw(img); d.line([(1080 if right else 0, 1330), (tx + (120 if right else -120), ty + 20)], fill=GPA, width=100); sprite_at(img, sciss_img(sciss_q(t, sn + extra)), tx, ty, .92, (18 if right else -18) * (1 if ty > 800 else -1), right); d = ImageDraw.Draw(img); hx_ = tx + (130 if right else -130); d.ellipse([hx_ - 58, ty - 30, hx_ + 58, ty + 74], fill=GPA)
        for k, x in enumerate(sn): burst2(img, t, x, "SNIP!", (250, 330, 760)[k], (780, 500, 480)[k], (YEL, PINK, AQUA)[k], .6, 130, DEEP); curls_fall(img, t, x, ((150, 950, 330, 1050), (170, 560, 360, 800), (720, 560, 930, 900))[k], 5, k + 5, 1240, 1.1, .95)
    else:
        img = bg("cosy").copy(); hx, hy = seated(img, t, 540, UP1 - 40, style="short", cut=3, cape=True, expr="joy", mouth=None); grandpa(img, t, 880, 1240, .84, joy=True, arms=70, sp=sciss_img(sciss_q(t, [t0 for t0 in (wi(th, 3, 0), wi(th, 3, 2), wi(th, 3, 3))])), sk=.5, ang=0, off=(-30, -20), mirror=True)
        curls_fall(img, t, lt(th, 3) - .7, (60, 420, 1020, 560), 26, 12, 1262, 1.9, .95); d = ImageDraw.Draw(img); s0 = wi(th, 3, 3); hp = hop_arc(t, [s0, s0 + .45, s0 + .9], .4, 60); draw_pip(img, t, 180, G, .82, flip_override=120, joy=True, lift=hp); draw_chick(img, t, 345, G + 14, .85, wing=True, hop=hp); sprite_at(img, curl_img(), 180, G - 372 - hp + 8, 1.0, 20 * math.sin(t * 6)); sprite_at(img, curl_img(), 345, G - 172 - hp, .7, -20 * math.sin(t * 6))
    label(img, t, th, r); return img
def scene_dry(t):
    th = "dry"; r = role_at(t, th); img = bg("sunny").copy()
    if r in (0, 1):
        w0, pf = wi(th, 0, 0), wi(th, 1, 1); on = t >= w0 and t < wi(th, 1, 0) + .1; w = (.75 + .25 * math.sin(t * 17)) * _sm((t - w0) / .2) if on else 0; big = t >= pf; q = t - pf; b = 1 + .16 * math.sin(q * 15) * math.exp(-q * 4) if big else 1; puff = big and t < pf + .75
        hx, hy = seated(img, t, 440, UP1 - 40, k=.68, ck=.98, style="wild" if puff else "fluff" if big else "short", cut=3, wind=-round(w, 2), cape=True, expr="joy" if on or t > wi(th, 1, 2) else None, mouth=True if on or puff else None, sxy=(round(b, 2), round(b, 2)))
        if r == 0 or t < wi(th, 1, 1): air(img, t, 640, 830, 0, 600, 6) if on else None
        pip_hold(img, t, 880, G, .92, 100, -1, dryer_img(), .86, -16, (-40, -36), bob_amp=5, sway=1, lift=8 * math.sin(t * 40) if on else 0); draw_chick(img, t, 105, G + 6, .85, wing=on, hop=20 * abs(math.sin(t * 12)) if on else 0)
        burst2(img, t, w0, "WHOOSH!", 540, 520, (205, 165, 255), 1.1, 160, DEEP); burst2(img, t, pf, "POOF!", 790, 580, ORANGE, .9, 160, DEEP); puffs(img, t, [(pf, hx + dx, hy + dy) for dx, dy in ((-230, 0), (230, 0), (0, -220), (-160, -160), (160, -160))], 1.0, .8, (0, -60)); twinkles(img, t, wi(th, 1, 2), (180, 560, 720, 1000), 12, 1.5, 6)
    elif r == 2:
        q = ease_back(min(1, (t - lt(th, 2)) / .45)); fc = wi(th, 2, 5); cx, cy, rx, ry = 590, 850, 330 * q, 400 * q; d = ImageDraw.Draw(img); d.ellipse([cx - rx - 34, cy - ry - 34, cx + rx + 34, cy + ry + 34], fill=(226, 160, 40)); d.ellipse([cx - rx - 22, cy - ry - 22, cx + rx + 22, cy + ry + 22], fill=GOLD)
        for k in range(20): a = k * math.pi / 10; x, y = cx + (rx + 26) * math.cos(a), cy + (ry + 26) * math.sin(a); rr = 13 + (5 if (k + int(t * 5)) % 3 == 0 else 0); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 250, 210))
        lay = Image.new("RGBA", (W, H), (214, 240, 255, 255)); ld = ImageDraw.Draw(lay); [ld.polygon([(o, 1300), (o + 300, 420), (o + 380, 420), (o + 80, 1300)], fill=(236, 250, 255)) for o in (180, 520)]; draw_leo(lay, t, cx, 1360, .98, "fluff", 3, expr="joy" if t > fc else None, mouth=True if t > wi(th, 2, 0) else None, arms="up" if t > fc else "down"); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255); img.paste(lay, (0, 0), m); twinkles(img, t, fc, (330, 520, 860, 1100), 14, 1.6, 8)
        draw_pip(img, t, 170, G, .88, flip_override=120 if t > fc else 60, joy=t > fc); draw_chick(img, t, 985, G + 6, .9, wing=t > fc, hop=hop_arc(t, [fc, fc + .5], .4, 60)); burst2(img, t, wi(th, 2, 0), "TA-DA!", 250, 600, PINK, .9, 130, DEEP)
    else:
        glows(img, [(540, 850, 640, (255, 255, 230), 170)]); ct = curl_ts(); hx, hy = draw_leo(img, t, 540, G, .9, "fluff", 3, expr="joy" if t > ct[6] else None, arms="up" if t > ct[6] else "down", sh=True, sway=1, bob=3, lift=hop_arc(t, [ct[-1]], .4, 60)); d = ImageDraw.Draw(img)
        for k, c in enumerate(ct):                       # a sparkle travels from curl to curl
            a = math.radians(150 + k * 30); x, y = hx + 178 * math.cos(a), hy + 178 * math.sin(a)
            if t >= c: p = min(1, (t - c) / .3); rr = 44 * ease_back(p); sparkle4(d, x, y, rr if t - c < .5 else 26 + 6 * math.sin(t * 7 + k), WHITE); ring_hl(img, t, c, c + .4, x, y, 62); d = ImageDraw.Draw(img)
        draw_pip(img, t, 175, G, .82, flip_override=wave_flip(t), joy=True); draw_bunny(img, t, 915, G, .92, arms="up", hop=hop_arc(t, ct[::3], .4, 50)); confetti(img, t, ct[-1] - .1, 1.4, 26, 6, 440)
    label(img, t, th, r); return img
def scene_outro(t):
    img = bg("party").copy(); end_t = 21 * BAR; end = t >= end_t; hf = wi("outro", 0, 4); sn = outro_snips(); pole(img, t, 60, 760, 370, 60); pole(img, t, 1020, 760, 370, 60)
    if t < lt("outro", 1):
        th = wi("outro", 0, 0); q = _sm((t - hf + .35) / .35); clap = 0 <= t - hf < .9; grandpa(img, t, 540, 1120, .86, joy=t > th + .4, lift=hop_arc(t, [th + .4], .4, 40)); draw_leo(img, t, 790 - 10 * q, G, .72, "fluff", 3, expr="joy" if t > hf else None, arms="up" if q > .5 else "down", sh=True, lift=hop_arc(t, [hf - .15], .4, 60), sway=1); draw_pip(img, t, 290 + 10 * q, G, 1.02, flip_override=60 + 60 * q, joy=t > hf, lift=hop_arc(t, [hf - .15], .4, 60), sway=1); hearts_up(img, t, th, 540, 780, 1.5, 7, 2); d = ImageDraw.Draw(img)
        if clap: z = (t - hf) / .9; [d.line([(545 + (90 + 150 * z) * math.cos(a), 800 + (90 + 150 * z) * math.sin(a)), (545 + (130 + 190 * z) * math.cos(a), 800 + (130 + 190 * z) * math.sin(a))], fill=YEL, width=14) for a in [k * math.pi / 6 for k in range(12)]]
        burst2(img, t, hf, "CLAP!", 540, 600, YEL, 1.1, 150, DEEP); headline(img, "THANK YOU!" if t < hf else "HIGH FIVE!", "Say thank you, Grandpa!" if t < hf else "You did it, Leo!", PINK if t < hf else YEL, 1); draw_strip(img, t, True); return img
    y = hop_arc(t, [wi("outro", 1, 0), wi("outro", 1, 3)] + sn + [sn[1] + .6, sn[1] + 1.1], .36, 60); up = t > wi("outro", 1, 3)
    grandpa(img, t, 552, 1130, .82, joy=up, lift=y * .5); draw_leo(img, t, 826, G + 10, .7, "fluff", 3, expr="joy" if up and not end else None, mouth=True if up else None, arms="up" if up else "down", sh=True, lift=y, sway=2); draw_pip(img, t, 262, G + 10, 1.0, flip_override=wave_flip(t) if up else None, joy=up and not end, lift=y); draw_chick(img, t, 555, G + 24, 1.0, wing=up, hop=y); d = ImageDraw.Draw(img)
    if not end:
        headline(img, "HAIRCUT FUN!" if t < sn[0] - .05 else "SNIP, SNIP!", "Who has a haircut soon?" if t < sn[0] - .05 else "Snip with your fingers!", YEL if t < sn[0] - .05 else ORANGE, 1); draw_strip(img, t, True)
        if t > sn[0] - .4: sprite_at(img, sciss_img(sciss_q(t, sn + [sn[1] + .6, sn[1] + .9])), 552, 590, .85 * ease_back(min(1, (t - sn[0] + .4) / .3)), 0)
        confetti(img, t, sn[1], 2.0, 30, 8, 430)
    else:
        z = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "See you soon!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1400), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1495), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 28, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "hop": scene_hop, "spritz": scene_spritz, "snip": scene_snip, "dry": scene_dry, "outro": scene_outro}

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    draw_lyrics(img, t)
    if t < 0.3 or t > DUR - 0.4:
        a = t / 0.3 if t < 0.3 else max(0, (DUR - t) / 0.4)
        if t < 0.3: a = max(a, 0.85)      # hook visible from the very first frame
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

