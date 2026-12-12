"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #54 "Ring the Bells! Count with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_54 as S

def sky(w, h, floor_y, seed=3):
    bg = S.vgrad((70, 160, 180), (180, 228, 232), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    S.stars_field(d, 40, (0, 0, w, floor_y - 200), seed, 3)
    rng = random.Random(seed)
    for k in range(60):
        x, y, r = rng.uniform(0, w), rng.uniform(0, floor_y), rng.uniform(3, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    d.ellipse([-w * 0.2, floor_y - 90, w * 0.6, floor_y + 200], fill=(228, 240, 250))
    d.ellipse([w * 0.4, floor_y - 70, w * 1.2, floor_y + 220], fill=(235, 244, 252))
    d.rectangle([0, floor_y, w, h], fill=(242, 248, 253))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def rings(img, x, y, r0, col, n=3, width=10, step=40):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(n):
        r = r0 + j * step; a = int(230 * (1 - j / (n + 0.5)))
        for a0, a1 in ((145, 215), (-35, 35)):
            ld.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col + (a,), width=width)
    img.alpha_composite(lay)

def cover():
    W, H = 1080, 1920
    img = sky(W, H, 1520)
    d = ImageDraw.Draw(img)
    S.pine(d, 90, 1500, 0.9, (40, 120, 100)); S.pine(d, 1000, 1520, 1.0, (35, 110, 95))
    soft_glow(img, 420, 1300, 900, (255, 250, 235), 110)
    soft_glow(img, 800, 900, 500, (255, 230, 140), 120)
    rings(img, 800, 1000, 220, (255, 255, 255), 3, 12, 45)
    S.draw_bell(img, S.GOLDB, 330, 800, 760, -10, "tower", joy=True)
    for k, x in zip((0, 1, 3), (620, 785, 950)):
        S.draw_bell(img, S.HB_COLS[k], 150, x, 1800 - S.bell_bottom(150, "hand") + 4, 6 * (k % 2 * 2 - 1), "hand", joy=True)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(310 - sp.width / 2), int(1800 - sp.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 200), "RING THE", S.font(150, True), (255, 200, 60), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 370), "BELLS!", S.font(190, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 530), "Count to 10 with Pip!", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1870), "Sing with Pip", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = sky(W, H, 620, 5)
    soft_glow(img, 270, 470, 620, (255, 250, 235), 150)
    soft_glow(img, 1080, 360, 380, (255, 230, 140), 130)
    rings(img, 1080, 420, 150, (255, 255, 255), 3, 9, 32)
    S.draw_bell(img, S.GOLDB, 230, 1080, 200, -10, "tower", joy=True)
    for k, x in enumerate((670, 790, 910)):
        S.draw_bell(img, S.HB_COLS[k], 90, x, 712 - S.bell_bottom(90, "hand"), 6 * (k % 2 * 2 - 1), "hand", joy=True)
    sp = S.pip_sprite(120, True, False, True, 1.2)
    img.alpha_composite(sp, (int(250 - sp.width / 2), int(735 - sp.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (690, 110), "RING THE", S.font(110, True), (255, 200, 60), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 245), "BELLS!", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (690, 360), "Count to 10!", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
