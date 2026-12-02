"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #34 "Happy Hanukkah with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_34 as S

def room(w, h, gy):
    bg = S.vgrad((45, 65, 170), (140, 175, 255), w, h).convert("RGBA"); d = ImageDraw.Draw(bg)
    S.stars_field(d, int(w * h / 9000), (0, 0, w, gy), 4, 4)
    d.rectangle([0, gy, w, h], fill=(120, 150, 230))
    d.ellipse([-w * 0.2, gy - 40, w * 1.2, gy + 140], fill=(150, 180, 245))
    return bg

def soft_glow(img, x, y, r, col=(255, 210, 120), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    soft_glow(img, cx, bottom - 230 * k, 330 * k, (255, 255, 225), 110)
    spr = S.pip_sprite(120, True, False, True, k)
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = room(W, H, 1330)
    soft_glow(img, 540, 690, 560, (255, 210, 120), 150)
    S.draw_menorah(img, 0.4, 540, 720, 72, [-1] * 8, -1, glow_on=False)
    S.paste_dreidel(img, 1.0, 860, 1560, 0.95, 14)
    d = ImageDraw.Draw(img)
    for k in range(4): S.coin(d, 700 + k * 48, 1585 - (k % 2) * 16, 26)
    S.doughnut(d, 905, 1660, 52)
    big_pip(img, 320, 1730, 1.4)
    d = ImageDraw.Draw(img)
    for k in range(6):
        S.sparkle4(d, [120, 960, 200, 900, 470, 640][k], [700, 640, 1000, 980, 560, 600][k], 24)
    S.outlined(d, (540, 210), "HAPPY", S.font(180, True), (140, 210, 255), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 400), "HANUKKAH!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=17, anchor="mm")
    S.outlined(d, (540, 1800), "Sing with Pip", S.font(84, True), (255, 255, 255), stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = room(W, H, 600)
    soft_glow(img, 900, 370, 380, (255, 210, 120), 160)
    S.draw_menorah(img, 0.4, 900, 400, 44, [-1] * 8, -1, glow_on=False)
    S.paste_dreidel(img, 1.0, 640, 690, 0.6, -10)
    d = ImageDraw.Draw(img)
    S.doughnut(d, 1150, 655, 44); S.doughnut(d, 1060, 668, 40)
    big_pip(img, 245, 715, 0.95)
    d = ImageDraw.Draw(img)
    S.outlined(d, (640, 95), "HAPPY HANUKKAH!", S.font(118, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (560, 215), "Sing with Pip", S.font(66, True), (255, 255, 255), stroke=S.DEEP, sw=8, anchor="mm")
    for k in range(4): S.sparkle4(d, [520, 760, 1200, 600][k], [330, 300, 300, 450][k], 18)
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
