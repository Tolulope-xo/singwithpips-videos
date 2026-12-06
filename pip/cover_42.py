"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #42 "Check-Up Time with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_42 as S

def room(w, h, floor):
    bg = S.vgrad((200, 242, 228), (230, 250, 242), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    for yy in range(0, floor, 120):
        for xx in range(60 + (yy // 120 % 2) * 60, w, 120): S.heart(d, xx, yy + 60, 11, (220, 248, 238))
    d.rectangle([0, floor, w, h], fill=(235, 230, 245))
    for j, yy in enumerate(range(floor, h, 70)):
        for i, xx in enumerate(range(-35 * (j % 2), w, 70)):
            if (i + j) % 2 == 0: d.rectangle([xx, yy, xx + 70, yy + 70], fill=(222, 216, 236))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = room(W, H, 1500)
    soft_glow(img, 430, 1300, 700, (255, 250, 235), 110)
    bun = S.docbun_img("up", True).resize((420, 646), Image.LANCZOS)
    paste(img, bun, 870, 1700)
    pip = S.pip_sprite(120, True, False, True, 2.0)
    paste(img, pip, 400, 1790)
    S.sticker(img, 420, 1790 - 880 + 585, 84, 0)
    d = ImageDraw.Draw(img)
    S.heart(d, 860, 880, 70, (255, 100, 150))
    for x, y, r in ((760, 760, 26), (950, 800, 20)): S.sparkle4(d, x, y, r, (255, 220, 90))
    S.outlined(d, (540, 220), "CHECK-UP", S.font(170, True), S.MINT, stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 410), "TIME!", S.font(150, True), S.WHITE, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 560), "a visit to the doctor", S.font(66, True), S.YEL, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1850), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = room(W, H, 600)
    soft_glow(img, 300, 450, 560, (255, 250, 235), 130)
    pip = S.pip_sprite(120, True, False, True, 1.5)
    paste(img, pip, 300, 760)
    S.sticker(img, 315, 760 - 660 + 440, 58, 0)
    bun = S.docbun_img("up", True).resize((240, 370), Image.LANCZOS)
    paste(img, bun, 1110, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (820, 120), "CHECK-UP", S.font(120, True), S.MINT, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (780, 260), "TIME!", S.font(104, True), S.WHITE, stroke=S.DEEP, sw=13, anchor="mm")
    S.heart(d, 920, 420, 46, (255, 100, 150))
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
