# Go Imports — scroll world

Landing page de portfólio para uma concessionária **fictícia** de carros importados. Ao rolar a página, a câmera atravessa um mundo de dioramas em massinha sem cortes: showroom → test drive → oficina → consultoria → entrega → final.

**Site:** https://patrickbrayam911.github.io/Automotivo-scroll3d/

## Como funciona
- `site/`: o site estático (HTML + `scrub-engine.js`, sem dependências). Os vídeos são controlados pelo scroll (`currentTime`), com versões separadas para desktop (16:9, all-intra) e mobile (9:16).
- `tools/process.sh`: converte os vídeos brutos em `site/assets` (encoding, pôsteres, quadros das emendas).
- `tools/qa.mjs`: QA headless (Chrome via CDP) — emendas, erros de console, mobile e redução de movimento. Uso: `node tools/qa.mjs <desktop|mobile|reduced> <pasta> [url]`.
- `tools/seams.sh`: mede o PSNR das 20 emendas direto nos vídeos publicados (precisa de ffmpeg).
- `prompts.md`: prompts usados para gerar cenas e conectores.

## Rodar localmente
```bash
cd site && python3 -m http.server 8765
```

A Go Imports não existe; marcas reais foram removidas das imagens.
