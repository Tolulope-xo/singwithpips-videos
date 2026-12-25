"""Voiced version of Sing with Pip #78 "Haircut Day! Snip, Snip with Pip!" — re-times song_78 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 90.6 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_78 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("Haircut", 100, 1100), ("Day", 1100, 1700), ("Snip", 2000, 2500), ("snip", 2500, 3100), ("with", 3100, 3600), ("Pip", 3600, 4200),
    ("Leo's", 7500, 8200), ("mane", 8200, 8700), ("is", 8700, 9000), ("big", 9000, 9600), ("and", 9600, 9800), ("wild", 9800, 10600),
    ("Hop", 12800, 13200), ("up", 13200, 13400), ("on", 13400, 13600), ("the", 13600, 13700), ("chair", 13700, 14400), ("and", 14400, 14700), ("smile", 14700, 15400),
    ("Pop", 17700, 18000), ("a", 18000, 18100), ("cape", 18100, 18700), ("on", 18700, 19000), ("nice", 19100, 19600), ("and", 19600, 19900), ("neat", 19900, 20400),
    ("Pump", 22400, 22900), ("pump", 22900, 23400), ("pump", 23400, 24100), ("Up", 24300, 24700), ("goes", 24700, 25000), ("the", 25000, 25200), ("seat", 25200, 25800),
    ("Spray", 27800, 28200), ("the", 28200, 28400), ("water", 28400, 29000), ("spritz", 29200, 29700), ("spritz", 29700, 30100), ("spritz", 30100, 30900),
    ("Cooling", 32600, 33200), ("drops", 33200, 33800), ("and", 33800, 34100), ("tickly", 34100, 34700), ("bits", 34700, 35400),
    ("Comb", 37600, 38100), ("it", 38100, 38300), ("gently", 38300, 39100), ("comb", 39200, 39700), ("it", 39700, 40000), ("slow", 40000, 40600),
    ("Out", 42600, 42900), ("the", 42900, 43100), ("little", 43100, 43600), ("tangles", 43600, 44300), ("go", 44300, 44800),
    ("Feeling", 46700, 47200), ("nervous", 47200, 48000), ("That's", 48000, 48500), ("okay", 48500, 49200),
    ("Pip", 50400, 50700), ("is", 50700, 50900), ("here", 50900, 51300), ("with", 51300, 51600), ("you", 51600, 51900), ("today", 51900, 52600),
    ("Snip", 54000, 54700), ("snip", 54700, 55300), ("snip", 55300, 55800), ("The", 56500, 56600), ("curls", 56600, 57200), ("fall", 57200, 57600), ("down", 57600, 58200),
    ("Soft", 59300, 59800), ("and", 59800, 60100), ("golden", 60100, 60800), ("all", 61000, 61500), ("around", 61500, 62400),
    ("Whoosh", 63800, 64500), ("The", 65000, 65100), ("dryer", 65100, 65700), ("blows", 65700, 66200), ("warm", 66200, 66800), ("air", 66800, 67300),
    ("Fluffy", 68500, 69000), ("puffy", 69100, 69800), ("happy", 69900, 70600), ("hair", 70600, 71100),
    ("Look", 72200, 72900), ("the", 73200, 73300), ("mirror", 73300, 74000), ("shows", 74000, 74400), ("your", 74400, 74600), ("face", 74600, 75300),
    ("Every", 76700, 77100), ("curl", 77100, 77700), ("is", 77700, 78000), ("in", 78000, 78200), ("its", 78200, 78500), ("place", 78500, 79100),
    ("Thank", 80600, 80900), ("you", 80900, 81000), ("Grandpa", 81000, 81700), ("High", 82900, 83100), ("five", 83100, 83500), ("Pip", 83500, 83900),
    ("Haircut", 85400, 86000), ("day", 86000, 86200), ("is", 86200, 86500), ("fun", 86500, 87000), ("Snip", 87300, 87900), ("snip", 87900, 88400),
    ("Bye-bye", 90000, 90600),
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
