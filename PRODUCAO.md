# FacelessKit — Produção

**Esta skill foi criada por Tholq.**

## Roblox na nuvem (celular, sem PC)

Usar a engine Town Story (Shorts verticais estilo Roblox, personagens blocky, cortes rápidos). Na nuvem, o agente instala as dependências automaticamente antes de produzir, sem pedir para o usuário instalar nada:

- Python 3.12 e pacotes da engine (requirements) em venv.
- **Blender 5.x** headless (a engine usa `BLENDER_EEVEE`, nome do Blender 5.x; 4.5 não serve). Se o download oficial bloquear, usar mirror oficial.
- ffmpeg.
- Voz: edge-tts grátis; se falhar (ex.: erro SSL/proxy), usar **Kokoro offline** com modelo baixado automaticamente.
- Download único dos personagens (roupas/cabelos/caras): precisa da **chave de API do Roblox do próprio usuário**, colocada por ele em arquivo local de chaves (ex.: `keys.env`), **nunca no chat**, nunca publicada. Sem esse download, o render para ao importar o personagem — relatar o erro exato.
- Se algo não instalar, relatar o erro exato e o que falta. Nunca inventar resultado.

## Minecraft

Skill https://github.com/tenaxtime/claude-mc-shorts, só no local, com Minecraft Java no PC do usuário. Se o PC estiver desligado, esperar o usuário ligar.

## Regras de produção (todos os vídeos)

- Roteiro **original**. Roteiro de referência é só estilo: não copiar história, personagens nem frases.
- **Falou, aconteceu**: tudo que a narração fala acontece de verdade na tela, com o objeto citado aparecendo. Cenário muda por situação/dia.
- **Câmera de frente**, rosto visível. Costas só quando a história pede (ex.: pai que só voa de costas).
- **Sem legenda queimada** por padrão; o usuário coloca no editor dele. Só queimar se ele pedir.
- **Voz**: masculina jovem estilo Roblox Rant (rápida, expressiva) ou feminina jovem, conforme a escolha no app. Sem ElevenLabs salvo o usuário pedir e conectar.
- **Porcentagem real**: reportar avanço por cenas/frames no app a cada avanço; **checar de 10 em 10 minutos se travou** e alertar se ficar +10 min sem atualizar.
- **Preview antes do final**: entregar prévia para aprovação; só renderizar final/publicar depois do sim do usuário. Título e thumbnail também têm veredito próprio.
- Não inventar números de views/dinheiro. Não usar material de terceiros com direitos autorais.
- Nunca pedir senha, cookie ou chave no chat. Chaves só em arquivo local do usuário.
