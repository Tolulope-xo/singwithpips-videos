"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #73 "Brush, Brush, Crocky! Sing with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_73 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 7, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def pair(img, cx, g, z, px, pg, ps, tooth, low=(3,) * 6):
    S.draw_croc(img, 1.0, cx, g, z, 1.0, (0, 0, 0, 3, 3, 3), low, eyes="open", look=-3)
    S.shadow(img, px, pg, 330 * ps / 0.7); S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), px, pg + 10, 0, ps)
    w, h = 570 * ps, 660 * ps; hand = (px - w / 2 + 350 * 1.5 * ps, pg + 10 - h + 92 * 1.5 * ps)
    tip = S.croc_pt(cx, g, z, S.tooth_c(True, tooth)); S.held_brush(img, tip, hand); S.foam_puffs(img, 0.3, tip[0], tip[1] + 10)
    d = ImageDraw.Draw(img)
    for k in (0, 1): p = S.croc_pt(cx, g, z, S.tooth_c(True, k)); S.sparkle4(d, p[0] + 14, p[1] - 16, 34, S.WHITE); S.sparkle4(d, p[0] + 14, p[1] - 16, 18, S.YEL)

def cover(path):
    img = S.room("top").copy(); S.bubbles(img, 2.0, (40, 560, 1040, 1500), 14, 3)
    pair(img, 640, 1530, 1.0, 230, 1600, 0.78, 2); d = ImageDraw.Draw(img)
    title(d, 540, 170, "BRUSH, BRUSH,", 132, S.PIPC, 13); title(d, 540, 360, "CROCKY!", 210, (96, 200, 86), 14)
    S.outlined(d, (540, 510), "Who needs a brush?", S.font(80, True), S.YEL, stroke=S.DEEP, sw=11, anchor="mm")
    S.outlined(d, (540, 1760), "Sing with Pip!", S.font(100, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.room("top").copy().resize((1280, 2275)).crop((0, 860, 1280, 1580)).convert("RGBA"); S.bubbles(img, 1.0, (40, 250, 700, 700), 9, 3)
    pair(img, 950, 860, 0.88, 215, 706, 0.60, 2); d = ImageDraw.Draw(img)
    title(d, 335, 90, "BRUSH,", 130, S.PIPC, 10); title(d, 335, 225, "BRUSH!", 130, S.YEL, 10)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
