"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #77 "Dino Eggs! Count with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_77 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")
def egg(img, n, x, g, k):          # open egg with its baby inside
    S.shadow(img, x, g, 230 * k); z = k * .66; p = S.dino_img(n, True, False, False).resize((int(S.DW * z), int(S.DH * z)), Image.LANCZOS)
    S.comp(img, p, x - p.width / 2, g - 48 * k - p.height); S.put_egg(img, n, x, g, k, part="bot", sh=False)
def pip(img, x, g, w): p = S.pip_sprite(120, True, False, False, 2.0); p = p.resize((w, int(w * 440 / 380)), Image.LANCZOS); S.shadow(img, x, g - 8, int(w * .7)); S.comp(img, p, x - w / 2, g - p.height)

def cover(path):
    img = S.bg("party").copy(); S.glows(img, [(540, 950, 700, (255, 255, 230), 140)])
    pip(img, 540, 1330, 720); egg(img, 1, 215, 1560, 1.2); egg(img, 2, 865, 1560, 1.2); egg(img, 5, 540, 1620, 1.3); d = ImageDraw.Draw(img)
    title(d, 540, 200, "DINO EGGS!", 170, S.YEL, 15); title(d, 540, 400, "Count to 10!", 130, (255, 130, 110), 12)
    S.outlined(d, (540, 1760), "Sing with Pip!", S.font(112, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.bg("party").resize((1280, 2275)).crop((0, 800, 1280, 1520)).convert("RGBA"); S.glows(img, [(880, 380, 460, (255, 255, 230), 140)])
    pip(img, 880, 700, 500); egg(img, 1, 640, 705, .85); egg(img, 2, 1130, 705, .85); d = ImageDraw.Draw(img)
    title(d, 295, 130, "DINO", 200, S.YEL, 15); title(d, 295, 325, "EGGS!", 180, S.YEL, 15); title(d, 265, 560, "1 to 10", 125, (255, 130, 110), 12)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
