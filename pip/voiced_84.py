"""Voiced version of Sing with Pip #84 "Pack My Bag! School Day with Pip!" — re-times song_84 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 84.9 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_84 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 7, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # "rows / Put" boundary set from the waveform
    ('Pack', 0, 400), ('my', 400, 900), ('bag', 900, 1500), ('School', 1720, 2300), ('day', 2300, 2800), ('with', 2800, 3200), ('Pip', 3200, 3580),
    ('Open', 5470, 6200), ('up', 6200, 6600), ('my', 6660, 6900), ('big', 6900, 7400), ('red', 7400, 7900), ('bag', 7900, 8470),
    ("Here's", 10010, 10400), ('my', 10400, 10700), ('name', 10700, 11220), ("It's", 11450, 11800), ('on', 11800, 12100), ('the', 12100, 12300), ('tag', 12300, 12860),
    ('In', 14270, 14600), ('goes', 14600, 15000), ('lunch', 15000, 15640), ('a', 15800, 15900), ('snack', 15900, 16600), ('for', 16600, 16800), ('me', 16800, 17270),
    ('Crunchy', 18260, 18800), ('carrots', 18800, 19550), ('one', 19700, 20160), ('two', 20340, 20800), ('three', 21030, 21460),
    ('Water', 22780, 23300), ('bottle', 23300, 23950), ('glug', 24140, 24520), ('glug', 24710, 25020), ('glug', 25220, 25680),
    ('For', 26980, 27300), ('my', 27300, 27600), ('nap', 27600, 28050), ('a', 28300, 28400), ('blanket', 28400, 29200), ('snug', 29200, 29850),
    ('Story', 31260, 32000), ('book', 32000, 32420), ('with', 32600, 32800), ('pages', 32800, 33600), ('bright', 33600, 34280),
    ('Zip', 35410, 35750), ('zip', 35900, 36230), ('zip', 36380, 36650), ('I', 37040, 37200), ('shut', 37200, 37600), ('it', 37600, 37800), ('tight', 37860, 38400),
    ('Left', 39680, 40200), ('shoe', 40200, 40570), ('right', 40740, 41100), ('shoe', 41100, 41520), ('wiggle', 41740, 42200), ('toes', 42200, 42890),
    ('Do', 44190, 44400), ('my', 44400, 44700), ('buttons', 44700, 45360), ('up', 45530, 45850), ('in', 45950, 46250), ('rows', 46260, 46790),
    ('Put', 46920, 47280), ('my', 47280, 47600), ('bag', 47680, 48200), ('up', 48220, 48480), ('on', 48500, 48800), ('my', 48800, 49100), ('back', 49100, 49700),
    ('Down', 52130, 52500), ('the', 52500, 52700), ('path', 52700, 53350), ('go', 53400, 53600), ('clack', 53600, 54100), ('clack', 54200, 54620), ('clack', 54740, 55200),
    ("Here's", 57340, 57700), ('my', 57700, 58000), ('school', 58000, 58560), ('I', 58700, 58800), ('hold', 58800, 59200), ('your', 59200, 59400), ('hand', 59400, 59980),
    ('Feeling', 62000, 62400), ('shy', 62400, 62950), ('I', 63220, 63500), ('understand', 63500, 64470),
    ('One', 66430, 66800), ('big', 66800, 67100), ('hug', 67100, 67650), ('and', 67720, 68000), ('off', 68020, 68300), ('I', 68300, 68500), ('go', 68500, 68970),
    ("You'll", 70830, 71100), ('come', 71100, 71400), ('back', 71400, 71800), ('I', 71900, 72000), ('know', 72000, 72400), ('I', 72400, 72600), ('know', 72600, 73050),
    ('Lunch', 74990, 75520), ('book', 75740, 76030), ('bottle', 76380, 76780), ('hug', 77000, 77400), ('and', 77500, 77700), ('cheer', 77700, 78090),
    ('School', 79660, 80100), ('is', 80100, 80400), ('fun', 80490, 80900), ('when', 80900, 81100), ('friends', 81100, 81500), ('are', 81500, 81700), ('here', 81700, 82140),
    ('Bye-bye', 84010, 84800),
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
