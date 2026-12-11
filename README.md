# SheDev/s Skills

Bem vindo(a)! Este repositório contém duas skills para o Claude que geram materiais com a identidade visual do **SheDev/s**, projeto de extensão do IFPB.

| Skill | O que faz | Exemplo de pedido |
|---|---|---|
| [`shedevs-motion`](shedevs-motion/) | Cria vídeos curtos animados (MP4): reels, stories, vinhetas, divulgação de eventos e tutoriais | "Faça um story animado divulgando a oficina de Git, dia 20, às 14h" |
| [`shedevs-slides`](shedevs-slides/) | Cria apresentações PowerPoint (.pptx): minicursos, oficinas e palestras | "Monte os slides do minicurso de introdução à programação, com 3 blocos e um exercício" |

Cada pasta traz um `SKILL.md` com as instruções, scripts e exemplos prontos em `assets/exemplos/` (um roteiro de vídeo em `shedevs-motion` e um deck em `shedevs-slides`).

## Autoria

Criadas por **Jhennifer Kelly Nicolau da Cunha** para o projeto SheDev/s do IFPB Campus Esperança.

## Como usar

- **claude.ai:** compacte a pasta da skill em `.zip` (com a pasta e o `SKILL.md` dentro, na raiz do zip) e envie em Configurações > Capabilities > Skills.
- **Claude Code:** copie a pasta da skill para `.claude/skills/` do projeto ou para `~/.claude/skills/`.

## Requisitos

- `shedevs-motion`: Python 3 com Pillow e NumPy, e `ffmpeg`.
- `shedevs-slides`: Node.js com `pptxgenjs`, Python 3 com Pillow, e a skill `pptx` do Claude (o `shedevs.js` usa o caminho `/mnt/skills/public/pptx/`).

## Observações

- As fontes **Outfit** e **Montserrat** estão sob a licença SIL Open Font License (arquivos `OFL-*.txt` em `assets/fonts/`).
- O wordmark "SheDev/s" é recriado com a fonte, não é o arquivo oficial do logo.
