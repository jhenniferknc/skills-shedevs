---
name: shedevs-motion
description: Cria vídeos curtos animados (MP4) com a identidade visual do projeto de extensão SheDev/s (IFPB) — degradê vermelho/rosa→laranja, grade de caderno, wordmark "SheDev/s", fontes Outfit e Montserrat. Use SEMPRE que a usuária pedir vídeo, motion, animação, reels, story animado, vinheta, abertura/encerramento animado, divulgação de evento ou post animado do SheDev/s (hackathon, minicurso, oficina, palestra, datas comemorativas), mesmo sem citar "identidade visual". Para slides .pptx, use a skill shedevs-slides; para post estático ou carrossel do feed, shedevs-posts.
metadata:
  author: Jhennifer Kelly Nicolau da Cunha
  project: SheDev/s (IFPB) - 2026
---

# Motion SheDev/s

Gera `.mp4` animados com a identidade do SheDev/s. Todo o visual e as animações já estão resolvidos em `scripts/shedevs_motion.py`; seu trabalho é escrever o **roteiro** (um JSON com as cenas) e conferir o resultado.

## Fluxo de trabalho (siga nesta ordem)

1. **Perguntas de alinhamento, antes de criar.** Use a ferramenta de perguntas de múltipla escolha se existir (`AskUserQuestion` ou similar); se não, pergunte numa única mensagem curta. Não pergunte o que o pedido já respondeu; no máximo 4 perguntas de uma vez:
   - **Assunto e objetivo**: sobre o que é o vídeo e o que a pessoa deve fazer depois (se inscrever, salvar, seguir, aprender um passo).
   - **Destino e duração**: Reels/Story (9:16), feed (4:5), quadrado ou telão/YouTube (16:9); vídeo curto de divulgação (10 a 20 s) ou tutorial/resumo (até ~45 s).
   - **Informações obrigatórias**: data, horário, local, link, nomes. Nunca invente; se faltar, pergunte ou use um marcador visível como `[DATA]`.
   - **Mídia**: fotos, gravações de tela (para `clip`) ou trilha/narração que ela queira usar.
   Se a usuária disser "decide você", siga com o mais razoável e diga em uma linha o que assumiu.
2. **Prévia antes do vídeo.** Escreva o roteiro, rode com `--stills`, faça o QA e mostre a `folha_de_contato.jpg` com a lista de cenas (texto de cada uma). Pergunte se quer mudar algo antes de renderizar o MP4: texto de uma cena, ordem, incluir/remover cena, duração, formato, ou "pode gerar o vídeo". Se a usuária pedir para ver direto o vídeo, gere o MP4 e mostre a folha de contato junto.
3. **Renderize, entregue e pergunte de novo.** Depois de enviar o MP4, pergunte se quer ajustar algo (texto, tempo de alguma cena, transição, trilha). Aplique, renderize de novo e repita até a usuária aprovar. Cores, fontes, logo e o estilo das animações não mudam (são a identidade); se ela pedir, explique em uma frase e ofereça alternativa dentro da paleta.

## Antes de começar

1. Leia `references/identidade.md` se precisar de cores, tom ou do padrão de movimento.
2. Requisitos: Python 3 com Pillow e NumPy, e `ffmpeg`. As fontes vêm em `assets/fonts` — não precisa instalar nada.
3. Escolha o formato pelo destino:

| `format` | Tamanho | Uso |
|---|---|---|
| `story` (padrão) | 1080×1920 | Reels e Stories (respeita as faixas que a interface do Instagram cobre) |
| `feed` | 1080×1350 | Post 4:5 no feed |
| `square` | 1080×1080 | Post quadrado |
| `wide` | 1920×1080 | Abertura de apresentação, telão, YouTube |

No `story`, a faixa vazia acima do topo (230 px) e abaixo do rodapé (300 px) é a área que a interface do Instagram cobre: é intencional, não preencha. Nesse formato as cenas de conteúdo (`bullets`, `steps`) já saem 20% maiores.

## Como montar um vídeo

Escreva o roteiro e rode o script (caminhos de imagem e áudio podem ser relativos ao JSON):

