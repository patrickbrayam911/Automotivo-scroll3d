# Go Imports: roteiro de geração (Higgsfield)

Este roteiro gera todas as mídias do site em ordem: **6 imagens + 22 vídeos**.

- **6 imagens** de cena.
- **12 mergulhos** (6 para desktop e 6 para mobile). O mergulho é o vídeo em que a câmera entra na cena.
- **10 conectores** (5 para desktop e 5 para mobile). O conector é o vídeo que leva a câmera de uma cena à próxima.

## Como funciona

1. **Gere no Claude** (claude.ai ou Cowork, com o conector Higgsfield, onde o ilimitado funciona). Cole a mensagem-modelo e o prompt da vez.
2. **Me mande o resultado aqui no Claude Code.** Pode ser de dois jeitos:
   - Cole o **link do resultado** junto com o nome do arquivo. Exemplo: `still_showroom: https://…`. Eu baixo e salvo em `work/raw/` com o nome certo.
   - Ou salve você mesmo o arquivo em `work/raw/` com o nome exato e me avise.
3. **Eu processo:** rodo `tools/process.sh`, que coloca o arquivo no site no lugar do placeholder e prepara os arquivos da etapa seguinte.
4. **Para as etapas 3, 4 e 5,** os vídeos precisam de imagens que eu preparo aqui: os quadros-base em retrato e os quadros extraídos dos mergulhos. Elas ficam em `work/canvas/` e `work/frames/`. Envie esses arquivos no widget de upload do Claude quando ele pedir.

O ideal é mandar **uma etapa inteira de cada vez**. Eu confiro a coesão e as emendas antes de você seguir para a próxima.

---

## Regras (valem para todas as gerações)

- Sempre use `use_unlim: true`. **Se o ilimitado for recusado, pare. Não gere com créditos.**
- Gere **uma geração por vez**, com `count: 1` e sem lote.
- Cole o prompt **exatamente como está**. A frase de estilo repetida é o que deixa as cenas coesas.
- Mantenha **um único modelo de vídeo** na cadeia toda: `seedance_2_0`. Trocar de modelo faz as emendas "pularem".

| Tipo | Modelo | Parâmetros |
|---|---|---|
| Imagens | `gpt_image_2_6` | `aspect_ratio 3:2`, `quality medium`, `resolution 2k` |
| Mergulho desktop | `seedance_2_0` | `mode std`, `resolution 720p`, `aspect_ratio 16:9`, `duration 8`, `generate_audio false` |
| Mergulho mobile | `seedance_2_0` | igual ao desktop, mas com `aspect_ratio 9:16` |
| Conector desktop | `seedance_2_0` | `mode std`, `resolution 720p`, `aspect_ratio 16:9`, `duration 5`, `generate_audio false` |
| Conector mobile | `seedance_2_0` | igual ao desktop, mas com `aspect_ratio 9:16` |

### Mensagens-modelo para colar no chat

**Imagem:**
> Gere 1 imagem no Higgsfield com `use_unlim: true` e `count: 1`. Não use créditos: se o ilimitado for recusado, pare e me avise. Modelo `gpt_image_2_6`, `aspect_ratio 3:2`, `quality medium`, `resolution 2k`. Use este prompt exatamente, sem reescrever:
> ```
> (prompt)
> ```

**Vídeo:**
> Gere 1 vídeo no Higgsfield com `use_unlim: true` e `count: 1`. Não use créditos: se o ilimitado for recusado, pare e me avise. Modelo `seedance_2_0`, `mode std`, `resolution 720p`, `aspect_ratio (16:9 ou 9:16)`, `duration (8 ou 5)`, `generate_audio false`. Use a imagem que vou enviar como `start_image` (e a segunda como `end_image`, se houver). Use este prompt exatamente, sem reescrever:
> ```
> (prompt)
> ```

Quando o Claude abrir o widget de upload, envie o arquivo indicado. Para os mergulhos desktop, a `start_image` é a própria imagem da cena. Se ela foi gerada na mesma conversa, dá para pedir: "use o job da imagem do Showroom como start_image".

---

## Etapa 1: Imagens das cenas (6)

Salve cada uma em `work/raw/still_<id>.png`.

