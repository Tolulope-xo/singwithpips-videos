"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #92 "Mix the Colours! Paint with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_92 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def cover(path):
    img = S.swirl(1080, 1920, .35, S.CR, S.CY, S.CO, .35, 4, 8, 1, 1)
    S.blob(img, .9, 240, 1590, 190, S.CR, face="joy", arms=1); S.blob(img, .9, 840, 1590, 190, S.CY, face="joy", arms=1, ph=1); big_pip(img, 540, 1400, 1.9)
    d = ImageDraw.Draw(img); title(d, 540, 190, "MIX THE", 200, S.YEL); title(d, 540, 420, "COLOURS!", 178, S.WHITE); img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.swirl(1280, 720, .35, S.CK, S.CP, S.CP, .1, 4, 8, 1, 1)
    S.blob(img, .9, 240, 690, 155, S.CY, face="joy", arms=1); S.blob(img, .9, 1040, 690, 155, S.CB, face="joy", arms=1, ph=1); big_pip(img, 640, 712, 1.16)
    d = ImageDraw.Draw(img); title(d, 640, 105, "MIX THE COLOURS!", 116, S.YEL, 14); img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
