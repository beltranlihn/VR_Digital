---
name: estado-2026-09-25-tubo-cerrado-y-git-nc
description: "El pincel de tubo se explora y se PARKEA sin aterrizar; la cinta vuelve a ser el pincel activo. Y la decision de Beltran: Neural Canvas NO lleva git hasta que se migre a Soul Charger"
metadata:
  node_type: memory
  type: project
---

Cierre de la jornada del pincel 3D en **Neural Canvas** (sigue [[estado-2026-09-24-4a-draw-director]]).

## El tubo: explorado, no aterrizado
Seis rondas de estetica sobre un tubo barrido (anillos en vez de 2 vertices). Se construyo todo y funciona: troceado de malla, bultos, seccion irregular que rota, sombreado mate, opaco. **Beltran no lo encontro lindo** y decidimos parkearlo.

🔴 **La leccion cara, que vale para la proxima**: interprete mal la palabra **"geometrico"** durante cuatro rondas. Yo la lei como "facetado" y estuve **suavizando** (mas lados, mas densidad, normales); el queria decir **"uniforme"** y pedia **variedad**. Lo resolvio su dibujo en un minuto. 📌 **Cuando una palabra del usuario admite dos lecturas tecnicas opuestas, pedir el dibujo o la referencia ANTES de construir** — enlaza con [[referencias-externas-se-leen]].

## Estado actual
- **Pincel activo: la CINTA** (`StartBrush = 0` en el director). Es lo unico aprobado sin reservas de toda la sesion.
- El tubo queda dormido como **pincel 3**, con sus perillas en `04 TUBO 3D`. `FacetAmp`/`BeadAmp` en 0 lo devuelven a un tubo liso. Su `PrintString` de debug no corre con la cinta activa.
- Todo guardado en disco. El tracker `blueprints/BP_DrawDirector_NC.md` tiene las 11 pasadas documentadas.

## 🟢 Decision de Beltran sobre git (2026-09-25) — NO volver a plantearlo
**Neural Canvas NO lleva control de versiones hasta que la mecanica se migre a Soul Charger.** Es deliberado, no un descuido: no quiere manejar dos fuentes de verdad en paralelo. Dejar de marcarlo como riesgo abierto.
- La mitigacion acordada es el **backup manual** (`Neural Canvas\_BACKUP_Content_...`). Conviene refrescarlo, el ultimo es del 2026-09-24 y no incluye la jornada del tubo.
- ⬜ **La migracion a Soul Charger sigue siendo el objetivo original y no se hizo.** Receta en el tracker de [[estado-2026-09-24-3a-dibujo-neural-canvas]].

Beltran va a pensar otros tipos de dibujo y pinceles y retoma.