Revise as 6 juntas. Elas precisam parecer o mesmo mundo, com o mesmo ângulo, as mesmas cores e a mesma luz. Se alguma destoar, gere de novo passando a imagem do Showroom aprovada como `image_references`.

Me mande as 6 imagens. Eu rodo o `process.sh`, que cria os **quadros-base em retrato** em `work/canvas/<id>_m.png`, que serão usados na Etapa 3.

### 1. Showroom → `still_showroom.png`
```
Isometric low-poly 3D diorama floating as a small rounded island on a plain solid #F3EDE4 background with a soft contact shadow beneath it. Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: a modern car dealership showroom building with a tall glass facade and a flat roof, several shiny clay cars displayed inside and on a small outdoor display ramp, tiny salespeople greeting customers at the entrance, red pennant flags on poles, neat potted trees, a small parking lot with a few cars. The showroom is horizontally centered with a little headroom.
```

### 2. Test drive → `still_testdrive.png`
```
Isometric low-poly 3D diorama floating as a small rounded island on a plain solid #F3EDE4 background with a soft contact shadow beneath it. Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: a winding test-drive circuit on a gentle green hill, red and white striped curbs, rows of small traffic cones, one small red clay car taking a corner, a tiny glass control booth, a small grandstand with a few spectators, round clay trees along the track. The circuit is horizontally centered with a little headroom.
```

### 3. Oficina de inspeção → `still_oficina.png`
```
Isometric low-poly 3D diorama floating as a small rounded island on a plain solid #F3EDE4 background with a soft contact shadow beneath it. Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: a bright car inspection workshop building with a wide open front and a flat roof, two hydraulic lifts raising clay cars, tiny mechanics in navy overalls holding clipboards, neatly stacked tires, red tool carts, a diagnostic cart with a blank glowing screen, clean sand-colored floor. The workshop is horizontally centered with a little headroom.
```

### 4. Consultoria e financiamento → `still_consultoria.png`
```
Isometric low-poly 3D diorama floating as a small rounded island on a plain solid #F3EDE4 background with a soft contact shadow beneath it. Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: a cozy small consultancy office pavilion with large windows and a flat roof, a wooden desk where a tiny consultant shows a tablet to a smiling couple, a wall screen showing simple abstract colored bar shapes, a small sofa, potted plants, a coffee corner, and a clay car parked outside the entrance. The pavilion is horizontally centered with a little headroom.
```

### 5. Entrega → `still_entrega.png`
```
Isometric low-poly 3D diorama floating as a small rounded island on a plain solid #F3EDE4 background with a soft contact shadow beneath it. Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: an elegant car delivery pavilion with an open canopy roof, a shiny new navy clay car topped with a giant red ribbon bow, a tiny salesperson handing a car key to a happy customer, small colorful confetti on the floor, warm string lights under the canopy, potted trees on both sides. The pavilion is horizontally centered with a little headroom.
```

### 6. Carro herói (final) → `still_finale.png`
```
Soft matte clay 3D render, rounded toy-model shapes, gentle warm studio lighting, soft long shadows, tilt-shift miniature look. Cohesive color palette of cream #F3EDE4, signal red #D9483B, navy #1F2A44, steel blue #7FA7C9, sand #E2C9A0, graphite #3B3F46. Highly detailed, centered composition, absolutely no text, no letters, no numbers, no logos.
Subject: a single oversized glossy navy blue clay sports sedan floating in soft plain solid #F3EDE4 space with a soft contact shadow beneath it, seen in a three-quarter isometric view from the front, with blank license plates. A few small props gently orbit around it: a car key with a red tag, a red ribbon bow, a spare tire and a tiny traffic cone. The car is horizontally centered with a little headroom.
```

---

## Etapa 2: Mergulhos desktop (6), em 16:9 com 8s

- `start_image` = a imagem da cena (`work/raw/still_<id>.png`)
- Salve como `work/raw/dive_<id>.mp4`

