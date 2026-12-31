"""Voiced version of Sing with Pip #90 "Raindrop Trip! Sing with Pip!" — re-times song_90 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 83.6 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_90 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # line starts / ends and the go / On boundary from the waveform
    ('Raindrop', 0, 1000), ('Trip', 1000, 1370), ('Sing', 1940, 2500), ('with', 2500, 2900), ('Pip', 2900, 3370), ('Little', 5300, 5800), ('Drop', 5800, 6400), ('is', 6400, 6800), ('in', 6900, 7300), ('the', 7300, 7500), ('sea', 7500, 7960), ('Splash', 9640, 10400), ('and', 10400, 10700), ('splash', 10700, 11400), ('and', 11400, 11700), ('play', 11700, 12200), ('with', 12200, 12600), ('me', 12600, 13090), ('Sunshine', 14780, 15500), ('makes', 15500, 15800), ('her', 15800, 16100), ('warm', 16100, 16700), ('and', 16700, 17000), ('light', 17000, 17690), ('Up', 19070, 19300), ('she', 19300, 19600), ('floats', 19600, 20400), ('way', 20500, 21100), ('out', 21100, 21300), ('of', 21300, 21500), ('sight', 21500, 22170), ('Up', 23790, 24000), ('so', 24000, 24400), ('high', 24400, 25000), ('the', 25100, 25400), ('air', 25400, 25800), ('is', 25800, 26000), ('cold', 26000, 26640), ('Lots', 28210, 28700), ('of', 28700, 28800), ('drops', 28800, 29400), ('have', 29500, 29700), ('hands', 29700, 30300), ('to', 30300, 30400), ('hold', 30400, 30910), ('Now', 32340, 32700), ('they', 32700, 32900), ('make', 32900, 33300), ('a', 33300, 33500), ('big', 33500, 34100), ('gray', 34100, 34500), ('cloud', 34500, 35250), ('Rumble', 36770, 37600), ('rumble', 37600, 38170), ('that', 38460, 38800), ('was', 38800, 39000), ('loud', 39000, 39720), ('Pitter', 41370, 41800), ('patter', 41800, 42400), ('down', 42400, 42800), ('they', 42800, 43000), ('go', 43000, 43670), ('On', 43890, 44300), ('the', 44300, 44600), ('roof', 44600, 45200), ('and', 45300, 45600), ('grass', 45600, 46100), ('below', 46100, 46870), ('Pip', 48410, 48800), ('has', 48800, 49200), ('boots', 49200, 49800), ('and', 49800, 50100), ('jumps', 50100, 50600), ('right', 50600, 51000), ('in', 51000, 51350), ('Splish', 52570, 53100), ('and', 53200, 53500), ('splash', 53500, 54100), ('and', 54200, 54500), ('spin', 54500, 55000), ('spin', 55000, 55400), ('spin', 55400, 55990), ('Little', 57450, 57900), ('stream', 57900, 58700), ('runs', 58800, 59200), ('down', 59200, 59700), ('the', 59700, 59800), ('hill', 59800, 60280), ('Round', 61640, 62200), ('the', 62200, 62500), ('rocks', 62500, 63000), ('it', 63000, 63300), ("won't", 63300, 63600), ('keep', 63600, 64000), ('still', 64000, 64510), ('Now', 66110, 66600), ('the', 66600, 66800), ('river', 66800, 67400), ('wide', 67500, 68100), ('and', 68100, 68400), ('free', 68400, 68810), ('takes', 70210, 70700), ('our', 70700, 70900), ('drop', 70900, 71370), ('back', 71690, 72100), ('to', 72100, 72400), ('the', 72400, 72500), ('sea', 72500, 72960), ('Up', 74410, 74800), ('and', 74900, 75200), ('down', 75200, 75800), ('and', 75800, 76100), ('round', 76100, 76600), ('again', 76600, 77240), ('Thank', 78550, 78900), ('you', 78900, 79100), ('sun', 79100, 79800), ('and', 79800, 80100), ('thank', 80100, 80600), ('you', 80600, 80800), ('rain', 80800, 81320), ('Bye', 82680, 82900), ('bye', 82900, 83580),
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
