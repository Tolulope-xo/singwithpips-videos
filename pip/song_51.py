"""Sing with Pip #51 — "Ice Skating with Pip!" — original STORY-SONG: Pip learns to ice skate, in 4 parts.
Original rhyme, original tune (Bb major, 72 BPM bars felt as a lilting "ice waltz": two 3/4 measures per bar at 108 bpm —
oom-pah-pah: soft upright-bass pluck on beat 1, harp-plucked chord dyads on 2 + 3, glass-harmonica pad with slow
tremolo, FM music-box answer licks, finger cymbal + brushed swish percussion, harp glissandos into every verse; intro hook
= skate-blade scrape + ice "ting" + 3 music-box notes + harp gliss up). Verses I-V-vi-IV (Bb-F-Gm-Eb), intro IV-V,
outro IV-V-I.
Format: STORY-SONG in 4 parts, no refrain — GET READY (skates fly onto Pip's feet, laces zip up, helmet drops + clicks,
Grandpa Penguin holds Pip's flipper, off they glide) / WIBBLE WOBBLE (Pip wobbles, tumbles onto the seat, circling
stars, gets back UP with Grandpa's help, BRAVE!) / PUSH & GLIDE (scrolling park rink, push-push-glide, Bunny skates in,
they hold paws and circle the rink, swish swoosh) / SPIN & SHINE (Chick spins three times, Pip glides with flippers wide,
spotlight, gold medal, GREAT!). NEW SKATE STARS strip (4 badges: skate boot, up arrow, two hearts, medal).
Teaches: getting ready safely (skates laced, helmet, a grown-up), falling down is how we learn, trying again, friendship.
Pip identical to video #1 (skates + helmet are separate overlays drawn in Pip's sprite space).
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72
E = 60 / BPM / 2
BAR = 8 * E
BEAT = BAR / 6          # waltz beat (two 3/4 measures per bar)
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
TAN = (205, 172, 120)
WOOD = (160, 104, 62)
WOOD_D = (118, 72, 42)
WOOD_L = (196, 140, 90)
SILVER = (196, 206, 222)
THEMES = ["ready", "wobble", "glide", "spin"]
TNAME = {"ready": "1. GET READY!", "wobble": "2. WIBBLE WOBBLE!", "glide": "3. PUSH & GLIDE!", "spin": "4. SPIN & SHINE!"}
TCOL = {"ready": (255, 140, 120), "wobble": (120, 200, 255), "glide": (200, 150, 255), "spin": (255, 205, 60)}
SUB = {"ready": "Skates, helmet, a grown-up!", "wobble": "Fall down? Get back up!", "glide": "Skate with a friend!",
       "spin": "Keep trying, you can do it!"}
EARNW = {"ready": "clear", "wobble": "sure", "glide": "sound", "spin": "great"}
EARNSUB = {"ready": "Ready to skate!", "wobble": "Brave skater!", "glide": "Best skating friends!", "spin": "Pip can skate!"}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["F5", "D5", "F5", "A#5", "A5", "G5", "F5"]
M2 = ["C6", "A5", "F5", "A5", "C6", "A#5", "A5"]
M3 = ["G5", "A#5", "D6", "A#5", "G5", "A5", "A#5"]
M4 = ["G5", "F5", "D#5", "F5", "G5", "A5", "A#5"]
MO1 = ["D#5", "G5", "A#5", "G5", "D#5", "D5", "C5"]
MO2 = ["C5", "D5", "F5", "A5", "G5", "F5", "A#5"]

VERSES = [
    ("ready", ["Boots and la-ces, pull them tight,", "Hel-met on, it fits just right,",
               "Grand-pa holds my flip-per near,", "Off we go, the rink is clear!"]),
    ("wobble", ["Wib-ble, wob-ble, on my feet,", "Oops! I tum-ble, bump my seat!",
                "Up a-gain, I'll try once more,", "Fall-ing's how we learn, for sure!"]),
    ("glide", ["Push and glide, then push a-gain,", "Bun-ny skates with me, my friend,",
               "Hold-ing paws, we go a-round,", "Swish-y, swoosh-y, i-cy sound!"]),
    ("spin", ["Lit-tle Chick goes spin, spin, spin,", "Flip-pers wide, I lift my chin,",
              "Look at me, I learned to skate,", "Try-ing hard was oh so great!"]),
]
OUTRO = ["Thank you, ice, for so much fun,", "Skat-ing pals, our day is done!"]
TITLE_WORDS = ["Ice-skating", "with", "Pip!"]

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

SCENES = [("intro", 0, 2), ("ready", 2, 6), ("wobble", 6, 10), ("glide", 10, 14), ("spin", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 2 * E for k in range(3)]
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
def earn_t(th): return wt1(th, 3, EARNW[th])

def outro_hits():
    return dict(thank=wt1("outro", 0, "thank"), ice=wt1("outro", 0, "ice"), fun=wt1("outro", 0, "fun"),
                skating=wt1("outro", 1, "skating"), pals=wt1("outro", 1, "pals"), done=wt1("outro", 1, "done"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = [(earn_t(th), ("star", i)) for i, th in enumerate(THEMES)]
    th = "ready"
    ev += [(wt1(th, 0, "boots") - 0.05, ("whoosh", 0)), (wt1(th, 0, "boots") + 0.32, ("clunk", 0)),
           (wt1(th, 0, "laces"), ("zip", 0)), (wt1(th, 0, "tight"), ("zip", 1)),
           (wt1(th, 1, "helmet") - 0.1, ("whistle_dn", 0)), (wt1(th, 1, "on"), ("click", 0)), (wt1(th, 1, "right"), ("ting", 0)),
           (wt1(th, 2, "grandpa") - 0.45, ("scrape", 0)), (wt1(th, 2, "near"), ("chimes", 0)),
           (wt1(th, 3, "off"), ("scrape", 1)), (wt1(th, 3, "go"), ("scrape", 2))]
    th = "wobble"
    ev += [(wt1(th, 0, "wibble"), ("wobble", 0)), (wt1(th, 0, "wobble"), ("wobble", 1)),
           (wt1(th, 1, "oops"), ("whistle_dn", 1)), (wt1(th, 1, "bump"), ("bump", 0)),
           (wt1(th, 2, "up"), ("whistle_up", 0)), (wt1(th, 2, "more"), ("scrape", 3))]
    th = "glide"
    ev += [(wt1(th, 0, "push"), ("scrape", 4)), (wt1(th, 0, "glide"), ("glide", 0)), (wt1(th, 0, "push", 1), ("scrape", 5)),
           (wt1(th, 1, "bunny") - 0.4, ("scrape", 6)), (wt1(th, 1, "friend"), ("chimes", 1)),
           (wt1(th, 2, "around") - 0.3, ("glide", 1)),
           (wt1(th, 3, "swishy"), ("scrape", 7)), (wt1(th, 3, "swooshy"), ("scrape", 8)), (wt1(th, 3, "icy"), ("ting", 1))]
    th = "spin"
    ev += [(st, ("spin", k)) for k, st in enumerate(word_times(th, 0, "spin"))]
    ev += [(wt1(th, 1, "wide"), ("glide", 2)), (wt1(th, 1, "chin"), ("ting", 2)),
           (wt1(th, 2, "look"), ("chimes", 2)), (wt1(th, 3, "great") - 0.3, ("whistle_dn", 2))]
    oh = outro_hits()
    ev += [(oh["fun"], ("chimes", 3)), (oh["done"], ("chimes", 4))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(51)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def harp(m, d=1.2, bright=0.7):
        # Karplus-Strong harp: bright attack, long gentle decay
        f = midi_f(m); L = max(2, int(SR / f)); nn = int(d * SR)
        buf = np.random.default_rng(m + 7).uniform(-1, 1, L)
        buf = np.convolve(buf, np.ones(2) / 2, "same") * (1 - bright) + buf * bright
        y = np.zeros(nn); damp = 0.998 if m < 55 else 0.996
        for i in range(nn):
            y[i] = buf[i % L]
            buf[i % L] = damp * 0.5 * (buf[i % L] + buf[(i + 1) % L])
        t = T(d)
        return y * np.minimum(1, t / 0.002) * np.clip((d - t) / 0.1, 0, 1)
    @functools.lru_cache(None)
    def ubass(m, d=0.9):
        # round upright-bass pluck: sine + 2nd/3rd harmonic, thumb attack, quick decay
        t = T(d); f = midi_f(m)
        y = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10))
        return y * np.exp(-t * 3.2) * np.minimum(1, t / 0.006)
    @functools.lru_cache(None)
    def glass(m, d):
        # glass harmonica: pure sines with gentle tremolo and a slow swell
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
        trem = 1 + 0.18 * np.sin(2 * np.pi * 4.6 * t)
        return y * trem * np.minimum(1, t / 0.5) * np.clip((d - t) / 0.4, 0, 1)
    @functools.lru_cache(None)
    def mbox(m, d=0.9):
        # FM music box / celesta tine
        t = T(d); f = midi_f(m)
        mod = 1.8 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)
        y = np.sin(2 * np.pi * f * t + mod) + 0.25 * np.sin(2 * np.pi * f * 4.1 * t) * np.exp(-t * 12)
        return y * np.exp(-t * 3.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def fcym():
        t = T(1.6)
        return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((3300, 1), (4870, 0.7), (7120, 0.4), (9050, 0.25))) * np.exp(-t * 2.2) * np.minimum(1, t * 800)
    @functools.lru_cache(None)
    def brush(k=0):
        t = T(0.22); x = np.random.default_rng(80 + k).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.sin(np.pi * t / 0.22) ** 2 * 0.6
    def scrape(d=0.35, seed=0, up=True):
        # skate blade on ice: high band noise with a swept resonance
        t = T(d); x = np.random.default_rng(90 + seed).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        fr = (2600 + 2400 * (t / d)) if up else (5000 - 2400 * (t / d))
        res = np.sin(2 * np.pi * np.cumsum(fr) / SR)
        return (x * 0.6 + x * res * 0.8) * np.sin(np.pi * t / d) ** 1.5
    def ting(m=96, d=1.4):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.92 * t) * np.exp(-t * 4)) * np.exp(-t * 2.5) * np.minimum(1, t * 900)
    def whoosh(d=0.5):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10, "same")
        return x * np.sin(np.pi * t / d) ** 2 * 1.4
    def whistle(f0, f1, d=0.45):
        t = T(d); fr = f0 + (f1 - f0) * (t / d) ** 0.8
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 0.6 * (1 + 0.08 * np.sin(2 * np.pi * 7 * t))
    def boing(f=180, d=0.45, depth=0.35):
        t = T(d); fr = f * (1 + depth * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def thump(d=0.3):
        t = T(d); f = 90 + 80 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    def click():
        t = T(0.05); x = np.random.default_rng(3).standard_normal(len(t))
        return (x * 0.5 + np.sin(2 * np.pi * 2400 * t)) * np.exp(-t * 160)
    def zipr(d=0.35):
        t = T(d); teeth = (np.sin(2 * np.pi * np.cumsum(40 + 160 * t / d) / SR) > 0.6).astype(float)
        x = np.random.default_rng(11).standard_normal(len(t)) * teeth
        return x * np.sin(np.pi * t / d) * 0.7
    def chimes_up(st, g=0.035):
        for j, m in enumerate([82, 86, 89, 94, 98]): add(mbox(m, 1.1), st + j * 0.06, g)

    # chords — Bb major, I-V-vi-IV
    CH = {"Bb": (58, 62, 65, 70), "F": (57, 60, 65, 69), "Gm": (58, 62, 67, 70), "Eb": (58, 63, 67, 70)}
    RT = {"Bb": 46, "F": 41, "Gm": 43, "Eb": 39}
    UP = {"Bb": (65, 70, 74), "F": (65, 69, 72), "Gm": (67, 70, 74), "Eb": (67, 70, 75)}
    prog_ = ["Eb", "F"] + ["Bb", "F", "Gm", "Eb"] * 4 + ["Eb", "F", "Bb"]
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]; up = UP[ch]
        role = (b - 2) % 4 if 2 <= b < 18 else None
        if b < 20:
            for meas in range(2):
                tb = t0 + meas * 3 * BEAT
                if b == 0 and meas == 0: continue
                bn = rt if meas == 0 else rt + 7
                add(ubass(bn), tb, 0.32)
                for k in (1, 2):
                    add(harp(up[0], 0.9), tb + k * BEAT, 0.07); add(harp(up[1], 0.9), tb + k * BEAT + 0.012, 0.06)
                    add(brush(k), tb + k * BEAT, 0.035)
            if b >= 1 and b % 2 == 0: add(fcym(), t0, 0.022)
            for j, m in enumerate(cm): add(glass(m - 12 if j == 0 else m, BAR + 0.3), t0, 0.022)
            # music-box answer licks in the tails of lines 1 + 3 (and outro line 1)
            if role in (0, 2) or b == 18:
                ans = [up[0] + 12, up[1] + 12, up[2] + 12] if role != 2 else [up[2] + 12, up[1] + 12, up[0] + 12]
                for j, m in enumerate(ans): add(mbox(m, 0.8), t0 + 5 * BEAT + j * BEAT / 3, 0.05)
            if role == 3 or b == 1:   # harp glissando up into the next verse
                for j in range(9):
                    m = [58, 62, 65, 70, 74, 77, 82, 86, 89][j]
                    add(harp(m, 0.8), t0 + 5 * BEAT + j * BEAT / 9, 0.05)
        else:
            for j, m in enumerate((58, 62, 65, 70, 74, 77, 82)): add(harp(m, 1.4), t0 + j * 0.05, 0.08)
            add(ubass(34, 1.4), t0, 0.35); add(fcym(), t0, 0.04)
            chimes_up(t0 + 0.4, 0.03)
    # intro hook: blade scrape, ice ting, three music-box notes, harp gliss
    add(scrape(0.55, 1, True), 0.0, 0.35)
    add(ting(98), 0.5, 0.05)
    for j, m in enumerate(("F5", "A#5", "D6")):
        add(mbox(N[m], 0.9), 0.75 + j * 0.16, 0.08)
    for k in range(len(TITLE_T)):
        add(mbox(N["A#6"] + [0, 4, 7][k], 0.6), TITLE_T[k], 0.035)
    SPN = [N[x] for x in ("D6", "F6", "A#6")]
    for st, (kind, arg) in sfx_events():
        if kind == "star": add(ting(94 + 2 * arg, 1.6), st, 0.05); chimes_up(st + 0.05, 0.03)
        elif kind == "whoosh": add(whoosh(0.4), st, 0.18)
        elif kind == "clunk": add(thump(0.2), st, 0.15); add(click(), st + 0.05, 0.12)
        elif kind == "zip": add(zipr(0.35), st, 0.18)
        elif kind == "click": add(click(), st, 0.25); add(click(), st + 0.08, 0.2)
        elif kind == "ting": add(ting(96 + arg, 1.2), st, 0.04)
        elif kind == "scrape": add(scrape(0.32, arg, arg % 2 == 0), st, 0.16)
        elif kind == "glide": add(scrape(0.9, 20 + arg, True), st, 0.12)
        elif kind == "chimes": chimes_up(st, 0.028)
        elif kind == "wobble": add(boing(200 + 40 * arg, 0.5, 0.5), st, 0.07)
        elif kind == "whistle_dn": add(whistle(1400, 500, 0.45), st, 0.04)
        elif kind == "whistle_up": add(whistle(500, 1400, 0.45), st, 0.04)
        elif kind == "bump": add(thump(0.3), st, 0.2); add(boing(160, 0.4), st + 0.05, 0.05)
        elif kind == "spin": add(whistle(700 + 250 * arg, 1500 + 300 * arg, 0.4), st, 0.035); add(mbox(SPN[arg], 0.7), st, 0.06)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                add(mbox(N[m] - 12, 0.8), L["syl"][k], 0.09)
    return out

def make_audio(path):
    n = int((DUR + 1.5) * SR)
    out = make_music(n, True)
    out /= np.abs(out).max() * 1.12
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- drawing helpers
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
    beat = t / BEAT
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
def bunny_img(arms="down"):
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
            ell(d, s, (cx + k * 36 - 12, 150, cx + k * 36 + 12, 176), fill=INK)
            ell(d, s, (cx + k * 36 - 4, 154, cx + k * 36 + 4, 162), fill=(255, 255, 255))
            ell(d, s, (cx + k * 58 - 14, 188, cx + k * 58 + 14, 204), fill=BUN_P)
        poly(d, s, [(cx - 10, 186), (cx + 10, 186), (cx, 198)], fill=BUN_P)
        d.arc([(cx - 22) * s, 190 * s, cx * s, 214 * s], 0, 180, fill=INK, width=4 * s)
        d.arc([cx * s, 190 * s, (cx + 22) * s, 214 * s], 0, 180, fill=INK, width=4 * s)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def bunny_scaled(arms, s):
    spr = bunny_img(arms)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_bunny(img, t, x, ground, s=1.0, arms="down", hop=0.0):
    spr = bunny_scaled(arms, round(s, 3))
    shadow(img, x, ground, 170 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)

@functools.lru_cache(None)
def chick_img(wing=False):
    w, h = 200, 210
    def f(d, s):
        cx = 100
        for k in (-1, 1): line(d, s, [(cx + k * 22, 180), (cx + k * 22, 200)], ORANGE, 6)
        ell(d, s, (cx - 80, 40, cx + 80, 190), fill=(255, 220, 70))
        ell(d, s, (cx - 50, 0, cx + 0, 50), fill=(255, 220, 70))
        for k in (-1, 1):
            if wing: ell(d, s, (cx + k * 80 - 22, 50, cx + k * 80 + 22, 120), fill=(250, 200, 50))
            else: ell(d, s, (cx + k * 74 - 20, 100, cx + k * 74 + 20, 160), fill=(250, 200, 50))
            ell(d, s, (cx + k * 30 - 10, 80, cx + k * 30 + 10, 102), fill=INK)
            ell(d, s, (cx + k * 30 - 3, 84, cx + k * 30 + 3, 90), fill=(255, 255, 255))
            ell(d, s, (cx + k * 50 - 12, 110, cx + k * 50 + 12, 124), fill=(255, 160, 150))
        poly(d, s, [(cx - 14, 108), (cx + 14, 108), (cx, 126)], fill=ORANGE)
    return aa_layer((w, h), f)

@functools.lru_cache(maxsize=64)
def chick_scaled(wing, s):
    spr = chick_img(wing)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def draw_chick(img, t, x, ground, s=1.0, wing=False, hop=0.0):
    spr = chick_scaled(wing, round(s, 3))
    shadow(img, x, ground, 130 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 4 - hop)

# ---------------------------------------------------------------- glow / flames / menorah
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






# ---------------------------------------------------------------- Sea friends (NEW original designs)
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


# ---------------------------------------------------------------- Grandpa Penguin (from #41/#47)
GPA, GPA_B, CAP = (108, 128, 168), (250, 246, 236), (160, 112, 72)

@functools.lru_cache(None)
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

def hand_clasp(img, x, y, s=1.0, glow_q=0.0, col=None):
    """joined flippers: Pip's navy flipper tip over Grandpa's blue-grey one + a tiny heart."""
    d = ImageDraw.Draw(img)
    if glow_q > 0: glow(img, x, y, 70 * s * (0.8 + 0.4 * glow_q), (255, 200, 220), int(120 * glow_q))
    d = ImageDraw.Draw(img)
    d.ellipse([x - 4 * s, y - 26 * s, x + 46 * s, y + 18 * s], fill=col or GPA)
    d.ellipse([x - 40 * s, y - 20 * s, x + 12 * s, y + 22 * s], fill=NAVY)


# ---------------------------------------------------------------- Skating kit (NEW original designs)
LACE = (255, 110, 160)
@functools.lru_cache(maxsize=128)
def gear_img(boots=True, helmet=False, laces=1.0, bcol=(255, 255, 255), hcol=(255, 120, 90), medal=False):
    """overlay in Pip's 380x440 sprite space: ice skates on both feet (+ laces 0..1), helmet, medal."""
    SW, SH = 380, 440
    def f(d, s):
        cx = SW / 2
        if boots:
            for side in (-1, 1):
                fx = cx + side * 55
                # blade (silver) with a curled toe, pointing outwards
                x0, x1 = fx - side * 40, fx + side * 70
                line(d, s, [(x0, 431), (x1, 431)], SILVER, 7)
                d.arc([(min(x1, x1 + side * 22) - (0 if side > 0 else 0)) * s, 412 * s, (max(x1, x1 + side * 22)) * s, 436 * s],
                      270 if side > 0 else 90, 90 if side > 0 else 270, fill=SILVER, width=int(6 * s))
                for px in (fx - side * 26, fx + side * 40):
                    line(d, s, [(px, 418), (px, 431)], (150, 160, 180), 6)
                # boot: shaft + foot pointing outwards
                d.rounded_rectangle([min(fx - side * 34, fx + side * 62) * s, 386 * s, max(fx - side * 34, fx + side * 62) * s, 422 * s],
                                    radius=int(16 * s), fill=bcol, outline=(190, 196, 215), width=int(3 * s))
                d.rounded_rectangle([(fx - 32) * s, 346 * s, (fx + 32) * s, 414 * s], radius=int(14 * s), fill=bcol,
                                    outline=(190, 196, 215), width=int(3 * s))
                d.rounded_rectangle([(fx - 34) * s, 340 * s, (fx + 34) * s, 356 * s], radius=int(8 * s), fill=lighter(LACE, 40))
                # laces zig-zag from the toe upwards
                nz = 5; done = laces * nz
                for j in range(nz):
                    if j >= done: break
                    y = 404 - j * 11
                    q = min(1, done - j)
                    line(d, s, [(fx - 18, y), (fx - 18 + 36 * q, y - 8)], LACE, 4)
                    if q >= 1: line(d, s, [(fx + 18, y), (fx - 18, y - 8)], LACE, 4)
                if laces >= 1:
                    ell(d, s, (fx - 16, 342, fx - 2, 354), outline=LACE, width=4)
                    ell(d, s, (fx + 2, 342, fx + 16, 354), outline=LACE, width=4)
        if helmet:
            box = (cx - 102, 16, cx + 102, 182)
            poly(d, s, seg_poly(box, 180, 360), fill=hcol)
            poly(d, s, seg_poly((cx - 86, 30, cx + 86, 170), 200, 340) + [(cx + 60, 92), (cx - 60, 92)], fill=lighter(hcol, 40))
            d.rounded_rectangle([(cx - 104) * s, 88 * s, (cx + 104) * s, 102 * s], radius=int(7 * s), fill=darker(hcol, 40))
            for j in (-1, 0, 1):
                d.rounded_rectangle([(cx + j * 40 - 9) * s, 34 * s, (cx + j * 40 + 9) * s, 64 * s], radius=int(8 * s), fill=darker(hcol, 55))
            d.polygon([(x * s, y * s) for x, y in star_pts(cx + 72, 74, 13, 0.45)], fill=YEL)
        if medal:
            for side in (-1, 1):
                poly(d, s, [(cx + side * 46, 214), (cx + side * 30, 214), (cx + side * 4, 292), (cx + side * 18, 292)], fill=(70, 120, 230) if side < 0 else RED)
            ell(d, s, (cx - 30, 280, cx + 30, 340), fill=GOLD, outline=(225, 150, 20), width=4)
            d.polygon([(x * s, y * s) for x, y in star_pts(cx, 311, 18, 0.45)], fill=(255, 240, 150))
    return aa_layer((SW, SH), f)

