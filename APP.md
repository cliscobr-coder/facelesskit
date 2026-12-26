# FacelessKit — Especificação da telinha (app)

**Esta skill foi criada por Tholq.**

Instrução para o agente de quem instalou: ao chamar `/facelesskit`, construir/abrir o app FacelessKit (Space) exatamente com este fluxo, na ordem abaixo. Se o app ainda não existir na conta do usuário, criar o app com esta especificação antes de guiar o fluxo. As escolhas do usuário ficam salvas no app e o agente lê a seleção para produzir. Gerar vídeo pelo app do próprio usuário gasta os créditos dele; link público de outra pessoa não gera vídeo.

## Telas, nesta ordem

1. **Estilo do vídeo (primeira tela)**: Roblox ou Minecraft, cada card com vídeo de exemplo em loop mudo. Minecraft com selo "Só no local".
2. **Template de história**: Poder Impossível, História da Cidade, História Escolar, História Crush.
   - Poder Impossível: o agente gera 3 poderes, o usuário escolhe; na próxima aba aprova o roteiro completo em cenas (aprovar ou gerar outro) antes de gerar.
3. **Onde gerar**: Nuvem (máquina do agente, funciona pelo celular) ou Local (PC do usuário). Minecraft bloqueia nuvem na tela e no servidor.
4. **Personagens com foto**:
   - Roblox: grade com foto e nome. Protagonista: todos os personagens. Menina principal: só as meninas + "Sem menina". Escolhido destacado com contorno/check. Resto automático conforme a história.
   - Adicionar personagem pelo nick do Roblox: campo de nick, busca a foto do avatar, salva na grade, selecionável e removível. Na produção, copiar o avatar desse nick com a engine.
   - Minecraft: skins PNG. Protagonista/menina: Steve/Alex padrão, skin pelo nick de Minecraft ou upload do PNG, com prévia do rosto. Mobs automáticos.
5. **Voz com prévia**: cada voz com play falando a mesma frase. Incluir voz masculina jovem estilo Roblox Rant e voz feminina jovem.
6. **Duração e tema** (tema opcional).
7. **3 ideias** originais no estilo escolhido (hook, escalada, virada, final). Nunca copiar roteiro de referência, só o estilo. Botão para gerar outras 3.
8. **Aprovar roteiro** quando aplicável e **Gerar o vídeo**: salva a seleção e manda o brief completo para o agente produzir. Projetos no histórico.
9. **Porcentagem em tempo real**: banner "Produzindo agora", % grande, barra animada proporcional, etapa atual (roteiro, voz, cenas X/Y, render frames X/Y, montagem), checklist, "atualizado há Xs" e alerta se ficar +10 min sem atualizar. Histórico com mini-barra e %. O app busca a % nova a cada poucos segundos durante a produção; o agente reporta o avanço real (action `reportProgress`), calculado por cenas/frames, nunca inventado.
10. **Resultado**: ao chegar em 100%, mostrar o vídeo no projeto para assistir/baixar e entregar também no chat. Preview antes do final/publicação; nada é publicado sem aprovação do usuário.

## Regras da telinha

- Erros em português, com nova tentativa automática quando for seguro (ex.: gerador ocupado).
- Escolhas e projetos salvos; não perder seleção em erro.
- Funcionar bem no celular.
