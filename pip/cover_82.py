"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #82 "Funny Faces! Copy Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_82 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def cover(path):
    img = S.backdrop(1).crop((214, 268, 1064, 1246)).resize((1669, 1920), Image.LANCZOS).crop((290, 0, 1370, 1920)).convert("RGBA")
    S.big_pip(img, 1.0, 540, 2.7, ("tongue", 1, True, 0), 60, tilt=-5, fy=920, bob=0, mouth=False)
    for j, x, y, a in ((0, 215, 1420, 10), (2, 865, 1420, -10)): S.put(img, S.print_img(j, 330, 18), x, y, a)
    d = ImageDraw.Draw(img); title(d, 540, 170, "FUNNY", 235, S.YEL); title(d, 540, 395, "FACES!", 225, S.AQUA); S.outlined(d, (540, 1690), "Can you copy Pip?", S.font(100, True), S.WHITE, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.backdrop(2).crop((214, 420, 1064, 898)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    S.big_pip(img, 1.0, 905, 2.35, ("tongue", 1, True, 0), 60, tilt=-5, fy=350, bob=0, mouth=False)
    S.put(img, S.print_img(0, 270, 14), 190, 540, 8); S.put(img, S.print_img(3, 270, 14), 470, 550, -7)
    d = ImageDraw.Draw(img); title(d, 330, 120, "FUNNY", 165, S.YEL, 14); title(d, 330, 285, "FACES!", 155, S.AQUA, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