def gear_overlay(img, cx, bottom, tilt, scale, **kw):
    if "laces" in kw: kw["laces"] = round(kw["laces"] * 10) / 10
    paste_rot(img, gear_img(**kw), cx, bottom, tilt, scale)

def pip_skate(img, t, cx, ground, scale=0.7, gear=None, helmet_drop=0.0, **kw):
    """draw_pip + skates/helmet overlay that follows the same bob/tilt."""
    ret, tilt = draw_pip(img, t, cx, ground, scale, **kw)
    bottom = ground + 8 + ret
    g = dict(gear or {})
    if helmet_drop > 0 and g.get("helmet"):
        g2 = dict(g); g2["helmet"] = False
        if g2.get("boots", True) or g2.get("medal"): gear_overlay(img, cx, bottom, tilt, scale, **g2)
        gear_overlay(img, cx, bottom - helmet_drop, tilt, scale, boots=False, helmet=True)
    elif g:
        gear_overlay(img, cx, bottom, tilt, scale, **g)
    return ret, tilt

GPA_SK = dict(boots=True, bcol=(120, 80, 60))
def grandpa_skate(img, t, cx, ground, scale=0.8, lean=0, lift=0, **kw):
    beat, ph = beat_info(t)
    bob = -abs(math.sin(math.pi * ph)) * 8
    tilt = math.sin(math.pi * beat) * 3 + lean
    draw_grandpa(img, t, cx, ground, scale, lean=lean, lift=lift, bob_amp=8, **kw)
    gear_overlay(img, cx, ground + 8 + bob - lift, tilt, scale, **GPA_SK)

