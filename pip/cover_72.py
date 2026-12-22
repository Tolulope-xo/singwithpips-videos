"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #72 "Reindeer Crunch! Count with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_72 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 7, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def deer(h, hd, mouth):
    spr = S.reindeer_img(-1, hd, 10, False, mouth, False, False, 0, 0).transpose(Image.FLIP_LEFT_RIGHT)
    return spr.resize((int(spr.width * h / spr.height), h), Image.LANCZOS)

def cover(path):
    img = S.bg("intro").copy(); d = ImageDraw.Draw(img)
    title(d, 540, 180, "REINDEER", 168, (220, 126, 62), 13); title(d, 540, 375, "CRUNCH!", 200, S.CARR, 13)
    S.outlined(d, (540, 540), "How many carrots?", S.font(84, True), S.YEL, stroke=S.DEEP, sw=11, anchor="mm")
    S.shadow(img, 790, 1500, 520); S.comp(img, deer(800, 6, True), 420, 712)
    c = S.carrot_img(1, False, 2.6); S.comp(img, c, 330, 1560 - c.height)
    S.crumbs(img, 0.22, 0.0, 500, 1190, 0.6, 16, 3)
    S.shadow(img, 210, 1620, 320); S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 215, 1632, 0, 0.7)
    for k, x in enumerate((650, 790, 930)):
        c = S.carrot_img(0, True, 1.0); S.comp(img, c, x - 65, 1660 - c.height); S.badge(img, 9, 0, x, 1700, k + 1, (255, 120, 60))
    d = ImageDraw.Draw(img); S.outlined(d, (540, 1820), "Count with Pip!", S.font(84, True), S.PIPC, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.bg("intro").copy().crop((0, 560, 1080, 1248)).resize((1280, 815)).crop((0, 95, 1280, 815)).convert("RGBA")
    S.shadow(img, 1050, 690, 330); S.comp(img, deer(610, 6, True), 750, 95)
    c = S.carrot_img(1, False, 1.9); S.comp(img, c, 650, 700 - c.height); S.crumbs(img, 0.2, 0.0, 780, 480, 0.6, 14, 3)
    S.shadow(img, 190, 700, 250); S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 190, 712, 0, 0.58)
    d = ImageDraw.Draw(img)
    title(d, 480, 90, "REINDEER", 128, (220, 126, 62), 10); title(d, 520, 235, "CRUNCH!", 140, S.CARR, 10)
    S.outlined(d, (545, 372), "4, 3, 2, 1...", S.font(74, True), S.YEL, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
