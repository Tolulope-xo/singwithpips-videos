"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #68 "Road Trip! Buckle Up with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_68 as S

def outdoor(w, h, horizon):
    img = S.vgrad(S.SKY_TOP, S.SKY_BOT, w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    for k in range(6):
        x = k * w / 5
        d.ellipse([x - 260, horizon - 160 - 40 * (k % 2), x + 260, horizon + 160], fill=(130, 198, 140))
    d.rectangle([0, horizon, w, h], fill=(108, 112, 128))
    for x in range(0, w, 160): d.rounded_rectangle([x, horizon + 70, x + 90, horizon + 82], 4, fill=(255, 236, 140))
    return img

def cover():
    img = outdoor(S.W, S.H, 1240)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1420, S.W, S.H], fill=(120, 196, 110))
    S.cloud(d, 180, 520, 1.0); S.cloud(d, 860, 600, 0.8)
    S.draw_car(img, 0.0, 600, 1300, 1.25, False, 0, False, True)
    S.shadow(img, 360, 1580, 420)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 360, 1595, 0, 0.9)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 180), "ROAD TRIP!", S.font(170, True), S.ORANGE, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 350), "BUCKLE UP!", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 1690), "Car-trip routine song", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1790), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = outdoor(W, H, 600)
    d = ImageDraw.Draw(img)
    S.cloud(d, 640, 120, 0.7)
    S.draw_car(img, 0.0, 900, 690, 0.82, False, 0, False, True)
    S.shadow(img, 270, 700, 340)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 270, 712, 0, 0.8)
    d = ImageDraw.Draw(img)
    S.outlined(d, (880, 90), "ROAD TRIP!", S.font(110, True), S.ORANGE, stroke=S.DEEP, sw=12, anchor="mm")
    S.outlined(d, (880, 205), "BUCKLE UP!", S.font(84, True), S.YEL, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
