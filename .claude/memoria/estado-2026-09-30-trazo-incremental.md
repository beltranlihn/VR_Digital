---
name: estado-2026-09-30-trazo-incremental
description: "Etapa de DIBUJO CERRADA por Beltrán el 2026-09-30 ('Funciona. Todo correcto.'): trazo incremental, estela, halo, punta, gatillo, TINTA que marca el largo de la etapa y aparición 'luz primero' de la paleta; noche: contrato de etapa + contenido del cuadro de resultados (BP_JourneyContent_SC) hechos; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-30T11:10:58.194Z
---

Sesión Drawing, 2026-09-30, en `L_TBTest_SC`. Beltrán probó en VR Preview y cerró la etapa: *"Funciona. Todo correcto. Damos por guardado esta etapa."* Todavía no hay commit: se hace solo si Beltrán lo pide.

**Qué quedó** (detalle en `BP_TBStroke.md` §5aa-5ad y en `BP_DrawPalette_SC.md` v3-v6b):
- Trazo incremental: 0,5 ms plano, contra 47 ms antes.
- Estela, halo y punta brillante (`TipGain` 1,5 / `TipLift` 0,06).
- Gatillo animado: `TrigStep` lee `IA_TB_Pressure_R/L` por Enhanced Input. La tecla XR en Quest da 0.
- Deshacer/rehacer se abren según su tamaño.
- **TINTA:**
  - director 10 TINTA, `InkMeters` 30 m = largo de la etapa;
  - al agotarse dispara `SaveSketch`;
  - arco `M_DrawPalette_Ink_SC` en verde pastel, con alto contraste.
- **Aparición "luz primero":**
  - `BPC_AppearLuz_SC` de Mesh 3D, creado en runtime, más mi coreografía de piezas;
  - espera `AppearDelay` 3 s;
  - la salida al revés reemplaza el encogido del cierre.
- `MaskFlip` para zurdo.

**Pendiente:** commit (si Beltrán lo pide), APK/Quest y la prueba zurda.

**Noche 09-30 (director: Narrativa, delegado por Beltrán; `docs/historia/PLAN-NOCHE-2026-09-30.md`):**
- ✅ Guardas de Tip: 903 errores en 5 s → 0. Venían de `BP_TBTrail_NC.TrailPush`.
- ✅ Contrato de etapa en `BP_TBDirector_NC` (`StageIntro`/`Begin`/`Outro`, `bStageDone`, `bContractTest`, entradas con curva, `Dt` ≤ 1/30). `PlaceSketch(Xf, Size)` compila, sin ejercitar.
- Todo en `BP_TBStroke.md` §5ae; `L_TBTest_SC` guardado (solo variables nuevas 0 → valor).
- ✅ T2 (11:21-11:45): `BP_JourneyContent_SC` + `M_JourneyCard_SC` en `Mechanics/Results`, colgado de `BP_ResultsArt_SC_C_0` en `Test_Results` (9 → 10 actores, guardado).
  - Probado: captura del editor y PIE de `Build` y de `SetTip`, con 0 errores.
  - Se borró la variable `Gain` del BP, que no se usaba: el brillo es el `Gain` 1,6 del material.
  - API enviada a Narrativa. Tracker `BP_JourneyContent_SC.md` y gotchas 540-542.
  - ⬜ `PlaceSketch` sin ejercitar (propuesto para la T2b de Narrativa); falta el click al oído y el visor.
- ✅ Turno en la Obra (12:58-13:10, a pedido de Narrativa): en `L_SoulCharger_Obra` las 6 ventanas del cuadro salían vacías.
  - Causa: los RT con `bAutoGenerateMipMaps`. El Canvas dibuja solo el mip 0 y a 1,9 m se lee el mip 1, que es negro (gotcha 546). En el editor se veía porque las capturas eran de cerca.
  - Arreglos: RT sin mips; `Cards` con prioridad de orden 7, por encima del vidrio del tip (5); `JcBreathOne` sin división por cero con 1 ciclo; `SetBreathScores` con un arreglo vacío conserva la muestra.
  - A/B con fotos: `HighresScreenshot00030` vacío → `00038` completo. 0 errores. Guardado. Editor devuelto a Narrativa.
- ⚠ `bSynth` del componente no llega a PIE en modo tour.

**Why:** los números del sintético (`bSynth` en la instancia del EDITOR, nunca en PIE: gotcha 509) son la base de toda prueba. En VR, lo del primer segundo del Play no se ve (gotcha 511).

**How to apply:**
- Para medir: `bSynth` (y `bSynthDry` para la estela) en el editor, y devolverlo a false.
- Toda variable nueva en `BP_DrawPalette_SC` va también a la plantilla del actor hijo en `BP_TBPalette`.
- El editor lo reparte Narrativa: avisarle al soltarlo.

Relacionado: [[estado-2026-09-25-4a-pincel-tiltbrush]], [[instance-editable-nace-en-cero]], [[editor-compartido-avisar-y-tomar-prioridad]], [[linea-de-base-son-dos-pasadas]].

**Ensayo de etapa (09-30, noche, lo armó Narrativa):**
- `L_TBTest_SC` tiene **20 actores de base**: 14 + StageRunner + Alma_Ensayo + 4 TargetPoints `sc4_*`.
- El runner lleva TOUR, así que el TBDirector duerme hasta `StageIntro`, como en la Obra.
- Surrounding es la última etapa y no tiene despedida: después del Outro vienen la carga de 6 s y el reinicio.

**Pendiente (Beltrán, APK 2026-10-01):** seleccionar en la paleta y apretar el gatillo a la vez reinicia las animaciones y los pinceles. Se hace DESPUÉS de cerrar los fantasmas; el plan está en `scripts/ghost/TURNO-V2.md` §9.
