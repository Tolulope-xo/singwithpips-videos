"""Voiced version of Sing with Pip #43 "Reindeer Facts with Pip!" — re-times song_43 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 65.91 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 107 tokens matched first time ("Mums" heard as "Moms", "Clip clop" two tokens, "goodbye" one token,
"Bye bye" TWO tokens — timing only).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Antler sparkle, MUM/DAD badges, knee clicks, herd click-waves, moss bites, hoof digging, warm-air puffs, eye lens and the refrain
hoof-print stamps all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_43 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Reindeer', 0, 700),
    ('Facts', 700, 1400),
    ('with', 1500, 1800),
    ('Pip.', 1800, 2300),
    ('Reindeer', 3900, 4800),
    ('wear', 4800, 5200),
    ('big', 5200, 5600),
    ('antlers,', 5700, 6400),
    ('see?', 6400, 6700),
    ('Branchy', 7200, 8100),
    ('like', 8100, 8400),
    ('a', 8400, 8500),
    ('little', 8500, 8800),
    ('tree.', 8800, 9400),
    ('Moms', 10600, 11200),
    ('and', 11300, 11700),
    ('dads', 11700, 12300),
    ('both', 12300, 12700),
    ('wear', 12700, 13000),
    ('them,', 13000, 13200),
    ('hey?', 13200, 13600),
    ('Clip', 14100, 14400),
    ('clop,', 14400, 14900),
    ('reindeer,', 14900, 15800),
    ('hip', 15900, 16200),
    ('hooray.', 16200, 16800),
    ('Hear', 18200, 18500),
    ('that', 18500, 18800),
    ('clicking', 18800, 19500),
    ('when', 19600, 19800),
    ('they', 19800, 20000),
    ('walk?', 20000, 20600),
    ("That's", 21000, 21400),
    ('how', 21400, 21800),
    ('reindeer', 21800, 22500),
    ('friends', 22500, 23000),
    ('can', 23000, 23200),
    ('talk.', 23200, 23700),
    ('Click', 24700, 25000),
    ('click', 25000, 25500),
    ('click', 25500, 26000),
    ('all', 26100, 26500),
    ('on', 26500, 26700),
    ('their', 26700, 26900),
    ('way.', 26900, 27400),
    ('Clip', 27800, 28100),
    ('clop,', 28100, 28600),
    ('reindeer,', 28600, 29500),
    ('hip', 29600, 29900),
    ('hooray.', 29900, 30600),
    ('Reindeer', 31000, 31800),
    ('munch', 31800, 32500),
    ('on', 32600, 32800),
    ('moss', 32800, 33300),
    ('for', 33300, 33500),
    ('lunch.', 33500, 34200),
    ('Crunchy', 34300, 34900),
    ('crunchy,', 34900, 35800),
    ('munch', 35800, 36300),
    ('munch', 36300, 36600),
    ('munch.', 36600, 37200),
    ('Digging', 38400, 39000),
    ('with', 39000, 39400),
    ('their', 39400, 39700),
    ('hooves', 39700, 40200),
    ('all', 40200, 40500),
    ('day.', 40500, 41000),
    ('Clip', 41200, 41600),
    ('clop,', 41600, 42300),
    ('reindeer,', 42300, 43100),
    ('hip', 43100, 43500),
    ('hooray.', 43500, 44100),
    ('Fluffy', 45200, 45700),
    ('nose', 45700, 46400),
    ('to', 46400, 46600),
    ('warm', 46600, 47100),
    ('the', 47100, 47400),
    ('air.', 47400, 47900),
    ('Thick', 48200, 48500),
    ('warm', 48500, 48900),
    ('coat', 48900, 49400),
    ('of', 49400, 49800),
    ('woolly', 49800, 50200),
    ('hair.', 50200, 50700),
    ('Eyes', 51900, 52200),
    ('turn', 52200, 52600),
    ('blue', 52600, 53100),
    ('on', 53100, 53400),
    ('winter', 53400, 53900),
    ('days.', 53900, 54500),
    ('Clip', 54600, 54900),
    ('clop,', 54900, 55500),
    ('reindeer,', 55600, 56400),
    ('hip', 56400, 56700),
    ('hooray.', 56700, 57400),
    ('Reindeer', 58300, 58900),
    ('facts', 58900, 59400),
    ('are', 59500, 59600),
    ('fun', 59600, 60200),
    ('to', 60200, 60400),
    ('know.', 60400, 60900),
    ('Wave', 61200, 61600),
    ('goodbye.', 61600, 62400),
    ("It's", 62400, 62700),
    ('time', 62700, 63100),
    ('to', 63100, 63200),
    ('go.', 63200, 63800),
    ('Bye', 64800, 64900),
    ('bye.', 64900, 65500),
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
