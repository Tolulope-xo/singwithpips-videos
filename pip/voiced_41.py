"""Voiced version of Sing with Pip #41 "All Aboard! Pip's Train Ride" — re-times song_41 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 71.7 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 117 tokens matched first time ("Choo choo", "Toot toot", "Chug chug chug" as separate tokens,
"Bye-bye" one token; "Doors" heard as "Door" — timing only).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Train arrivals, ticket, counting, tunnel, Grandpa's hug all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_41 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('All', 200, 300),
    ('aboard', 300, 1100),
    ("Pip's", 1400, 1800),
    ('train', 1800, 2400),
    ('ride.', 2400, 2900),
    ('Off', 4600, 4900),
    ('we', 4900, 5200),
    ('go', 5200, 5600),
    ('to', 5600, 5900),
    ('see', 5900, 6400),
    ('grandpa.', 6400, 7200),
    ("Here's", 8600, 9000),
    ('my', 9000, 9300),
    ('ticket', 9300, 9900),
    ('red', 10000, 10400),
    ('and', 10400, 10600),
    ('blue.', 10600, 11100),
    ('Punch', 12400, 12900),
    ('a', 13100, 13200),
    ('little', 13200, 13600),
    ('hole', 13600, 14100),
    ('goes', 14100, 14500),
    ('through.', 14500, 15000),
    ('Choo', 16400, 16700),
    ('choo,', 16700, 17400),
    ("here's", 17600, 18000),
    ('the', 18000, 18200),
    ('train', 18200, 18700),
    ('for', 18700, 18900),
    ('you.', 18900, 19500),
    ('One,', 21000, 21500),
    ('two,', 21600, 22100),
    ('three', 22200, 22800),
    ('the', 22900, 23000),
    ('cars', 23000, 23700),
    ('roll', 23700, 24200),
    ('in.', 24200, 24500),
    ('Wait', 25800, 26200),
    ('behind', 26200, 26900),
    ('the', 26900, 27100),
    ('yellow', 27100, 27600),
    ('line.', 27600, 28200),
    ('Door', 29400, 29800),
    ('slide', 29800, 30300),
    ('open,', 30400, 30900),
    ('step', 31100, 31500),
    ('inside.', 31500, 32300),
    ('Find', 33300, 33700),
    ('my', 33700, 34000),
    ('seat,', 34000, 34600),
    ('the', 34700, 34800),
    ("window's", 34800, 35500),
    ('mine.', 35500, 36200),
    ('Chug', 36500, 36900),
    ('chug', 36900, 37400),
    ('chug', 37400, 37900),
    ('along', 38000, 38800),
    ('the', 38800, 39000),
    ('track.', 39000, 39700),
    ('Cows', 40000, 40600),
    ('say', 40600, 40800),
    ('moo,', 40800, 41500),
    ('we', 41600, 41800),
    ('moo', 41800, 42400),
    ('right', 42400, 42800),
    ('back.', 42800, 43300),
    ('In', 44000, 44300),
    ('the', 44300, 44400),
    ('tunnel', 44400, 45200),
    ('dark', 45300, 45800),
    ('as', 45800, 46100),
    ('night,', 46100, 46800),
    ('out', 47100, 47500),
    ('we', 47500, 47600),
    ('come', 47600, 48100),
    ('into', 48300, 48800),
    ('the', 48800, 49000),
    ('light.', 49000, 49500),
    ('Toot', 50200, 50600),
    ('toot,', 50600, 51100),
    ("here's", 51300, 51700),
    ('our', 51700, 51800),
    ('station', 51800, 52500),
    ('stop.', 52500, 53000),
    ('There', 53800, 54100),
    ('is', 54100, 54300),
    ('grandpa,', 54300, 55100),
    ('hop', 55300, 55600),
    ('hop', 55600, 56100),
    ('hop.', 56100, 56500),
    ('Open', 57200, 57800),
    ('arms,', 57900, 58400),
    ('a', 58500, 58600),
    ('great', 58600, 59300),
    ('big', 59300, 59600),
    ('hug.', 59600, 60200),
    ('Grandpa,', 60500, 61300),
    ('I', 61500, 61700),
    ('love', 61700, 62100),
    ('you', 62100, 62500),
    ('so', 62500, 62900),
    ('much.', 62900, 63600),
    ('Trains', 64500, 64800),
    ('can', 64800, 65100),
    ('take', 65100, 65400),
    ('us', 65400, 65600),
    ('near', 65600, 66300),
    ('and', 66300, 66500),
    ('far.', 66500, 67000),
    ('Toot', 67500, 67800),
    ('toot,', 67800, 68300),
    ('ride', 68500, 68900),
    ('in', 68900, 69200),
    ("Pip's", 69200, 69600),
    ('train', 69600, 70000),
    ('car.', 70000, 70400),
    ('Bye-bye.', 71000, 71400),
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
