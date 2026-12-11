---
name: shedevs-slides
description: Cria apresentações PowerPoint (.pptx) com a identidade visual do projeto de extensão SheDev/s (IFPB) — degradê vermelho/rosa→laranja, grade de caderno, logo "SheDev/s", fontes Outfit e Montserrat. Use SEMPRE que a usuária pedir slides, apresentação, deck, minicurso, aula, oficina, palestra ou material de hackathon do SheDev/s, mesmo que não cite "identidade visual" ou "SheDev/s" explicitamente, e também quando pedir para padronizar, refazer ou ajustar slides já existentes nesse estilo. Para posts do Instagram use shedevs-posts; para vídeos, shedevs-motion.
metadata:
  author: Jhennifer Kelly Nicolau da Cunha
  project: SheDev/s (IFPB) - 2026
---

# Slides SheDev/s

Gera `.pptx` padronizados com a identidade do SheDev/s. O visual já está resolvido por um módulo pronto (`scripts/shedevs.js`); seu trabalho é organizar o **conteúdo** e escolher o layout certo para cada slide.

## Fluxo de trabalho (siga nesta ordem)

1. **Perguntas de alinhamento, antes de criar.** Use a ferramenta de perguntas de múltipla escolha se existir (`AskUserQuestion` ou similar); se não, pergunte numa única mensagem curta. Não pergunte o que o pedido já respondeu; no máximo 4 perguntas de uma vez:
   - **Assunto e tipo**: tema do deck e se é minicurso, oficina, palestra, aula ou abertura de evento.
   - **Público e nível**: iniciantes, quem já programa, professores, comunidade externa.
   - **Duração e tamanho**: quanto tempo de apresentação (isso define o número de slides, ~1,5 a 2 min por slide de teoria) e quanto de prática/exercícios.
   - **Material e informações**: tópicos obrigatórios, prints da ferramenta para usar, contatos e evento para capa e encerramento. Nunca invente datas, nomes ou locais; se faltar, pergunte ou use um marcador visível como `[DATA]`.
   Se a usuária disser "decide você", siga com o mais razoável e diga em uma linha o que assumiu.
2. **Monte o deck** (seções abaixo) e faça o QA obrigatório.
3. **Mostre e pergunte se quer mudar algo.** Envie o `.pptx` com as imagens de prévia dos slides e pergunte, de preferência com opções: mudar texto de algum slide, incluir/remover/reordenar slides, trocar layout de um slide, ajustar a quantidade de exercícios, ou "está tudo certo". Aplique, gere de novo, mostre e pergunte outra vez até a usuária aprovar. Cores, fontes e logo não mudam (são a identidade); se ela pedir, explique em uma frase e ofereça alternativa dentro da paleta.

## Antes de começar

1. Leia o `SKILL.md` da skill pptx (regras de pptxgenjs, QA e validação). Esta skill estende aquela, não a substitui. O módulo usa o `apply_theme.js` dessa skill: se ela não estiver em `/mnt/skills/public/pptx`, defina `PPTX_SKILL_DIR` com a pasta dela antes de rodar o script.
2. Leia `references/identidade.md` se precisar de cores, fontes ou regras de tom.
3. Confirme que os fundos e o logo existem em `assets/backgrounds/` e `assets/logo/`. Se faltarem, gere:
   `python scripts/make_backgrounds.py` e `python scripts/make_logo.py`
4. Para o QA visual, as fontes Outfit e Montserrat precisam estar instaladas. A Outfit vem em `assets/fonts/` (copie para `~/.fonts` e rode `fc-cache -f`). Sem ela, o preview usa uma fonte substituta e a largura do texto pode enganar.

## Como montar um deck

Escreva um script Node que importe o módulo e chame os layouts na ordem dos slides:

```js
const she = require("<pasta desta skill>/scripts/shedevs.js");
(async () => {
  const d = she.createDeck({ title: "Introdução à programação" });
  d.cover({ title: "Introdução à programação", subtitle: "Minicurso • Hackathon SheDev/s" });
  d.section({ number: 1, title: "Primeiros passos", subtitle: "Para que serve e como começar" });
  d.content({ title: "Por que aprender a programar?", bullets: ["...", "..."], image: "/caminho/print.png" /* opcional */, notes: "fala da apresentadora" });
  d.steps({ title: "Do zero ao protótipo", steps: [{ title: "Wireframe", text: "..." }] });   // 2 a 4 passos
  d.shortcuts({ title: "Atalhos essenciais", items: [{ keys: "Shift + A", action: "Auto Layout" }] }); // até 8
  d.exercise({ minutes: 10, task: "Crie a tela de login", checklist: ["...", "..."] });
  d.highlight({ title: "O primeiro algoritmo", value: "1843", label: "Ano das notas de Ada Lovelace" });
  d.closing({ title: "Obrigada!", subtitle: "Bom hackathon!" });   // @she.devs já vem no rodapé
  await d.save("/mnt/user-data/outputs/deck.pptx");   // grava o arquivo e aplica o tema
})();
```

