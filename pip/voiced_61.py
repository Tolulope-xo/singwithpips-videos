"""Voiced version of Sing with Pip #61 "What's That Sound? Kitchen with Pip!" — re-times song_61 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr), ONE full-script call, 78.08 s raw (all lines incl.
outro present). Word timings from Speko audio.transcribe (word_timestamps, keywords): 104 tokens, all matched first time;
"Kitchen"/"whistle"/"Something"/"Pancakes"/"Whirring"/"banana"/"smoothie"/"toaster"/"Hooray"/"Breakfast" one token each,
"berries" heard as "berry" (timing fine), "Bye-bye" ONE token (N_BYE=1).
Each line: in-line gaps trimmed to <=0.1 s, then placed in its bar (atempo only if longer than ~0.92 bar).
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_61 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 6, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("What's", 100, 500),
    ('that', 500, 900),
    ('sound?', 900, 1500),
    ('Kitchen', 1900, 2600),
    ('with', 2700, 2900),
    ('Pip.', 2900, 3400),
    ('Listen,', 5300, 6200),
    ('listen.', 6300, 7200),
    ("What's", 7300, 7700),
    ('that', 7700, 8100),
    ('sound?', 8100, 8800),
    ('Hiss', 10200, 10600),
    ('and', 10700, 11000),
    ('whistle,', 11000, 11600),
    ('high', 11800, 12300),
    ('and', 12300, 12600),
    ('loud.', 12600, 13200),
    ('Steam', 13800, 14400),
    ('puffs', 14400, 14900),
    ('up', 14900, 15300),
    ('and', 15500, 15700),
    ('floats', 15700, 16400),
    ('around.', 16400, 17200),
    ("It's", 17800, 18200),
    ('the', 18200, 18400),
    ('kettle.', 18400, 19000),
    ('Hot,', 19300, 19800),
    ('stand', 19900, 20300),
    ('back.', 20300, 20800),
    ('Listen,', 22200, 22900),
    ('listen.', 23100, 23800),
    ("What's", 24100, 24500),
    ('that', 24500, 24900),
    ('sound?', 24900, 25600),
    ('Sizzle,', 27000, 27700),
    ('sizzle,', 27800, 28400),
    ('nice', 28600, 29200),
    ('and', 29200, 29400),
    ('warm.', 29400, 30000),
    ('Something', 30800, 31600),
    ('round', 31600, 32300),
    ('is', 32300, 32500),
    ('turning', 32500, 33100),
    ('brown.', 33100, 33900),
    ('Pancakes', 34900, 35700),
    ('in', 35700, 35900),
    ('the', 35900, 36100),
    ('pan,', 36100, 36700),
    ('flip', 36800, 37100),
    ('flip.', 37100, 37500),
    ('Listen,', 38800, 39500),
    ('listen.', 39700, 40400),
    ("What's", 40600, 41100),
    ('that', 41100, 41500),
    ('sound?', 41500, 42100),
    ('Whirring,', 42200, 43100),
    ('whirring,', 43100, 43900),
    ('round', 43900, 44400),
    ('and', 44400, 44700),
    ('round,', 44700, 45400),
    ('banana', 45500, 46200),
    ('and', 46200, 46500),
    ('berry', 46500, 47100),
    ('spin.', 47100, 47700),
    ("It's", 48400, 48800),
    ('the', 48800, 48900),
    ('blender,', 48900, 49700),
    ('smoothie', 49800, 50400),
    ('time.', 50400, 51100),
    ('Listen,', 52700, 53400),
    ('listen.', 53500, 54100),
    ("What's", 54200, 54600),
    ('that', 54600, 54900),
    ('sound?', 54900, 55500),
    ('Tick,', 56000, 56500),
    ('tick,', 56600, 57000),
    ('tick,', 57200, 57600),
    ('then', 57700, 58000),
    ('up', 58100, 58500),
    ('it', 58500, 58700),
    ('jumps.', 58700, 59300),
    ('Two', 60000, 60400),
    ('warm', 60400, 60800),
    ('slices,', 60800, 61600),
    ('golden', 61800, 62400),
    ('brown.', 62400, 63000),
    ("It's", 63600, 63900),
    ('the', 63900, 64000),
    ('toaster,', 64000, 64800),
    ('pop.', 65000, 65600),
    ('Hooray.', 65600, 66400),
    ('Ears', 68200, 68700),
    ('can', 68700, 69000),
    ('listen,', 69000, 69600),
    ('ears', 69800, 70300),
    ('can', 70300, 70600),
    ('guess.', 70600, 71200),
    ('Breakfast', 72100, 72800),
    ('time.', 72800, 73300),
    ("Let's", 73400, 73800),
    ('eat.', 73900, 74400),
    ('Yum', 74400, 74900),
    ('yum.', 74900, 75600),
    ('Bye-bye.', 77500, 78000),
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
