"""Sing with Pip #43 — "Reindeer Facts with Pip!" — original SING-ALONG with a call-out refrain: 4 true reindeer facts.
Original rhyme, original tune (A major, 72 BPM, "Nordic folk pizzicato stomp": plucked string-quartet bounce (Karplus-Strong
pizzicato violins on the off-beat 8ths), pizzicato cello oom-pah bass, frame-drum stomps on 1+3, castanet clicks on 2+4,
jingle-shaker 8ths, bowed fiddle answer licks with vibrato; intro hook = four approaching hoof clip-clops + jingle shake +
a rising fiddle swoop).
Verses I-IV-I-V (A-D-A-E); intro D-E, outro D-E-A.
Format: SING-ALONG, the 4th line of every verse is the shared call-out refrain "Clip, clop! Reindeer, hip hooray!" (hoof-print
stamps on clip/clop, everyone hops). Fact 1 ANTLERS: a NEW original reindeer friend (brown coat, cream mane, dark nose, branchy
antlers) walks in, antlers grow + sparkle, a little bare tree compares the branches, MUM + DAD badges (reindeer are the only deer
where mums grow antlers too). Fact 2 CLICK, CLICK: Pip cups an ear, the reindeer's knees click as it walks (sound rings), a far-shore
herd sends click waves to each other and marches on together. Fact 3 MOSS LUNCH: head down to munch a lichen/moss clump bite by
bite, then digs with a front hoof (dirt flicks) and finds more moss. Fact 4 COSY & WARM: fluffy nose glows and breathes out warm
puffs, woolly coat fluff curls, Chick snuggles on its back, an EYE LENS shows gold summer eyes turning winter blue.
NEW device: REINDEER FACTS wooden sign strip (antler / click / moss / eye slots get a gold star as each fact ends, "n/4").
Pip identical to video #1.
"""
import math, wave, os, sys, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 72
E = 60 / BPM / 2
BAR = 8 * E
TOTAL_BARS = 21
DUR = TOTAL_BARS * BAR
SR = 44100
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_X = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"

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
MOSS = (176, 208, 150)
TAN = (205, 172, 120)
THEMES = ["antlers", "click", "moss", "cosy"]
TNAME = {"antlers": "FACT 1: ANTLERS!", "click": "FACT 2: CLICK, CLICK!", "moss": "FACT 3: MOSS LUNCH!", "cosy": "FACT 4: COSY & WARM!"}
TFACT = {"antlers": "mums AND dads grow antlers", "click": "their knees click when they walk",
         "moss": "they munch moss and dig with hooves", "cosy": "warm nose, woolly coat, blue eyes"}
TCOL = {"antlers": (255, 200, 120), "click": (130, 210, 255), "moss": (160, 225, 130), "cosy": (200, 170, 255)}

# ---------------------------------------------------------------- song data
N = {}
for o in (1, 2, 3, 4, 5, 6, 7):
    for i, nm in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]):
        N[f"{nm}{o}"] = 12 * (o + 1) + i
M1 = ["E5", "C#5", "E5", "A5", "G#5", "F#5", "E5"]
M2 = ["F#5", "A5", "F#5", "D5", "E5", "F#5", "A5"]
M3 = ["C#5", "E5", "A5", "C#6", "B5", "A5", "E5"]
M4 = ["E5", "E5", "B5", "G#5", "A5", "B5", "E5"]
MO1 = ["A5", "B5", "C#6", "E6", "C#6", "B5", "A5"]
MO2 = ["F#5", "E5", "D5", "F#5", "E5", "B4", "A4"]

REFRAIN = "Clip, clop! Rein-deer, hip hoo-ray!"
VERSES = [
    ("antlers", ["Rein-deer wear big ant-lers, see?", "Branch-y like a lit-tle tree!",
                 "Mums and dads both wear them, hey!", REFRAIN]),
    ("click", ["Hear that click-ing when they walk?", "That's how rein-deer friends can talk!",
               "Click, click, click, all on their way,", REFRAIN]),
    ("moss", ["Rein-deer munch on moss for lunch,", "Crunch-y, crunch-y, munch, munch, munch!",
              "Dig-ging with their hooves all day,", REFRAIN]),
    ("cosy", ["Fluff-y nose to warm the air,", "Thick warm coat of wool-ly hair!",
              "Eyes turn blue on win-ter days,", REFRAIN]),
]
OUTRO = ["Rein-deer facts are fun to know,", "Wave good-bye, it's time to go!"]
TITLE_WORDS = ["Reindeer", "facts", "with", "Pip!"]

LINES = []
def add_line(bar, text, mel, theme, role):
    words = [(w.replace("-", "").replace("~", "-"), w.count("-") + w.count("~") + 1) for w in text.split()]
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

SCENES = [("intro", 0, 2), ("antlers", 2, 6), ("click", 6, 10), ("moss", 10, 14), ("cosy", 14, 18), ("outro", 18, 21)]
EXTRA_ONSETS = []
TITLE_T = [0.9 + k * 1.2 * E for k in range(4)]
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
def done_t(th): return min(line_e(th, 3) + 0.2, verse_e(th) - 0.5)

def refrain_times(th):
    return dict(clip=wt1(th, 3, "clip"), clop=wt1(th, 3, "clop"), rein=wt1(th, 3, "reindeer"),
                hip=wt1(th, 3, "hip"), hooray=wt1(th, 3, "hooray"))

def outro_hits():
    return dict(facts=wt1("outro", 0, "facts"), fun=wt1("outro", 0, "fun"), know=wt1("outro", 0, "know"),
                wave=wt1("outro", 1, "wave"), goodbye=wt1("outro", 1, "goodbye"), time=wt1("outro", 1, "time"),
                go=wt1("outro", 1, "go"))

def prog(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur))

def sfx_events():
    ev = []
    th = "antlers"
    ev += [(wt1(th, 0, "antlers"), "grow"), (wt1(th, 0, "see"), "chime")]
    ev += [(wt1(th, 1, "branchy"), "tink"), (wt1(th, 1, "tree"), "chimes")]
    ev += [(wt1(th, 2, "mums"), "pop"), (wt1(th, 2, "dads"), "pop"), (wt1(th, 2, "hey"), "chime")]
    th = "click"
    ev += [(wt1(th, 0, "hear"), "boop")] + [(wt1(th, 0, "clicking") + j * 0.17, "click") for j in range(3)] + [(wt1(th, 0, "walk"), "steps")]
    ev += [(wt1(th, 1, "friends") + j * 0.2, "click") for j in range(2)] + [(wt1(th, 1, "talk"), "chime")]
    ev += [(st, "bigclick") for st in word_times(th, 2, "click")] + [(wt1(th, 2, "way"), "chimes")]
    th = "moss"
    ev += [(wt1(th, 0, "munch"), "crunch"), (wt1(th, 0, "moss"), "pop"), (wt1(th, 0, "lunch"), "chime")]
    ev += [(st, "crunch") for st in word_times(th, 1, "crunchy") + word_times(th, 1, "munch")]
    ev += [(wt1(th, 2, "digging"), "dig"), (wt1(th, 2, "hooves"), "dig"), (wt1(th, 2, "day"), "chimes")]
    th = "cosy"
    ev += [(wt1(th, 0, "nose"), "boop"), (wt1(th, 0, "air"), "exhale")]
    ev += [(wt1(th, 1, "coat"), "fluff"), (wt1(th, 1, "woolly"), "boing"), (wt1(th, 1, "hair"), "giggle")]
    ev += [(wt1(th, 2, "eyes"), "tink"), (wt1(th, 2, "blue"), "chimes"), (wt1(th, 2, "winter"), "brr")]
    for th in THEMES:
        r = refrain_times(th)
        ev += [(r["clip"], "clip"), (r["clop"], "clop"), (r["hip"], "pop"), (r["hooray"], "chimes"), (r["hooray"], "jingle")]
        ev.append((done_t(th), "stamp"))
    oh = outro_hits()
    ev += [(oh["fun"], "pop"), (oh["know"], "chime"), (oh["wave"], "chimes"), (oh["go"], "chimes")]
    return ev

# ---------------------------------------------------------------- audio
def midi_f(m): return 440 * 2 ** ((m - 69) / 12)

