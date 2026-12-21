"""Voiced version of Sing with Pip #71 "Shake the Gift! Guess with Pip!" — re-times song_71 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 75.72 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 6 title + 97 lyric tokens + ONE
"Bye-bye" token (N_BYE=1) matched first time; "Maracas"/"Squeaky"/"Chugga"/"inside"/"What's" 1 token, "Choo choo" 2 tokens.
V3 refrain "inside?" ran straight into "Bumpy" (transcriber put both at 40.0 s) -> refined by hand from the waveform RMS
(20 ms, thr 0.02). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_71 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Shake', 0, 600),
    ('the', 600, 800),
    ('gift.', 800, 1600),
    ('Guess', 1700, 2100),
    ('with', 2100, 2500),
    ('Pip.', 2500, 3000),
    ('Shake', 5000, 5400),
    ('it,', 5400, 5600),
    ('shake', 5600, 6100),
    ('it.', 6100, 6200),
    ("What's", 6200, 6600),
    ('inside?', 6600, 7300),
    ('Shaka', 9100, 9900),
    ('shaka.', 9900, 10400),
    ('Hear', 10500, 10700),
    ('that', 10700, 11000),
    ('sound?', 11000, 11600),
    ('Rattle', 13200, 13800),
    ('rattle', 13800, 14400),
    ('round', 14400, 14800),
    ('and', 14800, 15000),
    ('round.', 15000, 15500),
    ('Maracas.', 17200, 18300),
    ("Let's", 18400, 18600),
    ('shake', 18600, 18900),
    ('them', 18900, 19100),
    ('now.', 19100, 19600),
    ('Shake', 21300, 21700),
    ('it,', 21700, 21900),
    ('shake', 21900, 22300),
    ('it.', 22300, 22500),
    ("What's", 22500, 22800),
    ('inside?', 22800, 23500),
    ('Squeaky', 25400, 26000),
    ('squeaky.', 26000, 26700),
    ('Listen', 26700, 27300),
    ('close.', 27300, 27800),
    ('Is', 29500, 29800),
    ('it', 29800, 30000),
    ('little?', 30000, 30500),
    ('Is', 30600, 30800),
    ('it', 30800, 31000),
    ('soft?', 31000, 31600),
    ('Rubber', 33300, 33800),
    ('ducky.', 33800, 34700),
    ('Quack', 34700, 35000),
    ('quack', 35000, 35300),
    ('quack.', 35300, 35900),
    ('Shake', 37800, 38100),
    ('it,', 38100, 38300),
    ('shake', 38300, 38700),
    ('it.', 38700, 38900),
    ("What's", 38940, 39150),
    ('inside?', 39220, 40300),
    ('Bumpy', 40540, 41060),
    ('bumpy', 41240, 41800),
    ('bouncing', 41840, 42250),
    ('sound.', 42250, 42800),
    ('Up', 44000, 44400),
    ('and', 44400, 44600),
    ('down', 44600, 45100),
    ('and', 45100, 45400),
    ('up', 45400, 45800),
    ('and', 45800, 46000),
    ('down.', 46000, 46600),
    ('Boing.', 47800, 48300),
    ('A', 48800, 49000),
    ('bouncy', 49000, 49800),
    ('bouncy', 49800, 50400),
    ('ball.', 50400, 51200),
    ('Shake', 52400, 52800),
    ('it,', 52800, 53100),
    ('shake', 53100, 53500),
    ('it.', 53500, 53800),
    ("What's", 53800, 54100),
    ('inside?', 54100, 55000),
    ('Chugga', 56100, 56600),
    ('chugga', 56600, 57300),
    ('rolling', 57400, 58000),
    ('by.', 58000, 58600),
    ('Wheels', 59900, 60400),
    ('go', 60400, 60600),
    ('clack', 60600, 61100),
    ('and', 61200, 61400),
    ('whistles', 61400, 62000),
    ('blow.', 62000, 62500),
    ('Choo', 63500, 63700),
    ('choo.', 63700, 64500),
    ("It's", 64700, 65000),
    ('a', 65000, 65100),
    ('little', 65100, 65600),
    ('train.', 65600, 66400),
    ('Shake', 67500, 68000),
    ('and', 68000, 68300),
    ('listen.', 68300, 68900),
    ('Guess', 69000, 69300),
    ('with', 69300, 69600),
    ('me.', 69600, 70000),
    ('Merry', 71100, 71600),
    ('Christmas.', 71600, 72400),
    ('One', 72400, 72900),
    ('two', 73000, 73400),
    ('three.', 73500, 74000),
    ('Bye-bye.', 74900, 75600),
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
