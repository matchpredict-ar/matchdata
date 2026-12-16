"""VS card generator (rebuilt 11 Dec 2026): 1080x1350 Arabic prediction card.
Usage: python3 vs2.py <home_logo> <away_logo> <home_name> <away_name> <p1> <px> <p2> <score> <league> <out.png>
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

W, H = 1080, 1350
FB = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FBL = "/usr/share/fonts/truetype/noto/NotoSansArabic-Black.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSansArabic-SemiBold.ttf"
FL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def ar(t):
    return t

def font(path, size):
    return ImageFont.truetype(path, size)

def bg():
    img = Image.new("RGB", (W, H), (11, 18, 32))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(11 + 10 * t); g = int(18 + 16 * t); b = int(32 + 26 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # subtle pitch arcs
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([-260, 520, 700, 1480], outline=(255, 255, 255, 12), width=6)
    od.ellipse([380, 520, 1340, 1480], outline=(255, 255, 255, 12), width=6)
    img = Image.alpha_composite(img.convert("RGBA"), ov)
    return img

def ctext(d, xy, txt, f, fill, anchor="mm"):
    d.text(xy, ar(txt), font=f, fill=fill, anchor=anchor)

def ltext(d, xy, txt, size, fill, anchor="mm"):
    d.text(xy, txt, font=font(FL, size), fill=fill, anchor=anchor)

def main():
    hl, al, hn, an, p1, px, p2, score, league, out = sys.argv[1:11]
    p1, px, p2 = int(p1), int(px), int(p2)
    img = bg(); d = ImageDraw.Draw(img)

    # top league band
    d.rounded_rectangle([90, 54, W - 90, 132], radius=39, fill=(255, 255, 255, 18))
    ctext(d, (W // 2, 94), league.replace("·","-"), font(FR, 42), (176, 194, 214))

    # crest plates: home right, away left (RTL)
    for cx, path in ((818, hl), (262, al)):
        d.ellipse([cx - 172, 302, cx + 172, 646], fill=(255, 255, 255, 24), outline=(255, 255, 255, 40), width=3)
        logo = Image.open(path).convert("RGBA")
        logo.thumbnail((250, 250), Image.LANCZOS)
        img.paste(logo, (cx - logo.width // 2, 474 - logo.height // 2), logo)

    ltext(d, (W // 2, 474), "VS", 92, (245, 196, 81))
    d.line([(470, 560), (610, 560)], fill=(245, 196, 81, 120), width=4)

    # names
    ctext(d, (818, 700), hn, font(FB, 58), (255, 255, 255))
    ctext(d, (262, 700), an, font(FB, 58), (255, 255, 255))

    # probability panel
    x0, x1, y0, y1 = 80, W - 80, 790, 930
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(255, 255, 255, 14))
    ctext(d, (W // 2, y0 - 34), "تقديرنا الإحصائي", font(FR, 38), (150, 168, 190))
    inner = (x1 - x0) - 24
    tot = p1 + px + p2
    # RTL: away (left) -> draw -> home (right)
    segs = [(p2, (192, 70, 63)), (px, (120, 134, 154)), (p1, (46, 158, 107))]
    x = x0 + 12
    for val, col in segs:
        w = inner * val / tot
        d.rounded_rectangle([x, y0 + 14, x + w - 6, y1 - 14], radius=16, fill=col)
        if w > 70:
            ltext(d, (x + w / 2 - 3, (y0 + y1) / 2), "%d%%" % val, 44, (255, 255, 255))
        x += w

    # labels under panel
    ctext(d, (818, 986), hn, font(FR, 34), (46, 158, 107))
    ctext(d, (W // 2, 986), "تعادل", font(FR, 34), (150, 164, 182))
    ctext(d, (262, 986), an, font(FR, 34), (192, 70, 63))

    # score chip
    d.rounded_rectangle([300, 1046, W - 300, 1190], radius=26, fill=(245, 196, 81, 26), outline=(245, 196, 81, 90), width=3)
    ctext(d, (W // 2, 1090), "النتيجة الأرجح", font(FR, 36), (245, 196, 81))
    ltext(d, (W // 2, 1152), score, 62, (255, 255, 255))

    # footer
    d.line([(200, 1246), (W - 200, 1246)], fill=(255, 255, 255, 26), width=2)
    ltext(d, (W // 2, 1296), "@theprofessorink", 34, (140, 158, 178))

    img.convert("RGB").save(out, quality=95)
    print("saved", out)

main()