```json
{
  "format": "story",
  "transition": "wipe",
  "audio": "trilha.mp3",
  "scenes": [
    { "type": "logo", "tagline": "Mulheres na tecnologia • IFPB" },
    { "type": "event", "kicker": "Inscrições abertas", "title": "Hackathon SheDev/s 2027",
      "date": "12 de março", "time": "8h às 18h", "place": "IFPB Campus Esperança", "cta": "Link na bio" },
    { "type": "closing", "title": "Te esperamos!", "subtitle": "Link na bio" }
  ]
}
```

```bash
python <pasta desta skill>/scripts/shedevs_motion.py roteiro.json --stills quadros/   # conferência rápida (<1 s)
python <pasta desta skill>/scripts/shedevs_motion.py roteiro.json /mnt/user-data/outputs/video.mp4
```

Exemplo completo com todas as cenas: `assets/exemplos/roteiro-story.json`.

| Cena (`type`) | Campos | Fundo | Quando usar |
|---|---|---|---|
| `logo` | `tagline?` | degradê | Vinheta de abertura: o wordmark se monta (~3 s) |
| `cover` | `title`, `subtitle?` | degradê | Título do vídeo/curso/evento |
| `section` | `number?`, `title`, `subtitle?` | degradê rosa | Abre um bloco (número grande translúcido) |
| `headline` | `kicker?`, `lead?`, `title`, `image?`, `title_size?` | grade clara | Mensagem de impacto no estilo dos posts ("muito\nobri\ngada!"); `image` = ilustração PNG transparente |
| `bullets` | `title`, `items` (até 5) | grade clara | Lista curta; cartões entram um a um |
| `steps` | `title`, `steps: [{title, text?}]` (2 a 4) | grade clara | Processo numerado |
| `event` | `kicker?`, `title`, `date?`, `time?`, `place?`, `info[]?`, `cta?` | degradê | Divulgação: pílulas brancas com data, hora e local |
| `photo` | `image`, `caption?` | grade clara | Registro de atividade: foto com zoom lento e legenda |
| `closing` | `title?`, `subtitle?`, `contacts[]?` | degradê | Encerramento com o wordmark se montando no canto |
| `compare` | `title?`, `left {title, items}`, `right {title, items}` | grade clara | Faça × Evite: dois cartões (check rosa e X escuro) |
| `demo` | `action`, `kicker?`, `title`, `keys[]?`, `note?` | grade clara | Tutorial: texto à esquerda + janela ilustrada de ferramenta de design animada. `action`: `new` (digita figma.new e passa pela tela de login; `"options": {"login": false}` pula o login), `frame` (tecla F, preset Celular), `shapes` (R + T = botão), `prototype` (liga duas telas e dá play; padrão pelo painel: + em Interações → Navegar para → tela; `"options": {"method": "drag"}` mostra o + arrastado da borda), `share` (convite e cursores da equipe), `screen` (tela de exemplo bonita se montando por partes), `kit` (copia um componente de um kit da Comunidade com Ctrl+C e cola na tela com Ctrl+V; `"options": {"component": "button"}` copia um botão para a tela de login). A interface ilustrada usa os rótulos do Figma em português (Protótipo, Compartilhar); `"options": {"ui": "en"}` troca para inglês |
| `clip` | `video`, `kicker?`, `title`, `keys[]?`, `note?` | grade clara | Igual a `demo`, mas toca uma gravação de tela real (.mp4) na janela; se o clipe acabar antes, congela no último quadro |

Toda cena aceita `duration` (segundos) para sobrescrever o tempo automático. `transition`: `wipe` (cortina em degradê, padrão) ou `cut`. `audio` é opcional: o script corta no fim do vídeo e faz fade-out de 1,5 s.

Use `\n` no `title` para escolher onde a linha quebra (é o que dá o efeito "palavra de impacto quebrada em linhas"), sempre entre palavras, nunca no meio de uma. Títulos longos encolhem sozinhos até caber; se aparecer `aviso: texto não coube`, encurte o texto.

## Vídeo tutorial (estilo reels educativo)

Exemplo completo: `assets/exemplos/roteiro-figma.json` (tutorial de uma ferramenta de design, 16:9, 17 cenas). Em `bullets`, um item que começa com ❌ ou ✅ ganha um ícone desenhado no lugar do ponto.