def bun_skates(img, x, ground, s, hop=0.0, col=(120, 200, 255)):
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        fx = x + side * 17 * s; b = ground - hop
        d.line([(fx - 30 * s, b + 4 * s), (fx + 30 * s, b + 4 * s)], fill=SILVER, width=max(2, int(6 * s)))
        d.rounded_rectangle([fx - 18 * s, b - 46 * s, fx + 18 * s, b], radius=int(9 * s), fill=col, outline=WHITE, width=max(1, int(3 * s)))

def chick_skates(img, x, ground, s, hop=0.0, sx=1.0):
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        fx = x + side * 22 * s * sx; b = ground - 4 - hop
        d.line([(fx - 22 * s, b), (fx + 22 * s, b)], fill=SILVER, width=max(2, int(6 * s)))
        d.rounded_rectangle([fx - 12 * s, b - 20 * s, fx + 12 * s, b - 2], radius=int(6 * s), fill=PINK)

def pine(d, x, base, s=1.0, col=(46, 120, 90), snow=True):
    d.rectangle([x - 12 * s, base - 40 * s, x + 12 * s, base], fill=(120, 80, 55))
    for k, (wd, y0, y1) in enumerate(((110, -230, -30), (88, -320, -150), (62, -400, -250))):
        d.polygon([(x - wd * s, base + y1 * s), (x + wd * s, base + y1 * s), (x, base + y0 * s)], fill=col)
        if snow:
            d.polygon([(x - wd * 0.45 * s, base + (y0 + (y1 - y0) * 0.45) * s), (x + wd * 0.45 * s, base + (y0 + (y1 - y0) * 0.45) * s),
                       (x, base + y0 * s)], fill=(245, 250, 255))

