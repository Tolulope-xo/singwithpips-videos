"""Voiced version of Sing with Pip #73 "Brush, Brush, Crocky! Sing with Pip!" — re-times song_73 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 80.0 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords): 6 title + lyric tokens + ONE "Bye-bye" matched first time
("good" "night" merged into one word). "go" / "Now" boundary (33.0 / 33.1 s) set from the waveform RMS.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_73 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Brush', 0, 500),
    ('brush', 700, 1200),
    ('Crocky', 1200, 2200),
    ('sing', 2300, 2600),
    ('with', 2600, 2900),
    ('Pip', 2900, 3400),
    ('Crocky', 5100, 5700),
    ('ate', 5700, 6000),
    ('a', 6100, 6200),
    ('sticky', 6200, 6800),
    ('sweet', 6800, 7400),
    ('Now', 8500, 8900),
    ("there's", 8900, 9200),
    ('sugar', 9200, 9700),
    ('on', 9800, 10100),
    ('his', 10100, 10400),
    ('teeth', 10400, 10800),
    ('Wet', 12300, 12700),
    ('the', 12700, 12800),
    ('brush', 12800, 13300),
    ('and', 13300, 13500),
    ('squeeze', 13500, 14000),
    ('the', 14000, 14100),
    ('paste', 14100, 14620),
    ('Just', 15900, 16200),
    ('a', 16200, 16300),
    ('pea', 16300, 16800),
    ('no', 16900, 17200),
    ('need', 17200, 17600),
    ('to', 17600, 17700),
    ('waste', 17700, 18300),
    ('Brush', 19500, 19900),
    ('the', 19900, 20100),
    ('top', 20100, 20500),
    ('teeth', 20500, 21000),
    ('round', 21100, 21500),
    ('and', 21500, 21700),
    ('round', 21700, 22260),
    ('Make', 23500, 23800),
    ('a', 23800, 23900),
    ('swishy', 23900, 24500),
    ('swashy', 24500, 25200),
    ('sound', 25200, 25840),
    ('Little', 27440, 27800),
    ('circles', 27800, 28500),
    ('nice', 28500, 28900),
    ('and', 28900, 29100),
    ('slow', 29100, 29640),
    ('Watch', 30920, 31300),
    ('the', 31300, 31500),
    ('yellow', 31500, 31900),
    ('stickies', 31900, 32600),
    ('go', 32600, 33000),
    ('Now', 33100, 33600),
    ('the', 33690, 33950),
    ('bottom', 34080, 34690),
    ('brush', 34900, 35300),
    ('them', 35300, 35700),
    ('too', 35700, 36220),
    ('One', 38020, 38600),
    ('and', 38600, 39000),
    ('two', 39000, 39500),
    ('and', 39500, 39800),
    ('three', 39800, 40300),
    ('Woohoo', 40600, 41400),
    ('Open', 43300, 44000),
    ('wide', 44000, 44700),
    ('and', 44700, 45000),
    ('reach', 45000, 45400),
    ('the', 45400, 45700),
    ('back', 45700, 46280),
    ('Clean', 47880, 48400),
    ('the', 48400, 48600),
    ('teeth', 48600, 49200),
    ('that', 49200, 49500),
    ('chew', 49500, 49900),
    ('your', 49900, 50200),
    ('snack', 50200, 50820),
    ('Lean', 52580, 53000),
    ('right', 53000, 53400),
    ('over', 53400, 54000),
    ('spit', 54100, 54400),
    ('it', 54400, 54620),
    ('out', 54800, 55300),
    ('Splish', 56940, 57800),
    ('the', 57900, 58000),
    ('bubbles', 58000, 58700),
    ('swirl', 58700, 59300),
    ('about', 59300, 59940),
    ('Morning', 61800, 62500),
    ('nighttime', 62500, 63300),
    ('every', 63400, 64000),
    ('day', 64000, 64600),
    ('Brushing', 65900, 66600),
    ('keeps', 66600, 67100),
    ('the', 67100, 67400),
    ('germs', 67400, 67900),
    ('away', 67900, 68500),
    ('Two', 70200, 70500),
    ('whole', 70500, 70900),
    ('minutes', 70900, 71500),
    ('clean', 71500, 72200),
    ('and', 72300, 72600),
    ('bright', 72600, 73200),
    ('Show', 74600, 75000),
    ('your', 75000, 75200),
    ('smile', 75200, 75900),
    ('and', 75900, 76200),
    ('then', 76200, 76560),
    ('goodnight', 76780, 77560),
    ('Bye-bye', 79120, 79940),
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
