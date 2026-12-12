"""Voiced version of Sing with Pip #54 "Ring the Bells! Count with Pip!" — re-times song_54 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 70.91 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): "hand bells" came back as TWO tokens (merged by
hand into one "Handbells" token), "Ting-a-ling"/"Bunny's"/"upon"/"counted" one token each, "ten" -> "10", "Bye-bye" ONE
token (N_BYE=1). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_54 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Ring', 0, 600),
    ('the', 600, 800),
    ('bells.', 800, 1500),
    ('Count', 1700, 2300),
    ('with', 2300, 2700),
    ('Pip.', 2700, 3200),
    ('Up', 4400, 4800),
    ('in', 4800, 4900),
    ('the', 4900, 5100),
    ('tower,', 5100, 5900),
    ('so', 6100, 6500),
    ('tall,', 6500, 7400),
    ('hangs', 7700, 8200),
    ('a', 8200, 8300),
    ('big', 8300, 8900),
    ('bell,', 8900, 9500),
    ('gold', 9700, 10200),
    ('and', 10200, 10400),
    ('round.', 10400, 11000),
    ('Big', 12100, 12400),
    ('bells', 12400, 12800),
    ('sing', 12800, 13300),
    ('a', 13400, 13500),
    ('low,', 13500, 14300),
    ('low', 14300, 14700),
    ('song.', 14700, 15600),
    ('One', 15900, 16400),
    ('big', 16400, 16700),
    ('bell', 16700, 17200),
    ('goes', 17200, 17700),
    ('dong,', 17700, 18400),
    ('dong,', 18600, 19200),
    ('dong.', 19300, 19900),
    ("Bunny's", 21000, 21500),
    ('hat', 21500, 22000),
    ('has', 22000, 22400),
    ('tiny', 22400, 22900),
    ('bells,', 22900, 23500),
    ('jingle', 23800, 24400),
    ('jingle', 24400, 25100),
    ('when', 25200, 25400),
    ('she', 25400, 25700),
    ('hops.', 25700, 26300),
    ('Little', 26900, 27200),
    ('bells', 27200, 27800),
    ('sing', 27800, 28200),
    ('high,', 28300, 28700),
    ('high,', 28700, 29300),
    ('high.', 29300, 29800),
    ('Count', 30300, 30700),
    ('them.', 30700, 31100),
    ('One,', 31300, 31800),
    ('two.', 32000, 32400),
    ('Ting-a-ling.', 32800, 33700),
    ('Chick', 33800, 34200),
    ('has', 34200, 34600),
    ('bells', 34600, 35200),
    ('upon', 35200, 35700),
    ('a', 35700, 35800),
    ('stick.', 35800, 36600),
    ('Shake', 36700, 37100),
    ('them', 37100, 37400),
    ('loud,', 37400, 38200),
    ('then', 38300, 38600),
    ('shake', 38600, 39000),
    ('them', 39000, 39200),
    ('soft.', 39200, 40100),
    ('Loud', 40200, 40800),
    ('and', 40800, 41000),
    ('soft.', 41000, 41800),
    ('Now', 41800, 42200),
    ('you', 42200, 42400),
    ('try', 42400, 42800),
    ('too.', 42800, 43300),
    ('One,', 44500, 45100),
    ('two,', 45100, 45700),
    ('three', 45800, 46200),
    ('bells.', 46200, 46800),
    ('Shake,', 46900, 47400),
    ('shake,', 47400, 47800),
    ('shake.', 47800, 48400),
    ('Pip', 49400, 49800),
    ('has', 49900, 50200),
    ('Handbells', 50200, 51000),
    ('in', 51000, 51100),
    ('a', 51100, 51300),
    ('row.', 51300, 51800),
    ('Red', 52200, 52800),
    ('and', 52800, 53000),
    ('yellow,', 53000, 53700),
    ('green', 53800, 54400),
    ('and', 54400, 54600),
    ('blue.', 54600, 55100),
    ('Ring', 55600, 55900),
    ('them', 55900, 56200),
    ('one', 56200, 56700),
    ('by', 56700, 56900),
    ('one', 56900, 57400),
    ('with', 57400, 57700),
    ('me.', 57700, 58100),
    ('One,', 58500, 58900),
    ('two,', 59000, 59500),
    ('three,', 59600, 60100),
    ('four.', 60200, 60700),
    ('Ding,', 60800, 61200),
    ('ding,', 61200, 61800),
    ('ding.', 61800, 62300),
    ('Big', 63300, 63700),
    ('and', 63700, 64000),
    ('little,', 64000, 64600),
    ('loud', 64700, 65300),
    ('and', 65300, 65500),
    ('soft.', 65500, 66300),
    ('10', 66600, 67000),
    ('bright', 67000, 67400),
    ('bells,', 67400, 68000),
    ('we', 68000, 68300),
    ('counted', 68300, 68900),
    ('all.', 69000, 69400),
    ('Bye-bye.', 69500, 70800),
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
