"""Voiced version of Sing with Pip #72 "Reindeer Crunch! Count with Pip!" — re-times song_72 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 80.68 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords): 5 title + 110 lyric tokens + ONE "Bye-bye" matched first time
("Stomp" was heard as "Stump", timing fine). Line starts snapped to the waveform RMS onset.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_72 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Reindeer', 40, 1000),
    ('crunch', 1000, 1800),
    ('count', 1800, 2400),
    ('with', 2400, 2800),
    ('Pip', 2800, 3200),
    ('Four', 5000, 5400),
    ('big', 5400, 5900),
    ('carrots', 5900, 6700),
    ('in', 6800, 7200),
    ('the', 7200, 7400),
    ('snow', 7400, 8000),
    ('Swoosh', 8780, 9500),
    ('a', 9700, 9900),
    ('reindeer', 9900, 10700),
    ('says', 10700, 11200),
    ('hello', 11200, 11900),
    ('Munch', 13100, 13700),
    ('munch', 13700, 14200),
    ('munch', 14200, 14900),
    ('what', 15100, 15500),
    ('do', 15500, 15700),
    ('we', 15700, 15900),
    ('see', 15900, 16500),
    ('Count', 17420, 17800),
    ("what's", 17800, 18200),
    ('left', 18200, 18600),
    ('now', 18600, 19100),
    ('One', 19400, 19900),
    ('two', 20000, 20500),
    ('three', 20700, 21200),
    ('Three', 22640, 23100),
    ('big', 23100, 23600),
    ('carrots', 23600, 24400),
    ('in', 24400, 24800),
    ('the', 24800, 24900),
    ('snow', 24900, 25600),
    ('Tiptoe', 26480, 27200),
    ('tiptoe', 27200, 28000),
    ('nice', 28200, 28700),
    ('and', 28700, 28900),
    ('slow', 28900, 29500),
    ('Munch', 30840, 31400),
    ('munch', 31400, 31900),
    ('munch', 31900, 32600),
    ('she', 32700, 33000),
    ('likes', 33000, 33400),
    ('them', 33400, 33700),
    ('too', 33700, 34200),
    ('Count', 35200, 35600),
    ("what's", 35600, 35900),
    ('left', 35900, 36300),
    ('now', 36300, 36800),
    ('Just', 37000, 37500),
    ('one', 37500, 38000),
    ('two', 38200, 38700),
    ('Two', 38800, 39200),
    ('big', 39200, 39800),
    ('carrots', 39800, 40600),
    ('in', 40700, 41100),
    ('the', 41100, 41300),
    ('snow', 41300, 41900),
    ('Stomp', 43080, 43800),
    ('stomp', 43800, 44400),
    ('stomp', 44400, 45100),
    ('here', 45200, 45600),
    ('comes', 45600, 46000),
    ('big', 46000, 46500),
    ('Joe', 46500, 47100),
    ('Munch', 48200, 48800),
    ('munch', 48800, 49400),
    ('munch', 49400, 50100),
    ("that's", 50200, 50600),
    ('so', 50600, 51000),
    ('much', 51000, 51500),
    ('fun', 51500, 52100),
    ('Count', 53160, 53600),
    ("what's", 53600, 53800),
    ('left', 53800, 54200),
    ('now', 54200, 54700),
    ('Only', 54800, 55500),
    ('one', 55500, 56100),
    ('One', 57020, 57600),
    ('big', 57600, 58000),
    ('carrot', 58000, 58800),
    ('in', 58800, 59100),
    ('the', 59100, 59300),
    ('snow', 59300, 59900),
    ('Peekaboo', 61100, 61800),
    ("it's", 61900, 62200),
    ('little', 62200, 62700),
    ('Bo', 62700, 63300),
    ('Munch', 64400, 64900),
    ('munch', 64900, 65500),
    ('munch', 65500, 66200),
    ('and', 66400, 66600),
    ('now', 66600, 67000),
    ('we', 67000, 67200),
    ('know', 67200, 67800),
    ('none', 68700, 69100),
    ('are', 69100, 69300),
    ('left', 69300, 69800),
    ('now', 69800, 70200),
    ("That's", 70400, 70700),
    ('zero', 70700, 71400),
    ('Thank', 72600, 73000),
    ('you', 73000, 73200),
    ('Pip', 73200, 73800),
    ('They', 73900, 74100),
    ('fly', 74100, 74700),
    ('up', 74800, 75200),
    ('high', 75200, 75700),
    ('Merry', 76720, 77200),
    ('Christmas', 77200, 77900),
    ('Wave', 78100, 78500),
    ('goodbye', 78500, 79200),
    ('Bye-bye', 79300, 80500),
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
