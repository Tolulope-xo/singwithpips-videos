"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #39 "Arctic Animals with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_39 as S

def scene(w, h, gy):
    bg = S.vgrad((14, 24, 70), (60, 55, 135), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    S.stars_field(d, 70, (0, 0, w, gy - 150), seed=3, rmax=3)
    d.rectangle([0, gy - 150, w, gy], fill=(30, 55, 110))
    d.rectangle([0, gy, w, h], fill=(222, 236, 250))
    d.ellipse([-200, gy - 40, w * 0.6, gy + 50], fill=(222, 236, 250)); d.ellipse([w * 0.4, gy - 30, w + 200, gy + 50], fill=(222, 236, 250))
    return bg

def aur(img, t, y0, y1):
    W0 = S.W; S.W = img.width
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    S.aurora(lay, t, 1.0, y0, y1)
    S.W = W0
    img.alpha_composite(lay)

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1500)
    aur(img, 2.0, 560, 1300)
    soft_glow(img, 540, 1250, 700, (200, 230, 255), 90)
    paste(img, S.bear_img("up", True, False, True, 1.0), 220, 1640)
    paste(img, S.walrus_img(0.5, 0, 1.0, False, True, 1.0).resize((330, 300), Image.LANCZOS), 850, 1660)
    paste(img, S.puffin_img(120, False, 3, False, True, 1.0).resize((196, 266), Image.LANCZOS), 900, 1300)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 540, 1760)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 220), "ARCTIC", S.font(185, True), (140, 235, 255), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 410), "ANIMALS!", S.font(175, True), (150, 240, 175), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 560), "sing along with Pip", S.font(66, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1840), "Sing with Pip", S.font(84, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 600)
    aur(img, 2.0, 0, 520)
    soft_glow(img, 280, 420, 560, (200, 230, 255), 110)
    paste(img, S.bear_img("up", True, False, True, 1.0).resize((294, 329), Image.LANCZOS), 1110, 700)
    paste(img, S.puffin_img(120, False, 0, False, True, 1.0).resize((168, 228), Image.LANCZOS), 850, 700)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 300, 760)
    d = ImageDraw.Draw(img)
    S.outlined(d, (800, 115), "ARCTIC", S.font(130, True), (140, 235, 255), stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (800, 260), "ANIMALS!", S.font(124, True), (150, 240, 175), stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
