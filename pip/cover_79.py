"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #79 "Twelve Months! Sing with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_79 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")
def pip(img, x, g, w): p = S.pip_sprite(120, True, False, False, 2.0); p = p.resize((w, int(w * 440 / 380)), Image.LANCZOS); S.shadow(img, x, g - 8, int(w * .7)); S.comp(img, p, x - w / 2, g - p.height)

def cover(path):
    img = S.sky(5).copy(); S.glows(img, [(540, 900, 700, (255, 255, 230), 150)]); S.planet(img, .5, 540, 1945, 560, k=.75, mini=True); pip(img, 540, 1400, 640)
    for m in range(12): p = S.page_img(m, True); p = p.resize((112, 147), Image.LANCZOS); S.comp(img, p, 135 + (m % 6) * 140, 345 + (m // 6) * 158)
    d = ImageDraw.Draw(img); title(d, 540, 170, "12 MONTHS!", 152, S.YEL, 15)
    S.outlined(d, (540, 1745), "Sing with Pip!", S.font(112, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.sky(5).resize((1280, 2275)).crop((0, 440, 1280, 1160)).convert("RGBA"); lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); S.planet(lay, .5, 540, 1010, 420, k=.62, mini=True); img.alpha_composite(lay.crop((200, 0, 1080, 720)), (600, 0)); S.glows(img, [(940, 330, 420, (255, 255, 230), 130)]); pip(img, 940, 610, 500)
    d = ImageDraw.Draw(img); title(d, 335, 150, "12", 250, S.YEL, 16); title(d, 345, 345, "MONTHS!", 122, S.YEL, 14)
    for m in range(12): p = S.page_img(m, True); p = p.resize((94, 124), Image.LANCZOS); S.comp(img, p, 40 + (m % 6) * 102, 440 + (m // 6) * 132)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
