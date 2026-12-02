"""Voiced version of Sing with Pip #35 "Pip's Card for Granny!" — re-times song_35 to the Speko voice track.
Voice: Speko audio.synthesize (google-tts / gemini-3.8-flash-tts, Zephyr, 66.1 s raw), word timings from Speko audio.transcribe
(word_timestamps). Transcriber split "post box" and "mail bag" into two tokens each -> merged by hand into the one-word
lyrics "postbox"/"mailbag"; it heard "Bunny" as "Barnie" (count unaffected); "Bye-bye" one token. Each line: in-line gaps
trimmed to <=0.1 s, then placed in its bar (atempo only if a line is longer than ~0.92 bar). Crayons, folding, flap,
stamp, postbox, Bunny's hops, knocks, the card opening and Pip's beak follow the real words.
"""
import sys, os, wave, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import song_35 as S

VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "full.wav")
N_TITLE, N_BYE = 4, 1
MAX_GAP = 0.10
FIT = 0.92
FIT_MAX = 0.98
RAW = [
    ("Pip's", 0, 600), ('card', 600, 1200), ('for', 1200, 1400), ('Granny.', 1400, 2000),
    ('Pip', 3100, 3500), ('will', 3500, 3800), ('make', 3800, 4300), ('a', 4300, 4400), ('card', 4400, 5000), ('today.', 5000, 5400),
    ('Red', 6100, 6600), ('and', 6700, 6900), ('green,', 6900, 7500), ('hooray,', 7600, 8400), ('hooray.', 8400, 9000),
    ('Draw', 10100, 10600), ('a', 10600, 10800), ('star', 10800, 11400), ('and', 11500, 11700), ('draw', 11700, 12300), ('a', 12300, 12400), ('tree.', 12400, 12900),
    ('Sign', 13400, 13800), ('it', 13800, 14100), ('Pip,', 14100, 14700), ("that's", 14800, 15100), ('me,', 15100, 15500), ("that's", 15600, 15900), ('me.', 15900, 16300),
    ('Fold', 17400, 17800), ('it,', 17800, 18100), ('slide', 18200, 18700), ('it,', 18700, 19100), ('tuck', 19200, 19400), ('it', 19400, 19600), ('in.', 19600, 19900),
    ('Close', 20900, 21300), ('the', 21300, 21400), ('flap,', 21400, 22100), ('a', 22200, 22300), ('great', 22300, 22900), ('big', 22900, 23300), ('grin.', 23300, 23800),
    ('Stick', 24900, 25400), ('the', 25400, 25500), ('stamp', 25500, 26100), ('on,', 26100, 26400), ('press', 26500, 26900), ('it', 26900, 27100), ('down.', 27100, 27500),
    ('Write', 28300, 28700), ('the', 28700, 28900), ('address,', 28900, 29600), ("Granny's", 29800, 30300), ('town.', 30300, 30800),
    ('Down', 31100, 31600), ('the', 31600, 31800), ('road', 31800, 32500), ('and', 32500, 32800), ('round', 32800, 33300), ('the', 33300, 33500), ('bend,', 33500, 34100),
    ('to', 34500, 34800), ('the', 34800, 35000), ('postbox', 35000, 36000), ('off', 36100, 36500), ('we', 36500, 36800), ('send.', 36800, 37300),
    ('Bunny(Barnie)', 38400, 38900), ('brings', 38900, 39400), ('her', 39400, 39700), ('big', 39700, 40200), ('mailbag,', 40200, 41200),
    ('hopping', 41500, 42100), ('off', 42100, 42600), ('with', 42600, 42900), ('zig', 42900, 43300), ('and', 43300, 43600), ('zag.', 43600, 44100),
    ('Knock,', 45200, 45500), ('knock,', 45500, 45800), ('knock,', 45800, 46400), ("who's", 46500, 46700), ('at', 46700, 46900), ('the', 46900, 47000), ('door?', 47000, 47400),
    ("Here's", 48000, 48400), ('the', 48400, 48600), ('card', 48600, 49100), ("you're", 49100, 49300), ('waiting', 49300, 49800), ('for.', 49800, 50400),
    ('Granny', 51400, 52100), ('opens,', 52100, 52800), ('smiles', 52900, 53700), ('so', 53700, 54100), ('wide,', 54100, 54800),
    ('love', 55000, 55600), ('and', 55600, 55900), ('hugs', 55900, 56400), ('from', 56400, 56600), ('Pip', 56600, 57100), ('inside.', 57100, 57900),
    ('Make', 58900, 59400), ('a', 59400, 59500), ('card', 59500, 60000), ('for', 60000, 60200), ('someone', 60200, 60800), ('dear,', 60800, 61400),
    ('send', 61700, 62000), ('them', 62000, 62300), ('love', 62300, 62700), ('and', 62800, 63000), ('lots', 63000, 63500), ('of', 63500, 63600), ('cheer.', 63600, 64200),
    ('Bye-bye.', 65100, 65700),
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
