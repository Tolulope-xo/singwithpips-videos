"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #57 "Take a Breath with Pip!"."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_57 as S

def paste_bottom(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def room(w, h, floor_y, seed=3, bunting_y=None):
    bg = S.vgrad((170, 235, 215), (225, 250, 240), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    rng = random.Random(seed)
    for k in range(int(w * h / 9000)):
        x, y = rng.uniform(0, w), rng.uniform(0, floor_y)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(195, 245, 230))
    by = floor_y * 0.08 if bunting_y is None else bunting_y
    pts = S.bez((0, by), (w * 0.3, by + floor_y * 0.08), (w * 0.7, by + floor_y * 0.08), (w, by), 40)
    d.line(pts, fill=(120, 100, 130), width=4)
    for j in range(1, 14):
        x, y = pts[int(j * 40 / 14)]
        d.polygon([(x - 24, y + 2), (x + 24, y + 2), (x, y + 48)], fill=[S.RED, S.YEL, S.BLUE, S.GREEN, S.PINK, S.ORANGE][j % 6])
    d.rectangle([0, floor_y - 16, w, floor_y], fill=(250, 250, 250))
    d.rectangle([0, floor_y, w, h], fill=(214, 160, 110))
    for k in range(8):
        y = floor_y + 26 + k * 30 + k * k * 4
        d.line([(0, y), (w, y)], fill=(190, 136, 90), width=3)
    return bg

def cover():
    W, H = 1080, 1920
    img = room(W, H, 1500, 3, 640)
    d = ImageDraw.Draw(img)
    d.ellipse([60, 1600, 1020, 1800], fill=(70, 180, 150)); d.ellipse([80, 1610, 1000, 1788], fill=(90, 200, 170))
    S.balloon(img, 800, 900, 190, (800, 1640), face=1.0)
    S.put_block(img, 2, 800, 1660, -8)
    S.pinwheel(img, 640, 1400, 80, 20, 250)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.5), 360, 1790)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 210), "TAKE A BREATH", S.font(128, True), (110, 225, 195), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 390), "WITH PIP!", S.font(180, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 545), "A calm-down song", S.font(70, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1875), "Sing with Pip", S.font(60, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = room(W, H, 600, 5, -200)
    S.balloon(img, 1110, 300, 120, (1110, 640), face=1.0)
    S.put_block(img, 2, 1110, 660, -8)
    paste_bottom(img, S.pip_sprite(120, True, False, True, 1.2), 215, 725)
    d = ImageDraw.Draw(img)
    S.outlined(d, (735, 150), "BREATHE", S.font(132, True), (110, 225, 195), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (735, 300), "WITH PIP!", S.font(108, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (735, 430), "Calm-down song", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
