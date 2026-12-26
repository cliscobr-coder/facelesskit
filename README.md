# FacelessKit

**Esta skill foi criada por Tholq.**

App/skill de templates para criar Shorts de história em estilo **Roblox** e **Minecraft**, com seleção visual e produção guiada pelo agente.

## Como funciona

1. **Escolha o estilo do vídeo**: Roblox ou Minecraft, cada um com vídeo de exemplo.
2. **Escolha o template de história**: Poder Impossível, História da Cidade, História Escolar ou História Crush.
3. **Escolha onde gerar**: nuvem ou local (seu PC). Minecraft gera só no local.
4. **Escolha os personagens pela foto**: protagonista e menina principal, com o resto automático conforme a história.
   - No Roblox, dá para adicionar personagem pelo nick.
   - No Minecraft, a escolha é por skin: Steve/Alex, skin pelo nick ou upload do PNG.
5. **Escolha a voz** ouvindo a prévia em áudio, incluindo voz feminina jovem.
6. Receba **3 ideias**, escolha uma e aprove o roteiro antes de gerar.
7. Acompanhe a produção com **porcentagem em tempo real**, etapa atual e alerta se ficar mais de 10 minutos sem atualizar.

## Instalação (passo a passo)

1. Clone o repositório:
   `git clone https://github.com/cliscobr-coder/facelesskit`
2. Copie a pasta para as suas skills (ex.: `~/.claude/skills/facelesskit` ou `~/workspace/custom-skills/facelesskit`).
3. Reinicie ou abra de novo o agente para carregar a skill.
4. Chame `/facelesskit` para abrir o app.
5. Siga o fluxo: estilo → template → onde gerar → personagens → voz → 3 ideias → aprovar roteiro → gerar o vídeo.

> Para gerar no estilo Minecraft, é preciso a skill `claude-mc-shorts` e o Minecraft Java instalados no PC local.
> Para gerar no estilo Roblox, configure a engine de produção local indicada na `SKILL.md` com as suas próprias chaves e caminhos — nunca compartilhe suas chaves.

Veja `SKILL.md` para as instruções completas do agente.

Arquivos do kit: `SKILL.md` (instruções do agente), `APP.md` (especificação completa da telinha) e `PRODUCAO.md` (produção na nuvem/local e regras).
