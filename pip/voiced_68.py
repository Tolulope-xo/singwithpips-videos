"""Voiced version of Sing with Pip #68 "Road Trip! Buckle Up with Pip!" — re-times song_68 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 76.13 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 6 title + 108 lyric tokens + ONE
"Bye-bye" token (N_BYE=1), all matched first time; "jammies"/"inside"/"into"/"what's"/"bridges"/"every"/"potty" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_68 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Road', 0, 400),
    ('trip.', 400, 1000),
    ('Buckle', 1200, 1800),
    ('up', 1800, 2200),
    ('with', 2200, 2500),
    ('Pip.', 2500, 3000),
    ('Pack', 4100, 4500),
    ('the', 4500, 4600),
    ('bag.', 4600, 5200),
    ("We're", 5200, 5600),
    ('on', 5600, 5800),
    ('our', 5800, 6000),
    ('way.', 6000, 6600),
    ('Socks', 7600, 8200),
    ('and', 8200, 8400),
    ('jammies,', 8400, 9200),
    ('toys', 9300, 9700),
    ('for', 9700, 9900),
    ('play.', 9900, 10500),
    ('Water', 11500, 11900),
    ('bottle,', 11900, 12600),
    ('snacks', 12700, 13200),
    ('inside.', 13200, 13900),
    ('Buckle', 15100, 15600),
    ('up,', 15600, 16000),
    ('enjoy', 16100, 16800),
    ('the', 16800, 17000),
    ('ride.', 17000, 17600),
    ('Climb', 18600, 19100),
    ('into', 19100, 19700),
    ('my', 19700, 19900),
    ('car', 19900, 20300),
    ('seat', 20300, 20700),
    ('snug.', 20700, 21400),
    ('Click.', 22400, 22900),
    ('The', 23300, 23400),
    ('straps', 23400, 24100),
    ('give', 24100, 24300),
    ('me', 24300, 24600),
    ('a', 24600, 24700),
    ('hug.', 24700, 25200),
    ('Check', 26400, 26700),
    ('it', 26700, 26900),
    ('twice', 26900, 27500),
    ('from', 27500, 27700),
    ('side', 27700, 28100),
    ('to', 28100, 28300),
    ('side.', 28300, 28800),
    ('Buckle', 30000, 30400),
    ('up,', 30400, 31000),
    ('enjoy', 31000, 31600),
    ('the', 31600, 31800),
    ('ride.', 31800, 32400),
    ('Out', 33600, 33900),
    ('the', 33900, 34100),
    ('window,', 34100, 34900),
    ("what's", 35100, 35500),
    ('to', 35500, 35700),
    ('see?', 35700, 36300),
    ('Hills', 37400, 37800),
    ('and', 37800, 38100),
    ('bridges,', 38100, 38900),
    ('a', 39100, 39200),
    ('big', 39200, 39800),
    ('tree.', 39800, 40500),
    ('Count', 40600, 41100),
    ('the', 41100, 41300),
    ('cars', 41300, 42100),
    ('on', 42200, 42600),
    ('every', 42700, 43200),
    ('side.', 43200, 43800),
    ('Buckle', 45500, 46000),
    ('up,', 46000, 46500),
    ('enjoy', 46600, 47200),
    ('the', 47200, 47400),
    ('ride.', 47400, 48000),
    ('Stop', 49500, 50000),
    ('for', 50000, 50200),
    ('potty,', 50200, 50900),
    ('stretch', 51000, 51600),
    ('up', 51600, 51800),
    ('high.', 51800, 52400),
    ('Wave', 53900, 54300),
    ('to', 54300, 54500),
    ('birds', 54500, 55200),
    ('up', 55400, 55600),
    ('in', 55600, 55800),
    ('the', 55800, 55900),
    ('sky.', 55900, 56500),
    ('Here', 58400, 58600),
    ('we', 58600, 58900),
    ('are,', 58900, 59400),
    ('hugs', 59500, 60100),
    ('open', 60100, 60600),
    ('wide.', 60600, 61100),
    ('Thank', 62800, 63200),
    ('you', 63200, 63400),
    ('for', 63400, 63800),
    ('a', 63800, 63900),
    ('happy', 63900, 64600),
    ('ride.', 64600, 65100),
    ('Pack', 66700, 67000),
    ('it,', 67000, 67400),
    ('click', 67500, 67800),
    ('it,', 67800, 68200),
    ('off', 68400, 68700),
    ('we', 68700, 68900),
    ('go.', 68900, 69300),
    ('Safe', 70800, 71300),
    ('and', 71300, 71600),
    ('happy,', 71600, 72200),
    ('nice', 72500, 73000),
    ('and', 73000, 73200),
    ('slow.', 73200, 73700),
    ('Bye-bye.', 75500, 76100),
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
