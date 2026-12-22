"""Sing with Pip #73 — "Brush, Brush, Crocky! Sing with Pip!" — original tooth-brushing ROUTINE song (Christmas-treats week).
Pip helps Crocky, a big friendly crocodile with a LOT of teeth, brush away the sticky sugar:
STEP 1 GET READY (candy-stripe room: Crocky licks a giant swirly sweet, sugar stickies pop onto his teeth; basin close-up:
tap on, brush wet, a pea of toothpaste), STEP 2 TOP TEETH (aqua bathroom, little circles, stickies pop off one by one),
STEP 3 BOTTOM + BACK (peach bathroom, count 1-2-3, then INSIDE the wide-open mouth: Pip stands on the tongue and cleans the
back teeth), STEP 4 SPIT + EVERY DAY (lilac bathroom, bubbles swirl down the basin; morning / night split screen; bugs leave).
NEW SPARKLE METER strip: 8 yellow teeth turn white. Outro: 2:00 timer, big smile, everybody has a brush, night-night.
Original rhyme, original tune (Db major, 74 BPM "bubble ska": off-beat organ, walking bass, toothbrush scrubs as percussion).
Chords per line Db-Gb | Ebm-Ab | Bbm-Gb | Ab-Db. Pip's sprite is identical to video #1.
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
PURP = (160, 90, 220)
NIGHT = (24, 30, 78)
BROWN = (150, 96, 58)
TEAL = (52, 186, 196)
CARR = (255, 138, 36)

THEMES = ["paste", "top", "low", "spit"]
TCOL = {"paste": (255, 110, 160), "top": (60, 190, 220), "low": (255, 140, 60), "spit": (165, 110, 240)}
AQUA = (110, 225, 235)
LIME = (190, 215, 60)

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Db major; line chords Db-Gb | Ebm-Ab | Bbm-Gb | Ab-Db)
M1 = ["F5", "F5", "Ab5", "F5", "Gb5", "Eb5", "Db5"]
M2 = ["Eb5", "Gb5", "Bb5", "Gb5", "Ab5", "F5", "Eb5"]
M3 = ["Bb5", "Ab5", "F5", "Db5", "Gb5", "Bb5", "Gb5"]
M4 = ["Ab5", "C6", "Ab5", "Eb5", "F5", "Eb5", "Db5"]
MO1 = ["Gb5", "Bb5", "Db6", "Bb5", "Ab5", "C6", "Ab5"]
MO2 = ["Eb5", "Gb5", "Bb5", "Ab5", "F5", "Eb5", "Db5"]
VERSES = [
    ("paste", ["Croc-ky ate a stick-y sweet,", "Now there's su-gar on his teeth!", "Wet the brush and squeeze the paste,", "Just a pea, no need to waste!"]),
    ("top", ["Brush the top teeth, round and round,", "Make a swish-y, swash-y sound!", "Lit-tle cir-cles, nice and slow,", "Watch the yel-low stick-ies go!"]),
    ("low", ["Now the bot-tom, brush them too,", "One and two and three, woo-hoo!", "O-pen wide and reach the back,", "Clean the teeth that chew your snack!"]),
    ("spit", ["Lean right o-ver, spit it out,", "Splish! The bub-bles swirl a-bout!", "Morn-ing, night-time, ev-ery day,", "Brush-ing keeps the germs a-way!"]),
]
OUTRO = ["Two whole min-utes, clean and bright,", "Show your smile, and then good-night!"]
TITLE_WORDS = ["Brush,", "Brush,", "Crocky!", "Sing", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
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


SCENES = [("intro", 0, 2), ("paste", 2, 6), ("top", 6, 10), ("low", 10, 14), ("spit", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(6)]
def onsets():
    return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)

def line_of(th, role):
    return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def wie(th, role, i): return line_of(th, role)["we"][i]
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR

def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)



# ---- key moments
def outro_t(): return 18 * BAR
def lerp_t(a, b, k, n): return a + (b - a) * k / max(1, n - 1)
def sugar_times(): return [wi("paste", 1, 2) - 0.1 + 0.11 * k for k in range(12)]        # 12 teeth get sticky
def top_clean(): return [lerp_t(wi("top", 0, 4), wi("top", 3, 4) - 0.05, k, 6) for k in range(6)]
def low_clean():
    a = [wi("low", 1, i) for i in (0, 2, 4)]
    return [a[0], a[0] + 0.15, a[1], a[1] + 0.15, a[2], a[2] + 0.15]
def cave_t(): return line_t("low", 2) - 0.06
def back_clean(): return [wi("low", 2, 5), wi("low", 3, 0) + 0.1, wi("low", 3, 4), wi("low", 3, 6)]
def sink_t(): return line_t("paste", 2) - 0.08
def split_t(): return line_t("spit", 2) - 0.08
def germ_t(): return line_t("spit", 3) - 0.08
def brushing(t):
    """True while a brush is scrubbing teeth."""
    return line_t("top", 0) - 0.1 <= t < line_e("top", 3) + 0.1 or line_t("low", 0) - 0.1 <= t < line_e("low", 3) + 0.1 or split_t() <= t < germ_t()

def sfx_events():
    ev = [(0.05, ("snap", 0)), (0.5, ("snap", 1))] + [(0.12 + 0.1 * j, ("pop", j)) for j in range(4)]
    for k, th in enumerate(THEMES): ev += [(verse_t(th) + 0.02, ("whoosh", k)), (line_t(th, 0), ("ding", k))]
    ev += [(wi("paste", 0, 1), ("lick", 0)), (wi("paste", 0, 4), ("lick", 1))]
    ev += [(s, ("stick", j)) for j, s in enumerate(sugar_times()) if j % 2 == 0]
    ev += [(sink_t(), ("whoosh", 5)), (wi("paste", 2, 0), ("water", 0)), (wi("paste", 2, 4), ("squeeze", 0)), (wi("paste", 3, 2), ("pop", 6)), (wi("paste", 3, 5), ("ding", 2))]
    ev += [(s, ("clean", j)) for j, s in enumerate(top_clean())]
    ev += [(s, ("clean", j)) for j, s in enumerate(low_clean()) if j % 2 == 0] + [(s, ("clean", j + 2)) for j, s in enumerate(back_clean())]
    ev += [(cave_t(), ("open", 0)), (wi("low", 1, 5), ("tada", 0))]
    ev += [(wi("spit", 0, 3), ("spit", 0)), (wi("spit", 1, 0), ("spit", 1)), (wi("spit", 1, 3), ("drain", 0)), (split_t(), ("whoosh", 6)), (wi("spit", 2, 0), ("ding", 3)), (wi("spit", 2, 1), ("ding", 0))]
    ev += [(germ_t(), ("whoosh", 7)), (wi("spit", 3, 4), ("pop", 3)), (wi("spit", 3, 4) + 0.15, ("pop", 5)), (line_e("spit", 3) - 0.1, ("tada", 1))]
    ev += [(wi("outro", 0, 0), ("ding", 1)), (wi("outro", 1, 2), ("tada", 2))]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)
def bar_theme(b): return THEMES[(b - 2) // 4] if 2 <= b < 18 else None

def make_music(n, with_lead=True):
    out = np.zeros(n); Q = BAR / 4; S16 = Q / 4
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    @functools.lru_cache(None)
    def noise(d, lo, hi, seed=0):      # band-passed noise
        m = int(d * SR); X = np.fft.rfft(np.random.default_rng(seed).standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR)
        X *= np.exp(-np.maximum(0, lo - f) / (lo * 0.2)) * np.exp(-np.maximum(0, f - hi) / (hi * 0.2))
        y = np.fft.irfft(X, m); return y / (np.abs(y).max() + 1e-9)
    @functools.lru_cache(None)
    def organ(m, d):       # drawbar organ stab
        t = T(d); f = midi_f(m) * (1 + 0.002 * np.sin(2 * np.pi * 6.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.18 * np.sin(4 * ph) + 0.1 * np.sin(6 * ph)
        return y * np.minimum(1, t / 0.006) * np.clip((d - t) / 0.03, 0, 1)
    @functools.lru_cache(None)
    def bass(m, d):
        t = T(d); f = midi_f(m); y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + 2.2 * k)) / k for k in range(1, 7))
        return y * np.minimum(1, t / 0.005) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def marim(m, d=0.6):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def glock(m, d=1.0):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def brass(m, d):       # small soft trombone
        t = T(d); f = midi_f(m) * (1 - 0.03 * np.exp(-t * 30)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * ph) / k ** (1.3 + 0.7 * np.exp(-t * 9)) for k in range(1, 9))
        return y * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def bub(k):            # bubble blip
        d = 0.09 + 0.02 * (k % 3); t = T(d); f = (420 + 130 * (k % 6)) * (1 + 1.3 * t / d)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
    def kick(f0=56, d=0.28):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 + f0 * 1.4 * np.exp(-t * 30)) / SR) * np.exp(-t * 12)
    def rim():
        t = T(0.09); return (np.sin(2 * np.pi * 1700 * t) + 0.6 * np.sin(2 * np.pi * 820 * t)) * np.exp(-t * 60)
    @functools.lru_cache(None)
    def scrub(k):          # toothbrush stroke: in / out differ in brightness
        d = 0.15; t = T(d); lo, hi = ((2600, 6000), (3600, 8200))[k % 2]
        return noise(d, lo, hi, 50 + k % 4) * np.sin(np.pi * t / d) ** 1.4
    def slide(d, f0, f1):
        t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.02) * np.clip((d - t) / 0.06, 0, 1)
    CH = {"Db": (61, 65, 68), "Gb": (61, 66, 70), "Ebm": (63, 66, 70), "Ab": (60, 63, 68), "Bbm": (61, 65, 70)}
    ROOT = {"Db": 37, "Gb": 42, "Ebm": 39, "Ab": 44, "Bbm": 46}
    THIRD = {"Db": 4, "Gb": 4, "Ab": 4, "Ebm": 3, "Bbm": 3}
    bars = [["Db", "Gb"], ["Ab"]] + [["Db", "Gb"], ["Ebm", "Ab"], ["Bbm", "Gb"], ["Ab", "Db"]] * 4 + [["Gb", "Ab"], ["Ebm", "Ab"], ["Db"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; th = bar_theme(b); role = (b - 2) % 4 if th else None
        if b == 20:
            for j, m in enumerate((49, 56, 61, 65, 68, 73)): add(organ(m, 1.9) * np.exp(-T(1.9) * 1.4), t0 + j * 0.02, 0.028)
            add(bass(37, 1.6), t0, 0.25); add(kick(), t0, 0.2)
            for j, m in enumerate((73, 77, 80, 85, 89)): add(glock(m, 1.3), t0 + 0.3 + j * 0.13, 0.05)
            continue
        half = BAR / len(chs); nb = 4 // len(chs); cave = th == "low" and role in (2, 3); night = b == 19
        for ci, ch in enumerate(chs):
            cv, r = CH[ch], ROOT[ch]
            walk = (0, THIRD[ch], 7, 9) if nb == 4 else (0, 7)
            for k in range(nb):
                st = t0 + ci * half + k * Q
                add(bass(r + walk[k], Q * 0.95), st, 0.27); add(bass(r + walk[k] + 12, Q * 0.3), st + Q * 0.5, 0.07)
                for m in cv:
                    if cave: add(marim(m + 12), st + Q / 2, 0.055); add(marim(m), st + Q * 0.75, 0.03)
                    elif night: add(glock(m + 12), st + Q / 2, 0.022)
                    else: add(organ(m, 0.13), st + Q / 2, 0.034)
                if th == "paste": add(marim(cv[(k * 2) % 3] + 24), st, 0.045); add(marim(cv[(k * 2 + 1) % 3] + 24), st + Q / 2, 0.035)
                if th == "spit":
                    for j in range(4): add(bub((b * 5 + k * 4 + j * 3) % 6), st + j * S16, 0.02)
        for k in range(4):
            st = t0 + k * Q
            if not night:
                add(kick(), st, 0.19 if k % 2 == 0 else 0.05)
                if k % 2: add(rim(), st, 0.055); add(noise(0.12, 1500, 7000, 7) * np.exp(-T(0.12) * 34), st, 0.055)
            for j in range(4):      # the toothbrush is the hi-hat
                g = (0.05, 0.024, 0.04, 0.028)[j] * (1.9 if brushing(st + j * S16) else 0.75) * (0.5 if night else 1)
                add(scrub(j + (k % 2) * 2), st + j * S16, g)
        if role in (1, 3) or b in (1, 18):
            cv = CH[chs[-1]]; seq = (cv[0], cv[1], cv[2], cv[1]) if role == 1 else (cv[2], cv[1], cv[0], cv[0])
            for j, m in enumerate(seq): add(brass(m - 12 + (12 if th in ("top", None) else 0), S16 * 0.9), t0 + 3 * Q + j * S16, 0.05)
    for k, m in enumerate(("Db5", "F5", "Ab5", "Gb5", "Ab5", "Db6")): add(marim(N[m] + 12), TITLE_T[k] + 0.02, 0.07)
    for st, (kind, a) in sfx_events():
        if kind == "snap": add(kick(120, 0.14), st, 0.25); add(rim(), st + 0.02, 0.1)
        elif kind == "pop": add(bub(a + 2), st, 0.09)
        elif kind == "whoosh": t = T(0.5); add(noise(0.5, 400, 3000, 20 + a) * np.sin(np.pi * t / 0.5) ** 2, st, 0.08)
        elif kind == "ding": add(glock(N["Ab5"] + (0, 2, 5, 7)[a % 4], 0.8), st, 0.05)
        elif kind == "lick": add(slide(0.2, 260, 620), st, 0.07)
        elif kind == "stick": add(slide(0.08, 700 + 60 * a, 340), st, 0.06)
        elif kind == "water": t = T(1.5); add(noise(1.5, 900, 6000, 31) * np.minimum(1, t / 0.1) * np.clip((1.5 - t) / 0.3, 0, 1) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t)), st, 0.06)
        elif kind == "squeeze": t = T(0.5); add(noise(0.5, 200, 1200, 32) * (0.6 + 0.4 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / 0.5), st, 0.12)
        elif kind == "clean": add(slide(0.1, 500, 1500), st, 0.045); add(glock(N["Db6"] + (0, 2, 4, 5, 7, 9)[a % 6], 0.6), st + 0.05, 0.05)
        elif kind == "open": add(slide(0.5, 180, 560), st, 0.06); add(kick(48, 0.4), st + 0.4, 0.16)
        elif kind == "spit": t = T(0.45); add(noise(0.45, 700, 5000, 36 + a) * np.exp(-t * 8), st, 0.14); [add(bub(j), st + 0.06 * j, 0.05) for j in range(5)]
        elif kind == "drain":
            t = T(0.9); add(np.sin(2 * np.pi * np.cumsum(260 + 160 * np.sin(2 * np.pi * (5 + 9 * t) * t)) / SR) * np.sin(np.pi * t / 0.9), st, 0.05)
        elif kind == "tada":
            for j, m in enumerate((73, 77, 80, 85, 89)): add(glock(m, 1.2), st + j * 0.055, 0.05)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]): add(marim(N[m], 0.5), L["syl"][k], 0.14)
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




# ---------------------------------------------------------------- Crocky the crocodile (front view, original design)
CR, CR_D, CR_L, BELLY = (104, 190, 92), (70, 150, 74), (138, 214, 116), (240, 236, 170)
MOUTH, THROAT, TONGUE, GUM = (150, 38, 58), (104, 20, 42), (250, 130, 150), (240, 120, 135)
DIRT, CLEAN = (250, 214, 90), (255, 255, 255)
TX = [215 + 74 * k for k in range(6)]
CW, CH_ = 800, 980
def snout_y(x): return 310 + 160 * math.sqrt(max(0, 1 - ((x - 400) / 290) ** 2))
def low_y(oq): return 470 + 230 * oq
def tooth_c(top, k, oq=1.0): return (TX[k], snout_y(TX[k]) + 34) if top else (TX[k], low_y(oq) + 4)

def bug(d, s, x, y, r, col=LIME, sad=False, ph=0.0):
    """sticky sugar bug: a small friendly blob."""
    pts = []
    for j in range(28):
        a = j * 2 * math.pi / 28; rr = r * (1 + 0.13 * math.sin(5 * a + ph)); pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    poly(d, s, pts, fill=col)
    for k in (-1, 1):
        ell(d, s, (x + k * r * .34 - r * .22, y - r * .36, x + k * r * .34 + r * .22, y + r * .1), fill=WHITE)
        ell(d, s, (x + k * r * .34 - r * .11, y - r * .22, x + k * r * .34 + r * .11, y + r * .04), fill=INK)
    b = [(x - r * .3) * s, (y + (.3 if sad else .08) * r) * s, (x + r * .3) * s, (y + (.7 if sad else .5) * r) * s]
    d.arc(b, 200 if sad else 20, 340 if sad else 160, fill=INK, width=max(1, int(r * .12 * s)))

def tooth(d, s, x, y0, y1, w, dirt, up):
    c = blend(CLEAN, DIRT, dirt / 3)
    d.rounded_rectangle([(x - w / 2) * s, y0 * s, (x + w / 2) * s, y1 * s], int(24 * s), fill=c, outline=blend((206, 216, 236), (214, 170, 60), dirt / 3), width=max(1, int(3 * s)))
    if dirt == 3: bug(d, s, x, (y1 - 32) if not up else (y0 + 30), 23, (232, 176, 40), False, x)

@functools.lru_cache(maxsize=48)
def croc_img(oq10, top, low, eyes="open", look=0, foam=0, sc=100, bib=0):
    """oq10 = mouth opening 0-10; top/low = 6 dirt levels 0-3; eyes open/joy/shut; sc = scale in %."""
    oq = oq10 / 10; z = sc / 100
    def f(d, s):
        yl = low_y(oq)
        poly(d, s, [(560, 960), (640, 800), (720, 830), (790, 760), (770, 900), (690, 965)], fill=CR_D)
        for k in range(3): poly(d, s, [(660 + k * 42, 822 - k * 14), (690 + k * 42, 778 - k * 16), (706 + k * 40, 826 - k * 12)], fill=CR_L)
        ell(d, s, (180, 560, 620, 975), fill=CR); ell(d, s, (250, 640, 550, 975), fill=BELLY)
        for k in range(4): d.arc([(280) * s, (720 + k * 55) * s, 520 * s, (770 + k * 55) * s], 20, 160, fill=(222, 214, 140), width=max(1, int(6 * s)))
        for k in (-1, 1):
            ell(d, s, (400 + k * 120 - 78, 915, 400 + k * 120 + 78, 976), fill=CR_D)
            for j in (-1, 0, 1): ell(d, s, (400 + k * 120 + j * 40 - 12, 948, 400 + k * 120 + j * 40 + 12, 974), fill=BELLY)
            ell(d, s, (400 + k * 225 - 38, 730, 400 + k * 225 + 38, 880), fill=CR_D)
        # lower jaw back + mouth
        d.rounded_rectangle([140 * s, (yl - 60) * s, 660 * s, (yl + 128) * s], int(72 * s), fill=CR)
        d.rounded_rectangle([168 * s, 360 * s, 632 * s, (yl + 60) * s], int(60 * s), fill=MOUTH)
        if oq > 0.25:
            ell(d, s, (290, 440, 510, yl + 10), fill=THROAT); ell(d, s, (262, yl - 70, 538, yl + 90), fill=TONGUE)
            line(d, s, [(400, yl - 40), (400, yl + 40)], (226, 100, 124), 7)
        d.rounded_rectangle([172 * s, (yl + 18) * s, 628 * s, (yl + 70) * s], int(24 * s), fill=GUM)
        for k in range(6): tooth(d, s, TX[k], yl - 36, yl + 50, 62, low[k], True)
        d.rounded_rectangle([140 * s, (yl + 36) * s, 660 * s, (yl + 130) * s], int(46 * s), fill=CR_L)
        for k in range(6):
            ys = snout_y(TX[k]); tooth(d, s, TX[k], ys - 50, ys + 72, 64, top[k], False)
        # head
        ell(d, s, (176, 70, 624, 400), fill=CR); 
        for k in range(5): poly(d, s, [(320 + k * 40 - 20, 96), (320 + k * 40, 50 + 8 * abs(k - 2)), (320 + k * 40 + 20, 96)], fill=CR_D)
        ell(d, s, (110, 150, 690, 470), fill=CR); ell(d, s, (170, 196, 630, 440), fill=CR_L)
        for k in (-1, 1):
            ell(d, s, (400 + k * 60 - 20, 250, 400 + k * 60 + 20, 280), fill=CR_D)
            ell(d, s, (400 + k * 215 - 42, 312, 400 + k * 215 + 42, 362), fill=(255, 160, 160))
            ex = 400 + k * 130
            ell(d, s, (ex - 82, 22, ex + 82, 186), fill=CR)
            if eyes == "open":
                ell(d, s, (ex - 58, 46, ex + 58, 162), fill=WHITE); ell(d, s, (ex - 32 + look * 5, 76, ex + 32 + look * 5, 142), fill=INK)
                ell(d, s, (ex - 2 + look * 5, 84, ex + 20 + look * 5, 106), fill=WHITE)
            else:
                a = (200, 340) if eyes == "joy" else (20, 160); d.arc([(ex - 46) * s, 78 * s, (ex + 46) * s, 146 * s], *a, fill=INK, width=max(1, int(12 * s)))
        for sx, sy, r in ((230, 250, 11), (262, 226, 8), (566, 250, 11), (536, 226, 8), (400, 220, 8)): ell(d, s, (sx - r, sy - r, sx + r, sy + r), fill=CR)
        rng = random.Random(foam)
        for k in range(foam * 5):
            x = rng.uniform(190, 610); up = rng.random() < 0.5 or oq < 0.3; y = (snout_y(x) + 40 if up else yl) + rng.uniform(-14, 34); r = rng.uniform(10, 25)
            ell(d, s, (x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235), outline=(190, 226, 250), width=3)
    return aa_layer((int(CW * z), int(CH_ * z)), lambda d, ss: f(d, ss * z))

def croc_pt(x, ground, z, p): return x + (p[0] - 400) * z, ground - (976 - p[1]) * z
def draw_croc(img, t, x, ground, z, oq=1.0, top=(0,) * 6, low=(0,) * 6, eyes=None, look=0, foam=0, ang=0, hop=0.0, shade=True):
    if eyes is None: eyes = "shut" if (t % 3.9) < 0.12 else "open"
    spr = croc_img(int(round(oq * 10)), tuple(top), tuple(low), eyes, look, foam, int(round(z * 100)))
    if shade: shadow(img, x, ground, 520 * z)
    if ang: spr = spr.rotate(ang, resample=Image.BICUBIC, center=(spr.width / 2, spr.height * 0.9))
    comp(img, spr, x - spr.width / 2, ground + 4 - spr.height - hop)

# ---- toothbrush: bristle head at the left end, handle to the right
@functools.lru_cache(maxsize=60)
def brush_img(L=460, col=RED, paste=0, k=1.0):
    def f(d, s):
        d.rounded_rectangle([90 * s, 62 * s, (L - 4) * s, 88 * s], int(13 * s), fill=col); d.rounded_rectangle([(L * .55) * s, 56 * s, (L - 4) * s, 94 * s], int(19 * s), fill=col)
        d.rounded_rectangle([(L * .62) * s, 66 * s, (L - 40) * s, 76 * s], int(5 * s), fill=lighter(col, 70))
        for j in range(6):
            x = 14 + j * 19; d.rounded_rectangle([x * s, 14 * s, (x + 17) * s, 66 * s], int(5 * s), fill=(WHITE, (150, 220, 255))[j % 2], outline=(190, 205, 230), width=max(1, int(2 * s)))
        d.rounded_rectangle([6 * s, 56 * s, 136 * s, 92 * s], int(16 * s), fill=col)
        if paste:
            r = 5 + 15 * paste / 10; ell(d, s, (64 - r * 1.2, 14 - r * .9, 64 + r * 1.2, 14 + r * .8), fill=(90, 220, 200), outline=(40, 170, 160), width=3)
    return aa_layer((int(L * k), int(100 * k)), lambda d, ss: f(d, ss * k))

def held_brush(img, tip, hand, col=RED, flipy=False):
    dx, dy = hand[0] - tip[0], hand[1] - tip[1]; L = max(260, int(round((math.hypot(dx, dy) + 95) / 12) * 12))
    spr = brush_img(L, col)
    if flipy: spr = spr.transpose(Image.FLIP_TOP_BOTTOM)
    a = math.atan2(dy, dx); r = spr.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True)
    # sprite centre lies L/2 - 65 past the bristle centre along the handle
    c = (tip[0] + math.cos(a) * (L / 2 - 65), tip[1] + math.sin(a) * (L / 2 - 65)); comp(img, r, c[0] - r.width / 2, c[1] - r.height / 2)

def foam_puffs(img, t, x, y, amt=1.0, seed=0):
    d = ImageDraw.Draw(img)
    for k in range(int(9 * amt)):
        a = k * 2.4 + t * 2.2; q = (t * 1.5 + k * 0.23) % 1; r = (13 + (k * 7) % 11) * (1 - 0.45 * q)
        px, py = x + math.cos(a) * (28 + 44 * q), y + math.sin(a) * (16 + 28 * q) + 10
        d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE, outline=(176, 220, 250), width=3)

def bubbles(img, t, box, n=14, seed=1, amt=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(int(n * amt)):
        x0, sp, r = rng.uniform(box[0], box[2]), rng.uniform(50, 120), rng.uniform(10, 30); h = box[3] - box[1]
        y = box[3] - (rng.uniform(0, h) + sp * t) % h; x = x0 + 16 * math.sin(t * 1.4 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 60), outline=(255, 255, 255, 220), width=4); d.arc([x - r * .6, y - r * .6, x + r * .6, y + r * .6], 190, 260, fill=(255, 255, 255, 255), width=4)
    img.alpha_composite(lay)

def flee(img, t, st, x, y, seed=0, dur=0.9):
    """a sticky pops off the tooth and flies away inside a bubble."""
    if not (st <= t < st + dur): return
    q = (t - st) / dur; d = ImageDraw.Draw(img); sg = 1 if seed % 2 else -1
    px, py = x + sg * 150 * q, y - 260 * q + 120 * q * q; r = 40 * min(1, q * 6) * (1 - 0.35 * q)
    if r > 6: d.ellipse([px - r, py - r, px + r, py + r], fill=(226, 246, 255), outline=WHITE, width=5); bug(d, 1, px, py, r * 0.62, (232, 176, 40), True, t * 6)
    if q < 0.45: sparkle4(d, x, y, 46 * math.sin(math.pi * q / 0.45), WHITE)

# ---- rooms
ROOM = {"intro": ((126, 222, 214), (150, 234, 224), (255, 214, 120)), "sink": ((255, 206, 122), (255, 218, 150), (120, 200, 230)), "top": ((92, 200, 226), (120, 216, 238), (250, 170, 190)),
        "low": ((255, 176, 130), (255, 194, 154), (110, 200, 190)), "spit": ((186, 158, 240), (202, 178, 248), (255, 210, 130)), "outro": ((92, 112, 206), (110, 130, 220), (250, 180, 120))}
@functools.lru_cache(None)
def room(th):
    def f(d, s):
        d.rectangle([0, 0, W * s, H * s], fill=(255, 222, 234) if th == "paste" else lighter(ROOM[th][1], 32))
        if th == "paste":        # candy-stripe party room
            for k in range(-20, 30): poly(d, s, [(k * 120, 0), (k * 120 + 60, 0), (k * 120 - 540, 1240), (k * 120 - 600, 1240)], fill=(255, 190, 214))
            for k in range(12):
                x, y = (k * 311) % 1080, 440 + (k * 197) % 640; ell(d, s, (x - 20, y - 20, x + 20, y + 20), fill=(255, 226, 238))
            poly(d, s, [(0, 1140), (W, 1140), (W, H), (0, H)], fill=(255, 226, 150))
            for k in range(8): line(d, s, [(k * 180 - 60, 1140), (k * 240 - 300, H)], (246, 208, 122), 6)
            ell(d, s, (60, 1160, 1020, 1330), fill=(150, 210, 255)); ell(d, s, (120, 1180, 960, 1310), fill=(186, 228, 255)); return
        a, b, c = ROOM[th]
        for r in range(10):
            for q in range(9): 
                x0, y0 = q * 130 - (65 if r % 2 else 0), r * 124
                d.rounded_rectangle([(x0 + 3) * s, (y0 + 3) * s, (x0 + 127) * s, (y0 + 121) * s], int(14 * s), fill=a if (r + q) % 3 else b)
        d.rectangle([0, 1130 * s, W * s, H * s], fill=lighter(c, 25))
        for r in range(7):
            for q in range(-1, 9):
                if (r + q) % 2: poly(d, s, [(540 + (q * 180 - 720) * (1 + r * .16), 1130 + r * 114), (540 + (q * 180 - 540) * (1 + r * .16), 1130 + r * 114), (540 + (q * 180 - 540) * (1 + (r + 1) * .16), 1244 + r * 114), (540 + (q * 180 - 720) * (1 + (r + 1) * .16), 1244 + r * 114)], fill=c)
        d.rectangle([0, 1112 * s, W * s, 1136 * s], fill=WHITE)
        ell(d, s, (90, 1168, 990, 1320), fill=lighter(a, 40)); ell(d, s, (130, 1182, 950, 1306), fill=WHITE)
        if th in ("top", "intro"):      # round window with sky + a leafy plant shelf
            ell(d, s, (66, 440, 296, 670), fill=WHITE); ell(d, s, (84, 458, 278, 652), fill=(176, 228, 255)); ell(d, s, (190, 480, 250, 540), fill=(255, 224, 100)); line(d, s, [(181, 458), (181, 652)], WHITE, 10); line(d, s, [(84, 555), (278, 555)], WHITE, 10)
        if th == "low":                 # towels on a rail
            line(d, s, [(50, 480), (310, 480)], WHITE, 16)
            for x, cc in ((70, (255, 110, 140)), (190, (90, 180, 240))):
                d.rounded_rectangle([x * s, 474 * s, (x + 100) * s, 660 * s], int(12 * s), fill=cc); d.rectangle([x * s, 610 * s, (x + 100) * s, 626 * s], fill=WHITE)
        if th == "outro":               # night window
            d.rounded_rectangle([330 * s, 430 * s, 750 * s, 700 * s], int(30 * s), fill=WHITE); d.rounded_rectangle([350 * s, 450 * s, 730 * s, 680 * s], int(18 * s), fill=(28, 34, 92))
            ell(d, s, (600, 480, 690, 570), fill=(255, 244, 190)); ell(d, s, (576, 470, 660, 554), fill=(28, 34, 92))
            for x, y in ((390, 500), (450, 590), (520, 490), (560, 630), (410, 650), (690, 640)): d.polygon([(px * s, py * s) for px, py in star_pts(x, y, 11)], fill=(255, 244, 190))
            line(d, s, [(540, 450), (540, 680)], WHITE, 10)
    return aa_layer((W, H), f).copy()

@functools.lru_cache(None)
def basin():
    """counter + round basin in the foreground (drawn over the characters' feet); spr top = y 900 on screen."""
    def f(d, s):
        d.rounded_rectangle([-40 * s, 170 * s, 1120 * s, 1100 * s], int(30 * s), fill=(250, 250, 255)); d.rectangle([0, 170 * s, W * s, 196 * s], fill=(206, 220, 240))
        for k in range(3):      # cupboard doors
            x = 30 + k * 350; d.rounded_rectangle([x * s, 230 * s, (x + 320) * s, 990 * s], int(28 * s), fill=(150, 214, 226)); d.rounded_rectangle([(x + 26) * s, 256 * s, (x + 294) * s, 964 * s], int(20 * s), fill=(176, 228, 236)); ell(d, s, (x + 140, 800, x + 180, 840), fill=(255, 206, 90))
        ell(d, s, (260, 120, 820, 260), fill=(206, 220, 240)); ell(d, s, (276, 130, 804, 246), fill=WHITE); ell(d, s, (306, 146, 774, 236), fill=(196, 228, 246)); 
        d.rounded_rectangle([262 * s, 192 * s, 818 * s, 330 * s], int(60 * s), fill=WHITE)
        ell(d, s, (276, 130, 804, 246), fill=WHITE); ell(d, s, (306, 146, 774, 236), fill=(196, 228, 246)); ell(d, s, (520, 196, 560, 214), fill=(120, 140, 170))
    return aa_layer((W, 1020), f)

def tap(img, x, y, on=0.0, t=0.0, y1=1090):
    d = ImageDraw.Draw(img)
    if on > 0:
        w = 20 * on; d.rounded_rectangle([x - w, y + 40, x + w, y1], 10, fill=(150, 214, 250))
        for k in range(3): yy = y + 50 + ((t * 700 + k * 110) % max(1, y1 - y - 70)); d.line([(x - w * .4, yy), (x - w * .4, yy + 40)], fill=WHITE, width=6)
        for k in range(5): a = t * 9 + k * 1.26; d.ellipse([x + 56 * math.cos(a) - 9, y1 - 8 - 26 * abs(math.sin(a)) - 9, x + 56 * math.cos(a) + 9, y1 - 8 - 26 * abs(math.sin(a)) + 9], fill=(190, 234, 255))
    G1, G2 = (170, 184, 208), (214, 224, 240)
    d.rounded_rectangle([x - 30, y - 30, x + 190, y + 14], 22, fill=G1); d.rounded_rectangle([x - 30, y - 10, x + 30, y + 50], 14, fill=G1); d.rounded_rectangle([x - 20, y - 22, x + 180, y - 8], 7, fill=G2)
    d.rounded_rectangle([x + 140, y - 10, x + 190, 1080], 16, fill=G1); d.rounded_rectangle([x + 150, y, x + 162, 1070], 6, fill=G2); d.ellipse([x + 130, y - 92, x + 200, y - 24], fill=(255, 100, 120)); d.ellipse([x + 146, y - 82, x + 166, y - 62], fill=(255, 190, 200))

@functools.lru_cache(None)
def tube_img(sq=0):
    def f(d, s):
        w = 70 - sq * 2.4
        poly(d, s, [(90 - 76, 10), (90 + 76, 10), (90 + w, 120), (90 + 62, 236), (90 - 62, 236), (90 - w, 120)], fill=(255, 120, 170)); d.rectangle([12 * s, 4 * s, 168 * s, 30 * s], fill=(226, 80, 136))
        poly(d, s, [(p[0], p[1]) for p in star_pts(90, 130, 40)], fill=(255, 226, 90)); d.rounded_rectangle([60 * s, 232 * s, 120 * s, 274 * s], int(8 * s), fill=WHITE, outline=(200, 210, 230), width=3)
    return aa_layer((180, 280), f)

@functools.lru_cache(None)
def sweet_img(k=1.0):
    """giant swirly sweet on a stick."""
    def f(d, s):
        d.rounded_rectangle([138 * s, 250 * s, 162 * s, 520 * s], int(10 * s), fill=WHITE, outline=(220, 210, 226), width=3); ell(d, s, (10, 10, 290, 290), fill=(255, 92, 140))
        cols = [(255, 214, 80), (255, 255, 255), (110, 210, 250)]
        for a in range(6):
            for j in range(26):
                th = a * math.pi / 3 + j * 0.10; r = 6 + j * 5; w = 5 + j * 0.62; x, y = 150 + r * math.cos(th), 150 + r * math.sin(th); ell(d, s, (x - w, y - w, x + w, y + w), fill=cols[a % 3])
        d.arc([10 * s, 10 * s, 290 * s, 290 * s], 0, 360, fill=(226, 60, 110), width=int(9 * s))
    return aa_layer((int(300 * k), int(530 * k)), lambda d, ss: f(d, ss * k))

# ---- SPARKLE METER strip: 8 teeth
def meter_times():
    a, b, c = top_clean(), low_clean(), back_clean(); return [a[1], a[3], a[5], b[1], b[3], b[5], c[1], c[3]]
def draw_strip(img, t, final=False):
    y = 312; lay = Image.new("RGBA", (800, 124), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.rounded_rectangle([0, 0, 799, 123], 44, fill=(255, 255, 255, 170)); comp(img, lay, 140, y - 62); d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, y - 48, 770, y + 48], 40, fill=GUM); n = 0
    for k, st in enumerate(meter_times()):
        on = final or t >= st; n += on; x = 212 + k * 74; p = pop_in(t, st, 0.35) if on and not final else 1; r = 28 * (min(1.25, max(0.4, p)) if on else 1)
        d.rounded_rectangle([x - r, y - r * 1.25, x + r, y + r * 1.25], 16, fill=WHITE if on else DIRT, outline=(200, 214, 240) if on else (214, 170, 60), width=4)
        if on and not final and t < st + 0.5: sparkle4(d, x + 16, y - 24, 30 * math.sin(math.pi * (t - st) / 0.5), YEL)
        if not on: d.ellipse([x - 9, y - 6, x + 11, y + 12], fill=(232, 176, 40))
    outlined(d, (858, y + 2), f"{n}/8" if n < 8 else "8/8", font(66, True), YEL if n == 8 else WHITE, stroke=DEEP, sw=8, anchor="mm")

