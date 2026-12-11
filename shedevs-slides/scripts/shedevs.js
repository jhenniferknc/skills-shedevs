// Autoria: Jhennifer Kelly Nicolau da Cunha — projeto SheDev/s (IFPB)
/**
 * SheDev/s — tema, layouts e helpers para gerar apresentações .pptx com pptxgenjs.
 *
 * Uso:
 *   const she = require("/caminho/da/skill/scripts/shedevs.js");
 *   const deck = she.createDeck({ title: "Introdução à programação" });
 *   deck.cover({ title: "Introdução à programação", subtitle: "Minicurso • Hackathon SheDev/s" });
 *   deck.section({ number: 1, title: "Conhecendo a interface" });
 *   deck.content({ title: "Por que aprender a programar?", bullets: ["...", "..."] });
 *   deck.steps({ title: "Criando um botão", steps: [{ title: "Frame", text: "Pressione F" }] });
 *   deck.shortcuts({ title: "Atalhos essenciais", items: [{ keys: "F", action: "Criar frame" }] });
 *   deck.exercise({ title: "Mão na massa", minutes: 10, task: "...", checklist: ["..."] });
 *   deck.closing({ title: "Obrigada!", subtitle: "...", contacts: ["@she.devs"] });
 *   await deck.save("saida.pptx");
 *
 * Os fundos (PNG) ficam em ../assets/backgrounds; gere-os com scripts/make_backgrounds.py.
 */
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
// apply_theme.js vem da skill pptx; o caminho muda conforme o ambiente
const PPTX_SKILL = process.env.PPTX_SKILL_DIR || "/mnt/skills/public/pptx";
const { applyTheme } = require(path.join(PPTX_SKILL, "scripts", "apply_theme.js"));

const ASSETS = path.join(__dirname, "..", "assets");
const BG = (n) => path.join(ASSETS, "backgrounds", n);
const LOGO = (n) => path.join(ASSETS, "logo", n);
const LOGO_RATIO = 1737 / 325; // largura/altura do wordmark

// ---------- identidade ----------
const BRAND = {
  pink: "FF2572",
  orange: "FF8C4A",
  red: "FF0015",
  softPink: "F5618A",
  gridPink: "FAEAEA",
  gray: "99948F",
  text: "2B2B30",
  white: "FFFFFF",
  handle: "@she.devs",
};

const THEME = {
  name: "SheDevs",
  headFontFace: "Outfit",
  bodyFontFace: "Montserrat",
  colors: {
    dk1: BRAND.text,
    lt1: BRAND.white,
    dk2: BRAND.gray,
    lt2: BRAND.gridPink,
    accent1: BRAND.pink,
    accent2: BRAND.orange,
    accent3: BRAND.red,
    accent4: BRAND.softPink,
    accent5: "FF8745",
    accent6: BRAND.gray,
    hlink: BRAND.pink,
    folHlink: BRAND.softPink,
  },
};

const W = 13.333;
const H = 7.5;
const M = 0.7; // margem

const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 10, offset: 3, angle: 90 });

