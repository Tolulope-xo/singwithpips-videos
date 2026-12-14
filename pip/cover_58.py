"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #58 "Animal Riddles with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_58 as V
S = V.S

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def sunburst(w, h, cx, cy, col):
    c1, c2 = S.lighter(col, 70), S.lighter(col, 40)
    bg = Image.new("RGBA", (w, h), c1 + (255,)); d = ImageDraw.Draw(bg)
    for k in range(0, 28, 2):
        a0 = 2 * math.pi * k / 28; a1 = 2 * math.pi * (k + 1) / 28
        d.polygon([(cx, cy), (cx + 3000 * math.cos(a0), cy + 3000 * math.sin(a0)), (cx + 3000 * math.cos(a1), cy + 3000 * math.sin(a1))], fill=c2)
    return bg

def framed(img, pic, x, y, size):
    d = ImageDraw.Draw(img); fb = int(size * 0.07)
    d.rounded_rectangle([x - fb + 10, y - fb + 14, x + size + fb + 10, y + size + fb + 14], 30, fill=(60, 40, 90))
    d.rounded_rectangle([x - fb, y - fb, x + size + fb, y + size + fb], 30, fill=(240, 180, 40))
    n = 36; per = 4 * (size + fb)
    for k in range(n):
        s = per * k / n; L = size + fb
        x0, y0 = x - fb / 2, y - fb / 2
        if s < L: p = (x0 + s, y0)
        elif s < 2 * L: p = (x0 + L, y0 + s - L)
        elif s < 3 * L: p = (x0 + L - (s - 2 * L), y0 + L)
        else: p = (x0, y0 + L - (s - 3 * L))
        r = fb * 0.32
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 250, 200) if k % 2 == 0 else (210, 160, 60))
    img.alpha_composite(pic.resize((size, size), Image.LANCZOS), (int(x), int(y)))

def grid():
    return S.outro_grid()

def cover():
    W, H = 1080, 1920
    img = sunburst(W, H, 540, 900, S.YEL)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1480, W, H], fill=(150, 100, 40)); d.rectangle([0, 1470, W, 1486], fill=(255, 215, 90))
    framed(img, grid(), 280, 600, 520)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.4), 330, 1890)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 200), "ANIMAL", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 370), "RIDDLES!", S.font(170, True), (255, 150, 200), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 520), "Who am I?", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (790, 1640), "Sing with Pip", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = sunburst(W, H, 980, 360, S.YEL)
    framed(img, grid(), 760, 110, 470)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.0), 165, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (530, 150), "WHO", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (530, 300), "AM I?", S.font(140, True), (255, 150, 200), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 430), "Animal riddles", S.font(56, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
