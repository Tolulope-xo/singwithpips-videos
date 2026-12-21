"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #70 "Is It Christmas Yet, Pip?"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_70 as S

def chain_row(img, x0, x1, y, sag, s):
    S.draw_chain(img, 0, None, x0, x1, y, sag, s)

def cover():
    img = S.room_bg("xmas", (90, 560, 470, 900)).copy()
    S.xmas_tree(img, 0.3, 840, 1300, 1.5)
    d = ImageDraw.Draw(img)
    for x, w, h, c, r in ((700, 130, 110, S.RED, S.GOLD), (900, 120, 140, S.PIPC, S.WHITE)):
        S.present(d, x, 1330, w, h, c, r)
    chain_row(img, 150, 930, 560, 60, 1.0)
    S.calendar(img, 5, 200, 1010, 0.62)
    S.shadow(img, 560, 1590, 420)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 560, 1605, 0, 0.9)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 170), "IS IT", S.font(150, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 330), "CHRISTMAS", S.font(150, True), S.RED, stroke=S.WHITE, sw=16, anchor="mm")
    S.outlined(d, (540, 332), "CHRISTMAS", S.font(150, True), S.RED, stroke=S.DEEP, sw=8, anchor="mm")
    S.outlined(d, (540, 480), "YET?", S.font(140, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (540, 1730), "A Christmas Eve story-song", S.font(58, True), S.WHITE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1820), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    big = S.room_bg("xmas").copy().crop((0, 600, 1080, 1208)).resize((W, 720))
    img = big.convert("RGBA")
    chain_row(img, 120, 1160, 70, 40, 0.9)
    S.xmas_tree(img, 0.3, 1150, 700, 1.0)
    S.shadow(img, 300, 700, 300)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 300, 712, 0, 0.75)
    d = ImageDraw.Draw(img)
    S.outlined(d, (740, 230), "IS IT", S.font(120, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    S.outlined(d, (740, 370), "CHRISTMAS", S.font(106, True), S.RED, stroke=S.WHITE, sw=12, anchor="mm")
    S.outlined(d, (740, 372), "CHRISTMAS", S.font(106, True), S.RED, stroke=S.DEEP, sw=6, anchor="mm")
    S.outlined(d, (740, 510), "YET?", S.font(120, True), S.YEL, stroke=S.DEEP, sw=12, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
