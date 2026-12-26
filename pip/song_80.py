"""Sing with Pip #80 — "Big Box Boat! Pretend with Pip!" — original STORY-SONG for Boxing Day: what can a cardboard box be?
V1 BOAT (box by the door, empty?, wooden-spoon oar, living room turns into the sea); V2 CASTLE (stand it tall, paint bricks,
lift-the-flap peekaboo, King Pip + Queen Chick); V3 CAR (paper-plate wheels counted 1-4, ready steady go, fast then slow);
V4 ROBOT (two boxes, buttons blink, stomp, beep boop); outro = four friends in one box + ideas fly out.
NEW "BOX TURNS INTO" strip: 4 plain boxes that become boat / castle / car / robot. Room -> pretend world by circle wipe.
Original rhyme + tune (A major, 75 BPM "cardboard band": box thumps + ukulele; concertina / lute + recorder / twang guitar / square synth).
Pip's sprite is identical to video #1.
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
THEMES = ["boat", "castle", "car", "robot"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (A-D | E-A | F#m-D | Bm-E)
MEL = [["E5", "E5", "Db5", "E5", "Gb5", "A5", "Gb5"], ["E5", "B4", "E5", "Ab5", "A5", "E5", "Db5"],
       ["Gb5", "A5", "Db6", "A5", "Gb5", "D5", "Gb5"], ["D5", "Gb5", "B5", "Gb5", "Ab5", "B5", "E5"]]
MO = [["D5", "Gb5", "A5", "Gb5", "E5", "A5", "Db6"], ["B5", "A5", "Gb5", "D5", "E5", "Ab5", "A5"]]
VERSES = [
    ("boat", ["Big brown box is by the door,", "Emp-ty now, but look once more!", "Hop in-side and grab an oar,", "Now a boat sails round the floor!"]),
    ("castle", ["Tip the box and stand it tall,", "Paint some bricks up-on the wall!", "Lift the flap and peep right through,", "King Pip's cas-tle, Queen Chick too!"]),
    ("car", ["Pa-per plates go round and round,", "Four big wheels to hug the ground!", "Read-y, stead-y, off we go,", "Beep beep, Bun-ny! Fast, then slow!"]),
    ("robot", ["Box on top and box be-low,", "But-tons blink and lights all glow!", "Ro-bot Pip can stomp and say,", "\"Beep boop, will you come and play?\""]),
]
OUTRO = ["One old box and friends like you,", "Think of all that we can do!"]
TITLE_WORDS = ["Big", "Box", "Boat!", "Pretend", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("boat", 2, 6), ("castle", 6, 10), ("car", 10, 14), ("robot", 14, 18), ("outro", 18, 22)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * E for k in range(6)]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def lt(th, role): return line_of(th, role)["wt"][0] - .1       # cut time of a line
def wend(th, role): return line_of(th, role)["we"][-1]
def _sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
MORPH = [("boat", 3), ("castle", 3), ("car", 2), ("robot", 2)]           # the line where the box becomes the real pretend thing
def morph_t(k): return lt(*MORPH[k])
def stomps(): return [wi("robot", 2, k) for k in (0, 1, 3, 5)]
def bricks_t(): return [wi("castle", 1, k) for k in (0, 1, 2, 3, 4, 5)]
def wheels_t(): return [wi("car", 1, k) for k in (0, 1, 2, 4)]

def sfx_events():
    ev = [(.02, ("splash", 0)), (.45, ("boing", 0)), (.95, ("tada", 0)), (TITLE_T[2], ("splash", 1)), (TITLE_T[-1], ("tada", 1))]
    for k in range(4): ev += [(morph_t(k), ("magic", k)), (morph_t(k) + .1, ("whoosh", k))]
    for th in THEMES + ["outro"]:
        for r in range(4 if th != "outro" else 2): ev.append((lt(th, r), ("whoosh", r)))
    ev += [(wi("boat", 0, k), ("thump", k)) for k in (0, 1, 2)] + [(wi("boat", 0, 6), ("knock", 0)), (wi("boat", 1, 0), ("flap", 0)), (wi("boat", 1, 1), ("boing", 1)), (wi("boat", 1, 3), ("ding", 5)), (wi("boat", 1, 5), ("ding", 8))]
    ev += [(wi("boat", 2, 0), ("up", 0)), (wi("boat", 2, 1) + .1, ("thump", 2)), (wi("boat", 2, 5), ("ding", 7)), (wi("boat", 3, 2), ("splash", 2)), (wi("boat", 3, 3), ("splash", 0)), (wi("boat", 3, 6), ("splash", 1))]
    ev += [(wi("castle", 0, 0), ("up", 0)), (wi("castle", 0, 4), ("thump", 0)), (wi("castle", 0, 6), ("ding", 7))] + [(s, ("brush", k)) for k, s in enumerate(bricks_t())]
    ev += [(wi("castle", 2, 0), ("flap", 0)), (wi("castle", 2, 4), ("pop", 2)), (wi("castle", 2, 6), ("boing", 1)), (wi("castle", 3, 0), ("fanfare", 0)), (wi("castle", 3, 3), ("ding", 8))]
    ev += [(wi("car", 0, k), ("spin", k)) for k in (0, 3, 5)] + [(s, ("pop", k)) for k, s in enumerate(wheels_t())] + [(s + .05, ("ding", 2 * k + 1)) for k, s in enumerate(wheels_t())]
    ev += [(wi("car", 2, 0), ("light", 0)), (wi("car", 2, 1), ("light", 0)), (wi("car", 2, 2), ("light", 1)), (wi("car", 2, 2) + .1, ("vroom", 0)), (wi("car", 3, 0) - .02, ("horn", 0)), (wi("car", 3, 1) - .02, ("horn", 0)), (wi("car", 3, 3), ("vroom", 1)), (wi("car", 3, 5), ("down", 0))]
    ev += [(wi("robot", 0, 2), ("thump", 0)), (wi("robot", 0, 5), ("thump", 1)), (wi("robot", 0, 5) + .15, ("ding", 6))] + [(wi("robot", 1, 0) + .17 * k, ("beep", k % 6)) for k in range(12)]
    ev += [(s, ("stomp", 0)) for s in stomps()] + [(wi("robot", 3, 0), ("beep", 2)), (wi("robot", 3, 0) + .12, ("beep", 2)), (wi("robot", 3, 1), ("beep", 7)), (wi("robot", 3, 6), ("tada", 1))]
    ev += [(wi("outro", 0, k), ("pop", k)) for k in (0, 1, 2, 4)] + [(wi("outro", 1, 0), ("flap", 0))] + [(wi("outro", 1, k), ("ding", 2 * k)) for k in (0, 2, 4, 6)] + [(wi("outro", 1, 6), ("magic", 1)), (21 * BAR, ("tada", 1))]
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
    def bass(m, d=.4): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 4) * env(t, d, .006)
    @functools.lru_cache(None)
    def reed(m, d):                                      # concertina
        t = T(d); y = sum(np.sin(2 * np.pi * midi_f(m) * k * t + .3 * np.sin(2 * np.pi * 5.5 * t)) / k for k in (1, 2, 3, 5, 7)); return y * .5 * env(t, d, .03, .06)
    @functools.lru_cache(None)
    def recorder(m, d): t = T(d); f = midi_f(m) * (1 + .005 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .12 * np.sin(2 * ph) + .08 * np.sin(3 * ph)) * env(t, d, .03, .05) + noise(d, 2000, 6000, 3) * .03 * env(t, d, .02, .05)
    @functools.lru_cache(None)
    def twang(m, d=.4): t = T(d); y = pluck(m, d, .75) * (1 + .5 * np.sin(2 * np.pi * 9 * t)); return np.tanh(y * 1.8) * .7
    @functools.lru_cache(None)
    def square(m, d): t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7)) * env(t, d, .003, .03)
    @functools.lru_cache(None)
    def bell(m, d=1.0): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)) * env(t, d, .002)
    @functools.lru_cache(None)
    def thump(hi=0): t = T(.2); return np.sin(2 * np.pi * np.cumsum((150 if hi else 80) + 70 * np.exp(-t * 40)) / SR) * np.exp(-t * (26 if hi else 17)) + noise(.2, 200, 1100, 4 + hi) * np.exp(-t * 45) * .5   # knuckles on a cardboard box
    @functools.lru_cache(None)
    def scratch(): t = T(.09); return noise(.09, 2500, 7000, 8) * np.sin(np.pi * t / .09)       # tape-roll shaker
    @functools.lru_cache(None)
    def clap(): t = T(.16); return noise(.16, 900, 4500, 61) * np.exp(-t * 35)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"A": (61, 64, 69), "D": (62, 66, 69), "E": (59, 64, 68), "F#m": (61, 66, 69), "Bm": (62, 66, 71)}
    ROOT = {"A": 45, "D": 38, "E": 40, "F#m": 42, "Bm": 47}
    V = [["A", "D"], ["E", "A"], ["F#m", "D"], ["Bm", "E"]]
    bars = [["A", "F#m"], ["D", "E"]] + V * 4 + [["D", "A"], ["Bm", "D"], ["E", "E"], ["A"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((57, 61, 64, 69, 73, 76, 81)): add(pluck(m, 1.8), t0 + j * .06, .22); add(bell(m + 12, 1.6), t0 + j * .06, .06)
            add(bass(33, 1.2), t0, .35); add(thump(0), t0, .5); continue
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half
            if vi == 3:
                for k in range(4): add(square(r - (0 if r < 44 else 12) + 12 * (k % 2), .13), h0 + k * Q / 2, .10)
            elif vi == 2:
                for k, iv in enumerate((0, 4 if ch in "ADE" else 3, 7, 4 if ch in "ADE" else 3)): add(bass(r + iv, .3), h0 + k * Q / 2, .26)
            else: add(bass(r), h0, .32); add(bass(r + 7 if r < 42 else r - 5), h0 + Q, .24)
            if vi is None or role in (0, 1):             # ukulele strum of the plain cardboard world
                for k in (.5, 1, 1.5, 1.75):
                    for j, m in enumerate(cv): add(pluck(m + 12, .35, .6), h0 + k * Q + j * .008, .07 if vi != 3 else .035)
            if vi == 0:
                for m in cv: add(reed(m, .2), h0 + .5 * Q, .05); add(reed(m, .2), h0 + 1.5 * Q, .05)
                if role >= 2: add(reed(cv[2] + 12, half * .9), h0, .03); add(reed(cv[0] + 12, half * .9), h0, .03)
            elif vi == 1:
                for k in range(8): add(pluck(cv[(0, 2, 1, 2, 0, 1, 2, 1)[k]] + (12 if k % 4 else 0), .5, .5), h0 + k * S16, .085)
                if role >= 2:
                    for k, i in ((0, 2), (.5, 1), (.75, 2), (1, 0), (1.5, 1)): add(recorder(cv[i] + 12, .28), h0 + k * Q, .055)
            elif vi == 2:
                for k in (0, .75, 1.25, 1.5): add(twang(cv[int(k * 4) % 3], .3), h0 + k * Q, .11)
                if role >= 2: [add(twang(cv[2] + 12 - j, .16), h0 + Q + j * S16, .07) for j in range(3)]
            elif vi == 3:
                for k in range(8): add(square(cv[(0, 1, 2, 1, 2, 0, 1, 2)[k]] + 12, .07), h0 + k * S16, .03)
        add(thump(0), t0, .45); add(thump(0), t0 + 2 * Q, .4); add(thump(0), t0 + 2.5 * Q, .2)
        for k in (1, 3): add(thump(1), t0 + k * Q, .28); add(clap(), t0 + k * Q, .10)
        for k in range(16 if vi in (2, 3) else 8): add(scratch(), t0 + k * (S16 if vi in (2, 3) else Q / 2), .07 if k % 2 else .035)
        if role == 3 or b in (1, 20): [add(thump(j % 2), t0 + BAR - (6 - j) * S16 * .9, .1 + .03 * j) for j in range(6)]
    for L in LINES:
        for k, m in enumerate(L["mel"]): x = L["bar"] * BAR + k * E * L["span"]; add(pluck(N[m], .6, .65), x, .3 if with_lead else .14); add(bell(N[m] + 12, .5), x, .03)
    for k, m in enumerate(("A4", "Db5", "E5", "Gb5", "Ab5", "A5")): add(bell(N[m] + 12), TITLE_T[k] + .02, .09)
    SC = [69, 71, 73, 76, 78, 81, 83, 85, 88, 90, 93, 95, 97]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.45); add(noise(.45, 350, 3000, 20 + a) * np.sin(np.pi * t / .45) ** 2, max(0, st - .1), .06)
        elif kind == "magic": [add(bell(SC[j % 13] + 12, .5), st + j * .035, .05) for j in range(13)]
        elif kind == "splash": t = T(.42); add(noise(.42, 700, 7000, 30 + a) * np.exp(-t * 10) * np.minimum(1, t / .01), st, .2)
        elif kind == "thump": add(thump(a % 2), st, .7)
        elif kind == "knock": [add(thump(1), st + .1 * j, .4) for j in range(2)]
        elif kind == "flap": t = T(.3); add(noise(.3, 250, 1600, 15) * np.sin(np.pi * t / .3) ** 2, st, .2)
        elif kind == "brush": t = T(.28); add(noise(.28, 1500, 6000, 40 + a) * np.sin(np.pi * t / .28), st, .11)
        elif kind == "fanfare": [add(reed(m, d) , st + o, .09) for o, m, d in ((0, 69, .14), (.16, 69, .14), (.32, 73, .16), (.5, 76, .5), (.5, 81, .5))]
        elif kind == "spin": t = T(.5); add(noise(.5, 600, 2500, 70 + a) * np.abs(np.sin(2 * np.pi * 9 * t)) * np.exp(-t * 3), st, .09)
        elif kind == "light": add(square(76 if not a else 88, .22 if not a else .4), st, .07)
        elif kind == "vroom": t = T(.8); f = 70 + (90 + 50 * a) * np.minimum(1, t / .5); ph = 2 * np.pi * np.cumsum(f) / SR; add(np.tanh(2 * np.sin(ph) + np.sin(2 * ph)) * env(t, .8, .05, .3), st, .06)
        elif kind == "horn": add(square(64, .17) + square(68, .17), st, .07)
        elif kind == "down": add(slide(.6, 700, 180), st, .06)
        elif kind == "stomp": add(thump(0), st, .9); add(square(40, .09), st, .1)
        elif kind == "beep": add(square(SC[a] + 12, .08), st, .055)
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .1)
        elif kind == "up": add(slide(.45, 380, 1100), st, .045)
        elif kind == "ding": add(bell(SC[a] + 12, 1.0), st, .08)
        elif kind == "tada": [add(bell(m + 12, .9), st + j * .05, .08) for j, m in enumerate((69, 73, 76, 81, 85))]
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




# ---------------------------------------------------------------- cardboard world (original simple designs)
def spr(size): return lambda fn: functools.lru_cache(None)(lambda *a: aa_layer(size, lambda d, s: fn(d, s, *a)))
def E_(d, s, x, y, rx, ry, col): ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)
def RR(d, s, x0, y0, x1, y1, r, col, **kw): d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=col, **kw)
CB, CB_D, CB_L, CB_IN, TAPE = (216, 166, 110), (186, 134, 82), (236, 194, 142), (138, 94, 56), (246, 230, 184)
def ribs(d, s, x0, y0, x1, y1, step=26):
    for x in range(int(x0) + step, int(x1), step): line(d, s, [(x, y0 + 4), (x, y1 - 4)], (210, 158, 102), 3)
@spr((640, 560))
def box(d, s, part, paint=0):                            # front face (70,220)-(570,540)
    if part in ("back", "open"):
        poly(d, s, [(120, 152), (520, 152), (548, 84), (92, 84)], fill=CB_L); poly(d, s, [(70, 222), (120, 150), (520, 150), (570, 222)], fill=CB_IN)
        poly(d, s, [(70, 220), (120, 150), (52, 96), (2, 172)], fill=CB_D); poly(d, s, [(570, 220), (520, 150), (588, 96), (638, 172)], fill=CB_D)
    if part == "closed":
        poly(d, s, [(70, 222), (120, 150), (520, 150), (570, 222)], fill=CB_L); poly(d, s, [(296, 222), (302, 150), (338, 150), (344, 222)], fill=TAPE)
    if part in ("front", "open", "closed"):
        RR(d, s, 70, 218, 570, 540, 10, CB); ribs(d, s, 70, 222, 570, 536); RR(d, s, 70, 522, 570, 540, 8, CB_D)
        if part == "closed": RR(d, s, 296, 218, 344, 292, 4, TAPE)
        else: poly(d, s, [(70, 218), (570, 218), (588, 276), (52, 276)], fill=CB_L); line(d, s, [(70, 220), (570, 220)], CB_D, 4)
        for x in (130, 200): poly(d, s, [(x, 392), (x + 26, 350 + 0), (x + 52, 392)], fill=(150, 100, 60)); RR(d, s, x + 18, 388, x + 34, 440, 3, (150, 100, 60))
        RR(d, s, 126, 452, 256, 462, 3, (150, 100, 60)); heart(d, 480 * s, 410 * s, 38 * s, (232, 96, 96))
@spr((760, 960))
def boat(d, s, part):                                    # cardboard pretend boat: hull top y=640, keel y=940
    if part in ("back", "all"):
        RR(d, s, 520, 60, 540, 700, 6, (150, 100, 60)); poly(d, s, [(518, 90), (518, 560), (150, 560)], fill=WHITE)
        for q0, q1 in ((.22, .4), (.6, .78)): poly(d, s, [(518 - 368 * q0, 90 + 470 * q0), (518, 90 + 470 * q0), (518, 90 + 470 * q1), (518 - 368 * q1, 90 + 470 * q1)], fill=(255, 110, 120))
        poly(d, s, [(542, 110), (542, 540), (690, 540)], fill=(255, 226, 110)); poly(d, s, [(540, 60), (640, 88), (540, 116)], fill=RED); poly(d, s, [(60, 645), (110, 590), (650, 590), (700, 645)], fill=CB_IN)
    if part in ("front", "all"):
        poly(d, s, [(20, 640), (740, 640), (640, 930), (120, 930)], fill=CB); poly(d, s, [(20, 640), (740, 640), (722, 692), (38, 692)], fill=CB_L)
        poly(d, s, [(62, 760), (698, 760), (680, 812), (80, 812)], fill=(80, 170, 240))
        for x in (230, 380, 530): E_(d, s, x, 786, 44, 44, YEL); E_(d, s, x, 786, 30, 30, (190, 236, 255)); E_(d, s, x - 9, 776, 8, 8, WHITE)
        line(d, s, [(20, 641), (740, 641)], CB_D, 5)
BRK = [(236, 104, 92), (250, 150, 84), (244, 128, 150), (250, 184, 90)]
@spr((460, 780))
def tallbox(d, s, n, crown=True):                        # box stood on its end, n of 6 brick rows painted
    if crown:
        for k in range(4): RR(d, s, 30 + k * 108, 20, 106 + k * 108, 100, 6, CB_L if n < 6 else BRK[k])
    RR(d, s, 30, 78, 430, 770, 8, CB); ribs(d, s, 30, 80, 430, 766)
    for r in range(n):
        y = 660 - r * 106
        for c in range(-1, 4):
            x = 38 + c * 104 + (52 if r % 2 else 0); x0, x1 = max(38, x), min(422, x + 94)
            if x1 - x0 > 18: RR(d, s, x0, y, x1, y + 96, 10, BRK[(r + c) % 4])
    RR(d, s, 140, 520, 320, 770, 8, CB_D); d.pieslice([140 * s, 430 * s, 320 * s, 610 * s], 180, 360, fill=CB_D); RR(d, s, 154, 520, 306, 770, 4, CB_L); d.pieslice([154 * s, 444 * s, 306 * s, 596 * s], 180, 360, fill=CB_L); E_(d, s, 284, 650, 9, 9, (150, 100, 60))
@spr((180, 180))
def plate(d, s, c=0):                                    # paper-plate wheel
    col = [(90, 165, 255), (255, 120, 170), (90, 200, 90), (255, 190, 30)][c]; E_(d, s, 90, 90, 88, 88, (236, 238, 246)); E_(d, s, 90, 90, 78, 78, col); E_(d, s, 90, 90, 58, 58, WHITE)
    for k in range(4): a = k * math.pi / 2; line(d, s, [(90, 90), (90 + 56 * math.cos(a), 90 + 56 * math.sin(a))], col, 13)
    E_(d, s, 90, 90, 20, 20, YEL); E_(d, s, 90, 90, 9, 9, INK)
@spr((800, 480))
def car(d, s, part, c=0):                                # cardboard car facing right; seat x~330, rim y=150, floor y=400
    col, col2 = ((232, 70, 76), YEL) if c == 0 else ((80, 190, 120), WHITE)
    if part in ("back", "all"): poly(d, s, [(90, 150), (140, 100), (520, 100), (500, 150)], fill=CB_IN); RR(d, s, 92, 40, 140, 160, 14, CB_D)
    if part in ("front", "all"):
        d.polygon([(x * s, y * s) for x, y in ((50, 150), (505, 150), (560, 232), (730, 246), (752, 280), (752, 400), (50, 400))], fill=CB); poly(d, s, [(50, 270), (752, 284), (752, 344), (50, 344)], fill=col); line(d, s, [(50, 152), (505, 152), (560, 234), (732, 248)], CB_L, 14)
        E_(d, s, 262, 262, 66, 66, col2); d.text((262 * s, 264 * s), "1" if c == 0 else "2", font=font(int(92 * s), True), fill=DEEP, anchor="mm"); E_(d, s, 744, 292, 24, 32, (255, 244, 150)); E_(d, s, 60, 300, 14, 24, (255, 120, 110)); RR(d, s, 560, 372, 772, 398, 10, (225, 230, 240))
@spr((500, 640))
def robo(d, s, part, lit=0, c=0):                        # overlay in Pip-sprite coordinates + (60,180)
    ox, oy = 60, 180; X = lambda v: v + ox; Y = lambda v: v + oy
    if part == "body":
        RR(d, s, X(46), Y(238), X(334), Y(398), 10, CB); ribs(d, s, X(46), Y(240), X(334), Y(396)); RR(d, s, X(46), Y(238), X(334), Y(256), 8, CB_L); RR(d, s, X(80), Y(272), X(300), Y(352), 14, (236, 240, 250))
        cols = [(255, 90, 90), (255, 190, 40), (90, 210, 110), (90, 165, 255)]
        for k in range(4): on = lit >> k & 1; E_(d, s, X(110 + k * 53), Y(312), 21, 21, darker(cols[k], 40)); E_(d, s, X(110 + k * 53), Y(312), 16, 16, lighter(cols[k], 70) if on else cols[k])
        for k in range(3): RR(d, s, X(110 + k * 58), Y(366), X(152 + k * 58), Y(384), 6, YEL if lit >> (k % 2) & 1 else CB_D)
    else:
        line(d, s, [(X(190), Y(0)), (X(190), Y(-62))], (150, 160, 180), 12); E_(d, s, X(190), Y(-76), 28, 28, (255, 240, 130) if lit & 1 else (232, 70, 76)); E_(d, s, X(181), Y(-86), 8, 8, WHITE)
        for a, b in ((26, 58), (322, 354)): RR(d, s, X(a), Y(96), X(b), Y(168), 8, (170, 180, 200)); E_(d, s, X((a + b) / 2), Y(132), 11, 11, YEL if lit & 2 else (120, 130, 150))
        f0, f1 = (92, 62), (288, 222)
        for x0, y0, x1, y1 in ((48, -14, 332, 62), (48, 222, 332, 244), (48, 50, 92, 236), (288, 50, 332, 236)): d.rectangle([X(x0) * s, Y(y0) * s, X(x1) * s, Y(y1) * s], fill=CB)
        d.rounded_rectangle([X(86) * s, Y(56) * s, X(294) * s, Y(228) * s], 16 * s, outline=(150, 160, 180), width=10 * s); RR(d, s, X(48), Y(-14), X(332), Y(4), 6, CB_L); RR(d, s, X(160), Y(-14), X(220), Y(28), 4, TAPE)
@spr((220, 150))
def crown(d, s, c=0):
    col = ((255, 205, 50), (255, 130, 180))[c]; poly(d, s, [(20, 136), (10, 40), (62, 84), (110, 12), (158, 84), (210, 40), (200, 136)], fill=col); RR(d, s, 18, 112, 202, 142, 8, darker(col, 25))
    for x, y, cc in ((10, 38, RED), (110, 14, AQUA), (210, 38, RED), (64, 126, WHITE), (110, 126, RED if c == 0 else YEL), (156, 126, WHITE)): E_(d, s, x if 14 < x < 206 else (14 if x < 14 else 206), y, 11, 11, cc)
@spr((120, 460))
def spoon(d, s): RR(d, s, 48, 100, 72, 455, 12, (190, 130, 76)); E_(d, s, 60, 72, 48, 68, (206, 146, 90)); E_(d, s, 60, 74, 32, 48, (178, 118, 68))
@spr((150, 330))
def brush(d, s): RR(d, s, 60, 10, 90, 210, 12, (90, 165, 255)); RR(d, s, 50, 200, 100, 240, 6, (190, 196, 210)); poly(d, s, [(48, 240), (102, 240), (96, 300), (75, 322), (54, 300)], fill=(244, 110, 100))
@spr((170, 150))
def pot(d, s): RR(d, s, 14, 30, 156, 142, 16, (225, 230, 240)); E_(d, s, 85, 32, 71, 18, (244, 110, 100)); RR(d, s, 14, 70, 156, 108, 4, (244, 110, 100))
@spr((160, 90))
def fish(d, s): poly(d, s, [(30, 45), (2, 14), (2, 76)], fill=(255, 130, 60)); E_(d, s, 84, 45, 62, 34, ORANGE); RR(d, s, 74, 16, 90, 74, 6, WHITE); E_(d, s, 120, 38, 8, 9, INK)
@spr((210, 140))
def snail(d, s):
    RR(d, s, 14, 100, 196, 128, 14, (250, 214, 150)); RR(d, s, 160, 50, 190, 124, 14, (250, 214, 150)); E_(d, s, 90, 70, 56, 52, (190, 130, 245)); d.arc([58 * s, 40 * s, 122 * s, 102 * s], 0, 300, fill=WHITE, width=8 * s)
    for x in (164, 188): line(d, s, [(x, 56), (x + 3, 24)], (250, 214, 150), 6); E_(d, s, x + 3, 20, 10, 10, INK)
@spr((420, 380))
def icon_robot(d, s):
    RR(d, s, 60, 90, 360, 340, 24, CB); RR(d, s, 100, 130, 320, 300, 22, (236, 244, 255)); line(d, s, [(210, 90), (210, 40)], (150, 160, 180), 14); E_(d, s, 210, 32, 26, 26, RED)
    for x in (160, 260): E_(d, s, x, 200, 24, 28, INK); E_(d, s, x + 7, 190, 8, 8, WHITE)
    poly(d, s, [(180, 236), (240, 236), (210, 272)], fill=ORANGE)
    for x in (28, 360): RR(d, s, x, 180, x + 32, 260, 8, (170, 180, 200))
@functools.lru_cache(None)
def car_full(c=0, a=0):
    im = Image.new("RGBA", (800, 480), (0, 0, 0, 0)); [im.alpha_composite(plate(k).resize((136, 136), Image.LANCZOS).rotate(a, Image.BICUBIC), (x, 312)) for k, x in ((2, 322), (3, 662))]; im.alpha_composite(car("all", c)); [im.alpha_composite(plate(k).rotate(a, Image.BICUBIC), (x, 300)) for k, x in ((0, 110), (1, 480))]; return im
@functools.lru_cache(None)
def icon(k, h): sp = [lambda: boat("all"), lambda: tallbox(6), car_full, icon_robot, lambda: box("closed")][k](); sp = sp.crop(sp.getbbox()); r = h / sp.height; w = sp.width * r; r *= min(1, 1.7 * h / w); return sp.resize((max(2, int(sp.width * r)), max(2, int(sp.height * r))), Image.LANCZOS)

# ---------------------------------------------------------------- rooms + pretend worlds
FL = 1030
@functools.lru_cache(None)
def room(k):
    wall, wall2, fl, rug = [((255, 226, 178), (255, 236, 204), (206, 150, 104), (110, 200, 210)), ((214, 200, 255), (228, 218, 255), (196, 146, 110), (255, 170, 190)), ((190, 232, 214), (208, 242, 226), (212, 162, 112), (255, 206, 90)), ((170, 206, 255), (190, 220, 255), (186, 140, 112), (190, 150, 245)), ((255, 204, 200), (255, 218, 212), (206, 154, 110), (130, 190, 250))][k]
    img = Image.new("RGBA", (W, H), wall + (255,)); d = ImageDraw.Draw(img)
    for x in range(0, W, 120): d.rectangle([x, 0, x + 60, FL], fill=wall2)
    d.rectangle([0, FL, W, H], fill=fl)
    for j, y in enumerate((FL, 1078, 1140, 1220, 1330, 1480, 1670)):
        d.line([(0, y), (W, y)], fill=darker(fl, 18), width=5)
        for x in range(-100 + (j % 2) * 170, W, 340): d.line([(x, y), (x + (x - 540) * .06, (1078, 1140, 1220, 1330, 1480, 1670, 1920)[j])], fill=darker(fl, 18), width=5)
    d.rectangle([0, FL - 34, W, FL], fill=WHITE); d.rectangle([0, FL - 6, W, FL], fill=(222, 214, 214)); d.ellipse([60, 1105, 1020, 1330], fill=rug); d.ellipse([110, 1122, 970, 1312], fill=lighter(rug, 30)); d.ellipse([170, 1140, 910, 1294], fill=rug)
    def window(x, y, w=260, h=300):
        d.rounded_rectangle([x - 16, y - 16, x + w + 16, y + h + 16], 18, fill=WHITE); d.rectangle([x, y, x + w, y + h], fill=(160, 214, 255)); d.ellipse([x + 20, y + h - 90, x + w + 120, y + h + 200], fill=WHITE) if 0 else d.rectangle([x, y + h - 70, x + w, y + h], fill=(240, 248, 255)); cloud(d, x + 120, y + 90, .8); d.rectangle([x + w / 2 - 7, y, x + w / 2 + 7, y + h], fill=WHITE); d.rectangle([x, y + h / 2 - 7, x + w, y + h / 2 + 7], fill=WHITE)
        for sx in (x - 60, x + w + 4): d.rounded_rectangle([sx, y - 34, sx + 58, y + h + 34], 16, fill=rug)
    def pic(x, y, col, kind):
        d.rounded_rectangle([x, y, x + 190, y + 170], 14, fill=(190, 130, 80)); d.rectangle([x + 16, y + 16, x + 174, y + 154], fill=col)
        if kind == 0: heart(d, x + 95, y + 90, 46, RED)
        elif kind == 1: d.polygon(star_pts(x + 95, y + 88, 54), fill=YEL)
        else: d.ellipse([x + 50, y + 40, x + 140, y + 130], fill=ORANGE)
    if k == 0:
        d.rounded_rectangle([700, 450, 1010, FL], 14, fill=WHITE); d.rounded_rectangle([722, 474, 988, FL], 8, fill=(232, 110, 100))
        for y in (520, 760): d.rounded_rectangle([760, y, 950, y + 190], 12, fill=(246, 136, 124))
        d.ellipse([738, 735, 770, 767], fill=YEL); window(110, 500)
    elif k == 1: pic(80, 480, (255, 240, 220), 0); pic(800, 470, (200, 230, 255), 1); d.rectangle([905, 760, 917, FL - 10], fill=(150, 130, 160)); d.polygon([(850, 770), (972, 770), (946, 670), (876, 670)], fill=YEL); d.ellipse([862, FL - 24, 960, FL + 6], fill=(150, 130, 160))
    elif k == 2: window(740, 500, 230, 270); d.rounded_rectangle([70, 540, 440, 566], 10, fill=(190, 130, 80)); [d.rounded_rectangle([x, 560, x + 78, 730], 26, fill=c) for x, c in ((100, RED), (212, BLUE), (326, BUNC))]
    elif k == 3:
        pic(120, 500, (255, 226, 240), 2); pic(780, 520, (220, 255, 226), 0)
        for x0, y0, x1, y1, c in ((60, 800, 1020, 1050, (250, 140, 110)), (90, 900, 990, 1060, (255, 170, 140))): d.rounded_rectangle([x0, y0, x1, y1], 50, fill=c)
        for x in (30, 930): d.rounded_rectangle([x, 850, x + 120, 1075], 46, fill=(236, 120, 94))
    else: window(120, 500); pic(760, 520, (255, 246, 214), 1)
    return img
@functools.lru_cache(None)
def sea_bg():
    img = vgrad((86, 184, 255), (214, 244, 255)).convert("RGBA"); d = ImageDraw.Draw(img); sun(d, 170, 560, 78); cloud(d, 820, 520, 1.2); cloud(d, 480, 460, .8); d.ellipse([720, 960, 1240, 1300], fill=(130, 210, 120)); d.ellipse([-260, 1000, 200, 1260], fill=(110, 196, 120)); return img
def wave_band(img, t, y, amp, col, v, ph=0): ImageDraw.Draw(img).polygon([(0, H)] + [(x, y + amp * math.sin(x / 86 + t * v + ph) + amp * .4 * math.sin(x / 37 - t * v * 1.4)) for x in range(0, W + 21, 20)] + [(W, H)], fill=col)
@functools.lru_cache(None)
def castle_bg():
    img = vgrad((255, 176, 200), (255, 238, 200)).convert("RGBA"); d = ImageDraw.Draw(img); cloud(d, 180, 480, 1.1); cloud(d, 900, 560, .9); d.ellipse([-300, 1000, 700, 1700], fill=(150, 214, 130)); d.ellipse([400, 1020, 1400, 1700], fill=(126, 202, 118)); d.rectangle([0, 1300, W, H], fill=(140, 208, 124))
    def wall(x0, y0, x1, y1, seed, tooth=70):
        n = max(2, round((x1 - x0) / (tooth * 1.6))); st = (x1 - x0) / (n - .36)
        for k in range(n): d.rectangle([x0 + k * st, y0 - 56, min(x1, x0 + k * st + st * .64), y0 + 4], fill=CB_L)
        d.rectangle([x0, y0, x1, y1], fill=CB)
        for r in range(int((y1 - y0) / 62)):
            for c in range(-1, int((x1 - x0) / 104) + 1):
                a, b = max(x0 + 6, x0 + 8 + c * 104 + 52 * (r % 2)), min(x1 - 6, x0 + 102 + c * 104 + 52 * (r % 2))
                if b - a > 16: d.rounded_rectangle([a, y0 + 8 + r * 62, b, y0 + 62 + r * 62], 10, fill=BRK[(r * 3 + c + seed) % 4])
    wall(40, 690, 270, 1290, 0); wall(810, 690, 1040, 1290, 2); wall(240, 1040, 840, 1290, 1)
    for x in (155, 925): d.rounded_rectangle([x - 42, 800, x + 42, 930], 42, fill=(90, 60, 90)); d.rectangle([x - 5, 440, x + 5, 640], fill=(150, 100, 60))
    return img
@functools.lru_cache(None)
def road_sky():
    img = vgrad((100, 200, 255), (232, 248, 220)).convert("RGBA"); d = ImageDraw.Draw(img); sun(d, 880, 540, 70); return img
@functools.lru_cache(None)
def city_bg():
    img = vgrad((50, 60, 140), (130, 110, 210)).convert("RGBA"); d = ImageDraw.Draw(img); rg = random.Random(4)
    for k in range(9):
        x = k * 126 - 20; h = rg.randint(260, 500); c = [(96, 120, 210), (120, 100, 200), (84, 140, 210)][k % 3]; d.rounded_rectangle([x, 1080 - h, x + 116, 1090], 12, fill=c)
        for yy in range(1100 - h, 1040, 60): [d.rounded_rectangle([x + 18 + 44 * j, yy, x + 46 + 44 * j, yy + 34], 6, fill=(255, 230, 130) if rg.random() < .6 else darker(c, 25)) for j in (0, 1)]
    d.rectangle([0, 1080, W, H], fill=(70, 78, 160)); d.rectangle([0, 1080, W, 1092], fill=AQUA)
    for x in range(-600, 1700, 150): d.line([(540 + (x - 540) * .55, 1092), (x * 1.6 - 324, H)], fill=(98, 110, 200), width=5)
    for y in (1130, 1200, 1310, 1480, 1720): d.line([(0, y), (W, y)], fill=(98, 110, 200), width=5)
    return img
def gear(d, x, y, r, a, col): [d.polygon([(x + rr * math.cos(b + a + k * math.pi / 4), y + rr * math.sin(b + a + k * math.pi / 4)) for rr, b in ((r * .8, -.22), (r * 1.2, -.14), (r * 1.2, .14), (r * .8, .22))], fill=col) for k in range(8)]; d.ellipse([x - r, y - r, x + r, y + r], fill=col); d.ellipse([x - r * .4, y - r * .4, x + r * .4, y + r * .4], fill=(70, 78, 160))
def wipe(a, b, q, x, y):                                 # circle opens from room to pretend world
    if q >= 1: return b
    r = 60 + 1500 * _sm(q); m = Image.new("L", (W // 2, H // 2), 0); ImageDraw.Draw(m).ellipse([(x - r) / 2, (y - r) / 2, (x + r) / 2, (y + r) / 2], fill=255); a = a.copy(); a.paste(b, (0, 0), m.resize((W, H))); d = ImageDraw.Draw(a); d.ellipse([x - r, y - r, x + r, y + r], outline=YEL, width=18)
    for k in range(14): an = k * math.pi / 7 + q * 3; sparkle4(d, x + r * math.cos(an), y + r * math.sin(an), 36)
    return a

# ---------------------------------------------------------------- strip + headlines
STC = [AQUA, PINK, YEL, LAV]
def draw_strip(img, t, mode=None):
    lay = Image.new("RGBA", (760, 134), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([0, 0, 759, 133], 44, fill=(255, 255, 255, 200)); comp(img, lay, 160, 262); d = ImageDraw.Draw(img)
    for k in range(4):
        x = 270 + k * 180; on = t >= morph_t(k) + .1; cur = on and (k == 3 or t < lt(THEMES[k + 1], 0)); z = 1 + .22 * pulse(t, [morph_t(k) + .1], .5) + (.06 * math.sin(t * 8) if cur and mode is None else 0) + (.1 * max(0, math.sin(t * 6 - k * 1.2)) if mode == "all" else 0)
        d.rounded_rectangle([x - 80, 272, x + 80, 386], 26, fill=STC[k] if on else (214, 220, 234)); sp = icon(k if on else 4, 96 if on else 70); sp = sp if abs(z - 1) < .01 else sp.resize((int(sp.width * z), int(sp.height * z)), Image.BICUBIC); comp(img, sp, x - sp.width / 2, 329 - sp.height / 2)
        if not on: outlined(d, (x, 336), "?", font(60, True), WHITE, stroke=DEEP, sw=6, anchor="mm")
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(140 * (.6 + .4 * max(0, q))), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {("boat", 0): ("A BIG BOX!", "What could it be?", YEL), ("boat", 1): ("EMPTY?", "Look again...", AQUA), ("boat", 2): ("HOP IN!", "A spoon can be an oar", YEL), ("boat", 3): ("IT'S A BOAT!", "Row with your arms!", AQUA),
       ("castle", 0): ("STAND IT TALL!", "Push, push, up!", PINK), ("castle", 1): ("PAINT, PAINT!", "Brick by brick", ORANGE), ("castle", 2): ("LIFT THE FLAP!", "Who is in there?", LAV), ("castle", 3): ("IT'S A CASTLE!", "King Pip and Queen Chick", YEL),
       ("car", 0): ("ROUND AND ROUND!", "Spin your hands!", PINK), ("car", 1): ("COUNT THE WHEELS!", "1, 2, 3, 4!", YEL), ("car", 2): ("IT'S A CAR!", "Ready... steady... GO!", LEAF), ("car", 3): ("BEEP BEEP!", "Fast... then slow", ORANGE),
       ("robot", 0): ("TWO BOXES!", "One on top, one below", ORANGE), ("robot", 1): ("BLINK, BLINK!", "Press the buttons!", AQUA), ("robot", 2): ("IT'S A ROBOT!", "Stomp, stomp, stomp!", YEL), ("robot", 3): ("BEEP BOOP!", "Talk like a robot!", LEAF)}
def label(img, t, th, r): L = LAB[(th, r)]; headline(img, *L, ease_back(min(1, (t - lt(th, r)) / .35 + .15))); draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"big": YEL, "brown": (226, 160, 100), "box": (255, 196, 120), "door": (255, 130, 120), "empty": AQUA, "look": YEL, "once": PINK, "hop": LEAF, "oar": ORANGE, "boat": AQUA, "sails": YEL, "tip": PINK, "tall": YEL, "paint": ORANGE, "bricks": (255, 120, 110), "lift": YEL, "flap": PINK, "peep": AQUA, "king": YEL, "queen": PINK, "castle": LAV, "pip's": PIPC, "chick": YEL, "paper": AQUA, "plates": PINK, "round": YEL, "four": YEL, "wheels": PIPC, "hug": PINK, "ready": (255, 110, 100), "steady": YEL, "off": LEAF, "go": LEAF, "beep": YEL, "bunny": BUNC, "fast": (255, 130, 100), "slow": AQUA,
        "top": YEL, "below": PINK, "buttons": (255, 120, 110), "blink": YEL, "lights": AQUA, "glow": YEL, "robot": AQUA, "stomp": ORANGE, "boop": PINK, "play": LEAF, "you": YEL, "friends": PINK, "old": (226, 160, 100), "think": YEL, "all": AQUA, "do": LEAF, "pip": PIPC, "pretend": PINK}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- scene helpers
def sprite_at(img, sp, x, y, k=1.0, ang=0, mirror=False):
    if mirror: sp = ImageOps.mirror(sp)
    if k != 1.0: sp = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS)
    put(img, sp, x, y, ang)
def flip_tip(flip, side=1):
    a = math.radians(20 + flip) * side; x, y = side * 40, 132; return 190 + side * 105 + x * math.cos(a) + y * math.sin(a), 210 - x * math.sin(a) + y * math.cos(a)
def pip_tip(img, t, x, g, scale, flip, side=1, **kw): ret, tilt = draw_pip(img, t, x, g, scale, flip_override=flip, **kw); return pip_pt(x, g, scale, ret, tilt, *flip_tip(flip, side))
def on_box(img, part, x, g, k=1.0, ang=0): sp = cached_scaled("bx", box, (part,), k); paste_rot(img, sp, x, g + 20 * k, ang) if ang else comp(img, sp, x - sp.width / 2, g + 20 * k - sp.height)
def in_box(img, t, x, g, k, pip_s, others=(), front=True, **kw):                 # friends sit in one open box
    shadow(img, x, g, 560 * k); on_box(img, "back", x, g, k)
    for who, dx, s, a in others: (draw_bunny(img, t, x + dx, g - 190 * k, s, arms="up" if a else "down", hop=a, no_shadow=True) if who == "b" else draw_chick(img, t, x + dx, g - 270 * k, s, wing=a > 0, hop=a, no_shadow=True))
    ret = draw_pip(img, t, x + kw.pop("dx", 0), g - 130 * k, pip_s, no_shadow=True, **kw); on_box(img, "front", x, g, k); return ret
def singing(t): lo = last_onset(t); return lo is not None and t - lo < .16
def robo_sprite(t, flip, lit=0, bdy=0, hdy=0, joy=False, show=(1, 1)):              # Pip (unchanged sprite) wearing two boxes
    im = Image.new("RGBA", (500, 640), (0, 0, 0, 0)); im.alpha_composite(pip_sprite(flip, singing(t), (t % 3.7) < .12, joy), (60, 180))
    if show[0]: comp(im, robo("body", lit), 0, bdy)
    if show[1]: comp(im, robo("head", lit), 0, hdy)
    return im
def draw_robo(img, t, x, g, s, flip=30, lit=0, lift=0, ang=0, **kw): shadow(img, x, g, 270 * s); paste_rot(img, robo_sprite(t, flip, lit, **kw), x, g + 28 * s - lift, ang, s)
def boat_at(img, t, x, y, k, ang, pilot=True, joy=False, row=0.0, chick=True):   # y = hull bottom; whole boat rocks as one layer
    lay = Image.new("RGBA", (960, 1160), (0, 0, 0, 0)); lay.alpha_composite(boat("back"), (100, 180))
    if chick: draw_chick(lay, t, 250, 900, 1.05, wing=True, hop=12 * abs(math.sin(t * 6)), no_shadow=True)
    if pilot: draw_pip(lay, t, 440, 975, 1.0, flip_override=70 + 40 * row, joy=joy, no_shadow=True, bob_amp=8, sway=3)
    lay.alpha_composite(boat("front"), (100, 180)); sprite_at(lay, spoon(), 700 - 40 * row, 860, 1.0, 200 + 26 * row); paste_rot(img, lay, x, y, ang, k)
def sea(t, joy=False, row_t=None, q=1.0):
    img = sea_bg().copy(); d = ImageDraw.Draw(img); wave_band(img, t, 1010, 16, (70, 170, 235), 1.6)
    for k in range(3):                                    # jumping fish
        p = (t * .55 + k * .37) % 1; x = (140, 900, 780)[k] + 170 * (p - .5) * (1 if k != 1 else -1); yy = 1030 - 270 * math.sin(math.pi * p); sprite_at(img, fish(), x, yy, .8, (40 - 80 * p) * (1 if k != 1 else -1), k == 1)
    row = math.sin(2 * math.pi * beat_info(t)[0]); boat_at(img, t, 540 + 26 * math.sin(t * 1.2), 1220 + 12 * math.sin(t * 2.4), .8, 5 * math.sin(t * 2.4 + 1), joy=joy, row=row); wave_band(img, t, 1130, 18, (44, 146, 224), 2.2, 1); wave_band(img, t, 1240, 16, (30, 124, 206), 1.7, 3); return img

# ---------------------------------------------------------------- scenes
def scene_intro(t):
    done = TITLE_T[-1]
    if t < .95:                                           # split screen: half plain box, half boat
        A = room(0).copy(); B = sea(t); wob = 8 * math.sin(t * 22) * max(0, 1 - t); in_box(A, t, 540, 1215, 1.12, 1.12, flip_override=70 + 40 * (int(t * 9) % 2), lean=wob, mouth=True)
        x = 540 + 26 * math.sin(t * 9); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(x + 60, 0), (W, 0), (W, H), (x - 60, H)], fill=255); A.paste(B, (0, 0), m); d = ImageDraw.Draw(A); d.line([(x + 60, 0), (x - 60, H)], fill=WHITE, width=16)
        big_word(d, (250, 220), "BOX?", 168, YEL); big_word(d, (812, 220), "BOAT!", 160, AQUA); return A
    up = t > done; q = min(1, (t - .95) / .5); img = wipe(room(0), sea(t, joy=up), q, 540, 900); d = ImageDraw.Draw(img); z = .5 + .5 * ease_back(min(1, (t - .95) / .4)); big_word(d, (540, 130), "BIG BOX BOAT!", int(170 * z), YEL); big_word(d, (540, 300), "Pretend with Pip!", int(118 * z), PIPC)
    splash_up(img, t, TITLE_T[2], 540, 1160, 26, 3); confetti(img, t, done, 1.6, 26, 4, 480); draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); return img
def drop(d, x, y, r, col=(214, 240, 255)): d.polygon([(x - r * .9, y), (x + r * .9, y), (x, y - r * 2)], fill=col); d.ellipse([x - r, y - r, x + r, y + r], fill=col)
def splash_up(img, t, t0, x, y, n=18, seed=1, dur=.8, big=1.0):
    if not t0 <= t < t0 + dur: return
    d = ImageDraw.Draw(img); rg = random.Random(seed); q = (t - t0) / dur
    for k in range(n): vx = rg.uniform(-420, 420) * big; vy = rg.uniform(260, 680) * big; drop(d, x + vx * q, y - vy * q + 700 * big * q * q, rg.uniform(9, 20) * (1 - .4 * q))
G0 = 1225
def boat_a(t, r):
    th = "boat"; img = room(0).copy()
    if r == 0:
        b, br = wi(th, 0, 0), wi(th, 0, 1); q = _sm((t - lt(th, 0)) / (wi(th, 0, 3) - lt(th, 0))); wig = 5 * math.sin(t * 24) * pulse(t, [b, br, wi(th, 0, 2)], .32); shadow(img, 700, 1190, 560); on_box(img, "closed", 700, 1190, 1.0 + .06 * pulse(t, [b, br], .3), wig)
        draw_pip(img, t, -140 + 390 * q, G0, 1.05, flip_override=100 if q > .95 else None, lift=26 * abs(math.sin(t * 9)) * (q < .98), lean=-6); burst2(img, t, b, "BIG!", 720, 620, YEL, .5, 130, DEEP); burst2(img, t, br, "BROWN!", 720, 620, (226, 160, 100), .6, 120, DEEP)
        draw_chick(img, t, 905, 1240, .85, wing=t > wi(th, 0, 6), hop=hop_arc(t, [wi(th, 0, 6)], .4, 50))
    elif r == 1:
        e, lk, m = wi(th, 1, 0), wi(th, 1, 3), wi(th, 1, 5); op = t > e; see = t > lk; shadow(img, 640, 1200, 580); on_box(img, "open" if op else "closed", 640, 1200, 1.04 + .05 * pulse(t, [e], .3)); draw_pip(img, t, 195 + 40 * _sm((t - e) / .4), G0, 1.05, expr="worry" if op and not see else None, flip_override=20 if not see else 95, lean=-9 if op else 0, joy=t > m); draw_chick(img, t, 965, 1245, .85, wing=see)
        burst2(img, t, e + .06, "EMPTY!", 650, 560, WHITE, 1.0, 120, DEEP); p = pop_in(t, lk + .1, .4)
        if p > .05:                                       # imagination bubble
            d = ImageDraw.Draw(img); [d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE) for x, y, rr in ((330, 800, 14), (385, 745, 22))]; R = 190 * p; d.ellipse([650 - R * 1.35, 600 - R * .85, 650 + R * 1.35, 600 + R * .85], fill=WHITE); sp = icon(0, 270); sprite_at(img, sp, 650, 590 + 6 * math.sin(t * 5), .95 * p, 5 * math.sin(t * 4)); twinkles(img, t, m, (430, 440, 880, 760), 10, 1.4, 6)
    else:
        h, ins, o = wi(th, 2, 0), wi(th, 2, 1), wi(th, 2, 5); land = ins + .15; q = max(0, min(1, (t - h + .05) / (land - h + .05))); inb = t >= land; sq = pulse(t, [land], .3)
        if not inb: shadow(img, 620, 1210, 580); on_box(img, "back", 620, 1210, 1.06); draw_pip(img, t, 170 + 450 * q, G0 - 165 * q, 1.05, flip_override=110, lift=330 * math.sin(math.pi * q), lean=-14 * math.sin(math.pi * q), mouth=True, no_shadow=True); on_box(img, "front", 620, 1210, 1.06); draw_chick(img, t, 965, 1250, .9, wing=True)
        else:
            cq = _sm((t - land - .1) / .4); ch = 40 * abs(math.sin(t * 6)) * (cq < 1); up = t > o - .1; in_box(img, t, 620, 1210, 1.06 + .03 * sq, 1.05, [("c", 185, .95, 6 + ch)] if cq >= 1 else (), dx=-50, flip_override=100 if up else 40, joy=t > o + .1)
            if cq < 1: draw_chick(img, t, lerp((965, 0), (805, 0), cq)[0], 1250 - 326 * cq, .95, wing=True, hop=170 * math.sin(math.pi * cq), no_shadow=True)
            if up: z = pop_in(t, o - .1, .35); sprite_at(img, spoon(), 235, 860 + 10 * math.sin(t * 8), .95 * z, -18 + 12 * math.sin(t * 8)); burst2(img, t, o, "OAR!", 640, 520, ORANGE, .9, 140, DEEP); twinkles(img, t, o, (110, 600, 370, 1000), 7, 1.0, 2)
        burst2(img, t, h, "HOP!", 280, 560, LEAF, .55, 130, DEEP)
    return img
def scene_boat(t):
    th = "boat"; r = role_at(t, th)
    if r < 3: img = boat_a(t, r)
    else:
        a = lt(th, 3); q = (t - a) / .5; img = wipe(boat_a(t, 2) if q < 1 else None, sea(t, joy=t > wi(th, 3, 6)), q, 620, 900)
        for k in (2, 3, 6): splash_up(img, t, wi(th, 3, k), (300, 800, 540)[k % 3], 1160, 16, k)
        burst2(img, t, wi(th, 3, 2), "SPLASH!", 330, 640, AQUA, .8, 130, DEEP)
    label(img, t, th, r); return img
def castle_a(t, r):
    th = "castle"
    if r < 2: img = room(1).copy()
    if r == 0:
        a, b = wi(th, 0, 0), wi(th, 0, 4); q = _sm((t - a) / (b - a + .2)); sp = cached_scaled("tb", tallbox, (0,), .9); shadow(img, 640, 1210, 420 + 200 * (1 - q)); lift = 120 * math.sin(math.pi * q); paste_rot(img, sp, 620 + 20 * q, 1215 + 175 * (1 - q) - lift * .3, -90 * (1 - q)); sq = t > b + .15
        draw_pip(img, t, 190 + 50 * q, G0, 1.05, flip_override=95 if not sq else 120, lean=-14 * (1 - q) - 4, joy=sq, lift=hop_arc(t, [wi(th, 0, 6)], .4, 70)); draw_bunny(img, t, 965, 1245, .95, arms="up" if sq else "down", hop=hop_arc(t, [wi(th, 0, 6)], .4, 50)); burst2(img, t, a, "PUSH!", 300, 580, PINK, .6, 120, DEEP); burst2(img, t, wi(th, 0, 6), "SO TALL!", 640, 440, YEL, .9, 110, DEEP)
    elif r == 1:
        bt = bricks_t(); n = sum(t >= s for s in bt); shadow(img, 560, 1215, 460); sp = cached_scaled("tb", tallbox, (n,), .98); comp(img, sp, 560 - sp.width / 2, 1220 - sp.height); rowy = 1215 - (60 + n * 100); last = max([s for s in bt if s <= t] or [bt[0]]); sw = math.sin((t - last) * 13)
        hx, hy = pip_tip(img, t, 200, G0, 1.05, 60 + 11 * n, 1, joy=n == 6, lift=max(0, n - 2) * 34); draw_bunny(img, t, 930, 1240, 1.0, arms="hold"); sprite_at(img, pot(), 930, 1165, .85); sprite_at(img, brush(), hx + 55 + 26 * sw, hy - 40, .8, 72 + 14 * sw)
        for k, s in enumerate(bt):
            if s <= t < s + .4: d = ImageDraw.Draw(img); qq = (t - s) / .4; [d.ellipse([560 + 230 * math.cos(j * 1.05) * qq * 1.3 - 12, 1150 - k * 104 + 90 * math.sin(j * 1.05) * qq - 12, 560 + 230 * math.cos(j * 1.05) * qq * 1.3 + 12, 1150 - k * 104 + 90 * math.sin(j * 1.05) * qq + 12], fill=BRK[(j + k) % 4]) for j in range(6)]
        twinkles(img, t, bt[-1], (330, 480, 800, 1100), 10, 1.0, 3)
    elif r == 2:
        lf, pp, th_ = wi(th, 2, 0), wi(th, 2, 4), wi(th, 2, 6); img = brickwall().copy(); q = .42 * ease_back(min(1, max(0, (t - lf) / .5))) + .58 * _sm((t - pp) / .45); boo = t > th_ - .05; x0, y0, x1, y1 = 270, 470, 810, 1200
        lay = Image.new("RGBA", (x1 - x0, y1 - y0), (92, 60, 52, 255)); glows(lay, [(270, 420, 420, (255, 200, 120), 130)]); big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rise = _sm((t - pp) / .4); draw_chick(big, t, 660 + 15 * rise, y1 + 70 - 60 * rise, 1.25, wing=boo, no_shadow=True); draw_pip(big, t, 510 - 25 * rise, y1 + 230 - 160 * rise, 1.5, no_shadow=True, joy=False, flip_override=100 if boo else 20, bob_amp=14); lay.alpha_composite(big.crop((x0, y0, x1, y1))); img.alpha_composite(lay, (x0, y0)); d = ImageDraw.Draw(img); d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], outline=CB_D, width=14)
        c = math.cos(math.pi * .92 * q); h = (y1 - y0) * c                          # flap hinged at the top edge
        if h > 0: s = .10 * (1 - c); d.polygon([(x0, y0), (x1, y0), (x1 + 540 * s, y0 + h), (x0 - 540 * s, y0 + h)], fill=blend(CB_D, CB_L, c)); d.line([(x0 - 540 * s, y0 + h), (x1 + 540 * s, y0 + h)], fill=CB_D, width=12); outlined(d, (540, y0 + h * .55), "?", font(max(10, int(260 * c)), True), YEL, stroke=DEEP, sw=12, anchor="mm") if c > .5 else None
        else: d.polygon([(x0, y0), (x1, y0), (x1 + 26, max(418, y0 + h * .1)), (x0 - 26, max(418, y0 + h * .1))], fill=CB_L); d.line([(x0, y0), (x1, y0)], fill=CB_D, width=8)
        burst2(img, t, th_, "PEEKABOO!", 540, 560, YEL, 1.0, 130, DEEP); twinkles(img, t, th_, (100, 480, 980, 1150), 10, 1.0, 8)
    return img
@functools.lru_cache(None)
def brickwall():
    img = Image.new("RGBA", (W, H), CB + (255,)); d = ImageDraw.Draw(img)
    for r in range(18):
        for c in range(-1, 7): x = c * 190 + 95 * (r % 2); d.rounded_rectangle([x + 8, r * 110 + 8, x + 182, r * 110 + 102], 16, fill=BRK[(r * 3 + c) % 4])
    return img
def flag(img, t, x, y, col): d = ImageDraw.Draw(img); d.polygon([(x, y)] + [(x + 14 * j, y + 14 * math.sin(t * 7 - j * .7) * j / 10 + 5 * j) for j in range(1, 11)] + [(x + 14 * j, y + 100 + 14 * math.sin(t * 7 - j * .7) * j / 10 - 5 * j) for j in range(10, 0, -1)] + [(x, y + 100)], fill=col)
def scene_castle(t):
    th = "castle"; r = role_at(t, th)
    if r < 3: img = castle_a(t, r)
    else:
        a = lt(th, 3); q = (t - a) / .5; k, c, qn, tw = wi(th, 3, 0), wi(th, 3, 2), wi(th, 3, 3), wi(th, 3, 5); B = castle_bg().copy(); flag(B, t, 160, 446, RED); flag(B, t, 930, 446, (90, 120, 230)); y = hop_arc(t, [k, c], .4, 50); g = 1075
        ret, tilt = draw_pip(B, t, 420, g, 1.12, flip_override=wave_flip(t) if t > c else 70, joy=t > c, lift=y, bob_amp=10, no_shadow=True); z = pop_in(t, k, .35); cx, cy = pip_pt(420, g, 1.12, ret, tilt, 190, 34); sprite_at(B, crown(0), cx, cy - 30 - 160 * (1 - min(1, z)), 1.1 * max(.1, min(1.15, z)), tilt) if z > .05 else None
        h2 = hop_arc(t, [qn, tw], .4, 60); draw_chick(B, t, 700, g - 40, 1.35, wing=t > qn, hop=h2, no_shadow=True); z = pop_in(t, qn, .35); sprite_at(B, crown(1), 692, g - 315 - h2 - 120 * (1 - min(1, z)), .72 * max(.1, min(1.15, z)), 6) if z > .05 else None
        B.alpha_composite(castle_bg().crop((240, 990, 840, 1300)), (240, 990)) if 0 else B.paste(castle_front(), (240, 984), castle_front()); draw_bunny(B, t, 160, 1330 - 0, .85, arms="up", hop=hop_arc(t, [k, c, qn], .4, 40)) if 0 else None
        img = wipe(castle_a(t, 2) if q < 1 else None, B, q, 540, 850); burst2(img, t, k, "KING!", 420, 560, YEL, .7, 120, DEEP); burst2(img, t, qn, "QUEEN!", 690, 600, PINK, .8, 120, DEEP); confetti(img, t, c, 2.0, 30, 6, 480)
    label(img, t, th, r); return img
@functools.lru_cache(None)
def castle_front():                                        # front wall + battlements only (friends stand behind it)
    m = Image.new("L", (600, 306), 0); d = ImageDraw.Draw(m); d.rectangle([0, 56, 600, 306], fill=255); n = 5; st = 600 / (n - .36); [d.rectangle([k * st, 0, min(600, k * st + st * .64), 60], fill=255) for k in range(n)]; im = castle_bg().crop((240, 984, 840, 1290)); im.putalpha(m); return im
def car_at(img, t, x, g, k, wheels=4, spin=0, c=0, driver="p", wt=None, sway=0, joy=False):
    """g = ground under the near wheels."""
    top = g - 480 * k; X = lambda v: x + (v - 400) * k; jig = 3 * math.sin(t * 40) * sway; top += jig
    def wh(i, wx, wy, s):
        if i >= wheels: return
        z = 1 if wt is None else pop_in(t, wt[i], .35); sp = plate(i); s2 = s * k * min(1.15, z)
        if z > .05: sprite_at(img, sp, X(wx), g - 90 * k - (480 - 390 - wy) * 0 + (wy - 390) * k, s2, -spin)
    shadow(img, x, g, 700 * k); wh(2, 390, 398, .8); wh(3, 730, 398, .8); sp = cached_scaled("car", car, ("back", c), k); comp(img, sp, x - sp.width / 2, top)
    if driver == "p": ret = draw_pip(img, t, X(300), top + 330 * k, .92 * k / .9, flip_override=40, no_shadow=True, joy=joy, bob_amp=8, sway=3)
    elif driver == "b": draw_bunny(img, t, X(300), top + 330 * k, 1.05 * k / .9, no_shadow=True, arms="hold", hop=6 * abs(math.sin(t * 8)))
    if driver == "p": draw_chick(img, t, X(452), top + 196 * k, .8 * k / .9, wing=True, no_shadow=True, hop=8 * abs(math.sin(t * 7)))
    sp = cached_scaled("car", car, ("front", c), k); comp(img, sp, x - sp.width / 2, top); wh(0, 200, 390, 1.0); wh(1, 580, 390, 1.0)
def car_pos(t):                                            # scrolled distance: starts on "off", fast, then slow
    a, b, s = wi("car", 2, 2), wi("car", 3, 3), wi("car", 3, 5) - .05; v = lambda u: 0 if u < a else 700 * min(1, (u - a) / .5) + (900 if b <= u < s else 0) if u < s else max(150, 1600 - 3600 * (u - s)); return sum(v(a + j * .02) * .02 for j in range(int(max(0, t - a) / .02))) if t > a else 0
def road(t, r):
    img = road_sky().copy(); d = ImageDraw.Draw(img); p = car_pos(t)
    for k in range(3): cloud(d, (k * 420 + 140 - p * .06) % 1260 - 90, 490 + 60 * (k % 2), .9)
    for k in range(4): x = (k * 460 - p * .2) % 1840 - 400; d.ellipse([x, 860, x + 620, 1300], fill=((140, 212, 130), (120, 200, 124))[k % 2])
    d.rectangle([0, 1040, W, H], fill=(126, 202, 110))
    for k in range(5): x = (k * 330 - p * .55) % 1650 - 200; tree(d, x, 1068, .95, ((70, 170, 100), (90, 184, 96))[k % 2])
    d.rectangle([0, 1100, W, 1560], fill=(96, 104, 130)); d.rectangle([0, 1100, W, 1112], fill=WHITE); d.rectangle([0, 1548, W, 1560], fill=WHITE)
    for k in range(6): x = (k * 260 - p) % 1560 - 220; d.rounded_rectangle([x, 1222, x + 140, 1238], 8, fill=YEL)
    return img, p
def car_a(t, r):
    th = "car"; img = room(2).copy()
    if r == 0:
        pl, w1, w2 = wi(th, 0, 0), wi(th, 0, 3), wi(th, 0, 5); shadow(img, 660, 1200, 560); on_box(img, "open", 660, 1200, .92); draw_pip(img, t, 215, G0, 1.05, flip_override=100 + 20 * math.sin(t * 9), joy=t > w2); draw_bunny(img, t, 975, 1240, .95, arms="up"); d = ImageDraw.Draw(img)
        for k in range(4):                                # plates juggle round in a ring
            a = k * math.pi / 2 + 3.2 * (t - pl); z = pop_in(t, pl + .1 * k, .35)
            if z > .05: sprite_at(img, plate(k), 540 + 270 * math.cos(a), 640 + 125 * math.sin(a), .95 * z, -t * 260 % 360)
        burst2(img, t, w1, "ROUND!", 540, 640, YEL, .4, 110, DEEP); burst2(img, t, w2, "ROUND!", 540, 640, PINK, .7, 120, DEEP)
    else:
        ts = wheels_t(); n = sum(t >= s for s in ts); up = 16 * _sm((t - ts[0]) / .3); car_at(img, t, 480, 1215, 1.0, 4, 60 * (t - ts[0]) if t > ts[0] else 0, wt=ts, joy=n == 4)
        draw_bunny(img, t, 985, 1255, .9, arms="up" if n == 4 else "down", hop=hop_arc(t, ts, .3, 35)); [badge(img, t, s, 300 + 160 * k, 500, k + 1, CONF_COLS[k]) for k, s in enumerate(ts)]; twinkles(img, t, ts[-1], (120, 560, 940, 1150), 10, 1.2, 5)
    return img
def scene_car(t):
    th = "car"; r = role_at(t, th)
    if r < 2: img = car_a(t, r)
    else:
        B, p = road(t, r); a = lt(th, 2); rd, st, go = wi(th, 2, 0), wi(th, 2, 1), wi(th, 2, 2); sl = wi(th, 3, 5) - .05; spin = p * .55 % 360; mv = 1 if t > go else .25; d = ImageDraw.Draw(B)
        if r == 2:
            for j in range(8): [d.rectangle([905 - p + 36 * i, 1112 + 54 * j, 941 - p + 36 * i, 1166 + 54 * j], fill=WHITE if (i + j) % 2 else INK) for i in range(2)] if 905 - p > -100 else None
            car_at(B, t, 440 + 30 * _sm((t - go) / .4), 1225, .92, spin=spin, sway=mv, joy=t > go); d = ImageDraw.Draw(B)
            if t < go + .9:
                yy = 440; ox = 480 * _sm((t - go - .5) / .4); d.rounded_rectangle([700 + ox, yy, 1000 + ox, yy + 122], 40, fill=(60, 66, 96)); lit = 0 if t < st else 1 if t < go else 2
                for k, c in enumerate(((255, 80, 80), YEL, (80, 230, 110))): x = 755 + 95 * k + ox; on = lit == k and t > rd - .05; d.ellipse([x - 38, yy + 23, x + 38, yy + 99], fill=c if on else darker(c, 130)); d.ellipse([x - 18, yy + 32, x + 2, yy + 52], fill=WHITE) if on else None
            puffs(B, t, [(go + .12 * j, 110 - 20 * j, 1170) for j in range(6)], .8, .9, (-160, -60)); burst2(B, t, go, "GO!", 330, 520, LEAF, .9, 170, DEEP)
        else:
            bq = _sm((t - lt(th, 3)) / .8); fast = t < sl; bx = 1500 - 700 * bq + (60 * math.sin(t * 2.2)); car_at(B, t, bx, 1160, .62, spin=spin, c=1, driver="b", sway=1); car_at(B, t, 370 + 40 * math.sin(t * 1.7), 1238, .92, spin=spin, sway=1 if fast else .2, joy=not fast)
            if fast and t > wi(th, 3, 3) - .05: d = ImageDraw.Draw(B); [d.line([((j * 211 - t * 2600) % 1300 - 150, 470 + 77 * j), ((j * 211 - t * 2600) % 1300 + 60, 470 + 77 * j)], fill=WHITE, width=8) for j in range(9)]
            for k in (0, 1): sound_bubble(B, t, wi(th, 3, k), "BEEP!", 640 + 130 * k, 640 - 60 * k, RED, .5, 80)
            burst2(B, t, wi(th, 3, 3), "FAST!", 480, 560, ORANGE, .6, 150, DEEP); burst2(B, t, sl + .05, "slow...", 480, 560, AQUA, 1.2, 120, DEEP)
            if t > sl: x = -120 + 420 * (t - sl); sprite_at(B, snail(), x, 1245, 1.0, 3 * math.sin(t * 9)); hearts_up(B, t, sl + .4, x, 1180, 1.2, 4, 3)
        q = (t - a) / .5; img = wipe(car_a(t, 1) if q < 1 else None, B, q, 520, 900) if r == 2 else B
    label(img, t, th, r); return img
def lit_at(t): return [1, 2, 4, 8, 5, 10, 15, 3][int(t * 6) % 8]
def robot_a(t, r):
    th = "robot"; img = room(3).copy()
    if r == 0:
        tp, bl = wi(th, 0, 2), wi(th, 0, 5); q1 = _sm((t - lt(th, 0)) / (tp - lt(th, 0))) ** 2; q2 = _sm((t - bl + .35) / .35); on = t > bl; s = 1.35; g = 1235
        shadow(img, 540, g, 380); im = Image.new("RGBA", (500, 640), (0, 0, 0, 0)); im.alpha_composite(pip_sprite(60 if on else 20, singing(t), False, on), (60, 180)); paste_rot(img, im, 540, g + 28 * s, 3 * math.sin(math.pi * beat_info(t)[0]) if on else 0, s)
        if q2 > 0: paste_rot(img, robo("body", 0), 540 - 760 * (1 - q2), g + 28 * s, 3 * math.sin(math.pi * beat_info(t)[0]) if on else 0, s)
        paste_rot(img, robo("head", 0), 540, g + 28 * s - 700 * (1 - q1) + 14 * pulse(t, [tp], .2), 3 * math.sin(math.pi * beat_info(t)[0]) if on else 0, s)
        burst2(img, t, tp, "TOP!", 230, 560, YEL, .6, 130, DEEP); burst2(img, t, bl, "BELOW!", 540, 470, PINK, .8, 120, DEEP); draw_chick(img, t, 130, 1245, .9, wing=on, hop=hop_arc(t, [tp, bl], .35, 50)); draw_bunny(img, t, 960, 1245, .95, arms="up" if on else "down", hop=hop_arc(t, [bl], .35, 50))
    else:
        b = wi(th, 1, 1); g3 = wi(th, 1, 5); dk = Image.new("RGBA", (W, H), (30, 24, 90, int(110 * _sm((t - lt(th, 1)) / .4)))); img.alpha_composite(dk); lit = lit_at(t); cols = [(255, 90, 90), (255, 200, 40), (90, 230, 110), (90, 165, 255)]
        for k in range(4):                                # coloured light beams
            a = -math.pi / 2 + .75 * math.sin(t * 1.8 + k * 1.6); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([(540, 1000)] + [(540 + 1100 * math.cos(a + da), 1000 + 1100 * math.sin(a + da)) for da in (-.13, .13)], fill=cols[k] + (90,)); img.alpha_composite(lay)
        draw_chick(img, t, 130, 1245, .95, wing=lit % 2 == 1); draw_bunny(img, t, 965, 1245, 1.0, arms="up" if lit & 2 else "down"); draw_robo(img, t, 540, 1235, 1.35, flip=60 + 50 * (int(t * 4) % 2), lit=lit if t < g3 else 15, joy=t > g3, ang=4 * math.sin(math.pi * beat_info(t)[0])); glows(img, [(540, 640, 170, (255, 240, 130), 150 if lit & 1 else 40)]); twinkles(img, t, g3, (100, 480, 980, 1100), 12, 1.2, 9)
        burst2(img, t, b, "BLINK!", 220, 560, YEL, .6, 120, DEEP); burst2(img, t, g3, "GLOW!", 830, 560, AQUA, .8, 130, DEEP)
    return img
def city(t, r):
    img = city_bg().copy(); d = ImageDraw.Draw(img); twinkle_field(img, t, .6); d = ImageDraw.Draw(img); gear(d, 130, 560, 80, t * 1.2, AQUA); gear(d, 950, 600, 95, -t, PINK); th = "robot"
    if r == 2:
        st = stomps(); k = sum(t >= s for s in st); hp = max([90 * math.sin(math.pi * min(1, max(0, (t - s + .26) / .26))) for s in st]); ang = 8 * (1 if k % 2 else -1); draw_robo(img, t, 540, 1235, 1.4, flip=40 + 60 * (k % 2), lit=lit_at(t), lift=hp, ang=ang * (1 if hp > 5 else .5))
        for s in st:
            if s <= t < s + .35: q = (t - s) / .35; d = ImageDraw.Draw(img); [d.arc([540 - 260 * (1 + q) , 1190 - 20 * q, 540 + 260 * (1 + q), 1270 + 30 * q], a0, a0 + 60, fill=YEL, width=12) for a0 in (150, 330)]; dy = int(16 * math.sin(math.pi * q) * (1 - q)); img = ImageChops.offset(img, 0, dy) if dy else img
        burst2(img, t, st[2], "STOMP!", 800, 520, ORANGE, .7, 130, DEEP)
    else:
        bp, by, cm, pl = wi(th, 3, 0), wi(th, 3, 1), wi(th, 3, 4), wi(th, 3, 6); hp = hop_arc(t, [pl], .4, 70); draw_robo(img, t, 540, 1235, 1.2, flip=wave_flip(t) if t > by else 40, lit=lit_at(t), lift=hp, joy=t > pl, ang=5 * math.sin(math.pi * beat_info(t)[0]))
        q = _sm((t - bp) / .5); bx = -160 + 330 * q; cx = 1240 - 330 * q; draw_bunny(img, t, bx, 1250, 1.05, arms="up" if t > cm else "down", hop=hp); draw_chick(img, t, cx, 1250, 1.25, wing=t > cm, hop=hp)
        for x, y, w in ((bx, 1185 - hp, 190), (cx, 1222 - hp, 180)): sp = cached_scaled("rb", robo, ("body", lit_at(t + x * .001)), .62); comp(img, sp, x - sp.width / 2, y - 390)
        sound_bubble(img, t, bp, "BEEP", 330, 560, RED, .9, 100); sound_bubble(img, t, by, "BOOP!", 760, 600, BLUE, .9, 100); hearts_up(img, t, pl, 540, 700, 1.4, 8, 5); burst2(img, t, pl, "PLAY!", 540, 480, YEL, .9, 130, DEEP)
    return img
def scene_robot(t):
    th = "robot"; r = role_at(t, th)
    if r < 2: img = robot_a(t, r)
    else: q = (t - lt(th, 2)) / .5; img = city(t, r); img = wipe(robot_a(t, 1), img, q, 540, 900) if q < 1 else img
    label(img, t, th, r); return img
def scene_outro(t):
    end_t = 21 * BAR; end = t >= end_t; b = lt("outro", 1); img = room(4).copy(); f = wi("outro", 0, 4); y = hop_arc(t, [wi("outro", 0, 0), wi("outro", 0, 2), f, wi("outro", 0, 6)], .35, 50)
    if t < b:
        q = [ease_back(min(1, max(0, (t - wi("outro", 0, k)) / .35))) for k in (0, 2, 4)]; shadow(img, 540, 1225, 700); on_box(img, "back", 540, 1225, 1.35); g = 1225
        draw_bunny(img, t, 345, g - 245 + 330 * (1 - q[1]), 1.2, arms="up", hop=y, no_shadow=True) if q[1] > 0 else None; draw_chick(img, t, 750, g - 250 + 240 * (1 - q[2]), 1.3, wing=True, hop=y, no_shadow=True) if q[2] > 0 else None; draw_pip(img, t, 545, g - 200 + 300 * (1 - q[0]), 1.2, flip_override=125 if wave_flip(t) > 90 else 98, joy=t > f, lift=y * .6, no_shadow=True) if q[0] > 0 else None
        on_box(img, "front", 540, 1225, 1.35); hearts_up(img, t, f, 540, 720, 1.5, 9, 4); headline(img, "ONE OLD BOX!", "And lots of friends", PINK, 1); draw_strip(img, t, "all"); return img
    glows(img, [(540, 800, 620, (255, 240, 170), 170)]); up = t > wi("outro", 1, 6); hy = hop_arc(t, [wi("outro", 1, 6), 20.4 * BAR, 21 * BAR], .4, 60); d = ImageDraw.Draw(img); ks = [wi("outro", 1, k) for k in (0, 2, 4, 6)]
    if not end:
        for k in range(4):                                # ideas float out of the box
            q = min(1, max(0, (t - ks[k]) / .6))
            if q <= 0: continue
            tx, ty = ((120, 800), (235, 560), (850, 550), (965, 800))[k]; x, yy = lerp((540, 900), (tx, ty), _sm(q)); yy += 14 * math.sin(t * 3 + k) - 120 * math.sin(math.pi * q); sprite_at(img, icon(k, 150 if k == 2 else 200), x, yy, .35 + .65 * ease_back(q), 6 * math.sin(t * 3 + k))
        in_box(img, t, 540, 1225, 1.3, 1.25, [("b", -205, 1.15, 1 + hy), ("c", 215, 1.2, 1 + hy)], flip_override=125 if wave_flip(t) > 90 else 98, joy=up and not end, lift=hy * .5)
        headline(img, "WHAT ELSE?", "What can YOUR box be?", YEL, 1); draw_strip(img, t, "all")
    else:
        in_box(img, t, 540, 1225, 1.3, 1.25, [("b", -205, 1.15, 1 + hy), ("c", 215, 1.2, 1 + hy)], flip_override=125 if wave_flip(t) > 90 else 98, joy=up and not end, lift=hy * .5)
        d = ImageDraw.Draw(img); z = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "See you soon!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1400), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1495), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    confetti(img, t, ks[3], 2.4, 30, 8, 440); confetti(img, t, end_t, 2.6, 28, 5, 420); return img

SCENE_FN = {"intro": scene_intro, "boat": scene_boat, "castle": scene_castle, "car": scene_car, "robot": scene_robot, "outro": scene_outro}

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

