#!/usr/bin/env python3
# Autoria: Jhennifer Kelly Nicolau da Cunha — projeto SheDev/s (IFPB)
"""SheDev/s Motion — gera vídeos curtos (MP4) com a identidade visual do SheDev/s.

Uso:
    python shedevs_motion.py roteiro.json saida.mp4            # renderiza o vídeo
    python shedevs_motion.py roteiro.json --stills pasta/      # só os quadros de conferência (rápido)

O roteiro é um JSON:
    {
      "format": "story",            # story | feed | square | wide
      "transition": "wipe",         # wipe (padrão) | cut
      "audio": "/caminho/trilha.mp3",  # opcional
      "scenes": [ { "type": "logo" }, { "type": "cover", "title": "..." }, ... ]
    }

Tipos de cena e campos: ver SKILL.md (ou SCENES no fim deste arquivo).
"""
import argparse
import json
import math
import os
import random
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# ---------------------------------------------------------------- identidade
BRAND = {
    "pink": "#FF2572",
    "orange": "#FF8C4A",
    "red": "#FF0015",
    "grad_pink": "#FF206B",
    "grad_orange": "#FF8745",
    "soft_pink": "#F5618A",
    "grid_light": "#F9CFD9",
    "gray": "#99948F",
    "text": "#2B2B30",
    "white": "#FFFFFF",
    "code": "#FF4A3D",  # ícone </> decorativo (vermelho-laranja)
    "handle": "@she.devs",
}