LABEL = {"paste": "1. GET READY", "top": "2. TOP TEETH", "low": "3. BOTTOM TEETH", "spit": "4. SPIT!"}
SUB = {"paste": ["Yum! Sticky sweet!", "Uh-oh! Sugar bugs!", "Wet the brush!", "Just a tiny pea!"], "top": ["Round and round!", "Swishy, swashy!", "Little circles!", "Bye bye, stickies!"],
       "low": ["Now down low!", "1, 2, 3!", "Open wide! Ahhh!", "Scrub the back teeth!"], "spit": ["Bubbles out!", "Swirl, swirl, swirl!", "Two times a day!", "Bye bye, sugar bugs!"]}
def role_at(th, t): return max([0] + [k for k in range(4) if t >= line_t(th, k) - 0.2])
def draw_label(img, t, th):
    d = ImageDraw.Draw(img); r = role_at(th, t); q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45))); s = LABEL[th]
    if th == "low" and r >= 2: s = "3. BACK TEETH"; q = ease_back(min(1, max(0, (t - cave_t()) / 0.45)))
    if th == "spit" and r >= 2: s = "EVERY DAY!"; q = ease_back(min(1, max(0, (t - split_t()) / 0.45)))
    outlined(d, (540, 92), s, fit_font(d, s, int(108 * (0.6 + 0.4 * q)), 1000), TCOL[th], stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, fit_font(d, s, int(108 * (0.6 + 0.4 * q)), 1000), TCOL[th], stroke=DEEP, sw=10, anchor="mm")
    outlined(d, (540, 196), SUB[th][r], fit_font(d, SUB[th][r], 60, 960), WHITE, stroke=DEEP, sw=8, anchor="mm"); draw_strip(img, t)

