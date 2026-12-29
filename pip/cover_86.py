"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #86 "Bird Beaks! Guess with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import voiced_86 as V
S = V.S

def title(d, x, y, s, size, col, sw=16):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")

def big_pip(img, x, base, z):
    """hi-res Pip, flippers up."""
    w, h = int(380 * z), int(440 * z); S.shadow(img, x, base, 270 * z); S.comp(img, S.pip_sprite(120, True, False, False, 3).resize((w, h), Image.LANCZOS), x - w / 2, base - h + 8)

def cover(path):
    img = Image.new("RGBA", (1080, 1920), (240, 250, 255, 255)); img.paste(S.place_bg(4).crop((0, 0, 1080, 1300)).resize((1080, 1560), Image.LANCZOS), (0, 0))
    S.bird_at(img, "toucan", -40, 700, 1.25, 0, "beak", 2, flip=True); S.bird_at(img, "pelican", 1120, 740, 1.25, 0, "beak", 2, 2)
    big_pip(img, 540, 1590, 1.75)
    d = ImageDraw.Draw(img); title(d, 540, 170, "WHOSE", 235, S.YEL); title(d, 540, 415, "BEAK?", 250, S.AQUA)
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    img = S.place_bg(4).crop((0, 620, 1080, 1228)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    S.bird_at(img, "toucan", 1400, 200, .95, 0, "beak", 2); S.bird_at(img, "pelican", -40, 470, .98, 0, "beak", 2, 2, flip=True)
    big_pip(img, 800, 712, 1.2)
    d = ImageDraw.Draw(img); title(d, 300, 110, "WHOSE", 138, S.YEL, 14); title(d, 300, 270, "BEAK?", 145, S.AQUA, 14)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
