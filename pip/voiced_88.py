"""Voiced version of Sing with Pip #88 "Going Up! Count to 20 with Pip!" — re-times song_88 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 83.8 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_88 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # line starts / ends and the top / Seventeen gap from the waveform; numbers came back as digits
    ('going', 0, 400), ('up', 400, 900), ('Count', 1200, 1800), ('with', 1800, 2200), ('Pip', 2200, 2600), ('In', 3900, 4300), ('the', 4300, 4600),
    ('lift', 4600, 5200), ('the', 5200, 5400), ('doors', 5400, 5900), ('go', 5900, 6200), ('ding', 6200, 7060), ('eleven', 8450, 9100), ('frogs', 9100, 9800),
    ('start', 9800, 10200), ('to', 10200, 10400), ('sing', 10400, 11070), ('twelve', 12400, 13000), ('warm', 13000, 13400), ('pies', 13400, 14100), ('up', 14200, 14600),
    ('on', 14600, 14800), ('a', 14800, 14900), ('tray', 14900, 15400), ('thirteen', 16630, 17400), ('socks', 17400, 18000), ('all', 18000, 18300), ('dance', 18300, 18800),
    ('and', 18800, 19100), ('play', 19100, 19550), ('Up', 21050, 21400), ('we', 21400, 21700), ('go', 21700, 22300), ('the', 22400, 22600), ('buttons', 22600, 23300),
    ('glow', 23300, 23750), ('fourteen', 25080, 25700), ('snails', 25700, 26400), ('all', 26500, 26900), ('in', 26900, 27100), ('a', 27100, 27200), ('row', 27200, 27640),
    ('fifteen', 29090, 29700), ('fish', 29700, 30300), ('swim', 30300, 30700), ('round', 30700, 31300), ('and', 31300, 31500), ('round', 31500, 32100), ('sixteen', 33310, 34100),
    ('drums', 34100, 34700), ('a', 34800, 35000), ('boom', 35000, 35500), ('boom', 35500, 35800), ('sound', 35800, 36560), ('Higher', 37870, 38400), ('still', 38400, 39000),
    ("we're", 39200, 39400), ('near', 39400, 39800), ('the', 39800, 40000), ('top', 40000, 40370), ('seventeen', 40800, 41900), ('balls', 41900, 42700), ('bounce', 43000, 43500),
    ('and', 43600, 44000), ('hop', 44000, 44500), ('eighteen', 46400, 47300), ('bees', 47300, 47900), ('buzz', 48300, 48700), ('by', 48700, 48900), ('the', 48900, 49100),
    ('door', 49100, 49640), ('nineteen', 51585, 52500), ('stars', 52500, 53200), ('and', 53400, 53700), ('just', 53700, 54300), ('one', 54300, 54700), ('more', 54700, 55240),
    ('twenty', 56970, 57800), ('twenty', 57800, 58700), ('here', 58900, 59200), ('we', 59200, 59400), ('are', 59400, 59900), ('On', 61610, 61900), ('the', 61900, 62100),
    ('roof', 62100, 62700), ('we', 62800, 63000), ('see', 63000, 63300), ('so', 63300, 64000), ('far', 64000, 64640), ('twenty', 66400, 67000), ('paper', 67000, 67600),
    ('planes', 67600, 68300), ('fly', 68400, 68800), ('by', 68800, 69350), ('Count', 70960, 71300), ('them', 71300, 71700), ('as', 71700, 72000), ('they', 72000, 72200),
    ('zoom', 72200, 72800), ('up', 72900, 73200), ('high', 73200, 73640), ('eleven', 75290, 76000), ('to', 76000, 76200), ('twenty', 76200, 77000), ('yay', 77200, 77830),
    ('Count', 79270, 79700), ('with', 79700, 79900), ('Pip', 79900, 80300), ('again', 80300, 80800), ('today', 80800, 81300), ('Bye', 83140, 83300), ('bye', 83300, 83760),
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
