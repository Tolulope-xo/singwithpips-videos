"""Voiced version of Sing with Pip #85 "Seven Days! Grow a Bean with Pip!" — re-times song_85 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 87.5 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_85 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 7, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # "Shh" and "bright / Two" boundaries set from the waveform
    ('Seven', 20, 900), ('days', 960, 1580), ('grow', 2000, 2400), ('a', 2400, 2600), ('bean', 2600, 3000), ('with', 3000, 3300), ('Pip', 3300, 3760),
    ('Monday', 5780, 6700), ('dig', 6700, 7300), ('a', 7300, 7500), ('little', 7500, 8200), ('bed', 8200, 8620),
    ('Pop', 10230, 10560), ('the', 10620, 10800), ('bean', 10800, 11400), ('in', 11400, 11900), ('sleepyhead', 11960, 12900),
    ('Tuesday', 14390, 15200), ('water', 15200, 15920), ('drip', 16120, 16400), ('drip', 16640, 16920), ('drop', 17140, 17590),
    ('Wait', 18900, 19500), ('and', 19610, 20000), ('wait', 20000, 20620), ('no', 20930, 21200), ('green', 21200, 21800), ('on', 21860, 22100), ('top', 22100, 22720),
    ('Wednesday', 24170, 25200), ('down', 25200, 25700), ('the', 25700, 25900), ('small', 25900, 26700), ('roots', 26700, 27100), ('creep', 27100, 27580),
    ('Shh', 28790, 29280), ('the', 29610, 29780), ('bean', 29880, 30300), ('is', 30300, 30500), ('not', 30500, 31060), ('asleep', 31060, 31640),
    ('Thursday', 33270, 34100), ('look', 34200, 34620), ('a', 34800, 35000), ('tiny', 35000, 35600), ('shoot', 35600, 36200),
    ('Hello', 37600, 38200), ('green', 38200, 38600), ('one', 38600, 39080), ('you', 39250, 39600), ('are', 39600, 39700), ('cute', 39700, 40430),
    ('Friday', 41750, 42560), ('sun', 42750, 43300), ('is', 43300, 43600), ('shining', 43600, 44250), ('bright', 44250, 44960),
    ('Two', 45040, 45500), ('new', 45500, 46000), ('leaves', 46000, 46760), ('stretch', 46850, 47600), ('to', 47600, 47800), ('the', 47800, 48000), ('light', 48000, 48640),
    ('Saturday', 50110, 51100), ('it', 51100, 51460), ('climbs', 51460, 52100), ('up', 52180, 52500), ('tall', 52500, 53180),
    ('Up', 54650, 55060), ('the', 55140, 55300), ('stick', 55300, 55980), ('it', 56140, 56500), ('will', 56500, 56900), ('not', 56900, 57300), ('fall', 57400, 57960),
    ('Sunday', 59450, 60300), ('see', 60430, 60800), ('the', 60800, 61000), ('flowers', 61000, 61800), ('grow', 61800, 62400),
    ('Seven', 63430, 64100), ('days', 64100, 64700), ('all', 64890, 65300), ('in', 65300, 65600), ('a', 65600, 65700), ('row', 65700, 66320),
    ('Beans', 67950, 68500), ('for', 68500, 68700), ('me', 68700, 69240), ('and', 69370, 69700), ('beans', 69700, 70300), ('for', 70300, 70500), ('you', 70500, 71060),
    ('Plant', 72310, 72800), ('one', 72800, 73100), ('more', 73100, 73700), ('and', 73760, 74100), ('watch', 74100, 74500), ('it', 74500, 74800), ('too', 74800, 75320),
    ('Monday', 76800, 77660), ('Tuesday', 77790, 78620), ('Wednesday', 78770, 79600), ('grow', 79680, 80400),
    ('Thursday', 81730, 82540), ('Friday', 82710, 83440), ('weekend', 83550, 84400), ('whoa', 84530, 85330),
    ('Bye-bye', 86850, 87520),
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