### Showroom → `dive_showroom.mp4`
```
Single continuous cinematic camera move, no cuts. Begin high and far, looking down at the whole car dealership showroom from outside like a tiny model. The camera slowly glides forward and descends toward it, sweeping in through the tall glass facade toward the shiny cars on display and the salespeople greeting customers, as if flying inside. As the camera pushes in, the flat roof gently lifts and opens away to reveal the bright interior showroom floor. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

### Test drive → `dive_testdrive.mp4`
```
Single continuous cinematic camera move, no cuts. Begin high and far, looking down at the whole winding test-drive circuit on its green hill from outside like a tiny model. The camera slowly glides forward and descends, then flies low across the circuit, following the small red car through the corner toward the grandstand. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

### Oficina → `dive_oficina.mp4`
```
Single continuous cinematic camera move, no cuts. Begin high and far, looking down at the whole car inspection workshop from outside like a tiny model. The camera slowly glides forward and descends toward it, sweeping in toward the hydraulic lifts and the mechanics with clipboards, as if flying inside. As the camera pushes in, the flat roof gently lifts and opens away to reveal the bright, clean interior. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

### Consultoria → `dive_consultoria.mp4`
```
Single continuous cinematic camera move, no cuts. Begin high and far, looking down at the whole consultancy office pavilion from outside like a tiny model. The camera slowly glides forward and descends toward it, sweeping in toward the wooden desk where the consultant shows a tablet to the couple, as if flying inside. As the camera pushes in, the flat roof gently lifts and opens away to reveal the warm, cozy interior. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

### Entrega → `dive_entrega.mp4`
```
Single continuous cinematic camera move, no cuts. Begin high and far, looking down at the whole car delivery pavilion from outside like a tiny model. The camera slowly glides forward and descends toward the new navy car with the giant red ribbon bow and the moment the key is handed to the customer. As the camera pushes in, the canopy roof gently lifts and opens away, string lights glowing warmly. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

### Carro herói → `dive_finale.mp4`
```
Single continuous cinematic camera move, no cuts. Begin wide, looking at the whole oversized navy clay sports sedan floating in soft cream space with its small props orbiting around it. The camera glides slowly forward in a graceful half-orbit around the car, keeping it centered, and ends close on its front three-quarter view as the headlights softly glow. Soft matte clay render, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

---

## Etapa 3: Mergulhos mobile (6), em 9:16 com 8s

- `start_image` = **`work/canvas/<id>_m.png`**. É o quadro em retrato que o `process.sh` cria na Etapa 1. Não use a imagem 3:2.
- Use **o mesmo prompt da Etapa 2**, colocando esta frase **no início**:

```
Vertical portrait composition, the diorama centered with generous cream #F3EDE4 space above and below.
```

- Salve como `work/raw/dive_<id>_m.mp4`. Exemplo: `dive_showroom_m.mp4`.

### Prompt reforçado: `dive_oficina_m` (aprovado em 09/12)
Use este modelo quando o vídeo ignorar o `start_image`: descreva o primeiro quadro e diga que o vídeo precisa começar nele.
```
Vertical portrait composition. The video MUST start exactly on the provided start image, frame-perfect: a front-facing clay diorama of a car inspection workshop centered on a floating low-poly sand island, open garage facade with navy roof and red trim, two hydraulic lifts holding a white car and a red car, mechanics in navy overalls, red tool carts, generous cream #F3EDE4 space above and below. Keep the same building, the same front camera angle and the same composition at the start. Single continuous cinematic camera move, no cuts: the camera slowly pushes straight forward and slightly down into the open front of the workshop, passing under the roof edge and flying inside between the two lifts toward the mechanics and the clipboard station, ending fully inside the bright, clean interior with the lifted cars framing the view. The roof stays in place, nothing opens or lifts. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth, graceful, slow motion, subtle parallax. No text, no captions.
```

Me mande os 6 mergulhos mobile. Eu rodo o `process.sh`, que extrai o primeiro e o último quadro de cada mergulho em `work/frames/` e lista quais conectores já podem ser gerados.

---

## Etapa 4: Conectores desktop (5), em 16:9 com 5s

Esta é a etapa que garante emendas sem corte.

- `start_image` = o **último quadro do mergulho anterior**
- `end_image` = o **primeiro quadro do próximo mergulho**
- Os dois arquivos estão em `work/frames/`. **Nunca use as imagens das cenas aqui:** isso cria um "pulo" visível na emenda.

