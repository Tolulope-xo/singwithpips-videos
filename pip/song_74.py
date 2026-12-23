"""Sing with Pip #74 — "Over, Under! Fly with Pip!" — original Christmas-sleigh SING-ALONG about position words.
Pip, Bunny and Chicky hop into a magic sleigh with little white wings and fly OVER the rooftops (sunset village), UNDER a bridge,
lanterns and branches (teal river evening), THROUGH a cloud tunnel and three snowflake hoops (pink sky), AROUND the Christmas tree
and the moon (town square night), then land at home. Action song: arms up, duck down, push through, spin round.
NEW WHERE IS PIP? strip: 4 tiles with a present + mini sleigh showing over / under / through / around.
Original rhyme, original tune (Eb major, 72 BPM "galloping sleigh orchestra": pizzicato strings, temple-block clip-clop, French horn
swells, celesta). Chords per line Eb-Bb | Cm-Gm | Ab-Eb | Fm-Bb. Pip's sprite is identical to video #1.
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

THEMES = ["over", "under", "through", "around"]
TCOL = {"over": (255, 128, 70), "under": (40, 190, 180), "through": (255, 110, 180), "around": (120, 130, 255)}
AQUA = (110, 225, 235)

N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (Eb major; line chords Eb-Bb | Cm-Gm | Ab-Eb | Fm-Bb)
M1 = ["Bb5", "G5", "Eb5", "G5", "F5", "D5", "F5"]
M2 = ["C5", "Eb5", "G5", "C6", "Bb5", "G5", "D5"]
M3 = ["C6", "Ab5", "Eb5", "Ab5", "G5", "Eb5", "Bb5"]
M4 = ["Ab5", "F5", "C5", "F5", "D5", "F5", "Bb5"]
MO1 = ["C6", "Ab5", "C6", "Ab5", "G5", "Bb5", "G5"]
MO2 = ["F5", "Ab5", "C6", "Ab5", "F5", "D5", "Eb5"]
VERSES = [
    ("over", ["Hop in-side the shin-y sleigh,", "O-ver roof-tops, up, a-way!", "O-ver chim-neys, o-ver trees,", "Wave your arms and feel the breeze!"]),
    ("under", ["Down, down, down, we're fly-ing low,", "Un-der bridg-es, here we go!", "Un-der lan-terns, gold and red,", "Un-der branch-es, mind your head!"]),
    ("through", ["Fluf-fy tun-nel, soft and white,", "Through the cloud and hold on tight!", "Through the snow-flakes, one, two, three,", "Peek-a-boo! Can you see me?"]),
    ("around", ["Round the Christ-mas tree we fly,", "Round and round and way up high!", "Round the moon so big and bright,", "Ring the bells on Christ-mas night!"]),
]
OUTRO = ["O-ver, un-der, through, a-round,", "Now we're safe-ly on the ground!"]
TITLE_WORDS = ["Over,", "under!", "Fly", "with", "Pip!"]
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


SCENES = [("intro", 0, 2), ("over", 2, 6), ("under", 6, 10), ("through", 10, 14), ("around", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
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
def pan_t(): return line_t("around", 2) - 0.45          # camera pans from the tree up to the moon
def flake_times(): return [wi("through", 2, k) + 0.12 for k in (3, 4, 5)]
def cave_t(): return wi("through", 1, 0) - 0.05
def land_t(): return wi("outro", 1, 5)

def sfx_events():
    ev = [(0.02, ("whoosh", 0)), (0.05, ("whip", 0)), (0.3, ("bells", 0))]
    for k, th in enumerate(THEMES): ev += [(verse_t(th) + 0.02, ("whoosh", k + 1))]
    ev += [(wi("over", 0, 0), ("up", 0)), (wi("over", 0, 2), ("land", 0)), (wi("over", 1, 0), ("whip", 1)), (wi("over", 1, 2), ("up", 1)), (wi("over", 1, 3), ("bells", 1)),
           (wi("over", 2, 1), ("up", 2)), (wi("over", 2, 3), ("up", 3)), (wi("over", 3, 0), ("tada", 0)), (wi("over", 3, 3), ("wind", 0))]
    ev += [(wi("under", 0, k), ("down", k)) for k in range(3)] + [(wi("under", 1, 1), ("wind", 1)), (wi("under", 2, 2), ("ding", 0)), (wi("under", 2, 4), ("ding", 2)), (wi("under", 3, 2), ("down", 1)), (wi("under", 3, 4), ("land", 1))]
    ev += [(wi("through", 0, 0), ("ding", 1)), (cave_t(), ("wind", 2)), (wi("through", 1, 3), ("wind", 3))] + [(s, ("ding", j + 1)) for j, s in enumerate(flake_times())]
    ev += [(wi("through", 3, 0), ("whoosh", 6)), (wi("through", 3, 0) + 0.45, ("tada", 1))]
    ev += [(wi("around", 0, 0), ("spin", 0)), (wi("around", 1, 0), ("spin", 1)), (wi("around", 1, 2), ("spin", 2)), (wi("around", 1, 5), ("up", 3)), (wi("around", 2, 0), ("spin", 3))]
    ev += [(wi("around", 3, k), ("dong", k)) for k in (0, 2, 4, 5)] + [(wi("around", 3, 2), ("bells", 2))]
    ev += [(wi("outro", 0, 0), ("up", 0)), (wi("outro", 0, 1), ("down", 1)), (wi("outro", 0, 2), ("whoosh", 7)), (wi("outro", 0, 3), ("spin", 1)), (land_t(), ("land", 2)), (land_t() + 0.1, ("tada", 2))]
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
    def noise(d, lo, hi, seed=0):
        m = int(d * SR); X = np.fft.rfft(np.random.default_rng(seed).standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR)
        X *= np.exp(-np.maximum(0, lo - f) / (lo * 0.2)) * np.exp(-np.maximum(0, f - hi) / (hi * 0.2))
        y = np.fft.irfft(X, m); return y / (np.abs(y).max() + 1e-9)
    @functools.lru_cache(None)
    def pizz(m, d=0.45):          # plucked section: 3 slightly detuned strings
        t = T(d); y = 0
        for c in (-0.004, 0, 0.005):
            f = midi_f(m) * (1 + c); y = y + sum(np.sin(2 * np.pi * f * k * t + c * 900 * k) * np.exp(-t * (6 + 3.2 * k)) / k ** 1.15 for k in range(1, 8))
        return y / 3 * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def strings(m, d, bright=1.0):       # bowed ensemble
        t = T(d); y = 0
        for c, vr in ((-0.004, 5.1), (0.0, 5.6), (0.0045, 6.0)):
            ph = 2 * np.pi * np.cumsum(midi_f(m) * (1 + c) * (1 + 0.003 * np.sin(2 * np.pi * vr * t))) / SR
            y = y + sum(np.sin(k * ph) / k ** (1.9 - 0.4 * bright) for k in range(1, 8))
        return y / 3 * np.minimum(1, t / min(0.12, d * 0.3)) * np.clip((d - t) / min(0.12, d * 0.4), 0, 1)
    @functools.lru_cache(None)
    def horn(m, d):              # French horn swell
        t = T(d); ph = 2 * np.pi * np.cumsum(midi_f(m) * (1 + 0.002 * np.sin(2 * np.pi * 4.6 * t))) / SR; sw = np.sin(np.pi * np.minimum(1, t / d)) ** 0.7
        return (np.sin(ph) + 0.55 * sw * np.sin(2 * ph) + 0.28 * sw ** 2 * np.sin(3 * ph) + 0.12 * sw ** 3 * np.sin(4 * ph)) * sw
    @functools.lru_cache(None)
    def cel(m, d=0.9):           # celesta
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 14)) * np.exp(-t * 4.8) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def bellhit(m, d=2.2):       # big church-ish bell
        t = T(d); f = midi_f(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dc) for r, a, dc in ((0.5, .5, 1.2), (1, 1, 1.6), (1.19, .5, 2.2), (1.5, .35, 2.6), (2, .5, 3), (2.74, .25, 4.5))) * np.minimum(1, t / 0.003)
    @functools.lru_cache(None)
    def block(hi):
        t = T(0.1); f = 1050 if hi else 760; return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.4 * t)) * np.exp(-t * 48)
    @functools.lru_cache(None)
    def jingle(k):
        t = T(0.16); return (noise(0.16, 6500, 13000, 60 + k % 3) * 0.7 + 0.3 * np.sin(2 * np.pi * (7100 + 400 * (k % 3)) * t)) * np.exp(-t * 24)
    @functools.lru_cache(None)
    def timp(m, d=0.6):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(midi_f(m) * (1 + 0.25 * np.exp(-t * 40))) / SR) * np.exp(-t * 6)
    def slide(d, f0, f1):
        t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    CH = {"Eb": (63, 67, 70), "Bb": (62, 65, 70), "Cm": (63, 67, 72), "Gm": (62, 67, 70), "Ab": (63, 68, 72), "Fm": (65, 68, 72)}
    ROOT = {"Eb": 39, "Bb": 46, "Cm": 48, "Gm": 43, "Ab": 44, "Fm": 41}
    bars = [["Eb", "Ab"], ["Fm", "Bb"]] + [["Eb", "Bb"], ["Cm", "Gm"], ["Ab", "Eb"], ["Fm", "Bb"]] * 4 + [["Ab", "Eb"], ["Fm", "Bb"], ["Eb"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; th = bar_theme(b); role = (b - 2) % 4 if th else None
        if b == 20:
            for j, m in enumerate((51, 58, 63, 67, 70)): add(strings(m, 2.4), t0, 0.03)
            add(timp(39, 1.0), t0, 0.3); add(horn(58, 2.2), t0, 0.05)
            for j, m in enumerate((75, 79, 82, 87, 91)): add(cel(m, 1.4), t0 + 0.25 + j * 0.13, 0.06)
            continue
        half = BAR / 2; float_ = th == "through"; swirl = th == "around"
        for ci, ch in enumerate(chs):
            cv, r = CH[ch], ROOT[ch]; h0 = t0 + ci * half
            for m in cv: add(strings(m if not float_ else m + 12, half * 1.04, 0.6), h0, 0.014 if not float_ else 0.017)
            add(horn(cv[1] - 12, half), h0, 0.045 if role in (1, 3) else 0.025)
            for k in range(2):
                st = h0 + k * Q
                add(pizz(r + (0, 7)[k], 0.7), st, 0.30); add(timp(r, 0.4), st, 0.10 if k == 0 else 0.0)
                if float_:                  # airy celesta triplets, no gallop
                    for j in range(3): add(cel(cv[(j + k) % 3] + 24), st + j * Q / 3, 0.036)
                else:                       # gallop: long - short short
                    for off, g in ((0, 0.055), (0.5, 0.04), (0.75, 0.045)):
                        for m in cv[:2] if off else cv: add(pizz(m, 0.3), st + off * Q, g)
                        add(block(off == 0), st + off * Q, 0.055 if off == 0 else 0.035)
                if swirl:
                    for j in range(4): add(strings(cv[(j + 2 * k) % 3] + 12 + (12 if j == 2 else 0), S16 * 1.1, 1.0), st + j * S16, 0.022)
                if th == "under":
                    add(strings(r + 12, Q * 0.4), st + Q * 0.5, 0.05)
                for j in range(4): add(jingle(j + k), st + j * S16, (0.05, 0.016, 0.034, 0.02)[j] * (0.6 if float_ else 1))
        if role in (1, 3) or b in (1, 18):
            cv = CH[chs[-1]]
            for j, m in enumerate((cv[0], cv[1], cv[2], cv[0] + 12) if role != 3 else (cv[2] + 12, cv[1] + 12, cv[2], cv[1])): add(cel(m + 12), t0 + 3 * Q + j * S16, 0.06)
    for k, m in enumerate(("Eb5", "G5", "Bb5", "C6", "Eb6")): add(cel(N[m] + 12), TITLE_T[k] + 0.02, 0.07)
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(0.6); add(noise(0.6, 350, 3200, 20 + a) * np.sin(np.pi * t / 0.6) ** 2, st, 0.13 if a == 0 else 0.08)
        elif kind == "whip": t = T(0.12); add(noise(0.12, 1500, 9000, 33) * np.exp(-t * 60), st, 0.18)
        elif kind == "wind": t = T(1.4); add(noise(1.4, 300, 1500, 40 + a) * np.sin(np.pi * t / 1.4) ** 2 * (0.8 + 0.2 * np.sin(2 * np.pi * 2.2 * t)), st, 0.08)
        elif kind == "bells": [add(jingle(j), st + j * 0.07, 0.10 * (1 - j / 12)) for j in range(10)]
        elif kind == "up": add(slide(0.45, 380 + 40 * a, 1100 + 80 * a), st, 0.045)
        elif kind == "down": add(slide(0.32, 900 - 130 * a, 420 - 70 * a), st, 0.05)
        elif kind == "spin": t = T(0.9); f = 700 + 240 * np.sin(2 * np.pi * 2.2 * t); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.9), st, 0.035)
        elif kind == "land": add(timp(36, 0.5), st, 0.3); t = T(0.3); add(noise(0.3, 1200, 6000, 44) * np.exp(-t * 14), st, 0.07)
        elif kind == "ding": add(cel(N["Bb6"] + (0, 2, 5, 7)[a % 4], 1.0), st, 0.06)
        elif kind == "dong": add(bellhit(N["Eb5"] + (0, 0, 4, 0, 7, 12)[a % 6]), st, 0.075)
        elif kind == "tada":
            for j, m in enumerate((75, 79, 82, 87, 91)): add(cel(m, 1.2), st + j * 0.055, 0.05)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]): add(cel(N[m], 0.8), L["syl"][k], 0.16)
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




# ---------------------------------------------------------------- the magic sleigh (side view, facing right, original design)
SL_R, SL_D, SL_L, SL_G = (226, 52, 66), (164, 28, 52), (255, 104, 104), (255, 200, 70)
LW, LH = 1180, 1040          # layer size; sleigh-local (0, 0) sits at (OX, OY)
OX, OY = 170, 230
def _hull(): return bez((95, 300), (110, 470), (190, 500), (300, 500)) + bez((300, 500), (480, 505), (600, 500), (680, 440)) + bez((680, 440), (740, 390), (790, 360), (800, 300)) + \
        bez((800, 300), (830, 420), (800, 600), (660, 645)) + bez((660, 645), (480, 660), (330, 660), (220, 640)) + bez((220, 640), (100, 600), (50, 440), (60, 310))
@functools.lru_cache(None)
def sleigh_back():
    def f(d, s):
        o = lambda pts: [(x + OX, y + OY) for x, y in pts]
        poly(d, s, o([(75, 320), (160, 420), (700, 420), (690, 560), (180, 560)]), fill=SL_D)
        d.rounded_rectangle([(110 + OX) * s, (385 + OY) * s, (300 + OX) * s, (520 + OY) * s], int(40 * s), fill=(250, 226, 180))
    return aa_layer((LW, LH), f)
@functools.lru_cache(None)
def sleigh_front():
    def f(d, s):
        def cap(pts, col, w):
            pts = [(x + OX, y + OY) for x, y in pts]; line(d, s, pts, col, w)
            for x, y in pts: ell(d, s, (x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)
        for x in (230, 430, 620): cap([(x, 640), (x - 14, 706)], (214, 150, 40), 16)
        cap([(90, 700), (640, 712)] + bez((640, 712), (780, 712), (860, 640), (820, 570)) + bez((820, 570), (800, 530), (750, 550), (766, 590)), SL_G, 20)
        h = [(x + OX, y + OY) for x, y in _hull()]; poly(d, s, h, fill=SL_R)
        cap(bez((118, 560), (230, 640), (560, 650), (700, 590)), SL_D, 14)
        cap(bez((78, 304), (100, 480), (190, 506), (300, 506)) + bez((300, 506), (480, 512), (600, 506), (680, 446)) + bez((680, 446), (740, 396), (786, 366), (798, 300)), SL_G, 20)
        for x, y, r in ((78, 292, 26), (800, 288, 30)): ell(d, s, (x - r + OX, y - r + OY, x + r + OX, y + r + OY), fill=SL_G); ell(d, s, (x - r * .45 + OX, y - r * .45 + OY, x + r * .45 + OX, y + r * .45 + OY), fill=(255, 240, 180))
        for x, y in ((250, 575), (560, 580), (660, 545)): poly(d, s, [(p[0] + OX, p[1] + OY) for p in star_pts(x, y, 26)], fill=(255, 226, 130))
    return aa_layer((LW, LH), f)
@functools.lru_cache(None)
def wing_img():
    def f(d, s):
        for k, (L, a) in enumerate(((230, 28), (215, 8), (185, -12), (140, -32))):
            th = math.radians(180 + a); c = (WHITE, (238, 244, 255), WHITE, (238, 244, 255))[k]
            for j in range(12):
                q = j / 11; x, y = 250 + L * q * math.cos(th), 130 + L * q * math.sin(th) * -1; r = 34 * (1 - 0.45 * q); ell(d, s, (x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(200, 216, 246))
            for j in range(12):
                q = j / 11; x, y = 250 + L * q * math.cos(th), 130 + L * q * math.sin(th) * -1; r = 34 * (1 - 0.45 * q); ell(d, s, (x - r, y - r, x + r, y + r), fill=c)
    return aa_layer((300, 270), f)

def draw_sleigh(img, t, x, y, k=0.8, ang=0.0, flip=False, duck=0.0, arms=False, joy=False, pip=(0, 0), crew=True, mouth=None, flap=1.0, pip_in=True):
    """x, y = screen point of the sleigh's middle (local 430, 480). ang > 0 = nose up. pip = offset of Pip while he hops in."""
    lay = sleigh_back().copy(); lo = last_onset(t); sing = mouth if mouth is not None else (lo is not None and t - lo < 0.16); bt = beat_info(t)[0]; b = 7 * abs(math.sin(math.pi * bt)); dk = 95 * duck
    up = arms and int(t * 5) % 2 == 0; blink = (t % 3.7) < 0.12
    if crew:
        bs = bunny_scaled("up" if arms else "down", 0.86, duck > 0.6 or blink); comp(lay, bs, OX + 205 - bs.width / 2, OY + 600 - bs.height + b + dk * 0.8)
        cs = chick_scaled(arms or int(t * 4) % 2 == 0, 0.86, duck > 0.6); comp(lay, cs, OX + 640 - cs.width / 2, OY + 540 - cs.height + 7 - b + dk * 0.75)
    if pip_in: paste_rot(lay, pip_sprite((125 if up else 95) if arms else (30 if int(bt * 2) % 2 else 8), sing, blink, joy, 1.0), OX + 430 + pip[0], OY + 640 + dk + pip[1] - b, 3 * math.sin(math.pi * bt), 0.88)
    if pip == (0, 0): lay.paste((0, 0, 0, 0), (0, OY + 585, LW, LH))      # riders never poke out below the hull
    lay.alpha_composite(sleigh_front())
    w = wing_img(); fl = math.sin(t * 9) * flap; w = w.rotate(-20 * fl + 14, resample=Image.BICUBIC, center=(250, 130)).resize((246, 221), Image.LANCZOS); comp(lay, w, OX + 420 - 205, OY + 592 - 107)
    if flip: lay = lay.transpose(Image.FLIP_LEFT_RIGHT); ang = -ang
    lay = lay.resize((max(1, int(LW * k)), max(1, int(LH * k))), Image.BILINEAR if k > 0.55 else Image.LANCZOS)
    cx, cy = (OX + 430) * k, (OY + 480) * k
    if flip: cx = LW * k - cx
    if abs(ang) > 0.2: lay = lay.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    comp(img, lay, x - cx, y - cy)

