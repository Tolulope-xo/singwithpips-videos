"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #83 "New Year Countdown! Pop with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_83 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, cx, bottom, s):
    k = 3; sp = S.pip_sprite(120, True, False, True, k); w, h = int(380 * s), int(440 * s)
    S.comp(img, sp.resize((w, h), Image.LANCZOS), cx - w / 2, bottom - h); z = int(300 * .55 * s); S.comp(img, S.item("hat", 0, z), cx - z / 2, bottom - h + 66 * s - z * .88)

def cover(path):
    img = S.backdrop(3).copy(); S.tower_hands(img, 99); S.confetti(img, .9, 0, 2.0, 60, 4, 700)
    for n, x, y, r, a in ((10, 165, 640, 150, 8), (3, 160, 1010, 125, 5), (2, 915, 990, 125, -6), (1, 910, 640, 150, -8)): S.put(img, S.bal(S.BCOL[n], r, 0.0, str(n)), x, y, a)
    big_pip(img, 540, 1620, 2.0)
    for j, (x, y) in enumerate(((90, 1720), (270, 1800), (470, 1770), (650, 1810), (830, 1770), (1010, 1730))): S.put(img, S.bal(S.PLAIN[j], 100), x, y, 12 * (-1) ** j)
    d = ImageDraw.Draw(img); title(d, 540, 165, "NEW YEAR", 170, S.YEL); title(d, 540, 365, "COUNTDOWN!", 130, S.AQUA)
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.backdrop(3).crop((0, 420, 1080, 1028)).resize((1280, 720), Image.LANCZOS).convert("RGBA"); S.confetti(img, .7, 0, 2.0, 40, 4, 200)
    for n, x, y, r, a in ((10, 130, 540, 118, 8), (9, 335, 560, 108, -5), (8, 530, 545, 108, 5), (1, 1185, 180, 92, -8)): S.put(img, S.bal(S.BCOL[n], r, 0.0, str(n)), x, y, a)
    big_pip(img, 900, 790, 1.5); d = ImageDraw.Draw(img); title(d, 325, 115, "NEW YEAR", 104, S.YEL, 14); title(d, 330, 290, "10 to 1!", 160, S.AQUA, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
