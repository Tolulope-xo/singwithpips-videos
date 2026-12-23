"""Voiced version of Sing with Pip #75 "Oops! Say Sorry with Pip!" — re-times song_75 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 72.84 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_75 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Oops', 0, 900),
    ('Say', 900, 1200),
    ('sorry', 1200, 2100),
    ('with', 2100, 2700),
    ('Pip', 2700, 3200),
    ('Bunny', 4900, 5500),
    ('built', 5500, 6000),
    ('a', 6000, 6200),
    ('blanket', 6200, 7000),
    ('den', 7000, 7500),
    ('Pip', 9100, 9400),
    ('ran', 9400, 9800),
    ('round', 9800, 10300),
    ('and', 10300, 10600),
    ('round', 10600, 10900),
    ('again', 10900, 11500),
    ('Wobble', 12600, 13200),
    ('wobble', 13200, 13900),
    ('slip', 13900, 14300),
    ('and', 14300, 14600),
    ('hop', 14600, 15100),
    ('Down', 16000, 16300),
    ('it', 16300, 16600),
    ('tumbled', 16600, 17200),
    ('flop', 17200, 17700),
    ('flop', 17700, 18100),
    ('flop', 18100, 18600),
    ("Bunny's", 19900, 20500),
    ('ears', 20600, 21100),
    ('went', 21100, 21500),
    ('droopy', 21500, 22200),
    ('low', 22200, 22900),
    ('One', 24000, 24500),
    ('wet', 24500, 25000),
    ('tear', 25000, 25600),
    ('began', 25600, 26300),
    ('to', 26300, 26500),
    ('flow', 26500, 27100),
    ("Pip's", 28400, 28800),
    ('heart', 28800, 29400),
    ('felt', 29400, 29800),
    ('so', 29800, 30100),
    ('sad', 30100, 30700),
    ('inside', 30700, 31600),
    ('Pip', 32500, 32800),
    ('did', 32800, 33000),
    ('not', 33000, 33500),
    ('run', 33500, 33800),
    ('off', 33800, 34000),
    ('and', 34000, 34200),
    ('hide', 34200, 34800),
    ('Slowly', 35900, 36800),
    ('walk', 36800, 37400),
    ('and', 37400, 37700),
    ('gently', 37700, 38400),
    ('say', 38400, 38900),
    ('I', 39800, 40100),
    ('am', 40100, 40300),
    ('sorry', 40300, 41100),
    ("That's", 41800, 42200),
    ('the', 42200, 42300),
    ('way', 42300, 42750),
    ('Are', 42870, 43100),
    ('you', 43100, 43400),
    ('hurt', 43400, 44000),
    ('or', 44100, 44400),
    ('are', 44400, 44600),
    ('you', 44600, 44800),
    ('sad', 44800, 45400),
    ('Can', 46600, 46800),
    ('I', 46800, 47000),
    ('help', 47000, 47500),
    ('you', 47500, 47900),
    ("Bunny's", 48100, 48700),
    ('glad', 48700, 49200),
    ('Hold', 50300, 50700),
    ('the', 50700, 50800),
    ('corners', 50800, 51600),
    ('one', 51800, 52300),
    ('two', 52400, 52800),
    ('three', 52900, 53200),
    ('Lift', 54100, 54500),
    ('it', 54500, 54700),
    ('up', 54700, 55100),
    ('for', 55100, 55400),
    ('all', 55400, 55900),
    ('to', 55900, 56100),
    ('see', 56100, 56600),
    ('Cushions', 57800, 58300),
    ('here', 58300, 58900),
    ('and', 58900, 59200),
    ('lights', 59200, 59600),
    ('that', 59600, 59800),
    ('glow', 59800, 60200),
    ('Bigger', 61200, 61800),
    ('better', 61900, 62400),
    ('in', 62700, 63100),
    ('we', 63100, 63300),
    ('go', 63300, 63600),
    ('Oops', 64800, 65200),
    ('can', 65200, 65400),
    ('happen', 65400, 66100),
    ("That's", 66600, 66800),
    ('okay', 66800, 67400),
    ('Sorry', 68300, 68800),
    ('helps', 68800, 69500),
    ('to', 69500, 69700),
    ('mend', 69700, 70200),
    ('the', 70200, 70300),
    ('day', 70300, 70800),
    ('Bye-bye', 72000, 72800),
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
