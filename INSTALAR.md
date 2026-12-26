# Instalar FacelessKit completo

Criada por Tholq.

## O que ja esta no repo
- `engine/bounce/` pipeline de render completo (core, moves, render, setlib, camera, scenes, tools)
- `engine/assets/roblox_parts.json`, receitas `engine/avatars_classic/` e `engine/avatars/`, outfits, licencas
- `engine/examples/` roteiros/planos do demo
- skills, APP.md, PRODUCAO.md, TUTORIAL-CHAVE.md, rostos gerador

## Assets binarios pesados (baixar/gerar na instalacao)
Nao cabem no push do GitHub: texturas 52MB, modelos Sketchfab 37MB, sfx 3.5MB, rostos PNG 1.4MB, fontes, video demo 9.6MB, clips demo.
O agente deve, na nuvem ou local, instalar dependencias (Python, Blender 5.x, ffmpeg) e rodar o setup da engine com a chave Roblox do proprio usuario (ver TUTORIAL-CHAVE.md, nunca no chat) para baixar personagens/pecas uma vez, gerar rostos com rostos/make_classic_faces.py e baixar texturas/modelos/sons das licencas em engine/assets/textures/LICENSES.md, engine/assets/sketchfab/CREDITS.txt e engine/assets/sfx/LICENSES.md.
Nunca usar render substituto 2D/PIL: Roblox sempre Town Story Engine. Se faltar asset, baixar/gerar ou reportar erro exato.
