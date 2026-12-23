"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #75 "Oops! Say Sorry with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_75 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def cover(path):
    img = S.room("oops").copy(); S.glows(img, [(540, 1000, 640, (255, 250, 220), 110)]); S.draw_den(img, 540, 1330, 1.2, 0, 0, True, 1.0, "fix", 9)
    big = S.pip_sprite(120, True, False, False, 2.0).resize((646, 748), Image.LANCZOS); S.shadow(img, 560, 1500, 460); S.comp(img, big, 560 - big.width / 2, 1500 - big.height + 10)
    S.draw_bun(img, 190, 1500, 1.45, arms="up"); S.draw_chick(img, 0.5, 920, 1495, 1.5, wing=True); d = ImageDraw.Draw(img)
    title(d, 540, 220, "OOPS!", 320, (255, 120, 70), 20); title(d, 540, 480, "Say sorry!", 170, (255, 120, 175), 14)
    S.outlined(d, (540, 1740), "Sing with Pip!", S.font(112, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    big = S.room("oops").copy(); img = big.resize((1280, 2275)).crop((0, 820, 1280, 1540)).convert("RGBA"); S.glows(img, [(860, 360, 460, (255, 250, 220), 110)]); S.draw_den(img, 850, 650, .95, 0, 0, True, 1.0, "fix", 9)
    p = S.pip_sprite(120, True, False, False, 2.0).resize((510, 590), Image.LANCZOS); S.shadow(img, 800, 690, 360); S.comp(img, p, 800 - p.width / 2, 700 - p.height)
    S.draw_bun(img, 1150, 690, 1.12, arms="up"); d = ImageDraw.Draw(img); title(d, 305, 170, "OOPS!", 168, (255, 120, 70), 15); title(d, 290, 340, "Say", 140, S.PIPC, 12); title(d, 300, 480, "sorry!", 160, (255, 120, 175), 13)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
