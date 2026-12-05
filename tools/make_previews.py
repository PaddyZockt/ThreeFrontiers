"""Workshop-Vorschaubilder im Stil des Vorschaubilds (Entwurf C): Ausschnitte der Mod im Goldrahmen.

Aufruf: python -B tools/make_previews.py [Screenshot-Ordner]
Ausschnitte sind in Pixeln der 2560x1440-Screenshots angegeben.
"""
import glob
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
GOLD, GOLD_LIGHT, GOLD_DARK = (214, 172, 94), (247, 224, 168), (128, 96, 46)
RED, RED_DARK = (229, 9, 20), (168, 7, 16)
BLACK = (10, 10, 10)
IVORY = (250, 236, 204)
LINE_Y = 196  # Unterkante des Titelfelds

# Screenshot-Ordner: Argument oder der erste Victoria-3-Ordner von Steam
SHOTS = sys.argv[1] if len(sys.argv) > 1 else (glob.glob(r"D:\Steam\userdata\*\760\remote\529340\screenshots") or ["."])[0]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "release", "vorschau")
# Logo ist nicht Teil des Repositorys: eigenes Bild als tools/logo_local.png ablegen oder PF_LOGO setzen
LOGO = os.environ.get("PF_LOGO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_local.png")


def font(name, size):
    return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", name), size)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def circle(d, x, y, r, **kw):
    d.ellipse([x - r, y - r, x + r, y + r], **kw)


def background():
    small = Image.new("RGB", (192, 108))
    for y in range(108):
        for x in range(192):
            t = min(1.0, math.hypot(x - 96, y - 62) / 112)
            small.putpixel((x, y), mix((92, 17, 23), BLACK, t ** 0.9))
    image = small.resize((W, H), Image.BICUBIC).convert("RGBA")
    lines = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    cx, cy = W, H * 1.15
    for r in range(240, 2400, 120):
        circle(d, cx, cy, r, outline=GOLD + (30,), width=3)
    for angle in range(0, 360, 10):
        a = math.radians(angle)
        d.line([cx + 240 * math.cos(a), cy + 240 * math.sin(a), cx + 2500 * math.cos(a), cy + 2500 * math.sin(a)],
               fill=GOLD + (18,), width=2)
    return Image.alpha_composite(image, lines.resize((W, H), Image.LANCZOS))


def metal_text(image, text, y, face, light, dark, spacing):
    """Gesperrte Schrift mit Metallverlauf, mittig."""
    d = ImageDraw.Draw(image)
    widths = [d.textlength(ch, font=face) for ch in text]
    x = (W - sum(widths) - spacing * (len(text) - 1)) / 2
    mask = Image.new("L", (W, H), 0)
    m = ImageDraw.Draw(mask)
    for ch, width in zip(text, widths):
        d.text((x + 3, y + 4), ch, font=face, fill=(0, 0, 0, 255))
        m.text((x, y), ch, font=face, fill=255)
        x += width + spacing
    box = mask.getbbox()
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageDraw.Draw(fill)
    for line in range(box[1], box[3]):
        f.line([box[0], line, box[2], line], fill=mix(light, dark, (line - box[1]) / (box[3] - box[1])) + (255,))
    image.paste(fill, (0, 0), mask)


def seal(image, x, y, radius):
    """Das Siegel mit dem roten P aus dem Vorschaubild."""
    s = radius * 8
    big = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    c = s / 2
    for factor, color in ((1.0, GOLD_DARK), (0.955, GOLD_LIGHT), (0.875, GOLD), (0.735, GOLD_LIGHT), (0.70, BLACK)):
        circle(d, c, c, c * factor, fill=color + (255,))
    for angle in range(0, 360, 15):
        a = math.radians(angle)
        circle(d, c + c * 0.81 * math.cos(a), c + c * 0.81 * math.sin(a), c * 0.032, fill=GOLD_DARK + (255,))
    mark = Image.open(LOGO).convert("RGBA")
    mark = mark.crop(mark.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    mark.thumbnail((int(s * 0.52), int(s * 0.52)), Image.LANCZOS)
    big.alpha_composite(mark, (int(c - mark.width / 2), int(c - mark.height / 2)))
    big = big.resize((radius * 2, radius * 2), Image.LANCZOS)
    image.alpha_composite(big, (x - radius, y - radius))


def canvas(title, subtitle):
    image = background()
    d = ImageDraw.Draw(image, "RGBA")
    d.rectangle([0, 0, W, LINE_Y - 8], fill=BLACK + (232,))
    d.rectangle([12, LINE_Y - 8, W - 13, LINE_Y - 3], fill=GOLD + (255,))
    d.rectangle([12, LINE_Y, W - 13, LINE_Y + 3], fill=RED + (255,))
    size = 68
    text = title.upper()
    while d.textlength(text, font=font("georgiab.ttf", size)) + 5 * (len(text) - 1) > W - 470:  # Platz fuer die Siegel
        size -= 2
    metal_text(image, text, 40 + (68 - size) // 2, font("georgiab.ttf", size), (255, 244, 214), (186, 142, 70), 5)
    metal_text(image, subtitle, 128, font("georgiai.ttf", 32), IVORY, (218, 192, 140), 1)
    return image


def frame(image):
    d = ImageDraw.Draw(image, "RGBA")
    d.rectangle([6, 6, W - 7, H - 7], outline=GOLD + (255,), width=7)
    d.rectangle([19, 19, W - 20, H - 20], outline=RED_DARK + (255,), width=3)
    d.rectangle([27, 27, W - 28, H - 28], outline=GOLD + (150,), width=2)
    for x in (22, W - 23):
        for y in (22, H - 23):
            d.polygon([(x, y - 20), (x + 20, y), (x, y + 20), (x - 20, y)], fill=GOLD_LIGHT + (255,))
            d.polygon([(x, y - 10), (x + 10, y), (x, y + 10), (x - 10, y)], fill=RED + (255,))
    seal(image, 132, 100, 70)
    seal(image, W - 132, 100, 70)


def cut(shot, box, scale):
    day = "" if len(shot) > 6 else "20261201"  # Aufnahmen spaeterer Tage mit vollem Zeitstempel angeben
    source = Image.open(os.path.join(SHOTS, f"{day}{shot}_1.jpg")).convert("RGB")
    assert source.size == (2560, 1440), source.size
    part = source.crop(box)
    part = part.resize((round(part.width * scale), round(part.height * scale)), Image.LANCZOS)
    return part.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45)) if scale > 1 else part


