---
name: shedevs-posts
description: Cria posts estáticos do Instagram (imagem única ou carrossel, PNG) com a identidade visual do projeto de extensão SheDev/s (IFPB), com degradê vermelho/rosa→laranja, grade de caderno, wordmark "SheDev/s" e fontes Outfit e Montserrat, e escreve a legenda com hashtags e texto alternativo. Use SEMPRE que a usuária pedir post, carrossel, arte, card, publicação, legenda ou divulgação para o feed do SheDev/s (evento, hackathon, minicurso, dica, data comemorativa, registro de atividade), mesmo sem citar "identidade visual". Para vídeo/reels use shedevs-motion; para slides .pptx, shedevs-slides.
metadata:
  author: Jhennifer Kelly Nicolau da Cunha
  project: SheDev/s (IFPB) - 2026
---

# Posts SheDev/s

Gera posts para o feed do Instagram (PNG) e a legenda. O visual já está resolvido: `scripts/shedevs_post.py` usa o mesmo motor do motion (`scripts/shedevs_motion.py`, cópia do da skill shedevs-motion), então cada slide é o quadro final, já montado, da cena de mesmo nome. Seu trabalho é **alinhar o conteúdo com a usuária**, escrever o roteiro (JSON) e a legenda, conferir e ajustar.

## Fluxo de trabalho (siga nesta ordem)

### 1. Perguntas de alinhamento (antes de criar qualquer coisa)

Pergunte antes de montar o post. Use a ferramenta de perguntas de múltipla escolha se existir (`AskUserQuestion` ou similar); se não, pergunte em uma única mensagem curta. **Não pergunte o que o pedido já respondeu** e faça no máximo 4 perguntas de uma vez.

1. **Assunto e objetivo**: sobre o que é o post e o que a pessoa deve fazer depois de ver (se inscrever, salvar, comentar, comparecer, só se informar).
2. **Formato**: imagem única ou carrossel. Se for carrossel, quantos slides (sugira de 4 a 7; o máximo é 20). Sempre deixe a usuária escolher.
3. **Informações obrigatórias**: data, horário, local, link/“link na bio”, nomes de palestrantes, parceiros. Nunca invente data, local ou nome: se faltar, pergunte ou use um marcador visível como `[DATA]`.
4. **Imagens e legenda**: se há fotos ou ilustrações para usar (caminho do arquivo) e o tom da legenda (mais animado com emojis, ou mais informativo). Pergunte também se a usuária quer hashtags específicas.

Se a usuária disser "decide você" ou não puder responder, siga com o mais razoável e diga em uma linha o que você assumiu.

### 2. Montar e conferir

Escreva o roteiro e rode o script (caminhos de imagem podem ser relativos ao JSON):

```bash
python <pasta desta skill>/scripts/shedevs_post.py post.json /mnt/user-data/outputs/post/
```

Saída: `post.png` (1 slide) ou `post_01.png`, `post_02.png`… (carrossel), `previa.jpg` (todos lado a lado) e `legenda.txt` (legenda + hashtags + texto alternativo de cada imagem). Leva menos de 2 s.

**Olhe** `previa.jpg` e cada PNG em tamanho real antes de mostrar: texto cortado, palavra quebrada no meio, área vazia demais, contraste, `aviso:` no terminal (texto não coube, legenda longa, hashtags demais, slide sem `alt`). Corrija e rode de novo.

### 3. Mostrar e perguntar se quer mudar algo

Envie as imagens e a legenda à usuária (a legenda também no texto da resposta, pronta para copiar) e **pergunte se quer mudar algo**, de preferência com opções:

- Texto de algum slide ou da legenda
- Ordem, quantidade de slides ou trocar o tipo de layout de um slide
- Formato (4:5, 3:4, quadrado) ou imagem única ↔ carrossel
- Está tudo certo

Aplique os ajustes no JSON, renderize de novo, mostre e pergunte outra vez. Repita até a usuária aprovar. As cores, fontes e o logo não mudam (são a identidade); se ela pedir isso, explique em uma frase e ofereça uma alternativa dentro da paleta.

