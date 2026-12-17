"""Sing with Pip #62 — "Sledding Hill! Count with Pip!" — original COUNTING song: friends pile onto a red sled one by one
(Pip = 1, Bunny = 2, Chicky = 3, Little Seal = 4) and whoosh down a snowy hill after every count.
Original rhyme, original tune (F major, 72 BPM, "alpine sled trot": FM horn off-beat chords (oom-PAH), tuba-ish
round bass on 1 + 3 with gallop pickups, temple-block gallop clip-clop, sleigh-jingle shaker eighths, cowbell on 1,
soft kick, xylophone answers + a rising xylophone note on every counted number, slide-whistle on each ride).
Verses I-iii-IV-V (F-Am-Bb-C), intro IV-V, outro IV-V-I.
Intro hook = the whole gang (4 on the sled) zooms down the hill in the first second ("WHEEE!"), then the title card.
Each verse: L1 a new friend arrives (Pip pulls the sled up / Bunny hops up / Chicky waddles up / Seal slides in on its
belly), L2 the invitation, L3 the friend hops on + number badges count everyone on the sled, L4 the ride down the
hill (speed lines, snow spray, bumps, snow poof landing). SLED COUNT strip fills one seat per verse.
NEW kit: smootherstep snowy hill + mountains + pines per-verse sky (bg cache), red toboggan with curled front + side
panel that hides the riders' feet (riders "sit"), rotated sled group pasted at the slope angle (group_img/pivot),
Little Seal (new original character), sled tracks, snow spray, speed lines, SLED COUNT strip.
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
STEEL = (200, 210, 225)
SEALC = (150, 166, 190)
THEMES = ["one", "two", "three", "four"]
TNAME = {"one": "1 ON THE SLED!", "two": "2 ON THE SLED!", "three": "3 ON THE SLED!", "four": "4 ON THE SLED!"}
TCOL = {"one": (90, 165, 255), "two": (185, 130, 245), "three": (255, 205, 40), "four": (120, 200, 255)}
SUB = {"one": ["Up, up the snowy hill!", "Pull, pull, pull!", "Pip sits down... 1!", "1, 2, 3... WHEEE!"],
       "two": ["Here comes Bunny!", "Can I ride too?", "1, 2... TWO!", "Hold on tight!"],
       "three": ["Here comes Chicky!", "Squeeze in!", "1, 2, 3... THREE!", "Bumpy, bumpy!"],
       "four": ["Look! Little Seal!", "Can I play?", "1, 2, 3, 4... FOUR!", "All the way down!"]}
SKY = {"intro": ((120, 190, 255), (215, 238, 255)), "one": ((130, 195, 255), (220, 240, 255)),
       "two": ((190, 160, 240), (255, 215, 230)), "three": ((90, 200, 240), (210, 248, 255)),
       "four": ((255, 170, 120), (255, 225, 170)), "outro": ((150, 170, 255), (255, 210, 225))}
RIDERS = ["pip", "bunny", "chick", "seal"]
SEAT_X = {"pip": 110, "bunny": 25, "chick": -48, "seal": -118}
RCOL = {"pip": PIPC, "bunny": BUNC, "chick": (255, 200, 40), "seal": (120, 160, 210)}

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (F major; line chords F | Am | Bb | C)
M1 = ["C5", "C5", "A4", "C5", "D5", "C5", "A4"]
M2 = ["E5", "D5", "C5", "A4", "C5", "E5", "C5"]
M3 = ["D5", "D5", "F5", "D5", "C5", "A#4", "D5"]
M4 = ["C5", "D5", "E5", "G5", "E5", "D5", "C5"]
MO1 = ["A#4", "D5", "F5", "F5", "D5", "C5", "A#4"]
MO2 = ["C5", "E5", "G5", "E5", "F5", "A5", "F5"]
VERSES = [
    ("one", ["Up the snow-y hill we go,", "Pull the lit-tle sled with me,", "Pip sits down, that's num-ber one!", "One, two, three, push off, and whee!"]),
    ("two", ["Bun-ny hops up through the snow,", "Can I ride the sled with you?", "Hop be-hind me, that makes two!", "Hold on tight and down we zoom!"]),
    ("three", ["Chick-y wad-dles up the hill,", "Squeeze in, there is room for you!", "Pip and Bun-ny, Chick makes three!", "Bump-y, bump-y, down we go!"]),
    ("four", ["Lit-tle Seal comes slid-ing by,", "Can I play? Oh yes, hop on!", "One, two, three, and Seal makes four!", "Long-est ride, all the way down!"]),
]
OUTRO = ["One, two, three, four on the sled,", "Count-ing friends is fun! Hoo-ray!"]
TITLE_WORDS = ["Sledding", "Hill!", "Count", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("one", 2, 6), ("two", 6, 10), ("three", 10, 14), ("four", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.2 * E for k in range(5)]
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
NEWBIE = {"one": "pip", "two": "bunny", "three": "chick", "four": "seal"}
def hopon_t(th):
    """when the new friend lands on the sled."""
    if th == "one": return wt1("one", 2, "sits")
    if th == "two": return wt1("two", 2, "hop")
    if th == "three": return wt1("three", 2, "pip")
    return wt1("four", 2, "seal")

def count_marks(th):
    """[(time, rider, number)] badges during line 3."""
    if th == "one": return [(wt1("one", 2, "one"), "pip", 1)]
    if th == "two": return [(wt1("two", 2, "that"), "pip", 1), (wt1("two", 2, "two"), "bunny", 2)]
    if th == "three": return [(wt1("three", 2, "pip"), "pip", 1), (wt1("three", 2, "bunny"), "bunny", 2), (wt1("three", 2, "three"), "chick", 3)]
    return [(wt1("four", 2, "one"), "pip", 1), (wt1("four", 2, "two"), "bunny", 2), (wt1("four", 2, "three"), "chick", 3), (wt1("four", 2, "four"), "seal", 4)]

def ride_t(th):
    if th == "one": return wt1("one", 3, "push")
    if th == "two": return wt1("two", 3, "down")
    if th == "three": return wt1("three", 3, "bumpy")
    return wt1("four", 3, "longest")

def ride_e(th):
    return max(ride_t(th) + 1.6, line_e(th, 3) + 0.25)

def bump_times(th):
    if th == "three": return word_times("three", 3, "bumpy") + [wt1("three", 3, "go")]
    if th == "four": return [wt1("four", 3, "way"), wt1("four", 3, "down")]
    return []

def sfx_events():
    ev = []
    for th in THEMES:
        ev.append((hopon_t(th), ("hop", 0)))
        for st, r, n in count_marks(th): ev.append((st, ("count", n)))
        ev.append((ride_t(th), ("ride", 0)))
        for st in bump_times(th): ev.append((st, ("bump", 0)))
        ev.append((ride_e(th) - 0.2, ("land", 0)))
    for k in range(3): ev.append((wt1("one", 3, ["one", "two", "three"][k]), ("count", k + 1)))
    ev.append((wt1("one", 0, "up"), ("step", 0)))
    for k, w in enumerate(["pull", "little", "sled", "me"]): ev.append((wt1("one", 1, w), ("step", k)))
    for k, w in enumerate(["bunny", "hops", "through", "snow"]): ev.append((wt1("two", 0, w), ("boing", k)))
    for k, w in enumerate(["chicky", "waddles", "the", "hill"]): ev.append((wt1("three", 0, w), ("peep", k)))
    ev.append((wt1("four", 0, "sliding"), ("slide", 0)))
    ev.append((wt1("four", 1, "play"), ("honk", 0)))
    for k, w in enumerate(["one", "two", "three", "four"]): ev.append((wt1("outro", 0, w), ("count", k + 1)))
    ev.append((wt1("outro", 1, "hooray"), ("tada", 0)))
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(62)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def horn(m, d=0.34):   # soft FM horn (brass-ish: modulator index swells with the attack)
        t = T(d); f = midi_f(m)
        idx = 1.2 * np.minimum(1, t / 0.05) * np.exp(-t * 2)
        y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
        return y * np.minimum(1, t / 0.035) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def tuba(m, d=0.42):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)
        return y * np.minimum(1, t / 0.02) * np.exp(-t * 3) * np.clip((d - t) / 0.06, 0, 1)
    @functools.lru_cache(None)
    def xylo(m, d=0.5):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 25)
        return y * np.minimum(1, t / 0.001)
    @functools.lru_cache(None)
    def glock(m, d=0.6):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.3); f = 50 + 50 * np.exp(-t * 26)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
    def noise_hp(d, k=4, seed=0):
        x = np.random.default_rng(seed).standard_normal(int(d * SR))
        return x - np.convolve(x, np.ones(k) / k, "same")
    def noise_lp(d, k=12, seed=None):
        g = rng if seed is None else np.random.default_rng(seed)
        return np.convolve(g.standard_normal(int(d * SR)), np.ones(k) / k, "same")
    @functools.lru_cache(None)
    def block(hi=0):   # temple block clip-clop
        t = T(0.08); f = 820 if hi else 620
        return np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + 0.3 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def jingle(k=0):   # sleigh-jingle shaker
        t = T(0.16); x = noise_hp(0.16, 2, 80 + k)
        tone = sum(np.sin(2 * np.pi * fr * t + j) for j, fr in enumerate((5200, 6100, 7300))) * 0.15
        return (x * 0.6 + tone) * np.exp(-t * 28)
    @functools.lru_cache(None)
    def cowbell():
        t = T(0.25); return (np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))) * 0.3 * np.exp(-t * 14)
    def cymbal(d=1.2):
        t = T(d); return noise_hp(d, 2, 9) * np.exp(-t * 3.5) * 0.5
    def whoosh(d=0.5):
        t = T(d); return noise_lp(d, 7) * np.sin(np.pi * t / d) ** 2 * 1.5
    def slide_whistle(d=0.9, f0=1700, f1=600):
        t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.3 + 18 * np.sin(2 * np.pi * 6 * t)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * noise_lp(d, 3, 21)
        return y * np.minimum(1, t / 0.04) * np.clip((d - t) / 0.1, 0, 1)
    def boing(d=0.4, up=1):
        t = T(d); f = 220 + 260 * up * np.sin(np.pi * t / d * 0.6) * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    def thump():
        t = T(0.18); f = 90 + 60 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    def poof(d=0.5):
        t = T(d); return noise_lp(d, 20, 33) * np.exp(-t * 7) * 1.4
    def crunch(k):
        t = T(0.12); return noise_lp(0.12, 5, 40 + k) * np.exp(-t * 30)
    def peep(k):
        t = T(0.12); f = 2000 + 500 * np.sin(np.pi * t / 0.12) + 100 * k
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12)
    def honk():
        t = T(0.22); f = 380 - 80 * t / 0.22
        ph = np.cumsum(f) / SR; y = 2 * (ph % 1) - 1
        y = np.convolve(y, np.ones(9) / 9, "same")
        return y * np.sin(np.pi * t / 0.22)
    def chimes(st, g=0.03):
        for j, m in enumerate([N["F6"], N["A6"], N["C7"], N["F7"]]): add(glock(m, 0.9), st + j * 0.06, g)
    def tada(st):
        for j, m in enumerate(("C5", "F5", "A5", "C6")): add(horn(N[m], 0.4 if j < 3 else 1.3), st + j * 0.08, 0.08)
        add(cymbal(1.3), st + 0.24, 0.04); chimes(st + 0.24, 0.025)

    CH = {"F": (57, 60, 65), "Am": (57, 60, 64), "Bb": (58, 62, 65), "C": (55, 60, 64)}
    RT = {"F": 41, "Am": 45, "Bb": 46, "C": 36}
    FIFTH = {"F": 48, "Am": 40, "Bb": 41, "C": 43}
    bars = [["Bb"], ["C"]] + [["F"], ["Am"], ["Bb"], ["C"]] * 4 + [["Bb"], ["C"], ["F"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR
        role = (b - 2) % 4 if 2 <= b < 18 else None
        ch = chs[0]
        if b < 20:
            if b >= 1:
                add(tuba(RT[ch]), t0, 0.32); add(tuba(FIFTH[ch]), t0 + 4 * E, 0.28)
                add(tuba(RT[ch] + 2 if ch != "C" else 38, 0.18), t0 + 3.5 * E, 0.14)   # gallop pickup
                for k in (2, 6):
                    for m in CH[ch]: add(horn(m, 0.3), t0 + k * E, 0.028)
            if b >= 2:
                add(kick(), t0, 0.15); add(kick(), t0 + 4 * E, 0.12)
                add(cowbell(), t0, 0.025)
                for k in (0, 2, 4, 6):
                    add(block(0), t0 + k * E, 0.05); add(block(1), t0 + (k + 1) * E, 0.04); add(block(1), t0 + (k + 1.5) * E, 0.035)
            for k in range(8): add(jingle(k % 4), t0 + k * E, 0.035 if k % 2 else 0.05)
            if role in (1, 2) or b == 18:
                cv = CH[ch]
                lick = [cv[2] + 12, cv[1] + 12, cv[2] + 12, cv[0] + 24] if role == 1 else [cv[0] + 12, cv[1] + 12, cv[2] + 12, cv[1] + 24]
                for j, m in enumerate(lick): add(xylo(m, 0.4), t0 + 6 * E + j * (E * 0.5), 0.06)
        else:
            for j, m in enumerate((41, 53, 57, 60, 65, 69)): add(horn(m, 2.2), t0 + j * 0.06, 0.06)
            add(tuba(29, 2.0), t0, 0.4); add(cymbal(1.5), t0, 0.04); add(cowbell(), t0, 0.04)
    # intro hook: the gang whooshes down the hill, then a xylophone note per title word
    add(slide_whistle(0.8, 1900, 650), 0.0, 0.05); add(whoosh(0.8), 0.0, 0.09)
    add(poof(0.5), 0.72, 0.08); add(cymbal(1.0), 0.72, 0.03)
    for k in range(5):
        add(xylo(N["F5"] + [0, 4, 7, 12, 16][k], 0.6), TITLE_T[k] + 0.03, 0.08)
    add(whoosh(0.7), 2 * BAR - 0.75, 0.05)
    for st, (kind, arg) in sfx_events():
        if kind == "count":
            add(xylo(N["F5"] + [0, 0, 4, 7, 12][min(arg, 4)], 0.7), st, 0.09); add(glock(N["F6"] + [0, 0, 4, 7, 12][min(arg, 4)], 0.7), st, 0.03)
        elif kind == "hop": add(boing(0.4, 1), st - 0.1, 0.05); add(thump(), st + 0.25, 0.08)
        elif kind == "ride": add(slide_whistle(1.0), st, 0.04); add(whoosh(1.4), st, 0.08)
        elif kind == "bump": add(thump(), st, 0.10); add(boing(0.3, 0.6), st, 0.03)
        elif kind == "land": add(poof(0.6), st, 0.09); tada(st + 0.1)
        elif kind == "step": add(crunch(arg), st, 0.07)
        elif kind == "boing": add(boing(0.3, 1), st, 0.035); add(crunch(arg + 5), st + 0.15, 0.05)
        elif kind == "peep": add(peep(arg), st, 0.03); add(crunch(arg + 9), st, 0.04)
        elif kind == "slide": add(whoosh(0.9), st - 0.4, 0.06)
        elif kind == "honk": add(honk(), st, 0.05); add(honk(), st + 0.25, 0.045)
        elif kind == "tada": tada(st)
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

GROUND = 1235

# ---------------------------------------------------------------- Sledding-hill kit (NEW original designs)
K = 1.3                     # scale of the sled + riders
HX0, HX1, HY_TOP, HY_BOT = 400, 740, 870, 1185
REST_X, END_X = 265, 740
STRIP_Y = 330
SC = {k: v * K for k, v in {"pip": 0.36, "bunny": 0.36, "chick": 0.42, "seal": 0.55}.items()}
RBOT = {k: v * K for k, v in {"pip": -22, "bunny": -22, "chick": -34, "seal": -40}.items()}       # rider bottom (local, relative to the runner pivot)
RHGT = {k: v * K for k, v in {"pip": 158, "bunny": 144, "chick": 88, "seal": 110}.items()}
SEAT_X = {k: v * K for k, v in SEAT_X.items()}

def smoother(p):
    p = max(0.0, min(1.0, p)); return p * p * p * (p * (6 * p - 15) + 10)

def hill_y(x):
    return HY_TOP + (HY_BOT - HY_TOP) * smoother((x - HX0) / (HX1 - HX0))

def hill_slope(x):
    p = (x - HX0) / (HX1 - HX0)
    if p <= 0 or p >= 1: return 0.0
    return (HY_BOT - HY_TOP) / (HX1 - HX0) * 30 * p * p * (1 - p) * (1 - p)

def loc2scr(px, py, ang, lx, ly):
    th = math.radians(ang)
    return px + lx * math.cos(th) + ly * math.sin(th), py - lx * math.sin(th) + ly * math.cos(th)

@functools.lru_cache(None)
def bg_img(key, tracks=False):
    top, bot = SKY[key]
    img = vgrad(top, bot).convert("RGBA")
    d = ImageDraw.Draw(img)
    if key in ("one", "intro"): sun(d, 120, 500, 52)
    elif key == "four": sun(d, 130, 520, 64, (255, 200, 90))
    elif key == "two":
        for k, (x, y) in enumerate(((180, 470), (820, 440), (520, 520))): cloud(d, x, y, 0.8 + 0.1 * k)
    else:
        for k, (x, y) in enumerate(((240, 460), (870, 500))): cloud(d, x, y, 0.9)
    # far mountains
    mcol = blend(top, (120, 120, 190), 0.45)
    peaks = [(-60, 720), (130, 590), (330, 700), (520, 560), (720, 690), (900, 600), (1140, 720)]
    for i in range(len(peaks) - 1):
        (x0, y0), (x1, y1) = peaks[i], peaks[i + 1]
        if y1 < y0:   # a peak at (x1, y1)
            pass
    for k, (x, y) in enumerate(peaks[1:-1]):
        w = 230 + 30 * (k % 2)
        c = mcol if k % 2 == 0 else darker(mcol, 15)
        d.polygon([(x - w, 1000), (x, y), (x + w, 1000)], fill=c)
        d.polygon([(x - w * 0.28, y + (1000 - y) * 0.28), (x - w * 0.12, y + (1000 - y) * 0.22), (x, y + (1000 - y) * 0.3),
                   (x + w * 0.14, y + (1000 - y) * 0.2), (x + w * 0.28, y + (1000 - y) * 0.28), (x, y)], fill=(250, 252, 255))
    # rolling mid hills + pines
    mid = blend(SNOW, top, 0.18)
    for k in range(7):
        x = -80 + k * 200
        d.ellipse([x - 190, 860 + 30 * (k % 2), x + 190, 1100], fill=mid)
    d.rectangle([0, 950, W, 1200], fill=mid)
    rng = random.Random(len(key))
    for k in range(7):
        x = 520 + k * 85 + rng.uniform(-20, 20)
        pine(d, x, 940 + 18 * (k % 2), 0.34 + 0.06 * (k % 3), (50, 125, 95) if k % 2 else (40, 110, 85))
    # the sledding hill (smootherstep slope) + foreground snow
    pts = [(x, hill_y(x)) for x in range(-20, W + 21, 10)] + [(W + 20, H), (-20, H)]
    d.polygon(pts, fill=SNOW)
    rim = [(x, hill_y(x)) for x in range(-20, W + 21, 10)]
    d.line(rim, fill=(255, 255, 255), width=10)
    sh = blend(SNOW, (150, 180, 230), 0.35)
    for k, (x, y, w) in enumerate(((120, 870, 160), (420, 1010, 120), (650, 1150, 140), (900, 1260, 220), (300, 1240, 180), (620, 1560, 260), (150, 1650, 200))):
        d.ellipse([x - w, y, x + w, y + 22], fill=sh)
    for k, x in enumerate((40, 175)):
        pine(d, x, hill_y(x) + 4, 0.28, (45, 120, 90))
    if tracks: draw_tracks(d, END_X)
    return img

def draw_tracks(d, upto):
    if upto <= REST_X + 60: return
    for off, wdt in ((-3, 5), (9, 6)):
        pts = [(x, hill_y(x) + off) for x in np.arange(REST_X + 40, upto, 8)]
        if len(pts) > 1: d.line(pts, fill=(200, 216, 240), width=wdt)

# ---- the red sled (pivot = runner bottom centre at (380, 380) of a 760 x 760 canvas)
GS = int(760 * K) // 2 * 2; GO = GS // 2
SLED = (220, 50, 55)
@functools.lru_cache(None)
def sled_back():
    def f(d, s):
        def P(x, y): return ((GO + x * K) * s, (GO + y * K) * s)
        run = [(-168, -8), (150, -8), (182, -16), (205, -40), (212, -72), (200, -98), (182, -96)]
        d.line([P(*p) for p in run], fill=(150, 30, 40), width=int(12 * K * s), joint="curve")
        for x in (-130, -40, 50, 130): d.rectangle([*P(x - 5, -30), *P(x + 5, -8)], fill=(150, 30, 40))
        d.rounded_rectangle([*P(-180, -46), *P(178, -26)], int(8 * K * s), fill=WOOD)
        curl = [(165, -40), (200, -58), (220, -95), (214, -126), (194, -132), (184, -116)]
        d.line([P(*p) for p in curl], fill=darker(SLED, 20), width=int(24 * K * s), joint="curve")
        x, y = P(184, -116); r = 12 * K * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=darker(SLED, 20))
    return aa_layer((GS, GS), f)

@functools.lru_cache(None)
def sled_front():
    def f(d, s):
        def P(x, y): return ((GO + x * K) * s, (GO + y * K) * s)
        d.rounded_rectangle([*P(-184, -74), *P(180, -24)], int(16 * K * s), fill=SLED, outline=darker(SLED, 50), width=int(4 * K * s))
        d.rounded_rectangle([*P(-172, -56), *P(168, -48)], 4 * s, fill=(255, 235, 235))
        for k, x in enumerate((-130, -10, 110)):
            cx, cy = P(x, -38)
            d.polygon([(cx + 11 * K * s * math.cos(a), cy + 11 * K * s * math.sin(a)) if j % 2 == 0 else (cx + 5 * K * s * math.cos(a), cy + 5 * K * s * math.sin(a))
                       for j, a in enumerate(np.linspace(-math.pi / 2, 1.5 * math.pi, 11)[:-1])], fill=YEL)
    return aa_layer((GS, GS), f)

# ---- Little Seal (NEW original character)
SEAL_L = (205, 215, 230)
@functools.lru_cache(None)
def seal_img(blink=False, joy=False, flap=False):
    w, h = 240, 200
    def f(d, s):
        # tail flippers
        poly(d, s, [(48, 168), (6, 140), (14, 186), (40, 192)], fill=darker(SEALC, 20))
        poly(d, s, [(48, 175), (10, 196), (44, 198)], fill=darker(SEALC, 30))
        ell(d, s, (26, 92, 200, 198), fill=SEALC)
        ell(d, s, (70, 120, 190, 196), fill=SEAL_L)
        # front flipper
        if flap: poly(d, s, [(118, 140), (70, 92), (88, 84), (136, 132)], fill=darker(SEALC, 25))
        else: poly(d, s, [(112, 150), (92, 196), (116, 198), (136, 150)], fill=darker(SEALC, 25))
        ell(d, s, (112, 14, 226, 124), fill=SEALC)
        ell(d, s, (150, 74, 214, 116), fill=SEAL_L)
        for ex in (150, 196):
            if blink or joy: d.arc([(ex - 12) * s, 48 * s, (ex + 12) * s, 66 * s], 200, 340, fill=INK, width=5 * s)
            else:
                ell(d, s, (ex - 11, 44, ex + 11, 70), fill=INK)
                ell(d, s, (ex - 2, 48, ex + 5, 56), fill=WHITE)
        ell(d, s, (171, 74, 193, 88), fill=INK)
        d.arc([(162) * s, 84 * s, (182) * s, 102 * s], 20, 160, fill=INK, width=4 * s)
        d.arc([(182) * s, 84 * s, (202) * s, 102 * s], 20, 160, fill=INK, width=4 * s)
        for k in (-1, 1):
            for j in (-1, 1):
                x0 = 182 + k * 18
                line(d, s, [(x0, 92 + j * 4), (x0 + k * 34, 86 + j * 12)], (90, 100, 120), 2)
        ell(d, s, (128, 80, 150, 94), fill=(255, 160, 170))
        ell(d, s, (204, 80, 224, 94), fill=(255, 160, 170))
    return aa_layer((w, h), f)

_SPC = {}
def sprite_cache(kind, args, s):
    kk = (kind, args, round(s, 3))
    if kk not in _SPC:
        if len(_SPC) > 300: _SPC.clear()
        if kind == "seal": spr = seal_img(*args)
        elif kind == "pip": spr = pip_sprite(*args)
        elif kind == "bunny": spr = bunny_img(*args)
        else: spr = chick_img(*args)
        _SPC[kk] = spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)
    return _SPC[kk]

def draw_seal(img, t, x, ground, s=0.55, blink=False, joy=False, flap=False, hop=0.0, no_shadow=False):
    spr = sprite_cache("seal", (blink, joy, flap), s)
    if not no_shadow: shadow(img, x, ground, 200 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)

def rider_sprite(r, st):
    if r == "pip": return sprite_cache("pip", (st["flip"], st["mouth"], st["blink"], st["joy"]), SC["pip"])
    if r == "bunny": return sprite_cache("bunny", (st["arms"], st["blink"]), SC["bunny"])
    if r == "chick": return sprite_cache("chick", (st["wing"], st["blink"]), SC["chick"])
    return sprite_cache("seal", (st["blink"], st["joy"], st["wing"]), SC["seal"])

def singing_now(t):
    lo = last_onset(t)
    return lo is not None and t - lo < 0.16

def rider_states(t, mode):
    """mode: rest / wave / ride / joy / count / hold"""
    beat, ph = beat_info(t)
    out = {}
    for k, r in enumerate(RIDERS):
        bl = ((t + k * 0.9) % 3.4) < 0.12
        st = dict(flip=(35 if (math.floor(beat) % 2 == 0 and ph < 0.5) else 5), mouth=singing_now(t), blink=bl, joy=False,
                  arms="down", wing=False, bob=-abs(math.sin(math.pi * ph)) * 5)
        if mode in ("ride", "joy"):
            st.update(joy=True, blink=False, flip=150 if mode == "ride" else (120 if int(t * 4) % 2 == 0 else 70), arms="up",
                      wing=(int(t * 6) % 2 == 0))
        elif mode == "wave":
            st.update(flip=120 if int(t * 4) % 2 == 0 else 70, arms="up" if int(t * 3) % 2 == 0 else "down", wing=int(t * 4) % 2 == 0)
        elif mode == "hold":
            st.update(flip=60, arms="hold")
        if r != "pip": st["mouth"] = False
        out[r] = st
    return out

def sled_group(t, seated, states, lift=0.0):
    g = Image.new("RGBA", (GS, GS), (0, 0, 0, 0))
    g.alpha_composite(sled_back())
    for r in sorted(seated, key=lambda r: SEAT_X[r]):
        st = states[r]; spr = rider_sprite(r, st)
        x = GO + SEAT_X[r] - spr.width / 2
        y = GO + RBOT[r] - spr.height + st["bob"]
        comp(g, spr, x, y)
    g.alpha_composite(sled_front())
    return g

def put_group(img, g, px, py, ang):
    if abs(ang) > 0.2: g = g.rotate(ang, resample=Image.BICUBIC)
    comp(img, g, px - GO, py - GO)

def sled_pose(th, t):
    """(px, py, ang) of the sled pivot for a verse."""
    if th == "intro":
        u = smooth(t / 0.7)
    elif th == "outro":
        u = 1.0
    elif th == "one" and t < hopon_t("one") - 0.5:
        u = 1 - _sm(prog(t, verse_t("one") + 0.05, line_e("one", 1) - verse_t("one") - 0.1))
    else:
        r0, r1 = ride_t(th), ride_e(th) - 0.2
        q = prog(t, r0, r1 - r0)
        u = q * q * (3 - 2 * q) if th != "four" else (q * q * (2.2 - 1.2 * q))
    px = REST_X + (END_X - REST_X) * u
    lift = 0.0
    if th in THEMES: lift = hop_arc(t, bump_times(th), 0.35, 45)
    if th == "outro": lift = hop_arc(t, [wt1("outro", 1, "fun"), wt1("outro", 1, "hooray")], 0.4, 40)
    L = 170 * K                     # rest the sled ends on the curve (chord angle)
    yb, yf = hill_y(px - L), hill_y(px + L)
    ang = -math.degrees(math.atan2(yf - yb, 2 * L))
    return px, (yb + yf) / 2 - lift, ang, u

def seat_scr(r, px, py, ang):
    return loc2scr(px, py, ang, SEAT_X[r], RBOT[r])

def head_scr(r, px, py, ang):
    return loc2scr(px, py, ang, SEAT_X[r], RBOT[r] - RHGT[r] - 30)

def speed_fx(img, t, th, px, py, ang, u, moving):
    if not moving: return
    d = ImageDraw.Draw(img)
    a = math.radians(-ang)
    dx, dy = math.cos(a), math.sin(a)
    for k in range(5):
        off = -40 - k * 34
        ln = 90 + 40 * ((k * 37 + int(t * 20)) % 3)
        bx, by = loc2scr(px, py, ang, (-215 - (k % 2) * 30) * K, off * K)
        d.line([(bx, by), (bx - dx * ln, by - dy * ln)], fill=WHITE, width=6)
    # snow spray from the back of the runner
    ems = []
    r0 = ride_t(th) if th in THEMES else 0.0
    for st in np.arange(r0, t, 0.07):
        qx, qy, qa, qu = sled_pose(th, st)
        if 0.02 < qu < 0.99:
            ex, ey = loc2scr(qx, qy, qa, -172 * K, -6 * K)
            ems.append((st, ex, ey))
    puffs(img, t, ems, 0.55, 0.7, (-80, -70))

def climb(t, t0, t1, x0, x1):
    return x0 + (x1 - x0) * _sm(prog(t, t0, t1 - t0))

def hop_pos(t, t0, dur, a, b, h=170):
    q = prog(t, t0, dur)
    return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - h * math.sin(math.pi * q)

# ---------------------------------------------------------------- SLED COUNT strip (NEW)
SLOT_X = [300, 460, 620, 780]
def fill_t(r):
    return {"pip": wt1("one", 2, "one"), "bunny": wt1("two", 2, "two"), "chick": wt1("three", 2, "three"), "seal": wt1("four", 2, "four")}[r]

def draw_strip(img, t, focus=None):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, STRIP_Y - 66, 910, STRIP_Y + 66], 34, fill=WHITE)
    d.rounded_rectangle([178, STRIP_Y - 58, 902, STRIP_Y + 58], 30, fill=(232, 244, 255))
    g = 0.5 + 0.5 * math.sin(t * 6)
    for k, r in enumerate(RIDERS):
        x = SLOT_X[k]
        if focus == r:
            d.rounded_rectangle([x - 70 - 4 * g, STRIP_Y - 54 - 4 * g, x + 70 + 4 * g, STRIP_Y + 54 + 4 * g], 24, fill=RCOL[r])
        d.rounded_rectangle([x - 62, STRIP_Y - 46, x + 62, STRIP_Y + 46], 20, fill=WHITE, outline=(190, 210, 235), width=4)
        ft = fill_t(r)
        if t >= ft:
            p = min(1.0, pop_in(t, ft, 0.4))
            if p > 0.05:
                spr = sprite_cache(r if r != "pip" else "pip", (120, False, False, True) if r == "pip" else ((False, False, False) if r == "seal" else (("up", False) if r == "bunny" else (True, False))),
                                   {"pip": 0.2, "bunny": 0.22, "chick": 0.36, "seal": 0.4}[r] * p)
                comp(img, spr, x - 18 - spr.width / 2, STRIP_Y + 44 - spr.height)
                d = ImageDraw.Draw(img)
                outlined(d, (x + 38, STRIP_Y + 16), str(k + 1), font(46, True), RCOL[r], stroke=DEEP, sw=5, anchor="mm")
        else:
            outlined(d, (x, STRIP_Y + 2), str(k + 1), font(60, True), (215, 228, 245), stroke=(190, 205, 230), sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    last = count_marks(th)[-1][0]
    txt = TNAME[th] if t >= last else "HOW MANY ON THE SLED?"
    f = fit_font(d, txt, int(96 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th] if t >= last else YEL, stroke=DEEP, sw=12, anchor="mm")
    role = 0
    for r in (1, 2, 3):
        if t >= line_t(th, r) - 0.3: role = r
    sub = SUB[th][role]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE if role < 2 else YEL, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t, NEWBIE[th])

# ---------------------------------------------------------------- lyrics
COLW = {"up": YEL, "the": WHITE, "snowy": ICE, "hill": ICE, "we": WHITE, "go": ORANGE, "pull": ORANGE, "little": WHITE,
        "sled": RED, "with": WHITE, "me": WHITE, "pip": PIPC, "sits": WHITE, "down": ORANGE, "that's": WHITE, "number": YEL,
        "one": YEL, "two": BUNC, "three": GOLD, "four": ICE, "push": ORANGE, "off": ORANGE, "and": WHITE, "whee": PINK,
        "bunny": BUNC, "hops": BUNC, "through": WHITE, "snow": ICE, "can": WHITE, "i": WHITE, "ride": RED, "you": WHITE,
        "hop": YEL, "behind": WHITE, "makes": WHITE, "hold": ORANGE, "on": WHITE, "tight": ORANGE, "zoom": PINK,
        "chicky": GOLD, "waddles": GOLD, "squeeze": PINK, "in": WHITE, "there": WHITE, "is": WHITE, "room": WHITE, "for": WHITE,
        "chick": GOLD, "bumpy": ORANGE, "seal": ICE, "comes": WHITE, "sliding": ICE, "by": WHITE, "play": PINK, "oh": WHITE,
        "yes": GREEN, "longest": PINK, "all": WHITE, "way": WHITE, "counting": YEL, "friends": PINK, "fun": ORANGE,
        "hooray": YEL, "sledding": RED, "count": YEL}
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
def scene_verse(th, t):
    vi = THEMES.index(th)
    img = bg_img(th, vi >= 1).copy()
    d = ImageDraw.Draw(img)
    r0, r1 = ride_t(th), ride_e(th)
    hot = hopon_t(th)
    newbie = NEWBIE[th]
    px, py, ang, u = sled_pose(th, t)
    if vi == 0 and t >= r0: draw_tracks(d, px)
    seated = RIDERS[:vi] + ([newbie] if t >= hot else [])
    moving = r0 <= t < r1 - 0.2
    if moving: mode = "ride"
    elif t >= r1 - 0.2: mode = "joy"
    elif th == "two" and t >= line_t(th, 3) - 0.1: mode = "hold"
    elif line_t(th, 1) - 0.1 <= t < line_e(th, 1) + 0.1 and vi > 0: mode = "wave"
    else: mode = "rest"
    states = rider_states(t, mode)
    for k, (st, r, n) in enumerate(count_marks(th)):   # a happy bounce + flipper up on each count
        if st <= t < st + 0.45 and r in states:
            states[r]["bob"] -= 14 * math.sin(math.pi * (t - st) / 0.45)
            if r == "pip": states[r]["flip"] = 150
            if r == "bunny": states[r]["arms"] = "up"
            if r == "chick": states[r]["wing"] = True
            if r == "seal": states[r]["wing"] = True
    shadow(img, px, py + 4, 420 * K, 1.0, 45)
    put_group(img, sled_group(t, seated, states), px, py, ang)
    speed_fx(img, t, th, px, py, ang, u, moving)
    d = ImageDraw.Draw(img)
    # ------- the new friend arrives
    seat = seat_scr(newbie, px, py, ang)
    if t < hot:
        hop0 = hot - 0.45
        beat, ph = beat_info(t)
        if th == "one":
            ppx = px - 130 * K; gy = hill_y(ppx) + 24
            pulling = t < line_e("one", 1) + 0.1
            ex, ey = loc2scr(px, py, ang, -180 * K, -50 * K)
            hx, hy = ppx + 52 * K, gy - 92 * K + (-abs(math.sin(math.pi * ph)) * 10 if pulling else 0)
            if t < hop0:
                d.line([(hx, hy), ((hx + ex) / 2, max(hy, ey) + 18), (ex, ey)], fill=(120, 80, 50), width=6, joint="curve")
                draw_pip(img, t, ppx, gy, SC["pip"], bob_amp=10 if pulling else 6, flip_override=60 if pulling else None,
                         lean=-6 if pulling else 0)
                if pulling:
                    for k, w in enumerate(["pull", "little", "sled", "me"]):
                        sound_bubble(img, t, wt1("one", 1, w), "PULL!" if k % 2 == 0 else "HEAVE!", 420 + 120 * k, 620 - 30 * (k % 2), ORANGE, 0.55, 54)
            else:
                x, y = hop_pos(t, hop0, 0.45, (ppx, gy), seat, 120)
                draw_pip(img, t, x, y, SC["pip"], bob_amp=0, flip_override=150, joy=True, no_shadow=True)
        else:
            stand_x = 120 if th == "four" else 730
            if th == "four":
                x = climb(t, line_t(th, 0) - 0.35, wt1(th, 0, "by") + 0.15, -170, stand_x)
                gy = HY_TOP + 30
                sliding = t < wt1(th, 0, "by") + 0.15
                if sliding and t >= line_t(th, 0) - 0.35:
                    puffs(img, t, [(st, climb(st, line_t(th, 0) - 0.35, wt1(th, 0, "by") + 0.15, -170, stand_x) - 50, gy - 4)
                                   for st in np.arange(line_t(th, 0) - 0.3, t, 0.08)], 0.5, 0.6, (-60, -60))
            else:
                x = climb(t, line_t(th, 0) - 0.3, line_e(th, 0) + 0.15, 1010, stand_x)
                gy = hill_y(x)
            walking = line_t(th, 0) - 0.3 <= t < line_e(th, 0) + 0.15
            if t < hop0:
                hop = abs(math.sin(math.pi * 2 * beat_info(t)[0])) * (34 if th == "two" else 14) if walking and th != "four" else 0
                play = th == "four" and line_t(th, 1) - 0.1 <= t < line_e(th, 1)
                if th == "two": draw_bunny(img, t, x, gy, SC["bunny"], "up" if (not walking and int(t * 3) % 2 == 0) else "down", hop)
                elif th == "three": draw_chick(img, t, x + 6 * math.sin(t * 9) * (1 if walking else 0), gy, SC["chick"], (not walking) and int(t * 4) % 2 == 0, hop)
                else: draw_seal(img, t, x, gy, SC["seal"], False, play, play and int(t * 4) % 2 == 0, hop_arc(t, [wt1(th, 1, "play"), wt1(th, 1, "yes")], 0.35, 30))
                if th == "four" and walking: sound_bubble(img, t, wt1(th, 0, "sliding"), "WHOOSH!", 300, 640, ICE, 0.8, 60)
                if th == "four": sound_bubble(img, t, wt1(th, 1, "play"), "ARF ARF!", 260, 640, ICE, 0.7, 58)
                if th == "three" and walking:
                    for k, w in enumerate(["chicky", "waddles", "the", "hill"]):
                        sound_bubble(img, t, wt1(th, 0, w), "PEEP!", 700 + 60 * (k % 2), 760 - 20 * k, GOLD, 0.45, 46)
            else:
                x2, y2 = hop_pos(t, hop0, 0.45, (x, gy), seat, 190 if th != "four" else 110)
                if th == "two": draw_bunny(img, t, x2, y2, SC["bunny"], "up", 0, no_shadow=True)
                elif th == "three": draw_chick(img, t, x2, y2, SC["chick"], True, 0, no_shadow=True)
                else: draw_seal(img, t, x2, y2, SC["seal"], False, True, True, 0, no_shadow=True)
        # invitation: seated friends say "Hop on!"
        if vi > 0:
            hx, hy = head_scr("pip", px, py, ang)
            if th == "two": sound_bubble(img, t, wt1(th, 1, "you") + 0.05, "YES! HOP ON!", 430, 560, PIPC, 0.9, 54)
            if th == "three": sound_bubble(img, t, wt1(th, 1, "squeeze"), "SQUEEZE IN!", 430, 560, PIPC, 1.1, 54)
            if th == "four": sound_bubble(img, t, wt1(th, 1, "yes"), "YES! HOP ON!", 440, 560, PIPC, 0.9, 54)
    # ------- counting badges + big numbers
    for st, r, n in count_marks(th):
        if st <= t < r0 + 0.25:
            hx, hy = head_scr(r, px, py, ang)
            badge(img, t, st, hx, hy, n, RCOL[r])
        burst2(img, t, st, str(n), 820, 600, RCOL[r], 0.9, 170, DEEP)
    ring_hl(img, t, hot, hot + 0.6, *loc2scr(px, py, ang, SEAT_X[newbie], RBOT[newbie] - RHGT[newbie] / 2), 100, RCOL[newbie])
    if th == "one":
        for k, w in enumerate(["one", "two", "three"]):
            burst2(img, t, wt1("one", 3, w), str(k + 1), 820, 600, [YEL, PINK, ICE][k], 0.6, 170, DEEP)
        burst2(img, t, r0, "GO!", 820, 600, GREEN, 0.7, 150, DEEP)
    if th == "two": burst2(img, t, wt1(th, 3, "hold"), "HOLD ON!", 600, 560, ORANGE, 0.9, 90, DEEP)
    for st in bump_times(th): sound_bubble(img, t, st, "BUMP!", 860, 900, ORANGE, 0.5, 60)
    sound_bubble(img, t, r0 + 0.35, {"one": "WHEEE!", "two": "ZOOM!", "three": "WHEEE!", "four": "WHEEEEE!"}[th], 420, 520, TCOL[th], 1.2, 84)
    # landing
    lt = r1 - 0.2
    if t >= lt:
        fx, fy = loc2scr(px, py, ang, 200 * K, -10 * K)
        puffs(img, t, [(lt + k * 0.05, fx + 30 * k - 40, fy - 10) for k in range(5)], 1.0, 1.0, (40, -120))
        twinkles(img, t, lt, (px - 300, py - 340, px + 260, py - 40), 10, 1.4, vi + 3)
    draw_label(img, t, th)
    return img

def scene_intro(t):
    img = bg_img("intro").copy()
    px, py, ang, u = sled_pose("intro", t)
    moving = t < 0.7
    states = rider_states(t, "ride" if moving else ("joy" if t >= TITLE_T[-1] else "wave"))
    shadow(img, px, py + 4, 420 * K, 1.0, 45)
    put_group(img, sled_group(t, RIDERS, states), px, py, ang)
    if moving:
        d = ImageDraw.Draw(img)
        a = math.radians(-ang); dx, dy = math.cos(a), math.sin(a)
        for k in range(5):
            bx, by = loc2scr(px, py, ang, (-215 - (k % 2) * 30) * K, (-40 - k * 34) * K)
            d.line([(bx, by), (bx - dx * 120, by - dy * 120)], fill=WHITE, width=6)
    puffs(img, t, [(st, *loc2scr(*sled_pose("intro", st)[:3], -172 * K, -6 * K)) for st in np.arange(0, min(t, 0.7), 0.06)], 0.55, 0.7, (-80, -70))
    if t >= 0.66:
        fx, fy = loc2scr(px, py, ang, 200 * K, -10 * K)
        puffs(img, t, [(0.66 + k * 0.05, fx + 30 * k - 40, fy - 10) for k in range(5)], 1.0, 1.0, (40, -120))
    sound_bubble(img, t, 0.05, "WHEEEE!", 470, 640, RED, 0.75, 90)
    d = ImageDraw.Draw(img)
    if t >= 0.75:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.75) / 0.6)) + 0.03 * math.sin(math.pi * beat_info(t)[1])
        outlined(d, (540, 130), "SLEDDING HILL!", fit_font(d, "SLEDDING HILL!", int(122 * sc), 1000), RED, stroke=WHITE, sw=14, anchor="mm")
        outlined(d, (540, 132), "SLEDDING HILL!", fit_font(d, "SLEDDING HILL!", int(122 * sc), 1000), RED, stroke=DEEP, sw=8, anchor="mm")
        outlined(d, (540, 265), "COUNT WITH PIP!", fit_font(d, "COUNT WITH PIP!", int(110 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
        s3 = "How many friends on the sled?"
        outlined(d, (540, 380), s3, fit_font(d, s3, int(58 * sc), 1000), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        s = "How many on the sled?"
        outlined(d, (540, 250), s, fit_font(d, s, int(88 * (0.6 + 0.4 * ease_back(min(1, t / 0.35)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    for k, st in enumerate(TITLE_T):
        if k < 4:
            hx, hy = head_scr(RIDERS[3 - k] if False else RIDERS[k], px, py, ang)
            badge(img, t, st, hx, hy, k + 1, RCOL[RIDERS[k]])
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def outro_t(): return 18 * BAR

def scene_outro(t):
    end_t = 20 * BAR
    img = bg_img("outro", True).copy()
    px, py, ang, u = sled_pose("outro", t)
    fun = wt1("outro", 1, "fun"); hr = wt1("outro", 1, "hooray")
    states = rider_states(t, "joy" if t >= hr - 0.1 or t >= end_t else "wave")
    marks = [(wt1("outro", 0, w), RIDERS[k], k + 1) for k, w in enumerate(["one", "two", "three", "four"])]
    for st, r, n in marks:
        if st <= t < st + 0.45:
            states[r]["bob"] -= 14 * math.sin(math.pi * (t - st) / 0.45)
    shadow(img, px, py + 4, 420 * K, 1.0, 45)
    put_group(img, sled_group(t, RIDERS, states), px, py, ang)
    for st, r, n in marks:
        if st <= t < end_t:
            hx, hy = head_scr(r, px, py, ang)
            badge(img, t, st, hx, hy, n, RCOL[r])
    burst2(img, t, marks[-1][0], "4!", 300, 640, ICE, 1.0, 170, DEEP)
    burst2(img, t, hr, "HOORAY!", 360, 620, YEL, 1.3, 100, DEEP)
    confetti(img, t, hr - 0.1, 2.0, 30, 5, 420)
    confetti(img, t, end_t - 0.2, 3.0, 36, 7, 420)
    hearts_up(img, t, fun, 420, 760, 1.3, 6, 3)
    d = ImageDraw.Draw(img)
    if t < end_t:
        draw_strip(img, t, None)
        q = ease_back(min(1, (t - outro_t()) / 0.4))
        outlined(d, (540, 110), "4 FRIENDS!", fit_font(d, "4 FRIENDS!", int(110 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        s2 = "1, 2, 3, 4 on the sled!"
        outlined(d, (540, 205), s2, fit_font(d, s2, 58, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")
    return img


SCENE_FN = {"intro": scene_intro, "outro": scene_outro}
for _th in THEMES: SCENE_FN[_th] = functools.partial(scene_verse, _th)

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
