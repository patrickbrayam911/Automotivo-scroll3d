# Handoff: Go Imports scroll-world

Atualizado em 2026-12-09, à noite. Para continuar o trabalho na próxima sessão.

## O projeto

É uma landing page para portfólio de uma **loja de carros fictícia, a Go Imports**. A rolagem da página controla uma câmera que voa por um mundo em miniatura feito de argila: ela mergulha em cada cena, sobe e salta até a próxima. O projeto segue a skill `scroll-world`, que fica em `.claude/skills/scroll-world/`.

### Decisões aprovadas
- **Direção de arte:** diorama de argila low-poly isométrico, efeito tilt-shift e luz quente.
- **Câmera:** "voar pelo mundo" (arquitetura B da skill): um **mergulho** em cada cena e um **conector** que leva a câmera de uma cena até a próxima.
- **Modelo de vídeo:** `seedance_2_0` em 720p na cadeia toda. Não trocar de modelo.
- **Versões:** desktop em 16:9 e uma versão mobile própria em 9:16. A versão mobile não é um recorte do vídeo desktop.
- **Paleta:**

| Uso | Cor |
|---|---|
| Fundo real das cenas e da página | `#F3E7DC`. O pedido foi `#F3EDE4`, mas o gerado saiu um pouco diferente e a página foi ajustada para esse valor. |
| Destaque | vermelho `#D9483B` |
| Texto | azul-marinho `#1F2A44` |
| Apoio | azul aço `#7FA7C9`, areia `#E2C9A0`, grafite `#3B3F46` |

- **As 6 cenas, em ordem:** `showroom` → `testdrive` → `oficina` → `consultoria` → `entrega` → `finale` (o carro herói com o botão de agendamento).
- **Textos:** estão em `site/index.html`, em pt-BR. "150 itens verificados" e "Garantia de 1 ano" são informações inventadas para a marca fictícia.

### Regras do Higgsfield
- O trial ilimitado vai **até 11/12/2026**.
- Toda geração usa `use_unlim: true`, uma geração por vez, `count 1` e sem lote.
- **Nunca gerar com créditos.** A conta tem só 2.
- **Daqui, do Claude Code, o ilimitado é recusado.** O erro é "Unlimited generations are not available in the app you are using", e continuou igual mesmo depois de reconectar. Requisições: `1189b250-672a-4c12-a050-c4321e7ffe8a` e `2dfcf18d-574c-4019-9381-135df37ca8bc`.
- Por isso o usuário **gera no Claude chat ou no Cowork** e manda aqui os links no formato `nome: https://…`. O Claude Code baixa, processa e confere.

## Estrutura de arquivos

```
scroll3d/
├── Handoff.md            ← este arquivo
├── prompts.md            ← roteiro de geração com todos os prompts e parâmetros, em ordem
├── site/                 ← a página
│   ├── index.html        ← configuração do motor (seções, textos, cores)
│   ├── scrub-engine.js   ← motor de rolagem (cópia da skill)
│   └── assets/           ← imagens .webp e vid/*.mp4 já codificados
├── tools/
│   ├── process.sh        ← processa work/raw/ e gera site/assets, quadros e quadros-base em retrato
│   ├── stills.py         ← webp, quadro-base 9:16 (com a cor do fundo ajustada e a borda suavizada) e placeholder
│   └── qa.mjs            ← QA headless (desktop|mobile|reduced)
└── work/
    ├── raw/              ← arquivos originais baixados, com os nomes exatos
    ├── canvas/           ← quadros-base 9:16 (<id>_m.png), start_image dos mergulhos mobile
    ├── frames/           ← quadros <id>_first/last.png e <id>_m_first/last.png, para os conectores
    ├── orig/             ← conn_4_m original, antes do corte
    └── qa/               ← capturas do QA de 09/12
```

**Rotina:** sempre que chegar um arquivo novo, baixe para `work/raw/<nome>` e rode `bash tools/process.sh`. O script só reprocessa o que é mais novo que a saída correspondente. No fim ele lista o que falta e quais quadros de conector estão prontos.

**Ver a página:** rode `cd site && python3 -m http.server 8765 --bind 127.0.0.1` e abra http://127.0.0.1:8765/. A porta 8080 já é usada por outro programa.

## Status

