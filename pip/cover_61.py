"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #61 "What's That Sound? Kitchen with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_61 as S

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def kitchen_bg(w, h, floor):
    wall = (255, 236, 180)
    bg = S.vgrad(S.lighter(wall, 15), wall, w, floor).convert("RGBA")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); img.alpha_composite(bg, (0, 0))
    d = ImageDraw.Draw(img)
    for yy in range(30, floor, 70):
        for xx in range(30 + (yy // 70 % 2) * 35, w, 70):
            d.ellipse([xx - 5, yy - 5, xx + 5, yy + 5], fill=S.darker(wall, 14))
    for r in range(0, (h - floor) // 60 + 1):
        for c in range(0, w // 60 + 2):
            d.rectangle([c * 60, floor + r * 60, c * 60 + 60, floor + r * 60 + 60], fill=(250, 245, 235) if (r + c) % 2 else (255, 215, 140))
    d.rectangle([0, floor - 20, w, floor], fill=S.WHITE)
    return img

def rings(img, x, y, r0, n=3, col=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for k in range(n):
        r = r0 + k * 45
        for a0, a1 in ((-40, 40), (140, 220)):
            d.arc([x - r, y - r, x + r, y + r], a0, a1, fill=S.DEEP, width=16)
            d.arc([x - r, y - r, x + r, y + r], a0, a1, fill=col, width=9)

def cover():
    W, H = 1080, 1920
    img = kitchen_bg(W, H, 1500)
    d = ImageDraw.Draw(img)
    S.WALL_CUR[0] = (255, 236, 180)
    # counter with the 4 kitchen friends
    d.rounded_rectangle([40, 1040, 1040, 1080], 14, fill=S.lighter(S.WOOD, 20))
    S.draw_kettle(d, 190, 1044, 0.85)
    S.draw_blender(d, 420, 1044, 0.78, 0.7, 0.8)
    S.draw_toaster(d, 650, 1044, 0.8, 1.0, 1.0)
    d.rounded_rectangle([790, 1030, 1010, 1044], 6, fill=(60, 60, 70))
    S.draw_pan(d, 860, 1000, 0.62, 0.85)
    rings(img, 540, 1250, 230)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.5), 540, 1880)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 190), "WHAT'S", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 360), "THAT SOUND?", S.font(128, True), S.ORANGE, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 510), "Kitchen guessing song", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 610), "Sing with Pip", S.font(60, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = kitchen_bg(W, H, 640)
    d = ImageDraw.Draw(img)
    S.WALL_CUR[0] = (255, 236, 180)
    d.rounded_rectangle([560, 560, 1270, 596], 12, fill=S.lighter(S.WOOD, 20))
    S.draw_kettle(d, 690, 562, 0.8)
    S.draw_toaster(d, 1080, 562, 0.75, 1.0, 1.0)
    rings(img, 260, 420, 190)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.0), 260, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (850, 110), "WHAT'S THAT", S.font(100, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    S.outlined(d, (850, 235), "SOUND?", S.font(120, True), S.ORANGE, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
