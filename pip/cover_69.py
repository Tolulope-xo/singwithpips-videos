"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #69 "Merry Christmas Around the World!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_69 as S

def night(w, h, ground):
    img = S.vgrad(S.NIGHT_TOP, S.NIGHT_BOT, w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    S.stars_field(d, 50, (0, 0, w, ground - 100), 4, 4)
    d.ellipse([-300, ground - 60, w + 300, ground + 400], fill=(236, 244, 255))
    if ground + 100 < h: d.rectangle([0, ground + 100, w, h], fill=(236, 244, 255))
    return img

def cover():
    img = night(S.W, S.H, 1450)
    S.draw_globe(img, 640, 930, 330, 380)
    d = ImageDraw.Draw(img)
    S.map_pin(d, 520, 860, 1.4, (255, 110, 160)); S.map_pin(d, 690, 760, 1.4, (80, 140, 250)); S.map_pin(d, 730, 1010, 1.4, (50, 170, 90))
    S.shadow(img, 330, 1590, 420)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 330, 1605, 0, 0.9)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 170), "MERRY", S.font(160, True), S.RED, stroke=S.WHITE, sw=16, anchor="mm")
    S.outlined(d, (540, 330), "CHRISTMAS!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 480), "Around the World", S.font(86, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1700), "Hola! Bonjour! Ẹ kú ọdún!", S.font(58, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1790), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = night(W, H, 640)
    S.draw_globe(img, 300, 330, 230, 380)
    S.shadow(img, 300, 700, 300)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 300, 712, 0, 0.72)
    d = ImageDraw.Draw(img)
    S.outlined(d, (910, 170), "MERRY", S.font(130, True), S.RED, stroke=S.WHITE, sw=12, anchor="mm")
    S.outlined(d, (910, 320), "CHRISTMAS!", S.font(108, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    S.outlined(d, (910, 460), "Around the World", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
