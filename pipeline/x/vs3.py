"""Landscape VS card (1600x900), approved style:
two-colour diagonal field, crests, Arabic names above, gold VS ring, kicking silhouettes,
top bar (league + توقع البروفيسور), bottom strip with the three percentages and the note.
Usage: python3 vs3.py <home_logo> <away_logo> <home_name> <away_name> <p1> <px> <p2> <score> <league> <home_hex> <away_hex> <out.png>
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 900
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

def silhouette(d, cx, cy, s, flip=False, alpha=70):
    """simple kicking-player silhouette centred on cx,cy with height ~ s*2"""
    k = -1 if flip else 1
    col = (0, 0, 0, alpha)
    # head
    d.ellipse([cx - 0.10 * s, cy - 1.02 * s, cx + 0.10 * s, cy - 0.82 * s], fill=col)
    # torso (leaning)
    d.polygon([(cx - 0.15 * s, cy - 0.84 * s), (cx + 0.13 * s, cy - 0.84 * s),
               (cx + 0.16 * s, cy - 0.30 * s), (cx - 0.14 * s, cy - 0.30 * s)], fill=col)
    # standing leg
    d.polygon([(cx - 0.13 * s, cy - 0.32 * s), (cx + 0.02 * s, cy - 0.32 * s),
               (cx - 0.02 * s, cy + 0.55 * s), (cx - 0.16 * s, cy + 0.55 * s)], fill=col)
    d.polygon([(cx - 0.18 * s, cy + 0.52 * s), (cx + 0.06 * s, cy + 0.52 * s),
               (cx + 0.08 * s, cy + 0.60 * s), (cx - 0.22 * s, cy + 0.60 * s)], fill=col)
    # kicking leg extended
    d.polygon([(cx + 0.04 * s, cy - 0.34 * s), (cx + 0.16 * s, cy - 0.34 * s),
               (cx + k * 0.62 * s, cy + 0.06 * s), (cx + k * 0.56 * s, cy + 0.16 * s)], fill=col)
    d.polygon([(cx + k * 0.54 * s, cy + 0.02 * s), (cx + k * 0.70 * s, cy + 0.06 * s),
               (cx + k * 0.68 * s, cy + 0.16 * s), (cx + k * 0.50 * s, cy + 0.14 * s)], fill=col)
    # arms
    d.polygon([(cx - 0.14 * s, cy - 0.80 * s), (cx - 0.30 * s, cy - 0.50 * s),
               (cx - 0.24 * s, cy - 0.44 * s), (cx - 0.08 * s, cy - 0.72 * s)], fill=col)
    d.polygon([(cx + 0.12 * s, cy - 0.80 * s), (cx + 0.32 * s, cy - 0.54 * s),
               (cx + 0.26 * s, cy - 0.46 * s), (cx + 0.07 * s, cy - 0.72 * s)], fill=col)

def main():
    (hl, al, hn, an, p1, px, p2, score, league, ch, ca, out) = sys.argv[1:13]
    p1, px, p2 = int(p1), int(px), int(p2)
    hc, ac = hx(ch), hx(ca)

    img = Image.new("RGBA", (W, H), (10, 16, 28, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # diagonal colour fields: away (left), home (right)
    d.polygon([(0, 0), (W // 2 + 90, 0), (W // 2 - 90, H), (0, H)], fill=shade(ac, 0.80) + (255,))
    d.polygon([(W // 2 + 90, 0), (W, 0), (W, H), (W // 2 - 90, H)], fill=shade(hc, 0.80) + (255,))
    # depth shading
    # vertical darkening for depth
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(150 * (y / H) ** 1.4))
    grad = grad.resize((W, H))
    dark = Image.new("RGBA", (W, H), (5, 8, 16, 255))
    dark.putalpha(grad)
    img = Image.alpha_composite(img, dark)
    d = ImageDraw.Draw(img, "RGBA")

    # top bar
    d.rectangle([0, 0, W, 96], fill=(8, 12, 22, 210))
    artext(d, (W - 60, 48), "توقع البروفيسور", font(FBL, 44), GOLD, anchor="rm")
    artext(d, (60, 48), league.replace("·", "-"), font(FR, 40), (222, 230, 240), anchor="lm")
    d.line([(0, 96), (W, 96)], fill=GOLD + (160,), width=3)

    # crest plates + logos
    for cx, path, col in ((1210, hl, hc), (390, al, ac)):
        # soft colour glow behind the crest
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.ellipse([cx - 300, 470 - 290, cx + 290, 470 + 290], fill=shade(col, 1.6) + (150,))
        gl = gl.filter(ImageFilter.GaussianBlur(110))
        img = Image.alpha_composite(img, gl)
        d = ImageDraw.Draw(img, "RGBA")
        logo = Image.open(path).convert("RGBA")
        sc = 470 / max(logo.width, logo.height)
        logo = logo.resize((max(1, int(logo.width * sc)), max(1, int(logo.height * sc))), Image.LANCZOS)
        img.paste(logo, (cx - logo.width // 2, 470 - logo.height // 2), logo)

    # names above crests
    artext(d, (1210, 150), hn, font(FB, 72), (255, 255, 255))
    artext(d, (390, 150), an, font(FB, 72), (255, 255, 255))

    # gold VS ring
    d.ellipse([W // 2 - 88, 470 - 88, W // 2 + 88, 470 + 88], fill=(10, 14, 24, 245), outline=GOLD + (255,), width=9)
    ltext(d, (W // 2, 470), "VS", 82, (255, 255, 255))

    # silhouettes intentionally omitted until a convincing footballer asset is available

    # bottom strip
    d.rectangle([0, H - 170, W, H], fill=(8, 12, 22, 225))
    d.line([(0, H - 170), (W, H - 170)], fill=GOLD + (150,), width=3)
    # three percentages right-to-left: home (right), draw (center), away (left)
    cols = [(1180, p1, "فوز " + hn, (46, 158, 107)),
            (800, px, "تعادل", (150, 164, 182)),
            (420, p2, "فوز " + an, (192, 70, 63))]
    for cx, val, lab, col in cols:
        ltext(d, (cx, H - 122), "%d%%" % val, 56, (255, 255, 255))
        artext(d, (cx, H - 66), lab, font(FR, 32), col)
    ltext(d, (W - 44, H - 22), "@theprofessorink", 22, (128, 146, 166), anchor="rm")
    artext(d, (W // 2, H - 22), "تقديرات إحصائية وليست ضماناً", font(FR, 24), (150, 166, 184))

    img.convert("RGB").save(out, quality=95)
    print("saved", out)

main()
