"""Voiced version of Sing with Pip #63 "Christmas Moves with Pip!" — re-times song_63 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 69.41 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 4 title + 114 lyric tokens + "Bye" "bye"
(TWO tokens, N_BYE=2); the 1st "Twinkle" was heard as "To winkle" (two tokens, merged by hand into one, 34.0-34.8 s);
"branches"/"jiggle"/"shining"/"fingers"/"around"/"merry" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_63 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Christmas', 100, 800),
    ('moves', 800, 1500),
    ('with', 1500, 2000),
    ('Pip.', 2000, 2400),
    ('Stand', 4400, 5000),
    ('up', 5000, 5200),
    ('tall', 5200, 5900),
    ('like', 6000, 6600),
    ('a', 6600, 6700),
    ('pine', 6700, 7200),
    ('tree.', 7200, 7500),
    ('Big', 9300, 9600),
    ('and', 9600, 9900),
    ('green', 9900, 10500),
    ('for', 10600, 10900),
    ('all', 10900, 11300),
    ('to', 11300, 11500),
    ('see.', 11500, 12000),
    ('Wave', 13400, 13900),
    ('your', 13900, 14100),
    ('branches', 14100, 15000),
    ('side', 15000, 15500),
    ('to', 15500, 15700),
    ('side,', 15700, 16500),
    ('move', 16600, 17100),
    ('with', 17100, 17400),
    ('Pip', 17400, 17800),
    ('at', 17900, 18200),
    ('Christmas', 18200, 18900),
    ('time.', 18900, 19500),
    ('Wobble', 21100, 21700),
    ('like', 21700, 22200),
    ('a', 22200, 22300),
    ('jelly', 22300, 23000),
    ('treat,', 23000, 23800),
    ('wobble', 23900, 24500),
    ('from', 24500, 24900),
    ('your', 24900, 25200),
    ('head', 25200, 25700),
    ('to', 25700, 25900),
    ('feet.', 25900, 26600),
    ('Shake', 28000, 28500),
    ('and', 28600, 28800),
    ('jiggle', 28800, 29400),
    ('slow', 29500, 30000),
    ('then', 30100, 30300),
    ('fast,', 30300, 31000),
    ('move', 31100, 31600),
    ('with', 31600, 31900),
    ('Pip', 31900, 32300),
    ('at', 32400, 32700),
    ('Christmas', 32700, 33400),
    ('time.', 33400, 33900),
    ('Twinkle', 34000, 34800),
    ('like', 34900, 35400),
    ('a', 35400, 35600),
    ('shining', 35600, 36400),
    ('star,', 36400, 37300),
    ('flash', 37500, 37900),
    ('your', 37900, 38100),
    ('fingers', 38100, 39000),
    ('near', 39000, 39400),
    ('and', 39400, 39700),
    ('far.', 39700, 40300),
    ('Open,', 41400, 42000),
    ('shut', 42000, 42500),
    ('and', 42600, 42900),
    ('twinkle', 42900, 43600),
    ('bright,', 43600, 44400),
    ('move', 44400, 44800),
    ('with', 44800, 45100),
    ('Pip', 45100, 45600),
    ('at', 45600, 45900),
    ('Christmas', 45900, 46500),
    ('time.', 46500, 47000),
    ('Spin', 48200, 48700),
    ('around', 48700, 49700),
    ('just', 49800, 50100),
    ('like', 50100, 50300),
    ('a', 50300, 50400),
    ('top,', 50400, 51200),
    ('round', 51400, 51800),
    ('and', 51800, 52000),
    ('round', 52000, 52600),
    ('and', 52700, 52900),
    ('then', 52900, 53300),
    ('we', 53300, 53500),
    ('stop.', 53500, 54000),
    ('Turn', 55100, 55600),
    ('around', 55600, 56300),
    ('the', 56300, 56600),
    ('other', 56600, 57000),
    ('way,', 57000, 57600),
    ('move', 57900, 58300),
    ('with', 58300, 58600),
    ('Pip', 58600, 59100),
    ('at', 59100, 59400),
    ('Christmas', 59400, 60000),
    ('time.', 60000, 60600),
    ('Tree', 61500, 62200),
    ('and', 62200, 62500),
    ('jelly,', 62500, 63100),
    ('star', 63200, 63800),
    ('and', 63800, 64100),
    ('top,', 64100, 64800),
    ('merry', 64900, 65500),
    ('Christmas,', 65500, 66300),
    ('hop', 66300, 66700),
    ('hop', 66700, 67100),
    ('hop.', 67100, 67500),
    ('Bye', 68600, 68800),
    ('bye.', 68800, 69400),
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
