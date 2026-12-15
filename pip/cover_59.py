"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #59 "Mitten Pairs! Count with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_59 as V
S = V.S

KINDS = ["red", "blue", "green", "yellow", "purple"]

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def snowy(w, h, seed=3):
    bg = S.vgrad((120, 190, 255), (225, 240, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg); rng = random.Random(seed)
    for k in range(int(w * h / 9000)):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(3, 8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 220))
    return bg

def line_of_mittens(img, x0, x1, y, sag, k, numbers=True):
    d = ImageDraw.Draw(img)
    pts = [(x, y + sag * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)) for x in range(int(x0), int(x1) + 1, 8)]
    d.line(pts, fill=(235, 225, 200), width=max(4, int(8 * k)))
    n = 5; step = (x1 - x0 - 60 * k) / n
    for p in range(n):
        cx = x0 + 30 * k + step * (p + 0.5)
        m = step / 2 / S.MW * 1.0
        for side in (-1, 1):
            x = cx + side * step / 4
            yy = y + sag * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
            hh = S.MH * m
            S.draw_mitten(img, KINDS[p], x, yy + hh / 2 - 4, 180 + side * -4, m, side == 1)
            S.peg(ImageDraw.Draw(img), x, yy)
        if numbers:
            by = y + sag * (1 - ((cx - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) + 175 * k
            d = ImageDraw.Draw(img); r = 40 * k
            d.ellipse([cx - r - 6, by - r - 6, cx + r + 6, by + r + 6], fill=S.WHITE)
            d.ellipse([cx - r, by - r, cx + r, by + r], fill=S.MIT[KINDS[p]][0])
            S.outlined(d, (cx, by + 3), str(2 * p + 2), S.font(int(52 * k), True), S.WHITE, stroke=S.DEEP, sw=6, anchor="mm")

def cover():
    W, H = 1080, 1920
    img = snowy(W, H)
    d = ImageDraw.Draw(img)
    d.ellipse([-300, 1380, 800, 1800], fill=(235, 244, 252)); d.ellipse([350, 1400, 1450, 1800], fill=(240, 247, 255))
    d.rectangle([0, 1560, W, H], fill=(246, 250, 255))
    line_of_mittens(img, 40, 1040, 640, 60, 1.25)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.6), 330, 1860)
    # Pip holds up a red mitten pair next to him
    S.draw_mitten(img, "red", 680, 1420, 10, 1.3, False)
    S.draw_mitten(img, "red", 830, 1420, -10, 1.3, True)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 190), "MITTEN", S.font(170, True), (255, 110, 110), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 360), "PAIRS!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 510), "Count in twos!", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (760, 1640), "Sing with Pip", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = snowy(W, H, 5)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 640, W, H], fill=(246, 250, 255))
    line_of_mittens(img, 480, 1270, 330, 40, 0.92)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.0), 220, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (850, 105), "COUNT IN 2s!", S.font(104, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (860, 640), "Mitten pairs!", S.font(70, True), (255, 110, 110), stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
