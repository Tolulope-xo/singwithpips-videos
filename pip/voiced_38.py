"""Voiced version of Sing with Pip #38 "Little Helpers, Help with Pip!" — re-times song_38 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 65.0 s raw), word timings from Speko audio.transcribe
(word_timestamps). All 105 tokens matched first time ("Goldfish" one token, "Chicky" heard as "chickie", "Bye-bye" one token).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar).
Watering, socks, fish, table settings, HOORAY bursts and the helper-house windows all follow the words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_38 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Little', 100, 700),
    ('helpers', 700, 1600),
    ('help', 1700, 2100),
    ('with', 2100, 2400),
    ('Pip.', 2400, 3200),
    ('Fill', 3300, 3600),
    ('the', 3600, 3900),
    ('can', 3900, 4500),
    ('and', 4600, 4900),
    ('water', 4900, 5600),
    ('drip.', 5600, 6500),
    ('Little', 6700, 7200),
    ('plants', 7200, 7800),
    ('drink', 7800, 8300),
    ('sip,', 8300, 8700),
    ('sip,', 8700, 9200),
    ('sip.', 9200, 9800),
    ('Now', 10200, 10600),
    ('they', 10600, 10800),
    ('grow', 10800, 11400),
    ('so', 11400, 11700),
    ('tall', 11700, 12100),
    ('today.', 12100, 12800),
    ('Helping', 13400, 14000),
    ('hands,', 14000, 14600),
    ('hooray,', 14600, 15300),
    ('hooray.', 15300, 16100),
    ('Pick', 17100, 17400),
    ('a', 17400, 17600),
    ('sock.', 17600, 18300),
    ('Now', 18400, 18600),
    ('find', 18600, 19200),
    ('its', 19200, 19400),
    ('twin.', 19400, 20000),
    ('Roll', 20400, 20800),
    ('them', 20800, 21100),
    ('up', 21100, 21500),
    ('and', 21500, 21800),
    ('drop', 21800, 22200),
    ('them', 22200, 22500),
    ('in.', 22500, 22900),
    ('Red,', 23300, 23900),
    ('blue,', 24100, 24600),
    ('yellow,', 24800, 25500),
    ('put', 25600, 26000),
    ('away.', 26000, 26600),
    ('Helping', 26900, 27500),
    ('hands,', 27500, 28100),
    ('hooray,', 28100, 28800),
    ('hooray.', 28800, 29600),
    ('Goldfish', 29800, 30800),
    ('swimming', 30800, 31400),
    ('round', 31400, 32100),
    ('and', 32100, 32400),
    ('round.', 32400, 33100),
    ('Bubbles', 33400, 34000),
    ('pop', 34000, 34600),
    ('without', 34600, 35300),
    ('a', 35300, 35300),
    ('sound.', 35300, 36100),
    ('Just', 36900, 37300),
    ('one', 37300, 37700),
    ('pinch', 37700, 38300),
    ('of', 38300, 38600),
    ('food', 38600, 39100),
    ('a', 39100, 39300),
    ('day.', 39300, 39900),
    ('Helping', 40400, 41100),
    ('hands,', 41100, 41700),
    ('hooray,', 41800, 42500),
    ('hooray.', 42500, 43400),
    ('Plate', 44100, 44600),
    ('and', 44700, 45100),
    ('cup', 45100, 45600),
    ('and', 45600, 45900),
    ('spoon', 45900, 46500),
    ('for', 46500, 46800),
    ('you.', 46800, 47300),
    ('One', 47600, 48000),
    ('for', 48000, 48300),
    ('bunny,', 48300, 48900),
    ('chickie', 49200, 49600),
    ('too.', 49600, 50200),
    ('Lunch', 50900, 51300),
    ('is', 51300, 51500),
    ('ready.', 51500, 52100),
    ("Let's", 52200, 52600),
    ('all', 52600, 52800),
    ('say', 52800, 53400),
    ('helping', 53700, 54400),
    ('hands,', 54400, 55000),
    ('hooray,', 55000, 55700),
    ('hooray.', 55700, 56500),
    ('Water,', 57300, 58000),
    ('match', 58200, 58700),
    ('and', 58800, 59100),
    ('feed', 59100, 59600),
    ('and', 59700, 60000),
    ('set.', 60000, 60600),
    ('I', 61000, 61200),
    ('love', 61200, 61700),
    ('helping.', 61700, 62500),
    ("Don't", 62500, 62800),
    ('forget.', 62800, 63500),
    ('Bye-bye.', 63900, 64800),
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
