#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 670 (PIL, offline).

A cena é a TV antiga: antena de coelho, carcaça de madeira, tela
chuviscada com o sinal das menções (pico em vermelho) e botões giratórios.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")
W, H = 960, 620


def fonte(tam, negrito=False):
    nomes = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for n in nomes:
        if os.path.exists(n):
            return ImageFont.truetype(n, tam)
    return ImageFont.load_default()


SERIE = [("10/12", 2), ("11/12", 2), ("12/12", 5), ("13/12", 1), ("14/12", 2)]


def cena(semente=7, barras=5):
    img = Image.new("RGB", (W, H), (35, 35, 43))
    d = ImageDraw.Draw(img, "RGBA")
    # antena de coelho
    d.line([440, 150, 240, 30], fill=(192, 192, 200), width=6)
    d.line([520, 150, 740, 24], fill=(192, 192, 200), width=6)
    d.ellipse([228, 18, 252, 42], fill=(214, 69, 65))
    d.ellipse([728, 12, 752, 36], fill=(214, 69, 65))
    # carcaça
    d.rounded_rectangle([110, 140, 850, 540], 30, fill=(107, 74, 47),
                        outline=(74, 50, 32), width=8)
    for y in range(170, 536, 34):
        d.line([126, y, 834, y], fill=(96, 65, 40, 120), width=2)
    # tela
    d.rounded_rectangle([150, 172, 700, 508], 46, fill=(22, 36, 27),
                        outline=(13, 23, 16), width=6)
    rng = random.Random(semente)
    for _ in range(700):  # chuvisco
        x = rng.randint(162, 688)
        y = rng.randint(184, 496)
        tom = rng.randint(90, 200)
        d.point((x, y), fill=(tom, tom + 20, tom, 110))
    d.text((425, 216), "MONITOR DE MENÇÕES", font=fonte(31, True),
           fill=(207, 232, 200), anchor="mm")
    d.text((425, 250), "Café Serra Azul · 12 menções · pico em 12/12",
           font=fonte(18), fill=(159, 184, 164), anchor="mm")
    maior = max(v for _, v in SERIE)
    for i, (dia, valor) in enumerate(SERIE[:barras]):
        x = 210 + i * 88
        h = int(150 * valor / maior)
        cor = (214, 69, 65) if valor == maior else (127, 201, 127)
        d.rectangle([x, 448 - h, x + 56, 448], fill=cor)
        d.text((x + 28, 466), dia, font=fonte(16), fill=(159, 184, 164),
               anchor="mm")
    d.line([190, 448, 662, 448], fill=(58, 90, 68), width=3)
    # botões giratórios + alto-falante + LED
    for cy in (232, 332):
        d.ellipse([728, cy - 36, 800, cy + 36], fill=(51, 36, 26),
                  outline=(201, 162, 39), width=5)
        d.line([764, cy, 764, cy - 28], fill=(201, 162, 39), width=5)
    d.rounded_rectangle([732, 402, 796, 478], 8, fill=(74, 50, 32))
    for i in range(6):
        d.line([740, 414 + i * 11, 788, 414 + i * 11], fill=(46, 28, 14),
               width=4)
    d.ellipse([756, 494, 772, 510], fill=(127, 201, 127))
    # pezinhos
    d.polygon([(220, 540), (244, 540), (232, 578), (208, 578)], fill=(61, 42, 24))
    d.polygon([(716, 540), (740, 540), (752, 578), (728, 578)], fill=(61, 42, 24))
    d.text((W // 2, 600), "ARA 670 · 127.0.0.1:6700 · sentimento por léxico",
           font=fonte(17), fill=(154, 154, 168), anchor="mm")
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena().save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(semente=s, barras=b)
               for s, b in [(1, 0), (2, 2), (3, 3), (4, 4), (5, 5), (6, 5), (7, 5)]]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=380, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