def make_music(n, with_lead=True):
    out = np.zeros(n)
    rng = np.random.default_rng(42)
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if j > i and i >= 0: out[i:j] += sig[: j - i] * g
    def T(d): return np.arange(int(d * SR)) / SR
    def env_ad(t, d, a=0.004, r=0.03):
        return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
    @functools.lru_cache(None)
    def logdrum(m, d=0.42):
        # pitched log drum: sine with a downward glide, woody 2nd partial, soft click
        t = T(d); f = midi_f(m)
        fr = f * (1 + 0.6 * np.exp(-t * 40))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 14) + 0.12 * np.sin(3.1 * ph) * np.exp(-t * 30)
        return y * np.exp(-t * 7) * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.04, 0, 1)
    @functools.lru_cache(None)
    def ks(m, d=0.6, bright=0.5):
        # Karplus-Strong clean guitar pluck
        f = midi_f(m); p = max(2, int(SR / f)); L = int(d * SR)
        buf = np.random.default_rng(m).uniform(-1, 1, p)
        buf = np.convolve(buf, np.ones(2) / 2, "same") * (0.6 + bright * 0.4)
        y = np.zeros(L); ring = buf.copy(); idx = 0
        for i in range(L):
            y[i] = ring[idx]
            nxt = (idx + 1) % p
            ring[idx] = 0.996 * 0.5 * (ring[idx] + ring[nxt])
            idx = nxt
        return y * np.clip((L / SR - np.arange(L) / SR) / 0.05, 0, 1)
    @functools.lru_cache(None)
    def kalimba(m, d=0.9):
        t = T(d); f = midi_f(m)
        y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 5.95 * t) * np.exp(-t * 22) + 0.15 * np.sin(2 * np.pi * f * 3.02 * t) * np.exp(-t * 9)
        return y * np.exp(-t * 4.2) * np.minimum(1, t / 0.002)
    @functools.lru_cache(None)
    def kick():
        t = T(0.25); fr = 46 + 75 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)
    @functools.lru_cache(None)
    def shaker(acc):
        t = T(0.07); x = np.random.default_rng(7 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(3) / 3, "same")
        return x * np.exp(-t * (55 if acc else 80)) * np.minimum(1, t / 0.012)
    @functools.lru_cache(None)
    def rim():
        t = T(0.06)
        return (np.sin(2 * np.pi * 1700 * t) * 0.6 + np.random.default_rng(3).standard_normal(len(t)) * 0.5) * np.exp(-t * 90)
    @functools.lru_cache(None)
    def clap():
        t = T(0.2); x = np.random.default_rng(11).standard_normal(len(t))
        x = np.convolve(x, [1, -0.6], "same")
        env = sum(np.exp(-np.clip(t - o, 0, None) * 60) * (t >= o) for o in (0, 0.011, 0.022)) * np.exp(-t * 14)
        return x * env * 0.5
    @functools.lru_cache(None)
    def talk(f0=170, up=1.45, d=0.32):
        # talking drum: pitch bends up then relaxes
        t = T(d); fr = f0 * (1 + (up - 1) * np.sin(np.pi * np.clip(t / (d * 0.6), 0, 1)) ** 2 * np.exp(-t * 2))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t * 6) * np.minimum(1, t / 0.004)
    def bell(m, d=1.0):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 2.8) * np.minimum(1, t * 600)
    def glock(m, d=0.9):
        t = T(d); f = midi_f(m)
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 12)) * np.exp(-t * 3.5) * np.minimum(1, t * 800)
    def bloop(f0=500, f1=1100, d=0.16):
        t = T(d); fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
    def boing(f=180, d=0.45):
        t = T(d); fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5))
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    def whoosh(d=0.5, sm=10):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(sm) / sm, "same") * 3
        return x * np.sin(np.pi * t / d) ** 2 * 0.35
    def breath(d, rising=True):
        t = T(d); x = np.convolve(rng.standard_normal(len(t)), np.ones(5) / 5, "same") * 2.2
        e = (t / d) ** 1.5 if rising else (1 - t / d) ** 1.2
        return x * e * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.06, 0, 1) * 0.35
    def knock(f=180):
        t = T(0.16)
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + 0.6 * np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, "same") * np.exp(-t * 60)
        return y
    def slidew(f0, f1, d):
        t = T(d); fr = f0 * (f1 / f0) ** (t / d)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.05, 0, 1)
    def heartbeat():
        t = T(0.22); fr = 55 + 30 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16)
    def chimes_up(st, g=0.04):
        for j, m in enumerate([87, 91, 94, 99, 103]): add(bell(m, 1.1), st + j * 0.06, g)
    @functools.lru_cache(None)
    def pizz(m, d=0.3):
        y = ks(m, d, 0.85)
        return y * np.exp(-np.arange(len(y)) / SR * 9)
    @functools.lru_cache(None)
    def cello(m, d=0.55):
        y = ks(m, d, 0.5)
        return y * np.exp(-np.arange(len(y)) / SR * 4)
    def fiddle(m, d, glide=None):
        t = T(d); f = midi_f(m)
        fr = f * (1 + 0.007 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / 0.2, 0, 1))
        if glide is not None: fr = fr * (glide ** (1 - np.clip(t / (d * 0.7), 0, 1)))
        ph = 2 * np.pi * np.cumsum(fr) / SR
        y = sum(np.sin(k * ph) * (0.75 ** k) / k ** 0.5 for k in range(1, 9))
        return y * np.minimum(1, t / 0.05) * np.clip((d - t) / 0.08, 0, 1)
    @functools.lru_cache(None)
    def fdrum():
        t = T(0.4); fr = 62 + 55 * np.exp(-t * 22)
        y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7)
        return y + np.random.default_rng(5).standard_normal(len(t)) * np.exp(-t * 70) * 0.25
    @functools.lru_cache(None)
    def jingle(acc=False):
        t = T(0.2); x = np.random.default_rng(9 + acc).standard_normal(len(t))
        x = x - np.convolve(x, np.ones(2) / 2, "same")
        bl = sum(np.sin(2 * np.pi * f * t + j) for j, f in enumerate((4900, 6150, 7400))) * 0.35
        return (x * 0.5 + bl) * np.exp(-t * (18 if acc else 30)) * np.minimum(1, t / 0.004)
    @functools.lru_cache(None)
    def castanet():
        t = T(0.05)
        return (np.sin(2 * np.pi * 2300 * t) * 0.7 + np.random.default_rng(4).standard_normal(len(t)) * 0.4) * np.exp(-t * 140)
    def clipclop(st, g=0.22):
        add(knock(640), st, g); add(knock(470), st + 0.14, g * 0.85)
    def crunch(st, g=0.16):
        for j in range(5):
            x = rng.standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / SR * 90)
            add(x, st + j * 0.035 + rng.uniform(0, 0.01), g * (1 - j * 0.12))

    CH = {"A": (57, 61, 64), "D": (57, 62, 66), "E": (56, 59, 64)}
    RT = {"A": 45, "D": 38, "E": 40}
    prog_ = ["D", "E"] + ["A", "D", "A", "E"] * 4 + ["D", "E", "A"]
    S16 = E / 2
    for b, ch in enumerate(prog_):
        t0 = b * BAR; cm = CH[ch]; rt = RT[ch]
        vth = THEMES[(b - 2) // 4] if 2 <= b < 18 else None
        role = (b - 2) % 4 if vth else None
        if b < 20:
            # pizzicato cello oom-pah: root / fifth / octave / fifth
            for k, iv in enumerate((0, 7, 12, 7)):
                if b == 0 and k < 2: continue
                add(cello(rt + iv), t0 + k * 2 * E, 0.34 if k % 2 == 0 else 0.22)
            # pizzicato violins: off-beat chord bounce
            vt = [cm[0] + 12, cm[1] + 12, cm[2] + 12, cm[1] + 12]
            for k in range(4):
                add(pizz(vt[k]), t0 + (2 * k + 1) * E, 0.13); add(pizz(vt[(k + 2) % 4] + 12, 0.2), t0 + (2 * k + 1) * E + 0.01, 0.05)
            if b >= 1:
                add(fdrum(), t0, 0.36); add(fdrum(), t0 + 4 * E, 0.3)
                for p in (2, 6): add(castanet(), t0 + p * E, 0.09); add(castanet(), t0 + p * E + 0.06, 0.05)
                for j in range(8): add(jingle(j % 2 == 1), t0 + j * E, 0.035 if j % 2 else 0.02)
            if role in (1, 3) or b == 18:
                # fiddle answer lick in the gap after the sung line
                lick = [cm[2] + 12, cm[1] + 12, cm[0] + 12, cm[1] + 12]
                for j, m in enumerate(lick): add(fiddle(m, S16 * 1.1 if j < 3 else E * 1.6), t0 + 6 * E + j * S16, 0.025)
            if role == 0:
                add(bell(N["E6"], 1.2), t0 - 0.05, 0.04); add(bell(N["A6"], 1.2), t0 + 0.22, 0.03)
        else:
            for m in (cm[0], cm[1], cm[2], cm[0] + 12): add(fiddle(m, 2.2), t0, 0.018)
            for j, m in enumerate((57, 61, 64, 69, 73, 76, 81)): add(pizz(m, 0.6), t0 + j * 0.05, 0.1)
            add(cello(rt, 1.2), t0, 0.4); add(fdrum(), t0, 0.4)
            for j in range(6): add(jingle(True), t0 + j * 0.07, 0.05)
    # intro hook: four approaching hoof clip-clops, a jingle shake, a rising fiddle swoop
    for j in range(4): clipclop(0.05 + j * 0.36, 0.08 + 0.05 * j)
    for j in range(6): add(jingle(True), 1.45 + j * 0.05, 0.05)
    add(fiddle(N["A5"], 0.75, glide=0.5), 1.45, 0.03)
    for k in range(len(TITLE_T)):
        add(glock(N["A5"] + [0, 4, 7, 12][k], 0.5), TITLE_T[k], 0.04)
    for st, kind in sfx_events():
        if kind == "pop": add(bloop(500, 1200), st, 0.15)
        elif kind == "tink": add(bell(N["E6"] + 12, 0.6), st, 0.08)
        elif kind == "chime": add(bell(N["A6"], 0.8), st, 0.08); add(bell(N["E7"], 0.8), st + 0.07, 0.05)
        elif kind == "chimes": chimes_up(st, 0.035)
        elif kind == "boing": add(boing(220, 0.35), st, 0.1)
        elif kind == "grow": add(slidew(300, 900, 0.55), st, 0.04); add(bell(N["A6"], 0.8), st + 0.4, 0.05)
        elif kind == "boop": add(bloop(900, 600, 0.12), st, 0.1)
        elif kind == "click": add(castanet(), st, 0.18)
        elif kind == "bigclick": add(castanet(), st, 0.26); add(knock(900), st, 0.08); add(glock(N["A6"], 0.4), st + 0.03, 0.04)
        elif kind == "steps": clipclop(st, 0.14); clipclop(st + 0.32, 0.12)
        elif kind == "crunch": crunch(st)
        elif kind == "dig":
            for j in range(3): add(whoosh(0.12, 3), st + j * 0.11, 0.1)
        elif kind == "exhale": add(breath(1.0, False), st, 0.22)
        elif kind == "fluff": add(whoosh(0.5, 12), st, 0.12)
        elif kind == "giggle":
            for j in range(4): add(bloop(700 + 120 * j, 950 + 120 * j, 0.07), st + j * 0.085, 0.08)
        elif kind == "brr":
            for j in range(6): add(bell(N["A6"] + (j % 2) * 4, 0.25), st + j * 0.05, 0.03)
        elif kind == "clip": add(knock(640), st, 0.24)
        elif kind == "clop": add(knock(470), st, 0.24)
        elif kind == "jingle":
            for j in range(5): add(jingle(True), st + j * 0.06, 0.05)
        elif kind == "stamp":
            add(bloop(600, 1300, 0.12), st, 0.12); add(bell(N["A6"], 0.9), st + 0.06, 0.06)
    if with_lead:
        for L in LINES:
            for k, m in enumerate(L["mel"]):
                d = E * (2 if k == 6 else 1)
                t = T(d * 0.95); f = midi_f(N[m])
                add(np.sin(2 * np.pi * f * t) * env_ad(t, d * 0.95, 0.02, 0.05), L["syl"][k], 0.08)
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



# ---------------------------------------------------------------- Reindeer (NEW original design: faces right in sprite space)
RD, RD_D, RD_L = (150, 104, 70), (118, 80, 54), (232, 214, 186)
MUZ = (196, 156, 118)
HOOF = (72, 52, 46)
ANT, ANT_D = (214, 182, 128), (176, 146, 98)
EYE_GOLD, EYE_BLUE = (226, 170, 40), (70, 150, 235)
RSW, RSH, RGR = 560, 580, 570

def rd_head(hd):
    return 385 + 60 * hd, 190 + 225 * hd

def antler(d, s, bx, by, g, col, w=13):
    def P(dx, dy): return (bx + dx * g, by + dy * g)
    beam = bez(P(0, 0), P(-55, -55), P(-80, -140), P(-30, -215), 20)
    line(d, s, beam, col, w * (0.6 + 0.4 * g))
    def at(u): return beam[int(u * 20)]
    for u, dx, dy in ((0.18, 46, -30), (0.45, -48, -26), (0.62, 40, -34), (0.85, -40, -18), (1.0, 30, -14)):
        p = at(u)
        q = (p[0] + dx * g, p[1] + dy * g)
        line(d, s, [p, q], col, w * 0.75 * (0.6 + 0.4 * g))
        ell(d, s, (q[0] - w * 0.38, q[1] - w * 0.38, q[0] + w * 0.38, q[1] + w * 0.38), fill=col)

def rd_leg(d, s, hip, ang, col, L=185):
    a = math.radians(ang)
    fx, fy = hip[0] + L * math.sin(a), hip[1] + L * math.cos(a)
    nx, ny = math.cos(a), -math.sin(a)
    pts = [(hip[0] - 15 * nx, hip[1] - 15 * ny), (hip[0] + 15 * nx, hip[1] + 15 * ny), (fx + 9 * nx, fy + 9 * ny), (fx - 9 * nx, fy - 9 * ny)]
    poly(d, s, pts, fill=col)
    ell(d, s, (fx - 20, fy - 6, fx + 22, fy + 14), fill=HOOF)
    line(d, s, [(fx + 1, fy - 2), (fx + 1, fy + 12)], col, 3)

@functools.lru_cache(maxsize=400)
def reindeer_img(wq=0, hdq=0, gq=10, blue=False, mouth=False, blink=False, joy=False, pq=0):
    """wq: walk phase step (0-11, -1 = standing), hdq: head-down 0-10, gq: antler growth 0-10, pq: front-hoof paw 0-8."""
    hd, g, paw = hdq / 10, gq / 10, pq / 8
    def f(d, s):
        hx, hy = rd_head(hd)
        ph = wq / 12 * 2 * math.pi if wq >= 0 else None
        def la(off): return 0 if ph is None else 16 * math.sin(ph + off)
        # far legs (darker)
        rd_leg(d, s, (150, 372), la(0), RD_D)
        rd_leg(d, s, (325, 372), la(math.pi), RD_D)
        # back antler (behind the head)
        antler(d, s, hx - 8, hy - 40, g, ANT_D, 12)
        # body
        ell(d, s, (88, 245, 375, 405), fill=RD)
        ell(d, s, (96, 280, 170, 380), fill=RD_L)
        ell(d, s, (78, 268, 112, 300), fill=RD_L)
        # neck + mane
        poly(d, s, [(292, 285), (345, 250), (hx - 30, hy - 20), (hx + 10, hy + 30), (370, 345), (320, 360)], fill=RD)
        ell(d, s, (318, 268 + 30 * hd, 392, 378), fill=RD_L)
        for k in range(4):
            yy = 330 + k * 14
            ell(d, s, (322 + k * 6, yy, 352 + k * 6, yy + 34), fill=RD_L)
        # near legs
        rd_leg(d, s, (175, 378), la(math.pi), RD)
        fa = la(0) + 38 * paw
        rd_leg(d, s, (345, 378), fa, RD, 185 - 30 * paw)
        # head
        ear = [(hx - 30, hy - 30), (hx - 92, hy - 58), (hx - 52, hy - 10)]
        poly(d, s, ear, fill=RD_D)
        poly(d, s, [(hx - 36, hy - 30), (hx - 80, hy - 50), (hx - 52, hy - 18)], fill=(240, 170, 180))
        ell(d, s, (hx - 58, hy - 48, hx + 40, hy + 36), fill=RD)
        ell(d, s, (hx + 2, hy - 18, hx + 92, hy + 40), fill=MUZ)
        ell(d, s, (hx + 66, hy - 6, hx + 98, hy + 20), fill=(58, 44, 44))
        ell(d, s, (hx + 72, hy - 3, hx + 82, hy + 4), fill=(140, 120, 120))
        if mouth:
            ell(d, s, (hx + 44, hy + 18, hx + 76, hy + 44), fill=(120, 40, 55))
            ell(d, s, (hx + 52, hy + 30, hx + 70, hy + 43), fill=(250, 130, 150))
        else:
            d.arc([(hx + 44) * s, (hy + 14) * s, (hx + 76) * s, (hy + 34) * s], 20, 160, fill=INK, width=4 * s)
        ex, ey = hx - 8, hy - 10
        if blink or joy:
            d.arc([(ex - 14) * s, (ey - 6) * s, (ex + 14) * s, (ey + 14) * s], 200, 340, fill=INK, width=6 * s)
        else:
            ell(d, s, (ex - 16, ey - 16, ex + 16, ey + 16), fill=WHITE)
            ell(d, s, (ex - 12, ey - 12, ex + 12, ey + 12), fill=EYE_BLUE if blue else EYE_GOLD)
            ell(d, s, (ex - 7, ey - 7, ex + 7, ey + 7), fill=INK)
            ell(d, s, (ex - 1, ey - 9, ex + 6, ey - 2), fill=WHITE)
        ell(d, s, (hx - 2, hy + 10, hx + 26, hy + 26), fill=(240, 150, 160))
        # front antler
        antler(d, s, hx + 10, hy - 44, g, ANT, 14)
    return aa_layer((RSW, RSH), f)

@functools.lru_cache(maxsize=600)
def reindeer_scaled(key, s, facing):
    spr = reindeer_img(*key)
    if facing < 0: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    return spr if s == 1.0 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

def rd_pt(x, ground, s, facing, sx, sy, hop=0.0):
    if facing < 0: sx = RSW - sx
    return x - RSW * s / 2 + sx * s, ground - RSH * s + 6 - hop + sy * s

def draw_reindeer(img, t, x, ground, s=1.0, facing=-1, walk=False, hd=0.0, grow=1.0, blue=False, mouth=False,
                  joy=False, paw=0.0, hop=0.0, shade=True):
    wq = int((t / (2 * E)) * 12) % 12 if walk else -1
    blink = (t % 4.3) < 0.12
    key = (wq, int(round(hd * 10)), int(round(grow * 10)), blue, mouth, blink, joy, int(round(paw * 8)))
    spr = reindeer_scaled(key, round(s, 3), facing)
    if shade: shadow(img, x, ground, 360 * s)
    comp(img, spr, x - spr.width / 2, ground - spr.height + 6 - hop)
    hx, hy = rd_head(hd)
    return dict(nose=rd_pt(x, ground, s, facing, hx + 92, hy + 8, hop), eye=rd_pt(x, ground, s, facing, hx - 8, hy - 10, hop),
                mouth=rd_pt(x, ground, s, facing, hx + 60, hy + 34, hop), knee=rd_pt(x, ground, s, facing, 345, 470, hop),
                hoof=rd_pt(x, ground, s, facing, 345 + 120 * paw, 560 - 60 * paw, hop), back=rd_pt(x, ground, s, facing, 215, 250, hop),
                antler=rd_pt(x, ground, s, facing, hx - 30, hy - 200, hop), body=rd_pt(x, ground, s, facing, 230, 325, hop))

@functools.lru_cache(maxsize=8)
def rd_head_icon(size, gq):
    spr = reindeer_img(-1, 0, gq, False, False, False, True, 0).crop((240, 0, 500, 260))
    return spr.resize((size, size), Image.LANCZOS)

# ---------------------------------------------------------------- props / scenery
def birch(d, x, base, h, w=26):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(246, 244, 238))
    rng = random.Random(int(x))
    for k in range(int(h / 60)):
        y = base - h + 30 + k * 60 + rng.uniform(-10, 10)
        d.rectangle([x - w / 2 + rng.uniform(0, 8), y, x - w / 2 + rng.uniform(10, w), y + 7], fill=(70, 60, 60))
    for k in range(3):
        y = base - h + 40 + k * 90
        sd = 1 if k % 2 else -1
        d.line([(x, y + 30), (x + sd * 60, y - 20)], fill=(246, 244, 238), width=8)

