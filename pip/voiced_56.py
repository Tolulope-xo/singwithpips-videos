"""Voiced version of Sing with Pip #56 "Pip Builds an Igloo!" — re-times song_56 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 66.16 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 117 tokens, all matched first time;
"into", "igloo's", "outside", "together", "anywhere" one token each, "Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_56 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Pip', 0, 600),
    ('builds', 700, 1000),
    ('an', 1000, 1200),
    ('igloo.', 1300, 2200),
    ('Pip', 3600, 4000),
    ('scoops', 4000, 4600),
    ('snow', 4600, 5200),
    ('into', 5300, 5800),
    ('a', 5800, 5900),
    ('box.', 5900, 6700),
    ('Pat', 7000, 7400),
    ('it,', 7400, 7700),
    ('flip', 7800, 8200),
    ('it,', 8200, 8600),
    ('out', 8700, 9000),
    ('it', 9000, 9300),
    ('pops.', 9300, 9900),
    ('Bunny', 11000, 11300),
    ('helps', 11300, 11700),
    ('to', 11700, 11900),
    ('make', 11900, 12300),
    ('some', 12300, 12500),
    ('more.', 12500, 13000),
    ("Let's", 13200, 13500),
    ('count', 13500, 13800),
    ('them.', 13800, 14200),
    ('One,', 14500, 15000),
    ('two,', 15300, 15800),
    ('three,', 16100, 16600),
    ('four.', 16900, 17400),
    ('Round', 18500, 19000),
    ('and', 19000, 19200),
    ('round', 19200, 19800),
    ('the', 19800, 19900),
    ('blocks', 19900, 20500),
    ('go', 20500, 20700),
    ('up.', 20700, 21200),
    ('Big', 21600, 21900),
    ('ones', 21900, 22200),
    ('first,', 22200, 22800),
    ('then', 22900, 23100),
    ('small', 23100, 23800),
    ('on', 23800, 24000),
    ('top.', 24000, 24400),
    ('Lean', 25000, 25500),
    ('them', 25500, 25700),
    ('in', 25700, 26100),
    ('and', 26200, 26600),
    ('pat', 26600, 26900),
    ('them', 26900, 27200),
    ('tight.', 27200, 27800),
    ('Now', 28200, 28600),
    ('our', 28600, 28800),
    ('dome', 28800, 29300),
    ('is', 29400, 29600),
    ('snowy', 29600, 30100),
    ('white.', 30100, 30700),
    ('Dig', 30800, 31200),
    ('a', 31300, 31500),
    ('door', 31500, 32200),
    ('down', 32300, 32600),
    ('at', 32600, 32800),
    ('the', 32800, 32900),
    ('side.', 32900, 33700),
    ('Pip', 33900, 34300),
    ('crawls', 34300, 34700),
    ('in.', 34700, 35200),
    ("It's", 35300, 35600),
    ('warm', 35600, 36100),
    ('inside.', 36100, 37000),
    ('Chick', 38400, 38700),
    ('brings', 38700, 39100),
    ('in', 39100, 39500),
    ('a', 39600, 39700),
    ('little', 39700, 40200),
    ('light.', 40200, 40900),
    ('Look,', 41100, 41700),
    ('our', 41700, 42000),
    ("igloo's", 42000, 42600),
    ('glowing', 42600, 43300),
    ('bright.', 43300, 43900),
    ('Friends', 45200, 45600),
    ('squeeze', 45600, 46100),
    ('in', 46100, 46500),
    ('and', 46600, 46900),
    ('snuggle', 46900, 47500),
    ('near.', 47500, 48100),
    ('Stars', 48600, 49200),
    ('come', 49200, 49500),
    ('out.', 49500, 50000),
    ('The', 50100, 50200),
    ('sky', 50200, 50800),
    ('is', 50800, 51100),
    ('clear.', 51100, 51800),
    ('Cold', 52900, 53300),
    ('outside,', 53300, 54200),
    ('but', 54300, 54500),
    ("we're", 54500, 54900),
    ('all', 54900, 55200),
    ('in.', 55200, 55600),
    ('Work', 55900, 56300),
    ('together,', 56300, 57000),
    ('we', 57200, 57500),
    ('all', 57500, 57900),
    ('win.', 57900, 58400),
    ('Snowy', 59500, 60100),
    ('blocks', 60100, 60700),
    ('and', 60700, 61000),
    ('friends', 61000, 61500),
    ('who', 61500, 61700),
    ('care.', 61700, 62300),
    ('We', 62500, 62700),
    ('can', 62700, 63000),
    ('build', 63000, 63400),
    ('it', 63400, 63700),
    ('anywhere.', 63700, 64500),
    ('Bye-bye.', 65500, 66100),
]

def expand(raw):
    return [(a, b) for txt, a, b in raw]

WT = expand(RAW)
BAR = S.BAR
wi = N_TITLE
segments = []

def compress(ws, pad0=0.04, pad1=0.08):
    pieces, times, cur = [], [], 0.0
    for i, (a, b) in enumerate(ws):
        a /= 1000; b /= 1000
        s0 = a - (pad0 if i == 0 else 0)
        if i + 1 < len(ws):
            gap = ws[i + 1][0] / 1000 - b
            e0 = b + min(max(gap, 0), MAX_GAP)
        else:
            e0 = b + pad1
        times.append((cur + (a - s0), cur + (b - s0)))
        pieces.append((max(0, s0), e0)); cur += e0 - s0
    return pieces, times, cur

for L in S.LINES:
    n = len(L["words"])
    ws = WT[wi:wi + n]; wi += n
    assert len(ws) == n
    pieces, times, length = compress(ws)
    place = L["bar"] * BAR + 0.04
    fit = FIT if length / (FIT * BAR) <= 1.15 else FIT_MAX
    f = max(1.0, length / (fit * BAR))
    L["t"] = L["bar"] * BAR
    L["wt"] = [place + a / f for a, b in times]
    L["we"] = [place + b / f for a, b in times]
    segments.append((pieces, place, f))
assert wi + N_BYE == len(WT), (wi, len(WT))
for i, L in enumerate(S.LINES):
    L["end"] = S.LINES[i + 1]["t"] if i + 1 < len(S.LINES) else (S.TOTAL_BARS - 1) * BAR
    syl = []
    for (w, nsyl), a, b in zip(L["words"], L["wt"], L["we"]):
        syl += [a + (b - a) * j / nsyl for j in range(nsyl)]
    L["syl"] = syl
tp, tt, _ = compress(WT[:N_TITLE])
bp, bt, _ = compress(WT[-N_BYE:], pad1=0.12)
segments += [(tp, 0.9, 1.0), (bp, (S.TOTAL_BARS - 1) * BAR + 0.15, 1.0)]
S.EXTRA_ONSETS[:] = [0.9 + a for a, b in tt] + [(S.TOTAL_BARS - 1) * BAR + 0.15 + a for a, b in bt]
S.TITLE_T[:] = [0.9 + a for a, b in tt]

def make_audio(path):
    SR = S.SR
    n = int((S.DUR + 1.5) * SR)
    music = S.make_music(n, with_lead=False)
    w = wave.open(VOICE); vsr = w.getframerate()
    src = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    voice = np.zeros(n)
    tmpdir = os.path.join(os.path.dirname(path), "vseg"); os.makedirs(tmpdir, exist_ok=True)
    xf = int(0.006 * vsr)
    for i, (pieces, place, f) in enumerate(segments):
        seg = np.zeros(0)
        for a, b in pieces:
            p = src[max(0, int(a * vsr)): int(b * vsr)].copy()
            if len(seg) and len(p) > 2 * xf:
                p[:xf] *= np.linspace(0, 1, xf); seg[-xf:] *= np.linspace(1, 0, xf)
            seg = np.concatenate([seg, p])
        p_in = os.path.join(tmpdir, f"s{i}.wav"); p_out = os.path.join(tmpdir, f"o{i}.wav")
        with wave.open(p_in, "wb") as o:
            o.setnchannels(1); o.setsampwidth(2); o.setframerate(vsr); o.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p_in, "-af", f"atempo={f:.4f}", "-ar", str(SR), "-ac", "1", p_out], check=True)
        with wave.open(p_out) as o:
            y = np.frombuffer(o.readframes(o.getnframes()), np.int16).astype(float) / 32768
        fade = min(len(y) // 4, int(0.02 * SR))
        y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
        i0 = int(place * SR); j0 = min(n, i0 + len(y)); voice[i0:j0] += y[: j0 - i0]
    music /= np.abs(music).max()
    voice /= np.abs(voice).max()
    env = np.convolve(np.abs(voice), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
    duck = 1 - 0.45 * np.clip(env / (env.max() * 0.25), 0, 1)
    out = music * 0.55 * duck + voice * 0.95
    out /= np.abs(out).max() * 1.08
    with wave.open(path, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if mode == "audio":
        make_audio(os.path.join(out, "song.wav"))
    elif mode == "frames":
        for t in map(float, sys.argv[3:]):
            S.frame_at(t).save(os.path.join(out, f"f_{t:05.2f}.jpg"), quality=88)
    elif mode == "scene":
        sc = next(s for s in S.SCENES if s[0] == sys.argv[3])
        S.render_scene(*sc, out)
    print("segment factors:", [round(s[2], 2) for s in segments], "DUR", round(S.DUR, 2))
