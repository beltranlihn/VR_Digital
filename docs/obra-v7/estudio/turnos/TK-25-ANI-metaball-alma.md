# TK-25 · ANI · metaball de malla en `V7_Entering`: cruce con el aro del pacer y con Alma (V7-209)

> Encargado por el director a ANI a las 11:09 (la fila V7-209 era de MEC). Duda de Beltrán relacionada: **D12**.

## Plan
- **Objetivo:** medir, sin tocar la mecánica, dos cruces del metaball de malla (`Entering_Blob`, `bMeshMode` true, **opaco**) en la copia `V7_Entering`:
  1. **Alma ↔ blob.** La Alma nueva (piel `BP_AlmaV7_SC`) también es **opaca**: donde se superpone, tapa al blob (la de la Obra era translúcida y se mezclaba).
  2. **Aro del pacer ↔ blob.** El pacer está en el mismo centro que el blob (380, 0, 157). Al exhalar, el aro se ve por delante de las partes del blob que quedan detrás de su plano. **No se toca** (es la mecánica): solo se mide y se muestra.
- **Tareas del tablero:** V7-209.
- **Riesgo:** A si hay que mover un TargetPoint (celda de la obra); B si la medición da sin superposición y no se modifica nada.
- **Revisión previa de REV:** **APROBADO** (director, ~11:40) con dos condiciones, incorporadas abajo:
  - **C1:** si se mueve un TargetPoint de Alma, una fila en `DECISIONES.md` con el valor anterior y el nuevo (además del acta).
  - **C2:** el radio de Alma se mide con su **escala real**: la escala de mundo del `Body` de la piel leída en PIE en cada muestra (`RelativeScale3D`; la raíz de la piel tiene escala 1, se comprueba en `tk25_poses.json`), × 50 cm de la malla. No con `size` × `Scale` calculados. La tabla anota también la escala usada.
- **Cola:** después del bloque de MEC (~13:30), justo después de TK-05b.
- **Assets que se CREAN:** ninguno.
- **Assets que se MODIFICAN:** solo si la regla de abajo lo pide: el TargetPoint `TP_sc0_alma_in` o `TP_sc0_alma_side` de `/Game/SoulCharger/ObraV7/Maps/V7_Entering` (D12: "Alma se corre, su TargetPoint, solo en la copia V7"). La Obra y su `Test_Breath` no se tocan. El metaball, el pacer y Alma no se tocan.
- **Nivel abierto que necesito:** `V7_Entering` (`is_dirty` antes del `load_level`). Al final, `Test_QuestCtrl`.

### Lo que ya se sabe sin editor (geometría, desde el ojo del asiento en (0, 0, 120))
Fuentes: `Saved/ClaudeScripts/obra/ensayo_export.json` (puntos de Entering) · tracker `BP_BreathBlob_SC.md` (blob en (380, 0, 125), `SizeCM` 220, proxy ~2,45 m) · tracker `BP_BreathStage_SC.md` (orden de la etapa).
| Qué | Dónde (cm) | Tamaño angular aprox. |
|---|---|---|
| Alma en `sc0_alma_in` | (220, 0, 125): de frente, +1,3° | radio 40 cm (`size` 0,8 × 50 × escala 1) → **10,5°** |
| Alma en `sc0_alma_side` | (140, −300, 140): a **−65°** de acimut | 40 cm a 331 cm → 6,9° |
| Blob armado | centro (380, 0, 157): +5,6° | ~16° (depende de la respiración) |
| Aro del pacer | mismo centro que el blob, plano vertical | — |

Orden en el tiempo (tracker de la etapa): Alma aparece en `alma_in` y da la bienvenida (VO_10) **con el blob todavía sin aparecer**. En `StageIntro` pasan dos cosas en el mismo cuadro: Alma viaja a `alma_side` (`TravelTime` 3 s) y el blob empieza a entrar (`BlobAppear`, morfeo de 4 s desde tamaño 0). En la despedida Alma vuelve a `alma_in`, pero el blob ya salió (`StageOutro`).
→ **Hipótesis:** el único cruce Alma ↔ blob es durante el **primer ~1,2 s del viaje**, cuando Alma todavía está a menos de ~27° del eje y el blob es chico. Este turno la confirma o la desmiente con números.