def birch(d, x, base, s=1.0):
    d.rectangle([x - 14 * s, base - 520 * s, x + 14 * s, base], fill=(250, 250, 248))
    rng = random.Random(int(x))
    for k in range(9):
        y = base - rng.uniform(20, 500) * s
        d.rectangle([x - 14 * s, y, x + rng.uniform(-4, 10) * s, y + 6 * s], fill=(60, 60, 70))
    for side in (-1, 1):
        d.line([(x, base - 380 * s), (x + side * 90 * s, base - 470 * s)], fill=(235, 235, 232), width=int(8 * s))

def lamp_post(d, x, base, s=1.0, on=True):
    d.rectangle([x - 7 * s, base - 300 * s, x + 7 * s, base], fill=(60, 70, 100))
    d.rounded_rectangle([x - 26 * s, base - 350 * s, x + 26 * s, base - 296 * s], radius=int(10 * s), fill=(255, 236, 160) if on else (220, 220, 220), outline=(60, 70, 100), width=int(6 * s))
    d.polygon([(x - 34 * s, base - 350 * s), (x + 34 * s, base - 350 * s), (x, base - 380 * s)], fill=(60, 70, 100))

def cone(d, x, base, s=1.0):
    d.polygon([(x - 26 * s, base), (x + 26 * s, base), (x + 6 * s, base - 70 * s), (x - 6 * s, base - 70 * s)], fill=(255, 140, 40))
    d.polygon([(x - 18 * s, base - 24 * s), (x + 18 * s, base - 24 * s), (x + 13 * s, base - 42 * s), (x - 13 * s, base - 42 * s)], fill=WHITE)
    d.rounded_rectangle([x - 34 * s, base - 6 * s, x + 34 * s, base + 4 * s], radius=int(4 * s), fill=(235, 110, 30))

def bench(d, x, base, s=1.0):
    for dx in (-110, 110):
        d.rectangle([x + (dx - 8) * s, base - 70 * s, x + (dx + 8) * s, base], fill=WOOD_D)
    d.rounded_rectangle([x - 150 * s, base - 82 * s, x + 150 * s, base - 64 * s], radius=int(6 * s), fill=WOOD)
    for k in range(2):
        d.rounded_rectangle([x - 150 * s, base - (150 + k * 34) * s, x + 150 * s, base - (132 + k * 34) * s], radius=int(6 * s), fill=WOOD_L)
    d.rectangle([x - 120 * s, base - 190 * s, x - 108 * s, base - 82 * s], fill=WOOD_D)
    d.rectangle([x + 108 * s, base - 190 * s, x + 120 * s, base - 82 * s], fill=WOOD_D)

def hut(d, x, base, w=300, h=230):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(205, 100, 90))
    for k in range(1, 6):
        d.line([(x - w / 2, base - h + k * h / 6), (x + w / 2, base - h + k * h / 6)], fill=(185, 85, 78), width=3)
    d.polygon([(x - w / 2 - 40, base - h), (x + w / 2 + 40, base - h), (x, base - h - 120)], fill=(120, 70, 60))
    d.polygon([(x - w / 2 - 40, base - h), (x + w / 2 + 40, base - h), (x + w / 2 + 10, base - h - 18), (x, base - h - 110), (x - w / 2 - 10, base - h - 18)], fill=(250, 252, 255))
    d.rounded_rectangle([x - 90, base - h + 40, x + 90, base - h + 110], 10, fill=(255, 245, 200), outline=(120, 70, 60), width=6)
    d.rounded_rectangle([x - 50, base - 120, x + 50, base], 8, fill=(140, 90, 60))
    # a pair of tiny skates hanging in the window
    for k in (-1, 1):
        xx = x + k * 40
        d.line([(xx, base - h + 48), (xx, base - h + 66)], fill=(120, 70, 60), width=3)
        d.rounded_rectangle([xx - 14, base - h + 66, xx + 14, base - h + 92], 6, fill=WHITE, outline=(190, 196, 215), width=2)
        d.line([(xx - 18, base - h + 98), (xx + 18, base - h + 98)], fill=SILVER, width=4)

def snowbank(d, x0, x1, y, col=(250, 252, 255), seed=1):
    rng = random.Random(seed)
    x = x0
    while x < x1:
        r = rng.uniform(40, 80)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=col); x += r
    d.rectangle([x0, y, x1, y + 30], fill=col)

ICE_TOP = 1080
def rink_bg(sky0, sky1, hill, ice0, ice1, board, rail, seed=1):
    bg = vgrad(sky0, sky1).convert("RGBA")
    d = ImageDraw.Draw(bg)
    # snowy hills
    pts = [(0, 960)] + [(x, 930 - 50 * math.sin(x / 170 + seed) - 25 * math.sin(x / 61 + seed * 2)) for x in range(0, W + 40, 40)] + [(W, 1100), (0, 1100)]
    d.polygon(pts, fill=hill)
    # ice
    ice = vgrad(ice0, ice1, W, H - ICE_TOP)
    bg.paste(ice, (0, ICE_TOP))
    d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    for k in range(10):
        x = rng.uniform(-100, W); y = rng.uniform(ICE_TOP + 40, 1260); ln = rng.uniform(120, 300)
        d.line([(x, y), (x + ln, y - ln * 0.06)], fill=lighter(ice0, 30), width=4)
    # rink boards across the back edge
    d.rectangle([0, ICE_TOP - 50, W, ICE_TOP + 6], fill=board)
    d.rectangle([0, ICE_TOP - 60, W, ICE_TOP - 46], fill=rail)
    for x in range(60, W, 180):
        d.rectangle([x - 6, ICE_TOP - 50, x + 6, ICE_TOP + 6], fill=darker(board, 18))
    d.rectangle([0, ICE_TOP + 6, W, ICE_TOP + 14], fill=darker(ice0, 30))
    return bg

