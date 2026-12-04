"""Voiced version of Sing with Pip #39 "Arctic Animals with Pip!" — re-times song_39 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 69.4 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 110 tokens matched first time ("Narwhal", "everywhere", "goodbye" one token each; "Bye bye" two tokens).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Bear, walrus, narwhal and puffin actions, bursts and the aurora strip all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_39 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Arctic', 0, 900),
    ('animals', 900, 1800),
    ('with', 1800, 2100),
    ('Pip.', 2100, 2600),
    ('Polar', 4000, 4700),
    ('bear', 4700, 5400),
    ('is', 5500, 5800),
    ('big', 5800, 6300),
    ('and', 6300, 6700),
    ('white,', 6700, 7500),
    ('padding', 7700, 8400),
    ('through', 8400, 9000),
    ('the', 9000, 9300),
    ('Arctic', 9300, 10100),
    ('light.', 10100, 10600),
    ('Thick', 11400, 11800),
    ('white', 11900, 12400),
    ('fur', 12400, 13000),
    ('so', 13000, 13300),
    ('warm', 13300, 13900),
    ('and', 13900, 14100),
    ('snug,', 14100, 14700),
    ('baby', 15300, 15900),
    ('cub', 15900, 16500),
    ('gets', 16500, 16800),
    ('one', 16800, 17400),
    ('big', 17400, 17900),
    ('hug.', 17900, 18400),
    ('Walrus', 19500, 20300),
    ('has', 20300, 20800),
    ('two', 20800, 21200),
    ('tusks', 21200, 21800),
    ('so', 21800, 22100),
    ('long,', 22100, 22800),
    ('whiskers', 23200, 24000),
    ('wiggle', 24000, 24600),
    ('all', 24800, 25100),
    ('day', 25100, 25500),
    ('long.', 25500, 26100),
    ('Floppy', 27000, 27600),
    ('flippers', 27600, 28400),
    ('flop', 28400, 28900),
    ('flop', 28900, 29300),
    ('flop.', 29300, 29700),
    ('Down', 30400, 30800),
    ('he', 30800, 31100),
    ('slides', 31100, 31800),
    ('and', 31800, 32100),
    ('in', 32100, 32600),
    ('plop', 32700, 33100),
    ('plop.', 33100, 33700),
    ('Narwhal', 33900, 34800),
    ('swims', 34800, 35500),
    ('beneath', 35500, 36200),
    ('the', 36200, 36400),
    ('sea,', 36400, 37100),
    ('twisty', 37300, 38000),
    ('tooth', 38000, 38600),
    ('for', 38600, 38900),
    ('all', 38900, 39300),
    ('to', 39300, 39500),
    ('see.', 39500, 40000),
    ('Popping', 40400, 41100),
    ('up', 41100, 41500),
    ('to', 41600, 41800),
    ('breathe', 41800, 42400),
    ('the', 42400, 42600),
    ('air,', 42600, 43200),
    ('singing', 43400, 44000),
    ('whistles', 44000, 44700),
    ('everywhere.', 44800, 45700),
    ('Puffin', 47200, 47700),
    ('has', 47700, 48200),
    ('a', 48200, 48300),
    ('beak', 48300, 48800),
    ('so', 48800, 49200),
    ('bright,', 49200, 49900),
    ('orange', 50200, 50800),
    ('red', 50800, 51400),
    ('and', 51400, 51600),
    ('black', 51600, 52100),
    ('and', 52200, 52400),
    ('white.', 52400, 53100),
    ('Flying', 53300, 54000),
    ('fast', 54000, 54600),
    ('with', 54600, 54800),
    ('flap', 54800, 55300),
    ('flap', 55300, 55800),
    ('flap.', 55800, 56300),
    ('Fish', 56700, 57100),
    ('for', 57100, 57300),
    ('supper', 57300, 57900),
    ('snap', 58000, 58600),
    ('snap', 58600, 59000),
    ('snap.', 59000, 59600),
    ('Arctic', 60800, 61400),
    ('friends', 61400, 62000),
    ('we', 62000, 62400),
    ('love', 62400, 62800),
    ('you', 62800, 63100),
    ('so.', 63100, 63700),
    ('Wave', 64000, 64500),
    ('goodbye', 64500, 65200),
    ('from', 65300, 65600),
    ('ice', 65700, 66100),
    ('and', 66200, 66500),
    ('snow.', 66500, 67100),
    ('Bye', 68500, 68700),
    ('bye.', 68700, 69000),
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
