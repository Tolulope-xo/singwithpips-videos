"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #65 "Pip's Gingerbread House!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_65 as S

def house_crop():
    """the finished, lit gingerbread house on its board (no characters), cropped from the scene."""
    bg = S.bg_img("sweets").copy()
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    S.board(lay); S.board_snow(lay, 1e9)
    S.draw_house(lay, 1e9, lights=1.0, wob=False)
    S.board_items(lay, 1e9, final=True)
    return bg, lay.crop((470, 740, 960, 1215))

def cover():
    bg, hc = house_crop()
    img = bg.copy()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1150, 1080, 1920], fill=(196, 140, 92))
    hc2 = hc.resize((int(hc.width * 1.45), int(hc.height * 1.45)), S.Image.LANCZOS)
    S.comp(img, hc2, 1080 - hc2.width - 10, 1330 - hc2.height)
    S.shadow(img, 300, 1330, 340)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 300, 1340, 0, 0.92)
    S.twinkles(img, 0.5, 0.0, (520, 650, 1020, 1000), 14, 1.6, 2)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 150), "GINGERBREAD", S.font(140, True), S.ORANGE, stroke=S.WHITE, sw=18, anchor="mm")
    S.outlined(d, (540, 150), "GINGERBREAD", S.font(140, True), S.ORANGE, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 300), "HOUSE!", S.font(170, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 1430), "Build it! Decorate it! Share it!", S.font(62, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1530), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    bg, hc = house_crop()
    img = bg.crop((0, 400, 1080, 1008)).resize((W, H), S.Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 640, W, H], fill=(196, 140, 92))
    hc2 = hc.resize((int(hc.width * 1.3), int(hc.height * 1.3)), S.Image.LANCZOS)
    S.comp(img, hc2, W - hc2.width - 20, 700 - hc2.height)
    S.shadow(img, 330, 700, 220)
    S.paste_rot(img, S.pip_sprite(120, True, False, True, 1.5), 330, 708, 0, 0.52)
    S.twinkles(img, 0.5, 0.0, (760, 200, 1260, 500), 10, 1.6, 2)
    d = ImageDraw.Draw(img)
    S.outlined(d, (320, 110), "GINGERBREAD", S.font(84, True), S.ORANGE, stroke=S.WHITE, sw=14, anchor="mm")
    S.outlined(d, (320, 110), "GINGERBREAD", S.font(84, True), S.ORANGE, stroke=S.DEEP, sw=8, anchor="mm")
    S.outlined(d, (320, 225), "HOUSE!", S.font(120, True), S.YEL, stroke=S.DEEP, sw=14, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