FORMATS = {
    # nome: (largura, altura, topo seguro, base segura, margem lateral)
    "story": (1080, 1920, 230, 300, 90),   # Reels / Stories (a UI do Instagram cobre topo e base)
    "feed": (1080, 1350, 90, 90, 90),      # post 4:5
    "square": (1080, 1080, 80, 80, 80),
    "wide": (1920, 1080, 80, 80, 130),     # 16:9, abertura de apresentação / YouTube
}
FPS = 30
WIPE = 0.5          # duração de cada metade da transição (s)
GRID_STEP = 120
DRIFT = (9.0, 6.0)  # deriva da grade em px/s (dá vida ao fundo)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- fontes e texto
@lru_cache(maxsize=None)
def font(kind, size, weight=500):
    """kind: 'head' (Outfit Bold), 'head-semi', 'head-reg' ou 'body' (Montserrat, peso variável)."""
    size = int(size)
    if kind == "head":
        return ImageFont.truetype(str(FONTS / "Outfit-Bold.ttf"), size)
    if kind == "head-semi":
        return ImageFont.truetype(str(FONTS / "Outfit-SemiBold.ttf"), size)
    if kind == "head-reg":
        return ImageFont.truetype(str(FONTS / "Outfit-Regular.ttf"), size)
    f = ImageFont.truetype(str(FONTS / "Montserrat-Variable.ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def text_width(s, fnt, tracking=0):
    if not tracking:
        return fnt.getlength(s)
    return sum(fnt.getlength(c) for c in s) + tracking * max(len(s) - 1, 0)


def text_img(s, fnt, color, tracking=0):
    """Sprite RGBA de uma linha. Altura = ascent + descent (alinhamento previsível)."""
    asc, desc = fnt.getmetrics()
    w = int(math.ceil(text_width(s, fnt, tracking))) + 6
    im = Image.new("RGBA", (max(w, 1), asc + desc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tracking:
        x = 0
        for c in s:
            d.text((x, 0), c, font=fnt, fill=color)
            x += fnt.getlength(c) + tracking
    else:
        d.text((0, 0), s, font=fnt, fill=color)
    return im


def wrap(s, fnt, max_w, tracking=0):
    lines = []
    for para in str(s).split("\n"):
        words, cur = para.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and text_width(t, fnt, tracking) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def fit(s, kind, max_w, max_lines, size, min_size, weight=500, tracking=0):
    """Reduz a fonte até o texto caber em max_lines linhas de largura max_w."""
    size = int(size)
    while True:
        f = font(kind, size, weight)
        lines = wrap(s, f, max_w, tracking)
        ok = len(lines) <= max_lines and all(text_width(l, f, tracking) <= max_w for l in lines)
        if ok or size <= min_size:
            if not ok:
                print(f"aviso: texto não coube nem em {min_size}px: {s[:50]!r}", file=sys.stderr)
            return f, lines
        size -= 4


# ---------------------------------------------------------------- formas
def shadowed(im, radius=18, offset=8, opacity=34, pad=40):
    """Adiciona sombra suave (como os cartões dos slides). Retorna sprite maior e o deslocamento."""
    W, H = im.size
    out = Image.new("RGBA", (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * opacity // 255)
    sh = Image.new("RGBA", im.size, (40, 0, 20, 0))
    sh.putalpha(a)
    out.alpha_composite(sh, (pad, pad + offset))
    out = out.filter(ImageFilter.GaussianBlur(radius))
    out.alpha_composite(im, (pad, pad))
    return out, pad


def card(w, h, r=34, fill="#FFFFFF", border="#F6E3E7"):
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, int(w) - 1, int(h) - 1), r, fill=fill, outline=border, width=2)
    return im


def pill(text_im, padx, pady, fill):
    w, h = text_im.size[0] + 2 * padx, text_im.size[1] + 2 * pady
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=fill)
    im.alpha_composite(text_im, (padx, pady))
    return im


def circle_num(n, d, fill, color):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=fill)
    f = font("head", int(d * 0.5))
    t = str(n)
    bb = f.getbbox(t)
    ImageDraw.Draw(im).text(((d - (bb[2] - bb[0])) / 2 - bb[0], (d - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=color)
    return im


def gradient(W, H, c1, c2):
    a, b = np.array(rgb(c1), float), np.array(rgb(c2), float)
    t = np.linspace(0, 1, W)[None, :, None]
    row = (a + (b - a) * t).astype("uint8")
    return Image.fromarray(np.repeat(row, H, axis=0), "RGB")


def wobbly_grid(W, H, color, alpha, width=3, seed=7):
    """Grade de caderno com linhas levemente tortas (mesma receita de make_backgrounds.py)."""
    rnd = random.Random(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rgba = rgb(color) + (alpha,)

    def line(p0, p1):
        n = max(8, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 140))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n + rnd.uniform(-2.2, 2.2),
                p0[1] + (p1[1] - p0[1]) * i / n + rnd.uniform(-2.2, 2.2)) for i in range(n + 1)]
        d.line(pts, fill=rgba, width=width, joint="curve")

    x = GRID_STEP // 2
    while x < W:
        line((x + rnd.uniform(-4, 4), -10), (x + rnd.uniform(-4, 4), H + 10))
        x += GRID_STEP
    y = GRID_STEP // 2
    while y < H:
        line((-10, y + rnd.uniform(-4, 4)), (W + 10, y + rnd.uniform(-4, 4)))
        y += GRID_STEP
    return layer.filter(ImageFilter.GaussianBlur(0.8))


# ---------------------------------------------------------------- logo
def logo_parts(height, colors=("pink", "orange", "pink")):
    """Wordmark 'SheDev/s' em 3 camadas do mesmo tamanho (SheDev, /, s) para animar separadamente."""
    f = font("head", int(height * 1.38))
    parts = ("SheDev", "/", "s")
    widths = [f.getlength(p) for p in parts]
    asc, desc = f.getmetrics()
    W = int(sum(widths)) + 8
    full = Image.new("RGBA", (W, asc + desc), (0, 0, 0, 0))
    layers, x = [], 0
    for p, c, w in zip(parts, colors, widths):
        im = Image.new("RGBA", full.size, (0, 0, 0, 0))
        ImageDraw.Draw(im).text((x, 0), p, font=f, fill=BRAND.get(c, c))
        layers.append(im)
        full.alpha_composite(im)
        x += w
    box = full.getbbox()
    layers = [l.crop(box) for l in layers]
    return layers


def logo(height, colors=("pink", "orange", "pink")):
    ls = logo_parts(height, colors)
    im = ls[0].copy()
    for l in ls[1:]:
        im.alpha_composite(l)
    return im


# ---------------------------------------------------------------- animação
def ease_out(p):
    return 1 - (1 - p) ** 3


def ease_in_out(p):
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def back_out(p, s=1.70158):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


class El:
    """Elemento animado: sprite + posição final + entrada (anim) a partir de t0."""

    def __init__(self, img, x, y, t0=0.0, anim="rise", dur=0.6, dist=50, opacity=1.0):
        self.img, self.x, self.y = img, x, y
        self.t0, self.anim, self.dur, self.dist, self.opacity = t0, anim, dur, dist, opacity
        self._final = None

    def final(self):
        if self._final is None:
            self._final = with_alpha(self.img, self.opacity)
        return self._final

    def draw(self, frame, t):
        p = (t - self.t0) / self.dur
        if p <= 0:
            return
        if p >= 1:
            frame.paste(self.final(), (int(self.x), int(self.y)), self.final())
            return
        e = ease_out(p)
        img, x, y, a = self.img, self.x, self.y, e
        if self.anim == "rise":
            y += (1 - e) * self.dist
        elif self.anim == "left":
            x -= (1 - e) * self.dist
        elif self.anim == "right":
            x += (1 - e) * self.dist
        elif self.anim == "drop":
            y -= (1 - e) * self.dist
        elif self.anim in ("pop", "spin"):
            s = max(0.05, 0.55 + 0.45 * back_out(p))
            w, h = img.size
            img = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BILINEAR)
            if self.anim == "spin":
                img = img.rotate((1 - e) * 70, resample=Image.BILINEAR, expand=True)
            x += (w - img.size[0]) / 2
            y += (h - img.size[1]) / 2
            a = min(1, p * 2.5)
        elif self.anim == "fade":
            pass
        img = with_alpha(img, a * self.opacity)
        frame.paste(img, (int(x), int(y)), img)


def with_alpha(img, a):
    if a >= 0.999:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


class Stack:
    """Empilha linhas verticalmente e depois centraliza o bloco na área útil."""

    def __init__(self):
        self.rows = []  # (lista de (img, x, anim, t0, extra), altura, espaço depois)

    def add(self, items, height, gap=0):
        self.rows.append((items, height, gap))

    @property
    def height(self):
        return sum(h for _, h, _ in self.rows) + sum(g for _, _, g in self.rows[:-1])

    def place(self, y0):
        els, y = [], y0
        for items, h, gap in self.rows:
            for img, x, anim, t0, kw in items:
                els.append(El(img, x, y, t0, anim, **kw))
            y += h + gap
        return els


# ---------------------------------------------------------------- cenas
class Ctx:
    def __init__(self, fmt):
        if fmt not in FORMATS:
            raise SystemExit(f"formato desconhecido: {fmt} (use {', '.join(FORMATS)})")
        self.fmt = fmt
        self.W, self.H, self.top, self.bottom, self.mx = FORMATS[fmt]
        self.wide = self.W > self.H
        self.cw = self.W - 2 * self.mx
        # tamanhos-base: tudo em px para uma tela de 1080 no lado menor
        self.k = 1.0 if not self.wide else 1.0
        self.footer_y = self.H - self.bottom - 50  # linha do rodapé
        self.area = (self.top, self.footer_y - 50)  # faixa vertical útil para o conteúdo
        # no 9:16 a tela é bem mais alta: textos e cartões de conteúdo crescem para não sobrar vazio
        self.s = 1.2 if fmt == "story" else 1.0

    def px(self, v):
        return int(round(v * self.s))

    def center_y(self, block_h, bias=0.45):
        a, b = self.area
        return a + max(0, (b - a - block_h) * bias)


def footer(c, light, t0):
    els = []
    col = BRAND["gray"] if light else BRAND["white"]
    h = text_img(BRAND["handle"], font("body", 30, 500), col)
    els.append(El(h, c.mx, c.footer_y, t0, "fade"))
    if light:
        lg = logo(46)
        els.append(El(lg, c.W - c.mx - lg.size[0], c.footer_y + 2, t0, "fade"))
    return els


def code_icon(c, t0, size=46):
    im = text_img("</>", font("head", size), BRAND["code"])
    return El(im, c.W - c.mx - im.size[0], c.top - 10 if c.fmt != "story" else c.top - 20, t0, "pop", dur=0.5)


def title_rows(st, c, text, kind, size, min_size, color, max_lines, t0, stagger=0.12, lh=1.0, max_w=None, x=None, gap=0):
    f, lines = fit(text, kind, max_w or c.cw, max_lines, size, min_size)
    asc, desc = f.getmetrics()
    step = int(f.size * lh)
    for i, ln in enumerate(lines):
        im = text_img(ln, f, color)
        last = i == len(lines) - 1
        st.add([(im, c.mx if x is None else x, "rise", t0 + i * stagger, {})], (asc + desc) if last else step, gap if last else 0)
    return t0 + len(lines) * stagger


def sc_logo(s, c, t0):
    """Abertura: o wordmark se monta (SheDev sobe, a barra gira, o 's' desliza)."""
    h = int(s.get("size", 150 if not c.wide else 170))
    parts = logo_parts(h, ("white", "white", "white"))
    w, hh = parts[0].size
    st_h = hh + (90 if s.get("tagline") else 0)
    x = (c.W - w) / 2
    y = (c.H - st_h) / 2
    els = [El(parts[0], x, y, t0, "rise", dur=0.7, dist=70),
           El(parts[1], x, y, t0 + 0.45, "spin", dur=0.55),
           El(parts[2], x, y, t0 + 0.7, "left", dur=0.5, dist=60)]
    if s.get("tagline"):
        f, lines = fit(s["tagline"], "body", c.cw, 2, 40, 30, 500)
        yy = y + hh + 50
        for i, ln in enumerate(lines):
            im = text_img(ln, f, BRAND["white"])
            els.append(El(im, (c.W - im.size[0]) / 2, yy, t0 + 1.1 + i * 0.1, "rise"))
            yy += int(f.size * 1.3)
    els += footer(c, False, t0 + 1.0)
    return "cover", els, 3.2


def sc_cover(s, c, t0):
    els = [El(logo(int(62 if not c.wide else 70), ("white", "white", "white")), c.mx, c.top + 10, t0, "fade")]
    st = Stack()
    t = title_rows(st, c, s["title"], "head", 128 if not c.wide else 120, 64, BRAND["white"], 4, t0 + 0.15, lh=1.02, gap=36)
    if s.get("subtitle"):
        f, lines = fit(s["subtitle"], "body", c.cw, 3, 42, 32, 500)
        for i, ln in enumerate(lines):
            st.add([(text_img(ln, f, BRAND["white"]), c.mx, "rise", t + 0.1 + i * 0.08, {})], int(f.size * 1.35))
    els += st.place(c.center_y(st.height, 0.55))
    els += footer(c, False, t0 + 0.6)
    return "cover", els, 4.0


def sc_section(s, c, t0):
    st = Stack()
    if s.get("number") is not None:
        n = text_img(str(s["number"]).zfill(2), font("head", 190), BRAND["white"])
        st.add([(n, c.mx - 6, "rise", t0, {"opacity": 0.72})], int(190 * 1.05), 10)
    t = title_rows(st, c, s["title"], "head", 110, 60, BRAND["white"], 4, t0 + 0.2, lh=1.02, gap=30)
    if s.get("subtitle"):
        f, lines = fit(s["subtitle"], "body", c.cw, 3, 40, 30, 500)
        for i, ln in enumerate(lines):
            st.add([(text_img(ln, f, BRAND["white"]), c.mx, "rise", t + 0.1 + i * 0.08, {})], int(f.size * 1.35))
    els = st.place(c.center_y(st.height, 0.5))
    els += footer(c, False, t0 + 0.5)
    return "section", els, 3.2


def load_image(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGBA")


def sc_headline(s, c, t0):
    """Estilo do post 'muito obri gada!': caixa-alta espaçada + frase de abertura + título gigante rosa."""
    img = load_image(s["image"]) if s.get("image") else None
    text_w = int(c.cw * 0.56) if (img is not None and c.wide) else c.cw
    st = Stack()
    t = t0
    if s.get("kicker"):
        f, lines = fit(s["kicker"].upper(), "body", text_w, 2, 32, 26, 600, tracking=6)
        for ln in lines:
            st.add([(text_img(ln, f, BRAND["soft_pink"], tracking=6), c.mx, "fade", t, {})], int(f.size * 1.5))
        st.rows[-1] = (st.rows[-1][0], st.rows[-1][1], 40)
        t += 0.2
    if s.get("lead"):
        f, lines = fit(s["lead"], "head-reg", text_w, 2, 60, 40)
        for ln in lines:
            st.add([(text_img(ln, f, BRAND["pink"]), c.mx, "rise", t, {})], int(f.size * 1.2))
            t += 0.1
        st.rows[-1] = (st.rows[-1][0], st.rows[-1][1], 6)
    t = title_rows(st, c, s["title"], "head", s.get("title_size", 200 if not c.wide else 170), 80, BRAND["pink"], 5, t + 0.05,
                   stagger=0.14, lh=0.94, max_w=text_w)
    els = [code_icon(c, t0 + 0.3)]
    if img is not None:
        if c.wide:
            bw, bh = c.cw - text_w - 40, c.area[1] - c.area[0]
            im = ImageOps.contain(img, (bw, bh))
            els += st.place(c.center_y(st.height, 0.5))
            els.append(El(im, c.mx + text_w + 40 + (bw - im.size[0]) / 2, c.area[0] + (bh - im.size[1]) / 2, t + 0.1, "pop", dur=0.7))
        else:
            avail = c.area[1] - c.area[0] - st.height - 50
            im = ImageOps.contain(img, (c.cw, max(200, int(avail))))
            y0 = c.center_y(st.height + 50 + im.size[1], 0.5)
            els += st.place(y0)
            els.append(El(im, (c.W - im.size[0]) / 2, y0 + st.height + 50, t + 0.1, "pop", dur=0.7))
    else:
        els += st.place(c.center_y(st.height, 0.5))
    els += footer(c, True, t0 + 0.4)
    return "light", els, 4.5


def content_title(c, text, t0, kicker=None):
    st = Stack()
    if kicker:
        f, lines = fit(kicker.upper(), "body", c.cw, 1, 32, 24, 600, tracking=6)
        st.add([(text_img(lines[0], f, BRAND["soft_pink"], tracking=6), c.mx, "fade", t0, {})], int(f.size * 1.5), 18)
        t0 += 0.15
    title_rows(st, c, text, "head", 80, 52, BRAND["pink"], 3, t0, lh=1.05, gap=50)
    return st


def mark_icon(kind, d_px, fill=None):
    """Ícone redondo desenhado (as fontes não têm emoji): 'no' = X, 'yes' = check."""
    S = 4
    im = Image.new("RGBA", (d_px * S, d_px * S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    col = fill or (BRAND["text"] if kind == "no" else BRAND["pink"])
    dr.ellipse((0, 0, d_px * S - 1, d_px * S - 1), fill=col)
    w = max(2, int(d_px * S * 0.12))
    a, b = d_px * S * 0.3, d_px * S * 0.7
    if kind == "no":
        dr.line((a, a, b, b), fill="white", width=w)
        dr.line((a, b, b, a), fill="white", width=w)
    else:
        dr.line((d_px * S * 0.27, d_px * S * 0.52, d_px * S * 0.44, d_px * S * 0.68), fill="white", width=w)
        dr.line((d_px * S * 0.44, d_px * S * 0.68, d_px * S * 0.74, d_px * S * 0.34), fill="white", width=w)
    return im.resize((d_px, d_px), Image.LANCZOS)


def split_icon(it):
    for pre, kind in (("❌", "no"), ("✅", "yes"), ("✔", "yes")):
        if it.startswith(pre):
            return kind, it[len(pre):].strip()
    return None, it


def sc_bullets(s, c, t0):
    items = s.get("items", [])[:5]
    st = content_title(c, s["title"], t0, s.get("kicker"))
    f = font("body", c.px(40) if not c.wide else 38, 500)
    pad, dot = c.px(38), c.px(18)
    rows = []
    for it in items:
        icon, it = split_icon(it)
        ind = 44 if icon else dot
        lines = wrap(it, f, c.cw - 2 * pad - ind - 30)
        lh = int(f.size * 1.32)
        h = len(lines) * lh + 2 * pad - (lh - f.size) // 2
        cd = card(c.cw, h)
        d = ImageDraw.Draw(cd)
        asc, _ = f.getmetrics()
        cy = pad + asc * 0.62
        if icon:
            ic = mark_icon(icon, 44)
            cd.alpha_composite(ic, (pad, int(cy - 22)))
        else:
            d.ellipse((pad, cy - dot / 2, pad + dot, cy + dot / 2), fill=BRAND["pink"])
        for i, ln in enumerate(lines):
            d.text((pad + ind + 30, pad - 4 + i * lh), ln, font=f, fill=BRAND["text"])
        rows.append(cd)
    gap = 26 if not c.wide else 20
    step = 0.75
    t = t0 + 0.5
    for i, cd in enumerate(rows):
        sp, off = shadowed(cd)
        st.add([(sp, c.mx - off, "left", t + i * step, {"dist": 70, "dur": 0.55})], cd.size[1], gap)
    # o sprite com sombra começa 'off' px acima: compensa
    els = st.place(c.center_y(st.height, 0.45))
    for e in els:
        if e.anim == "left":
            e.y -= 40
    els += footer(c, True, t0 + 0.3)
    dur = 2.2 + len(rows) * step + 1.4
    return "light", els, s.get("duration", dur)


def sc_compare(s, c, t0):
    """Duas colunas: o que fazer (check rosa) e o que evitar (X escuro). left/right: {title, items}."""
    st = content_title(c, s["title"], t0, s.get("kicker")) if s.get("title") else Stack()
    cols = [(s["left"], "yes"), (s["right"], "no")]
    f = font("body", 40, 500)
    hf = font("head", 54)
    pad, ic = 40, 40
    gap = 34
    cw = (c.cw - gap) / 2 if c.wide else c.cw
    cards = []
    for col, kind in cols:
        rows = []
        for it in col["items"]:
            rows.append(wrap(it, f, cw - 2 * pad - ic - 24))
        lh = int(f.size * 1.3)
        h = pad + int(hf.size * 1.3) + 16 + sum(len(r) * lh + 22 for r in rows) - 22 + pad
        cd = card(cw, h)
        d = ImageDraw.Draw(cd)
        d.text((pad, pad - 6), col["title"], font=hf, fill=BRAND["pink"] if kind == "yes" else BRAND["text"])
        y = pad + int(hf.size * 1.3) + 16
        for r in rows:
            cd.alpha_composite(mark_icon(kind, ic), (pad, int(y + 2)))
            for i, ln in enumerate(r):
                d.text((pad + ic + 24, y + i * lh), ln, font=f, fill=BRAND["text"])
            y += len(r) * lh + 22
        cards.append(cd)
    t = t0 + 0.5
    if c.wide:
        hmax = max(cd.size[1] for cd in cards)
        items = []
        for i, cd in enumerate(cards):
            sp, off = shadowed(cd)
            items.append((sp, c.mx + i * (cw + gap) - off, "rise", t + i * 1.2, {"dist": 60}))
        st.add(items, hmax, 0)
    else:
        for i, cd in enumerate(cards):
            sp, off = shadowed(cd)
            st.add([(sp, c.mx - off, "rise", t + i * 1.2, {"dist": 60})], cd.size[1], 30)
    els = st.place(c.center_y(st.height, 0.45))
    for e in els:
        if e.dist == 60:
            e.y -= 40
    els += footer(c, True, t0 + 0.3)
    return "light", els, s.get("duration", 7.0)


def sc_steps(s, c, t0):
    steps = s.get("steps", [])[:4]
    n = max(1, len(steps))
    st = content_title(c, s["title"], t0, s.get("kicker"))
    els = []
    step_t = 0.9
    no_text = not any(st_.get("text") for st_ in steps)
    tf = font("head", c.px(54 if no_text else 50) if not c.wide else (52 if no_text else 40))
    bf = font("body", c.px(38) if not c.wide else 30, 500)
    D = c.px(86)
    cards = []
    if c.wide:
        gap = 30
        cw = (c.cw - gap * (n - 1)) / n
        inner = int(cw - 2 * 36)
        hs = []
        for stp in steps:
            tl = wrap(stp["title"], tf, inner)
            bl = wrap(stp.get("text", ""), bf, inner)
            hs.append((tl, bl))
        ch = max(36 + D + 30 + len(tl) * int(tf.size * 1.1) + 16 + len(bl) * int(bf.size * 1.35) + 36 for tl, bl in hs)
        for i, (tl, bl) in enumerate(hs):
            cd = card(cw, ch)
            cd.alpha_composite(circle_num(i + 1, D, BRAND["pink"], BRAND["white"]), (36, 36))
            d = ImageDraw.Draw(cd)
            y = 36 + D + 30
            for ln in tl:
                d.text((36, y), ln, font=tf, fill=BRAND["pink"])
                y += int(tf.size * 1.1)
            y += 16
            for ln in bl:
                d.text((36, y), ln, font=bf, fill=BRAND["text"])
                y += int(bf.size * 1.35)
            cards.append(cd)
        items = []
        for i, cd in enumerate(cards):
            sp, off = shadowed(cd)
            items.append((sp, c.mx + i * (cw + gap) - off, "rise", t0 + 0.5 + i * step_t, {"dist": 60}))
        st.add(items, ch, 0)
        els = st.place(c.center_y(st.height, 0.45))
        for e in els:
            if e.dist == 60:
                e.y -= 40
    else:
        inner = c.cw - 36 - D - 30 - 36
        for i, stp in enumerate(steps):
            tl = wrap(stp["title"], tf, inner)
            bl = wrap(stp.get("text", ""), bf, inner) if stp.get("text") else []
            h = 34 + len(tl) * int(tf.size * 1.1) + (10 + len(bl) * int(bf.size * 1.35) if bl else 0) + 34
            h = max(h, D + 68)
            cd = card(c.cw, h)
            cd.alpha_composite(circle_num(i + 1, D, BRAND["pink"], BRAND["white"]), (36, (h - D) // 2 if not bl else 34))
            d = ImageDraw.Draw(cd)
            x, y = 36 + D + 30, 30
            for ln in tl:
                d.text((x, y), ln, font=tf, fill=BRAND["pink"])
                y += int(tf.size * 1.1)
            y += 10
            for ln in bl:
                d.text((x, y), ln, font=bf, fill=BRAND["text"])
                y += int(bf.size * 1.35)
            sp, off = shadowed(cd)
            st.add([(sp, c.mx - off, "left", t0 + 0.5 + i * step_t, {"dist": 70})], h, 26)
        els = st.place(c.center_y(st.height, 0.45))
        for e in els:
            if e.anim == "left":
                e.y -= 40
    els += footer(c, True, t0 + 0.3)
    return "light", els, s.get("duration", 2.2 + n * step_t + 1.6)


def sc_event(s, c, t0):
    """Divulgação: chamada em caixa-alta, título grande e pílulas brancas com data/hora/local."""
    els = [El(logo(int(62 if not c.wide else 70), ("white", "white", "white")), c.mx, c.top + 10, t0, "fade")]
    st = Stack()
    t = t0 + 0.1
    if s.get("kicker"):
        f, lines = fit(s["kicker"].upper(), "body", c.cw, 2, 32, 26, 600, tracking=6)
        for ln in lines:
            st.add([(text_img(ln, f, BRAND["white"], tracking=6), c.mx, "fade", t, {})], int(f.size * 1.5))
        st.rows[-1] = (st.rows[-1][0], st.rows[-1][1], 34)
        t += 0.2
    t = title_rows(st, c, s["title"], "head", 128 if not c.wide else 116, 64, BRAND["white"], 4, t, lh=1.02, gap=50)
    pf = font("head-semi", 42 if not c.wide else 38)
    infos = [x for x in (s.get("date"), s.get("time"), s.get("place")) if x] + list(s.get("info", []))
    pills = [pill(text_img(x, pf, BRAND["pink"]), 40, 16, BRAND["white"]) for x in infos[:4]]
    if c.wide:
        row, x = [], c.mx
        for i, p in enumerate(pills):
            row.append((p, x, "pop", t + 0.15 + i * 0.18, {"dur": 0.5}))
            x += p.size[0] + 22
        if row:
            st.add(row, pills[0].size[1], 40)
    else:
        for i, p in enumerate(pills):
            st.add([(p, c.mx, "pop", t + 0.15 + i * 0.18, {"dur": 0.5})], p.size[1], 22)
        if st.rows:
            st.rows[-1] = (st.rows[-1][0], st.rows[-1][1], 40)
    t += 0.15 + len(pills) * 0.18
    if s.get("cta"):
        f, lines = fit(s["cta"], "body", c.cw, 2, 40, 30, 600)
        for ln in lines:
            st.add([(text_img(ln, f, BRAND["white"]), c.mx, "rise", t + 0.2, {})], int(f.size * 1.35))
    els += st.place(c.center_y(st.height, 0.55))
    els += footer(c, False, t0 + 0.6)
    return "cover", els, s.get("duration", 5.0)


def sc_photo(s, c, t0):
    """Foto com zoom lento (Ken Burns) e legenda, como os posts de registro de atividades."""
    st_cap = Stack()
    if s.get("caption"):
        title_rows(st_cap, c, s["caption"], "head", 64, 44, BRAND["pink"], 3, t0 + 0.5, lh=1.05)
    cap_h = st_cap.height + (40 if s.get("caption") else 0)
    a, b = c.area
    a += 60  # espaço para o ícone </>
    box_w = c.cw
    box_h = int(min(b - a - cap_h, box_w * (1.25 if not c.wide else 0.5)))
    if c.wide:
        box_h = b - a - cap_h
    y0 = a + max(0, (b - a - box_h - cap_h) * 0.5)
    els = [Photo(load_image(s["image"]), c.mx, y0, box_w, box_h, t0)]
    els += st_cap.place(y0 + box_h + 40)
    els.append(code_icon(c, t0 + 0.3))
    els += footer(c, True, t0 + 0.3)
    return "light", els, s.get("duration", 4.5)


class Photo:
    def __init__(self, img, x, y, w, h, t0, zoom=0.07, radius=28):
        self.x, self.y, self.w, self.h, self.t0 = int(x), int(y), int(w), int(h), t0
        self.zoom = zoom
        self.src = ImageOps.fit(img.convert("RGB"), (int(w * (1 + zoom)), int(h * (1 + zoom))), Image.LANCZOS)
        self.mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, self.w - 1, self.h - 1), radius, fill=255)
        self.span = 6.0

    def draw(self, frame, t):
        p = t - self.t0
        if p <= 0:
            return
        z = self.zoom * (1 - min(1, p / self.span))  # aproxima: começa com folga e fecha devagar
        sw, sh = self.src.size
        cw, ch = int(self.w * (1 + z)), int(self.h * (1 + z))
        l, tp = (sw - cw) // 2, (sh - ch) // 2
        im = self.src.crop((l, tp, l + cw, tp + ch)).resize((self.w, self.h), Image.BILINEAR)
        a = ease_out(min(1, p / 0.6))
        m = self.mask if a >= 0.999 else self.mask.point(lambda v: int(v * a))
        frame.paste(im, (self.x, self.y + int((1 - a) * 40)), m)


def sc_closing(s, c, t0):
    st = Stack()
    t = title_rows(st, c, s.get("title", "Obrigada!"), "head", 150, 72, BRAND["white"], 3, t0, lh=1.02, gap=36)
    if s.get("subtitle"):
        f, lines = fit(s["subtitle"], "body", c.cw, 3, 42, 32, 500)
        for i, ln in enumerate(lines):
            st.add([(text_img(ln, f, BRAND["white"]), c.mx, "rise", t + 0.05 + i * 0.08, {})], int(f.size * 1.35))
        t += 0.1 + len(lines) * 0.08
    contacts = s.get("contacts", [])
    if contacts:
        st.rows[-1] = (st.rows[-1][0], st.rows[-1][1], 30)
        f = font("body", 38, 600)
        for i, ct in enumerate(contacts[:4]):
            st.add([(text_img(ct, f, BRAND["white"]), c.mx, "rise", t + 0.1 + i * 0.1, {})], int(f.size * 1.45))
        t += 0.1 + len(contacts) * 0.1
    els = st.place(c.center_y(st.height, 0.4))
    parts = logo_parts(70 if not c.wide else 64, ("white", "white", "white"))
    lx = c.W - c.mx - parts[0].size[0]
    ly = c.footer_y - 14
    els += [El(parts[0], lx, ly, t + 0.2, "rise", dist=40),
            El(parts[1], lx, ly, t + 0.5, "spin", dur=0.5),
            El(parts[2], lx, ly, t + 0.65, "left", dist=40, dur=0.45)]
    els += footer(c, False, t0 + 0.4)
    return "cover", els, s.get("duration", 4.2)



# ---------------------------------------------------------------- demonstração de interface
# Janela ilustrada de uma ferramenta de design (genérica, sem logos de terceiros), desenhada a cada
# quadro em 2x e reduzida (antialias). Ações: new, frame, shapes, prototype, share.
UI = {"bar": "#FFFFFF", "line": "#ECE4E6", "canvas": "#F3EFEF", "ph": "#E8E1E3", "dark": "#2B2B30",
      "mid": "#8E8A88", "sel": "#FF2572", "soft": "#FFE3EC"}
UI_LABELS = {
    "pt": {"share": "Compartilhar", "prototype": "Protótipo", "design": "Design", "layers": "Camadas",
           "login": "Entre no Figma", "google": "Continuar com Google", "email": "Continuar com e-mail",
           "interactions": "Interações", "on_click": "Ao clicar", "navigate": "Navegar para", "none": "Nenhum"},
    "en": {"share": "Share", "prototype": "Prototype", "design": "Design", "layers": "Layers",
           "login": "Log in to Figma", "google": "Continue with Google", "email": "Continue with email",
           "interactions": "Interactions", "on_click": "On click", "navigate": "Navigate to", "none": "None"},
}
COLLAB = [("Clara", "#FF2572"), ("Ana", "#FF8C4A"), ("Bia", "#7A5AF5")]


def seg(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def lerp(a, b, p):
    return a + (b - a) * p


class Demo:

    def __init__(self, action, x, y, w, h, t0, opts=None):
        self.action, self.x, self.y, self.t0 = action, int(x), int(y), t0
        self.ow, self.oh = int(w), int(h)  # tamanho real na tela
        self.o = opts or {}
        self.L = UI_LABELS.get(self.o.get("ui", "pt"), UI_LABELS["pt"])
        # desenha numa janela "virtual" de 760 px de largura e amplia: a interface fica legível no vídeo
        self.w = 760
        self.h = int(round(760 * self.oh / self.ow))
        self.S = 2 * self.ow / self.w
        m = Image.new("L", (self.ow * 2, self.oh * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, self.ow * 2 - 1, self.oh * 2 - 1), 44, fill=255)
        self.mask = m.resize((self.ow, self.oh), Image.BOX)
        sh, self.pad = shadowed(card(self.ow, self.oh, r=22), radius=22, offset=12, opacity=40)
        self.shadow = sh
        # geometria (1x)
        self.top, self.left, self.right = 46, int(self.w * 0.15), int(self.w * 0.19)
        self.cx0, self.cx1 = self.left, self.w - self.right
        self.cy0, self.cy1 = self.top, self.h

    # ---------- primitivas em escala 2x
    def _r(self, *v):
        return [v_ * self.S for v_ in v]

    def rect(self, d, box, fill=None, outline=None, width=1, r=0):
        b = self._r(*box)
        if r:
            d.rounded_rectangle(b, r * self.S, fill=fill, outline=outline, width=max(1, int(width * self.S)))
        else:
            d.rectangle(b, fill=fill, outline=outline, width=max(1, int(width * self.S)))

    def text(self, d, xy, s, size, color, kind="body", weight=500, anchor="la"):
        d.text(tuple(self._r(*xy)), s, font=font(kind, size * self.S, weight), fill=color, anchor=anchor)

    def cursor(self, d, x, y, color=None, label=None):
        pts = [(0, 0), (0, 19), (5, 14.5), (8.5, 22), (11.5, 20.7), (8, 13.5), (14, 13.5)]
        k = 1.5
        P = [((x + px * k) * self.S, (y + py * k) * self.S) for px, py in pts]
        d.polygon(P, fill=color or UI["dark"], outline="white", width=max(1, int(2 * self.S)))
        if label:
            f = font("body", 13 * self.S, 600)
            tw = f.getlength(label)
            bx, by = (x + 18) * self.S, (y + 26) * self.S
            d.rounded_rectangle((bx, by, bx + tw + 16 * self.S, by + 24 * self.S), 8 * self.S, fill=color)
            d.text((bx + 8 * self.S, by + 12 * self.S), label, font=f, fill="white", anchor="lm")

    def ripple(self, d, x, y, p):
        if 0 < p < 1:
            r = 8 + 22 * p
            a = int(200 * (1 - p))
            d.ellipse(self._r(x - r, y - r, x + r, y + r), outline=(255, 37, 114, a), width=max(1, int(3 * self.S)))

    def phone(self, d, x, y, w, h, label="Celular", a=1.0, content=None):
        if label:
            self.text(d, (x, y - 20), label, 12, UI["mid"], weight=500)
        self.rect(d, (x, y, x + w, y + h), fill="white", outline=UI["line"], width=1)
        if content == "login":
            self.rect(d, (x + 18, y + 40, x + w - 18, y + 52), fill=UI["ph"], r=6)
            self.rect(d, (x + 18, y + 64, x + w * 0.6, y + 74), fill=UI["ph"], r=5)
        if content == "welcome":
            self.text(d, (x + 18, y + 40), "Bem-vinda!", 18, BRAND["pink"], kind="head")
            for i in range(3):
                self.rect(d, (x + 18, y + 80 + i * 22, x + w - 18 - i * 20, y + 90 + i * 22), fill=UI["ph"], r=5)

    def button(self, d, box, label="Entrar", chars=None):
        self.rect(d, box, fill=BRAND["pink"], r=10)
        txt = label if chars is None else label[:chars]
        if txt:
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            self.text(d, (cx, cy), txt, 16, "white", kind="head-semi", anchor="mm")

    def chrome(self, d, tool=None, panel=None, share_p=0.0, play_p=0.0, layers=(), title="Meu app — Hackathon"):
        w, h = self.w, self.h
        self.rect(d, (0, 0, w, h), fill=UI["canvas"])
        # barra superior
        self.rect(d, (0, 0, w, self.top), fill=UI["bar"])
        self.rect(d, (0, self.top - 1, w, self.top), fill=UI["line"])
        for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            d.ellipse(self._r(16 + i * 18, 17, 28 + i * 18, 29), fill=col)
        self.text(d, (w / 2, self.top / 2), title, 13, UI["mid"], anchor="mm")
        # play e Share
        bw = font("head-semi", 13).getlength(self.L["share"]) + 28
        sb = (w - 16 - bw, 10, w - 16, self.top - 10)
        px = sb[0] - 34
        self.play_xy = (px + 6, 23)
        self.share_xy = ((sb[0] + sb[2]) / 2, 23)
        d.polygon([tuple(self._r(px, 15)), tuple(self._r(px, 31)), tuple(self._r(px + 13, 23))],
                  fill=BRAND["pink"] if play_p > 0 else UI["dark"])
        self.rect(d, sb, fill="#D91E5E" if share_p > 0 else BRAND["pink"], r=8)
        self.text(d, ((sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2), self.L["share"], 13, "white", kind="head-semi", anchor="mm")
        # painel de camadas
        self.rect(d, (0, self.top, self.left, h), fill=UI["bar"])
        self.rect(d, (self.left - 1, self.top, self.left, h), fill=UI["line"])
        self.text(d, (14, self.top + 16), self.L["layers"], 12, UI["mid"], weight=600)
        for i, ly in enumerate(layers):
            self.text(d, (22, self.top + 46 + i * 26), ("# " if i == 0 else "• ") + ly, 12, UI["dark"])
        # painel de propriedades
        x0 = w - self.right
        self.rect(d, (x0, self.top, w, h), fill=UI["bar"])
        self.rect(d, (x0, self.top, x0 + 1, h), fill=UI["line"])
        if panel == "presets":
            self.text(d, (x0 + 14, self.top + 16), "Frame", 12, UI["mid"], weight=600)
        elif panel and panel[0] == "tabs":
            act = panel[1]
            tx = x0 + 14
            for i, lab in enumerate((self.L["design"], self.L["prototype"])):
                lw = font("body", 12, 600).getlength(lab)
                self.text(d, (tx, self.top + 16), lab, 12, BRAND["pink"] if act == i else UI["mid"], weight=600)
                if act == i:
                    self.rect(d, (tx, self.top + 34, tx + lw, self.top + 36), fill=BRAND["pink"])
                tx += lw + 22
        else:
            for i in range(5):
                self.rect(d, (x0 + 14, self.top + 22 + i * 30, x0 + self.right - 20 - (i % 2) * 40, self.top + 32 + i * 30), fill=UI["ph"], r=4)
        # barra de ferramentas flutuante
        cxm = (self.cx0 + self.cx1) / 2
        tw, th = 300, 44
        tb = (cxm - tw / 2, h - 66, cxm + tw / 2, h - 66 + th)
        self.rect(d, (tb[0], tb[1] + 3, tb[2], tb[3] + 3), fill="#E4DCDE", r=12)
        self.rect(d, tb, fill="white", r=12)
        tools = ["move", "frame", "rect", "pen", "text", "comment"]
        for i, tname in enumerate(tools):
            ix = tb[0] + 14 + i * 47
            iy = tb[1] + 6
            col = UI["dark"]
            if tname == tool:
                self.rect(d, (ix - 4, iy, ix + 36, iy + 32), fill=BRAND["pink"], r=8)
                col = "white"
            self.tool_icon(d, tname, ix + 16, iy + 16, col)

    def tool_icon(self, d, name, cx, cy, col):
        S = self.S
        if name == "move":
            pts = [(0, 0), (0, 14), (4, 10.5), (6.5, 16), (8.5, 15), (6, 9.5), (10.5, 9.5)]
            d.polygon([((cx - 4 + x) * S, (cy - 8 + y) * S) for x, y in pts], fill=col)
        elif name == "frame":
            for k in (-4, 4):
                d.line(self._r(cx + k, cy - 9, cx + k, cy + 9), fill=col, width=max(1, int(2 * S)))
                d.line(self._r(cx - 9, cy + k, cx + 9, cy + k), fill=col, width=max(1, int(2 * S)))
        elif name == "rect":
            d.rectangle(self._r(cx - 7, cy - 7, cx + 7, cy + 7), outline=col, width=max(1, int(2 * S)))
        elif name == "pen":
            d.line(self._r(cx - 7, cy + 8, cx + 7, cy - 8), fill=col, width=max(1, int(2 * S)))
            d.ellipse(self._r(cx - 9, cy + 5, cx - 4, cy + 10), fill=col)
        elif name == "text":
            d.text((cx * S, cy * S), "T", font=font("head", 19 * S), fill=col, anchor="mm")
        elif name == "comment":
            d.ellipse(self._r(cx - 8, cy - 8, cx + 8, cy + 6), outline=col, width=max(1, int(2 * S)))
            d.polygon([tuple(self._r(cx - 6, cy + 3)), tuple(self._r(cx - 9, cy + 10)), tuple(self._r(cx - 1, cy + 6))], fill=col)

    # ---------- ações
    def render(self, t):
        W2, H2 = self.ow * 2, self.oh * 2
        im = Image.new("RGB", (W2, H2), UI["canvas"])
        d = ImageDraw.Draw(im, "RGBA")
        d._image = im
        getattr(self, "act_" + self.action)(d, t)
        im = im.resize((self.ow, self.oh), Image.BOX).convert("RGBA")
        im.putalpha(self.mask)
        return im

    def cpos(self, t, path):
        """path: [(t, x, y), ...] -> posição do cursor com ease."""
        if t <= path[0][0]:
            return path[0][1:]
        for (ta, xa, ya), (tb, xb, yb) in zip(path, path[1:]):
            if t <= tb:
                p = ease_in_out(seg(t, ta, tb))
                return lerp(xa, xb, p), lerp(ya, yb, p)
        return path[-1][1:]

    def phone_box(self, k=0, n=1):
        cw = self.cx1 - self.cx0
        ph = min(self.h - self.top - 120, 330)
        pw = ph * 0.52
        if n == 1:
            x = self.cx0 + (cw - pw) / 2
        else:
            gap = cw * 0.16
            x = self.cx0 + (cw - 2 * pw - gap) / 2 + k * (pw + gap)
        y = self.top + 52
        return x, y, pw, ph

    def act_new(self, d, t):
        w, h = self.w, self.h
        url = self.o.get("url", "figma.new")
        login = self.o.get("login", True)
        t_ed = 4.0 if login else 2.4  # quando o editor aparece
        if login and 2.3 <= t < t_ed:  # quem não está logada cai na tela de login
            self.rect(d, (0, 0, w, h), fill="#FBF8F8")
            cw_, ch_ = 330, 230
            x0, y0 = (w - cw_) / 2, (h - ch_) / 2
            a = ease_out(seg(t, 2.3, 2.6))
            y0 += (1 - a) * 20
            self.rect(d, (x0, y0 + 4, x0 + cw_, y0 + ch_ + 4), fill="#EDE5E7", r=16)
            self.rect(d, (x0, y0, x0 + cw_, y0 + ch_), fill="white", r=16)
            self.text(d, (w / 2, y0 + 44), self.L["login"], 22, UI["dark"], kind="head", anchor="mm")
            b1 = (x0 + 30, y0 + 90, x0 + cw_ - 30, y0 + 136)
            b2 = (x0 + 30, y0 + 150, x0 + cw_ - 30, y0 + 196)
            pressed = t > 3.3
            self.rect(d, b1, fill=UI["soft"] if pressed else "white", outline=BRAND["pink"] if pressed else UI["line"], width=2, r=10)
            self.text(d, ((b1[0] + b1[2]) / 2, (b1[1] + b1[3]) / 2), self.L["google"], 15, UI["dark"], weight=600, anchor="mm")
            self.rect(d, b2, fill="white", outline=UI["line"], width=2, r=10)
            self.text(d, ((b2[0] + b2[2]) / 2, (b2[1] + b2[3]) / 2), self.L["email"], 15, UI["dark"], weight=600, anchor="mm")
            pos = self.cpos(t, [(2.5, w - 120, h - 60), (3.2, (b1[0] + b1[2]) / 2 + 60, (b1[1] + b1[3]) / 2 + 4)])
            self.ripple(d, (b1[0] + b1[2]) / 2 + 60, (b1[1] + b1[3]) / 2 + 4, seg(t, 3.25, 3.6))
            self.cursor(d, *pos)
            return
        if t < 2.4:  # navegador: digita o endereço
            self.rect(d, (0, 0, w, h), fill="white")
            self.rect(d, (0, 0, w, 56), fill="#F4F0F0")
            for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
                d.ellipse(self._r(16 + i * 18, 22, 28 + i * 18, 34), fill=col)
            bar = (90, 12, w - 40, 44)
            self.rect(d, bar, fill="white", outline=UI["line"], r=16)
            n = int(len(url) * seg(t, 0.6, 1.6))
            self.text(d, (bar[0] + 20, 28), url[:n] + ("|" if t < 1.9 and int(t * 3) % 2 == 0 else ""), 20, UI["dark"], anchor="lm")
            self.ripple(d, bar[2] - 30, 28, seg(t, 1.8, 2.2))
            for i in range(3):  # página em branco carregando
                self.rect(d, (90, 110 + i * 40, w * (0.6 - i * 0.12), 126 + i * 40), fill="#F1ECED", r=6)
        else:
            self.chrome(d, tool="move", layers=())
            p = seg(t, t_ed, t_ed + 0.5)
            if p < 1:
                d.rectangle((0, 0, w * self.S, h * self.S), fill=(255, 255, 255, int(255 * (1 - p))))
            self.text(d, ((self.cx0 + self.cx1) / 2, h / 2 - 20), "Arquivo novo, tela em branco!" if p >= 1 else "", 18, UI["mid"], anchor="mm")

    def act_frame(self, d, t):
        tool = "frame" if t > 0.6 else "move"
        made = t > 2.2
        self.chrome(d, tool=tool if not made else "move", panel="presets" if 0.6 < t < 2.4 else None,
                    layers=("Celular",) if made else ())
        x0 = self.w - self.right
        items = ["Celular", "Tablet", "Desktop", "Relógio"]
        if 0.6 < t < 2.4:
            for i, it in enumerate(items):
                y = self.top + 44 + i * 34
                hl = i == 0 and t > 1.7
                if hl:
                    self.rect(d, (x0 + 8, y - 6, self.w - 8, y + 22), fill=UI["soft"], r=6)
                self.text(d, (x0 + 16, y + 8), it, 14, BRAND["pink"] if hl else UI["dark"], anchor="lm", weight=600 if hl else 500)
        x, y, pw, ph = self.phone_box()
        if made:
            p = back_out(seg(t, 2.2, 2.7))
            s = 0.7 + 0.3 * p
            cx, cy = x + pw / 2, y + ph / 2
            self.phone(d, cx - pw * s / 2, cy - ph * s / 2, pw * s, ph * s, label="Celular" if p > 0.9 else None)
            if t > 2.7:
                self.rect(d, (x - 2, y - 2, x + pw + 2, y + ph + 2), outline=UI["sel"], width=2)
        pos = self.cpos(t, [(0.0, self.cx0 + 60, self.h - 120), (1.0, self.cx0 + 60, self.h - 120),
                            (1.6, x0 + 60, self.top + 52), (2.4, x0 + 60, self.top + 52), (3.2, x + pw + 40, y + ph * 0.7)])
        self.ripple(d, x0 + 60, self.top + 52, seg(t, 1.6, 2.0))
        self.cursor(d, *pos)

    def act_shapes(self, d, t):
        x, y, pw, ph = self.phone_box()
        bx0, by0, bx1, by1 = x + 20, y + ph - 90, x + pw - 20, y + ph - 46
        tool = "rect" if 0.5 < t < 2.4 else "text" if 2.4 <= t < 4.2 else "move"
        layers = ["Celular"] + (["Retângulo"] if t > 1.4 else []) + (["Entrar"] if t > 3.0 else [])
        self.chrome(d, tool=tool, layers=layers)
        self.phone(d, x, y, pw, ph, content="login")
        if t > 1.4:
            p = ease_out(seg(t, 1.4, 2.2))
            box = (bx0, by0, lerp(bx0 + 4, bx1, p), lerp(by0 + 4, by1, p))
            chars = None if t > 3.0 else 0
            if t > 3.0:
                chars = int(6 * seg(t, 3.0, 3.8))
            self.button(d, box, "Entrar", chars=chars)
            if t > 3.0 and t < 4.2 and int(t * 4) % 2 == 0:
                cxm = (bx0 + bx1) / 2 + chars * 5
                self.rect(d, (cxm, by0 + 12, cxm + 2, by1 - 12), fill="white")
            if 2.2 < t < 2.6 or t > 4.2:
                self.rect(d, (bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), outline=UI["sel"], width=2)
        pos = self.cpos(t, [(0.0, self.cx1 - 60, self.h - 120), (0.6, self.cx1 - 60, self.h - 120), (1.3, bx0, by0),
                            (2.2, bx1, by1), (2.6, bx1, by1), (2.9, (bx0 + bx1) / 2, (by0 + by1) / 2),
                            (4.2, (bx0 + bx1) / 2, (by0 + by1) / 2), (4.8, bx1 + 50, by1 + 40)])
        self.cursor(d, *pos)

    def act_prototype(self, d, t):
        """method: "panel" (padrão: + de Interações no painel, escolhe a tela) ou "drag" (arrasta o + da borda)."""
        if self.o.get("method", "panel") == "panel":
            return self.act_prototype_panel(d, t)
        return self.act_prototype_drag(d, t)

    def conn_arrow(self, d, nx, ny, ex, ey, p):
        if p <= 0:
            return
        c1, c2 = (nx + 60, ny), (ex - 60, ey)
        pts = []
        for i in range(int(40 * p) + 1):
            u = i / 40
            bxp = (1 - u) ** 3 * nx + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u ** 2 * c2[0] + u ** 3 * ex
            byp = (1 - u) ** 3 * ny + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u ** 2 * c2[1] + u ** 3 * ey
            pts.append((bxp * self.S, byp * self.S))
        if len(pts) > 1:
            d.line(pts, fill=BRAND["pink"], width=max(1, int(3 * self.S)), joint="curve")
        if p >= 1:
            d.polygon([tuple(self._r(ex, ey)), tuple(self._r(ex - 12, ey - 7)), tuple(self._r(ex - 12, ey + 7))], fill=BRAND["pink"])

    def act_prototype_panel(self, d, t):
        T0 = 4.3  # início do modo apresentação
        play = t > 3.95
        self.chrome(d, tool="move", panel=("tabs", 1 if t > 1.0 else 0), play_p=1 if play else 0,
                    layers=("Login", "Boas-vindas"))
        (x1, y1, pw, ph), (x2, y2, _, _) = self.phone_box(0, 2), self.phone_box(1, 2)
        bx = (x1 + 18, y1 + ph - 80, x1 + pw - 18, y1 + ph - 40)
        if t >= T0:
            return self.present(d, t, T0, pw, ph)
        self.phone(d, x1, y1, pw, ph, label="Login", content="login")
        self.button(d, bx)
        self.phone(d, x2, y2, pw, ph, label="Boas-vindas", content="welcome")
        if t > 0.8:
            self.rect(d, (bx[0] - 3, bx[1] - 3, bx[2] + 3, bx[3] + 3), outline=UI["sel"], width=2)
        # painel da direita: Interações [+]
        x0 = self.w - self.right
        R = self.w - 12
        plus = (R - 10, self.top + 64)
        dd = (x0 + 12, self.top + 132, R, self.top + 156)  # caixa "Navegar para"
        opt = (x0 + 12, self.top + 186, R, self.top + 208)  # opção "Boas-vindas" na lista
        if t > 1.0:
            self.text(d, (x0 + 12, self.top + 64), self.L["interactions"], 12, UI["dark"], weight=600, anchor="lm")
            hl = 1.6 < t < 2.0
            if hl:
                d.ellipse(self._r(plus[0] - 11, plus[1] - 11, plus[0] + 11, plus[1] + 11), fill=UI["soft"])
            self.text(d, plus, "+", 20, BRAND["pink"] if hl else UI["dark"], kind="head", anchor="mm")
        if t > 1.9:
            a = ease_out(seg(t, 1.9, 2.15))
            self.rect(d, (x0 + 6, self.top + 82, R + 4, self.top + 166), fill=(255, 245, 248, int(255 * a)), r=8)
            self.text(d, (x0 + 12, self.top + 98), self.L["on_click"], 12, UI["dark"], weight=600, anchor="lm")
            self.text(d, (x0 + 12, self.top + 118), self.L["navigate"], 12, UI["mid"], anchor="lm")
            chosen = t > 3.0
            self.rect(d, dd, fill="white", outline=BRAND["pink"] if 2.4 < t < 3.1 else UI["line"], width=1, r=6)
            self.text(d, (dd[0] + 8, (dd[1] + dd[3]) / 2), "Boas-vindas" if chosen else self.L["none"], 12,
                      BRAND["pink"] if chosen else UI["mid"], weight=600 if chosen else 500, anchor="lm")
            tx_, ty_ = dd[2] - 12, (dd[1] + dd[3]) / 2
            d.polygon([tuple(self._r(tx_ - 4, ty_ - 2)), tuple(self._r(tx_ + 4, ty_ - 2)), tuple(self._r(tx_, ty_ + 3))], fill=UI["mid"])
            if 2.5 < t < 3.05:  # lista de telas aberta
                self.rect(d, (dd[0], dd[3] + 4, dd[2], opt[3] + 6), fill="white", outline=UI["line"], width=1, r=6)
                self.text(d, (dd[0] + 8, dd[3] + 17), "Login", 12, UI["dark"], anchor="lm")
                if t > 2.8:
                    self.rect(d, (opt[0] + 2, opt[1], opt[2] - 2, opt[3]), fill=UI["soft"], r=4)
                self.text(d, (opt[0] + 8, (opt[1] + opt[3]) / 2), "Boas-vindas", 12, BRAND["pink"] if t > 2.8 else UI["dark"], anchor="lm")
        # seta da conexão surge quando a tela é escolhida
        self.conn_arrow(d, bx[2], (bx[1] + bx[3]) / 2, x2 - 4, y2 + ph * 0.35, ease_in_out(seg(t, 3.1, 3.6)))
        px_, py_ = self.play_xy
        bc = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
        ddc = ((dd[0] + dd[2]) / 2 + 10, (dd[1] + dd[3]) / 2 + 2)
        oc = ((opt[0] + opt[2]) / 2, (opt[1] + opt[3]) / 2 + 2)
        pos = self.cpos(t, [(0.0, self.cx1 - 40, self.h - 110), (0.6, *bc), (0.9, *bc), (1.6, plus[0], plus[1] + 2),
                            (1.9, plus[0], plus[1] + 2), (2.4, *ddc), (2.6, *ddc), (2.9, *oc), (3.2, *oc),
                            (3.8, px_, py_), (4.3, px_, py_)])
        self.ripple(d, *bc, seg(t, 0.7, 1.05))
        self.ripple(d, *plus, seg(t, 1.75, 2.1))
        self.ripple(d, *ddc, seg(t, 2.45, 2.8))
        self.ripple(d, *oc, seg(t, 2.95, 3.3))
        self.ripple(d, px_, py_, seg(t, 3.85, 4.2))
        self.cursor(d, *pos)

    def act_prototype_drag(self, d, t):
        play = t > 3.6
        self.chrome(d, tool="move", panel=("tabs", 1 if t > 0.7 else 0), play_p=1 if play else 0,
                    layers=("Login", "Boas-vindas"))
        (x1, y1, pw, ph), (x2, y2, _, _) = self.phone_box(0, 2), self.phone_box(1, 2)
        bx = (x1 + 18, y1 + ph - 80, x1 + pw - 18, y1 + ph - 40)
        if not play or t < 3.9:
            self.phone(d, x1, y1, pw, ph, label="Login", content="login")
            self.button(d, bx)
            self.phone(d, x2, y2, pw, ph, label="Boas-vindas", content="welcome")
            nx, ny = bx[2], (bx[1] + bx[3]) / 2
            if t > 0.9:  # botão selecionado
                self.rect(d, (bx[0] - 3, bx[1] - 3, bx[2] + 3, bx[3] + 3), outline=UI["sel"], width=2)
            if t > 1.3:  # o "+" de conexão aparece na borda do que está selecionado
                pa = back_out(seg(t, 1.3, 1.55))
                r = 11 * max(0.2, pa)
                d.ellipse(self._r(nx - r, ny - r, nx + r, ny + r), fill=BRAND["pink"], outline="white", width=max(1, int(2 * self.S)))
                if pa > 0.8:
                    d.line(self._r(nx - 5.5, ny, nx + 5.5, ny), fill="white", width=max(1, int(2 * self.S)))
                    d.line(self._r(nx, ny - 5.5, nx, ny + 5.5), fill="white", width=max(1, int(2 * self.S)))
            self.conn_arrow(d, nx, ny, x2 - 4, y2 + ph * 0.35, ease_in_out(seg(t, 1.7, 2.7)))
            self.ripple(d, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, seg(t, 0.75, 1.1))
            px_, py_ = self.play_xy
            pos = self.cpos(t, [(0.0, self.cx1 - 40, self.h - 110), (0.7, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2),
                                (1.0, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2),
                                (1.6, nx, ny), (2.7, x2 - 4, y2 + ph * 0.35), (3.1, x2 - 4, y2 + ph * 0.35),
                                (3.6, px_, py_), (4.0, px_, py_)])
            self.ripple(d, px_, py_, seg(t, 3.6, 3.95))
            self.cursor(d, *pos)
        else:
            self.present(d, t, 3.9, pw, ph)

    def present(self, d, t, T0, pw, ph):
        """Modo apresentação: o protótipo roda (Login -> Boas-vindas)."""
        if True:
            a = seg(t, T0, T0 + 0.3)
            d.rectangle((0, self.top * self.S, self.w * self.S, self.h * self.S), fill=(43, 43, 48, int(235 * a)))
            s = 1.35
            PW, PH = pw * s, min(ph * s, self.h - self.top - 30)
            cx = (self.w - PW) / 2
            cy = self.top + (self.h - self.top - PH) / 2
            slide = ease_in_out(seg(t, T0 + 1.0, T0 + 1.5))
            # tela 1 sai para a esquerda, tela 2 entra
            d.rectangle(self._r(cx, cy, cx + PW, cy + PH), fill="white")
            if slide < 1:
                ox = -slide * PW
                self.text(d, (cx + 24 + ox, cy + 30), "Login", 22, UI["dark"], kind="head")
                if ox > -PW + 30:
                    self.rect(d, (max(cx, cx + 24 + ox), cy + 80, cx + PW - 24 + ox, cy + 96), fill=UI["ph"], r=6)
                    bb = (cx + 24 + ox, cy + PH - 100, cx + PW - 24 + ox, cy + PH - 52)
                    if bb[2] > cx + 10:
                        self.button(d, (max(cx, bb[0]), bb[1], bb[2], bb[3]))
            if slide > 0:
                ox = (1 - slide) * PW
                self.text(d, (cx + 24 + ox, cy + 40), "Bem-vinda!" if ox < PW - 160 else "", 26, BRAND["pink"], kind="head")
                for i in range(3):
                    if cx + 24 + ox < cx + PW - 30:
                        self.rect(d, (cx + 24 + ox, cy + 100 + i * 30, min(cx + PW - 24, cx + PW - 40 - i * 30 + ox), cy + 114 + i * 30), fill=UI["ph"], r=6)
            # máscara lateral para o slide não vazar
            d.rectangle(self._r(0, cy, cx, cy + PH), fill=(43, 43, 48, int(235 * a)))
            d.rectangle(self._r(cx + PW, cy, self.w, cy + PH), fill=(43, 43, 48, int(235 * a)))
            if t < T0 + 1.0:
                self.ripple(d, cx + PW / 2, cy + PH - 76, seg(t, T0 + 0.6, T0 + 1.0))
                self.cursor(d, cx + PW / 2, cy + PH - 76, color="white")

    def act_share(self, d, t):
        names = [n for n, _ in COLLAB]
        self.chrome(d, tool="move", share_p=1 if 0.9 < t < 1.2 else 0, layers=("Login",))
        x, y, pw, ph = self.phone_box()
        self.phone(d, x, y, pw, ph, label="Login", content="login")
        self.button(d, (x + 18, y + ph - 80, x + pw - 18, y + ph - 40))
        if 1.1 < t < 2.9:  # janelinha de convite
            a = ease_out(seg(t, 1.1, 1.4)) * (1 - seg(t, 2.6, 2.9))
            px0, py0 = self.w - 300, self.top + 8
            al = int(255 * a)
            d.rounded_rectangle(self._r(px0, py0, self.w - 14, py0 + 150), 12 * self.S, fill=(255, 255, 255, al), outline=(236, 228, 230, al), width=max(1, int(self.S)))
            self.text(d, (px0 + 16, py0 + 22), "Convidar a equipe", 14, (43, 43, 48, al), weight=600, anchor="lm")
            for i, (nm, col) in enumerate(COLLAB):
                if t > 1.5 + i * 0.25:
                    cx_ = px0 + 34 + i * 70
                    d.ellipse(self._r(cx_ - 20, py0 + 50, cx_ + 20, py0 + 90), fill=col)
                    self.text(d, (cx_, py0 + 70), nm[0], 18, "white", kind="head", anchor="mm")
                    self.text(d, (cx_, py0 + 110), nm, 12, UI["dark"], anchor="mm")
        if t < 1.3:
            sx_, sy_ = self.share_xy
            pos = self.cpos(t, [(0.0, self.cx1 - 80, self.h - 120), (0.9, sx_, sy_)])
            self.ripple(d, sx_, sy_, seg(t, 0.9, 1.25))
            self.cursor(d, *pos)
        if t > 2.8:  # colegas editando junto
            cxm, cym = x + pw / 2, y + ph / 2
            for i, (nm, col) in enumerate(COLLAB):
                a = ease_out(seg(t, 2.8 + i * 0.25, 3.4 + i * 0.25))
                ang = t * (0.9 + i * 0.2) + i * 2.1
                rx, ry = pw * (0.9 + 0.2 * i), ph * 0.35
                tx_, ty_ = cxm + math.cos(ang) * rx, cym + math.sin(ang * 1.3) * ry
                sx, sy = [(self.cx0 + 10, self.h - 60), (self.cx1 - 20, self.top + 20), (self.cx1 - 20, self.h - 80)][i]
                self.cursor(d, lerp(sx, tx_, a), lerp(sy, ty_, a), color=col, label=nm)


    # ---------- tela de exemplo (app do hackathon) desenhada por partes
    def app_parts(self, x, y, w, h):
        """Lista de (nome, função de desenho) de uma tela bonita; cada parte entra separada."""
        P = BRAND["pink"]
        m = 16

        def header(d):
            self.text(d, (x + m, y + 34), "Olá, Anne!", 17, UI["dark"], kind="head")
            self.text(d, (x + m, y + 54), "Seu time: Byte Girls", 10, UI["mid"])
            d.ellipse(self._r(x + w - m - 30, y + 26, x + w - m, y + 56), fill=BRAND["orange"])
            self.text(d, (x + w - m - 15, y + 41), "A", 14, "white", kind="head", anchor="mm")

        def search(d):
            self.rect(d, (x + m, y + 72, x + w - m, y + 98), fill="#F4EEF0", r=13)
            self.text(d, (x + m + 14, y + 85), "Buscar desafio...", 10, UI["mid"], anchor="lm")

        def banner(d):
            bx = (x + m, y + 106, x + w - m, y + 186)
            g = gradient(int((bx[2] - bx[0]) * self.S), int((bx[3] - bx[1]) * self.S), BRAND["red"], BRAND["grad_orange"])
            mk = Image.new("L", g.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle((0, 0, g.size[0] - 1, g.size[1] - 1), int(14 * self.S), fill=255)
            d._image.paste(g, (int(bx[0] * self.S), int(bx[1] * self.S)), mk)
            self.text(d, (bx[0] + 14, bx[1] + 24), "Hackathon SheDev/s", 14, "white", kind="head")
            self.text(d, (bx[0] + 14, bx[1] + 38), "Crie, teste e apresente!", 9, "white")
            self.rect(d, (bx[0] + 14, bx[3] - 24, bx[0] + 92, bx[3] - 8), fill="white", r=8)
            self.text(d, (bx[0] + 53, bx[3] - 16), "Faltam 2 dias", 8, P, weight=600, anchor="mm")

        def cards(d):
            self.text(d, (x + m, y + 193), "Desafios", 12, UI["dark"], kind="head")
            cw = (w - 2 * m - 10) / 2
            for i, (lab, col) in enumerate((("Saúde", "#FFD9C4"), ("Educação", "#E6DEFF"))):
                cx = x + m + i * (cw + 10)
                self.rect(d, (cx, y + 212, cx + cw, y + 262), fill="white", outline=UI["line"], width=1, r=12)
                self.rect(d, (cx + 10, y + 220, cx + 30, y + 240), fill=col, r=6)
                self.text(d, (cx + 10, y + 252), lab, 10, UI["dark"], weight=600, anchor="lm")

        def button(d):
            self.button(d, (x + m, y + h - 80, x + w - m, y + h - 50), "Ver meu time")

        def nav(d):
            self.rect(d, (x, y + h - 40, x + w, y + h), fill="white")
            self.rect(d, (x, y + h - 40, x + w, y + h - 39), fill=UI["line"])
            for i in range(4):
                cx = x + w * (i + 0.5) / 4
                col = P if i == 0 else "#CFC7C9"
                d.ellipse(self._r(cx - 5, y + h - 25, cx + 5, y + h - 15), fill=col)

        return [("Cabeçalho", header), ("Busca", search), ("Banner", banner), ("Desafios", cards),
                ("Botão", button), ("Menu", nav)]

    def big_phone(self):
        ch = self.h - self.top - 112
        ph = min(ch, 420)
        pw = ph * 0.56
        return (self.cx0 + self.cx1) / 2 - pw / 2, self.top + 34, pw, ph

    def draw_parts(self, d, parts, t, t_start, step=0.45):
        """Desenha as partes que já entraram; a que está entrando surge com fade."""
        for i, (_, fn) in enumerate(parts):
            ts = t_start + i * step
            if t <= ts:
                break
            a = ease_out(seg(t, ts, ts + 0.35))
            if a >= 1:
                fn(d)
            else:  # desenha numa camada e mistura
                layer = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
                ld = ImageDraw.Draw(layer, "RGBA")
                ld._image = layer
                fn(ld)
                al = layer.getchannel("A").point(lambda v: int(v * a))
                layer.putalpha(al)
                off = int((1 - a) * 14 * self.S)
                d._image.paste(layer, (0, off), layer)

    def act_screen(self, d, t):
        """Exemplo: uma tela bonita se monta, parte por parte."""
        x, y, pw, ph = self.big_phone()
        parts = self.app_parts(x, y, pw, ph)
        n_in = sum(1 for i in range(len(parts)) if t > 0.6 + i * 0.45)
        self.chrome(d, tool="move", layers=["Início"] + [nm for nm, _ in parts[:n_in]])
        self.text(d, (x, y - 18), "Início", 12, UI["mid"])
        self.rect(d, (x, y, x + pw, y + ph), fill="white", outline=UI["line"], width=1)
        self.draw_parts(d, parts, t, 0.6)
        if t > 0.6 + len(parts) * 0.45 + 0.4:
            self.rect(d, (x - 3, y - 3, x + pw + 3, y + ph + 3), outline=UI["sel"], width=2)

    def act_kit(self, d, t):
        """Dica: copiar um componente de um kit da Comunidade (Ctrl+C) e colar no seu arquivo (Ctrl+V)."""
        sw = 2.4  # troca de arquivo
        comp = self.o.get("component", "banner")
        if t < sw:
            self.chrome(d, tool="move", layers=("Componentes",), title=self.o.get("kit_title", "Kit de UI — figma.com/community"))
            cx0, cx1 = self.cx0 + 24, self.cx1 - 24
            self.text(d, (cx0, self.top + 26), "Componentes", 13, UI["dark"], kind="head")
            # grade de componentes do kit
            items = []
            bw = (cx1 - cx0 - 20) / 2
            # 1 banner, 2 cards, 3 botão, 4 busca, 5 avatar/chip
            ban = (cx0, self.top + 44, cx0 + bw, self.top + 120)
            items.append(("banner", ban))
            car = (cx0 + bw + 20, self.top + 44, cx1, self.top + 120)
            btn = (cx0, self.top + 140, cx0 + bw, self.top + 172)
            srch = (cx0 + bw + 20, self.top + 140, cx1, self.top + 166)
            g = gradient(int((ban[2] - ban[0]) * self.S), int((ban[3] - ban[1]) * self.S), BRAND["red"], BRAND["grad_orange"])
            mk = Image.new("L", g.size, 0)
            ImageDraw.Draw(mk).rounded_rectangle((0, 0, g.size[0] - 1, g.size[1] - 1), int(12 * self.S), fill=255)
            d._image.paste(g, (int(ban[0] * self.S), int(ban[1] * self.S)), mk)
            self.text(d, (ban[0] + 12, ban[1] + 22), "Banner", 12, "white", kind="head")
            self.rect(d, car, fill="white", outline=UI["line"], width=1, r=12)
            self.rect(d, (car[0] + 10, car[1] + 10, car[0] + 36, car[1] + 36), fill="#E6DEFF", r=8)
            self.text(d, (car[0] + 10, car[3] - 16), "Card", 11, UI["dark"], weight=600, anchor="lm")
            self.button(d, btn, "Botão")
            self.rect(d, srch, fill="#F4EEF0", r=13)
            self.text(d, (srch[0] + 12, (srch[1] + srch[3]) / 2), "Busca", 10, UI["mid"], anchor="lm")
            for k in range(3):
                d.ellipse(self._r(cx0 + k * 34, self.top + 190, cx0 + 26 + k * 34, self.top + 216),
                          fill=(BRAND["orange"], BRAND["pink"], "#7A5AF5")[k])
            tgt = btn if comp == "button" else ban
            if t > 0.9:
                self.rect(d, (tgt[0] - 3, tgt[1] - 3, tgt[2] + 3, tgt[3] + 3), outline=UI["sel"], width=2)
            tp = (tgt[0] + (tgt[2] - tgt[0]) * 0.6, (tgt[1] + tgt[3]) / 2 + 4)
            pos = self.cpos(t, [(0.0, self.cx1 - 40, self.h - 110), (0.8, *tp), (2.4, *tp)])
            self.ripple(d, *pos, seg(t, 0.8, 1.15))
            self.cursor(d, *pos)
            if 1.3 < t < sw:
                self.shortcut(d, pos[0] + 26, pos[1] - 34, "Ctrl + C", seg(t, 1.3, 1.5))
            p = seg(t, sw - 0.3, sw)
            if p > 0:
                d.rectangle((0, 0, self.w * self.S, self.h * self.S), fill=(255, 255, 255, int(255 * p)))
            return
        if comp == "button":
            return self.kit_paste_button(d, t, sw)
        # seu arquivo: a tela com algumas partes; Ctrl+V cola o banner
        x, y, pw, ph = self.big_phone()
        parts = self.app_parts(x, y, pw, ph)
        have = [parts[0], parts[1], parts[3], parts[4], parts[5]]
        pasted = t > sw + 1.3
        self.chrome(d, tool="move", layers=["Início"] + [nm for nm, _ in have] + (["Banner"] if pasted else []))
        self.text(d, (x, y - 18), "Início", 12, UI["mid"])
        self.rect(d, (x, y, x + pw, y + ph), fill="white", outline=UI["line"], width=1)
        for _, fn in have:
            fn(d)
        if pasted:
            self.draw_parts(d, [parts[2]], t, sw + 1.3, step=1)
            if t > sw + 1.8:
                self.rect(d, (x + 13, y + 103, x + pw - 13, y + 189), outline=UI["sel"], width=2)
        else:  # espaço vazio onde o banner vai
            for k in range(0, int(pw - 32), 12):
                self.rect(d, (x + 16 + k, y + 106, x + 22 + k, y + 107), fill="#E2D8DB")
                self.rect(d, (x + 16 + k, y + 185, x + 22 + k, y + 186), fill="#E2D8DB")
        pos = self.cpos(t, [(sw, self.cx1 - 40, self.h - 110), (sw + 0.8, x + pw * 0.6, y + 150), (sw + 3.0, x + pw * 0.6, y + 150),
                            (sw + 3.6, x + pw + 40, y + ph * 0.7)])
        p0 = seg(t, sw, sw + 0.3)
        if p0 < 1:
            d.rectangle((0, 0, self.w * self.S, self.h * self.S), fill=(255, 255, 255, int(255 * (1 - p0))))
        self.cursor(d, *pos)
        if sw + 0.9 < t < sw + 2.4:
            self.shortcut(d, pos[0] + 26, pos[1] - 34, "Ctrl + V", seg(t, sw + 0.9, sw + 1.1))

    def kit_paste_button(self, d, t, sw):
        x, y, pw, ph = self.phone_box()
        bx = (x + 20, y + ph - 90, x + pw - 20, y + ph - 46)
        pasted = t > sw + 1.3
        self.chrome(d, tool="move", layers=["Celular"] + (["Botão"] if pasted else []))
        self.phone(d, x, y, pw, ph, content="login")
        if pasted:
            a = ease_out(seg(t, sw + 1.3, sw + 1.65))
            s_ = 0.8 + 0.2 * a
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            hw, hh = (bx[2] - bx[0]) / 2 * s_, (bx[3] - bx[1]) / 2 * s_
            self.button(d, (cx - hw, cy - hh, cx + hw, cy + hh), "Botão" if t < sw + 2.4 else "Entrar")
            if t > sw + 1.8:
                self.rect(d, (bx[0] - 3, bx[1] - 3, bx[2] + 3, bx[3] + 3), outline=UI["sel"], width=2)
        else:
            for k in range(0, int(bx[2] - bx[0]), 12):
                self.rect(d, (bx[0] + k, bx[1], bx[0] + k + 6, bx[1] + 1), fill="#E2D8DB")
                self.rect(d, (bx[0] + k, bx[3], bx[0] + k + 6, bx[3] + 1), fill="#E2D8DB")
        cxm, cym = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        pos = self.cpos(t, [(sw, self.cx1 - 40, self.h - 110), (sw + 0.8, cxm + 20, cym + 6), (sw + 3.4, cxm + 20, cym + 6),
                            (sw + 4.0, x + pw + 40, y + ph * 0.7)])
        p0 = seg(t, sw, sw + 0.3)
        if p0 < 1:
            d.rectangle((0, 0, self.w * self.S, self.h * self.S), fill=(255, 255, 255, int(255 * (1 - p0))))
        self.cursor(d, *pos)
        if sw + 0.9 < t < sw + 2.4:
            self.shortcut(d, pos[0] + 26, pos[1] - 34, "Ctrl + V", seg(t, sw + 0.9, sw + 1.1))

    def shortcut(self, d, x, y, label, a):
        f = font("head", 15 * self.S)
        tw = f.getlength(label) / self.S
        al = int(255 * a)
        d.rounded_rectangle(self._r(x, y, x + tw + 22, y + 28), 8 * self.S, fill=(43, 43, 48, int(230 * a)))
        d.text(((x + 11) * self.S, (y + 14) * self.S), label, font=f, fill=(255, 255, 255, al), anchor="lm")

    def draw(self, frame, t):
        lt = t - self.t0
        if lt <= 0:
            return
        a = ease_out(min(1, lt / 0.6))
        dy = int((1 - a) * 40)
        sh = with_alpha(self.shadow, a)
        frame.paste(sh, (self.x - self.pad, self.y - self.pad + dy), sh)
        im = self.render(max(0, lt - 0.3))
        if a < 1:
            im = with_alpha(im, a)
        frame.paste(im, (self.x, self.y + dy), im)


class Clip:
    """Gravação de tela real (mp4) tocando dentro de uma janela com cantos arredondados."""

    def __init__(self, path, x, y, w, h, t0):
        self.path, self.x, self.y, self.w, self.h, self.t0 = path, int(x), int(y), int(w), int(h), t0
        m = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, self.w - 1, self.h - 1), 22, fill=255)
        self.mask = m
        self.sh, self.pad = shadowed(card(self.w, self.h, r=22), radius=22, offset=12, opacity=40)
        self.proc, self.idx, self.last = None, -1, None
        self.vf = (f"scale={self.w}:{self.h}:force_original_aspect_ratio=decrease,"
                   f"pad={self.w}:{self.h}:(ow-iw)/2:(oh-ih)/2:color=white,fps={FPS}")

    def frame_at(self, lt):
        want = int(lt * FPS)
        if self.proc is None or want < self.idx:
            self.proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", self.path, "-vf", self.vf,
                                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            self.idx = -1
        n = self.w * self.h * 3
        while self.idx < want:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                break  # acabou: congela no último quadro
            self.last = Image.frombytes("RGB", (self.w, self.h), buf)
            self.idx += 1
        return self.last

    def draw(self, frame, t):
        lt = t - self.t0
        if lt <= 0:
            return
        a = ease_out(min(1, lt / 0.6))
        dy = int((1 - a) * 40)
        sh = with_alpha(self.sh, a)
        frame.paste(sh, (self.x - self.pad, self.y - self.pad + dy), sh)
        im = self.frame_at(lt)
        if im is None:
            return
        m = self.mask if a >= 1 else self.mask.point(lambda v: int(v * a))
        frame.paste(im, (self.x, self.y + dy), m)


def keycap(label, size=44):
    f = font("head", size)
    tw = f.getlength(label)
    h = int(size * 1.7)
    w = int(max(h, tw + size))
    im = Image.new("RGBA", (w, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, w - 1, h + 7), 16, fill="#C41553")
    d.rounded_rectangle((0, 0, w - 1, h - 1), 16, fill=BRAND["pink"])
    d.text((w / 2, h / 2), label, font=f, fill="white", anchor="mm")
    return im


def side_text(s, c, t0, text_w, x0):
    """Coluna de texto das cenas demo/clip: etiqueta, título, teclas e observação."""
    st = Stack()
    t = t0
    if s.get("kicker"):
        f, lines = fit(s["kicker"].upper(), "body", text_w, 1, 30, 24, 600, tracking=6)
        st.add([(text_img(lines[0], f, BRAND["soft_pink"], tracking=6), x0, "fade", t, {})], int(f.size * 1.5), 22)
        t += 0.15
    t = title_rows(st, c, s["title"], "head", s.get("title_size", 76), 48, BRAND["pink"], 4, t,
                   lh=1.06, max_w=text_w, x=x0, gap=34)
    if s.get("keys"):
        row, x = [], x0
        for i, k in enumerate(s["keys"]):
            kc = keycap(k)
            row.append((kc, x, "pop", t + 0.15 + i * 0.2, {"dur": 0.5}))
            x += kc.size[0] + 18
        st.add(row, row[0][0].size[1], 30)
        t += 0.3 + 0.2 * len(s["keys"])
    if s.get("note"):
        f, lines = fit(s["note"], "body", text_w, 3, 34, 28, 500)
        for ln in lines:
            st.add([(text_img(ln, f, BRAND["text"]), x0, "rise", t, {})], int(f.size * 1.35))
            t += 0.08
    return st


def demo_layout(c):
    a, b = c.area
    if c.wide:
        text_w = int(c.cw * 0.34)
        gap = 60
        bw = c.cw - text_w - gap
        bh = min(int(bw * 0.68), b - a)
        return text_w, (c.mx + text_w + gap, a + (b - a - bh) / 2, bw, bh)
    bw = c.cw
    bh = int(bw * 0.72)
    return c.cw, (c.mx, b - bh, bw, bh)


def sc_demo(s, c, t0):
    """Passo a passo com interface ilustrada animada. action: new | frame | shapes | prototype | share."""
    text_w, (bx, by, bw, bh) = demo_layout(c)
    st = side_text(s, c, t0, text_w, c.mx)
    if c.wide:
        els = st.place(c.center_y(st.height, 0.5))
    else:
        els = st.place(c.area[0])
    els.append(Demo(s.get("action", "frame"), bx, by, bw, bh, t0 + 0.2, s.get("options")))
    els += footer(c, True, t0 + 0.3)
    return "light", els, s.get("duration", 6.0)


def sc_clip(s, c, t0):
    """Igual a demo, mas toca uma gravação de tela real (video: caminho do .mp4)."""
    text_w, (bx, by, bw, bh) = demo_layout(c)
    st = side_text(s, c, t0, text_w, c.mx)
    els = st.place(c.center_y(st.height, 0.5) if c.wide else c.area[0])
    els.append(Clip(s["video"], bx, by, bw, bh, t0 + 0.2))
    els += footer(c, True, t0 + 0.3)
    return "light", els, s.get("duration", 6.0)


SCENES = {
    "logo": sc_logo,          # tagline?
    "cover": sc_cover,        # title, subtitle?
    "section": sc_section,    # number?, title, subtitle?
    "headline": sc_headline,  # kicker?, lead?, title, image?, title_size?
    "bullets": sc_bullets,    # title, items[≤5]
    "steps": sc_steps,        # title, steps[{title, text?}] (2 a 4)
    "event": sc_event,        # kicker?, title, date?, time?, place?, info[]?, cta?
    "photo": sc_photo,        # image, caption?
    "closing": sc_closing,    # title?, subtitle?, contacts[]?
    "compare": sc_compare,    # title?, left {title, items}, right {title, items}
    "demo": sc_demo,          # kicker?, title, keys[]?, note?, action (new|frame|shapes|prototype|share)
    "clip": sc_clip,          # kicker?, title, keys[]?, note?, video (gravação de tela .mp4)
}


# ---------------------------------------------------------------- render
class Backgrounds:
    def __init__(self, c, total):
        pad = int(max(DRIFT) * total) + GRID_STEP
        W, H = c.W + pad, c.H + pad
        self.c = c
        self.base = {
            "cover": gradient(c.W, c.H, BRAND["red"], BRAND["grad_orange"]),
            "section": gradient(c.W, c.H, BRAND["grad_pink"], "#FF8849"),
            "light": Image.new("RGB", (c.W, c.H), "white"),
        }
        self.grid = {
            "cover": wobbly_grid(W, H, "#FFFFFF", 46, seed=7),
            "section": wobbly_grid(W, H, "#FFFFFF", 42, seed=11),
            "light": wobbly_grid(W, H, BRAND["grid_light"], 105, seed=5),
        }
        self.panel = gradient(c.W, c.H, BRAND["red"], BRAND["grad_orange"])

    def frame(self, kind, gt):
        ox, oy = int(DRIFT[0] * gt), int(DRIFT[1] * gt)
        g = self.grid[kind].crop((ox, oy, ox + self.c.W, oy + self.c.H))
        im = self.base[kind].copy()
        im.paste(g, (0, 0), g)
        return im


def build(spec):
    c = Ctx(spec.get("format", "story"))
    plan = []
    n = len(spec["scenes"])
    for i, s in enumerate(spec["scenes"]):
        fn = SCENES.get(s.get("type"))
        if not fn:
            raise SystemExit(f"cena {i + 1}: tipo desconhecido {s.get('type')!r} (use {', '.join(SCENES)})")
        t0 = 0.15 if i == 0 or spec.get("transition") == "cut" else WIPE * 0.7
        kind, els, dur = fn(s, c, t0)
        dur = float(s.get("duration", dur))
        if i < n - 1 and spec.get("transition", "wipe") == "wipe":
            dur += WIPE * 0.6  # tempo extra para a cortina entrar sem cortar a leitura
        if i == n - 1:
            dur += 0.6  # respiro final
        plan.append((kind, els, dur))
    return c, plan


def render_frame(c, bgs, plan, i, t, gt, wipe):
    kind, els, dur = plan[i]
    fr = bgs.frame(kind, gt)
    for e in els:
        e.draw(fr, t)
    if wipe:
        if i > 0 and t < WIPE:  # cortina saindo pela direita
            x = int(ease_in_out(t / WIPE) * c.W)
            fr.paste(bgs.panel, (x, 0))
        if i < len(plan) - 1 and t > dur - WIPE:  # cortina entrando pela esquerda
            p = (t - (dur - WIPE)) / WIPE
            x = int(-c.W + ease_in_out(min(1, p)) * c.W)
            fr.paste(bgs.panel, (x, 0))
    return fr


def render(spec, out, stills=None):
    c, plan = build(spec)
    total = sum(d for _, _, d in plan)
    bgs = Backgrounds(c, total)
    wipe = spec.get("transition", "wipe") == "wipe"

    if stills:
        d = Path(stills)
        d.mkdir(parents=True, exist_ok=True)
        gt, thumbs = 0.0, []
        for i, (kind, els, dur) in enumerate(plan):
            t = dur - (WIPE + 0.15 if wipe and i < len(plan) - 1 else 0.1)
            fr = render_frame(c, bgs, plan, i, t, gt + t, wipe)
            p = d / f"cena_{i + 1:02d}.jpg"
            fr.save(p, quality=90)
            thumbs.append(fr)
            gt += dur
        # folha de contato
        th = 520
        ims = [im.resize((int(im.width * th / im.height), th)) for im in thumbs]
        cols = min(len(ims), 5 if not c.wide else 3)
        rows = math.ceil(len(ims) / cols)
        tw = ims[0].width
        sheet = Image.new("RGB", (cols * (tw + 16) + 16, rows * (th + 16) + 16), "#333")
        for k, im in enumerate(ims):
            sheet.paste(im, (16 + (k % cols) * (tw + 16), 16 + (k // cols) * (th + 16)))
        sheet.save(d / "folha_de_contato.jpg", quality=88)
        print(f"{len(plan)} quadros em {d} (duração prevista: {total:.1f}s)")
        return

    out = Path(out)
    tmp = out.with_name(out.stem + ".tmp.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{c.W}x{c.H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(tmp)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    gt, frames = 0.0, 0
    for i, (kind, els, dur) in enumerate(plan):
        nf = int(round(dur * FPS))
        for f in range(nf):
            t = f / FPS
            fr = render_frame(c, bgs, plan, i, t, gt + t, wipe)
            proc.stdin.write(fr.tobytes())
            frames += 1
        gt += nf / FPS
        print(f"cena {i + 1}/{len(plan)} ok", file=sys.stderr)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg falhou")

    audio = spec.get("audio")
    if audio:
        tmp2 = out.with_name(out.stem + ".tmp2.mp4")
        fade = max(0, gt - 1.5)
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-i", audio,
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-af", f"afade=t=out:st={fade:.2f}:d=1.5", "-shortest", str(tmp2)])
        if r.returncode != 0:
            raise SystemExit("falha ao juntar o áudio")
        os.replace(tmp2, tmp)
    os.replace(tmp, out)
    print(f"ok {out} — {c.W}x{c.H}, {gt:.1f}s, {frames} quadros")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="roteiro .json")
    ap.add_argument("out", nargs="?", help="arquivo .mp4 de saída")
    ap.add_argument("--stills", help="pasta para os quadros de conferência (não gera vídeo)")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    base = Path(a.spec).resolve().parent
    for s in spec.get("scenes", []):  # caminhos de imagem relativos ao roteiro
        for key in ("image", "video"):
            if s.get(key) and not os.path.isabs(s[key]):
                s[key] = str(base / s[key])
    if spec.get("audio") and not os.path.isabs(spec["audio"]):
        spec["audio"] = str(base / spec["audio"])
    if not a.stills and not a.out:
        ap.error("informe o .mp4 de saída ou --stills")
    if not shutil.which("ffmpeg") and not a.stills:
        raise SystemExit("ffmpeg não encontrado")
    render(spec, a.out, a.stills)


if __name__ == "__main__":
    main()
