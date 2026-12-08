"""Voiced version of Sing with Pip #47 "Stop, Look, Listen with Pip!" — re-times song_47 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr). The full-script call (57.45 s raw) DROPPED the two
outro lines, so they were synthesized in a second short call (7.79 s) and spliced in at 56.4 s (voice/full.wav = main take up to
56.1 s + outro take + main take's "Bye-bye" from 56.2 s placed at 64.5 s; 65.75 s total). Word timings from Speko audio.transcribe
(word_timestamps) on both takes. All 120 tokens matched: "kerb" heard as "curb", "Grandpa's" one token, "Bye-bye" one token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_47 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('cross', 0, 400),
    ('the', 400, 700),
    ('road', 700, 1100),
    ('with', 1100, 1400),
    ('Pip.', 1400, 2000),
    ('Time', 3200, 3600),
    ('to', 3600, 3800),
    ('cross', 3800, 4300),
    ('the', 4300, 4500),
    ('road', 4500, 4900),
    ('today.', 4900, 5600),
    ('Hold', 6000, 6400),
    ("grandpa's", 6400, 7000),
    ('hand,', 7000, 7600),
    ("that's", 7600, 8000),
    ('the', 8000, 8100),
    ('way.', 8100, 8600),
    ('Walk', 9300, 10100),
    ("don't", 10100, 10500),
    ('run', 10500, 11000),
    ('and', 11100, 11400),
    ('stay', 11400, 11800),
    ('with', 11800, 12100),
    ('me.', 12100, 12600),
    ('On', 13100, 13300),
    ('the', 13300, 13500),
    ('path', 13500, 14100),
    ('is', 14100, 14300),
    ('where', 14300, 14600),
    ("we'll", 14600, 14900),
    ('be.', 14900, 15400),
    ('At', 16500, 16800),
    ('the', 16800, 16900),
    ('curb', 16900, 17600),
    ('we', 17600, 17800),
    ('stop,', 17800, 18300),
    ('stop,', 18300, 18800),
    ('stop.', 18800, 19400),
    ('Feet', 20000, 20400),
    ('stay', 20400, 20700),
    ('still,', 20700, 21300),
    ('no', 21400, 21700),
    ('hop,', 21700, 22100),
    ('hop,', 22100, 22400),
    ('hop.', 22400, 22900),
    ('Cars', 23600, 23900),
    ('go', 23900, 24200),
    ('zoom,', 24200, 24800),
    ('so', 24900, 25200),
    ('wait', 25200, 25500),
    ('right', 25500, 25800),
    ('here.', 25800, 26300),
    ('Wait', 26800, 27200),
    ('until', 27200, 27800),
    ('the', 27800, 28000),
    ('road', 28000, 28400),
    ('is', 28400, 28600),
    ('clear.', 28600, 29200),
    ('Look', 29400, 29900),
    ('this', 29900, 30300),
    ('way', 30300, 30800),
    ('and', 30900, 31100),
    ('look', 31100, 31400),
    ('that', 31400, 31800),
    ('way.', 31800, 32200),
    ('Look', 32600, 32900),
    ('once', 32900, 33300),
    ('more,', 33300, 33800),
    ('no', 33900, 34100),
    ('cars,', 34100, 34800),
    ('hooray.', 35000, 35700),
    ('Listen', 36900, 37500),
    ('with', 37500, 37800),
    ('your', 37800, 38000),
    ('little', 38000, 38400),
    ('ears.', 38400, 39000),
    ('Quiet', 39300, 39800),
    ('road,', 39800, 40400),
    ('no', 40500, 40900),
    ('car', 40900, 41400),
    ('is', 41400, 41700),
    ('near.', 41700, 42200),
    ('Green', 43100, 43600),
    ('man', 43600, 44000),
    ('shines,', 44000, 44700),
    ("it's", 44700, 45000),
    ('time', 45000, 45300),
    ('to', 45300, 45500),
    ('go.', 45500, 46000),
    ('Walk', 46400, 46800),
    ('across', 46800, 47600),
    ('steady', 47600, 48300),
    ('and', 48300, 48600),
    ('slow.', 48600, 49200),
    ('Keep', 50000, 50300),
    ('on', 50300, 50500),
    ('looking', 50500, 51100),
    ('side', 51200, 51600),
    ('to', 51600, 51800),
    ('side.', 51800, 52400),
    ('Safe', 52800, 53300),
    ('and', 53300, 53600),
    ('sound', 53600, 54200),
    ('we', 54200, 54400),
    ('cross', 54400, 54900),
    ('with', 54900, 55200),
    ('pride.', 55200, 55800),
    ('Stop', 56500, 57200),
    ('and', 57300, 57600),
    ('look', 57600, 58200),
    ('and', 58400, 58600),
    ('listen', 58600, 59200),
    ('too.', 59200, 59800),
    ('Safety', 60500, 61200),
    ('steps', 61200, 62000),
    ('for', 62000, 62200),
    ('me', 62200, 62800),
    ('and', 63000, 63400),
    ('you.', 63400, 64000),
    ('Bye-bye.', 64800, 65500),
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
