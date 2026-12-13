"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #55 "Penguin Facts with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_55 as S

def scene(w, h, floor_y, seed=3):
    bg = S.vgrad((120, 195, 250), (225, 242, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    sea = floor_y - int(h * 0.07)
    d.rectangle([0, sea, w, floor_y], fill=(110, 170, 225))
    S.berg(d, [(int(w * 0.02), sea + 4), (int(w * 0.1), sea - int(h * 0.09)), (int(w * 0.17), sea - int(h * 0.06)), (int(w * 0.24), sea + 4)])
    S.berg(d, [(int(w * 0.72), sea + 4), (int(w * 0.82), sea - int(h * 0.1)), (int(w * 0.9), sea - int(h * 0.07)), (w, sea + 4)])
    d.rectangle([0, floor_y, w, h], fill=(240, 247, 254))
    for k in range(10):
        x = k * w / 8; d.ellipse([x - w * 0.11, floor_y - 30, x + w * 0.11, floor_y + 40], fill=(240, 247, 254))
    for k in range(50):
        x, y, r = rng.uniform(0, w), rng.uniform(0, floor_y), rng.uniform(3, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1450)
    soft_glow(img, 420, 1350, 900, (255, 250, 235), 110)
    paste_bottom(img, S.emp_img(110, False, True, True, 1.5), 800, 1800)
    paste_bottom(img, S.pchick_img(110, False, True, True, 1.0), 960, 1850)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.5), 360, 1830)
    d = ImageDraw.Draw(img)
    S.fish(d, 700, 1060, 2.2, (255, 160, 60)); S.fish(d, 860, 990, 1.5, (255, 120, 150))
    S.outlined(d, (540, 210), "PENGUIN", S.font(170, True), (150, 215, 255), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 390), "FACTS!", S.font(190, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 550), "Sing along with Pip!", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1880), "Sing with Pip", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 600, 5)
    soft_glow(img, 270, 470, 620, (255, 250, 235), 150)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.2), 250, 735)
    paste_bottom(img, S.emp_img(110, False, True, True, 1.0), 1120, 725)
    paste_bottom(img, S.pchick_img(110, False, True, True, 1.0), 930, 715)
    d = ImageDraw.Draw(img)
    S.outlined(d, (720, 120), "PENGUIN", S.font(120, True), (150, 215, 255), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (720, 260), "FACTS!", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (720, 375), "Sing along!", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
