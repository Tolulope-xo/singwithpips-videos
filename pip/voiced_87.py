"""Voiced version of Sing with Pip #87 "Alphabet Soup! Cook with Pip!" — re-times song_87 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 90.7 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_87 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # letter starts and "Twenty / six" set from the waveform
    ('Alphabet', 0, 860), ('Soup', 900, 1360), ('Cook', 1700, 1920), ('with', 1990, 2300), ('Pip', 2480, 2780),
    ('A', 4380, 4790), ('B', 4950, 5290), ('C', 5330, 5890), ('D', 6030, 6400), ('E', 6600, 6940), ('F', 7170, 7400), ('G', 7650, 8080),
    ('Drop', 9950, 10230), ('them', 10330, 10500), ('in', 10570, 10780), ('the', 10800, 10980), ('pot', 11050, 11410), ('with', 11500, 11690), ('me', 11710, 12310),
    ('Apple', 13850, 14330), ('ball', 14370, 14690), ('and', 14700, 14900), ('cat', 14980, 15300), ('and', 15430, 15680), ('duck', 15760, 16100),
    ('Stir', 17450, 17880), ('them', 17890, 18180), ('round', 18200, 18600), ('and', 18630, 18880), ('wish', 18900, 19200), ('them', 19220, 19460), ('luck', 19480, 19830),
    ('H', 21410, 21800), ('I', 21950, 22380), ('J', 22450, 22810), ('K', 22940, 23350), ('L', 23540, 23860), ('M', 24040, 24370), ('N', 24540, 24970),
    ('Blow', 26440, 26750), ('it', 26760, 26920), ('cool', 27050, 27350), ('it', 27360, 27520), ('count', 27650, 27950), ('to', 28040, 28190), ('ten', 28230, 28740),
    ('Hat', 30310, 30590), ('and', 30820, 31150), ('jelly', 31230, 31770), ('kite', 32010, 32400), ('and', 32510, 32780), ('moon', 32800, 33290),
    ('Fish', 34540, 34810), ('them', 34870, 35090), ('out', 35100, 35320), ('with', 35380, 35540), ('one', 35560, 36040), ('big', 36110, 36400), ('spoon', 36420, 37130),
    ('O', 38650, 38990), ('P', 39140, 39460), ('Q', 39640, 40020), ('R', 40200, 40550), ('S', 40710, 41030), ('T', 41210, 41540), ('U', 41700, 42120),
    ('Can', 43440, 43700), ('you', 43710, 43990), ('see', 44000, 44300), ('them', 44310, 44620), ('I', 44870, 45070), ('can', 45120, 45490), ('too', 45500, 45935),
    ('Owl', 45965, 46600), ('and', 46690, 47100), ('penguin', 47190, 47940), ('queen', 48160, 48790), ('and', 48960, 49480), ('sun', 49500, 49970),
    ('Slurp', 52090, 52680), ('the', 52920, 53090), ('letters', 53100, 53800), ('yum', 53980, 54680), ('yum', 54700, 55290), ('yum', 55300, 55740),
    ('V', 57920, 58420), ('W', 58900, 59560), ('X', 59890, 60320), ('Y', 60480, 60980), ('Z', 61000, 61520),
    ('All', 63850, 64240), ('the', 64260, 64390), ('letters', 64400, 65120), ('you', 65290, 65760), ('and', 65920, 66340), ('me', 66370, 66800),
    ('Van', 69000, 69590), ('and', 69710, 70090), ('wagon', 70100, 70770), ('yak', 70950, 71440), ('and', 71660, 72030), ('zoo', 72120, 72580),
    ('A', 74790, 75150), ('to', 75250, 75490), ('Z', 75500, 75940), ('and', 76140, 76490), ('we', 76500, 76870), ('are', 77040, 77350), ('through', 77480, 77930),
    ('Twenty', 79980, 80390), ('six', 80410, 81000), ('we', 81050, 81320), ('know', 81330, 81890), ('them', 81900, 82140), ('all', 82300, 82860),
    ('Big', 84520, 84860), ('and', 84980, 85290), ('little', 85300, 85830), ('short', 86110, 86530), ('and', 86880, 87090), ('tall', 87100, 87620),
    ('Bye', 90000, 90110), ('bye', 90120, 90700),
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
    assert all(S._key(w).replace("'", '') == S._key(r[0]).replace("'", '') for (w, _), r in zip(L['words'], RAW[wi - n:wi])), L['words']
    pieces, times, length = compress(ws)
    place = L["bar"] * BAR + 0.04
    room = L["span"] * BAR
    fit = FIT if length / (FIT * room) <= 1.15 else FIT_MAX
    f = max(1.0, length / (fit * room))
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