def birch_crown(d, x, top, col):
    for dx, dy, r in ((-50, 30, 60), (40, 20, 66), (0, -20, 70), (-10, 60, 58), (55, 70, 50)):
        d.ellipse([x + dx - r, top + dy - r, x + dx + r, top + dy + r], fill=col)

def pine(d, x, base, h, col=(60, 120, 95)):
    for k in range(4):
        w = h * (0.42 - k * 0.08); y1 = base - k * h * 0.22; y0 = y1 - h * 0.38
        d.polygon([(x - w, y1), (x + w, y1), (x, y0)], fill=col)
    d.rectangle([x - 10, base, x + 10, base + 30], fill=(110, 80, 60))

def mountains(d, y, cols, seed=1):
    rng = random.Random(seed)
    for j, c in enumerate(cols):
        pts = [(0, H)]
        x = -100
        while x < W + 200:
            pts.append((x, y + j * 60 - rng.uniform(80, 220))); x += rng.uniform(160, 260)
            pts.append((x, y + j * 60 + rng.uniform(-10, 30))); x += rng.uniform(100, 180)
        pts.append((W, H))
        d.polygon(pts, fill=c)

def moss_clump(d, x, y, r, seed=1, amt=1.0):
    if amt <= 0.02: return
    rng = random.Random(seed)
    r *= amt
    for k in range(9):
        a = k / 9 * math.pi + rng.uniform(-0.2, 0.2)
        cx, cy = x + math.cos(a) * r * 0.75 * (1 if k % 2 else 0.6), y - math.sin(a) * r * 0.55
        rr = r * rng.uniform(0.32, 0.45)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=MOSS)
        d.ellipse([cx - rr * 0.5, cy - rr * 0.8, cx + rr * 0.3, cy - rr * 0.1], fill=(214, 234, 190))
    d.ellipse([x - r, y - r * 0.25, x + r, y + r * 0.25], fill=(150, 185, 125))