| Item | Status |
|---|---|
| 6 imagens das cenas | ✅ aprovadas e no site |
| 6 quadros-base 9:16 (`work/canvas/`) | ✅ 1080×1920 |
| 6 mergulhos desktop | ✅ aprovados e no site |
| 5 conectores desktop | ✅ aprovados, emendas conferidas, no site. **O filme desktop está completo.** |
| Mergulhos mobile: testdrive, consultoria, entrega, finale | ✅ no site. testdrive e consultoria não partiram do quadro-base, mas foram aceitos. |
| Mergulho mobile: showroom | ✅ refeito em 09/12 e no site. Também não partiu do quadro-base (14 dB), mas a câmera mergulha e termina dentro do showroom. Aceito, igual a testdrive e consultoria. |
| Mergulho mobile: oficina | ✅ refeito em 09/12 com o prompt reforçado (descreve o 1º quadro, entra pela fachada, telhado fixo). Partiu do quadro-base (24,2 dB) e termina dentro da oficina. No site. |
| 5 conectores mobile | ✅ gerados em 09/12 e no site. Emendas: 21–33 dB. `conn_4_m` passava do ponto (terminava dentro da entrega, 7,9 dB) e foi cortado no quadro 101 (4,25s, 22,4 dB). O original está em `work/orig/conn_4_m.untrimmed.mp4`. **O filme mobile está completo.** |
| QA final no navegador (desktop e mobile) | ✅ feito em 09/12 com Chrome headless (`tools/qa.mjs`). Sem erros de JS. As 10 emendas batem no desktop e no mobile, e todos os vídeos são seekable. No mobile, servem os `-m.mp4` em 720×1280 e os pôsteres batem com o 1º quadro (39–43 dB). A barra de endereço não faz a página pular. Com redução de animações, nenhum vídeo é carregado. Capturas em `work/qa/`. Único erro: `favicon.ico` 404. |
| Fluidez do scroll no desktop | ✅ 09/12. Num i3 de 2013 sem decodificação por hardware, o scroll travava: cada seek custava ~94 ms com GOP 8. Agora `enc()` gera 960 de largura, crf 22, all-intra (GOP 1), com ~31 ms por seek e o mesmo tamanho de arquivo. Os vídeos antigos estão em `work/orig/desk_gop8/`. O QA do desktop passou de novo (`work/qa/perf/`). |
| Publicação | ✅ 09/12 no GitHub Pages: https://patrickbrayam911.github.io/Automotivo-scroll3d/ (repo `patrickbrayam911/Automotivo-scroll3d`, branch main). `.github/workflows/pages.yml` publica `site/` a cada push. `work/` e `.claude/` ficam fora (`.gitignore`). Os commits usam o e-mail noreply do GitHub, porque o e-mail pessoal é privado. QA no site publicado (desktop e mobile): sem erros e 11 vídeos seekable. Para rodar: `node tools/qa.mjs <modo> <saída> <url>`. |
| Limpeza final | 09/12: a pasta `work/` foi apagada a pedido do usuário (raw, orig, frames, canvas e capturas de QA). Os caminhos `work/...` citados acima não existem mais. Para regerar vídeos, baixe de novo os brutos para `work/raw/` e rode `tools/process.sh`. |

## Revisão de 11/12 (comparada com a skill oficial `oso95/scroll-world`, commit 71cc36d)

- `site/scrub-engine.js` era idêntico à engine mais recente da skill. **Desde a tarde de 11/12 ela tem uma mudança própria**, marcada com `[Go Imports]` em `read()`:
  - O texto some mais rápido e fica 100% visível no meio da cena. Antes ficava semitransparente por cima do vídeo.
  - O véu de leitura acompanha o texto (`--sw-scrim`). Antes ficava sempre ligado e lavava o vídeo.
  - Se a engine for atualizada a partir da skill, essa mudança precisa ser refeita.
- **Bugs vistos num celular real (11/12) e corrigidos:**
  - **Deserto:** o `conn1-m` saiu errado na geração. A câmera vira um galpão num deserto e depois corta para a pista. No celular esse conector está desligado (`null` em `connectors` e `connectorsMobile`) e showroom→test drive faz uma transição direta. **Para trazer o voo de volta, gere de novo o `conn_1_m`** com os quadros `showroom_m_last` e `testdrive_m_first`.
  - **Imagem lavada:** era o véu de leitura sempre ligado.
  - **Texto fantasma:** era o texto semitransparente por cima das cenas.
  - **Texto sobre o diorama:** no celular, o texto agora é menor e fica mais baixo.
