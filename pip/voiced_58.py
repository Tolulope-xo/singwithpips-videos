"""Voiced version of Sing with Pip #58 "Animal Riddles with Pip!" — re-times song_58 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 75.94 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 128 tokens, all matched first time;
"Animal"/"riddles"/"treetops"/"giraffe"/"ribbit"/"hopping"/"elephant" one token each, "hi" heard as "high",
"Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_58 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Animal', 0, 600),
    ('riddles', 600, 1300),
    ('with', 1300, 1700),
    ('Pip.', 1700, 2300),
    ('I', 3400, 3700),
    ('have', 3700, 4100),
    ('big', 4100, 5000),
    ('eyes,', 5100, 5700),
    ('round', 5900, 6600),
    ('and', 6600, 6800),
    ('bright.', 6800, 7600),
    ('I', 7800, 8000),
    ('stay', 8000, 8500),
    ('up', 8500, 9000),
    ('all', 9200, 9500),
    ('through', 9500, 9700),
    ('the', 9700, 9900),
    ('night.', 9900, 10400),
    ('Hoo,', 11200, 11600),
    ('hoo,', 11600, 12000),
    ('hoo.', 12000, 12500),
    ('Now,', 12900, 13300),
    ('who', 13300, 13600),
    ('am', 13600, 13900),
    ('I?', 13900, 14200),
    ('Yes,', 15000, 15600),
    ('an', 15800, 16000),
    ('owl.', 16200, 16800),
    ('Now,', 16900, 17300),
    ('watch', 17300, 17700),
    ('me', 17700, 18000),
    ('fly.', 18000, 18700),
    ('I', 19900, 20100),
    ('have', 20100, 20400),
    ('spots', 20400, 21300),
    ('from', 21400, 21700),
    ('head', 21700, 22100),
    ('to', 22100, 22300),
    ('toe', 22300, 22900),
    ('and', 23200, 23400),
    ('a', 23400, 23500),
    ('long,', 23500, 24100),
    ('long', 24100, 24500),
    ('neck,', 24500, 25000),
    ('you', 25000, 25200),
    ('know.', 25200, 25600),
    ('Munch', 26500, 27000),
    ('the', 27000, 27100),
    ('treetops.', 27100, 27900),
    ('Who', 28300, 28500),
    ('am', 28500, 28700),
    ('I?', 28700, 29000),
    ('Yes,', 29900, 30500),
    ('a', 30700, 30800),
    ('giraffe,', 30800, 31700),
    ('tall', 31800, 32400),
    ('and', 32400, 32700),
    ('high.', 32700, 33200),
    ('I', 34300, 34500),
    ('say', 34500, 34800),
    ('ribbit.', 34800, 35600),
    ('I', 35800, 36100),
    ('am', 36100, 36400),
    ('green,', 36400, 37200),
    ('hopping', 37500, 38100),
    ('where', 38100, 38300),
    ('the', 38300, 38400),
    ('pond', 38400, 39000),
    ('is', 39100, 39300),
    ('clean.', 39300, 39800),
    ('Catch', 39900, 40300),
    ('a', 40300, 40500),
    ('fly.', 40500, 41200),
    ('Now,', 41400, 41700),
    ('who', 41700, 42100),
    ('am', 42100, 42500),
    ('I?', 42500, 42900),
    ('Yes,', 44700, 45300),
    ('a', 45300, 45500),
    ('frog.', 45500, 46300),
    ('Splash,', 46500, 47200),
    ('hop.', 47400, 47800),
    ('Oh', 48000, 48200),
    ('my.', 48200, 48800),
    ('I', 50700, 50900),
    ('have', 50900, 51300),
    ('big', 51300, 52000),
    ('ears,', 52000, 52600),
    ('flap,', 52800, 53200),
    ('flap,', 53200, 53600),
    ('flap,', 53600, 54100),
    ('and', 54400, 54600),
    ('a', 54600, 54700),
    ('long', 54700, 55200),
    ('trunk,', 55200, 55900),
    ('swish', 56000, 56600),
    ('and', 56600, 57000),
    ('splash.', 57000, 57600),
    ('I', 59000, 59100),
    ('go', 59100, 59300),
    ('stomp,', 59300, 60000),
    ('stomp.', 60000, 60700),
    ('Who', 60800, 61000),
    ('am', 61000, 61300),
    ('I?', 61300, 61600),
    ('Yes,', 63200, 63700),
    ('an', 63700, 64000),
    ('elephant.', 64000, 64800),
    ('Wave', 64900, 65300),
    ('high.', 65300, 65800),
    ('Owl,', 67800, 68300),
    ('giraffe,', 68400, 69200),
    ('frog,', 69500, 70100),
    ('elephant,', 70400, 71200),
    ('you', 71500, 71800),
    ('guessed', 71800, 72200),
    ('them', 72200, 72500),
    ('all.', 72500, 73100),
    ('Clap,', 73200, 73700),
    ('clap,', 73700, 74200),
    ('clap.', 74200, 74800),
    ('Bye-bye.', 75100, 75800),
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
