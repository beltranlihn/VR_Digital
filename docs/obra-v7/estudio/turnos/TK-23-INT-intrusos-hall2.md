# TK-23 · INT · qué hay delante de la cámara en Hall2 (foto de QA) y ocultar lo viejo

## Plan
- **Objetivo:** identificar con datos, no a ojo, los 4 objetos de la foto buena de QA (`VR_Test/Saved/ClaudeScripts/ObraV7/caps/v7_hall2_alma_HR_1920.png`): (1) el panel vertical curvo blanco y durazno muy cerca, (2) la línea vertical fina en el centro, (3) los arcos de luz de la izquierda, (4) la esfera blanca translúcida abajo. Después, ocultar con `V7Off` lo que sea viejo.
- **Riesgo:** B en la parte 1 (solo lectura en PIE). A en la parte 2 si hay que ocultar algo en `V7_Hall` o en el persistente (los dos tienen instancias de BP colocadas). **Revisión previa de REV:** APROBADO CON NOTAS (notas/REV.md, "Revisión TK-23"), aplicadas al script: **R23-a** cada actor con su **nivel**, la cuenta de actores por nivel del PIE y los directores del Hall vivos; lo de fuera de `ObraV7/` no se toca. **R23-b** componentes visibles con su malla y material, no solo bounds. **R23-c** control positivo: en la lista tiene que aparecer la ameba azul de arriba a la izquierda (alma del Hall o la piel de Alma); si no aparece, la lectura no vale. **R23-d** no se oculta nada con función o dueño en la V7 (sensor, UserTool, HUD, almas, Alma, haz, portal): va a su dueño.
- **Antes (director, a mano):** quitar los 6 subniveles heredados de `L_SoulCharger_V7` (lista y verificación en `notas/INT.md`, Traspasos). TK-23 corre después.
- **Parte 1 · Identificar (5 min, solo lectura):** con `L_SoulCharger_V7` abierto, `DebugStart` 3 en la instancia del director **sin guardar** (como QA). `src/tk23/cerca_camara.py` arranca el PIE, espera `TourT` 5 (el momento de la foto) y lista:
  - los actores **visibles** (`bHidden` false) cuyos bounds quedan a menos de 3 m de los ojos o delante, con clase, nivel, distancia, avance, lateral y tamaño;
  - los "hilos": bounds de menos de 8 cm de ancho y más de 1,5 m de alto, delante y cerca de la línea de mirada (para el punto 2).
  Para el PIE y deja `DebugStart` en −1 (se relee). Salida: `out/tk23_cerca.json`.
- **Lo que espero encontrar (hipótesis, se confirma con la lista):**
  1. Con `DebugStart` 3 el pawn queda en `TP_hall_pawn`/`StopDoor`, a 1,5-2,5 m de la puerta de Hall2 (x −833), y la foto mira a través del vidrio. El panel curvo puede ser el canto de la hoja de Hall2 (`Puerta`, 336 × 4 × 336) o el labio de la cápsula, o una pieza del sensor o del timbre viejos (`BP_BioSensorArt_SC`, `BP_BellArt_SC`, que nacen ocultos y los muestra el Hall en los pasos 6 y 12).
  2. La línea fina: el haz (`BP_LightShaft_SC` con la escala vieja), una costura de `Cielo`/`Boveda` o un `TextRender`/plano de canto.
  3. Los arcos: las ondas de un sensor (`M_BioSensorWaves_SC` del viejo, o `M_Sensor4Waves_SC` del nuevo de MEC) o el anillo del timbre viejo.
  4. La esfera: la niebla `BP_HallFog_SC` (esfera de 6 m pegada al ojo: no sería "una esfera abajo"), el orbe `BP_SensorOrb_SC` o un fantasma.
- **Parte 2 · Ocultar lo viejo (5 min, si la lista lo pide):** con PIE detenido y el nivel dueño abierto (`is_dirty` antes), a cada actor **viejo y visible**: quitarle `hall_arch` si lo tiene (C13-1), ponerle `V7Off` + `bHidden` y `bVisible` false en sus componentes (como en TK-13). Si es de la V7 (Hall2, portal, sensor nuevo, Alma V7), **no** se toca: se anota para su dueño (ART/MAT/MEC/ANI). Censo antes y después, guardar con ruta explícita, y foto de nuevo con `bPhotos` (sin guardar el director).
- **Cómo se verifica:** la lista identifica los 4 objetos; después de la parte 2, 0 actores viejos visibles en esa pose; humo V7 OK (V5 = 0).
- **Duración:** 10-15 min. **Corte seguro:** después de la parte 1 (solo lectura).

