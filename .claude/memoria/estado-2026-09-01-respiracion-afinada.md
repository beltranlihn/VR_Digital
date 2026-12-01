---
name: estado-2026-09-01-respiracion-afinada
description: "La mecánica de respiración de Entering quedó afinada en visor en 5 pasadas (sostenido, salida del umbral, quietud, reenganche); todo en disco y sin commitear en core/esqueleto"
metadata: 
  node_type: memory
  type: project
  originSessionId: 66a62333-47d2-42fb-84f1-2e4456f71b29
  modified: 2026-09-01T15:56:01.784Z
---

El 2026-09-01 Beltrán afinó **en visor, iterando en vivo**, el control de la esfera por respiración
(`BP_Sensor_Soul` modo 1 + `BP_BreathOrb_SC`). Cinco pasadas, todas cerradas con su aprobación
("mucho mejor", "perfecto", "muy buen trabajo").

El **detalle técnico canónico está en el repo** — `blueprints/BP_Sensor_Soul.md` (secciones fechadas
2026-09-01, 1ª a 5ª pasada) y la entrada nueva de `references/gotchas.md`. Acá solo lo que no se deduce
de ahí:

- **La lección cara del día**: el primer intento de que la esfera no se desinflara al sostener el aire
  gateaba la línea de base del band-pass con `|HorizBP|`, que **es la salida de ese mismo filtro** → lazo
  de realimentación → "quedó terco". Compilaba y corría. La regla que quedó: **la condición que modula un
  filtro tiene que venir de aguas arriba del filtro**. Ver [[buscar-por-sintoma-no-por-hipotesis]].
- **Beltrán revirtió a propósito una decisión tomada por datos**: la v3 del umbral (permanencia solo por
  zona) se había elegido simulando sobre 3 corridas reales; él probó y prefiere que la **quietud también
  corte**. Su juicio en visor le gana a la simulación — y por eso hubo que retocar `StillLin`/`StillAng`,
  que venían del análisis de los 14 usuarios. Relacionado: [[iterar-en-vivo-con-beltran-en-visor]].
- **Nada commiteado.** Rama `core/esqueleto`, todo en disco (`BP_Sensor_Soul.uasset`, `L_SoulCharger.umap`
  y los trackers), junto con trabajo previo sin commitear de otras jornadas.