def berry_bush(d, x, y, s=1.0):
    for dx, dy, r in ((-30, 0, 34), (20, -6, 38), (0, -26, 32)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=(205, 120, 70))
    rng = random.Random(int(x))
    for k in range(6):
        bx, by = x + rng.uniform(-50, 50) * s, y + rng.uniform(-45, 10) * s
        d.ellipse([bx - 7 * s, by - 7 * s, bx + 7 * s, by + 7 * s], fill=(220, 50, 70))

def stones(d, y, seed=3):
    rng = random.Random(seed)
    for k in range(9):
        x = rng.uniform(30, 1050); r = rng.uniform(18, 40)
        d.ellipse([x - r, y - r * 0.6 + rng.uniform(-20, 20), x + r, y + r * 0.6], fill=(170, 165, 180))

def hoofprint(d, x, y, r, col):
    for sd in (-1, 1):
        d.ellipse([x + sd * r * 0.55 - r * 0.45, y - r * 0.8, x + sd * r * 0.55 + r * 0.45, y + r * 0.8], fill=col)

def little_tree(d, x, base, s, col=(130, 90, 60)):
    def br(x0, y0, ang, L, w, depth):
        x1, y1 = x0 + L * math.sin(ang), y0 - L * math.cos(ang)
        d.line([(x0, y0), (x1, y1)], fill=col, width=max(2, int(w)))
        if depth:
            br(x1, y1, ang - 0.5, L * 0.66, w * 0.68, depth - 1); br(x1, y1, ang + 0.45, L * 0.66, w * 0.68, depth - 1)
    br(x, base, 0, 90 * s, 18 * s, 4)

def sound_rings(img, t, st, x, y, col=(255, 255, 255), dur=0.6, n=3, r0=20, r1=110):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); q = (t - st) / dur
    for k in range(n):
        qq = q - k * 0.15
        if 0 < qq < 1:
            r = r0 + (r1 - r0) * qq
            d.arc([x - r, y - r, x + r, y + r], 200, 340, fill=col, width=max(2, int(8 * (1 - qq))))
            d.arc([x - r, y - r, x + r, y + r], 20, 160, fill=col, width=max(2, int(8 * (1 - qq))))

def dirt(img, t, st, x, y, dur=0.6, n=9, seed=1):
    if not (st <= t < st + dur): return
    d = ImageDraw.Draw(img); rng = random.Random(seed); q = (t - st) / dur
    for k in range(n):
        vx, vy = rng.uniform(-260, -60), rng.uniform(-360, -160)
        px, py = x + vx * q, y + vy * q + 600 * q * q
        r = rng.uniform(5, 11)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(140, 100, 70) if k % 3 else MOSS)

