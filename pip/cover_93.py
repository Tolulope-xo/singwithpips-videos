"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #93 "One Hundred Penguins! Count with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_93 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def little(img, x, base, s, n, j):
    sp = S.kspr(S.HC[n], "up" if j % 2 else "out", True, False, False, s); S.comp(img, sp, x - sp.width / 2, base - sp.height)

def crowd(img, w, y0, y1, dy, dx, s):
    r = 0
    for y in range(y0, y1, dy):
        for j in range(-1, w // dx + 2): little(img, j * dx + (dx // 2 if r % 2 else 0), y, s, (r * 3 + j) % 10, j + r)
        r += 1

def cover(path):
    img = S.vgrad((70, 170, 245), (220, 244, 255), 1080, 1920).convert("RGBA"); crowd(img, 1080, 880, 1640, 105, 158, .86)
    l = S.Lay((0, 1400, 1080, 1920)); S.ground(l, 1590, 14); l.flush(img); S.shadow(img, 540, 1700, 560); big_pip(img, 540, 1690, 1.9)
    d = ImageDraw.Draw(img); title(d, 540, 210, "100", 330, S.YEL, 20); title(d, 540, 480, "PENGUINS!", 172, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.vgrad((70, 170, 245), (220, 244, 255), 1280, 720).convert("RGBA"); crowd(img, 1280, 400, 700, 95, 142, .76); big_pip(img, 960, 712, 1.42)
    d = ImageDraw.Draw(img); title(d, 400, 150, "100", 250, S.YEL, 18); title(d, 400, 610, "PENGUINS!", 128, S.WHITE, 15); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
