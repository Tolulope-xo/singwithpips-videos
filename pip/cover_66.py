"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #66 "Shadow Show! Guess with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_66 as S

def spot_with_shadow(r=300):
    """glowing light spot with the kangaroo shadow (joey peeking) inside, cropped as one RGBA piece."""
    lay = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    S.draw_spot(lay, 1.0)
    S.place_animal(lay, S.animal_layer("kangaroo", False, 1.0, None), 0, 0, 1.0, True)
    x0, y0 = S.SPOT[0] - r - 30, S.SPOT[1] - r - 30
    return lay.crop((x0, y0, x0 + 2 * (r + 30), y0 + 2 * (r + 30)))

def qmarks(d, pts, size):
    for k, (x, y) in enumerate(pts):
        S.outlined(d, (x, y), "?", S.font(size, True), [S.YEL, S.PINK, S.ICE][k % 3], stroke=S.DEEP, sw=8, anchor="mm")

def cover():
    img = S.bg_img("kangaroo").copy()
    S.fairy_lights(img, 0.4)
    sp = spot_with_shadow()
    sp2 = sp.resize((int(sp.width * 1.25), int(sp.height * 1.25)), Image.LANCZOS)
    S.comp(img, sp2, 1080 - sp2.width + 40, 520)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1300, 1080, 1920], fill=(150, 104, 70))
    S.shadow(img, 280, 1400, 380)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 280, 1410, 0, 0.95)
    S.torch(img, 470, 1150, -35, True)
    d = ImageDraw.Draw(img)
    qmarks(d, [(420, 620), (1000, 560), (980, 1250)], 120)
    S.outlined(d, (540, 150), "WHOSE", S.font(150, True), S.LAV, stroke=S.WHITE, sw=18, anchor="mm")
    S.outlined(d, (540, 150), "WHOSE", S.font(150, True), S.LAV, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 320), "SHADOW?", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 1520), "Guess the animal shadows!", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1620), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = S.bg_img("kangaroo").crop((0, 400, 1080, 1008)).resize((W, H), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 650, W, H], fill=(150, 104, 70))
    sp = spot_with_shadow()
    sp2 = sp.resize((int(sp.width * 0.95), int(sp.height * 0.95)), Image.LANCZOS)
    S.comp(img, sp2, W - sp2.width + 10, H - sp2.height + 20)
    S.shadow(img, 250, 700, 240)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 250, 708, 0, 0.6)
    d = ImageDraw.Draw(img)
    qmarks(d, [(560, 600), (1230, 90)], 100)
    S.outlined(d, (330, 120), "WHOSE", S.font(110, True), S.LAV, stroke=S.WHITE, sw=14, anchor="mm")
    S.outlined(d, (330, 120), "WHOSE", S.font(110, True), S.LAV, stroke=S.DEEP, sw=8, anchor="mm")
    S.outlined(d, (360, 250), "SHADOW?", S.font(120, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
