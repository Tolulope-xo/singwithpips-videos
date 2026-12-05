"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #40 "Catch a Snowflake! Count with Pip"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_40 as S

def scene(w, h, gy):
    bg = S.vgrad((255, 190, 218), (180, 205, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = S.random.Random(4); x = -150
    while x < w + 150:
        ww = rng.uniform(380, 620); hh = rng.uniform(60, 140)
        d.ellipse([x, gy - 120 - hh, x + ww, gy - 120 + hh], fill=(226, 232, 255)); x += ww * 0.6
    d.rectangle([0, gy - 120, w, gy], fill=(226, 232, 255))
    d.rectangle([0, gy, w, h], fill=(250, 252, 255))
    d.ellipse([-200, gy - 40, w * 0.6, gy + 50], fill=(250, 252, 255)); d.ellipse([w * 0.4, gy - 30, w + 200, gy + 50], fill=(250, 252, 255))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def flake(img, x, y, r, style, face=True):
    im = S.flake_img(r, style, face)
    img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def dots(img, n, box, seed):
    d = ImageDraw.Draw(img); rng = S.random.Random(seed)
    for k in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]); r = rng.uniform(4, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1500)
    dots(img, 60, (0, 600, W, 1450), 3)
    soft_glow(img, 540, 1250, 700, (255, 245, 230), 110)
    for (x, y, r, st) in ((170, 820, 95, 1), (900, 760, 110, 3), (880, 1130, 80, 2), (180, 1170, 70, 4)):
        flake(img, x, y, r, st)
    paste(img, S.chick_img(True).resize((240, 252), S.Image.LANCZOS), 880, 1660)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 500, 1760)
    flake(img, 500, 1060, 70, 0)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 220), "CATCH A", S.font(165, True), (120, 235, 200), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 410), "SNOWFLAKE!", S.font(150, True), S.WHITE, stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 565), "count 1 to 5 with Pip", S.font(66, True), S.YEL, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1840), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 600)
    dots(img, 30, (0, 0, W, 560), 5)
    soft_glow(img, 290, 420, 560, (255, 245, 230), 120)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 290, 760)
    flake(img, 290, 70 + 20, 60, 0)
    for k in range(5):
        flake(img, 600 + 140 * k, 520, 56, k)
        S.outlined(ImageDraw.Draw(img), (640 + 140 * k, 565), str(k + 1), S.font(52, True), S.YEL, stroke=S.DEEP, sw=6, anchor="mm")
    d = ImageDraw.Draw(img)
    S.outlined(d, (875, 125), "CATCH A", S.font(110, True), (120, 235, 200), stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (875, 270), "SNOWFLAKE!", S.font(98, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