- **Artefato de geração ainda presente:** no mergulho mobile da consultoria há vasos de planta flutuando acima do telhado. Corrigir exige gerar de novo.
- O README foi refeito no estilo do projeto energia-solar, com as imagens em `docs/screenshots/` (fora do site publicado).
- Ajustes de layout ficam em overrides CSS no `index.html` (a engine usa `@layer sw`).
- **Celular, 1ª tela:** o texto passava por cima do diorama. Agora o "01 / 06" fica escondido no celular, as tags ficam numa linha e o ícone de mouse do aviso de rolagem sai em telas de toque.
- **Barra do topo:** ganhou um véu com a cor do fundo, porque a marca sumia sobre interiores escuros, como a oficina. O "role para entrar" ganhou um fundo, porque sumia sobre a sombra da ilha no desktop.
- **Acessibilidade e compartilhamento:** os pontos da trilha lateral ganharam `aria-label`. A página ganhou um `h1` oculto, um `<noscript>`, as tags Open Graph e Twitter e a imagem `assets/og.jpg` (1200×630).
- `tools/qa.mjs` acha o Chrome no Windows, no macOS e no Linux, ou usa a variável `CHROME`. Antes o caminho era fixo em `/usr/bin/google-chrome`.
- **Novo `tools/seams.sh`:** mede as 20 emendas direto nos vídeos publicados. Resultado de 11/12: 17 emendas ≥ 18 dB. Três ficam abaixo: showroom→conn1 desktop (17,6), oficina→conn3 desktop (14,9) e consultoria→conn4 mobile (17,4). As três foram conferidas lado a lado e têm a mesma composição, com só ~2% de zoom e o detalhe mais suave. Pela calibração da skill, passam.
- **Vídeos re-encodados (11/12) por causa do peso.** Medição com rede 4G simulada, rolando a página em ~24 s: a animação já rodava a ~59 fps, mas muitas cenas chegavam sem o vídeo baixado e mostravam a imagem parada até o vídeo entrar (10 de 11 no desktop, 5 de 11 no celular).
  - **Desktop:** all-intra crf 22 passou para GOP 4 crf 23. O total caiu de 40 para 20 MB.
  - **Mobile:** crf 23 passou para crf 26, mantendo GOP 4. O total caiu de 25 para 18 MB.
  - **Qualidade:** ≥ 38,9 dB contra a versão anterior, sem diferença visível. As emendas não mudaram.
  - **Depois do re-encode:** 1 de 11 cenas sem vídeo na chegada, no desktop e no celular. O primeiro vídeo aparece em 3,9 s no desktop (antes 6,2 s) e em 3,4 s no celular (antes 4,0 s).
  - **Backup:** os vídeos anteriores estão em `work/orig/vid_antes_gop4/`.
  - **Risco:** num PC antigo sem decodificação por hardware, cada seek custa mais que no all-intra. Se voltar a travar lá, teste GOP 2.
- **Desvio da skill:** o desktop continua com 960 px de largura, e a skill pede a resolução nativa. Voltar a ela exige baixar de novo os brutos.

## Histórico da sessão de 09/12

1. **Primeira tentativa de refazer `dive_showroom_m` e `dive_oficina_m`.** O usuário gerou os dois no Claude chat (`hf_20261209_023015_…` e `hf_20261209_023852_…`). Baixei e processei.
   - Nenhum dos dois partiu do quadro-base: os dois deram cerca de 14 dB.
   - **Showroom aceito:** a câmera desce, passa pela porta e termina dentro do showroom, com o aperto de mão.
   - **Oficina recusada:** o prédio veio em outro ângulo, a câmera não entrou e no fim o telhado se levantou como uma tampa.
2. **Prompt reforçado da oficina.** Escrevi uma versão nova e salvei no `prompts.md`, na Etapa 3, em "Prompt reforçado". Ela faz três coisas:
   - descreve literalmente o primeiro quadro e exige que o vídeo comece exatamente nele;
   - manda a câmera entrar pela fachada aberta;
   - proíbe que o telhado abra ou se levante.
