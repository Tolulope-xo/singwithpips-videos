"""Voiced version of Sing with Pip #66 "Shadow Show! Guess with Pip!" — re-times song_66 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 78.2 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 5 title + 112 lyric tokens + ONE
"Bye-bye" token (N_BYE=1), all matched first time; "peekaboo"/"Kangaroo"/"Reindeer"/"Squirrel" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_66 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Shadow', 100, 800),
    ('show,', 800, 1400),
    ('guess', 1700, 2300),
    ('with', 2300, 2800),
    ('Pip.', 2800, 3200),
    ('Shadow,', 4800, 5500),
    ('shadow', 5500, 6400),
    ('on', 6500, 6800),
    ('the', 6800, 7000),
    ('wall,', 7000, 7600),
    ('branchy', 8900, 9800),
    ('antlers', 10000, 10700),
    ('big', 10700, 11300),
    ('and', 11300, 11600),
    ('tall.', 11600, 12200),
    ('Pulls', 13400, 13800),
    ('a', 13800, 13900),
    ('sleigh', 13900, 14500),
    ('through', 14500, 14800),
    ('Christmas', 14800, 15600),
    ('snow.', 15600, 16200),
    ('Reindeer,', 17400, 18300),
    ('reindeer,', 18300, 19200),
    ('off', 19300, 19700),
    ('we', 19700, 20100),
    ('go.', 20100, 20900),
    ('Shadow,', 22200, 23000),
    ('shadow', 23000, 23800),
    ('on', 23900, 24200),
    ('the', 24200, 24400),
    ('wall,', 24400, 25000),
    ('bushy', 26300, 26800),
    ('tail', 26800, 27400),
    ('and', 27500, 27800),
    ('ears', 27900, 28400),
    ('so', 28400, 28700),
    ('small.', 28700, 29400),
    ('Hides', 30700, 31200),
    ('its', 31200, 31400),
    ('nuts', 31400, 32000),
    ('beneath', 32000, 32500),
    ('a', 32500, 32600),
    ('tree.', 32600, 33200),
    ('Squirrel,', 34500, 35400),
    ('squirrel,', 35500, 36300),
    ('look', 36500, 36900),
    ('and', 36900, 37200),
    ('see.', 37200, 37800),
    ('Shadow,', 39200, 40000),
    ('shadow', 40000, 40700),
    ('on', 40900, 41200),
    ('the', 41200, 41300),
    ('wall,', 41300, 42000),
    ('hop,', 42000, 42600),
    ('hop,', 42600, 43200),
    ('hop', 43200, 43900),
    ('and', 44000, 44400),
    ('never', 44400, 45000),
    ('fall.', 45000, 45600),
    ('Baby', 46700, 47200),
    ('peeks', 47200, 47600),
    ('out,', 47600, 48200),
    ('peekaboo.', 48300, 49400),
    ('Kangaroo,', 50500, 51700),
    ('hello', 51800, 52300),
    ('to', 52300, 52500),
    ('you.', 52500, 53000),
    ('Shadow,', 54100, 54800),
    ('shadow', 54800, 55700),
    ('on', 55900, 56200),
    ('the', 56200, 56300),
    ('wall,', 56300, 56900),
    ('slowly,', 57800, 58600),
    ('slowly', 58600, 59600),
    ('it', 59700, 60000),
    ('can', 60000, 60300),
    ('crawl.', 60300, 60900),
    ('Hides', 61900, 62300),
    ('inside', 62300, 63200),
    ('its', 63200, 63500),
    ('shell', 63500, 64000),
    ('so', 64000, 64400),
    ('neat.', 64400, 65100),
    ('Turtle,', 66000, 66600),
    ('turtle,', 66800, 67400),
    ('little', 67600, 67900),
    ('feet.', 67900, 68500),
    ('Reindeer,', 69500, 70400),
    ('squirrel,', 70600, 71400),
    ('kangaroo,', 71600, 72500),
    ('turtle', 73700, 74200),
    ('too.', 74200, 74800),
    ('We', 75000, 75300),
    ('guessed,', 75300, 75900),
    ('did', 76000, 76200),
    ('you?', 76200, 76500),
    ('Bye-bye.', 77500, 78100),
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
