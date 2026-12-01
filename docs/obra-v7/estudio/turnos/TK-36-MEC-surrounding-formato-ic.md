# TK-36 · MEC + INT · Surrounding con el formato de Inner Canvas (instrucciones con su panel) y la paleta terrazas

> Pedido de Beltrán (visor, 15:3x): *"en el dibujo quedamos en traer todo el formato de Inner Canvas con las instrucciones con su panel"*. Lo escribe MEC (15:35) leyendo la V6, porque INT está en el editor con el hang; el director se lo pasa a INT. **TK-18b queda frenado** hasta que este plan pase por REV: sus scripts sirven, pero cambia dónde entran.

## Qué hizo la V6 (leído, no supuesto)
- `docs/obra-v6/PLAN-DESARROLLO-V6.md` §1, tabla de celdas: **`V6_Surrounding` = copia de `InnerCanvas/Maps/L_InnerCanvas`** (con `BP_ICFlow_IC`, `BP_ICLink_IC`, `BP_ICSpace_IC`, `BP_ICKeyboard_IC`, `BP_ICVoice_IC`, `BP_ICTutor_IC`, `BP_ICHudKit_IC`, `BP_ICAmb_IC`, `BP_SoulHUD3D_SC`, `BP_FaceAnchor_SC`, `BP_BioHub`…). Al copiarla se quitó el andamiaje propio de IC. El guion de la etapa, `BP_StageSurrounding_V6_SC`, salió de `BP_ICFlow_IC` (`GuideTick`, `DrawTick`, `TutAct`), sin idioma, nombre, espacio de pie, enlace al PC ni PICO (`ANALISIS-V6.md`).
- Panel: `BP_InstrPanel_V6_SC`, copia de `BP_ICTutor_IC` (`ic_tutor2_dsl.py` + `ic_spec_tutor.py`): 137 × 75 cm a 150 cm, maqueta 7 = **"la maqueta de Inner Canvas tal cual: paleta a 0,91, mando a 1,8, etiquetas, mantos y `DemoStep`"** (PLAN §1.6).
- Dibujo: el plugin `SC_Draw` con **los valores de instancia de `L_InnerCanvas`** (`InkMeters` 75, disco oculto, 4 colores y 4 pinceles) (`ANALISIS-V6.md`).
- **Errores de la V6 que no hay que repetir** (`CORRECCIONES-1.md` #4-5, `SPEC-CORRECCIONES-1.md` §5):
  1. La copia traía **su propio tutorial** y encima corría la maqueta del panel: dos tutoriales a la vez.
  2. La maqueta 7 tenía **un ciclo propio** (se repetía y dibujaba un trazo nuevo por vuelta, que nunca se borraba). En IC no hay ciclo: el director llama `TutShow(k)` / `TutDemo` una vez y `OutStep` des-dibuja el trazo.
  3. **Otros colores**: la paleta de muestra tomó `SlotColorA` del **CDO** de `BP_TBDirector_NC`, no de la instancia. Tiene que ser la paleta real del nivel.
  4. Las copias de niveles **traen sus sistemas** (ambiente con tag `v6_amb` solo en BDW, etc.): hay que inventariar lo que se quita.

## Qué cambia en la V7
- `V7_Surrounding` pasa a ser **el formato IC**: la celda de IC (P0 de INT), el panel con las instrucciones y la maqueta de la paleta, el dibujo con la paleta en la mano y el mando v2.
- **El panel es la malla aprobada** `SM_PanelInstr_SC`: tiene las medidas del marco de IC (137 × 75 a 150 cm), así que el marco de `BP_ICTutor_IC` (`Frame`, `M_ICPanel_IC`) se reemplaza por ella. **La paleta es la terrazas** (TK-18b), tanto **en la mano** como **en la maqueta**.

## Reparto
### INT · la celda, el contrato y los tiempos
1. **`V7_Surrounding` desde `L_InnerCanvas`** (o desde `V6_Surrounding`, si ya trae resuelto lo de `t10_quitar_v6_surrounding.json`). Inventario de lo que se quita, con conteo: `BP_ICFlow_IC` (su lógica pasa al guion de etapa), `BP_ICLink_IC`, `BP_ICKeyboard_IC`, `BP_ICSpace_IC` (o lo que de él quede), `BP_ICVoice_IC`, **`BP_SoulHUD3D_SC` y `BP_FaceAnchor_SC` de la celda** (el HUD2 vive en el persistente: no puede haber dos de la familia, por `GetActorOfClass`), el `BP_BioHub` de la celda si el persistente ya tiene uno, ambiente (tag `v6_amb`/`ic`). **Un solo tutorial** (error 1 de la V6).
2. **Contrato de etapa con el director** (`StageIntro`/`StageBegin`/`StageRequestEnd`/`bStageDone`/`StageOutro`): un guion de etapa V7 a partir de `BP_ICFlow_IC` (`GuideTick`, `DrawTick`, `TutAct`), como `BP_StageSurrounding_V6_SC`, sin idioma, nombre, teclado, enlace ni PICO. El guion **llama** al tutor (`TutBegin` → `TutShow(k)` en cada frase → `TutDemo` una vez → `TutOut`) y a `StageIntro` del dibujo.
3. **Tiempos** (`TutAt`, voces IC_14…IC_21 + IC_26, el reloj del dibujo) a la **Partitura V7** (regla de oro 4), con NAR para las voces.
4. El escritor del gatillo del mando en la mano: hoy `FlowTick` de IC hace `QC.SetTrigger(IA_Shoot)` y `TB.TrigApply`. En la V7 hay **un solo escritor**, con el objetivo `max(IA_Shoot, IA_Hand_IndexCurl)` (decisión del director, 15:3x). INT dice si queda en el guion de etapa o en el director del dibujo V7 de MEC.

### MEC · el panel, la paleta terrazas en la maqueta y en la mano, y el mando
5. **Tutor V7** `ObraV7/Blueprints/BP_ICTutorV7_SC`, el panel de IC con la malla aprobada y la paleta terrazas:
   - **Marco** = `SM_PanelInstr_SC` (cuerpo `M_PanelInstr_SC` + lámina clara `M_PanelInstrLamina_SC`), con las medidas de IC (137 × 75 a 150 cm). Los textos y las etiquetas de IC (`M_ICText_IC`, atlas `T_ICTexts`) quedan **delante de la lámina**: la lámina es cóncava (R 1,5 m), así que van con la misma regla de profundidad que TK-32.
   - **Paleta de la maqueta = `BP_DrawPaletteV7_SC`** (TK-18b) a `PalScale` 0,91, con los colores de la **instancia** (`TBA.SlotColorA`, error 3). Mando v2 a 1,8.
   - 🔴 **El tutor de hoy mide la paleta vieja en vivo** (`ic_tutor2_dsl.py`):
     - `PlaceLabels` toma los bounds de `Color1`, `Color2`, `Brush0`, `Brush1`, `Undo` y `Redo`, y usa anclas fijas en radios de la paleta vieja (17,3; −13,08/11,78; 21,7);
     - `MantleSet` cuelga los mantos `M0..M4` (sectores de anillo) de `Base`, `Slider`, `Undo` y `Redo`;
     - `DemoStep` lleva la punta a esas teclas.
     - Con la paleta V7 esos componentes quedan **sin malla**: sus bounds darían 0. → El tutor V7 cambia **solo la geometría**: las anclas pasan a los centros de `piezas.json` (los mismos de las zonas de TK-18b), los mantos a la forma de las terrazas (la fila de colores, la de pinceles, el ERASER y el canal del tamaño; diseño con ART si un sector de anillo no calza) y `DemoStep` a los centros nuevos. **Redo no existe**: la etiqueta 4 se quita o pasa al canal del tamaño (duda para Beltrán).
     - La lógica (`TutShow`/`TutDemo`/`OutStep`, sin ciclo) y la API son las de IC.
6. **Paleta en la mano**: lo de TK-18b sin cambios. `BP_TBDirectorV7_NC` (`MountPalette` como evento → `BP_TBPaletteV7_SC`; opción c aprobada), `BP_TBPaletteV7_SC` (zonas en `PiezasRaiz`) y `BP_DrawPaletteV7_SC` (piezas, espejo P18-1), con **los valores de instancia del `TBDirector` de `L_InnerCanvas`** (`InkMeters` 75, disco oculto, 4 colores y 4 pinceles), no los de la celda de la Obra.
7. **Mando v2 en el dibujo** (receta del Tick de `tk18b_dibujo.mando`) y el **gatillo** con un solo escritor (punto 4, con INT).

## Orden
1. **INT P0**: la celda y el inventario de lo que se quita (con conteo), sin guardar hasta revisarlo.
2. **MEC P1**: `BP_DrawPaletteV7_SC` + `BP_TBPaletteV7_SC` + `BP_TBDirectorV7_NC` (`tk18b_paleta.py`, `tk18b_dibujo.py`), colocados en la celda nueva con los valores de IC.
3. **MEC P2**: el tutor V7, una copia de `ic_tutor2_dsl.py` + `ic_spec_tutor.py` con la geometría nueva (marco, anclas, mantos, `DemoStep`).
4. **INT P3**: el guion de etapa V7 (contrato + llamadas al tutor + tiempos en la Partitura).
5. **QA**: la etapa entera con `DebugStart` 50-54. Un solo tutorial, sin ciclo, colores de la paleta real, el trazo de la demo des-dibujado; la paleta en la mano con derecha e izquierda; el panel delante de Alma, sin taparla.

## Para REV
- La V6 copió la celda entera y le salieron dos tutoriales: ¿copia de `L_InnerCanvas` o de `V6_Surrounding`? Lo decide INT con su inventario.
- La geometría del tutor (anclas, mantos y demo): ¿la cambia una copia V7 del DSL de IC (rápido, sin cirugía) o una hija con overrides de `PlaceLabels`/`MantleSet`/`DemoStep` (que son funciones sin retorno → eventos)? MEC propone **la copia del DSL**, porque esas tres funciones son casi toda la geometría.
- El HUD de IC (nombre, 5:00 y tinta) **no entra**: el HUD de la obra es el HUD2 del persistente. ¿El reloj de 5:00 de IC se reemplaza por el tope de la Partitura? → INT, con duda para Beltrán si cambia lo que se ve.

## Dudas para Beltrán (si REV las confirma)
- La etiqueta de "redo" de IC: la paleta terrazas no tiene rehacer. ¿Se quita o se usa para el tamaño?
- ¿El HUD de IC (nombre, tiempo y tinta) se ve en el dibujo de la V7, o solo el HUD2 de la obra?

## REV aprobó con 4 condiciones que BLOQUEAN (15:4x, detalle en `notas/REV.md`)
1. 🔴 **Inventario completo:** a la lista de lo que se apaga se suman `BP_ICTutor_IC`, `BP_ICHudKit_IC` y, de la celda, el HUD (`BP_SoulHUD3D_SC`), `BP_FaceAnchor_SC` y `BP_BioHub`. **En PIE tiene que haber 1 de cada uno** (los del persistente). **Regla del director: no se BORRA ningún actor** (eso se le pregunta a Beltrán): se les pone el tag **`TestOnly`**, que el director V7 destruye al arrancar (`DestroyTestOnly`). Quedan en el nivel y no corren en la obra. Verificación: conteo por clase en PIE.
2. 🔴 **En la etapa 4 se apagan las instrucciones de la Obra**, solo en la celda IC y con la regla de N17: `StageCues` `VO_32`, el fantasma y `V7Panel`. El guion de `ICFlow` va **detrás de la clase `BP_TBDirector_NC`** (el director habla con la etapa por esa clase).
3. 🔴 **La celda nueva es `V7_SurroundingIC`, copia de `L_InnerCanvas`** (no de `V6_Surrounding`), con su ensayo y sus TargetPoints. `V7_Surrounding` queda **de respaldo** y en ella **no se guarda nada de IC**.
4. **El tutor V7 es una copia del DSL de IC**, con un **diff** que pruebe que solo cambia la geometría: `TutShow`, `TutDemo` y `OutStep` (sin ciclo) tienen que salir **idénticas**. Los colores se leen de la **instancia** (`TBA.SlotColorA`).

## Partido en tickets de ≤ 45 min, cada uno con su punto seguro (REV estima 3-3,5 h de editor)
| # | Quién | Qué | Nivel | Punto seguro | Min |
|---|---|---|---|---|---|
| **36a** | INT | `V7_SurroundingIC` = copia de `L_InnerCanvas` con su ensayo y sus TP; **inventario** de los sistemas de IC (clase, etiqueta, si corre en la obra); **`TestOnly`** en los que se apagan (condición 1; sin borrar nada); conteo antes y después | la copia | la copia guardada con los tags puestos, sin cablear a la obra | 40 |
| **36b** | INT | **Contrato de etapa**: el guion V7 de `ICFlow` (`GuideTick`, `DrawTick`, `TutAct`, sin idioma, nombre, teclado, enlace ni PICO) **detrás de la clase `BP_TBDirector_NC`**; **apagar** `StageCues VO_32`, el fantasma y `V7Panel` en la etapa 4 de la celda IC (condición 2, regla N17) | neutro → celda | el BP compilado y guardado, sin colocar | 45 |
| **36c** | INT + NAR | **Tiempos** a la Partitura V7 (`TutAt`, voces IC_14…21 + IC_26, el reloj del dibujo) + que la obra cargue `V7_SurroundingIC` en vez de `V7_Surrounding` (con `V7_Surrounding` de respaldo) | persistente | la fila de la Partitura guardada; el cambio de celda, aparte | 30 |
| **36d** | MEC | **Paleta terrazas en la mano** (`tk18b_paleta.py`: `leer_arte` → `crear_arte` → `crear_tbpal`; `tk18b_dibujo.py`: `sondear_montar` → `montar` → `mando`) | neutro | las clases compiladas y guardadas, sin colocar | 45 |
| **36e** | MEC | **Colocar** `BP_TBDirectorV7_NC` en `V7_SurroundingIC` con los valores de instancia del `TBDirector` de IC; **PIE**: paleta V7 en la mano (derecha e izquierda: espejo con determinante > 0, texto legible, recorte de perfil), zonas con `bDebugTip` (10 teclas + y −), `PaletteIn/Out` y el gatillo con un solo escritor | celda | el director V7 colocado y guardado (el PIE no guarda) | 40 |
| **36f** | MEC | **Tutor V7** `BP_ICTutorV7_SC`: copia de `ic_tutor2_dsl.py` + `ic_spec_tutor.py`; marco = `SM_PanelInstr_SC` con la lámina clara, textos delante de la lámina; paleta de la maqueta = `BP_DrawPaletteV7_SC` a 0,91 con `SlotColorA` de la instancia; anclas, mantos y `DemoStep` a los centros de `piezas.json`. **Diff** contra IC (condición 4) | neutro | el BP compilado y guardado + el diff | 45 |
| **36g** | MEC | Colocar el tutor V7 en `V7_SurroundingIC` (el de IC ya está en `TestOnly`); PIE de la maqueta: un solo tutorial, sin ciclo, colores de la instancia, el trazo de la demo des-dibujado; recorte desde el asiento | celda | el tutor colocado y guardado | 35 |
| **36h** | QA | La etapa entera (`DebugStart` 50-54): conteo de 1 por clase (condición 1), sin instrucciones de la obra en la etapa 4 (condición 2), un solo tutorial, la paleta y el mando en la mano, la carga y los resultados con el dibujo (`PlaceSketch`) | persistente | nada que guardar | 30 |
- Dependencias: 36a → 36b → 36c; 36d no depende de INT (nivel neutro) y puede ir en paralelo con 36a-b; 36e necesita 36a; 36f necesita 36d (la clase del arte V7); 36g necesita 36a + 36f; 36h, todo.
- Total ≈ 5 h de editor entre INT y MEC (REV estimó 3-3,5 h la parte de construcción; sumo PIE y colocación). El orden de turnos lo decide el director.

## Acta
- (se completa al devolver)
