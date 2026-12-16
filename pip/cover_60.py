"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #60 "Longest Night! Sing with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_60 as S

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def night_sky(w, h, horizon, seed=3):
    bg = S.vgrad((14, 20, 66), (90, 70, 160), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg); rng = random.Random(seed)
    # warm sunrise glow along the horizon
    y0 = int(horizon - h * 0.3); fr = y0 / h
    c0 = tuple(int(a + (b - a) * fr) for a, b in zip((14, 20, 66), (90, 70, 160)))
    glow = S.vgrad(c0, (255, 170, 120), w, horizon - y0).convert("RGBA")
    bg.alpha_composite(glow, (0, y0))
    d = ImageDraw.Draw(bg)
    for k in range(int(w * h / 6000)):
        x, y = rng.uniform(0, w), rng.uniform(0, horizon * 0.75)
        r = rng.uniform(1.5, 3.5); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
    for k in range(9):
        x, y = rng.uniform(40, w - 40), rng.uniform(30, horizon * 0.7)
        d.polygon(S.star_pts(x, y, rng.uniform(10, 20), 0.45), fill=(255, 230, 110))
    return bg

def hills(img, y, w, h, k=1.0):
    d = ImageDraw.Draw(img)
    d.ellipse([-0.3 * w, y - 60 * k, 0.65 * w, y + 260 * k], fill=(210, 222, 245))
    d.ellipse([0.35 * w, y - 40 * k, 1.3 * w, y + 260 * k], fill=(220, 230, 250))
    d.rectangle([0, y + 100 * k, w, h], fill=(240, 246, 255))

def cover():
    W, H = 1080, 1920
    hz = 1450
    img = night_sky(W, H, hz)
    d = ImageDraw.Draw(img)
    S.glow(img, 760, 820, 300, (255, 250, 210), 90, 6)
    S.big_moon(ImageDraw.Draw(img), 760, 820, 190)
    S.glow(img, 950, hz - 70, 200, (255, 200, 120), 120, 6)
    S.sun_face(ImageDraw.Draw(img), 950, hz - 70, 105, (255, 200, 60), True)
    hills(img, hz, W, H, 1.2)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.6), 560, 1860)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 190), "LONGEST", S.font(170, True), (190, 200, 255), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 360), "NIGHT!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 510), "Winter solstice song", S.font(72, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1150), "Sing with Pip", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    hz = 600
    img = night_sky(W, H, hz, 5)
    S.glow(img, 1170, 330, 160, (255, 250, 210), 90, 6)
    S.big_moon(ImageDraw.Draw(img), 1170, 330, 95)
    S.glow(img, 600, hz - 30, 140, (255, 200, 120), 120, 6)
    S.sun_face(ImageDraw.Draw(img), 600, hz - 30, 80, (255, 200, 60), True)
    hills(img, hz, W, H, 0.6)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.0), 220, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (700, 110), "LONGEST", S.font(110, True), (190, 200, 255), stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (700, 240), "NIGHT!", S.font(110, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (900, 650), "Winter solstice!", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
