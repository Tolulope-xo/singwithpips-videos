"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #78 "Haircut Day! Snip, Snip with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_78 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")
def pip(img, x, g, w): p = S.pip_sprite(120, True, False, False, 2.0); p = p.resize((w, int(w * 440 / 380)), Image.LANCZOS); S.shadow(img, x, g - 8, int(w * .7)); S.comp(img, p, x - w / 2, g - p.height)
def leo(img, x, g, k): p = S.leo_img("wild", 0, 0, 0, None, True); p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS); S.shadow(img, x, g, int(330 * k)); S.comp(img, p, x - p.width / 2, g + 24 * k - p.height)

def cover(path):
    img = S.bg("party").copy(); S.glows(img, [(540, 1000, 700, (255, 255, 230), 150)]); S.pole(img, 0, 70, 700, 440, 74); S.pole(img, 0, 1010, 700, 440, 74)
    leo(img, 730, 1480, 1.04); pip(img, 320, 1560, 640); S.sprite_at(img, S.sciss_img(4), 275, 690, .85, 6); d = ImageDraw.Draw(img)
    title(d, 540, 190, "HAIRCUT", 200, S.YEL, 15); title(d, 540, 395, "DAY!", 200, S.YEL, 15)
    S.outlined(d, (540, 1745), "Sing with Pip!", S.font(112, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.bg("party").resize((1280, 2275)).crop((0, 800, 1280, 1520)).convert("RGBA"); S.glows(img, [(900, 380, 460, (255, 255, 230), 140)])
    leo(img, 1040, 700, .7); pip(img, 730, 705, 420); S.sprite_at(img, S.sciss_img(4), 330, 575, .85, 8); d = ImageDraw.Draw(img)
    title(d, 345, 130, "HAIRCUT", 132, S.YEL, 14); title(d, 325, 320, "DAY!", 200, S.YEL, 15)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
