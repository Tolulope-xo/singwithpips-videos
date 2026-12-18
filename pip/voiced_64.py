"""Voiced version of Sing with Pip #64 "Good Manners at Granny's!" — re-times song_64 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 79.79 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 4 title + 110 lyric tokens + ONE
"Bye-bye" token (N_BYE=1), all matched first time; "grannies" for "Granny's" (timing fine), "footsteps"/"Huggy"/"upon"/
"jollof"/"passes"/"tidy"/"goodbye"/"inside"/"It's" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_64 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('good', 100, 200),
    ('manners', 200, 1000),
    ('at', 1100, 1400),
    ('grannies.', 1400, 2200),
    ('Knock,', 4600, 5300),
    ('knock,', 5300, 5800),
    ('knock', 5900, 6600),
    ('on', 6800, 7200),
    ('grannies', 7200, 7900),
    ('door.', 7900, 8400),
    ('Hear', 10300, 10800),
    ('her', 10800, 11200),
    ('footsteps', 11200, 12300),
    ('on', 12400, 12800),
    ('the', 12800, 12900),
    ('floor.', 12900, 13600),
    ('Smile', 15100, 15800),
    ('and', 15800, 16200),
    ('say', 16200, 16700),
    ('a', 16700, 16900),
    ('big', 16900, 17600),
    ('hello.', 17600, 18500),
    ('Huggy', 20000, 20500),
    ('hug', 20600, 21200),
    ('from', 21300, 21600),
    ('head', 21600, 22200),
    ('to', 22200, 22400),
    ('toe.', 22400, 23100),
    ('Wipe', 24700, 25200),
    ('your', 25200, 25600),
    ('feet', 25600, 26200),
    ('upon', 26300, 27000),
    ('the', 27000, 27200),
    ('mat.', 27200, 27900),
    ('Hang', 29300, 29800),
    ('your', 29800, 30100),
    ('scarf', 30100, 30800),
    ('and', 30900, 31300),
    ('hang', 31300, 31800),
    ('your', 31800, 32200),
    ('hat.', 32200, 32700),
    ('Line', 34300, 34900),
    ('your', 34900, 35200),
    ('shoes', 35200, 35800),
    ('up', 35800, 36200),
    ('side', 36300, 36800),
    ('by', 36800, 37100),
    ('side.', 37100, 37800),
    ("Granny's", 39100, 39800),
    ('house', 39800, 40300),
    ('is', 40300, 40600),
    ('warm', 40600, 41200),
    ('inside.', 41200, 42200),
    ('Granny', 44000, 44600),
    ('made', 44600, 45300),
    ('some', 45300, 45600),
    ('jollof', 45600, 46300),
    ('rice.', 46300, 46900),
    ('Ask', 47000, 47500),
    ('with', 47500, 47700),
    ('please.', 47700, 48500),
    ("It's", 48600, 48900),
    ('always', 48900, 49600),
    ('nice.', 49600, 50300),
    ('When', 51500, 51800),
    ('she', 51800, 52000),
    ('passes', 52000, 52700),
    ('you', 52700, 52900),
    ('the', 52900, 53000),
    ('plate,', 53000, 53600),
    ('say', 54800, 54900),
    ('thank', 54900, 55500),
    ('you.', 55500, 55800),
    ('The', 55900, 56000),
    ('food', 56000, 56400),
    ('is', 56400, 56600),
    ('great.', 56600, 57200),
    ('Help', 58400, 58700),
    ('to', 58700, 58900),
    ('tidy', 58900, 59600),
    ('up', 59600, 59900),
    ('the', 59900, 60000),
    ('toys.', 60000, 60700),
    ('Share', 61900, 62300),
    ('with', 62300, 62600),
    ('all', 62600, 63000),
    ('the', 63000, 63200),
    ('girls', 63200, 63700),
    ('and', 63700, 64000),
    ('boys.', 64000, 64600),
    ('Wave', 65800, 66200),
    ('goodbye', 66200, 66900),
    ('and', 67000, 67200),
    ('blow', 67200, 67600),
    ('a', 67600, 67700),
    ('kiss.', 67700, 68300),
    ('Thank', 69000, 69300),
    ('you', 69300, 69500),
    ('Granny', 69500, 70100),
    ('for', 70200, 70400),
    ('all', 70400, 70700),
    ('this.', 70700, 71300),
    ('Hello,', 72000, 72700),
    ('please', 72800, 73300),
    ('and', 73300, 73600),
    ('thank', 73600, 73900),
    ('you', 73900, 74100),
    ('too.', 74100, 74700),
    ('Good', 75600, 75900),
    ('manners', 75900, 76700),
    ('from', 76900, 77200),
    ('me', 77200, 77600),
    ('to', 77700, 77900),
    ('you.', 77900, 78300),
    ('Bye-bye.', 79000, 79700),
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
