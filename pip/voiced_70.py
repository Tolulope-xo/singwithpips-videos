"""Voiced version of Sing with Pip #70 "Is It Christmas Yet, Pip?" — re-times song_70 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 76.6 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 5 title + 110 lyric tokens + ONE
"Bye-bye" token (N_BYE=1) matched first time; "into"/"Crayons"/"Snuggle"/"it's" 1 token. V3 refrain "Not yet." ran
straight into "Crayons" (transcriber put "Not" 0.1 s early) -> refined by hand from the waveform RMS (20 ms, thr 0.02).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_70 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 5, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ('Is', 0, 400),
    ('it', 400, 600),
    ('Christmas', 600, 1200),
    ('yet,', 1200, 1600),
    ('Pip?', 1700, 2100),
    ('Is', 4200, 4400),
    ('it', 4400, 4600),
    ('Christmas', 4600, 5200),
    ('yet?', 5200, 5600),
    ('Not', 5900, 6300),
    ('yet.', 6300, 6800),
    ('Loop', 8300, 8700),
    ('by', 8700, 9000),
    ('loop,', 9000, 9600),
    ('a', 9700, 9900),
    ('paper', 9900, 10400),
    ('chain,', 10400, 11000),
    ('red', 11900, 12300),
    ('and', 12300, 12600),
    ('green', 12600, 13000),
    ('and', 13100, 13400),
    ('red', 13400, 13700),
    ('and', 13700, 14000),
    ('green.', 14000, 14500),
    ('What', 15500, 15700),
    ('comes', 15700, 16000),
    ('next?', 16000, 16600),
    ('A', 17100, 17200),
    ('red', 17200, 17600),
    ('one.', 17600, 18100),
    ('Yay.', 18200, 18800),
    ('Is', 20200, 20400),
    ('it', 20400, 20600),
    ('Christmas', 20600, 21200),
    ('yet?', 21200, 21600),
    ('Not', 22100, 22600),
    ('yet.', 22700, 23200),
    ('Out', 24900, 25200),
    ('we', 25200, 25400),
    ('go', 25400, 25900),
    ('into', 26000, 26400),
    ('the', 26400, 26600),
    ('snow.', 26600, 27100),
    ('Lie', 28400, 28700),
    ('down', 28700, 28900),
    ('flat', 28900, 29400),
    ('and', 29500, 29600),
    ('flap', 29600, 30000),
    ('your', 30000, 30200),
    ('arms.', 30200, 30800),
    ('Look,', 32200, 32700),
    ('a', 32900, 33000),
    ('snow', 33000, 33500),
    ('angel.', 33500, 34200),
    ('Hello.', 34400, 34900),
    ('Is', 36460, 36700),
    ('it', 36700, 36800),
    ('Christmas', 36800, 37400),
    ('yet?', 37400, 37600),
    ('Not', 38240, 38560),
    ('yet.', 38720, 39100),
    ('Crayons', 39340, 40200),
    ('out', 40200, 40700),
    ('and', 40700, 41000),
    ('here', 41000, 41400),
    ('we', 41400, 41700),
    ('are.', 41700, 42100),
    ('Draw', 43500, 43900),
    ('a', 44000, 44100),
    ('tree', 44100, 44600),
    ('and', 44800, 45000),
    ('draw', 45000, 45400),
    ('a', 45400, 45500),
    ('star.', 45500, 46100),
    ('Tick', 47600, 48100),
    ('tock,', 48200, 48700),
    ('take', 48800, 49100),
    ('a', 49100, 49200),
    ('big', 49200, 50000),
    ('deep', 50000, 50500),
    ('breath.', 50500, 50800),
    ('Is', 52400, 52600),
    ('it', 52600, 52800),
    ('Christmas', 52800, 53600),
    ('yet?', 53600, 54100),
    ('Not', 54200, 54600),
    ('yet.', 54600, 55100),
    ('Moon', 56400, 56800),
    ('comes', 56800, 57100),
    ('up,', 57100, 57500),
    ('the', 57500, 57700),
    ('stars', 57700, 58400),
    ('are', 58400, 58600),
    ('out.', 58600, 59100),
    ('Snuggle', 60300, 60800),
    ('down', 60800, 61400),
    ('and', 61400, 61600),
    ('close', 61600, 62300),
    ('your', 62300, 62500),
    ('eyes.', 62500, 63100),
    ('Morning.', 64400, 65100),
    ('Yes,', 65100, 65700),
    ("it's", 65700, 66000),
    ('Christmas', 66000, 66700),
    ('day.', 66700, 67200),
    ('Waiting', 68600, 69100),
    ('can', 69100, 69500),
    ('be', 69500, 69700),
    ('fun', 69700, 70200),
    ('to', 70200, 70300),
    ('do.', 70300, 70800),
    ('Merry', 72100, 72600),
    ('Christmas,', 72600, 73200),
    ('friends,', 73200, 73800),
    ('to', 73800, 74000),
    ('you.', 74000, 74500),
    ('Bye-bye.', 75800, 76500),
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