def eye_lens(img, t, x, y, r, blue_q, sun_q):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r - 14, y - r - 14, x + r + 14, y + r + 14], fill=(120, 90, 70))
    d.line([(x + r * 0.7, y + r * 0.7), (x + r * 1.25, y + r * 1.25)], fill=(120, 90, 70), width=22)
    d.ellipse([x - r, y - r, x + r, y + r], fill=RD)
    d.ellipse([x - r * 0.72, y - r * 0.62, x + r * 0.72, y + r * 0.62], fill=WHITE)
    col = blend(EYE_GOLD, EYE_BLUE, blue_q)
    ri = r * 0.5
    d.ellipse([x - ri, y - ri, x + ri, y + ri], fill=col)
    d.ellipse([x - ri * 0.5, y - ri * 0.5, x + ri * 0.5, y + ri * 0.5], fill=INK)
    d.ellipse([x + ri * 0.1, y - ri * 0.75, x + ri * 0.55, y - ri * 0.3], fill=WHITE)
    d.arc([x - r * 0.8, y - r * 0.75, x + r * 0.8, y + r * 0.2], 200, 340, fill=RD_D, width=10)
    # season badges
    sx, sy = x - r - 30, y - r + 10
    a = 1 - blue_q
    if a > 0.05:
        rr = 34 * (0.6 + 0.4 * a)
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=blend((240, 230, 255), (255, 200, 60), a))
        for k in range(8):
            an = k * math.pi / 4
            d.line([(sx + math.cos(an) * rr * 1.15, sy + math.sin(an) * rr * 1.15), (sx + math.cos(an) * rr * 1.5, sy + math.sin(an) * rr * 1.5)], fill=(255, 200, 60), width=5)
    if blue_q > 0.05:
        bx, by = x + r + 30, y - r + 10
        rr = 36 * (0.6 + 0.4 * blue_q)
        for k in range(3):
            an = k * math.pi / 3
            d.line([(bx - math.cos(an) * rr, by - math.sin(an) * rr), (bx + math.cos(an) * rr, by + math.sin(an) * rr)], fill=(150, 200, 255), width=7)
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=WHITE)

# ---------------------------------------------------------------- backgrounds
def ground_band(d, y, col, col2=None):
    d.rectangle([0, y, W, H], fill=col)
    if col2:
        rng = random.Random(y)
        for k in range(40):
            x, yy = rng.uniform(0, W), rng.uniform(y + 10, y + 140)
            d.ellipse([x - 30, yy - 8, x + 30, yy + 8], fill=col2)

def background(theme):
    if theme == "intro":
        bg = vgrad((255, 200, 210), (255, 236, 220)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 760, 760, 220, (255, 240, 200), 120, 6); d = ImageDraw.Draw(bg)
        mountains(d, 950, [(210, 180, 225), (190, 160, 210)], 2)
        ground_band(d, 1120, (150, 185, 120), (170, 200, 140))
        for x, h in ((70, 600), (190, 520), (980, 640)):
            birch(d, x, 1150, h)
            birch_crown(d, x, 1150 - h - 30, (250, 200, 90))
        return bg
    if theme == "antlers":
        bg = vgrad((165, 215, 255), (225, 242, 255)).convert("RGBA"); d = ImageDraw.Draw(bg)
        cloud(d, 860, 470, 0.6)
        mountains(d, 920, [(160, 175, 215), (140, 160, 200)], 5)
        d.ellipse([-300, 960, 700, 1300], fill=(225, 175, 95)); d.ellipse([400, 940, 1400, 1300], fill=(210, 160, 85))
        ground_band(d, 1130, (195, 150, 85), (210, 168, 100))
        for x, y, s in ((90, 1100, 1.0), (980, 1080, 0.8), (560, 1010, 0.6)): berry_bush(d, x, y, s)
        return bg
    if theme == "click":
        bg = vgrad((175, 230, 235), (225, 248, 245)).convert("RGBA"); d = ImageDraw.Draw(bg)
        mountains(d, 850, [(150, 190, 200), (130, 175, 190)], 8)
        d.rectangle([0, 905, W, 1010], fill=(110, 175, 220))
        for k in range(10):
            y = 920 + k * 9
            d.line([(60 + k * 97 % 900, y), (160 + k * 97 % 900, y)], fill=(170, 215, 240), width=4)
        d.rectangle([0, 870, W, 905], fill=(140, 170, 120))
        ground_band(d, 1010, (165, 190, 130), (180, 205, 145))
        stones(d, 1160, 3)
        return bg
    if theme == "moss":
        bg = vgrad((150, 200, 160), (205, 232, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        for x, h, c in ((60, 900, (70, 120, 95)), (300, 760, (85, 140, 105)), (870, 820, (70, 120, 95)), (1040, 700, (85, 140, 105))):
            pine(d, x, 1080, h, c)
        ground_band(d, 1060, (120, 160, 100), (135, 175, 110))
        for x, y, r, sd in ((130, 1140, 60, 2), (980, 1120, 55, 3), (560, 1090, 40, 4), (420, 1170, 46, 5)):
            moss_clump(d, x, y, r, sd)
        return bg
    if theme == "cosy":
        bg = vgrad((150, 140, 215), (255, 200, 190)).convert("RGBA"); d = ImageDraw.Draw(bg)
        stars_field(d, 30, (0, 420, W, 760), 5, 3)
        glow(bg, 880, 900, 200, (255, 230, 180), 110, 6); d = ImageDraw.Draw(bg)
        mountains(d, 980, [(130, 120, 190), (115, 105, 175)], 11)
        ground_band(d, 1110, (200, 195, 225), (215, 210, 235))
        for x, h in ((60, 680), (1020, 560)):
            birch(d, x, 1140, h)
        return bg
    if theme == "outro":
        bg = vgrad((255, 190, 170), (255, 225, 200)).convert("RGBA"); d = ImageDraw.Draw(bg)
        glow(bg, 540, 900, 300, (255, 240, 200), 120, 6); d = ImageDraw.Draw(bg)
        mountains(d, 960, [(230, 160, 170), (210, 140, 160)], 14)
        for x, h in ((60, 420), (170, 340), (930, 380), (1040, 460)): pine(d, x, 1130, h, (120, 100, 140))
        ground_band(d, 1120, (170, 190, 120), (185, 205, 135))
        return bg
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))

# ---------------------------------------------------------------- REINDEER FACTS sign strip (top device)
STX = [220, 395, 570, 745]
SY = 322

def mini_icon(img, k, x, y, lit):
    d = ImageDraw.Draw(img)
    a = 1.0 if lit else 0.35
    def c(col): return blend((190, 180, 170), col, a)
    if k == 0:
        for sd in (-1, 1):
            d.line([(x + sd * 6, y + 26), (x + sd * 20, y - 6), (x + sd * 12, y - 32)], fill=c(ANT_D), width=7)
            d.line([(x + sd * 17, y), (x + sd * 34, y - 14)], fill=c(ANT_D), width=6)
            d.line([(x + sd * 14, y - 20), (x + sd * 28, y - 34)], fill=c(ANT_D), width=5)
    elif k == 1:
        hoofprint(d, x - 6, y + 6, 18, c(HOOF))
        for r in (26, 38):
            d.arc([x + 4 - r, y - r, x + 4 + r, y + r], 300, 30, fill=c((90, 170, 240)), width=5)
    elif k == 2:
        rng = random.Random(3)
        for j in range(5):
            cx, cy = x - 22 + j * 11, y + 8 - (8 if j in (1, 3) else 16 if j == 2 else 0)
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=c(MOSS))
        d.ellipse([x - 30, y + 10, x + 30, y + 22], fill=c((140, 180, 115)))
    else:
        d.ellipse([x - 30, y - 18, x + 30, y + 18], fill=c(WHITE), outline=c(INK), width=3)
        d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=c(EYE_BLUE))
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=c(INK))