## Roteiro (JSON)

```json
{
  "format": "feed",
  "slides": [
    { "type": "cover", "title": "Dicas para o seu primeiro hackathon", "subtitle": "Salve para consultar no dia",
      "alt": "Capa em degradê: Dicas para o seu primeiro hackathon." },
    { "type": "steps", "title": "Organize o dia", "steps": [{ "title": "Entenda o desafio", "text": "Leia o tema com calma" }],
      "alt": "..." },
    { "type": "closing", "title": "Bora hackear?", "subtitle": "Inscrições pelo link na bio", "alt": "..." }
  ],
  "caption": "Primeiro hackathon? Salva esse post 📌\n\n...",
  "hashtags": ["#SheDevs", "#MulheresNaTecnologia", "#Hackathon", "#IFPB"]
}
```

Exemplos completos: `assets/exemplos/post-unico.json` (divulgação de evento) e `assets/exemplos/carrossel.json` (conteúdo em 5 slides).

| `format` | Tamanho | Uso |
|---|---|---|
| `feed` (padrão) | 1080×1350 (4:5) | Post e carrossel; o formato mais seguro |
| `portrait` | 1080×1440 (3:4) | Igual à grade do perfil; só funciona postando pelo app |
| `square` | 1080×1080 (1:1) | Quando a usuária pedir quadrado |
| `story` | 1080×1920 (9:16) | Story estático (respeita as faixas da interface) |

Todos os slides de um carrossel usam o mesmo formato (o Instagram exige). A grade do perfil corta as laterais de um post 4:5; as margens de 90 px já protegem o texto.

| Slide (`type`) | Campos | Fundo | Quando usar |
|---|---|---|---|
| `cover` | `title`, `subtitle?` | degradê | Capa do carrossel (gancho) ou post de título |
| `event` | `kicker?`, `title`, `date?`, `time?`, `place?`, `info[]?`, `cta?` | degradê | Divulgação: pílulas com data, hora e local |
| `headline` | `kicker?`, `lead?`, `title`, `image?`, `title_size?` | grade clara | Mensagem de impacto, datas comemorativas ("muito\nobri\ngada!") |
| `section` | `number?`, `title`, `subtitle?` | degradê rosa | Separador numerado em carrossel longo |
| `text` | `kicker?`, `title`, `body` (até ~50 palavras) | grade clara | Explicação curta em parágrafo ("Você sabia?") |
| `bullets` | `title`, `items` (até 5; ❌/✅ no início viram ícones) | grade clara | Lista curta |
| `steps` | `title`, `steps: [{title, text?}]` (2 a 4) | grade clara | Passo a passo |
| `compare` | `title?`, `left {title, items}`, `right {title, items}` | grade clara | Faça × Evite |
| `photo` | `image`, `caption?` | grade clara | Registro de atividade (legenda abaixo da foto) |
| `closing` | `title?`, `subtitle?`, `contacts[]?` | degradê | Último slide: chamada para ação |
| `logo` | `tagline?` | degradê | Slide só com a marca (raro) |

Todo slide aceita `alt` (texto alternativo). Em carrossel, o 1º slide ganha "arraste →" no rodapé (`"swipe_hint": false` desliga). Use `\n` no `title` para escolher a quebra de linha, sempre entre palavras, nunca no meio de uma (se a palavra não couber, o script reduz a fonte sozinho). No `closing`, não repita `@she.devs` em `contacts`: ele já está no rodapé.

## Regras de conteúdo

**Imagem única**: uma mensagem só. Evento → `event`; data comemorativa ou agradecimento → `headline`; registro → `photo`.

