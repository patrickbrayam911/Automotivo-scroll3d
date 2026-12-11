# Go Imports — landing page com voo de câmera no scroll

![Rolagem da página: a câmera mergulha no showroom e voa pelo mundo em miniatura até o carro final](docs/screenshots/scroll.gif)

Landing page de uma concessionária de carros importados **fictícia**, feita como projeto de portfólio.
O conceito: **rolar a página é pilotar uma câmera**. Ela mergulha em cada cena de um mundo em miniatura
feito de argila, sai pelo telhado e voa até a próxima: showroom, test drive, inspeção, financiamento,
entrega e, por fim, o carro com o botão de agendamento. São seis cenas num só voo, sem cortes.

**Ver online:** https://patrickbrayam911.github.io/Automotivo-scroll3d/

| Test drive | Inspeção |
|---|---|
| ![Pista de test drive em diorama](docs/screenshots/test-drive.jpg) | ![Oficina de inspeção por dentro](docs/screenshots/inspecao.jpg) |
| **Financiamento** | **CTA final** |
| ![Sala de consultoria de financiamento](docs/screenshots/financiamento.jpg) | ![Carro final com o botão de agendar test drive](docs/screenshots/final.jpg) |

![Versão mobile, com vídeos próprios em 9:16](docs/screenshots/mobile.jpg)

## Destaques

- **Vídeo controlado pelo scroll, sem WebGL.** A câmera é vídeo pré-renderizado e a rolagem só controla o
  `currentTime`. É a técnica das páginas de produto da Apple, com uma engine em JavaScript puro e sem dependências.
- **Emendas sem corte.** Cada conector começa no último quadro real do mergulho anterior e termina no primeiro
  quadro do seguinte. Uma transição curta cobre a diferença que sobra. O `tools/seams.sh` mede as 20 emendas.
- **Mobile com filme próprio.** No celular, a página serve uma segunda versão dos vídeos, gerada em **9:16
  retrato**. Não é um recorte do vídeo do desktop. Pôsteres, quadros-base e conectores são todos próprios.
- **Leve de baixar e de decodificar.** Vídeos com GOP 4 (um quadro-chave a cada 4) e carregados como blob,
  então cada salto do scroll decodifica poucos quadros e funciona em qualquer hospedagem estática.
  No celular, os seeks não se acumulam durante uma rolagem rápida.
- **Texto que não briga com a cena.** O texto aparece por inteiro no meio de cada cena e some rápido nas
  transições. O véu de leitura acompanha o texto e não lava o vídeo quando não há texto na tela.
- **Acessível**: respeita `prefers-reduced-motion` (sem vídeo, só as imagens), tem `<noscript>`, `h1`,
  trilha lateral com `aria-label` e tags Open Graph para o link aparecer com imagem quando é compartilhado.

## Números (Chrome headless, rede 4G simulada)

Rolando a página inteira em cerca de 24 s:

| | Animação | Seek (p95) | 1º vídeo na tela | Download inicial | Total | Cenas sem vídeo na chegada |
|---|---|---|---|---|---|---|
| Mobile (CPU 4× mais lenta) | 59 fps | 2 ms | 3,3 s | 2,5 MB | 18 MB | 0 de 10 |
| Desktop | 59 fps | 3 ms | 3,8 s | 3,4 MB | 21 MB | 2 de 11 |

Nenhum erro de console. Antes da otimização dos vídeos, o desktop chegava sem vídeo em 10 de 11 cenas e baixava 40 MB.

## Stack

- HTML + JavaScript puro: engine `scrub-engine.js`, baseada na skill
  [scroll-world](https://github.com/oso95/scroll-world)
- Imagens das cenas com `gpt_image_2` e vídeos com Seedance 2.0 (Higgsfield), todos com o mesmo preâmbulo de estilo
- ffmpeg (encode, quadros das emendas, medição de PSNR) · Python (Pillow; OpenCV para remover logos)
- QA com Chrome headless via CDP (`tools/qa.mjs`) · GitHub Actions → GitHub Pages

## Rodando localmente

```bash
cd site && python -m http.server 8765          # http://127.0.0.1:8765/
node tools/qa.mjs desktop work/qa/desktop      # QA: desktop | mobile | reduced  [url opcional]
bash tools/seams.sh                            # mede as emendas entre os vídeos
bash tools/process.sh                          # brutos em work/raw/ -> site/assets (encode + pôsteres)
```

## Estrutura

```
site/                 # o site publicado
├─ index.html         # configuração: cenas, textos, cores, ajustes de layout
├─ scrub-engine.js    # engine de scroll (blob, seek, transições, texto, trilha, mobile)
└─ assets/            # imagens .webp, og.jpg e vid/*.mp4 (desktop 16:9 e -m.mp4 em 9:16)
tools/                # processamento dos vídeos, QA no navegador, emendas, remoção de logos
docs/screenshots/     # imagens deste README
prompts.md            # roteiro de geração: todos os prompts e parâmetros, em ordem
Handoff.md            # estado do projeto, decisões e histórico
```

## Créditos

Projeto de portfólio por **Patrick Borges**. A Go Imports é uma marca fictícia: "150 itens verificados" e
"Garantia de 1 ano" são informações inventadas, os botões finais não levam a lugar nenhum e as marcas reais
foram removidas das imagens. Imagens e vídeos gerados com IA.
