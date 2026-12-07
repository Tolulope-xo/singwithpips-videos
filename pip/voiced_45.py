"""Voiced version of Sing with Pip #45 "Splash! Ocean Counting with Pip!" — re-times song_45 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 82.92 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 106 tokens matched first time: "Starfish", "Jellyfish", "Seahorses", "seagrass" and "Bye-bye" came back
as ONE token each (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Items pop, count badges, the big numbers and the SEA COUNT strip all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_45 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Ocean', 0, 700),
    ('counting', 700, 1400),
    ('with', 1500, 1800),
    ('Pip.', 1800, 2300),
    ('Pip', 4400, 5000),
    ('jumps', 5000, 5400),
    ('in', 5400, 5700),
    ('the', 5700, 5800),
    ('sea.', 5800, 6600),
    ('Splash,', 6700, 7400),
    ('splash.', 7400, 8200),
    ('Swimming', 9700, 10200),
    ('fast,', 10200, 10900),
    ('a', 11000, 11100),
    ('penguin', 11100, 11800),
    ('dash.', 11800, 12500),
    ('Starfish', 14100, 15000),
    ('on', 15000, 15300),
    ('the', 15300, 15500),
    ('rock.', 15500, 16000),
    ("Let's", 16000, 16400),
    ('see.', 16400, 16800),
    ('Count', 18200, 18500),
    ('with', 18500, 18800),
    ('me.', 18800, 19200),
    ('One,', 19400, 20000),
    ('two.', 20100, 20600),
    ('Yippee.', 20800, 21400),
    ('Deeper', 23200, 23700),
    ('down', 23700, 24400),
    ('where', 24500, 24700),
    ("water's", 24700, 25300),
    ('blue.', 25300, 25800),
    ('Jellyfish', 27400, 28200),
    ('go', 28200, 28500),
    ('bobbing', 28500, 29100),
    ('through.', 29100, 29600),
    ('Pink', 31200, 31600),
    ('and', 31700, 31800),
    ('wobbly,', 31800, 32500),
    ('soft', 32600, 33100),
    ('and', 33100, 33300),
    ('bright.', 33300, 33800),
    ('One,', 35200, 35800),
    ('two,', 35800, 36300),
    ('three.', 36500, 36900),
    ('A', 37100, 37200),
    ('glowy', 37200, 37800),
    ('sight.', 37800, 38400),
    ('Seahorses', 38700, 40000),
    ('with', 40000, 40300),
    ('curly', 40300, 41000),
    ('tails', 41000, 41700),
    ('hold', 42500, 43000),
    ('the', 43000, 43100),
    ('seagrass,', 43100, 44100),
    ('sway', 44400, 45000),
    ('like', 45000, 45400),
    ('sails.', 45400, 46200),
    ('Daddy', 47200, 47700),
    ('carries', 47700, 48400),
    ('babies', 48400, 49100),
    ('too.', 49100, 49700),
    ('One,', 50600, 51200),
    ('two,', 51500, 52100),
    ('three,', 52400, 53000),
    ('four.', 53300, 53900),
    ('Hello', 54100, 54500),
    ('you.', 54500, 55000),
    ('Sandy', 56100, 56800),
    ('floor.', 56800, 57500),
    ('What', 57600, 58000),
    ('can', 58000, 58300),
    ('Pip', 58300, 58700),
    ('find?', 58700, 59400),
    ('Shiny', 60200, 60900),
    ('shells', 60900, 61500),
    ('of', 61500, 61800),
    ('every', 61900, 62400),
    ('kind.', 62400, 63000),
    ('Spiral,', 64000, 65000),
    ('stripy,', 65100, 66200),
    ('big', 66500, 66900),
    ('and', 66900, 67200),
    ('small.', 67200, 67800),
    ('One,', 68700, 69300),
    ('two,', 69600, 70200),
    ('three,', 70500, 71100),
    ('four,', 71400, 72000),
    ('five.', 72300, 72900),
    ("That's", 73100, 73400),
    ('all.', 73400, 73700),
    ('Splash,', 74700, 75400),
    ('splash.', 75400, 76100),
    ('Counting', 76100, 76700),
    ('in', 76700, 76900),
    ('the', 76900, 77100),
    ('sea.', 77100, 77600),
    ('Swim', 78500, 78900),
    ('back', 78900, 79200),
    ('soon', 79200, 79700),
    ('and', 79700, 80000),
    ('count', 80000, 80400),
    ('with', 80400, 80700),
    ('me.', 80700, 81100),
    ('Bye-bye.', 82000, 82600),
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