def snowfall(img, t, amt=1.0, n=40, seed=3, y0=420, y1=1240):
    if amt <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        x0 = rng.uniform(0, W); sp = rng.uniform(40, 90); r = rng.uniform(3, 7)
        y = y0 + (rng.uniform(0, y1 - y0) + sp * t) % (y1 - y0)
        x = x0 + 18 * math.sin(t * 1.3 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def fairy_lights(img, t, y, x0=0, x1=W, sag=40, n=12, seed=1, glow_on=True):
    d = ImageDraw.Draw(img)
    pts = [(x0 + (x1 - x0) * k / 60, y + sag * math.sin(math.pi * k / 60)) for k in range(61)]
    d.line(pts, fill=(60, 60, 80), width=3)
    cols = [RED, YEL, PIPC, PINK, MINT]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n):
        q = (k + 0.5) / n; px = x0 + (x1 - x0) * q; py = y + sag * math.sin(math.pi * q) + 14
        c = cols[(k + seed) % len(cols)]
        on = 0.55 + 0.45 * math.sin(t * 3 + k * 1.9)
        if glow_on:
            r = 26 * on; ld.ellipse([px - r, py - r, px + r, py + r], fill=c + (int(90 * on),))
        ld.ellipse([px - 9, py - 12, px + 9, py + 12], fill=lighter(c, int(40 * on)) + (255,))
    img.alpha_composite(lay)

def trail(img, x0, x1, y, a=1.0, n=3):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n):
        yy = y + (k - (n - 1) / 2) * 12
        ld.line([(x0, yy), (x1, yy + 3)], fill=(255, 255, 255, int(170 * a * (1 - k * 0.2))), width=5)
    img.alpha_composite(lay)

def speed_lines(img, x, y, a=1.0, n=4, ln=110, side=-1):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n):
        yy = y - 120 + k * 70
        xs = x + side * (40 + (k % 2) * 30)
        ld.line([(xs, yy), (xs + side * ln, yy)], fill=(255, 255, 255, int(220 * a)), width=8)
    img.alpha_composite(lay)

def wobble_marks(img, x, y, t, a=1.0):
    if a <= 0: return
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        for k in range(3):
            r = 40 + k * 26
            d.arc([x + side * 150 - r, y - r, x + side * 150 + r, y + r], (150 if side < 0 else -30) + 10 * math.sin(t * 20),
                  (210 if side < 0 else 30) + 10 * math.sin(t * 20), fill=WHITE, width=7)

def dizzy_stars(img, t, x, y, a=1.0, r=70):
    if a <= 0: return
    d = ImageDraw.Draw(img)
    for k in range(3):
        ang = t * 5 + k * 2 * math.pi / 3
        d.polygon(star_pts(x + r * math.cos(ang), y + r * 0.35 * math.sin(ang), 16 * a, 0.45, ang), fill=YEL, outline=WHITE)

def swirl(img, t, t0, x, y, dur=0.6, r=90, col=PINK):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur; d = ImageDraw.Draw(img)
    a0 = q * 540
    rr = r * (0.6 + 0.5 * q)
    d.arc([x - rr, y - rr * 0.45, x + rr, y + rr * 0.45], a0, a0 + 250, fill=col, width=8)
    d.arc([x - rr * 0.7, y - rr * 0.3 - 30, x + rr * 0.7, y + rr * 0.3 - 30], a0 + 120, a0 + 330, fill=WHITE, width=6)

def spotlight(img, x, ground, a=1.0):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(x - 40, 420), (x + 40, 420), (x + 220, ground + 20), (x - 220, ground + 20)], fill=(255, 250, 210, int(70 * a)))
    ld.ellipse([x - 230, ground - 30, x + 230, ground + 50], fill=(255, 250, 210, int(90 * a)))
    img.alpha_composite(lay)

def icon(d, kind, x, y, r):
    if kind == "boot":
        d.rounded_rectangle([x - r * 0.35, y - r * 0.55, x + r * 0.15, y + r * 0.3], radius=int(r * 0.15), fill=WHITE, outline=(170, 180, 200), width=3)
        d.rounded_rectangle([x - r * 0.35, y + r * 0.05, x + r * 0.55, y + r * 0.32], radius=int(r * 0.13), fill=WHITE, outline=(170, 180, 200), width=3)
        d.line([(x - r * 0.45, y + r * 0.48), (x + r * 0.62, y + r * 0.48)], fill=(140, 150, 175), width=max(3, int(r * 0.1)))
        for k in range(3): d.line([(x - r * 0.25, y - r * 0.35 + k * r * 0.17), (x + r * 0.05, y - r * 0.28 + k * r * 0.17)], fill=LACE, width=3)
    elif kind == "up":
        d.polygon([(x, y - r * 0.6), (x + r * 0.5, y), (x + r * 0.2, y), (x + r * 0.2, y + r * 0.55), (x - r * 0.2, y + r * 0.55), (x - r * 0.2, y), (x - r * 0.5, y)], fill=(60, 190, 110), outline=WHITE)
    elif kind == "hearts":
        heart(d, x - r * 0.22, y - r * 0.05, r * 0.36, PINK); heart(d, x + r * 0.25, y + r * 0.05, r * 0.32, BUNC)
    elif kind == "medal":
        d.polygon([(x - r * 0.35, y - r * 0.6), (x - r * 0.1, y - r * 0.6), (x + r * 0.05, y - r * 0.05), (x - r * 0.15, y)], fill=(70, 120, 230))
        d.polygon([(x + r * 0.35, y - r * 0.6), (x + r * 0.1, y - r * 0.6), (x - r * 0.05, y - r * 0.05), (x + r * 0.15, y)], fill=RED)
        d.ellipse([x - r * 0.33, y - r * 0.12, x + r * 0.33, y + r * 0.54], fill=GOLD, outline=WHITE, width=3)
        d.polygon(star_pts(x, y + r * 0.21, r * 0.18), fill=(255, 245, 170))

# ---------------------------------------------------------------- backgrounds
GROUND = 1235
def background(theme):
    if theme == "intro":
        bg = rink_bg((255, 190, 215), (255, 228, 225), (248, 240, 250), (205, 235, 255), (165, 210, 245), (250, 250, 255), (255, 130, 160), 1)
        d = ImageDraw.Draw(bg)
        for x, s in ((80, 0.9), (210, 0.7), (900, 0.85), (1020, 1.0)): pine(d, x, 1030, s)
        return bg
    if theme == "ready":
        bg = rink_bg((255, 210, 170), (255, 236, 210), (250, 244, 236), (210, 236, 255), (170, 212, 246), (240, 120, 100), (255, 245, 230), 2)
        d = ImageDraw.Draw(bg)
        pine(d, 90, 1030, 0.85); pine(d, 560, 1020, 0.6)
        hut(d, 810, 1030, 300, 230)
        bench(d, 880, 1150, 0.9)
        return bg
    if theme == "wobble":
        bg = rink_bg((160, 215, 255), (225, 244, 255), (245, 250, 255), (215, 240, 255), (175, 218, 248), (255, 255, 255), (90, 150, 230), 3)
        d = ImageDraw.Draw(bg)
        for x, s in ((110, 0.9), (300, 0.7), (760, 0.8), (980, 1.0)): birch(d, x, 1030, s)
        snowbank(d, 0, W, 1030, (252, 254, 255), 4)
        d.rectangle([0, ICE_TOP - 60, W, ICE_TOP - 46], fill=(90, 150, 230))
        d.rectangle([0, ICE_TOP - 46, W, ICE_TOP + 6], fill=(255, 255, 255))
        for x in (760, 900, 1020): cone(d, x, 1190, 0.8)
        return bg
    if theme == "glide":
        bg = rink_bg((205, 180, 250), (238, 228, 255), (246, 240, 255), (225, 230, 255), (185, 195, 245), (120, 90, 170), (255, 220, 120), 4)
        d = ImageDraw.Draw(bg)
        cloud(d, 260, 560, 1.0, (250, 246, 255)); cloud(d, 820, 640, 0.8, (250, 246, 255))
        return bg
    if theme == "spin":
        bg = rink_bg((255, 170, 110), (255, 220, 160), (255, 236, 220), (255, 228, 210), (225, 200, 235), (90, 60, 110), (255, 200, 80), 5)
        d = ImageDraw.Draw(bg)
        sun(d, 840, 860, 70, (255, 240, 170))
        for x, s in ((60, 0.8), (190, 0.6), (1010, 0.9)): pine(d, x, 1030, s, (60, 110, 80))
        return bg
    if theme == "outro":
        bg = rink_bg((30, 40, 100), (90, 90, 170), (200, 210, 240), (150, 180, 235), (110, 140, 210), (60, 70, 130), (255, 120, 160), 6)
        d = ImageDraw.Draw(bg)
        stars_field(d, 70, (0, 420, W, 880), 6, 4)
        d.ellipse([820, 520, 940, 640], fill=(255, 248, 210)); d.ellipse([852, 500, 966, 614], fill=(47, 55, 123))
        for x, s in ((70, 0.9), (200, 0.7), (950, 0.8)): pine(d, x, 1030, s, (40, 90, 80))
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- SKATE STARS strip (top device)
SY = 322
BADGE_X = [430, 570, 710, 850]
BADGE_IC = ["boot", "up", "hearts", "medal"]

