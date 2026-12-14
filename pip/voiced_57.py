"""Voiced version of Sing with Pip #57 "Take a Breath with Pip!" — re-times song_57 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 72.1 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 118 tokens, all matched first time;
"slowly", "tummy", "pinwheel", "myself", "inside", "feelings", "Let's" one token each, "Bye-bye" ONE token (N_BYE=1).
(The first transcript heard "cheeks are calm"; a second pass with keywords confirmed the voice says "hot".)
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_57 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Take', 0, 400),
    ('a', 400, 500),
    ('breath', 500, 1300),
    ('with', 1300, 1600),
    ('Pip.', 1600, 2000),
    ('Oh,', 4100, 4400),
    ('no.', 4400, 5400),
    ('All', 5500, 5900),
    ('my', 5900, 6200),
    ('blocks', 6200, 6800),
    ('fell', 6800, 7100),
    ('down.', 7100, 7700),
    ('My', 8700, 9000),
    ('cheeks', 9000, 9600),
    ('are', 9600, 9800),
    ('hot.', 9800, 10600),
    ('I', 10800, 11000),
    ('feel', 11000, 11400),
    ('cross.', 11400, 12300),
    ('Stop', 13400, 14200),
    ('and', 14300, 14600),
    ('keep', 14600, 14900),
    ('my', 14900, 15100),
    ('feet', 15100, 15600),
    ('so', 15600, 15900),
    ('still,', 15900, 16500),
    ('hands', 17100, 17600),
    ('on', 17600, 17800),
    ('tummy.', 17800, 18400),
    ('Here', 18600, 18900),
    ('we', 18900, 19100),
    ('go.', 19100, 19500),
    ('Breathe', 20700, 21200),
    ('in', 21200, 21400),
    ('slowly', 21400, 22300),
    ('through', 22400, 22600),
    ('my', 22600, 22800),
    ('nose.', 22800, 23500),
    ('Smell', 24000, 24500),
    ('a', 24500, 24600),
    ('flower.', 24600, 25400),
    ('Sniff,', 25700, 26100),
    ('sniff,', 26100, 26600),
    ('sniff.', 26600, 27100),
    ('Feel', 28000, 28400),
    ('my', 28400, 28600),
    ('tummy', 28600, 29300),
    ('fill', 29400, 29700),
    ('up', 29700, 29900),
    ('big', 29900, 30400),
    ('like', 31000, 31300),
    ('a', 31300, 31500),
    ('round', 31500, 32200),
    ('balloon,', 32200, 32900),
    ('so', 33200, 33700),
    ('wide.', 33700, 34400),
    ('Now', 34500, 34900),
    ('blow', 34900, 35400),
    ('out,', 35400, 35900),
    ('slow', 36000, 36700),
    ('as', 36700, 37000),
    ('a', 37000, 37100),
    ('breeze.', 37100, 37900),
    ('Spin', 38300, 38900),
    ('the', 38900, 39100),
    ('pinwheel', 39100, 39800),
    ('round', 39800, 40500),
    ('and', 40500, 40800),
    ('round.', 40800, 41400),
    ('Feel', 41800, 42200),
    ('my', 42200, 42500),
    ('tummy', 42500, 43100),
    ('shrink', 43200, 43700),
    ('down', 43700, 44100),
    ('small.', 44100, 44700),
    ('Breathe', 45600, 46100),
    ('in,', 46100, 46600),
    ('breathe', 46900, 47400),
    ('out', 47400, 48000),
    ('one', 48100, 48600),
    ('more', 48600, 49000),
    ('time.', 49000, 49700),
    ('Give', 51100, 51500),
    ('myself', 51500, 52300),
    ('a', 52300, 52400),
    ('great', 52400, 53100),
    ('big', 53100, 53400),
    ('hug.', 53400, 54100),
    ('Wiggle', 54400, 54900),
    ('fingers,', 54900, 55800),
    ('wiggle', 56000, 56400),
    ('toes.', 56400, 57200),
    ('Now', 57800, 58300),
    ('I', 58300, 58500),
    ('feel', 58500, 58900),
    ('so', 58900, 59500),
    ('calm', 59500, 60000),
    ('inside.', 60000, 60700),
    ("Let's", 61300, 61700),
    ('build', 61700, 62000),
    ('up', 62000, 62200),
    ('the', 62200, 62400),
    ('blocks', 62400, 62800),
    ('again.', 62800, 63200),
    ('When', 64600, 64900),
    ('big', 64900, 65500),
    ('feelings', 65500, 66100),
    ('come', 66100, 66500),
    ('to', 66500, 66700),
    ('you,', 66700, 67100),
    ('take', 67600, 68000),
    ('a', 68000, 68100),
    ('slow', 68100, 68900),
    ('breath', 68900, 69500),
    ('just', 69500, 70200),
    ('like', 70200, 70500),
    ('me.', 70500, 70800),
    ('Bye-bye.', 71600, 72000),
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
