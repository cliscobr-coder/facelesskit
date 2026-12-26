---
name: facelesskit
description: FacelessKit — app de templates de vídeo Shorts criado por Tholq. /facelesskit abre o app: estilo primeiro (Roblox/Minecraft com vídeo de exemplo), template de história, onde gerar (nuvem/local), personagens com foto, voz com prévia, 3 ideias, aprovação do roteiro, geração do vídeo e porcentagem em tempo real.
---

# FacelessKit

**Esta skill foi criada por Tholq.**

Quando o usuário disser `/facelesskit` ou pedir o app: abrir o Space `facelesskit` e guiar o fluxo. O agente lê a seleção salva no app, analisa e produz.

## Instalação (mostrar este passo a passo quando alguém instalar)

1. Clone o repositório: `git clone https://github.com/cliscobr-coder/facelesskit`
2. Copie a pasta para as suas skills (ex.: `~/.claude/skills/facelesskit` ou `~/workspace/custom-skills/facelesskit`).
3. Reinicie ou abra de novo o agente para carregar a skill.
4. **Chave do Roblox (obrigatório pra gerar Roblox, uma vez só):** mostre ao usuário o tutorial `TUTORIAL-CHAVE.md` e guie ele: criar a chave grátis em https://create.roblox.com/dashboard/credentials (Create API Key, nome `town-story-engine`, Access Permissions `legacy-asset`/`manage`, Security → Accepted IP Addresses `0.0.0.0/0`, Save & Generate Key) e colar no arquivo `keys.env`, logo depois de `ROBLOX_API_KEY=`. **Nunca pedir a chave no chat.** Sem ela, o download único dos personagens não acontece e o render para. Se `keys.env` não existir, crie a partir do `keys.example.env` e diga ao usuário onde colar.
5. Chame `/facelesskit` para abrir o app.
6. Escolha o estilo do vídeo: Roblox ou Minecraft.
7. Escolha o template de história e onde gerar: nuvem ou local.
8. Escolha protagonista, menina principal e voz (ouça a prévia).
9. Receba 3 ideias, escolha uma e aprove o roteiro.
10. Gere o vídeo e acompanhe a porcentagem em tempo real.
11. Minecraft só gera no local, com a skill `claude-mc-shorts` e Minecraft Java instalado.

## Fluxo do app (ordem das telas)

1. **Estilo do vídeo** primeiro: Roblox ou Minecraft, cada um com vídeo de exemplo em loop mudo.
2. **Template de história**: Poder Impossível, História da Cidade, História Escolar, História Crush.
   - Poder Impossível: o agente gera 3 poderes, o usuário escolhe; na próxima aba aprova o roteiro completo em cenas antes de gerar (aprovar ou gerar outro).
3. **Onde gerar**: Nuvem (máquina do agente) ou Local (PC do usuário). Minecraft só no local.
4. **Opções**: personagens, voz, duração, tema opcional.
5. **3 ideias** originais naquele estilo (hook, escalada, virada, final). Nunca copiar roteiro de referência, só o estilo.
6. O usuário escolhe, aprova o roteiro quando aplicável, e **Gerar o vídeo** salva a seleção e manda o brief completo para o agente produzir. Projetos ficam no histórico.

## Personagens

- **Roblox**: grade com foto e nome dos personagens. Protagonista: todos. Menina principal: só as meninas + "Sem menina". Resto automático conforme a história.
- **Adicionar pelo nick do Roblox**: campo de nick, o app busca a foto do avatar e salva na grade (selecionável, removível). Na produção, o agente copia o avatar desse nick com a engine configurada localmente.
- **Minecraft**: personagens diferentes — skins PNG, não elenco Roblox. Protagonista/menina: Steve/Alex padrão, skin pelo nick de Minecraft ou upload do PNG da skin, com prévia do rosto. Mobs automáticos conforme a história.

## Voz

- Cada voz tem botão de play com prévia em áudio falando a mesma frase.
- Opções incluem voz masculina jovem estilo Roblox Rant e **voz feminina jovem**.

## Produção

- **Roblox**: roteiro original, shotlist "falou, aconteceu" (cada fala com ação/objeto na tela, câmera de frente, cenários variados, costas só se a história pede), sem legenda queimada por padrão, preview para aprovação antes do final/publicação.
- **Minecraft**: skill https://github.com/tenaxtime/claude-mc-shorts, **só no local**, com Minecraft Java no PC do usuário. Se o PC estiver desligado, esperar o usuário ligar.
- Configure os caminhos da sua engine e as suas chaves localmente. Nunca publique chaves, tokens ou caminhos pessoais no repositório.

## Porcentagem em tempo real

Durante a produção, o agente reporta o avanço real para o app a cada avanço (action `reportProgress`):

- Calcular a porcentagem por cenas/frames prontos, nunca inventar número.
- Informar a etapa atual: roteiro, voz, cenas X/Y, render frames X/Y ou montagem.
- O app mostra banner "Produzindo agora", porcentagem, barra animada, etapa e há quanto tempo atualizou.
- Analisar de 10 em 10 minutos se travou; se ficar mais de 10 minutos sem atualização, alertar o usuário.
- Ao terminar, reportar 100% e abrir/mostrar o FacelessKit com o resultado.

## Nuvem (celular, sem PC)
Quando gerar na nuvem, o agente instala as dependências automaticamente antes de produzir: Python, Blender, ffmpeg, pacotes da engine Town Story e a própria engine, sem pedir pro usuário instalar nada. Se algo não instalar, relatar o erro exato. Nunca pedir senha/chave no chat.

Veja `APP.md` (especificação da telinha), `PRODUCAO.md` (regras de produção e nuvem) e `TUTORIAL-CHAVE.md` (criar a chave do Roblox pelo celular, mostrar na instalação).

## Rostos reais Roblox por expressão — REGRA: SÓ ESSES

- **Usar SÓ os 120 rostos reais baixados (`real_001` a `real_120`). Nenhum outro pack, nenhum rosto gerado/desenhado.** Se um rosto desses não estiver instalado, baixar/instalar esse mesmo catálogo — nunca substituir por outro.
- 120 rostos estilo Noob/kawaii de thumbnails oficiais do catálogo Roblox (API pública, assetType 42 FaceAccessory), traços recortados, instalados na engine em `assets/generated/faces/real_*.png` (+ variantes `_m1/_m2/_m3`). Sem comprar, sem chave/cookie; asset pago não baixa publicamente (401), vale o recorte da thumbnail oficial 512x512.
- Catálogo completo organizado por expressão/momento de uso em `rostos/CATALOGO-ROSTOS.md` (amor 14, tristeza/chorando 30, raiva 3, medo/choque 6, sono 3, vergonha/blush 17, felicidade 7, bobo/engraçado 8, sério/intimidante 4, fofo/neutro kawaii 28), dados em `rostos/instalados.json` (id, nome, criador, categoria, momento, thumbnail oficial).
- Consultar o catálogo antes de escolher a face da cena e trocar o rosto conforme a expressão do momento — não usar um só o vídeo todo.
- Uso na cena (nome do arquivo sem `.png`): `a.face(t, "real_051_christmas_noob_face_4")`.
- Alguns recortes têm borda/moldura do mask ou traço fraco — conferir no frame antes do render final.
