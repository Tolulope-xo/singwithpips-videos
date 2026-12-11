"""Voiced version of Sing with Pip #51 "Ice Skating with Pip!" — re-times song_51 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 66.69 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 115 tokens matched first time; "Ice-skating",
"Grandpa", "Falling's" (-> "Fallings"), "I'll" one token each, "Bye-bye" ONE token (N_BYE=1). Each line: in-line gaps
trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_51 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 3, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Ice-skating', 0, 1200),
    ('with', 1200, 1400),
    ('Pip.', 1400, 2000),
    ('Boots', 3200, 3800),
    ('and', 3800, 4200),
    ('laces,', 4200, 5000),
    ('pull', 5200, 5400),
    ('them', 5400, 5700),
    ('tight.', 5700, 6600),
    ('Helmet', 6900, 7500),
    ('on,', 7500, 8000),
    ('it', 8100, 8400),
    ('fits', 8400, 8800),
    ('just', 8900, 9400),
    ('right.', 9400, 9900),
    ('Grandpa', 10600, 11200),
    ('holds', 11200, 11600),
    ('my', 11600, 11800),
    ('flipper', 11800, 12400),
    ('near.', 12400, 12900),
    ('Off', 13300, 13700),
    ('we', 13700, 13800),
    ('go,', 13800, 14300),
    ('the', 14400, 14600),
    ('rink', 14600, 15000),
    ('is', 15000, 15300),
    ('clear.', 15300, 15800),
    ('Wibble,', 16900, 17500),
    ('wobble', 17500, 18200),
    ('on', 18300, 18600),
    ('my', 18600, 18800),
    ('feet.', 18800, 19400),
    ('Oops,', 19700, 20200),
    ('I', 20400, 20600),
    ('tumble,', 20600, 21300),
    ('bump', 21700, 22000),
    ('my', 22000, 22300),
    ('seat.', 22300, 22800),
    ('Up', 23500, 23800),
    ('again,', 23800, 24300),
    ("I'll", 24400, 24600),
    ('try', 24600, 25100),
    ('once', 25100, 25500),
    ('more.', 25500, 26000),
    ('Fallings', 26400, 27000),
    ('how', 27000, 27300),
    ('we', 27300, 27600),
    ('learn', 27600, 28200),
    ('for', 28300, 28400),
    ('sure.', 28400, 29000),
    ('Push', 29100, 29600),
    ('and', 29600, 29900),
    ('glide,', 29900, 30700),
    ('then', 30700, 31000),
    ('push', 31000, 31600),
    ('again.', 31700, 32500),
    ('Bunny', 33100, 33700),
    ('skates', 33700, 34400),
    ('with', 34400, 34700),
    ('me.', 34700, 35200),
    ('My', 35400, 35800),
    ('friend,', 35800, 36400),
    ('holding', 37000, 37700),
    ('paws', 37700, 38400),
    ('we', 38400, 38700),
    ('go', 38700, 39200),
    ('around.', 39200, 40200),
    ('Swishy,', 40400, 41200),
    ('swooshy,', 41300, 42100),
    ('icy', 42300, 42800),
    ('sound.', 42800, 43600),
    ('Little', 44200, 44900),
    ('chick', 44900, 45500),
    ('goes', 45500, 45900),
    ('spin,', 45900, 46400),
    ('spin,', 46400, 47000),
    ('spin.', 47000, 47700),
    ('Flippers', 48200, 48800),
    ('wide,', 48800, 49400),
    ('I', 49500, 49700),
    ('lift', 49700, 50100),
    ('my', 50100, 50400),
    ('chin.', 50400, 51000),
    ('Look', 51700, 52100),
    ('at', 52100, 52400),
    ('me.', 52400, 53000),
    ('I', 53100, 53300),
    ('learned', 53300, 53900),
    ('to', 53900, 54100),
    ('skate.', 54100, 54800),
    ('Trying', 55000, 55700),
    ('hard', 55700, 56300),
    ('was', 56300, 56700),
    ('oh', 56800, 57100),
    ('so', 57100, 57500),
    ('great.', 57500, 58300),
    ('Thank', 59000, 59300),
    ('you', 59300, 59600),
    ('ice', 59600, 60100),
    ('for', 60100, 60300),
    ('so', 60300, 60800),
    ('much', 60800, 61300),
    ('fun.', 61300, 61900),
    ('Skating', 62300, 63000),
    ('pals,', 63000, 63600),
    ('our', 63600, 63900),
    ('day', 63900, 64500),
    ('is', 64500, 64900),
    ('done.', 64900, 65400),
    ('Bye-bye.', 66100, 66600),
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
