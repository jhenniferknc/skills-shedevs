# SheDev/s Skills

Bem-vindo(a)! Este repositório contém três skills para o Claude que geram materiais com a identidade visual do **SheDev/s**, projeto de extensão do IFPB Campus Esperança.

| Skill | O que faz | Exemplo de pedido |
|---|---|---|
| [`shedevs-posts`](shedevs-posts/) | Cria posts para o feed do Instagram (PNG), imagem única ou carrossel, e escreve a legenda com hashtags e texto alternativo | "Faça um carrossel com dicas para o primeiro hackathon" |
| [`shedevs-motion`](shedevs-motion/) | Cria vídeos curtos animados (MP4): reels, stories, vinhetas, divulgação de eventos e tutoriais | "Faça um story animado divulgando a oficina de Git, dia 20, às 14h" |
| [`shedevs-slides`](shedevs-slides/) | Cria apresentações PowerPoint (.pptx): minicursos, oficinas e palestras | "Monte os slides do minicurso de introdução à programação, com 3 blocos e um exercício" |

Cada pasta traz um `SKILL.md` com as instruções, scripts e exemplos prontos em `assets/exemplos/` (posts em `shedevs-posts`, roteiros de vídeo em `shedevs-motion` e um deck em `shedevs-slides`).

## Exemplos

Os três materiais abaixo foram gerados a partir do mesmo tema, **Mulheres na computação**, um com cada skill.

### Slides (`shedevs-slides`)

Palestra de 12 slides com capa, seções numeradas, conteúdo, passo a passo, dinâmica com tempo e encerramento. Na capa, a data ficou como `[DATA]` porque não foi informada: a skill não inventa datas.

![Grade com os 12 slides da palestra Mulheres na computação: capa em degradê, agenda, seções 01 a 03, pioneiras da computação, mulheres no Brasil, por que a diversidade importa, desafios, dinâmica de 5 minutos, primeiros passos e slide de Obrigada!](docs/exemplos/slides-mulheres-na-computacao.jpg)

### Post em carrossel (`shedevs-posts`)

Carrossel de 6 slides no formato 4:5, com "arraste" na capa e chamada para comentar no final.

![Carrossel de 6 slides: capa "Elas programaram o mundo", "Você sabia? O primeiro algoritmo foi escrito por uma mulher", "Outras pioneiras", "Por que isso importa", "lugar de mulher é na computação!" e "Quem te inspira?"](docs/exemplos/posts-mulheres-na-computacao.jpg)

Legenda gerada junto:

> Antes de ser 'coisa de menino', programar foi trabalho de mulher 💡
> Do primeiro algoritmo, escrito por Ada Lovelace, ao software que levou a humanidade à Lua, com Margaret Hamilton, as mulheres sempre estiveram na história da computação.
> E elas continuam fazendo falta: times diversos criam tecnologia melhor, para mais gente.
> 👉 Qual mulher da tecnologia te inspira? Conta pra gente nos comentários e marca uma amiga!
> #SheDevs #MulheresNaTecnologia #MulheresNaComputacao #IFPB

### Vídeo (`shedevs-motion`)

Reels de 30 s em 9:16: vinheta com o logo, capa, lista animada de pioneiras, motivos, mensagem de impacto e chamada final. Clique na animação para abrir o vídeo em MP4.

<a href="docs/exemplos/motion-mulheres-na-computacao.mp4"><img src="docs/exemplos/motion-mulheres-na-computacao.gif" alt="Prévia animada do reels Mulheres na computação: o logo SheDev/s se monta, aparece o título Elas programaram o mundo, cartões com Ada Lovelace, Grace Hopper e Margaret Hamilton entram um a um, depois a frase lugar de mulher é na computação! e o encerramento Quem te inspira?" width="240"></a>

## Como usar

### 1. Instale a skill

- **claude.ai:** compacte a pasta da skill em `.zip` (com a pasta e o `SKILL.md` dentro, na raiz do zip) e envie em Configurações > Capabilities > Skills.
- **Claude Code:** copie a pasta da skill para `.claude/skills/` do projeto ou para `~/.claude/skills/`.