# ---------------------------------------------------------------- lyrics
COLW = {"brush": PIPC, "crocky": (120, 214, 100), "sing": PINK, "pip": PIPC, "sticky": YEL, "sweet": PINK, "sugar": YEL, "teeth": AQUA, "wet": ICE, "squeeze": PINK, "paste": MINT, "pea": LEAF, "waste": MINT, "top": AQUA,
        "round": YEL, "swishy": ICE, "swashy": ICE, "sound": PINK, "circles": YEL, "slow": LAV, "yellow": YEL, "stickies": YEL, "go": PINK, "bottom": (255, 170, 90), "one": YEL, "two": YEL, "three": YEL, "woohoo": PINK, "open": PINK, "wide": PINK,
        "back": (255, 170, 90), "clean": AQUA, "chew": LEAF, "snack": LEAF, "spit": ICE, "out": ICE, "splish": ICE, "bubbles": AQUA, "swirl": LAV, "morning": YEL, "nighttime": LAV, "every": PINK, "day": PINK, "brushing": PIPC, "germs": (200, 226, 80), "away": PINK,
        "whole": YEL, "minutes": YEL, "bright": YEL, "smile": PINK, "goodnight": LAV}
def current_line(t): return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def wave_flip(t, on=True): return (120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60) if on else None
def dirt(st, t, d0=3): return d0 if t < st else 0
def clean_target(t, times, pts):
    """where the brush is scrubbing: glides from tooth to tooth, with small circles."""
    k = sum(1 for s in times if t >= s + 0.08); k = min(k, len(pts) - 1); prev = pts[max(0, k - 1)]; t0 = times[k - 1] + 0.08 if k else -9
    q = smooth((t - t0) / 0.2); x, y = lerp(prev, pts[k], q); a = t * 2 * math.pi * 74 / 60 * 2
    return x + 20 * math.cos(a), y + 14 * math.sin(a)
