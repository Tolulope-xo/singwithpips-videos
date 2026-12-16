"""Sing with Pip #60 — "Longest Night! Sing with Pip!" — original STORY-SONG about the winter solstice
(shortest day, longest night, the sun comes back and days get longer).
Original rhyme, original tune (D major, 72 BPM, "twilight steel-pan lullaby": FM steel-pan arpeggios, warm string pad,
round sine sub-bass, soft brushed kick + rim on 2/4, egg-shaker, music-box answer licks, wind-chime glissandi).
Verses I-V6-vi-IV/V (D-A/C#-Bm-G/A, a falling bass line D-C#-B-G), intro IV-V, outro IV-V-I.
Intro hook = time-lapse: the low winter sun drops behind the hills (falling steel-pan gliss), the sky turns to night and
stars pop on each title word (music-box dings), the moon glides up.
Story: SUNSET on a snowy hill (the sun sinks, Pip calls "WAIT!", orange/pink sky, crunchy footprints home);
SHADOW SHOW (torch CLICK, a light circle on the dark wall, giant shadows of Pip, Bunny's flopping ears, Chick's flapping wings);
LONGEST NIGHT (bedroom window, round moon, stars twinkle one by one, blanket pulled up, eyes close, Zzz);
SUNRISE (golden crack between the curtains, curtains open, sun peeks up, Pip stretches, the DAY bar grows a little).
NEW kit: DAY & NIGHT bar strip (24 hour cells, short yellow day / long navy night, grows on the last verse), torch prop +
light cone + wall light circle, hand-shadow-style silhouettes (Pip sprite silhouette, procedural bunny-ear and chick-wing
shadows), bed + blanket + pillow, curtains, moon with craters, time-lapse sky. Pip's sprite is identical to video #1.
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
RED = (232, 62, 62)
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
THEMES = ["sunset", "shadow", "moon", "sunrise"]
TNAME = {"sunset": "SHORTEST DAY!", "shadow": "SHADOW SHOW!", "moon": "LONGEST NIGHT!", "sunrise": "GOOD MORNING, SUN!"}
TCOL = {"sunset": (255, 160, 60), "shadow": (255, 225, 120), "moon": (190, 200, 255), "sunrise": (255, 205, 60)}
SUB = {"sunset": ["The sun goes down early!", "Wait, sun! Don't go!", "Orange and pink sky!", "Crunch, crunch, home we go!"],
       "shadow": ["Click! Torch on!", "Shadows on the wall!", "Bunny ears: flop and hop!", "Chick wings: flap... stop!"],
       "moon": ["A big round moon!", "Twinkle, twinkle, stars!", "Snuggle up warm!", "Night night... Zzz"],
       "sunrise": ["Good morning, sun!", "Peek through the curtains!", "Each day gets longer...", "...more light every day!"]}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (D major; line chords D | A/C# | Bm | G-A)
M1 = ["F#4", "A4", "D5", "C#5", "D5", "A4", "F#4"]
M2 = ["E4", "A4", "C#5", "E5", "D5", "C#5", "A4"]
M3 = ["D5", "C#5", "B4", "F#4", "B4", "C#5", "D5"]
M4 = ["B4", "D5", "G5", "F#5", "E5", "C#5", "A4"]
MO1 = ["G4", "B4", "D5", "G5", "F#5", "E5", "D5"]
MO2 = ["A4", "C#5", "E5", "A5", "G5", "E5", "D5"]
VERSES = [
    ("sunset", ["Short-est day, the sun sinks low,", "Pip says, \"Wait! Don't go, don't go!\"",
                "Or-ange sky and pink-y glow,", "Time for home through crunch-y snow."]),
    ("shadow", ["Click! The torch makes cir-cles bright,", "Shad-ows on the wall to-night!",
                "Bun-ny's ears go flop and hop,", "Chick-y wings go flap, then stop!"]),
    ("moon", ["Long-est night, the moon is round,", "Stars are twin-kling all a-round,",
              "Co-sy blan-kets, warm and deep,", "Close your eyes and go to sleep."]),
    ("sunrise", ["Morn-ing comes, the sun is back!", "Peek-ing through the cur-tain crack,",
                 "Each new day from now, you'll see,", "Lon-ger light for you and me!"]),
]
OUTRO = ["Short-est day and long-est night,", "Soon the sun will shine more bright!"]
TITLE_WORDS = ["Longest", "night!", "Sing", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("sunset", 2, 6), ("shadow", 6, 10), ("moon", 10, 14), ("sunrise", 14, 18), ("outro", 18, 21)]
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
    return max(0.0, min(1.0, (t - t0) / dur))

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- story events
def star_times():
    """stars popping in the bedroom window on 'Stars are twinkling all around'."""
    th = "moon"; L = line_of(th, 1)
    return [L["wt"][0] + k * (L["we"][-1] - L["wt"][0]) / 7 for k in range(8)]

def steps_t():
    th = "sunset"
    return [wt1(th, 3, w) for w in ("time", "home", "through", "crunchy", "snow")]

def sfx_events():
    ev = []
    ev.append((wt1("sunset", 0, "sinks"), ("fall", 0)))
    ev.append((wt1("sunset", 1, "wait"), ("pop", 0)))
    ev.append((wt1("sunset", 2, "glow"), ("chimes", 0)))
    for k, st in enumerate(steps_t()): ev.append((st, ("crunch", k)))
    ev.append((wt1("shadow", 0, "click"), ("click", 0)))
    ev.append((wt1("shadow", 0, "circles"), ("hum", 0)))
    ev.append((wt1("shadow", 1, "shadows"), ("whoosh", 0)))
    ev.append((wt1("shadow", 2, "flop"), ("boing", 0)))
    ev.append((wt1("shadow", 2, "hop"), ("boing", 1)))
    ev.append((wt1("shadow", 3, "flap"), ("flutter", 0)))
    ev.append((wt1("shadow", 3, "stop"), ("plink", 0)))
    ev.append((wt1("moon", 0, "moon"), ("ding", 0)))
    for k, st in enumerate(star_times()): ev.append((st, ("star", k)))
    ev.append((wt1("moon", 2, "blankets"), ("swish", 0)))
    ev.append((wt1("moon", 3, "sleep"), ("zzz", 0)))
    ev.append((wt1("sunrise", 0, "morning"), ("rise", 0)))
    ev.append((wt1("sunrise", 1, "curtain"), ("swish", 1)))
    ev.append((wt1("sunrise", 2, "see"), ("grow", 0)))
    ev.append((wt1("sunrise", 3, "me"), ("tada", 0)))
    ev.append((wt1("outro", 1, "bright"), ("tada", 1)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(60)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def pan(m, d=1.0):   # FM steel pan
        t = T(d); f = midi_f(m)
        mod = np.sin(2 * np.pi * f * 2.0 * t) * 1.3 * np.exp(-t * 6)
        y = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.6)
        y += 0.35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.18 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 14)
        return y * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def pad(m, d):
        t = T(d); f = midi_f(m)
        y = sum(np.sin(2 * np.pi * f * (1 + det) * t + ph) for det, ph in ((-0.003, 0), (0.0, 1.1), (0.0035, 2.3)))
        y += 0.25 * np.sin(2 * np.pi * 2 * f * t)
        return y / 3 * np.minimum(1, t / 0.35) * np.clip((d - t) / 0.4, 0, 1)
    @functools.lru_cache(None)
    def sub(m, d=1.2):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 1.6) * env_ad(t, d, 0.01, 0.1)
    @functools.lru_cache(None)
    def mbox(m, d=1.0):   # music-box tine
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + 0.3 * np.sin(2 * np.pi * f * 5.95 * t) * np.exp(-t * 18)
        return y * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 45 + 45 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def egg(k=0):
        t = T(0.11); return noise_hp(0.11, 2, 40 + k) * np.sin(np.pi * t / 0.11) ** 4
    @functools.lru_cache(None)
    def rim():
        t = T(0.08); return (np.sin(2 * np.pi * 1300 * t) * 0.5 + noise_hp(0.08, 3, 6) * 0.4) * np.exp(-t * 70)
    @functools.lru_cache(None)
    def brush():
        t = T(0.25); return noise_lp(0.25, 3, 8) * np.exp(-t * 14)
    def clickS():
        t = T(0.06); return (noise_hp(0.06, 2, 3) + np.sin(2 * np.pi * 2400 * t)) * np.exp(-t * 160)
    def crunch(k):
        t = T(0.16); return noise_lp(0.16, 3, 90 + k) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.exp(-t * 22)
    def whoosh(d=0.5):
        t = T(d); return noise_lp(d, 7) * np.sin(np.pi * t / d) ** 2 * 1.5
    def popS():
        t = T(0.15); f = 300 + 900 * np.minimum(1, t / 0.05)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    def boing(d=0.45, up=1):
        t = T(d); f = 200 + 240 * up * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def flutter():
        t = T(0.5); return noise_lp(0.5, 5) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * np.sin(np.pi * t / 0.5) * 1.5
    def hum(d=0.8):
        t = T(d); return np.sin(2 * np.pi * 220 * t) * 0.4 * env_ad(t, d, 0.1, 0.3) + np.sin(2 * np.pi * 440 * t) * 0.2 * env_ad(t, d, 0.1, 0.3)
    def swish(d=0.6):
        t = T(d); x = noise_lp(d, 4); return x * np.sin(np.pi * t / d) ** 2
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def chimes(st, g=0.03, down=False):
        ns = [N["A6"], N["F#6"], N["D6"], N["A5"], N["F#5"]] if down else [N["D6"], N["F#6"], N["A6"], N["D7"]]
        for j, m in enumerate(ns): add(mbox(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("A4", "D5", "F#5", "A5")): add(pan(N[m], 0.5 if j < 3 else 1.4), st + j * 0.09, 0.07)
        add(cymbal(1.3), st + 0.27, 0.04); chimes(st + 0.27, 0.025)

    # D major lullaby: I-V6-vi-IV/V per verse (falling bass D-C#-B-G)
    CH = {"D": (62, 66, 69, 74), "A/C#": (61, 64, 69, 73), "Bm": (59, 62, 66, 71), "G": (59, 62, 67, 71), "A": (61, 64, 67, 69)}
    RT = {"D": 38, "A/C#": 37, "Bm": 35, "G": 31, "A": 33}
    bars = [["G"], ["A"]] + [["D"], ["A/C#"], ["Bm"], ["G", "A"]] * 4 + [["G"], ["A"], ["D"]]
    ARP = [0, 1, 2, 3, 2, 1, 2, 3]    # steel-pan up-down arpeggio (eighths)
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        quiet = 2 + 8 <= b < 2 + 12      # the "longest night" verse is hushed
        if b < 20:
            for hi, ch in enumerate(chs):
                hb = t0 + hi * 4 * E; span = 8 // len(chs)
                cv = CH[ch]; rt = RT[ch]
                for k in range(span):
                    m = cv[ARP[(k + hi * 4) % 8]] + 12
                    add(pan(m, 0.9), hb + k * E, (0.045 if k % 2 == 0 else 0.032) * (0.75 if quiet else 1))
                for m in cv: add(pad(m, span * E + 0.3), hb, 0.022)
                if b >= 1 or hi == 1:
                    add(sub(rt, 1.3), hb, 0.5)
                    if span == 8: add(sub(rt, 0.8), hb + 5 * E, 0.3)
            if b >= 2 and not quiet:
                add(kick(), t0, 0.14); add(kick(), t0 + 5 * E, 0.07)
                add(rim(), t0 + 2 * E, 0.05); add(rim(), t0 + 6 * E, 0.05)
                add(brush(), t0 + 2 * E, 0.02); add(brush(), t0 + 6 * E, 0.02)
            if b >= 1:
                for k in range(8): add(egg(k % 4), t0 + k * E, (0.03 if k % 2 else 0.045) * (0.6 if quiet else 1))
            if role in (1, 3) or b == 18:
                cv = CH[chs[-1]]
                lick = [cv[3] + 12, cv[2] + 12, cv[3] + 12, cv[1] + 24] if role == 1 else [cv[1] + 12, cv[2] + 12, cv[3] + 12, cv[2] + 24]
                for j, m in enumerate(lick): add(mbox(m, 0.6), t0 + 6 * E + j * (E * 0.5), 0.05)
        else:
            for j, m in enumerate((50, 62, 66, 69, 74, 78)): add(pan(m + 12, 2.2), t0 + j * 0.06, 0.06)
            for m in CH["D"]: add(pad(m, 2.5), t0, 0.03)
            add(sub(38, 2.0), t0, 0.5); add(cymbal(1.5), t0, 0.04)
    # intro hook: falling steel-pan gliss as the sun drops, then a music-box ding per title word (stars pop)
    for j in range(10):
        add(pan(N["A6"] - [0, 2, 4, 5, 7, 9, 11, 12, 14, 16][j], 0.6), 0.05 + j * 0.07, 0.04)
    add(whoosh(0.7), 0.1, 0.05)
    for k in range(5):
        add(mbox(N["D6"] + [0, 4, 7, 12, 16][k], 1.0), TITLE_T[k] + 0.03, 0.06)
    add(whoosh(0.7), 2 * BAR - 0.75, 0.05)
    for st, (kind, arg) in sfx_events():
        if kind == "fall":
            for j in range(6): add(pan(N["F#6"] - [0, 3, 5, 7, 10, 12][j], 0.5), st + j * 0.09, 0.04)
        elif kind == "pop": add(popS(), st, 0.07)
        elif kind == "chimes": chimes(st, 0.03)
        elif kind == "crunch": add(crunch(arg), st, 0.09)
        elif kind == "click": add(clickS(), st, 0.2)
        elif kind == "hum": add(hum(), st, 0.03)
        elif kind == "whoosh": add(whoosh(0.5), st, 0.05)
        elif kind == "boing": add(boing(0.45, 1 if arg else -0.6), st, 0.05)
        elif kind == "flutter": add(flutter(), st, 0.05)
        elif kind == "plink": add(mbox(N["D6"], 0.6), st, 0.05)
        elif kind == "ding": add(mbox(N["A5"], 1.4), st, 0.05); add(mbox(N["D6"], 1.4), st + 0.12, 0.04)
        elif kind == "star": add(mbox(N["D6"] + [0, 2, 4, 7, 9, 12, 14, 16][arg], 0.8), st, 0.035)
        elif kind == "swish": add(swish(), st, 0.05)
        elif kind == "zzz": chimes(st, 0.02, True)
        elif kind == "rise":
            for j, m in enumerate(("D5", "F#5", "A5", "D6", "F#6")): add(pan(N[m], 0.8), st + j * 0.08, 0.04)
        elif kind == "grow": chimes(st, 0.03)
        elif kind == "tada": tada(st)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(pan(N[m], 0.5), L["syl"][k], 0.12)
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

# ---------------------------------------------------------------- Igloo kit (NEW original designs)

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


# ---------------------------------------------------------------- positions
PIP_X, PIP_S = 230, 0.62
BUN_X, BUN_S = 640, 0.55
CHK_X, CHK_S = 840, 0.52
FLOOR_Y = 1100

def flipper_tip(side, flip, cx, ground, scale, ret, tilt):
    ang = math.radians(20 + flip) * side
    lx, ly = side * 36, 132
    xr = lx * math.cos(-ang) - ly * math.sin(-ang)
    yr = lx * math.sin(-ang) + ly * math.cos(-ang)
    sx, sy = 190 + side * 105 + xr, 210 + yr
    return pip_pt(cx, ground, scale, ret, tilt, sx, sy)

# ---------------------------------------------------------------- DAY & NIGHT bar (NEW)
STRIP_X0, STRIP_X1, STRIP_Y, STRIP_H = 150, 930, 325, 76
def day_span(t):
    """(start_hour, end_hour) of daylight; grows a little on the sunrise verse."""
    g = _sm(prog(t, wt1("sunrise", 2, "see"), 1.6))
    return 8.0 - 0.6 * g, 16.0 + 0.6 * g

def hour_x(h): return STRIP_X0 + (STRIP_X1 - STRIP_X0) * h / 24

def moon_icon(d, x, y, r, col=(255, 245, 200), bg=NIGHT):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r + r * 0.55, y - r - r * 0.2, x + r + r * 0.55, y + r - r * 0.2], fill=bg)

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    x0, x1, y, h = STRIP_X0, STRIP_X1, STRIP_Y, STRIP_H
    a, b = day_span(t)
    xa, xb = hour_x(a), hour_x(b)
    g = 0.5 + 0.5 * math.sin(t * 6)
    if focus is not None:
        if focus == "day": d.rounded_rectangle([xa - 10 - 3 * g, y - h / 2 - 10 - 3 * g, xb + 10 + 3 * g, y + h / 2 + 10 + 3 * g], 30, fill=YEL)
        else: d.rounded_rectangle([x0 - 10 - 3 * g, y - h / 2 - 10 - 3 * g, x1 + 10 + 3 * g, y + h / 2 + 10 + 3 * g], 34, fill=(150, 160, 255))
    d.rounded_rectangle([x0 - 6, y - h / 2 - 6, x1 + 6, y + h / 2 + 6], 32, fill=WHITE)
    d.rounded_rectangle([x0, y - h / 2, x1, y + h / 2], 28, fill=NIGHT)
    d.rounded_rectangle([xa, y - h / 2, xb, y + h / 2], 10, fill=(255, 214, 70))
    for k in range(1, 24):   # hour ticks
        x = hour_x(k); col = (230, 180, 40) if a < k < b else (60, 70, 130)
        d.line([(x, y + h / 2 - 12), (x, y + h / 2 - 3)], fill=col, width=3)
    rng = random.Random(4)
    for k in range(16):
        x = rng.uniform(x0 + 20, x1 - 20); yy = y + rng.uniform(-h / 2 + 10, h / 2 - 16)
        if not (xa - 12 < x < xb + 12): sparkle4(d, x, yy, 5 + 2 * math.sin(t * 3 + k), (255, 250, 210))
    sun(d, (xa + xb) / 2 - 62, y - 2, 18, (255, 150, 30))
    outlined(d, ((xa + xb) / 2 + 22, y + 2), "DAY", font(38, True), WHITE, stroke=(200, 110, 20), sw=5, anchor="mm")
    moon_icon(d, hour_x(19.3), y - 2, 20)
    outlined(d, (hour_x(21.6), y + 2), "NIGHT", font(34, True), WHITE, stroke=DEEP, sw=5, anchor="mm")
    moon_icon(d, hour_x(3.6), y - 2, 18)

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 3 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, "day" if th in ("sunset", "sunrise") else "night")

# ---------------------------------------------------------------- skies + outdoor foreground
SKY_DAY = ((130, 195, 255), (220, 238, 255))
SKY_SUNSET = ((255, 140, 90), (255, 200, 190))
SKY_DUSK = ((70, 60, 150), (235, 130, 150))
SKY_NIGHT = ((16, 22, 70), (60, 60, 140))
SKY_DAWN = ((120, 170, 250), (255, 215, 170))

@functools.lru_cache(None)
def sky_img(key):
    top, bot = {"day": SKY_DAY, "sunset": SKY_SUNSET, "dusk": SKY_DUSK, "night": SKY_NIGHT, "dawn": SKY_DAWN}[key]
    g = vgrad(top, bot, W, H).convert("RGBA")
    if key == "night":
        stars_field(ImageDraw.Draw(g), 70, (0, 380, W, 1000), 11, 3)
    return g

def sky_mix(keys_q):
    """keys_q: list of (key, weight) — blend skies in order."""
    img = sky_img(keys_q[0][0])
    for key, q in keys_q[1:]:
        if q > 0: img = Image.blend(img, sky_img(key), min(1.0, q))
    return img

HILL = (232, 240, 250)
@functools.lru_cache(None)
def outdoor_fg(seed=1, house=False):
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fg)
    d.ellipse([-300, 900, 700, 1320], fill=(220, 232, 246)); d.ellipse([400, 920, 1400, 1320], fill=(226, 236, 250))
    for x, s in ((90, 0.7), (990, 0.72), (310, 0.45), (800, 0.5)):
        pine(d, x, 1030 + (0 if s > 0.6 else -30), s)
    if house:
        hx, hy = 560, 1020
        d.rectangle([hx - 90, hy - 110, hx + 90, hy], fill=(255, 240, 225))
        d.polygon([(hx - 115, hy - 105), (hx + 115, hy - 105), (hx, hy - 200)], fill=(200, 70, 70))
        d.polygon([(hx - 115, hy - 105), (hx + 115, hy - 105), (hx + 70, hy - 130), (hx - 70, hy - 130)], fill=SNOW)
        d.rectangle([hx - 22, hy - 60, hx + 22, hy], fill=(150, 95, 60))
        d.rectangle([hx + 38, hy - 85, hx + 74, hy - 50], fill=(120, 130, 170))
    snow_ground(d, FLOOR_Y, SNOW, seed)
    return fg

def tint(img, col, a):
    if a <= 0: return
    img.alpha_composite(Image.new("RGBA", img.size, col + (int(a),)))

def sun_face(d, x, y, r, col=(255, 200, 60), face=True):
    sun(d, x, y, r, col)
    if face:
        for s in (-1, 1): d.ellipse([x + s * r * 0.35 - r * 0.09, y - r * 0.22, x + s * r * 0.35 + r * 0.09, y - r * 0.02], fill=INK)
        d.arc([x - r * 0.4, y - r * 0.15, x + r * 0.4, y + r * 0.45], 20, 160, fill=INK, width=max(3, int(r * 0.08)))
        for s in (-1, 1): d.ellipse([x + s * r * 0.6 - r * 0.13, y + r * 0.1, x + s * r * 0.6 + r * 0.13, y + r * 0.3], fill=(255, 150, 120))

def big_moon(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 248, 215))
    for dx, dy, rr in ((-0.35, -0.2, 0.2), (0.3, 0.25, 0.15), (0.05, -0.45, 0.1), (-0.15, 0.45, 0.12), (0.45, -0.25, 0.08)):
        d.ellipse([x + (dx - rr) * r, y + (dy - rr) * r, x + (dx + rr) * r, y + (dy + rr) * r], fill=(238, 228, 190))

def footprints(img, t, steps, xs, y):
    d = ImageDraw.Draw(img)
    for st, x in zip(steps, xs):
        if t >= st:
            for s in (-1, 1): d.ellipse([x + s * 16 - 10, y - 7 + s * 5, x + s * 16 + 10, y + 7 + s * 5], fill=(200, 212, 232))

# ---------------------------------------------------------------- torch + shadow show (NEW)
CIRC = (610, 700, 250)   # light circle on the wall (cx, cy, r)

def torch(img, hx, hy, ang):
    """torch held at (hx, hy) pointing at angle ang (radians, screen). returns lens point."""
    d = ImageDraw.Draw(img)
    ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    def P(a, b): return (hx + ux * a + px * b, hy + uy * a + py * b)
    d.polygon([P(-30, -16), P(50, -16), P(50, 16), P(-30, 16)], fill=(240, 80, 80), outline=(150, 40, 50))
    d.polygon([P(50, -16), P(80, -26), P(80, 26), P(50, 16)], fill=(250, 200, 60), outline=(170, 120, 30))
    d.polygon([P(80, -26), P(86, -26), P(86, 26), P(80, 26)], fill=(255, 255, 220))
    d.ellipse([P(10, 0)[0] - 6, P(10, 0)[1] - 6, P(10, 0)[0] + 6, P(10, 0)[1] + 6], fill=WHITE)
    return P(86, 0)

def light_cone(img, lens, on):
    if on <= 0: return
    cx, cy, r = CIRC
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ang = math.atan2(cy - lens[1], cx - lens[0]); px, py = -math.sin(ang), math.cos(ang)
    ld.polygon([(lens[0] + px * 20, lens[1] + py * 20), (lens[0] - px * 20, lens[1] - py * 20),
                (cx - px * r, cy - py * r), (cx + px * r, cy + py * r)], fill=(255, 240, 170, int(55 * on)))
    img.alpha_composite(lay)

@functools.lru_cache(maxsize=32)
def silhouette(spr_key, flip):
    spr = pip_sprite(flip, False, False, False)
    sil = Image.new("RGBA", spr.size, (28, 26, 62, 0)); sil.putalpha(spr.split()[3].point(lambda v: v * 235 // 255))
    return sil

def shadow_bunny(d, cx, cy, s, flop, col):
    d.ellipse([cx - 100 * s, cy + 30 * s, cx + 100 * s, cy + 230 * s], fill=col)
    d.ellipse([cx - 82 * s, cy - 80 * s, cx + 82 * s, cy + 70 * s], fill=col)
    for side in (-1, 1):
        a = side * (12 + 68 * flop)
        pvx, pvy = cx + side * 38 * s, cy - 50 * s
        ex, ey = pvx + math.sin(math.radians(a)) * 100 * s, pvy - math.cos(math.radians(a)) * 100 * s
        d.polygon(_ell_poly(ex, ey, 30 * s, 110 * s, a), fill=col)
    for side in (-1, 1): d.ellipse([cx + side * 50 * s - 30 * s, cy + 200 * s, cx + side * 50 * s + 30 * s, cy + 245 * s], fill=col)

def shadow_chick(d, cx, cy, s, flap, col):
    d.ellipse([cx - 120 * s, cy - 40 * s, cx + 120 * s, cy + 190 * s], fill=col)
    d.ellipse([cx - 75 * s, cy - 150 * s, cx + 55 * s, cy - 20 * s], fill=col)
    d.polygon([(cx + 45 * s, cy - 105 * s), (cx + 105 * s, cy - 85 * s), (cx + 45 * s, cy - 65 * s)], fill=col)
    for side in (-1, 1):
        a = side * (100 + 60 * flap)
        pvx, pvy = cx + side * 95 * s, cy + 40 * s
        ex, ey = pvx + math.sin(math.radians(a)) * 55 * s, pvy - math.cos(math.radians(a)) * 55 * s
        d.polygon(_ell_poly(ex, ey, 34 * s, 80 * s, a), fill=col)
    for side in (-1, 1): d.line([(cx + side * 35 * s, cy + 185 * s), (cx + side * 35 * s, cy + 240 * s)], fill=col, width=int(14 * s))

def _ell_poly(cx, cy, rx, ry, a, n=40):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    out = []
    for i in range(n):
        u = 2 * math.pi * i / n; x, y = rx * math.cos(u), ry * math.sin(u)
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out

# ---------------------------------------------------------------- bedroom (NEW)
WIN = (230, 450, 850, 860)
def bedroom_bg(night=True):
    wall = ((58, 58, 128), (88, 80, 152)) if night else ((255, 214, 170), (255, 232, 200))
    bg = vgrad(*wall).convert("RGBA"); d = ImageDraw.Draw(bg)
    rng = random.Random(8)
    for k in range(40):   # wallpaper stars / dots
        x, y = rng.uniform(20, W - 20), rng.uniform(420, 1080)
        if WIN[0] - 70 < x < WIN[2] + 70 and WIN[1] - 70 < y < WIN[3] + 70: continue
        sparkle4(d, x, y, 9, lighter(wall[1], 40))
    x0, y0, x1, y1 = WIN
    d.rounded_rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], 30, fill=(255, 250, 240))
    d.rectangle([x0 - 50, y1 + 10, x1 + 50, y1 + 34], fill=(240, 225, 205))
    # curtain rail
    d.rounded_rectangle([x0 - 110, y0 - 60, x1 + 110, y0 - 44], 8, fill=WOOD)
    # floor
    d.rectangle([0, FLOOR_Y - 26, W, FLOOR_Y], fill=(255, 250, 240))
    fc = (120, 90, 110) if night else (205, 150, 100)
    fl = vgrad(fc, darker(fc, 40), W, H - FLOOR_Y).convert("RGBA")
    bg.alpha_composite(fl, (0, FLOOR_Y)); d = ImageDraw.Draw(bg)
    for k in range(1, 8):
        y = FLOOR_Y + k * 34 + k * k * 4
        d.line([(0, y), (W, y)], fill=darker(fc, 30), width=3)
    # bed head-board + pillows
    d.rounded_rectangle([180, 900, 900, 1130], 60, fill=(150, 100, 70))
    d.rounded_rectangle([200, 920, 880, 1130], 50, fill=(180, 125, 85))
    for x0p in (230, 450, 650):
        d.rounded_rectangle([x0p, 1050, x0p + 200, 1120], 30, fill=WHITE, outline=(220, 225, 240), width=4)
    return bg

def window_view(t, kind, extra):
    """returns window content image; kind 'night' or 'dawn'."""
    x0, y0, x1, y1 = WIN; w, h = x1 - x0, y1 - y0
    if kind == "night":
        img = vgrad((16, 22, 70), (70, 60, 150), w, h).convert("RGBA")
    else:
        img = vgrad((130, 180, 250), (255, 205, 150), w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    extra(img, d, w, h)
    return img

def window_frame(img):
    x0, y0, x1, y1 = WIN; d = ImageDraw.Draw(img)
    d.rectangle([(x0 + x1) / 2 - 8, y0, (x0 + x1) / 2 + 8, y1], fill=(255, 250, 240))
    d.rectangle([x0, (y0 + y1) / 2 - 8, x1, (y0 + y1) / 2 + 8], fill=(255, 250, 240))

def curtains(img, openq, col=(110, 150, 230)):
    """openq 0 = closed (tiny crack), 1 = tied back at the sides."""
    x0, y0, x1, y1 = WIN; d = ImageDraw.Draw(img)
    mid = (x0 + x1) / 2
    wclosed = mid - x0 + 60 - 6; wopen = 120
    wd = wclosed + (wopen - wclosed) * openq
    for side in (-1, 1):
        ox = x0 - 60 if side < 0 else x1 + 60
        xa, xb = (ox, ox + wd) if side < 0 else (ox - wd, ox)
        d.rectangle([xa, y0 - 50, xb, y1 + 60], fill=col)
        for k in range(1, 5):
            fx = xa + (xb - xa) * k / 5
            d.line([(fx, y0 - 50), (fx, y1 + 60)], fill=darker(col, 30), width=6)
        d.rectangle([xa, y1 + 40, xb, y1 + 60], fill=darker(col, 20))
        for k in range(int((xb - xa) // 40) + 1):   # little star print
            sparkle4(d, xa + 20 + k * 40, y0 + 40 + (k % 3) * 160, 9, lighter(col, 60))

def blanket(img, top, col=(255, 150, 170)):
    d = ImageDraw.Draw(img)
    pts = [(170, 1260)] + [(x, top + 10 * math.sin(x / 70)) for x in range(170, 911, 20)] + [(910, 1260)]
    d.polygon(pts, fill=col)
    for x in range(220, 900, 110):   # patchwork hearts
        if top + 70 < 1215: heart(d, x, top + 70 + 15 * math.sin(x), 16, lighter(col, 50))
    d.line([(x, top + 10 * math.sin(x / 70)) for x in range(170, 911, 20)], fill=darker(col, 30), width=8)
    d.rounded_rectangle([150, 1230, 930, 1262], 14, fill=(150, 100, 70))

def zzz(img, t, t0, x, y, seed=1):
    if t < t0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        q = ((t - t0) * 0.6 + k / 3) % 1
        outlined(d, (x + 50 * q + 10 * math.sin(q * 6 + seed), y - 160 * q), "z", font(int(34 + 30 * q), True), (220, 230, 255), stroke=DEEP, sw=5, anchor="mm")

# ---------------------------------------------------------------- backgrounds
def background(theme):
    if theme == "shadow":
        bg = vgrad((36, 40, 92), (56, 58, 118)).convert("RGBA"); d = ImageDraw.Draw(bg)
        # bookshelf + small night window + toy box silhouettes
        d.rounded_rectangle([40, 560, 150, 1090], 10, fill=(70, 55, 80))
        for y in (640, 760, 880, 1000):
            d.rectangle([40, y, 150, y + 10], fill=(90, 70, 95))
            for k in range(4): d.rectangle([52 + k * 24, y - 70 + (k % 2) * 12, 70 + k * 24, y], fill=CONF_COLS[(k + y) % 6] if False else (95 + 20 * k, 80, 120))
        d.rounded_rectangle([930, 470, 1040, 590], 14, fill=(250, 245, 235)); d.rectangle([942, 482, 1028, 578], fill=(20, 26, 70))
        sparkle4(d, 970, 510, 8, (255, 250, 210)); sparkle4(d, 1005, 550, 6, (255, 250, 210))
        d.rectangle([0, FLOOR_Y - 26, W, FLOOR_Y], fill=(110, 105, 140))
        fc = (85, 70, 95)
        fl = vgrad(fc, darker(fc, 30), W, H - FLOOR_Y).convert("RGBA"); bg.alpha_composite(fl, (0, FLOOR_Y)); d = ImageDraw.Draw(bg)
        d.ellipse([300, 1150, 980, 1290], fill=(120, 90, 130)); d.ellipse([340, 1165, 940, 1275], fill=(140, 105, 150))
        return bg
    if theme == "moon": return bedroom_bg(True)
    if theme == "sunrise": return bedroom_bg(False)
    return None

# ---------------------------------------------------------------- lyrics
COLW = {"shortest": ORANGE, "day": YEL, "the": WHITE, "sun": YEL, "sinks": ORANGE, "low": ORANGE, "pip": PIPC, "says": WHITE,
        "wait": PINK, "don't": PINK, "go": PINK, "orange": ORANGE, "sky": ICE, "and": WHITE, "pinky": PINK, "glow": YEL,
        "time": WHITE, "for": WHITE, "home": WARM, "through": WHITE, "crunchy": ICE, "snow": ICE, "click": YEL,
        "torch": RED, "makes": WHITE, "circles": YEL, "bright": YEL, "shadows": LAV, "on": WHITE, "wall": LAV,
        "tonight": LAV, "bunny's": BUNC, "ears": BUNC, "flop": BUNC, "hop": BUNC, "chicky": YEL, "wings": YEL,
        "flap": YEL, "then": WHITE, "stop": RED, "longest": LAV, "night": LAV, "moon": YEL, "is": WHITE, "round": YEL,
        "stars": YEL, "are": WHITE, "twinkling": YEL, "all": WHITE, "around": WHITE, "cosy": PINK, "blankets": PINK,
        "warm": ORANGE, "deep": PINK, "close": LAV, "your": WHITE, "eyes": LAV, "to": WHITE, "sleep": LAV,
        "morning": YEL, "comes": WHITE, "back": YEL, "peeking": ORANGE, "curtain": BLUE, "crack": ORANGE,
        "each": WHITE, "new": YEL, "from": WHITE, "now": WHITE, "you'll": WHITE, "see": WHITE, "longer": YEL,
        "light": YEL, "you": PINK, "me": PIPC, "soon": WHITE, "will": WHITE, "shine": YEL, "more": WHITE,
        "sing": PINK, "with": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def pip_wave_flip(t): return 120 if (math.floor(t / (2 * E)) % 2 == 0) else 70

def outdoor_frame(sky, sun_xy, sun_r, night_a, house=False, moon=None, stars=0.0, t=0.0, seed=1, face=False, win=False):
    img = sky.copy()
    d = ImageDraw.Draw(img)
    if stars > 0:
        for k, (x, y) in enumerate(STAR_TW):
            if k / len(STAR_TW) < stars:
                sparkle4(d, x, y * 0.6 + 200, 6 + 4 * math.sin(t * 3 + k), (255, 250, 220))
    if moon: big_moon(d, moon[0], moon[1], moon[2])
    if sun_xy:
        glow(img, sun_xy[0], sun_xy[1], sun_r * 2.4, (255, 200, 120), 110, 6)
        sun_face(ImageDraw.Draw(img), sun_xy[0], sun_xy[1], sun_r, (255, 200, 60), face)
    img.alpha_composite(outdoor_fg(seed, house))
    tint(img, (30, 30, 90), night_a)
    if house and win:
        d = ImageDraw.Draw(img)
        glow(img, 616, 952, 60, (255, 220, 120), 120 * win, 4)
        d.rectangle([598, 935, 634, 970], fill=blend((120, 130, 170), (255, 225, 120), win))
    return img

def scene_intro(t):
    # time-lapse: the low sun drops, sky goes to night, stars pop on the title words, moon glides up
    q = _sm(prog(t, 0.0, 1.05)); n = _sm(prog(t, 0.6, 0.8))
    sky = sky_mix([("day", 1), ("sunset", min(1, q * 1.6)), ("night", n)])
    sun_xy = (790 - 120 * q, 700 + 430 * q) if q < 1 else None
    mq = _sm(prog(t, 1.6, 2.2))
    img = outdoor_frame(sky, sun_xy, 80, 80 * n, False, (300, 760 - 220 * mq, 80) if t > 1.6 else None, 0, t, 2)
    d = ImageDraw.Draw(img)
    for k, st in enumerate(TITLE_T):   # star pops per title word
        if t >= st:
            rng = random.Random(k + 30)
            for j in range(4):
                x, y = rng.uniform(60, 1020), rng.uniform(440, 860)
                p = min(1.2, pop_in(t, st + j * 0.05, 0.35))
                sparkle4(d, x, y, (16 + 5 * math.sin(t * 4 + j + k)) * p, (255, 250, 210))
    hb = hop_arc(t, [TITLE_T[4] + 0.1], 0.4, 34)
    look = t >= TITLE_T[0]
    draw_bunny(img, t, BUN_X, 1238, BUN_S, "up" if t >= TITLE_T[4] and int(t * 6) % 2 == 0 else "down", hb)
    draw_chick(img, t, CHK_X, 1236, CHK_S, t >= TITLE_T[4] and int(t * 6) % 2 == 1, hop_arc(t, [TITLE_T[4] + 0.3], 0.4, 30))
    draw_pip(img, t, PIP_X, 1235, 0.7, flip_override=(150 if t >= TITLE_T[4] else (pip_wave_flip(t) if look else 60)),
             joy=t >= TITLE_T[4], lift=hop_arc(t, [TITLE_T[4]], 0.5, 60))
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    if t >= 0.75:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.75) / 0.6)) + 0.03 * math.sin(math.pi * ph)
        outlined(d, (540, 130), "LONGEST NIGHT!", fit_font(d, "LONGEST NIGHT!", int(124 * sc), 1000), (190, 200, 255), stroke=DEEP, sw=14, anchor="mm")
        outlined(d, (540, 268), "SING WITH PIP!", fit_font(d, "SING WITH PIP!", int(120 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "Winter solstice: 21 December"
        outlined(d, (540, 380), s3, fit_font(d, s3, int(56 * sc), 1000), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        outlined(d, (540, 250), "Where is the sun going?", fit_font(d, "Where is the sun going?", int(84 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def scene_sunset(t):
    th = "sunset"
    sink0, sink1 = wt1(th, 0, "sun"), line_e(th, 0) + 0.6
    sq = _sm(prog(t, sink0, sink1 - sink0))
    s2 = _sm(prog(t, line_t(th, 2) - 0.3, 1.2))     # orange + pink
    s3 = _sm(prog(t, line_t(th, 3) - 0.3, 1.4))     # dusk
    sky = sky_mix([("day", 1), ("sunset", max(0.45 * sq, s2)), ("dusk", s3)])
    # the sun sinks low; after "wait" it pauses a moment, then slides behind the hill
    wq = _sm(prog(t, wt1(th, 1, "wait"), 0.3)) * (1 - _sm(prog(t, line_e(th, 1), 0.8)))
    sy = 720 + 220 * sq + 200 * _sm(prog(t, line_e(th, 1), 2.2)) - 30 * wq
    img = outdoor_frame(sky, (820, sy) if sy < 1150 else None, 78, 60 * s3, True, None, s3, t, 4, face=True, win=s3)
    # footprints + walk home on line 4
    steps = steps_t()
    wq4 = _sm(prog(t, steps[0] - 0.1, steps[-1] - steps[0] + 0.5))
    px, bx, cx = PIP_X + 190 * wq4, BUN_X - 40 + 150 * wq4, CHK_X - 40 + 90 * wq4
    fx = [PIP_X + 190 * _sm(prog(st, steps[0] - 0.1, steps[-1] - steps[0] + 0.5)) - 40 for st in steps]
    footprints(img, t, steps, fx, 1215)
    hops = hop_arc(t, steps, 0.36, 26)
    wait_t = wt1(th, 1, "wait")
    flip = 150 if wait_t - 0.1 <= t < line_e(th, 1) + 0.2 else (60 if t < line_t(th, 3) else pip_wave_flip(t))
    lean = 10 if wait_t - 0.1 <= t < line_e(th, 1) + 0.2 else 0
    draw_bunny(img, t, bx, 1238, BUN_S, "up" if line_t(th, 2) <= t < line_e(th, 2) and int(t * 4) % 2 == 0 else "down", hops * 0.9)
    draw_chick(img, t, cx, 1236, CHK_S, line_t(th, 2) <= t < line_e(th, 2) and int(t * 4) % 2 == 1, hops * 0.8)
    draw_pip(img, t, px, 1235, PIP_S, bob_amp=12, flip_override=flip, lean=lean, lift=hops, joy=line_t(th, 2) <= t < line_t(th, 3))
    sound_bubble(img, t, wait_t, "WAIT, SUN!", px + 140, 900, PINK, line_e(th, 1) + 0.3 - wait_t, 64)
    burst2(img, t, wt1(th, 0, "low"), "LOW!", 820, 1000, ORANGE, 0.9, 80, DEEP)
    if line_t(th, 2) <= t < line_e(th, 2) + 0.3:
        twinkles(img, t, wt1(th, 2, "glow"), (600, 600, 1040, 950), 8, 1.2, 3)
    burst2(img, t, wt1(th, 2, "orange"), "ORANGE!", 780, 640, ORANGE, 0.9, 72, DEEP)
    burst2(img, t, wt1(th, 2, "pinky"), "PINK!", 820, 760, PINK, 0.9, 72, DEEP)
    for k, st in enumerate(steps):
        sound_bubble(img, t, st, "CRUNCH!", fx[k] + 30, 1110, ICE, 0.5, 46)
    burst2(img, t, wt1(th, 1, "go", 1) + 0.2, "Bye bye, sun!", 640, 900, YEL, 1.0, 64, DEEP)
    draw_label(img, t, th)
    return img

def scene_shadow(t):
    th = "shadow"
    img = bg_cached("shadow").copy()
    on_t = wt1(th, 0, "click")
    on = _sm(prog(t, on_t, 0.12))
    cx, cy, r = CIRC
    if on > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for j in range(6):
            rr = r + 60 - j * 12
            ld.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 230, 150, int(18 * on)))
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 236, 170, int(245 * on)))
        img.alpha_composite(lay)
        # shadows inside the circle
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        col = (36, 32, 74, 235)
        a1, a2, a3 = line_t(th, 1) - 0.15, line_t(th, 2) - 0.15, line_t(th, 3) - 0.15
        if a1 <= t < a2:
            fl = pip_wave_flip(t) if t >= wt1(th, 1, "wall") else 20
            sil = silhouette("pip", fl)
            k = 0.95 * min(1, _sm(prog(t, a1, 0.3)) * 0.4 + 0.6)
            s2 = sil.resize((int(sil.width * k), int(sil.height * k)), Image.LANCZOS)
            bob = 14 * abs(math.sin(math.pi * beat_info(t)[1]))
            sh.alpha_composite(s2, (int(cx - s2.width / 2), int(cy + 210 - s2.height - bob)))
        elif a2 <= t < a3:
            fq = _sm(prog(t, wt1(th, 2, "flop"), 0.35)) * (1 - _sm(prog(t, wt1(th, 2, "hop"), 0.3)))
            hop = hop_arc(t, [wt1(th, 2, "hop"), wt1(th, 2, "hop") + 0.45], 0.4, 60)
            shadow_bunny(sd, cx, cy - 20 - hop, 0.95, fq, col)
        elif t >= a3:
            ft, stp = wt1(th, 3, "flap"), wt1(th, 3, "stop")
            flap = (0.5 + 0.5 * math.sin((t - ft) * 26)) if ft <= t < stp else 0.0
            shadow_chick(sd, cx, cy + 10, 0.9, flap, col)
        m = Image.new("L", img.size, 0); ImageDraw.Draw(m).ellipse([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], fill=255)
        sh.putalpha(ImageChops.multiply(sh.split()[3], m))
        img.alpha_composite(sh)
    else:
        tint(img, (5, 5, 25), 90)
    # characters on the floor
    hb_b = hop_arc(t, [wt1(th, 2, "hop"), wt1(th, 2, "hop") + 0.45], 0.4, 40)
    bunny_up = line_t(th, 2) - 0.1 <= t < line_e(th, 2) + 0.3
    draw_bunny(img, t, BUN_X, 1238, BUN_S, "up" if bunny_up else "down", hb_b)
    ft, stp = wt1(th, 3, "flap"), wt1(th, 3, "stop")
    chick_w = (ft <= t < stp and int(t * 12) % 2 == 0)
    draw_chick(img, t, CHK_X, 1236, CHK_S, chick_w, hop_arc(t, [stp], 0.35, 24))
    flip = 60 if t < line_t(th, 1) - 0.15 or t >= line_t(th, 2) - 0.15 else (pip_wave_flip(t) if t >= wt1(th, 1, "wall") else 60)
    ret, tilt = draw_pip(img, t, PIP_X, 1235, PIP_S, bob_amp=10, sway=3, flip_override=flip, joy=on > 0 and t < line_t(th, 1))
    hx, hy = flipper_tip(1, flip, PIP_X, 1235, PIP_S, ret, tilt)
    ang = math.atan2(cy - hy, cx - hx)
    lens = (hx + math.cos(ang) * 86, hy + math.sin(ang) * 86)
    light_cone(img, lens, on)
    torch(img, hx, hy, ang)
    if on > 0 and t < on_t + 0.3:
        glow(img, lens[0], lens[1], 70, (255, 250, 200), 160, 4)
    burst2(img, t, on_t, "CLICK!", 380, 960, YEL, 0.8, 84, DEEP)
    burst2(img, t, wt1(th, 0, "circles"), "A CIRCLE OF LIGHT!", 600, 1010, WARM, 1.0, 60, DEEP)
    burst2(img, t, wt1(th, 1, "shadows"), "MY SHADOW!", 600, 1010, LAV, 1.0, 70, DEEP)
    sound_bubble(img, t, wt1(th, 2, "flop"), "FLOP!", BUN_X, 930, BUNC, 0.6, 56)
    sound_bubble(img, t, wt1(th, 2, "hop"), "HOP!", BUN_X + 20, 900, BUNC, 0.7, 56)
    sound_bubble(img, t, ft, "FLAP FLAP!", CHK_X - 60, 1020, GOLD, stp - ft, 52)
    burst2(img, t, stp, "STOP!", CHK_X - 80, 1020, RED, 0.9, 74, WHITE)
    draw_label(img, t, th)
    return img

STARS_WIN = [(80, 70), (520, 90), (200, 210), (560, 230), (300, 60), (440, 330), (90, 330), (360, 180)]
def scene_moon(t):
    th = "moon"
    img = bg_cached("moon").copy()
    mq = _sm(prog(t, verse_t(th), wt1(th, 0, "moon") - verse_t(th) + 0.2))
    stt = star_times()
    def extra(win, d, w, h):
        stars_field(d, 30, (0, 0, w, h * 0.8), 5, 2.4)
        for k, (x, y) in enumerate(STARS_WIN):
            if t >= stt[k]:
                p = min(1.3, pop_in(t, stt[k], 0.35))
                r = (16 + 6 * math.sin(t * 3.4 + k * 1.3)) * p
                d.polygon(star_pts(x, y, r, 0.45, 0.2 * math.sin(t + k)), fill=(255, 235, 120))
        mx, my = 430, int(h + 120 - (h + 120 - 200) * mq)
        glow(win, mx, my, 190, (255, 250, 210), 90, 5)
        big_moon(ImageDraw.Draw(win), mx, my, 110)
    win = window_view(t, "night", extra)
    img.alpha_composite(win, (WIN[0], WIN[1]))
    window_frame(img)
    curtains(img, 1.0, (110, 120, 210))
    ring_hl(img, t, wt1(th, 0, "round") - 0.05, line_t(th, 1) - 0.1, WIN[0] + 430, WIN[1] + 200, 150, YEL)
    # in bed
    bq = _sm(prog(t, wt1(th, 2, "cosy") - 0.1, 0.8))
    top = 1240 - (1240 - 1090) * bq
    sleep = t >= wt1(th, 3, "eyes")
    draw_bunny(img, t, 340, 1175, 0.52, "down", 0, eyes_closed=sleep, no_shadow=True)
    draw_chick(img, t, 750, 1120, 0.48, False, 0, eyes_closed=sleep, no_shadow=True)
    draw_pip(img, t, 540, 1200, 0.62, bob_amp=6 if not sleep else 2, sway=3 if not sleep else 1, flip_override=(60 if t < line_t(th, 1) else 120 if t < line_t(th, 2) else 10),
             no_shadow=True, expr="calm" if sleep else None, mouth=False if sleep else None, joy=line_t(th, 1) <= t < line_t(th, 2))
    blanket(img, top)
    burst2(img, t, wt1(th, 0, "round"), "ROUND!", 820, 960, YEL, 0.9, 74, DEEP)
    burst2(img, t, wt1(th, 1, "twinkling"), "TWINKLE!", 540, 960, YEL, 1.0, 70, DEEP)
    burst2(img, t, wt1(th, 2, "warm"), "SNUG!", 540, 960, PINK, 0.9, 74, DEEP)
    if sleep:
        zzz(img, t, wt1(th, 3, "sleep"), 600, 960, 1)
        zzz(img, t, wt1(th, 3, "sleep") + 0.3, 380, 1000, 2)
    burst2(img, t, wt1(th, 3, "sleep"), "Night night!", 540, 900, LAV, 1.2, 70, DEEP)
    draw_label(img, t, th)
    return img

def scene_sunrise(t):
    th = "sunrise"
    img = bg_cached("sunrise").copy()
    m_t = wt1(th, 0, "morning"); cur_t = wt1(th, 1, "curtain")
    sq = _sm(prog(t, m_t, line_e(th, 2) - m_t))
    oq = _sm(prog(t, cur_t, 0.8))
    def extra(win, d, w, h):
        sx, sy = 400, h + 90 - 330 * sq
        glow(win, sx, sy, 200, (255, 230, 150), 120, 6)
        sun_face(d, sx, sy, 90, (255, 200, 60), True)
        for k in range(3):
            cloud(d, 90 + k * 210, 110 + 40 * (k % 2), 0.55, (255, 245, 240))
    win = window_view(t, "dawn", extra)
    img.alpha_composite(win, (WIN[0], WIN[1]))
    window_frame(img)
    # a golden crack of light, then the sunbeam on the bed
    if oq < 1:
        bm = _sm(prog(t, verse_t(th), 0.6)) * (1 - oq)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        mid = (WIN[0] + WIN[2]) / 2
        ld.polygon([(mid - 8, WIN[1]), (mid + 8, WIN[1]), (mid + 160, 1240), (mid - 60, 1240)], fill=(255, 225, 120, int(90 * bm)))
        img.alpha_composite(lay)
    curtains(img, oq, (110, 150, 230))
    if oq < 1:
        d = ImageDraw.Draw(img); mid = (WIN[0] + WIN[2]) / 2
        g = 0.6 + 0.4 * math.sin(t * 8)
        d.rectangle([mid - 7, WIN[1] - 50, mid + 7, WIN[3] + 60], fill=(255, 235, 140))
        if m_t - 0.2 <= t < cur_t + 0.4:
            glow(img, mid, (WIN[1] + WIN[3]) / 2, 120 * g, (255, 230, 140), 90, 4)
    if oq > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(WIN[0], WIN[1]), (WIN[2], WIN[1]), (WIN[2] + 120, 1240), (WIN[0] - 120, 1240)], fill=(255, 230, 150, int(55 * oq)))
        img.alpha_composite(lay)
    awake = t >= m_t
    bq = _sm(prog(t, cur_t, 0.8))
    top = 1090 + 150 * bq
    stretch = wt1(th, 0, "back") - 0.1 <= t < line_t(th, 1)
    cheer = t >= line_t(th, 3) - 0.1
    hb = hop_arc(t, [wt1(th, 3, "longer"), wt1(th, 3, "light"), wt1(th, 3, "me")], 0.38, 34) if cheer else 0
    draw_bunny(img, t, 340, 1175, 0.52, "up" if (cheer and int(t * 6) % 2 == 0) or stretch else "down", hb, eyes_closed=t < wt1(th, 0, "sun"), no_shadow=True)
    draw_chick(img, t, 750, 1120, 0.48, (cheer and int(t * 6) % 2 == 1) or stretch, hb * 0.8, eyes_closed=t < wt1(th, 0, "sun"), no_shadow=True)
    draw_pip(img, t, 540, 1200, 0.62, bob_amp=8 if awake else 2, sway=3, no_shadow=True,
             flip_override=(150 if stretch or cheer else (10 if not awake else 60)), expr=None if awake else "calm",
             mouth=False if not awake else None, joy=awake and (stretch or cheer), lift=hb)
    blanket(img, top)
    if not awake: zzz(img, t, verse_t(th), 600, 960, 3)
    burst2(img, t, m_t, "GOOD MORNING!", 540, 900, YEL, 1.1, 72, DEEP)
    burst2(img, t, wt1(th, 0, "back"), "THE SUN IS BACK!", 540, 1010, ORANGE, 1.0, 64, DEEP)
    burst2(img, t, cur_t, "SWISH!", 540, 960, BLUE, 0.8, 74, WHITE)
    gt = wt1(th, 2, "see")
    if gt - 0.2 <= t < line_e(th, 3) + 0.4:
        d = ImageDraw.Draw(img)
        a, b = day_span(t)
        for x, s in ((hour_x(a), -1), (hour_x(b), 1)):
            ax = x + s * 20 * math.sin(t * 6)
            d.polygon([(ax + s * 40, 420), (ax, 395), (ax, 445)], fill=YEL, outline=DEEP)
    burst2(img, t, wt1(th, 3, "longer"), "LONGER DAYS!", 540, 960, YEL, 1.2, 78, DEEP)
    confetti(img, t, wt1(th, 3, "me"), 1.8, 26, 5, 420)
    draw_label(img, t, th)
    return img

def outro_t(): return 18 * BAR

def scene_outro(t):
    end_t = 20 * BAR
    img = outdoor_frame(sky_img("dawn"), (830, 640 + 8 * math.sin(t * 2)), 95, 0, True, None, 0, t, 6, face=True)
    hb = hop_arc(t, [wt1("outro", 0, "night"), wt1("outro", 1, "bright"), end_t], 0.4, 40)
    beat_flip = pip_wave_flip(t)
    draw_bunny(img, t, BUN_X, 1238, BUN_S, "up" if int(t * 3) % 2 == 0 else "down", hb)
    draw_chick(img, t, CHK_X, 1236, CHK_S, int(t * 3) % 2 == 1, hb * 0.8)
    draw_pip(img, t, PIP_X, 1235, 0.66, flip_override=(beat_flip if t >= end_t else (150 if t >= wt1("outro", 1, "soon") else 120)), joy=True, lift=hb)
    twinkles(img, t, wt1("outro", 1, "shine"), (650, 480, 1010, 820), 10, 1.4, 5)
    burst2(img, t, wt1("outro", 0, "shortest"), "SHORT DAY", 380, 760, YEL, 1.2, 76, DEEP)
    burst2(img, t, wt1("outro", 0, "longest"), "LONG NIGHT", 420, 880, LAV, 1.3, 76, DEEP)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, "day")
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 110), "WINTER SOLSTICE!", fit_font(d, "WINTER SOLSTICE!", int(104 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        outlined(d, (540, 205), "Shortest day, longest night!", fit_font(d, "Shortest day, longest night!", 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "sunset": scene_sunset, "shadow": scene_shadow, "moon": scene_moon,
            "sunrise": scene_sunrise, "outro": scene_outro}

@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def scene_frame(theme, t):
    img = SCENE_FN[theme](t)
    if theme != "intro" or True:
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
