"""Voiced version of Sing with Pip #79 "Twelve Months! Sing with Pip!" — re-times song_79 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 82.4 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_79 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("Twelve", 100, 600), ("months", 600, 1500), ("sing", 1700, 2200), ("with", 2200, 2700), ("Pip", 2700, 3200), ("January", 4300, 5400), ("snowflakes", 5400, 6600),
    ("fall", 6600, 7100), ("February", 8400, 9400), ("hugs", 9500, 10000), ("for", 10000, 10500), ("all", 10500, 11000), ("March", 12400, 13100), ("is", 13100, 13400),
    ("windy", 13400, 14200), ("Kites", 14400, 14900), ("fly", 14900, 15400), ("high", 15400, 16000), ("Three", 17200, 17700), ("new", 17700, 18100), ("months", 18100, 18500),
    ("go", 18500, 18800), ("dancing", 18800, 19600), ("by", 19600, 20200), ("April", 21700, 22400), ("showers", 22400, 23300), ("splash", 23400, 23900), ("splash", 23900, 24400),
    ("splash", 24400, 25100), ("May", 26500, 27100), ("has", 27100, 27500), ("flowers", 27500, 28200), ("in", 28400, 28500), ("a", 28500, 28600), ("flash", 28600, 29400),
    ("June", 30800, 31400), ("is", 31400, 31800), ("sunny", 31800, 32300), ("lemonade", 32500, 33500), ("Sip", 34800, 35000), ("it", 35000, 35300), ("slowly", 35300, 36000),
    ("in", 36100, 36400), ("the", 36400, 36500), ("shade", 36500, 37000), ("July", 38300, 39200), ("beach", 39300, 39700), ("day", 39700, 40100), ("dig", 40200, 40600),
    ("dig", 40600, 41000), ("dig", 41000, 41400), ("August", 42800, 43400), ("castles", 43400, 44200), ("nice", 44320, 45000), ("and", 45030, 45300), ("big", 45480, 45960),
    ("In", 46030, 46480), ("September", 46480, 47800), ("off", 48100, 48600), ("we", 48600, 49000), ("go", 49000, 49600), ("Back", 51200, 51700), ("to", 51700, 52000),
    ("school", 52000, 52700), ("with", 52900, 53200), ("friends", 53200, 53700), ("we", 53700, 54000), ("know", 54000, 54600), ("In", 55700, 56100), ("October", 56200, 57300),
    ("leaves", 57500, 58100), ("fall", 58100, 58500), ("down", 58500, 59200), ("Red", 60200, 60800), ("and", 60800, 61300), ("orange", 61300, 62000), ("gold", 62200, 62700),
    ("and", 62700, 63100), ("brown", 63100, 63800), ("In", 65000, 65300), ("November", 65300, 66500), ("soup", 66600, 67200), ("is", 67200, 67600), ("hot", 67600, 68100),
    ("December", 69200, 70000), ("lights", 70000, 70600), ("what", 70900, 71400), ("a", 71400, 71700), ("lot", 71700, 72300), ("Twelve", 73500, 74100), ("whole", 74100, 74500),
    ("months", 74500, 75100), ("and", 75300, 75600), ("round", 75600, 76100), ("we", 76100, 76400), ("go", 76400, 77000), ("Happy", 78000, 78400), ("New", 78400, 78700),
    ("Year", 78700, 79200), ("say", 79400, 79800), ("hello", 79800, 80500), ("Bye-bye", 81800, 82400),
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
