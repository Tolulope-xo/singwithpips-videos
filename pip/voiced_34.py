"""Voiced version of Sing with Pip #34 "Happy Hanukkah with Pip!" — re-times song_34 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 57.25 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 99 tokens matched (lyric written as one word "Ap-ple-sauce" because the transcriber returns
"Applesauce" as one token; "donuts" for doughnuts; "Bye-bye" one token). Each line: in-line gaps trimmed to <=0.1 s, then
placed in its bar (atempo only if a line is longer than ~0.92 bar). Menorah lights, dreidel spin/land, latke flips,
doughnut sharing and Pip's beak follow the real words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_34 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Happy', 0, 400),
    ('Hanukkah', 400, 1300),
    ('with', 1400, 1800),
    ('Pip.', 1800, 2400),
    ('Hanukkah', 3900, 4600),
    ('is', 4600, 4800),
    ('here', 4800, 5200),
    ('tonight.', 5200, 6000),
    ('Festival', 6200, 6900),
    ('of', 6900, 7000),
    ('shining', 7000, 7700),
    ('light.', 7700, 8500),
    ('One', 8700, 9100),
    ('more', 9100, 9500),
    ('light', 9500, 10200),
    ('for', 10200, 10500),
    ('each', 10500, 10800),
    ('new', 10800, 11200),
    ('night.', 11200, 12000),
    ('Happy', 12100, 12800),
    ('Happy', 12800, 13400),
    ('Hanukkah.', 13400, 14100),
    ('Spin', 15800, 16200),
    ('the', 16200, 16300),
    ('dreidel', 16300, 16900),
    ('round', 16900, 17400),
    ('and', 17400, 17600),
    ('round,', 17600, 18300),
    ('twirling,', 18400, 19200),
    ('whirling', 19200, 19900),
    ('on', 19900, 20200),
    ('the', 20200, 20300),
    ('ground.', 20300, 21100),
    ('Wobble', 21300, 21800),
    ('wobble,', 21800, 22500),
    ('down', 22600, 22900),
    ('it', 22900, 23100),
    ('lands.', 23100, 23800),
    ('Happy', 23900, 24500),
    ('Happy', 24600, 25100),
    ('Hanukkah.', 25100, 25800),
    ('Latkes', 27400, 28100),
    ('sizzle', 28100, 28600),
    ('in', 28600, 28900),
    ('the', 28900, 29000),
    ('pan.', 29000, 29700),
    ('Flip', 29900, 30300),
    ('them,', 30300, 30600),
    ('flip', 30700, 31000),
    ('them.', 31000, 31400),
    ('Yes,', 31600, 32000),
    ('we', 32000, 32100),
    ('can.', 32100, 32800),
    ('Applesauce', 33000, 34200),
    ('goes', 34200, 34500),
    ('on', 34500, 34700),
    ('the', 34700, 34900),
    ('top.', 34900, 35600),
    ('Happy', 35800, 36300),
    ('Happy', 36300, 37000),
    ('Hanukkah.', 37000, 37800),
    ('Jelly', 39500, 39900),
    ('donuts,', 39900, 40600),
    ('sugar', 40600, 41100),
    ('sweet.', 41100, 41900),
    ('Friends', 42100, 42400),
    ('all', 42400, 42600),
    ('gather,', 42600, 43200),
    ('time', 43300, 43600),
    ('to', 43600, 43800),
    ('eat.', 43800, 44200),
    ('Share', 45000, 45400),
    ('with', 45400, 45600),
    ('Bunny,', 45600, 46200),
    ('share', 46300, 46700),
    ('with', 46700, 46900),
    ('Chick.', 46900, 47600),
    ('Happy', 47700, 48300),
    ('Happy', 48300, 48900),
    ('Hanukkah.', 48900, 49600),
    ('Eight', 50900, 51200),
    ('bright', 51200, 51400),
    ('lights', 51400, 52000),
    ('all', 52100, 52400),
    ('shining', 52400, 52800),
    ('through.', 52800, 53400),
    ('Happy', 53800, 54200),
    ('Hanukkah', 54200, 55000),
    ('to', 55000, 55200),
    ('you.', 55200, 55800),
    ('Bye-bye.', 56400, 57000),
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