| Layout | Quando usar |
|---|---|
| `cover` | Primeiro slide: título do curso e subtítulo/evento |
| `section` | Abre cada bloco do curso (numerado) |
| `content` | Explicação com 3 a 5 bullets curtos; com `image` vira texto + print à direita |
| `steps` | Processo em 2 a 4 etapas (use frases curtas; com 4 passos o texto fica em 16pt) |
| `shortcuts` | Atalhos de teclado ou comandos (até 8) |
| `exercise` | Atividade prática com tempo e checklist |
| `highlight` | Número, data ou frase de impacto (`value` grande + `label` curta) |
| `closing` | Último slide: agradecimento e contatos |

Se o conteúdo não couber em nenhum layout, componha o slide sobre o layout `SHE_CONTENT` (`d.pres.addSlide({ masterName: "SHE_CONTENT" })`, título via `placeholder: "title"`) mantendo as cores do tema (`d.C.accent1` etc.) e os cartões brancos com sombra suave.

## Regras de conteúdo (didática de curso rápido)

- **Uma ideia por slide**, 3 a 5 bullets de até ~10 palavras. Quem apresenta fala o resto (use `notes`).
- Em **minicurso e oficina**, cerca de **70% prática**: um `exercise` a cada 2 ou 3 slides de teoria. Em **palestra ou abertura de evento**, no máximo 1 ou 2 dinâmicas curtas.
- Evite mais de 2 slides `content` seguidos; alterne com `steps`, `highlight` ou `exercise`.
- No `closing`, não repita `@she.devs` em `contacts` (já está no rodapé); use para e-mail, site ou outros perfis.
- Prefira **prints reais da ferramenta** (`image`) a texto descrevendo a interface.
- Títulos curtos, sem ponto final; português do Brasil; tom acolhedor e direto, no feminino quando se dirigir ao grupo ("bem-vindas", "obrigada").
- Estrutura sugerida: capa → o que vamos fazer hoje → blocos (`section` + conteúdo + `steps`/`shortcuts` + `exercise`) → resumo → `closing`.
- Tamanho: cerca de 1,5 a 2 minutos por slide de teoria.

## Regras visuais (não quebre)

- Cores só da paleta (`references/identidade.md`); rosa `FF2572` para títulos e destaques, laranja `FF8C4A` só como acento (barra do logo, etiqueta de tempo).
- Fundo claro com grade para conteúdo; degradê para capa, seções e encerramento. Não crie fundos novos.
- Logo sempre como o wordmark da skill (`assets/logo`); nunca redesenhe nem estique. Rodapé: `@she.devs` à esquerda e logo à direita (já vem no layout).
- Texto de corpo ≥ 16pt (14pt é o piso). Sem texto sobre o degradê abaixo de 14pt. Não centralize parágrafos.
- Sem linhas de destaque sob títulos nem barras decorativas extras.

## QA obrigatório

Os caminhos abaixo são da skill pptx (`/mnt/skills/public/pptx` ou a pasta em `PPTX_SKILL_DIR`).

1. `python <skill pptx>/scripts/office/validate.py deck.pptx`
2. Renderize (`soffice.py ... --convert-to pdf`, `pdftoppm -jpeg -r 110`) e olhe **todos** os slides: texto cortado, palavra quebrada no meio, cartões vazios demais, contraste.
3. `python <skill pptx>/scripts/slide_text.py deck.pptx` para conferir erros de digitação.

## Avisos para a usuária

- Quem for abrir o arquivo precisa ter **Outfit** e **Montserrat** instaladas (Google Fonts), senão o PowerPoint troca a fonte. As TTFs da Outfit estão em `assets/fonts/`. Diga isso ao entregar o deck.
- O logo é um wordmark recriado com a fonte (não o arquivo oficial). Se o projeto fornecer o logo oficial, substitua os PNGs em `assets/logo/` mantendo os nomes e atualize `LOGO_RATIO` em `scripts/shedevs.js`.
- A logo do IFPB aparece nas peças do projeto, mas não está nesta skill; adicione manualmente se for exigida.

## Arquivos

- `scripts/shedevs.js` — tema, layouts e helpers (fonte da verdade do visual)
- `scripts/make_backgrounds.py`, `scripts/make_logo.py` — regeneram fundos e logo
- `assets/backgrounds/`, `assets/logo/`, `assets/fonts/` — recursos usados pelos layouts
- `references/identidade.md` — paleta, fontes e padrões visuais

## Autoria

Skill criada por **Jhennifer Kelly Nicolau da Cunha** para o projeto de extensão SheDev/s (IFPB) no ano de 2026.
Este crédito vale só para o repositório e os arquivos da skill: **não inclua o nome da autora nos posts, vídeos ou slides gerados**.
