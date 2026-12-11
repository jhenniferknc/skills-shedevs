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

#### No Claude pelo navegador (claude.ai)

As skills funcionam em todos os planos, inclusive no gratuito. Cada pessoa instala na própria conta.

1. **Ative a execução de código** (só na primeira vez): em **Settings > Capabilities**, ligue **Code execution and file creation** (no layout novo aparece como **Create and edit files**). Sem isso, as skills não rodam.
2. **Gere o `.zip` de cada skill.** O zip precisa ter a pasta da skill dentro, com o `SKILL.md` nela (`shedevs-posts/SKILL.md`, e não o `SKILL.md` solto na raiz do zip).
   - **Linux/Mac (terminal):** na pasta do repositório, rode
     ```bash
     zip -r shedevs-posts.zip shedevs-posts
     zip -r shedevs-motion.zip shedevs-motion
     zip -r shedevs-slides.zip shedevs-slides
     ```
   - **Windows:** clique com o botão direito na pasta da skill e escolha **Compactar para arquivo ZIP**.
   - Não use o **Code > Download ZIP** do GitHub para enviar direto: esse zip traz o repositório inteiro e o Claude não reconhece como skill. Baixe, extraia e compacte cada pasta separadamente.
3. **Envie para o Claude:** vá em **Customize > Skills**, clique em **+**, depois em **+ Create skill** e em **Upload a skill**, e escolha o `.zip`. Repita para as três skills.
4. **Confira se estão ligadas:** as três aparecem na lista de **Customize > Skills**, cada uma com um botão para ligar e desligar.
5. **Abra uma conversa nova** e faça o pedido (veja o passo 2). Não precisa chamar a skill pelo nome: o Claude escolhe sozinho pelo assunto do pedido.

> **Plano gratuito:** gerar vídeo e slides consome bastante do limite de mensagens. Mande o pedido o mais completo possível (veja o passo 2) para gastar menos rodadas de perguntas e ajustes.

#### No Claude Code

Copie a pasta da skill para `.claude/skills/` do projeto ou para `~/.claude/skills/`.

#### Atualizar uma skill

Quando o repositório mudar, gere o `.zip` de novo, apague a versão antiga em **Customize > Skills** e envie a nova.

#### Sem instalar (para testar)

Também dá para usar sem instalar: anexe o `.zip` da skill numa conversa e peça, por exemplo, "Extraia esse zip, leia o `SKILL.md` e siga as instruções para criar…". Funciona, mas o zip precisa ser anexado em cada conversa nova e gasta mais do limite de uso. Para usar com frequência, instale a skill.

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

Para usar pelo claude.ai não é preciso instalar nada. Os requisitos abaixo valem para rodar os scripts no seu computador ou no Claude Code:

- `shedevs-posts`: Python 3 com Pillow e NumPy.
- `shedevs-motion`: Python 3 com Pillow e NumPy, e `ffmpeg`.
- `shedevs-slides`: Node.js com `pptxgenjs`, Python 3 com Pillow, e a skill `pptx` do Claude (o `shedevs.js` usa o caminho `/mnt/skills/public/pptx/`).

## Observações

- As fontes **Outfit** e **Montserrat** estão sob a licença SIL Open Font License (arquivos `OFL-*.txt` em `assets/fonts/`).
- O wordmark "SheDev/s" é recriado com a fonte, não é o arquivo oficial do logo.
- A `shedevs-posts` usa uma cópia do motor visual da `shedevs-motion` (`scripts/shedevs_motion.py`). Se o motor mudar, copie a versão nova para `shedevs-posts/scripts/` para os posts continuarem iguais aos vídeos.
- Instagram: no máximo 5 hashtags por post e até 20 slides por carrossel. O script da `shedevs-posts` avisa quando a legenda passa desses limites.

## Autoria

Criadas por **Jhennifer Kelly Nicolau da Cunha** para o projeto SheDev/s do IFPB Campus Esperança.

---

🖤 **Obrigada por visitar este repositório!**