"""Voiced version of Sing with Pip #37 "Who Moves Like This? Guess with Pip!" — re-times song_37 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 64.3 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 112 tokens matched first time ("Bye-bye" one token, "Flamingo" one token, "sideways" one token).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Clue moves, claw snips, the screen fold/reveal, "?" marks and Pip's beak all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_37 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 7, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Who', 0, 500),
    ('moves', 500, 1000),
    ('like', 1000, 1200),
    ('this?', 1200, 1800),
    ('Guess', 2100, 2600),
    ('with', 2600, 3000),
    ('Pip.', 3000, 3500),
    ('Sideways,', 4900, 5800),
    ('sideways,', 5800, 6600),
    ('scuttle,', 6600, 7300),
    ('scoot,', 7300, 8000),
    ('snappy', 8200, 8700),
    ('claws', 8700, 9400),
    ('go', 9400, 9700),
    ('snip,', 9700, 10200),
    ('snip,', 10200, 10600),
    ('snip.', 10600, 11200),
    ('Who', 11800, 12000),
    ('moves', 12000, 12400),
    ('like', 12400, 12700),
    ('this?', 12700, 13200),
    ('Can', 13400, 13700),
    ('you', 13700, 14000),
    ('guess?', 14000, 14600),
    ("It's", 15500, 15800),
    ('a', 15800, 15900),
    ('crab.', 15900, 16700),
    ('Now', 16800, 17100),
    ('walk', 17100, 17600),
    ('sideways.', 17600, 18500),
    ('Standing', 19800, 20500),
    ('tall', 20500, 21000),
    ('on', 21000, 21300),
    ('one', 21300, 21700),
    ('pink', 21700, 22100),
    ('leg,', 22100, 22700),
    ('wobble,', 23000, 23600),
    ('wobble,', 23600, 24100),
    ('hold', 24300, 24600),
    ('it', 24600, 24800),
    ('still.', 24800, 25300),
    ('Who', 25800, 26000),
    ('moves', 26000, 26400),
    ('like', 26400, 26700),
    ('this?', 26700, 27200),
    ('Can', 27400, 27700),
    ('you', 27700, 27900),
    ('guess?', 27900, 28500),
    ('Flamingo,', 29400, 30600),
    ('stand', 30700, 31300),
    ('on', 31300, 31600),
    ('one', 31600, 32000),
    ('leg.', 32000, 32600),
    ('Wiggle,', 32900, 33500),
    ('wiggle', 33500, 34000),
    ('through', 34100, 34600),
    ('the', 34600, 34800),
    ('grass.', 34800, 35400),
    ('Long', 35600, 36000),
    ('and', 36000, 36300),
    ('low', 36300, 36800),
    ('it', 36800, 37000),
    ('goes', 37000, 37500),
    ('hiss,', 37600, 38000),
    ('hiss.', 38100, 38500),
    ('Who', 38900, 39200),
    ('moves', 39200, 39600),
    ('like', 39600, 39800),
    ('this?', 39800, 40300),
    ('Can', 40400, 40700),
    ('you', 40700, 40800),
    ('guess?', 40800, 41200),
    ("It's", 42300, 42600),
    ('a', 42600, 42700),
    ('snake.', 42700, 43400),
    ('Now', 43500, 43800),
    ('wiggle', 43800, 44300),
    ('low.', 44300, 44700),
    ('Waddle,', 46000, 46600),
    ('waddle', 46600, 47200),
    ('side', 47300, 47700),
    ('to', 47700, 47900),
    ('side.', 47900, 48500),
    ('Flappy', 48600, 49100),
    ('flippers', 49100, 49900),
    ('slide', 49900, 50500),
    ('on', 50500, 50800),
    ('ice.', 50800, 51200),
    ('Who', 51300, 51600),
    ('moves', 51600, 52000),
    ('like', 52000, 52200),
    ('this?', 52200, 52700),
    ('Can', 52800, 53000),
    ('you', 53000, 53100),
    ('guess?', 53100, 53500),
    ("It's", 54100, 54400),
    ('me,', 54400, 54900),
    ('Pip.', 55000, 55600),
    ('Now', 55700, 55900),
    ('waddle', 55900, 56400),
    ('too.', 56400, 56900),
    ('Scuttle,', 58000, 58500),
    ('stand', 58500, 59100),
    ('and', 59200, 59500),
    ('wiggle', 59500, 59800),
    ('too.', 59800, 60300),
    ('Waddle,', 60600, 61100),
    ('waddle,', 61100, 61600),
    ('I', 61800, 62000),
    ('love', 62000, 62400),
    ('you.', 62400, 62800),
    ('Bye-bye.', 63400, 63900),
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
