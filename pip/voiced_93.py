"""Voiced version of Sing with Pip #93 "One Hundred Penguins! Count with Pip!" — re-times song_93 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 90.7 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_93 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # word times from the transcriber (digits split into words by hand), line starts / ends from the waveform
    ['One', 160, 540], ['hundred', 560, 1400], ['penguins', 1400, 2280], ['count', 2480, 2950], ['with', 3000, 3330], ['pip', 3620, 4030], ['Ten', 6010, 6500], ['small', 6500, 7100], ['penguins', 7100, 7820], ['waddle', 8030, 8700], ['in', 8750, 9140], ['Ten', 11030, 11500], ['more', 11500, 12000], ['slide', 12000, 12500], ['in', 12500, 12860], ['spin', 13070, 13650], ['spin', 13650, 14200], ['spin', 14200, 14770], ['Twenty', 16570, 17200], ['penguins', 17200, 17900], ['wave', 17900, 18400], ['hello', 18400, 19110], ['Thirty', 21030, 21620], ['ten', 21870, 22350], ['pop', 22350, 22720], ['from', 23000, 23300], ['the', 23300, 23420], ['snow', 23420, 23940], ['Splash', 25830, 26640], ['ten', 26990, 27400], ['more', 27400, 28000], ['jump', 28000, 28380], ['from', 28590, 28800], ['the', 28800, 29000], ['sea', 29000, 29510], ['Forty', 31510, 31900], ['penguins', 31900, 32700], ['drip', 32700, 33020], ['on', 33190, 33600], ['me', 33600, 34150], ['Fifty', 36150, 36800], ['ten', 37030, 37500], ['ride', 37500, 37800], ['on', 37800, 38100], ['a', 38100, 38220], ['whale', 38220, 38840], ['Sixty', 40710, 41570], ['ten', 41810, 42200], ['slide', 42200, 42600], ['down', 42600, 43000], ['its', 43000, 43200], ['tail', 43200, 43850], ['Ten', 45950, 46500], ['float', 46580, 46840], ['down', 47030, 47500], ['in', 47500, 47900], ['parachutes', 47900, 49070], ['Seventy', 50790, 51500], ['in', 51500, 51700], ['shiny', 51700, 52300], ['boots', 52300, 52850], ['Eighty', 52930, 53580], ['ten', 53870, 54300], ['come', 54300, 54800], ['tap', 54800, 55100], ['tap', 55330, 55560], ['tap', 55790, 56100], ['Ninety', 57590, 58400], ['ten', 58710, 59100], ['more', 59100, 59580], ['clap', 59810, 60100], ['clap', 60270, 60650], ['clap', 60650, 61050], ['Ten', 62590, 63000], ['more', 63000, 63500], ['hug', 63500, 63800], ['in', 63800, 64150], ['count', 64390, 64700], ['with', 64700, 64900], ['me', 64900, 65430], ['Ten', 66770, 67250], ['twenty', 67610, 68230], ['thirty', 68690, 69150], ['forty', 69650, 70230], ['Fifty', 71710, 72230], ['sixty', 72490, 73170], ['seventy', 73430, 74270], ['Eighty', 75850, 76430], ['ninety', 76670, 77330], ['one', 77610, 77960], ['hundred', 77960, 79090], ['One', 80850, 81150], ['hundred', 81150, 81800], ['friends', 81800, 82400], ['sing', 82400, 82800], ['with', 82800, 83080], ['pip', 83080, 83510], ['Big', 84910, 85230], ['big', 85390, 85610], ['group', 85810, 86100], ['hug', 86370, 86810], ['flip', 87190, 87370], ['flap', 87650, 87870], ['flip', 88190, 88390], ['Bye', 89970, 90180], ['bye', 90180, 90610],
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