- Gancho nos 3 primeiros segundos (`cover` com pergunta), depois 3 a 5 passos `demo`, um `bullets` de resumo e `closing` com a chamada (salvar, seguir @she.devs, comentar).
- No máximo 12 palavras na tela por cena; todo termo técnico vem com um exemplo na mesma cena (`note`).
- Entregue junto um roteiro com uma linha por cena: tempo, texto na tela, narração e o que aparece. Para cada `demo`, diga exatamente o que gravar na tela para trocar por `clip` (ação a ação, 5–6 s, 1920×1080).
- Narração: ~2,7 palavras por segundo. Calcule as falas pelo `duration` de cada cena. Para pôr a voz gravada, use `"audio"` no roteiro.

## Regras de roteiro

- **Uma ideia por cena.** Textos curtos: título com até ~6 palavras, bullets com até ~8.
- Tempo de leitura: deixe o automático; só aumente `duration` se a cena tiver muito texto. Reels de divulgação ficam bem com **10 a 20 s** (3 a 5 cenas); resumo de minicurso, até ~45 s.
- Estrutura típica de divulgação: `logo` → `event` (ou `headline`) → `closing`. Para conteúdo: `cover` → `section` → `bullets`/`steps` → `closing`.
- Português do Brasil, tom acolhedor e direto, no feminino ao se dirigir ao grupo ("bem-vindas", "obrigada"). Títulos sem ponto final (exceto exclamações como "Obrigada!").
- Não use texto em cima de foto; a legenda vai abaixo (cena `photo`).
- Não use imagens de terceiros com direitos (personagens, capas, logos de outras marcas) nem fotos de pessoas sem autorização do projeto.

## Regras visuais (não quebre)

- Cores só da paleta (`references/identidade.md`); rosa `FF2572` em títulos sobre fundo claro; laranja só como acento (barra do logo).
- Não crie fundos, fontes ou animações novas fora do script; se faltar um layout, adicione uma função `sc_*` em `scripts/shedevs_motion.py` seguindo as existentes (mesmos tamanhos, `El`/`Stack`, entradas de até ~0,7 s) e registre em `SCENES`.
- O wordmark é desenhado com a fonte Outfit Bold pelo próprio script; nunca o redesenhe ou estique.
- No `closing`, não repita `@she.devs` em `contacts` (já está no rodapé).
- A skill shedevs-posts usa uma cópia deste motor: ao alterar `scripts/shedevs_motion.py`, copie o arquivo para `shedevs-posts/scripts/` para posts e vídeos continuarem iguais.

## QA obrigatório

1. Rode com `--stills` e **olhe** `folha_de_contato.jpg` e cada `cena_NN.jpg` em tamanho real: texto cortado, palavra quebrada no meio, área vazia demais, contraste, conteúdo dentro das faixas seguras.
2. Só então renderize o MP4 (uma vez). Confira 2 ou 3 quadros do vídeo no meio das animações: `ffmpeg -ss 1.0 -i video.mp4 -frames:v 1 q.jpg`.
3. Para mudar só o texto de uma cena, edite o JSON e renderize de novo (é rápido: ~15 s para 45 s de vídeo).

## Avisos para a usuária

- O wordmark é recriado com a fonte (não é o arquivo oficial do logo). A logo do IFPB não está na skill; se for exigida, diga que ela pode ser adicionada à cena final.
- Música: só use trilhas que a usuária forneceu ou que sejam livres de direitos (ex.: biblioteca de áudio do Instagram/YouTube).

## Arquivos

- `scripts/shedevs_motion.py` — motor: identidade, cenas, animações e render (fonte da verdade)
- `assets/fonts/` — Outfit (Bold, SemiBold, Regular) e Montserrat variável (licença OFL)
- `assets/exemplos/roteiro-story.json` — roteiro de exemplo com as cenas básicas
- `assets/exemplos/roteiro-figma.json` — tutorial 16:9 com cenas `demo`
- `references/identidade.md` — paleta, fontes, padrões visuais e de movimento

## Autoria

Skill criada por **Jhennifer Kelly Nicolau da Cunha** para o projeto de extensão SheDev/s (IFPB) no ano de 2026.
Este crédito vale só para o repositório e os arquivos da skill: **não inclua o nome da autora nos posts, vídeos ou slides gerados**.
