"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #53 "Whose Tail? Guess with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_53 as S

def sunburst(w, h, cx, cy, floor_y):
    bg = S.vgrad((180, 120, 230), (255, 170, 200), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    R = max(w, h) * 1.5
    for k in range(0, 24, 2):
        d.pieslice([cx - R, cy - R, cx + R, cy + R], k * 15, k * 15 + 7.5, fill=(205, 150, 240))
    d.rectangle([0, floor_y, w, h], fill=(120, 200, 120))
    d.ellipse([-200, floor_y - 50, w + 200, floor_y + 60], fill=(140, 215, 130))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    sp = S.pip_sprite(120, True, False, True, k)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(bottom - sp.height)))

def hi_tail(kind, q, k):
    size, piv = S.TAIL_CANVAS[kind]
    spr = S.aa_layer((int(size[0] * k), int(size[1] * k)), lambda d, ss: S.tail_draw(d, ss * k, kind, q))
    return spr, (piv[0] * k, piv[1] * k)

def hedge_with_fan(img, cx, bottom, k):
    spr, piv = hi_tail("peacock", 1.0, k)
    hed = S.hedge_img().resize((int(490 * k * 0.75), int(390 * k * 0.75)), Image.LANCZOS)
    top = bottom - hed.height
    img.alpha_composite(spr, (int(cx - piv[0]), int(top + 40 * k - piv[1])))
    img.alpha_composite(hed, (int(cx - hed.width / 2), int(top)))

def qmark(d, x, y, r, col):
    d.ellipse([x - r, y - r, x + r, y + r], fill=S.WHITE, outline=col, width=max(4, int(r * 0.09)))
    S.outlined(d, (x, y + r * 0.06), "?", S.font(int(r * 1.3), True), col, stroke=S.DEEP, sw=6, anchor="mm")

def cover():
    W, H = 1080, 1920
    img = sunburst(W, H, 540, 1000, 1560)
    soft_glow(img, 520, 1250, 900, (255, 245, 255), 110)
    hedge_with_fan(img, 760, 1640, 1.25)
    big_pip(img, 330, 1800, 1.6)
    d = ImageDraw.Draw(img)
    qmark(d, 760, 900, 80, (60, 190, 170))
    S.outlined(d, (540, 240), "WHOSE", S.font(200, True), S.YEL, stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 440), "TAIL?", S.font(230, True), (255, 130, 150), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 620), "Guess with Pip!", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = sunburst(W, H, 300, 400, 650)
    soft_glow(img, 300, 470, 620, (255, 245, 255), 140)
    hedge_with_fan(img, 1040, 720, 0.78)
    big_pip(img, 270, 712, 1.05)
    d = ImageDraw.Draw(img)
    S.outlined(d, (690, 150), "WHOSE", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 300), "TAIL?", S.font(160, True), (255, 130, 150), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 430), "Guess!", S.font(90, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