def trail(img, t, x, y, n=22, L=520, k=1.0, dirn=-1, seed=2, slope=0.0):
    """golden star dust behind the sleigh."""
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for j in range(n):
        off, sp, yy = rng.random(), rng.uniform(0.5, 0.9), rng.uniform(-60, 60); q = (off + t * sp) % 1; px = x + dirn * L * q; py = y + yy * (0.4 + q) * k + slope * L * q
        r = (6 + 15 * rng.random()) * k * (1 - q) * (0.7 + 0.3 * math.sin(t * 9 + j))
        if r > 1.5: sparkle4(d, px, py, r, ((255, 224, 110), WHITE, (255, 190, 210))[j % 3])

# ---------------------------------------------------------------- backgrounds: gradient sky + scrolling tiles (parallax)
def tile(draw_fn, ss=1, w=W, h=H):
    """horizontally wrapping layer: draw_fn(d, dx) is called for dx = -w, 0, w."""
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for ph in (0, 1):          # base rectangles first, so items may cross the seam
        for dx in (-w, 0, w): draw_fn(d, dx, ph)
    return img
def scroll_paste(img, spr, off):
    w = spr.width; o = int(off % w); img.alpha_composite(spr.crop((o, 0, min(w, o + W), spr.height)), (0, 0))
    if w - o < W: img.alpha_composite(spr.crop((0, 0, W - (w - o), spr.height)), (w - o, 0))
