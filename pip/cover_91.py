"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #91 "What's Inside? Guess with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_91 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def fruit(img, fn, kind, x, y, s, ang=0): S.put(img, fn(kind, 2.0).resize((int(700 * s), int(700 * s)), Image.LANCZOS), x, y, ang)

def split(img, kind, x, y, s, side): fruit(img, S.whole, kind, x + side * 62 * s, y + 6, s * .97, -side * 8); fruit(img, S.inside, kind, x, y, s, side * 6)

def back(w, h, cx, cy, c1, c2):
    im = Image.new("RGBA", (S.W, S.H)); S.rays(im, .4, c1, c2); k = max(w, h) / 1080 * 1.25; b = im.resize((int(1080 * k), int(1920 * k)), Image.LANCZOS); x, y = int(540 * k - cx), int(720 * k - cy); x = max(0, min(x, b.width - w)); y = max(0, min(y, b.height - h)); return b.crop((x, y, x + w, y + h))

def cover(path):
    img = back(1080, 1920, 540, 1000, (255, 196, 70), (255, 212, 104))
    fruit(img, S.inside, "coco", 160, 1500, .42); fruit(img, S.inside, "dragon", 915, 1500, .42)
    [split(img, "melon", 540 + s * 262, 850, .80, s) for s in (-1, 1)]; big_pip(img, 540, 1650, 1.55)
    d = ImageDraw.Draw(img); title(d, 540, 190, "WHAT'S", 200, S.YEL); title(d, 540, 430, "INSIDE?", 224, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = back(1280, 720, 640, 420, (92, 88, 200), (112, 106, 220))
    split(img, "melon", 235, 450, .62, -1); split(img, "kiwi", 1045, 450, .62, 1); big_pip(img, 640, 712, 1.12)
    d = ImageDraw.Draw(img); title(d, 640, 105, "WHAT'S INSIDE?", 140, S.YEL, 14); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