function createDeck({ title = "SheDev/s", author = "SheDev/s", subject = "" } = {}) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = title;
  pres.author = author;
  pres.subject = subject;
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const HEAD = "+mj-lt"; // fonte de títulos do tema (Outfit)

  // ---------- layouts ----------
  pres.defineSlideMaster({
    title: "SHE_COVER",
    background: { path: BG("bg_cover.png") },
    objects: [
      { image: { path: LOGO("logo_white.png"), x: M, y: 0.55, w: 2.8, h: 2.8 / LOGO_RATIO } },
      {
        placeholder: {
          options: { name: "title", type: "title", x: M, y: 2.2, w: 11.9, h: 2.2, fontSize: 60, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 },
          text: "",
        },
      },
      {
        placeholder: {
          options: { name: "body", type: "body", x: M, y: 4.6, w: 11.0, h: 1.0, fontSize: 22, color: C.background1, align: "left", valign: "top", margin: 0 },
          text: "",
        },
      },
      { text: { text: BRAND.handle, options: { x: M, y: 6.8, w: 4, h: 0.35, fontSize: 14, color: C.background1, margin: 0, isTextBox: true } } },
    ],
  });

  pres.defineSlideMaster({
    title: "SHE_SECTION",
    background: { path: BG("bg_section.png") },
    objects: [
      {
        placeholder: {
          options: { name: "title", type: "title", x: M, y: 2.7, w: 11.9, h: 1.9, fontSize: 54, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 },
          text: "",
        },
      },
      {
        placeholder: {
          options: { name: "body", type: "body", x: M, y: 4.75, w: 11.0, h: 0.9, fontSize: 20, color: C.background1, align: "left", valign: "top", margin: 0 },
          text: "",
        },
      },
      { text: { text: BRAND.handle, options: { x: M, y: 6.8, w: 4, h: 0.35, fontSize: 14, color: C.background1, margin: 0, isTextBox: true } } },
    ],
  });

  pres.defineSlideMaster({
    title: "SHE_CONTENT",
    background: { path: BG("bg_light.png") },
    objects: [
      {
        placeholder: {
          options: { name: "title", type: "title", x: M, y: 0.5, w: 11.9, h: 1.1, fontSize: 38, bold: true, color: C.accent1, align: "left", valign: "middle", margin: 0 },
          text: "",
        },
      },
      { text: { text: BRAND.handle, options: { x: M, y: 6.95, w: 3, h: 0.3, fontSize: 12, color: C.text1, transparency: 35, margin: 0, isTextBox: true } } },
      { image: { path: LOGO("logo_color.png"), x: W - M - 1.9, y: 6.93, w: 1.9, h: 1.9 / LOGO_RATIO } },
    ],
    slideNumber: { x: W - M - 3.4, y: 6.95, w: 0.8, h: 0.3, fontSize: 12, color: BRAND.text, align: "right" },
  });

  // ---------- helpers de composição ----------
  const notes = (slide, text) => text && slide.addNotes(text);

  const card = (slide, x, y, w, h, name) =>
    slide.addShape(pres.ShapeType.roundRect, {
      x, y, w, h, rectRadius: 0.15,
      fill: { color: C.background1 }, line: { color: C.background2, width: 1 },
      shadow: shadow(), objectName: name || "Cartão",
    });

  const api = {
    pres,
    C,
    BRAND,

    cover({ title, subtitle = "", notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_COVER" });
      s.addText(title, { placeholder: "title" });
      if (subtitle) s.addText(subtitle, { placeholder: "body" });
      notes(s, n);
      return s;
    },

    section({ number, title, subtitle = "", notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_SECTION" });
      if (number !== undefined) {
        s.addText(String(number).padStart(2, "0"), {
          x: M, y: 1.5, w: 3, h: 1.2, fontFace: HEAD, fontSize: 72, bold: true,
          color: C.background1, transparency: 25, margin: 0, isTextBox: true, objectName: "Número da seção",
        });
      }
      s.addText(title, { placeholder: "title" });
      if (subtitle) s.addText(subtitle, { placeholder: "body" });
      notes(s, n);
      return s;
    },

    /** título + bullets; `image` (caminho) opcional à direita; sem imagem os bullets ocupam a largura toda. */
    content({ title, bullets = [], image = null, notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_CONTENT" });
      s.addText(title, { placeholder: "title" });
      const top = 1.9;
      const ch = image ? 4.7 : Math.min(4.7, 0.8 + bullets.length * 0.75);
      const textW = image ? 6.4 : W - 2 * M;
      card(s, M, top, textW, ch, "Cartão de texto");
      const runs = bullets.map((b, i) => ({
        text: b,
        options: { bullet: { indent: 24 }, breakLine: i < bullets.length - 1, paraSpaceAfter: 16 },
      }));
      s.addText(runs, {
        x: M + 0.4, y: top + 0.3, w: textW - 0.8, h: ch - 0.6,
        fontSize: 24, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Lista",
      });
      if (image) {
        const ix = M + textW + 0.4;
        s.addImage({
          path: image, x: ix, y: top, w: W - M - ix, h: ch,
          sizing: { type: "contain", w: W - M - ix, h: ch }, objectName: "Imagem",
        });
      }
      notes(s, n);
      return s;
    },

    /** 2 a 4 passos numerados, em cartões lado a lado. steps: [{ title, text }] */
    steps({ title, steps = [], notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_CONTENT" });
      s.addText(title, { placeholder: "title" });
      const count = Math.min(Math.max(steps.length, 1), 4);
      const gap = 0.35;
      const cw = (W - 2 * M - gap * (count - 1)) / count;
      const top = 1.95;
      const ch = count >= 4 ? 4.4 : 3.8;
      steps.slice(0, count).forEach((st, i) => {
        const x = M + i * (cw + gap);
        card(s, x, top, cw, ch, `Cartão passo ${i + 1}`);
        s.addShape(pres.ShapeType.ellipse, {
          x: x + 0.35, y: top + 0.35, w: 0.8, h: 0.8,
          fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 }, objectName: `Círculo ${i + 1}`,
        });
        s.addText(String(i + 1), {
          x: x + 0.35, y: top + 0.35, w: 0.8, h: 0.8, align: "center", valign: "middle",
          fontFace: HEAD, fontSize: 28, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: `Número ${i + 1}`,
        });
        s.addText(st.title, {
          x: x + 0.3, y: top + 1.4, w: cw - 0.6, h: 0.9, fontFace: HEAD, fontSize: count >= 4 ? 20 : 22, bold: true,
          color: C.accent1, valign: "top", margin: 0, isTextBox: true, objectName: `Título passo ${i + 1}`,
        });
        s.addText(st.text || "", {
          x: x + 0.3, y: top + 2.35, w: cw - 0.6, h: ch - 2.7, fontSize: 18, color: C.text1,
          valign: "top", margin: 0, isTextBox: true, objectName: `Texto passo ${i + 1}`,
        });
      });
      notes(s, n);
      return s;
    },

    /** grade de atalhos (até 8). items: [{ keys, action }] */
    shortcuts({ title, items = [], notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_CONTENT" });
      s.addText(title, { placeholder: "title" });
      const list = items.slice(0, 8);
      const cols = 2;
      const rows = Math.ceil(list.length / cols);
      const gap = 0.3;
      const cw = (W - 2 * M - gap) / cols;
      const top = 1.95;
      const rh = Math.min(1.0, (4.7 - gap * (rows - 1)) / rows);
      list.forEach((it, i) => {
        const x = M + (i % cols) * (cw + gap);
        const y = top + Math.floor(i / cols) * (rh + gap);
        card(s, x, y, cw, rh, `Cartão atalho ${i + 1}`);
        s.addShape(pres.ShapeType.roundRect, {
          x: x + 0.3, y: y + (rh - 0.6) / 2, w: 2.2, h: 0.6, rectRadius: 0.12,
          fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 }, objectName: `Tecla ${i + 1}`,
        });
        s.addText(it.keys, {
          x: x + 0.3, y: y + (rh - 0.6) / 2, w: 2.2, h: 0.6, align: "center", valign: "middle",
          fontFace: HEAD, fontSize: 18, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: `Texto tecla ${i + 1}`,
        });
        s.addText(it.action, {
          x: x + 2.8, y, w: cw - 3.1, h: rh, valign: "middle", fontSize: 16, color: C.text1,
          margin: 0, isTextBox: true, objectName: `Ação ${i + 1}`,
        });
      });
      notes(s, n);
      return s;
    },

    /** atividade prática: tarefa + tempo + checklist */
    exercise({ title = "Mão na massa", minutes, task, checklist = [], notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_CONTENT" });
      s.addText(title, { placeholder: "title" });
      const top = 1.9;
      const ch = Math.min(4.7, 1.6 + checklist.length * 0.62 + 0.35);
      card(s, M, top, W - 2 * M, ch, "Cartão da atividade");
      if (minutes) {
        s.addShape(pres.ShapeType.roundRect, {
          x: W - M - 2.5, y: top + 0.35, w: 2.1, h: 0.65, rectRadius: 0.3,
          fill: { color: C.accent2 }, line: { color: C.accent2, width: 0 }, objectName: "Etiqueta de tempo",
        });
        s.addText(`${minutes} min`, {
          x: W - M - 2.5, y: top + 0.35, w: 2.1, h: 0.65, align: "center", valign: "middle",
          fontFace: HEAD, fontSize: 20, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: "Tempo",
        });
      }
      s.addText(task, {
        x: M + 0.5, y: top + 0.35, w: W - 2 * M - 3.4, h: 1.2, fontFace: HEAD, fontSize: 24, bold: true,
        color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Tarefa",
      });
      if (checklist.length) {
        const runs = checklist.map((c, i) => ({
          text: c, options: { bullet: { indent: 24 }, breakLine: i < checklist.length - 1, paraSpaceAfter: 14 },
        }));
        s.addText(runs, {
          x: M + 0.5, y: top + 1.6, w: W - 2 * M - 1.0, h: ch - 1.9, fontSize: 22, color: C.text1,
          valign: "top", margin: 0, isTextBox: true, objectName: "Checklist",
        });
      }
      notes(s, n);
      return s;
    },

    /** número ou frase de impacto: value grande em rosa + label abaixo. Ex.: { value: "1843", label: "..." } */
    highlight({ title, value, label = "", notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_CONTENT" });
      s.addText(title, { placeholder: "title" });
      card(s, M, 1.9, W - 2 * M, 4.4, "Cartão de destaque");
      s.addText(value, {
        x: M + 0.6, y: 2.3, w: W - 2 * M - 1.2, h: 2.0, fontFace: HEAD, fontSize: 96, bold: true,
        color: C.accent1, valign: "bottom", margin: 0, isTextBox: true, objectName: "Destaque",
      });
      if (label) s.addText(label, {
        x: M + 0.6, y: 4.5, w: W - 2 * M - 1.2, h: 1.4, fontSize: 24, color: C.text1,
        valign: "top", margin: 0, isTextBox: true, objectName: "Legenda do destaque",
      });
      notes(s, n);
      return s;
    },

    closing({ title = "Obrigada!", subtitle = "", contacts = [], notes: n } = {}) {
      const s = pres.addSlide({ masterName: "SHE_COVER" });
      s.addText(title, { placeholder: "title" });
      const sub = [subtitle, ...contacts].filter(Boolean).join("\n");
      if (sub) s.addText(sub, { placeholder: "body" });
      notes(s, n);
      return s;
    },

    async save(fileName) {
      const out = path.resolve(fileName);
      await pres.writeFile({ fileName: out });
      await applyTheme(out, THEME);
      return out;
    },
  };
  return api;
}

module.exports = { createDeck, THEME, BRAND };
