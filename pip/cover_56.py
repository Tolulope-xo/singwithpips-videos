"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #56 "Pip Builds an Igloo!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_56 as S

def scene(w, h, floor_y, seed=3):
    bg = S.vgrad((140, 205, 250), (230, 244, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    for k in range(7):
        x = k * w / 5 + rng.uniform(-40, 40); r = w * 0.17
        d.ellipse([x - r, floor_y - h * 0.05 - rng.uniform(0, 30), x + r, floor_y + r], fill=(222, 236, 252))
    d.rectangle([0, floor_y, w, h], fill=(246, 250, 255))
    for k in range(10):
        x = k * w / 8; d.ellipse([x - w * 0.11, floor_y - 30, x + w * 0.11, floor_y + 40], fill=(246, 250, 255))
    for k in range(60):
        x, y, r = rng.uniform(0, w), rng.uniform(0, floor_y), rng.uniform(3, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1380)
    S.draw_igloo(img, 0, 700, 1420, 360, 400, None, door=1.0, glow=0.3)
    S.lantern(img, 700, 1330, 0.7, 1.0, 0)
    # soft_glow(img, 330, 1400, 800, (255, 250, 235), 90)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.5), 330, 1830)
    d = ImageDraw.Draw(img)
    S.snow_block(d, 860, 1740, 220, 140)
    S.outlined(d, (540, 220), "PIP BUILDS", S.font(150, True), (150, 215, 255), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 400), "AN IGLOO!", S.font(180, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 560), "A snowy story song", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1880), "Sing with Pip", S.font(64, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 560, 5)
    S.draw_igloo(img, 0, 1020, 650, 230, 260, None, door=1.0, glow=0.3)
    S.lantern(img, 1020, 600, 0.45, 1.0, 0)
    # soft_glow(img, 250, 470, 620, (255, 250, 235), 150)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.25), 240, 745)
    d = ImageDraw.Draw(img)
    S.outlined(d, (690, 110), "BUILD AN", S.font(110, True), (150, 215, 255), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 250), "IGLOO!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
