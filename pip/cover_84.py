"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #84 "Pack My Bag! School Day with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_84 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def pip_in_bag(img, x, base, s):
    """big happy Pip popping out of the open red bag (hi-res sprite)."""
    w, h = int(600 * s), int(720 * s); X, Y = x - w / 2, base - h
    S.shadow(img, x, base, 560 * s); S.comp(img, S.bag_img("back").resize((w, h), Image.LANCZOS), X, Y)
    p = S.pip_sprite(120, True, False, True, 3); z = 1.06 * s; pw, ph = int(380 * z), int(440 * z); S.comp(img, p.resize((pw, ph), Image.LANCZOS), x - pw / 2, Y + 340 * s - ph + 60 * s)
    S.comp(img, S.bag_img("mouth", 2).resize((w, h), Image.LANCZOS), X, Y)

def cover(path):
    img = S.backdrop(4).copy(); pip_in_bag(img, 540, 1640, 1.32)
    for n, x, y, z, a in (("lunch", 165, 800, 290, -12), ("book", 915, 800, 280, 12), ("full", 130, 1190, 280, -10), ("blanket", 950, 1190, 270, 10)): S.put(img, S.item(n, 0, z), x, y, a)
    d = ImageDraw.Draw(img); title(d, 540, 165, "PACK", 215, S.YEL); title(d, 540, 390, "MY BAG!", 215, S.AQUA)
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.backdrop(1).crop((0, 560, 1080, 1168)).resize((1280, 720), Image.LANCZOS).convert("RGBA"); pip_in_bag(img, 930, 860, 1.05)
    for n, x, y, z, a in (("lunch", 125, 560, 220, -10), ("full", 325, 555, 230, 6), ("book", 520, 560, 210, -6)): S.put(img, S.item(n, 0, z), x, y, a)
    d = ImageDraw.Draw(img); title(d, 320, 120, "PACK", 165, S.YEL, 14); title(d, 330, 310, "MY BAG!", 128, S.AQUA, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
