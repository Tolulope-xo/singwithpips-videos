"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #48 "Whose Footprints? Guess with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_48 as S

def woods(w, h, horizon):
    bg = S.vgrad((160, 215, 255), (235, 246, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.ellipse([-w * 0.3, horizon - 200, w * 0.6, horizon + 200], fill=(150, 205, 120))
    d.ellipse([w * 0.35, horizon - 220, w * 1.3, horizon + 200], fill=(150, 205, 120))
    for k in range(int(w / 170) + 1):
        S.autumn_tree(d, 70 + k * 175, horizon + 10, 0.8 + 0.08 * (k % 2))
    d.rectangle([0, horizon, w, h], fill=(120, 190, 100))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def trail(img, pts, kind, s):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j, (x, y) in enumerate(pts):
        S.print_glyph(ld, kind, x, y, s, math.pi / 2 - 0.25, S.PCOL[kind] + (255,))
    img.alpha_composite(lay)

def cover():
    W, H = 1080, 1920
    img = woods(W, H, 1000)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 1700), (0, 1480), (1080, 1180), (1080, 1420)], fill=(170, 122, 84))
    soft_glow(img, 420, 1400, 900, (255, 250, 235), 120)
    trail(img, [(80 + j * 115, 1590 - j * 33 + (14 if j % 2 else -14)) for j in range(9)], "fox", 2.3)
    fox = S.animal_img("fox", True, False, True, "all", 1.3)
    img.alpha_composite(fox, (int(760 - 150 * 1.3), int(1150 - fox.height)))
    d = ImageDraw.Draw(img)
    S.bush(d, 800, 1260, 1.0, 0)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(380 - sp.width / 2), int(1830 - sp.height)))
    for k, th in enumerate(["squirrel", "mouse", "raccoon"]):
        ic = S.head_icon(th, 150)
        x, y = 140 + k * 180, 700
        d.ellipse([x - 82, y - 82, x + 82, y + 82], fill=(255, 250, 235), outline=S.TCOL[th], width=8)
        img.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
        d = ImageDraw.Draw(img)
        S.outlined(d, (x + 62, y - 62), "?", S.font(64, True), S.YEL, stroke=S.DEEP, sw=6, anchor="mm")
    S.outlined(d, (540, 200), "WHOSE", S.font(170, True), (255, 170, 80), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 380), "FOOTPRINTS?", S.font(140, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 530), "Guess the animal!", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1870), "Sing with Pip", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = woods(W, H, 380)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 720), (0, 600), (1280, 470), (1280, 600)], fill=(170, 122, 84))
    soft_glow(img, 300, 470, 620, (255, 250, 235), 150)
    trail(img, [(470 + j * 105, 650 - j * 16 + (10 if j % 2 else -10)) for j in range(8)], "fox", 1.9)
    sp = S.pip_sprite(120, True, False, True, 1.2)
    img.alpha_composite(sp, (int(270 - sp.width / 2), int(735 - sp.height)))
    fox = S.animal_img("fox", True, False, False, "all", 0.95)
    img.alpha_composite(fox, (int(1000 - 150 * 0.95), int(560 - fox.height)))
    d = ImageDraw.Draw(img)
    S.outlined(d, (800, 105), "WHOSE", S.font(120, True), (255, 170, 80), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (780, 235), "FOOTPRINTS?", S.font(104, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
