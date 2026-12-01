"""Entwurf C: viktorianisches Gold, PaddyZockt-Rot und das rote P als Herz des Motivs."""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 512
S = SIZE * 3
GOLD, GOLD_LIGHT, GOLD_DARK = (214, 172, 94), (247, 224, 168), (128, 96, 46)
RED, RED_DARK = (229, 9, 20), (168, 7, 16)
BLACK, ANTHRACITE = (10, 10, 10), (23, 23, 23)
IVORY = (250, 236, 204)
CX, CY = S / 2, S * 0.415


def font(name, size):
    return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", name), size)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def circle(d, x, y, r, **kw):
    d.ellipse([x - r, y - r, x + r, y + r], **kw)


# Hintergrund: Weinrot wie die Fensterkoepfe im Spiel, nach aussen tiefschwarz
small = Image.new("RGB", (192, 192))
for y in range(192):
    for x in range(192):
        t = min(1.0, math.hypot(x - 96, y - 192 * 0.415) / 128)
        small.putpixel((x, y), mix((96, 18, 24), BLACK, t ** 0.9))
image = small.resize((S, S), Image.BICUBIC).convert("RGBA")
lines = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(lines)

# Kartenwerk in Gold
for r in range(210, 1000, 88):
    circle(d, CX, CY, r, outline=GOLD + (34,), width=3)
for angle in range(0, 360, 10):
    a = math.radians(angle)
    d.line([CX + 210 * math.cos(a), CY + 210 * math.sin(a), CX + 900 * math.cos(a), CY + 900 * math.sin(a)],
           fill=GOLD + (20,), width=2)
for angle in range(0, 360, 5):
    a = math.radians(angle)
    inner = 440 if angle % 30 else 424
    d.line([CX + inner * math.cos(a), CY + inner * math.sin(a), CX + 462 * math.cos(a), CY + 462 * math.sin(a)],
           fill=GOLD + (110,), width=4)
circle(d, CX, CY, 466, outline=GOLD + (130,), width=4)

angles = [-90, 30, 150]
ends = [(CX + 385 * math.cos(math.radians(a)), CY + 385 * math.sin(math.radians(a))) for a in angles]

image = Image.alpha_composite(image, lines)

# rotes Leuchten unter den Wegen
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
g = ImageDraw.Draw(glow)
for ex, ey in ends:
    g.line([CX, CY, ex, ey], fill=RED + (255,), width=60)
    circle(g, ex, ey, 122, fill=RED + (190,))
