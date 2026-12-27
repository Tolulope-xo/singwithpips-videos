"""Voiced version of Sing with Pip #83 "New Year Countdown! Pop with Pip!" — re-times song_83 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 75.0 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_83 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("New", 0, 400), ("Year", 400, 800), ("Countdown", 800, 1700), ("Pop", 1900, 2250), ("with", 2450, 2720), ("Pip", 2880, 3200),
    ("Ten", 4600, 5160), ("a", 5380, 5480), ("sparkly", 5480, 6400), ("party", 6480, 7000), ("hat", 7000, 7440), ("Nine", 8860, 9480),
    ("a", 9640, 9800), ("drum", 9800, 10300), ("goes", 10300, 10700), ("rat", 10700, 10960), ("tat", 11060, 11340), ("tat", 11440, 11940),
    ("Eight", 13180, 13640), ("a", 13780, 14000), ("ribbon", 14000, 14560), ("twirl", 14660, 15100), ("it", 15100, 15300), ("round", 15300, 15940),
    ("Pop", 17160, 17400), ("pop", 17540, 17800), ("pop", 17920, 18220), ("oh", 18440, 18900), ("what", 18900, 19200), ("a", 19200, 19300),
    ("sound", 19300, 20120), ("Seven", 21360, 22000), ("streamers", 22240, 23060), ("pink", 23140, 23560), ("and", 23600, 23800), ("blue", 23800, 24360),
    ("Six", 25520, 26200), ("a", 26340, 26500), ("big", 26500, 26900), ("kazoo", 26900, 27500), ("for", 27500, 27700), ("you", 27700, 28220),
    ("Five", 29500, 29980), ("confetti", 30160, 30900), ("in", 30920, 31200), ("the", 31200, 31400), ("air", 31480, 31920), ("Pop", 33100, 33320),
    ("pop", 33460, 33700), ("pop", 33840, 34120), ("its", 34340, 34660), ("everywhere", 34760, 35700), ("Four", 37120, 37580), ("a", 37800, 37900),
    ("horn", 37900, 38400), ("goes", 38400, 38780), ("toot", 38820, 39040), ("toot", 39140, 39360), ("toot", 39460, 39920), ("Three", 41220, 41700),
    ("a", 41880, 42020), ("bowl", 42020, 42500), ("of", 42500, 42800), ("yummy", 42800, 43240), ("fruit", 43300, 43900), ("Two", 44160, 44760),
    ("a", 45060, 45200), ("hug", 45200, 45800), ("for", 45800, 46000), ("you", 46000, 46600), ("and", 46600, 46800), ("me", 46800, 47320),
    ("Pop", 48140, 48440), ("pop", 48720, 49000), ("pop", 49240, 49560), ("one", 50000, 50400), ("left", 50400, 50680), ("I", 50720, 51000),
    ("see", 51000, 51440), ("One", 52100, 52800), ("the", 53060, 53200), ("last", 53200, 53800), ("one", 53800, 54220), ("big", 54440, 54800),
    ("and", 54800, 55060), ("gold", 55100, 55800), ("Take", 56460, 56700), ("a", 56700, 56800), ("breath", 56800, 57380), ("and", 57500, 57700),
    ("hold", 57700, 58200), ("hold", 58460, 58800), ("hold", 58800, 59300), ("Pop", 60000, 60320), ("look", 60720, 61000), ("up", 61000, 61400),
    ("balloons", 61700, 62540), ("fall", 62640, 63000), ("down", 63000, 63500), ("Happy", 64080, 64600), ("New", 64600, 65000), ("Year", 65000, 65520),
    ("all", 65740, 66200), ("through", 66280, 66600), ("town", 66600, 67160), ("Ten", 67760, 68200), ("to", 68200, 68400), ("one", 68400, 68940),
    ("hip", 69120, 69380), ("hip", 69400, 69700), ("hooray", 69840, 70660), ("What", 71220, 71500), ("a", 71500, 71600), ("happy", 71600, 72300),
    ("New", 72300, 72700), ("Years", 72700, 73100), ("Day", 73100, 73620), ("Bye-bye", 74280, 74940),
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
    assert all(S._key(w).replace("'", '') == S._key(r[0]) for (w, _), r in zip(L['words'], RAW[wi - n:wi])), L['words']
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