def pip_hand(img, t, x, ground, scale, side=1, **kw):
    ret, tilt = pip_std(img, t, x, ground, scale, flip=120, bob_amp=8, sway=2, **kw); return pip_pt(x, ground, scale, ret, tilt, 190 + side * 160, 92)

def scene_intro(t):
    img = room("intro").copy(); bubbles(img, t, (40, 420, 1040, 1230), 12, 3)
    q = ease_back(min(1, max(0, (t - 0.02) / 0.22))); oq = 0.35 + 0.65 * q if t < 0.42 else (0.15 if t < 0.55 else 0.35 + 0.65 * abs(math.sin(t * 3.2)) if t < 0.9 else 0.8)
    clean = t >= TITLE_T[-1] + 0.1; D = (0,) * 6 if clean else (3,) * 6
    z = 0.92 - 0.12 * _sm((t - 0.85) / 0.4)
    draw_croc(img, t, 670, GROUND + 6, z, max(0, min(1, oq)), D, D, eyes="joy" if clean else None, look=-3, hop=hop_arc(t, TITLE_T[:3], 0.3, 22), foam=2 if TITLE_T[0] < t < TITLE_T[-1] else 0)
    hand = pip_hand(img, t, 185, GROUND + 6, 0.62, joy=clean)
    if t < 0.88: tip = (300, 700 + 30 * math.sin(t * 14))
    else: a = t * 13; m = croc_pt(670, GROUND + 6, z, (300, 500)); tip = (m[0] + 46 * math.cos(a), m[1] + 22 * math.sin(a))
    held_brush(img, tip, hand)
    if TITLE_T[0] < t < TITLE_T[-1]: foam_puffs(img, t, tip[0], tip[1])
    if clean: twinkles(img, t, TITLE_T[-1] + 0.1, (450, 800, 900, 1100), 10, 1.4, 4)
    d = ImageDraw.Draw(img)
    if t < 0.88:
        s = "Who needs a brush?"; outlined(d, (540, 200), s, fit_font(d, s, int(108 * (0.8 + 0.2 * ease_back(min(1, t / 0.25)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
        burst2(img, t, 0.02, "SNAP!", 250, 600, RED, 0.8, 110)
    else:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.88) / 0.5))
        for s, y, sz, c in (("BRUSH, BRUSH,", 110, 136, PIPC), ("CROCKY!", 262, 176, (96, 200, 86))):
            f = fit_font(d, s, int(sz * sc), 1000); outlined(d, (540, y), s, f, c, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, y), s, f, c, stroke=DEEP, sw=10, anchor="mm")
        s = "Sing with Pip!"; outlined(d, (540, 392), s, fit_font(d, s, int(82 * sc), 960), YEL, stroke=DEEP, sw=10, anchor="mm")
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
    return img

def scene_paste(t):
    th = "paste"
    if t < sink_t():
        img = room("paste").copy(); st = sugar_times(); n = [3 if t >= st[(k * 5) % 12] else 0 for k in range(12)]; ate = line_e(th, 0)
        chew = wi(th, 0, 1); lick = pulse(t, [chew, wi(th, 0, 3), wi(th, 0, 4)], 0.35); oq = 0.35 + 0.6 * lick if t < ate else 0.75 + 0.1 * math.sin(t * 6)
        draw_croc(img, t, 640, GROUND, 0.86, oq, n[:6], n[6:], eyes="joy" if lick > 0.2 else None, look=-3, hop=hop_arc(t, [st[0]], 0.35, 30))
        sq = _sm((t - ate) / 0.3)
        if sq < 1:
            sw = cached_scaled("sweet", sweet_img, (1.0,), round(0.86 - 0.12 * _sm((t - chew) / 2), 2)); m = croc_pt(640, GROUND, 0.86, (400, 600)); put(img, sw, m[0] + 30 - 60 * lick + 420 * sq, m[1] + 170 - 26 * lick + 60 * sq, 14 - 20 * lick)
        pip_std(img, t, 165, GROUND + 6, 0.58, flip=wave_flip(t, t < ate), mouth=True if t > ate and int(t * 6) % 2 else None)
        if t >= st[0]:
            burst2(img, t, st[0], "UH-OH!", 260, 760, RED, 0.9, 96)
            for k, s in enumerate(st):
                q = (t - s + 0.25) / 0.25
                if 0 < q < 1: p = croc_pt(640, GROUND, 0.86, tooth_c(k_top(k), kidx(k), 0.75)); d = ImageDraw.Draw(img); bug(d, 1, p[0] + 260 * (1 - q) * (1 if k % 2 else -1), p[1] - 300 * (1 - q), 26, (232, 176, 40), False, t * 8)
        burst2(img, t, chew, "YUM!", 240, 640, PINK, 0.8, 100)
    else:
        img = room("sink").copy(); draw_chick(img, t, 925, 1075, 0.6, wing=int(t * 4) % 2 == 0, no_shadow=True, hop=hop_arc(t, [wi(th, 3, 2)], 0.4, 40))
        pip_std(img, t, 170, 1070, 0.62, flip=60, joy=t > wi(th, 3, 4)); comp(img, basin(), 0, 900)
        wet, sqz = wi(th, 2, 0), wi(th, 2, 4); on = window_amt(t, wet - 0.1, sqz - 0.25, 0.15)
        tap(img, 560, 640, on, t, 1090)
        # big brush: under the tap, then slides left for the paste
        q = _sm((t - sqz + 0.3) / 0.35); pea = 10 * _sm((t - sqz - 0.35) / (wi(th, 3, 2) - sqz - 0.2)); x = 560 - 110 * q; y = 900 - 20 * q + 5 * math.sin(t * 5)
        b = _flip_brush(int(pea)); comp(img, b, x - 495, y); d = ImageDraw.Draw(img); d.ellipse([150, y + 62, 214, y + 122], fill=NAVY)
        d = ImageDraw.Draw(img)
        if on > 0.3:
            for k in range(7): a = t * 8 + k * 0.9; px, py = 560 + 70 * math.cos(a), y - 14 - 46 * abs(math.sin(a)); d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(190, 234, 255), outline=WHITE, width=3)
        ts = pop_in(t, sqz - 0.25, 0.3); out = _sm((t - wi(th, 3, 4)) / 0.4)
        if ts > 0.05 and out < 1:
            pr = int(10 * window_amt(t, sqz, wi(th, 3, 2), 0.2)); tb = tube_img(pr); comp(img, tb.resize((int(180 * min(1.1, ts)), int(280 * min(1.1, ts))), Image.LANCZOS), x - 90 * min(1.1, ts), y - 262 - 40 * (1 - min(1, ts)) - 420 * out)
        burst2(img, t, wet, "WET!", 790, 560, PIPC, 0.8, 96); burst2(img, t, sqz + 0.15, "SQUEEZE!", 780, 600, PINK, 0.9, 92)
        pt = wi(th, 3, 2)
        if t >= pt:
            p = pop_in(t, pt, 0.35); px, py = x, y + 16; ring_hl(img, t, pt, pt + 1.6, px, py, 62, YEL)
            d = ImageDraw.Draw(img); r = 70 * min(1.1, p); d.ellipse([230 - r, 560 - r, 230 + r, 560 + r], fill=(110, 200, 90)); d.ellipse([230 - r * .6, 560 - r * .7, 230 - r * .1, 560 - r * .2], fill=(170, 230, 140))
            if p > 0.8: outlined(d, (230, 672), "a pea!", font(62, True), WHITE, stroke=DEEP, sw=8, anchor="mm"); twinkles(img, t, wi(th, 3, 5), (330, 720, 620, 960), 8, 1.2, 5)
        if t < sink_t() + 0.25: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - sink_t()) / 0.25)))))
    draw_label(img, t, th); return img