def pine(d, x, base, s, col=(44, 118, 104), snow=(240, 248, 255)):
    d.rectangle([x - 12 * s, base - 40 * s, x + 12 * s, base], fill=(120, 80, 60))
    for k in range(3):
        y = base - 30 * s - k * 78 * s; w = (112 - k * 26) * s; d.polygon([(x - w, y), (x + w, y), (x, y - 130 * s)], fill=col); d.polygon([(x - w * .42, y - 82 * s), (x + w * .42, y - 82 * s), (x, y - 130 * s)], fill=snow)
@functools.lru_cache(None)
def sky(th):
    c = {"intro": ((58, 26, 110), (190, 80, 160)), "over": ((250, 130, 110), (255, 214, 150)), "under": ((14, 74, 104), (60, 178, 178)), "through": ((255, 170, 205), (206, 214, 255)), "around": ((16, 18, 70), (62, 60, 150)), "outro": ((40, 52, 140), (210, 150, 210))}[th]
    img = vgrad(*c, h=1300).convert("RGBA"); full = Image.new("RGBA", (W, H), c[1] + (255,)); full.paste(img, (0, 0)); d = ImageDraw.Draw(full)
    if th in ("intro", "around", "outro"): stars_field(d, 110, (0, 380, W, 1150), 5, 4)
    if th == "under": stars_field(d, 50, (0, 380, W, 800), 6, 3)
    if th == "over": glows(full, [(800, 980, 420, (255, 244, 190), 150)]); ImageDraw.Draw(full).ellipse([690, 860, 910, 1080], fill=(255, 238, 170))
    return full
@functools.lru_cache(None)
def far(th):
    def f(d, dx, ph):
        if th == "over":
            if not ph: d.rectangle([dx, 1240, dx + W, H], fill=(214, 120, 150)); return
            for x, y, r in ((120, 1010, 300), (560, 1060, 340), (960, 1000, 280)): d.polygon([(dx + x - r * 1.35, 1260), (dx + x, y - 110), (dx + x + r * 1.35, 1260)], fill=(214, 120, 150)); d.polygon([(dx + x - r * .28, y - 110 + 370 * .21), (dx + x, y - 110), (dx + x + r * .28, y - 110 + 370 * .21)], fill=(255, 226, 226))
        elif th == "under":
            if not ph: return
            for k in range(12): pine(d, dx + 45 + k * 90, 1120 + 20 * (k % 3), 0.8 + 0.25 * (k % 3), (24, 104, 116), (150, 214, 220))
            d.rectangle([dx, 1110, dx + W, H], fill=(24, 104, 116))
        elif th == "through":
            for x, y, s in ((120, 520, 1.0), (520, 640, 0.8), (880, 500, 1.1), (300, 1000, 1.2), (780, 1060, 1.3)): cloud(d, dx + x, y, s, (255, 226, 240))
    return tile(f)
@functools.lru_cache(None)
def near(th):
    def f(d, dx, ph):
        if th == "over":
            if not ph: d.rectangle([dx, 1220, dx + W, H], fill=(255, 246, 250)); return
            for x, r in ((100, 260), (520, 330), (900, 280)): d.ellipse([dx + x - r, 1185, dx + x + r, 1400], fill=(255, 246, 250))
            for x, y, r in ((200, 1560, 180), (720, 1680, 240), (1000, 1500, 130)): d.ellipse([dx + x - r, y, dx + x + r, y + 40], fill=(244, 220, 236))
        elif th == "under":      # icy river
            if not ph: d.rectangle([dx, 1190, dx + W, H], fill=(120, 214, 226)); d.rectangle([dx, 1180, dx + W, 1206], fill=(236, 252, 255)); return
            for k in range(16): x, y = (k * 311) % W, 1230 + (k * 97) % 640; d.rounded_rectangle([dx + x, y, dx + x + 150, y + 12], 6, fill=(190, 242, 246))
        elif th == "through":
            if not ph: d.rectangle([dx, 1370, dx + W, H], fill=WHITE)
            for k in range(9 if not ph else 0): x = 60 + k * 120; r = 120 + 30 * (k % 3); d.ellipse([dx + x - r, 1230 + 20 * (k % 2), dx + x + r, 1230 + 20 * (k % 2) + 2 * r], fill=WHITE)
            if ph:
                for x, y, r in ((160, 1560, 150), (560, 1660, 210), (930, 1540, 130), (300, 1780, 170), (860, 1800, 190)): d.ellipse([dx + x - r, y, dx + x + r, y + r * .5], fill=(238, 230, 252))
    return tile(f)

def snowfall(img, t, n=40, wind=-60, seed=9, box=(400, 1900), a=230):
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        r = rng.uniform(3, 9); x = (rng.uniform(0, W) + wind * t * (0.5 + r / 9) + 14 * math.sin(t + k)) % W; y = box[0] + (rng.uniform(0, 2000) + t * (60 + 12 * r)) % (box[1] - box[0]); d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)

