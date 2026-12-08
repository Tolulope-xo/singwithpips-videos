"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #46 "Library Day with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_46 as S

def room(w, h, floor):
    bg = S.vgrad((255, 240, 215), (250, 222, 185), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    sw = w // 2 - 60
    S.bookshelf(d, 40, 40 + sw, int(h * 0.05), floor - 10, 5 if h > 1000 else 3, 4)
    S.bookshelf(d, w - 40 - sw, w - 40, int(h * 0.05), floor - 10, 5 if h > 1000 else 3, 9)
    d.rectangle([0, floor, w, h], fill=(205, 150, 100))
    veil = Image.new("RGBA", (w, h), (255, 245, 225, 70)); bg.alpha_composite(veil)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def book(img, col, icon, cx, cy, h, ang=0):
    spr = S.book_img(tuple(col), icon, 2.0)
    spr = spr.resize((int(spr.width * h / spr.height), h), Image.LANCZOS)
    S.put(img, spr, cx, cy, ang)

def cover():
    W, H = 1080, 1920
    img = room(W, H, 1560)
    soft_glow(img, 540, 1250, 900, (255, 250, 235), 170)
    book(img, S.STAR_COL, "star", 840, 1040, 330, -12)
    book(img, S.FISH_COL, "fish", 250, 1080, 300, 10)
    book(img, (255, 190, 50), "moon", 880, 1450, 200, 6)
    S.put(img, S._card_spr(1.6), 230, 1480, -10)
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(540 - sp.width / 2), int(1800 - sp.height)))
    d = ImageDraw.Draw(img)
    for x, y, r in ((700, 900, 22), (980, 1180, 16), (120, 900, 18)):
        S.sparkle4(d, x, y, r, (255, 230, 120))
    S.outlined(d, (540, 230), "LIBRARY", S.font(200, True), (90, 190, 255), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 430), "DAY!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 580), "Let's borrow a book!", S.font(68, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1860), "Sing with Pip", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = room(W, H, 640)
    soft_glow(img, 280, 470, 620, (255, 250, 235), 170)
    sp = S.pip_sprite(120, True, False, True, 1.25)
    img.alpha_composite(sp, (int(270 - sp.width / 2), int(735 - sp.height)))
    book(img, S.STAR_COL, "star", 1080, 450, 300, -10)
    book(img, S.FISH_COL, "fish", 820, 520, 250, 8)
    d = ImageDraw.Draw(img)
    S.outlined(d, (800, 110), "LIBRARY DAY!", S.font(118, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (800, 240), "Borrow a book!", S.font(74, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
