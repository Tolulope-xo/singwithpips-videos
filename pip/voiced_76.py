"""Voiced version of Sing with Pip #76 "Guess My Job! Dress Up with Pip!" — re-times song_76 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 97.56 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_76 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('guess', 0, 300),
    ('my', 300, 600),
    ('job', 600, 1300),
    ('with', 1300, 1800),
    ('Pip', 1800, 2300),
    ('Big', 5400, 5800),
    ('red', 5800, 6300),
    ('engine', 6300, 7100),
    ('flashing', 7100, 7900),
    ('light', 7900, 8500),
    ('Spray', 11000, 11500),
    ('the', 11500, 11800),
    ('hose', 11800, 12400),
    ('with', 12400, 12800),
    ('all', 12900, 13200),
    ('my', 13200, 13600),
    ('might', 13600, 14300),
    ('Who', 16700, 17000),
    ('am', 17000, 17400),
    ('I', 17400, 17800),
    ('Come', 17900, 18200),
    ('take', 18200, 18500),
    ('a', 18500, 18600),
    ('guess', 18600, 19200),
    ('Firefighter', 21900, 22600),
    ('Pip', 22600, 23300),
    ('Yes', 23300, 23800),
    ('yes', 23800, 24200),
    ('yes', 24200, 24800),
    ('Yellow', 26600, 27100),
    ('hat', 27100, 27700),
    ('upon', 27700, 28300),
    ('my', 28300, 28600),
    ('head', 28600, 29100),
    ('Stack', 31500, 32000),
    ('the', 32000, 32300),
    ('bricks', 32300, 32900),
    ('in', 32900, 33200),
    ('rows', 33200, 33600),
    ('of', 33600, 33900),
    ('red', 33900, 34400),
    ('Who', 37000, 37300),
    ('am', 37300, 37600),
    ('I', 37600, 38000),
    ('Come', 38000, 38400),
    ('take', 38400, 38600),
    ('a', 38600, 38650),
    ('guess', 38650, 39200),
    ('Builder', 41500, 42000),
    ('Pip', 42000, 42500),
    ('Oh', 42500, 42800),
    ('yes', 42800, 43200),
    ('yes', 43200, 43500),
    ('yes', 43500, 44100),
    ('Squish', 46200, 46700),
    ('the', 46700, 46900),
    ('dough', 46900, 47500),
    ('and', 47500, 47800),
    ('roll', 47800, 48200),
    ('it', 48200, 48400),
    ('round', 48400, 49100),
    ('In', 51400, 51700),
    ('the', 51700, 52000),
    ('oven', 52000, 52600),
    ('warm', 52700, 53200),
    ('and', 53200, 53400),
    ('browned', 53400, 53900),
    ('Who', 53980, 54480),
    ('am', 54600, 55000),
    ('I', 55000, 55400),
    ('Come', 55400, 55700),
    ('take', 55700, 56300),
    ('a', 56300, 56400),
    ('guess', 56400, 57100),
    ('Baker', 59900, 60500),
    ('Pip', 60500, 61200),
    ('Oh', 61200, 61500),
    ('yes', 61500, 62000),
    ('yes', 62000, 62600),
    ('yes', 62600, 63200),
    ('Up', 65900, 66400),
    ('above', 66400, 67200),
    ('the', 67200, 67400),
    ('clouds', 67400, 68100),
    ('I', 68100, 68400),
    ('fly', 68400, 69100),
    ('Silver', 71500, 72000),
    ('wings', 72000, 72600),
    ('across', 72600, 73400),
    ('the', 73400, 73500),
    ('sky', 73500, 74200),
    ('Who', 76600, 76900),
    ('am', 76900, 77200),
    ('I', 77200, 77700),
    ('Come', 77700, 78000),
    ('take', 78000, 78400),
    ('a', 78500, 78600),
    ('guess', 78600, 79200),
    ('Pilot', 81600, 82200),
    ('Pip', 82200, 82700),
    ('Oh', 82700, 83000),
    ('yes', 83000, 83500),
    ('yes', 83500, 84000),
    ('yes', 84000, 84700),
    ('Big', 86900, 87300),
    ('or', 87300, 87500),
    ('small', 87500, 88200),
    ('what', 88200, 88500),
    ('will', 88500, 88700),
    ('you', 88700, 88900),
    ('be', 88900, 89300),
    ('Dream', 91800, 92200),
    ('it', 92200, 92600),
    ('try', 92600, 93100),
    ('it', 93100, 93500),
    ('just', 93500, 94000),
    ('like', 94000, 94200),
    ('me', 94200, 94600),
    ('Bye-bye', 96800, 97500),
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
