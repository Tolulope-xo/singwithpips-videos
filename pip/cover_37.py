"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #37 "Who Moves Like This? Guess with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_37 as S

def scene(w, h, gy):
    bg = S.vgrad((255, 214, 120), (255, 160, 190), w, h).convert("RGBA")
    S.sun_rays(bg, w / 2, gy - 200, (255, 255, 255), 16, 2200, 55)
    d = ImageDraw.Draw(bg)
    d.ellipse([-w * 0.2, gy - 110, w * 0.6, gy + 120], fill=(140, 205, 120)); d.ellipse([w * 0.4, gy - 90, w * 1.2, gy + 140], fill=(120, 195, 105))
    d.rectangle([0, gy, w, h], fill=(105, 180, 95))
    return bg

def soft_glow(img, x, y, r, col=(255, 245, 220), a=140):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    soft_glow(img, cx, bottom - 230 * k, 330 * k)
    spr = S.pip_sprite(120, True, False, True, k)
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def qmark(d, x, y, size, col):
    S.outlined(d, (x, y), "?", S.font(size, True), col, stroke=S.DEEP, sw=max(4, size // 12), anchor="mm")

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1500)
    soft_glow(img, 540, 1150, 900, (255, 245, 220), 120)
    fl = S.flam_img(1.0, 1.25, True); S.comp(img, fl, 880 - fl.width / 2, 1560 - fl.height)
    cr = S.crab_img(0.7, 0.5, 0, 1.0, True); S.comp(img, cr, 215 - cr.width / 2 + 40, 1590 - cr.height)
    spr = S.pip_sprite(120, True, False, True, 1.5); img.alpha_composite(spr, (int(520 - spr.width / 2), int(1560 - spr.height)))
    sn = S.snake_img(4, 1.0, 0.95, 1.2, True); S.comp(img, sn, 560 - sn.width / 2, 1790 - sn.height)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 220), "WHO MOVES", S.font(150, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 390), "LIKE THIS?", S.font(160, True), (255, 150, 200), stroke=S.DEEP, sw=17, anchor="mm")
    for k, (x, c) in enumerate(((330, S.YEL), (540, S.PIPC), (750, (140, 225, 110)))):
        qmark(d, x, 545 + 18 * (k % 2), 110, c)
    S.outlined(d, (540, 1850), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 600)
    S.comp(img, S.flam_img(1.0, 0.72, True), 1150 - 122, 655 - 432)
    S.comp(img, S.crab_img(0.7, 0.5, 0, 0.6, True), 870 - 180, 700 - 180)
    big_pip(img, 270, 730, 1.05)
    d = ImageDraw.Draw(img)
    S.outlined(d, (690, 110), "WHO MOVES", S.font(118, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (690, 250), "LIKE THIS?", S.font(118, True), (255, 150, 200), stroke=S.DEEP, sw=13, anchor="mm")
    qmark(d, 560, 380, 90, S.PIPC)
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