**Carrossel**:
- Slide 1 é o gancho: título que promete algo ("3 erros que…", "Como…", pergunta) e não entrega tudo. Slide final é a chamada (`closing`: salvar, comentar, se inscrever, seguir @she.devs).
- **Uma ideia por slide**, título até ~6 palavras, no máximo ~40 palavras por slide. Alterne layouts para o ritmo não cansar (não faça 5 `bullets` seguidos).
- Estrutura típica de conteúdo: `cover` → 3 a 5 slides (`text`/`bullets`/`steps`/`compare`) → `closing`. Divulgação longa: `event` → slides com programação, como participar → `closing`.

**Em geral**: português do Brasil, tom acolhedor e direto, no feminino ao se dirigir ao grupo ("bem-vindas", "inscritas"). Títulos sem ponto final (exceto exclamação). Nada de texto em cima de foto. Não use imagens de terceiros com direitos (personagens, logos de outras marcas) nem fotos de pessoas sem autorização do projeto.

## Legenda

Escreva no `caption` do JSON (o script monta `legenda.txt` e confere os limites):

- **1ª linha = gancho**, até ~125 caracteres (é o que aparece antes do "mais"). Não repita o título da arte palavra por palavra; complemente.
- Corpo curto em parágrafos de 1 a 3 linhas, com as informações práticas (data, local, como participar). Emojis com moderação, como marcadores (📅 📍 👉 💡), nunca no meio das palavras.
- Termine com **uma** chamada para ação clara (pergunta para comentar, "salva para depois", "link na bio", "marca uma amiga").
- **Hashtags: no máximo 5** (limite do Instagram), específicas e no fim, em `hashtags`. Base: `#SheDevs` e `#MulheresNaTecnologia`, mais 2 ou 3 do assunto (`#Hackathon`, `#IFPB`, `#UXDesign`…). Use maiúsculas no início de cada palavra (ajuda leitores de tela).
- Máximo de 2.200 caracteres; o ideal é bem menos (300 a 800).
- **Texto alternativo** (`alt`) em todo slide: descreva o que a imagem diz e mostra, incluindo todo o texto da arte, em 1 ou 2 frases.
- Ofereça 2 opções de 1ª linha quando o tom não estiver claro, para a usuária escolher.

## Regras visuais (não quebre)

- Cores só da paleta (`references/identidade.md`); rosa `FF2572` em títulos sobre fundo claro; laranja só como acento.
- Não crie fundos, fontes ou layouts fora dos scripts. Se faltar um layout, adicione uma função `sc_*` em `scripts/shedevs_post.py` usando as peças do motor (`M.content_title`, `M.card`, `M.shadowed`, `M.footer`) e registre em `SLIDES`.
- O wordmark é desenhado com a fonte Outfit Bold pelo script; nunca o redesenhe ou estique.
- `scripts/shedevs_motion.py` é cópia do motor da skill shedevs-motion: não altere aqui. Mude na skill shedevs-motion e copie a versão nova para cá, para os posts continuarem iguais aos vídeos.

## Avisos para a usuária

- O wordmark é recriado com a fonte (não é o arquivo oficial). A logo do IFPB não está na skill; se for exigida, avise que pode ser adicionada.
- O texto alternativo é colado no Instagram em Configurações avançadas → Acessibilidade → Escrever texto alternativo (por imagem).
- Formato 3:4 só sai sem corte quando postado pelo app; ferramentas de agendamento ainda cortam para 4:5.

## Arquivos

- `scripts/shedevs_post.py` — gera os PNGs, a prévia e a legenda (fonte da verdade dos posts)
- `scripts/shedevs_motion.py` — motor visual compartilhado com a skill shedevs-motion
- `assets/fonts/` — Outfit e Montserrat (licença OFL)
- `assets/exemplos/` — `post-unico.json` e `carrossel.json`
- `references/identidade.md` — paleta, fontes e padrões visuais

## Autoria

Skill criada por **Jhennifer Kelly Nicolau da Cunha** para o projeto de extensão SheDev/s (IFPB) no ano de 2026.
Este crédito vale só para o repositório e os arquivos da skill: **não inclua o nome da autora nos posts, vídeos ou slides gerados**.
