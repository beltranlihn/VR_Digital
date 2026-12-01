---
name: estado-2026-09-02-carta
description: La carta física de resultados construida y el final de la obra SIMPLIFICADO; nada commiteado y el nivel sin guardar
metadata:
  type: project
---

**2026-09-02** — Jornada larga: se construyó **`BP_Card`** (la carta física de resultados) de cero, se enganchó a la obra, y al final **Beltrán simplificó el cierre entero**. Detalle técnico canónico en el repo: `docs/historia/PLAN-CARTA-2026-09-02.md` y los trackers `BP_Card.md`, `BP_Constellation_SC.md`, `BP_Director_Story.md`, `BP_Sensor_Soul.md`.

**El final quedó así** (decisión de la tarde, reemplaza al guión viejo de 8 subs):
dibujo termina → desaparece → **carga** → aparece la carta y **la ameba VIAJA suave** a su hueco → aparece la constelación **pero la carta y la ameba se quedan donde están** → **1 minuto contemplativo** (sin beam, sin hover) → negro y **restart**.
🗑 Eliminados: el gesto de atraer al corazón, la exploración de vecinos y el viaje de la ameba a la constelación.

**Why:** el cierre era "la parte más débil de la experiencia"; ahora la carta es el contenedor y todo lo demás es contenido suyo, con un solo camino y sin mecánicas de interacción al final.

**How to apply:**
- 🔴 **Nada commiteado y el nivel SIN GUARDAR.** Los Blueprints sí están guardados.
- 🎛️ Tiempos: `PortraitHold` 20 s (carta antes de la constelación) · `ConstHold` 60 s (contemplación) · `DrawOutWait` 3,5 s · práctica del dibujo **150 cm** y experiencia **500 cm** (Beltrán los bajó a la mitad para probar rápido — **volver a 300/1000 para la obra real**).
- 🔴 `BP_SoulArchive_SC` quedó con **`bFakeData` en true**: apagarlo antes de una corrida real o de empaquetar.
- 💤 El sistema de **hover por beam** de la constelación (trace, colisión de estrellas, `bExploring` del sensor) quedó **dormido pero intacto**: si vuelve la exploración se enciende con `StartExploring`, no hay que reconstruirlo.

Ver también [[iterar-en-vivo-con-beltran-en-visor]] y [[no-pisar-valores-del-editor]].
