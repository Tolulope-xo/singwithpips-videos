"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #41 "All Aboard! Pip's Train Ride"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_41 as S

def scene(w, h, rail):
    bg = S.vgrad((255, 200, 205), (175, 220, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = S.random.Random(4); x = -150
    while x < w + 150:
        ww = rng.uniform(380, 620); hh = rng.uniform(50, 120)
        d.ellipse([x, rail - 90 - hh, x + ww, rail - 90 + hh], fill=(180, 222, 190)); x += ww * 0.6
    d.rectangle([0, rail - 90, w, rail], fill=(180, 222, 190))
    d.rectangle([0, rail + 6, w, rail + 34], fill=(170, 160, 150))
    for xx in range(0, w, 64): d.rectangle([xx, rail + 8, xx + 34, rail + 22], fill=(130, 90, 60))
    d.rectangle([0, rail - 2, w, rail + 8], fill=(120, 110, 120))
    d.rectangle([0, rail + 34, w, h], fill=(206, 204, 216))
    d.rectangle([0, rail + 34, w, rail + 48], fill=(245, 245, 250))
    d.rectangle([0, rail + 80, w, rail + 102], fill=(255, 210, 40))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1240)
    S.puffs(img, 1.0, [(0.3, 860, 820), (0.6, 900, 860)], 1.4, 1.5, (-150, -250))
    S.draw_train(img, 1110, 1240, 1.25, 0.6, (1, 2))
    soft_glow(img, 430, 1500, 650, (255, 245, 230), 90)
    S.ticket(img, 820, 1530, 1.05, 1, 1, 1, -10)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 400, 1770)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 220), "ALL ABOARD!", S.font(150, True), S.TR, stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 400), "PIP'S TRAIN RIDE", S.font(110, True), S.WHITE, stroke=S.DEEP, sw=15, anchor="mm")
    S.outlined(d, (540, 540), "a trip to see Grandpa", S.font(66, True), S.YEL, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1850), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 560)
    S.puffs(img, 1.0, [(0.4, 1080, 220)], 1.0, 1.5, (-120, -150))
    S.draw_train(img, 1290, 560, 0.95, 0.6, (1, 2))
    soft_glow(img, 290, 470, 520, (255, 245, 230), 120)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 300, 780)
    d = ImageDraw.Draw(img)
    S.outlined(d, (820, 110), "ALL ABOARD!", S.font(112, True), S.TR, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (820, 240), "TRAIN SONG", S.font(96, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
