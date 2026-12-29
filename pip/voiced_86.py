"""Voiced version of Sing with Pip #86 "Bird Beaks! Guess with Pip!" — re-times song_86 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 71.8 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_86 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # title and "right / Who" boundaries set from the waveform; "peek a boo" joined
    ('Bird', 10, 360), ('beaks', 390, 930), ('guess', 1150, 1600), ('with', 1680, 1970), ('Pip', 2110, 2400),
    ('Look', 3830, 4500), ('a', 4600, 4700), ('beak', 4700, 5300), ('that', 5300, 5500), ('is', 5500, 5800), ('so', 5800, 6400), ('wide', 6400, 7150),
    ('Scoop', 7940, 8700), ('the', 8900, 9000), ('water', 9000, 9700), ('goes', 9700, 10300), ('inside', 10300, 11340),
    ('Can', 12340, 12700), ('you', 12700, 12800), ('guess', 12800, 13200), ('it', 13200, 13600), ('yes', 13800, 14200), ('you', 14200, 14400), ('can', 14400, 14920),
    ("It's", 15590, 16000), ('the', 16000, 16200), ('big', 16200, 16900), ('white', 17000, 17500), ('pelican', 17600, 18390),
    ('Like', 19740, 20100), ('a', 20100, 20200), ('straw', 20200, 20900), ('so', 21000, 21300), ('long', 21300, 21900), ('and', 21900, 22200), ('thin', 22200, 22690),
    ('In', 23490, 24000), ('the', 24000, 24200), ('flower', 24200, 24800), ('dip', 25000, 25300), ('it', 25300, 25600), ('in', 25600, 25900),
    ('Fastest', 27020, 27800), ('wings', 27800, 28400), ('you', 28400, 28600), ('ever', 28600, 29100), ('heard', 29100, 29670),
    ("It's", 30500, 30800), ('a', 30800, 31000), ('little', 31000, 31700), ('hummingbird', 31800, 32740),
    ('See', 34060, 34500), ('this', 34500, 34800), ('beak', 34800, 35400), ('so', 35500, 35800), ('big', 35800, 36400), ('and', 36400, 36600), ('bright', 36600, 37310),
    ('Picking', 38330, 38900), ('berries', 38900, 39600), ('left', 39600, 40100), ('and', 40200, 40400), ('right', 40400, 40985),
    ('Who', 41045, 41300), ('can', 41300, 41600), ('reach', 41600, 42000), ('them', 42000, 42400), ('guess', 42700, 43200), ('guess', 43400, 44000), ('who', 44100, 44500),
    ("It's", 45330, 45600), ('a', 45600, 45800), ('toucan', 45800, 46760), ('peekaboo', 47110, 48300),
    ('One', 49060, 49500), ('more', 49500, 49800), ('beak', 49800, 50300), ('so', 50400, 50600), ('small', 50600, 51400), ('and', 51400, 51700), ('neat', 51700, 52140),
    ('Orange', 52940, 53500), ('beak', 53500, 54000), ('and', 54100, 54400), ('orange', 54400, 55000), ('feet', 55000, 55610),
    ('Waddling', 56250, 57000), ('up', 57100, 57500), ('who', 57600, 57900), ('can', 57900, 58200), ('it', 58200, 58400), ('be', 58400, 58750),
    ('Look', 59510, 60100), ("it's", 60200, 60500), ('Pip', 60500, 61000), ("it's", 61200, 61500), ('me', 61500, 61960), ("it's", 62040, 62300), ('me', 62300, 62800),
    ('Scoop', 63530, 64300), ('and', 64300, 64600), ('sip', 64600, 65100), ('and', 65200, 65600), ('pick', 65600, 66100), ('and', 66100, 66400), ('peck', 66400, 66890),
    ('Every', 67640, 68100), ('beak', 68100, 68600), ('is', 68600, 68900), ('just', 68900, 69500), ('the', 69500, 69600), ('best', 69600, 70230),
    ('Bye-bye', 71070, 71810),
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
    assert all(S._key(w).replace("'", '') == S._key(r[0]).replace("'", '') for (w, _), r in zip(L['words'], RAW[wi - n:wi])), L['words']
    pieces, times, length = compress(ws)
    place = L["bar"] * BAR + 0.04
    room = L["span"] * BAR
    fit = FIT if length / (FIT * room) <= 1.15 else FIT_MAX
    f = max(1.0, length / (fit * room))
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
