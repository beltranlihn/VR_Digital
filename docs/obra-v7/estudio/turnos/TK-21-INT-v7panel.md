# TK-21 · INT · `V7Panel` en el director (V7-301, parte INT)

## Plan
- **Objetivo:** que el director diga **cuándo** está el panel de instrucciones, con el mismo criterio que el fantasma (D21, `GUION-V7.md` §5.1). Es un solo escritor de la decisión; el panel (`BP_InstrPanelV7_SC`, de MEC en TK-19) es el único escritor de su visibilidad y de su `TextoOpacidad`.
- **Depende de:** TK-19 (MEC) hecho, es decir, `BP_InstrPanelV7_SC` existe con `Etapa` (int), `bShown` (bool), `Show(K)` y `Hide()`. Sin esa clase, el grafo no compila (llama a sus funciones por tipo). Por eso va **después** de TK-19.
- **Riesgo:** A (el director). **Revisión previa de REV:** APROBADO junto con TK-19 (notas/REV.md, "Revisión TK-21"). La sonda tiene que confirmar la comparación con `Panel_Tope` (el DA lo devuelve como enteros: 20, 20, 0, 20, 20; la variable es un arreglo de float).
- **🔴 Orden por `Panel_Fade` (decisión del director):** MEC lo lee en TK-19, así que tiene que existir **antes** de TK-19. Por eso el ticket se parte:
  - **TK-21a (2-3 min, antes de TK-19 o al empezar su turno):** `add_variable Panel_Fade` (float, categoría `8 V7 Panel`, instance-editable) en `BP_PartituraV7_SC` → compilar → CDO y `DA_PartituraV7` = **0,4** → releer → guardar los 2. Con `Test_QuestCtrl` abierto; nadie más usa esa clase todavía, salvo la hija del Hall y el director, que solo la leen. NAR lo agrega a `partitura_v7_def.py` y yo vuelvo a generar `PARTITURA-V7.md`. Getter: `Class|BPPartituraV7SC|GetPanelFade`.
  - **TK-21b (después de TK-19):** el resto de este ticket. **Un solo criterio para `FadeTime` (director, 06:25):** `V7Panel` escribe `Panel_Fade` en el `FadeTime` del panel (`SetFadeTime`) justo antes de cada `Show`/`Hide`; el panel no lee la Partitura por su cuenta.
- **Assets que se MODIFICAN:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC`: 2 variables (`V7PanelK` int, CDO −1 · `bV7PanelOn` bool, CDO true; ninguna instance-editable, así la instancia colocada las toma del CDO; igual se releen en la instancia, como en T11-a), 1 grafo nuevo (`V7Panel`) y `V7Flow` (grafo mío de TK-11) vaciado y reescrito con una línea más (`(CallFunction|V7Panel)` al final). `TickAll` no se toca.
- **Nivel abierto:** `Shared/QuestController/Test_QuestCtrl`.
- **Fuentes:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk21/dir_V7Panel.dsl`, `dir_V7Flow.dsl`.
- **Lógica de `V7Panel`** (por estado, cada cuadro; llama solo en los cambios, latch `V7PanelK`):
  - `quiero` = `bV7PanelOn` y fase 6 y `Panel_Tope[K]` > 0 y `PT ≥ Panel_Retardo` y `PT < Panel_Tope[K]` y `GDoneK ≠ K`. Es el mismo `GDoneK` que apaga al fantasma (`GhostFirst`); en la Obra el fantasma corre en las fases 5-6 hasta el primer gesto. Loving tiene `Panel_Tope` 0, así que no hay panel. El Hall es la fase 9: tampoco. SAVE llega con el panel ya ido (primer gesto o 20 s).
  - Si `quiero` y `V7PanelK ≠ K`: `Show(K)` sobre el `BP_InstrPanelV7_SC` con `Etapa == K` + log `OBRA V7: panel de la etapa K`.
  - Si no `quiero` y `V7PanelK ≥ 0`: `Hide()` sobre los que tengan `bShown` + log `OBRA V7: se va el panel de la etapa K` → `V7PanelK = −1`.
- **Antes de escribir:** sonda de 1 minuto (`GetGDoneK`: ¿en qué categoría quedó?, `Class|BPInstrPanelV7SC|Show/Hide/GetEtapa/GetShown/SetFadeTime` (si `FadeTime` tiene categoría, el setter de otra clase sigue siendo `Class|…|SetFadeTime`), `GetPanelTope`, `GetPanelFade`). Si algo no resuelve, se para.
- **Cómo se verifica:** compila sin errores · `V7Flow` con una línea más (lectura) · humo V7 OK con las líneas `OBRA V7: panel de la etapa 0/1/3/4` y `se va el panel` en el log, sin la 2 (Loving) · QA y MEC prueban con el gesto real (TK-19).
- **Duración:** 15 min + el humo. **Corte seguro:** con `V7Panel` escrito pero sin la línea en `V7Flow`, nadie lo llama.
- **Vuelta atrás:** `bV7PanelOn` false en el CDO del director.
- **Para la guía (V7-406):** en el **ensayo** de cada celda (`BP_StageRunner_SC`, Play en `V7_<Etapa>`) el panel **no aparece**: lo enciende `V7Panel`, que vive en el director de la V7. Para ver el panel hay que dar Play en `L_SoulCharger_V7` (con `DebugStart` en la etapa).

- **Scripts finales (12:00), probados en seco con `src/seco.py` (OK en 4 modos):** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk21/tk21a_panel_fade.py` y `tk21b_v7panel.py` (sondas: categoría de `GDoneK` probando Default/Interno/Instrucciones/Debug, ids del panel de MEC, `Panel_Tope` como float, `Panel_Fade`; relectura en la instancia).

## Acta
(al devolver)