# ---------------------------------------------------------------- scenery pieces
@functools.lru_cache(None)
def house_img(v):
    """snowy cottage, 380 x 900; roof ridge at y 60, chimney on top at y 0-80; base runs on below."""
    wall, door = (((250, 200, 130), (90, 150, 200)), ((240, 150, 140), (110, 90, 170)), ((160, 200, 230), (220, 90, 100)))[v]
    def f(d, s):
        d.rectangle([250 * s, 20 * s, 306 * s, 170 * s], fill=(176, 92, 84)); d.rounded_rectangle([238 * s, 0, 318 * s, 34 * s], int(14 * s), fill=WHITE)
        d.rectangle([50 * s, 200 * s, 330 * s, 420 * s], fill=wall); poly(d, s, [(0, 236), (190, 50), (380, 236)], fill=(190, 80, 90)); poly(d, s, [(0, 236), (190, 50), (380, 236), (330, 236), (190, 130), (50, 236)], fill=WHITE)
        for k in range(6): ell(d, s, (k * 66, 214, k * 66 + 50, 254), fill=WHITE)
        for x in (90, 222): d.rounded_rectangle([x * s, 276 * s, (x + 72) * s, 350 * s], int(10 * s), fill=(255, 238, 140), outline=WHITE, width=int(7 * s)); line(d, s, [(x + 36, 278), (x + 36, 348)], WHITE, 6)
        ell(d, s, (156, 150, 224, 214), fill=(255, 238, 140)); ell(d, s, (30, 392, 350, 470), fill=(255, 246, 250))
    return aa_layer((380, 440), f)
@functools.lru_cache(None)
def pine_img():
    def f(d, s): pine(d, 150 * s, 440 * s, 1.25 * s)
    return aa_layer((300, 440), f)
@functools.lru_cache(None)
def bridge_img():
    """stone bridge, 1100 x 860: deck on top, one big arch to fly under."""
    def f(d, s):
        c, c2 = (150, 160, 190), (124, 134, 168)
        d.rounded_rectangle([0, 40 * s, 1100 * s, 860 * s], int(30 * s), fill=c)
        for r in range(12):
            for q in range(10):
                if (r * 7 + q * 3) % 4 == 0: x = q * 118 - (r % 2) * 50; d.rounded_rectangle([x * s, (60 + r * 66) * s, (x + 96) * s, (110 + r * 66) * s], int(14 * s), fill=c2)
        d.ellipse([110 * s, 190 * s, 990 * s, 1200 * s], fill=c2); big = [150 * s, 226 * s, 950 * s, 1200 * s]; d.ellipse(big, fill=(0, 0, 0, 0))
        d.rounded_rectangle([-20 * s, 20 * s, 1120 * s, 84 * s], int(30 * s), fill=WHITE)
        for k in range(12): ell(d, s, (k * 100 - 30, 50, k * 100 + 50, 112), fill=WHITE)
    return aa_layer((1100, 860), f)
@functools.lru_cache(None)
def lantern_img(col, lit):
    c = {"gold": (255, 196, 50), "red": (240, 56, 66)}[col]; c = c if lit else blend(c, (70, 80, 110), 0.45)
    def f(d, s):
        line(d, s, [(80, 0), (80, 40)], (60, 50, 80), 8); ell(d, s, (8, 44, 152, 184), fill=c)
        for w in (46, 20): d.arc([(80 - w) * s, 44 * s, (80 + w) * s, 184 * s], 0, 360, fill=darker(c, 40), width=int(5 * s))
        for y in (34, 176): d.rounded_rectangle([44 * s, y * s, 116 * s, (y + 20) * s], int(8 * s), fill=(90, 60, 70))
        for k in (-1, 0, 1): line(d, s, [(80 + k * 14, 196), (80 + k * 18, 234)], c, 7)
        if lit: ell(d, s, (44, 70, 84, 124), fill=lighter(c, 90))
    return aa_layer((160, 240), f)