@functools.lru_cache(None)
def _flip_brush(pea): return brush_img(460, RED, pea, 1.25).transpose(Image.FLIP_LEFT_RIGHT)
def k_top(k): return (k * 5) % 12 >= 0 and k % 2 == 0
def kidx(k): return k // 2

def scene_top(t):
    th = "top"; img = room("top").copy(); bubbles(img, t, (40, 480, 1040, 1230), 12, 5, min(1, (t - verse_t(th)) / 3)); tc = top_clean(); z = 0.88; cx = 655; g = GROUND + 6
    done = t > tc[-1] + 0.1; sw = wi(th, 1, 2); wob = 3.2 * math.sin(t * 2 * math.pi * 74 / 60) if sw < t < line_e(th, 1) else 0
    draw_croc(img, t, cx, g, z, 0.9 + 0.1 * math.sin(t * 5), [dirt(s, t) for s in tc], (3,) * 6, eyes="joy" if done else None, look=-2, ang=wob, foam=1 + sum(t >= s for s in tc) // 3)
    draw_chick(img, t, 330, GROUND + 36, 0.42, wing=int(t * 4) % 2 == 0, hop=hop_arc(t, [line_t(th, k) for k in range(4)], 0.4, 30))
    hand = pip_hand(img, t, 150, GROUND + 6, 0.58, joy=done); pts = [croc_pt(cx, g, z, tooth_c(True, k)) for k in range(6)]
    tip = clean_target(t, tc, pts); held_brush(img, tip, hand); foam_puffs(img, t, tip[0], tip[1] + 10)
    for k, s in enumerate(tc): flee(img, t, s, *pts[k], seed=k)
    for i in (4, 6): burst2(img, t, wi(th, 0, i), "ROUND!", 230 if i == 4 else 260, 760 if i == 4 else 690, YEL, 0.6, 80, DEEP)
    burst2(img, t, wi(th, 1, 2), "SWISHY!", 250, 760, PIPC, 0.5, 88); burst2(img, t, wi(th, 1, 3), "SWASHY!", 260, 640, PINK, 0.8, 88)
    a0, a1 = line_t(th, 2), line_t(th, 3)
    if a0 <= t < a1:      # circle hint
        d = ImageDraw.Draw(img); a = (t - a0) * 260; x, y, r = 180, 780, 62; d.arc([x - r, y - r, x + r, y + r], a, a + 280, fill=WHITE, width=24); d.arc([x - r + 5, y - r + 5, x + r - 5, y + r - 5], a, a + 280, fill=YEL, width=14)
        e = math.radians(a + 280); px, py = x + (r - 11) * math.cos(e), y + (r - 11) * math.sin(e); d.polygon([(px + 34 * math.cos(e + math.pi / 2), py + 34 * math.sin(e + math.pi / 2)), (px + 28 * math.cos(e), py + 28 * math.sin(e)), (px - 28 * math.cos(e), py - 28 * math.sin(e))], fill=YEL)
    twinkles(img, t, tc[-1], (400, 740, 920, 940), 10, 1.4, 6); draw_label(img, t, th); return img

MOL = [(150, 1010), (930, 1010), (300, 905), (780, 905)]
@functools.lru_cache(None)
def cave():
    def f(d, s):
        d.rectangle([0, 0, W * s, H * s], fill=(214, 84, 106)); ell(d, s, (-60, 340, 1140, 1500), fill=(180, 54, 78)); ell(d, s, (190, 480, 890, 1200), fill=(140, 34, 58)); ell(d, s, (330, 600, 750, 1080), fill=(100, 20, 42))
        for k in range(4): d.arc([(250 - k * 45) * s, (430 - k * 34) * s, (830 + k * 45) * s, (900 + k * 20) * s], 205, 335, fill=(226, 104, 124), width=int(10 * s))
        d.rounded_rectangle([510 * s, 560 * s, 570 * s, 700 * s], int(30 * s), fill=(240, 120, 140)); ell(d, s, (496, 656, 584, 750), fill=(250, 140, 156))
        ell(d, s, (170, 980, 910, 2000), fill=TONGUE); ell(d, s, (230, 1010, 850, 1900), fill=(255, 150, 168)); line(d, s, [(540, 1240), (540, 1900)], (240, 118, 140), 14)
        for x0, x1 in ((-120, 400), (680, 1200)): ell(d, s, (x0, 960, x1, 1500), fill=GUM)
        ell(d, s, (-200, 1120, 330, 2100), fill=GUM); ell(d, s, (750, 1120, 1280, 2100), fill=GUM)
        for k in range(7):          # upper front teeth frame the view
            x = 60 + k * 160; y = 380 + 60 * (1 - ((k - 3) / 3) ** 2) - 10; d.rounded_rectangle([(x - 72) * s, 250 * s, (x + 72) * s, (y + 80) * s], int(46 * s), fill=WHITE, outline=(210, 220, 240), width=int(4 * s))
        d.rectangle([0, 0, W * s, 330 * s], fill=CR); d.rounded_rectangle([0, 250 * s, W * s, 384 * s], int(40 * s), fill=CR_L)
    return aa_layer((W, H), f)

def molar(img, t, x, y, st, w=150):
    d = ImageDraw.Draw(img); ok = t >= st; sq = 1 + 0.14 * pulse(t, [st], 0.35); w2, h2 = w * sq / 2, w * 0.56 / sq * 1.0; c = WHITE if ok else DIRT
    ol = (200, 212, 240) if ok else (210, 166, 60)
    d.rounded_rectangle([x - w2, y - h2, x + w2, y + h2 * 1.2], 36, fill=c, outline=ol, width=5)
    for k in (-1, 0, 1): d.ellipse([x + k * w2 * .62 - w2 * .36, y - h2 * 1.28, x + k * w2 * .62 + w2 * .36, y - h2 * .6], fill=c)
    for k in (-1, 1):
        ex = x + k * w2 * .42
        if ok: d.arc([ex - 14, y - 16, ex + 14, y + 12], 200, 340, fill=INK, width=6)
        else: d.ellipse([ex - 9, y - 14, ex + 9, y + 8], fill=INK)
    d.arc([x - 20, y + 4, x + 20, y + 32], *((10, 170) if ok else (200, 340)), fill=INK, width=6)
    if not ok:
        for k, (dx, dy) in enumerate(((-.5, -.75), (.45, -.8))): bug(d, 1, x + dx * w2, y + dy * h2, 25, (232, 176, 40), False, t * 6 + k)

def scene_low(t):
    th = "low"
    if t < cave_t():
        img = room("low").copy(); bubbles(img, t, (40, 480, 1040, 1230), 9, 8); lc = low_clean(); z = 0.88; cx = 655; g = GROUND + 6; ord_ = [0, 1, 2, 3, 4, 5]; done = t >= lc[-1]
        op = 0.95 + (0.05 * math.sin(t * 5)); draw_croc(img, t, cx, g, z, op, (0,) * 6, [dirt(lc[k], t) for k in ord_], eyes="joy" if done else None, look=-1, foam=2, hop=hop_arc(t, [wi(th, 1, 5)], 0.4, 34))
        hand = pip_hand(img, t, 150, GROUND + 6, 0.58, joy=done, lift=hop_arc(t, [wi(th, 1, 5)], 0.45, 60)); pts = [croc_pt(cx, g, z, tooth_c(False, k)) for k in range(6)]
        tip = clean_target(t, lc, pts); held_brush(img, tip, hand, flipy=True); foam_puffs(img, t, tip[0], tip[1])
        for k in range(6): flee(img, t, lc[k], *pts[k], seed=k)
        for j in range(3):
            st = wi(th, 1, 2 * j); x = (pts[2 * j][0] + pts[2 * j + 1][0]) / 2; badge(img, t, st, x, pts[0][1] + 82, j + 1, (255, 120, 60))
            if st <= t < st + 0.55: d = ImageDraw.Draw(img); p = ease_back(min(1, (t - st) / 0.25)); outlined(d, (180, 760), str(j + 1), font(int(210 * p), True), YEL, stroke=DEEP, sw=16, anchor="mm")
        burst2(img, t, wi(th, 1, 5), "WOOHOO!", 270, 690, PINK, 0.8, 92); confetti(img, t, wi(th, 1, 5), 1.4, 22, 3, 440)
        q = _sm((t - cave_t() + 0.28) / 0.28)
        if q > 0:      # zoom into the mouth
            m = croc_pt(cx, g, z, (400, 570)); k = 1 + 2.6 * q; bw, bh = W / k, H / k; x0 = min(max(0, m[0] - bw / 2), W - bw); y0 = min(max(0, m[1] - bh / 2), H - bh)
            img = img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.BILINEAR)
    else:
        img = cave().copy(); bc = back_clean(); done = t >= bc[-1]
        d = ImageDraw.Draw(img)
        for k, i in enumerate((2, 3, 0, 1)): molar(img, t, *MOL[i], bc[{0: 0, 2: 1, 1: 2, 3: 3}[i]], 170 if i < 2 else 128)
        # Pip stands on the tongue, first left, then right
        turn = _sm((t - bc[1] - 0.12) / 0.4); px = 520 + 40 * turn; side = -1 if turn < 0.5 else 1
        hand = pip_hand(img, t, px, 1240, 0.62, side=side, joy=done, lift=40 * math.sin(math.pi * turn) + hop_arc(t, [bc[-1]], 0.45, 60))
        order = [MOL[0], MOL[2], MOL[1], MOL[3]]; tg = clean_target(t, bc, [(x, y - 50) for x, y in order]); held_brush(img, tg, hand, flipy=side < 0)
        if not done: foam_puffs(img, t, tg[0], tg[1])
        for k in range(4): flee(img, t, bc[k], order[k][0], order[k][1] - 60, seed=k)
        bubbles(img, t, (60, 520, 1020, 1240), 9, 11)
        a = cave_t(); 
        burst2(img, t, a + 0.1, "AHHHH!", 540, 620, WHITE, 1.2, 130, DEEP); burst2(img, t, bc[-1], "ALL CLEAN!", 540, 640, YEL, 1.0, 110, DEEP); twinkles(img, t, bc[-1], (80, 760, 1000, 1080), 12, 1.4, 9)
        if t < a + 0.2: img.alpha_composite(Image.new("RGBA", (W, H), CR_D + (int(220 * (1 - (t - a) / 0.2)),)))
    draw_label(img, t, th); return img

