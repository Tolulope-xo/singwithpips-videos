"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #51 "Ice Skating with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_51 as S

def rink(w, h, ice_y):
    bg = S.vgrad((255, 190, 215), (255, 230, 228), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    pts = [(0, ice_y - 120)] + [(x, ice_y - 150 - 40 * math.sin(x / 150) - 20 * math.sin(x / 57)) for x in range(0, w + 40, 40)] + [(w, ice_y), (0, ice_y)]
    d.polygon(pts, fill=(250, 244, 252))
    bg.paste(S.vgrad((210, 238, 255), (160, 205, 245), w, h - ice_y), (0, ice_y))
    d = ImageDraw.Draw(bg)
    d.rectangle([0, ice_y - 50, w, ice_y + 6], fill=(250, 250, 255))
    d.rectangle([0, ice_y - 60, w, ice_y - 46], fill=(255, 130, 160))
    for k in range(6):
        y = ice_y + 60 + k * 50
        d.line([(k * 140 - 100, y), (k * 140 + 200, y - 10)], fill=(235, 248, 255), width=5)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    sp = S.pip_sprite(150, True, False, True, k)
    gear = S.gear_img(boots=True, helmet=True).resize(sp.size, Image.LANCZOS)
    x, y = int(cx - sp.width / 2), int(bottom - sp.height)
    img.alpha_composite(sp, (x, y)); img.alpha_composite(gear, (x, y))

def sparkle_row(img, box, n, seed):
    import random
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        S.sparkle4(d, x, y, rng.uniform(10, 22))

def cover():
    W, H = 1080, 1920
    img = rink(W, H, 1300)
    d = ImageDraw.Draw(img)
    for x, s in ((90, 1.1), (250, 0.85), (860, 0.95), (1010, 1.2)): S.pine(d, x, 1250, s)
    S.fairy_lights(img, 1.0, 640, 0, W, 60, 13, 1)
    soft_glow(img, 540, 1350, 900, (255, 250, 235), 110)
    S.trail(img, 60, 420, 1745, 1.0)
    big_pip(img, 470, 1810, 2.0)
    S.icon(ImageDraw.Draw(img), "medal", 960, 1430, 170)
    sparkle_row(img, (40, 1000, 1040, 1150), 8, 3)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 200), "ICE", S.font(170, True), S.ICE, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 380), "SKATING!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 540), "Sing with Pip!", S.font(74, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = rink(W, H, 520)
    d = ImageDraw.Draw(img)
    for x, s in ((60, 0.7), (1220, 0.8)): S.pine(d, x, 470, s)
    soft_glow(img, 300, 470, 620, (255, 250, 235), 150)
    S.trail(img, 0, 160, 700, 1.0)
    big_pip(img, 290, 712, 1.05)
    S.icon(ImageDraw.Draw(img), "medal", 1120, 570, 170)
    sparkle_row(img, (520, 420, 1260, 700), 7, 5)
    d = ImageDraw.Draw(img)
    S.outlined(d, (800, 120), "ICE", S.font(130, True), S.ICE, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (800, 265), "SKATING!", S.font(130, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (800, 385), "with Pip!", S.font(64, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