### Pasos
1. `get_current_level`, `IsPIERunning`, sucios; `is_dirty` → `load_level V7_Entering`. Contar actores (esperado 26).
2. Leer y anotar las poses de mundo de `TP_sc0_alma_in`, `TP_sc0_alma_side`, `Entering_Blob`, el pacer y `PlayerStart` (el script de abajo lo vuelca a `out/ani/tk25_poses.json`). Si difieren de la tabla, se recalcula antes de seguir.
3. PIE (`Speed` 1, sin tocar banderas). Muestreo por log, sin escribir nada: en cada llamada (cada ~0,5 s, desde `ENSAYO: StageIntro` hasta 5 s después), `get_properties` del mundo de PIE:
   - piel: posición del `Body` y su escala de mundo, `Presence`;
   - blob: escala del actor (`BlobApplyEnv` la lleva de 0,001 a su tamaño) y `bHidden`;
   - Driver: `AppearT`, `bTraveling`, `TravelT`.
   Con eso, `tools`-free: para cada muestra, separación angular entre los centros vista desde (0, 0, 120) contra la suma de los radios angulares. **Superposición = separación < suma.** Se escribe la tabla `out/ani/tk25_cruce.csv` (t, separación, rAlma, rBlob, superpone).
4. Exhalación y aro: con el ensayo en marcha (pacer corriendo, ~30 s después de `StageBegin`), `CaptureEditorImage` en dos momentos (inhalar y exhalar), recortadas al viewport. Son para Beltrán; el pacer no se toca.
5. StopPIE.
6. **Regla de decisión (D12):**
   - Si la superposición dura **≤ 1,5 s y ocurre solo mientras el blob tiene menos de la mitad de su escala final**: **no se mueve nada**. Se anota y se muestra en captura (Alma saliendo, el blob naciendo).
   - Si dura más, o pasa con el blob armado (por ejemplo, si Alma está en `alma_in` con el blob visible): se corre **solo el TargetPoint que se superpone**, **en Y (lateral), lo mínimo** para que la separación supere la suma de radios + 3°, sin cambiar X, Z, giro ni escala, **máximo 1 m**. Antes y después se leen su transform y los 44 valores del blob (sin cambios). Si hace falta más de 1 m, no se mueve: se anota como duda nueva para Beltrán.
   - El pacer y el blob nunca se tocan.
7. Si se movió un TP: guardar `V7_Entering` con su ruta; **fila en `DECISIONES.md`** (C1: TP, transform anterior → nuevo, motivo con la tabla); repetir el paso 3 una vez para confirmar.
- **Duración estimada:** 25 min.
- **Cómo se verifica dentro del turno:** la tabla de cruce (paso 3) antes y, si hubo cambio, después; conteo de actores igual; `Accessed None` = 0; 2 capturas del aro.
- **Punto seguro de corte:** después del paso 5 no se modificó nada; el cambio de TP (paso 6) puede ir en otro turno.
- **Vuelta atrás:** el transform anterior del TP, anotado en el acta.

### Script del paso 2 (lectura, sin escribir nada en el nivel)
`VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/tk25_poses_mcp.py`.

## Acta
- **Al empezar:** …
- **Hecho:** …
- **No hecho:** …
- **Conteo de actores** (`V7_Entering`): … → …
- **Guardado con rutas explícitas:** …
- **Paquetes que quedan sucios y por qué:** …
- **Banderas de prueba en normal:** sí/no
- **Nivel abierto al devolver:** `Test_QuestCtrl`
- **Evidencia:** `out/ani/tk25_poses.json`, `out/ani/tk25_cruce.csv`, capturas en `ObraV7/caps/`
- **Lo que necesita el siguiente:** …
