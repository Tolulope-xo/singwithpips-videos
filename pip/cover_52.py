"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #52 "Achoo! Pip's Sneeze Song!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_52 as S

def sunburst(w, h, cx, cy, floor_y):
    bg = S.vgrad((255, 236, 150), (255, 222, 160), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    R = max(w, h) * 1.5
    for k in range(0, 24, 2):
        d.pieslice([cx - R, cy - R, cx + R, cy + R], k * 15, k * 15 + 7.5, fill=(255, 245, 195))
    d.rectangle([0, floor_y, w, h], fill=(240, 190, 130))
    d.rectangle([0, floor_y, w, floor_y + 16], fill=(235, 200, 140))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k, pose=None):
    sp = S.pip_sprite(120 if pose is None else 20, pose is None, pose is not None, pose is None, k, pose)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(bottom - sp.height)))
    return int(cx - sp.width / 2), int(bottom - sp.height)

def germs(img, box, n, r, seed):
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    for k in range(n):
        S.germ(d, rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]), r * rng.uniform(0.8, 1.2), S.GERM_COLS[k % 4], k)

def cover():
    W, H = 1080, 1920
    img = sunburst(W, H, 540, 1000, 1500)
    soft_glow(img, 520, 1250, 900, (255, 250, 235), 120)
    d = ImageDraw.Draw(img)
    S.tissue_box(d, 880, 1640, 1.5, 1.0)
    big_pip(img, 520, 1760, 2.0, "elbow")
    S.sneeze_fx(img, 0.2, 0.0, 330, 1250, 0.8, -1)
    germs(img, (90, 1050, 300, 1250), 5, 34, 3)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 230), "ACHOO!", S.font(220, True), (255, 150, 110), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 450), "Use your", S.font(120, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (540, 590), "elbow!", S.font(140, True), S.PIPC, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (540, 730), "Sing with Pip!", S.font(70, True), S.YEL, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = sunburst(W, H, 330, 400, 620)
    soft_glow(img, 330, 470, 620, (255, 250, 235), 150)
    big_pip(img, 330, 712, 1.05, "elbow")
    S.sneeze_fx(img, 0.2, 0.0, 225, 470, 0.8, -1)
    germs(img, (40, 330, 150, 470), 4, 22, 5)
    d = ImageDraw.Draw(img)
    S.tissue_box(d, 1150, 690, 0.9, 1.0)
    S.outlined(d, (810, 150), "ACHOO!", S.font(150, True), (255, 150, 110), stroke=S.DEEP, sw=15, anchor="mm")
    S.outlined(d, (810, 310), "Use your", S.font(96, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    S.outlined(d, (810, 435), "elbow!", S.font(110, True), S.PIPC, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
