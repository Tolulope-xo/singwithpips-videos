"""Sing with Pip #79 — "Twelve Months! Sing with Pip!" — original SING-ALONG: the 12 months of the year, for New Year week.
Pip walks round a tiny TURNING PLANET; every month has its own patch of ground, sky, props and action.
V1 JAN FEB MAR (snow, hugs, kites, dance); V2 APR MAY JUN (splash, flowers pop, lemonade, shade); V3 JUL AUG SEP (dig, giant
sandcastle, off to school, friends); V4 OCT NOV DEC (leaves, colour leaf pile, hot soup, lights); outro = whole year spins + New Year.
NEW CALENDAR strip: 12 little month pages light up one by one. Original rhyme + tune (F major, 74 BPM "year carousel":
calliope organ + tuba oom-pah; music box / marimba / steel pan / squeeze-box take one season each).
Pip's sprite is identical to video #1.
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
THEMES = ["win", "spr", "sum", "aut"]
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melody (F-Dm | Bb-C | Am-Dm | Gm-C)
MEL = [["F5", "A5", "C6", "A5", "D5", "F5", "A5"], ["Bb5", "A5", "G5", "F5", "E5", "G5", "C6"],
       ["C6", "A5", "E5", "A5", "D5", "F5", "A5"], ["Bb5", "G5", "D5", "G5", "E5", "G5", "C5"]]
MO = [["D5", "F5", "Bb5", "D6", "C6", "A5", "F5"], ["G5", "Bb5", "D6", "Bb5", "C6", "E6", "G5"]]
VERSES = [
    ("win", ["Jan-u-ar-y, snow-flakes fall,", "Feb-ru-ar-y, hugs for all!", "March is win-dy, kites fly high,", "Three new months go danc-ing by!"]),
    ("spr", ["A-pril show-ers, splash, splash, splash!", "May has flow-ers, in a flash!", "June is sun-ny, lem-on-ade,", "Sip it slow-ly in the shade!"]),
    ("sum", ["Ju-ly beach day, dig, dig, dig!", "Au-gust cas-tles, nice and big!", "In Sep-tem-ber, off we go,", "Back to school with friends we know!"]),
    ("aut", ["In Oc-to-ber, leaves fall down,", "Red and or-ange, gold and brown!", "In No-vem-ber, soup is hot,", "De-cem-ber lights, what a lot!"]),
]
OUTRO = ["Twelve whole months and round we go,", "Hap-py New Year! Say hel-lo!"]
TITLE_WORDS = ["Twelve", "Months!", "Sing", "with", "Pip!"]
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

SCENES = [("intro", 0, 2), ("win", 2, 6), ("spr", 6, 10), ("sum", 10, 14), ("aut", 14, 18), ("outro", 18, 22)]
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
MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
# month index -> the line that introduces it
MLINE = [("win", 0), ("win", 1), ("win", 2), ("spr", 0), ("spr", 1), ("spr", 2), ("sum", 0), ("sum", 1), ("sum", 2), ("aut", 0), ("aut", 2), ("aut", 3)]
def month_t(m): return lt(*MLINE[m])
def splashes(): return [wi("spr", 0, k) for k in (2, 3, 4)]
def digs(): return [wi("sum", 0, k) for k in (3, 4, 5)]
def leaf_ts(): return [wi("aut", 1, k) for k in (0, 2, 3, 5)]
def bulb_ts(): a = wi("aut", 3, 1); return [a + .13 * k for k in range(14)]
def firework_ts(): a = wi("outro", 1, 0); return [a, wi("outro", 1, 1), wi("outro", 1, 2), wi("outro", 1, 4), 20.1 * BAR, 20.35 * BAR, 20.6 * BAR, 20.8 * BAR, 21 * BAR, 21.25 * BAR, 21.5 * BAR]

def sfx_events():
    ev = [(.02, ("spin", 0)), (.95, ("tada", 0)), (TITLE_T[-1], ("tada", 1))]
    for m in range(12): ev.append((month_t(m), ("whoosh", m % 4))); ev.append((month_t(m) + .12, ("ding", m)))
    for th, r in (("win", 3), ("spr", 3), ("sum", 3), ("aut", 1)): ev.append((lt(th, r), ("whoosh", 2)))
    ev += [(wi("win", 0, 1) + .2 * k, ("ding", 9 - k)) for k in range(5)] + [(wi("win", 1, 1), ("boing", 0)), (wi("win", 1, 3), ("ding", 7))]
    ev += [(wi("win", 2, 2), ("wind", 0)), (wi("win", 2, 3), ("flap", 0)), (wi("win", 2, 5), ("up", 1))] + [(wi("win", 3, k), ("clap", 0)) for k in (0, 1, 2, 4)]
    ev += [(s, ("splash", k)) for k, s in enumerate(splashes())] + [(wi("spr", 0, 1), ("rain", 0))]
    ev += [(wi("spr", 1, 2) + .17 * k, ("pop", k % 5)) for k in range(5)] + [(wi("spr", 1, 5), ("tada", 1)), (wi("spr", 2, 3), ("glug", 0)), (wi("spr", 3, 0), ("sip", 0)), (wi("spr", 3, 2), ("sip", 1)), (wi("spr", 3, 5), ("ding", 5))]
    ev += [(s, ("dig", k)) for k, s in enumerate(digs())] + [(wi("sum", 1, 1), ("up", 0)), (wi("sum", 1, 4), ("boing", 1)), (wi("sum", 1, 4) + .05, ("tada", 0))]
    ev += [(wi("sum", 2, 2) + E * k, ("step", k)) for k in range(5)] + [(wi("sum", 3, 2), ("bell", 0)), (wi("sum", 3, 4), ("ding", 6))]
    ev += [(wi("aut", 0, 2), ("rustle", 0)), (wi("aut", 0, 4), ("rustle", 1))] + [(s, ("pop", k)) for k, s in enumerate(leaf_ts())] + [(leaf_ts()[-1] + .02, ("rustle", 1)), (leaf_ts()[-1] + .02, ("tada", 1))]
    ev += [(wi("aut", 2, 2), ("glug", 1)), (wi("aut", 2, 4) + .1, ("blow", 0))] + [(s, ("ding", k % 10)) for k, s in enumerate(bulb_ts())]
    ev += [(wi("outro", 0, 0), ("spin", 1)), (wi("outro", 0, 4), ("up", 1))] + [(s, ("fire", k)) for k, s in enumerate(firework_ts())] + [(21 * BAR, ("tada", 1))]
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
    def calliope(m, d):                                  # breathy fairground pipe
        t = T(d); f = midi_f(m) * (1 + .007 * np.sin(2 * np.pi * 6.3 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + .32 * np.sin(2 * ph) + .22 * np.sin(3 * ph) + .08 * np.sin(5 * ph)) * env(t, d, .018, .05) + noise(d, 1500, 5000, 5) * env(t, d, .01, .05) * .05
    @functools.lru_cache(None)
    def tuba(m, d=.34):
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 * np.exp(-t * k * 1.2) for k in range(1, 7)) * env(t, d, .02, .08)
    @functools.lru_cache(None)
    def mbox(m, d=1.1): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .3 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 16) + .12 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 30)) * env(t, d, .001)
    @functools.lru_cache(None)
    def marimba(m, d=.45): t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 8) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26)) * env(t, d, .002)
    @functools.lru_cache(None)
    def pan(m, d=.6):                                    # steel pan: partials bloom just after the hit
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .7 * np.sin(2 * np.pi * f * 2.005 * t) * np.exp(-t * 7) * np.minimum(1, t / .02) + .3 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 12)) * env(t, d, .003)
    @functools.lru_cache(None)
    def squeeze(m, d):                                   # squeeze-box: two detuned reeds
        t = T(d); y = 0
        for dt in (.996, 1.004):
            f = midi_f(m) * dt; y = y + sum(np.sin(2 * np.pi * f * k * t) / k * (.6 if k % 2 == 0 else 1) for k in range(1, 9))
        return y * .5 * env(t, d, .04, .08)
    @functools.lru_cache(None)
    def kick(): t = T(.2); return np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 35)) / SR) * np.exp(-t * 16)
    @functools.lru_cache(None)
    def snare(): t = T(.14); return (noise(.14, 1200, 7000, 3) + .5 * np.sin(2 * np.pi * 210 * t)) * np.exp(-t * 32)
    @functools.lru_cache(None)
    def shaker(): t = T(.08); return noise(.08, 5000, 11000, 8) * np.sin(np.pi * t / .08)
    @functools.lru_cache(None)
    def cym(d=1.1): t = T(d); return noise(d, 4000, 13000, 9) * np.exp(-t * 4.5)
    def slide(d, f0, f1): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1)
    CH = {"F": (60, 65, 69), "Dm": (62, 65, 69), "Bb": (62, 65, 70), "C": (60, 64, 67), "Am": (60, 64, 69), "Gm": (62, 67, 70)}
    ROOT = {"F": 41, "Dm": 38, "Bb": 34, "C": 36, "Am": 45, "Gm": 43}
    V = [["F", "Dm"], ["Bb", "C"], ["Am", "Dm"], ["Gm", "C"]]
    bars = [["F", "Dm"], ["Gm", "C"]] + V * 4 + [["Bb", "F"], ["Gm", "Gm"], ["C", "C"], ["F"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; vi = (b - 2) // 4 if 2 <= b < 18 else None; role = (b - 2) % 4 if vi is not None else None; half = BAR / 2
        if b == 21:
            for j, m in enumerate((53, 60, 65, 69, 72, 77, 81, 84)): add(mbox(m, 1.9), t0 + j * .05, .12)
            for m in (60, 65, 69, 72): add(calliope(m, 1.6), t0, .06)
            add(tuba(29, .9), t0, .3); add(cym(1.6), t0, .1); add(kick(), t0, .4); continue
        for ci, ch in enumerate(chs):
            cv, r, h0 = CH[ch], ROOT[ch], t0 + ci * half; r5 = r + 7 if r < 42 else r - 5
            add(tuba(r), h0, .3); add(tuba(r5), h0 + Q, .22)
            if vi is None:                               # full carousel
                for k in (.5, 1.5):
                    for m in cv: add(calliope(m, .2), h0 + k * Q, .06)
                for k in range(4): add(mbox(cv[(0, 1, 2, 1)[k]] + 24), h0 + k * Q / 2, .05)
            elif vi == 0:                                # winter music box
                for k in range(8): add(mbox(cv[(0, 2, 1, 2, 0, 1, 2, 1)[k]] + 24), h0 + k * S16, .055)
                for m in cv: add(calliope(m, half * .95), h0, .022)
            elif vi == 1:                                # spring marimba
                for k, i in ((0, 0), (.5, 1), (.75, 2), (1.25, 1), (1.5, 2)): add(marimba(cv[i] + 12), h0 + k * Q, .11); add(marimba(cv[i]), h0 + k * Q, .07)
                for m in cv: add(calliope(m + 12, .12), h0 + 1.5 * Q, .025)
            elif vi == 2:                                # summer steel pan
                for k, i in ((0, 0), (.75, 1), (1, 2), (1.5, 1), (1.75, 2)): add(pan(cv[i] + 12), h0 + k * Q, .085)
                for k in (.5, 1.5):
                    for m in cv: add(marimba(m, .2), h0 + k * Q, .06)
            else:                                        # autumn squeeze-box
                for k in (.5, 1.5):
                    for m in cv: add(squeeze(m, .2), h0 + k * Q, .04)
                add(squeeze(cv[0] - 12, half * .95), h0, .03)
                if role == 3:
                    for k in range(8): add(mbox(cv[k % 3] + 24), h0 + k * S16, .04)
        add(kick(), t0, .3); add(kick(), t0 + 2 * Q, .26)
        if vi != 0:
            for k in (1, 3): add(snare(), t0 + k * Q, .1)
        for k in range(16 if vi == 2 else 8): add(shaker(), t0 + k * (S16 if vi == 2 else Q / 2), .035 if k % 2 else .06)
        if role == 3 or b == 1:                          # roll into the next season
            for j in range(6): add(snare(), t0 + BAR - (6 - j) * S16 * .9, .03 + .012 * j)
        if role == 0 or b in (0, 18, 19): add(cym(), t0, .06)
        if role == 1:                                    # carousel answer lick
            for j, m in enumerate((84, 81, 79, 77)): add(calliope(m, .13), t0 + 3 * Q + j * S16, .035)
    for L in LINES:
        for k, m in enumerate(L["mel"]): add(calliope(N[m], .3), L["bar"] * BAR + k * E * L["span"], .13 if with_lead else .05); add(mbox(N[m] + 12, .5), L["bar"] * BAR + k * E * L["span"], .03)
    for k, m in enumerate(("F5", "A5", "C6", "D6", "F6")): add(mbox(N[m]), TITLE_T[k] + .02, .12)
    SC = [77, 79, 81, 82, 84, 86, 88, 89, 91, 93]
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(.5); add(noise(.5, 350, 3200, 20 + a) * np.sin(np.pi * t / .5) ** 2, st - .1 if st > .1 else st, .07)
        elif kind == "spin": [add(mbox(65 + (0, 4, 7, 12, 9, 5)[j % 6] + 12, .4), st + j * .075, .09) for j in range(12)]; add(slide(.9, 300, 900), st, .03)
        elif kind == "wind": t = T(1.7); add(noise(1.7, 400, 1300, 71) * np.sin(np.pi * t / 1.7) * (1 + .4 * np.sin(2 * np.pi * 2.2 * t)), st, .07)
        elif kind == "rain":
            for j in range(26): add(slide(.05, 1000 + 170 * (j * 5 % 9), 1700 + 190 * (j * 5 % 9)), st + j * .085, .018)
        elif kind == "splash": t = T(.42); add(noise(.42, 700, 7000, 30 + a) * np.exp(-t * 10) * np.minimum(1, t / .01), st, .22); add(slide(.12, 300, 850 + 120 * a), st + .05, .07)
        elif kind == "glug": [add(slide(.09, 260 + 40 * j, 560 + 60 * j), st + j * .13, .07) for j in range(5)]
        elif kind == "sip": t = T(.5); add(noise(.5, 1800, 4800, 40 + a) * np.minimum(1, t / .1) * np.clip((.5 - t) / .1, 0, 1) * (1 + .6 * np.sin(2 * np.pi * 24 * t)), st, .05)
        elif kind == "dig": t = T(.26); add(noise(.26, 900, 4500, 50 + a) * np.sin(np.pi * t / .26) ** .7, st, .16); add(slide(.12, 240, 130), st, .1)
        elif kind == "step": add(marimba((60, 67)[a % 2], .2), st, .1); t = T(.05); add(noise(.05, 300, 1500, 60) * np.exp(-t * 60), st, .15)
        elif kind == "bell": [add(mbox(88 - 12 * 0 + (j % 2) * 3, .5), st + j * .11, .09) for j in range(6)]
        elif kind == "rustle":
            for j in range(5): t = T(.12); add(noise(.12, 1800, 6500, 80 + j) * np.sin(np.pi * t / .12), st + j * .1, .07)
        elif kind == "blow": t = T(.7); add(noise(.7, 500, 2200, 90) * np.sin(np.pi * t / .7), st, .08)
        elif kind == "fire": add(slide(.28, 500, 1500), st - .25, .03); t = T(.7); add(noise(.7, 300, 5000, 95 + a) * np.exp(-t * 9), st, .13); [add(mbox(SC[(a + 3 * j) % 10] + 7, .4), st + .1 + .06 * j, .035) for j in range(5)]
        elif kind == "boing": t = T(.4); f = 330 + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, .1)
        elif kind == "clap": t = T(.16); add(noise(.16, 900, 4500, 61) * np.exp(-t * 35), st, .25)
        elif kind == "pop": add(slide(.09, 420 + 90 * a, 1000 + 180 * a), st, .1)
        elif kind == "flap": t = T(.3); add(noise(.3, 250, 1200, 15) * np.sin(np.pi * t / .3) ** 2, st, .14)
        elif kind == "up": add(slide(.5, 380 + 40 * a, 1100 + 80 * a), st, .045)
        elif kind == "ding": add(mbox(SC[a % 10], 1.0), st, .08)
        elif kind == "tada":
            for j, m in enumerate((65, 69, 72, 77, 81)): add(mbox(m + 12, .9), st + j * .05, .08)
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

# ---------------------------------------------------------------- month props (original simple designs, bottom-centre anchored)
def spr(size): return lambda fn: functools.lru_cache(None)(lambda *a: aa_layer(size, lambda d, s: fn(d, s, *a)))
def E_(d, s, x, y, rx, ry, col): ell(d, s, (x - rx, y - ry, x + rx, y + ry), fill=col)
def RR(d, s, x0, y0, x1, y1, r, col, **kw): d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=col, **kw)
def face(d, s, x, y, k=1.0, col=INK, cheeks=True):
    for sg in (-1, 1):
        E_(d, s, x + sg * 24 * k, y, 8 * k, 11 * k, col); E_(d, s, x + sg * 24 * k + 3 * k, y - 4 * k, 3 * k, 3 * k, WHITE)
        if cheeks: E_(d, s, x + sg * 42 * k, y + 16 * k, 11 * k, 7 * k, (255, 150, 160))
    d.arc([(x - 16 * k) * s, (y + 2 * k) * s, (x + 16 * k) * s, (y + 28 * k) * s], 15, 165, fill=col, width=max(2, int(6 * k * s)))
@spr((300, 400))
def snowman(d, s):
    for a in (-1, 1): line(d, s, [(150 + a * 60, 210), (150 + a * 130, 150)], (130, 90, 60), 10); line(d, s, [(150 + a * 108, 170), (150 + a * 128, 186)], (130, 90, 60), 8)
    E_(d, s, 150, 310, 98, 88, (214, 230, 248)); E_(d, s, 146, 305, 94, 84, WHITE); E_(d, s, 150, 196, 74, 68, WHITE); E_(d, s, 150, 104, 60, 56, WHITE)
    face(d, s, 150, 98, 1); poly(d, s, [(146, 106), (200, 118), (146, 122)], fill=ORANGE); RR(d, s, 96, 146, 204, 172, 12, RED); RR(d, s, 176, 160, 204, 230, 10, RED)
    [E_(d, s, 150, y, 8, 8, INK) for y in (205, 235, 290, 325)]; RR(d, s, 112, 10, 188, 62, 8, (60, 70, 140)); RR(d, s, 88, 52, 212, 68, 8, (60, 70, 140)); RR(d, s, 112, 40, 188, 54, 1, YEL)
@spr((260, 420))
def pine(d, s, snow=True):
    RR(d, s, 114, 340, 146, 418, 4, (130, 90, 60))
    for y, w in ((130, 70), (220, 98), (330, 124)): poly(d, s, [(130, y - 120), (130 - w, y + 30), (130 + w, y + 30)], fill=(52, 140, 104)); poly(d, s, [(130, y - 120), (130 - w * .45, y - 52), (130 - w * .1, y - 66), (130 + w * .2, y - 48), (130 + w * .45, y - 52)], fill=WHITE) if snow else None
@spr((340, 440))
def heart_tree(d, s):
    RR(d, s, 154, 230, 186, 438, 8, (150, 96, 90)); line(d, s, [(170, 330), (240, 270)], (150, 96, 90), 14); E_(d, s, 170, 150, 140, 130, (255, 172, 200)); E_(d, s, 80, 210, 70, 60, (255, 172, 200)); E_(d, s, 262, 206, 70, 62, (255, 172, 200)); E_(d, s, 140, 110, 80, 60, (255, 196, 216))
    for x, y, r in ((100, 100, 26), (180, 70, 30), (250, 130, 26), (70, 200, 24), (160, 170, 34), (250, 220, 28)): poly(d, s, [(x - r * .97, y - .1 * r), (x + r * .97, y - .1 * r), (x, y + r)], fill=RED); E_(d, s, x - r / 2, y - r * .3, r / 2, r / 2, RED); E_(d, s, x + r / 2, y - r * .3, r / 2, r / 2, RED)
@spr((420, 400))
def bent_tree(d, s):                      # blown over by the wind (to the left)
    line(d, s, bez((270, 398), (270, 300), (240, 220), (190, 150)), (140, 95, 60), 30)
    for x, y, r in ((190, 120, 74), (120, 110, 62), (70, 126, 44), (150, 170, 54), (230, 90, 50)): E_(d, s, x, y, r, r * .8, (120, 200, 110))
    for x, y, r in ((170, 100, 40), (110, 96, 34)): E_(d, s, x, y, r, r * .7, (160, 222, 130))
@spr((300, 420))
def kite(d, s, c=0):
    a, b = (((255, 90, 110), YEL), ((70, 170, 250), WHITE), ((160, 110, 240), (255, 170, 60)))[c]
    poly(d, s, [(150, 10), (270, 130), (150, 300), (30, 130)], fill=a); poly(d, s, [(150, 10), (270, 130), (150, 130)], fill=b); poly(d, s, [(150, 300), (30, 130), (150, 130)], fill=b); face(d, s, 150, 128, 1.1)
@spr((420, 330))
def umbrella(d, s, a=(255, 90, 110), b=(255, 226, 110)):
    P = lambda x0, x1: seg_poly((x0, 20, x1, 320), 180, 360)
    poly(d, s, P(10, 410), fill=a); poly(d, s, P(80, 340), fill=b); poly(d, s, P(155, 265), fill=a); [E_(d, s, x, 172, 34 if i in (0, 3) else 38, 20, c) for i, (x, c) in enumerate(((45, a), (118, b), (302, b), (375, a)))]; E_(d, s, 210, 172, 54, 20, a); RR(d, s, 203, 2, 217, 40, 6, WHITE); RR(d, s, 204, 170, 216, 330, 5, (120, 90, 80))
@spr((170, 300))
def flower(d, s, c=0):
    col = (PINK, YEL, (190, 130, 250), (255, 130, 70), WHITE)[c]; line(d, s, [(85, 298), (85, 110)], (60, 160, 80), 13); poly(d, s, [(85, 250), (20, 190), (62, 260)], fill=(80, 185, 95)); poly(d, s, [(85, 230), (150, 175), (110, 245)], fill=(80, 185, 95))
    for j in range(8): a = j * math.pi / 4; E_(d, s, 85 + 46 * math.cos(a), 85 + 46 * math.sin(a), 30, 30, col)
    E_(d, s, 85, 85, 42, 42, (255, 236, 150) if c != 1 else (255, 170, 70)); face(d, s, 85, 80, .7)
@spr((420, 420))
def stand(d, s):                          # lemonade stand
    for x in (40, 366): RR(d, s, x, 60, x + 16, 300, 3, (200, 140, 90))
    for j in range(6): RR(d, s, 14 + j * 65.5, 40, 14 + (j + 1) * 65.5, 110, 1, (YEL, WHITE)[j % 2]); E_(d, s, 14 + (j + .5) * 65.5, 110, 32.7, 24, (YEL, WHITE)[j % 2])
    RR(d, s, 20, 240, 400, 418, 14, (255, 160, 90)); RR(d, s, 8, 222, 412, 258, 12, (222, 120, 60))
    E_(d, s, 210, 335, 62, 56, (255, 230, 70)); E_(d, s, 210, 335, 50, 44, (255, 248, 190)); [line(d, s, [(210, 335), (210 + 44 * math.cos(j * 1.047), 335 + 38 * math.sin(j * 1.047))], (255, 220, 60), 7) for j in range(6)]
    RR(d, s, 160, 136, 246, 226, 16, (255, 240, 130)); RR(d, s, 160, 118, 246, 226, 16, None, outline=WHITE, width=int(7 * s)); d.arc([232 * s, 140 * s, 282 * s, 200 * s], -90, 90, fill=WHITE, width=int(8 * s)); [E_(d, s, x, 210, 20, 20, YEL) for x in (76, 112, 330)]; E_(d, s, 94, 184, 20, 20, YEL)
@spr((200, 330))
def glass(d, s, lv=10):                   # lv 0..10 lemonade level
    line(d, s, [(118, 210), (150, 20), (184, 10)], (255, 100, 130), 13); top = 300 - 20 * lv
    if lv > 0: poly(d, s, [(30 + (300 - top) * -.04 + 12, 306), (158, 306), (160 + (300 - top) * .04, top), (40 - (300 - top) * .04, top)], fill=(255, 232, 90)); E_(d, s, 100, top, 62 + (300 - top) * .03, 10, (255, 246, 170))
    d.line([(x * s, y * s) for x, y in ((26, 80), (40, 312), (160, 312), (174, 80))], fill=(236, 250, 255), width=int(10 * s), joint="curve"); E_(d, s, 30, 84, 34, 34, YEL); E_(d, s, 30, 84, 25, 25, (255, 248, 190))
@spr((420, 460))
def palm(d, s):
    line(d, s, bez((200, 458), (190, 340), (240, 240), (220, 130)), (180, 130, 80), 30)
    for a, L in ((-200, 170), (-160, 170), (-120, 130), (-60, 130), (-20, 170), (20, 160)):
        r = math.radians(a); x1, y1 = 220 + L * math.cos(r), 130 + L * math.sin(r) * .7; poly(d, s, bez((220, 130), (220 + L * .3 * math.cos(r), 90 + L * .5 * math.sin(r)), (x1 - 20 * math.cos(r), y1 - 40), (x1, y1 + 30)) + bez((x1, y1 + 30), (x1 - 40 * math.cos(r), y1 + 10), (220 + 40 * math.cos(r), 150), (220, 140)), fill=(60, 175, 110))
    [E_(d, s, x, y, 19, 19, (150, 96, 60)) for x, y in ((202, 152), (238, 156))]
@spr((170, 190))
def bucket(d, s):
    d.arc([24 * s, 4 * s, 146 * s, 130 * s], 180, 360, fill=WHITE, width=int(9 * s)); poly(d, s, [(14, 66), (156, 66), (134, 188), (36, 188)], fill=(255, 100, 110)); RR(d, s, 8, 56, 162, 84, 12, (255, 140, 140)); poly(d, s, star_pts(85, 134, 32), fill=YEL)
@spr((120, 330))
def spade(d, s): RR(d, s, 52, 30, 68, 210, 6, (90, 170, 250)); RR(d, s, 24, 8, 96, 40, 14, (90, 170, 250)); poly(d, s, [(20, 200), (100, 200), (100, 270), (60, 326), (20, 270)], fill=YEL); RR(d, s, 54, 210, 66, 270, 5, (230, 180, 30))
SAND, SAND_D = (255, 214, 130), (232, 180, 90)
@spr((600, 620))
def castle(d, s):
    def tower(x, w, y, h, cone=None):
        RR(d, s, x - w / 2, y, x + w / 2, y + h, 6, SAND); [RR(d, s, x - w / 2 - 6 + j * (w + 12) / 5, y - 24, x - w / 2 - 6 + (j + .6) * (w + 12) / 5, y + 14, 4, SAND) for j in range(5)]; RR(d, s, x + w / 2 - 16, y + 10, x + w / 2, y + h, 2, SAND_D)
    tower(110, 130, 330, 288); tower(490, 130, 330, 288); RR(d, s, 130, 420, 470, 618, 4, SAND); [RR(d, s, 180 + j * 52, 396, 212 + j * 52, 430, 4, SAND) for j in range(5)]; tower(300, 170, 210, 408)
    poly(d, s, [(300, 90), (200, 214), (400, 214)], fill=(255, 130, 120)); RR(d, s, 296, 10, 304, 100, 2, WHITE); poly(d, s, [(304, 14), (380, 40), (304, 66)], fill=PINK)
    for x, c in ((110, AQUA), (490, YEL)): RR(d, s, x - 4, 210, x + 4, 330, 2, WHITE); poly(d, s, [(x + 4, 214), (x + 70, 236), (x + 4, 258)], fill=c)
    RR(d, s, 252, 500, 348, 680, 48, (190, 130, 70)); face(d, s, 300, 330, 1.7); [E_(d, s, x, y, 15, 15, c) for x, y, c in ((110, 440, WHITE), (490, 440, PINK), (170, 560, PINK), (430, 560, WHITE), (400, 480, AQUA), (200, 480, YEL))]
@spr((620, 560))
def school(d, s):
    RR(d, s, 30, 230, 590, 558, 10, (255, 190, 110)); RR(d, s, 200, 130, 420, 558, 8, (250, 120, 100)); poly(d, s, [(310, 10), (180, 140), (440, 140)], fill=(90, 110, 200)); RR(d, s, 16, 212, 204, 244, 8, (90, 110, 200)); RR(d, s, 416, 212, 604, 244, 8, (90, 110, 200))
    E_(d, s, 310, 200, 46, 46, WHITE); line(d, s, [(310, 200), (310, 170)], DEEP, 7); line(d, s, [(310, 200), (332, 208)], DEEP, 7)
    for x in (56, 132, 440, 516): RR(d, s, x, 290, x + 52, 370, 8, (190, 236, 255)); RR(d, s, x + 23, 290, x + 29, 370, 1, WHITE)
    RR(d, s, 250, 400, 370, 570, 50, (70, 90, 170)); RR(d, s, 307, 402, 313, 558, 1, YEL); f = font(int(46 * s), True); d.text((310 * s, 320 * s), "SCHOOL", font=f, fill=WHITE, anchor="mm")
    for x, c in ((82, RED), (158, YEL), (466, LEAF), (542, PINK)): poly(d, s, star_pts(x, 440, 26), fill=c)
AUTC = ((226, 60, 50), (250, 140, 40), (255, 200, 50), (150, 90, 50))
@spr((460, 520))
def autumn_tree(d, s):
    RR(d, s, 208, 300, 252, 518, 10, (130, 84, 56)); line(d, s, [(230, 400), (330, 320)], (130, 84, 56), 18); rg = random.Random(4)
    for k in range(26): a, r = rg.uniform(0, 6.28), 150 * math.sqrt(rg.random()); E_(d, s, 230 + r * math.cos(a), 190 + r * .85 * math.sin(a), 56, 50, AUTC[k % 3])
@spr((200, 230))
def leaf(d, s, c=0, eyes=True):
    col = AUTC[c]; pts = [(100, 6), (124, 58), (166, 40), (156, 90), (196, 104), (150, 140), (156, 176), (100, 164), (44, 176), (50, 140), (4, 104), (44, 90), (34, 40), (76, 58)]; poly(d, s, pts, fill=col); line(d, s, [(100, 40), (100, 224)], darker(col, 45), 9)
    for sg in (-1, 1): line(d, s, [(100, 150), (100 + sg * 60, 110)], darker(col, 30), 5)
    if eyes: face(d, s, 100, 92, 1.0)
@spr((440, 330))
def soup(d, s):                           # big happy soup pot on a tree stump
    RR(d, s, 90, 250, 350, 328, 14, (160, 110, 70)); E_(d, s, 220, 252, 130, 22, (214, 168, 116)); [E_(d, s, 220, 252, r, r * .17, c) for r, c in ((90, (190, 140, 90)), (72, (214, 168, 116)))]
    for sg in (-1, 1): d.arc([(220 + sg * 160 - 40) * s, 90 * s, (220 + sg * 160 + 40) * s, 160 * s], 0, 360, fill=(200, 50, 70), width=int(16 * s))
    RR(d, s, 66, 60, 374, 250, 70, (240, 80, 90)); RR(d, s, 54, 50, 386, 84, 16, (200, 50, 70)); E_(d, s, 220, 58, 148, 20, (255, 170, 60)); [E_(d, s, x, y, 15, 7, c) for x, y, c in ((130, 56, LEAF), (190, 62, (255, 110, 60)), (250, 54, LEAF), (310, 60, (255, 230, 120)))]; face(d, s, 220, 150, 1.8)
@spr((260, 260))
def gift(d, s, c=0): a, b = ((RED, YEL), (BLUE, WHITE), (LEAF, PINK))[c]; RR(d, s, 30, 100, 230, 258, 10, a); RR(d, s, 18, 76, 242, 118, 10, lighter(a, 25)); RR(d, s, 112, 76, 148, 258, 1, b); [d.ellipse([(130 + sg * 44 - 40) * s, 26 * s, (130 + sg * 44 + 40) * s, 82 * s], outline=b, width=int(16 * s)) for sg in (-1, 1)]
@spr((150, 150))
def lamp(d, s): RR(d, s, 60, 20, 90, 50, 4, (120, 130, 150)); E_(d, s, 75, 90, 46, 50, (255, 236, 140))
@spr((230, 230))
def cloud_spr(d, s): cloud(d, 110 * s, 110 * s, 1.0 * s)
@spr((240, 260))
def tulips(d, s):
    for x, y, c in ((50, 90, RED), (120, 60, YEL), (190, 95, PINK)): line(d, s, [(x, y), (x, 258)], (60, 160, 80), 10); E_(d, s, x, y, 28, 34, c); [poly(d, s, [(x + j * 18 - 14, y - 10), (x + j * 18 + 14, y - 10), (x + j * 20, y - 46)], fill=c) for j in (-1, 0, 1)]

# ---------------------------------------------------------------- skies, one per month
SKY = [((96, 160, 232), (214, 234, 255)), ((255, 140, 186), (255, 224, 232)), ((70, 180, 240), (214, 244, 250)), ((104, 132, 186), (196, 218, 236)), ((120, 206, 255), (250, 246, 214)), ((255, 178, 60), (255, 240, 160)),
       ((40, 178, 232), (196, 246, 250)), ((250, 120, 110), (255, 226, 150)), ((110, 170, 250), (255, 236, 200)), ((255, 146, 70), (255, 224, 150)), ((104, 84, 150), (244, 190, 160)), ((22, 26, 86), (96, 92, 186))]
GRD = [(236, 246, 255), (255, 214, 230), (150, 214, 120), (92, 186, 122), (124, 208, 92), (184, 216, 84), (252, 222, 146), (244, 204, 124), (134, 194, 104), (228, 156, 76), (176, 126, 94), (224, 234, 255)]
@functools.lru_cache(None)
def sky(m):
    rg = random.Random(m + 3); lo = SKY[m][1]
    def f(d, s):
        hill = lambda x, y, r, c: E_(d, s, x, y + r, r, r, c)
        if m == 0: [poly(d, s, [(x, 1300), (x + 260, y), (x + 520, 1300)], fill=(176, 206, 242)) or poly(d, s, [(x + 260, y), (x + 200, y + (1300 - y) * .23), (x + 250, y + 90), (x + 290, y + 80), (x + 320, y + (1300 - y) * .23)], fill=WHITE) for x, y in ((-160, 760), (240, 640), (640, 780))]
        if m == 1:
            for k in range(16): x, y, r = rg.uniform(20, 1060), rg.uniform(430, 1100), rg.uniform(24, 60); poly(d, s, [(x - r * .97, y - .1 * r), (x + r * .97, y - .1 * r), (x, y + r)], fill=(255, 190, 212)); [E_(d, s, x + sg * r / 2, y - r * .3, r / 2, r / 2, (255, 190, 212)) for sg in (-1, 1)]
        if m == 2:
            hill(200, 1000, 420, (176, 226, 170)); hill(900, 1040, 380, (190, 232, 180)); [cloud(d, x * s, y * s, k * s) for x, y, k in ((180, 520, 1.1), (840, 470, .9), (560, 760, .7))]
        if m == 3:
            for k, c in enumerate(((255, 120, 120), (255, 190, 100), (255, 240, 130), (140, 220, 140), (120, 180, 250), (190, 150, 250))): r = 560 - k * 34; d.arc([(700 - r) * s, (1120 - r) * s, (700 + r) * s, (1120 + r) * s], 180, 360, fill=blend(c, lo, .35), width=int(36 * s))
            [cloud(d, x * s, y * s, k * s, (226, 234, 246)) for x, y, k in ((160, 470, 1.5), (520, 450, 1.8), (900, 480, 1.5))]
        if m == 4: hill(250, 960, 500, (180, 230, 150)); hill(880, 1000, 420, (200, 238, 160)); [cloud(d, x * s, y * s, k * s) for x, y, k in ((200, 500, .9), (880, 560, 1.0))]
        if m == 5:
            for k in range(20): a = k * math.pi / 10; poly(d, s, [(780, 620), (780 + 1500 * math.cos(a), 620 + 1500 * math.sin(a)), (780 + 1500 * math.cos(a + .16), 620 + 1500 * math.sin(a + .16))], fill=(255, 224, 120))
        if m == 6: d.rectangle([0, 860 * s, W * s, 1300 * s], fill=(40, 140, 220)); [d.arc([(x + (y // 60 % 2) * 60) * s, y * s, (x + (y // 60 % 2) * 60 + 90) * s, (y + 34) * s], 180, 360, fill=(150, 214, 250), width=int(7 * s)) for y in range(890, 1240, 60) for x in range(-60, W, 150)]; E_(d, s, 850, 560, 84, 84, (255, 236, 120)); cloud(d, 220 * s, 520 * s, 1.0 * s); poly(d, s, [(420, 850), (420, 700), (530, 850)], fill=WHITE); poly(d, s, [(360, 862), (560, 862), (520, 906), (400, 906)], fill=RED)
        if m == 7: E_(d, s, 540, 900, 300, 300, (255, 206, 120)); E_(d, s, 540, 900, 230, 230, (255, 236, 160)); d.rectangle([0, 900 * s, W * s, 1300 * s], fill=(240, 130, 130)); [d.rounded_rectangle([(540 - w) * s, y * s, (540 + w) * s, (y + 14) * s], 7 * s, fill=(255, 214, 150)) for y, w in ((930, 250), (975, 200), (1020, 230), (1070, 150))]
        if m == 8:
            for k in range(8): x = k * 150 - 30; h = 760 + (k * 73 % 160); RR(d, s, x, h, x + 130, 1300, 6, ((196, 214, 246), (252, 214, 190), (214, 232, 206))[k % 3]); poly(d, s, [(x - 10, h), (x + 65, h - 80), (x + 140, h)], fill=(170, 180, 226)); [RR(d, s, x + dx, h + dy, x + dx + 28, h + dy + 36, 4, (255, 244, 200)) for dx in (24, 78) for dy in (40, 110)]
            [cloud(d, x * s, y * s, .9 * s) for x, y in ((250, 500), (820, 540))]
        if m == 9: [E_(d, s, x, y, 120, 130, blend(AUTC[k % 3], lo, .45)) for k, (x, y) in enumerate(((60, 900), (230, 840), (420, 920), (640, 850), (820, 910), (1010, 840)))]; d.rectangle([0, 940 * s, W * s, 1300 * s], fill=(246, 186, 110)); E_(d, s, 840, 540, 78, 78, (255, 240, 180))
        if m == 10: hill(150, 940, 500, (206, 150, 160)); hill(860, 900, 560, (190, 134, 156)); [cloud(d, x * s, y * s, k * s, (210, 190, 220)) for x, y, k in ((200, 520, 1.2), (800, 470, 1.4))]
        if m == 11: stars_field(d, 0, (0, 0, 1, 1)); [E_(d, s, rg.uniform(0, W), rg.uniform(0, 1100), r_, r_, (255, 250, 220)) for r_ in [rg.uniform(1.5, 5) for _ in range(120)]]; E_(d, s, 200, 560, 76, 76, (255, 244, 190)); E_(d, s, 234, 540, 66, 66, blend(SKY[11][0], SKY[11][1], .3)); hill(200, 1010, 420, (120, 124, 206)); hill(900, 1000, 460, (134, 138, 216))
    im = vgrad(*SKY[m], h=1300); base = Image.new("RGB", (W, H), lo); base.paste(im, (0, 0)); base = base.convert("RGBA"); base.alpha_composite(aa_layer((W, H), f, 2)); return base

# ---------------------------------------------------------------- the little planet
PROPS = {0: [(.17, snowman, (), .95), (-.42, pine, (True,), .7), (.44, pine, (True,), .62)], 1: [(.24, heart_tree, (), .95), (-.44, heart_tree, (), .55)], 2: [(.36, bent_tree, (), .95), (-.46, bent_tree, (), .5)],
         3: [(.4, tulips, (), .6), (-.45, tulips, (), .55)], 4: [(-.47, tulips, (), .6), (.47, tulips, (), .7)], 5: [(.2, stand, (), 1.0), (-.44, flower, (1,), .6)],
         6: [(.38, palm, (), 1.0), (-.46, bucket, (), .6)], 7: [(-.46, palm, (), .7), (.45, bucket, (), .8)], 8: [(.42, tulips, (), .6), (-.45, pine, (False,), .75)],
         9: [(.26, autumn_tree, (), 1.05), (-.45, autumn_tree, (), .55)], 10: [(.2, soup, (), 1.05), (-.45, pine, (False,), .7)], 11: [(-.45, pine, (True,), .8)]}
MINI = {4: [(0, flower, (0,), .9), (-.2, flower, (2,), .7), (.2, flower, (3,), .7)], 7: [(.05, castle, (), .72)], 8: [(.0, school, (), .62)], 11: [(.05, pine, (True,), 1.1), (.33, gift, (0,), .7)], 3: [(0, umbrella, (), .7), (-.3, tulips, (), .7)], 2: [(-.1, bent_tree, (), .8), (.28, kite, (0,), .6)], 6: [(0, palm, (), .9), (.3, bucket, (), .7)]}
_msk = {}
@functools.lru_cache(maxsize=600)
def _prop(fn, args, k10, ang): sp = fn(*args); k = k10 / 100; sp = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS); return sp.rotate(ang, resample=Image.BICUBIC, expand=True) if ang else sp
def on_planet(img, cx, cy, R, deg, sp_fn, args, k, sink=8, grow=1.0):
    """sprite standing on the planet at `deg` clockwise from the top."""
    if grow <= .02: return
    k10 = max(2, int(round(k * grow * 100))); a = int(round(-deg)); sp = _prop(sp_fn, args, k10, a); h = sp_fn(*args).height * k10 / 100; rr = R + h / 2 - sink; r = math.radians(deg); comp(img, sp, cx + rr * math.sin(r) - sp.width / 2, cy - rr * math.cos(r) - sp.height / 2)
def pt(cx, cy, R, deg): r = math.radians(deg); return cx + R * math.sin(r), cy - R * math.cos(r)
def planet(img, rot, cx, cy, R, props=True, k=1.0, mini=False, skip=()):
    """rot = month (float) at the top; 30 degrees per month."""
    if props:
        for m in range(12):
            if m in skip: continue
            for off, fn, args, kk in (MINI.get(m, PROPS[m]) if mini else PROPS[m]):
                deg = ((m + off - rot + 6) % 12 - 6) * 30; x, y = pt(cx, cy, R, deg)
                if -260 < x < W + 260 and y < H and (mini or abs(deg) < 60): on_planet(img, cx, cy, R, deg, fn, args, kk * k)
    x0, y0, x1, y1 = max(0, int(cx - R)), max(0, int(cy - R)), min(W, int(cx + R) + 1), min(H, int(cy + R) + 1); key = (int(cx), int(cy), int(R))
    if key not in _msk:
        if len(_msk) > 40: _msk.clear()
        yy, xx = np.mgrid[y0:y1, x0:x1]; dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); _msk[key] = (Image.fromarray((np.clip(R - dd, 0, 1) * 255).astype(np.uint8)), Image.fromarray((np.clip((R - min(46, R * .12)) - dd, 0, 1) * 255).astype(np.uint8)), Image.fromarray((np.clip((R - min(400, R * .5) - dd) / (R * .3), 0, 1) * 70).astype(np.uint8)))
    m0, m1, m2 = _msk[key]; a = Image.new("RGB", (x1 - x0, y1 - y0)); b = a.copy(); da, db = ImageDraw.Draw(a), ImageDraw.Draw(b); n = 240
    for j in range(n):
        u = j / n * 12; deg = ((u - rot + 6) % 12 - 6) * 30
        if cy > 2150 and abs(deg) > 75: continue
        m = int(u + .5) % 12; fr = (u + .5) % 1; c = GRD[m]
        if fr > .9: c = blend(GRD[m], GRD[(m + 1) % 12], (fr - .9) / .2)
        elif fr < .1: c = blend(GRD[m], GRD[(m - 1) % 12], (.1 - fr) / .2)
        p = [(cx - x0, cy - y0)] + [(X - x0, Y - y0) for X, Y in (pt(cx, cy, R * 1.05, deg - .1), pt(cx, cy, R * 1.05, deg + 30 * 12 / n + .1))]; da.polygon(p, fill=c); db.polygon(p, fill=blend(c, (60, 60, 120), .22))
    for k_ in range(96):                                  # pebbles make the turning easy to see
        u = k_ / 8; deg = ((u - rot + 6) % 12 - 6) * 30
        if cy > 2150 and abs(deg) > 50: continue
        X, Y = pt(cx, cy, R * (.93 - .11 * (k_ * 7 % 5) / 1.3), deg); r = R * (.008 + .005 * (k_ % 3)); r = min(r, 15); db.ellipse([X - x0 - r * 1.5, Y - y0 - r, X - x0 + r * 1.5, Y - y0 + r], fill=blend(GRD[int(u + .5) % 12], (60, 60, 120), .08))
    img.paste(a, (x0, y0), m0); img.paste(b, (x0, y0), m1)
R0, CY0 = 1000, 2196          # standard close view: the top of the planet is at y=1196
def gy(x, R=R0, cy=CY0, cx=540): return cy - math.sqrt(max(0, R * R - (x - cx) ** 2)) + 8
def rot_at(t):
    v = 0.0
    for m in range(1, 12): v += _sm((t - month_t(m) + .08) / .55)
    return v
def view(t, drift=.0):
    """close view: sky cross-fade + turning planet, returns canvas and rotation."""
    r = rot_at(t); a = int(r); f = r - a; img = sky(a).copy() if f < .01 else Image.blend(sky(a), sky(min(11, a + 1)), f); planet(img, r + drift, 540, CY0, R0); return img, r

# ---------------------------------------------------------------- CALENDAR strip: 12 month pages
PCOL = [(90, 165, 240), (255, 110, 160), (60, 190, 170), (110, 130, 220), (90, 190, 80), (255, 180, 30), (30, 170, 220), (250, 120, 90), (230, 70, 80), (240, 130, 30), (150, 100, 180), (60, 70, 170)]
@functools.lru_cache(None)
def page_img(m, on):
    def f(d, s): c = PCOL[m] if on else (176, 186, 206); RR(d, s, 6, 18, 134, 178, 22, c); RR(d, s, 14, 58, 126, 170, 14, WHITE if on else (236, 240, 248)); [RR(d, s, x, 4, x + 12, 40, 6, (90, 96, 130) if on else (150, 160, 180)) for x in (36, 92)]; d.text((70 * s, 114 * s), MONTHS[m][0], font=font(int(86 * s), True), fill=c, anchor="mm")
    return aa_layer((140, 184), f)
def draw_strip(img, t, mode=None):
    lay = Image.new("RGBA", (1000, 134), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([0, 0, 999, 133], 44, fill=(255, 255, 255, 190)); comp(img, lay, 40, 262); now = max([m for m in range(12) if t >= month_t(m) + .05] or [-1]); order = sorted(range(12), key=lambda m: m == now)
    for m in order:
        x = 540 + (m - 5.5) * 79; on = m <= now or mode == "all"; z = .5
        if mode == "all": z += .16 * max(0, math.sin(t * 5 - m * .55)) ** 3
        elif mode is not None and m in mode: z += .1 + .06 * math.sin(t * 9 + m)
        elif m == now and mode is None: z += .17 + .2 * pulse(t, [month_t(m) + .05], .45)
        sp = cached_scaled("pg", page_img, (m, on), round(z, 2)); comp(img, sp, x - sp.width / 2, 329 - sp.height / 2)
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(140 * (.6 + .4 * max(0, q))), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 62, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
LAB = {("win", 0): (0, "Catch a snowflake!"), ("win", 1): (1, "Give a big hug!"), ("win", 2): (2, "Whoosh goes the wind!"), ("win", 3): ("DANCE!", "January, February, March", PINK),
       ("spr", 0): (3, "Splash in the puddle!"), ("spr", 1): (4, "Pop! Pop! Flowers grow"), ("spr", 2): (5, "Hot sun, cold drink"), ("spr", 3): ("AHHH... SHADE!", "April, May, June", LEAF),
       ("sum", 0): (6, "Dig in the sand!"), ("sum", 1): (7, "What a tall castle!"), ("sum", 2): (8, "March, march, march!"), ("sum", 3): ("HELLO, FRIENDS!", "July, August, September", YEL),
       ("aut", 0): (9, "Leaves float down"), ("aut", 1): ("LEAF COLOURS!", "Can you name them?", ORANGE), ("aut", 2): (10, "Blow first... then sip!"), ("aut", 3): (11, "Twinkle, twinkle, glow!")}
HCOL = [(150, 215, 255), PINK, AQUA, (170, 190, 255), LEAF, YEL, (120, 230, 255), (255, 170, 120), (255, 130, 120), ORANGE, (205, 165, 255), YEL]
def label(img, t, th, r):
    L = LAB[(th, r)]; q = ease_back(min(1, (t - lt(th, r)) / .35 + .15)); g = {"win": (0, 1, 2), "spr": (3, 4, 5), "sum": (6, 7, 8), "aut": None}[th]
    if isinstance(L[0], int): headline(img, MONTHS[L[0]], L[1], HCOL[L[0]], q); draw_strip(img, t)
    else: headline(img, L[0], L[1], L[2], q); draw_strip(img, t, g)

# ---------------------------------------------------------------- lyrics
COLW = {"january": (150, 215, 255), "february": PINK, "march": AQUA, "april": (170, 190, 255), "may": LEAF, "june": YEL, "july": (120, 230, 255), "august": (255, 170, 120), "september": (255, 130, 120), "october": ORANGE, "november": (205, 165, 255), "december": YEL,
        "snowflakes": AQUA, "hugs": RED, "all": YEL, "windy": AQUA, "kites": YEL, "high": YEL, "three": YEL, "dancing": PINK, "months": YEL, "months!": YEL, "splash": AQUA, "showers": PIPC, "flowers": PINK, "flash": YEL, "sunny": YEL, "lemonade": (255, 236, 90), "sip": PINK, "slowly": LAV, "shade": LEAF, "beach": YEL, "dig": ORANGE, "castles": YEL, "big": PINK, "off": YEL, "go": LEAF, "school": RED, "friends": PINK,
        "leaves": ORANGE, "red": (255, 90, 90), "orange": (255, 150, 40), "gold": (255, 210, 50), "brown": (196, 128, 76), "soup": ORANGE, "hot": (255, 110, 90), "lights": YEL, "lot": PINK, "twelve": YEL, "round": AQUA, "happy": YEL, "new": PINK, "year": AQUA, "hello": LEAF, "pip": PIPC, "sing": PINK}
def current_line(t): return next((L for L in LINES if L["t"] - .15 <= t < L["end"] - .05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)
def role_at(t, th): return max([r for r in range(4) if t >= lt(th, r)] or [0])
def wave_flip(t): return 120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60
def big_word(d, xy, s, size, col): f = fit_font(d, s, size, 1000); outlined(d, xy, s, f, col, stroke=WHITE, sw=19, anchor="mm"); outlined(d, xy, s, f, col, stroke=DEEP, sw=11, anchor="mm")

# ---------------------------------------------------------------- scenes
def sprite_at(img, sp, x, y, k=1.0, ang=0, mirror=False):
    if mirror: sp = ImageOps.mirror(sp)
    if k != 1.0: sp = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.LANCZOS)
    put(img, sp, x, y, ang)
def flip_tip(flip, side=1):
    a = math.radians(20 + flip) * side; x, y = side * 40, 132; return 190 + side * 105 + x * math.cos(a) + y * math.sin(a), 210 - x * math.sin(a) + y * math.cos(a)
def pip_tip(img, t, x, g, scale, flip, side=1, **kw): ret, tilt = draw_pip(img, t, x, g, scale, flip_override=flip, **kw); return pip_pt(x, g, scale, ret, tilt, *flip_tip(flip, side))
def snow(img, t, n=46, seed=2, y1=1230):
    d = ImageDraw.Draw(img); rg = random.Random(seed)
    for k in range(n): x = rg.uniform(0, W); v = rg.uniform(.16, .34); q = (t * v + rg.random()) % 1; y = 420 + q * (y1 - 420); r = rg.uniform(5, 12); d.ellipse([x + 30 * math.sin(t * 1.5 + k) - r, y - r, x + 30 * math.sin(t * 1.5 + k) + r, y + r], fill=WHITE)
@functools.lru_cache(None)
def flake_img(r=70):
    def f(d, s):
        for j in range(6):
            a = j * math.pi / 3; P = lambda q, w: (80 + r * q * math.cos(a) - w * math.sin(a), 80 + r * q * math.sin(a) + w * math.cos(a)); line(d, s, [(80, 80), P(1, 0)], WHITE, 11)
            for q in (.45, .75):
                for w in (-20, 20): line(d, s, [P(q, 0), P(q + .22, w)], WHITE, 8)
    return aa_layer((160, 160), f)
def drop(d, x, y, r, col=(90, 180, 255)): d.polygon([(x - r * .9, y), (x + r * .9, y), (x, y - r * 2)], fill=col); d.ellipse([x - r, y - r, x + r, y + r], fill=col)
def splash_up(img, t, t0, x, y, n=18, seed=1, col=(120, 200, 255), dur=.7, big=1.0):
    if not t0 <= t < t0 + dur: return
    d = ImageDraw.Draw(img); rg = random.Random(seed); q = (t - t0) / dur
    for k in range(n): vx = rg.uniform(-300, 300) * big; vy = rg.uniform(260, 620) * big; drop(d, x + vx * q, y - vy * q + 640 * big * q * q, rg.uniform(9, 20) * (1 - .4 * q), col)
def falling_leaves(img, t, n=18, seed=5, y0=430, y1=1230, k=.42):
    rg = random.Random(seed)
    for j in range(n): x = rg.uniform(20, 1060); v = rg.uniform(.17, .3); q = (t * v + rg.random()) % 1; put(img, cached_scaled("lf", leaf, (j % 4, False), k * (.7 + .1 * (j % 4))), x + 60 * math.sin(t * 2 + j), y0 + (y1 - y0) * q, int(40 * math.sin(t * 2.4 + j)) // 4 * 4)
def scene_intro(t):
    done = TITLE_T[-1]
    if t < .95:
        img = sky(11).copy(); rot = t * 9; cy, R = 1010, 330; glows(img, [(540, cy, 620, (255, 240, 190), 120)]); planet(img, rot, 540, cy, R, k=.42, mini=True); draw_pip(img, t, 540, cy - R + 10, .62, flip_override=60 + 60 * (int(t * 9) % 2), lean=8 * math.sin(t * 28), lift=26 * abs(math.sin(t * 14)), mouth=True, no_shadow=True)
        d = ImageDraw.Draw(img); big_word(d, (540, 120), "12 MONTHS!", 170, YEL); outlined(d, (540, 275), "Can you say them all?", fit_font(d, "Can you say them all?", 84, 980), WHITE, stroke=DEEP, sw=11, anchor="mm"); return img
    img = Image.blend(sky(4), sky(1), .25); q = _sm((t - .95) / .5); planet(img, 4 + .6 * (1 - q) + .05 * math.sin(t * 2), 540, CY0 + 30, R0); G = 1236; up = t > done
    glows(img, [(540, 850, 560, (255, 255, 230), 130)]); draw_pip(img, t, 540, G, 1.45, flip_override=wave_flip(t) if up else None, joy=up, lift=hop_arc(t, [done + .1, done + .6], .4, 70)); draw_bunny(img, t, 165, 1290, .95, arms="up" if up else "down", hop=hop_arc(t, [done, done + .5], .4, 60)); draw_chick(img, t, 915, 1290, 1.15, wing=up, hop=hop_arc(t, [done + .1, done + .6], .4, 60))
    z = .5 + .5 * ease_back(min(1, (t - .95) / .4)); d = ImageDraw.Draw(img); big_word(d, (540, 130), "TWELVE MONTHS!", int(170 * z), YEL); big_word(d, (540, 300), "Sing with Pip!", int(120 * z), PIPC)
    for m in range(12):                                   # month pages circle over Pip like a carousel
        a = m * math.pi / 6 + t * .9; dep = math.sin(a); x, y = 540 + 400 * math.cos(a), 480 + 50 * dep; sp = cached_scaled("pg", page_img, (m, True), round(.62 + .16 * dep, 2)); comp(img, sp, x - sp.width / 2, y - sp.height / 2)
    if current_line(t) is None: draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    confetti(img, t, done, 1.6, 26, 4, 480); return img
def scene_win(t):
    th = "win"; r = role_at(t, th)
    if r == 0:
        img, _ = view(t); g = gy(300); s1, s2 = wi(th, 0, 1), wi(th, 0, 2); snow(img, t); q = min(1, max(0, (t - s1 + .1) / (s2 - s1 + .1))); ct = t > s2
        x, y = pip_tip(img, t, 300, g, 1.05, 120 if t > s1 - .2 else 50, 1, joy=ct, lean=-6, lift=hop_arc(t, [s2 + .25], .4, 60)); draw_chick(img, t, 905, gy(905), .85, wing=ct, hop=hop_arc(t, [s2, s2 + .5], .4, 60))
        fx, fy = lerp((470, 430), (x, y - 50), _sm(q)); sprite_at(img, flake_img(), fx + 60 * math.sin(q * 7) * (1 - q), fy, 1.1 + .15 * pulse(t, [s2], .4), 40 * t % 360); burst2(img, t, s2, "GOT ONE!", 640, 600, AQUA, .9, 120, DEEP); twinkles(img, t, s2, (330, 520, 640, 900), 9, 1.2, 4)
    elif r == 1:
        img, _ = view(t); h = wi(th, 1, 1); a = wi(th, 1, 3); q = _sm((t - lt(th, 1)) / max(.2, h - lt(th, 1))); sq = pulse(t, [h, a], .45)
        draw_bunny(img, t, 60 + 145 * q, gy(205) + 6, 1.12, arms="hold" if q > .9 else "up", eyes_closed=t > h); draw_chick(img, t, 760 - 200 * q, gy(560) + 8, 1.15, wing=True, eyes_closed=t > h); draw_pip(img, t, 380, gy(380) + 4, 1.12, pose="hug" if t > h - .1 else None, expr="calm" if t > h else None, flip_override=100, sway=3, sx=1 - .06 * sq); hearts_up(img, t, h, 380, 800, 1.5, 9, 3, RED); hearts_up(img, t, a, 380, 760, 1.6, 9, 5); burst2(img, t, h, "HUG!", 330, 560, RED, .8, 150, DEEP)
    elif r == 2:
        img, _ = view(t); w = wi(th, 2, 2); kt = [wi(th, 2, k) for k in (3, 4, 5)]; d = ImageDraw.Draw(img)
        for k in range(6):                                # wind swirls
            o = (t * .8 + k / 6) % 1; y = 500 + 110 * k; pts = [(1180 - 1500 * (o * .8 + j * .012), y + 24 * math.sin(j * .5 + k + t * 3)) for j in range(18)]; d.line(pts, fill=WHITE, width=9, joint="curve")
        base = pt(540, CY0, R0, -6); hold = pip_tip(img, t, 330, gy(330), 1.05, 110, 1, lean=8, joy=t > kt[2])
        for k in (1, 2, 0):
            q = ease_back(min(1, max(0, (t - (kt[k] if k else w)) / .6))); tx, ty = ((640, 620), (230, 610), (900, 780))[k]; tx += 34 * math.sin(t * 2.3 + k); ty += 24 * math.sin(t * 3 + k * 2) - 50 * _sm((t - kt[2]) / .5); src = (hold, (165, gy(165) - 60), (850, gy(850) - 60))[k]; x, y = lerp(src, (tx, ty), q); d = ImageDraw.Draw(img)
            if q <= 0: continue
            d.line(bez(src, (src[0], src[1] - 140), (x + 40, y + 160), (x, y + 30)), fill=WHITE, width=5); d.line(bez((x, y + 70), (x - 40, y + 130), (x - 100, y + 120), (x - 130 + 20 * math.sin(t * 8), y + 190)), fill=(255, 110, 150), width=9); sprite_at(img, kite(k), x, y, (.8, .62, .55)[k], 14 * math.sin(t * 2.6 + k) + 8)
        draw_bunny(img, t, 150, gy(150) + 6, .72, arms="up"); draw_chick(img, t, 860, gy(860), .8, wing=True)
        burst2(img, t, w, "WHOOSH!", 330, 560, AQUA, .8, 140, DEEP)
    else:
        a = lt(th, 3); q = _sm((t - a) / .5); R = 1000 - 440 * q; top = 1196 - 130 * q; cy = top + R; img = Image.blend(sky(2), sky(1), .55 * q); sw = .16 * math.sin(math.pi * beat_info(t)[0]); rot = 2 - q + sw; planet(img, rot, 540, cy, R, k=1 - .38 * q, mini=q > .3); b = [wi(th, 3, k) for k in (0, 1, 2)]; hp = hop_arc(t, [wi(th, 3, k) for k in range(6)], .3, 60); wv = math.sin(math.pi * beat_info(t)[0])
        for deg, who in ((-20, "b"), (20, "c"), (0, "p")):
            x, y = pt(540, cy, R, deg * q); y += 8
            if who == "p": draw_pip(img, t, x, y, 1.0, flip_override=wave_flip(t), joy=True, lift=hp, lean=10 * wv)
            elif who == "b": draw_bunny(img, t, x - 60 * q, y + 20, 1.0, arms="up" if wv > 0 else "down", hop=hp)
            else: draw_chick(img, t, x + 60 * q, y + 20, 1.2, wing=wv < 0, hop=hp)
        for k in range(3):
            z = pop_in(t, b[k], .35)
            if z > .05: sprite_at(img, page_img(k, True), (240, 540, 840)[k], 530 + 14 * math.sin(t * 6 + k), .95 * z, 6 * math.sin(t * 5 + k))
        notes_up(img, t, wi(th, 3, 4), 200, 800, 1.2, 4, 2); notes_up(img, t, wi(th, 3, 4), 880, 800, 1.2, 4, 5)
    label(img, t, th, r); return img
def scene_spr(t):
    th = "spr"; r = role_at(t, th)
    if r == 0:
        img, _ = view(t); sp = splashes(); d = ImageDraw.Draw(img); rg = random.Random(3)
        for k in range(44): x = rg.uniform(0, 1100); q = (t * 1.5 * rg.uniform(.7, 1) + rg.random()) % 1; y = 540 + 690 * q; d.line([(x, y), (x - 8, y + 34)], fill=(214, 236, 255), width=6)
        g = gy(500); w = 1 + .12 * pulse(t, sp, .3); d.ellipse([500 - 330 * w, g - 14, 500 + 330 * w, g + 66], fill=(110, 180, 240)); d.ellipse([500 - 290 * w, g - 4, 500 + 250 * w, g + 44], fill=(150, 208, 250)); lf = 0
        for s0 in sp:
            if s0 - .3 <= t < s0: lf = 170 * math.sin(math.pi * min(1, (t - s0 + .3) / .3))
        x, y = pip_tip(img, t, 500, g + 26, 1.05, 105, 1, lift=lf, joy=t > sp[0], bob_amp=6, sway=2, no_shadow=True); sprite_at(img, umbrella(), x - 100, y - 210, 1.15, 0); draw_chick(img, t, 200, gy(200) + 6, .95, wing=t > sp[0], hop=hop_arc(t, sp, .3, 50)); draw_bunny(img, t, 905, gy(905) + 4, .85, arms="up" if t > sp[0] else "down", hop=hop_arc(t, sp, .3, 40))
        for k, s0 in enumerate(sp): splash_up(img, t, s0, 500, g + 20, 26, k, big=1 + .2 * k); burst2(img, t, s0, "SPLASH!", (250, 800, 300)[k], (700, 620, 560)[k], (AQUA, PIPC, YEL)[k], .6, 110, DEEP)
    elif r == 1:
        img, rot = view(t); f0 = wi(th, 1, 2); fl = wi(th, 1, 5); d0 = [(-.38, 0, 1.0), (.42, 2, 1.0), (-.2, 3, 1.35), (.22, 1, 1.45), (.02, 4, .9)]
        for k, (off, c, kk) in enumerate(d0):
            s0 = f0 + .17 * k; gq = 0 if t < s0 else 1 + .25 * math.exp(-(t - s0) * 5) * math.sin((t - s0) * 16 + 1.2) - .9 * math.exp(-(t - s0) * 14)
            on_planet(img, 540, CY0, R0, (4 + off - rot) * 34, flower, (c,), kk * 1.25, 10, max(0, gq))
        big = t > fl; draw_pip(img, t, 560, gy(560) + 34, .88, flip_override=wave_flip(t) if big else 60, joy=big, lift=hop_arc(t, [fl, fl + .5], .4, 70)); d = ImageDraw.Draw(img)
        for k in range(4):                                # butterflies
            q = _sm((t - fl + .1) / .5); x = 140 + 265 * k + 40 * math.sin(t * 2 + k); y = 560 + 60 * (k % 2) + 40 * math.sin(t * 3 + k); w = 34 * abs(math.sin(t * 13 + k)) * q + 4 * q; c = (PINK, YEL, BUNC, ORANGE)[k]
            if q > .1: [d.ellipse([x + sg * w - w, y - 34 + j * 28, x + sg * w + w, y + j * 28 + 6], fill=c) for sg in (-1, 1) for j in (0, 1)]; d.rounded_rectangle([x - 5, y - 30, x + 5, y + 34], 5, fill=INK)
        burst2(img, t, fl, "TA-DA!", 540, 700, YEL, .8, 140, DEEP); twinkles(img, t, fl, (80, 520, 1000, 1150), 16, 1.5, 6)
    elif r == 2:
        img, _ = view(t); s0, l0 = wi(th, 2, 2), wi(th, 2, 3); d = ImageDraw.Draw(img); z = 1 + .12 * pulse(t, [s0], .5); sun(d, 780, 620, 120 * z, (255, 210, 60)); d.ellipse([675, 515, 885, 725], fill=(255, 226, 100)); [d.ellipse([780 + sg * 40 - 11, 594, 780 + sg * 40 + 11, 622], fill=INK) for sg in (-1, 1)]; d.arc([745, 610, 815, 670], 15, 165, fill=INK, width=8)
        on = t > l0 - .1; x, y = pip_tip(img, t, 300, gy(300), 1.08, 95, 1, joy=t > l0 + .4, lift=hop_arc(t, [l0], .35, 50)); 
        if on: sprite_at(img, glass(10), x + 4, y - 80, .82 * ease_back(min(1, (t - l0 + .1) / .3))); burst2(img, t, l0, "YUM!", 330, 560, YEL, .9, 140, DEEP)
        draw_chick(img, t, 930, gy(930), .85, wing=on)
    else:
        img = sky(4).copy(); d = ImageDraw.Draw(img); d.ellipse([-500, 1130, 1580, 2900], fill=GRD[5]); d.ellipse([60, 1190, 1020, 1330], fill=blend(GRD[5], (40, 90, 80), .3)); d.rounded_rectangle([140, 520, 162, 1270], 8, fill=(240, 240, 250)); s0, s2, s5 = wi(th, 3, 0), wi(th, 3, 2), wi(th, 3, 5); sip = s0 - .05 < t < s5 - .15; q = max(0, min(1, (t - s0) / (s5 - s0))); lv = int(round(10 - 8 * q))
        draw_pip(img, t, 470, 1262, 1.62, flip_override=20, joy=t > s5, expr="calm" if sip else None, mouth=False if sip else None, bob_amp=5, sway=1.5); d = ImageDraw.Draw(img); gx, gy_ = (606, 1062) if sip else (640, 1080); sprite_at(img, glass(lv), gx, gy_, 1.35, 0, True); d = ImageDraw.Draw(img); [d.line([(650, 960), (736, 1030), (gx + 84, gy_ + 40)], fill=NAVY, width=66, joint="curve"), d.ellipse([gx + 50, gy_ + 6, gx + 118, gy_ + 74], fill=NAVY), d.ellipse([617, 927, 683, 993], fill=NAVY)]
        c1, c2 = (70, 190, 120), (255, 250, 220); d = ImageDraw.Draw(img); cx, top, bw = 470, 430 + 4 * math.sin(t * 2), 460
        for j in range(7):                                # parasol: 7 stripes from the tip to a scalloped hem
            x0, x1 = cx - bw + 2 * bw * j / 7, cx - bw + 2 * bw * (j + 1) / 7; dome = lambda x: top + 170 * abs((x - cx) / bw) ** 2.2
            d.polygon([(x0 + (x1 - x0) * u / 8, dome(x0 + (x1 - x0) * u / 8)) for u in range(9)] + [(x1 - (x1 - x0) * u / 8, top + 175 + 26 * math.sin(math.pi * u / 8)) for u in range(9)], fill=(c1, c2)[j % 2])
        d.ellipse([cx - 16, top - 16, cx + 16, top + 16], fill=YEL); draw_chick(img, t, 905, 1262, 1.2, eyes_closed=True); draw_bunny(img, t, 130, 1270, .8, eyes_closed=t > s5)
        [note_glyph(ImageDraw.Draw(img), 840 + 60 * k, 760 - ((t * 60 + 90 * k) % 200), .9, CONF_COLS[k]) for k in range(3)]; burst2(img, t, s5, "AHHH!", 800, 720, LEAF, 1.0, 130, DEEP)
    label(img, t, th, r); return img
def scene_sum(t):
    th = "sum"; r = role_at(t, th)
    if r == 0:
        img, _ = view(t); dg = digs(); n = sum(t >= x for x in dg); on = pulse(t, dg, .3); g = gy(330); d = ImageDraw.Draw(img); mh = 40 + 62 * sum(_sm((t - x - .25) / .2) for x in dg); mx = 640; my = gy(mx); d.polygon([(mx - mh * 1.5 - 20 + (mh * 3 + 40) * j / 24, my + 10 - mh * math.sin(math.pi * j / 24) ** .8) for j in range(25)], fill=SAND_D); d.polygon([(mx - mh * 1.4 - 16 + (mh * 2.6 + 40) * j / 24, my + 10 - mh * .93 * math.sin(math.pi * j / 24) ** .8) for j in range(25)], fill=SAND)
        x, y = pip_tip(img, t, 310, g, 1.05, 70 - 50 * on, 1, lean=-10 * on, joy=n == 3, bob_amp=5, sway=1); sprite_at(img, spade(), x + 16, y + 66 - 30 * (1 - on), .85, 18 + 34 * on)
        for k, x0 in enumerate(dg):
            if x0 <= t < x0 + .6:
                q = (t - x0) / .6; rg = random.Random(k); d = ImageDraw.Draw(img)
                for j in range(20): a, b = rg.uniform(-50, 50), rg.uniform(0, 80); X = 460 + (mx - 460) * q + a; Y = g - 60 + (my - mh - g + 60) * q - 330 * math.sin(math.pi * q) + b; rr = rg.uniform(7, 15); d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=SAND if j % 2 else SAND_D)
            burst2(img, t, x0, "DIG!", (300, 700, 480)[k], (690, 640, 530)[k], (ORANGE, YEL, PINK)[k], .55, 135, DEEP)
        draw_chick(img, t, 130, gy(130) + 6, .85, wing=n > 0, hop=hop_arc(t, dg, .3, 50))
    elif r == 1:
        img, _ = view(t); c0, bg_ = wi(th, 1, 1), wi(th, 1, 4); q = 0 if t < c0 else min(1, (t - c0) / (bg_ - c0)); z = .35 + .5 * _sm(q) + (.42 * ease_back((t - bg_) / .35) if t > bg_ else 0); g = gy(620) + 14; wob = 1 + .03 * math.sin(t * 20) if 0 < q < 1 else 1
        if t > lt(th, 1) + .2: sp = castle(); w_, h_ = int(sp.width * z * wob), int(sp.height * z); w_ = max(2, w_); s2 = sp.resize((w_, h_), Image.BILINEAR); comp(img, s2, 620 - w_ / 2, g - h_)
        d = ImageDraw.Draw(img); planet_front = None; big = t > bg_; draw_pip(img, t, 200, gy(200) + 6, .98, flip_override=wave_flip(t) if big else 110, joy=big, lift=hop_arc(t, [bg_, bg_ + .5], .4, 80)); draw_chick(img, t, 960, gy(960) + 2, .85, wing=big, hop=hop_arc(t, [bg_, bg_ + .5], .4, 60)); burst2(img, t, bg_, "SO BIG!", 260, 640, PINK, 1.0, 130, DEEP); twinkles(img, t, bg_, (300, 480, 1000, 1100), 12, 1.4, 5)
    elif r == 2:
        off = wi(th, 2, 2); img, _ = view(t, .28 * _sm((t - off) / 1.8)); st = int((t - lt(th, 2)) / (E / 1)); g = gy(420); lf = 34 * abs(math.sin(math.pi * (t - lt(th, 2)) / E)); ld = 7 * (1 if st % 2 else -1)
        for x, who, dl in ((820, "c", .3), (170, "b", .6)):
            hp = 30 * abs(math.sin(math.pi * (t + dl) / E)); draw_chick(img, t, x, gy(x) + 4, 1.0, hop=hp) if who == "c" else draw_bunny(img, t, x, gy(x) + 6, 1.0, hop=hp)
        # backpack peeks out behind Pip, straps in front
        d = ImageDraw.Draw(img); x, y = 500, g - lf; d.rounded_rectangle([x - 175, y - 330, x + 175, y - 90], 60, fill=(255, 110, 90)); ret, tl = draw_pip(img, t, x, g, 1.1, flip_override=70 if st % 2 else 30, lift=lf, lean=ld * .5, bob_amp=0, sway=0, joy=t > off); d = ImageDraw.Draw(img); [d.line([pip_pt(x, g, 1.1, ret, tl, 190 + sg * a, b) for a, b in ((84, 196), (88, 250), (108, 320))], fill=(255, 110, 90), width=26, joint="curve") for sg in (-1, 1)]
        burst2(img, t, off, "OFF WE GO!", 540, 560, YEL, 1.1, 125, DEEP)
    else:
        s0, f0 = wi(th, 3, 2), wi(th, 3, 4); img = sky(8).copy(); q = ease_back(min(1, (t - lt(th, 3)) / .45)); planet(img, 8 + .28, 540, 1180 + 1300, 1300, False); sp = school(); z = 1.32 * (.7 + .3 * q); w_, h_ = int(sp.width * z), int(sp.height * z); comp(img, cached_scaled("sch", school, (), round(z, 2)), 540 - w_ / 2, 1196 - h_); up = t > f0; hp = hop_arc(t, [f0, f0 + .45, f0 + .9], .4, 70); d = ImageDraw.Draw(img)
        sw = 24 * math.sin((t - s0) * 14) * math.exp(-max(0, t - s0) * .9) if t > s0 else 0; X, Y = 540 + sw, 560; d.polygon([(X - 26, Y - 30), (X + 26, Y - 30), (X + 44, Y + 24), (X - 44, Y + 24)], fill=GOLD, outline=(200, 130, 20)); d.ellipse([X - 12 - sw * .4, Y + 18, X + 12 - sw * .4, Y + 42], fill=(200, 130, 20)); burst2(img, t, s0, "DING DING!", 540, 700, YEL, .9, 120, DEEP)
        draw_grandpa(img, t, 925, 1236, .74, joy=up, smile=True, arms=70 if up else 0) ; draw_bunny(img, t, 105, 1240, .95, arms="up" if up else "down", hop=hp); draw_chick(img, t, 735, 1262, 1.05, wing=up, hop=hp); draw_pip(img, t, 305, 1256, 1.08, flip_override=wave_flip(t) if up else 70, joy=up, lift=hp); hearts_up(img, t, f0, 305, 780, 1.4, 8, 6)
    label(img, t, th, r); return img
def scene_aut(t):
    th = "aut"; r = role_at(t, th)
    if r == 0:
        img, _ = view(t); falling_leaves(img, t, 18); f0 = wi(th, 0, 4); draw_bunny(img, t, 905, gy(905) + 4, .85, arms="up"); draw_pip(img, t, 310, gy(310), 1.08, flip_override=105 + 15 * math.sin(t * 5), joy=t > f0, lean=6 * math.sin(t * 3)); q = _sm((t - wi(th, 0, 2)) / (f0 - wi(th, 0, 2) + .2)); sprite_at(img, leaf(1), 310 + 90 * math.sin(q * 9) * (1 - q), 470 + 250 * q - 20, .85, 40 * math.sin(q * 9) * (1 - q) + 4); burst2(img, t, f0 + .2, "PLOP!", 600, 620, YEL, .8, 130, DEEP)
    elif r == 1:
        ts = leaf_ts(); img = sky(9).copy(); planet(img, 9, 540, 1180 + 1300, 1300, False); falling_leaves(img, t, 10, 8, 430, 1100, .34); jp = ts[-1] + .02; up = t > jp; g = 1262; pq = ease_back(min(1, (t - jp) / .35)) if up else 0
        low = img.crop((0, 1262, W, H)); draw_pip(img, t, 540, g + 250 - 250 * pq if up else g + 250, .95, flip_override=wave_flip(t) if up else 100, joy=up, lift=28 * math.sin(math.pi * min(1, (t - jp) / .5)) if up else 0, no_shadow=True, bob_amp=5); img.paste(low, (0, 1262))
        rg = random.Random(6)
        for j in range(74): x = rg.uniform(120, 960); y = 1262 - (1 - ((x - 540) / 430) ** 2) * 190 * rg.random() + rg.uniform(0, 40); put(img, cached_scaled("lf", leaf, (j % 4, False), .5), x + (3 * math.sin(t * 9 + j) if t > ts[0] else 0), y, (j * 47 % 360) // 30 * 30)
        if up and t < jp + .9:
            q = (t - jp) / .9
            for j in range(16): a = math.pi + math.pi * (j + .5) / 16; put(img, cached_scaled("lf", leaf, (j % 4, False), .42), 540 + 560 * q * math.cos(a), 1080 + 560 * q * math.sin(a) + 520 * q * q, int(200 * q + j * 30) // 15 * 15)
        d = ImageDraw.Draw(img)
        for k, s0 in enumerate(ts):
            if t < s0: continue
            z = ease_back(min(1, (t - s0) / .3)); x = (150, 410, 670, 930)[k]; y = 590 + 46 * (k % 2) + 10 * math.sin(t * 4 + k); sprite_at(img, leaf(k), x, y, 1.18 * z, 6 * math.sin(t * 4 + k)); d = ImageDraw.Draw(img); outlined(d, (x, y + 176), ("RED", "ORANGE", "GOLD", "BROWN")[k], font(int(60 * min(1, z)) or 1, True), lighter(AUTC[k], 40), stroke=DEEP, sw=8, anchor="mm") if z > .5 else None
    elif r == 2:
        img, _ = view(t)
        for k in range(12): rg = random.Random(k); x = (rg.uniform(0, W) - t * 40) % W; q = (t * .22 + rg.random()) % 1; put(img, cached_scaled("lf", leaf, (3, False), .26), x, 430 + 760 * q, (k * 40) // 20 * 20)
        s0, h0 = wi(th, 2, 2), wi(th, 2, 4); X, Y = 720, gy(720); puffs(img, t, [(lt(th, 2) + .22 * k, X - 90 + 60 * (k % 4), Y - 320) for k in range(16)], .8, 1.3, (20 if t < h0 + .1 else 160, -200)); bl = h0 + .1 < t < h0 + .8; draw_chick(img, t, 130, gy(130) + 6, .9, wing=t > h0); draw_pip(img, t, 330, gy(330), 1.1, flip_override=70, mouth=True if bl else None, lean=-6 if bl else 0); d = ImageDraw.Draw(img)
        if bl: q = (t - h0 - .1) / .7; [d.line([(410 + 200 * q + 30 * j, 880 + 30 * j - 30), (500 + 240 * q + 30 * j, 850 + 26 * j - 30)], fill=WHITE, width=9) for j in range(3)]
        burst2(img, t, h0, "HOT!", 760, 600, (255, 110, 90), .9, 150, DEEP); burst2(img, t, s0, "MMM!", 330, 620, ORANGE, .8, 120, DEEP)
    else:
        img, _ = view(t); bt = bulb_ts(); snow(img, t, 30, 6); X, Y = 620, gy(620) + 14; sp = cached_scaled("bigpine", pine, (True,), 1.72); comp(img, sp, X - sp.width / 2, Y - sp.height); lot = wi(th, 3, 4); d = ImageDraw.Draw(img); pos = [(620, 640), (570, 730), (680, 760), (540, 830), (630, 850), (710, 880), (500, 960), (590, 985), (690, 975), (770, 985), (460, 1080), (560, 1110), (680, 1110), (790, 1085)]
        gl = [(x, y, 74, CONF_COLS[k % 6], 170) for k, (x, y) in enumerate(pos) if t >= bt[k]]; glows(img, gl); d = ImageDraw.Draw(img)
        for k, (x, y) in enumerate(pos): on = t >= bt[k]; rr = 19 * (1 + .5 * pulse(t, [bt[k]], .3) + .12 * math.sin(t * 7 + k)); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=lighter(CONF_COLS[k % 6], 40) if on else (110, 130, 130), outline=WHITE if on else None, width=3)
        st = 58 * ease_back(min(1, max(.01, (t - bt[0]) / .4))); glows(img, [(620, 510, 170, (255, 240, 150), 160)]) if t > bt[0] else None; d = ImageDraw.Draw(img); d.polygon(star_pts(620, 510, max(30, st), .48), fill=YEL if t > bt[0] else (150, 150, 130), outline=WHITE)
        # garland of lamps across the sky
        for k in range(9): x = 60 + 120 * k; y = 446 + 34 * math.sin(math.pi * ((k * 120 + 60) % 540) / 540); on = t > bt[0] + .1 * k; c = CONF_COLS[k % 6]; d.ellipse([x - 15, y - 15, x + 15, y + 22], fill=lighter(c, 30) if on else (90, 96, 130))
        up = t > lot; sprite_at(img, gift(0), 880, gy(880) - 70, .72 + .06 * pulse(t, [lot], .4)); sprite_at(img, gift(2), 1000, gy(1000) - 40, .5); draw_pip(img, t, 250, gy(250) + 4, 1.05, flip_override=wave_flip(t) if t > bt[0] else 60, joy=t > bt[4], lift=hop_arc(t, [lot, lot + .5], .4, 70)); draw_chick(img, t, 95, gy(95) + 6, .75, wing=up, hop=hop_arc(t, [lot], .4, 50)); burst2(img, t, lot, "WOW!", 300, 590, YEL, .9, 150, DEEP)
    label(img, t, th, r); return img
def fireworks(img, t):
    d = ImageDraw.Draw(img)
    for k, s0 in enumerate(firework_ts()):
        x, y = ((250, 600), (830, 560), (540, 520), (160, 760), (900, 760), (360, 540), (760, 600), (540, 640))[k % 8]; c = CONF_COLS[k % 6]
        if s0 - .3 <= t < s0: q = (t - s0 + .3) / .3; d.line([(x, 1100 + (y - 1100) * q), (x, 1160 + (y - 1100) * q)], fill=WHITE, width=9)
        if s0 <= t < s0 + 1.2:
            q = (t - s0) / 1.2; R = 270 * (1 - (1 - q) ** 3); a_ = 1 - q
            for j in range(18): a = j * math.pi / 9; [d.ellipse([x + R * f * math.cos(a) - r, y + R * f * math.sin(a) + 60 * q * q - r, x + R * f * math.cos(a) + r, y + R * f * math.sin(a) + 60 * q * q + r], fill=cc) for f, r, cc in ((1, 13 * a_ + 1, lighter(c, 30)), (.62, 10 * a_ + 1, YEL))]
def scene_outro(t):
    end_t = 21 * BAR; end = t >= end_t
    if t < lt("outro", 1):
        a, b = lt("outro", 0), lt("outro", 1); q = _sm((t - a) / .5); R = 1000 - 725 * q; cy = (1196 + 1000) * (1 - q) + 975 * q; u = _sm((t - a - .2) / (b - a - .3)); rot = 11 + 13 * u; img = sky(11).copy(); glows(img, [(540, 935, 640, (255, 245, 200), 130 * q)]); planet(img, rot, 540, cy, R, k=1 - .55 * q, mini=q > .4); lf = 22 * abs(math.sin(math.pi * t / E)); draw_pip(img, t, 540, cy - R + 8, 1.05 - .5 * q, flip_override=wave_flip(t), joy=u > .75, lift=lf * (1 if u < 1 else 0), lean=7 * math.sin(math.pi * t / E), bob_amp=0, no_shadow=True)
        headline(img, "ALL 12 MONTHS!", "Round and round the year!", YEL, 1); draw_strip(img, t, "all"); return img
    img = Image.blend(sky(11), sky(0), .15); rot = 12 + .1 * math.sin(t * .8); fireworks(img, t); planet(img, 12.0, 540, CY0 + 30, R0, skip=(0,)); hy = wi("outro", 1, 4); up = t > wi("outro", 1, 2); y = hop_arc(t, [wi("outro", 1, 0), wi("outro", 1, 2), hy, hy + .5, 20.3 * BAR, 21 * BAR], .38, 70); wv = t > hy
    draw_grandpa(img, t, 800, 1240, .9, joy=up, smile=True, arms=75 if wv else 0, lift=y * .4); draw_bunny(img, t, 190, 1262, 1.05, arms="up" if up else "down", hop=y); draw_pip(img, t, 480, 1258, 1.28, flip_override=wave_flip(t) if up else 60, joy=up and not end, lift=y); draw_chick(img, t, 985, 1290, .9, wing=up, hop=y); d = ImageDraw.Draw(img); confetti(img, t, wi("outro", 1, 2), 2.4, 34, 8, 440)
    if not end: headline(img, "HAPPY NEW YEAR!" if t < hy - .05 else "SAY HELLO!", "2027, here we come!" if t < hy - .05 else "Wave to the new year!", YEL if t < hy - .05 else LEAF, 1); draw_strip(img, t, "all")
    else:
        z = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); big_word(d, (540, 170), "Bye bye!", int(180 * z), YEL); outlined(d, (540, 335), "See you soon!", font(int(92 * z), True), WHITE, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1400), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1495), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 28, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "win": scene_win, "spr": scene_spr, "sum": scene_sum, "aut": scene_aut, "outro": scene_outro}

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

