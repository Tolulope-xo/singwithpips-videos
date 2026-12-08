"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #47 "Stop, Look, Listen with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_47 as S

def street(w, h, horizon, road_y0, road_y1):
    bg = S.vgrad((150, 210, 255), (230, 245, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    x = -30; k = 0
    cols = [(255, 228, 190), (210, 230, 255), (255, 210, 215), (220, 245, 215), (255, 240, 200), (230, 220, 255), (255, 228, 190)]
    roofs = [(220, 100, 85), (90, 120, 180), (170, 100, 160), (90, 150, 100), (200, 130, 70), (120, 100, 180), (220, 100, 85)]
    while x < w:
        S.house(d, x, horizon, 200, 220 + (k % 2) * 40, cols[k % 7], roofs[k % 7]); x += 230; k += 1
    d.rectangle([0, road_y0, w, road_y1], fill=S.ASPH)
    # zebra stripes across the visible road
    for x in range(20, w, 90):
        d.rectangle([x, road_y0 + 18, x + 50, road_y1 - 18], fill=(250, 250, 250))
    d.rectangle([0, road_y1, w, road_y1 + 20], fill=S.KERB)
    d.rectangle([0, road_y1 + 20, w, h], fill=S.PAVE)
    veil = Image.new("RGBA", (w, h), (255, 255, 255, 40)); bg.alpha_composite(veil)
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def signal(img, x, top, base, s):
    S.ped_signal(img, x, top, base, 1.0, s)

def cover():
    W, H = 1080, 1920
    img = street(W, H, 1180, 1180, 1520)
    soft_glow(img, 540, 1350, 900, (255, 250, 235), 140)
    signal(img, 900, 760, 1600, 1.5)
    car = S.car_side_img(0, 1.2)
    img.alpha_composite(car.transpose(Image.FLIP_LEFT_RIGHT), (-120, 1240))
    gp = S.grandpa_img(True, False, True, 40, 1.3)
    img.alpha_composite(gp, (int(270 - gp.width / 2), int(1790 - gp.height)))
    sp = S.pip_sprite(120, True, False, True, 1.5)
    img.alpha_composite(sp, (int(680 - sp.width / 2), int(1790 - sp.height)))
    ic = S.step_icon("stop", 190)
    img.alpha_composite(ic, (40, 820))
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 200), "STOP, LOOK,", S.font(150, True), S.STOPC, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 380), "LISTEN!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 540), "Cross the road safely!", S.font(66, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1870), "Sing with Pip", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = street(W, H, 430, 430, 610)
    soft_glow(img, 300, 470, 620, (255, 250, 235), 150)
    sp = S.pip_sprite(120, True, False, True, 1.2)
    img.alpha_composite(sp, (int(300 - sp.width / 2), int(735 - sp.height)))
    signal(img, 1170, 330, 720, 1.25)
    ic = S.step_icon("stop", 200)
    img.alpha_composite(ic, (870, 380))
    d = ImageDraw.Draw(img)
    S.outlined(d, (820, 110), "STOP, LOOK,", S.font(112, True), S.STOPC, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (820, 245), "LISTEN!", S.font(112, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
