"""Voiced version of Sing with Pip #62 "Sledding Hill! Count with Pip!" — re-times song_62 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 72.96 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 5 title + 112 lyric tokens + "Bye-bye",
all matched first time; "Sledding"/"snowy"/"Chicky"/"waddles"/"Bumpy"/"Longest"/"Counting"/"Hooray" one token each,
"whee" heard as "wee" (timing fine), "Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_62 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Sledding', 200, 700),
    ('Hill', 700, 1300),
    ('Count', 1400, 1900),
    ('with', 1900, 2200),
    ('Pip.', 2200, 2700),
    ('Up', 4300, 4600),
    ('the', 4700, 4800),
    ('snowy', 4800, 5600),
    ('hill', 5600, 6000),
    ('we', 6000, 6200),
    ('go,', 6200, 6700),
    ('pull', 7300, 7600),
    ('the', 7600, 7800),
    ('little', 7800, 8300),
    ('sled', 8300, 8800),
    ('with', 8800, 9000),
    ('me.', 9000, 9500),
    ('Pip', 10400, 10700),
    ('sits', 10700, 11000),
    ('down,', 11000, 11600),
    ("that's", 11700, 12100),
    ('number', 12100, 12500),
    ('one.', 12500, 13000),
    ('One,', 13500, 14000),
    ('two,', 14100, 14600),
    ('three,', 14800, 15300),
    ('push', 15500, 15800),
    ('off', 15800, 16300),
    ('and', 16400, 16900),
    ('wee.', 16900, 17800),
    ('Bunny', 19200, 19700),
    ('hops', 19700, 20200),
    ('up', 20200, 20400),
    ('through', 20400, 20800),
    ('the', 20800, 20900),
    ('snow.', 20900, 21500),
    ('Can', 22200, 22500),
    ('I', 22500, 22700),
    ('ride', 22700, 23100),
    ('the', 23100, 23200),
    ('sled', 23200, 23700),
    ('with', 23700, 23900),
    ('you?', 23900, 24300),
    ('Hop', 25100, 25500),
    ('behind', 25500, 26000),
    ('me,', 26000, 26400),
    ('that', 26600, 26900),
    ('makes', 26900, 27400),
    ('two.', 27400, 27900),
    ('Hold', 28300, 28700),
    ('on', 28700, 29000),
    ('tight', 29000, 29500),
    ('and', 29500, 29900),
    ('down', 29900, 30400),
    ('we', 30400, 30600),
    ('zoom.', 30600, 31200),
    ('Chicky', 31300, 31900),
    ('waddles', 31900, 32700),
    ('up', 32800, 33200),
    ('the', 33200, 33400),
    ('hill.', 33400, 34000),
    ('Squeeze', 35100, 35600),
    ('in,', 35600, 36000),
    ('there', 36100, 36300),
    ('is', 36300, 36500),
    ('room', 36500, 36800),
    ('for', 36800, 37000),
    ('you.', 37000, 37500),
    ('Pip', 38800, 39300),
    ('and', 39400, 39600),
    ('Bunny,', 39600, 40200),
    ('Chick', 40400, 40700),
    ('makes', 40700, 41100),
    ('three.', 41100, 41600),
    ('Bumpy', 43000, 43600),
    ('bumpy', 43600, 44400),
    ('down', 44500, 44800),
    ('we', 44800, 45000),
    ('go.', 45000, 45600),
    ('Little', 46900, 47300),
    ('seal', 47300, 47900),
    ('comes', 47900, 48400),
    ('sliding', 48400, 49000),
    ('by.', 49000, 49600),
    ('Can', 50900, 51100),
    ('I', 51100, 51300),
    ('play?', 51300, 51800),
    ('Oh', 52200, 52400),
    ('yes,', 52400, 52900),
    ('hop', 52900, 53300),
    ('on.', 53300, 53700),
    ('One,', 54900, 55500),
    ('two,', 55600, 56100),
    ('three', 56200, 56700),
    ('and', 56800, 57100),
    ('seal', 57100, 57400),
    ('makes', 57400, 57800),
    ('four.', 57800, 58400),
    ('Longest', 59300, 60300),
    ('ride', 60300, 60900),
    ('all', 61200, 61400),
    ('the', 61400, 61600),
    ('way', 61600, 61800),
    ('down.', 61800, 62500),
    ('One,', 63600, 64100),
    ('two,', 64300, 64800),
    ('three,', 64900, 65400),
    ('four', 65700, 66200),
    ('on', 66200, 66400),
    ('the', 66400, 66500),
    ('sled.', 66500, 67100),
    ('Counting', 68000, 68500),
    ('friends', 68500, 69100),
    ('is', 69100, 69500),
    ('fun.', 69500, 70100),
    ('Hooray.', 70200, 70900),
    ('Bye-bye.', 72300, 72900),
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
