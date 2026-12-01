# TK-42 · MEC · ERASER como MODO goma (Beltrán, después de probar el lab v2)

## Pedido
1. Al seleccionar ERASER, la goma **queda aplicada** (modo) y se suelta cualquier pincel: la tecla ERASER queda seleccionada y la del pincel deja de estarlo.
2. Sobre la perla del mando aparece un **orb** simple, ~1,6× la perla, que la envuelve: el mando es una goma.
3. Tocar un pincel o un color **sale** del modo: el orb se va y la perla vuelve al color del pincel.
4. Los clics, los de la paleta original.
Se arma en el lab; después se integra en Draw. Estado en **una variable clara (`bModoGoma`) con un único escritor**.

## Diseño (mínimo, sin tocar el arte V7)
- **`bModoGoma`** (bool) en `BP_ObjetosLab_SC`. **Único escritor: `Paleta`.** Entra con el flanco de entrada a la zona ERASER. Sale al elegir un pincel (lo selecciona) o al tocar un color (vuelve el pincel que había: `BrushAntes`).
- **Tecla ERASER seleccionada:** mientras dura la goma, el lab (que ya es el único escritor del estado del arte) mantiene `HoverUndo` en true: la tecla sube y brilla, y la pinta `V7PalTick` sin cambios. **Pincel suelto:** `SelectedBrush` = −1 (el anterior queda en `BrushAntes`).
- **Orb:** `OrbR`/`OrbL` = `SM_Mando2Perla_SC` a escala 1,6, hijos de `Punta`/`PuntaL` en la plantilla (siguen a la perla sin tocar LabInit). Visible si `bModoGoma` y la perla de ese mando se ve. La visibilidad la escribe `PerlaTinte`. Material: placeholder `MI_TB_Tip` hasta que llegue `MI_OrbGoma_SC` (MAT).
- **Clics:** los de siempre. `VR_click1` al entrar a ERASER (ya estaba) y al cambiar de pincel o color. Al salir de la goma tocando un color, suena el clic aunque el color no cambie (ese toque cambia el estado).
- **Para Draw:** la lógica queda en `Paleta` (zona → estado). En Draw la escribiría `BP_TBPaletteV7_SC.V7ArtSense`, con la misma regla.

## Estado (03:15)
- Aplicado en el lab: `bModoGoma` (único escritor `Paleta`), el orb A "guijarro sellado" (cuerpo y cara de ART colgados de cada perla, material del mando, escala 1) y `OrbAnim` como único escritor de la pose y la visibilidad del orb, con la curva del LEEME (ver TURNO 02:20 y 03:05). Sin verificar en PIE.
- **Nombre de la variable para QA:** se llama exactamente **`bModoGoma`** (`list_variables`). Por `get_properties` se lee con ese nombre (en el PIE de TK-42 dio `"bModoGoma": false`). En el DSL, sus nodos son `Variables|Default|GetModoGoma`/`SetModoGoma` (sin la `b`). **No se puede escribir por `set_properties`**: hasta ahora solo se escribieron variables editables por instancia, y esta no lo es a propósito (no es una perilla). Para que QA la fuerce sin pasar por el ERASER hay dos opciones: marcarla editable por instancia en una categoría `Debug` (sale en Details), o que QA dispare la entrada con la punta sobre el ERASER.
- **Refactor preparado, NO aplicado** (`src/mec/tk42c_refactor.py` → `out/tk42c_dsl.json`): `OrbPieza(C, P, Xab, Rab)`, 465 caracteres, con la curva de una pieza; `OrbAnim(Dt)`, 1.623 caracteres, con 4 llamadas y la visibilidad (antes ~11.000: 188 s de escritura). Misma curva, verificada contra la tabla del LEEME. **Solo se aplica si QA o Beltrán piden un cambio del orb**, en 4 llamadas separadas (crear la función y sus parámetros → escribir `OrbPieza` → vaciar `OrbAnim` → escribir `OrbAnim`), sustituyendo el id de `bModoGoma` desde `out/tk42_ids.json`.