@functools.lru_cache(None)
def branch_img():
    """a snowy pine branch reaching down from above, 620 x 330."""
    def f(d, s):
        p = bez((620, 20), (420, 60), (220, 100), (40, 190), 14)
        line(d, s, p, (120, 80, 60), 26)
        for k, (x, y) in enumerate(p):
            L = 60 + 90 * math.sin(math.pi * min(1, k / 11))
            for a in (60, 80, 100, 122): r = math.radians(a); line(d, s, [(x, y), (x + L * math.cos(r), y + L * math.sin(r))], ((34, 120, 96), (52, 150, 110))[a // 20 % 2], 15)
        for k, (x, y) in enumerate(p): ell(d, s, (x - 34, y - 34, x + 34, y + 14), fill=WHITE)
    return aa_layer((620, 330), f)

HW, HH = 420, 860
@functools.lru_cache(None)
def hoop_img(kind, part):
    """a ring to fly THROUGH: part 0 = far (right) half, 1 = near (left) half, 2 = both."""
    cx, cy, rx, ry = HW / 2, HH / 2, 120, 350
    def f(d, s):
        if kind == "cloud":
            for c, g, e in (((222, 214, 244), 74, 10), (WHITE, 66, 0)):
                for k in range(26): a = k * 2 * math.pi / 26; r = g + 12 * (k % 3); x, y = cx + rx * math.cos(a), cy + ry * math.sin(a) + e; ell(d, s, (x - r, y - r, x + r, y + r), fill=c)
        else:
            col = {"f0": (255, 214, 90), "f1": (120, 214, 250), "f2": (255, 150, 200)}[kind]
            d.ellipse([(cx - rx - 16) * s, (cy - ry - 16) * s, (cx + rx + 16) * s, (cy + ry + 16) * s], outline=WHITE, width=int(44 * s)); d.ellipse([(cx - rx - 6) * s, (cy - ry - 6) * s, (cx + rx + 6) * s, (cy + ry + 6) * s], outline=col, width=int(22 * s))
            for k in range(6):
                a = k * 2 * math.pi / 6 + math.pi / 6; x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
                ell(d, s, (x - 58, y - 58, x + 58, y + 58), fill=WHITE); ell(d, s, (x - 50, y - 50, x + 50, y + 50), fill=darker(col, 40))
                for j in range(6):         # six-pointed snowflake on a round charm
                    b = j * math.pi / 3 + math.pi / 6; ux, uy = math.cos(b), math.sin(b); line(d, s, [(x, y), (x + 38 * ux, y + 38 * uy)], WHITE, 9)
                    for e in (-0.8, 0.8): line(d, s, [(x + 22 * ux, y + 22 * uy), (x + 22 * ux + 15 * math.cos(b + e), y + 22 * uy + 15 * math.sin(b + e))], WHITE, 7)
    im = aa_layer((HW, HH), f)
    if part < 2:
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle([0, 0, HW // 2 - 1, HH] if part else [HW // 2, 0, HW, HH], fill=255); a = ImageChops.multiply(im.getchannel("A"), m); im = im.copy(); im.putalpha(a)
    return im
def hoop(img, kind, part, x, y, k=1.0):
    if x < -HW or x > W + HW: return
    s = cached_scaled("hoop", hoop_img, (kind, part), k); comp(img, s, x - s.width / 2, y - s.height / 2)

@functools.lru_cache(None)
def xtree_img():
    """the big town-square Christmas tree, 760 x 900."""
    def f(d, s):
        d.rectangle([340 * s, 780 * s, 420 * s, 900 * s], fill=(120, 76, 56))
        for k in range(5):
            y = 800 - k * 145; w = 330 - k * 58; c = ((24, 112, 84), (30, 128, 92))[k % 2]; poly(d, s, [(380 - w, y), (380 + w, y), (380, y - 260 + k * 8)], fill=c)
            for j in range(7): x = 380 - w + 2 * w * j / 6; ell(d, s, (x - w * .17, y - w * .12, x + w * .17, y + w * .12), fill=c)
            for j in range(6): x = 380 - w + 2 * w * (j + .5) / 6; ell(d, s, (x - 15, y - 14, x + 15, y + 16), fill=(RED, YEL, (90, 190, 255), PINK)[(j + k) % 4])
        for k in range(4):
            y = 760 - k * 145; w = 270 - k * 56; d.arc([(380 - w) * s, (y - 110) * s, (380 + w) * s, (y + 20) * s], 15, 165, fill=(255, 224, 130), width=int(12 * s))
    return aa_layer((760, 900), f)
@functools.lru_cache(None)
def moon_img(face=True):
    def f(d, s):
        ell(d, s, (10, 10, 590, 590), fill=(255, 240, 180)); 
        for x, y, r in ((150, 150, 44), (460, 130, 30), (480, 430, 50), (130, 420, 32), (300, 90, 22), (300, 520, 26)): ell(d, s, (x - r, y - r, x + r, y + r), fill=(246, 222, 146))
        if not face: return
        for k in (-1, 1): d.arc([(300 + k * 100 - 44) * s, 240 * s, (300 + k * 100 + 44) * s, 310 * s], 200, 340, fill=INK, width=int(13 * s)); ell(d, s, (300 + k * 170 - 38, 330, 300 + k * 170 + 38, 376), fill=(255, 190, 160))
        d.arc([230 * s, 290 * s, 370 * s, 400 * s], 20, 160, fill=INK, width=int(13 * s))
    return aa_layer((600, 600), f)
@functools.lru_cache(None)
def bell_img():
    def f(d, s):
        ell(d, s, (118, 286, 182, 350), fill=(200, 130, 30)); d.pieslice([50 * s, 60 * s, 250 * s, 300 * s], 180, 360, fill=SL_G); poly(d, s, [(50, 178), (250, 178), (278, 290), (22, 290)], fill=SL_G); d.rounded_rectangle([10 * s, 272 * s, 290 * s, 314 * s], int(20 * s), fill=(240, 170, 40)); line(d, s, [(92, 130), (76, 256)], (255, 240, 180), 18)
        for k in (-1, 1): poly(d, s, [(150, 56), (150 + k * 100, 10), (150 + k * 100, 104)], fill=RED); poly(d, s, [(150, 56), (150 + k * 70, 150), (150 + k * 34, 156)], fill=(196, 34, 50))
        ell(d, s, (122, 30, 178, 86), fill=(255, 100, 100))
    return aa_layer((300, 360), f)
@functools.lru_cache(None)
def square_bg():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for k in range(7):
        x = -30 + k * 170; h = 210 + 60 * (k * 5 % 3); c = ((74, 70, 160), (92, 78, 170), (64, 80, 168))[k % 3]; d.rectangle([x, 1200 - h, x + 150, 1260], fill=c); d.polygon([(x - 14, 1200 - h), (x + 164, 1200 - h), (x + 75, 1110 - h)], fill=(226, 232, 255))
        for j in range(2):
            for i in range(2): d.rounded_rectangle([x + 28 + i * 58, 1230 - h + j * 74, x + 62 + i * 58, 1274 - h + j * 74], 8, fill=(255, 220, 120))
    d.rectangle([0, 1225, W, H], fill=(214, 224, 255)); d.ellipse([-100, 1180, W + 100, 1330], fill=(232, 238, 255)); return img

# ---------------------------------------------------------------- WHERE IS PIP? strip
def mini_sleigh(d, x, y, s=1.0):
    d.line([(x - 24 * s, y + 15 * s), (x + 22 * s, y + 15 * s)], fill=SL_G, width=max(2, int(5 * s))); d.pieslice([x - 24 * s, y - 16 * s, x + 24 * s, y + 18 * s], 0, 180, fill=RED); d.ellipse([x - 12 * s, y - 24 * s, x + 12 * s, y + 2 * s], fill=NAVY); d.ellipse([x - 8 * s, y - 17 * s, x + 8 * s, y - 2 * s], fill=WHITE); d.polygon([(x - 4 * s, y - 10 * s), (x + 4 * s, y - 10 * s), (x, y - 5 * s)], fill=ORANGE)
def mini_box(d, x, y, s=1.0, hole=False):
    r = 26 * s; d.rounded_rectangle([x - r, y - r, x + r, y + r], 7, fill=(110, 200, 120)); 
    if hole: d.ellipse([x - r * .72, y - r * .72, x + r * .72, y + r * .72], fill=(60, 120, 80))
    else: d.rectangle([x - 5 * s, y - r, x + 5 * s, y + r], fill=YEL); d.rectangle([x - r, y - 5 * s, x + r, y + 5 * s], fill=YEL)
def draw_strip(img, t, now=None, final=False):
    lay = Image.new("RGBA", (880, 156), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([0, 0, 879, 155], 44, fill=(255, 255, 255, 150)); comp(img, lay, 100, 252); d = ImageDraw.Draw(img); y = 330
    for k, th in enumerate(THEMES):
        x = 211 + k * 219; act = th == now; done = final or t >= verse_e(th) - 0.05; on = act or done; g = 6 * abs(math.sin(t * 4)) if act else 0
        d.rounded_rectangle([x - 100 - g, y - 66 - g, x + 100 + g, y + 66 + g], 30, fill=TCOL[th] if on else (214, 218, 236), outline=WHITE, width=7 if act else 4)
        if not on: outlined(d, (x, y), "?", font(70, True), WHITE, stroke=(150, 156, 190), sw=6, anchor="mm"); continue
        q = (t * 0.55) % 1 if act else 0.5; mx = x - 66 + 132 * q
        if th == "over": mini_box(d, x, y + 28); mini_sleigh(d, mx, y - 26 - 14 * math.sin(math.pi * q) + 6)
        elif th == "under": mini_box(d, x, y - 26); mini_sleigh(d, mx, y + 32)
        elif th == "through":
            mini_box(d, x, y, 1.75, True); mini_sleigh(d, mx, y + 4, 0.95)
            if not (0.24 < q < 0.76): pass
        else:
            a = t * 3.4 if act else 0.9; sx, sy = x + 66 * math.cos(a), y + 6 + 26 * math.sin(a)
            if math.sin(a) < 0: mini_sleigh(d, sx, sy, 0.8)
            mini_box(d, x, y, 1.1)
            if math.sin(a) >= 0: mini_sleigh(d, sx, sy, 0.95)

LABEL = {"over": "OVER!", "under": "UNDER!", "through": "THROUGH!", "around": "AROUND!"}
SUB = {"over": ["Hop in!", "Over the rooftops!", "Over the trees!", "Arms up high!"], "under": ["Down, down, down!", "Under the bridge!", "Under the lanterns!", "Duck your head!"],
       "through": ["Into the tunnel!", "Hold on tight!", "1, 2, 3!", "Where is Pip?"], "around": ["Around the tree!", "Spin around!", "Around the moon!", "Ding dong!"]}
def role_at(th, t): return max([0] + [k for k in range(4) if t >= line_t(th, k) - 0.2])
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(124 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 60, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
def draw_label(img, t, th):
    headline(img, LABEL[th], SUB[th][role_at(th, t)], TCOL[th], ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))); draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"over": (255, 160, 90), "under": (90, 226, 210), "fly": YEL, "pip": PIPC, "hop": PINK, "inside": PINK, "shiny": YEL, "sleigh": (255, 110, 110), "rooftops": YEL, "up": PINK, "away": PINK, "chimneys": (255, 130, 110), "trees": LEAF, "wave": YEL, "arms": PINK, "breeze": ICE,
        "down": AQUA, "low": AQUA, "bridges": LAV, "go": YEL, "lanterns": YEL, "gold": GOLD, "red": (255, 90, 90), "branches": LEAF, "mind": YEL, "head": PINK, "fluffy": (255, 190, 220), "tunnel": LAV, "soft": (255, 190, 220), "white": ICE, "through": (255, 140, 200), "cloud": ICE, "tight": YEL,
        "snowflakes": ICE, "one": YEL, "two": ICE, "three": PINK, "peekaboo": YEL, "see": PINK, "me": PIPC, "round": (170, 176, 255), "christmas": (255, 100, 100), "tree": LEAF, "high": YEL, "moon": YEL, "big": YEL, "bright": YEL, "ring": GOLD, "bells": GOLD, "night": LAV, "around": (170, 176, 255), "safely": LEAF, "ground": YEL}
def current_line(t): return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def wave_flip(t, on=True): return (120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60) if on else None
def arrow_path(img, t, t0, pts, col=YEL, dur=1.1):
    """dotted path that draws itself, with an arrow head: shows the position word."""
    if not (t0 <= t < t0 + dur): return
    q = min(1, (t - t0) / 0.5); n = max(2, int(len(pts) * q)); d = ImageDraw.Draw(img); 
    for r, c in ((17, DEEP), (11, col)):
        for i in range(0, n, 2): x, y = pts[i]; d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    (x0, y0), (x1, y1) = pts[max(0, n - 4)], pts[n - 1]; a = math.atan2(y1 - y0, x1 - x0)
    for r, c in ((58, DEEP), (40, col)): d.polygon([(x1 + r * math.cos(a), y1 + r * math.sin(a)), (x1 + r * math.cos(a + 2.4), y1 + r * math.sin(a + 2.4)), (x1 + r * math.cos(a - 2.4), y1 + r * math.sin(a - 2.4))], fill=c)

def streaks(img, t, n=9, box=(440, 1150), seed=3, sp=1500, col=WHITE):
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n): y = rng.uniform(*box); L = rng.uniform(90, 220); x = W + 200 - (rng.uniform(0, 1500) + t * sp * rng.uniform(.8, 1.2)) % (W + 500); d.rounded_rectangle([x, y, x + L, y + 7], 3, fill=col)

def scene_intro(t):
    img = sky("intro").copy(); m = cached_scaled("moon", moon_img, (False,), 1.05); glows(img, [(540, 860, 480, (255, 230, 170), 90)]); comp(img, m, 540 - m.width / 2, 860 - m.height / 2)
    d = ImageDraw.Draw(img); d.ellipse([-500, 1190, 900, 3200], fill=(230, 214, 250)); d.ellipse([200, 1230, 1700, 3200], fill=(244, 232, 255))
    for x, s in ((70, 0.9), (190, 0.65), (900, 0.7), (1020, 1.0)): pine(d, x, 1290, s, (74, 60, 140), (230, 220, 255))
    snowfall(img, t, 34)
    if t < 0.88:          # whoosh past, very close
        q = t / 0.88; x = 230 + 420 * _sm(q * 1.2); trail(img, t, x - 200, 900, 30, 620, 1.7); draw_sleigh(img, t, x, 860 - 60 * math.sin(math.pi * q), 1.02, 8 - 10 * q, arms=True, joy=True, mouth=True); streaks(img, t, 8, (520, 1150))
        burst2(img, t, 0.0, "WHOOSH!", 700, 560, RED, 0.85, 120); d = ImageDraw.Draw(img); s = "Where will Pip fly?"; outlined(d, (540, 200), s, fit_font(d, s, int(112 * (0.85 + 0.15 * ease_back(min(1, t / 0.25)))), 1000), YEL, stroke=DEEP, sw=12, anchor="mm")
    else:
        done = TITLE_T[-1]; o, u = TITLE_T[0], TITLE_T[1]; yy = 900 - 150 * window_amt(t, o - 0.05, u - 0.25, 0.25) + 90 * window_amt(t, u - 0.02, TITLE_T[2] - 0.2, 0.25)
        trail(img, t, 380, yy + 40, 24, 520, 1.2); draw_sleigh(img, t, 545, yy + 10 * math.sin(t * 4), 0.86, 9 * window_amt(t, o - .1, o + .3, .2) - 9 * window_amt(t, u - .1, u + .3, .2) + 2 * math.sin(t * 3), arms=t >= TITLE_T[2], joy=t >= done, duck=0.6 * window_amt(t, u, u + .4, .2))
        d = ImageDraw.Draw(img); sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.88) / 0.5))
        for s, y, sz, c in (("OVER, UNDER!", 118, 150, (255, 140, 80)), ("Fly with Pip!", 270, 128, PIPC)):
            f = fit_font(d, s, int(sz * sc), 1000); outlined(d, (540, y), s, f, c, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, y), s, f, c, stroke=DEEP, sw=10, anchor="mm")
        s = "Christmas sleigh song!"; outlined(d, (540, 392), s, fit_font(d, s, int(68 * sc), 960), YEL, stroke=DEEP, sw=9, anchor="mm"); draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)
        twinkles(img, t, done, (200, 560, 900, 1100), 14, 1.4, 4)
    return img

