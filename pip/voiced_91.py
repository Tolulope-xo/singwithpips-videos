"""Voiced version of Sing with Pip #91 "What's Inside? Guess with Pip!" — re-times song_91 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 79.6 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_91 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # word times from the transcriber, line starts / ends from the waveform
    ("What's", 0, 500), ('Inside', 500, 1500), ('Guess', 1600, 1900), ('with', 1900, 2100), ('Pip', 2100, 2600), ('Stripy', 4860, 5700), ('green', 5700, 6300), ('and', 6400, 6700), ('round', 6700, 7100), ('and', 7100, 7400), ('big', 7400, 8020), ('Apple', 9970, 10600), ('melon', 10700, 11170), ('or', 11470, 11700), ('a', 11700, 11800), ('fig', 11800, 12270), ('Open', 14110, 14600), ('up', 14700, 15200), ("It's", 15200, 15500), ('red', 15500, 15800), ('inside', 15800, 16500), ('Watermelon', 17720, 18800), ('slip', 18900, 19300), ('and', 19300, 19500), ('slide', 19500, 20100), ('Little', 21720, 22300), ('brown', 22400, 22800), ('and', 22900, 23100), ('fuzzy', 23100, 23600), ('too', 23600, 24060), ('Can', 25580, 25800), ('you', 25800, 26000), ('guess', 26000, 26500), ('It', 26500, 26800), ('tickles', 26800, 27250), ('you', 27250, 27500), ('Open', 28920, 29400), ('up', 29400, 29700), ("It's", 29700, 30000), ('green', 30000, 30400), ('inside', 30400, 31080), ('Kiwi', 32490, 33400), ('where', 33600, 33700), ('the', 33700, 33800), ('black', 33800, 34200), ('seeds', 34200, 34600), ('hide', 34600, 35120), ('Hard', 36480, 36900), ('and', 36900, 37100), ('hairy', 37100, 37600), ('knock', 37700, 38100), ('knock', 38100, 38400), ('knock', 38400, 38910), ('Is', 40270, 40400), ('it', 40400, 40600), ('just', 40600, 41000), ('a', 41000, 41100), ('funny', 41100, 41500), ('rock', 41500, 42040), ('Open', 43510, 44200), ('up', 44200, 44500), ("It's", 44600, 44900), ('white', 44900, 45600), ('inside', 45600, 46450), ('Coconut', 47830, 48800), ('a', 49000, 49100), ('boat', 49100, 49700), ('to', 49700, 49900), ('ride', 49900, 50510), ('Pink', 52000, 52500), ('and', 52500, 52800), ('spiky', 52800, 53700), ('what', 53800, 54300), ('a', 54300, 54500), ('sight', 54500, 55270), ('Is', 56480, 56700), ('it', 56700, 56900), ('dragon', 56900, 57560), ('Does', 57990, 58200), ('it', 58200, 58400), ('bite', 58400, 58860), ('Open', 60520, 61000), ('up', 61000, 61300), ('spotty', 61620, 62400), ('inside', 62400, 63150), ('Dragon', 64580, 65300), ('fruit', 65300, 65880), ('mouths', 66270, 66900), ('open', 67000, 67700), ('wide', 67700, 68440), ('Fruits', 70010, 70400), ('have', 70400, 70800), ('seeds', 70800, 71400), ('and', 71400, 71600), ('fruits', 71600, 72100), ('are', 72200, 72400), ('sweet', 72400, 73170), ('Which', 74480, 74900), ('one', 74900, 75400), ('would', 75500, 75800), ('you', 75800, 76100), ('like', 76100, 76500), ('to', 76500, 76700), ('eat', 76700, 77090), ('Bye', 78620, 79050), ('bye', 79050, 79570),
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