@functools.lru_cache(None)
def split_bg():
    img = Image.new("RGBA", (W, H)); img.paste(vgrad((255, 208, 110), (255, 240, 190), 540, H), (0, 0)); img.paste(vgrad((26, 30, 92), (84, 80, 170), 540, H), (540, 0)); d = ImageDraw.Draw(img)
    stars_field(d, 60, (560, 440, 1070, 900), 4, 5)
    for k, x in enumerate((90, 330)): cloud(d, x, 640 + 70 * k, 0.6)
    d.ellipse([-200, 1120, 540, 1500], fill=(150, 214, 110)); d.rectangle([0, 1240, 539, H], fill=(150, 214, 110)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.ellipse([540, 1120, 1300, 1500], fill=(52, 84, 130)); ld.rectangle([540, 1240, W, H], fill=(52, 84, 130)); img.alpha_composite(lay)
    d.rectangle([532, 0, 548, H], fill=WHITE); return img

def scene_spit(t):
    th = "spit"
    if t < split_t():
        img = room("spit").copy(); sp, sl, sw = wi(th, 0, 3), wi(th, 1, 0), wi(th, 1, 3); lean = _sm((t - wi(th, 0, 0)) / 0.7); mouth_full = t < sp
        ang = 9 * lean if t < line_e(th, 0) + 0.4 else 9 * (1 - _sm((t - sl) / 0.6)); cx, g, z = 720, 1235, 0.80
        oq = 0.05 if mouth_full else (0.7 if t < sp + 1.1 else 0.45); draw_croc(img, t, cx, g, z, oq, (0,) * 6, (0,) * 6, eyes="shut" if sp <= t < sp + 0.7 else ("joy" if t > sl else None), look=-3, foam=3 if mouth_full else 1, ang=ang)
        pip_std(img, t, 170, 1130, 0.62, flip=wave_flip(t, t > sl), joy=t > sl, lean=-6 * lean if t < sl else 0); comp(img, basin(), 0, 900)
        d = ImageDraw.Draw(img); rng = random.Random(4)
        for k in range(26):         # bubbles arc from the mouth into the basin
            st = sp + k * 0.045; q = (t - st) / 0.5
            if 0 < q < 1: x = 600 - (70 + rng.uniform(-60, 60)) * q; y = 850 + 40 * math.sin(math.pi * q) * -1 + 215 * q * q; r = rng.uniform(12, 26); d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=(170, 216, 250), width=3)
        amt = _sm((t - sp - 0.4) / 0.8) * (1 - _sm((t - sw - 0.9) / 0.9))
        for k in range(int(30 * amt)):      # foam swirls round the drain
            q = _sm((t - sw + 0.2) / 1.6); a = k * 0.7 + (t - sp) * 2.0 + max(0, t - sw) ** 2 * 3.5; rr = (0.25 + 0.75 * ((k * 37 % 30) / 30)) * (1 - 0.75 * q); x, y = 540 + 205 * rr * math.cos(a), 1092 + 34 * rr * math.sin(a); r = 13 + (k * 13) % 15; d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=(170, 216, 250), width=3)
        if sw <= t < sw + 1.5:
            for k in range(3): r = 200 - k * 58; a = -t * 420 + k * 90; d.arc([540 - r, 1092 - r * .17, 540 + r, 1092 + r * .17], a, a + 210, fill=(90, 180, 236), width=8)
        bubbles(img, t, (60, 480, 1020, 1060), 16, 6, _sm((t - sl) / 0.6))
        burst2(img, t, sp, "PTOOO!", 290, 700, PIPC, 0.9, 110); burst2(img, t, sl, "SPLISH!", 330, 640, AQUA, 0.8, 110, DEEP); burst2(img, t, sw, "SWIRL!", 360, 760, LAV, 0.9, 96, DEEP)
    elif t < germ_t():
        img = split_bg().copy(); m, n = wi(th, 2, 0), wi(th, 2, 1); d = ImageDraw.Draw(img); r = 78 * min(1.1, max(0, pop_in(t, m, 0.4)))
        if r > 5: glows(img, [(270, 540, 190, (255, 250, 200), 120)]); d = ImageDraw.Draw(img); sun(d, 270, 540, r, (255, 170, 40)); outlined(d, (270, 740), "MORNING", font(74, True), YEL, stroke=DEEP, sw=9, anchor="mm")
        r = 88 * min(1.1, max(0, pop_in(t, n, 0.4)))
        if r > 5: 
            glows(img, [(810, 540, 190, (255, 250, 220), 90)]); mo = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); md = ImageDraw.Draw(mo); md.ellipse([110 - r, 110 - r, 110 + r, 110 + r], fill=(255, 244, 190)); md.ellipse([110 - r * 1.5, 110 - r * 1.3, 110 + r * .5, 110 + r * .7], fill=(0, 0, 0, 0)); comp(img, mo, 700, 430); d = ImageDraw.Draw(img); outlined(d, (810, 740), "NIGHT", font(74, True), LAV, stroke=DEEP, sw=9, anchor="mm")
        for x, col, act in ((230, RED, m), (770, BLUE, n)):
            hd = pip_hand(img, t + x, x - 70, GROUND + 6, 0.52, joy=True, lift=hop_arc(t, [act], 0.45, 60)); draw_croc(img, t, x + 135, GROUND + 6, 0.40, 0.6, look=-2, eyes="joy", foam=2); c = croc_pt(x + 135, GROUND + 6, 0.40, (290, 520)); a = t * 15; tp = (c[0] + 16 * math.cos(a), c[1] + 10 * math.sin(a)); held_brush(img, tp, (hd[0] - 6, hd[1]), col); foam_puffs(img, t, tp[0], tp[1], 0.5)
    else:
        img = room("spit").copy(); g0 = germ_t(); go = wi(th, 3, 4); q = _sm((t - go + 0.1) / 1.0); draw_croc(img, t, 540, GROUND + 6, 0.84, 0.35, eyes="joy", hop=hop_arc(t, [wi(th, 3, 0), go], 0.4, 30))
        hand = pip_hand(img, t, 170, GROUND + 6, 0.60, joy=True); held_brush(img, (300, 780 + 20 * math.sin(t * 9)), hand)
        draw_bunny(img, t, 925, GROUND + 6, 0.62, arms="up" if int(t * 3) % 2 else "down", hop=hop_arc(t, [go], 0.4, 40))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); r = 400 * min(1.05, ease_back(min(1, (t - g0) / 0.5))) + 8 * math.sin(t * 6)
        ld.ellipse([540 - r, 850 - r, 540 + r, 850 + r], fill=(190, 240, 255, 60), outline=(255, 255, 255, 230), width=10); img.alpha_composite(lay); d = ImageDraw.Draw(img)
        for k in range(6):         # sugar bugs bounce off the clean shield and leave with their suitcases
            a = math.radians((205, 235, 262, 288, 312, 338)[k]); rr = r + 45 + 260 * (1 - _sm((t - g0) / 0.7)) * 0.4 + 700 * q; x, y = 540 + rr * math.cos(a), 850 + rr * math.sin(a) * 0.86 + 8 * math.sin(t * 9 + k)
            if y > 420: bug(d, 1, x, y, 42, (LIME, (232, 176, 40), (240, 150, 190))[k % 3], True, t * 6 + k); d.rounded_rectangle([x + 28, y + 22, x + 74, y + 56], 7, fill=BROWN); d.arc([x + 40, y + 10, x + 62, y + 34], 180, 360, fill=BROWN, width=5)
        burst2(img, t, go, "BYE BYE, BUGS!", 540, 600, YEL, 1.2, 96, DEEP); twinkles(img, t, go, (260, 640, 820, 1000), 12, 1.6, 8)
    draw_label(img, t, th); return img

