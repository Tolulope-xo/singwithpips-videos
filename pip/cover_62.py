"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #62 "Sledding Hill! Count with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_62 as S

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def snow_bg(w, h, horizon):
    img = S.vgrad((110, 185, 255), (215, 238, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(img)
    for k, x in enumerate(range(-40, w + 200, 260)):
        y = horizon - 260 - 60 * (k % 2)
        d.polygon([(x - 240, horizon), (x, y), (x + 240, horizon)], fill=(150, 160, 225) if k % 2 else (135, 150, 215))
        d.polygon([(x - 70, y + 76), (x, y), (x + 70, y + 76), (x + 30, y + 60), (x, y + 84), (x - 30, y + 62)], fill=(250, 252, 255))
    for k, x in enumerate(range(30, w, 150)):
        S.pine(d, x, horizon + 30 + 15 * (k % 2), 0.45, (45, 120, 90))
    d.ellipse([-300, horizon - 10, w + 300, horizon + 500], fill=S.SNOW)
    d.rectangle([0, horizon + 200, w, h], fill=S.SNOW)
    return img

def sled_with(img, cx, base, k_sc, riders, ang=0):
    st = S.rider_states(0.0, "joy")
    for r in st.values(): r["bob"] = 0
    g = S.sled_group(0.0, riders, st)
    if k_sc != 1: g = g.resize((int(g.width * k_sc), int(g.height * k_sc)), Image.LANCZOS)
    if ang: g = g.rotate(ang, resample=Image.BICUBIC)
    img.alpha_composite(g, (int(cx - g.width / 2), int(base - g.height / 2)))

def cover():
    W, H = 1080, 1920
    img = snow_bg(W, H, 1000)
    sled_with(img, 690, 1330, 1.3, ["bunny", "chick", "seal"], -6)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.5), 330, 1880)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 190), "SLEDDING", S.font(170, True), S.RED, stroke=S.WHITE, sw=18, anchor="mm")
    S.outlined(d, (540, 190), "SLEDDING", S.font(170, True), S.RED, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 360), "HILL!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 505), "Count 1, 2, 3, 4!", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 605), "Sing with Pip", S.font(60, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = snow_bg(W, H, 470)
    sled_with(img, 900, 560, 0.95, ["bunny", "chick", "seal"], -6)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.0), 250, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (820, 95), "SLEDDING", S.font(112, True), S.RED, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (820, 215), "COUNT 1-2-3-4!", S.font(84, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
