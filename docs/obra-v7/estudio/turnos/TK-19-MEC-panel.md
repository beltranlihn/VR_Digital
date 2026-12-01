# TK-19 · MEC · panel de instrucciones (`BP_InstrPanelV7_SC`) en Entering, Recognizing, Attracting y Surrounding

## Plan
- **Objetivo:** la línea de texto del guion V5 (§7.0b) sobre el panel aprobado, que vive lo mismo que el fantasma de su etapa. Ficha 6 de `notas/MEC.md`; `GUION-V7.md` §5.1 (NAR); D21 confirmada por el director.
- **Tareas:** V7-301 (P0: el panel estático con fundido del texto; el armado de 1,6 s lo integra ANI en V7-302).
- **Riesgo:** A (actor nuevo con Tick en 4 celdas). **Revisión previa de REV:** pendiente.
- **Depende de:** mallas del panel (TK-09: `SK_PanelInstr_SC` y `SM_PanelInstr_SC` en `ObraV7/Modelos/PanelInstr/`) · materiales de MAT (`M_PanelInstr_SC`, `M_PanelInstrLamina_SC` con `TextoTex`, `TextoOpacidad`) · **`V7Panel` de INT** en el director (V7-207/V7-301): llama `Show(K)` cuando `GhostTick` enciende el fantasma de K (`StageBegin` + `Panel_Retardo` 0,5 s) y `Hide()` con el primer gesto (`GDoneK`), con `Panel_Tope[K]` o al salir de la fase 6. **MEC no edita `BP_ObraV7_SC`.**
- **Textos (hechos sin editor, 06:15; rehechos 06:40 por R19-a de REV):** `VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/panel_txt/T_PanelTxt_{Entering,Recognizing,Attracting,Surrounding}.png`, generados con `gen_panel_txt.py` desde la tabla de NAR: **2048 × 1024** (potencia de 2: con mips; se dibujan a la escala de la ventana de 1,9:1 y se reescalan en vertical, así la UV los estira de vuelta sin deformar la letra), R = cobertura, una línea centrada en el tercio de arriba, Avenir, mayúscula de 3,52 cm, largo 63 a 87 cm (≤ 100). Revisado a ojo: se lee derecho.

### Qué se construye
1. **Importar** las 4 texturas a `/Game/SoulCharger/ObraV7/Textures/PanelInstr/` (sRGB ✗, compresión que conserve el canal R) y **verificar que cada una tenga más de un mip** (R19-a: sin mips el texto titila en el Quest) y crear 4 instancias `MI_PanelInstrLamina_<Etapa>_SC` de `M_PanelInstrLamina_SC` con `TextoTex` (si MAT no las creó).
2. **`/Game/SoulCharger/ObraV7/Blueprints/BP_InstrPanelV7_SC`** (nuevo, con el nivel neutro), diseño mínimo:
   - componentes: `Panel` (`SM_PanelInstr_SC` en P0; el SK en P1), sin colisión, sin sombras;
   - **contrato con INT** (`notas/INT.md`, Traspasos; confirmado en `notas/MEC.md`): `Etapa` (int, instance-editable: 0 / 1 / 3 / 4) · `bShown` (bool, solo lectura para afuera) · `Show(K)` (parámetro **`K`**, int) · `Hide()`. Esas cuatro **sin categoría** (el DSL de INT las lee como `Class|BPInstrPanelV7SC|GetEtapa` / `GetShown`). `V7Panel` decide **cuándo** y llama solo en los cambios; el panel decide **cómo** y es el único escritor de su visibilidad, su MI, `TextoOpacidad` y su fundido. No lee input ni la Partitura;
   - `FadeTime` (variable pública sin categoría, 0,4 s por defecto): **el tiempo vive en la Partitura** (`Panel_Fade`, regla de oro 4). Como TK-19 va antes que TK-21, el panel no lee la Partitura: en TK-21 `V7Panel` le escribe `Panel_Fade` a `FadeTime` antes de llamar `Show`/`Hide` (único escritor de `FadeTime`; el panel solo lo lee). Estado interno: `TextoT` (0..1);
   - `Show(K)`: si `K` = `Etapa` o `K` < 0, pone la MI de su etapa en el slot 1, muestra el actor y sube `TextoOpacidad` de 0 a 1 en `FadeTime`; `bShown` true. `Hide()`: la baja a 0 y oculta el actor al llegar; `bShown` false. Llamar dos veces seguidas no hace nada distinto. El Tick solo corre mientras `TextoT` cambia;
   - el armado de P1 (ANI, `BPC_ArmadoV7_SC`) entra **dentro** de `Show`/`Hide` sin cambiar esta API;
   - **pasivo**: no lee input, no conoce al pawn ni a la cámara, no se mueve (es fijo en el mundo). Tracker `BP_InstrPanelV7_SC.md` en el mismo turno.
