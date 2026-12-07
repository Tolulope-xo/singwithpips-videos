"""Voiced version of Sing with Pip #44 "Who Says That? Farm Sounds with Pip!" — re-times song_44 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 70.65 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 105 lyric tokens matched first time once "Hee haw" (returned as TWO tokens each time) was merged into one
"Hee-haw" token; "Cock-a-doodle-doo" came back as ONE token; "Bye-bye" one token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Sound bubbles, hiding-place shakes, clue peeks, reveals and the FARM FRIENDS strip all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_44 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Farm', 100, 500),
    ('sounds', 500, 1300),
    ('with', 1400, 1900),
    ('Pip.', 1900, 2300),
    ('Oink,', 4600, 5100),
    ('oink,', 5200, 5700),
    ('oink.', 5700, 6100),
    ('Who', 6700, 7200),
    ('can', 7200, 7500),
    ('that', 7500, 7800),
    ('be?', 7800, 8300),
    ("Someone's", 9200, 10000),
    ('hiding.', 10000, 10700),
    ("Let's", 10900, 11300),
    ('go', 11300, 11600),
    ('see.', 11600, 12200),
    ('Curly', 13400, 13900),
    ('tail', 13900, 14500),
    ('and', 14500, 14700),
    ('pinky', 14700, 15200),
    ('snout,', 15200, 15900),
    ("it's", 16100, 16500),
    ('a', 16600, 16700),
    ('piggy.', 16700, 17400),
    ('Come', 17600, 17900),
    ('on', 17900, 18200),
    ('out.', 18200, 18700),
    ('Quack,', 19700, 20300),
    ('quack,', 20300, 20800),
    ('quack.', 20800, 21300),
    ('I', 22100, 22400),
    ('hear', 22500, 22900),
    ('a', 22900, 23000),
    ('sound.', 23000, 23700),
    ('Splishing,', 24300, 25000),
    ('splashing', 25000, 25800),
    ('all', 25900, 26300),
    ('around.', 26300, 27100),
    ('Orange', 28000, 28500),
    ('feet', 28500, 29000),
    ('and', 29000, 29300),
    ('feathers', 29300, 29800),
    ('too.', 29800, 30300),
    ("It's", 30600, 31000),
    ('a', 31100, 31200),
    ('duck.', 31200, 31900),
    ('Hello', 32000, 32400),
    ('to', 32400, 32600),
    ('you.', 32600, 33100),
    ('Cock-a-doodle-doo.', 34300, 35900),
    ("Who's", 36200, 36600),
    ('there?', 36600, 37200),
    ('Singing', 38000, 38600),
    ('loud', 38600, 39200),
    ('up', 39300, 39500),
    ('in', 39500, 39700),
    ('the', 39700, 39900),
    ('air.', 39900, 40500),
    ('Red', 40800, 41300),
    ('comb', 41300, 41900),
    ('on', 42000, 42300),
    ('his', 42300, 42500),
    ('head,', 42500, 43000),
    ('so', 43100, 43500),
    ('bright.', 43500, 44000),
    ("It's", 44500, 44700),
    ('a', 44700, 44800),
    ('rooster,', 44800, 45600),
    ('morning', 45700, 46300),
    ('light.', 46300, 46800),
    ('Hee haw,', 48000, 48700),
    ('hee haw.', 48800, 49600),
    ('What', 49700, 50000),
    ('a', 50000, 50100),
    ('noise.', 50100, 50900),
    ('Loudest', 51600, 52300),
    ('song', 52300, 52800),
    ('for', 52900, 53100),
    ('girls', 53100, 53600),
    ('and', 53600, 53900),
    ('boys.', 53900, 54500),
    ('Long,', 55600, 56100),
    ('long', 56100, 56600),
    ('ears', 56700, 57200),
    ('that', 57200, 57500),
    ('wiggle', 57500, 58000),
    ('so.', 58000, 58500),
    ("It's", 59300, 59500),
    ('a', 59500, 59600),
    ('donkey.', 59600, 60400),
    ('Now', 60600, 60900),
    ('you', 60900, 61000),
    ('know.', 61000, 61500),
    ('Oink,', 62700, 63100),
    ('quack,', 63100, 63700),
    ('cock-a-doodle-doo.', 63700, 64900),
    ('Farm', 66000, 66400),
    ('friends', 66400, 66800),
    ('wave', 66800, 67200),
    ('goodbye', 67200, 67800),
    ('to', 67800, 68000),
    ('you.', 68000, 68400),
    ('Bye-bye.', 69700, 70300),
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
