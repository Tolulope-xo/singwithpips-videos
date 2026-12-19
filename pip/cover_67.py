"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #67 "Christmas Lights! Count with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_67 as S

def garland(img, pts, r, nums=True, sag=40):
    path = S.wire_path(pts, sag, 200)
    ImageDraw.Draw(img).line(path, fill=(26, 64, 40), width=max(4, r // 6), joint="curve")
    n = len(pts)
    bulbs = [path[int((k + 0.5) / 10 * (len(path) - 1))] for k in range(10)]
    gl = []
    for k, (x, y) in enumerate(bulbs):
        cx, cy = S.bulb_center(x, y, r); gl.append((cx, cy, r * 3, S.BULB_ON[S.BULB_COLS[k]], 170))
    S.glows(img, gl)
    d = ImageDraw.Draw(img)
    for k, (x, y) in enumerate(bulbs):
        S.draw_bulb(img, x, y, r, S.BULB_COLS[k], 1.0, 8 * math.sin(k * 1.7))
        if nums:
            cx, cy = S.bulb_center(x, y, r)
            S.outlined(d, (cx, cy + 4), str(k + 1), S.font(int(r * 0.95), True), S.WHITE, stroke=S.DEEP, sw=5, anchor="mm")

def cover():
    img = S.vgrad(S.SKY_TOP, S.SKY_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)
    S.stars_field(d, 90, (0, 0, S.W, 1300), 4, 3.6)
    S.snow_ground(d, 1420, (238, 244, 252), 3)
    garland(img, [(30, 540), (1050, 540)], 40, sag=150)
    S.shadow(img, 540, 1560, 460)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 540, 1575, 0, 0.95)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 170), "COUNT THE", S.font(140, True), S.WHITE, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 330), "LIGHTS!", S.font(190, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 1680), "Christmas counting 1 to 10", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1780), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = S.vgrad(S.SKY_TOP, S.SKY_BOT, W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    S.stars_field(d, 60, (0, 0, W, 600), 5, 3.4)
    d.rectangle([0, 640, W, H], fill=(238, 244, 252)); d.ellipse([-100, 600, 700, 760], fill=(238, 244, 252))
    garland(img, [(560, 280), (1250, 280)], 30, sag=90)
    S.shadow(img, 290, 700, 340)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 290, 712, 0, 0.8)
    d = ImageDraw.Draw(img)
    S.outlined(d, (900, 110), "COUNT THE", S.font(96, True), S.WHITE, stroke=S.DEEP, sw=12, anchor="mm")
    S.outlined(d, (900, 590), "LIGHTS!", S.font(130, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
