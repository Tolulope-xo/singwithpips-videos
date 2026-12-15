"""Voiced version of Sing with Pip #59 "Mitten Pairs! Count with Pip!" — re-times song_59 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 71.72 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 117 tokens, all matched first time;
"Bunny's"/"mittens"/"matching"/"beside"/"spotty"/"dotty"/"washing"/"underneath" one token each, number words stay words,
"Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_59 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Mitten', 100, 700),
    ('pairs', 700, 1300),
    ('count', 1400, 1700),
    ('with', 1700, 1900),
    ('Pip.', 1900, 2400),
    ('Snow', 3800, 4400),
    ('is', 4400, 4800),
    ('falling,', 4800, 5700),
    ('cold', 5800, 6200),
    ('and', 6200, 6500),
    ('white.', 6500, 7300),
    ('Pip', 7500, 7800),
    ('has', 7800, 8100),
    ('mittens,', 8100, 8900),
    ('red', 9000, 9500),
    ('and', 9600, 9700),
    ('bright.', 9700, 10400),
    ('Left', 10700, 11300),
    ('and', 11300, 11600),
    ('right,', 11600, 12200),
    ('a', 12300, 12500),
    ('matching', 12500, 13200),
    ('pair.', 13200, 13700),
    ('One,', 14100, 14600),
    ('two', 14700, 14900),
    ('mittens', 14900, 15600),
    ('in', 15700, 16000),
    ('the', 16000, 16200),
    ('air.', 16200, 16700),
    ("Bunny's", 17900, 18500),
    ('mittens,', 18500, 19100),
    ('blue', 19300, 19800),
    ('and', 19800, 20200),
    ('new.', 20200, 20800),
    ('Stripes', 21000, 21400),
    ('on', 21400, 21600),
    ('this', 21600, 22000),
    ('one,', 22000, 22400),
    ('stripes', 22400, 22900),
    ('there', 22900, 23100),
    ('too.', 23100, 23700),
    ('Hang', 24100, 24400),
    ('them', 24400, 24700),
    ('up', 24700, 25000),
    ('beside', 25000, 25600),
    ('the', 25600, 25700),
    ('red.', 25700, 26300),
    ('One,', 26600, 27100),
    ('two,', 27200, 27600),
    ('three,', 27700, 28300),
    ('four', 28400, 28900),
    ('on', 28900, 29200),
    ('the', 29200, 29300),
    ('thread.', 29300, 30000),
    ('Chick', 30000, 30500),
    ('has', 30500, 31000),
    ('tiny', 31000, 31700),
    ('mittens,', 31700, 32700),
    ('green.', 32700, 33500),
    ('Spotty,', 34100, 34900),
    ('dotty,', 35100, 35700),
    ('very', 35900, 36400),
    ('clean.', 36400, 37100),
    ('Pin', 38000, 38400),
    ('them', 38400, 38600),
    ('on', 38700, 39100),
    ('the', 39100, 39300),
    ('washing', 39300, 39900),
    ('line.', 39900, 40500),
    ('Two,', 41200, 41800),
    ('four,', 42000, 42600),
    ('six.', 42700, 43400),
    ('They', 43600, 43800),
    ('look', 43800, 44300),
    ('so', 44300, 44700),
    ('fine.', 44700, 45400),
    ('Yellow,', 46300, 47100),
    ('purple,', 47200, 47900),
    ('two', 48000, 48300),
    ('more', 48300, 48600),
    ('pairs.', 48600, 49300),
    ('Hiding', 50000, 50700),
    ('underneath', 50700, 51500),
    ('the', 51500, 51700),
    ('chairs.', 51700, 52500),
    ('Match', 53300, 53800),
    ('them', 53800, 54100),
    ('up', 54200, 54700),
    ('and', 54800, 55000),
    ('hang', 55000, 55500),
    ('them', 55500, 55800),
    ('high.', 55800, 56400),
    ('Two,', 57100, 57600),
    ('four,', 57900, 58500),
    ('six,', 58600, 59200),
    ('eight,', 59200, 59700),
    ('ten.', 59700, 60300),
    ('Oh', 60600, 60800),
    ('my.', 60800, 61500),
    ('Ten', 62600, 63100),
    ('warm', 63100, 63600),
    ('mittens,', 63600, 64300),
    ('five', 64500, 65000),
    ('pairs', 65000, 65500),
    ('bright.', 65500, 66100),
    ('Count', 66800, 67200),
    ('in', 67200, 67400),
    ('twos', 67400, 68000),
    ('and', 68200, 68500),
    ('hold', 68500, 68900),
    ('them', 68900, 69200),
    ('tight.', 69200, 69800),
    ('Bye-bye.', 71000, 71600),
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
