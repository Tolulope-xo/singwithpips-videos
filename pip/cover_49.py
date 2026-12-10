"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #49 "Feed the Birds with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_49 as S

def garden(w, h, horizon):
    bg = S.vgrad((150, 205, 250), (232, 245, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.ellipse([-w * 0.3, horizon - 160, w * 0.6, horizon + 160], fill=(185, 215, 205))
    d.ellipse([w * 0.35, horizon - 180, w * 1.3, horizon + 160], fill=(175, 210, 200))
    d.rectangle([0, horizon, w, h], fill=(205, 228, 218))
    S.frost_tufts(d, int(w / 25), horizon + 20, h, 4)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def bird(img, kind, x, feet, k, flip=False, wing=0, beak=True):
    spr = S.bird_img(kind, wing, beak, False, True, k)
    if flip: spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    ox = (140 if not flip else S.BW - 140) * k
    img.alpha_composite(spr, (int(x - ox), int(feet - 252 * k)))

def branch_feeder(img, fx, by, x0, x1, level=1.0):
    d = ImageDraw.Draw(img)
    col = (120, 88, 70)
    d.polygon([(x0, by - 14), (x1, by - 6), (x1, by + 6), (x0, by + 18)], fill=col)
    d.line([(x0, by - 16), (x1, by - 8)], fill=(245, 250, 255), width=5)
    return S.tube_feeder(d, fx, by, level)

def cover():
    W, H = 1080, 1920
    img = garden(W, H, 1150)
    soft_glow(img, 460, 1350, 900, (255, 250, 235), 120)
    perch = branch_feeder(img, 880, 720, 1080, 260)
    bird(img, "cardinal", 600, 716, 1.0, flip=True)
    bird(img, "sparrow", 350, 718, 0.6, flip=False)
    bird(img, "chickadee", 745, perch, 0.52, flip=False)
    bird(img, "woodpecker", 860, 1560, 0.8, flip=True)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(400 - sp.width / 2), int(1785 - sp.height)))
    d = ImageDraw.Draw(img)
    S.seed_dots(d, (120, 1745, 760, 1785), 30, 3, 9)
    S.outlined(d, (540, 200), "FEED THE", S.font(150, True), (255, 170, 80), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 370), "BIRDS!", S.font(180, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 530), "Sing along: tweet, tweet!", S.font(64, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1870), "Sing with Pip", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = garden(W, H, 470)
    soft_glow(img, 300, 470, 620, (255, 250, 235), 150)
    perch = branch_feeder(img, 1150, 400, 1280, 660, 1.0)
    bird(img, "cardinal", 1030, 404, 0.82, flip=True)
    bird(img, "chickadee", 1035, perch, 0.48, flip=False)
    bird(img, "sparrow", 830, 410, 0.5, flip=False)
    sp = S.pip_sprite(120, True, False, True, 1.2)
    img.alpha_composite(sp, (int(260 - sp.width / 2), int(735 - sp.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (650, 110), "FEED THE", S.font(110, True), (255, 170, 80), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (640, 245), "BIRDS!", S.font(130, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