circle(g, CX, CY, 215, fill=RED + (170,))
image = Image.alpha_composite(image, glow.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(image, "RGBA")

# Wege: Goldschiene mit rotem Faden
for ex, ey in ends:
    d.line([CX, CY, ex, ey], fill=GOLD_DARK + (255,), width=30)
    d.line([CX, CY, ex, ey], fill=GOLD_LIGHT + (255,), width=20)
    d.line([CX, CY, ex, ey], fill=RED + (255,), width=6)

# Medaillons der drei Gebiete
for ex, ey in ends:
    circle(d, ex, ey, 100, fill=GOLD_DARK + (255,))
    circle(d, ex, ey, 94, fill=GOLD_LIGHT + (255,))
    circle(d, ex, ey, 82, fill=GOLD + (255,))
    circle(d, ex, ey, 72, fill=RED_DARK + (255,))
    circle(d, ex, ey, 64, fill=ANTHRACITE + (255,))

(px, py), (mx, my), (sx, sy) = ends
ink = IVORY + (255,)
for i in range(8):
    a = math.radians(i * 45)
    d.line([px + 20 * math.cos(a), py + 20 * math.sin(a), px + 45 * math.cos(a), py + 45 * math.sin(a)], fill=ink, width=16)
circle(d, px, py, 29, fill=ink)
circle(d, px, py, 11, fill=ANTHRACITE + (255,))
for side in (-1, 1):
    d.line([mx - 35 * side, my + 35, mx + 35 * side, my - 35], fill=ink, width=12)
    hx, hy = mx - 22 * side, my + 22
    d.line([hx - 14, hy - 14 * side, hx + 14, hy + 14 * side], fill=ink, width=9)
d.polygon([(sx - 44, sy - 28), (sx - 4, sy - 16), (sx - 4, sy + 35), (sx - 44, sy + 22)], fill=ink)
d.polygon([(sx + 44, sy - 28), (sx + 4, sy - 16), (sx + 4, sy + 35), (sx + 44, sy + 22)], fill=ink)

# Herzstueck: grosses Siegel mit dem roten P
circle(d, CX, CY, 190, fill=GOLD_DARK + (255,))
circle(d, CX, CY, 182, fill=GOLD_LIGHT + (255,))
circle(d, CX, CY, 166, fill=GOLD + (255,))
for angle in range(0, 360, 12):
    a = math.radians(angle)
    circle(d, CX + 154 * math.cos(a), CY + 154 * math.sin(a), 6, fill=GOLD_DARK + (255,))
circle(d, CX, CY, 140, fill=GOLD_LIGHT + (255,))
circle(d, CX, CY, 133, fill=BLACK + (255,))
# Logo ist nicht Teil des Repositorys: eigenes Bild als tools/logo_local.png ablegen oder PF_LOGO setzen
mark = Image.open(os.environ.get("PF_LOGO")
                  or os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_local.png")).convert("RGBA")
mark = mark.crop(mark.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
mark.thumbnail((200, 200), Image.LANCZOS)
image.alpha_composite(mark, (int(CX - mark.width / 2), int(CY - mark.height / 2)))
d = ImageDraw.Draw(image, "RGBA")

# Titelfeld
top = int(S * 0.728)
d.rectangle([0, top, S, S], fill=BLACK + (238,))
d.rectangle([22, top - 7, S - 23, top + 5], fill=GOLD + (255,))
d.rectangle([22, top + 11, S - 23, top + 19], fill=RED + (255,))


def centered(text, y, face, light, dark, spacing):
    """Gesperrte Schrift mit Metallverlauf."""
    widths = [d.textlength(ch, font=face) for ch in text]
    x = (S - sum(widths) - spacing * (len(text) - 1)) / 2
    mask = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mask)
    for ch, width in zip(text, widths):
        d.text((x + 5, y + 6), ch, font=face, fill=(0, 0, 0, 220))
        m.text((x, y), ch, font=face, fill=255)
        x += width + spacing
    box = mask.getbbox()
    fill = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    f = ImageDraw.Draw(fill)
    for line in range(box[1], box[3]):
        f.line([box[0], line, box[2], line], fill=mix(light, dark, (line - box[1]) / (box[3] - box[1])) + (255,))
    image.paste(fill, (0, 0), mask)


centered("THREE", int(S * 0.753), font("georgiab.ttf", 142), (255, 248, 228), (226, 202, 150), 30)
centered("FRONTIERS", int(S * 0.850), font("georgiab.ttf", 148), GOLD_LIGHT, (178, 133, 62), 10)

# Doppelrahmen mit Eckrauten
d.rectangle([10, 10, S - 11, S - 11], outline=GOLD + (255,), width=12)
d.rectangle([32, 32, S - 33, S - 33], outline=RED_DARK + (255,), width=5)
d.rectangle([44, 44, S - 45, S - 45], outline=GOLD + (150,), width=3)
for x in (38, S - 39):
    for y in (38, S - 39):
        d.polygon([(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)], fill=GOLD_LIGHT + (255,))
        d.polygon([(x, y - 17), (x + 17, y), (x, y + 17), (x - 17, y)], fill=RED + (255,))

target = sys.argv[1]
image.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(target, optimize=True)
print(target, os.path.getsize(target), "Bytes")
