"""Voiced version of Sing with Pip #60 "Longest Night! Sing with Pip!" — re-times song_60 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 74.35 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 112 tokens, all matched first time;
"Shortest"/"Longest"/"pinky"/"crunchy"/"circles"/"tonight"/"Bunny's"/"Chicky"/"twinkling"/"around"/"curtain" one token each,
"Cosy" heard as "Cozy", "Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_60 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('longest', 100, 800),
    ('night,', 800, 1500),
    ('sing', 1600, 1900),
    ('with', 1900, 2200),
    ('Pip.', 2200, 2600),
    ('Shortest', 4500, 5300),
    ('day,', 5300, 5800),
    ('the', 5900, 6000),
    ('sun', 6000, 6500),
    ('sinks', 6500, 7000),
    ('low.', 7000, 7500),
    ('Pip', 7800, 8000),
    ('says,', 8000, 8500),
    ('wait,', 8500, 9000),
    ("don't", 9100, 9400),
    ('go,', 9400, 9800),
    ("don't", 9800, 10200),
    ('go.', 10200, 10600),
    ('Orange', 12200, 12800),
    ('sky', 12800, 13500),
    ('and', 13500, 13800),
    ('pinky', 13800, 14300),
    ('glow,', 14300, 14900),
    ('time', 15200, 15600),
    ('for', 15600, 15800),
    ('home', 15800, 16400),
    ('through', 16500, 16700),
    ('crunchy', 16700, 17300),
    ('snow.', 17300, 17800),
    ('Click,', 19300, 19800),
    ('the', 20000, 20100),
    ('torch', 20100, 20600),
    ('makes', 20600, 21000),
    ('circles', 21000, 21600),
    ('bright,', 21600, 22200),
    ('shadows', 22500, 23100),
    ('on', 23100, 23300),
    ('the', 23300, 23400),
    ('wall', 23400, 23800),
    ('tonight.', 23800, 24400),
    ("Bunny's", 26000, 26500),
    ('ears', 26600, 27200),
    ('go', 27200, 27400),
    ('flop', 27400, 27900),
    ('and', 28000, 28100),
    ('hop.', 28100, 28600),
    ('Chicky', 28900, 29400),
    ('wings', 29400, 29900),
    ('go', 29900, 30100),
    ('flap,', 30100, 30800),
    ('then', 30900, 31100),
    ('stop.', 31100, 31500),
    ('Longest', 31600, 32600),
    ('night,', 32600, 33200),
    ('the', 33400, 33500),
    ('moon', 33500, 34100),
    ('is', 34200, 34500),
    ('round.', 34500, 35300),
    ('Stars', 36400, 37100),
    ('are', 37100, 37300),
    ('twinkling', 37300, 38200),
    ('all', 38300, 38700),
    ('around.', 38700, 39500),
    ('Cozy', 40900, 41700),
    ('blankets,', 41700, 42700),
    ('warm', 42800, 43400),
    ('and', 43400, 43700),
    ('deep.', 43700, 44100),
    ('Close', 44800, 45300),
    ('your', 45300, 45600),
    ('eyes', 45600, 46200),
    ('and', 46300, 46600),
    ('go', 46600, 47000),
    ('to', 47000, 47200),
    ('sleep.', 47200, 47800),
    ('Morning', 49100, 49800),
    ('comes,', 49800, 50500),
    ('the', 50700, 50800),
    ('sun', 50800, 51300),
    ('is', 51300, 51600),
    ('back', 51600, 52200),
    ('peeking', 53300, 53800),
    ('through', 53800, 54200),
    ('the', 54200, 54400),
    ('curtain', 54400, 54900),
    ('crack.', 54900, 55400),
    ('Each', 56800, 57200),
    ('new', 57200, 57700),
    ('day', 57700, 58200),
    ('from', 58200, 58600),
    ('now,', 58600, 59200),
    ("you'll", 59200, 59500),
    ('see', 59500, 60000),
    ('longer', 61200, 61900),
    ('light', 61900, 62600),
    ('for', 62700, 62900),
    ('you', 62900, 63400),
    ('and', 63400, 63600),
    ('me.', 63600, 64000),
    ('Shortest', 65400, 66200),
    ('day', 66200, 66800),
    ('and', 66800, 67100),
    ('longest', 67100, 67900),
    ('night.', 67900, 68500),
    ('Soon', 69400, 69900),
    ('the', 69900, 70000),
    ('sun', 70000, 70600),
    ('will', 70700, 70900),
    ('shine', 70900, 71500),
    ('more', 71500, 71800),
    ('bright.', 71800, 72500),
    ('Bye-bye.', 73700, 74300),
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
