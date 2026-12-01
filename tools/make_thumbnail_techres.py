"""Vorschaubild des Zusatzes: eigener Entwurf im Stil der Hauptmod.

python -B tools/make_thumbnail_techres.py   -> tools/thumbnail_techres.png
Das Logo liegt als tools/logo_local.png vor oder wird ueber PF_LOGO angegeben.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOLS = os.path.dirname(os.path.abspath(__file__))
LOGO = os.environ.get("PF_LOGO") or os.path.join(TOOLS, "logo_local.png")
SIZE = 512
S = SIZE * 3
GOLD, GOLD_LIGHT, GOLD_DARK = (214, 172, 94), (247, 224, 168), (128, 96, 46)
RED, RED_DARK = (229, 9, 20), (168, 7, 16)
BLACK, NAVY = (10, 10, 10), (14, 20, 34)
IVORY = (250, 236, 204)
CYAN = (110, 214, 232)
CX, CY = S / 2, S * 0.392


def font(name, size):
    return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", name), size)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def circle(d, x, y, r, **kw):
    d.ellipse([x - r, y - r, x + r, y + r], **kw)


def layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


# Hintergrund: Weinrot im Zentrum, nach unten und aussen ins Nachtblau
small = Image.new("RGB", (192, 192))
for y in range(192):
    for x in range(192):
        t = min(1.0, math.hypot(x - 96, y - 75) / 125)
        edge = mix(BLACK, NAVY, min(1.0, math.hypot(x - 96, y - 75) / 170))
        small.putpixel((x, y), mix((104, 18, 28), edge, t ** 0.85))
image = small.resize((S, S), Image.BICUBIC).convert("RGBA")

lines = layer()
d = ImageDraw.Draw(lines)
for r in range(250, 1200, 92):
    circle(d, CX, CY, r, outline=GOLD + (28,), width=3)
for angle in range(0, 360, 10):
    a = math.radians(angle)
    d.line([CX + 250 * math.cos(a), CY + 250 * math.sin(a), CX + 1200 * math.cos(a), CY + 1200 * math.sin(a)],
           fill=GOLD + (17,), width=2)
for angle in range(0, 360, 4):
    a = math.radians(angle)
    inner = 566 if angle % 20 else 548
    d.line([CX + inner * math.cos(a), CY + inner * math.sin(a), CX + 586 * math.cos(a), CY + 586 * math.sin(a)],
           fill=GOLD + (80,), width=4)
image = Image.alpha_composite(image, lines)

# Umlaufbahnen: das neue Zeitalter kreist um das Siegel
for tilt, color in ((24, CYAN), (-24, GOLD_LIGHT)):
    orbit = layer()
    o = ImageDraw.Draw(orbit)
    o.ellipse([CX - 600, CY - 215, CX + 600, CY + 215], outline=color + (150,), width=7)
    orbit = orbit.rotate(tilt, resample=Image.BICUBIC, center=(CX, CY))
    image = Image.alpha_composite(image, orbit.filter(ImageFilter.GaussianBlur(14)))
    image = Image.alpha_composite(image, orbit)

nodes = [(CX - 450, CY - 245), (CX + 450, CY - 245), (CX + 450, CY + 245), (CX - 450, CY + 245)]
glow = layer()
g = ImageDraw.Draw(glow)
for x, y in nodes:
    g.line([CX, CY, x, y], fill=RED + (255,), width=46)
    circle(g, x, y, 128, fill=RED + (170,))
circle(g, CX, CY, 285, fill=RED + (190,))
image = Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(44)))
d = ImageDraw.Draw(image, "RGBA")
for x, y in nodes:
    for color, width in ((GOLD_DARK, 28), (GOLD_LIGHT, 18), (RED, 6)):
        d.line([CX, CY, x, y], fill=color + (255,), width=width)
for x, y in nodes:
    for r, color in ((112, GOLD_DARK), (106, GOLD_LIGHT), (93, GOLD), (83, RED_DARK), (75, NAVY)):
        circle(d, x, y, r, fill=color + (255,))

ink = IVORY + (255,)
# Atom
x, y = nodes[0]
for angle in (0, 60, 120):
    ring = layer()
    ImageDraw.Draw(ring).ellipse([x - 62, y - 23, x + 62, y + 23], outline=ink, width=7)
    image.alpha_composite(ring.rotate(angle, resample=Image.BICUBIC, center=(x, y)))
d = ImageDraw.Draw(image, "RGBA")
circle(d, x, y, 14, fill=RED + (255,), outline=ink, width=4)
# Rakete (schraeg)
x, y = nodes[1]
rocket = layer()
r = ImageDraw.Draw(rocket)
r.polygon([(x, y - 60), (x + 20, y - 34), (x + 23, y + 22), (x - 23, y + 22), (x - 20, y - 34)], fill=ink)
r.polygon([(x - 23, y - 2), (x - 43, y + 36), (x - 23, y + 26)], fill=ink)
r.polygon([(x + 23, y - 2), (x + 43, y + 36), (x + 23, y + 26)], fill=ink)
circle(r, x, y - 20, 11, fill=NAVY + (255,), outline=CYAN + (255,), width=5)
r.polygon([(x - 14, y + 30), (x + 14, y + 30), (x, y + 64)], fill=RED + (255,))
r.polygon([(x - 7, y + 30), (x + 7, y + 30), (x, y + 48)], fill=GOLD_LIGHT + (255,))
image.alpha_composite(rocket.rotate(-35, resample=Image.BICUBIC, center=(x, y)))
d = ImageDraw.Draw(image, "RGBA")
# Satellit
x, y = nodes[2]
sat = layer()
s = ImageDraw.Draw(sat)
for side in (-1, 1):
    left, right = sorted((x + side * 22, x + side * 62))
    s.rectangle([left, y - 20, right, y + 20], fill=CYAN + (255,), outline=ink, width=5)
    s.line([(left + right) / 2, y - 20, (left + right) / 2, y + 20], fill=ink, width=4)
    s.line([left, y, right, y], fill=ink, width=4)
s.rounded_rectangle([x - 18, y - 26, x + 18, y + 26], radius=8, fill=ink)
s.arc([x - 24, y + 22, x + 24, y + 62], 200, 340, fill=ink, width=7)
s.line([x, y + 26, x, y + 40], fill=ink, width=6)
circle(s, x, y, 8, fill=RED + (255,))
image.alpha_composite(sat.rotate(32, resample=Image.BICUBIC, center=(x, y)))
d = ImageDraw.Draw(image, "RGBA")
# Mikrochip
x, y = nodes[3]
for off in (-24, 0, 24):
    d.line([x + off, y - 56, x + off, y + 56], fill=ink, width=7)
    d.line([x - 56, y + off, x + 56, y + off], fill=ink, width=7)
d.rounded_rectangle([x - 39, y - 39, x + 39, y + 39], radius=8, fill=ink)
d.rectangle([x - 21, y - 21, x + 21, y + 21], fill=NAVY + (255,))
circle(d, x, y, 9, fill=CYAN + (255,))

# Siegel mit dem roten P
for radius, color in ((232, GOLD_DARK), (222, GOLD_LIGHT), (203, GOLD)):
    circle(d, CX, CY, radius, fill=color + (255,))
for angle in range(0, 360, 10):
    a = math.radians(angle)
    circle(d, CX + 188 * math.cos(a), CY + 188 * math.sin(a), 6, fill=GOLD_DARK + (255,))
circle(d, CX, CY, 171, fill=GOLD_LIGHT + (255,))
circle(d, CX, CY, 163, fill=BLACK + (255,))
mark = Image.open(LOGO).convert("RGBA")
mark = mark.crop(mark.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
mark.thumbnail((246, 246), Image.LANCZOS)
image.alpha_composite(mark, (int(CX - mark.width / 2), int(CY - mark.height / 2)))
d = ImageDraw.Draw(image, "RGBA")

# Titelfeld
top = int(S * 0.678)
d.rectangle([0, top, S, S], fill=BLACK + (240,))
d.rectangle([22, top - 7, S - 23, top + 5], fill=GOLD + (255,))
d.rectangle([22, top + 11, S - 23, top + 19], fill=RED + (255,))


def metal(text, y, face, light, dark, spacing):
    global d
    widths = [d.textlength(ch, font=face) for ch in text]
    x = (S - sum(widths) - spacing * (len(text) - 1)) / 2
    mask = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mask)
    for ch, width in zip(text, widths):
        d.text((x + 5, y + 6), ch, font=face, fill=(0, 0, 0, 220))
        m.text((x, y), ch, font=face, fill=255)
        x += width + spacing
    box = mask.getbbox()
    fill = layer()
    f = ImageDraw.Draw(fill)
    for line in range(box[1], box[3]):
        f.line([box[0], line, box[2], line], fill=mix(light, dark, (line - box[1]) / (box[3] - box[1])) + (255,))
    image.paste(fill, (0, 0), mask)
    d = ImageDraw.Draw(image, "RGBA")


metal("THREE FRONTIERS", int(S * 0.707), font("georgiab.ttf", 112), GOLD_LIGHT, (188, 144, 70), 6)

# Banner "Tech & Res"
by, bh = int(S * 0.815), 178
bx0, bx1 = 205, S - 205
for direction, edge in ((-1, bx0), (1, bx1)):
    tail = [(edge - direction * 20, by + 26), (edge + direction * 105, by + 26), (edge + direction * 62, by + 26 + bh / 2),
            (edge + direction * 105, by + 26 + bh), (edge - direction * 20, by + 26 + bh)]
    d.polygon(tail, fill=(104, 5, 12, 255), outline=GOLD + (255,))
d.rectangle([bx0, by, bx1, by + bh], fill=GOLD + (255,))
for line in range(by + 8, by + bh - 7):
    t = (line - by - 8) / (bh - 15)
    d.line([bx0 + 8, line, bx1 - 8, line], fill=mix(RED, RED_DARK, t) + (255,))
d.rectangle([bx0 + 18, by + 18, bx1 - 18, by + bh - 18], outline=GOLD_LIGHT + (190,), width=3)
face = font("georgiab.ttf", 100)
text = "TECH & RES"
widths = [d.textlength(ch, font=face) for ch in text]
x = (S - sum(widths) - 8 * (len(text) - 1)) / 2
box = face.getbbox(text)
ty = by + bh / 2 - (box[1] + box[3]) / 2
for ch, width in zip(text, widths):
    d.text((x + 4, ty + 5), ch, font=face, fill=(40, 0, 0, 230))
    d.text((x, ty), ch, font=face, fill=(255, 246, 226, 255))
    x += width + 8

# Doppelrahmen mit Eckrauten
d.rectangle([10, 10, S - 11, S - 11], outline=GOLD + (255,), width=12)
d.rectangle([32, 32, S - 33, S - 33], outline=RED_DARK + (255,), width=5)
d.rectangle([44, 44, S - 45, S - 45], outline=GOLD + (150,), width=3)
for x in (38, S - 39):
    for y in (38, S - 39):
        d.polygon([(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)], fill=GOLD_LIGHT + (255,))
        d.polygon([(x, y - 17), (x + 17, y), (x, y + 17), (x - 17, y)], fill=RED + (255,))

target = os.path.join(TOOLS, "thumbnail_techres.png")
image.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(target, optimize=True)
print(target, os.path.getsize(target), "Bytes")