def scene_over(t):
    th = "over"; t1 = wi(th, 1, 0); V = 430
    def sc(u): u = u - t1; return 0 if u <= 0 else V * (u * u / 2 if u < 1 else u - 0.5)
    s = sc(t); up = _sm((t - t1) / 0.95); X = 540; img = sky(th).copy(); scroll_paste(img, far(th), s * 0.25)
    ch, tr = wi(th, 2, 1), wi(th, 2, 3); roof = wi(th, 1, 1) + 0.45
    objs = [("h", 0, sc(roof)), ("h", 1, sc(roof) + 400), ("h", 2, sc(ch)), ("h", 0, sc(ch) + 390), ("p", 0, sc(tr)), ("p", 0, sc(tr) + 230), ("p", 0, sc(tr) - 210), ("h", 1, sc(tr) + 640), ("p", 0, sc(tr) + 930), ("h", 2, sc(tr) + 1200), ("h", 0, sc(tr) + 1600), ("p", 0, sc(tr) + 1900)]
    scroll_paste(img, near(th), s)
    for kind, v, wx in objs:
        x = X + wx - s
        if -260 < x < W + 260:
            if kind == "h":
                spr = house_img(v); comp(img, spr, x - 190, 890)
                puffs(img, t, [(math.floor(t / 0.55) * 0.55 - 0.55 * j, x + 88, 880) for j in range(3)], 0.45, 1.5, (-90, -110))
            else: spr = pine_img(); comp(img, spr, x - 150, 870)
    d = ImageDraw.Draw(img); h0 = wi(th, 0, 0); inn = wi(th, 0, 2)
    lift = 0
    for w in (roof, ch, tr): lift += 70 * math.exp(-((t - w) / 0.42) ** 2)
    y = 985 + (690 - 985) * up - lift * up + 9 * math.sin(t * 3.2) * up; ang = 15 * math.sin(math.pi * min(1, max(0, (t - t1) / 1.1))) + 2 * math.sin(t * 2.3) * up
    for w in (ch, tr): ang += -9 * ((t - w) / 0.42) * math.exp(-((t - w) / 0.42) ** 2)
    if t < t1 + 0.3: shadow(img, X, 1200, 560 * (1 - up))
    if up > 0.05: trail(img, t, X - 230, y + 80, 24, 420, 1.1, slope=0.15 * (1 - up))
    arc = lambda x: [(x + 330 * math.cos(a), 900 - 420 * math.sin(a)) for a in np.linspace(math.pi * .93, math.pi * .07, 26)]
    for w in (wi(th, 1, 0),): arrow_path(img, t, w, arc(540), YEL, 1.0)
    if t < inn:
        q = max(0, min(1, (t - h0) / max(0.2, inn - h0))); px = -345 * (1 - q); py = 70 * (1 - q) - 240 * math.sin(math.pi * q); draw_sleigh(img, t, X + 40 * (1 - q) + 20, y, 0.86, 0, pip=(px, py), flap=0.25, joy=q > 0.1)
        if q <= 0.02: burst2(img, t, verse_t(th) - 0.02, "HOP!", 200, 640, PINK, 0.7, 110)
    else:
        q = pulse(t, [inn], 0.35); arms = t >= line_t(th, 3) - 0.05; draw_sleigh(img, t, X + 20, y + 16 * q, 0.86, ang, arms=arms, joy=arms or q > 0, flap=0.4 + 0.8 * up)
    burst2(img, t, h0, "HOP!", 230, 620, PINK, 0.7, 120)
    if t >= line_t(th, 3): streaks(img, t, 10, (450, 1180)); burst2(img, t, wi(th, 3, 2), "WHEEE!", 720, 500, YEL, 1.1, 110, DEEP)
    snowfall(img, t, 22, -40 - 120 * up); draw_label(img, t, th); return img

def scene_under(t):
    th = "under"; V = 430; img = sky(th).copy(); s = (t - verse_t(th)) * V; scroll_paste(img, far(th), s * 0.3); scroll_paste(img, near(th), s); X = 540
    dn = [wi(th, 0, k) for k in range(3)]; low = sum(_sm((t - w) / 0.4) for w in dn) / 3; y = 640 + 280 * low + 8 * math.sin(t * 3.4)
    br, bh = wi(th, 1, 1) + 0.3, wi(th, 3, 1) + 0.35; g, r = wi(th, 2, 2), wi(th, 2, 4); lt = (g + r) / 2; at = lambda w: X + (w - t) * V
    x = at(br); 
    if -560 < x < W + 560: comp(img, bridge_img(), x - 550, 425)
    # lantern string
    x0 = at(lt)
    d = ImageDraw.Draw(img)
    if -900 < x0 < W + 900:
        for p in (-620, 620): d.rounded_rectangle([x0 + p - 14, 430, x0 + p + 14, 1200], 12, fill=(96, 70, 90)); d.ellipse([x0 + p - 26, 414, x0 + p + 26, 462], fill=WHITE)
        rope = [(x0 - 620 + 1240 * q, 450 + 70 * 4 * q * (1 - q)) for q in np.linspace(0, 1, 30)]; d.line(rope, fill=(60, 50, 80), width=9)
        for k in range(6):
            q = (k + .5) / 6; lx, ly = x0 - 620 + 1240 * q, 450 + 280 * q * (1 - q); col = ("gold", "red")[k % 2]; lit = t >= (g if col == "gold" else r)
            if lit: glows(img, [(lx, ly + 115, 190, (255, 200, 80) if col == "gold" else (255, 110, 100), 110)])
            spr = lantern_img(col, lit); put(img, spr, lx, ly + 118, 5 * math.sin(t * 3 + k))
    xb = at(bh)
    if -900 < xb < W + 900:
        for dx, dy, fl in ((-250, 0, False), (170, -40, True), (560, 10, False)):
            b = branch_img(); b = b.transpose(Image.FLIP_LEFT_RIGHT) if fl else b; comp(img, b, xb + dx - 310, 415 + dy + 6 * math.sin(t * 3 + dx))
    dk = 0.55 * window_amt(t, br - 0.7, br + 0.75, 0.3) + 0.95 * window_amt(t, wi(th, 3, 2) - 0.1, line_e(th, 3) + 0.05, 0.25)
    trail(img, t, X - 230, y + 80, 24, 430, 1.1); ang = -13 * window_amt(t, dn[0] - 0.05, dn[2] + 0.1, 0.35) + 2 * math.sin(t * 2.4); draw_sleigh(img, t, X + 20, y, 0.84, ang, duck=dk, joy=t > line_e(th, 3))
    d = ImageDraw.Draw(img)      # reflection glints on the ice
    for k in range(6): xx = 330 + k * 80; d.rounded_rectangle([xx + 10 * math.sin(t * 5 + k), 1222 + 9 * (k % 3), xx + 60, 1230 + 9 * (k % 3)], 4, fill=WHITE)
    for k, w in enumerate(dn):
        if w <= t < w + 0.75: p = ease_back(min(1, (t - w) / 0.25)); xx, yy, z = 190 + k * 0, 560 + 150 * k, 62 * p; d.polygon([(900 - z, yy - z * .4), (900 + z, yy - z * .4), (900, yy + z)], fill=YEL, outline=DEEP, width=9)
    fl = lambda yy: [(120 + 840 * q, yy + 60 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 26)]
    for w in (wi(th, 1, 0), wi(th, 2, 0), wi(th, 3, 0)): arrow_path(img, t, w, fl(1090), YEL, 0.95)
    w = wi(th, 3, 4)
    if t >= w - 0.1:           # snow slides off the branch
        rng = random.Random(3); q = (t - w + 0.1) / 0.7
        if q < 1:
            for k in range(12): xx = 420 + rng.uniform(-150, 200); rr = rng.uniform(12, 30); yy = 640 + 330 * q * q + rng.uniform(-40, 40); d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=WHITE)
    burst2(img, t, wi(th, 3, 2), "DUCK!", 860, 760, PINK, 0.9, 120); snowfall(img, t, 20, -160); draw_label(img, t, th); return img

