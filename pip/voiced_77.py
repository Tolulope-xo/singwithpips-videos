"""Voiced version of Sing with Pip #77 "Dino Eggs! Count with Pip!" — re-times song_77 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 84.3 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_77 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Dino', 200, 900),
    ('eggs', 900, 1600),
    ('count', 1700, 2300),
    ('with', 2300, 2700),
    ('Pip', 2700, 3200),
    ('Ten', 5100, 5500),
    ('big', 5500, 6000),
    ('eggs', 6100, 6600),
    ('all', 6600, 7000),
    ('warm', 7000, 7500),
    ('and', 7500, 7800),
    ('snug', 7800, 8400),
    ('Give', 9600, 10000),
    ('the', 10000, 10100),
    ('nest', 10100, 10700),
    ('a', 10700, 10900),
    ('gentle', 10900, 11700),
    ('hug', 11700, 12400),
    ('Crack', 14200, 14700),
    ('goes', 14700, 15000),
    ('one', 15000, 15600),
    ('and', 15600, 16000),
    ('crack', 16000, 16500),
    ('goes', 16500, 16900),
    ('two', 16900, 17200),
    ('Baby', 18900, 19300),
    ('dinos', 19300, 20200),
    ('peekaboo', 20300, 21200),
    ('Three', 22900, 23300),
    ('has', 23300, 23600),
    ('spikes', 23600, 24300),
    ('along', 24300, 25000),
    ('its', 25000, 25200),
    ('back', 25200, 25700),
    ('Four', 27400, 27700),
    ('goes', 27700, 28200),
    ('wobble', 28200, 28800),
    ('wobble', 28800, 29200),
    ('crack', 29200, 29800),
    ('Five', 31700, 32080),
    ('can', 32130, 32400),
    ('stomp', 32400, 33000),
    ('and', 33000, 33200),
    ('shake', 33200, 33700),
    ('the', 33700, 33900),
    ('ground', 33900, 34500),
    ('Number', 36200, 36600),
    ('six', 36600, 37000),
    ('spins', 37000, 37500),
    ('round', 37500, 38000),
    ('and', 38000, 38260),
    ('round', 38260, 38640),
    ('Seven', 38780, 39600),
    ('has', 39600, 39900),
    ('a', 39900, 40000),
    ('neck', 40000, 40600),
    ('so', 40700, 41300),
    ('tall', 41300, 42100),
    ('Eight', 43500, 44000),
    ('is', 44000, 44300),
    ('tiny', 44300, 45100),
    ('eight', 45200, 45500),
    ('is', 45600, 45800),
    ('small', 45800, 46500),
    ('Nine', 47900, 48400),
    ('has', 48400, 48800),
    ('wings', 48800, 49400),
    ('to', 49400, 49600),
    ('flap', 49600, 50400),
    ('and', 50400, 50700),
    ('fly', 50700, 51400),
    ('Up', 52900, 53200),
    ('above', 53200, 53800),
    ('us', 53800, 54100),
    ('in', 54200, 54500),
    ('the', 54500, 54600),
    ('sky', 54600, 55400),
    ('One', 57000, 57400),
    ('more', 57400, 57800),
    ('egg', 57900, 58200),
    ('is', 58200, 58400),
    ('still', 58400, 58800),
    ('asleep', 58800, 59500),
    ('Tiptoe', 60900, 61500),
    ('close', 61500, 62200),
    ('and', 62200, 62400),
    ('take', 62400, 62750),
    ('a', 62750, 62800),
    ('peep', 62800, 63300),
    ('Crack', 64800, 65400),
    ('Here', 65500, 65700),
    ('comes', 65700, 66200),
    ('our', 66200, 66600),
    ('number', 66600, 67000),
    ('ten', 67000, 67700),
    ('Now', 69000, 69500),
    ("let's", 69500, 69800),
    ('count', 69800, 70200),
    ('them', 70200, 70500),
    ('all', 70500, 71100),
    ('again', 71100, 71900),
    ('Ten', 73200, 73700),
    ('small', 73700, 74100),
    ('dinos', 74100, 74800),
    ('stomp', 75000, 75500),
    ('with', 75500, 75700),
    ('me', 75700, 76200),
    ('Stomp', 77600, 78200),
    ('stomp', 78200, 78850),
    ('roar', 78900, 79850),
    ('One', 80150, 80700),
    ('two', 80800, 81200),
    ('and', 81200, 81400),
    ('three', 81400, 82000),
    ('Bye', 83400, 83700),
    ('bye', 83700, 84300),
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
    assert all(S._key(w) == S._key(r[0]) for (w, _), r in zip(L['words'], RAW[wi - n:wi])), L['words']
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
