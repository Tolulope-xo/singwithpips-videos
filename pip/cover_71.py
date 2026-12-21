"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #71 "Shake the Gift! Guess with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_71 as S

def rings(d, x, y, r0, col=(255, 255, 255)):
    for j in range(3):
        r = r0 + 45 * j
        d.arc([x - r - 60, y - r, x - r + 60, y + r], 150, 210, fill=col, width=12 - 3 * j)
        d.arc([x + r - 60, y - r, x + r + 60, y + r], -30, 30, fill=col, width=12 - 3 * j)

def cover():
    img = S.room_bg("intro").copy()
    d = ImageDraw.Draw(img)
    S.shadow(img, 720, 1330, 420)
    S.paste_rot(img, S.gift_img("maracas", 280, 210, True, 1.0), 720, 1330, -8, 1.35)
    d = ImageDraw.Draw(img)
    rings(d, 720, 1100, 230, S.RED)
    S.outlined(d, (720, 820), "?", S.font(150, True), S.YEL, stroke=S.DEEP, sw=10, anchor="mm")
    for kind, x, y in (("duck", 170, 760), ("ball", 930, 700)):
        ic = S.toy_icon(kind, 190); S.comp(img, ic, x - ic.width / 2, y - ic.height / 2)
    S.shadow(img, 320, 1590, 360)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 320, 1605, 0, 0.8)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 170), "SHAKE", S.font(170, True), S.RED, stroke=S.WHITE, sw=16, anchor="mm")
    S.outlined(d, (540, 172), "SHAKE", S.font(170, True), S.RED, stroke=S.DEEP, sw=8, anchor="mm")
    S.outlined(d, (540, 350), "THE GIFT!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 500), "What's inside?", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1730), "A Christmas guess-the-sound song", S.font(54, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1820), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = S.room_bg("intro").copy().crop((0, 640, 1080, 1248)).resize((W, 720)).convert("RGBA")
    S.shadow(img, 1100, 690, 280)
    S.paste_rot(img, S.gift_img("maracas", 280, 210, True, 1.0), 1100, 695, 8, 0.82)
    d = ImageDraw.Draw(img)
    rings(d, 1100, 560, 140, S.RED)
    S.shadow(img, 215, 700, 270)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 215, 712, 0, 0.68)
    d = ImageDraw.Draw(img)
    S.outlined(d, (680, 200), "SHAKE", S.font(140, True), S.RED, stroke=S.WHITE, sw=14, anchor="mm")
    S.outlined(d, (680, 202), "SHAKE", S.font(140, True), S.RED, stroke=S.DEEP, sw=7, anchor="mm")
    S.outlined(d, (680, 360), "THE GIFT!", S.font(116, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    S.outlined(d, (680, 490), "What's inside?", S.font(64, True), S.WHITE, stroke=S.DEEP, sw=8, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