@functools.lru_cache(None)
def ring_cloud():
    """cloud ring seen head-on, for flying along inside the tunnel."""
    def f(d, s):
        for c, g, e in (((206, 192, 238), 106, 14), (WHITE, 94, 0)):
            for k in range(13): a = k * 2 * math.pi / 13; x, y = 450 + 325 * math.cos(a), 450 + 325 * math.sin(a) + e; ell(d, s, (x - g, y - g, x + g, y + g), fill=c)
    return aa_layer((900, 900), f)
def scene_through(t):
    th = "through"; V = 520; X = 540; c0, f0, pk = cave_t(), line_t(th, 2) - 0.12, wi(th, 3, 0) - 0.12; y = 830 + 12 * math.sin(t * 3)
    if c0 + 0.2 <= t < f0:       # inside the tunnel: rings rush toward us
        img = Image.new("RGBA", (W, H), (236, 214, 246, 255)); glows(img, [(540, 830, 420, (255, 252, 226), 170)]); n = 6; ph = ((t - c0) * 0.9) % 1
        drawn = False; idx0 = math.floor((t - c0) * 0.9)
        def ship(): trail(img, t, X - 160, y + 60, 24, 380, 1.0); draw_sleigh(img, t, X + 12 * math.sin(t * 13) * window_amt(t, wi(th, 1, 3), line_e(th, 1), .2), y + 20, 0.66, 7 * math.sin(t * 5), joy=t > wi(th, 1, 3))
        for j in range(n):
            z = (j + ph) / n; k = round(0.24 + 3.6 * z ** 1.9, 2); w = int(900 * k); spr = ring_cloud()
            if k > 1.55 and not drawn: ship(); drawn = True
            if w < 1500: r = spr.resize((w, w), Image.BILINEAR); ry = 830 - w / 2
            else: c = 450; r = spr.crop((int(c - 540 / k), int(c - 830 / k), int(c + 540 / k), int(c + 1090 / k))).resize((W, H), Image.BILINEAR); ry = 0
            col = ((255, 176, 212), (176, 206, 255), (214, 186, 255))[(j - idx0) % 3]; v = Image.new("RGBA", r.size, col + (255,)); v.putalpha(r.getchannel("A")); r = Image.blend(r, v, 0.25 + 0.5 * (1 - z)); comp(img, r, 540 - r.width / 2, ry)
        if not drawn: ship()
        burst2(img, t, wi(th, 1, 3), "HOLD ON!", 540, 590, PINK, 1.0, 120)
        if t < c0 + 0.45: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - c0 - 0.2) / 0.25)))))
    else:
        img = sky(th).copy(); s = (t - verse_t(th)) * V; scroll_paste(img, far(th), s * 0.3); scroll_paste(img, near(th), s)
        if t < f0:
            q = _sm((t - verse_t(th)) / (c0 - verse_t(th))); hs = [("cloud", X + 860 - 640 * q + (-300 * max(0, (t - c0 + 0.35) / 0.55)), 1.0 + 0.25 * q)]
        else: hs = [("f%d" % k, X + (w - t) * 1080, 0.98) for k, w in enumerate(flake_times())]
        for kind, x, k in hs: hoop(img, kind, 0, x, y + 10, k)
        trail(img, t, X - 230, y + 80, 22, 430, 1.1)
        if t < pk + 0.12: draw_sleigh(img, t, X + 20 - (120 * (1 - _sm((t - verse_t(th)) / 1.2)) if t < f0 else 0), y, 0.74, 3 * math.sin(t * 2.6), joy=t > f0)
        for kind, x, k in hs: hoop(img, kind, 1, x, y + 10, k)
        if t < f0:
            f_ = _sm((t - c0 + 0.12) / 0.32)
            if f_ > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * f_))))
            q = pop_in(t, wi(th, 0, 0), 0.4)
        elif t < pk:
            d = ImageDraw.Draw(img)
            for k, w in enumerate(flake_times()):
                a = wi(th, 2, 3 + k)
                if a <= t < a + 0.62: p = ease_back(min(1, (t - a) / 0.22)); outlined(d, (905, 560), str(k + 1), font(int(250 * p), True), (YEL, ICE, PINK)[k], stroke=DEEP, sw=17, anchor="mm")
                twinkles(img, t, w, (380, 500, 720, 1120), 9, 0.7, k)
            if t < f0 + 0.2: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - f0) / 0.2)))))
        else:                  # peekaboo: Pip pops out of a big cloud
            boo = pk + 0.55; p = ease_back(min(1, max(0, (t - boo) / 0.35))); cq = _sm((t - pk) / 0.25)
            can = wi(th, 3, 3); 
            if t >= boo:
                pip_std(img, t, 540, 1190 + 330 * (1 - p), 1.12, flip=120 if int(t * 4) % 2 else 80, joy=t > can + 0.3)
                q2 = ease_back(min(1, max(0, (t - can) / 0.35))); draw_bunny(img, t, 180, 1110 + 330 * (1 - q2), 0.95, arms="up", no_shadow=True); draw_chick(img, t, 905, 1070 + 330 * (1 - q2), 1.1, wing=True, no_shadow=True, hop=20 * abs(math.sin(t * 6)))
            d = ImageDraw.Draw(img)
            base = 1010 + (1 - cq) * 900 - (380 * (1 - p) if t < boo + 0.35 else 0) * (1 if t >= pk + 0.1 else 0)
            for c, e in (((226, 216, 244), -16), (WHITE, 0)):
                for k in range(8): r = 150 + 34 * (k % 3); x = 10 + k * 152; yy = base + 170 + 34 * math.cos(k * 1.7) + e + 6 * math.sin(t * 2 + k); d.ellipse([x - r, yy - r, x + r, yy + r], fill=c)
                d.rectangle([0, min(H, base + 200), W, H], fill=WHITE)
            burst2(img, t, boo, "BOO!", 540, 560, YEL, 1.0, 170, DEEP); twinkles(img, t, boo, (150, 500, 930, 900), 12, 1.4, 5)
    if t < f0 or t >= pk or True: draw_label(img, t, th)
    return img

def orbit(img, t, a, cx, cy, rx, ry, k0, k1, front, **kw):
    dep = math.sin(a)
    if (dep >= 0) != front: return
    k = k0 + (k1 - k0) * (dep + 1) / 2; x, y = cx + rx * math.cos(a), cy + ry * dep; right = math.sin(a) < 0          # far side flies right, near side flies left
    trail(img, t, x + (-1 if right else 1) * 170 * k, y + 60 * k, 16, 420 * k, 1.3 * k + 0.2, -1 if right else 1); draw_sleigh(img, t, x, y, k, 4 * math.sin(t * 3), flip=not right, **kw)
