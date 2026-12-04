"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #38 "Little Helpers, Help with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_38 as S

def scene(w, h, gy):
    bg = S.vgrad((255, 228, 200), (255, 200, 175), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    for x in range(0, w, 140): d.rectangle([x, 0, x + 70, gy], fill=(255, 238, 215))
    d.rectangle([0, gy - 24, w, gy], fill=(255, 255, 255))
    d.rectangle([0, gy, w, h], fill=(205, 150, 100))
    for y in range(gy + 40, h, 60): d.line([(0, y), (w, y)], fill=(185, 130, 82), width=4)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    soft_glow(img, cx, bottom - 230 * k, 340 * k)
    spr = S.pip_apron_sprite(120, True, False, True, k)
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def props(img, x, base, k):
    """watering can + flower pot + sock pair"""
    d = ImageDraw.Draw(img)
    S.pot(d, x, base - 120 * k, k, (110, 160, 220))
    S.plant(img, x, base - 114 * k, 230 * k, 1.0, (255, 110, 120))
    return

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1560)
    soft_glow(img, 540, 1150, 900, (255, 250, 230), 120)
    d = ImageDraw.Draw(img)
    S.pot(d, 860, 1440, 1.25, (110, 160, 220)); S.plant(img, 860, 1446, 330, 1.0, (255, 110, 120))
    d = ImageDraw.Draw(img); S.pot(d, 860, 1440, 1.25, (110, 160, 220))
    S.draw_can(img, 165, 1480, 0, 1.15, 0.7)
    spr = S.pip_apron_sprite(120, True, False, True, 1.5); img.alpha_composite(spr, (int(520 - spr.width / 2), int(1640 - spr.height)))
    S.draw_sock(img, 735, 1585, "red", -14, 1.05); S.draw_sock(img, 830, 1600, "blue", 12, 1.05)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 230), "LITTLE", S.font(170, True), S.YEL, stroke=S.DEEP, sw=17, anchor="mm")
    S.outlined(d, (540, 410), "HELPERS!", S.font(175, True), (255, 150, 200), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 560), "jobs at home with Pip", S.font(66, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1810), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 620)
    d = ImageDraw.Draw(img)
    S.pot(d, 1130, 560, 0.95, (110, 160, 220)); S.plant(img, 1130, 566, 220, 1.0, (255, 110, 120))
    d = ImageDraw.Draw(img); S.pot(d, 1130, 560, 0.95, (110, 160, 220))
    S.draw_can(img, 900, 560, -12, 1.05, 0.7)
    big_pip(img, 280, 735, 1.05)
    d = ImageDraw.Draw(img)
    S.outlined(d, (760, 120), "LITTLE", S.font(124, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (760, 265), "HELPERS!", S.font(124, True), (255, 150, 200), stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
