"""Voiced version of Sing with Pip #40 "Catch a Snowflake! Count with Pip" — re-times song_40 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 69.6 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 115 tokens matched first time ("snowflake(s)", "Peekaboo" ("peek-a-boo"), "Tickly" ("tickle-y"),
"goodbye" and "Bye bye" ("Bye-bye") one token each; "Catch" was heard as "Touch" — timing only, the voice says "Catch").
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Hero snowflakes, counting strip, magnifying glass, Bunny and Chick actions all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_40 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Touch', 0, 300),
    ('a', 300, 500),
    ('snowflake.', 500, 1600),
    ('Count', 1600, 2000),
    ('with', 2000, 2200),
    ('Pip.', 2200, 2700),
    ('Look', 4500, 4800),
    ('up,', 4800, 5300),
    ('look', 5400, 5800),
    ('up.', 5800, 6200),
    ('Snow', 6400, 6900),
    ('is', 6900, 7100),
    ('here.', 7100, 7600),
    ('One', 8200, 8700),
    ('white', 8700, 9200),
    ('snowflake', 9200, 10100),
    ('drifting', 10200, 10700),
    ('down.', 10700, 11300),
    ('Count', 11700, 12000),
    ('its', 12000, 12200),
    ('points.', 12200, 12800),
    ('One,', 13000, 13600),
    ('two,', 13700, 14200),
    ('three,', 14400, 14900),
    ('four,', 15100, 15700),
    ('five,', 16100, 16700),
    ('six', 16700, 17100),
    ('points,', 17100, 17700),
    ('a', 17800, 18000),
    ('sparkly', 18000, 18700),
    ('crown.', 18700, 19400),
    ('Stick', 20500, 20900),
    ('your', 20900, 21000),
    ('tongue', 21000, 21400),
    ('out.', 21400, 21800),
    ('Here', 21900, 22200),
    ('they', 22200, 22400),
    ('come,', 22400, 22900),
    ('two', 23200, 23500),
    ('cold', 23500, 24000),
    ('snowflakes,', 24000, 24800),
    ('one', 24900, 25400),
    ('and', 25500, 25800),
    ('two.', 25800, 26200),
    ('Tickle-y,', 27300, 27800),
    ('tickle-y', 27800, 28500),
    ('on', 28600, 28900),
    ('my', 28900, 29100),
    ('tongue.', 29100, 29700),
    ('Melting', 30000, 30600),
    ('fast,', 30600, 31300),
    ("they're", 31300, 31500),
    ('gone.', 31500, 32000),
    ("It's", 32200, 32500),
    ('true.', 32500, 33000),
    ('Bunny', 33300, 33800),
    ('hops', 33800, 34200),
    ('out', 34200, 34800),
    ('in', 35100, 35600),
    ('the', 35600, 35800),
    ('snow.', 35800, 36600),
    ('Three', 37000, 37400),
    ('flakes', 37400, 37800),
    ('land', 37800, 38400),
    ('on', 38500, 38700),
    ("Bunny's", 38700, 39200),
    ('ears.', 39200, 39800),
    ('One,', 40800, 41300),
    ('two,', 41700, 42100),
    ('three.', 42400, 42900),
    ('She', 43300, 43600),
    ('wiggles', 43600, 44100),
    ('them.', 44100, 44500),
    ('Now', 44800, 45200),
    ('she', 45200, 45500),
    ('giggles,', 45500, 46200),
    ('laughs,', 46200, 46800),
    ('and', 46800, 47100),
    ('cheers.', 47100, 47700),
    ('Chick', 48900, 49400),
    ('comes', 49400, 49800),
    ('peeping,', 49800, 50400),
    ('hop,', 50600, 51000),
    ('hop,', 51000, 51400),
    ('hop.', 51400, 51700),
    ('Four', 52300, 52500),
    ('flakes,', 52500, 53100),
    ('five', 53200, 53500),
    ('flakes,', 53500, 54000),
    ('peek-a-boo.', 54200, 55100),
    ('No', 55600, 56000),
    ('two', 56000, 56300),
    ('snowflakes', 56300, 57100),
    ('look', 57100, 57300),
    ('the', 57300, 57400),
    ('same.', 57400, 58000),
    ('Each', 58400, 58800),
    ('is', 58800, 59000),
    ('special,', 59000, 59800),
    ('so', 60000, 60400),
    ('are', 60400, 60600),
    ('you.', 60600, 61200),
    ('One', 62200, 62600),
    ('to', 62600, 62800),
    ('five,', 62800, 63400),
    ('they', 63400, 63600),
    ('twirl', 63600, 64200),
    ('and', 64200, 64400),
    ('fly.', 64400, 65000),
    ('Catch', 65300, 65600),
    ('a', 65600, 65700),
    ('snowflake,', 65700, 66600),
    ('wave', 66800, 67100),
    ('goodbye.', 67100, 67800),
    ('Bye-bye.', 68100, 69400),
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
