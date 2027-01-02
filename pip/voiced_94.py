"""Voiced version of Sing with Pip #94 "Flip My Coat! Get Dressed with Pip!" — re-times song_94 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 80.9 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_94 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 7, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [   # word times from the transcriber, line starts / ends and pauses from the waveform
    ['Flip', 90, 450], ['My', 650, 1000], ['Coat', 1120, 1650], ['Get', 2130, 2370], ['Dressed', 2560, 3040], ['with', 3040, 3540], ['Pip', 3540, 3940], ['Wiggle', 4860, 5400], ['wiggle', 5400, 6000], ['little', 6000, 6500], ['toes', 6500, 7110], ['Scrunch', 7970, 8480], ['the', 8480, 8700], ['sock', 8700, 9000], ['and', 9110, 9250], ['in', 9490, 9700], ['it', 9700, 9800], ['goes', 9800, 10460], ['Pull', 11500, 11700], ['it', 11700, 11820], ['pull', 12030, 12270], ['it', 12270, 12370], ['past', 12540, 13000], ['my', 13000, 13200], ['heel', 13200, 13570], ['Soft', 14140, 14580], ['and', 14700, 14900], ['cozy', 14900, 15690], ['feel', 16030, 16300], ['feel', 16300, 16600], ['feel', 16600, 17140], ['Lay', 17960, 18300], ['my', 18300, 18600], ['coat', 18600, 19000], ['flat', 19350, 19700], ['on', 19700, 19800], ['the', 19800, 20000], ['ground', 20000, 20490], ['Hood', 21420, 21800], ['by', 21800, 22000], ['toes', 22000, 22610], ['the', 22740, 22900], ['wrong', 22900, 23200], ['way', 23200, 23400], ['round', 23400, 24060], ['Arms', 24940, 25400], ['in', 25400, 25700], ['sleeves', 25700, 26200], ['now', 26200, 26400], ['lift', 26400, 26630], ['up', 26810, 27070], ['high', 27100, 27690], ['Flip', 28560, 28770], ['it', 28950, 29180], ['over', 29200, 29610], ['watch', 29770, 30080], ['it', 30080, 30180], ['fly', 30400, 30870], ['Hold', 31690, 32000], ['the', 32000, 32100], ['bottom', 32100, 32640], ['click', 32830, 33030], ['it', 33150, 33400], ['in', 33400, 33760], ['Zip', 33790, 34260], ['it', 34340, 34560], ['up', 34800, 35030], ['up', 35680, 35800], ['to', 35920, 36200], ['my', 36200, 36500], ['chin', 36500, 37080], ['If', 39300, 39550], ['it', 39760, 40080], ['sticks', 40080, 40710], ['I', 40860, 40960], ['take', 41110, 41500], ['my', 41500, 41900], ['time', 41900, 42520], ['Try', 44510, 45100], ['again', 45100, 45980], ['and', 46270, 46460], ['up', 46610, 46720], ['we', 46910, 47200], ['climb', 47200, 47990], ['Half', 50010, 50310], ['a', 50540, 50780], ['heart', 50920, 51360], ['is', 51640, 51800], ['in', 51920, 52230], ['each', 52360, 52780], ['shoe', 52800, 53190], ['Match', 55230, 55800], ['the', 55800, 56100], ['halves', 56100, 56690], ['one', 56940, 57400], ['heart', 57400, 57800], ['from', 57800, 58100], ['two', 58100, 58620], ['Push', 60670, 61060], ['my', 61060, 61390], ['foot', 61600, 61750], ['in', 62040, 62400], ['heel', 62700, 63100], ['goes', 63100, 63600], ['down', 63600, 64180], ['Stick', 65960, 66460], ['the', 66600, 66800], ['strap', 66800, 67340], ['now', 67650, 67990], ['stomp', 68120, 68400], ['around', 68400, 69130], ['Socks', 70710, 71270], ['coat', 71450, 71780], ['zip', 71800, 72150], ['and', 72310, 72580], ['shoes', 72600, 73150], ["I'm", 73160, 73370], ['done', 73490, 74000], ['I', 75920, 76100], ['can', 76100, 76400], ['do', 76400, 76650], ['it', 76650, 76780], ['out', 77200, 77430], ['we', 77550, 77880], ['run', 77900, 78470], ['Bye', 80060, 80420], ['bye', 80420, 80840],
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
