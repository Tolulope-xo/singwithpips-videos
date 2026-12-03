"""Voiced version of Sing with Pip #36 "Hot Cocoa Counting with Pip!" — re-times song_36 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 72.4 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 125 tokens matched first time ("Bye-bye" one token, "marshmallows" one token; transcriber heard
"plip" as "clip", count unaffected). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a
line is longer than ~0.92 bar). Pour, stirring, every counted marshmallow, splashes, blowing and Pip's beak follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_36 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Hot', 100, 600),
    ('cocoa', 600, 1300),
    ('counting', 1300, 2100),
    ('with', 2100, 2400),
    ('Pip.', 2400, 3000),
    ('Warm', 4200, 4800),
    ('milk', 4800, 5400),
    ('swirling', 5400, 6200),
    ('in', 6300, 6500),
    ('my', 6500, 6800),
    ('cup.', 6800, 7500),
    ('Stir', 7900, 8500),
    ('the', 8500, 8700),
    ('cocoa,', 8700, 9400),
    ('stir', 9600, 10200),
    ('it', 10200, 10400),
    ('up.', 10400, 10900),
    ('Count', 12000, 12400),
    ('the', 12400, 12500),
    ('marshmallows', 12500, 13600),
    ('with', 13600, 13900),
    ('me.', 13900, 14300),
    ('One,', 15000, 15700),
    ('two,', 16000, 16600),
    ('plop.', 16800, 17500),
    ('So', 17800, 18000),
    ('soft,', 18000, 18700),
    ('you', 18700, 18800),
    ('see.', 18800, 19400),
    ("Bunny's", 20500, 21100),
    ('mug', 21100, 21700),
    ('is', 21800, 22100),
    ('big', 22100, 22600),
    ('and', 22600, 22900),
    ('blue.', 22900, 23700),
    ('Pink', 24100, 24400),
    ('marshmallows,', 24400, 25500),
    ('just', 25800, 26100),
    ('a', 26100, 26200),
    ('few.', 26200, 26800),
    ('One,', 27600, 28200),
    ('two,', 28400, 29000),
    ('three,', 29200, 29900),
    ('they', 30100, 30300),
    ('float', 30300, 30900),
    ('on', 31000, 31200),
    ('top.', 31200, 31900),
    ('Bobbing,', 32400, 33100),
    ('bobbing,', 33100, 33900),
    ('plip(clip)', 34100, 34600),
    ('and', 34600, 34900),
    ('plop.', 34900, 35400),
    ("Chick's", 36000, 36500),
    ('little', 36500, 36800),
    ('mug,', 36800, 37500),
    ('small', 37600, 38100),
    ('and', 38100, 38400),
    ('round.', 38400, 39100),
    ('Four', 39300, 39700),
    ('tiny', 39700, 40200),
    ('marshmallows', 40200, 41400),
    ('found.', 41500, 42100),
    ('One,', 42600, 43200),
    ('two,', 43400, 43900),
    ('three,', 44100, 44600),
    ('four,', 44700, 45300),
    ('in', 45400, 45800),
    ('they', 45800, 46000),
    ('go.', 46000, 46600),
    ('Soft', 46800, 47300),
    ('white', 47300, 47600),
    ('pillows', 47600, 48200),
    ('in', 48300, 48600),
    ('a', 48600, 48700),
    ('row.', 48700, 49200),
    ("Here's", 49800, 50300),
    ('a', 50300, 50400),
    ('mug', 50400, 50800),
    ('for', 50800, 51000),
    ('you,', 51000, 51300),
    ('my', 51300, 51600),
    ('friend.', 51600, 52300),
    ('Count', 52500, 52900),
    ('to', 52900, 53100),
    ('five', 53100, 53800),
    ('from', 53800, 54000),
    ('start', 54000, 54400),
    ('to', 54400, 54700),
    ('end.', 54700, 55200),
    ('One,', 55500, 56100),
    ('two,', 56300, 56800),
    ('three,', 57000, 57500),
    ('four,', 57700, 58300),
    ('five,', 58400, 58900),
    ('hooray.', 58900, 59800),
    ('Blow,', 60200, 60700),
    ('blow,', 60700, 61300),
    ('cool', 61300, 61700),
    ('it,', 61700, 62000),
    ('sip', 62000, 62500),
    ('away.', 62500, 63200),
    ('Warm', 63800, 64400),
    ('and', 64400, 64600),
    ('cozy', 64600, 65200),
    ('side', 65200, 65800),
    ('by', 65800, 66000),
    ('side.', 66000, 66700),
    ('Cheers,', 66900, 67600),
    ('clink', 67800, 68200),
    ('mugs,', 68200, 68800),
    ('we', 68800, 69100),
    ('smile', 69100, 69700),
    ('so', 69700, 70300),
    ('wide.', 70300, 70900),
    ('Bye-bye.', 71100, 72100),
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
