"""Voiced version of Sing with Pip #69 "Merry Christmas Around the World!" — re-times song_69 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 79.11 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): the transcriber DROPPED the foreign
words "Piñatas", "Feliz Navidad", "Bonjour", "Joyeux Noël", "Jollof rice" and "E ku odun"; their times were found by
hand in the waveform RMS (20 ms frames, threshold 0.02) inside the gaps before the next transcribed word. 5 title + 109
lyric tokens + ONE "Bye-bye" token (N_BYE=1). Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_69 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Merry', 0, 900), ('Christmas', 900, 1700), ('round', 1700, 2200), ('the', 2200, 2400), ('world.', 2400, 3000),
    ('Hello', 5000, 5600), ('friends', 5700, 6200), ('in', 6200, 6400), ('Mexico.', 6400, 7400),
    ('Piñatas', 9180, 10100), ('Swing', 10200, 10900), ('to', 11000, 11400), ('and', 11400, 11800), ('fro.', 11800, 12300),
    ('Bright', 14100, 14500), ('red', 14500, 14800), ('flowers', 14800, 15700), ('in', 15700, 16100), ('a', 16200, 16400), ('row.', 16400, 16800),
    ('Feliz', 18620, 19040), ('Navidad', 19080, 19800), ('to', 19900, 20100), ('you.', 20100, 20600),
    ('Bonjour', 22320, 23160), ('friends', 23200, 23800), ('in', 23800, 24000), ('snowy', 24000, 24500), ('France.', 24500, 25200),
    ('Little', 26800, 27100), ('shoes', 27100, 27600), ('in', 27600, 27800), ('line,', 27800, 28300), ("let's", 28300, 28600), ('dance.', 28600, 29300),
    ('Yummy', 31100, 31700), ('Yule', 31800, 32100), ('log', 32100, 32500), ('cake', 32500, 32900), ('for', 32900, 33200), ('you.', 33200, 33500),
    ('Joyeux', 35120, 35620), ('Noel', 35620, 36200), ('to', 36200, 36400), ('you', 36400, 36900), ('too.', 37000, 37400),
    ('Hello', 39000, 39400), ('there,', 39400, 40000), ('Nigeria.', 40000, 41000),
    ('Jollof', 42680, 43060), ('rice', 43200, 43660), ('and', 43800, 44200), ('Akara.', 44200, 44800),
    ('Dancing', 44900, 45700), ('to', 45700, 45900), ('the', 45900, 46100), ('talking', 46100, 46900), ('drum.', 46900, 47400),
    ('E', 48340, 48620), ('ku', 48720, 48980), ('odun', 49200, 49680), ('Here', 50000, 50300), ('we', 50300, 50600), ('come.', 50600, 51100),
    ('Now', 52900, 53200), ("let's", 53200, 53800), ('all', 53800, 54100), ('join', 54100, 54600), ('hands', 54600, 55200), ('and', 55200, 55600), ('sing.', 55600, 56000),
    ('Hear', 57200, 57600), ('the', 57600, 57900), ('happy', 57900, 58600), ('sleigh', 58600, 59100), ('bells', 59100, 59500), ('ring.', 59500, 60000),
    ('Near', 61600, 62200), ('and', 62200, 62600), ('far,', 62600, 63200), ('the', 63300, 63500), ('whole', 63500, 64100), ('world', 64100, 64600), ('through.', 64600, 65000),
    ('Merry', 66200, 66800), ('Christmas', 66800, 67700), ('all', 67800, 68100), ('of', 68100, 68400), ('you.', 68400, 68800),
    ('Thank', 70500, 70800), ('you', 70800, 71000), ('for', 71000, 71300), ('singing', 71300, 71800), ('along.', 71800, 72600),
    ('Share', 73800, 74100), ('some', 74100, 74500), ('love', 74500, 75000), ('and', 75000, 75300), ('sing', 75300, 75700), ('this', 75700, 76100), ('song.', 76100, 76700),
    ('Bye-bye.', 78100, 79000),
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
