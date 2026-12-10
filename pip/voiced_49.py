"""Voiced version of Sing with Pip #49 "Feed the Birds with Pip!" — re-times song_49 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 66.14 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps). 114 tokens; "Pine cone" came back as TWO tokens and
was merged by hand into one "Pinecone" token; "Chickadee"/"Woodpecker"/"upside"/"birdies" one token each; "Bye-bye" ONE token
(N_BYE=1). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_49 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Feed', 100, 500),
    ('the', 500, 700),
    ('birds', 700, 1300),
    ('with', 1300, 1500),
    ('Pip.', 1500, 2000),
    ('Frost', 4100, 4700),
    ('is', 4700, 4900),
    ('sparkling', 4900, 5900),
    ('on', 6000, 6400),
    ('the', 6400, 6500),
    ('ground.', 6500, 7400),
    ('Hungry', 7600, 8100),
    ('birds', 8100, 8700),
    ('fly', 8700, 9200),
    ('all', 9200, 9600),
    ('around.', 9600, 10400),
    ('Hang', 11100, 11400),
    ('a', 11400, 11500),
    ('feeder,', 11500, 12200),
    ('fill', 12400, 12700),
    ('it', 12700, 12800),
    ('up.', 12800, 13200),
    ('Tweet,', 13600, 14000),
    ('tweet,', 14000, 14400),
    ('tweet.', 14400, 14900),
    ('Hello,', 15000, 15400),
    ('birdies.', 15400, 16200),
    ("Here's", 17900, 18400),
    ('a', 18400, 18500),
    ('cardinal,', 18500, 19300),
    ('so', 19400, 19700),
    ('red.', 19700, 20300),
    ('Pointy', 20800, 21300),
    ('crest', 21300, 22000),
    ('up', 22000, 22300),
    ('on', 22300, 22500),
    ('its', 22500, 22700),
    ('head.', 22700, 23200),
    ('Crack,', 23700, 24200),
    ('crack,', 24200, 24700),
    ('crack.', 24700, 25200),
    ('It', 25300, 25500),
    ('cracks', 25500, 25900),
    ('a', 25900, 26000),
    ('seed.', 26000, 26500),
    ('Tweet,', 26800, 27200),
    ('tweet,', 27200, 27600),
    ('tweet.', 27600, 28100),
    ('Hello,', 28300, 28700),
    ('birdies.', 28700, 29400),
    ('Chickadee', 29400, 30600),
    ('in', 30600, 30900),
    ('a', 30900, 31000),
    ('black', 31000, 31500),
    ('cap', 31500, 32100),
    ('hangs', 32600, 33100),
    ('upside', 33100, 33700),
    ('down.', 33700, 34300),
    ('Flap,', 34500, 35000),
    ('flap,', 35000, 35300),
    ('flap.', 35300, 35900),
    ('It', 36800, 37100),
    ('sings', 37100, 37500),
    ('its', 37500, 37700),
    ('name,', 37700, 38400),
    ('chickadee.', 38600, 39600),
    ('Tweet,', 40400, 40900),
    ('tweet,', 40900, 41300),
    ('tweet.', 41300, 42000),
    ('Hello,', 42100, 42700),
    ('birdies.', 42700, 43500),
    ('Woodpecker', 44500, 45300),
    ('goes', 45300, 45900),
    ('tap,', 45900, 46300),
    ('tap,', 46300, 46800),
    ('tap', 46800, 47200),
    ('on', 47900, 48200),
    ('the', 48200, 48300),
    ('tree', 48300, 48600),
    ('trunk.', 48600, 49100),
    ('Rap,', 49200, 49600),
    ('rap,', 49600, 50000),
    ('rap.', 50000, 50600),
    ('Pinecone', 51500, 52400),
    ('feeder.', 52400, 53200),
    ('Yum,', 53300, 53800),
    ('yum,', 53800, 54200),
    ('yum.', 54200, 54600),
    ('Tweet,', 55400, 55900),
    ('tweet,', 55900, 56300),
    ('tweet.', 56300, 56900),
    ('Hello,', 57000, 57500),
    ('birdies.', 57500, 58400),
    ('Birds', 59400, 59800),
    ('need', 59800, 60100),
    ('friends', 60100, 60700),
    ('in', 60700, 61000),
    ('winter,', 61000, 61400),
    ('too.', 61400, 62100),
    ('Pip', 62700, 63100),
    ('will', 63100, 63300),
    ('share', 63300, 63800),
    ('some', 63800, 64100),
    ('seeds', 64100, 64500),
    ('with', 64500, 64700),
    ('you.', 64700, 65200),
    ('Bye-bye,', 65300, 66100),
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
