"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #87 "Alphabet Soup! Cook with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_87 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def bowl(img, cx, top, w, part):
    """the giant bowl, drawn on its own sheet and scaled."""
    sh = Image.new("RGBA", (1080, 1300), (0, 0, 0, 0)); S.bowl_parts(sh, 0, 540, 960, 440, part); k = w / 900; sh = sh.crop((90, 850, 990, 1240)); S.comp(img, sh.resize((int(900 * k), int(390 * k)), Image.LANCZOS), cx - 450 * k, top)

def cover(path):
    img = S.room(0).resize((1296, 2304), Image.LANCZOS).crop((108, 230, 1188, 2150)).copy()
    bowl(img, 540, 1160, 1040, "back"); big_pip(img, 540, 1530, 1.85)
    for ch, x, y, z, a in (("A", 150, 780, 270, 12), ("B", 160, 1110, 260, -8), ("C", 925, 780, 270, -12), ("Z", 920, 1110, 260, 10)): S.let(img, ch, x, y, z, a)
    bowl(img, 540, 1160, 1040, "front"); d = ImageDraw.Draw(img); title(d, 540, 170, "ALPHABET", 190, S.YEL); title(d, 540, 420, "SOUP!", 270, S.WHITE)
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.cloth(0).crop((0, 0, 1080, 608)).resize((1280, 720), Image.LANCZOS)
    bowl(img, 860, 400, 740, "back"); big_pip(img, 860, 640, 1.3)
    for ch, x, y, z, a in (("A", 610, 330, 180, 12), ("B", 1110, 130, 180, -10), ("C", 1160, 360, 180, 10)): S.let(img, ch, x, y, z, a)
    bowl(img, 860, 400, 740, "front"); d = ImageDraw.Draw(img); title(d, 300, 120, "ALPHABET", 100, S.YEL, 13); title(d, 270, 270, "SOUP!", 150, S.WHITE, 14)
    for ch, x, a in (("X", 110, -10), ("Y", 270, 6), ("Z", 430, -6)): S.let(img, ch, x, 540, 200, a)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
