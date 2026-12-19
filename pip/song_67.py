"""Sing with Pip #67 — "Christmas Lights! Count with Pip!" — original COUNTING song: on a snowy Christmas-week night
Pip plugs in the Christmas lights on his house and counts every bulb from 1 to 10 as it switches on, by colour.
V1 RED ROOF (plug goes into the garden socket: PLUG! + an electric spark runs up the wire; red bulbs 1-2-3 light along
   the roof edge one by one),
V2 GREEN WINDOW (close-up: a green wire draws itself round the window, bulbs 4-5-6, the snowy sill glows green, the
   little Christmas tree inside lights up and Bunny waves from the window),
V3 BLUE FRONT DOOR (blue wire arch over the door, bulbs 7-8-9, the night sky brightens to a soft blue, Chicky hops
   onto the doorstep),
V4 GOLDEN STAR (Pip lifts a golden star, it flies to the top of the garden pine, lights up as number 10 with rays
   "near and far", then the whole LIGHT COUNT strip flashes 1-10).
Refrain line 4 every verse: "Twinkle, twinkle, count with me!" (that verse's bulbs twinkle + running total burst).
NEW LIGHT COUNT strip (10 bulbs at the top that switch on in their colours with numbers) + top label per verse.
Original rhyme, original tune (A major, 72 BPM "fairy-light chiptune bounce": pulse-wave arpeggios, triangle bass,
noise hats, soft kick + claps 2+4, warm square pad, FM bell answer licks, a rising pulse "blip" per number counted,
electric zap SFX). Verses I-iii-IV/V-I (A-C#m-D/E-A), intro D-E, outro D-E-A.
Intro hook = the dark house: ZAP! all ten lights blink on in the first second, hook text "How many lights?".
Pip's sprite is identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

W, H, FPS = 1080, 1920, 30
BPM = 72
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
RED = (238, 58, 58)
BLUE = (70, 140, 240)
GREEN = (55, 170, 90)
INK = (55, 35, 60)
WHITE = (255, 255, 255)
ICE = (120, 200, 255)
MINT = (80, 205, 165)
WARM = (255, 196, 90)
WOOD = (176, 116, 66)
SNOW = (246, 250, 255)
LAV = (175, 150, 255)
LEAF = (90, 200, 90)
PURP = (160, 90, 220)
NIGHT = (24, 30, 78)
BROWN = (150, 96, 58)
THEMES = ["red", "green", "blue", "gold"]
BULB_ON = {"red": (255, 70, 70), "green": (70, 230, 110), "blue": (80, 170, 255), "gold": (255, 210, 50)}
TCOL = {"red": (255, 90, 90), "green": LEAF, "blue": ICE, "gold": YEL}
NUMS = {"red": ["one", "two", "three"], "green": ["four", "five", "six"], "blue": ["seven", "eight", "nine"], "gold": ["ten"]}
BULB_COLS = ["red"] * 3 + ["green"] * 3 + ["blue"] * 3 + ["gold"]

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (A major; line chords A | C#m | D/E | A)
M1 = ["E5", "C#5", "E5", "A5", "E5", "C#5", "A4"]
M2 = ["G#4", "B4", "C#5", "E5", "C#5", "B4", "G#4"]
M3 = ["F#4", "A4", "D5", "F#5", "E5", "B4", "G#4"]
M4 = ["A4", "C#5", "E5", "A5", "G#5", "B5", "A5"]
MO1 = ["D5", "F#5", "A5", "F#5", "E5", "D5", "C#5"]
MO2 = ["B4", "E5", "G#5", "B5", "C#6", "B5", "A5"]
VERSES = [
    ("red", ["Plug the lights in, watch them glow!", "One, two, three, red in a row!", "Shin-ing on the roof for me,", "Twin-kle, twin-kle, count with me!"]),
    ("green", ["Round the win-dow, green lights go,", "Four, five, six, they light the snow!", "Green as an-y Christ-mas tree,", "Twin-kle, twin-kle, count with me!"]),
    ("blue", ["Blue lights round the front door bright,", "Sev-en, eight, nine, shin-ing light!", "Blue as an-y sky can be,", "Twin-kle, twin-kle, count with me!"]),
    ("gold", ["Last of all, a gold-en star,", "Ten! It shines out near and far!", "Ten bright lights for all to see,", "Twin-kle, twin-kle, count with me!"]),
]
OUTRO = ["Red and green and blue and gold,", "Ten bright lights to warm the cold!"]
TITLE_WORDS = ["Christmas", "Lights!", "Count", "with", "Pip!"]

LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", "").replace("~", ""), w.count("-") + w.count("~") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, words=words, mel=mel, theme=theme, role=role))

for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, [M1, M2, M3, M4])):
        add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], MO1, "outro", 0)
add_line(19, OUTRO[1], MO2, "outro", 1)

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

SCENES = [("intro", 0, 2), ("red", 2, 6), ("green", 6, 10), ("blue", 10, 14), ("gold", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
def onsets():
    return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)

def line_of(th, role):
    return next(L for L in LINES if L["theme"] == th and L["role"] == role)

def _key(w): return w.strip(",.!?:\"").lower()

def word_times(th, role, word):
    L = line_of(th, role)
    return [st for (w, n), st in zip(L["words"], L["wt"]) if _key(w) == word]

def wt1(th, role, word, k=0):
    v = word_times(th, role, word)
    return v[k] if len(v) > k else 1e9
def we1(th, role, word, k=0):
    L = line_of(th, role)
    v = [e for (w, n), e in zip(L["words"], L["we"]) if _key(w) == word]
    return v[k] if len(v) > k else 1e9
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / max(1e-6, dur)))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

def bulb_times():
    """time each of the 10 bulbs switches on (its number word)."""
    out = []
    for th in THEMES:
        for w in NUMS[th]: out.append(wt1(th, 1, w))
    return out
def twinkle_times(th): return [wt1(th, 3, "twinkle", 0), wt1(th, 3, "twinkle", 1)]
def plug_t(): return wt1("red", 0, "plug")
def star_fly_t(): return wt1("gold", 0, "golden")
def recap_t(): return line_t("gold", 2)

def sfx_events():
    ev = [(plug_t(), ("plug", 0)), (wt1("red", 0, "glow"), ("zap", 0))]
    for n, st in enumerate(bulb_times()): ev.append((st, ("blip", n)))
    for th in THEMES:
        for k, st in enumerate(twinkle_times(th)): ev.append((st, ("twink", k)))
        ev.append((wt1(th, 3, "me"), ("tada", 0)))
    ev.append((line_t("green", 0), ("wire", 0)))
    ev.append((line_t("blue", 0), ("wire", 1)))
    ev.append((wt1("green", 2, "tree"), ("chime", 0)))
    ev.append((wt1("blue", 2, "sky"), ("chime", 1)))
    ev.append((star_fly_t(), ("rise", 0)))
    ev.append((wt1("gold", 1, "far"), ("chime", 2)))
    a = recap_t()
    for n in range(10): ev.append((a + n * 0.17, ("blip", n)))
    for k, w in enumerate(("red", "green", "blue", "gold")): ev.append((wt1("outro", 0, w), ("ping", k)))
    ev.append((wt1("outro", 1, "cold"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    Q = BAR / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def pulse(m, d=0.2, duty=0.25, roll=0.82):     # band-limited pulse wave (chiptune), soft-rolled harmonics
        t = T(d); f = midi_f(m)
        y = sum((2 / (math.pi * h)) * math.sin(math.pi * h * duty) * np.cos(2 * np.pi * f * h * t) * roll ** h
                for h in range(1, 16) if f * h < 9000)
        return y * np.minimum(1, t / 0.004) * np.clip((d - t) / 0.03, 0, 1) * np.exp(-t * 2.5)
    @functools.lru_cache(None)
    def tri(m, d=0.4):         # triangle bass
        t = T(d); f = midi_f(m)
        y = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * t))
        return y * np.minimum(1, t / 0.006) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def pad(m, d=1.6):         # warm square pad, slow attack
        t = T(d); f = midi_f(m)
        y = sum(np.sin(2 * np.pi * f * h * t * (1 + 0.002 * h)) / h * 0.7 ** h for h in (1, 3, 5, 7))
        return y * np.minimum(1, t / 0.25) * np.clip((d - t) / 0.3, 0, 1)
    @functools.lru_cache(None)
    def bell(m, d=0.8):        # FM bell
        t = T(d); f = midi_f(m)
        mod = 2.2 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 3.5 * t)
        return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.2) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def glock(m, d=0.45):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 70 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def hat(k=0):
        t = T(0.05); return noise_hp(0.05, 2, 60 + k) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def clap(k=0):
        t = T(0.16); y = noise_hp(0.16, 3, 80 + k)
        env = np.exp(-t * 28) + 0.6 * np.exp(-np.maximum(0, t - 0.012) * 40) * (t > 0.012) + 0.4 * np.exp(-np.maximum(0, t - 0.024) * 40) * (t > 0.024)
        return y * env * 0.7
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def slide(d=0.4, f0=500, f1=1400):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    def zap(d=0.45):           # electric zap: descending square chirp + crackle
        t = T(d); f = 1800 * np.exp(-t * 6) + 120
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + noise_hp(d, 2, 33) * 0.4 * (np.sin(t * 180) > 0.3)
        return y * np.exp(-t * 6) * np.minimum(1, t / 0.003)
    def plug():
        t = T(0.12); return (np.sin(2 * np.pi * 700 * t) * 0.6 + noise_hp(0.12, 2, 41) * 0.6) * np.exp(-t * 60)
    def wire_run(d=1.0):       # gentle rising buzz while a wire draws itself
        t = T(d); f = 300 + 500 * (t / d)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
        return y * np.sin(np.pi * t / d) ** 2
    def chimes(st, g=0.03):
        for j, m in enumerate([N["A5"], N["C#6"], N["E6"], N["A6"]]): add(bell(m, 0.9), st + j * 0.07, g)
    def tada(st, g=1.0):
        for j, m in enumerate(("A4", "C#5", "E5", "A5")): add(pulse(N[m], 0.9, 0.5), st + j * 0.05, 0.05 * g)
        add(cymbal(1.2), st, 0.03 * g); chimes(st + 0.15, 0.03 * g)

    CH = {"A": (57, 61, 64), "C#m": (56, 61, 64), "D": (57, 62, 66), "E": (56, 59, 64), "Bm": (59, 62, 66)}
    ROOT = {"A": 33, "C#m": 37, "D": 38, "E": 40, "Bm": 35}
    bars = [["D"], ["E"]] + [["A"], ["C#m"], ["D", "E"], ["A"]] * 4 + [["D"], ["E"], ["A"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            half = BAR / len(chs)
            for ci, ch in enumerate(chs):
                c0 = t0 + ci * half; cv = CH[ch]; r = ROOT[ch]
                # triangle bass: root-root-fifth-octave bounce in quarters
                pat = [r, r + 12, r + 7, r + 12] if len(chs) == 1 else [r, r + 12]
                for k, m in enumerate(pat): add(tri(m + 12, Q * 0.9), c0 + k * Q, 0.20)
                for m in cv: add(pad(m, half + 0.3), c0, 0.022)
                # pulse arpeggio up-up-down in eighths (12.5% duty, chiptune sparkle)
                arp = [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24, cv[2] + 12, cv[1] + 12, cv[0] + 12, cv[2]]
                for k in range(int(8 / len(chs))):
                    add(pulse(arp[k], Q / 2 * 0.9, 0.125), c0 + k * Q / 2, 0.035 if k % 2 == 0 else 0.026)
            if b >= 2:
                add(kick(), t0, 0.16); add(kick(), t0 + 2 * Q, 0.12)
                if role == 1: add(kick(), t0 + 2.5 * Q, 0.07)
                add(clap(0), t0 + Q, 0.13); add(clap(1), t0 + 3 * Q, 0.13)
                for k in range(8): add(hat(k), t0 + k * Q / 2, 0.05 if k % 2 else 0.03)
                if role == 3:
                    for k in range(4): add(glock(N["E6"] + [0, 5, 9, 12][k], 0.4), t0 + k * Q + Q / 2, 0.025)
            # FM bell answer licks after lines 1 and 3
            if role in (0, 2) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[2] + 12, cv[1] + 12, cv[0] + 12] if role == 0 else [cv[0] + 12, cv[1] + 12, cv[2] + 12]
                for j, m in enumerate(lick): add(bell(m, 0.5), t0 + 3 * Q + j * Q / 3, 0.045)
        else:
            for j, m in enumerate((45, 57, 61, 64, 69, 73)): add(pad(m, 2.4), t0 + j * 0.04, 0.05)
            add(cymbal(1.5), t0, 0.035); chimes(t0 + 0.1, 0.035)
    # intro hook: zap + all ten lights blink on (rapid blip run) + title arpeggio
    add(zap(0.4), 0.08, 0.10)
    for k in range(10): add(pulse(N["A5"] + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16][k], 0.08, 0.25), 0.18 + k * 0.05, 0.05)
    add(tri(N["A2"], 0.3), 0.55, 0.25); add(tri(N["E2"], 0.3), 0.8, 0.22)
    for k in range(5):
        add(bell(N["A5"] + [0, 4, 7, 9, 12][k], 0.6), TITLE_T[k] + 0.03, 0.05)
    SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]
    for st, (kind, arg) in sfx_events():
        if kind == "plug": add(plug(), st, 0.35)
        elif kind == "zap": add(zap(0.45), st, 0.07)
        elif kind == "blip":
            add(pulse(N["A5"] + SCALE[arg], 0.18, 0.25), st, 0.06); add(pulse(N["A5"] + SCALE[arg] + 12, 0.12, 0.125), st + 0.06, 0.03)
        elif kind == "twink": add(glock(N["E6"] + 7 * arg, 0.5), st, 0.05)
        elif kind == "wire": add(wire_run(1.0), st, 0.02)
        elif kind == "chime": chimes(st, 0.035)
        elif kind == "rise": add(slide(0.6, 500, 1500), st, 0.03)
        elif kind == "ping": add(bell(N["A5"] + [0, 4, 7, 12][arg], 0.6), st, 0.06)
        elif kind == "tada": tada(st, 1.0 + 0.2 * arg)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(glock(N[m], 0.45), L["syl"][k], 0.10)
    return out

def make_audio(path):
    n = int((DUR + 1.5) * SR)
    out = make_music(n, True)
    out /= np.abs(out).max() * 1.12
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

# ---------------------------------------------------------------- Pip (identical to video #1)
@functools.lru_cache(None)
def pip_sprite(flip=0, mouth=False, blink=False, joy=False, k=1.0):
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        ell(d, s, (cx - 95, 395, cx - 15, 435), fill=ORANGE)
        ell(d, s, (cx + 15, 395, cx + 95, 435), fill=ORANGE)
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
            if blink or joy:
                d.arc([(ex - 20) * s, 120 * s, (ex + 20) * s, 150 * s], 200, 340, fill=NAVY, width=(7 if joy else 6) * s)
            else:
                ell(d, s, (ex - 22, 105, ex + 22, 155), fill=NAVY)
                ell(d, s, (ex - 4, 112, ex + 12, 128), fill="white")
                ell(d, s, (ex - 12, 136, ex - 4, 144), fill="white")
        ell(d, s, (cx - 82, 160, cx - 50, 180), fill=(255, 160, 180))
        ell(d, s, (cx + 50, 160, cx + 82, 180), fill=(255, 160, 180))
        if mouth:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 176)], fill=ORANGE)
            ell(d, s, (cx - 16, 172, cx + 16, 204), fill=(170, 40, 60))
            ell(d, s, (cx - 9, 188, cx + 9, 203), fill=(255, 120, 140))
            poly(d, s, [(cx - 20, 200), (cx + 20, 200), (cx, 214)], fill=ORANGE)
        else:
            poly(d, s, [(cx - 26, 160), (cx + 26, 160), (cx, 192)], fill=ORANGE)
    return aa_layer((int(SW * k), int(SH * k)), lambda d, ss: f(d, int(round(ss * k))))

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

def draw_pip(img, t, cx, ground, scale=1.0, bob_amp=22, sway=5, flip_override=None, lean=0, mouth=None,
             lift=0, joy=False, no_shadow=False, hat=None):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * bob_amp
    tilt = math.sin(math.pi * beat) * sway + lean
    lo = last_onset(t)
    singing = lo is not None and t - lo < 0.16
    flip = 35 if (math.floor(beat) % 2 == 0 and ph < 0.5) else 5
    if flip_override is not None: flip = flip_override
    blink = (t % 3.7) < 0.12
    if not no_shadow: shadow(img, cx, ground, 260 * scale, 1 + (bob - lift) / 300)
    if mouth is not None: singing = mouth
    bottom = ground + 8 + bob - lift
    paste_rot(img, pip_sprite(flip, singing, blink, joy), cx, bottom, tilt, scale)
    if hat:
        x, y = pip_head(cx, bottom, scale, tilt)
        draw_hat(ImageDraw.Draw(img), x, y, scale * 0.95, tilt - 8, hat)
    return bob - lift, tilt

def pip_head(cx, bottom, scale, tilt):
    h = 440 * scale
    dx, dy = 12 * scale, -h / 2 + 44 * scale
    th = math.radians(tilt)
    return cx + dx * math.cos(th) + dy * math.sin(th), bottom - h / 2 - dx * math.sin(th) + dy * math.cos(th)

# ---------------------------------------------------------------- small shapes / fx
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

def draw_hat(d, x, y, s, ang, style):
    pass


# ---------------------------------------------------------------- new characters (original simple designs)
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


# ---------------------------------------------------------------- snow helpers
def snowfall(img, t, amt=1.0, seed=1, y0=420, y1=1240, n=46):
    if amt <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(int(n * amt)):
        x0 = rng.uniform(20, 1060); yy = rng.uniform(0, 1); sp = rng.uniform(40, 90); r = rng.uniform(3, 7)
        y = y0 + (yy * (y1 - y0) + sp * t) % (y1 - y0)
        x = x0 + 18 * math.sin(t * 0.9 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def badge(img, t, st, x, y, num, col):
    p = pop_in(t, st, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(img)
    r = 34 * min(1.2, p)
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    outlined(d, (x, y + 2), str(num), font(max(8, int(46 * min(1.2, p))), True), WHITE, stroke=DEEP, sw=5, anchor="mm")

def pine(d, x, base, s=1.0, col=(40, 120, 90), snow=True):
    d.rectangle([x - 12 * s, base - 50 * s, x + 12 * s, base], fill=(110, 75, 50))
    for k, (wd, y0, y1) in enumerate(((120, -250, -40), (95, -340, -150), (65, -420, -260))):
        d.polygon([(x - wd * s, base + y1 * s), (x + wd * s, base + y1 * s), (x, base + y0 * s)], fill=col)
        if snow:
            d.polygon([(x - wd * 0.42 * s, base + (y0 + (y1 - y0) * 0.42) * s), (x + wd * 0.42 * s, base + (y0 + (y1 - y0) * 0.42) * s), (x, base + y0 * s)], fill=(245, 250, 255))

def snow_ground(d, y, col=(240, 246, 252), seed=1):
    d.rectangle([0, y, W, H], fill=col)
    rng = random.Random(seed)
    for k in range(9):
        x = k * 135 + rng.uniform(-30, 30)
        d.ellipse([x - 110, y - 30, x + 110, y + 40], fill=col)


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

# ---------------------------------------------------------------- Christmas-lights kit (NEW original designs)
STRIP_Y = 300
SKY_TOP, SKY_BOT = (12, 16, 58), (70, 56, 128)

@functools.lru_cache(None)
def bulb_sprite(col, lvl, r):
    """lvl 0 = off .. 4 = fully on.  sprite is (2.4r x 3.6r); attach point (top of cap) at (1.2r, 0.1r)."""
    w, h = int(2.4 * r), int(3.6 * r)
    q = lvl / 4
    on = BULB_ON[col]
    off = blend(on, (70, 72, 96), 0.62)
    body = blend(off, on, q)
    def f(d, s):
        cx, top = 1.2 * r, 0.1 * r
        d.rounded_rectangle([(cx - 0.42 * r) * s, top * s, (cx + 0.42 * r) * s, (top + 0.62 * r) * s], int(0.12 * r * s), fill=(120, 130, 140))
        for k in range(3):
            yy = top + (0.15 + 0.16 * k) * r
            d.line([((cx - 0.42 * r) * s, yy * s), ((cx + 0.42 * r) * s, yy * s)], fill=(85, 92, 104), width=max(1, int(0.06 * r * s)))
        cy = top + 0.62 * r + r
        poly(d, s, [(cx - 0.86 * r, cy + 0.35 * r), (cx + 0.86 * r, cy + 0.35 * r), (cx, cy + 1.75 * r)], fill=body)
        ell(d, s, (cx - r, cy - r, cx + r, cy + r), fill=body)
        hl = blend(body, (255, 255, 255), 0.25 + 0.5 * q)
        ell(d, s, (cx - 0.55 * r, cy - 0.7 * r, cx - 0.12 * r, cy + 0.05 * r), fill=hl)
    return aa_layer((w, h), f, 3)

def bulb_center(x, y, r): return x, y + 0.1 * r + 0.62 * r + r * 1.1

def draw_bulb(img, x, y, r, col, amt, ang=0.0, sc=1.0):
    lvl = int(round(4 * max(0, min(1, amt))))
    rr = max(6, int(round(r * sc)))
    spr = bulb_sprite(col, lvl, rr)
    if abs(ang) > 0.5:
        a = int(round(ang / 2) * 2)
        spr = _rot_cache(col, lvl, rr, a)
    comp(img, spr, x - spr.width / 2, y - 0.1 * rr - (spr.height - int(3.6 * rr)) / 2)

@functools.lru_cache(maxsize=512)
def _rot_cache(col, lvl, rr, a):
    spr = bulb_sprite(col, lvl, rr)
    # rotate around the attach point: pad so the attach point is the centre
    pw, ph = spr.width, spr.height * 2
    pad = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); pad.alpha_composite(spr, (0, ph // 2))
    r2 = pad.rotate(a, resample=Image.BICUBIC, center=(pw / 2, ph / 2 + 0.1 * rr))
    return r2.crop((0, ph // 2 - int(0.6 * rr), pw, ph)).copy() if False else r2.crop((0, ph // 2, pw, ph))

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

def wire_path(pts, sag=26, n=14):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        for i in range(n + (1 if (x1, y1) == pts[-1] else 0)):
            u = i / n
            out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * math.sin(math.pi * u)))
    return out

def draw_wire(img, path, frac=1.0, col=(26, 64, 40), width=6):
    if frac <= 0: return
    k = max(2, int(len(path) * min(1, frac)))
    ImageDraw.Draw(img).line(path[:k], fill=col, width=width, joint="curve")

def spark_along(img, path, q, col=(255, 250, 200)):
    if not (0 <= q <= 1): return
    i = min(len(path) - 1, int(q * (len(path) - 1)))
    x, y = path[i]
    glows(img, [(x, y, 46, (255, 240, 160), 200)])
    d = ImageDraw.Draw(img)
    sparkle4(d, x, y, 26, col); sparkle4(d, x, y, 12, (255, 255, 255))

def star_sprite(lit, r=70):
    return _star_sprite(lit, r)
@functools.lru_cache(None)
def _star_sprite(lit, r):
    w = int(2.4 * r)
    def f(d, s):
        c = w / 2
        col = (255, 214, 60) if lit else (205, 175, 100)
        edge = (230, 150, 20) if lit else (150, 125, 80)
        poly(d, s, star_pts(c, c + 4, r * 1.08, 0.5), fill=edge)
        poly(d, s, star_pts(c, c + 4, r, 0.5), fill=col)
        for k in (-1, 1):
            if lit:
                d.arc([(c + k * 0.28 * r - 0.12 * r) * s, (c - 0.06 * r) * s, (c + k * 0.28 * r + 0.12 * r) * s, (c + 0.16 * r) * s], 200, 340, fill=INK, width=max(2, int(0.07 * r * s)))
            else:
                ell(d, s, (c + k * 0.28 * r - 0.08 * r, c - 0.04 * r, c + k * 0.28 * r + 0.08 * r, c + 0.14 * r), fill=INK)
            ell(d, s, (c + k * 0.45 * r - 0.1 * r, c + 0.18 * r, c + k * 0.45 * r + 0.1 * r, c + 0.3 * r), fill=(255, 150, 160))
        d.arc([(c - 0.16 * r) * s, (c + 0.1 * r) * s, (c + 0.16 * r) * s, (c + 0.36 * r) * s], 20, 160, fill=INK, width=max(2, int(0.06 * r * s)))
    return aa_layer((w, w), f, 3)

def house(d, box, roof_col=(150, 52, 64), wall=(204, 184, 164)):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    d.rectangle([x1 - 150, y0 - 230, x1 - 90, y0 - 60], fill=(120, 70, 60))
    d.rectangle([x1 - 160, y0 - 250, x1 - 80, y0 - 225], fill=SNOW)
    d.rectangle([x0, y0, x1, y1], fill=wall)
    for yy in range(int(y0) + 40, int(y1), 46):
        d.line([(x0, yy), (x1, yy)], fill=darker(wall, 18), width=3)
    apex = (cx, y0 - 290)
    d.polygon([(x0 - 60, y0 + 20), (x1 + 60, y0 + 20), apex], fill=roof_col)
    # snow on the roof
    d.polygon([(x0 - 60, y0 + 20), apex, (x1 + 60, y0 + 20), (x1 + 20, y0 + 4), (cx, apex[1] + 40), (x0 - 20, y0 + 4)], fill=SNOW)
    d.polygon([(x0 - 20, y0 + 4), (cx, apex[1] + 40), (x1 + 20, y0 + 4)], fill=roof_col)
    d.rectangle([x0 - 60, y0 + 14, x1 + 60, y0 + 30], fill=darker(roof_col, 30))

WIDE = dict(house=(230, 790, 720, 1180), win=(262, 850, 422, 1000), door=(520, 920, 650, 1180),
            red=[(300, 818), (475, 818), (650, 818)], green=[(245, 908), (342, 812), (440, 908)],
            blue=[(500, 970), (585, 882), (670, 970)], star=(905, 720), post=(770, 1090), pine=(905, 1180))
ROOF = dict(bulbs=[(200, 852), (460, 852), (720, 852)], post=(600, 1100))
CLOSE = dict(window=dict(bulbs=[(275, 790), (540, 512), (805, 790)], frame=(300, 560, 780, 1000)),
             door=dict(bulbs=[(392, 850), (540, 628), (688, 850)], door=(420, 700, 660, 1170)))

def sky(d, img, horizon=1200, moon=(150, 560), seed=3):
    stars_field(d, 70, (0, 0, W, horizon - 200), seed, 3.4)
    if moon:
        x, y = moon
        d.ellipse([x - 46, y - 46, x + 46, y + 46], fill=(255, 246, 210))
        d.ellipse([x - 22, y - 30, x - 6, y - 14], fill=(240, 228, 190))
        d.ellipse([x + 8, y + 6, x + 26, y + 24], fill=(240, 228, 190))

_BG, _SKY = {}, {}
def bg_img(key):
    if key in _BG: return _BG[key]
    img = vgrad(SKY_TOP, SKY_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)
    skym = Image.new("L", img.size, 0); sd = ImageDraw.Draw(skym)
    if key in ("wide", "garden"):
        sky(d, img, 1150, (150, 560) if key == "wide" else (900, 520))
        sd.rectangle([0, 0, W, 1150], fill=255)
        rng = random.Random(5)
        for k in range(7):                                  # distant snowy hills
            x = k * 180 + rng.uniform(-40, 40)
            d.ellipse([x - 220, 1060 + rng.uniform(-30, 20), x + 220, 1300], fill=(196, 206, 236))
        if key == "garden":
            for k, (x, hw, hh) in enumerate(((120, 90, 150), (330, 70, 120), (860, 80, 140))):   # neighbours' cosy houses
                d.rectangle([x - hw, 1120 - hh, x + hw, 1130], fill=(70, 66, 120))
                d.polygon([(x - hw - 20, 1120 - hh), (x + hw + 20, 1120 - hh), (x, 1120 - hh - 70)], fill=(56, 52, 100))
                d.rectangle([x - 22, 1120 - hh + 30, x + 18, 1120 - hh + 70], fill=(255, 214, 120))
        snow_ground(d, 1150 if key == "wide" else 1120, (238, 244, 252), 2)
        if key == "wide":
            house(d, WIDE["house"])
            x0, y0, x1, y1 = WIDE["win"]
            d.rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], fill=(250, 250, 255))
            d.rectangle([x0, y0, x1, y1], fill=(255, 214, 130))
            d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=(250, 250, 255), width=8)
            d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=(250, 250, 255), width=8)
            x0, y0, x1, y1 = WIDE["door"]
            d.rounded_rectangle([x0, y0, x1, y1 + 20], 60, fill=(196, 56, 66))
            d.rectangle([x0, y1 - 40, x1, y1], fill=(196, 56, 66))
            d.ellipse([x1 - 34, 1060, x1 - 16, 1078], fill=GOLD)
            d.rectangle([x0 - 20, y1 - 6, x1 + 20, y1 + 14], fill=(170, 170, 190))
            px, py = WIDE["post"]
            d.rectangle([px - 10, py - 30, px + 10, 1180], fill=WOOD)
            d.rounded_rectangle([px - 22, py - 30, px + 22, py + 18], 8, fill=(248, 248, 250), outline=(150, 150, 170), width=3)
            d.ellipse([px - 6, py - 14, px - 1, py - 4], fill=(60, 60, 70)); d.ellipse([px + 1, py - 14, px + 6, py - 4], fill=(60, 60, 70))
            pine(d, WIDE["pine"][0], WIDE["pine"][1], 1.0, (36, 110, 80))
        else:
            pine(d, 600, 1170, 1.5, (36, 110, 80))
    elif key == "roof":
        sky(d, img, 700, (150, 560), 11)
        sd.rectangle([0, 0, W, 830], fill=255)
        wall = (214, 194, 172)
        d.rectangle([0, 840, W, 1170], fill=wall)
        for yy in range(880, 1170, 48): d.line([(0, yy), (W, yy)], fill=darker(wall, 18), width=3)
        d.rectangle([90, 930, 350, 1110], fill=(250, 250, 255)); d.rectangle([104, 944, 336, 1096], fill=(255, 214, 130))
        d.line([(220, 944), (220, 1096)], fill=(250, 250, 255), width=10); d.line([(104, 1020), (336, 1020)], fill=(250, 250, 255), width=10)
        d.rectangle([760, 470, 850, 640], fill=(120, 70, 60)); d.rectangle([748, 452, 862, 482], fill=SNOW)
        roof_col = (150, 52, 64)
        d.polygon([(-80, 840), (1160, 840), (540, 450)], fill=roof_col)
        for k in range(1, 6):
            yy = 450 + k * 66; hw = (yy - 450) / 390 * 620
            d.line([(540 - hw, yy), (540 + hw, yy)], fill=darker(roof_col, 22), width=4)
        d.polygon([(-80, 840), (540, 450), (1160, 840), (1100, 840), (540, 500), (-20, 840)], fill=SNOW)
        d.rectangle([0, 826, W, 852], fill=darker(roof_col, 30))
        snow_ground(d, 1170, (238, 244, 252), 8)
        px, py = ROOF["post"]
        d.rectangle([px - 12, py - 30, px + 12, 1190], fill=WOOD)
        d.rounded_rectangle([px - 28, py - 34, px + 28, py + 22], 9, fill=(248, 248, 250), outline=(150, 150, 170), width=3)
        d.ellipse([px - 8, py - 16, px - 2, py - 4], fill=(60, 60, 70)); d.ellipse([px + 2, py - 16, px + 8, py - 4], fill=(60, 60, 70))
    elif key == "window":
        sky(d, img, 600, None, 7)
        sd.rectangle([0, 0, W, 430], fill=255)
        wall = (214, 192, 170)
        d.rectangle([0, 430, W, 1160], fill=wall)
        for yy in range(470, 1160, 50): d.line([(0, yy), (W, yy)], fill=darker(wall, 18), width=3)
        d.rectangle([0, 408, W, 446], fill=(150, 52, 64)); d.rectangle([0, 392, W, 414], fill=SNOW)
        x0, y0, x1, y1 = CLOSE["window"]["frame"]
        d.rectangle([x0 - 22, y0 + 100, x1 + 22, y1 + 10], fill=(250, 250, 255))
        d.pieslice([x0 - 22, y0 - 22, x1 + 22, y0 + 2 * 240 + 22 - 260], 180, 360, fill=(250, 250, 255))
        snow_ground(d, 1160, (238, 244, 252), 4)
    elif key == "door":
        sky(d, img, 640, (920, 560), 9)
        sd.rectangle([0, 0, W, 470], fill=255)
        wall = (196, 184, 222)
        d.rectangle([0, 470, W, 1170], fill=wall)
        for yy in range(510, 1170, 50): d.line([(0, yy), (W, yy)], fill=darker(wall, 16), width=3)
        d.rectangle([0, 448, W, 486], fill=(150, 52, 64)); d.rectangle([0, 432, W, 454], fill=SNOW)
        x0, y0, x1, y1 = CLOSE["door"]["door"]
        cx = (x0 + x1) / 2
        d.rectangle([x0 - 22, y0 + 100, x1 + 22, y1], fill=(250, 250, 255))
        d.pieslice([x0 - 22, y0 - 22, x1 + 22, y0 + 2 * 120 + 22], 180, 360, fill=(250, 250, 255))
        d.rectangle([x0, y0 + 120, x1, y1], fill=(196, 56, 66))
        d.pieslice([x0, y0, x1, y0 + 240], 180, 360, fill=(196, 56, 66))
        for px0, py0, px1, py1 in ((x0 + 30, y0 + 140, cx - 12, y0 + 300), (cx + 12, y0 + 140, x1 - 30, y0 + 300),
                                   (x0 + 30, y0 + 330, cx - 12, y1 - 40), (cx + 12, y0 + 330, x1 - 30, y1 - 40)):
            d.rounded_rectangle([px0, py0, px1, py1], 10, outline=(160, 40, 52), width=6)
        d.ellipse([x1 - 50, 960, x1 - 26, 984], fill=GOLD)
        d.ellipse([cx - 40, y0 + 40, cx + 40, y0 + 120], fill=(255, 214, 130), outline=(250, 250, 255), width=8)
        snow_ground(d, 1170, (238, 244, 252), 6)
        d.rectangle([x0 - 50, 1168, x1 + 50, 1200], fill=(170, 170, 190)); d.rectangle([x0 - 50, 1160, x1 + 50, 1172], fill=SNOW)
        for px in (250, 830):
            d.polygon([(px - 50, 1170), (px + 50, 1170), (px + 38, 1090), (px - 38, 1090)], fill=(176, 90, 60))
            pine(d, px, 1095, 0.55, (36, 110, 80))
    _BG[key] = img; _SKY[key] = skym
    return img

def window_room(img, t, lit_amt):
    """inside of the close-up window: cosy room, little tree, Bunny."""
    x0, y0, x1, y1 = CLOSE["window"]["frame"]
    room = Image.new("RGBA", (x1 - x0, y1 - y0), blend((90, 70, 90), (255, 214, 140), 0.55 + 0.45 * lit_amt) + (255,))
    rd = ImageDraw.Draw(room)
    rd.rectangle([0, room.height - 70, room.width, room.height], fill=(170, 110, 80))
    pine(rd, 140, room.height - 20, 0.62, blend((30, 80, 60), (50, 150, 80), lit_amt), snow=False)
    if lit_amt > 0:
        rng = random.Random(4)
        for k in range(9):
            bx = 140 + rng.uniform(-60, 60) * (1 - (k % 3) * 0.25); by = room.height - 60 - (k // 3) * 70 - rng.uniform(0, 30)
            rr = 9 * min(1, lit_amt * 1.5)
            rd.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=[RED, YEL, PIPC, PINK][k % 4])
        rd.polygon(star_pts(140, room.height - 290, 24 * min(1, lit_amt * 1.5), 0.45), fill=YEL)
    return room

def arch_mask(frame):
    x0, y0, x1, y1 = frame
    m = Image.new("L", (x1 - x0, y1 - y0), 0); md = ImageDraw.Draw(m)
    r = (x1 - x0) / 2
    md.rectangle([0, r, m.width, m.height], fill=255); md.ellipse([0, 0, m.width, 2 * r], fill=255)
    return m

def tw_scale(t, times): return 1 + 0.28 * pulse(t, times, 0.4)

# ---------------------------------------------------------------- LIGHT COUNT strip + label
def strip_x(k): return 108 + k * 96
def draw_strip(img, t, final=False):
    d = ImageDraw.Draw(img)
    pts = [(strip_x(k), STRIP_Y - 28) for k in range(10)]
    d.line(wire_path([(40, STRIP_Y - 36)] + pts + [(1040, STRIP_Y - 36)], 8, 6), fill=(26, 64, 40), width=4)
    bt = bulb_times(); ra = recap_t()
    gl = []
    for k in range(10):
        x = strip_x(k); on = t >= bt[k] or final
        amt = 1.0 if on else 0.0
        sc = 1.0 + 0.35 * (1 - _sm((t - bt[k]) / 0.35)) if on and t - bt[k] < 0.35 else 1.0
        sc *= 1 + 0.3 * pulse(t, [ra + k * 0.17], 0.3)
        if on: gl.append((x, STRIP_Y + 12, 44, BULB_ON[BULB_COLS[k]], 110))
        img2 = img
        draw_bulb(img2, x, STRIP_Y - 28, 22, BULB_COLS[k], amt, 4 * math.sin(t * 2 + k), sc)
        if on:
            outlined(d, (x, STRIP_Y + 18), str(k + 1), font(30, True), WHITE, stroke=DEEP, sw=4, anchor="mm")
    glows(img, gl)

LABEL = {"red": "RED LIGHTS ON THE ROOF", "green": "GREEN WINDOW LIGHTS", "blue": "BLUE FRONT DOOR LIGHTS", "gold": "A GOLDEN STAR ON TOP"}
SUB = {"red": ["Plug them in!", "1, 2, 3!", "Shining on the roof!", "3 lights!"],
       "green": ["Round the window!", "4, 5, 6!", "Green Christmas tree!", "6 lights!"],
       "blue": ["Round the front door!", "7, 8, 9!", "Blue like the sky!", "9 lights!"],
       "gold": ["Up to the treetop!", "Number 10!", "Count them all!", "10 LIGHTS!"]}
def role_at(th, t):
    r = 0
    for k in range(4):
        if t >= line_t(th, k) - 0.25: r = k
    return r

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = LABEL[th]
    f = fit_font(d, txt, int(80 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = role_at(th, t)
    sub = SUB[th][role]
    outlined(d, (540, 186), sub, fit_font(d, sub, 58, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"plug": YEL, "lights": YEL, "glow": YEL, "one": RED, "two": RED, "three": RED, "red": RED, "row": WHITE,
        "shining": YEL, "roof": (255, 120, 120), "twinkle": YEL, "count": PIPC, "me": PINK, "window": LEAF,
        "green": LEAF, "four": LEAF, "five": LEAF, "six": LEAF, "snow": ICE, "christmas": LEAF, "tree": LEAF,
        "blue": ICE, "front": ICE, "door": ICE, "bright": YEL, "seven": ICE, "eight": ICE, "nine": ICE, "light": YEL,
        "sky": ICE, "golden": GOLD, "star": GOLD, "ten": GOLD, "shines": YEL, "near": WHITE, "far": YEL, "gold": GOLD,
        "warm": ORANGE, "cold": ICE, "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), WHITE)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- shared bits
BIG_XY = {"red": (540, 640), "green": (870, 640), "blue": (870, 600)}
def count_fx(img, t, th, pos, r):
    """number badges + big number + twinkles for the bulbs of this verse."""
    base = THEMES.index(th) * 3
    for k, w in enumerate(NUMS[th]):
        st = wt1(th, 1, w)
        x, y = pos[k]
        cx, cy = bulb_center(x, y, r)
        badge(img, t, st, cx, cy + r * 1.9, base + k + 1, BULB_ON[th])
        burst2(img, t, st, str(base + k + 1), *BIG_XY[th], BULB_ON[th], 0.6, 150, DEEP)
        twinkles(img, t, st, (cx - 90, cy - 90, cx + 90, cy + 90), 6, 0.9, 11 + base + k)

def bulbs_row(img, t, th, pos, r, sc_extra=1.0):
    gl = []
    tws = twinkle_times(th)
    for k, w in enumerate(NUMS[th]):
        st = wt1(th, 1, w)
        x, y = pos[k]
        amt = _sm((t - st + 0.04) / 0.12)
        sc = (1 + 0.3 * (1 - _sm((t - st) / 0.35)) if 0 <= t - st < 0.35 else 1.0) * tw_scale(t, tws) * sc_extra
        if amt > 0:
            cx, cy = bulb_center(x, y, r)
            gl.append((cx, cy, r * 3.2 * (1 + 0.15 * math.sin(t * 3 + k)), BULB_ON[th], 150 * amt))
    glows(img, gl)
    for k, w in enumerate(NUMS[th]):
        st = wt1(th, 1, w); x, y = pos[k]
        amt = _sm((t - st + 0.04) / 0.12)
        sc = (1 + 0.3 * (1 - _sm((t - st) / 0.35)) if 0 <= t - st < 0.35 else 1.0) * tw_scale(t, tws) * sc_extra
        draw_bulb(img, x, y, r, th, amt, 5 * math.sin(t * 2.2 + k * 1.3), sc)

def refrain_fx(img, t, th, pos, r):
    tws = twinkle_times(th)
    for k, st in enumerate(tws):
        for j, (x, y) in enumerate(pos):
            cx, cy = bulb_center(x, y, r)
            twinkles(img, t, st, (cx - 110, cy - 110, cx + 110, cy + 110), 5, 0.8, 40 + k * 7 + j)
    tot = {"red": 3, "green": 6, "blue": 9, "gold": 10}[th]
    burst2(img, t, wt1(th, 3, "count"), f"{tot} LIGHTS!", 540, 620, YEL, 1.3, 104, DEEP)

def pip_count_pose(t, th):
    bts = [wt1(th, 1, w) for w in NUMS[th]] + twinkle_times(th)
    joy = any(0 <= t - s < 0.45 for s in bts) or t >= wt1(th, 3, "me")
    return joy, (120 if joy else None)

# ---------------------------------------------------------------- scenes
def wide_lights(img, t, lit, tw=None):
    """lit: dict name -> list of amt for the wide-shot house lights (red/green/blue x3, star)."""
    d = ImageDraw.Draw(img)
    hx0, hy0, hx1, hy1 = WIDE["house"]
    red_path = wire_path([(hx0 - 60, hy0 + 22)] + WIDE["red"] + [(hx1 + 60, hy0 + 22)], 14, 10)
    draw_wire(img, red_path)
    px, py = WIDE["post"]
    d.line([(px, py - 24), (px - 10, py - 120), (hx1 + 50, hy0 + 26)], fill=(26, 64, 40), width=5)
    draw_wire(img, wire_path([(WIDE["win"][0] - 18, WIDE["win"][3])] + WIDE["green"] + [(WIDE["win"][2] + 18, WIDE["win"][3])], 8, 8), 1.0, width=4)
    draw_wire(img, wire_path([(WIDE["door"][0] - 16, WIDE["door"][3] - 40)] + WIDE["blue"] + [(WIDE["door"][2] + 16, WIDE["door"][3] - 40)], 8, 8), 1.0, width=4)
    gl, r = [], 22
    for col in ("red", "green", "blue"):
        for k, (x, y) in enumerate(WIDE[col]):
            a = lit[col][k]
            if a > 0:
                cx, cy = bulb_center(x, y, r); gl.append((cx, cy, 70, BULB_ON[col], 150 * a))
    sa = lit["gold"][0]
    if sa > 0: gl.append((WIDE["star"][0], WIDE["star"][1], 130, (255, 214, 80), 170 * sa))
    glows(img, gl)
    for col in ("red", "green", "blue"):
        for k, (x, y) in enumerate(WIDE[col]):
            sc = tw_scale(t, tw) if tw else 1.0
            draw_bulb(img, x, y, r, col, lit[col][k], 5 * math.sin(t * 2.2 + k), sc)
    if sa > 0:
        spr = star_sprite(True, 50)
        put(img, spr, WIDE["star"][0], WIDE["star"][1], 6 * math.sin(t * 2))

def scene_red(t):
    th = "red"
    img = bg_img("roof").copy()
    pos = ROOF["bulbs"]; px, py = ROOF["post"]
    eave = wire_path([(-30, 846)] + pos + [(1110, 846)], 34, 14)
    feed = [(px, py - 30), (px + 30, 960), (1040, 856)]
    d = ImageDraw.Draw(img)
    d.line(feed, fill=(26, 64, 40), width=6, joint="curve")
    draw_wire(img, eave)
    bulbs_row(img, t, th, pos, 44)
    # plug: from Pip's flipper into the garden socket on "plug"
    pt = plug_t()
    q = _sm((t - pt + 0.35) / 0.35)
    plx, ply = 830 + (px + 46 - 830) * q, 1130 + (py - 6 - 1130) * q
    d = ImageDraw.Draw(img)
    d.line([(plx + 16, ply), (plx + 60, ply + 30), (880, 1150)], fill=(26, 64, 40), width=6)
    d.rounded_rectangle([plx - 22, ply - 15, plx + 18, ply + 15], 6, fill=(240, 240, 245), outline=(120, 120, 140), width=3)
    d.rectangle([plx - 38, ply - 10, plx - 22, ply - 5], fill=(180, 180, 190)); d.rectangle([plx - 38, ply + 5, plx - 22, ply + 10], fill=(180, 180, 190))
    burst2(img, t, pt, "PLUG!", 640, 980, YEL, 0.7, 80, DEEP)
    twinkles(img, t, pt, (px - 70, py - 70, px + 70, py + 70), 6, 0.7, 2)
    # electric spark runs up the wire and along the roof edge on "glow"
    gt = wt1(th, 0, "glow")
    path = wire_path(feed, 0, 8) + list(reversed(eave))
    spark_along(img, path, (t - gt + 0.1) / 1.0)
    count_fx(img, t, th, pos, 44)
    if line_t(th, 2) - 0.1 <= t < line_e(th, 2) + 0.3:
        twinkles(img, t, line_t(th, 2), (60, 480, 1020, 820), 14, 1.8, 6)
    burst2(img, t, wt1(th, 2, "roof"), "ON THE ROOF!", 540, 700, (255, 120, 120), 1.0, 72, DEEP)
    refrain_fx(img, t, th, pos, 44)
    joy, flip = pip_count_pose(t, th)
    if t < pt + 0.3: flip = 60
    pip_std(img, t, 900, GROUND, 0.62, flip=flip, joy=joy)
    draw_label(img, t, th)
    return img

def scene_green(t):
    th = "green"
    img = bg_img("window").copy()
    fr = CLOSE["window"]["frame"]; pos = CLOSE["window"]["bulbs"]
    tree_t = wt1(th, 2, "christmas")
    lit = _sm((t - tree_t) / 0.4)
    room = window_room(img, t, lit)
    # Bunny inside, rises up at the start of line 3 and waves
    bq = _sm((t - line_t(th, 2) + 0.4) / 0.5)
    if bq > 0:
        arms = "up" if (t >= tree_t and int((t - tree_t) * 3) % 2 == 0) else "down"
        spr = bunny_scaled(arms, 0.55)
        room.alpha_composite(spr, (300, int(room.height - 30 - spr.height * bq + 0)))
        if True:
            sm = Image.new("RGBA", room.size, (0, 0, 0, 0)); ImageDraw.Draw(sm).rectangle([0, room.height - 70, room.width, room.height], fill=(170, 110, 80, 255))
            room.alpha_composite(sm)
    m = arch_mask(fr)
    img.paste(room, (fr[0], fr[1]), m)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = fr
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=(250, 250, 255), width=12)
    d.line([(x0, (y0 + y1) / 2 + 40), (x1, (y0 + y1) / 2 + 40)], fill=(250, 250, 255), width=12)
    d.rectangle([x0 - 40, y1, x1 + 40, y1 + 36], fill=(250, 250, 255))
    d.ellipse([x0 - 40, y1 - 18, x1 + 40, y1 + 20], fill=SNOW)
    # green glow on the snowy sill on "snow"
    sg = window_amt(t, wt1(th, 1, "snow"), verse_e(th), 0.4)
    if sg > 0: glows(img, [(540, y1 + 10, 300, (90, 240, 120), 120 * sg)])
    # green wire draws itself round the window during line 1
    path = wire_path([(x0 - 40, y1 - 20)] + pos + [(x1 + 40, y1 - 20)], 30, 14)
    wq = prog(t, line_t(th, 0) - 0.1, line_e(th, 0) - line_t(th, 0))
    draw_wire(img, path, wq)
    if 0 < wq < 1: spark_along(img, path, wq, (190, 255, 200))
    if wq >= 1 or t >= line_t(th, 1): bulbs_row(img, t, th, pos, 40)
    count_fx(img, t, th, pos, 40)
    burst2(img, t, wt1(th, 2, "tree"), "TWINKLY TREE!", 540, 700, LEAF, 1.1, 70, DEEP)
    refrain_fx(img, t, th, pos, 40)
    joy, flip = pip_count_pose(t, th)
    pip_std(img, t, 160, GROUND, 0.62, flip=flip, joy=joy)
    if sg > 0: hearts_up(img, t, wt1(th, 3, "me") , 420, 1000, 1.2, 4, 5, LEAF)
    draw_label(img, t, th)
    return img

def scene_blue(t):
    th = "blue"
    img = bg_img("door").copy()
    sk = window_amt(t, wt1(th, 2, "blue"), line_e(th, 3), 0.5)
    if sk > 0:
        ov = vgrad((90, 160, 240), (160, 210, 255)).convert("RGBA")
        msk = _SKY["door"].point(lambda v: int(v * 0.8 * sk))
        img.paste(ov, (0, 0), msk)
        d = ImageDraw.Draw(img)
        for cxx, cyy in ((180, 280), (880, 290)):
            if sk > 0.3: cloud(d, cxx, cyy + 120, 0.75, (255, 255, 255))
    pos = CLOSE["door"]["bulbs"]; dx0, dy0, dx1, dy1 = CLOSE["door"]["door"]
    path = wire_path([(dx0 - 40, dy0 + 260)] + pos + [(dx1 + 40, dy0 + 260)], 26, 14)
    wq = prog(t, line_t(th, 0) - 0.1, line_e(th, 0) - line_t(th, 0))
    draw_wire(img, path, wq)
    if 0 < wq < 1: spark_along(img, path, wq, (200, 230, 255))
    if wq >= 1 or t >= line_t(th, 1): bulbs_row(img, t, th, pos, 40)
    count_fx(img, t, th, pos, 40)
    burst2(img, t, wt1(th, 2, "sky"), "BLUE SKY!", 540, 560, ICE, 1.1, 80, DEEP)
    # Chicky hops in from the right and onto the doorstep
    a = line_t(th, 0)
    q = _sm((t - a) / 2.2)
    cx = 1180 + (820 - 1180) * q
    hop = abs(math.sin((t - a) * 7)) * 40 * (1 - q) if t > a else 0
    q2 = _sm((t - line_t(th, 2)) / 0.8)
    if q2 > 0:
        cx = 820 + (540 - 820) * q2; hop = 70 * math.sin(math.pi * q2)
    gy = 1235 + (1180 - 1235) * q2
    hop += hop_arc(t, twinkle_times(th), 0.38, 50)
    if t > a: draw_chick(img, t, cx, gy, 0.8, wing=(t >= line_t(th, 3) and int(t * 4) % 2 == 0), hop=hop)
    refrain_fx(img, t, th, pos, 40)
    joy, flip = pip_count_pose(t, th)
    pip_std(img, t, 170, GROUND, 0.62, flip=flip, joy=joy)
    if a <= t < a + 1.0: sound_bubble(img, t, a + 0.3, "PEEP!", 900, 960, YEL, 0.8, 54)
    draw_label(img, t, th)
    return img

STAR_TOP = (600, 512)
def scene_gold(t):
    th = "gold"
    img = bg_img("garden").copy()
    ft, st_t = star_fly_t(), wt1(th, 0, "star")
    ten = wt1(th, 1, "ten")
    lit = t >= ten
    # star: held by Pip, flies to the treetop
    q = _sm((t - ft) / max(0.6, st_t - ft + 0.3))
    p0, p3 = (330, 1010), STAR_TOP
    pts = bez(p0, (380, 700), (520, 420), p3, 30)
    sx, sy = pts[int(q * 30)]
    if lit:
        la = _sm((t - ten) / 0.3)
        glows(img, [(sx, sy, 240 * (1 + 0.08 * math.sin(t * 3)), (255, 214, 80), 190 * la)])
        d = ImageDraw.Draw(img)
        for k in range(12):                                  # slowly turning rays
            an = t * 0.6 + k * math.pi / 6
            r0, r1 = 110, 190 + 20 * math.sin(t * 4 + k)
            d.line([(sx + r0 * math.cos(an), sy + r0 * math.sin(an)), (sx + r1 * math.cos(an), sy + r1 * math.sin(an))], fill=(255, 230, 120), width=8)
    # "near and far": rings of light ripple out
    nr = wt1(th, 1, "near")
    if nr <= t < line_e(th, 1) + 1.2:
        d = ImageDraw.Draw(img)
        for k in range(3):
            u = (t - nr - k * 0.35) / 1.2
            if 0 < u < 1:
                rr = 120 + 300 * u
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], outline=(255, 230, 120), width=max(2, int(10 * (1 - u))))
    sc = 1.0 + 0.35 * (1 - _sm((t - ten) / 0.4)) if 0 <= t - ten < 0.4 else 1.0
    sc *= tw_scale(t, twinkle_times(th))
    spr = star_sprite(lit, int(70 * sc) if q > 0.99 else 56)
    put(img, spr, sx, sy, 8 * math.sin(t * 2.4))
    if ft - 0.2 <= t < st_t + 0.8:
        twinkles(img, t, ft, (sx - 80, sy - 80, sx + 80, sy + 80), 6, 1.0, 21)
    badge(img, t, ten, STAR_TOP[0] + 120, STAR_TOP[1] + 60, 10, GOLD)
    burst2(img, t, ten, "10", 540, 800, GOLD, 0.8, 170, DEEP)
    twinkles(img, t, ten, (sx - 140, sy - 140, sx + 140, sy + 140), 10, 1.2, 22)
    # friends
    ra = recap_t()
    hops = [ra + k * 0.5 for k in range(4)] + twinkle_times(th)
    draw_bunny(img, t, 850, GROUND, 0.6, arms="up" if t >= ra else "down", hop=hop_arc(t, hops, 0.38, 50))
    draw_chick(img, t, 700, GROUND + 10, 0.7, wing=t >= ra, hop=hop_arc(t, [h + 0.25 for h in hops], 0.38, 45))
    refrain_fx(img, t, th, [], 0)
    confetti(img, t, wt1(th, 3, "me") - 0.1, 2.0, 30, 9, 420)
    joy = lit or t < ft
    pip_std(img, t, 250, GROUND, 0.62, flip=120 if (t < ft + 0.5 or lit) else None, joy=lit)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("wide").copy()
    # ZAP: all ten lights blink on in the first second, switch off again before the count starts
    ons = [0.18 + k * 0.05 for k in range(10)]
    off_t = 2 * BAR - 0.7
    a = [(_sm((t - s) / 0.08) if t < off_t else 1 - _sm((t - off_t - k * 0.04) / 0.12)) for k, s in enumerate(ons)]
    lit = {"red": a[0:3], "green": a[3:6], "blue": a[6:9], "gold": [a[9]]}
    wide_lights(img, t, lit)
    burst2(img, t, 0.1, "ZAP!", 560, 640, YEL, 0.7, 90, DEEP)
    joy = TITLE_T[-1] <= t < off_t
    pip_std(img, t, 900, GROUND, 0.62, flip=120 if joy or t < 0.8 else None, joy=joy)
    d = ImageDraw.Draw(img)
    if t >= 0.85:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.85) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        s1 = "CHRISTMAS LIGHTS!"
        outlined(d, (540, 125), s1, fit_font(d, s1, int(116 * sc), 1010), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 127), s1, fit_font(d, s1, int(116 * sc), 1010), RED, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 258), "COUNT WITH PIP!", fit_font(d, "COUNT WITH PIP!", int(104 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Count to 10 with Pip!"
        outlined(d, (540, 365), s3, fit_font(d, s3, int(58 * sc), 980), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "How many lights?"
        outlined(d, (540, 250), s, fit_font(d, s, int(104 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t >= off_t:
        sound_bubble(img, t, off_t + 0.1, "LET'S COUNT!", 700, 980, PIPC, 0.8, 58)
    if t > 0.85:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR
CARDS = [("RED!", BULB_ON["red"], ("outro", 0, "red")), ("GREEN!", LEAF, ("outro", 0, "green")),
         ("BLUE!", ICE, ("outro", 0, "blue")), ("GOLD!", GOLD, ("outro", 0, "gold"))]
def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("wide").copy()
    marks = [wt1(*c[2]) for c in CARDS]
    tw = [marks[k] for k in range(4)] + [wt1("outro", 1, "ten")]
    lit = {"red": [1] * 3, "green": [1] * 3, "blue": [1] * 3, "gold": [1]}
    wide_lights(img, t, lit, tw)
    hops = marks + [wt1("outro", 1, "cold"), end_t + 0.2]
    draw_bunny(img, t, 130, GROUND, 0.55, arms="up" if t >= marks[0] else "down", hop=hop_arc(t, hops, 0.4, 50))
    draw_chick(img, t, 700, GROUND + 6, 0.62, wing=t >= marks[1], hop=hop_arc(t, [h + 0.2 for h in hops], 0.4, 45))
    joy = t >= marks[3] - 0.1
    pip_std(img, t, 890, GROUND, 0.66, flip=120 if joy else None, joy=joy, lift=hop_arc(t, hops, 0.38, 60))
    for k, (txt, col, _) in enumerate(CARDS):
        p = pop_in(t, marks[k], 0.4)
        if p <= 0.02: continue
        x = [170, 910, 170, 910][k]; y = [500, 500, 610, 610][k]
        dd = ImageDraw.Draw(img)
        f = font(max(10, int(56 * min(1.15, p))), True)
        tw_ = dd.textlength(txt, font=f)
        dd.rounded_rectangle([x - tw_ / 2 - 30, y - 44 * p, x + tw_ / 2 + 30, y + 44 * p], 26, fill=WHITE, outline=col, width=7)
        outlined(dd, (x, y + 3), txt, f, col, stroke=DEEP, sw=6, anchor="mm")
    confetti(img, t, wt1("outro", 1, "cold") - 0.1, 2.2, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, True)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        s1 = "10 CHRISTMAS LIGHTS!"
        outlined(d, (540, 95), s1, fit_font(d, s1, int(92 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "Can YOU count to 10?"
        outlined(d, (540, 188), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro, "red": scene_red, "green": scene_green,
            "blue": scene_blue, "gold": scene_gold}

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    draw_lyrics(img, t)
    if t < 0.3 or t > DUR - 0.4:
        a = t / 0.3 if t < 0.3 else max(0, (DUR - t) / 0.4)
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