Instale as três para o Claude escolher sozinho a certa: cada skill indica as outras quando o pedido não é com ela (por exemplo, um pedido de vídeo feito à skill de posts vai para a `shedevs-motion`).

### 2. Peça o material

Não é preciso citar o nome da skill nem "identidade visual": basta pedir post, carrossel, legenda, vídeo, reels, story, slides ou apresentação do SheDev/s. Quanto mais informação o pedido tiver, menos perguntas o Claude vai fazer:

- **Assunto e objetivo:** sobre o que é e o que o público deve fazer (se inscrever, salvar, comparecer).
- **Formato:** imagem única ou carrossel, story ou feed, duração do vídeo ou da apresentação.
- **Informações obrigatórias:** data, horário, local, link e nomes.
- **Material:** fotos, prints ou gravações de tela que devem entrar (envie junto com o pedido).

Exemplo de pedido completo:

> Faça um carrossel de 5 slides divulgando a oficina de Git do SheDev/s: dia 20/03, às 14h, no laboratório 3 do IFPB Campus Esperança, inscrições pelo link na bio. Legenda animada, com emojis.

### 3. Responda às perguntas e revise

Todas as skills seguem o mesmo fluxo:

1. **Perguntas de alinhamento:** antes de criar, o Claude pergunta o que faltou no pedido (no máximo 4 perguntas). Ele nunca inventa data, local ou nome: se faltar, pergunta ou deixa um marcador visível como `[DATA]`. Se você responder "decide você", ele segue com o mais razoável e avisa o que assumiu.
2. **Primeira versão:** o Claude gera o material e confere o resultado (texto cortado, contraste, tamanho).
   - Posts: as imagens, uma prévia de todos os slides lado a lado e o `legenda.txt`.
   - Vídeo: primeiro uma prévia com uma imagem de cada cena; o MP4 só é gerado depois que você aprovar.
   - Slides: o `.pptx` com imagens de prévia.
3. **Ajustes:** o Claude pergunta se você quer mudar algo (texto, ordem, layout, formato, duração) e repete até você aprovar.

Cores, fontes e logo não mudam: são a identidade do projeto. Se você pedir uma mudança nisso, o Claude oferece uma alternativa dentro da paleta.

### Usando sem o Claude

Os scripts também rodam direto no terminal, a partir dos exemplos de cada pasta:

```bash
# post ou carrossel (gera PNGs, previa.jpg e legenda.txt)
python shedevs-posts/scripts/shedevs_post.py shedevs-posts/assets/exemplos/carrossel.json saida/

# vídeo: prévia rápida e depois o MP4
python shedevs-motion/scripts/shedevs_motion.py shedevs-motion/assets/exemplos/roteiro-story.json --stills quadros/
python shedevs-motion/scripts/shedevs_motion.py shedevs-motion/assets/exemplos/roteiro-story.json video.mp4
```

Para os slides, veja o exemplo em Node.js no `shedevs-slides/SKILL.md`.

## Requisitos

- `shedevs-posts`: Python 3 com Pillow e NumPy.
- `shedevs-motion`: Python 3 com Pillow e NumPy, e `ffmpeg`.
- `shedevs-slides`: Node.js com `pptxgenjs`, Python 3 com Pillow, e a skill `pptx` do Claude (o `shedevs.js` usa o caminho `/mnt/skills/public/pptx/`).

## Observações

- As fontes **Outfit** e **Montserrat** estão sob a licença SIL Open Font License (arquivos `OFL-*.txt` em `assets/fonts/`).
- O wordmark "SheDev/s" é recriado com a fonte, não é o arquivo oficial do logo.
- A `shedevs-posts` usa uma cópia do motor visual da `shedevs-motion` (`scripts/shedevs_motion.py`). Se o motor mudar, copie a versão nova para `shedevs-posts/scripts/` para os posts continuarem iguais

---

🖤 **Obrigada por visitar este repositório!**
