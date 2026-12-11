#!/usr/bin/env python3
# Autoria: Jhennifer Kelly Nicolau da Cunha — projeto SheDev/s (IFPB)
"""Gera os fundos do SheDev/s (1920x1080): degradês + grade de caderno desenhada à mão.

Uso: python scripts/make_backgrounds.py [pasta_de_saida]
Cria: bg_cover.png (vermelho->laranja), bg_section.png (rosa->laranja),
      bg_light.png (branco + grade rosa clara).
"""
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "assets" / "backgrounds"
OUT.mkdir(parents=True, exist_ok=True)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def horizontal_gradient(c1, c2):
    a, b = np.array(hex2rgb(c1), float), np.array(hex2rgb(c2), float)
    t = np.linspace(0, 1, W)[None, :, None]
    row = a + (b - a) * t
    return Image.fromarray(np.repeat(row, H, axis=0).astype("uint8"), "RGB")


def wobbly_grid(color, alpha, step=120, width=3, seed=7):
    """Camada RGBA com linhas levemente tortas, como grade de caderno feita à mão."""
    rnd = random.Random(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rgba = hex2rgb(color) + (alpha,)

    def line(p0, p1, n=14):
        pts = []
        for i in range(n + 1):
            t = i / n
            x = p0[0] + (p1[0] - p0[0]) * t + rnd.uniform(-2.2, 2.2)
            y = p0[1] + (p1[1] - p0[1]) * t + rnd.uniform(-2.2, 2.2)
            pts.append((x, y))
        d.line(pts, fill=rgba, width=width, joint="curve")

    x = step // 2
    while x < W:
        line((x + rnd.uniform(-4, 4), -10), (x + rnd.uniform(-4, 4), H + 10))
        x += step
    y = step // 2
    while y < H:
        line((-10, y + rnd.uniform(-4, 4)), (W + 10, y + rnd.uniform(-4, 4)))
        y += step
    return layer.filter(ImageFilter.GaussianBlur(0.8))


def save(img, name):
    img.convert("RGB").save(OUT / name, optimize=True)
    print("ok", OUT / name)


# capa / encerramento: vermelho -> laranja, grade clara
cover = horizontal_gradient("#FF0015", "#FF8745").convert("RGBA")
cover.alpha_composite(wobbly_grid("#FFFFFF", 46))
save(cover, "bg_cover.png")

# seções: rosa -> laranja, grade clara
section = horizontal_gradient("#FF206B", "#FF8849").convert("RGBA")
section.alpha_composite(wobbly_grid("#FFFFFF", 42, seed=11))
save(section, "bg_section.png")

# conteúdo: branco + grade rosa clara
light = Image.new("RGBA", (W, H), (255, 255, 255, 255))
light.alpha_composite(wobbly_grid("#F9CFD9", 105, seed=5))
save(light, "bg_light.png")
