"""Voiced version of Sing with Pip #92 "Mix the Colours! Paint with Pip!" — re-times song_92 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 91.1 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_92 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # word times from the transcriber ("colors" = colours), line starts / ends from the waveform
    ('Mix', 0, 560), ('the', 560, 800), ('colours', 800, 1700), ('paint', 1800, 2200), ('with', 2200, 2600), ('Pip', 2600, 3110), ('Red', 5580, 6000), ('paint', 6000, 6600), ('goes', 6600, 6900), ('drip', 6900, 7400), ('drip', 7400, 7800), ('drip', 7800, 8200), ('drop', 8200, 8580), ('Yellow', 10820, 11300), ('paint', 11300, 11700), ('goes', 11700, 12100), ('plip', 12100, 12500), ('plip', 12500, 12900), ('plop', 12900, 13290), ('Stir', 15560, 16000), ('them', 16000, 16400), ('stir', 16400, 16800), ('them', 16800, 17200), ('round', 17300, 17700), ('they', 17700, 18000), ('go', 18000, 18530), ('Orange', 20250, 20900), ('orange', 21000, 21500), ('look', 21600, 22100), ('hello', 22200, 22690), ('Yellow', 24980, 25500), ('jumps', 25500, 26000), ('and', 26100, 26300), ('blue', 26300, 26700), ('jumps', 26700, 27200), ('too', 27200, 27620), ('Squishy', 29820, 30500), ('squashy', 30500, 31200), ('sticky', 31300, 31900), ('goo', 31900, 32350), ('Stir', 34990, 35400), ('them', 35400, 35800), ('stir', 35800, 36100), ('them', 36100, 36500), ('have', 36700, 36900), ('you', 36900, 37100), ('seen', 37100, 37560), ('Green', 40200, 40700), ('green', 40700, 41200), ('green', 41300, 41800), ('a', 42000, 42200), ('wiggly', 42200, 42700), ('green', 42700, 43150), ('Red', 43240, 43900), ('and', 43900, 44400), ('blue', 44400, 45100), ('roll', 45300, 45800), ('down', 45800, 46200), ('the', 46200, 46400), ('hill', 46400, 46930), ('Splish', 47990, 48800), ('and', 48900, 49300), ('splash', 49300, 50100), ('they', 50300, 50600), ("can't", 50600, 51100), ('keep', 51100, 51500), ('still', 51500, 52100), ('Stir', 53210, 53900), ('them', 53900, 54300), ('stir', 54400, 54900), ('them', 54900, 55400), ('one', 55500, 56000), ('two', 56000, 56400), ('three', 56400, 57010), ('Purple', 58030, 58700), ('purple', 59250, 59800), ('grapes', 59800, 60400), ('for', 60400, 60700), ('me', 60700, 61150), ('One', 62490, 63000), ('last', 63000, 63500), ('pot', 63500, 64200), ('is', 64300, 64600), ('white', 64600, 65300), ('as', 65400, 65800), ('snow', 65800, 66400), ('Tip', 67580, 67900), ('it', 67900, 68200), ('in', 68200, 68580), ('the', 69000, 69200), ('red', 69200, 69670), ('just', 70100, 70700), ('so', 70700, 71180), ('Stir', 72280, 73000), ('them', 73000, 73400), ('stir', 73400, 73900), ('them', 73900, 74300), ('do', 74850, 75000), ('you', 75000, 75400), ('think', 75400, 75950), ('Pink', 77130, 77700), ('pink', 77700, 78200), ('pink', 78200, 78700), ("it's", 79240, 79500), ('pretty', 79500, 80200), ('pink', 80200, 80810), ('Mix', 81890, 82500), ('two', 82500, 82800), ('colours', 82800, 83540), ('make', 83940, 84200), ('one', 84200, 84800), ('new', 84800, 85420), ('Paint', 86520, 87100), ('a', 87100, 87400), ('rainbow', 87400, 88400), ('me', 88500, 89000), ('and', 89100, 89500), ('you', 89500, 89960), ('Bye', 89990, 90460), ('bye', 90500, 90960),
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
