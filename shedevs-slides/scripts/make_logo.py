#!/usr/bin/env python3
# Autoria: Jhennifer Kelly Nicolau da Cunha — projeto SheDev/s (IFPB)
"""Gera o wordmark "SheDev/s" (PNG transparente) com a fonte Outfit Bold.

Versões: logo_color.png (rosa + barra laranja, para fundos claros)
         logo_white.png (tudo branco, para fundos em degradê)
Uso: python scripts/make_logo.py [pasta_de_saida]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "fonts" / "Outfit-Bold.ttf"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "logo"
OUT.mkdir(parents=True, exist_ok=True)

SIZE = 400  # px da fonte (alta resolução; reduza no slide)
PARTS = ("SheDev", "/", "s")


def build(colors, name):
    font = ImageFont.truetype(str(FONT), SIZE)
    widths = [font.getlength(p) for p in PARTS]
    pad = 30
    asc, desc = font.getmetrics()
    img = Image.new("RGBA", (int(sum(widths)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for part, col, w in zip(PARTS, colors, widths):
        d.text((x, pad), part, font=font, fill=col)
        x += w
    img = img.crop(img.getbbox())
    img.save(OUT / name)
    print("ok", OUT / name, img.size)


build(("#FF2572", "#FF8C4A", "#FF2572"), "logo_color.png")
build(("#FFFFFF", "#FFFFFF", "#FFFFFF"), "logo_white.png")
