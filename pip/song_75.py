"""Sing with Pip #75 — "Oops! Say Sorry with Pip!" — original STORY-SONG about making a mistake and putting it right.
Pip runs too fast indoors and Bunny's blanket den falls down (V1 OOPS), Bunny is sad and Pip does not hide (V2 FEEL), Pip walks over
gently, says "I am sorry" and asks how to help (V3 SORRY), and the friends rebuild the den bigger and better (V4 FIX IT).
NEW MAKE IT RIGHT strip: a needle and thread stitches four badges together (oops, feel, sorry, fix it).
Original rhyme, original tune (D major, 72 BPM "attic musette": reedy squeeze-box, upright bass, brushes, glock; V2 is only felt
piano + cello; V3 adds a heartbeat; V4 full band + claps). Pip's sprite is identical to video #1.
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

THEMES = ["oops", "feel", "sorry", "fix"]
TCOL = {"oops": (255, 120, 70), "feel": (110, 165, 255), "sorry": (255, 110, 165), "fix": (70, 200, 130)}
AQUA = (110, 225, 235)
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
# original melodies (D major; happy lines D-G | Em-A | Bm-G | A-D, sad verse Bm-F#m | G-D | Em-Bm | G-A)
M1 = ["D5", "Gb5", "A5", "Gb5", "G5", "B5", "G5"]
M2 = ["E5", "G5", "B5", "G5", "A5", "E5", "Db5"]
M3 = ["B5", "Gb5", "D5", "Gb5", "G5", "D5", "B4"]
M4 = ["A5", "E5", "Db5", "E5", "Gb5", "A5", "D6"]
S1 = ["B5", "Gb5", "D5", "Gb5", "A5", "Gb5", "Db5"]
S2 = ["G5", "B5", "D6", "B5", "A5", "Gb5", "D5"]
S3 = ["E5", "G5", "B5", "G5", "Gb5", "D5", "B4"]
S4 = ["G5", "B5", "G5", "D5", "E5", "A5", "E5"]
HAPPY, SADM = [M1, M2, M3, M4], [S1, S2, S3, S4]
VERSES = [
    ("oops", ["Bun-ny built a blan-ket den,", "Pip ran round and round a-gain!", "Wob-ble, wob-ble, slip and hop,", "Down it tum-bled, flop, flop, flop!"]),
    ("feel", ["Bun-ny's ears went droop-y low,", "One wet tear be-gan to flow.", "Pip's heart felt so sad in-side,", "Pip did not run off and hide."]),
    ("sorry", ["Slow-ly walk and gent-ly say,", "\"I am sor-ry!\" That's the way!", "\"Are you hurt, or are you sad?", "Can I help you?\" Bun-ny's glad!"]),
    ("fix", ["Hold the cor-ners, one, two, three,", "Lift it up for all to see!", "Cush-ions here, and lights that glow,", "Big-ger, bet-ter, in we go!"]),
]
OUTRO = ["Oops can hap-pen, that's o-kay,", "Sor-ry helps to mend the day!"]
TITLE_WORDS = ["Oops!", "Say", "sorry", "with", "Pip!"]
LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", ""), w.count("-") + 1) for w in text.split()]
    assert sum(n for _, n in words) == 7, text
    LINES.append(dict(t=bar * BAR, bar=bar, words=words, mel=mel, theme=theme, role=role))
for vi, (th, ls) in enumerate(VERSES):
    for li, (txt, mel) in enumerate(zip(ls, SADM if th == "feel" else HAPPY)): add_line(2 + vi * 4 + li, txt, mel, th, li)
add_line(18, OUTRO[0], M1, "outro", 0)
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

SCENES = [("intro", 0, 2), ("oops", 2, 6), ("feel", 6, 10), ("sorry", 10, 14), ("fix", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.0 * E for k in range(5)]
def onsets(): return sorted([s for L in LINES for s in L["syl"]] + EXTRA_ONSETS)
def line_of(th, role): return next(L for L in LINES if L["theme"] == th and L["role"] == role)
def _key(w): return w.strip(",.!?:\"").lower()
def wi(th, role, i): return line_of(th, role)["wt"][i]
def line_t(th, role): return line_of(th, role)["wt"][0]
def line_e(th, role): return line_of(th, role)["we"][-1]
def verse_t(th): return SCENES[THEMES.index(th) + 1][1] * BAR
def verse_e(th): return SCENES[THEMES.index(th) + 1][2] * BAR
def _sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---- key moments
def flops(): return [wi("oops", 3, k) for k in (3, 4, 5)]
def lift_t(): return wi("fix", 1, 2)
def in_t(): return wi("fix", 3, 2)
def sfx_events():
    ev = [(0.12, ("flop", 2)), (0.05, ("whoosh", 0)), (0.5, ("boing", 0))]
    for k, th in enumerate(THEMES): ev += [(verse_t(th) + 0.02, ("whoosh", k + 1))]
    ev += [(wi("oops", 0, 1), ("up", 0)), (wi("oops", 0, 4), ("tada", 0))] + [(wi("oops", 1, 0) + 0.22 * k, ("step", k)) for k in range(11)]
    ev += [(wi("oops", 2, 0), ("creak", 0)), (wi("oops", 2, 1), ("creak", 1)), (wi("oops", 2, 2), ("down", 0)), (wi("oops", 2, 4), ("boing", 1))]
    ev += [(wi("oops", 3, 0), ("down", 1))] + [(f, ("flop", k)) for k, f in enumerate(flops())]
    ev += [(wi("feel", 0, 3), ("down", 2)), (wi("feel", 1, 2), ("drip", 0)), (wi("feel", 1, 5), ("drip", 1)), (wi("feel", 2, 4), ("crack", 0)), (wi("feel", 3, 2), ("boing", 2))]
    ev += [(wi("sorry", 0, 0) + 0.42 * k, ("step", k)) for k in range(6)] + [(wi("sorry", 1, k), ("ding", k)) for k in range(3)] + [(wi("sorry", 1, 5), ("tada", 1))]
    ev += [(wi("sorry", 2, 2), ("pop", 0)), (wi("sorry", 2, 6), ("pop", 1)), (wi("sorry", 3, 2), ("ding", 1)), (wi("sorry", 3, 5), ("tada", 2))]
    ev += [(wi("fix", 0, 3 + k), ("pop", k)) for k in range(3)] + [(lift_t(), ("up", 1)), (lift_t() + 0.4, ("tada", 1)), (wi("fix", 2, 0), ("pop", 0)), (wi("fix", 2, 0) + .3, ("pop", 1)), (wi("fix", 2, 1), ("pop", 2)), (wi("fix", 2, 3), ("bells", 0))]
    ev += [(in_t() + 0.28 * k, ("boing", k)) for k in range(3)] + [(wi("outro", 0, 0), ("flop", 0)), (wi("outro", 0, 4), ("ding", 2)), (wi("outro", 1, 3), ("up", 2)), (wi("outro", 1, 5), ("tada", 2))]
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
    def reed(m, d):              # squeeze-box: three reeds beating against each other
        t = T(d); y = 0
        for c in (-0.0045, 0.0, 0.005):
            f = midi_f(m) * (1 + c); y = y + sum(np.sin(2 * np.pi * f * k * t + c * 700 * k) / k ** (1.15 if k % 2 else 1.5) for k in range(1, 9))
        return y / 3 * np.minimum(1, t / 0.025) * np.clip((d - t) / min(0.06, d * .4), 0, 1)
    @functools.lru_cache(None)
    def bass(m, d=0.6):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 12)) * np.exp(-t * 4.2) * np.minimum(1, t / 0.006)
    @functools.lru_cache(None)
    def felt(m, d=1.8):          # soft felt piano
        t = T(d); f = midi_f(m); return sum(np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.7 + 1.5 * k)) / k ** 1.7 for k in range(1, 6)) * np.minimum(1, t / 0.008)
    @functools.lru_cache(None)
    def cello(m, d):
        t = T(d); ph = 2 * np.pi * np.cumsum(midi_f(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .5))) / SR
        return sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 9)) * np.minimum(1, t / 0.15) * np.clip((d - t) / 0.2, 0, 1)
    @functools.lru_cache(None)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 12)) * np.exp(-t * 5.2) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def brush(k):
        t = T(0.2); return noise(0.2, 2500, 9000, 50 + k) * np.exp(-t * (15 if k else 28))
    @functools.lru_cache(None)
    def clap():
        t = T(0.16); return noise(0.16, 900, 4200, 70) * (np.exp(-t * 40) + .6 * np.exp(-np.abs(t - .012) * 300) + .6 * np.exp(-np.abs(t - .024) * 300))
    @functools.lru_cache(None)
    def thump(f0=62, d=0.3):
        t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * np.exp(-t * 45))) / SR) * np.exp(-t * 13)
    def slide(d, f0, f1):
        t = T(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.08, 0, 1)
    CH = {"D": (62, 66, 69), "A": (61, 64, 69), "G": (62, 67, 71), "Em": (64, 67, 71), "Bm": (62, 66, 71), "Fm": (61, 66, 69)}
    ROOT = {"D": 38, "A": 45, "G": 43, "Em": 40, "Bm": 47, "Fm": 42}
    hap = [["D", "G"], ["Em", "A"], ["Bm", "G"], ["A", "D"]]
    bars = [["D", "G"], ["Em", "A"]] + hap + [["Bm", "Fm"], ["G", "D"], ["Em", "Bm"], ["G", "A"]] + hap + hap + [["D", "G"], ["A", "D"], ["D"]]
    for b, chs in enumerate(bars):
        t0 = b * BAR; th = bar_theme(b); role = (b - 2) % 4 if th else None; half = BAR / 2
        if b == 20:
            for m in (50, 57, 62, 66, 69): add(reed(m, 2.2), t0, 0.03)
            add(bass(38, 1.6), t0, 0.35)
            for j, m in enumerate((74, 78, 81, 86, 90)): add(glock(m, 1.3), t0 + 0.2 + j * 0.12, 0.07)
            continue
        for ci, ch in enumerate(chs):
            cv, r = CH[ch], ROOT[ch]; h0 = t0 + ci * half
            if th == "feel":     # only felt piano + cello: quiet and sad
                for j, i in enumerate((0, 1, 2, 1)): add(felt(cv[i] if j else r + 12), h0 + j * Q / 2, 0.14 if j else 0.2)
                add(cello(cv[(0, 2, 1, 0)[role]] - 12, half * 1.05), h0, 0.05)
                continue
            soft = th == "sorry" and role < 3
            for k in range(2):
                st = h0 + k * Q; add(bass(r + (0, 7)[k] if r < 45 else r + (0, -5)[k]), st, 0.32)
                if soft:
                    for j in range(2): add(felt(cv[(j + k) % 3] + (12 if j else 0)), st + j * Q / 2, 0.13)
                    add(thump(), st, 0.22); add(thump(55), st + 0.2, 0.14); add(reed(cv[1], Q), st, 0.012)      # heartbeat
                else:
                    for off, g in ((0.5, 0.034), (0.75, 0.016)):
                        for m in cv: add(reed(m, Q * 0.2 if off == .5 else Q * .16), st + off * Q, g)
                    for m in cv[:2]: add(reed(m - 12, Q * 0.3), st, 0.014)
                    add(brush(1), st + Q * 0.5, 0.07)
                    for j in range(4): add(brush(0), st + (j + (0.3 if j % 2 else 0)) * S16, (0.045, 0.02, 0.03, 0.025)[j])
                    if th == "fix" or b >= 18: add(clap(), st + Q * 0.5, 0.11); add(thump(), st, 0.2)
        if th != "feel" and (role in (1, 3) or b in (1, 18)):
            cv = CH[chs[-1]]
            for j, m in enumerate((cv[0], cv[1], cv[2], cv[0] + 12) if role != 3 else (cv[2] + 12, cv[1] + 12, cv[2], cv[1])): add(glock(m + 12), t0 + 3 * Q + j * S16, 0.055); add(reed(m, S16 * .9), t0 + 3 * Q + j * S16, 0.02)
    for k, m in enumerate(("D5", "Gb5", "A5", "B5", "D6")): add(glock(N[m] + 12), TITLE_T[k] + 0.02, 0.07)
    for st, (kind, a) in sfx_events():
        if kind == "whoosh": t = T(0.55); add(noise(0.55, 350, 3200, 20 + a) * np.sin(np.pi * t / 0.55) ** 2, st, 0.08 if a != 2 else 0.03)
        elif kind == "flop": add(thump(80 - 8 * a, .35), st, 0.42); t = T(0.35); add(noise(0.35, 200, 2200, 30 + a) * np.exp(-t * 12), st, 0.16)
        elif kind == "boing": t = T(0.4); f = 260 + 70 * a + 130 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7), st, 0.09)
        elif kind == "step": t = T(0.06); add(np.sin(2 * np.pi * (520 if a % 2 else 640) * t) * np.exp(-t * 60), st, 0.08)
        elif kind == "creak": t = T(0.45); f = 300 + 40 * np.sin(2 * np.pi * 4 * t) + 60 * a; add(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / .45) * (0.5 + .5 * np.sin(2 * np.pi * 31 * t)), st, 0.012)
        elif kind == "drip": add(slide(0.12, 900 + 200 * a, 1700 + 200 * a), st, 0.06)
        elif kind == "crack": t = T(0.2); add(noise(0.2, 900, 5000, 80) * np.exp(-t * 35), st, 0.1)
        elif kind == "pop": add(slide(0.09, 420 + 90 * a, 1000 + 180 * a), st, 0.09)
        elif kind == "bells": [add(glock((86, 90, 93, 98)[j % 4], .7), st + j * 0.09, 0.05) for j in range(8)]
        elif kind == "up": add(slide(0.45, 380 + 40 * a, 1100 + 80 * a), st, 0.045)
        elif kind == "down": add(slide(0.42, 760 - 60 * a, 300 - 30 * a), st, 0.05)
        elif kind == "ding": add(glock(N["A6"] + (0, 2, 5, 7)[a % 4], 1.0), st, 0.06)
        elif kind == "tada":
            for j, m in enumerate((74, 78, 81, 86, 90)): add(glock(m, 1.2), st + j * 0.055, 0.05)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]): add(glock(N[m], 0.8), L["syl"][k], 0.16)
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

# ---------------------------------------------------------------- the blanket den (one striped sheet that can stand, wobble, fall and rise)
DW, DH, DB = 1120, 900, 830
SHEET = {"blue": ((74, 144, 226), (255, 250, 238), (255, 200, 60)), "fix": ((74, 144, 226), (255, 250, 238), (255, 120, 150))}
def sheet_pt(u, v, q, wob):
    tx = 560 + (u - .5) * 230 + wob * 90; ty = DB - 610 + 20 * math.sin(math.pi * u); bx, by = 560 + (u - .5) * 830, DB + 6 * math.sin(u * 40)
    x = tx + (bx - tx) * v - (u - .5) * 170 * math.sin(math.pi * v); y = ty + (by - ty) * v
    hill = math.sin(math.pi * u) ** .6 * (0.72 + 0.28 * math.sin(u * 12 + 1))
    fx = 560 + (u - .5) * (820 + 130 * v); fy = DB - 14 - 190 * hill * (1 - v) + 16 * math.sin(u * 19) * v
    return x + (fx - x) * q, y + (fy - y) * q
@functools.lru_cache(maxsize=48)
def den_img(q20, w20, lit, door, pal, bulbs):
    q, wob = q20 / 20, w20 / 20; A, B, C = SHEET[pal]
    def f(d, s):
        for sg in (-1, 1):                    # wooden poles
            a0, b0 = (560 + sg * 150, DB), (560 - sg * 48 + wob * 95, DB - 690); a1, b1 = (560 + sg * 500, DB - 8), (560 + sg * 170, DB - 40); line(d, s, [lerp(a0, a1, q), lerp(b0, b1, q)], WOOD, 24); e = lerp(b0, b1, q); ell(d, s, (e[0] - 17, e[1] - 17, e[0] + 17, e[1] + 17), fill=(208, 146, 88))
        n = 12; vs = [k / 10 for k in range(11)]
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n; us = [u0 + (u1 - u0) * k / 4 for k in range(5)]
            pts = [sheet_pt(u, 0, q, wob) for u in us] + [sheet_pt(u1, v, q, wob) for v in vs] + [sheet_pt(u, 1, q, wob) for u in us[::-1]] + [sheet_pt(u0, v, q, wob) for v in vs[::-1]]
            poly(d, s, pts, fill=A if i % 2 == 0 else B)
        if q < 0.5:                            # doorway
            z = 1 - 2 * q; ax, ay = 560 + wob * 42, DB - 420 * z; w = 165 * (0.35 + 0.65 * door) * z
            hole = bez((ax, ay), (ax - w * .35, ay + 170 * z), (560 - w, DB - 120), (560 - w * 1.15, DB + 2)) + bez((560 + w * 1.15, DB + 2), (560 + w, DB - 120), (ax + w * .35, ay + 170 * z), (ax, ay))
            poly(d, s, hole, fill=(255, 206, 110) if lit else (52, 66, 130))
            if lit: poly(d, s, [(560 + (x - 560) * .72, DB + (y - DB) * .8) for x, y in hole], fill=(255, 230, 160))
            for sg in (-1, 1):                 # turned-back flaps
                poly(d, s, bez((ax, ay), (ax + sg * w * .35, ay + 170 * z), (560 + sg * w, DB - 120), (560 + sg * w * 1.15, DB + 2)) + [(560 + sg * (w * 1.15 + 62), DB + 2), (560 + sg * (w * .9 + 44), DB - 150 * z)], fill=C)
        for i in range(n + 1): x, y = sheet_pt(i / n, 1, q, wob); ell(d, s, (x - 13, y - 13, x + 13, y + 13), fill=C)
        if q > 0.5:
            for u0 in (0.24, 0.5, 0.77): line(d, s, [sheet_pt(u0 + .03 * math.sin(v * 5), v, q, wob) for v in (0.15, .3, .45, .6, .75)], (60, 116, 190), 6)
        if pal == "fix":                       # patches + flag
            x, y = sheet_pt(.2, .72, q, wob); d.rounded_rectangle([(x - 42) * s, (y - 42) * s, (x + 42) * s, (y + 42) * s], int(10 * s), fill=(255, 214, 90)); poly(d, s, star_pts(x, y, 28), fill=WHITE)
            x, y = sheet_pt(.8, .72, q, wob); d.rounded_rectangle([(x - 42) * s, (y - 42) * s, (x + 42) * s, (y + 42) * s], int(10 * s), fill=(255, 140, 170)); ell(d, s, (x - 24, y - 20, x + 1, y + 5), fill=WHITE); ell(d, s, (x - 1, y - 20, x + 24, y + 5), fill=WHITE); poly(d, s, [(x - 23, y - 2), (x + 23, y - 2), (x, y + 26)], fill=WHITE)
        for k in range(bulbs):
            u = (k + .5) / 9; x, y = sheet_pt(u, .34 + .13 * math.sin(math.pi * u), q, wob); c = ((255, 224, 90), (255, 130, 150), (130, 235, 190))[k % 3]; ell(d, s, (x - 17, y - 17, x + 17, y + 17), fill=c if lit else (196, 200, 214)); ell(d, s, (x - 8, y - 9, x + 1, y), fill=WHITE)
    return aa_layer((DW, DH), f)
def draw_den(img, x, base, s=1.0, q=0.0, wob=0.0, lit=False, door=1.0, pal="blue", bulbs=0):
    spr = den_img(int(round(q * 20)), int(round(wob * 20)), lit, round(door, 1), pal, bulbs)
    if s != 1.0: spr = spr.resize((int(DW * s), int(DH * s)), Image.BILINEAR)
    shadow(img, x, base + 4, 960 * s, 1, 60); comp(img, spr, x - spr.width / 2, base - DB * s)

@functools.lru_cache(None)
def cushion(col, k=1.0):
    def f(d, s0):
        s = s0 * k; pts = bez((14, 16), (70, 34), (170, 34), (226, 16)) + bez((226, 16), (212, 60), (212, 110), (226, 154)) + bez((226, 154), (170, 138), (70, 138), (14, 154)) + bez((14, 154), (28, 110), (28, 60), (14, 16))
        poly(d, s, pts, fill=col); line(d, s, pts, darker(col, 34), 7)
        for a, b in (((120, 85), (70, 62)), ((120, 85), (172, 62)), ((120, 85), (72, 112)), ((120, 85), (170, 112))): line(d, s, [a, b], darker(col, 26), 4)
        ell(d, s, (107, 72, 133, 98), fill=WHITE)
    return aa_layer((int(240 * k), int(170 * k)), f)

# ---------------------------------------------------------------- attic room
ROOM = {  # wall, wall pattern, beam, floor, floor line, rug, rug ring, window sky
    "oops": ((255, 222, 140), (255, 208, 112), (190, 122, 72), (232, 168, 108), (212, 146, 88), (255, 120, 100), (255, 246, 226), ((120, 205, 255), (200, 238, 255))),
    "feel": ((150, 176, 214), (138, 164, 204), (104, 108, 150), (128, 134, 176), (114, 120, 164), (92, 118, 186), (190, 206, 240), ((116, 134, 168), (164, 180, 208))),
    "sorry": ((255, 206, 200), (255, 192, 190), (186, 112, 112), (226, 160, 140), (208, 140, 122), (255, 146, 170), (255, 240, 236), ((150, 214, 255), (255, 236, 214))),
    "fix": ((160, 224, 200), (144, 212, 188), (160, 110, 80), (220, 168, 120), (202, 148, 102), (72, 160, 170), (240, 252, 240), ((255, 190, 130), (255, 226, 170))),
    "dusk": ((92, 78, 150), (82, 68, 138), (66, 46, 98), (110, 78, 128), (96, 66, 114), (190, 90, 140), (255, 210, 190), ((40, 44, 104), (96, 84, 160))),
}
@functools.lru_cache(None)
def room(th, zoom=1.0, winx=540):
    wall, pat, beam, flo, fl, rug, ring, wsky = ROOM[th]
    img = Image.new("RGBA", (W, H), wall + (255,)); d = ImageDraw.Draw(img)
    for j in range(13):                       # little leaf-diamond wallpaper
        for i in range(10): x, y = 60 + i * 120 + (60 if j % 2 else 0), 60 + j * 90; d.polygon([(x, y - 20), (x + 12, y), (x, y + 20), (x - 12, y)], fill=pat)
    cz = 640; r = 150                         # round attic window
    big = vgrad(wsky[0], wsky[1], 2 * r, 2 * r); m = Image.new("L", (4 * r, 4 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 4 * r, 4 * r], fill=255)
    wd = ImageDraw.Draw(big)
    if th == "dusk": stars_field(wd, 30, (0, 0, 2 * r, 2 * r), 4, 4); wd.ellipse([170, 60, 240, 130], fill=(255, 240, 190))
    elif th == "feel": cloud(wd, 110, 100, 1.1, (196, 204, 224)); cloud(wd, 220, 170, .9, (180, 190, 214))
    else: cloud(wd, 90, 190, .8); cloud(wd, 230, 110, .6)
    d.ellipse([winx - r - 24, cz - r - 24, winx + r + 24, cz + r + 24], fill=beam); img.paste(big, (winx - r, cz - r), m.resize((2 * r, 2 * r), Image.LANCZOS)); d.rectangle([winx - 7, cz - r, winx + 7, cz + r], fill=beam); d.rectangle([winx - r, cz - 7, winx + r, cz + 7], fill=beam)
    for sg in (-1, 1):                        # sloping roof beams
        a, b = 540 + sg * 230, 540 + sg * 560; d.polygon([(a, -10), (540 + sg * 700, -10), (540 + sg * 700, 900), (b, 860)], fill=darker(wall, 26))
        for off in (0, 190): d.line([(a + sg * off, -10), (b + sg * off, 860 - off * 0.0)], fill=beam, width=40)
    d.rectangle([0, 1096, W, 1124], fill=lighter(beam, 26)); d.rectangle([0, 1120, W, H], fill=flo)
    for k in range(-6, 19): d.line([(540 + (k * 90 - 540) * 0.62, 1120), (540 + (k * 90 - 540) * 2.4, H)], fill=fl, width=5)
    d.ellipse([20, 1140, 1060, 1330], fill=rug); d.ellipse([70, 1156, 1010, 1312], outline=ring, width=12)
    if zoom != 1.0: z = int(W / zoom); h2 = int(H / zoom); x0 = int(max(0, min(W - z, winx - z / 2))); img = img.crop((x0, 1240 - int(1240 / zoom), x0 + z, 1240 - int(1240 / zoom) + h2)).resize((W, H), Image.LANCZOS)
    return img
def rain(img, t, cx, cy, r, n=22):
    lay = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(3)
    for k in range(n):
        x = rng.uniform(0, 2 * r); y = (rng.uniform(0, 2 * r) + t * 420) % (2 * r + 40) - 20
        if (x - r) ** 2 + (y - r) ** 2 < (r - 16) ** 2: d.line([(x, y), (x - 5, y + 22)], fill=(226, 238, 255, 230), width=5)
    comp(img, lay, cx - r, cy - r)
def dust(img, t, st, x, y, spread=420, n=10, seed=1, dur=0.8):
    q = (t - st) / dur
    if not 0 <= q < 1: return
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        sg = 1 if k % 2 else -1; xx = x + sg * spread * (0.35 + 0.65 * _sm(q * 1.4)) * rng.uniform(.6, 1); yy = 300 - rng.uniform(10, 150) * q; r = rng.uniform(30, 62) * (0.5 + q * .7); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, int(220 * (1 - q) ** 1.2)))
    comp(img, lay, 0, y - 300)
@functools.lru_cache(None)
def heart_img(crack=0, plaster=False, size=300):
    k = size / 300
    def f(d, s0):
        s = s0 * k; pts = bez((150, 270), (20, 170), (6, 40), (84, 34)) + bez((84, 34), (124, 32), (146, 58), (150, 86)) + bez((150, 86), (154, 58), (176, 32), (216, 34)) + bez((216, 34), (294, 40), (280, 170), (150, 270)); o = [(150 + (x - 150) * 1.07, 150 + (y - 150) * 1.07) for x, y in pts]
        poly(d, s, o, fill=WHITE); poly(d, s, pts, fill=(255, 92, 128)); ell(d, s, (66, 66, 106, 104), fill=(255, 176, 194))
        if crack: line(d, s, [(150, 84), (128, 126), (170, 160), (138, 204), (154, 262)][: 2 + crack], (120, 26, 66), 13)
        if plaster:
            for a in (0.6,):
                c, n = math.cos(a), math.sin(a); R = lambda x, y: (150 + x * c - y * n, 150 + x * n + y * c); L, w = 96, 30; line(d, s, [R(-L + w, 0), R(L - w, 0)], (255, 214, 164), 2 * w)
                for x in (-L + w, L - w): p = R(x, 0); ell(d, s, (p[0] - w, p[1] - w, p[0] + w, p[1] + w), fill=(255, 214, 164))
                poly(d, s, [R(-26, -26), R(26, -26), R(26, 26), R(-26, 26)], fill=(255, 238, 212))
                for x, y in ((-10, -10), (10, -10), (-10, 10), (10, 10)): p = R(x, y); ell(d, s, (p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=(226, 170, 120))
    return aa_layer((size, size), f)

# ---------------------------------------------------------------- MAKE IT RIGHT strip: a needle stitches four badges together
def strip_icon(d, th, x, y):
    if th == "oops": d.polygon([(x - 40, y + 26), (x - 26, y - 4), (x - 8, y + 6), (x + 8, y - 14), (x + 26, y + 2), (x + 40, y + 26)], fill=WHITE); d.polygon([(x - 8, y + 6), (x + 8, y - 14), (x + 12, y + 26), (x - 10, y + 26)], fill=(74, 144, 226)); d.line([(x - 30, y - 32), (x + 34, y - 20)], fill=WOOD, width=9)
    elif th == "feel": d.polygon([(x, y - 40), (x + 25, y + 6), (x - 25, y + 6)], fill=WHITE); d.ellipse([x - 27, y - 14, x + 27, y + 38], fill=WHITE); d.arc([x - 15, y + 8, x + 15, y + 30], 200, 340, fill=DEEP, width=5); d.ellipse([x - 13, y - 4, x - 5, y + 5], fill=DEEP); d.ellipse([x + 5, y - 4, x + 13, y + 5], fill=DEEP)
    elif th == "sorry": d.rounded_rectangle([x - 42, y - 34, x + 42, y + 18], 18, fill=WHITE); d.polygon([(x - 22, y + 14), (x + 2, y + 14), (x - 26, y + 40)], fill=WHITE); heart(d, x, y - 6, 20, (255, 92, 128))
    else: comp_i = heart_img(0, True, 88); d._image.alpha_composite(comp_i, (int(x - 44), int(y - 44)))
def draw_strip(img, t, now=None, final=False):
    lay = Image.new("RGBA", (880, 156), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([0, 0, 879, 155], 44, fill=(255, 255, 255, 165)); comp(img, lay, 100, 252); d = ImageDraw.Draw(img); y = 330; xs = [211 + k * 219 for k in range(4)]
    i = 3 if final else THEMES.index(now); q = 1.0 if final else min(1, max(0, (t - verse_t(now)) / 0.7)); nx = xs[0] if (i == 0 and not final) else (xs[i] if final else xs[i - 1] + 219 * _sm(q))
    for a in range(xs[0], xs[3], 30): d.line([(a, y), (a + 16, y)], fill=(200, 206, 226), width=8)
    for a in range(xs[0], int(nx), 30): d.line([(a, y), (min(nx, a + 16), y)], fill=(236, 70, 110), width=10)
    for k, th in enumerate(THEMES):
        x = xs[k]; on = k <= i and (k < i or q > .85 or k == 0); act = on and th == now; r = 62 + (5 * abs(math.sin(t * 4)) if act else 0)
        d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=WHITE); d.ellipse([x - r, y - r, x + r, y + r], fill=TCOL[th] if on else (206, 211, 230))
        if on: strip_icon(d, th, x, y)
        else: outlined(d, (x, y), str(k + 1), font(64, True), WHITE, stroke=(150, 156, 190), sw=6, anchor="mm")
    if not final and 0 < q < 1 and i: d.line([(nx - 10, y + 6), (nx + 56, y - 34)], fill=(120, 130, 160), width=9)

LABEL = {"oops": "OOPS!", "feel": "OH NO...", "sorry": "SAY SORRY", "fix": "LET'S FIX IT!"}
SUB = {"oops": ["Bunny built a den!", "Too fast, Pip!", "Wibble, wobble!", "Down it goes!"], "feel": ["Bunny feels sad", "Drip, drop", "Pip feels sad too", "Pip stays to help"],
       "sorry": ["Nice and slow", "Say it with me!", "Hurt or sad?", "Ask: can I help?"], "fix": ["Count with Pip!", "Up, up, up!", "Soft and glowy!", "All together!"]}
def role_at(th, t): return max([0] + [k for k in range(4) if t >= line_t(th, k) - 0.2])
def headline(img, s, sub, col, q):
    d = ImageDraw.Draw(img); f = fit_font(d, s, int(124 * (0.6 + 0.4 * q)), 1000)
    outlined(d, (540, 92), s, f, col, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, 92), s, f, col, stroke=DEEP, sw=10, anchor="mm"); outlined(d, (540, 200), sub, fit_font(d, sub, 60, 960), WHITE, stroke=DEEP, sw=8, anchor="mm")
def draw_label(img, t, th):
    headline(img, LABEL[th], SUB[th][role_at(th, t)], TCOL[th], ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))); draw_strip(img, t, th)

# ---------------------------------------------------------------- lyrics
COLW = {"bunny": BUNC, "bunny's": BUNC, "pip": PIPC, "pip's": PIPC, "built": YEL, "blanket": (120, 180, 255), "den": YEL, "ran": ORANGE, "round": ORANGE, "wobble": PINK, "slip": YEL, "hop": PINK, "down": AQUA, "tumbled": ORANGE, "flop": YEL, "oops": (255, 130, 80),
        "ears": PINK, "droopy": LAV, "low": LAV, "tear": AQUA, "wet": AQUA, "flow": AQUA, "heart": (255, 110, 150), "sad": (130, 180, 255), "not": (255, 100, 100), "hide": ORANGE, "slowly": LEAF, "walk": LEAF, "gently": PINK, "say": YEL, "sorry": (255, 120, 175), "way": YEL,
        "hurt": (255, 120, 110), "help": LEAF, "glad": YEL, "hold": ORANGE, "corners": (120, 180, 255), "one": YEL, "two": PINK, "three": LEAF, "lift": YEL, "up": PINK, "see": PIPC, "cushions": PINK, "lights": YEL, "glow": GOLD, "bigger": ORANGE, "better": LEAF, "go": YEL, "happen": ORANGE, "okay": LEAF, "helps": LEAF, "mend": PINK, "day": YEL}
def current_line(t): return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)
def lyric_col(w): return COLW.get(_key(w), WHITE)
def draw_lyrics(img, t):
    L = current_line(t)
    if L is not None: draw_word_panel(img, t, [w for w, n in L["words"]], L["wt"], lyric_col)

# ---------------------------------------------------------------- scenes
def wave_flip(t, on=True): return (120 if math.floor(beat_info(t)[0] * 2) % 2 == 0 else 60) if on else None
def speech(img, t, st, words, times, x, y, tail, col=PINK, size=96):
    """speech bubble that grows a word at a time."""
    p = pop_in(t, st, 0.3)
    if p <= 0: return
    d = ImageDraw.Draw(img); f = font(size, True); full = " ".join(words); tw = d.textlength(full, font=f); w, h = (tw / 2 + 46) * min(1.05, p), (size * .5 + 42) * min(1.05, p)
    for c, e in ((col, 9), (WHITE, 0)): d.polygon([(x - 34 - e + tail[0] * .1, y + h - 12), (x + 34 + e + tail[0] * .1, y + h - 12), (x + tail[0], y + h + tail[1] + e * 1.4)], fill=c); d.rounded_rectangle([x - w - e, y - h - e, x + w + e, y + h + e], 50, fill=c)
    d.polygon([(x - 34 + tail[0] * .1, y + h - 14), (x + 34 + tail[0] * .1, y + h - 14), (x + tail[0], y + h + tail[1])], fill=WHITE)
    if p < .7: return
    xx = x - tw / 2
    for wd, s in zip(words, times):
        if t >= s: outlined(d, (xx, y + 4 - 14 * pulse(t, [s], .25)), wd, f, col, stroke=DEEP, sw=6, anchor="lm")
        xx += d.textlength(wd + " ", font=f)

def scene_intro(t):
    img = room("oops").copy(); q = 0.0 if t < 0.1 else min(1, ((t - 0.1) / 0.42) ** 1.6); draw_den(img, 540, 1200, 1.0, q, 0.7 * min(1, t / .15) * (1 - q)); dust(img, t, 0.42, 540, 1200, 480, 14, 2, 1.0)
    hops = [0.45] + TITLE_T[2:3]; done = TITLE_T[-1]; jm = hop_arc(t, hops, .4, 70); fl = 120 if t < 1.0 else (wave_flip(t) if t > done else 40)
    draw_bun(img, 170, 1240, .95, arms="up" if t < 1.2 else "down", mood="happy" if t > done or t < .25 else "sad", droop=.35 if 1.2 < t < done else 0, hop=jm * .6)
    pip_std(img, t, 540, 1262, .95, flip=fl, joy=t > done, lift=jm, expr=None if t > done or t < .5 else "worry"); p = pop_in(t, 0.62, .4)
    draw_chick(img, t, 890, 1250, 1.1, wing=True, hop=hop_arc(t, [0.7, 1.4], .4, 90))
    d = ImageDraw.Draw(img)
    if t < 0.86: s = "OOPS!"; outlined(d, (540, 190), s, font(int(260 * (.8 + .2 * ease_back(min(1, t / .2)))), True), (255, 120, 70), stroke=WHITE, sw=26, anchor="mm"); outlined(d, (540, 190), s, font(int(260 * (.8 + .2 * ease_back(min(1, t / .2)))), True), (255, 120, 70), stroke=DEEP, sw=15, anchor="mm"); outlined(d, (540, 400), "What should Pip do?", font(84, True), YEL, stroke=DEEP, sw=11, anchor="mm")
    else:
        sc = 0.5 + 0.5 * ease_back(min(1, (t - 0.86) / 0.45))
        for s, y, sz, c in (("OOPS!", 118, 190, (255, 120, 70)), ("Say Sorry with Pip!", 278, 112, PIPC)): f = fit_font(d, s, int(sz * sc), 1000); outlined(d, (540, y), s, f, c, stroke=WHITE, sw=17, anchor="mm"); outlined(d, (540, y), s, f, c, stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 400), "A kindness story", font(int(68 * sc), True), YEL, stroke=DEEP, sw=9, anchor="mm"); draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col); hearts_up(img, t, done, 540, 760, 1.6, 7, 3)
    return img

def scene_oops(t):
    th = "oops"; img = room(th).copy(); bt, dn = wi(th, 0, 1), wi(th, 0, 4); r0, w0, w1, sl, hp = line_t(th, 1), wi(th, 2, 0), wi(th, 2, 1), wi(th, 2, 2), wi(th, 2, 4); F = flops(); fall = line_t(th, 3)
    if t < fall: q = 1 - _sm((t - bt + .1) / max(.4, dn - bt)); q = max(0, q)
    else:
        q = 0.12 * _sm((t - fall) / max(.2, F[0] - fall))
        for f_, z in zip(F, (.45, .8, 1.0)): 
            if t >= f_ - .12: q = q + (z - q) * _sm((t - f_ + .12) / .16)
    wob = 0
    if w0 <= t < fall + .3: wob = (0.35 + 0.5 * _sm((t - w0) / (sl - w0))) * math.sin((t - w0) * 7.5) 
    run = r0 - .15 <= t < w0
    if run:
        a = math.pi + (t - r0) * 2 * math.pi / ((w0 - r0) / 2); px, py, dep = 540 + 420 * math.cos(a), 1196 + 48 * math.sin(a), math.sin(a); k = .5 + .1 * dep; fl = 120 if int(t * 8) % 2 else 40; right = dep < 0
        pp = lambda: draw_pip(img, t, px, py, k, 30, 9, fl, lean=-13 if right else 13, joy=True)
        if dep < 0: pp()
    draw_den(img, 540, 1190, .98, q, wob, door=.8)
    if run:
        if dep >= 0: pp()
        d = ImageDraw.Draw(img); sg = -1 if right else 1
        for j in range(3): d.rounded_rectangle([min(px + sg * 90, px + sg * 180), py - 170 + j * 46, max(px + sg * 90, px + sg * 180), py - 160 + j * 46], 5, fill=WHITE)
        for j, i in enumerate((2, 4)): burst2(img, t, wi(th, 1, i), "ZOOM!", (250, 800)[j], 560, (ORANGE, PINK)[j], .8, 100)
    bx = 175; scared = t >= w0
    if t < r0: h = hop_arc(t, [bt, dn], .4, 50); draw_bun(img, 190 if t < dn else 200, 1238, .95, arms="up" if t < dn + .9 else "down", hop=h); burst2(img, t, dn, "TA-DA!", 540, 500, YEL, 1.0, 120, DEEP); twinkles(img, t, dn, (200, 520, 900, 1100), 12, 1.2, 3); draw_chick(img, t, 890, 1240, 1.0, wing=t > dn, hop=hop_arc(t, [dn + .1, dn + .5], .35, 40))
    else:
        if t < fall: draw_chick(img, t, 540, 1186, .8, wing=scared and int(t * 6) % 2 == 0, no_shadow=True) if t >= r0 and not run else None
        draw_bun(img, 135, 1240, .8, arms="up" if scared and t < F[2] + .4 else "down", mood="sad" if scared else "happy", droop=.3 * _sm((t - F[2]) / .5) if t > F[2] else 0)
        if not run:
            sp = _sm((t - sl) / .4); x = 1000 - 70 * _sm((t - w0) / .6) - 90 * sp; ln = 24 * sp * (1 - _sm((t - hp) / .4)); lift = hop_arc(t, [hp], .5, 150) + hop_arc(t, F, .3, 34)
            if sl - 1.0 < t < hp + .4: cu = cushion((255, 190, 70), .8); put(img, cu, x + 5 + 70 * sp, 1236, 8)
            pip_std(img, t, x, 1240, .72, flip=120 if t > sl else (60 if int(t * 5) % 2 else 20), lean=ln, lift=lift, expr="worry" if t > w0 + .2 else None)
    for j, f_ in enumerate(F): dust(img, t, f_, 540, 1195, 380 + 60 * j, 10 + 3 * j, 5 + j); burst2(img, t, f_, "FLOP!", (300, 760, 540)[j], (600, 680, 520)[j], (ORANGE, PINK, YEL)[j], .75, (100, 110, 150)[j], DEEP if j == 2 else WHITE)
    if t >= F[2] + .25: p = ease_back(min(1, (t - F[2] - .25) / .35)); draw_chick(img, t, 560, 1040 + 90 * (1 - p), .85, no_shadow=True); pc = den_img(20, 0, False, .8, "blue", 0); s = pc.resize((int(DW * .98), int(DH * .98)), Image.BILINEAR); cut = s.crop((330, int(DB * .98) - 150, 790, int(DB * .98) + 12)); m = Image.new("L", cut.size, 0); ImageDraw.Draw(m).rectangle([0, 12, cut.width, cut.height], fill=255); cut.putalpha(ImageChops.multiply(cut.getchannel("A"), m)); comp(img, cut, 540 - s.width / 2 + 330, 1190 - 150)
    if scared and t < fall: burst2(img, t, w0, "WOBBLE!", 330, 540, PINK, .8, 92); burst2(img, t, w1, "WOBBLE!", 720, 600, ORANGE, .8, 92)
    draw_label(img, t, th); return img

def tear_drop(d, x, y, r):
    for e, c in ((5, WHITE), (0, (90, 180, 255))): d.polygon([(x, y - (r + e) * 1.9), (x + (r + e) * .9, y - 2), (x - (r + e) * .9, y - 2)], fill=c); d.ellipse([x - r - e, y - r - e, x + r + e, y + r + e], fill=c)
    d.ellipse([x - r * .5, y - r * .2, x - r * .05, y + r * .3], fill=WHITE)
def scene_feel(t):
    th = "feel"; l3, l4 = line_t(th, 2) - .15, line_t(th, 3) - .15
    if t < l3:                # Bunny close-up beside the heap
        img = room(th, 1.0, 800).copy(); rain(img, t, 800, 640, 150); draw_den(img, 800, 1195, .82, 1.0); dq = _sm((t - wi(th, 0, 1)) / max(.4, wi(th, 0, 4) - wi(th, 0, 1) + .3)); pt = draw_bun(img, 380, 1245, 1.72, mood="sad", droop=dq, hop=-3 * math.sin(t * 5))
        tr, fw = wi(th, 1, 2), wi(th, 1, 5)
        if t >= tr:
            q = min(1, (t - tr) / max(.3, fw + .25 - tr)); d = ImageDraw.Draw(img); a, b = pt(172, 186), pt(196, 392); g = min(1, (t - tr) / .3); e = q ** 1.7
            if q < 1: tear_drop(d, a[0] + (b[0] - a[0]) * e + 8, a[1] + (b[1] - a[1]) * e, 24 * g)
            else:
                z = (t - fw - .25) / .7
                if z < 1:
                    for k in range(2): r = 110 * z * (1 - .4 * k); d.ellipse([b[0] - r, b[1] - r * .25, b[0] + r, b[1] + r * .25], outline=(150, 210, 255), width=7)
        burst2(img, t, wi(th, 1, 5) + .22, "drip...", 700, 930, (130, 200, 255), .9, 84); draw_chick(img, t, 930, 1245, .95, hop=0)
    elif t < l4:              # Pip close-up: a sore heart
        img = room(th, 1.5, 540).copy(); glows(img, [(540, 820, 620, (255, 170, 200), 60)]); hr, sd = wi(th, 2, 1), wi(th, 2, 4); p = pop_in(t, hr - .1, .4)
        pip_std(img, t, 330, 1262, 1.28, flip=5, expr="sad", bob_amp=5, sway=2, pose="hug" if t > sd else None, mouth=None)
        if p > 0:
            d = ImageDraw.Draw(img)
            for x, y, r in ((545, 850, 20), (605, 800, 30)): d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
            r = 215 * min(1.1, p); d.ellipse([800 - r, 660 - r, 800 + r, 660 + r], fill=WHITE); c = 0 if t < sd - .1 else 1 + min(2, int((t - sd + .1) / .14)); h = heart_img(c, False, 300); beat = 1 + .07 * abs(math.sin(t * 5)); h = h.resize((int(300 * beat),) * 2, Image.LANCZOS)
            if p > .8: put(img, h, 800 + (7 * math.sin(t * 40) if sd <= t < sd + .4 else 0), 665, 0)
    else:                     # stay, don't hide
        img = room(th, 1.0, 540).copy(); rain(img, t, 540, 640, 150); no, rn, hd = wi(th, 3, 2), wi(th, 3, 3), wi(th, 3, 6); d = ImageDraw.Draw(img)
        d.rounded_rectangle([40, 700, 330, 1196], 30, fill=(86, 74, 128)); d.rounded_rectangle([62, 722, 308, 1196], 20, fill=(128, 108, 176)); d.ellipse([268, 950, 296, 978], fill=GOLD); d.rounded_rectangle([90, 760, 280, 850], 16, fill=WHITE); outlined(d, (185, 806), "HIDE?", font(54, True), ORANGE, stroke=DEEP, sw=4, anchor="mm")
        if t >= no: p = min(1, (t - no) / .2); a = 100 * p; [d.line([(185 - a, 960 - sg * a), (185 + a, 960 + sg * a)], fill=c, width=w) for c, w in ((WHITE, 52), ((236, 62, 72), 34)) for sg in (-1, 1)]
        q = _sm((t - rn) / 1.0); sh = 16 * math.sin(t * 16) if no <= t < no + .55 else 0; pip_std(img, t, 470 + 60 * q + sh, 1245, .95, flip=20, expr="sad" if t < hd else "brave", lean=(9 if t < no else -6) * (1 - .3 * q)); draw_bun(img, 850, 1242, .95, mood="sad", droop=1.0)
        burst2(img, t, no, "NO!", 500, 560, (255, 90, 90), .8, 150)
        if t >= hd - .1: p = pop_in(t, hd - .1, .35); outlined(d, (560, 580), "I will help!", font(max(8, int(96 * min(1.1, p))), True), LEAF, stroke=DEEP, sw=10, anchor="mm")
    draw_label(img, t, th); return img

def scene_sorry(t):
    th = "sorry"; img = room(th, 1.0, 540).copy(); l2, l3, l4 = line_t(th, 1), line_t(th, 2) - .1, line_t(th, 3) - .1; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.polygon([(440, 640), (640, 640), (860, 1330), (220, 1330)], fill=(255, 246, 200, 70)); img.alpha_composite(lay); w0 = line_t(th, 0); q = min(1, max(0, (t - w0 + .1) / (l2 - w0 - .1))); x = 120 + 230 * q; bx = 800; gl = wi(th, 3, 5); done = t >= gl
    if t < l2 - .1:           # careful steps leave little prints
        d = ImageDraw.Draw(img)
        for k in range(6):
            fx = 110 + k * 44
            if fx < x - 20: yy = 1246 + (12 if k % 2 else -6); d.ellipse([fx - 15, yy - 6, fx + 15, yy + 6], fill=(255, 214, 200))
    droop = 1.0 - .4 * _sm((t - wi(th, 1, 2)) / .5) - .25 * _sm((t - wi(th, 2, 6)) / .5); droop = droop * (1 - _sm((t - gl) / .35)); mood = "shut" if done else "sad"
    hug = done and t > gl + .55; hx = 80 * _sm((t - gl - .4) / .4)
    draw_bun(img, bx - hx * 1.2, 1245, 1.25, arms="up" if done and not hug else ("hold" if t > l3 else "down"), mood=mood, droop=droop, hop=hop_arc(t, [gl, gl + .4], .36, 60))
    step = abs(math.sin((t - w0) * math.pi / .42)) * 26 if t < l2 - .1 else 0
    pip_std(img, t, x + hx * 1.6, 1255, 1.05, flip=(28 if t < wi(th, 3, 2) else 60) if not done else 100, lift=step, expr=None if done or t > wi(th, 1, 5) else "sad", joy=done or wi(th, 1, 5) <= t < l3, bob_amp=6, sway=3, lean=-4)
    if t < l2 - .1:
        for k in range(3): sound_bubble(img, t, w0 + .8 * k + .05, "step...", 260 + 60 * k, 700, LEAF, .7, 62)
    elif t < l3: speech(img, t, l2 - .1, ["I", "am", "sorry!"], [wi(th, 1, k) for k in range(3)], 420, 560, (-20, 80), (255, 100, 160), 112); hearts_up(img, t, wi(th, 1, 2) + .1, 700, 900, 1.4, 6, 4)
    elif t < l4:
        hu, sd = wi(th, 2, 2), wi(th, 2, 6); d = ImageDraw.Draw(img)
        for cx, st, lab, c in ((290, hu, "HURT?", (255, 120, 110)), (720, sd, "SAD?", (110, 165, 255))):
            p = pop_in(t, st - .1, .35)
            if p <= 0: continue
            r = 125 * min(1.08, p); act = c[2] == 255 and t > sd + .35; g = 8 * abs(math.sin(t * 7)) if act else 0; d.ellipse([cx - r - 12 - g, 590 - r - 12 - g, cx + r + 12 + g, 590 + r + 12 + g], fill=YEL if act else WHITE); d.ellipse([cx - r, 590 - r, cx + r, 590 + r], fill=c)
            if p < .8: continue
            if lab == "HURT?": put(img, plaster_img(), cx, 575, 12 * math.sin(t * 4))
            else: f = 575; d.ellipse([cx - 66, f - 66, cx + 66, f + 66], fill=(255, 226, 110)); d.ellipse([cx - 32, f - 24, cx - 14, f + 2], fill=INK); d.ellipse([cx + 14, f - 24, cx + 32, f + 2], fill=INK); d.arc([cx - 30, f + 18, cx + 30, f + 58], 200, 340, fill=INK, width=8); tear_drop(d, cx + 44, f + 26, 11)
            outlined(d, (cx, 700), lab, font(62, True), WHITE, stroke=DEEP, sw=8, anchor="mm")
    else:
        if t < gl - .05: speech(img, t, l4, ["Can", "I", "help?"], [wi(th, 3, 0), wi(th, 3, 1), wi(th, 3, 2)], 420, 560, (-20, 80), (60, 180, 110), 112)
        burst2(img, t, gl, "YES!", 780, 600, YEL, 1.0, 140, DEEP); hearts_up(img, t, gl + .3, 560, 860, 1.6, 9, 6); twinkles(img, t, gl, (200, 480, 900, 900), 12, 1.4, 5)
    draw_label(img, t, th); return img
@functools.lru_cache(None)
def plaster_img():
    def f(d, s):
        line(d, s, [(45, 105), (155, 45)], (255, 220, 170), 62)
        for x, y in ((45, 105), (155, 45)): ell(d, s, (x - 31, y - 31, x + 31, y + 31), fill=(255, 220, 170))
        poly(d, s, [(62, 62), (112, 34), (138, 88), (88, 116)], fill=(255, 244, 222))
        for x, y in ((88, 66), (110, 58), (92, 90), (114, 80)): ell(d, s, (x - 5, y - 5, x + 5, y + 5), fill=(226, 170, 120))
    return aa_layer((200, 150), f)

CU = [(255, 120, 140), (255, 200, 70), (130, 200, 120)]
def scene_fix(t):
    th = "fix"; n = [wi(th, 0, 3 + k) for k in range(3)]; lt = lift_t(); c0, ld_, gw = wi(th, 2, 0), wi(th, 2, 3), wi(th, 2, 5); go = in_t(); hold = _sm((t - verse_t(th)) / .5)
    dk = _sm((t - wi(th, 2, 2)) / .6); img = room(th).copy()
    if dk > 0: img = Image.blend(img, room("dusk"), dk)
    if t < lt - .12:          # three friends hold the blanket out flat
        up = [pulse(t, [n[k]], .4) for k in range(3)]; P = [(240, 1010 - 40 * up[0]), (560, 860 - 40 * up[1]), (890, 1010 - 40 * up[2])]; d = ImageDraw.Draw(img); draw_chick(img, t, 560, 905 - 40 * up[1], 1.0, wing=True, no_shadow=True)
        A, C, B_ = P[0], P[2], P[1]; sag = 90 + 12 * math.sin(t * 5); ny = 10
        pt = lambda u, v: (A[0] + (C[0] - A[0]) * u, (A[1] * (1 - u) + C[1] * u) + (sag * math.sin(math.pi * u)) * v * 1.6 - (A[1] - B_[1] - 25) * math.sin(math.pi * u) ** 1.3 * (1 - v) + 10 * math.sin(u * 14 + t * 4) * v)
        for i in range(ny):
            us = [i / ny + k / (4 * ny) for k in range(5)]; d.polygon([pt(u, 0) for u in us] + [pt(u, 1) for u in us[::-1]], fill=SHEET["blue"][0] if i % 2 == 0 else SHEET["blue"][1])
        for i in range(ny + 1): x, y = pt(i / ny, 1); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=SHEET["fix"][2])
        pip_std(img, t, 180, 1245, 1.0, flip=60, joy=t > n[2], lift=20 * up[0]); draw_bun(img, 940, 1242, 1.1, arms="hold", hop=20 * up[2])
        for k in range(3):
            if n[k] <= t < n[k] + .8: d = ImageDraw.Draw(img); p = ease_back(min(1, (t - n[k]) / .22)); outlined(d, ((250, 540, 830)[k], 590), str(k + 1), font(int(230 * p), True), (YEL, PINK, LEAF)[k], stroke=DEEP, sw=16, anchor="mm")
        draw_label(img, t, th); return img
    q = 1 - ease_back(min(1, max(0, (t - lt + .12) / .6))); q = max(0, q); wob = .3 * math.sin((t - lt) * 11) * math.exp(-(t - lt) * 3.5); lit = t >= ld_; nb = max(0, min(9, int((t - wi(th, 2, 2)) / .09))) if t > wi(th, 2, 2) else 0; big = 1.0 + .06 * _sm((t - line_t(th, 3) + .05) / .25)
    if lit: glows(img, [(540, 900, 640, (255, 206, 120), 90 + 14 * math.sin(t * 5))])
    draw_den(img, 540, 1190, big, q, wob, lit, 1.0, "fix", nb)
    if lit: glows(img, [(540, 1060, 260, (255, 226, 150), 80)])
    dust(img, t, lt + .3, 540, 1195, 440, 10, 9)
    cts = [c0, c0 + .3, wi(th, 2, 1)]; pos = [(255, 1190), (825, 1190), (540, 1216)]
    for k in range(3):
        if t >= cts[k] - .15: z = min(1, (t - cts[k] + .15) / .4); x, y = pos[k]; y2 = y - 520 * (1 - z) ** 1.6 - 40 * math.sin(math.pi * z); put(img, cushion(CU[k], .9), x + (0, 0, 0)[k], y2, 200 * (1 - z) * (1 if k % 2 else -1))
    def into(k, x0, y0, s):   # hop from the side into the doorway
        z = min(1, max(0, (t - go - .28 * k) / .45)); tx = (540, 412, 672)[k]; return x0 + (tx - x0) * _sm(z), y0 + (1200 - y0) * z, 150 * math.sin(math.pi * z), s + ((.62, .55, .62)[k] - s) * z, z
    hp = hop_arc(t, [lt, lt + .45, wi(th, 1, 6)], .38, 50); cheer = t < c0; bh = hop_arc(t, [wi(th, 3, 0), wi(th, 3, 1)], .36, 44); fl = 120 if cheer or t >= line_t(th, 3) else (60 if t < cts[2] + .3 else 20)
    x, y, l, s, z = into(1, 905, 1244, .92); draw_bun(img, x, y, s, arms="up" if cheer or z > 0 else "down", mood="shut" if dk > .5 else "happy", hop=l + hp + bh, sh=z < .9)
    x, y, l, s, z = into(2, 800, 1262, .8); draw_chick(img, t, x, y + 6, round(s, 2), wing=True if cheer or z > 0 else int(t * 4) % 2 == 0, hop=l + hp * .8 + bh, no_shadow=z > .9)
    x, y, l, s, z = into(0, 190, 1250, .86); pip_std(img, t, x, y + 6, s, flip=fl if z < 1 else wave_flip(t), joy=True, lift=l + hp + bh, no_shadow=z > .9)
    burst2(img, t, lt, "UP!", 540, 520, YEL, .8, 150, DEEP); burst2(img, t, ld_ + .05, "GLOW!", 540, 500, YEL, .9, 130, DEEP); burst2(img, t, wi(th, 3, 0), "BIGGER!", 540, 560, ORANGE, .7, 130, DEEP); burst2(img, t, wi(th, 3, 1), "BETTER!", 540, 560, LEAF, .7, 130, DEEP); twinkles(img, t, ld_, (150, 460, 950, 1150), 16, 1.6, 8)
    if t > go: confetti(img, t, go + .5, 1.6, 26, 4, 440)
    draw_label(img, t, th); return img

@functools.lru_cache(None)
def inside_bg():
    """inside the den: striped blanket walls meeting at the ridge, warm light."""
    def f(d, s):
        cx, cy = 270, 40; n = 22
        for i in range(n):
            a0, a1 = math.pi * (i / n) * 1.3 - .47, math.pi * ((i + 1) / n) * 1.3 - .47; d.polygon([(cx * s, cy * s)] + [((cx + 1200 * math.cos(a)) * s, (cy + 1200 * math.sin(a)) * s) for a in (a0, (a0 + a1) / 2, a1)], fill=(236, 150, 96) if i % 2 else (255, 214, 150))
        ell(d, s, (-120, 575, 660, 1200), fill=(196, 92, 120)); ell(d, s, (-80, 592, 620, 1200), fill=(214, 108, 134))
    img = Image.new("RGBA", (540, 960), (255, 206, 140, 255)); img.alpha_composite(aa_layer((540, 960), f)); return img.resize((W, H), Image.LANCZOS)
def scene_outro(t):
    end_t = 20 * BAR; l1 = line_t("outro", 1) - .1; hpn, ok, mn = wi("outro", 0, 2), wi("outro", 0, 4), wi("outro", 1, 3); img = inside_bg().copy(); glows(img, [(540, 760, 700, (255, 244, 200), 110)]); d = ImageDraw.Draw(img)
    rope = [(-20 + 1120 * q, 452 + 120 * math.sin(math.pi * 2 * q) ** 2) for q in np.linspace(0, 1, 60)]; d.line(rope, fill=(120, 70, 90), width=7)
    for k in range(10): x, y = rope[3 + 6 * k]; c = ((255, 230, 90), (255, 120, 150), (120, 235, 190))[k % 3]; glows(img, [(x, y + 24, 80, c, 90 + 60 * math.sin(t * 5 + k * 2))]); d = ImageDraw.Draw(img); d.ellipse([x - 19, y + 4, x + 19, y + 46], fill=c); d.ellipse([x - 9, y + 11, x + 1, y + 21], fill=WHITE)
    for x, y, c in ((190, 1240, CU[1]), (540, 1262, CU[0]), (880, 1240, CU[2])): put(img, cushion(c, 1.25), x, y)
    end = t >= end_t; hops = [end_t + .15, end_t + .8, end_t + 1.5] if end else [mn, wi("outro", 1, 5)]; fl = wave_flip(t) if end else (120 if t > mn else None)
    draw_bun(img, 190, 1226, 1.05, arms="up" if t > mn and int(t * 3) % 2 else "down", mood="shut" if t > ok else "happy", hop=hop_arc(t, hops, .38, 36), sh=False); draw_chick(img, t, 880, 1226, 1.15, wing=t > mn and int(t * 4) % 2 == 0, hop=hop_arc(t, [h + .15 for h in hops], .35, 34), no_shadow=True)
    pip_std(img, t, 540, 1240, 1.0 if end else .92, flip=fl, joy=t > ok, lift=hop_arc(t, hops, .4, 46), no_shadow=True)
    if not end:
        if t < l1: headline(img, "OOPS IS OKAY!", "We all make mistakes", (255, 140, 80), ease_back(min(1, (t - 18 * BAR) / .4 + .2)))
        else: headline(img, "SORRY HELPS!", "Say it, fix it, hug!", (255, 120, 170), ease_back(min(1, (t - l1) / .4)))
        draw_strip(img, t, None, True); p = pop_in(t, wi("outro", 0, 0), .4); crk = 0 if t >= mn + .1 else 3
        if p > 0: sz = int(220 * min(1.1, p) * (1 + .12 * pulse(t, [mn + .1, wi("outro", 1, 5)], .4))); h = heart_img(crk, t >= mn + .1, 220).resize((max(4, sz),) * 2, Image.LANCZOS); put(img, h, 540, 690, 5 * math.sin(t * 4)); twinkles(img, t, mn + .1, (380, 560, 700, 820), 12, 1.4, 5)
    else:
        d = ImageDraw.Draw(img); s2 = .6 + .4 * ease_back(min(1, (t - end_t) / .4)); outlined(d, (540, 170), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm"); outlined(d, (540, 335), "Be kind today!", font(int(90 * s2), True), (255, 130, 170), stroke=DEEP, sw=10, anchor="mm")
        outlined(d, (540, 1420), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm"); outlined(d, (540, 1515), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm"); confetti(img, t, end_t, 2.6, 26, 5, 420)
    return img

SCENE_FN = {"intro": scene_intro, "oops": scene_oops, "feel": scene_feel, "sorry": scene_sorry, "fix": scene_fix, "outro": scene_outro}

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

