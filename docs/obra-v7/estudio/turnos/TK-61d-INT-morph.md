# TK-61d · INT · El BP deja pasar el morph de MAT (TK-61b/c)

- **Turno:** 12:58–12:59.
- **`BP_MindClaro_SC`** (guardado; cambios en `Test_QuestCtrl`):
  - defaults `FlowMix` 0 → **0,6**, `FlowAmtCm` 30 → **15**, `FlowSpeed` 1 → **0**; `FlowTone` y `SlideK` sin cambio. `FlowSize` ya no se escribía (TK-60b).
  - perilla nueva **`SmallHideR`** (m, 5-Avance, editable, **0**), escrita en `MCWriteMasas` a las capas activas (las 5 Rep con el túnel, las 7 viejas sin él). Fuente: `src/tk61d/dsl/MCWriteMasas.dsl.txt`.
  - **La descripción no se pudo poner:** `set_variable_tooltip` no existe en el MCP. Queda en el tracker: "esconde las esferitas chicas: probar 0,15-0,30".
- **Nivel:** `Test_V7Mind` sin tocar (17 actores, no sucio).
- **PIE:**
  - MID de `RepMid`: `FlowMix` 0,6, `FlowAmtCm` 15, `FlowSpeed` 0, `SmallHideR` 0, `SlideMix` 1.
  - **Morph:** con el avance congelado (`AdvanceCm` 1116 fijo), dos capturas a ~2,5 s cambian de forma: diferencia media 8,8, 21 % de los píxeles (`tk61d_morph_ab.png`).
  - **`SmallHideR` 0,2** (`tk61d_hide_0_02.png`, a la izquierda 0, a la derecha 0,2, el mismo `AdvanceCm`): el MID lo recibe, pero **las esferitas que identifico siguen ahí**: el bulto arriba a la izquierda y la bolita a la derecha. La diferencia entre las dos (media 10,5) es sobre todo el morph. O esas esferas tienen más de 0,2 m de radio, o el material no las alcanza. Probar 0,3 en el visor.
  - Vuelta a 0 (solo PIE). 0 `Accessed None`.
- Capturas en `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`.