3. **Segunda tentativa de `dive_oficina_m`** (`hf_20261209_174725_…`, gerada com o prompt reforçado): **aprovada.**
   - O primeiro quadro bate com o quadro-base (24,2 dB).
   - A câmera atravessa a fachada e termina dentro da oficina, entre os elevadores.
   - O vídeo já está no site.

**Lição:** quando o Seedance ignorar o `start_image`, descreva no prompt o que aparece no primeiro quadro e escreva "must start exactly on the provided start image". No chat, confira também se o `start_image` foi mesmo preenchido na chamada.

## Próximos passos

1. ~~**Gerar os 5 conectores mobile**~~ ✅ feito em 09/12.

   **Dica:** se um conector passar do ponto e terminar perto demais da cena seguinte, procure o quadro com maior PSNR contra `<próxima>_m_first.png` e corte nele, em vez de gerar de novo.

   Plano original: (Etapa 5 do `prompts.md`), em 9:16 com 5s. Todos os quadros estão prontos em `work/frames/`:

| Arquivo | start_image | end_image |
|---|---|---|
| `conn_1_m` | `showroom_m_last.png` | `testdrive_m_first.png` |
| `conn_2_m` | `testdrive_m_last.png` | `oficina_m_first.png` |
| `conn_3_m` | `oficina_m_last.png` | `consultoria_m_first.png` |
| `conn_4_m` | `consultoria_m_last.png` | `entrega_m_first.png` |
| `conn_5_m` | `entrega_m_last.png` | `finale_m_first.png` |

   - Para cada um, use o prompt do conector correspondente na Etapa 4, com a frase de retrato no início.
   - Ao receber cada arquivo: baixar para `work/raw/` e rodar `bash tools/process.sh`.
   - Depois, conferir a emenda nas duas pontas com o PSNR entre o primeiro e o último quadro do conector e os quadros `_m` vizinhos. Nas emendas boas da versão desktop, o normal foi de 18 a 27 dB.
   - **O trial ilimitado acaba em 11/12/2026.** Gere os conectores antes disso.
2. ~~**QA final**~~ ✅ feito em 09/12. Para repetir: com o servidor no ar, rode `node tools/qa.mjs desktop|mobile|reduced <pasta>`.

   Plano original:
   - Desktop: capturas logo antes e logo depois de cada emenda, console sem erros e `video.seekable.end(0) > 0`.
   - Mobile: viewport de celular com a CPU desacelerada, conferir que o vídeo servido é o `-m.mp4` em retrato, que as imagens provisórias batem com o primeiro quadro, que a página não pula quando a barra de endereço some e que a opção de reduzir animações mostra só imagens.
3. ~~**Limpeza**~~ ✅ feita em 09/12: favicon (svg, ico e apple-touch) adicionado; `work/placeholder-raw/` e `tools/placeholders.sh` apagados. O botão do topo agora voa até a última cena. Os botões finais (`#demo`) mostram o aviso "loja fictícia, projeto de portfólio".
   **Ainda falta:** preparar a publicação.
4. ✅ **Logos removidos (09/12).** No desktop havia uma placa "Ford" na parede, no início do `conn_1`, e emblemas Ford nas grades de 4 carros, no fim do `dive_showroom` e no início do `conn_1`.
   - A placa agora diz **"Go Imports"**: oval detectado quadro a quadro, interior repintado e texto novo.
   - Os emblemas foram apagados por inpainting com tracking (OpenCV).
   - Os originais estão em `work/orig/*.with-logo.mp4` e os scripts em `tools/logo-fix/`. Para rodar de novo, é preciso o OpenCV (`pip install opencv-contrib-python-headless pillow` num venv).
   - O mobile não tinha nada legível.
   - A emenda showroom→conn1 dá 13,9 dB, igual ao original: o retoque não piorou nada.

   Plano original: adicionar um favicon (hoje dá 404). O carro do showroom tem no capô um emblema oval parecido com o da Ford, borrado e visível só no fim do mergulho do showroom: avaliar se precisa trocar, já que a marca é fictícia. Também falta apagar `work/placeholder-raw/`, revisar os textos e os links dos botões (hoje `#`) e preparar a publicação para o portfólio.

**Para conferir um mergulho mobile contra o quadro-base:** `ffmpeg -i work/frames/<id>_m_first.png -i work/canvas/<id>_m.png -lavfi "[1]scale=720:1280[b];[0][b]psnr" -f null -`. Um resultado bom fica em 24 dB ou mais.