def stack(*parts):
    """Streifen aus demselben Fenster direkt untereinander setzen."""
    result = Image.new("RGB", (max(p.width for p in parts), sum(p.height for p in parts)))
    y = 0
    for part in parts:
        result.paste(part, (0, y))
        y += part.height
    return result


def place(image, part, x, y):
    """Ausschnitt mit Schatten und Gold-Rot-Gold-Rand einsetzen; x/y ist die linke obere Ecke."""
    x, y = round(x), round(y)
    w, h = part.size
    assert x >= 40 and y >= LINE_Y + 16 and x + w <= W - 40 and y + h <= H - 40, (x, y, w, h)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([x - 6, y + 6, x + w + 14, y + h + 22], fill=(0, 0, 0, 210))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(image, "RGBA")
    d.rectangle([x - 9, y - 9, x + w + 8, y + h + 8], fill=GOLD + (255,))
    d.rectangle([x - 5, y - 5, x + w + 4, y + h + 4], fill=RED_DARK + (255,))
    d.rectangle([x - 2, y - 2, x + w + 1, y + h + 1], fill=GOLD_LIGHT + (255,))
    image.paste(part, (x, y))


def center(part):
    return (W - part.width) / 2


def px(*box):
    """Kasten aus Koordinaten einer auf 2000x1125 verkleinerten Ansicht."""
    return tuple(round(v * 1.28) for v in box)


AREA_TOP, AREA_BOTTOM = LINE_Y + 4, H - 28


def middle(height):
    return AREA_TOP + (AREA_BOTTOM - AREA_TOP - height) / 2


