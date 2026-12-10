"""Voiced version of Sing with Pip #50 "Wrap the Presents! Count with Pip!" — re-times song_50 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 68.96 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 122 tokens matched first time; "hooray" came
back as "hurray", "Shiniest"/"Bunny"/"presents" one token each, "Bye-bye" ONE token (N_BYE=1). Each line: in-line gaps
trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_50 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Wrap', 300, 800),
    ('the', 800, 1000),
    ('presents.', 1000, 1800),
    ('Count', 1900, 2300),
    ('with', 2300, 2500),
    ('Pip.', 2500, 3100),
    ('Pip', 4400, 4800),
    ('has', 4900, 5300),
    ('paper,', 5300, 6000),
    ('red', 6200, 6700),
    ('and', 6800, 7000),
    ('bright.', 7000, 7700),
    ('Fold', 8500, 8800),
    ('it', 8800, 9000),
    ('round', 9000, 9600),
    ('the', 9600, 9700),
    ('box', 9700, 10300),
    ('just', 10300, 10700),
    ('right.', 10700, 11200),
    ('Stick', 12100, 12400),
    ('it', 12400, 12700),
    ('with', 12700, 13000),
    ('a', 13000, 13000),
    ('little', 13000, 13500),
    ('tape.', 13500, 14100),
    ('One,', 14500, 15000),
    ('two,', 15100, 15600),
    ('two', 15900, 16300),
    ('red', 16300, 16700),
    ('presents,', 16700, 17400),
    ('great.', 17500, 18100),
    ('Here', 19300, 19600),
    ('are', 19600, 19900),
    ('ribbons,', 19900, 20600),
    ('blue', 20700, 21100),
    ('and', 21100, 21400),
    ('long.', 21400, 22000),
    ('Wrap', 22500, 22900),
    ('them', 22900, 23100),
    ('while', 23100, 23600),
    ('we', 23600, 23800),
    ('sing', 23800, 24200),
    ('our', 24200, 24400),
    ('song.', 24400, 25000),
    ('Tie', 25800, 26200),
    ('a', 26200, 26300),
    ('bow', 26300, 26800),
    ('on', 26900, 27100),
    ('top,', 27100, 27600),
    ('hurray.', 27600, 28400),
    ('One,', 28600, 29200),
    ('two,', 29300, 29800),
    ('three', 29900, 30400),
    ('blue', 30400, 30900),
    ('gifts', 30900, 31400),
    ('today.', 31400, 31800),
    ('Bunny', 31900, 32300),
    ('brings', 32300, 32800),
    ('some', 32800, 33000),
    ('paper', 33000, 33600),
    ('green,', 33600, 34200),
    ('shiniest', 34600, 35500),
    ("we've", 35500, 35800),
    ('ever', 35900, 36400),
    ('seen.', 36400, 37000),
    ('Pop', 37600, 37900),
    ('a', 37900, 38000),
    ('star', 38000, 38700),
    ('on', 38700, 39000),
    ('top', 39000, 39500),
    ('so', 39500, 39800),
    ('fine.', 39800, 40400),
    ('One,', 40800, 41500),
    ('two,', 41700, 42300),
    ('three,', 42500, 43100),
    ('four', 43100, 43800),
    ('green', 43900, 44300),
    ('ones', 44300, 44700),
    ('shine.', 44700, 45300),
    ('Yellow', 46800, 47300),
    ('paper,', 47300, 48000),
    ('sunny', 48200, 48700),
    ('gold,', 48700, 49400),
    ('gifts', 49800, 50200),
    ('for', 50200, 50400),
    ('friends', 50400, 51000),
    ('both', 51000, 51400),
    ('young', 51400, 52000),
    ('and', 52000, 52300),
    ('old.', 52300, 52800),
    ('Write', 53200, 53600),
    ('a', 53600, 53700),
    ('tag', 53700, 54300),
    ('for', 54300, 54500),
    ('each', 54500, 54900),
    ('one', 54900, 55200),
    ('too.', 55200, 55600),
    ('One,', 56100, 56700),
    ('two,', 56900, 57500),
    ('three,', 57700, 58300),
    ('four,', 58500, 59100),
    ('five', 59300, 59800),
    ('for', 59800, 60000),
    ('you.', 60000, 60500),
    ('Presents', 61800, 62500),
    ('wrapped', 62500, 63000),
    ('with', 63000, 63300),
    ('love', 63300, 63800),
    ('and', 63800, 64000),
    ('care.', 64000, 64600),
    ('Lots', 65000, 65400),
    ('of', 65400, 65600),
    ('gifts', 65600, 66100),
    ('for', 66100, 66400),
    ('all', 66400, 66800),
    ('to', 66800, 67000),
    ('share.', 67000, 67600),
    ('Bye-bye.', 68300, 68800),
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