3. **Colocar** uno en cada celda con panel (`V7_Entering`, `V7_Recognizing`, `V7_Attracting`, `V7_Surrounding`) en un TargetPoint nuevo `sc<K>_panel` (K = 0, 1, 3, 4): a 1,5 m del ojo del asiento, con +Y local hacia el usuario (LEEME del panel), en el tercio de arriba de la vista y sin tapar a Alma ni al fantasma (captura desde el asiento en cada celda). Oculto al empezar.
4. **Sin panel** en el Hall, en Loving ni en SAVE (§5.1). Los fantasmas siguen con `bShowText` false (el texto va en un solo lugar).

### Verificación
- Con `V7Panel` de INT: PIE de cada etapa con `DebugStart`, sin `bAuto` y con el gesto real (las recetas de TK-20, TK-16 y TK-18): el panel entra a `StageBegin` + 0,5 s junto con el fantasma y **se va con el primer gesto real**, junto con el fantasma (log de los dos con tiempos). Sin el gesto, se va a los 20 s (`Panel_Tope`).
- Prueba de cabeza (±40°, ±20 cm): la pose de mundo del panel no cambia.
- Legibilidad: captura desde el asiento, recorte ×2 del texto en cada etapa.
- Una sola fuente de instrucciones por etapa: voz + fantasma + panel, coordinados por el director; ningún otro tutorial en la celda (censo).
- Una sola capa translúcida grande a la vez: el velo está cerrado en la fase 6 (`GUION-V7.md` §5.1).
- Guardado con rutas explícitas; **humo V7 por QA**.

### Vuelta atrás
Apagar `V7Panel` (perilla del director) o quitar los 4 actores (ticket con conteo).

- **Duración:** 40 min (textos e instancias 10 · BP 15 · colocación y capturas 15). **Corte seguro:** BP compilado y guardado sin colocar.

### Regla de TURNO (12:53), revisada 13:44
`tk19_panel.py` no arranca PIE ni espera: cada fase es una llamada corta (`texturas`, `sondear`, `crear` y después `colocar` una celda por llamada). La verificación en PIE va con `StartPIE` aparte y lecturas cortas. El sandbox no tiene `exec`: en el turno el script se pega en la llamada.

### Script final (12:40, probado en seco OK)
`VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/tk19_panel.py`, fases `texturas` → `sondear` → `crear` → `colocar` (una celda por corrida). `crear`: variables del contrato (`Etapa`, `bShown`, `FadeTime` 0,4, `LaminaMI`, `TextoT`, `Objetivo`), funciones `Show(K)`/`Hide()`/`PanelInit`/`PanelStep(Dt)`, BeginPlay → `PanelInit`, Tick → `PanelStep` (el Tick se apaga solo al llegar). `colocar`: ojo = PlayerStart + 120, 1,5 m al frente, +25 cm, yaw = frente + 90; si la celda no tiene PlayerStart, para y pide el ojo a mano. No guarda la celda: se guarda después de la captura desde el asiento.

## Acta
- (se completa al devolver)
