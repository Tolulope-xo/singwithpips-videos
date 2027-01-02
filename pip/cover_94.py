"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #94 "Flip My Coat! Get Dressed with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import math
import song_94 as S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def rays(w, h, cx, cy):
    img = Image.new("RGBA", (w * 2, h * 2), (255, 224, 110, 255)); d = ImageDraw.Draw(img)
    for k in range(24): a = k * math.tau / 24; d.polygon([(2 * cx, 2 * cy)] + [(2 * cx + 5000 * math.cos(a + e), 2 * cy + 5000 * math.sin(a + e)) for e in (0, .13)], fill=(255, 208, 70))
    return img.resize((w, h), Image.LANCZOS)

def hero(img, x, g, z):
    """Pip in the flipped-on coat, flippers up, with a swoosh over the head (hi-res sprites, scale z)."""
    l = S.Lay((0, 0, img.width, img.height)); cy = g - 250 * z; R = 262 * z
    for e, c in ((9 * z, S.WHITE), (0, S.PINK)):
        l.arc(x, cy, R, 205, 318, 30 * z + 2 * e, c); a = math.radians(318); px, py = x + R * math.cos(a), cy + R * math.sin(a); tx, ty = -math.sin(a), math.cos(a); nx, ny = math.cos(a), math.sin(a); k = 46 * z + 1.3 * e
        l.poly([(px - nx * k - tx * e, py - ny * k - ty * e), (px + nx * k - tx * e, py + ny * k - ty * e), (px + tx * (62 * z + 1.8 * e), py + ty * (62 * z + 1.8 * e))], c)
    l.flush(img); p = S.dspr(120, True, False, False, None, 2, "on", 0, 2).resize((int(500 * z), int(560 * z)), Image.LANCZOS); S.comp(img, p, x - p.width / 2, g + 8 + S.PD * z - p.height)

def stars(img, pts):
    d = ImageDraw.Draw(img); [d.polygon(S.star_pts(x, y, r, .5, a), fill=c) for x, y, r, a, c in pts]

def cover(path):
    img = rays(1080, 1920, 540, 1150); l = S.Lay((0, 1500, 1080, 1920)); l.rr(-20, 1560, 1100, 1940, 0, (110, 190, 240)); l.rr(-20, 1540, 1100, 1566, 0, S.WHITE); l.flush(img); S.shadow(img, 540, 1690, 560)
    stars(img, [(95, 760, 46, .2, S.PINK), (985, 760, 52, -.2, S.WHITE), (110, 1260, 34, .5, S.WHITE), (985, 1240, 38, .1, S.PINK)]); hero(img, 540, 1680, 1.72)
    d = ImageDraw.Draw(img); title(d, 540, 190, "FLIP MY", 210, S.WHITE, 20); title(d, 540, 420, "COAT!", 270, (90, 235, 220), 22); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = rays(1280, 720, 930, 420); stars(img, [(640, 120, 34, .2, S.PINK), (1220, 110, 34, -.2, S.WHITE), (1215, 620, 28, .5, S.PINK)]); hero(img, 930, 690, 1.24)
    d = ImageDraw.Draw(img); title(d, 330, 210, "FLIP MY", 138, S.WHITE, 16); title(d, 330, 420, "COAT!", 190, (90, 235, 220), 18); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
