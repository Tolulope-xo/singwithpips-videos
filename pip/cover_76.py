"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #76 "Guess My Job! Dress Up with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_76 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")
def big(job, w, **k): p = S.job_sprite(job, 120, True, False, False, None, k.get("sil", 0), 2.0); return p.resize((w, int(w * 560 / 380)), Image.LANCZOS)

def cover(path):
    img = S.bg("room").copy(); S.glows(img, [(540, 950, 700, (255, 255, 230), 140)])
    p = big("fire", 720); S.shadow(img, 540, 1530, 520); S.comp(img, p, 540 - 360, 1540 - p.height)
    for job, x, y, k, a in (("build", 185, 720, 115, 14), ("bake", 895, 720, 115, -12), ("pilot", 905, 1010, 105, -8)): S.put(img, S.hat_img(job, k), x, y, a)
    S.draw_bunny(img, 0.5, 160, 1560, 1.25, arms="up"); S.draw_chick(img, 0.5, 925, 1560, 1.45, wing=True); d = ImageDraw.Draw(img)
    title(d, 540, 200, "WHO AM I?", 172, S.YEL, 15); title(d, 540, 410, "Guess Pip's job!", 112, (255, 120, 100), 12)
    S.outlined(d, (540, 1740), "Sing with Pip!", S.font(112, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.bg("room").resize((1280, 2275)).crop((0, 660, 1280, 1380)).convert("RGBA"); S.glows(img, [(860, 380, 460, (255, 255, 230), 140)])
    p = big("fire", 460); S.shadow(img, 830, 692, 340); S.comp(img, p, 830 - 230, 702 - p.height)
    S.put(img, S.hat_img("build", 90), 575, 95, 12); S.put(img, S.hat_img("bake", 100), 1130, 130, -12); S.put(img, S.hat_img("pilot", 90), 1150, 330, -6); S.draw_chick(img, 0.5, 1140, 690, 1.2, wing=True)
    d = ImageDraw.Draw(img); title(d, 290, 270, "WHO", 205, S.YEL, 15); title(d, 290, 475, "AM I?", 190, S.YEL, 15)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
