"""Voiced version of Sing with Pip #74 "Over, Under! Fly with Pip!" — re-times song_74 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 80.78 s raw. Word timings
from Speko audio.transcribe (word_timestamps, keywords): 5 title + lyric tokens + ONE "Bye-bye"; "gold and" was heard as
"golden" and split by hand. Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_74 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('over', 0, 900),
    ('under', 1000, 1700),
    ('fly', 1800, 2300),
    ('with', 2300, 2600),
    ('Pip', 2600, 3000),
    ('Hop', 5900, 6300),
    ('inside', 6300, 7200),
    ('the', 7200, 7400),
    ('shiny', 7400, 8100),
    ('sleigh', 8100, 8600),
    ('Over', 10600, 11100),
    ('rooftops', 11100, 12000),
    ('up', 12200, 12700),
    ('away', 12700, 13400),
    ('Over', 15200, 15600),
    ('chimneys', 15600, 16600),
    ('over', 16600, 17100),
    ('trees', 17100, 17900),
    ('Wave', 19200, 19700),
    ('your', 19700, 20000),
    ('arms', 20000, 20600),
    ('and', 20600, 20900),
    ('feel', 20900, 21300),
    ('the', 21300, 21500),
    ('breeze', 21500, 22300),
    ('Down', 25100, 25600),
    ('down', 25600, 26100),
    ('down', 26100, 26800),
    ("we're", 26800, 27000),
    ('flying', 27000, 27700),
    ('low', 27700, 28300),
    ('Under', 30400, 30800),
    ('bridges', 30800, 31600),
    ('here', 31700, 31900),
    ('we', 31900, 32100),
    ('go', 32100, 32600),
    ('Under', 34800, 35300),
    ('lanterns', 35300, 36200),
    ('gold', 36200, 36560),
    ('and', 36560, 36800),
    ('red', 36800, 37300),
    ('Under', 38900, 39300),
    ('branches', 39300, 40200),
    ('mind', 40200, 40600),
    ('your', 40600, 40800),
    ('head', 40800, 41200),
    ('Fluffy', 43200, 43900),
    ('tunnel', 43900, 44700),
    ('soft', 44700, 45200),
    ('and', 45200, 45400),
    ('white', 45400, 45900),
    ('Through', 47500, 47800),
    ('the', 47800, 48000),
    ('cloud', 48000, 48700),
    ('and', 48700, 49000),
    ('hold', 49000, 49400),
    ('on', 49400, 49600),
    ('tight', 49600, 50030),
    ('Through', 50080, 50700),
    ('the', 50700, 51000),
    ('snowflakes', 51000, 52100),
    ('one', 52300, 52900),
    ('two', 53100, 53700),
    ('three', 53800, 54400),
    ('Peekaboo', 55300, 56200),
    ('can', 56400, 56700),
    ('you', 56700, 56800),
    ('see', 56800, 57100),
    ('me', 57100, 57400),
    ('Round', 58300, 58900),
    ('the', 58900, 59100),
    ('Christmas', 59100, 59800),
    ('tree', 59800, 60300),
    ('we', 60300, 60500),
    ('fly', 60500, 61200),
    ('Round', 61860, 62400),
    ('and', 62400, 62700),
    ('round', 62700, 63200),
    ('and', 63200, 63500),
    ('way', 63500, 63800),
    ('up', 63800, 64000),
    ('high', 64000, 64500),
    ('Round', 65220, 65900),
    ('the', 65900, 66000),
    ('moon', 66000, 66600),
    ('so', 66600, 66900),
    ('big', 66900, 67500),
    ('and', 67500, 67700),
    ('bright', 67700, 68300),
    ('Ring', 68860, 69400),
    ('the', 69400, 69500),
    ('bells', 69500, 70000),
    ('on', 70000, 70200),
    ('Christmas', 70200, 70800),
    ('night', 70800, 71320),
    ('Over', 72300, 73050),
    ('under', 73340, 74060),
    ('through', 74400, 75000),
    ('around', 75040, 75880),
    ('Now', 76670, 77100),
    ("we're", 77100, 77400),
    ('safely', 77400, 78100),
    ('on', 78100, 78500),
    ('the', 78500, 78600),
    ('ground', 78600, 79220),
    ('Bye-bye', 80060, 80700),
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