## Acta (devuelto 11:22)
- **Al empezar (11:12):** `Test_QuestCtrl`, PIE no, 0 sucios. Los subniveles heredados ya no estaban (los sacó el director).
- **Lectura** (`L_SoulCharger_V7`, `DebugStart` 3 sin guardar, PIE hasta `TourT` 5 = fase 9, Hall en modo 1 paso 9; `out/tk23_cerca.json`, `out/tk23_visibles.json`):
  - Niveles en el PIE: el persistente V7 + las 6 celdas `V7_*` (SCTour0-5) y **ningún `Test_*`**. **Un solo director del Hall:** `V7_Hall:BP_HallDirectorV7_SC_C_0` (R23-a).
  - Control positivo (R23-c): aparecen las 5 almas del Hall (`BP_ProtoSoul_SC_C_0..4`, a ~2,1 m), entre ellas la azul de arriba a la izquierda.
  - Ojos en (−570, 0, 197) mirando a +X. Visibles delante, a menos de 3 m, con malla y material (R23-b):
    1. **Panel vertical curvo** (lo más probable): los fantasmas del Hall `V7_Hall:BP_GhostPlayer_SC_C_1/_2`, a 1,5 m y a la altura de los ojos. Su `PropR`/`PropL` es `SM_DrawPalette_Base_SC` con `M_Ghost_SC` y, de canto, se ve como una tira vertical. Son de la Obra y tienen función en la V7 (`GhostTick` del director): **no se tocan**. Queda para revisar por qué un fantasma detenido sigue mostrando su prop en el paso 9 (en la Obra, el fantasma del Hall está en el mismo lugar).
    2. **Línea vertical fina:** `V7_Hall:BP_LightShaft_SC_C_0.Beam` (`SM_ShaftCylinder`, `M_LightShaft`), el haz, en x 0, justo en el eje de la mirada. Es de la V7 (MAT, M3): **no se toca**. MAT juzga su ancho y largo.
    3. **Arcos de luz a la izquierda:** `BP_UserTool_SC_C_0.Waves` (`SM_BioSensorWaves_SC`), las ondas del sensor de la herramienta del usuario (persistente). Es de la V7 (MEC, sensor): **no se toca**.
    4. **Esfera blanca abajo:** `BP_HUDSister_SC_C_0.Body` (`SM_AlmaSphere`, `MI_HUDSister_SC`), el alma hermana del HUD, a la altura del pawn (persistente). Es de la V7 (MEC, HUD2): **no se toca**.
  - 🔴 Las piezas 3 y 4 (y la herramienta) están a la altura de la **raíz del pawn**, 1,2 m debajo de los ojos, porque en el PIE de escritorio no hay mandos ni visor que las lleven. En el visor no están ahí. Esta foto no sirve para juzgarlas: va a QA.
  - **Nada viejo y visible:** los 12 `V7Off` siguen ocultos y no apareció ningún actor de `Test_*` ni del Hall viejo cerca de la cámara.
- **Parte 2 (ocultar):** **no hizo falta.** Todo lo que aparece tiene dueño en la V7 (R23-d). 0 actores tocados.
- **Censo:** `L_SoulCharger_V7` 65 actores antes y después (64 de TK-01 + `BP_AlmaV7_SC_C_0` de ANI); `V7_Hall` sin cambios. Nada borrado ni oculto.
- **Guardado:** nada. `DebugStart` volvió a −1 y se releyó del disco. `save_assets` del persistente devolvió false, pero el disco ya tenía −1 (nunca se guardó el 3) y `is_dirty` da false.
- **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido, 0 sucios (`L_SoulCharger_V7`, `V7_Hall` y `Test_QuestCtrl`).
- **Traspasos:** MAT (el haz en el eje de la mirada desde `PlayerStart`) · MEC (ondas y hermana del HUD en el PIE de escritorio; verlas en el visor) · QA (sacar la foto del Hall con el visor o con la cámara a la altura de los mandos) · INT/REV (el prop del fantasma detenido, a confirmar con una foto con `bGhostsOn` false).
