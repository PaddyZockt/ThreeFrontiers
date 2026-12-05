"""Eigene Wappen fuer die Universitaets-Kompanien (keine Originallogos). Spielgrafiken nach tools/wappen/,
Uebersicht zum Ansehen nach release/wappen/.

Aufruf: python -B -P tools/make_university_icons.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_FILES = os.path.join(HERE, "wappen")  # kopiert universities.py in die Mod
OUT = os.path.join(HERE, "..", "release", "wappen")
S = 4  # Zeichengroesse = 256 * S
GOLD, LIGHT, DARK = (201, 160, 82), (246, 224, 170), (110, 80, 36)
IVORY = (245, 232, 200)


def sc(*values):
    return [v * S for v in values]


def parchment():
    """Pergamentkarte mit Schatten, wie die Kompaniebilder des Spiels (Querformat auf 256x256)."""
    rng = random.Random(7)
    noise = Image.new("L", (64, 64))
    noise.putdata([rng.randint(0, 255) for _ in range(64 * 64)])
    noise = noise.resize((256 * S, 256 * S), Image.BICUBIC)
    paper = Image.composite(Image.new("RGB", noise.size, (214, 188, 140)),
                            Image.new("RGB", noise.size, (188, 158, 108)), noise).convert("RGBA")
    mask = Image.new("L", noise.size, 0)
    ImageDraw.Draw(mask).rectangle(sc(6, 42, 249, 213), fill=255)
    image = Image.new("RGBA", noise.size, (0, 0, 0, 0))
    shadow = Image.new("RGBA", noise.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle(sc(9, 47, 252, 218), fill=(0, 0, 0, 150))
    image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3 * S)))
    image.paste(paper, (0, 0), mask)
    return image


def shield(d, color):
    def outline(grow):
        top, bottom, half = 52 - grow, 204 + grow, 62 + grow
        points = [(128 - half, top), (128 + half, top), (128 + half, 128)]
        points += [(128 + half * math.cos(a), 128 + (bottom - 128) * math.sin(a) ** 0.9)
                   for a in (i * math.pi / 40 for i in range(0, 21))]
        points += [(128 - half * math.cos(a), 128 + (bottom - 128) * math.sin(a) ** 0.9)
                   for a in (i * math.pi / 40 for i in range(20, -1, -1))]
        points += [(128 - half, 128)]
        return [(x * S, y * S) for x, y in points]

    d.polygon(outline(4), fill=DARK)
    d.polygon(outline(2), fill=LIGHT)
    d.polygon(outline(-1), fill=GOLD)
    d.polygon(outline(-5), fill=color)


def poly(d, points, fill=IVORY):
    d.polygon([(x * S, y * S) for x, y in points], fill=fill)


def box(d, x0, y0, x1, y1, fill=IVORY):
    d.rectangle(sc(x0, y0, x1, y1), fill=fill)


def disc(d, x, y, r, fill=IVORY):
    d.ellipse(sc(x - r, y - r, x + r, y + r), fill=fill)


def line(d, points, width=4, fill=IVORY):
    d.line([(x * S, y * S) for x, y in points], fill=fill, width=int(width * S), joint="curve")


def star(d, x, y, r, fill=LIGHT):
    poly(d, [(x + (r if i % 2 == 0 else r * 0.42) * math.sin(i * math.pi / 5),
              y - (r if i % 2 == 0 else r * 0.42) * math.cos(i * math.pi / 5)) for i in range(10)], fill)


# ---------------- Sinnbilder, jeweils um (128, 112)
def lamp(d, c):
    poly(d, [(92, 122), (150, 122), (140, 144), (104, 144)])
    poly(d, [(148, 124), (176, 112), (172, 122), (150, 136)])
    box(d, 112, 144, 132, 154)
    box(d, 100, 154, 144, 160)
    d.arc(sc(76, 116, 102, 142), 80, 280, fill=IVORY, width=5 * S)
    poly(d, [(172, 108), (164, 92), (176, 72), (178, 88), (183, 98)], LIGHT)


def tower(d, c):
    box(d, 108, 94, 148, 158)
    for x in (108, 124, 140):
        box(d, x, 84, x + 8, 96)
    for x in (112, 144):
        poly(d, [(x - 6, 84), (x, 62), (x + 6, 84)])
    box(d, 90, 118, 108, 158)
    box(d, 148, 118, 166, 158)
    for x in (99, 157):
        poly(d, [(x - 10, 118), (x, 100), (x + 10, 118)])
    d.pieslice(sc(118, 128, 138, 150), 180, 360, fill=c)
    box(d, 118, 139, 138, 158, c)
    disc(d, 128, 108, 6, c)


def globe(d, c):
    d.ellipse(sc(92, 68, 164, 140), outline=IVORY, width=4 * S)
    d.ellipse(sc(112, 68, 144, 140), outline=IVORY, width=3 * S)
    for y in (86, 104, 122):
        half = math.sqrt(36 ** 2 - (y - 104) ** 2)
        line(d, [(128 - half, y), (128 + half, y)], 3)
    line(d, [(128, 68), (128, 140)], 3)
    d.arc(sc(84, 60, 172, 148), 20, 160, fill=LIGHT, width=4 * S)
    line(d, [(128, 148), (128, 162)], 6, LIGHT)
    box(d, 108, 162, 148, 167, LIGHT)


def gear(d, c):
    for i in range(10):
        a = i * math.pi / 5
        poly(d, [(128 + math.cos(a + s) * r, 110 + math.sin(a + s) * r)
                 for s, r in ((-0.17, 36), (-0.11, 50), (0.11, 50), (0.17, 36))])
    disc(d, 128, 110, 38)
    disc(d, 128, 110, 24, c)
    line(d, [(128, 94), (114, 128)], 5, LIGHT)
    line(d, [(128, 94), (142, 128)], 5, LIGHT)
    disc(d, 128, 93, 6, LIGHT)


def dome(d, c):
    d.pieslice(sc(100, 74, 156, 142), 180, 360, fill=IVORY)
    box(d, 125, 60, 131, 76)
    disc(d, 128, 60, 5, LIGHT)
    box(d, 94, 108, 162, 116)
    for x in range(98, 160, 14):
        box(d, x, 116, x + 7, 146)
    poly(d, [(82, 146), (174, 146), (180, 160), (76, 160)])
    for x in (112, 128, 144):
        line(d, [(x, 82), (x, 106)], 2, c)


def mountains(d, c):
    poly(d, [(76, 152), (114, 84), (152, 152)])
    poly(d, [(112, 152), (150, 98), (182, 152)], GOLD)
    poly(d, [(103, 104), (114, 84), (126, 105), (118, 101), (112, 108)], LIGHT)
    box(d, 74, 152, 184, 158)
    star(d, 154, 74, 15)


def column(d, c):
    box(d, 98, 70, 158, 80)
    for x in (100, 156):
        disc(d, x, 86, 9)
        disc(d, x, 86, 4, c)
    box(d, 106, 80, 150, 92)
    box(d, 112, 92, 144, 146)
    for x in (120, 128, 136):
        line(d, [(x, 96), (x, 142)], 2.5, c)
    box(d, 104, 146, 152, 154)
    box(d, 96, 154, 160, 162)


def spire(d, c):
    box(d, 90, 128, 166, 160)
    box(d, 106, 108, 150, 130)
    box(d, 116, 90, 140, 110)
    poly(d, [(118, 90), (128, 68), (138, 90)])
    star(d, 128, 64, 11)
    for x in range(97, 164, 13):
        box(d, x, 136, x + 5, 150, c)
    for x in (113, 125, 137):
        box(d, x, 114, x + 5, 124, c)


def sunrise(d, c):
    d.pieslice(sc(100, 84, 156, 140), 180, 360, fill=LIGHT)
    for i in range(7):
        a = math.pi + (i + 0.5) * math.pi / 7
        line(d, [(128 + 35 * math.cos(a), 112 + 35 * math.sin(a)), (128 + 52 * math.cos(a), 112 + 52 * math.sin(a))], 4)
    for row, y in enumerate((126, 142, 158)):
        points = [(x, y + 5 * math.sin((x - 80) / 10 + row)) for x in range(86 + row * 7, 172 - row * 7, 3)]
        line(d, points, 5)


def pagoda(d, c):
    for y, half in ((78, 22), (104, 31), (130, 40)):
        poly(d, [(128 - half - 10, y + 12), (128 - half + 6, y), (128 + half - 6, y), (128 + half + 10, y + 12)])
        box(d, 128 - half + 10, y + 12, 128 + half - 10, y + 26)
        box(d, 124, y + 15, 132, y + 26, c)
    line(d, [(128, 60), (128, 78)], 4, LIGHT)
    disc(d, 128, 62, 5, LIGHT)
    box(d, 82, 156, 174, 163)


def book(d, c):
    poly(d, [(78, 112), (126, 124), (126, 162), (78, 150)])
    poly(d, [(178, 112), (130, 124), (130, 162), (178, 150)])
    for offset in (0, 10, 20):
        line(d, [(87, 124 + offset), (118, 132 + offset)], 2.5, c)
        line(d, [(169, 124 + offset), (138, 132 + offset)], 2.5, c)
    box(d, 124, 92, 132, 118, GOLD)
    poly(d, [(128, 56), (142, 78), (137, 92), (119, 92), (114, 80), (122, 70), (124, 78)], LIGHT)


def flask(d, c):
    poly(d, [(119, 68), (137, 68), (137, 98), (166, 150), (158, 162), (98, 162), (90, 150), (119, 98)])
    box(d, 113, 62, 143, 70)
    poly(d, [(108, 128), (148, 128), (160, 150), (154, 156), (102, 156), (96, 150)], c)
    for x, y, r in ((118, 142, 5), (136, 148, 4), (130, 136, 3)):
        disc(d, x, y, r, LIGHT)


def atom(d, c):
    for angle in (0, 60, 120):
        a = math.radians(angle)
        points = []
        for i in range(61):
            t = i * math.pi / 30
            x, y = 50 * math.cos(t), 19 * math.sin(t)
            points.append((128 + x * math.cos(a) - y * math.sin(a), 112 + x * math.sin(a) + y * math.cos(a)))
        line(d, points, 3.5)
    disc(d, 128, 112, 10, LIGHT)


def scales(d, c):
    line(d, [(128, 66), (128, 156)], 6)
    line(d, [(90, 82), (166, 82)], 5)
    disc(d, 128, 68, 7, LIGHT)
    for x in (92, 164):
        line(d, [(x, 82), (x - 16, 116)], 2)
        line(d, [(x, 82), (x + 16, 116)], 2)
        d.pieslice(sc(x - 18, 100, x + 18, 132), 0, 180, fill=IVORY)
    box(d, 104, 154, 152, 162)


def staff(d, c):
    line(d, [(128, 66), (128, 164)], 7)
    disc(d, 128, 66, 8, LIGHT)
    points = [(128 + 22 * math.sin(i / 7.0), 84 + i * 1.5) for i in range(48)]
    line(d, points, 6, LIGHT)
    disc(d, points[0][0] + 4, 84, 6, LIGHT)


def anchor(d, c):
    d.ellipse(sc(117, 60, 139, 82), outline=IVORY, width=5 * S)
    line(d, [(128, 80), (128, 158)], 7)
    line(d, [(106, 96), (150, 96)], 6)
    d.arc(sc(88, 82, 168, 162), 15, 165, fill=IVORY, width=7 * S)
    for x, side in ((89, -1), (167, 1)):
        poly(d, [(x + side * 8, 126), (x - side * 14, 132), (x + side * 2, 150)])


def hammers(d, c):
    line(d, [(96, 160), (156, 88)], 7)
    line(d, [(160, 160), (100, 88)], 7)
    poly(d, [(138, 76), (150, 66), (178, 98), (166, 108)], LIGHT)
    poly(d, [(78, 106), (96, 78), (110, 70), (122, 82), (106, 90), (92, 112)], LIGHT)


def wheat(d, c):
    for bend, x0 in ((-30, 118), (0, 128), (30, 138)):
        line(d, [(128, 164), (x0, 128), (128 + bend, 88)], 3.5)
        for i in range(4):
            x, y = 128 + bend * (1 - i * 0.12), 70 + i * 13
            d.ellipse(sc(x - 10, y, x - 1, y + 16), fill=LIGHT)
            d.ellipse(sc(x + 1, y, x + 10, y + 16), fill=LIGHT)
    box(d, 112, 142, 144, 151, GOLD)


def swords(d, c):
    for side in (-1, 1):
        poly(d, [(128 + side * 46, 64), (128 + side * 38, 80), (128 - side * 18, 140), (128 - side * 24, 134),
                 (128 + side * 30, 70)])
        line(d, [(128 - side * 32, 122), (128 - side * 8, 150)], 6, LIGHT)
        line(d, [(128 - side * 20, 138), (128 - side * 36, 156)], 7, GOLD)
        disc(d, 128 - side * 38, 159, 6, LIGHT)


def crescent(d, c):
    disc(d, 122, 112, 46)
    disc(d, 140, 104, 40, c)
    star(d, 150, 106, 20)


def quill(d, c):
    poly(d, [(172, 62), (176, 90), (160, 118), (132, 136), (112, 144), (116, 122), (130, 94), (150, 72)])
    line(d, [(170, 66), (100, 158)], 3.5, LIGHT)
    line(d, [(150, 92), (166, 90)], 2.5, c)
    line(d, [(136, 112), (154, 110)], 2.5, c)
    poly(d, [(84, 150), (116, 150), (110, 168), (90, 168)], GOLD)


def lion(d, c):
    """Loewenkopf mit Maehne."""
    for i in range(14):
        a = i * math.pi / 7
        poly(d, [(128 + math.cos(a + s) * r, 112 + math.sin(a + s) * r)
                 for s, r in ((-0.28, 36), (0, 54), (0.28, 36))], GOLD)
    disc(d, 128, 112, 38, GOLD)
    disc(d, 128, 114, 28)
    for x in (116, 140):
        disc(d, x, 106, 4, c)
    poly(d, [(120, 118), (136, 118), (128, 128)], c)
    line(d, [(128, 128), (128, 136)], 2.5, c)
    line(d, [(117, 136), (128, 134), (139, 136)], 2.5, c)


def eagle(d, c):
    for side in (-1, 1):
        for i in range(4):
            poly(d, [(128 + side * 6, 100 + i * 9), (128 + side * (58 - i * 7), 70 + i * 16),
                     (128 + side * (46 - i * 7), 90 + i * 16), (128 + side * 6, 116 + i * 9)])
    d.ellipse(sc(117, 88, 139, 142), fill=IVORY)
    disc(d, 128, 82, 11)
    poly(d, [(136, 78), (150, 84), (136, 89)], GOLD)
    disc(d, 130, 80, 2.5, c)
    poly(d, [(118, 134), (138, 134), (148, 164), (128, 154), (108, 164)])


def castle(d, c):
    box(d, 84, 112, 172, 160)
    for x in (82, 150):
        box(d, x, 82, x + 24, 160)
        for dx in (0, 9, 18):
            box(d, x + dx, 74, x + dx + 6, 84)
    for x in (108, 124, 140):
        box(d, x, 104, x + 8, 114)
    d.pieslice(sc(115, 128, 141, 154), 180, 360, fill=c)
    box(d, 115, 141, 141, 160, c)
    for x in (91, 159):
        box(d, x, 98, x + 6, 114, c)


def ship(d, c):
    poly(d, [(80, 134), (176, 134), (162, 156), (96, 156)])
    line(d, [(128, 66), (128, 134)], 4)
    poly(d, [(132, 72), (168, 122), (132, 122)])
    poly(d, [(123, 80), (92, 122), (123, 122)])
    poly(d, [(128, 62), (146, 68), (128, 74)], LIGHT)
    line(d, [(x, 164 + 4 * math.sin(x / 7.0)) for x in range(84, 174, 3)], 4)


def tree(d, c):
    box(d, 122, 124, 134, 162)
    for x, y, r in ((128, 84, 26), (104, 104, 21), (152, 104, 21), (118, 116, 18), (140, 116, 18)):
        disc(d, x, y, r)
    for x, y in ((110, 96), (134, 80), (150, 108), (122, 114)):
        disc(d, x, y, 4, GOLD)
    line(d, [(100, 163), (156, 163)], 5)


def sun(d, c):
    for i in range(16):
        a = i * math.pi / 8
        r = 52 if i % 2 == 0 else 40
        poly(d, [(128 + math.cos(a + s) * q, 112 + math.sin(a + s) * q)
                 for s, q in ((-0.14, 24), (0, r), (0.14, 24))], LIGHT)
    disc(d, 128, 112, 27)
    disc(d, 128, 112, 16, GOLD)


def compass(d, c):
    disc(d, 128, 70, 9, LIGHT)
    line(d, [(128, 74), (96, 160)], 6)
    line(d, [(128, 74), (160, 160)], 6)
    d.arc(sc(92, 76, 164, 138), 40, 140, fill=LIGHT, width=4 * S)
    line(d, [(128, 58), (128, 66)], 5, LIGHT)


def owl(d, c):
    d.ellipse(sc(100, 82, 156, 158), fill=IVORY)
    poly(d, [(100, 102), (98, 66), (122, 84)])
    poly(d, [(156, 102), (158, 66), (134, 84)])
    disc(d, 128, 98, 28)
    for x in (115, 141):
        disc(d, x, 98, 11, c)
        disc(d, x, 98, 4, LIGHT)
    poly(d, [(122, 108), (134, 108), (128, 120)], GOLD)
    for x, y in ((116, 132), (128, 140), (140, 132)):
        line(d, [(x - 5, y), (x, y + 6), (x + 5, y)], 2.5, c)
    box(d, 90, 156, 166, 164, GOLD)


def pyramid(d, c):
    disc(d, 158, 80, 15, LIGHT)
    poly(d, [(74, 160), (120, 88), (166, 160)])
    poly(d, [(120, 88), (166, 160), (136, 160)], GOLD)
    poly(d, [(134, 160), (162, 120), (184, 160)])
    box(d, 72, 160, 186, 165, GOLD)


EMBLEMS = (  # Kuerzel, Beschriftung im Uebersichtsblatt, Farbe, Sinnbild
    ("harvard", "Harvard", (122, 24, 38), lamp),
    ("oxford", "Oxford", (22, 38, 78), tower),
    ("humboldt", "Humboldt", (24, 78, 66), globe),
    ("tum", "TU München", (24, 82, 136), gear),
    ("sorbonne", "Sorbonne", (92, 30, 70), dome),
    ("eth", "ETH Zürich", (52, 62, 72), mountains),
    ("vienna", "Wien", (36, 52, 104), column),
    ("moscow", "Moskau", (140, 26, 26), spire),
    ("tokyo", "Tokio", (20, 70, 90), sunrise),
    ("peking", "Peking", (156, 48, 28), pagoda),
    ("mit", "MIT", (70, 72, 78), compass),
    ("toronto", "Toronto", (30, 56, 110), staff),
    ("mexico", "Mexiko", (24, 96, 62), eagle),
    ("cambridge", "Cambridge", (38, 108, 112), atom),
    ("edinburgh", "Edinburgh", (86, 26, 70), castle),
    ("heidelberg", "Heidelberg", (148, 44, 36), lion),
    ("krakow", "Krakau", (66, 42, 104), sun),
    ("leiden", "Leiden", (28, 62, 128), quill),
    ("delft", "Delft", (14, 104, 136), ship),
    ("leuven", "Löwen", (120, 74, 24), owl),
    ("bologna", "Bologna", (150, 30, 44), scales),
    ("milan", "Mailand", (24, 54, 70), hammers),
    ("salamanca", "Salamanca", (128, 52, 30), quill),
    ("coimbra", "Coimbra", (18, 82, 74), tower),
    ("uppsala", "Uppsala", (110, 30, 36), tree),
    ("kth", "KTH Stockholm", (20, 70, 132), hammers),
    ("copenhagen", "Kopenhagen", (132, 24, 32), wheat),
    ("christiania", "Christiania", (34, 60, 96), anchor),
    ("petersburg", "Sankt Petersburg", (30, 86, 60), flask),
    ("istanbul", "Istanbul", (130, 20, 42), crescent),
    ("tehran", "Teheran", (22, 100, 92), swords),
    ("alazhar", "Al-Azhar", (20, 92, 48), crescent),
    ("capetown", "Kapstadt", (96, 62, 30), mountains),
    ("calcutta", "Kalkutta", (124, 48, 78), scales),
    ("sydney", "Sydney", (36, 74, 122), wheat),
    ("buenosaires", "Buenos Aires", (52, 112, 148), sun),
    ("santiago", "Santiago", (96, 34, 30), pyramid),
    ("generic", "Allgemeine Stiftung", (56, 82, 44), book),
)


def emblem(color, symbol):
    image = parchment()
    d = ImageDraw.Draw(image)
    shield(d, color)
    symbol(d, color)
    for x in (112, 128, 144):
        star(d, x, 178, 6, GOLD)
    return image.resize((256, 256), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(GAME_FILES, exist_ok=True)
    columns, cell_w, cell_h = 7, 280, 250
    rows = (len(EMBLEMS) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell_w, rows * cell_h), (31, 36, 40))
    d = ImageDraw.Draw(sheet)
    face = ImageFont.truetype(r"C:\Windows\Fonts\georgia.ttf", 22)
    for index, (short, label, color, symbol) in enumerate(EMBLEMS):
        image = emblem(color, symbol)
        image.save(os.path.join(GAME_FILES, f"pf_uni_{short}.dds"))
        x, y = (index % columns) * cell_w + 12, (index // columns) * cell_h + 6
        sheet.paste(image, (x, y - 20), image)
        d.text((x + 128 - d.textlength(label, font=face) / 2, y + 205), label, font=face, fill=(240, 225, 190))
    sheet.save(os.path.join(OUT, "uebersicht.png"))
    print(os.path.normpath(OUT))


if __name__ == "__main__":
    main()