def save(image, name):
    frame(image)
    os.makedirs(OUT, exist_ok=True)
    target = os.path.normpath(os.path.join(OUT, name))
    image.convert("RGB").save(target, quality=92, optimize=True, subsampling=0)
    print(target, os.path.getsize(target) // 1024, "KB")


# 1 Das Fenster, in zwei Haelften nebeneinander
image = canvas("Research on more than one front", "Two side slots keep working while your main research runs")
title = cut("153841", px(88, 90, 488, 172), 1.5)
head = cut("153841", px(54, 183, 524, 358), 1.5)
slots = cut("153841", px(54, 362, 524, 842), 1.27)
gap = (W - head.width - slots.width) / 3
y = middle(title.height + head.height + 50)
place(image, title, gap + (head.width - title.width) / 2, y)
place(image, head, gap, y + title.height + 50)
place(image, slots, gap * 2 + head.width, middle(slots.height))
save(image, "01_side_slots.jpg")

# 2 Forschungsbaum
image = canvas("Pick it in the tech tree", "One click puts a technology into its side slot")
button = cut("150019", px(694, 509, 1540, 630), 1.55)
card = cut("150205", px(606, 576, 1578, 750), 1.40)
y = middle(button.height + card.height + 70)
place(image, button, center(button), y)
place(image, card, center(card), y + button.height + 70)
save(image, "02_tech_tree.jpg")

# 3 Etat und Spielregel
image = canvas("Fund your research", "Four paid budget levels, with a game rule for their cost")
budget = cut("153841", px(55, 261, 523, 355), 2.25)
rule = cut("150412", px(580, 554, 989, 712), 1.75)
y = middle(budget.height + rule.height + 70)
place(image, budget, center(budget), y)
place(image, rule, center(rule), y + budget.height + 70)
save(image, "03_budget.jpg")

# 4 Hinweis und Tooltip
image = canvas("No slot left idle", "An alert reports empty slots, the Technology button lists them all")
bulb = cut("152411", px(747, 7, 801, 61), 2.6)
alert = cut("152411", px(810, 4, 1346, 162), 1.7)
tip = cut("151440", px(149, 535, 531, 730), 1.65)
y = middle(alert.height + tip.height + 60)
left = (W - bulb.width - 50 - alert.width) / 2
place(image, bulb, left, y + (alert.height - bulb.height) / 2)
place(image, alert, left + bulb.width + 50, y)
place(image, tip, center(tip), y + alert.height + 60)
save(image, "04_alert_tooltip.jpg")

# 5 Bildung
image = canvas("Schools make a difference", "School law and institution level raise the share of each side slot")
chips = [
    stack(cut("150325", px(1245, 267, 1625, 303), 1.18), cut("150325", px(1245, 620, 1625, 642), 1.18)),
    stack(cut("150327", px(1243, 358, 1623, 394), 1.18), cut("150327", px(1243, 694, 1623, 716), 1.18)),
    stack(cut("150329", px(1309, 453, 1689, 489), 1.18), cut("150329", px(1309, 691, 1689, 713), 1.18)),
]
level = cut("150316", px(1383, 513, 1677, 652), 2.15)
y = middle(chips[0].height + level.height + 100)
gap = (W - sum(c.width for c in chips)) / 4
x = gap
for chip in chips:
    place(image, chip, x, y)
    x += chip.width + gap
place(image, level, center(level), y + chips[0].height + 100)
save(image, "05_schools.jpg")

# 6 Ereignisse
image = canvas("Seven research events", "Some answers depend on your laws and government")
event = cut("151544", px(455, 238, 1546, 890), 0.97)
place(image, event, center(event), middle(event.height))
save(image, "06_events.jpg")

# 7 Uni-Kompanien: alle Wappen, die allgemeine Stiftung zuletzt
UNIVERSITIES = (
    ("harvard", "Harvard"), ("mit", "MIT"), ("toronto", "Toronto"), ("mexico", "Mexico"), ("oxford", "Oxford"),
    ("cambridge", "Cambridge"), ("edinburgh", "Edinburgh"), ("humboldt", "Humboldt Berlin"),
    ("heidelberg", "Heidelberg"), ("tum", "TU Munich"), ("eth", "ETH Zurich"), ("vienna", "Vienna"),
    ("krakow", "Kraków"), ("sorbonne", "Sorbonne"), ("leiden", "Leiden"), ("delft", "Delft"),
    ("leuven", "Leuven"), ("bologna", "Bologna"), ("milan", "Milan"), ("salamanca", "Salamanca"),
    ("coimbra", "Coimbra"), ("uppsala", "Uppsala"), ("kth", "KTH Stockholm"), ("copenhagen", "Copenhagen"),
    ("christiania", "Christiania"), ("moscow", "Moscow"), ("petersburg", "St Petersburg"),
    ("istanbul", "Istanbul"), ("tehran", "Dar al-Fonun"), ("alazhar", "Al-Azhar"), ("capetown", "Cape Town"),
    ("calcutta", "Calcutta"), ("peking", "Peking"), ("tokyo", "Tokyo"), ("sydney", "Sydney"),
    ("buenosaires", "Buenos Aires"), ("santiago", "Chile"), ("generic", "National Foundation"))
image = canvas("Universities become companies", "37 famous universities and a national foundation for everyone else")
label = font("georgia.ttf", 20)
columns, cell_w, row_height, top = 8, 226, 166, 226
for index, (short, name) in enumerate(UNIVERSITIES):
    row, column = divmod(index, columns)
    count = min(columns, len(UNIVERSITIES) - row * columns)
    x = round((W - count * cell_w) / 2 + column * cell_w + (cell_w - 158) / 2)
    y = top + row * row_height
    emblem = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wappen", f"pf_uni_{short}.dds"))
    emblem = emblem.convert("RGBA").crop((6, 42, 250, 214)).resize((158, 111), Image.LANCZOS)
    place(image, emblem.convert("RGB"), x, y)
    d = ImageDraw.Draw(image)
    d.text((x + 79 - d.textlength(name, font=label) / 2, y + 120), name, font=label, fill=IVORY)
save(image, "07_universities.jpg")

# 8 Wissenschaftspreis
image = canvas("Win the Science Prize", "From 1901, one country in the world is honoured each year")
prize = cut("20261203232955", px(458, 238, 1545, 892), 0.97)
place(image, prize, center(prize), middle(prize.height))
save(image, "08_science_prize.jpg")

# 9 Auslandsstipendien
image = canvas("Scholarships abroad", "Send your students to a country that researches more than you")
grant = cut("20261203230230", px(458, 238, 1545, 892), 0.97)
place(image, grant, center(grant), middle(grant.height))
save(image, "09_scholarships.jpg")
