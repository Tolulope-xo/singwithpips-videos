"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #85 "Seven Days! Grow a Bean with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_85 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.shadow(img, x, base, 270 * z); S.comp(img, S.pip_sprite(120, True, False, True, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def cover(path):
    img = S.garden(4, 1480).copy(); l = S.Lay((500, 500, 1080, 1520)); S.vine(l, 800, 1464, 830, 26, 34, 185, (1,) * 7); l.ell(800, 1458, 170, 26, S.SOIL); l.flush(img)
    big_pip(img, 330, 1490, 1.75); S.put(img, S.bean("joy", 300), 800, 1640)
    d = ImageDraw.Draw(img); title(d, 540, 165, "7 DAYS!", 235, S.YEL); title(d, 540, 400, "GROW A BEAN", 130, S.AQUA)
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.garden(4, 1480).crop((0, 980, 1080, 1588)).resize((1280, 720), Image.LANCZOS).convert("RGBA"); l = S.Lay((0, 0, 1080, 720)); S.vine(l, 700, 600, 440, 22, 26, 150, (1,) * 4); l.ell(700, 598, 150, 24, S.SOIL); l.flush(img)
    big_pip(img, 1010, 700, 1.42); S.put(img, S.bean("joy", 290), 240, 535)
    d = ImageDraw.Draw(img); title(d, 318, 130, "7 DAYS!", 138, S.YEL, 14); title(d, 312, 300, "GROW!", 150, S.AQUA, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
