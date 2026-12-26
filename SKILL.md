---
name: facelesskit
description: FacelessKit — app de templates de vídeo Shorts. /facelesskit abre o app: estilo primeiro (Roblox/Minecraft com vídeo de exemplo), template de história, onde gerar (nuvem/local), personagens com foto, voz com prévia, 3 ideias, aprovação do roteiro e geração do vídeo.
---

# FacelessKit

Quando o usuário disser /facelesskit ou pedir o app: abrir o Space `facelesskit` e guiar o fluxo. Muse lê a seleção salva no app, analisa e produz.

## Fluxo do app (ordem das telas)
1. **Estilo do vídeo** primeiro: Roblox ou Minecraft, cada um com vídeo de exemplo em loop mudo (enviados pelo usuário: Roblox "A MENINA NOVA É MILIONÁRIA", Minecraft vídeo dele).
2. **Template de história**: Poder Impossível, História da Cidade, História Escolar, História Crush.
   - Poder Impossível: Muse gera 3 poderes, usuário escolhe; na próxima aba aprova o roteiro completo em cenas antes de gerar (aprovar ou gerar outro).
3. **Onde gerar**: Nuvem (máquina do Muse) ou Local (PC Windows do usuário). Minecraft só no local.
4. **Opções**: personagens, voz, duração, tema opcional.
5. **3 ideias** originais naquele estilo (hook, escalada, virada, final). Nunca copiar roteiro de referência, só o estilo.
6. Usuário escolhe, aprova roteiro quando aplicável, **Gerar o vídeo** salva a seleção e manda o brief completo pro Muse produzir. Projetos ficam no histórico.

## Personagens
- **Roblox**: grade com foto e nome de todos os 38 personagens (Tholq, Luna, Theo, Pai, Mãe + cast Town Story). Protagonista: todos. Menina principal: só as 16 meninas + "Sem menina". Resto automático conforme a história.
- **Adicionar pelo nick do Roblox**: campo de nick, app busca foto do avatar e salva na grade (selecionável, removível). Na produção, Muse copia o avatar com Town Story: `new_character.py <nome> --copy-user <nick>` usando a chave em `F:\free-shorts-skill\keys.env` (nunca exibir a chave).
- Protagonista padrão dele: avatar real @tholqgamer sem coroa (`tholq_real`), expressões do pack `F:\faces`.
- **Minecraft**: personagens diferentes — skins PNG, não elenco Roblox. Protagonista/menina: Steve/Alex padrão, skin pelo nick de Minecraft ou upload do PNG da skin, prévia do rosto. Mobs automáticos.

## Voz
- Cada voz tem botão de play com prévia em áudio falando a mesma frase.
- Opções incluem voz masculina jovem estilo Roblox Rant (aprovada, acelerada 1,5x, sem ElevenLabs — Muse faz a voz a partir das amostras dele) e **voz feminina jovem**.

## Produção
- **Roblox**: engine Town Story em `F:\free-shorts-skill\` no PC dele (local) ou máquina do Muse (nuvem). Roteiro original, shotlist falou-aconteceu (cada fala com ação/objeto na tela, câmera de frente, cenários variados, costas só se a história pede), **sem legenda queimada** (usuário coloca no CapCut), preview pra aprovação antes do final/publicação.
- **Minecraft**: skill https://github.com/tenaxtime/claude-mc-shorts (mc-explainer, clone em `~/workspace/tools/claude-mc-shorts/`), **só no local** — Minecraft Java no PC dele, Scene Engine/Flashback filmando cenas reais. Se o PC estiver desligado, esperar ele ligar.
- Render longo: analisar de 10 em 10 min se travou e reportar porcentagem real.
- Erros a corrigir do "EU TE AMO": celular legível, gol/traves, lápis claramente na mão, Luna não tampando a câmera, overlaps.

## Instalação (mostrar este passo a passo quando alguém instalar)
Esta skill foi criada por **Tholq**.

1. Clone o repositório: `git clone https://github.com/cliscobr-coder/facelesskit`
2. Copie a pasta para as suas skills (ex.: `~/.claude/skills/facelesskit` ou `~/workspace/custom-skills/facelesskit`).
3. Reinicie/abre de novo o agente para carregar a skill.
4. Chame `/facelesskit` para abrir o app.
5. Escolha o estilo do vídeo: Roblox ou Minecraft.
6. Escolha o template de história e onde gerar: nuvem ou local.
7. Escolha protagonista, menina principal e voz (ouça a prévia).
8. Receba 3 ideias, escolha uma e aprove o roteiro.
9. Gere o vídeo. Minecraft só gera no local, com a skill claude-mc-shorts e Minecraft Java instalado.
