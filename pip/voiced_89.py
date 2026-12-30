"""Voiced version of Sing with Pip #89 "Day and Night! Sing with Pip!" — re-times song_89 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 90.9 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_89 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # line starts / ends and the red / Pip boundary from the waveform
    ('Day', 0, 200), ('and', 200, 400), ('night', 400, 1000), ('Sing', 1400, 1800), ('with', 1800, 2000), ('Pip', 2000, 2240), ('Sun', 4680, 5200), ('is', 5200, 5400), ('up', 5500, 6000), ('the', 6000, 6100), ('sky', 6100, 6600), ('is', 6600, 6800), ('bright', 6800, 7540), ('Olive', 10480, 11000), ('Owl', 11100, 11400), ('has', 11400, 11700), ('flown', 11700, 12300), ('all', 12300, 12600), ('night', 12600, 13210), ('Pip', 15400, 15800), ('says', 15800, 16300), ('morning', 16400, 17100), ('time', 17200, 17500), ('to', 17500, 17600), ('play', 17600, 18200), ('Owl', 20710, 21100), ('says', 21100, 21600), ('good', 21700, 22000), ('night', 22000, 22600), ('sleep', 22700, 23100), ('all', 23100, 23300), ('day', 23300, 23790), ('Daytime', 26280, 27100), ('daytime', 27200, 27800), ('hear', 28000, 28400), ('the', 28400, 28500), ('bees', 28500, 29320), ('Squirrels', 31230, 31800), ('run', 31800, 32200), ('up', 32200, 32600), ('in', 32700, 32900), ('the', 32900, 33100), ('trees', 33100, 33750), ('Pip', 35890, 36200), ('and', 36200, 36500), ('Bunny', 36500, 37000), ('run', 37100, 37600), ('and', 37600, 37900), ('run', 37900, 38350), ('Owl', 40610, 40900), ('just', 40900, 41200), ('snores', 41200, 41700), ('till', 41700, 41900), ('day', 41900, 42200), ('is', 42200, 42400), ('done', 42400, 42910), ('Sun', 45170, 45600), ('goes', 45600, 45900), ('down', 45900, 46200), ('the', 46200, 46400), ('sky', 46400, 46800), ('turns', 46800, 47200), ('red', 47200, 47620), ('Pip', 47940, 48400), ('is', 48500, 48800), ('yawning', 48800, 49800), ('time', 49900, 50400), ('for', 50400, 50700), ('bed', 50700, 51220), ('Owl', 52910, 53300), ('wakes', 53300, 53900), ('up', 53900, 54400), ('and', 54400, 54700), ('stretches', 54700, 55600), ('wide', 55600, 56300), ('Breakfast', 58170, 58900), ('time', 58900, 59600), ('then', 59600, 59800), ('fly', 59800, 60400), ('outside', 60400, 61280), ('Nighttime', 62970, 64000), ('nighttime', 64000, 64800), ('moon', 64900, 65400), ('is', 65400, 65700), ('high', 65700, 66300), ('Owl', 67980, 68400), ('and', 68400, 68800), ('bats', 68800, 69400), ('are', 69400, 69700), ('in', 69700, 70000), ('the', 70000, 70100), ('sky', 70100, 70760), ('Hedgehog', 72360, 73200), ('snuffles', 73200, 73900), ('on', 74000, 74300), ('the', 74300, 74500), ('ground', 74500, 75270), ('Pip', 76790, 77200), ('is', 77200, 77600), ('sleeping', 77600, 78400), ('safe', 78500, 79000), ('and', 79000, 79300), ('sound', 79300, 79950), ('Day', 81330, 81600), ('for', 81600, 82000), ('me', 82000, 82600), ('and', 82700, 83000), ('night', 83000, 83300), ('for', 83300, 83600), ('you', 83600, 84190), ('Day', 85610, 86000), ('and', 86000, 86400), ('night', 86400, 86900), ('we', 87000, 87400), ('love', 87400, 87700), ('you', 87700, 88000), ('too', 88000, 88570), ('Bye', 90130, 90480), ('bye', 90480, 90900),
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
