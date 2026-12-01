# TK-12 · QA · V7-107: prueba del Hall nuevo (sin Hall2 ni portal colocados)

## Plan
- **Objetivo:** V7-107 en lo que se puede probar hoy. Prueba de cabeza en el Hall, en la ventana del portal y en el título. Caminata al portal (velocidad, aceleración y frenada contra el velo). Ventana A: el velo no sale negro. Lo de lado a lado con la Obra va después de V7-105 (Hall2 y el portal todavía no están colocados).
- **Riesgo:** B (PIE y lectura). Única escritura: `DebugStart` en la instancia `BP_ObraV7_SC_C_0` de `L_SoulCharger_V7`, que se devuelve a −1, se relee y **no se guarda**.
- **Assets que se crean / modifican:** ninguno guardado. 🔴 `BP_HallDirector_SC` y `BP_HallLights_SC` siguen sucios desde TK-08: **no se guardan**.
- **Nivel:** `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` (con `is_dirty` antes del `load_level`).
- **Scripts:** `src/qa/prueba_cabeza_min.py`, `src/qa/medir_caminata.py`, `src/qa/censo_mundo.py`; análisis `tools/obra_v7/analizar_caminata.py`.
- **Corridas:**
  1. `DebugStart` 9 (Alma a la puerta, paso 26) → `medir_caminata` durante unos 40 s, a lo largo de los pasos 26 a 30, a solas (la prueba de cabeza descuelga la cámara del pawn).
  2. `DebugStart` 9 otra vez → prueba de cabeza dentro de la ventana A, con el velo cubriendo.
  3. Sin `DebugStart` (normal) → prueba de cabeza con el título SOUL CHARGER y en la entrada nueva, con la caminata y la puerta.
- **Duración:** 35 min (tope: 06:05).
- **Corte seguro:** después de cualquier `StopPIE`, con `DebugStart` en −1.

## Acta (devuelto 05:37)
- **Al empezar (05:28):** `Test_QuestCtrl`, PIE detenido, `Test_QuestCtrl` sin cambios pendientes. Había un humo `-game` corriendo en paralelo (`--share 0` y después `--share 1`).
- **Hecho:**
  1. **Caminata al portal** (`DebugStart` 9; el script arranca el PIE él mismo para no perder los pasos 26 a 30): `out/caminata_v7_portal.json` → `analizar_caminata.py` **OK** (`out/caminata_v7_portal_veredicto.txt`).
     - Paso 28, de 10,1 a 18,6 s: 6,5 m (x −451 → 200).
     - Arranque de 0 a 1,0 m/s en ~2,7 s (~0,4 m/s²). Crucero a 0,97 m/s.
     - Frenada desde 17,3 s, con `Amount` del velo en 0,98 → 1,0. Hasta parar, ~1 m/s² en el perfil crudo; la ventana de 0,8 s lo suaviza a 0,53. Es lo que dice N16.
     - Con el velo no pleno: tope 1,00 m/s y 0,41 m/s². Pasa el tope de 1,2 m/s y 0,5 m/s².
  2. **Ventana A (REV T11-a):**
     - En el paso 28, `CTop` y `CHor` efectivos (MID `MID_M_TourVeil_SC_0`) = `BlancoV7` (1 / 0,92 / 0,82) mientras `Amount` sube de 0 a 1 (14,6 → 17,6 s).
     - En el paso 29 el blanco pasa al color de Entering (0,55 / 0,64 / 0,82) con `Amount` 1.
     - **Nunca negro.** `BlancoV7` en la instancia del PIE = 1 / 0,92 / 0,82.
  3. **Prueba de cabeza** (instrumento válido en las 3: la vista exacta en cada pose; el HUD y el control `StaticMeshActor_29` siguen):
     - en la ventana A, con el velo cubriendo: **PASA** (`out/cabeza_v7_ventanaA.json`). La cámara venía caminando: corrimiento de 4,3 cm, compensado;
     - con el título SOUL CHARGER, en la entrada nueva (fase 9, PT 5, `Mode` 1, `Step` 0): **PASA** (`out/cabeza_v7_titulo.json`). Los 11 títulos están quietos: `Title` del director, `BP_IntroTitle_SC`, `BP_HallTitle_SC` ×2, `Title0..4` de la hija, `TitleP` de créditos. El velo y la niebla siguen la traslación y no el giro. Las protoamebas y un Niagara salen como dudosos: giran solos (deriva de 45°), no acompañan a la cabeza.
- **No hecho:** el lado a lado con la Obra y el portal (Hall2 y el portal todavía no están colocados: va después de V7-105). La prueba de cabeza con el portal a la vista, por la misma razón.
- **Conteo de actores:** no se colocó ni se quitó nada. Solo PIE.
- **Guardado:** nada. **Sucios que quedan:** los de INT (`BP_HallDirector_SC`, `BP_HallLights_SC`), sin tocar. `L_SoulCharger_V7` se descartó con `DebugStart` en −1 (releído); `BP_ObraV7_SC` y `BP_HallDirectorV7_SC` sin cambios pendientes.
- **Banderas en normal:** sí. **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido.
- **Trampa nueva:** con `DebugStart` 9 el Hall pasa del paso 26 al 30 en unos 13 s. Pegar un script tarda más que eso, así que el script tiene que arrancar el PIE (`StartPIE` adentro de `execute_tool_script`: el mundo sigue corriendo mientras el script hace llamadas).
