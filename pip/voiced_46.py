"""Voiced version of Sing with Pip #46 "Library Day with Pip!" — re-times song_46 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 68.96 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 124 tokens matched first time: "Library" (3 syllables) and "Bye-bye" came back as ONE token each (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Books, the card beep, the calendar and the STORY PATH all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_46 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Library', 0, 1000),
    ('day', 1000, 1400),
    ('with', 1400, 1800),
    ('Pip.', 1800, 2400),
    ('Off', 4600, 5000),
    ('we', 5000, 5200),
    ('go', 5200, 5600),
    ('to', 5600, 5900),
    ('town', 5900, 6400),
    ('today.', 6400, 7100),
    ('Library', 7400, 8400),
    ('is', 8400, 8600),
    ('on', 8600, 9000),
    ('the', 9000, 9100),
    ('way.', 9100, 9600),
    ('Hush,', 11200, 11800),
    ('we', 12100, 12300),
    ('use', 12300, 12700),
    ('a', 12700, 12800),
    ('quiet', 12800, 13600),
    ('voice.', 13600, 14300),
    ('Little', 14700, 15200),
    ('whispers,', 15200, 16100),
    ("that's", 16300, 16700),
    ('our', 16700, 17000),
    ('choice.', 17000, 17700),
    ('Rows', 19200, 19800),
    ('and', 19800, 20100),
    ('rows', 20100, 20600),
    ('of', 20600, 20800),
    ('books', 20800, 21200),
    ('to', 21200, 21400),
    ('see.', 21400, 21800),
    ('Bunny', 22300, 22800),
    ('picks', 22800, 23200),
    ('a', 23200, 23300),
    ('book', 23300, 23700),
    ('for', 23700, 23900),
    ('me.', 23900, 24400),
    ('Pip', 25500, 25900),
    ('picks', 25900, 26300),
    ('one', 26300, 26700),
    ('with', 26700, 27000),
    ('stars', 27000, 27700),
    ('that', 27700, 28000),
    ('shine.', 28000, 28700),
    ('One', 29000, 29300),
    ('for', 29300, 29500),
    ('you', 29500, 30000),
    ('and', 30200, 30500),
    ('one', 30500, 30900),
    ("that's", 30900, 31200),
    ('mine.', 31200, 31800),
    ("Here's", 33200, 33600),
    ('the', 33600, 33800),
    ('desk.', 33800, 34400),
    ('We', 34500, 34700),
    ('stand', 34700, 35200),
    ('in', 35200, 35400),
    ('line.', 35400, 35900),
    ('Wait', 36200, 36600),
    ('our', 36600, 36800),
    ('turn.', 36800, 37300),
    ("We're", 37500, 37800),
    ('doing', 37800, 38400),
    ('fine.', 38400, 39100),
    ('Beep.', 40000, 40400),
    ('The', 40400, 40600),
    ('card', 40600, 41100),
    ('says', 41100, 41600),
    ('books', 41600, 42000),
    ('can', 42000, 42400),
    ('go', 42400, 42800),
    ('back', 43500, 43900),
    ('in', 43900, 44300),
    ('two', 44300, 44800),
    ('weeks.', 44800, 45500),
    ('Now', 45600, 46000),
    ('we', 46000, 46200),
    ('know.', 46200, 46700),
    ('Home', 48000, 48400),
    ('we', 48400, 48600),
    ('go', 48600, 49100),
    ('and', 49100, 49400),
    ('snuggle', 49400, 50100),
    ('tight.', 50100, 50800),
    ('Chick', 51200, 51600),
    ('comes', 51600, 52100),
    ('too.', 52100, 52600),
    ("It's", 52800, 53100),
    ('story', 53100, 53600),
    ('night.', 53600, 54200),
    ('Gentle', 55100, 55600),
    ('hands', 55600, 56200),
    ('turn', 56200, 56600),
    ('every', 56700, 57200),
    ('page.', 57200, 57900),
    ('Books', 58400, 58800),
    ('are', 58800, 59000),
    ('fun', 59000, 59600),
    ('at', 59700, 60000),
    ('every', 60000, 60600),
    ('age.', 60600, 61200),
    ('Library,', 62000, 62900),
    ('hooray,', 62900, 63600),
    ('hooray.', 63600, 64400),
    ("Let's", 64800, 65200),
    ('go', 65200, 65400),
    ('back', 65400, 65900),
    ('another', 66000, 66600),
    ('day.', 66600, 67100),
    ('Bye-bye.', 67900, 68600),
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
