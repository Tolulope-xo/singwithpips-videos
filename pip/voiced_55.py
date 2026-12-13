"""Voiced version of Sing with Pip #55 "Penguin Facts with Pip!" — re-times song_55 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 78.42 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 118 tokens; the transcriber DROPPED "whee"
(verse 3 line 1) — it is in the audio at 37.95-38.85 s (found from the waveform RMS), token added by hand. "together",
"tummies", "cannot", "flippers", "goodbye" one token each, "Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_55 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Penguin', 0, 600),
    ('facts', 600, 1000),
    ('with', 1000, 1200),
    ('Pip.', 1200, 1700),
    ('Penguins', 3800, 4400),
    ('huddle,', 4400, 5000),
    ('snug', 5100, 5600),
    ('and', 5600, 5800),
    ('tight,', 5800, 6600),
    ('close', 6700, 7100),
    ('together', 7100, 7900),
    ('day', 8000, 8400),
    ('and', 8400, 8700),
    ('night.', 8700, 9000),
    ('Turn', 11200, 11600),
    ('and', 11600, 11800),
    ('shuffle', 11800, 12500),
    ('all', 12600, 12900),
    ('day', 12900, 13200),
    ('long.', 13200, 13700),
    ('Flap', 15300, 15700),
    ('your', 15700, 15900),
    ('flippers,', 15900, 16700),
    ('sing', 16700, 17100),
    ('along.', 17100, 17800),
    ('Daddy', 19700, 20200),
    ('holds', 20200, 20700),
    ('the', 20700, 21000),
    ('egg', 21000, 21300),
    ('with', 21300, 21500),
    ('care.', 21500, 22000),
    ('On', 23200, 23500),
    ('his', 23500, 23800),
    ('feet', 23800, 24200),
    ('so', 24200, 24500),
    ('snugly', 24500, 25200),
    ('there.', 25200, 25700),
    ('Crack,', 27500, 28100),
    ('a', 28200, 28300),
    ('baby', 28300, 28900),
    ('peeps', 28900, 29400),
    ('a', 29400, 29500),
    ('song.', 29500, 30100),
    ('Flap', 31500, 32000),
    ('your', 32000, 32200),
    ('flippers,', 32200, 32900),
    ('sing', 32900, 33400),
    ('along.', 33400, 34100),
    ('Penguins', 35800, 36500),
    ('slide', 36500, 37100),
    ('on', 37100, 37200),
    ('tummies.', 37200, 37900),
    ('whee', 37950, 38850),   # not transcribed; found in the waveform
    ('Faster', 40400, 40900),
    ('than', 40900, 41100),
    ('they', 41100, 41300),
    ('walk,', 41300, 41700),
    ('you', 41700, 41900),
    ('see.', 41900, 42300),
    ('Push', 42400, 42800),
    ('with', 42800, 43300),
    ('feet', 43400, 43800),
    ('and', 43900, 44300),
    ('zoom', 44300, 44800),
    ('along.', 44900, 45800),
    ('Flap', 47200, 47700),
    ('your', 47700, 48100),
    ('flippers,', 48100, 48900),
    ('sing', 49100, 49600),
    ('along.', 49600, 50600),
    ('Penguins', 52000, 52800),
    ('cannot', 52800, 53600),
    ('fly', 53600, 54200),
    ('up', 54200, 54600),
    ('high,', 54600, 55100),
    ('but', 56400, 56800),
    ('they', 56800, 57100),
    ('swim', 57100, 57700),
    ('like', 57700, 58100),
    ('birds', 58100, 58600),
    ('that', 58600, 58900),
    ('fly.', 58900, 59500),
    ('Flippers', 61100, 61800),
    ('flapping,', 61800, 62600),
    ('fast', 62700, 63200),
    ('and', 63200, 63500),
    ('strong.', 63500, 64100),
    ('Flap', 65300, 65700),
    ('your', 65700, 66100),
    ('flippers,', 66100, 66800),
    ('sing', 67000, 67500),
    ('along.', 67500, 68500),
    ('Penguin', 69700, 70400),
    ('facts', 70400, 70800),
    ('are', 70900, 71200),
    ('fun', 71200, 71600),
    ('to', 71600, 71800),
    ('know.', 71800, 72400),
    ('Wave', 73300, 73800),
    ('goodbye', 73800, 74800),
    ('and', 74800, 75200),
    ('off', 75300, 75700),
    ('we', 75700, 76000),
    ('go.', 76000, 76600),
    ('Bye-bye.', 77600, 78400),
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
