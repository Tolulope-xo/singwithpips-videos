"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #35 "Pip's Card for Granny!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_35 as S

def scene(w, h, gy):
    bg = S.vgrad((255, 185, 210), (255, 235, 210), w, h).convert("RGBA"); d = ImageDraw.Draw(bg)
    for k in range(4):
        S.cloud(d, w * [0.15, 0.5, 0.85, 0.3][k], gy * [0.35, 0.28, 0.4, 0.6][k], 0.9 * w / 1080 + 0.3, (255, 246, 250))
    d.ellipse([-w * 0.25, gy - 60, w * 1.25, gy + 200], fill=(150, 215, 140))
    d.rectangle([0, gy + 40, w, h], fill=(130, 200, 125))
    return bg

def soft_glow(img, x, y, r, col=(255, 255, 225), a=120):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    soft_glow(img, cx, bottom - 230 * k, 330 * k)
    spr = S.pip_sprite(120, True, False, True, k)
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def big_card(img, cx, cy, s, rot=0):
    cl = Image.new("RGBA", (int(S.CARD_W * s) + 60, int(S.CARD_H * s) + 60), (0, 0, 0, 0))
    S.draw_card(cl, cl.width / 2 - 10, cl.height / 2 - 10, s, S.FULL_CARD)
    cl = cl.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(cl, (int(cx - cl.width / 2), int(cy - cl.height / 2)))

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1360)
    S.postbox(img, 880, 1500, 1.15)
    big_card(img, 730, 830, 0.95, -8)
    S.paste_env(img, 640, 1360, 0.6, front=True, rot=8, addr=1, house=1, stamp=S.STAMP_POS)
    big_pip(img, 330, 1760, 1.5)
    d = ImageDraw.Draw(img)
    for k in range(5):
        S.heart(d, [120, 980, 200, 640, 960][k], [640, 600, 1060, 560, 1120][k], 26, [S.PINK, S.RED, S.PINK, S.RED, S.PINK][k])
    S.outlined(d, (540, 200), "A CARD FOR", S.font(140, True), (140, 210, 255), stroke=S.DEEP, sw=15, anchor="mm")
    S.outlined(d, (540, 370), "GRANNY!", S.font(190, True), (255, 150, 200), stroke=S.DEEP, sw=17, anchor="mm")
    S.outlined(d, (540, 1835), "Sing with Pip", S.font(84, True), (255, 255, 255), stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 600)
    S.postbox(img, 1150, 700, 0.8)
    big_card(img, 900, 430, 0.62, -8)
    S.paste_env(img, 640, 600, 0.42, front=True, rot=10, addr=1, house=1, stamp=S.STAMP_POS)
    big_pip(img, 245, 715, 0.95)
    d = ImageDraw.Draw(img)
    S.outlined(d, (640, 95), "CARD FOR GRANNY!", S.font(112, True), (255, 150, 200), stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (560, 210), "Sing with Pip", S.font(62, True), (255, 255, 255), stroke=S.DEEP, sw=8, anchor="mm")
    for k in range(3): S.heart(d, [480, 560, 1210][k], [330, 470, 300][k], 20, S.PINK)
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
