"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #63 "Christmas Moves with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import song_63 as S

def stage_bg(w, h):
    bg = S.bg_img("intro").copy()
    S.draw_bulbs(bg, 0.0)
    if (w, h) == (1080, 1920):
        return bg
    # thumbnail: the stage band of the same background (16:9 crop)
    return bg.crop((0, 380, 1080, 988)).resize((w, h), Image.LANCZOS)

def cover():
    img = stage_bg(1080, 1920)
    S.paste_tf(img, S.tree_img(), 220, 1240, 0.75)
    S.plate(ImageDraw.Draw(img), 860, 1240, 0.55)
    S.paste_tf(img, S.jelly_img(), 860, 1242, 0.55, 1.05, 0.95)
    S.glow(img, 870, 820, 150, (255, 230, 120), 100)
    S.paste_tf(img, S.star_img(), 870, 820 + 200 * 0.55, 0.55, 1, 1, 8)
    S.paste_tf(img, S.top_img(5), 640, 1250, 0.45, 1, 1, 6)
    S.shadow(img, 470, 1290, 380)
    S.paste_tf(img, S.pip_sprite(120, True, False, True, 1.5), 470, 1300, 1.0)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 150), "CHRISTMAS", S.font(160, True), S.RED, stroke=S.WHITE, sw=18, anchor="mm")
    S.outlined(d, (540, 150), "CHRISTMAS", S.font(160, True), S.RED, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 300), "MOVES!", S.font(150, True), S.YEL, stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 1420), "Stretch! Wobble! Spin!", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    S.outlined(d, (540, 1525), "Sing with Pip", S.font(64, True), S.PIPC, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = stage_bg(W, H)
    S.paste_tf(img, S.tree_img(), 1150, 700, 0.62)
    S.glow(img, 1000, 300, 110, (255, 230, 120), 90)
    S.paste_tf(img, S.star_img(), 1000, 300 + 200 * 0.4, 0.4, 1, 1, 8)
    S.plate(ImageDraw.Draw(img), 560, 690, 0.42)
    S.paste_tf(img, S.jelly_img(), 560, 692, 0.42)
    S.shadow(img, 260, 700, 300)
    S.paste_tf(img, S.pip_sprite(120, True, False, True, 1.5), 260, 712, 0.82)
    d = ImageDraw.Draw(img)
    S.outlined(d, (780, 110), "CHRISTMAS", S.font(118, True), S.RED, stroke=S.WHITE, sw=14, anchor="mm")
    S.outlined(d, (780, 110), "CHRISTMAS", S.font(118, True), S.RED, stroke=S.DEEP, sw=8, anchor="mm")
    S.outlined(d, (720, 245), "MOVES!", S.font(112, True), S.YEL, stroke=S.DEEP, sw=13, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
