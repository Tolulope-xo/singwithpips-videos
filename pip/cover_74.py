"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #74 "Over, Under! Fly with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_74 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 7, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def cover(path):
    img = S.sky("intro").copy(); S.glows(img, [(540, 1000, 620, (255, 230, 170), 110)]); m = S.moon_img(False).resize((860, 860), Image.LANCZOS); S.comp(img, m, 110, 590); d = ImageDraw.Draw(img)
    d.ellipse([-500, 1440, 900, 3000], fill=(230, 214, 250)); d.ellipse([200, 1480, 1700, 3000], fill=(244, 232, 255))
    for x, s in ((80, 1.2), (1000, 1.3), (880, 0.9)): S.pine(d, x, 1600, s, (74, 60, 140), (230, 220, 255))
    S.snowfall(img, 1.0, 40); S.trail(img, 1.0, 330, 1230, 34, 560, 1.7); S.draw_sleigh(img, 0.1, 545, 1130, 1.10, 8, arms=True, joy=True, mouth=True); d = ImageDraw.Draw(img)
    title(d, 540, 180, "OVER,", 230, (255, 140, 80), 15); title(d, 540, 400, "UNDER!", 230, S.AQUA, 15)
    S.outlined(d, (540, 565), "Where will Pip fly?", S.font(82, True), S.YEL, stroke=S.DEEP, sw=11, anchor="mm")
    S.outlined(d, (540, 1770), "Sing with Pip!", S.font(108, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    big = S.sky("intro").copy(); S.glows(big, [(760, 760, 420, (255, 230, 170), 110)]); img = big.resize((1280, 2275)).crop((0, 700, 1280, 1420)).convert("RGBA")
    m = S.moon_img(False); S.comp(img, m, 640, 60); d = ImageDraw.Draw(img); d.ellipse([-200, 600, 800, 1100], fill=(230, 214, 250)); d.ellipse([500, 630, 1500, 1200], fill=(244, 232, 255))
    for x, s in ((60, 0.8), (190, 0.55), (1262, 0.7)): S.pine(d, x, 690, s, (74, 60, 140), (230, 220, 255))
    S.snowfall(img, 1.0, 26, box=(0, 720)); S.trail(img, 1.0, 640, 520, 26, 480, 1.3); S.draw_sleigh(img, 0.1, 845, 425, 0.90, 7, arms=True, joy=True, mouth=True); d = ImageDraw.Draw(img)
    title(d, 285, 120, "OVER,", 150, (255, 140, 80), 11); title(d, 285, 280, "UNDER!", 126, S.AQUA, 11)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
