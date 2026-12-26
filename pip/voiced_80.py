"""Voiced version of Sing with Pip #80 "Big Box Boat! Pretend with Pip!" — re-times song_80 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 81.2 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_80 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("big", 0, 400), ("box", 600, 1100), ("boat", 1100, 1800), ("Pretend", 2000, 2800), ("with", 2800, 3000), ("Pip", 3000, 3500), ("Big", 5500, 6000),
    ("brown", 6000, 6500), ("box", 6500, 7100), ("is", 7100, 7400), ("by", 7400, 7900), ("the", 7900, 8000), ("door", 8000, 8500), ("Empty", 9800, 10300),
    ("now", 10300, 10800), ("but", 10900, 11200), ("look", 11200, 11600), ("once", 11600, 12000), ("more", 12000, 12300), ("Hop", 13600, 13900), ("inside", 13900, 14500),
    ("and", 14500, 14700), ("grab", 14700, 15100), ("an", 15100, 15200), ("oar", 15200, 15600), ("Now", 16800, 17200), ("a", 17200, 17300), ("boat", 17300, 17600),
    ("sails", 17600, 18000), ("round", 18000, 18300), ("the", 18300, 18400), ("floor", 18400, 18900), ("Tip", 20400, 20700), ("the", 20700, 20900), ("box", 20900, 21300),
    ("and", 21300, 21500), ("stand", 21500, 21800), ("it", 21800, 22000), ("tall", 22000, 22400), ("Paint", 23700, 24000), ("some", 24000, 24200), ("bricks", 24200, 24600),
    ("upon", 24600, 25000), ("the", 25000, 25100), ("wall", 25100, 25500), ("Lift", 27200, 27500), ("the", 27500, 27600), ("flap", 27600, 28000), ("and", 28000, 28300),
    ("peep", 28300, 28600), ("right", 28600, 29000), ("through", 29000, 29300), ("King", 31000, 31200), ("Pip's", 31200, 31600), ("castle", 31600, 32200), ("queen", 32200, 32500),
    ("chick", 32500, 33000), ("too", 33000, 33420), ("Paper", 33500, 34100), ("plates", 34100, 34700), ("go", 34700, 35000), ("round", 35000, 35800), ("and", 35800, 36000),
    ("round", 36000, 36600), ("Four", 38700, 39100), ("big", 39100, 39600), ("wheels", 39600, 40200), ("to", 40200, 40400), ("hug", 40400, 41000), ("the", 41000, 41100),
    ("ground", 41100, 41900), ("Ready", 43900, 44400), ("steady", 44500, 45200), ("off", 45400, 45800), ("we", 45900, 46000), ("go", 46000, 46500), ("Beep", 48300, 48700),
    ("beep", 48700, 49200), ("bunny", 49200, 49600), ("fast", 50100, 50800), ("then", 50900, 51000), ("slow", 51000, 51600), ("Box", 53550, 54000), ("on", 54000, 54300),
    ("top", 54300, 54800), ("and", 54900, 55200), ("box", 55200, 55700), ("below", 55700, 56300), ("Buttons", 58150, 58700), ("blink", 58700, 59200), ("and", 59200, 59500),
    ("lights", 59500, 60000), ("all", 60100, 60500), ("glow", 60500, 61100), ("Robot", 63100, 63700), ("Pip", 63700, 64100), ("can", 64100, 64300), ("stomp", 64300, 64900),
    ("and", 64900, 65100), ("say", 65100, 65600), ("Beep", 67400, 67700), ("boop", 67700, 68100), ("will", 68400, 68600), ("you", 68600, 68800), ("come", 68800, 69100),
    ("and", 69100, 69300), ("play", 69300, 69600), ("One", 71800, 72300), ("old", 72300, 72600), ("box", 72600, 73100), ("and", 73200, 73400), ("friends", 73400, 73900),
    ("like", 73900, 74200), ("you", 74200, 74500), ("Think", 76520, 76700), ("of", 76700, 77000), ("all", 77000, 77400), ("that", 77400, 77700), ("we", 77700, 77900),
    ("can", 77900, 78200), ("do", 78200, 78700), ("Bye", 80500, 80700), ("bye", 80700, 81200),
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