def draw_strip(img, t, all_lit=False):
    d = ImageDraw.Draw(img)
    for px in (190, 890):
        d.rectangle([px - 10, SY - 92, px + 10, SY - 56], fill=(140, 95, 60))
    d.rounded_rectangle([110, SY - 66, 970, SY + 70], 22, fill=(170, 115, 70))
    d.rounded_rectangle([124, SY - 52, 956, SY + 56], 16, fill=(214, 160, 105))
    for yy in (SY - 22, SY + 22):
        d.line([(132, yy), (948, yy)], fill=(196, 142, 92), width=3)
    dts = [done_t(th) for th in THEMES]
    n = 4 if all_lit else sum(t >= x for x in dts)
    cur = None if all_lit else next((k for k, th in enumerate(THEMES) if verse_t(th) <= t < verse_e(th)), None)
    for k in range(4):
        x = STX[k]; lit = k < n or k == cur
        pul = pulse(t, [dts[k]], 0.45) if not all_lit else 0
        r = 46 * (1 + 0.15 * pul)
        d.ellipse([x - r, SY - r, x + r, SY + r], fill=(255, 250, 238) if lit else (226, 200, 170), outline=(255, 255, 255) if lit else (196, 150, 105), width=5)
        mini_icon(img, k, x, SY + 2, lit); d = ImageDraw.Draw(img)
        if k < n:
            p = pop_in(t, dts[k], 0.4) if not all_lit else 1.0
            if p > 0:
                d.polygon(star_pts(x + 38, SY - 32, 20 * min(1.15, p), 0.45), fill=YEL, outline=(200, 130, 30))
    np_ = int(80 * (1 + 0.25 * (pulse(t, dts, 0.4) if not all_lit else 0)))
    outlined(d, (872, SY - 12), f"{n}/4", font(min(np_, 96) - 6, True), YEL, stroke=DEEP, sw=8, anchor="mm")
    outlined(d, (872, SY + 40), "FACTS", font(26, True), WHITE, stroke=DEEP, sw=4, anchor="mm")

def draw_label(img, t, th):
    d = ImageDraw.Draw(img)
    q = ease_back(min(1, max(0, (t - verse_t(th)) / 0.45)))
    txt = TNAME[th]
    f = fit_font(d, txt, int(104 * (0.6 + 0.4 * q)), 980)
    outlined(d, (540, 100), txt, f, TCOL[th], stroke=DEEP, sw=12, anchor="mm")
    sub = TFACT[th]
    outlined(d, (540, 190), sub, fit_font(d, sub, 54, 960), WHITE, stroke=DEEP, sw=7, anchor="mm")
    draw_strip(img, t)

def big_number(img, t, st, num, x, y, col=YEL, dur=0.9, size=150):
    if not (st <= t < st + dur): return
    q = (t - st) / dur
    sc = ease_back(min(1, q / 0.3))
    d = ImageDraw.Draw(img)
    outlined(d, (x, y - 40 * q), str(num), font(max(10, int(size * sc)), True), col, stroke=WHITE, sw=10, anchor="mm")

# ---------------------------------------------------------------- lyrics
BRN = (205, 140, 80)
CLK = (110, 190, 255)
COLW = {"reindeer": BRN, "antlers": (235, 160, 70), "see": YEL, "branchy": BRN, "tree": GREEN, "little": GREEN,
        "mums": PINK, "dads": PIPC, "both": YEL, "hey": YEL, "clip": ORANGE, "clop": ORANGE, "hip": YEL, "hooray": YEL,
        "hear": CLK, "clicking": CLK, "walk": CLK, "friends": PINK, "talk": CLK, "click": CLK, "way": CLK,
        "munch": (130, 200, 100), "moss": (130, 200, 100), "lunch": (130, 200, 100), "crunchy": (130, 200, 100),
        "digging": BRN, "hooves": BRN, "day": YEL, "fluffy": PINK, "nose": PINK, "warm": ORANGE, "air": ICE,
        "thick": BUNC, "coat": BUNC, "woolly": BUNC, "hair": BUNC, "eyes": BLUE, "blue": BLUE, "winter": ICE,
        "days": ICE, "facts": BRN, "fun": YEL, "know": YEL, "wave": PIPC, "goodbye": PIPC, "go": PIPC, "pip": PIPC}
def current_line(t):
    return next((L for L in LINES if L["t"] - 0.15 <= t < L["end"] - 0.05), None)

def lyric_col(w):
    return COLW.get(_key(w), YEL)

def draw_lyrics(img, t):
    L = current_line(t)
    if L is None: return
    words = [w for w, n in L["words"]]
    draw_word_panel(img, t, words, L["wt"], lyric_col)

# ---------------------------------------------------------------- verse scenes
PG = 1205
RX, RS = 770, 0.92

def hop_arc(t, times, dur=0.38, h=60):
    v = 0.0
    for st in times:
        if st - 0.08 <= t < st - 0.08 + dur: v = max(v, h * math.sin(math.pi * (t - st + 0.08) / dur))
    return v

def refrain_lift(th, t):
    r = refrain_times(th)
    return hop_arc(t, [r["clip"], r["clop"]], 0.36, 46) + hop_arc(t, [r["hooray"]], 0.5, 70)

def refrain_fx(img, t, th):
    r = refrain_times(th)
    d = ImageDraw.Draw(img)
    xs = [150, 300, 780, 930]
    for k, st in enumerate([r["clip"], r["clop"], r["hip"], r["hooray"]]):
        if t >= st and t < verse_e(th):
            p = min(1.0, pop_in(t, st, 0.3))
            hoofprint(d, xs[k], 1262, 26 * max(0.1, p), (150, 105, 75))
    burst2(img, t, r["clip"], "CLIP!", 330, 700, WHITE, 0.5, 86, stroke=ORANGE)
    burst2(img, t, r["clop"], "CLOP!", 560, 640, WHITE, 0.5, 86, stroke=ORANGE)
    burst2(img, t, r["hooray"], "HIP HOORAY!", 540, 600, YEL, 1.1, 100, stroke=DEEP)
    confetti(img, t, r["hooray"], 1.6, 26, 3 + THEMES.index(th), 440)

def pip_refrain_flip(th, t):
    r = refrain_times(th)
    if r["clip"] - 0.1 <= t < verse_e(th): return 120 if int(t / (2 * E)) % 2 == 0 else 150
    return None

def scene_antlers(img, t):
    th = "antlers"
    v0 = verse_t(th)
    antl, see = wt1(th, 0, "antlers"), wt1(th, 0, "see")
    branchy, tree = wt1(th, 1, "branchy"), wt1(th, 1, "tree")
    mums, dads, hey = wt1(th, 2, "mums"), wt1(th, 2, "dads"), wt1(th, 2, "hey")
    rf = refrain_times(th)
    d = ImageDraw.Draw(img)
    # little bare tree compares the branches
    if t >= branchy - 0.1:
        p = pop_in(t, branchy - 0.1, 0.45)
        little_tree(d, 520, 1110, 1.0 * max(0.05, min(1.1, p)), (150, 105, 70))
        twinkles(img, t, tree, (420, 800, 640, 1100), 7, 1.2, 3)
    # the reindeer walks in from the right
    q = smooth(prog(t, v0 - 0.2, 1.3))
    x = RX + 420 * (1 - q)
    walking = q < 1
    grow = 0.55 + 0.45 * smooth(prog(t, antl - 0.1, 0.7))
    lift = refrain_lift(th, t)
    info = draw_reindeer(img, t, x, PG, RS, -1, walking, 0, grow, False, mouth=(hey <= t < hey + 0.5), joy=t >= rf["clip"] or (see <= t < see + 0.7), hop=lift * 0.7)
    abox = (info["antler"][0] - 160, info["antler"][1] - 40, info["antler"][0] + 140, info["antler"][1] + 200)
    twinkles(img, t, antl + 0.3, abox, 9, 1.6, 7); twinkles(img, t, branchy, abox, 9, 1.6, 8)
    # Pip
    flip = pip_refrain_flip(th, t)
    if flip is None and see - 0.3 <= t < see + 0.9: flip = 60
    draw_pip(img, t, 280, PG, 0.92, flip_override=flip, joy=(hey <= t < hey + 0.8) or t >= rf["clip"], lift=lift)
    d = ImageDraw.Draw(img)
    # MUM + DAD badges (reindeer are the only deer where mums grow antlers too)
    for k, (st, lab, col, gq) in enumerate(((mums, "MUM", PINK, 8), (dads, "DAD", PIPC, 10))):
        if t >= st and t < rf["clip"]:
            p = min(1.1, pop_in(t, st, 0.4))
            bx, by, r = [200, 430][k], 560, 92 * p
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=WHITE, outline=col, width=8)
            if p > 0.3:
                ic = rd_head_icon(int(160 * min(1, p)), gq)
                img.alpha_composite(ic, (int(bx - ic.width / 2), int(by - ic.height / 2 + 6)))
                d = ImageDraw.Draw(img)
            outlined(d, (bx, by + 128), lab, font(int(54 * min(1, p)) + 4, True), col, stroke=DEEP, sw=7, anchor="mm")
    burst(img, t, antl, "ANTLERS!", 640, 520, (235, 160, 70), 1.0, 84)
    burst(img, t, see, "SEE?", 470, 760, YEL, 0.7, 86)
    burst(img, t, tree, "LIKE A TREE!", 560, 760, GREEN, 1.0, 76)
    burst(img, t, hey, "BOTH!", 320, 760, YEL, 0.9, 92)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

