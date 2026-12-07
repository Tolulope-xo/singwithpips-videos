"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #45 "Splash! Ocean Counting with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_45 as S

def sea(w, h, floor):
    bg = S.vgrad((120, 215, 235), (50, 150, 205), w, h).convert("RGBA")
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k, x in enumerate(range(60, w, w // 5)):
        ld.polygon([(x - 50, 0), (x + 40, 0), (x + 200, h), (x + 60, h)], fill=(255, 255, 255, 28))
    bg.alpha_composite(lay)
    d = ImageDraw.Draw(bg)
    pts = [(0, h)] + [(x, floor + 14 * S.math.sin(x / 120)) for x in range(0, w + 20, 20)] + [(w, h)]
    d.polygon(pts, fill=S.SAND)
    for k, (x, y, r) in enumerate(((0.1, 0.35, 16), (0.86, 0.5, 22), (0.75, 0.3, 12), (0.2, 0.6, 18), (0.93, 0.7, 12))):
        S.bubble_glyph(d, x * w, y * h, r, 220)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def put(img, spr, cx, cy, h=None, ang=0):
    if h: spr = spr.resize((int(spr.width * h / spr.height), h), Image.LANCZOS)
    S.put(img, spr, cx, cy, ang)

def num(d, x, y, n, col, r=46):
    d.ellipse([x - r, y - r, x + r, y + r], fill=S.WHITE, outline=col, width=8)
    S.outlined(d, (x, y + 3), str(n), S.font(int(r * 1.3), True), col, stroke=S.DEEP, sw=6, anchor="mm")

def cover():
    W, H = 1080, 1920
    img = sea(W, H, 1500)
    S.coral(ImageDraw.Draw(img), 90, 1560, 1.3, (255, 130, 150), 2)
    S.coral(ImageDraw.Draw(img), 1000, 1530, 1.1, (255, 170, 90), 5)
    soft_glow(img, 360, 1250, 700, (255, 250, 235), 90)
    S.glow(img, 820, 900, 160, (255, 220, 250), 110, 6)
    put(img, S.jelly_img(0, 2, True, False, True, 2.0), 820, 960, 420)
    put(img, S.seahorse_img(0, True, False, True, False, 2.0), 870, 1380, 400, 6)
    put(img, S.starfish_img(0, True, False, True, 2.0), 640, 1600, 230, -10)
    put(img, S.shell_img("scallop", True, False, 2.0), 900, 1640, 160)
    put(img, S.shell_img("spiral", True, False, 2.0), 470, 1700, 130)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(330 - sp.width / 2), int(1760 - sp.height)))
    d = ImageDraw.Draw(img)
    num(d, 640, 1440, 1, S.STC); num(d, 820, 690, 2, S.JEC); num(d, 960, 1150, 3, S.SHC)
    S.outlined(d, (540, 220), "SPLASH!", S.font(190, True), (90, 200, 255), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 410), "COUNT 1 to 5", S.font(130, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 550), "Ocean counting song!", S.font(66, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1860), "Sing with Pip", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = sea(W, H, 610)
    soft_glow(img, 250, 450, 560, (255, 250, 235), 110)
    sp = S.pip_sprite(120, True, False, True, 1.25)
    img.alpha_composite(sp, (int(240 - sp.width / 2), int(735 - sp.height)))
    S.glow(img, 1130, 300, 110, (255, 220, 250), 110, 5)
    put(img, S.jelly_img(0, 2, True, False, False, 2.0), 1130, 330, 300)
    put(img, S.seahorse_img(2, True, False, True, False, 2.0), 960, 480, 290, 6)
    put(img, S.starfish_img(0, True, False, True, 2.0), 620, 600, 190, -10)
    put(img, S.shell_img("stripy", True, False, 2.0), 800, 640, 130)
    d = ImageDraw.Draw(img)
    num(d, 620, 470, 1, S.STC, 40); num(d, 800, 545, 2, S.SLC, 40); num(d, 960, 300, 3, S.SHC, 40)
    S.outlined(d, (640, 100), "COUNT 1 TO 5!", S.font(116, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (600, 230), "Ocean friends!", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
