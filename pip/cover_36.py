"""Cover (1080x1920) + YouTube thumbnail (1280x720) for Sing with Pip #36 "Hot Cocoa Counting with Pip!"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
import song_36 as S

def scene(w, h, gy, lanterns=True):
    bg = S.vgrad((120, 90, 175), (255, 180, 150), w, h).convert("RGBA"); d = ImageDraw.Draw(bg)
    S.stars_field(d, 40, (20, 20, w - 20, gy * 0.6), 3, 4)
    for x in (range(40, w, 120) if lanterns else []):
        S.lantern(d, x, gy * 0.42 + 30 * math.sin(x / 140), [S.YEL, (255, 160, 120), (255, 200, 230)][(x // 120) % 3])
    d.ellipse([-w * 0.2, gy - 120, w * 0.6, gy + 100], fill=(120, 95, 160)); d.ellipse([w * 0.4, gy - 100, w * 1.2, gy + 120], fill=(105, 85, 150))
    d.rectangle([0, gy, w, h], fill=(170, 110, 75))
    d.rectangle([0, gy, w, gy + 30], fill=(150, 95, 55))
    return bg

def soft_glow(img, x, y, r, col=(255, 240, 210), a=130):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=col + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.35)))

def big_pip(img, cx, bottom, k):
    soft_glow(img, cx, bottom - 230 * k, 330 * k)
    spr = S.pip_sprite(120, True, False, True, k)
    img.alpha_composite(spr, (int(cx - spr.width / 2), int(bottom - spr.height)))

def big_mug(img, cx, base, s, t=0.7):
    soft_glow(img, cx, base - 200 * s, 300 * s, (255, 220, 180), 110)
    s2 = S.paste_mug(img, cx, base, s, S.MUGCOL["pip"], S.COCOA, 1.0, "dots")
    S.steam(img, cx, S.rim_y(base, s2) - 10, t, s2 * 1.3, 0, 1.0)
    r = 22 * s
    S.mug_marsh(img, cx, base, s2, [(-66, 2, r, S.MW, 0, 1), (-22, -6, r, S.MP, 0, 1), (22, 4, r, S.MW, 0, 1), (66, -3, r, S.MP, 0, 1)])

def cover():
    W, H = 1080, 1920
    img = scene(W, H, 1420)
    big_mug(img, 720, 1440, 1.7)
    for k, (x, y, c) in enumerate(((150, 900, S.MW), (940, 760, S.MP), (560, 700, S.MW), (980, 1050, S.MW))):
        S.draw_marsh(img, x, y, 40, c, [-15, 20, 8, -10][k])
    big_pip(img, 290, 1800, 1.4)
    d = ImageDraw.Draw(img)
    S.outlined(d, (540, 210), "HOT COCOA", S.font(160, True), (240, 180, 135), stroke=S.DEEP, sw=16, anchor="mm")
    S.outlined(d, (540, 390), "COUNTING!", S.font(170, True), (255, 170, 205), stroke=S.DEEP, sw=17, anchor="mm")
    for k in range(5):
        x = 300 + k * 120; y = 545
        d.ellipse([x - 48, y - 48, x + 48, y + 48], fill=S.NUMC[k], outline=S.DEEP, width=6)
        S.outlined(d, (x, y + 2), str(k + 1), S.font(62, True), S.WHITE, stroke=S.DEEP, sw=5, anchor="mm")
    S.outlined(d, (540, 1850), "Sing with Pip", S.font(84, True), (255, 255, 255), stroke=S.DEEP, sw=10, anchor="mm")
    img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "cover.jpg", quality=92)

def thumb():
    W, H = 1280, 720
    img = scene(W, H, 640, False)
    big_mug(img, 900, 690, 1.0)
    S.draw_marsh(img, 1200, 300, 34, S.MP, 15); S.draw_marsh(img, 560, 330, 30, S.MW, -12)
    big_pip(img, 250, 720, 0.98)
    d = ImageDraw.Draw(img)
    S.outlined(d, (640, 92), "HOT COCOA COUNTING!", S.font(98, True), (255, 190, 150), stroke=S.DEEP, sw=12, anchor="mm")
    for k in range(5):
        x = 480 + k * 74; y = 205
        d.ellipse([x - 32, y - 32, x + 32, y + 32], fill=S.NUMC[k], outline=S.DEEP, width=4)
        S.outlined(d, (x, y + 2), str(k + 1), S.font(40, True), S.WHITE, stroke=S.DEEP, sw=3, anchor="mm")
    img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "thumb.jpg", quality=92)

if __name__ == "__main__":
    cover(); thumb()
