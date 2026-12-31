"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #90 "Raindrop Trip! Sing with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_90 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip in yellow boots, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.booted(S.pip_sprite, 120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def big_dot(img, x, y, z, kind="dot", ang=0):
    o = S.drop(kind, "joy", "up", 2.0).resize((int(360 * z), int(400 * z)), Image.LANCZOS); S.put(img, o, x, y - 40 * z, ang)

def backdrop(w, h, hy):
    k = max(w / 1080, h / 1920); im = S.sky("land"); S.hills(im, S.GRASS, 1100, 3)
    im = im.resize((int(1080 * k), int(1920 * k)), Image.LANCZOS); y = min(im.height - h, max(0, int(1100 * k - hy))); return im.crop((0, y, w, y + h))

def pool(img, x, y, rx, ry): l = S.Lay((0, int(y - ry - 10), img.width, min(img.height, int(y + ry + 10)))); S.puddle(l, x, y, rx, ry); l.flush(img)

def cover(path):
    img = backdrop(1080, 1920, 1120); S.sunface(img, 150, 650, 95, 0, True); S.bigcloud(img, 740, 680, .62, .55, 0); pool(img, 520, 1620, 500, 100); big_pip(img, 350, 1650, 1.72); big_dot(img, 820, 1290, 1.45, "dot", -8)
    [big_dot(img, x, y, z, k) for x, y, z, k in ((600, 890, .42, "teal"), (960, 930, .42, "lilac"))]; d = ImageDraw.Draw(img); title(d, 540, 170, "WHERE DOES", 146, S.YEL); title(d, 540, 390, "RAIN GO?", 208, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = backdrop(1280, 720, 430); S.sunface(img, 110, 300, 66, 0, True); S.bigcloud(img, 1010, 300, .4, .55, 0); pool(img, 640, 655, 560, 52); big_pip(img, 400, 690, 1.12); big_dot(img, 830, 500, .98, "dot", -8); big_dot(img, 1130, 520, .4, "teal")
    d = ImageDraw.Draw(img); title(d, 640, 100, "WHERE DOES RAIN GO?", 98, S.YEL, 13); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
