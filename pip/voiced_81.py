"""Voiced version of Sing with Pip #81 "Playground Zoom! Guess with Pip!" — re-times song_81 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 84.8 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_81 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("Playground", 100, 1100), ("zoom", 1100, 1660), ("Guess", 2000, 2400), ("with", 2400, 2900), ("Pip", 2900, 3400), ("Climb", 5160, 5700), ("the", 5700, 5800),
    ("ladder", 5800, 6420), ("One", 6650, 7160), ("two", 7400, 7800), ("three", 8040, 8480), ("What's", 9880, 10300), ("so", 10300, 10600), ("shiny", 10600, 11320),
    ("can", 11670, 11900), ("you", 11900, 12100), ("see", 12100, 12440), ("Zoom", 13960, 14400), ("out", 14400, 14800), ("zoom", 14900, 15200), ("out", 15200, 15600),
    ("It's", 15890, 16100), ("a", 16100, 16200), ("slide", 16200, 17080), ("Feet", 18400, 18700), ("go", 18700, 19000), ("first", 19000, 19600), ("and", 19600, 20100),
    ("down", 20100, 20500), ("we", 20500, 20700), ("glide", 20700, 21200), ("Two", 22770, 23100), ("long", 23100, 23500), ("chains", 23500, 24200), ("and", 24300, 24500),
    ("one", 24500, 25000), ("red", 25000, 25400), ("seat", 25400, 25900), ("Hold", 27300, 27600), ("on", 27600, 27900), ("tight", 27900, 28400), ("and", 28400, 28700),
    ("kick", 28700, 29000), ("your", 29000, 29300), ("feet", 29300, 29800), ("Zoom", 31330, 31800), ("out", 31800, 32200), ("zoom", 32300, 32700), ("out", 32700, 33000),
    ("It's", 33260, 33500), ("a", 33500, 33600), ("swing", 33600, 34360), ("Up", 35560, 35800), ("so", 35800, 36200), ("high", 36200, 36800), ("we", 36800, 37000),
    ("laugh", 37000, 37420), ("and", 37500, 37690), ("sing", 37690, 38320), ("See", 38400, 38900), ("the", 38900, 39200), ("spring", 39200, 39900), ("go", 39900, 40200),
    ("up", 40320, 40560), ("and", 40800, 41200), ("down", 41200, 41800), ("Bounce", 43470, 44000), ("and", 44000, 44300), ("wobble", 44300, 45000), ("all", 45100, 45600),
    ("around", 45600, 46400), ("Zoom", 48170, 48700), ("out", 48700, 49200), ("zoom", 49200, 49700), ("out", 49800, 50200), ("bouncy", 50200, 50700), ("horse", 50700, 51280),
    ("Boing", 52670, 53100), ("boing", 53100, 53700), ("boing", 53700, 54300), ("again", 54300, 55200), ("of", 55200, 55400), ("course", 55400, 56040), ("Spots", 57650, 58300),
    ("of", 58300, 58500), ("red", 58500, 59100), ("and", 59100, 59400), ("blue", 59400, 59900), ("and", 60000, 60300), ("green", 60300, 60800), ("Fastest", 62500, 63100),
    ("spin", 63100, 63600), ("you've", 63600, 64000), ("ever", 64100, 64600), ("seen", 64600, 65200), ("Zoom", 66750, 67200), ("out", 67300, 67700), ("zoom", 67700, 68200),
    ("out", 68200, 68700), ("round", 68700, 69200), ("we", 69200, 69400), ("go", 69400, 69900), ("Hold", 71500, 71900), ("the", 71900, 72000), ("bar", 72000, 72700),
    ("and", 72800, 73000), ("spin", 73000, 73300), ("it", 73300, 73600), ("slow", 73600, 74100), ("Slide", 75560, 76200), ("and", 76200, 76400), ("swing", 76400, 77000),
    ("and", 77100, 77400), ("bounce", 77400, 77800), ("and", 77800, 78000), ("spin", 78000, 78600), ("Take", 80170, 80600), ("your", 80600, 80800), ("turn", 80800, 81400),
    ("and", 81500, 81800), ("all", 81900, 82300), ("join", 82300, 82800), ("in", 82800, 83100), ("Bye-bye", 84200, 84700),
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
