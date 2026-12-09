"""Voiced version of Sing with Pip #48 "Whose Footprints? Guess with Pip!" — re-times song_48 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 69.98 s raw. Word timings from
Speko audio.transcribe (word_timestamps). All 116 tokens matched first time: "Footprints"/"footsteps"/"whiskers"/"goodbye" one
token each, "Squirrel's" heard as "Squirrels", "grey" as "gray", "Bye bye" TWO tokens (N_BYE=2).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_48 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Whose', 100, 700),
    ('footprints?', 700, 1600),
    ('Guess', 1800, 2300),
    ('with', 2300, 2600),
    ('Pip.', 2600, 3100),
    ('Footprints', 5100, 5900),
    ('in', 5900, 6200),
    ('the', 6200, 6400),
    ('mud', 6400, 6800),
    ('today.', 6800, 7600),
    ('Four', 7900, 8300),
    ('soft', 8300, 8800),
    ('toes', 8800, 9300),
    ('lead', 9300, 9600),
    ('far', 9600, 10100),
    ('away.', 10100, 10800),
    ('Who', 11300, 11500),
    ('has', 11500, 11800),
    ('footsteps', 11800, 12600),
    ('in', 12600, 12900),
    ('a', 12900, 13000),
    ('line?', 13000, 13700),
    ('Orange', 15800, 16300),
    ('fox', 16300, 16800),
    ('with', 16800, 17100),
    ('tail', 17100, 17600),
    ('so', 17600, 17800),
    ('fine.', 17800, 18600),
    ('Tiny', 20300, 20800),
    ('prints', 20800, 21300),
    ('go', 21300, 21600),
    ('hop', 21600, 22100),
    ('hop', 22200, 22600),
    ('hop.', 22600, 23100),
    ('Up', 23600, 23800),
    ('the', 23800, 24000),
    ('tree', 24000, 24500),
    ('they', 24500, 24700),
    ('climb', 24700, 25300),
    ('and', 25400, 25600),
    ('stop.', 25600, 26100),
    ('Who', 26600, 26900),
    ('has', 26900, 27300),
    ('nuts', 27300, 27800),
    ('and', 27800, 28100),
    ('bushy', 28100, 28600),
    ('tail?', 28600, 29200),
    ('Squirrels', 30800, 31500),
    ('tail', 31500, 31900),
    ('is', 31900, 32200),
    ('like', 32200, 32600),
    ('a', 32600, 32700),
    ('sail.', 32700, 33300),
    ('Dot', 33500, 34000),
    ('dot', 34100, 34600),
    ('dot', 34600, 35200),
    ('and', 35300, 35600),
    ('one', 35600, 36100),
    ('thin', 36100, 36600),
    ('line.', 36600, 37200),
    ('Through', 37600, 38000),
    ('the', 38000, 38200),
    ('leaves', 38200, 38800),
    ('they', 38800, 39100),
    ('twist', 39100, 39800),
    ('and', 39800, 40000),
    ('twine.', 40000, 40700),
    ('Who', 41200, 41500),
    ('has', 41500, 41900),
    ('whiskers', 41900, 42800),
    ('small', 42800, 43400),
    ('and', 43400, 43700),
    ('gray?', 43700, 44100),
    ('Little', 44600, 45100),
    ('mouse', 45100, 45900),
    ('squeak', 45900, 46500),
    ('squeak', 46500, 47000),
    ('hooray.', 47000, 47800),
    ('Prints', 49600, 50000),
    ('like', 50000, 50400),
    ('hands', 50400, 51100),
    ('with', 51200, 51500),
    ('five', 51500, 51900),
    ('long', 51900, 52400),
    ('toes.', 52400, 53100),
    ('To', 53500, 53700),
    ('the', 53700, 53900),
    ('hollow', 53900, 54500),
    ('log', 54500, 55100),
    ('it', 55100, 55400),
    ('goes.', 55400, 56000),
    ('Who', 56600, 56900),
    ('has', 56900, 57300),
    ('stripes', 57300, 58000),
    ('and', 58000, 58200),
    ('masky', 58200, 58900),
    ('eyes?', 59000, 59600),
    ('Raccoon,', 60100, 61200),
    ('oh', 61400, 61500),
    ('what', 61500, 61700),
    ('a', 61700, 61800),
    ('surprise.', 61800, 62700),
    ('Footprints', 62800, 63400),
    ('tell', 63400, 63800),
    ('us', 63800, 64100),
    ('who', 64100, 64400),
    ('walked', 64400, 64800),
    ('by.', 64800, 65300),
    ('Look', 65600, 66000),
    ('and', 66100, 66400),
    ('guess,', 66400, 66900),
    ('then', 67000, 67300),
    ('wave', 67300, 67700),
    ('goodbye.', 67700, 68600),
    ('Bye', 69200, 69400),
    ('bye.', 69400, 69800),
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
