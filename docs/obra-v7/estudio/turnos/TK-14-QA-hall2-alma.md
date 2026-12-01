# TK-14 · QA · V7-107b (Hall2 y el portal colocados) + Alma V7 (A3, A4)

## Plan
- **Objetivo:**
  - (a) V7-107b: la cáscara vieja del Hall sigue oculta 3 s o más después del paso 4 (REV C13-1). El largo del haz, en captura. El Hall2 lado a lado con la Obra. La prueba de cabeza con el portal a la vista.
  - (b) Alma V7, después de TK-07 de ANI: prueba de cabeza con A3 (Alma puede orientarse; su posición queda fija) y A4 (cuándo arrancan VO_11, VO_16 y VO_22 contra la Obra).
- **Tareas:** V7-107 (resto) y la prueba de Alma de la ola 2.
- **Riesgo:** B (PIE y lectura). Única escritura: `DebugStart` en la instancia del director (V7 y Obra), que se devuelve a −1, se relee y **no se guarda**.
- **Assets que se crean / modifican:** ninguno guardado. Los sucios ajenos (`BP_HallDirector_SC`, `BP_HallLights_SC`, o los que diga el director al dar el turno) no se tocan.
- **Niveles:** `L_SoulCharger_V7` y, para el lado a lado, `L_SoulCharger_Obra` (con `is_dirty` antes de cada `load_level`).
- **Scripts:** `src/qa/hall_oculto.py` (arranca el PIE él mismo) · `src/qa/prueba_cabeza_min.py` con `SOLO_POSICION` (A3) · capturas por `CaptureEditorImage` → `tools/obra_v7/caps.py`.
- **Corridas:**
  1. V7, `DebugStart` 1 → `hall_oculto` (paso 4, lecturas a +0,5 / 3 / 6 / 10 s; captura del haz a +3 s).
  2. V7, `DebugStart` 9 → prueba de cabeza con el portal armado y a la vista (paso 25-27, antes de la caminata).
  3. Lado a lado: V7 y Obra con el mismo `DebugStart` (1 y 3: inicio del Hall y Alma adentro), captura de cada uno a la misma `TourT`. Hoja con `caps.py hoja`.
  4. Alma (si ya está TK-07): V7, `DebugStart` 10 (Entering, apertura) → prueba de cabeza con `SOLO_POSICION`. A4 sale del humo, fuera del turno: `smoke_obra_v7.py --comparar` (y a Speed 1 si alguna voz se corre más de 0,25 s a Speed 4).
- **Duración:** 30 min (tope 40). **Corte seguro:** después de cualquier `StopPIE`, con `DebugStart` en −1.

## Acta (devuelto 06:35)
- **Al empezar (06:27):** `Test_QuestCtrl`, PIE detenido, `Test_QuestCtrl` sin cambios pendientes. En paralelo corría un humo `-game`.
- **Hecho:**
  1. **C13-1, la cáscara vieja oculta:** **PASA** (`out/hall_oculto_v7.json`).
     - Los 12 actores con `V7Off` tienen `bHidden` = true a +0,5, +3, +6 y +10 s del paso 4 (paso 4 a `TourT` 39,1; a +10 s ya es el paso 8).
     - `hall_arch` solo lo conserva `BP_LightShaft_SC_C_0` (el haz), visible, como se esperaba.
     - REV N3: en el PIE hay **1** `BP_HallDirector*`, la hija de `V7_Hall`. El `Test_Hall` original que el editor carga como subnivel no entra al PIE.
  2. **Prueba de cabeza con el portal** (`DebugStart` 9, desde el paso 26): **PASA**, instrumento válido (`out/cabeza_v7_portal.json`). `BP_PortalV7_SC` (`Aro`, `Membrana`) y las 11 mallas de `BP_Hall2_V7_SC` quietos.
     - Límite: la prueba duró hasta la fase 6 de Entering. Alma cruzó de celda durante la prueba (deriva de 380 cm), así que en esta corrida no se puede juzgar a Alma.
  3. **A3, Alma V7** (`DebugStart` 13, fase 6 de Entering, PT 4): **PASA**, instrumento válido (`out/cabeza_v7_alma.json`). `BP_AlmaV7_SC.Body`/`Motes` se mueven solos unos 7 cm (flota); `BP_Alma_SC` (el `Driver`) y el aura quietos. Ninguno acompaña a la cabeza.
  4. **A4 y V6** en el humo V7 a Speed 4 (`Smoke/smoke_v7_20261123-062611.json`, fuera del turno): **OK**.
     - 7 "piel lista", 0 `ALMA V7 AVISO`, `TestOnly descartados = 26`, V1-V5 OK, 0 errores.
     - VO_11 +0,01 s · VO_16 −0,37 s · VO_22 −0,02 s contra la Obra. Las otras 20 voces de etapa también dentro de 1 s.
     - El −0,37 de VO_16 ya estaba antes de Alma (TK-11: −0,38): no lo causa Alma.
  5. **Capturas:**
     - buena: `caps/v7_hall2_alma_HR_1920.png` (HighResShot 1920×1080 del director con `bPhotos`, `DebugStart` 3): adentro de Hall2, con Alma V7 y las ondas del sensor;
     - de trabajo: `caps/hoja_tk14.jpg` (`CaptureEditorImage`, baja resolución).
     - En la buena se ven un panel vertical curvo cerca de la cámara y una línea vertical muy fina en el centro (¿el haz?). **No los identifiqué**: van para REV y ART. El largo del haz lo juzga Beltrán en el visor.
- **No hecho:** el lado a lado Hall2 contra la Obra con capturas buenas. `CaptureEditorImage` sale a 1280×421 (las dos pantallas juntas) y solo hay una foto buena (`bPhotos` sacó una sola, a `TourT` ~5). Queda pendiente con `bPhotos` en la Obra y en la V7 al mismo `DebugStart`.
- **Guardado:** nada. `bPhotos` false y `DebugStart` −1 releídos. **Sucios ajenos:** los 5 de INT, sin tocar. `L_SoulCharger_V7` descartado.
- **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido.