| Arquivo | start_image | end_image |
|---|---|---|
| `conn_1.mp4` | `showroom_last.png` | `testdrive_first.png` |
| `conn_2.mp4` | `testdrive_last.png` | `oficina_first.png` |
| `conn_3.mp4` | `oficina_last.png` | `consultoria_first.png` |
| `conn_4.mp4` | `consultoria_last.png` | `entrega_first.png` |
| `conn_5.mp4` | `entrega_last.png` | `finale_first.png` |

### conn_1: Showroom → Test drive
```
Single continuous camera move, no cuts. The camera smoothly pulls up and back out of the car dealership showroom, rising into the sky, then glides forward across the connected miniature world and arrives above the winding test-drive circuit, beginning to descend toward it. One connected miniature clay world, seamless flowing aerial transition. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth graceful slow motion. No text, no captions.
```

### conn_2: Test drive → Oficina
```
Single continuous camera move, no cuts. The camera smoothly pulls up and back out of the test-drive circuit, rising into the sky, then glides forward across the connected miniature world and arrives above the car inspection workshop, beginning to descend toward it. One connected miniature clay world, seamless flowing aerial transition. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth graceful slow motion. No text, no captions.
```

### conn_3: Oficina → Consultoria
```
Single continuous camera move, no cuts. The camera smoothly pulls up and back out of the car inspection workshop, rising into the sky, then glides forward across the connected miniature world and arrives above the cozy consultancy office pavilion, beginning to descend toward it. One connected miniature clay world, seamless flowing aerial transition. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth graceful slow motion. No text, no captions.
```

### conn_4: Consultoria → Entrega
```
Single continuous camera move, no cuts. The camera smoothly pulls up and back out of the consultancy office pavilion, rising into the sky, then glides forward across the connected miniature world and arrives above the car delivery pavilion with the red ribbon car, beginning to descend toward it. One connected miniature clay world, seamless flowing aerial transition. Soft matte clay diorama, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth graceful slow motion. No text, no captions.
```

### conn_5: Entrega → Carro herói
```
Single continuous camera move, no cuts. The camera smoothly pulls up and back out of the car delivery pavilion, rising into the sky, then glides forward as the miniature world dissolves toward a single giant navy clay sports sedan floating in soft cream #F3EDE4 space, arriving in front of it. Seamless flowing aerial transition. Soft matte clay render, tilt-shift miniature, warm light, palette of cream, signal red, navy, steel blue, sand and graphite. Smooth graceful slow motion. No text, no captions.
```

---

## Etapa 5: Conectores mobile (5), em 9:16 com 5s

- Use **os mesmos prompts da Etapa 4**, com a frase de retrato no início:

```
Vertical portrait composition, the scene centered with generous cream #F3EDE4 space above and below.
```

- Use os quadros **dos mergulhos mobile**:

| Arquivo | start_image | end_image |
|---|---|---|
| `conn_1_m.mp4` | `showroom_m_last.png` | `testdrive_m_first.png` |
| `conn_2_m.mp4` | `testdrive_m_last.png` | `oficina_m_first.png` |
| `conn_3_m.mp4` | `oficina_m_last.png` | `consultoria_m_first.png` |
| `conn_4_m.mp4` | `consultoria_m_last.png` | `entrega_m_first.png` |
| `conn_5_m.mp4` | `entrega_m_last.png` | `finale_m_first.png` |

Me mande os 5 conectores mobile. Eu processo tudo e faço a verificação das emendas no navegador, no desktop e no mobile.

---

## Se algo der errado

- **Status "nsfw" (falso positivo do filtro do Seedance):**
  1. Tente de novo. Muitas vezes passa na 2ª ou 3ª tentativa.
  2. Se continuar barrando, acrescente ao prompt: `empty, unoccupied, architectural, tasteful`.
  3. Se ainda assim não passar, me avise. Um conector pode ficar de fora, e a página faz uma transição direta entre as duas cenas.
- **O vídeo saiu com o ângulo ou a cena errada:** gere de novo antes de seguir. Um mergulho ruim estraga os conectores que dependem dele.
- **Refez um mergulho:** os quadros mudam, então refaça também os conectores vizinhos. O `process.sh` reextrai os quadros automaticamente.
- **O ilimitado foi recusado:** pare. Não gere com créditos.
