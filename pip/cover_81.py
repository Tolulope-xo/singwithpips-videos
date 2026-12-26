"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #81 "Playground Zoom! Guess with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_81 as S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def pip_slide(img, c, u=.36, s=.95):                        # Pip big, sliding feet first with arms up
    S.w_slide(img, c, 1.0, u=.5, pip=False, bunny=False, chick=(-900, 0, 1)); (x, y), a = S.chute_at(u); S.pip_w(img, c, 1.0, x + 22, y + 10, s, 24, 120, True, False, True)

def cover(path):
    c = S.Cam(1.28, 560, 655); img = S.bg(0, c); pip_slide(img, c, .40, .98); S.bun_w(img, S.FULL, 150, 1500, 1.1, "up"); S.chk_w(img, S.FULL, 930, 1530, 1.3, True)
    d = ImageDraw.Draw(img); title(d, 540, 190, "GUESS!", 230, S.YEL); title(d, 540, 390, "ZOOM OUT!", 165, S.AQUA)
    S.outlined(d, (540, 1660), "Playground with Pip!", S.font(92, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):                                            # left: close-up lens with ?, right: Pip on the slide
    c = S.Cam(1.05, 520, 800); big = S.bg(0, c); pip_slide(big, c, .42, .92); img = big.crop((60, 395, 1060, 958)).resize((1280, 720), Image.LANCZOS)
    cl = S.bg(0, S.CLOSE[0]); S.w_slide(cl, S.CLOSE[0], 1.0, u=.45, pip=False, bunny=False, chick=(-900, 0, 1)); cl = cl.crop((20, 400, 740, 1120)).resize((420, 420), Image.LANCZOS)
    m = Image.new("L", (840, 840), 0); ImageDraw.Draw(m).ellipse([0, 0, 839, 839], fill=255); cl.putalpha(m.resize((420, 420), Image.LANCZOS)); X, Y = 250, 440
    ring = S.aa_layer((1280, 720), lambda d, s: (S.line(d, s, [(X + 160, Y + 160), (X + 260, Y + 260)], S.DEEP, 64), S.line(d, s, [(X + 160, Y + 160), (X + 256, Y + 256)], S.ORANGE, 44), S.E_(d, s, X, Y, 236, 236, S.DEEP), S.E_(d, s, X, Y, 226, 226, S.YEL)))
    img.alpha_composite(ring); img.alpha_composite(cl, (X - 210, Y - 210)); d = ImageDraw.Draw(img); title(d, X, Y + 10, "?", 330, S.WHITE); title(d, 300, 100, "GUESS!", 145, S.YEL, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