@functools.lru_cache(None)
def _mini_pip(size):
    spr = pip_sprite(0, False, False, True)
    head = spr.crop((60, 10, 320, 230))
    return head.resize((size, int(size * head.height / head.width)), Image.LANCZOS)

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([96, SY - 70, 984, SY + 70], 34, fill=(60, 110, 200))
    d.rounded_rectangle([108, SY - 58, 972, SY + 58], 26, fill=(236, 247, 255))
    for k in range(9):
        x = 140 + k * 100
        sparkle4(d, x, SY + 64, 6, WHITE)
    mp = _mini_pip(84); comp(img, mp, 140, SY - mp.height / 2 - 4)
    d = ImageDraw.Draw(img)
    outlined(d, (300, SY - 20), "SKATE", font(40, True), (60, 110, 200), stroke=WHITE, sw=4, anchor="mm")
    outlined(d, (300, SY + 22), "STARS", font(40, True), (60, 110, 200), stroke=WHITE, sw=4, anchor="mm")
    for k, th in enumerate(THEMES):
        x = BADGE_X[k]; et = earn_t(th)
        got = all_lit or t >= et
        if got:
            p = 1 if all_lit else min(1.25, pop_in(t, et, 0.4))
            r = 48 * p
            d.polygon(star_pts(x, SY + 2, r * 1.12, 0.62, 0), fill=GOLD, outline=WHITE)
            d.ellipse([x - r * 0.62, y0 := SY + 2 - r * 0.62, x + r * 0.62, SY + 2 + r * 0.62], fill=(255, 236, 160))
            icon(d, BADGE_IC[k], x, SY + 2, r * 0.75)
            if not all_lit and et <= t < et + 0.9:
                twinkles(img, t, et, (x - 70, SY - 70, x + 70, SY + 70), 6, 0.9, k + 2); d = ImageDraw.Draw(img)
        else:
            d.polygon(star_pts(x, SY + 2, 50, 0.62, 0), outline=(170, 195, 225), fill=(222, 236, 250))
            outlined(d, (x, SY + 6), "?", font(40, True), (170, 195, 225), stroke=WHITE, sw=3, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(100 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = EARNSUB[th] if t >= earn_t(th) else SUB[th]
    outlined(d, (540, 192), sub, fit_font(d, sub, 56, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"ice-skating": PIPC, "pip!": PIPC, "pip": PIPC, "boots": (120, 200, 255), "laces": LACE, "pull": ORANGE, "tight": ORANGE,
        "helmet": (255, 120, 90), "on": (255, 120, 90), "fits": YEL, "right": YEL, "grandpa": (150, 170, 220), "holds": PINK,
        "flipper": PINK, "near": PINK, "off": MINT, "go": MINT, "rink": ICE, "clear": ICE, "wibble": ICE, "wobble": ICE,
        "feet": ORANGE, "oops": PINK, "tumble": PINK, "bump": ORANGE, "seat": ORANGE, "up": (110, 215, 130), "again": (110, 215, 130),
        "try": YEL, "more": YEL, "falling's": ICE, "learn": YEL, "sure": YEL, "push": ORANGE, "glide": (200, 150, 255),
        "bunny": BUNC, "skates": BUNC, "friend": PINK, "holding": PINK, "paws": PINK, "around": (200, 150, 255),
        "swishy": ICE, "swooshy": ICE, "icy": ICE, "sound": ICE, "little": YEL, "chick": YEL, "spin": PINK,
        "flippers": PIPC, "wide": PIPC, "lift": YEL, "chin": YEL, "look": ORANGE, "learned": YEL, "skate": ICE,
        "trying": ORANGE, "hard": ORANGE, "great": GOLD, "thank": PINK, "ice": ICE, "fun": YEL, "skating": ICE,
        "pals": PINK, "done": YEL, "with": WHITE}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

def earned_fx(img, t, th, x=540, y=700):
    et = earn_t(th)
    if t >= et:
        burst2(img, t, et, {"ready": "READY!", "wobble": "BRAVE!", "glide": "FRIENDS!", "spin": "GREAT!"}[th], x, y, TCOL[th], 1.1, 120, DEEP)
        confetti(img, t, et, 1.8, 26, THEMES.index(th) + 3, 520)

# ---------------------------------------------------------------- verse 1: get ready (skates fly on, laces, helmet, Grandpa)
def scene_ready(img, t):
    th = "ready"
    bt = wt1(th, 0, "boots"); lc = wt1(th, 0, "laces"); tg = wt1(th, 0, "tight")
    hm = wt1(th, 1, "helmet"); on = wt1(th, 1, "on"); fits = wt1(th, 1, "fits"); rt = wt1(th, 1, "right")
    gp = wt1(th, 2, "grandpa"); hold = wt1(th, 2, "holds"); near = wt1(th, 2, "near")
    off = wt1(th, 3, "off"); clear = wt1(th, 3, "clear")
    d = ImageDraw.Draw(img)
    # skates waiting on the bench, then they fly to Pip's feet
    fq = smooth(prog(t, bt - 0.05, 0.38))
    go = smooth(prog(t, off - 0.1, max(0.8, clear - off + 0.3)))
    px = 320 + 150 * go
    if fq < 1:
        for k in (-1, 1):
            sx = 860 + k * 50 + (px + k * 40 - 860 - k * 50) * fq
            sy = 1062 + (GROUND - 30 - 1062) * fq - 160 * math.sin(math.pi * fq)
            icon(d, "boot", sx, sy, 46)
    gear = dict(boots=fq >= 1, laces=prog(t, lc - 0.1, max(0.5, tg - lc + 0.35)), helmet=t >= hm - 0.05)
    hdrop = (1 - smooth(prog(t, hm - 0.05, max(0.3, on - hm + 0.05)))) * 360 if t < on + 0.1 else 0
    flip = 60 if lc - 0.2 <= t < tg + 0.3 else (120 if near <= t < near + 0.6 or clear <= t else (-15 if hold - 0.2 <= t < off else None))
    lean = 10 if lc - 0.2 <= t < tg + 0.3 else 0
    trail(img, px - 260, px - 120, GROUND - 4, go * (1 - prog(t, clear + 0.6, 0.6)))
    # Grandpa glides in from the right
    gq = smooth(prog(t, gp - 0.5, 0.7))
    gx = 1250 - (1250 - 560) * gq + 150 * go
    if t >= gp - 0.5:
        grandpa_skate(img, t, gx, GROUND, 0.82, lean=-3 if gq < 1 else 0, smile=t >= near, joy=t >= clear, arms=40 if hold - 0.2 <= t < off + 0.3 else 0)
    ret, tilt = pip_skate(img, t, px, GROUND, 0.7, gear=gear, helmet_drop=hdrop, flip_override=flip, lean=lean, joy=t >= clear or near <= t < near + 0.6,
                          bob_amp=10)
    if hold - 0.15 <= t < off + 0.4 and t >= gp:
        hand_clasp(img, (px + gx) / 2 - 10, GROUND - 165, 0.9, pulse(t, [near], 0.6))
    hearts_up(img, t, near, (px + gx) / 2, GROUND - 230, 1.3, 5, 3)
    sound_bubble(img, t, bt + 0.3, "SKATES ON!", 760, 720, (90, 160, 230), 0.8, 58)
    sound_bubble(img, t, tg, "TIGHT!", 640, 820, LACE, 0.7, 64)
    sound_bubble(img, t, fits, "CLICK!", 640, 680, (255, 120, 90), 0.7, 64)
    if rt <= t < rt + 0.9:
        twinkles(img, t, rt, (px - 140, GROUND - 360, px + 140, GROUND - 200), 8, 0.9, 2)
    if off <= t < clear + 0.6:
        sound_bubble(img, t, off, "OFF WE GO!", 760, 640, MINT, 1.0, 60)
    if t >= clear - 0.1:
        twinkles(img, t, clear - 0.1, (80, 1100, 1000, 1230), 14, 1.4, 5)
    earned_fx(img, t, th, 560, 760)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 2: wibble wobble, tumble, up again
def scene_wobble(img, t):
    th = "wobble"
    wi = wt1(th, 0, "wibble"); feet = wt1(th, 0, "feet")
    oops = wt1(th, 1, "oops"); tum = wt1(th, 1, "tumble"); bump = wt1(th, 1, "bump")
    up = wt1(th, 2, "up"); more = wt1(th, 2, "more"); learn = wt1(th, 3, "learn"); sure = earn_t(th)
    px = 520
    wa = window_amt(t, wi - 0.1, oops, 0.15)
    sit = smooth(prog(t, oops, max(0.3, tum - oops + 0.1))) * (1 - smooth(prog(t, up - 0.05, 0.35)))
    lean = 20 * math.sin(t * 2 * math.pi * 2.6) * wa - 22 * sit
    lift = -26 * sit + hop_arc(t, [up], 0.45, 70) + hop_arc(t, [sure], 0.4, 50)
    stepq = smooth(prog(t, more - 0.2, 0.6))
    px += 60 * stepq
    flip = None
    if wa > 0.2: flip = 120 if int(t * 6) % 2 == 0 else 60
    elif sit > 0.3: flip = 150
    elif t >= sure: flip = 150
    # Grandpa on the left offers a helping flipper
    help_q = window_amt(t, tum + 0.2, more, 0.3)
    grandpa_skate(img, t, 190 + 70 * help_q, GROUND, 0.78, lean=8 * help_q, smile=True, joy=t >= sure, arms=45 * help_q)
    if sit > 0.5:
        d = ImageDraw.Draw(img)
        d.ellipse([px - 150, GROUND - 22, px + 150, GROUND + 18], fill=(255, 255, 255))
    ret, tilt = pip_skate(img, t, px, GROUND, 0.7, gear=dict(boots=True, helmet=True), flip_override=flip, lean=lean, lift=lift,
                          joy=t >= sure or (up <= t < up + 0.5), mouth=None, bob_amp=6 if sit < 0.5 else 0)
    wobble_marks(img, px, GROUND - 170, t, wa)
    sound_bubble(img, t, wi, "WIBBLE!", 250, 760, ICE, 0.7, 60)
    sound_bubble(img, t, wt1(th, 0, "wobble"), "WOBBLE!", 830, 700, ICE, 0.7, 60)
    sound_bubble(img, t, oops, "OOPS!", 830, 720, PINK, 0.7, 64)
    sound_bubble(img, t, bump, "BUMP!", 840, 860, ORANGE, 0.8, 70)
    dizzy_stars(img, t, px - 20, GROUND - 330, window_amt(t, bump - 0.1, up - 0.1, 0.2), 80)
    sound_bubble(img, t, up, "UP!", 820, 700, (80, 200, 120), 0.7, 72)
    if more - 0.1 <= t < learn:
        sound_bubble(img, t, more - 0.1, "TRY AGAIN!", 760, 640, YEL, max(0.6, learn - more + 0.1), 58)
    if learn <= t < sure:
        d = ImageDraw.Draw(img)
        bx, by = px + 150, GROUND - 400
        d.ellipse([bx - 44, by - 44, bx + 44, by + 44], fill=(255, 245, 170), outline=WHITE, width=6)
        d.rectangle([bx - 16, by + 40, bx + 16, by + 64], fill=(170, 170, 190))
        glow(img, bx, by, 90, (255, 240, 150), 80)
    earned_fx(img, t, th, 560, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 3: push & glide, Bunny, round the rink
def glide_scroll(t):
    th = "glide"
    pushes = [wt1(th, 0, "push"), wt1(th, 0, "push", 1), wt1(th, 1, "bunny")]
    s = 140 * (t - verse_t(th))
    for p in pushes:
        if t > p: s += 320 * (1 - math.exp(-(t - p) / 0.5))
    # stop scrolling while circling the rink
    ar0 = line_t(th, 2) - 0.2
    if t > ar0:
        s0 = glide_scroll_at(ar0)
        return s0 + 140 * max(0, t - (line_e(th, 2) + 0.3))
    return s

def glide_scroll_at(t):
    th = "glide"
    pushes = [wt1(th, 0, "push"), wt1(th, 0, "push", 1), wt1(th, 1, "bunny")]
    s = 140 * (t - verse_t(th))
    for p in pushes:
        if t > p: s += 320 * (1 - math.exp(-(t - p) / 0.5))
    return s

def scroll_layer(img, t, s):
    d = ImageDraw.Draw(img)
    for k in range(-1, 6):
        x = ((k * 260 - s * 0.35) % 1560) - 200
        pine(d, x, 1030, 0.75 + 0.15 * (k % 2), (70, 120, 110))
    for k in range(-1, 4):
        x = ((k * 420 - s * 0.9) % 1680) - 200
        lamp_post(d, x, 1030, 0.9)

def scene_glide(img, t):
    th = "glide"
    s = glide_scroll(t)
    scroll_layer(img, t, s)
    p1 = wt1(th, 0, "push"); gl = wt1(th, 0, "glide"); p2 = wt1(th, 0, "push", 1)
    bun = wt1(th, 1, "bunny"); fr = wt1(th, 1, "friend")
    ar0 = line_t(th, 2) - 0.2; ar1 = line_e(th, 2) + 0.3
    sw = wt1(th, 3, "swishy"); so = wt1(th, 3, "swooshy"); icy = wt1(th, 3, "icy"); snd = earn_t(th)
    bq = smooth(prog(t, bun - 0.5, 0.8))
    cq = prog(t, ar0, ar1 - ar0)
    ang = 2 * math.pi * smooth(cq)
    circ = 0 < cq < 1
    # pair position: Pip at 360, Bunny at 600 (side by side); while circling, both orbit the rink centre
    cx, rx = 480, 200
    back = (1 - math.cos(ang)) / 2 if circ else 0       # 0 = front, 1 = far side of the rink
    dy = -40 * back
    sc = 1 - 0.12 * back
    off = 170 * math.sin(ang) if circ else 0
    pxx = 360 + off; bxx = 1250 - (1250 - 560) * bq + off
    lean_push = 10 * (pulse(t, [p1, p2], 0.5))
    tr_a = 1.0 if t < ar0 or t > ar1 else 0.5
    trail(img, pxx - 300, pxx - 110, GROUND - 2 + dy, tr_a)
    if t >= bun - 0.5: trail(img, bxx - 260, bxx - 80, GROUND - 2 + dy, tr_a * bq)
    hb = hop_arc(t, [snd], 0.4, 40)
    def draw_bun():
        if t >= bun - 0.5:
            s_ = 0.5 * sc
            draw_bunny(img, t, bxx, GROUND + dy, round(s_, 2), "up" if t >= snd or fr <= t < fr + 0.6 else ("hold" if circ else "down"), hb)
            bun_skates(img, bxx, GROUND + dy, s_, hb)
    def draw_p():
        flip = 60 if (p1 - 0.1 <= t < p1 + 0.4 or p2 - 0.1 <= t < p2 + 0.4) else (120 if (gl <= t < gl + 0.6 or t >= snd) else None)
        pip_skate(img, t, pxx, GROUND + dy, round(0.7 * sc, 3), gear=dict(boots=True, helmet=True), flip_override=flip,
                  lean=lean_push - (6 if gl <= t < gl + 0.6 else 0), lift=hb, joy=t >= snd or fr <= t < fr + 0.6, bob_amp=6)
    draw_p(); draw_bun()
    if circ or (ar0 - 0.1 <= t < ar1):
        hand_clasp(img, (pxx + bxx) / 2 + 8, GROUND + dy - 140 * sc, 0.75 * sc, 0.6, BUN)
    speed_lines(img, pxx - 130, GROUND - 200, window_amt(t, gl - 0.1, p2, 0.2) + window_amt(t, sw, snd, 0.2), 4, 120)
    sound_bubble(img, t, p1, "PUSH!", 760, 760, ORANGE, 0.6, 62)
    sound_bubble(img, t, gl, "GLIDE...", 760, 700, (170, 120, 240), 0.8, 62)
    sound_bubble(img, t, p2, "PUSH!", 760, 760, ORANGE, 0.6, 62)
    hearts_up(img, t, fr, (pxx + bxx) / 2, GROUND - 260, 1.3, 6, 4)
    if circ:
        d = ImageDraw.Draw(img)
        sound_bubble(img, t, ar0 + 0.2, "ROUND AND ROUND!", 540, 640, (170, 120, 240), max(0.8, ar1 - ar0 - 0.4), 52)
    sound_bubble(img, t, sw, "SWISH!", 300, 740, ICE, 0.6, 62)
    sound_bubble(img, t, so, "SWOOSH!", 800, 700, ICE, 0.6, 62)
    if icy - 0.1 <= t < icy + 1.0:
        twinkles(img, t, icy - 0.1, (100, 1120, 1000, 1230), 14, 1.0, 7)
    notes_up(img, t, snd, 540, GROUND - 320, 1.2, 4, 3)
    earned_fx(img, t, th, 560, 720)
    verse_common(img, t, th)

# ---------------------------------------------------------------- verse 4: Chick spins, Pip glides wide, medal
def scene_spin(img, t):
    th = "spin"
    fairy_lights(img, t, 480, 0, W, 50, 13, 2)
    spins = word_times(th, 0, "spin")
    wide = wt1(th, 1, "flippers"); chin = wt1(th, 1, "chin"); look = wt1(th, 2, "look"); grt = earn_t(th)
    tr = wt1(th, 3, "trying")
    # Chick spins on each "spin"
    chx = 880
    sx = 1.0; spin_on = False
    for st in spins:
        if st - 0.05 <= t < st + 0.4:
            q = (t - st + 0.05) / 0.45
            sx = max(0.12, abs(math.cos(math.pi * 2 * q))); spin_on = True
    hop_c = hop_arc(t, [grt], 0.4, 40)
    spr = chick_scaled(spin_on, 0.7)
    if sx != 1.0: spr = spr.resize((max(1, int(spr.width * sx)), spr.height), Image.LANCZOS)
    shadow(img, chx, GROUND, 95)
    comp(img, spr, chx - spr.width / 2, GROUND - spr.height + 4 - hop_c)
    chick_skates(img, chx, GROUND, 0.7, hop_c, sx)
    for k, st in enumerate(spins):
        swirl(img, t, st - 0.05, chx, GROUND - 60, 0.6, 100, [PINK, BUNC, PIPC][k])
        sound_bubble(img, t, st, "SPIN!", [620, 820, 980][k] if False else 820, 860 - 90 * k, [PINK, BUNC, PIPC][k], 0.45, 52 + 8 * k)
    # Grandpa watches from the left
    grandpa_skate(img, t, 115, GROUND, 0.68, smile=True, joy=t >= look, arms=40 if t >= grt else 0)
    hearts_up(img, t, look + 0.3, 120, GROUND - 250, 1.3, 5, 6)
    # Pip glides in with flippers wide
    gq = smooth(prog(t, wide - 0.4, max(0.8, chin - wide + 0.5)))
    px = 380 + 190 * gq
    spotlight(img, px, GROUND, window_amt(t, look - 0.2, verse_e(th), 0.3))
    trail(img, px - 260, px - 110, GROUND - 4, window_amt(t, wide - 0.4, look, 0.3))
    flip = 150 if wide - 0.2 <= t < look else (120 if t >= look else None)
    medal_q = smooth(prog(t, tr, max(0.4, grt - tr)))
    if t < tr:
        gear = dict(boots=True, helmet=True)
    else:
        gear = dict(boots=True, helmet=True, medal=medal_q >= 1)
    hop_p = hop_arc(t, [grt], 0.4, 60)
    ret, tilt = pip_skate(img, t, px, GROUND, 0.7, gear=gear, flip_override=flip, lean=-8 if wide <= t < look else 0,
                          lift=hop_p, joy=t >= look, bob_amp=8)
    if tr <= t and medal_q < 1:
        d = ImageDraw.Draw(img)
        mx = px; my = 470 + (GROUND - 190 - 470) * medal_q
        d.ellipse([mx - 24, my - 24, mx + 24, my + 24], fill=GOLD, outline=WHITE, width=4)
        d.polygon(star_pts(mx, my, 14), fill=(255, 245, 170))
    if look <= t < grt + 0.8:
        twinkles(img, t, look, (px - 200, GROUND - 420, px + 200, GROUND - 60), 10, max(1.0, grt - look + 0.8), 8)
    sound_bubble(img, t, wide, "FLIPPERS WIDE!", 560, 680, PIPC, 0.9, 54)
    sound_bubble(img, t, look, "LOOK AT PIP!", 560, 650, ORANGE, 0.9, 58)
    earned_fx(img, t, th, 560, 740)
    verse_common(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [270, 450, 630, 810]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    snowfall(img, t, 1.0, 30, 2)
    d = ImageDraw.Draw(img)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 140), "ICE", fit_font(d, "ICE", int(130 * sc), 1000), ICE, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 272), "SKATING!", fit_font(d, "SKATING!", int(150 * sc), 1000), YEL, stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 395), "with PIP!", fit_font(d, "with PIP!", int(76 * sc), 1000), WHITE, stroke=DEEP, sw=10, anchor="mm")
    pops = [TITLE_T[0], TITLE_T[1], TITLE_T[2], TITLE_T[2] + 0.35]
    for k, st in enumerate(pops):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        s = min(1.15, p); hop = hop_arc(t, [st], 0.35, 30)
        x, y = ICON_X[k], 640 - hop
        d.ellipse([x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s], fill=WHITE, outline=[ICE, (255, 120, 90), PINK, GOLD][k], width=8)
        if k == 1:
            hel = gear_img(boots=False, helmet=True)
            hs = hel.crop((70, 10, 310, 110)).resize((int(150 * s), int(62 * s)), Image.LANCZOS)
            comp(img, hs, x - hs.width / 2, y - hs.height / 2); d = ImageDraw.Draw(img)
        elif k == 2:
            d.polygon(star_pts(x, y, 46 * s), fill=GOLD)
        else:
            icon(d, ["boot", None, None, "medal"][k], x, y, 70 * s)
    # Pip glides in from the left on skates
    gq = smooth(prog(t, 0.0, 1.4))
    px = -150 + 750 * gq
    trail(img, px - 320, px - 120, 1221, 1 - prog(t, 2.5, 1.0))
    jump = 70 * pulse(t, [TITLE_T[2]], 0.5)
    pip_skate(img, t, px, 1225, 0.85, gear=dict(boots=True, helmet=True), flip_override=150 if t >= TITLE_T[2] else (120 if gq < 1 else 60),
              joy=t >= TITLE_T[2], lift=jump, lean=-6 if gq < 1 else 0)
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    snowfall(img, t, 1.0, 40, 9)
    fairy_lights(img, t, 470, 0, W, 50, 13, 4)
    hb = 30 * pulse(t, [oh["fun"], oh["pals"], oh["done"]], 0.45)
    sway = 22 * math.sin(t * 1.6)
    grandpa_skate(img, t, 150 + sway, GROUND, 0.7, smile=True, joy=t >= oh["fun"], arms=40 if t >= oh["done"] else 0, lift=hb * 0.6)
    wave = t >= oh["done"]
    pip_skate(img, t, 420 + sway, GROUND, 0.74, gear=dict(boots=True, helmet=True, medal=True),
              flip_override=(150 if int(t / BEAT) % 2 == 0 else 120) if wave or oh["thank"] <= t < oh["fun"] + 0.4 else 60,
              joy=t >= oh["thank"], lift=hb, bob_amp=8)
    draw_bunny(img, t, 680 + sway, GROUND, 0.5, "up" if wave else "down", hb * 0.7)
    bun_skates(img, 680 + sway, GROUND, 0.5, hb * 0.7)
    draw_chick(img, t, 890 + sway, GROUND, 0.6, wave or oh["pals"] <= t < oh["pals"] + 0.5, hb * 0.7)
    chick_skates(img, 890 + sway, GROUND, 0.6, hb * 0.7)
    trail(img, 0, W, GROUND + 10, 0.6)
    hearts_up(img, t, oh["thank"], 420, 900, 1.4, 6, 9)
    confetti(img, t, oh["done"], 2.4, 36, 7, 520)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "WE CAN SKATE!", fit_font(d, "WE CAN SKATE!", int(100 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")

def verse_common(img, t, th):
    draw_label(img, t, th)

SCENE_FN = {"ready": scene_ready, "wobble": scene_wobble, "glide": scene_glide, "spin": scene_spin}

@functools.lru_cache(maxsize=8)
def bg_cached(theme): return background(theme)

def scene_frame(theme, t):
    img = bg_cached(theme).copy()
    if theme == "intro":
        scene_intro(img, t)
    elif theme in THEMES:
        SCENE_FN[theme](img, t)
    elif theme == "outro":
        scene_outro(img, t)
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