def scene_around(t):
    th = "around"; img = sky(th).copy(); pan = _sm((t - pan_t()) / 0.8); r1, r2, r3 = wi(th, 0, 0), wi(th, 1, 0), wi(th, 2, 0); be = line_t(th, 3) - 0.1; twinkle_field(img, t, 0.9); oy = int(1100 * pan)
    a = 0.35 + (t - verse_t(th)) * 2 * math.pi / (BAR * 0.86)
    if pan < 1:
        sq = square_bg(); comp(img, sq, 0, oy); up = _sm((t - r2) / (pan_t() - r2)); cy = 960 - 330 * up + oy * 0.2; kw = dict(arms=t > r2, joy=t > r2)
        orbit(img, t, a, 540, cy, 350, 70, 0.34, 0.52, False, **kw); tr = cached_scaled("xtree", xtree_img, (), 0.92); comp(img, tr, 540 - tr.width / 2, 428 + oy); d = ImageDraw.Draw(img); sy = 465 + oy
        glows(img, [(540, sy, 150, (255, 230, 120), 120)]); d = ImageDraw.Draw(img); d.polygon(star_pts(540, sy, 56 + 5 * math.sin(t * 5)), fill=YEL, outline=WHITE, width=5)
        rng = random.Random(8)
        for k in range(16):
            y0 = rng.uniform(620, 1100); hw = (y0 - 480) * 0.42; x0 = 540 + rng.uniform(-hw, hw); z = 20 * max(0, math.sin(t * 4 + k * 1.9))
            if z > 2: sparkle4(d, x0, y0 + oy, z, (255, 250, 200))
        orbit(img, t, a, 540, cy, 350, 70, 0.34, 0.52, True, **kw)
        for st in (r1, r2, wi(th, 1, 2)):          # loop arrow
            q = (t - st) / 1.0
            if 0 <= q < 1 and pan == 0: pts = [(540 + 400 * math.cos(b), cy + 150 + 80 * math.sin(b)) for b in np.linspace(math.pi * .95, math.pi * .05, 24)]; arrow_path(img, t, st, pts, YEL, 0.9)
        burst2(img, t, wi(th, 1, 4), "WAY UP HIGH!", 540, 560, YEL, 0.8, 100, DEEP)
    if pan > 0:
        my = 800 - 1100 * (1 - pan); glows(img, [(540, my, 470, (255, 236, 170), 100)]); mg = _sm((t - be) / 0.5); m = cached_scaled("moon", moon_img, (), 0.95); 
        if t < be + 0.3 and pan >= 1 or pan < 1: 
            if pan >= 1: orbit(img, t, a, 540, my + 20, 335, 130, 0.32, 0.52, False, joy=True)
        comp(img, m, 540 - m.width / 2, my - m.height / 2)
        if pan >= 1 and t < be + 0.3: orbit(img, t, a, 540, my + 20, 335, 130, 0.32, 0.52, True, joy=True)
        if t >= be:
            p = ease_back(min(1, (t - be) / 0.4))
            for sx, k in ((165, 0), (915, 1)):
                sw = 24 * math.sin((t - be) * 2 * math.pi * 1.2 + k * math.pi) * min(1, (t - be) / 0.4); b = bell_img(); can = Image.new("RGBA", (600, 760), (0, 0, 0, 0)); can.alpha_composite(b, (150, 380)); can = can.rotate(sw, resample=Image.BICUBIC, center=(300, 380)); comp(img, can, sx - 300, 430 - 380 - 420 * (1 - p) + 30)
            q = _sm((t - be - 0.25) / 0.35)
            if q > 0: draw_sleigh(img, t, 540, 1010 + 260 * (1 - q), 0.8, 3 * math.sin(t * 4), arms=True, joy=True)
            for j, i in enumerate((0, 2, 4)): burst2(img, t, wi(th, 3, i), ("DING!", "DONG!", "DING!")[j], (230, 850, 230)[j], (850, 850, 850)[j], (YEL, PINK, YEL)[j], 0.7, 92, DEEP)
            notes_up(img, t, wi(th, 3, 2), 540, 700, 1.6, 6, 3)
    draw_label(img, t, th); return img

@functools.lru_cache(None)
def home_bg():
    img = sky("outro").copy(); d = ImageDraw.Draw(img); d.ellipse([-300, 1080, 820, 1700], fill=(214, 220, 255)); d.ellipse([300, 1130, 1500, 1800], fill=(232, 236, 255)); d.rectangle([0, 1300, W, H], fill=(240, 243, 255))
    for x, s in ((60, 1.1), (1020, 1.0), (930, 0.7)): pine(d, x, 1215, s, (50, 92, 140), WHITE)
    h = house_img(0).resize((456, 528), Image.LANCZOS); comp(img, h, 100, 740); glows(img, [(250, 1120, 260, (255, 226, 130), 60)]); d = ImageDraw.Draw(img); d.ellipse([-200, 1215, 1280, 1500], fill=(244, 247, 255)); return img
def scene_outro(t):
    end_t = 20 * BAR; l1 = line_t("outro", 1) - 0.1; ld = land_t(); W4 = [wi("outro", 0, k) for k in range(4)] + [l1]
    if t < l1:              # one hoop, four words
        img = sky("outro").copy(); twinkle_field(img, t, 0.7); d = ImageDraw.Draw(img)
        for k in range(8): r = 150 + 30 * (k % 3); d.ellipse([20 + k * 150 - r, 1240, 20 + k * 150 + r, 1240 + 2 * r], fill=(232, 236, 255))
        d.rectangle([0, 1420, W, H], fill=(232, 236, 255)); i = max(0, sum(t >= w - 0.05 for w in W4[:4]) - 1); q = min(1, max(0, (t - W4[i] + 0.05) / (W4[i + 1] - W4[i]))); cx, cy = 540, 800; kw = dict(arms=True, joy=True)
        e = 0.12 * q + 0.88 * _sm(q); xx = -60 + 1200 * q
        if i == 0: hp = [("s", xx, cy - 60 - 230 * math.sin(math.pi * q), 0.44, 12 * math.cos(math.pi * q))]
        elif i == 1: hp = [("s", xx, cy + 60 + 250 * math.sin(math.pi * q), 0.44, -12 * math.cos(math.pi * q))]
        else: hp = [("s", xx, cy, 0.44, 0)]
        kh = 0.62
        if i == 0 or i == 1: hoop(img, "f0", 2, cx, cy + (40 if i == 0 else -90), kh); _, x, y, k, a = hp[0]; trail(img, t, x - 110, y + 40, 16, 240, 0.8); draw_sleigh(img, t, x, y, k, a, **kw)
        elif i == 2: hoop(img, "f0", 0, cx, cy, 0.8); trail(img, t, xx - 110, cy + 40, 16, 240, 0.8); draw_sleigh(img, t, xx, cy + 10, 0.44, 0, **kw); hoop(img, "f0", 1, cx, cy, 0.8)
        else: a = math.pi + (t - W4[3]) * 5.6; orbit(img, t, a, cx, cy + 20, 350, 90, 0.32, 0.5, False, **kw); hoop(img, "f0", 2, cx, cy, kh); orbit(img, t, a, cx, cy + 20, 350, 90, 0.32, 0.5, True, **kw)
        ws = ("OVER!", "UNDER!", "THROUGH!", "AROUND!"); headline(img, ws[i], "Can you do it too?", TCOL[THEMES[i]], ease_back(min(1, max(0.3, (t - W4[i] + 0.05) / 0.3)))); draw_strip(img, t, None, True); return img
    img = home_bg().copy(); snowfall(img, t, 34, -20); g = 1005
    q = min(1, max(0, (t - l1) / (ld - l1))); 
    if t < end_t:
        x = 1250 - 0 + (620 - 1250) * _sm(q); x = -260 + 880 * (1 - (1 - q) ** 2); y = 560 + (g - 560) * q ** 1.6 - 26 * pulse(t, [ld + 0.12], 0.3); shadow(img, x, 1225, 520, 0.4 + 0.6 * q); trail(img, t, x - 220, y + 60, 24, 460, 1.0, slope=-0.4 * (1 - q)); draw_sleigh(img, t, x, y, 0.84, -14 * math.sin(math.pi * min(1, q * 1.02)) * (1 - q * .3), joy=t > ld, arms=t > ld, flap=1 - 0.8 * q)
        if ld <= t < ld + 0.9:
            d = ImageDraw.Draw(img); p = (t - ld) / 0.9; rng = random.Random(6)
            for k in range(18): sg = 1 if k % 2 else -1; r = rng.uniform(16, 40) * (1 - p); xx = 620 + sg * (180 + rng.uniform(40, 260) * p); yy = 1215 - rng.uniform(40, 190) * math.sin(math.pi * min(1, p * 1.1)); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=WHITE)
        burst2(img, t, ld + 0.05, "PUFF!", 860, 760, PIPC, 0.8, 100); headline(img, "HOME!", "Safe and sound!", YEL, ease_back(min(1, (t - l1) / 0.4))); draw_strip(img, t, None, True)
    else:
        draw_sleigh(img, t, 800, 1010, 0.62, 0, crew=False, pip_in=False, flap=0.2); hops = [end_t + 0.15, end_t + 0.75, end_t + 1.4]; fl = wave_flip(t)
        draw_bunny(img, t, 200, 1250, 1.0, arms="up" if int(t * 3) % 2 else "down", hop=hop_arc(t, hops, 0.38, 36)); pip_std(img, t, 520, 1262, 1.0, flip=fl, joy=True, lift=hop_arc(t, hops, 0.4, 50)); draw_chick(img, t, 850, 1262, 1.05, wing=int(t * 4) % 2 == 0, hop=hop_arc(t, [h + E for h in hops], 0.35, 34)); d = ImageDraw.Draw(img); s2 = 0.6 + 0.4 * ease_back(min(1, (t - end_t) / 0.4))
        outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm"); outlined(d, (540, 335), "Merry Christmas!", font(int(90 * s2), True), (255, 110, 110), stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 1385), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1480), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 26, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "over": scene_over, "under": scene_under, "through": scene_through, "around": scene_around, "outro": scene_outro}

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
