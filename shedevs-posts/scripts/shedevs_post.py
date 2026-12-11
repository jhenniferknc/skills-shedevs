#!/usr/bin/env python3
# Autoria: Jhennifer Kelly Nicolau da Cunha — projeto SheDev/s (IFPB)
"""SheDev/s Posts — gera posts estáticos do Instagram (imagem única ou carrossel) e a legenda.

Uso:
    python shedevs_post.py post.json pasta_de_saida/

O roteiro é um JSON:
    {
      "format": "feed",             # feed (4:5, padrão) | portrait (3:4) | square (1:1) | story (9:16)
      "swipe_hint": true,           # carrossel: "arraste" no 1º slide (padrão: true)
      "slides": [ { "type": "cover", "title": "...", "alt": "texto alternativo" }, ... ],
      "caption": "Legenda...\\n\\nChamada final",
      "hashtags": ["#SheDevs", "#MulheresNaTecnologia"]
    }

Com 1 slide sai `post.png`; com 2 ou mais, `post_01.png`, `post_02.png`... Sempre sai `previa.jpg`
(folha de conferência) e, se houver `caption`, `legenda.txt` (legenda + hashtags + textos alternativos).

O visual vem de shedevs_motion.py (cópia do motor da skill shedevs-motion): cada slide é o
quadro final, já montado, da cena de mesmo nome. Assim post, vídeo e slides ficam iguais.
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shedevs_motion as M  # noqa: E402

M.FORMATS.setdefault("portrait", (1080, 1440, 90, 90, 90))  # 3:4, mesmo formato da grade do perfil

CAPTION_MAX = 2200     # limite do Instagram
HASHTAG_MAX = 5        # limite do Instagram desde dez/2025
PREVIEW_CHARS = 125    # aprox. o que aparece antes do "mais"
SLIDES_MAX = 20        # máximo de um carrossel


# ---------------------------------------------------------------- cena exclusiva de post
def sc_text(s, c, t0):
    """Texto corrido num cartão: título rosa + parágrafo (até ~50 palavras). Bom para 'Você sabia?'."""
    st = M.content_title(c, s["title"], t0, s.get("kicker"))
    pad = 48
    f, lines = M.fit(s["body"], "body", c.cw - 2 * pad, 9, 42, 32, 500)
    lh = int(f.size * 1.42)
    h = len(lines) * lh + 2 * pad - (lh - f.size) // 2
    cd = M.card(c.cw, h)
    d = ImageDraw.Draw(cd)
    for i, ln in enumerate(lines):
        d.text((pad, pad - 4 + i * lh), ln, font=f, fill=M.BRAND["text"])
    sp, off = M.shadowed(cd)
    st.add([(sp, c.mx - off, "fade", t0, {})], h, 0)
    els = st.place(c.center_y(st.height, 0.45))
    for e in els:
        if e.img is sp:
            e.y -= off
    els.append(M.code_icon(c, t0))
    els += M.footer(c, True, t0)
    return "light", els, 4.0


SLIDES = {k: v for k, v in M.SCENES.items() if k not in ("demo", "clip")}
SLIDES["text"] = sc_text


# ---------------------------------------------------------------- detalhes de carrossel
def swipe_hint(c, kind):
    """'arraste' + seta desenhada (as fontes não têm a seta). Fica no rodapé."""
    light = kind == "light"
    col = M.BRAND["pink"] if light else M.BRAND["white"]
    f = M.font("body", 30, 600)
    t = M.text_img("arraste", f, col)
    aw, S = 46, 4
    ah = t.size[1]
    arrow = Image.new("RGBA", (aw * S, ah * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(arrow)
    cy, w = ah * S * 0.56, 4 * S
    d.line((2 * S, cy, (aw - 4) * S, cy), fill=col, width=w)
    d.line(((aw - 16) * S, cy - 12 * S, (aw - 4) * S, cy), fill=col, width=w)
    d.line(((aw - 16) * S, cy + 12 * S, (aw - 4) * S, cy), fill=col, width=w)
    arrow = arrow.resize((aw, ah), Image.LANCZOS)
    im = Image.new("RGBA", (t.size[0] + 12 + aw, ah), (0, 0, 0, 0))
    im.alpha_composite(t, (0, 0))
    im.alpha_composite(arrow, (t.size[0] + 12, 0))
    # sobre o degradê o canto direito do rodapé está livre; no fundo claro ali fica o logo
    x = (c.W - im.size[0]) / 2 if light else c.W - c.mx - im.size[0]
    return M.El(im, x, c.footer_y, 0, "fade")


# ---------------------------------------------------------------- render
def render(spec, out_dir):
    slides = spec.get("slides") or []
    if not slides:
        raise SystemExit("o roteiro precisa de pelo menos 1 slide em 'slides'")
    if len(slides) > SLIDES_MAX:
        raise SystemExit(f"carrossel com {len(slides)} slides: o Instagram aceita até {SLIDES_MAX}")
    c = M.Ctx(spec.get("format", "feed"))
    bgs = M.Backgrounds(c, 0)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    n = len(slides)
    for i in range(1, n):
        a, b = slides[i - 1].get("type"), slides[i].get("type")
        if a == b and a in ("text", "bullets", "steps", "compare"):
            print(f"aviso: slides {i} e {i + 1} usam o mesmo layout ({a}); alterne para o carrossel não cansar",
                  file=sys.stderr)
    last = slides[-1]
    if last.get("type") == "closing" and M.BRAND["handle"] in last.get("contacts", []):
        print("aviso: @she.devs já aparece no rodapé do closing; não repita em contacts", file=sys.stderr)
    files, ims = [], []
    for i, s in enumerate(slides):
        fn = SLIDES.get(s.get("type"))
        if not fn:
            raise SystemExit(f"slide {i + 1}: tipo desconhecido {s.get('type')!r} (use {', '.join(SLIDES)})")
        kind, els, _ = fn(s, c, 0.0)
        if n > 1 and i == 0 and spec.get("swipe_hint", True):
            els.append(swipe_hint(c, kind))
        fr = bgs.frame(kind, 0)
        for e in els:
            e.draw(fr, 99.0)  # quadro final: todas as entradas concluídas
        p = out / ("post.png" if n == 1 else f"post_{i + 1:02d}.png")
        fr.save(p)
        files.append(p)
        ims.append(fr)
    # folha de conferência (como aparece ao passar o carrossel)
    th = 640
    thumbs = [im.resize((int(im.width * th / im.height), th), Image.LANCZOS) for im in ims]
    cols = min(len(thumbs), 4)
    rows = math.ceil(len(thumbs) / cols)
    tw = thumbs[0].width
    sheet = Image.new("RGB", (cols * (tw + 16) + 16, rows * (th + 16) + 16), "#333")
    for k, im in enumerate(thumbs):
        sheet.paste(im, (16 + (k % cols) * (tw + 16), 16 + (k // cols) * (th + 16)))
    sheet.save(out / "previa.jpg", quality=88)
    print(f"{n} {'imagem' if n == 1 else 'slides'} {c.W}x{c.H} em {out}")
    if spec.get("caption"):
        write_caption(spec, slides, files, out / "legenda.txt")


def write_caption(spec, slides, files, path):
    cap = spec["caption"].strip()
    tags = [t if t.startswith("#") else "#" + t for t in spec.get("hashtags", [])]
    inline = [w for w in cap.split() if w.startswith("#")]
    full = cap + ("\n\n" + " ".join(tags) if tags else "")
    first = cap.split("\n", 1)[0]
    if len(full) > CAPTION_MAX:
        print(f"aviso: legenda com {len(full)} caracteres (máximo do Instagram: {CAPTION_MAX})", file=sys.stderr)
    if len(tags) + len(inline) > HASHTAG_MAX:
        print(f"aviso: {len(tags) + len(inline)} hashtags; o Instagram aceita até {HASHTAG_MAX}", file=sys.stderr)
    if len(first) > PREVIEW_CHARS:
        print(f"aviso: a 1ª linha tem {len(first)} caracteres; só ~{PREVIEW_CHARS} aparecem antes do 'mais'",
              file=sys.stderr)
    txt = ["LEGENDA", "", full, ""]
    alts = [(f.name, s.get("alt")) for f, s in zip(files, slides) if s.get("alt")]
    if alts:
        txt += ["", "TEXTO ALTERNATIVO (Configurações avançadas > Acessibilidade > Escrever texto alternativo)", ""]
        txt += [f"{name}: {alt}" for name, alt in alts]
    missing = [f.name for f, s in zip(files, slides) if not s.get("alt")]
    if missing:
        print(f"aviso: sem texto alternativo: {', '.join(missing)}", file=sys.stderr)
    path.write_text("\n".join(txt).rstrip() + "\n", encoding="utf-8")
    print(f"legenda: {len(full)} caracteres, {len(tags) + len(inline)} hashtags -> {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="roteiro .json do post")
    ap.add_argument("out", help="pasta de saída")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    base = Path(a.spec).resolve().parent
    for s in spec.get("slides", []):  # caminhos de imagem relativos ao roteiro
        if s.get("image") and not os.path.isabs(s["image"]):
            s["image"] = str(base / s["image"])
    render(spec, a.out)


if __name__ == "__main__":
    main()
