# TK-61a · INT · Ocultar los tallos con gota (MostrarGotas)

- **Turno:** 12:50–12:52. Pedido de Beltrán: quitar las tiras finas con una pelotita en la punta; le gustan los blobs medianos y grandes.
- **`BP_MindClaro_SC`** (guardado, cambios hechos en `Test_QuestCtrl`): perilla **`MostrarGotas`** (5-Avance, editable, **false**) + `GotasEstado` (Z-Estado). `MCTunel` también se dispara si cambia `MostrarGotas` y deja visibles `Drops` = (túnel off y gotas) y `RepDrops` = (túnel on y gotas). Funciona en caliente. Fuente: `src/tk61a/dsl/MCTunel.dsl.txt`.
- **`BP_MindPerf_SC.MPApply`** (guardado): las fases respetan `MostrarGotas` (el banco no vuelve a prender las gotas).
- **Nivel:** `Test_V7Mind` sin tocar (17 actores, no sucio; la instancia toma el default del CDO). 0 `Accessed None` y 0 errores de Blueprint.
- **PIE:** `Drops` y `RepDrops` ocultas, `MostrarGotas` false, `GotasEstado` false.
- **Capturas** (`VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`):
  - `tk61a_antes_despues.png`: antes (con `RepDrops`) y después. No es el mismo instante del deslizamiento.
  - `tk61a_despues_zoom.png`: el después ×2 con contraste.
  - `tk61a_capas.png`: con `Drops` oculto, tres vistas: todas las capas / sin `RepMid` / sin `RepNear`.
- **Hallazgo (no se quitó nada a mano):**
  - Con `Drops` oculto, **las tiras largas y finas desaparecen**.
  - **Quedan "pelotitas":**
    - (a) **cadenas de esferas chicas apiladas** sobre las masas: se ven con `RepNear` oculto, así que están en **Mid** (o en Floor);
    - (b) **un tallo corto con una bolita colgando** de una masa grande: se ve con `RepMid` oculto, así que está en **Near**.
  - Para sacarlas: que ART las regenere sin satélites ni tallos, o que MAT las enmascare en el shader. MAT podría usar el canal de tallo **UV4.x** (`stalk`), si esos vértices lo traen > 0 en Near y Mid. No lo verifiqué.
  - Ojo: las tres vistas no son el mismo instante (el deslizamiento se movió entre capturas aunque `AdvanceSpeed` estaba en 0), así que la asignación a una capa es por presencia, no por comparación píxel a píxel.