def scene_outro(t):
    img = room("outro").copy(); end_t = 20 * BAR; sm, gn = wi("outro", 1, 2), wi("outro", 1, 5); bubbles(img, t, (40, 480, 1040, 1230), 10, 9)
    hops = [wi("outro", 0, 0), wi("outro", 0, 3), sm, end_t + 0.2]; sleepy = t >= gn and t < end_t
    draw_croc(img, t, 600, GROUND - 20, 0.74, 0.12 if t >= sm else 0.6, eyes="shut" if sleepy else "joy", hop=hop_arc(t, hops, 0.38, 24))
    draw_bunny(img, t, 930, GROUND + 6, 0.66, arms="up" if int(t * 3) % 2 == 0 and not sleepy else "down", hop=hop_arc(t, hops, 0.38, 36), eyes_closed=sleepy)
    if t < end_t:
        hand = pip_hand(img, t, 200, GROUND + 6, 0.66, joy=not sleepy, lift=hop_arc(t, hops, 0.4, 46)); held_brush(img, (330, 760 + 18 * math.sin(t * 8)), hand)
    else: pip_std(img, t, 200, GROUND + 6, 0.66, flip=wave_flip(t), joy=True, lift=hop_arc(t, hops, 0.4, 46))
    draw_chick(img, t, 390, GROUND + 26, 0.52, wing=int(t * 4) % 2 == 0, hop=hop_arc(t, [h + E for h in hops], 0.35, 30), eyes_closed=sleepy); d = ImageDraw.Draw(img)
    if sm <= t < sm + 1.6: twinkles(img, t, sm, (430, 780, 780, 940), 14, 1.6, 2); burst2(img, t, sm + 0.1, "TING!", 800, 760, YEL, 0.8, 100, DEEP)
    q0 = wi("outro", 0, 0)
    if q0 <= t < sm:              # 2-minute timer
        p = min(1.08, pop_in(t, q0, 0.35)); r = 105 * p; x, y = 160, 590; f_ = min(1, (t - q0) / max(0.1, line_e("outro", 0) - q0)); d.ellipse([x - r - 12, y - r - 12, x + r + 12, y + r + 12], fill=WHITE); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 224, 150)); d.pieslice([x - r, y - r, x + r, y + r], -90, -90 + 360 * f_, fill=(255, 140, 80)); d.ellipse([x - r * .7, y - r * .7, x + r * .7, y + r * .7], fill=WHITE); m = int(round(120 * f_)); outlined(d, (x, y + 2), f"{m // 60}:{m % 60:02d}", font(max(8, int(64 * p)), True), YEL, stroke=DEEP, sw=7, anchor="mm")
    if sleepy:
        img.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 80, int(70 * _sm((t - gn) / 0.5))))); d = ImageDraw.Draw(img)
        for k in range(3): outlined(d, (790 + k * 46, 620 - k * 60 - 12 * math.sin(t * 3 + k)), "z", font(62 + k * 16, True), WHITE, stroke=DEEP, sw=7, anchor="mm")
    if t < end_t:
        q = ease_back(min(1, max(0, (t - outro_t()) / 0.4))); s1 = "2 MINUTES!" if t < line_t("outro", 1) - 0.1 else "SPARKLY SMILE!"
        outlined(d, (540, 100), s1, fit_font(d, s1, int(112 * (0.6 + 0.4 * q)), 1000), YEL, stroke=DEEP, sw=13, anchor="mm"); s2 = "Morning and night!"; outlined(d, (540, 200), s2, fit_font(d, s2, 60, 960), WHITE, stroke=DEEP, sw=8, anchor="mm"); draw_strip(img, t, True)
    else:
        s2 = 0.6 + 0.4 * ease_back(min(1, (t - end_t) / 0.4)); outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm"); outlined(d, (540, 330), "Happy brushing!", font(int(84 * s2), True), AQUA, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.4, 26, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "paste": scene_paste, "top": scene_top, "low": scene_low, "spit": scene_spit, "outro": scene_outro}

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
