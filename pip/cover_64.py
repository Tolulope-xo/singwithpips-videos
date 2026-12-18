"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #64 "Good Manners at Granny's!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_64 as S

def porch(w, h):
    bg = S.bg_img("porch").copy()
    S.fairy_lights(bg, 0.0)
    S.glow(bg, 542, 795, 110, (255, 220, 120), 80)
    def gran():
        S.paste_rot(bg, S.granny_img(True, False, True, 40), S.DOOR_X, S.DOOR_B + 8, 0, 0.9)
    S.door_layer(bg, 0.0, 1.0, 0.0, gran)
    if (w, h) == (1080, 1920):
        return bg
    return bg.crop((0, 420, 1080, 1028)).resize((w, h), Image.LANCZOS)

def cover():
    img = porch(1080, 1920)
    d = ImageDraw.Draw(img)
    # Pip big and happy in the winter outfit, a plate of jollof rice on a little stool
    S.stool(d, 880, 1160, 0.8)
    S.rice_plate(d, 880, 1150, 1.0)
    sc = 1.0
    S.shadow(img, 640, 1290, 380)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 640, 1300, 0, 1.0)
    # outfit at k=1.5 sprite scale (sprite 570x660 drawn at scale 1.0 -> Pip scale 1.5)
    S.outfit(img, 640, 1292, 1.5, 0, True, True, False)
    S.hearts_up(img, 0.6, 0.0, 420, 760, 1.3, 6, 3)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 150), "GOOD", S.font(160, True), S.PINK, stroke=S.WHITE, sw=18, anchor="mm")
    S.outlined(d, (540, 150), "GOOD", S.font(160, True), S.PINK, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 300), "MANNERS!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 1420), "Hello! Please! Thank you!", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1525), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = porch(W, H)
    d = ImageDraw.Draw(img)
    S.stool(d, 1170, 620, 0.55)
    S.rice_plate(d, 1170, 610, 0.85)
    S.shadow(img, 930, 700, 260)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 930, 708, 0, 0.62)
    S.outfit(img, 930, 700, 1.5 * 0.62, 0, True, True, False)
    d = ImageDraw.Draw(img)
    S.outlined(d, (470, 110), "GOOD", S.font(140, True), S.PINK, stroke=S.WHITE, sw=16, anchor="mm")
    S.outlined(d, (470, 110), "GOOD", S.font(140, True), S.PINK, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (470, 250), "MANNERS!", S.font(130, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
