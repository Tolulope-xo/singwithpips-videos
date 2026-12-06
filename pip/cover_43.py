"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #43 "Reindeer Facts with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_43 as S

def scenery(w, h, floor):
    bg = S.vgrad((165, 215, 255), (230, 244, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    S.mountains(d, floor - 60, [(160, 175, 215), (140, 160, 200)], 5)
    d.rectangle([0, floor, w, h], fill=(205, 160, 95))
    d.ellipse([-w * 0.3, floor - 80, w * 0.6, floor + 200], fill=(225, 175, 95))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def deer(h):
    spr = S.reindeer_img(-1, 0, 10, False, False, False, True, 0).transpose(Image.FLIP_LEFT_RIGHT)
    return spr.resize((int(spr.width * h / spr.height), h), Image.LANCZOS)

def cover():
    W, H = 1080, 1920
    img = scenery(W, H, 1480)
    soft_glow(img, 420, 1250, 700, (255, 250, 235), 110)
    paste(img, deer(900), 800, 1700)
    pip = S.pip_sprite(120, True, False, True, 1.75)
    paste(img, pip, 290, 1790)
    d = ImageDraw.Draw(img)
    for x, y, r in ((640, 820, 26), (960, 760, 22), (760, 690, 18)): S.sparkle4(d, x, y, r, (255, 230, 120))
    S.outlined(d, (540, 220), "REINDEER", S.font(170, True), (255, 200, 120), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 410), "FACTS!", S.font(160, True), S.WHITE, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 560), "4 true facts for little ones", S.font(60, True), S.YEL, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1850), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scenery(W, H, 610)
    soft_glow(img, 290, 450, 560, (255, 250, 235), 130)
    pip = S.pip_sprite(120, True, False, True, 1.5)
    paste(img, pip, 270, 760)
    paste(img, deer(520), 1080, 715)
    d = ImageDraw.Draw(img)
    S.outlined(d, (700, 120), "REINDEER", S.font(118, True), (255, 200, 120), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (640, 255), "FACTS!", S.font(104, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
