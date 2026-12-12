"""Voiced version of Sing with Pip #53 "Whose Tail? Guess with Pip!" — re-times song_53 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 70.58 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 111 tokens matched first time; "Peacock",
"sparkly", "swishy", "stripy", "let's" one token each, "Bye-bye" ONE token (N_BYE=1). Each line: in-line gaps trimmed
to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_53 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Whose', 100, 600),
    ('tail?', 600, 1300),
    ('Guess', 1500, 1900),
    ('with', 1900, 2300),
    ('Pip.', 2300, 2900),
    ('Many', 4300, 5000),
    ('feathers,', 5000, 5800),
    ('blue', 5900, 6400),
    ('and', 6400, 6600),
    ('green,', 6600, 7400),
    ('opening', 7600, 8400),
    ('a', 8500, 8600),
    ('sparkly', 8600, 9500),
    ('screen.', 9500, 10200),
    ('Who', 10600, 10900),
    ('has', 10900, 11300),
    ('such', 11300, 11700),
    ('a', 11700, 11800),
    ('fancy', 11800, 12700),
    ('tail?', 12700, 13300),
    ('Peacock', 14300, 15200),
    ('struts', 15300, 15800),
    ('along', 15800, 16300),
    ('the', 16300, 16500),
    ('trail.', 16500, 17100),
    ('By', 18400, 18700),
    ('the', 18700, 19000),
    ('river,', 19000, 19600),
    ('flat', 19700, 20100),
    ('and', 20200, 20400),
    ('brown,', 20400, 21000),
    ('slap!', 21200, 22000),
    ('It', 22200, 22400),
    ('splashes', 22400, 23300),
    ('up', 23400, 23600),
    ('and', 23600, 23800),
    ('down.', 23800, 24400),
    ('Who', 24900, 25100),
    ('builds', 25100, 25500),
    ('houses', 25500, 26200),
    ('out', 26200, 26400),
    ('of', 26400, 26600),
    ('sticks?', 26600, 27200),
    ('Beaver,', 28100, 28800),
    ('clever', 29000, 29600),
    ('building', 29600, 30200),
    ('tricks.', 30200, 30900),
    ('Black', 32200, 32700),
    ('and', 32700, 32900),
    ('white', 32900, 33400),
    ('and', 33400, 33700),
    ('swishy', 33700, 34300),
    ('too,', 34300, 34800),
    ('swatting', 35100, 35700),
    ('flies', 35700, 36100),
    ('away.', 36100, 36600),
    ('Shoo,', 36700, 37100),
    ('shoo!', 37100, 37600),
    ('Who', 37700, 38200),
    ('is', 38200, 38500),
    ('stripy', 38500, 39500),
    ('head', 39700, 40100),
    ('to', 40100, 40300),
    ('toe?', 40300, 41000),
    ('Zebra,', 42000, 42900),
    ('gallop,', 43200, 44000),
    ('off', 44200, 44500),
    ('you', 44500, 44700),
    ('go.', 44700, 45300),
    ('Wiggle,', 46600, 47200),
    ('waggle', 47400, 48100),
    ('side', 48300, 48700),
    ('to', 48700, 48800),
    ('side.', 48800, 49500),
    ('Happy', 50700, 51200),
    ('tail', 51200, 51600),
    ('wags', 51600, 52200),
    ('far', 52300, 52800),
    ('and', 52800, 53100),
    ('wide.', 53100, 53700),
    ('Who', 54900, 55200),
    ('comes', 55200, 55600),
    ('running', 55600, 56100),
    ('when', 56200, 56500),
    ('you', 56500, 56600),
    ('call?', 56600, 57100),
    ('Puppy,', 58200, 59000),
    ("let's", 59200, 59500),
    ('go', 59500, 59800),
    ('throw', 59800, 60200),
    ('the', 60200, 60400),
    ('ball.', 60400, 61000),
    ('Fancy,', 62200, 62800),
    ('flat', 63000, 63600),
    ('and', 63700, 63900),
    ('stripy', 63900, 64600),
    ('too,', 64600, 65100),
    ('waggy', 66000, 66600),
    ('tails', 66600, 67200),
    ('say', 67200, 67600),
    ('I', 67800, 68200),
    ('love', 68200, 68600),
    ('you.', 68600, 69000),
    ('Bye-bye.', 69800, 70500),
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
