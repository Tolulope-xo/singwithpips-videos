"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #50 "Wrap the Presents! Count with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_50 as S

def room(w, h, floor_y):
    bg = S.vgrad((255, 200, 210), (255, 236, 224), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    S.stripes(d, (0, 0, w, floor_y), (255, 215, 222), 90, 34)
    d.rectangle([0, floor_y, w, h], fill=(215, 160, 120))
    d.rectangle([0, floor_y - 10, w, floor_y + 10], fill=(190, 135, 100))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def gift(img, th, x, base, w, h, **kw):
    S.put_gift(img, th, x, base, w, h, joy=True, **kw)

def badge(img, x, y, n, col, r=40):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=S.WHITE)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    S.outlined(d, (x, y + 2), str(n), S.font(int(r * 1.35), True), S.WHITE, stroke=S.DEEP, sw=5, anchor="mm")

def cover():
    W, H = 1080, 1920
    img = room(W, H, 1500)
    d = ImageDraw.Draw(img)
    S.bunting(d, 620, [S.RED, S.PIPC, S.GREEN, S.YEL], 0, W, 9, 50)
    S.xmas_tree(d, 870, 1520, 1.15, True, 3)
    soft_glow(img, 420, 1350, 900, (255, 250, 235), 110)
    gift(img, "yellow", 750, 1800, 300, 230, tag=True)
    gift(img, "blue", 750, 1574, 200, 150, bow=1.0)
    gift(img, "green", 970, 1800, 150, 116, star=True)
    gift(img, "red", 970, 1688, 116, 90, bow=1.0)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(320 - sp.width / 2), int(1800 - sp.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 200), "WRAP THE", S.font(150, True), (255, 110, 110), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 370), "PRESENTS!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 530), "Count to 5 with Pip!", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1870), "Sing with Pip", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = room(W, H, 600)
    soft_glow(img, 290, 470, 620, (255, 250, 235), 150)
    gift(img, "yellow", 860, 705, 200, 150, tag=True)
    gift(img, "blue", 1080, 705, 170, 130, bow=1.0)
    gift(img, "red", 860, 557, 130, 100, bow=1.0)
    gift(img, "green", 690, 705, 120, 92, star=True)
    sp = S.pip_sprite(120, True, False, True, 1.2)
    img.alpha_composite(sp, (int(250 - sp.width / 2), int(735 - sp.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (690, 105), "WRAP THE", S.font(110, True), (255, 110, 110), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 235), "PRESENTS!", S.font(124, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 345), "Count with Pip!", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
