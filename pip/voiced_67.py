"""Voiced version of Sing with Pip #67 "Christmas Lights! Count with Pip!" — re-times song_67 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 80.96 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 5 title + 112 lyric tokens + "Bye" "bye"
as TWO tokens (N_BYE=2), all matched first time; number words stay words, "Shining"/"window"/"Twinkle"/"golden" one token each.
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_67 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 2
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Christmas', 0, 1000),
    ('lights,', 1000, 1700),
    ('count', 2000, 2600),
    ('with', 2600, 3000),
    ('Pip.', 3200, 3700),
    ('Plug', 5600, 6200),
    ('the', 6200, 6400),
    ('lights', 6400, 7000),
    ('in,', 7000, 7600),
    ('watch', 7900, 8400),
    ('them', 8400, 8800),
    ('glow.', 8800, 9600),
    ('One,', 11100, 11700),
    ('two,', 11800, 12300),
    ('three', 12400, 13000),
    ('red', 13200, 13700),
    ('in', 13700, 14000),
    ('a', 14000, 14200),
    ('row.', 14200, 14700),
    ('Shining', 16200, 17000),
    ('on', 17000, 17500),
    ('the', 17500, 17700),
    ('roof', 17700, 18200),
    ('for', 18200, 18400),
    ('me.', 18400, 18900),
    ('Twinkle', 20200, 20800),
    ('twinkle', 20800, 21600),
    ('count', 21600, 22100),
    ('with', 22100, 22500),
    ('me.', 22500, 23000),
    ('Round', 24600, 25100),
    ('the', 25100, 25300),
    ('window', 25300, 26100),
    ('green', 26100, 26700),
    ('lights', 26700, 27200),
    ('go.', 27200, 27800),
    ('Four,', 29300, 29900),
    ('five,', 29900, 30600),
    ('six', 30600, 31200),
    ('they', 31300, 31400),
    ('light', 31400, 31900),
    ('the', 31900, 32100),
    ('snow.', 32100, 32800),
    ('Green', 34100, 34700),
    ('as', 34700, 35100),
    ('any', 35200, 35700),
    ('Christmas', 35700, 36400),
    ('tree.', 36400, 36800),
    ('Twinkle', 38000, 38700),
    ('twinkle', 38700, 39400),
    ('count', 39400, 39900),
    ('with', 39900, 40200),
    ('me.', 40200, 40800),
    ('Blue', 40800, 41100),
    ('lights', 41100, 41800),
    ('round', 41800, 42200),
    ('the', 42200, 42300),
    ('front', 42300, 42800),
    ('door', 42800, 43100),
    ('bright.', 43100, 43700),
    ('Seven,', 45300, 46000),
    ('eight,', 46100, 46600),
    ('nine', 46600, 47400),
    ('shining', 47500, 48100),
    ('light.', 48100, 48600),
    ('Blue', 50000, 50400),
    ('as', 50400, 50800),
    ('any', 50800, 51200),
    ('sky', 51200, 51600),
    ('can', 51600, 51900),
    ('be.', 51900, 52400),
    ('Twinkle', 53800, 54400),
    ('twinkle', 54400, 55000),
    ('count', 55000, 55500),
    ('with', 55500, 55800),
    ('me.', 55800, 56200),
    ('Last', 57400, 57900),
    ('of', 57900, 58100),
    ('all', 58100, 58500),
    ('a', 58600, 58700),
    ('golden', 58700, 59300),
    ('star.', 59300, 60000),
    ('Ten,', 61400, 61900),
    ('it', 62100, 62300),
    ('shines', 62300, 62800),
    ('out', 62800, 63000),
    ('near', 63000, 63500),
    ('and', 63500, 63700),
    ('far.', 63700, 64300),
    ('Ten', 65500, 65800),
    ('bright', 65800, 66100),
    ('lights', 66100, 66500),
    ('for', 66500, 66800),
    ('all', 66800, 67100),
    ('to', 67100, 67300),
    ('see.', 67300, 67800),
    ('Twinkle', 69100, 69600),
    ('twinkle', 69600, 70300),
    ('count', 70300, 70700),
    ('with', 70700, 71000),
    ('me.', 71000, 71300),
    ('Red', 72700, 73100),
    ('and', 73100, 73300),
    ('green', 73300, 73800),
    ('and', 73800, 74100),
    ('blue', 74100, 74400),
    ('and', 74400, 74600),
    ('gold.', 74600, 75300),
    ('Ten', 76500, 76800),
    ('bright', 76800, 77100),
    ('lights', 77100, 77500),
    ('to', 77500, 77700),
    ('warm', 77700, 78100),
    ('the', 78100, 78200),
    ('cold.', 78200, 78800),
    ('Bye', 80100, 80300),
    ('bye.', 80300, 80800),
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
