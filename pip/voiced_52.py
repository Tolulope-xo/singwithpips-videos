"""Voiced version of Sing with Pip #52 "Achoo! Pip's Sneeze Song!" — re-times song_52 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 67.36 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps): 112 tokens matched first time; "Achoo" (title +
line 2), "Pip's", "tissue", "elbow", "I'm" one token each, "Bye-bye" ONE token (N_BYE=1). Each line: in-line gaps trimmed
to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_52 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Achoo,', 0, 1200),
    ("Pip's", 1200, 1700),
    ('sneeze', 1700, 2200),
    ('song.', 2200, 2700),
    ('Tickle,', 4200, 5000),
    ('tickle', 5000, 5700),
    ('in', 5900, 6200),
    ('my', 6200, 6600),
    ('nose.', 6600, 7300),
    ('Here', 7500, 7800),
    ('it', 7800, 8100),
    ('comes.', 8100, 8600),
    ('Achoo,', 8700, 9400),
    ('it', 9400, 9800),
    ('goes.', 9800, 10500),
    ('Sneeze', 11500, 12000),
    ('into', 12000, 12800),
    ('my', 12800, 13100),
    ('elbow', 13200, 13800),
    ('bend.', 13800, 14500),
    ('Keep', 14700, 15000),
    ('the', 15000, 15300),
    ('germs', 15300, 15900),
    ('away,', 15900, 16600),
    ('my', 16600, 16800),
    ('friend.', 16800, 17300),
    ('Runny', 18400, 19000),
    ('nose,', 19000, 19700),
    ('a', 19800, 19900),
    ('tissue,', 19900, 20400),
    ('please.', 20400, 20900),
    ('Blow', 21800, 22200),
    ('it', 22200, 22400),
    ('gently.', 22400, 23100),
    ('One,', 23200, 23600),
    ('two,', 23700, 24000),
    ('three.', 24100, 24400),
    ('Fold', 25400, 25800),
    ('it', 25800, 26100),
    ('up', 26100, 26500),
    ('and', 26500, 26800),
    ('in', 26800, 27100),
    ('the', 27100, 27200),
    ('bin.', 27200, 27700),
    ('Lift', 28600, 29000),
    ('the', 29000, 29100),
    ('lid', 29100, 29500),
    ('and', 29600, 29800),
    ('drop', 29800, 30100),
    ('it', 30100, 30300),
    ('in.', 30300, 30600),
    ('Soap', 31700, 32200),
    ('and', 32300, 32600),
    ('water,', 32600, 33100),
    ('rub', 33200, 33600),
    ('and', 33600, 33900),
    ('scrub.', 33900, 34700),
    ('Bubbles', 34800, 35300),
    ('popping,', 35300, 35900),
    ('glub,', 36000, 36500),
    ('glub,', 36600, 36900),
    ('glub.', 36900, 37500),
    ('Front', 37600, 38200),
    ('and', 38200, 38600),
    ('back', 38600, 39100),
    ('and', 39200, 39500),
    ('in', 39600, 39900),
    ('between.', 39900, 40700),
    ('Rinse', 41100, 41700),
    ('and', 41800, 42100),
    ('dry.', 42100, 42600),
    ('My', 42700, 43000),
    ('hands', 43000, 43600),
    ('are', 43600, 43800),
    ('clean.', 43800, 44400),
    ('Sip', 45200, 45700),
    ('some', 45800, 46200),
    ('water,', 46200, 46800),
    ('snuggle', 47000, 47600),
    ('tight.', 47600, 48400),
    ('Rest', 48600, 49200),
    ('my', 49200, 49500),
    ('body,', 49500, 50200),
    ('sleep', 50400, 51000),
    ('all', 51100, 51500),
    ('night.', 51500, 52000),
    ('Bunny', 52900, 53300),
    ('brings', 53300, 54000),
    ('a', 54000, 54100),
    ('cuddly', 54100, 54800),
    ('bear.', 54800, 55400),
    ('Friends', 55800, 56400),
    ('are', 56400, 56600),
    ('kind', 56600, 57200),
    ('and', 57300, 57500),
    ('show', 57500, 57900),
    ('they', 57900, 58100),
    ('care.', 58100, 58600),
    ('Sneeze', 59300, 59900),
    ('and', 60000, 60300),
    ('blow', 60300, 60800),
    ('and', 61000, 61400),
    ('wash', 61400, 61800),
    ('away.', 61900, 62400),
    ('Now', 62900, 63400),
    ("I'm", 63500, 63800),
    ('well', 63800, 64300),
    ('and', 64400, 64700),
    ('off', 64800, 65100),
    ('to', 65100, 65300),
    ('play.', 65300, 65900),
    ('Bye-bye.', 66600, 67300),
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
