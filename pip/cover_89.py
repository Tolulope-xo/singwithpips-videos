"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #89 "Day and Night! Sing with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_89 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def big_owl(img, x, base, z, eyes="shut", wing=None):
    n = int(480 * z); S.comp(img, S.owl(eyes, wing, False, 2.0).resize((n, n), Image.LANCZOS), x - n / 2, base - n * 440 / 480)

def backdrop(w, h, hy):
    """sunny daytime hills: owls sleep in the day."""
    k = max(w / 1080, h / 1920); im = S.sky(1); S.clouds(im, 3.0); S.hills(im, 1, 1000)
    im = im.resize((int(1080 * k), int(1920 * k)), Image.LANCZOS); y = min(im.height - h, max(0, int(1000 * k - hy))); return im.crop((0, y, w, y + h))

def limb(img, x0, x1, y, th):
    l = S.Lay((0, int(y - th * 2), img.width, int(y + th * 3))); l.poly([(x0, y - 6), (x1, y - th * .5), (x1, y + th), (x0, y + th * 1.1)], S.WOODS[3]); l.poly([(x0, y), (x1, y - th * .4), (x1, y + th * .5), (x0, y + th * .6)], S.WOODS[2]); [S.leaf(l, x1 - d, y + th * .3, a, th * 2.2) for d, a in ((40, 110), (110, 60))]; l.flush(img)

def cover(path):
    img = backdrop(1080, 1920, 1250); S.sunface(img, 215, 740, 150, 0); limb(img, 470, 1100, 1370, 60); big_owl(img, 760, 1384, 1.36); big_pip(img, 285, 1690, 1.45); S.zzz(img, 1.0, 900, 800, 1.3)
    d = ImageDraw.Draw(img); title(d, 540, 170, "WHO SLEEPS", 155, S.YEL); title(d, 540, 390, "ALL DAY?", 200, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = backdrop(1280, 720, 430); S.sunface(img, 120, 330, 78, 0); limb(img, 640, 1300, 610, 40); big_owl(img, 930, 620, .92); big_pip(img, 370, 706, 1.02); S.zzz(img, 1.0, 1130, 420, 1.0)
    d = ImageDraw.Draw(img); title(d, 640, 105, "WHO SLEEPS ALL DAY?", 98, S.YEL, 13); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
