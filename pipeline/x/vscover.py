"""Portrait cover 1080x1920 for Shorts thumbnails.
Crests big along the bottom, team names and the three percentages above, house style.
Usage: python3 vscover.py <home_logo> <away_logo> <home_name> <away_name> <p1> <px> <p2> <league> <home_hex> <away_hex> <out.jpg>
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FBL = "/usr/share/fonts/truetype/noto/NotoSansArabic-Black.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSansArabic-SemiBold.ttf"
FL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GOLD = (232, 190, 74)

def font(p, s):
    return ImageFont.truetype(p, s)

def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)

def artext(d, xy, txt, f, fill, anchor="mm"):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)

def ltext(d, xy, txt, size, fill, anchor="mm"):
    d.text(xy, txt, font=font(FL, size), fill=fill, anchor=anchor)

def main():
    (hl, al, hn, an, p1, px, p2, league, ch, ca, out) = sys.argv[1:12]
    p1, px, p2 = int(p1), int(px), int(p2)
    hc, ac = hx(ch), hx(ca)

    img = Image.new("RGBA", (W, H), (10, 16, 28, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # colour fields: away left, home right (RTL: home on the right)
    d.polygon([(0, 0), (W // 2 + 70, 0), (W // 2 - 70, H), (0, H)], fill=shade(ac, 0.80) + (255,))
    d.polygon([(W // 2 + 70, 0), (W, 0), (W, H), (W // 2 - 70, H)], fill=shade(hc, 0.80) + (255,))

    # depth shading
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(165 * (y / H) ** 1.3))
    grad = grad.resize((W, H))
    dark = Image.new("RGBA", (W, H), (5, 8, 16, 255))
    dark.putalpha(grad)
    img = Image.alpha_composite(img, dark)
    d = ImageDraw.Draw(img, "RGBA")

    # top bar
    d.rectangle([0, 0, W, 150], fill=(8, 12, 22, 215))
    artext(d, (W - 46, 76), "توقع البروفيسور", font(FBL, 50), GOLD, anchor="rm")
    artext(d, (46, 76), league, font(FR, 38), (222, 230, 240), anchor="lm")
    d.line([(0, 150), (W, 150)], fill=GOLD + (160,), width=4)

    # names: home right, away left
    artext(d, (825, 280), hn, font(FB, 92), (255, 255, 255))
    artext(d, (255, 280), an, font(FB, 92), (255, 255, 255))

    # gold VS badge between the names
    d.ellipse([540 - 62, 280 - 62, 540 + 62, 280 + 62], fill=(10, 14, 24, 245), outline=GOLD + (255,), width=7)
    ltext(d, (540, 280), "VS", 58, (255, 255, 255))

    # three percentages: home right, draw centre, away left
    cols = [(830, p1, "فوز " + hn, (46, 158, 107)),
            (540, px, "تعادل", (150, 164, 182)),
            (250, p2, "فوز " + an, (192, 70, 63))]
    for cx, val, lab, col in cols:
        ltext(d, (cx, 480), "%d%%" % val, 88, (255, 255, 255))
        artext(d, (cx, 575), lab, font(FR, 40), col)
    d.line([(90, 660), (W - 90, 660)], fill=GOLD + (120,), width=3)

    # crests, big, along the bottom
    for cx, path, col in ((770, hl, hc), (310, al, ac)):
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.ellipse([cx - 360, 1340 - 360, cx + 360, 1340 + 360], fill=shade(col, 1.6) + (150,))
        gl = gl.filter(ImageFilter.GaussianBlur(110))
        img = Image.alpha_composite(img, gl)
        d = ImageDraw.Draw(img, "RGBA")
        logo = Image.open(path).convert("RGBA")
        bb = logo.split()[-1].getbbox()
        if bb:
            logo = logo.crop(bb)
        sc = min(470 / logo.width, 600 / logo.height)
        logo = logo.resize((max(1, int(logo.width * sc)), max(1, int(logo.height * sc))), Image.LANCZOS)
        img.paste(logo, (cx - logo.width // 2, 1340 - logo.height // 2), logo)

    # bottom strip
    d.rectangle([0, H - 120, W, H], fill=(8, 12, 22, 230))
    d.line([(0, H - 120), (W, H - 120)], fill=GOLD + (150,), width=3)
    artext(d, (W // 2, H - 78), "تقديرات إحصائية وليست ضماناً", font(FR, 34), (160, 176, 194))
    ltext(d, (W - 44, H - 30), "@theprofessorink", 26, (128, 146, 166), anchor="rm")

    img.convert("RGB").save(out, quality=88, optimize=True)
    print("saved", out)

main()
