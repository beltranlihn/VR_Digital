---
name: referencias-externas-se-leen
description: "Cuando Beltran referencia un tutorial/video/link, FETCHEARLO de verdad (oEmbed + transcript) antes de construir - adaptar de memoria costo 3 reconstrucciones del material de nubes"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 78fa47c4-5451-4aa8-8908-c9428a2d3987
  modified: 2026-09-04T00:19:28.238Z
---

El 2026-09-04, con el material de nubes: Beltran pasó un tutorial de YouTube y yo construí "algo parecido" desde su descripción y un frame — tres pasadas fallidas ("no se ve nada como la del video") hasta que preguntó directo: **"¿Revisaste el tutorial de verdad? ¿La transcripción? ¿O asumiste nomás?"**. Había asumido. La receta real (nodo Noise procedural del motor + deriva 3D por Time×SpeedZ + lerp azul/blanco por el mismo noise) era DISTINTA de mi adaptación con texturas, y con la letra exacta salió a la primera.

**Why:** una referencia externa es una fuente igual que un grafo existente: adaptarla de memoria es reconstruir sin leer. El mismo pecado de [[leer-la-funcion-que-ya-anda]], pero hacia afuera del repo.

**How to apply:**
- Video de YouTube: el título/autor salen SIEMPRE de `https://www.youtube.com/oembed?url=<url>&format=json` (la página normal es shell JS). La transcripción: `https://notegpt.io/api/v1/get-transcript-v2?video_id=<id>&platform=youtube` via WebFetch, con prompt pidiendo los pasos LITERALES (nodos, valores, settings).
- Construir con los números citados del transcript, no con "el espíritu". Las adaptaciones necesarias (escala del mundo, Quest) se declaran como tales.
- Si no puedo leer la fuente, DECIRLO antes de construir, no después.