HERD_SPR = None
def herd_sprite():
    global HERD_SPR
    if HERD_SPR is None:
        spr = reindeer_img(-1, 0, 10, False, False, False, False, 0)
        a = np.array(spr); a[..., :3] = (125, 140, 170)
        HERD_SPR = Image.fromarray(a).resize((110, 128), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
    return HERD_SPR

def scene_click(img, t):
    th = "click"
    hear, clicking, walk = wt1(th, 0, "hear"), wt1(th, 0, "clicking"), wt1(th, 0, "walk")
    friends, talk = wt1(th, 1, "friends"), wt1(th, 1, "talk")
    clicks = word_times(th, 2, "click"); way = wt1(th, 2, "way")
    rf = refrain_times(th)
    # far-shore herd: click waves between friends, then they march along together
    hs = herd_sprite()
    march = max(0.0, t - line_t(th, 2) + 0.2) * 70
    for k in range(4):
        hx = 160 + k * 230 - march
        hx = (hx + 100) % 1260 - 100
        bob = 4 * abs(math.sin((t * 3 + k))) if march > 0 else 0
        comp(img, hs, hx - 55, 885 - 128 - bob)
        for j, st in enumerate((friends, friends + 0.2, talk)):
            if k < 3: sound_rings(img, t, st + k * 0.08, hx + 75, 810, (255, 255, 255), 0.7, 3, 14, 85)
    walking = (clicking - 0.1 <= t < line_e(th, 1)) or (clicks and clicks[0] - 0.1 <= t < way + 0.6)
    lift = refrain_lift(th, t)
    info = draw_reindeer(img, t, RX, PG, RS, -1, walking, 0, 1.0, False, mouth=(talk <= t < talk + 0.4), joy=t >= rf["clip"] or (way <= t < way + 0.8), hop=lift * 0.7)
    kx, ky = info["knee"]
    for j in range(3):
        sound_rings(img, t, clicking + j * 0.17, kx, ky, CLK, 0.5, 2, 16, 80)
    for k, st in enumerate(clicks):
        sound_rings(img, t, st, kx, ky, (255, 255, 255), 0.6, 3, 20, 130)
        burst2(img, t, st, "CLICK!", [560, 760, 900][k % 3], [980, 900, 980][k % 3], WHITE, 0.55, 80, stroke=CLK)
    burst(img, t, clicking, "click click", kx - 40, ky - 150, CLK, 0.9, 62)
    # Pip cups an ear to listen
    flip = pip_refrain_flip(th, t)
    if flip is None and hear - 0.2 <= t < walk + 0.6: flip = 150
    draw_pip(img, t, 280, PG, 0.92, flip_override=flip, joy=(talk <= t < talk + 0.8) or t >= rf["clip"],
             lean=-10 * window_amt(t, hear - 0.2, walk + 0.4, 0.2), lift=lift)
    if hear - 0.2 <= t < walk + 0.6:
        d = ImageDraw.Draw(img)
        for k in range(3):
            q = ((t * 1.6 + k / 3) % 1)
            outlined(d, (420 + 40 * k, 760 - 80 * q), "?", font(int(50 + 20 * q), True), CLK, stroke=WHITE, sw=5, anchor="mm")
    burst(img, t, talk, "HELLO, FRIENDS!", 540, 700, PINK, 1.0, 66)
    burst(img, t, way, "TOGETHER!", 560, 640, YEL, 0.9, 86)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

def scene_moss(img, t):
    th = "moss"
    munch0, moss, lunch = wt1(th, 0, "munch"), wt1(th, 0, "moss"), wt1(th, 0, "lunch")
    bites = sorted(word_times(th, 1, "crunchy") + word_times(th, 1, "munch"))
    dig, hooves, day = wt1(th, 2, "digging"), wt1(th, 2, "hooves"), wt1(th, 2, "day")
    rf = refrain_times(th)
    v0 = verse_t(th)
    # head down to munch, up at the end of line 2, down-ish again to dig, up for the refrain
    hd = smooth(prog(t, v0 + 0.1, 0.6)) * (1 - smooth(prog(t, line_e(th, 1) + 0.1, 0.4)))
    hd = max(hd, 0.45 * window_amt(t, dig - 0.2, day + 0.1, 0.3))
    chews = [munch0] + bites
    chew = pulse(t, chews, 0.3) > 0.3
    paw = 0.0
    if dig - 0.1 <= t < day + 0.2:
        paw = 0.5 + 0.5 * math.sin((t - dig) * 2 * math.pi * 2.2 - math.pi / 2)
    lift = refrain_lift(th, t)
    # moss clump at the reindeer's mouth shrinks bite by bite
    hx, hy = rd_head(1.0)
    mx, my = rd_pt(RX, PG, RS, -1, hx + 70, hy + 105)
    eaten = sum(t >= st + 0.1 for st in chews)
    d = ImageDraw.Draw(img)
    amt = max(0.0, 1 - eaten / (len(chews) + 0.5))
    moss_clump(d, mx, PG + 4, 80, 21, amt)
    # new clump found by digging
    fx, fy = rd_pt(RX, PG, RS, -1, 345 + 140, 570)
    if t >= hooves:
        moss_clump(d, fx - 40, PG + 10, 70, 22, min(1, pop_in(t, day - 0.1, 0.4)) if t >= day - 0.1 else 0.0)
    info = draw_reindeer(img, t, RX, PG, RS, -1, False, hd, 1.0, False, mouth=chew or (lunch <= t < lunch + 0.4),
                         joy=t >= rf["clip"] or (lunch <= t < lunch + 0.8), paw=paw, hop=lift * 0.7)
    for k, st in enumerate(chews):
        if k < len(chews):
            burst2(img, t, st, ["MUNCH!", "CRUNCH!", "CRUNCH!", "MUNCH!", "MUNCH!", "MUNCH!"][k % 6],
                   [520, 470, 620, 500, 640, 560][k % 6], [820, 760, 860, 780, 840, 720][k % 6], WHITE, 0.5, 74, stroke=(110, 170, 80))
        if t >= st and t < st + 0.5:
            dirt(img, t, st, mx, PG - 20, 0.5, 5, 30 + k)
    if paw > 0:
        dirt(img, t, dig + 0.1, info["hoof"][0], PG - 10, 0.6, 9, 4)
        dirt(img, t, hooves + 0.05, info["hoof"][0], PG - 10, 0.6, 9, 5)
        dirt(img, t, hooves + 0.5, info["hoof"][0], PG - 10, 0.6, 9, 6)
    burst(img, t, lunch, "YUM!", 520, 700, (110, 190, 80), 0.8, 96)
    burst(img, t, day, "MORE MOSS!", 560, 700, (110, 190, 80), 1.0, 80)
    flip = pip_refrain_flip(th, t)
    if flip is None and lunch - 0.1 <= t < lunch + 0.8: flip = 120
    draw_pip(img, t, 260, PG, 0.92, flip_override=flip, joy=(lunch <= t < lunch + 0.8) or t >= rf["clip"] or (bites and bites[-1] <= t < bites[-1] + 0.6), lift=lift)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

def fluff_curls(img, t, cx, cy, amt, seed=1):
    if amt <= 0: return
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(10):
        a = k / 10 * 2 * math.pi + t * 0.8
        r = 190 + 20 * math.sin(t * 5 + k)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.55
        rr = 13 * amt
        for dx, dy in ((-rr, 0), (rr, 0), (0, -rr * 0.9)):
            d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr], fill=(255, 250, 240))

