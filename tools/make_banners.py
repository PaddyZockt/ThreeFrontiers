"""Banner und Linkknoepfe fuer die Workshop-Seite, im Stil des Vorschaubilds. Ziel: release/banner/

    python -B tools/make_banners.py

Das rote P kommt aus tools/logo_local.png (nicht im Repository).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOLS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(TOOLS), "release", "banner")
GOLD, GOLD_LIGHT, GOLD_DARK = (214, 172, 94), (247, 224, 168), (128, 96, 46)
RED, RED_DARK = (229, 9, 20), (168, 7, 16)
BLACK, ANTHRACITE, WINE = (10, 10, 10), (23, 23, 23), (96, 18, 24)
IVORY = (250, 236, 204)
S = 3  # Ueberabtastung


def font(size):
    return ImageFont.truetype(r"C:\Windows\Fonts\georgiab.ttf", size * S)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def circle(d, x, y, r, **kw):
    d.ellipse([x - r, y - r, x + r, y + r], **kw)


def background(w, h, cx):
    small = Image.new("RGB", (160, 48))
    for y in range(48):
        for x in range(160):
            t = min(1.0, math.hypot((x / 160 - cx / w) * 1.5, (y / 48 - 0.5) * 0.7))
            small.putpixel((x, y), mix(WINE, BLACK, t ** 0.8))
    image = small.resize((w, h), Image.BICUBIC).convert("RGBA")
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    for r in range(60 * S, w, 34 * S):
        circle(d, cx, h / 2, r, outline=GOLD + (30,), width=S)
    for angle in range(0, 360, 8):
        a = math.radians(angle)
        d.line([cx + 60 * S * math.cos(a), h / 2 + 60 * S * math.sin(a), cx + w * math.cos(a), h / 2 + w * math.sin(a)],
               fill=GOLD + (17,), width=S)
    return Image.alpha_composite(image, lines)


def frame(d, w, h, corners=True):
    d.rectangle([S * 2, S * 2, w - S * 2 - 1, h - S * 2 - 1], outline=GOLD + (255,), width=S * 3)
    d.rectangle([S * 8, S * 8, w - S * 8 - 1, h - S * 8 - 1], outline=RED_DARK + (255,), width=S)
    for x in (S * 9, w - S * 9) if corners else ():
        for y in (S * 9, h - S * 9):
            for r, colour in ((8, GOLD_LIGHT), (4, RED)):
                d.polygon([(x, y - r * S), (x + r * S, y), (x, y + r * S), (x - r * S, y)], fill=colour + (255,))


def text(image, value, face, x, y, spacing=2, anchor="left"):
    """Gesperrte Schrift mit Goldverlauf, y ist die Mitte."""
    d = ImageDraw.Draw(image)
    widths = [d.textlength(ch, font=face) for ch in value]
    total = sum(widths) + spacing * S * (len(value) - 1)
    if anchor == "middle":
        x -= total / 2
    mask = Image.new("L", image.size, 0)
    m = ImageDraw.Draw(mask)
    shadow = ImageDraw.Draw(image, "RGBA")
    box = face.getbbox("H")
    top = y - (box[1] + box[3]) / 2
    for ch, width in zip(value, widths):
        shadow.text((x + 2 * S, top + 2 * S), ch, font=face, fill=(0, 0, 0, 220))
        m.text((x, top), ch, font=face, fill=255)
        x += width + spacing * S
    bounds = mask.getbbox()
    fill = Image.new("RGBA", image.size, (0, 0, 0, 0))
    f = ImageDraw.Draw(fill)
    for line in range(bounds[1], bounds[3]):
        t = (line - bounds[1]) / max(1, bounds[3] - bounds[1])
        f.line([bounds[0], line, bounds[2], line], fill=mix((255, 244, 214), (190, 146, 74), t) + (255,))
    image.paste(fill, (0, 0), mask)


def symbol(d, kind, x, y, k):
    """Zeichen in Elfenbein; k = Radius des Medaillons."""
    ink = IVORY + (255,)
    u = k / 64
    if kind == "gear":
        for i in range(8):
            a = math.radians(i * 45)
            d.line([x + 20 * u * math.cos(a), y + 20 * u * math.sin(a), x + 45 * u * math.cos(a),
                    y + 45 * u * math.sin(a)], fill=ink, width=int(16 * u))
        circle(d, x, y, 29 * u, fill=ink)
        circle(d, x, y, 11 * u, fill=ANTHRACITE + (255,))
    elif kind == "swords":
        for side in (-1, 1):
            d.line([x - 35 * u * side, y + 35 * u, x + 35 * u * side, y - 35 * u], fill=ink, width=int(12 * u))
            hx, hy = x - 22 * u * side, y + 22 * u
            d.line([hx - 14 * u, hy - 14 * u * side, hx + 14 * u, hy + 14 * u * side], fill=ink, width=int(9 * u))
    elif kind == "book":
        for side in (-1, 1):
            d.polygon([(x + 44 * u * side, y - 28 * u), (x + 4 * u * side, y - 16 * u), (x + 4 * u * side, y + 35 * u),
                       (x + 44 * u * side, y + 22 * u)], fill=ink)
    elif kind == "path":
        points = [(x - 34 * u, y + 28 * u), (x - 6 * u, y - 4 * u), (x + 6 * u, y + 12 * u), (x + 36 * u, y - 30 * u)]
        d.line(points, fill=ink, width=int(11 * u), joint="curve")
        for px, py in (points[0], points[-1]):
            circle(d, px, py, 10 * u, fill=ink)
    elif kind == "list":
        for row in (-24, 0, 24):
            circle(d, x - 30 * u, y + row * u, 7 * u, fill=ink)
            d.line([x - 14 * u, y + row * u, x + 36 * u, y + row * u], fill=ink, width=int(10 * u))
    elif kind == "info":
        circle(d, x, y - 27 * u, 10 * u, fill=ink)
        d.rectangle([x - 8 * u, y - 10 * u, x + 8 * u, y + 38 * u], fill=ink)


def medal(image, kind, x, y, r):
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    circle(ImageDraw.Draw(glow), x, y, r * 1.2, fill=RED + (170,))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r * 0.25)))
    d = ImageDraw.Draw(image, "RGBA")
    for scale, colour in ((1.0, GOLD_DARK), (0.94, GOLD_LIGHT), (0.82, GOLD), (0.72, RED_DARK), (0.64, ANTHRACITE)):
        circle(d, x, y, r * scale, fill=colour + (255,))
    if kind:
        symbol(d, kind, x, y, r * 0.64)


def save(image, name, width, height):
    os.makedirs(OUT, exist_ok=True)
    image.convert("RGB").resize((width, height), Image.LANCZOS).save(os.path.join(OUT, name), optimize=True)


def header(name, motto):
    width, height = 630, 170
    w, h = width * S, height * S
    image = background(w, h, 105 * S)
    cx, cy = 105 * S, 92 * S
    ends = [(cx + 58 * S * math.cos(math.radians(a)), cy + 58 * S * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    d = ImageDraw.Draw(image, "RGBA")
    for ex, ey in ends:
        d.line([cx, cy, ex, ey], fill=GOLD_LIGHT + (255,), width=5 * S)
        d.line([cx, cy, ex, ey], fill=RED + (255,), width=S)
    for kind, (ex, ey) in zip(("gear", "swords", "book"), ends):
        medal(image, kind, ex, ey, 19 * S)
    medal(image, None, cx, cy, 31 * S)
    logo = os.path.join(TOOLS, "logo_local.png")
    mark = Image.open(os.environ.get("PF_LOGO") or logo).convert("RGBA")
    mark = mark.crop(mark.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    mark.thumbnail((34 * S, 34 * S), Image.LANCZOS)
    image.alpha_composite(mark, (int(cx - mark.width / 2), int(cy - mark.height / 2)))
    text(image, "THREE FRONTIERS", font(33), 405 * S, 68 * S, 2, "middle")
    d = ImageDraw.Draw(image, "RGBA")
    d.rectangle([215 * S, 98 * S, 595 * S, 100 * S], fill=GOLD + (255,))
    d.rectangle([215 * S, 103 * S, 595 * S, 104 * S], fill=RED + (255,))
    text(image, motto, font(15), 405 * S, 124 * S, 1, "middle")
    frame(ImageDraw.Draw(image, "RGBA"), w, h)
    save(image, name, width, height)


def section(name, title, kind):
    width, height = 630, 76
    w, h = width * S, height * S
    image = background(w, h, 48 * S)
    medal(image, kind, 50 * S, 38 * S, 25 * S)
    text(image, title, font(24), 96 * S, 38 * S, 3)
    frame(ImageDraw.Draw(image, "RGBA"), w, h)
    save(image, name, width, height)


def button(name, title):
    width, height = 132, 40  # schmal: Steam setzt hinter jeden Link noch den Domainnamen
    w, h = width * S, height * S
    image = background(w, h, w / 2)
    text(image, title, font(15), w / 2, h / 2, 1, "middle")
    frame(ImageDraw.Draw(image, "RGBA"), w, h, corners=False)
    save(image, name, width, height)


def tech_symbol(image, kind, x, y, k):
    """Zeichen des Zusatzes, passend zu seinem Vorschaubild."""
    d = ImageDraw.Draw(image, "RGBA")
    ink = IVORY + (255,)
    u = k / 64
    if kind == "atom":
        for angle in (0, 60, 120):
            orbit = Image.new("RGBA", image.size, (0, 0, 0, 0))
            ImageDraw.Draw(orbit).ellipse([x - 48 * u, y - 18 * u, x + 48 * u, y + 18 * u], outline=ink, width=int(7 * u) or 1)
            image.alpha_composite(orbit.rotate(angle, center=(x, y), resample=Image.BICUBIC))
        circle(ImageDraw.Draw(image, "RGBA"), x, y, 10 * u, fill=RED + (255,))
    elif kind == "chip":
        for step in (-18, 0, 18):
            d.line([x - 44 * u, y + step * u, x + 44 * u, y + step * u], fill=ink, width=int(7 * u))
            d.line([x + step * u, y - 44 * u, x + step * u, y + 44 * u], fill=ink, width=int(7 * u))
        d.rectangle([x - 29 * u, y - 29 * u, x + 29 * u, y + 29 * u], fill=ink)
        d.rectangle([x - 13 * u, y - 13 * u, x + 13 * u, y + 13 * u], fill=ANTHRACITE + (255,))
    elif kind in ("rocket", "satellite"):
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        m = ImageDraw.Draw(layer)
        if kind == "rocket":
            m.polygon([(x, y - 48 * u), (x + 17 * u, y - 20 * u), (x + 17 * u, y + 22 * u), (x - 17 * u, y + 22 * u),
                       (x - 17 * u, y - 20 * u)], fill=ink)
            for side in (-1, 1):
                m.polygon([(x + 17 * u * side, y), (x + 32 * u * side, y + 30 * u), (x + 17 * u * side, y + 22 * u)], fill=ink)
            m.polygon([(x - 10 * u, y + 28 * u), (x + 10 * u, y + 28 * u), (x, y + 48 * u)], fill=RED + (255,))
            circle(m, x, y - 12 * u, 8 * u, fill=ANTHRACITE + (255,))
        else:
            m.line([x - 46 * u, y, x + 46 * u, y], fill=ink, width=int(5 * u))
            for side in (-1, 1):
                m.rectangle([x + 22 * u * side - 14 * u, y - 18 * u, x + 22 * u * side + 14 * u + 10 * u * side, y + 18 * u],
                            fill=ink) if side > 0 else \
                    m.rectangle([x - 46 * u, y - 18 * u, x - 20 * u, y + 18 * u], fill=ink)
            m.rectangle([x - 15 * u, y - 24 * u, x + 15 * u, y + 24 * u], fill=ink)
            circle(m, x, y, 8 * u, fill=RED + (255,))
        image.alpha_composite(layer.rotate(-40, center=(x, y), resample=Image.BICUBIC))


def header_addon(name, motto):
    width, height = 630, 170
    w, h = width * S, height * S
    image = background(w, h, 105 * S)
    cx, cy = 105 * S, 85 * S
    ends = [(cx + dx * S, cy + dy * S) for dx, dy in ((-58, -42), (58, -42), (-58, 42), (58, 42))]
    d = ImageDraw.Draw(image, "RGBA")
    for ex, ey in ends:
        d.line([cx, cy, ex, ey], fill=GOLD_LIGHT + (255,), width=5 * S)
        d.line([cx, cy, ex, ey], fill=RED + (255,), width=S)
    for kind, (ex, ey) in zip(("atom", "rocket", "chip", "satellite"), ends):
        medal(image, None, ex, ey, 20 * S)
        tech_symbol(image, kind, ex, ey, 20 * S * 0.64)
    medal(image, None, cx, cy, 33 * S)
    mark = Image.open(os.environ.get("PF_LOGO") or os.path.join(TOOLS, "logo_local.png")).convert("RGBA")
    mark = mark.crop(mark.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    mark.thumbnail((36 * S, 36 * S), Image.LANCZOS)
    image.alpha_composite(mark, (int(cx - mark.width / 2), int(cy - mark.height / 2)))
    text(image, "THREE FRONTIERS", font(31), 405 * S, 49 * S, 2, "middle")
    d = ImageDraw.Draw(image, "RGBA")
    d.rectangle([262 * S, 76 * S, 548 * S, 113 * S], fill=RED_DARK + (255,), outline=GOLD_LIGHT + (255,), width=2 * S)
    text(image, "TECH & RES", font(21), 405 * S, 95 * S, 3, "middle")
    text(image, motto, font(14), 405 * S, 138 * S, 1, "middle")
    frame(ImageDraw.Draw(image, "RGBA"), w, h)
    save(image, name, width, height)


header("header_en.png", "Research on more than one front")
header("header_de.png", "Forschen an mehr als einer Front")
header_addon("header_techres_en.png", "The add-on for Tech & Res")
header_addon("header_techres_de.png", "Der Zusatz für Tech & Res")
for kind, english, german, key in (("gear", "FEATURES", "FUNKTIONEN", "features"),
                                   ("path", "ROADMAP", "ENTWICKLUNGSPLAN", "roadmap"),
                                   ("list", "LOAD ORDER", "LADEREIHENFOLGE", "loadorder"),
                                   ("info", "GOOD TO KNOW", "GUT ZU WISSEN", "info")):
    section(f"{key}_en.png", english, kind)
    section(f"{key}_de.png", german, kind)
for key, title in (("github", "GITHUB"), ("twitch", "TWITCH"), ("youtube", "YOUTUBE")):
    button(f"link_{key}.png", title)
print(OUT, len(os.listdir(OUT)), "Dateien")
