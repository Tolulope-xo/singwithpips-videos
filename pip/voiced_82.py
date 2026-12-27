"""Voiced version of Sing with Pip #82 "Funny Faces! Copy Pip!" — re-times song_82 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 78.8 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_82 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("Funny", 100, 500), ("faces", 500, 1700), ("copy", 1800, 2400), ("Pip", 2400, 2900), ("Puff", 4380, 4700), ("your", 4700, 4900),
    ("cheeks", 4900, 5400), ("up", 5400, 5800), ("big", 5900, 6400), ("and", 6400, 6700), ("round", 6700, 7280), ("like", 8500, 8700),
    ("a", 8700, 8800), ("fish", 8800, 9600), ("without", 9600, 10300), ("a", 10300, 10400), ("sound", 10400, 11100), ("Three", 12320, 12780),
    ("two", 13090, 13600), ("one", 13800, 14280), ("now", 14600, 14800), ("hold", 14800, 15200), ("that", 15200, 15400), ("pose", 15400, 16060),
    ("Pop", 17200, 17500), ("and", 17850, 18200), ("out", 18200, 18500), ("the", 18500, 18700), ("big", 18700, 19100), ("puff", 19100, 19500),
    ("goes", 19500, 20020), ("Stick", 21020, 21500), ("your", 21500, 21700), ("tongue", 21700, 22200), ("out", 22200, 22600), ("long", 22700, 23200),
    ("and", 23200, 23400), ("pink", 23400, 24000), ("One", 25120, 25300), ("eye", 25300, 25400), ("shut", 25400, 26000), ("now", 26100, 26300),
    ("wink", 26300, 26700), ("wink", 26800, 27200), ("wink", 27200, 27600), ("Three", 28640, 29020), ("two", 29320, 29740), ("one", 30080, 30500),
    ("now", 30700, 31000), ("hold", 31000, 31300), ("that", 31300, 31500), ("pose", 31500, 32140), ("Can", 33120, 33300), ("your", 33300, 33500),
    ("tongue", 33500, 33900), ("tip", 33900, 34200), ("touch", 34200, 34600), ("your", 34600, 34800), ("nose", 34800, 35580), ("Make", 35720, 36100),
    ("your", 36250, 36800), ("eyes", 36800, 37300), ("go", 37300, 37700), ("big", 37700, 38300), ("and", 38300, 38600), ("wide", 38600, 39300),
    ("Look", 40360, 40700), ("up", 40800, 41000), ("look", 41400, 41700), ("down", 41700, 42300), ("side", 42500, 43000), ("to", 43000, 43200),
    ("side", 43200, 43900), ("Three", 44800, 45300), ("two", 45400, 45900), ("one", 46000, 46600), ("now", 46700, 47100), ("hold", 47100, 47500),
    ("that", 47500, 47900), ("pose", 47900, 48560), ("Boo", 49820, 50400), ("surprise", 50500, 51300), ("from", 51300, 51600), ("head", 51600, 52100),
    ("to", 52100, 52400), ("toes", 52400, 53160), ("Scrunch", 54200, 55000), ("your", 55000, 55300), ("nose", 55300, 56000), ("up", 56000, 56200),
    ("grumpy", 56200, 56900), ("bear", 56900, 57480), ("Shake", 58800, 59300), ("your", 59300, 59600), ("messy", 59600, 60300), ("messy", 60400, 61100),
    ("hair", 61200, 61640), ("Three", 62680, 63200), ("two", 63300, 63800), ("one", 63900, 64400), ("now", 64500, 64800), ("hold", 64800, 65200),
    ("that", 65200, 65700), ("pose", 65700, 66320), ("Now", 67120, 67600), ("a", 67600, 67700), ("smile", 67700, 68500), ("and", 68600, 68900),
    ("there", 68900, 69400), ("it", 69400, 69700), ("grows", 69700, 70480), ("See", 71280, 71800), ("our", 71800, 72100), ("faces", 72100, 72800),
    ("take", 72900, 73300), ("a", 73300, 73400), ("look", 73400, 73980), ("Stick", 74860, 75200), ("them", 75200, 75600), ("in", 75700, 75900),
    ("our", 75900, 76200), ("photo", 76200, 76800), ("book", 76800, 77200), ("Bye-bye", 78000, 78600),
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
    assert all(S._key(w) == S._key(r[0]) for (w, _), r in zip(L['words'], RAW[wi - n:wi])), L['words']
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
