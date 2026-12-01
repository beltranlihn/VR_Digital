---
name: attracting-tres-versiones-2026-11-16
description: "Attracting: de 8 versiones (11-16/17) se eligió Contraluz → V4 sobre el valle de Breath (Test_Attract_ContraluzV4, Mode 9): 72 fps sostenidos en el Quest, instalada como 'Test Attracting' (11-18); sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: 444917eb-305c-4d96-a6c7-f844fd324e75
  modified: 2026-11-18T12:43:36.694Z
---

**ESTADO 11-18: V4 lista para la pasada de Beltrán.** `Test_Attract_ContraluzV4` (Mode 9), APK "Test Attracting" (`com.almadigital.testattracting`, variante `testattracting` de `empaquetar_obra.py`) instalado. **72 fps sostenidos 3,5 min** con notas automáticas, cierre y espera incluidos, 0 errores. **Nada commiteado.**

Qué tiene V4 (todo en `Mechanics/Harp/`, fuentes en `tools/bp_fuentes/AttractWorlds/`, ficha `blueprints/BP_AttractWorld_SC.md`):
- El VALLE DE BREATH (`BP_BreathValley_SC` en el nivel) con `M_AttractValley_SC` (copia del material de Breath + capa de pozos de luz, trama y rieles) y la malla media `SM_AttractValleyM_SC` (41 k vértices; la de 68 k dio 47 fps).
- Arranca más oscuro (`StartDim` 0,65 en `MI_AttractValley_SC`) y se aclara con la carga.
- Trama orgánica `T_AttractOrganic_SC` (`gen_organic_cells.py`): celdas redondeadas de tamaños muy distintos. Beltrán: "se ve súper el patrón".
- Los puntos de luz (cometas, `M_AttractDust_SC.DustW`) nacen y vuelven bajo el centro del hang (`CometHome`, `HangOff` calculado cada cuadro desde `GetHangBody` − `HangDrop` 20 cm).
- MSAA 2x durante la etapa (`MsaaStage` 2); vuelve a 4x en `EventEndPlay`, no en `StageDone`.

Lo que costó y queda aprendido (gotchas 645, 646):
- Listas locales indexadas en lazos de shader (PS y VS) costaban 12 fps / 7 ms → `[unroll]` + `[branch] if`. Sacar lo uniforme del lazo lo EMPEORÓ (registros).
- `ObjectPositionWS` = centro de los BOUNDS: `SM_DrawDust_SC` tiene el pivote en una esquina → los cometas corridos (+50, −50, +50) cm, "llegan arriba a mi izquierda". Costó tres vueltas: la foto de Beltrán en visor fue la pista.
- La caída del final (65–69) era el MSAA volviendo a 4x en `StageDone`.
- Herramientas de medición: `instalar_medir.sh`, `medir_v4.sh` (notas por `set BP_AttractWorld_SC_C bDebugNotes True`), `medir_app.sh` (ms de GPU `App=`), `medir_cortes.sh` (`DbgCut` 0/1/2/3/5 apaga partes de la capa). Capturas del visor: `adb exec-out screencap -p`.

Pendiente: su pasada en visor (puntos bajo el hang, trama, inicio); el paquete incluye niveles de control (`V4x`, `V4d`, `Test_Breath`) que se pueden sacar de la variante; guion §7.4; commit.

**Why:** Beltrán eligió Contraluz y la llevó a V4 en visor; es la base del Attracting nuevo.
**How to apply:**
- no empaquetar ni instalar sin su orden: [[no-empaquetar-sin-orden]];
- cada cambio: Simulate + capturas al teléfono, y medir en el Quest cuando él lo pida;
- las otras versiones (A-H, V2, V3) quedan para comparar: no borrarlas.

Historia corta: 11-16 A Cordillera/B Sol/C Espiral ("bien horribles", se quedan) · 11-17 D Contraluz, E Velos, F Astro (análisis Fable), G Skyspace, H Capullo · elegida Contraluz → V2 (14–36 fps) → V3 (72 fps pero "horrible": color por vértice) → V4 sobre el valle de Breath.

Relacionado: [[attracting-sera-instrumento]], [[fotos-de-avance-al-telefono]], [[estado-2026-10-27-arpa]], [[mind-tres-versiones-2026-11-16]].
