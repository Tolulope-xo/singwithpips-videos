"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #44 "Who Says That? Farm Sounds with Pip!"."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_44 as S

def scenery(w, h, floor, barn_x, barn_s):
    bg = S.vgrad((150, 215, 255), (225, 244, 255), w, h).convert("RGBA")
    d = ImageDraw.Draw(bg)
    if h > w: S.cloud(d, w * 0.15, floor - 520 * barn_s, 0.7 * barn_s)
    S.hills(d, floor - 100, [(150, 205, 120), (130, 190, 105)], 3)
    S.barn(d, barn_x, floor + 20, barn_s)
    d.rectangle([0, floor, w, h], fill=(125, 190, 100))
    return bg

def soft_glow(img, x, y, r, col=(255, 250, 230), a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def paste(img, spr, cx, bottom):
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def animal(kind, h, mouth=True, extra=0):
    fn = S.ANIM_FN[kind]
    spr = fn(mouth, False, False, 2.0) if kind == "pig" else fn(mouth, False, False, extra, 2.0)
    return spr.resize((int(spr.width * h / spr.height), h), Image.LANCZOS)

def bubble(d, x, y, txt, col, size):
    f = S.font(size, True); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x - tw / 2 - 30, y - size * 0.75, x + tw / 2 + 30, y + size * 0.75], int(size * 0.5), fill=S.WHITE, outline=col, width=7)
    S.outlined(d, (x, y + 4), txt, f, col, stroke=S.DEEP, sw=6, anchor="mm")

def cover():
    W, H = 1080, 1920
    img = scenery(W, H, 1440, 760, 1.25)
    soft_glow(img, 380, 1300, 700, (255, 250, 235), 110)
    paste(img, animal("donkey", 560, False, 1), 830, 1640)
    paste(img, animal("rooster", 360, True, 1), 640, 1560)
    paste(img, animal("duck", 330), 920, 1790)
    paste(img, animal("pig", 340), 640, 1810)
    paste(img, S.pip_sprite(120, True, False, True, 1.5), 250, 1800)
    d = ImageDraw.Draw(img)
    bubble(d, 330, 760, "OINK!", S.PIGC, 72); bubble(d, 790, 700, "QUACK!", S.DUCKC, 72)
    S.outlined(d, (540, 220), "WHO SAYS", S.font(160, True), (255, 200, 60), stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 400), "THAT?", S.font(170, True), S.WHITE, stroke=S.DEEP, sw=18, anchor="mm")
    S.outlined(d, (540, 550), "Guess the farm animal sound!", S.font(56, True), S.YEL, stroke=S.DEEP, sw=9, anchor="mm")
    S.outlined(d, (540, 1860), "Sing with Pip", S.font(80, True), S.WHITE, stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scenery(W, H, 600, 1150, 0.7)
    soft_glow(img, 270, 460, 560, (255, 250, 235), 130)
    paste(img, S.pip_sprite(120, True, False, True, 1.25), 230, 735)
    paste(img, animal("pig", 250), 560, 705)
    paste(img, animal("duck", 250), 790, 705)
    paste(img, animal("rooster", 280, True, 1), 1000, 705)
    paste(img, animal("donkey", 320, False, 1), 1165, 712)
    d = ImageDraw.Draw(img)
    S.outlined(d, (700, 110), "FARM SOUNDS!", S.font(118, True), (255, 200, 60), stroke=S.DEEP, sw=14, anchor="mm")
    S.outlined(d, (700, 240), "Who says that?", S.font(76, True), S.WHITE, stroke=S.DEEP, sw=11, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
