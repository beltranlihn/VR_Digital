# TK-63 · INT · El viewport del editor muestra lo mismo que el juego

- **Turno:** 13:55–14:02 (empecé 14:00).
- **Niveles:**
  - `Test_V7Mind` estaba sucio solo por el refresco de la reimportación de ART: lo guardé antes de cambiar de nivel, con el permiso del director.
  - El grafo se cambió con `Test_QuestCtrl` abierto (quedó limpio).
  - Vuelta a `Test_V7Mind`: **17 actores antes y después**, no sucio.
- **`BP_MindClaro_SC`** (guardado): el **Construction Script** (antes vacío) llama a `MCCapas` → `MCTunel` → `MCWrite`. Fuente: `src/tk63/dsl/ConstructionScript.dsl.txt`.
  - Son las mismas funciones que BeginPlay y Tick: un solo código, sin duplicar lógica.
  - `MCTunel`: visibilidad según `TunelRepetible` y `MostrarGotas`, `SlideMix` 1 y `SlideK` (CPD) en las Rep, y `MCHead`. `HeadCm` = posición del actor (0, 0, 122), igual que en el juego: el actor está en la cabeza.
  - `MCWrite`: todos los parámetros que el BP escribe hoy (Advance/Pulse, Ph, Swell, Glow, HazeGlow, FogDistCm, Flow*, SmallHideR y el cielo), con el estado en reposo (`AdvanceCm` 0, ca 0).
  - Corre cada vez que se toca una perilla en Detalles, así que el viewport se actualiza al cambiar un valor.
  - **`Neck*`:** el BP no los escribe, ni en el juego ni en el editor. Son defaults del material (MAT es el único escritor), así que en el editor se ven igual que en el juego.
- **Viewport (sin PIE):** las 7 viejas ocultas, `Drops`/`RepDrops` ocultas, `RepNear`/`RepMid`/... visibles con su MID. Cámara del editor en la cabeza (0, 0, 122), mirando a +X. Captura: `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/tk63_viewport_vp.png`. Se ve el túnel, sin gotas ni tallos largos.
- **PIE (que no se rompió nada):** las mismas visibilidades; MID de `RepMid` con `SlideMix` 1, `UseHeadCm` 1, `FlowMix` 0,6 y `AdvanceCm` avanzando; `ShapeClock` avanzando. 0 `Accessed None` y 0 errores de Blueprint.
- **Opcional (el avance en el editor con el tiempo real): no se hizo.** Haría falta Tick en el editor, y eso también corre la ameba (dibujo a un render target) y las motas del fluido. No es barato ni seguro. El viewport muestra la foto quieta correcta.
- **No probado:** conmutar `TunelRepetible` desde Detalles en el editor. Ensuciaba el nivel; por diseño el Construction Script se vuelve a correr y aplica.
