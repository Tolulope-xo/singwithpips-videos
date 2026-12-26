"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #80 "Big Box Boat! Pretend with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_80 as S

def title(d, x, y, s, size, col, sw):
    f = S.font(size, True)
    S.outlined(d, (x, y), s, f, col, stroke=S.WHITE, sw=sw + 9, anchor="mm"); S.outlined(d, (x, y), s, f, col, stroke=S.DEEP, sw=sw, anchor="mm")
def pip(img, x, g, w): p = S.pip_sprite(120, True, False, False, 2.0); p = p.resize((w, int(w * 440 / 380)), Image.LANCZOS); S.shadow(img, x, g - 8, int(w * .7)); S.comp(img, p, x - w / 2, g - p.height)

def boat(img, x, y, k):                                    # hull bottom at y, Pip + Chick on board
    lay = Image.new("RGBA", (960, 1160), (0, 0, 0, 0)); lay.alpha_composite(S.boat("back"), (100, 180)); S.draw_chick(lay, 0, 225, 880, 1.25, wing=True, no_shadow=True)
    p = S.pip_sprite(110, True, False, False, 2.0).resize((494, 572), Image.LANCZOS); S.comp(lay, p, 440 - 247, 1000 - 572); lay.alpha_composite(S.boat("front"), (100, 180)); S.sprite_at(lay, S.spoon(), 770, 800, 1.0, 200); S.paste_rot(img, lay, x, y, 4, k)

def cover(path):
    img = S.sea_bg().copy(); S.wave_band(img, 0, 1010, 16, (70, 170, 235), 1); S.sprite_at(img, S.fish(), 110, 960, 1.1, 30); S.sprite_at(img, S.fish(), 985, 930, 1.0, -30, True); boat(img, 540, 1440, 1.12); S.wave_band(img, 0, 1340, 20, (44, 146, 224), 1, 1); S.wave_band(img, 0, 1480, 18, (30, 124, 206), 1, 3)
    d = ImageDraw.Draw(img); title(d, 540, 200, "BIG BOX", 190, S.YEL, 16); title(d, 540, 395, "BOAT!", 200, S.AQUA, 16)
    S.outlined(d, (540, 1660), "Pretend with Pip!", S.font(108, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(path, quality=92)

def thumb(path):
    big = S.sea_bg().copy(); img = big.resize((1280, 2275)).crop((0, 500, 1280, 1220)).convert("RGBA"); lay = Image.new("RGBA", (1280, 1000), (0, 0, 0, 0)); boat(lay, 880, 800, .98); img.alpha_composite(lay.crop((0, 0, 1280, 720)))
    w = Image.new("RGBA", (1280, 1920), (0, 0, 0, 0))
    ImageDraw.Draw(img).polygon([(0, 720)] + [(x, 610 + 16 * __import__("math").sin(x / 80)) for x in range(0, 1300, 20)] + [(1280, 720)], fill=(44, 146, 224))
    d = ImageDraw.Draw(img); title(d, 285, 150, "BIG", 200, S.YEL, 16); title(d, 285, 340, "BOX", 200, S.YEL, 16); title(d, 300, 530, "BOAT!", 180, S.AQUA, 16)
    img.convert("RGB").save(path, quality=92)

if __name__ == "__main__":
    cover(sys.argv[1]); thumb(sys.argv[2])
