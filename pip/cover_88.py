"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #88 "Going Up! Count to 20 with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_88 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def lift(img, x0, y0, x1, y1, dw):
    """open lift with half-open doors."""
    l = S.Lay((0, 0, img.width, img.height)); l.rr(x0 - 30, y0 - 30, x1 + 30, y1, 34, (170, 60, 80)); l.rr(x0, y0, x1, y1, 14, (236, 246, 255)); w = x1 - x0; [l.line([(x0 + w * f, y0 + 10), (x0 + w * f - 90, y1 - 10)], 28, S.WHITE) for f in (.42, .75)]
    for a, b in ((x0, x0 + dw), (x1 - dw, x1)): l.rr(a, y0, b, y1, 0, (110, 122, 170)); l.rr(a + 6, y0 + 6, b - 6, y1, 0, (186, 198, 232)); l.poly(S.star_pts((a + b) / 2, (y0 + y1) / 2, dw * .36, .5), S.YEL)
    l.flush(img)

def button(img, x, y, n, r, col):
    l = S.Lay((int(x - r - 30), int(y - r - 30), int(x + r + 30), int(y + r + 30))); l.ell(x, y + 5, r + 13, r + 13, S.DEEP); l.ell(x, y, r + 9, r + 9, S.WHITE); l.ell(x, y, r, r, col); l.flush(img); S.outlined(ImageDraw.Draw(img), (x, y), str(n), S.font(int(r * 1.15), True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")

def backdrop(w, h, floor):
    im = Image.new("RGBA", (w, h), (255, 214, 120, 255)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 70, h], fill=(255, 226, 150)) for x in range(0, w, 140)]; d.rectangle([0, floor, w, h], fill=(206, 140, 90)); return im

def cover(path):
    img = backdrop(1080, 1920, 1640); lift(img, 110, 640, 970, 1640, 120); big_pip(img, 540, 1640, 1.95)
    for n, x, y, c in ((11, 170, 720, S.PINK), (14, 160, 1480, S.LEAF), (17, 925, 1480, S.PIPC), (20, 915, 720, S.ORANGE)): button(img, x, y, n, 105, c)
    d = ImageDraw.Draw(img); title(d, 540, 170, "GOING UP!", 190, S.YEL); title(d, 540, 410, "Count to 20", 165, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = backdrop(1280, 720, 660); lift(img, 660, 70, 1230, 660, 80); big_pip(img, 945, 660, 1.22)
    d = ImageDraw.Draw(img); title(d, 312, 120, "GOING UP!", 106, S.YEL, 13); title(d, 312, 300, "to 20!", 170, S.WHITE, 14)
    for n, x, c in ((11, 110, S.PINK), (12, 310, S.LEAF), (13, 510, S.PIPC)): button(img, x, 545, n, 82, c)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