def scene_cosy(img, t):
    th = "cosy"
    fluffy, nose, warm, air = wt1(th, 0, "fluffy"), wt1(th, 0, "nose"), wt1(th, 0, "warm"), wt1(th, 0, "air")
    thick, coat, woolly, hair = wt1(th, 1, "thick"), wt1(th, 1, "coat"), wt1(th, 1, "woolly"), wt1(th, 1, "hair")
    eyes, blue, winter, days = wt1(th, 2, "eyes"), wt1(th, 2, "blue"), wt1(th, 2, "winter"), wt1(th, 2, "days")
    rf = refrain_times(th)
    lift = refrain_lift(th, t)
    is_blue = t >= blue
    fl = window_amt(t, thick - 0.1, line_e(th, 1) + 0.3, 0.3)
    hx, hy = rd_head(0)
    nx, ny = rd_pt(RX, PG, RS, -1, hx + 82, hy + 8)
    info = draw_reindeer(img, t, RX, PG, RS, -1, False, 0, 1.0, is_blue, mouth=(air <= t < air + 0.4),
                         joy=t >= rf["clip"] or (hair <= t < hair + 0.8), hop=lift * 0.7)
    if nose - 0.1 <= t < air + 1.2:
        glow(img, nx, ny, 60 * (0.7 + 0.3 * math.sin(t * 7)), (255, 200, 120), 150, 5)
        sparkle4(ImageDraw.Draw(img), nx + 30, ny - 40, 18 * (0.6 + 0.4 * math.sin(t * 9)), (255, 240, 170))
    bx, by = info["body"]
    fluff_curls(img, t, bx, by, fl, 4)
    # Chick snuggles into the woolly coat on its back
    if t >= woolly - 0.4:
        p = smooth(prog(t, woolly - 0.4, 0.5))
        cx0, cy0 = 980, PG
        cx1, cy1 = info["back"][0], info["back"][1] + 26
        cx = cx0 + (cx1 - cx0) * p; cy = cy0 + (cy1 - cy0) * p - 160 * math.sin(math.pi * p)
        draw_chick(img, t, cx, cy, 0.62, int(t / E) % 2 == 0 and t >= rf["clip"], 0)
    if air <= t:
        ems = [(air + j * 0.2, nx - 20, ny) for j in range(int(min(6, (t - air) / 0.2 + 1)))]
        puffs(img, t, ems, 0.6, 1.1, (-200, -120))
    # eye lens: gold summer eyes turn winter blue
    if eyes - 0.2 <= t < rf["clip"]:
        p = min(1.1, pop_in(t, eyes - 0.2, 0.4))
        bq = smooth(prog(t, blue, 0.5))
        lay = Image.new("RGBA", (520, 420), (0, 0, 0, 0))
        eye_lens(lay, t, 260, 200, 110, bq, 1 - bq)
        if p != 1.0:
            lay = lay.resize((max(1, int(520 * p)), max(1, int(420 * p))), Image.LANCZOS)
        img.alpha_composite(lay, (int(330 - lay.width / 2), int(600 - lay.height / 2)))
        d = ImageDraw.Draw(img)
        lab = "WINTER: BLUE!" if t >= blue else "SUMMER: GOLD"
        outlined(d, (330, 785), lab, font(52, True), EYE_BLUE if t >= blue else EYE_GOLD, stroke=DEEP, sw=7, anchor="mm")
    flip = pip_refrain_flip(th, t)
    if flip is None and hair - 0.1 <= t < hair + 0.9: flip = 120
    lens_on = eyes - 0.2 <= t < rf["clip"]
    draw_pip(img, t, 230, PG, 0.92 if not lens_on else 0.8, flip_override=flip, joy=(hair <= t < hair + 0.8) or t >= rf["clip"], lift=lift)
    burst(img, t, air, "WARM AIR!", 560, 760, ORANGE, 1.0, 80)
    burst(img, t, coat, "SO FLUFFY!", 560, 700, BUNC, 1.0, 80)
    twinkles(img, t, blue, (100, 420, 600, 800), 9, 1.4, 9)
    refrain_fx(img, t, th)
    draw_label(img, t, th)

# ---------------------------------------------------------------- intro + outro
ICON_X = [300, 480, 660, 840]
def scene_intro(img, t):
    d = ImageDraw.Draw(img)
    beat, ph = beat_info(t)
    sc = 0.5 + 0.5 * ease_back(min(1, t / 0.6)) + 0.03 * math.sin(math.pi * ph)
    outlined(d, (540, 165), "REINDEER FACTS!", fit_font(d, "REINDEER FACTS!", int(132 * sc), 1000), (255, 200, 120), stroke=DEEP, sw=14, anchor="mm")
    outlined(d, (540, 310), "with PIP", fit_font(d, "with PIP", int(118 * sc), 1000), WHITE, stroke=DEEP, sw=13, anchor="mm")
    outlined(d, (540, 430), "4 true facts for little ones", fit_font(d, "4 true facts for little ones", 60, 940), YEL, stroke=DEEP, sw=8, anchor="mm")
    for k, st in enumerate(TITLE_T):
        p = pop_in(t, st, 0.4)
        if p <= 0: continue
        x, y = ICON_X[k], 560
        r = 52 * min(1.15, p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 238), outline=(214, 160, 105), width=6)
        tmp = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        mini_icon(tmp, k, 70, 72, True)
        if p != 1.0:
            sz = max(1, int(140 * min(1.15, p)))
            tmp = tmp.resize((sz, sz), Image.LANCZOS)
        img.alpha_composite(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)))
        d = ImageDraw.Draw(img)
    q = smooth(prog(t, 0.0, 1.6))
    x = RX + 420 * (1 - q)
    draw_reindeer(img, t, x, PG, RS, -1, q < 1, 0, 1.0, False, joy=t >= TITLE_T[3])
    for k in range(4):
        st = 0.05 + k * 0.36
        if st <= t < 1.8:
            hoofprint(d, 1050 - k * 70, 1262, 22, (150, 105, 75))
    draw_pip(img, t, 260, PG, 0.95, flip_override=120 if t >= TITLE_T[1] else 60, joy=t >= TITLE_T[3],
             lift=30 * pulse(t, [TITLE_T[0], TITLE_T[3]], 0.45))
    if t > 0.75:
        draw_word_panel(img, t, TITLE_WORDS, TITLE_T, lyric_col)

def scene_outro(img, t):
    end_t = 20 * BAR
    oh = outro_hits()
    fin = t >= oh["wave"]
    hop = 22 * pulse(t, [oh["fun"], oh["know"], oh["wave"], oh["go"]], 0.45)
    draw_bunny(img, t, 500, PG, 0.78, "up" if fin and int(t / (2 * E)) % 2 == 0 else "down", hop * 0.8)
    info = draw_reindeer(img, t, 800, PG, 0.9, -1, False, 0, 1.0, False, joy=fin, hop=hop * 0.5)
    draw_chick(img, t, info["back"][0], info["back"][1] + 26, 0.62, fin and int(t / E) % 2 == 0, hop * 0.5)
    draw_pip(img, t, 240, PG, 0.92, flip_override=(150 if int(t / (2 * E)) % 2 == 0 else 60) if fin else 120 if t >= oh["fun"] else None,
             joy=fin, lift=26 * pulse(t, [oh["know"], oh["go"]], 0.45))
    hearts_up(img, t, oh["wave"], 540, 820, 1.4, 6, 2)
    hearts_up(img, t, oh["go"], 260, 820, 1.4, 6, 9)
    confetti(img, t, end_t + 0.1, 2.0, 30, 12)
    d = ImageDraw.Draw(img)
    if t < end_t:
        q = ease_back(min(1, (t - 18 * BAR) / 0.4))
        outlined(d, (540, 120), "REINDEER FACTS!", fit_font(d, "REINDEER FACTS!", int(112 * (0.6 + 0.4 * q)), 1000), (255, 200, 120), stroke=DEEP, sw=12, anchor="mm")
        draw_strip(img, t, True)
    else:
        p = min(1, (t - end_t) / 0.4)
        s2 = 0.6 + 0.4 * ease_back(p)
        outlined(d, (540, 220), "Bye bye!", font(int(170 * s2), True), YEL, stroke=DEEP, sw=13, anchor="mm")
        outlined(d, (540, 1350), "New Pip songs", font(80), WHITE, stroke=DEEP, anchor="mm")
        outlined(d, (540, 1450), "every day!", font(80), WHITE, stroke=DEEP, anchor="mm")


SCENE_FN = {"antlers": scene_antlers, "click": scene_click, "moss": scene_moss, "cosy": scene_cosy}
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
