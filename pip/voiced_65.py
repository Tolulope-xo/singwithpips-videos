"""Voiced version of Sing with Pip #65 "Pip's Gingerbread House!" — re-times song_65 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 77.3 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 3 title + 112 lyric tokens + ONE
"Bye-bye" token (N_BYE=1), all matched first time; "Pips" for "Pip's", "Gingerbread"/"Wobble"/"icing"/"Drippy"/"Gumdrop"/
"Lollipops"/"Sprinkle"/"beside"/"let's" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_65 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 3, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Pips,', 0, 700),
    ('gingerbread', 700, 1600),
    ('house.', 1600, 2100),
    ('Four', 3400, 3900),
    ('brown', 3900, 4400),
    ('walls', 4400, 5200),
    ('stand', 5400, 5900),
    ('up', 5900, 6200),
    ('so', 6200, 6700),
    ('tall.', 6700, 7200),
    ('Wobble', 8100, 8700),
    ('wobble,', 8700, 9400),
    ("don't", 9400, 9800),
    ('you', 9800, 10000),
    ('fall.', 10000, 10500),
    ('Put', 11700, 12000),
    ('the', 12000, 12300),
    ('roof', 12300, 12700),
    ('on,', 12700, 13100),
    ('one', 13200, 13700),
    ('two', 13900, 14300),
    ('click.', 14400, 14900),
    ('Gingerbread', 16100, 16800),
    ('house', 16800, 17400),
    ('built', 17500, 17800),
    ('so', 17800, 18100),
    ('quick.', 18100, 18600),
    ('Squeeze', 19900, 20500),
    ('the', 20500, 20800),
    ('icing', 20800, 21400),
    ('white', 21600, 22100),
    ('as', 22100, 22300),
    ('snow.', 22300, 22900),
    ('Drippy', 23800, 24400),
    ('drippy', 24400, 25200),
    ('row', 25200, 25600),
    ('by', 25600, 25900),
    ('row.', 25900, 26300),
    ('On', 27500, 27800),
    ('the', 27800, 28000),
    ('roof', 28000, 28500),
    ('and', 28600, 28800),
    ('round', 28800, 29200),
    ('the', 29200, 29300),
    ('door,', 29300, 30000),
    ('snowy', 31000, 31800),
    ('icing', 31800, 32400),
    ('more', 32400, 33000),
    ('and', 33000, 33300),
    ('more.', 33300, 33800),
    ('Red', 34000, 34600),
    ('and', 34600, 35000),
    ('yellow,', 35000, 35700),
    ('green', 35900, 36500),
    ('and', 36500, 36800),
    ('blue.', 36800, 37400),
    ('Gumdrop', 39100, 39900),
    ('buttons', 39900, 40600),
    ('two', 40800, 41200),
    ('by', 41200, 41500),
    ('two.', 41500, 42100),
    ('Candy', 43600, 44200),
    ('canes', 44200, 44900),
    ('beside', 44900, 45700),
    ('the', 45700, 45800),
    ('gate.', 45800, 46300),
    ('Lollipops,', 47900, 48900),
    ("let's", 49000, 49400),
    ('count', 49400, 49800),
    ('to', 49800, 50100),
    ('eight.', 50200, 50500),
    ('Sprinkle', 52200, 52800),
    ('sugar,', 52800, 53500),
    ('shake', 53600, 54100),
    ('shake', 54100, 54500),
    ('shake.', 54500, 54900),
    ('What', 56400, 56800),
    ('a', 56900, 57000),
    ('tiny', 57000, 57800),
    ('house', 57800, 58300),
    ('we', 58300, 58500),
    ('make.', 58500, 58900),
    ('Call', 60500, 60900),
    ('our', 60900, 61100),
    ('friends', 61100, 61700),
    ('to', 61700, 61900),
    ('come', 61900, 62400),
    ('and', 62400, 62600),
    ('see.', 62600, 63100),
    ('Gingerbread', 64700, 65600),
    ('for', 65600, 65900),
    ('you', 65900, 66400),
    ('and', 66400, 66800),
    ('me.', 66800, 67200),
    ('Walls', 68700, 69300),
    ('and', 69300, 69700),
    ('icing,', 69700, 70300),
    ('candy', 70400, 71000),
    ('too.', 71000, 71400),
    ('Gingerbread', 73000, 73700),
    ('house', 73700, 74200),
    ('made', 74300, 74700),
    ('by', 74700, 75000),
    ('you.', 75000, 75400),
    ('Bye-bye.', 76600, 77200),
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
