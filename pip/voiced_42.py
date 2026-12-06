"""Voiced version of Sing with Pip #42 "Check-Up Time with Pip!" — re-times song_42 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 68.05 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 118 tokens matched first time ("Checkup" one token, "Doctor" heard as "Dr.", "heartbeat" one token,
"Ahh" heard as "ah", "hi" heard as "high", "Bye-bye" one token — timing only).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Door, scale, height marker, stethoscope, heart monitor, penlight, reflex hammer and sticker all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_42 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Checkup', 100, 700),
    ('time', 700, 1200),
    ('with', 1300, 1700),
    ('Pip.', 1700, 2200),
    ('Knock,', 3800, 4200),
    ('knock,', 4200, 4700),
    ('Dr.', 4800, 5300),
    ("Bunny's", 5300, 5800),
    ('here.', 5800, 6400),
    ('Checkup', 6700, 7200),
    ('time,', 7200, 7700),
    ('no', 7800, 8000),
    ('need', 8000, 8400),
    ('to', 8400, 8600),
    ('fear.', 8600, 9000),
    ('On', 10200, 10500),
    ('the', 10500, 10600),
    ('scale', 10600, 11200),
    ('and', 11200, 11500),
    ('stand', 11500, 11900),
    ('up', 11900, 12100),
    ('tall.', 12100, 12700),
    ('Wow,', 12900, 13500),
    ("I'm", 13600, 13900),
    ('growing', 13900, 14500),
    ('big,', 14500, 15100),
    ('not', 15100, 15500),
    ('small.', 15500, 16000),
    ('Cold', 17100, 17500),
    ('and', 17500, 17600),
    ('shiny', 17600, 18400),
    ('on', 18400, 18700),
    ('my', 18700, 18800),
    ('chest,', 18800, 19600),
    ('listen', 19700, 20200),
    ('to', 20200, 20400),
    ('my', 20400, 20700),
    ('heartbeat.', 20700, 21400),
    ('Yes.', 21400, 22100),
    ('Thump,', 23200, 23700),
    ('thump,', 23700, 24200),
    ('thump,', 24200, 24800),
    ("it's", 24800, 25200),
    ('beating', 25200, 25700),
    ('strong.', 25700, 26400),
    ('Big', 27200, 27700),
    ('deep', 27700, 28200),
    ('breath,', 28200, 28700),
    ('now', 28800, 29100),
    ('breathe', 29100, 29700),
    ('out', 29700, 30200),
    ('long.', 30200, 30800),
    ('Little', 31200, 31900),
    ('light', 31900, 32500),
    ('is', 32500, 32800),
    ('shining', 32800, 33500),
    ('bright.', 33500, 34200),
    ('Open', 34600, 35200),
    ('wide,', 35200, 35800),
    ('say', 35800, 36200),
    ('ah,', 36300, 36900),
    ('all', 37000, 37200),
    ('right.', 37200, 37800),
    ('Peek', 39200, 39600),
    ('inside', 39600, 40400),
    ('my', 40400, 40700),
    ('ears,', 40700, 41400),
    ('one,', 41500, 42100),
    ('two.', 42200, 42600),
    ('Ears', 43200, 43600),
    ('look', 43600, 43900),
    ('good,', 43900, 44400),
    ('my', 44400, 44600),
    ('tummy', 44600, 45100),
    ('too.', 45100, 45700),
    ('Tap', 46900, 47300),
    ('my', 47300, 47500),
    ('knee,', 47500, 48000),
    ('it', 48000, 48300),
    ('kicks', 48300, 48700),
    ('up', 48700, 48900),
    ('high.', 48900, 49300),
    ('Boing,', 50000, 50400),
    ('my', 50800, 51100),
    ('leg', 51100, 51500),
    ('says', 51500, 51900),
    ('high,', 51900, 52300),
    ('high,', 52300, 52700),
    ('high.', 52700, 53200),
    ('All', 54400, 54800),
    ('done.', 54800, 55400),
    ('You', 55700, 56000),
    ('were', 56000, 56200),
    ('brave', 56200, 56800),
    ('today.', 56800, 57400),
    ("Here's", 57800, 58200),
    ('a', 58200, 58300),
    ('sticker,', 58300, 58800),
    ('hip', 58900, 59200),
    ('hooray.', 59200, 60100),
    ('Doctors', 61100, 61700),
    ('help', 61700, 62000),
    ('us', 62000, 62300),
    ('grow', 62300, 62700),
    ('up', 62700, 62900),
    ('strong.', 62900, 63600),
    ('Thank', 63900, 64300),
    ('you,', 64300, 64400),
    ('doctor.', 64400, 65000),
    ('Sing', 65100, 65400),
    ('along.', 65400, 66000),
    ('Bye-bye.', 66900, 67800),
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
    pieces, times, length = compress(ws)
    place = L["bar"] * BAR + 0.04
    fit = FIT if length / (FIT * BAR) <= 1.15 else FIT_MAX
    f = max(1.0, length / (fit * BAR))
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
