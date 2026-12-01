# TK-18 · MEC · paleta "terrazas" en Surrounding (P0) · última de la ola 2 · dos turnos: 18a lectura y diseño, 18b construcción

## Plan
- **Objetivo:** la paleta nueva en la mano, con las mismas acciones de hoy: 4 colores, 4 pinceles, perilla de tamaño, **ERASER = el undo de hoy**, rehacer sin tecla. Ficha 3 de `notas/MEC.md`; DECISIONES #12 y la decisión del director (03:30): entra última; si no pasa QA y REV antes de M3, sale la paleta de hoy.
- **Tareas:** V7-203.
- **Riesgo:** A (alto). **Revisión previa de REV obligatoria** del diseño de `ArtSense` V7 (sale de 18a).

### TK-18a · lectura (solo lectura, ~20 min, `Test_QuestCtrl`)
Ninguna escritura. `BP_TBDirector_NC` y `BP_TBPalette` quedan sucios solo por leerlos: **no se guardan**.
1. `BP_TBDirector_NC`: grafo vivo de `MountPalette` (y quién lo llama), uso de `Palette.Art` (casts a `BP_DrawPalette_SC`: `InkSet`, `AppearT`, `SideHalf`…), dónde se fija la malla de `SM_RHand`/`SM_LHand` (para TK-16) → `out/tk18_director.txt`.
2. `BP_TBPalette`: `ArtSense`, `ArtTouch`, `ArtPush`, `ArtColorAct`, `ArtBrushAct`, `ArtUndoAct`, `ArtSliderAct`, `ArtRedoAct`, y la llamada a `SetChildActorClass` (qué clase y cuándo) → `out/tk18_tbpalette.txt`.
3. `BP_DrawPalette_SC`: variables de estado que escribe la lógica (`SelectedColor`, `SelectedBrush`, `Thickness`, hovers, `UndoPulse`, `AppearT`, `InkLevel`) y `FollowParent`/`AppearGate` (visibilidad) → `out/tk18_arte.txt`.
4. Instancia `TBDirector` de `V7_Surrounding`: propiedades de instancia a `out/tk18_tbdirector_inst.json` y quién la referencia en la celda (orquestador, ensayo).
- **Diseño adelantado (11:20, para REV):** `notas/MEC.md`, sección "Diseño de los toques de la paleta V7" (zonas, marco local, flanco del ERASER, riesgo del zurdo). 18a lo confirma o lo corrige.
- **Sale de 18a:** `notas/MEC.md` → diseño de las tres hijas con el grafo de `ArtSense` V7 escrito como fuente (`ObraV7/src/mec/artsense_v7.dsl`): zonas por distancia de la punta al centro de cada tecla de `piezas.json` (Blender (x, y, z) m → Unreal (x, −y, z) cm), arco del canal (centro (0; 17,8) cm, radio 11,8 cm, ±0,593 rad) → `Thickness`, ERASER → `ArtUndoAct`; las mismas llamadas que hoy. **A REV antes de 18b.**

### TK-18b · construcción (~40 min, `Test_QuestCtrl` y después `V7_Surrounding`)
1. Con el nivel neutro: `ObraV7/Blueprints/BP_DrawPaletteV7_SC` (hija de `BP_DrawPalette_SC`: oculta lo viejo, 11 piezas nativas en sus posiciones **colgadas de `PiezasRaiz` con escala X = signo de la escala del actor** (zurdo sin espejo, P18-1 de REV; si no entra, D33), un grafo que lee el estado → `ColorSel`/`PincelSel`/`Tamano` y la perilla en su arco; el arco de tinta oculto por perilla `bShowInkArc`, D25) · `BP_TBPaletteV7_SC` (hija de `BP_TBPalette`: `ArtAnchor` con la clase V7, `ArtSense` sobreescrita; la clase que fija `SetChildActorClass`, si la fija, también) · `BP_TBDirectorV7_NC` (hija de `BP_TBDirector_NC`: solo `MountPalette`, copia exacta con la clase V7). Compilar; trackers.
2. En `V7_Surrounding`: reponer `TBDirector` con `BP_TBDirectorV7_NC` con **todos** sus valores (json de 18a), re-apuntar a quien lo referenciaba, releer y diffear; quitar el viejo. Conteo de actores.
3. Tamaño en la mano: el de hoy (D27), con una perilla de escala en el arte.
4. `Ghost_DRAW`: apagado en esta celda si la paleta nueva entra (D26); la voz da la instrucción.

### Verificación (input real: la punta real)
- PIE de `V7_Surrounding` con su ensayo, sin `bAuto`, **con la derecha y con la izquierda** (`SetHandedness(false)`); zonas calculadas en el marco de `PiezasRaiz`; el aim derecho colgado de un TargetPoint lleva `SM_Tip` al centro de cada tecla: los 4 colores y los 4 pinceles cambian `BrushColor`/`BrushId` del `BPC_TBTool_NC` (valor leído); la perilla en s = 0 / 0,5 / 1 da el grosor esperado; con 2 trazos dibujados (gatillo por la API del propio input), ERASER deja 1. Lado a lado con la Obra: las mismas acciones con la paleta de hoy.
- La paleta aparece y se va como hoy (`AppearT`); el dibujo se guarda y llega a resultados (`PlaceSketch`).
- Prueba de cabeza: la paleta va en la mano, no sigue a la cabeza.
- Guardado con rutas explícitas; **humo V7 por QA**.

### Vuelta atrás
Reponer `TBDirector` con `BP_TBDirector_NC` desde `out/tk18_tbdirector_inst.json` (la paleta de hoy vuelve sola: la spawnea el director).

### Scripts (12:40, probados en seco OK)
- 18a: `src/mec/tk18a_leer.py` (`grafos` en el nivel neutro; `instancia` en `V7_Surrounding`). Sale la decisión de 18b: con qué **clase** spawnea `MountPalette` la paleta (variable → dato de instancia; literal → receta del Tick).
- 18b: `src/mec/tk18b_dibujo.py`. `mando` (final): `BP_TBDirectorV7_NC`, `Parent: Tick` → `V7ManoTick` (cuerpo y gatillo del mando v2 en `SM_RHand`/`SM_LHand`/`TrigR`/`TrigL`, comparando antes de escribir). `colocar` (final): repone `TBDirector` con todos sus valores. `zonas` (final): `V7Zona(P)` → `Zona`/`ZonaS` con el diseño aprobado; gemela en Python, `prueba`: 10 teclas con control positivo y negativo OK, perilla s = 0,55 en `ScaleKnob` ✓. `paleta`: espera la decisión de 18a (y REV).

### 🆕 Diseño de la PALETA V7 (MEC 15:15, a REV antes del primer nodo; pedido del director durante el congelado)
**Fuentes leídas:** volcados vivos de 18a (`out/tk18_BP_TBPalette.dsl.txt`, `tk18_BP_DrawPalette_SC.dsl.txt`), el paquete `ParaImportar/PaletaDibujo` (LEEME + `piezas.json`) y las notas de MAT (`M_PaletteTerr4_SC`: `SelfGlow`, `Tamano`, `ArmadoT`, `Flash`). Las acciones de hoy no cambian: `ArtColorAct` (→ `PickColor(HoverC)`), `ArtBrushAct` (→ `Selected = HoverB`), `ArtUndoAct` (por flanco, con `bUndoWasIn` y `UndoPulse`) y `ArtSliderAct` (→ `SetSliderValue(SliderT)`). También quedan igual `ArtPush` (escribe el estado en el arte), `ClickScan`/`SliderScan` (**los mismos clics** de hoy) y `ArtTouch` (`bCanDraw` con `NearPal`). Solo cambia **dónde** está cada tecla (ArtSense) y **cómo se ve** (el arte).

**1. `BP_TBPaletteV7_SC`** (hija de `BP_TBPalette`; la crea `V7MountPalette`, opción c). Dos cosas, nada más:
- **CS:** `Parent: ConstructionScript` → `SetChildActorClass(ArtAnchor, BP_DrawPaletteV7_SC)` (la plantilla heredada no se escribe por MCP; mismo patrón que `V7Amebas`). `BuildArt` (BeginPlay del padre) castea el actor hijo a `BP_DrawPalette_SC`: la hija pasa.
- **`ArtSense` sobrescrita como evento** (no tiene retorno; la llama `PickArt` sobre self, fuera del CS: patrón PoC) → `V7ArtSense`, que escribe **las mismas 7 salidas** que hoy:
  - `ArtP` = la punta en el marco de **`PiezasRaiz`** del arte: `InverseTransformLocation(PiezasRaiz.WorldTransform, Tip.WorldLocation)`; con `bDebugTip`, `DebugTipLocal` (como hoy, para probar sin mandos). La escala de la mano (D27) y el espejo del zurdo quedan dentro de esa transformada: las zonas van en **cm del modelo**.
  - Zonas (diseño aprobado de las 11:20, la gemela en Python ya probada: 10 teclas con control + y −, perilla s 0,55 = `ScaleKnob`). Orden: canal → ERASER → colores → pinceles; la primera que contiene la punta gana:
    - `HovSlider` = canal: |dist − 11,8| ≤ 1,2 con dist al centro (0; −17,8), |φ| ≤ 0,593, z 2,5–6,5 · `SliderT` = clamp((φ + 0,593) / 1,186) (0 fino, 1 grueso, como hoy);
    - `HovUndo` = ERASER: círculo r 1,5 en (0; −12,2), z 3,15–7,65 · `HovRedo` = **false** (no hay rehacer);
    - `HoverC` = 0..3 en las teclas Color0..3 (2,3 × 1,9; z 2,0–6,5), el **mismo orden** de hoy; si no, −1;
    - `HoverB` = 0..3 en Brush0..3 (2,7 × 2,2; z 1,1–5,6; `BrushIds` [0, 5, 3, 6], ya en el padre); si no, −1;
    - `NearPal` = dentro del plato (|x| ≤ 17,6 + 2, |y| ≤ 15,6 + 2) con z entre −6 y +10, los mismos márgenes de altura de hoy.
- Nada más: `PickArt`, las acciones, los clics, `ArtPush` y el Setup **son del padre**.

**2. `BP_DrawPaletteV7_SC`** (hija de `BP_DrawPalette_SC`, el arte):
- **CS:** `Parent: ConstructionScript` → `V7PalApply`:
  - lo viejo **sin malla** (`Base`, `Color0..3`, `Brush0..3`, `Undo`, `Redo`, `Knob`, `Slider`, `Swatch`), un solo escritor como #14; `ApplyState`/`KeyStep` del padre los siguen moviendo, sin efecto;
  - componente nativo **`PiezasRaiz`** (Scene, en la raíz del arte, sin giro: el marco del arte ya es el de la paleta 3D, +X derecha · +Y abajo · +Z la cara, y el del modelo coincide: Blender (x, y, z) m → Unreal (x, −y, z) cm, ERASER y canal arriba, pinceles abajo) y las **11 piezas nativas** (`PZPlate`, `PZColor0..3`, `PZBrush0..3`, `PZErase`, `PZKnob`) colgadas de él, en las posiciones de `piezas.json` (cm, Y negada), roll −6,923° (la pendiente de la cuña; ⚠ el signo se verifica en el recorte), `M_PaletteTerr4_SC`, sin sombra ni colisión.
- **Tick** (después de `Parent: Tick`) → `V7PalTick`, **único escritor** de lo nuevo:
  - **Espejo (P18-1):** signo = producto de la escala de mundo del actor (lo mismo que `MirrorCheck`). `PiezasRaiz` escala = (signo × `PiezasEscala`, `PiezasEscala`, `PiezasEscala`). Así, en la izquierda la paleta queda derecha y el texto se lee (el espejo de hoy va por X de la paleta: `ArtRot` lleva el lateral de la mano al X de la paleta). ⚠ Se verifica con la izquierda en PIE: el determinante de `PiezasRaiz` > 0 y Color0 del lado de siempre.
  - **Estado → piezas**, con los **mismos datos y perillas** que el padre (`SelectedColor`, `SelectedBrush`, `HoverColor`/`HoverBrush`/`HoverUndo`, `UndoPulse`, `Thickness`; `KeyLift`, `HoverLift`, `PressDepth`, `SelGlow`, `HoverGlow`, `BaseGlow`, `AnimRate`): la tecla elegida sube `KeyLift` y la que tiene la punta encima, `HoverLift` más (z de la pieza, `FInterpTo` con `AnimRate`); el ERASER se hunde `PressDepth × UndoPulse`; `SelfGlow` por pieza (`SetScalarParameterValueOnMaterials`), el parámetro que MAT ya puso en el material.
  - **Perilla:** sobre el arco, `pos(s) = (11,8·sin φ; −17,8 + 11,8·cos φ; 3,77)`, φ = −0,593 + 1,186·`Thickness`; el plato con `Tamano` = `Thickness` (la luz llena el canal hasta la perilla) y `ArmadoT` 1,5 (quieto).
  - **Arco de tinta** oculto (D25) con la perilla `bShowInkArc` (false).
- **Sonidos de aparición y desaparición:** en el CDO de la hija, `AppearSound` = `PaletteIn_SC` y `VanishSound` = `PaletteOut_SC` (`ObraV7/Audio/Objetos`, ANI). Son las variables que ya usa `AppearFlip` del padre: dato de clase, sin grafo.
- **Tamaño en la mano (D27, "el de hoy"):** `PiezasEscala` = el ancho del arte viejo / 35,1 cm (se mide en la fase `leer_arte` con los bounds de `Base` × su escala). Es perilla.
- La aparición (actor oculto cuando la paleta lógica no tickea, `AppearGate`) es la del padre y vale para las piezas nuevas. El armado de 1,5 s del SK (`A_PaletteTerr4_Armado_SC`) es P1 con ANI (`BPC_ArmadoV7_SC`).

**3. Riesgos y dudas para REV:**
- Los **colores de las teclas** vienen horneados en la textura (terracota, ocre, salvia, azul, los aprobados). Hoy las teclas muestran los colores reales del dibujo (`SlotColorA`, `ArtColors`). Si los `SlotColorA` del director no son esos 4, la tecla y el trazo no coinciden. Se lee en `leer_arte`; si difieren, va como duda a Beltrán y no se tiñe nada por debajo.
- El signo del roll −6,923° y el espejo, en el recorte ×2 (derecha e izquierda).
- `PickArt` también llama `ArtRedoAct` y `PushSelection`: con `HovRedo` siempre false, rehacer no se dispara nunca (igual que pide el diseño).

**Verificación** (como estaba en el ticket, con `bDebugTip`): la punta virtual en el centro de cada tecla → `HoverC`/`HoverB`/`HovUndo`/`HovSlider` y la acción en `BPC_TBTool_NC` (color, `BrushId`, tamaño, undo con 2 trazos → 1); a 1 cm afuera no pasa nada; lo mismo con `SetHandedness(false)` (izquierda); `PaletteIn/Out` en el log al aparecer y al irse; recorte ×2 desde el asiento.

### REV aprobó el diseño de la paleta V7 (15:0x), con notas → script `src/mec/tk18b_paleta.py` (15:06, probado en seco)
- **Notas de REV:**
  1. `V7PalTick` es el **único escritor** de la elevación y del brillo. La fase `leer_arte` lee qué parámetros escribe `BPC_AppearLuz_SC` (`appear_params`, `appear_choca`): tienen que ser distintos de `SelfGlow`, `Tamano` y `ArmadoT`; si chocan, se para.
  2. Espejo y pendiente en PIE con la **izquierda** (determinante de `PiezasRaiz` > 0, texto legible) y un **recorte de perfil**.
  3. Si los colores horneados no coinciden con `SlotColorA`, va a Beltrán con captura. Mientras tanto **mandan los del dibujo** y no se tiñe nada.
- **Fases** (una por llamada, < 60 s, sin PIE adentro): `leer_arte` (clases de los componentes viejos, ancho del arte viejo → `PIEZAS_ESCALA` (D27), `SlotColorA`, `InkEnsure`, getters del estado y nota 1) → `crear_arte` (`BP_DrawPaletteV7_SC`) → `crear_tbpal` (`BP_TBPaletteV7_SC`). Después, `tk18b_dibujo.py` (`sondear_montar` → `montar`, para que `V7MountPalette` cree la paleta V7) y `colocar`.
- **Resguardos:** las categorías de las variables del arte se resuelven en vivo (si falta un getter, se para); a los componentes viejos se les quita la malla solo si son `StaticMeshComponent` (si no, se ocultan); los `and` van de a dos, como en el grafo vivo; **no guarda** si falta alguna conexión (CS, Tick con `Dt`, `EventArtSense`) o si el compilado no da 0 errores.
- **Prueba en seco:** las 3 fases sin errores de Python; DSL balanceado (V7PalApply 202/202, V7PalTick 214/214, V7Tecla 12/12, V7Zonas 185/185, V7ArtSense 17/17). Los resguardos actúan cuando el simulador no trae el pin `Dt` o el evento. Las zonas tienen las mismas constantes que la gemela `zona_py` ya probada (10 teclas, + y −, perilla 0,55). ⬜ Pendiente para el turno: `bShowInkArc` (D25), según cómo dibuje el arco `InkEnsure` (lo lee `leer_arte`).

### 18b con la opción (c) de REV (13:44; script listo y probado en seco)
- `BP_TBDirectorV7_NC` sobrescribe **`MountPalette` como evento** (solo la llama `DoInstall`, sobre self, fuera del Construction Script, como la PoC de TK-01) → `V7MountPalette`: los mismos 6 pasos del padre, tomados de una fuente propia (`src/mec/tk18b_mountpalette_padre.dsl`, volcado vivo de las 13:37), con `BP_TBPaletteV7_SC` en el spawn y en el cast. **Un solo escritor de `Palette`**: nada se destruye ni se vuelve a montar.
- `tk18b_dibujo.py`: fase `sondear_montar` (los type_id reales del spawn y del cast, y los pines del `Setup` del padre) → `montar` (con `SPAWN_ID`/`CAST_ID`). El `Setup` se escribe **con nombres de pin**, sacados de los enlaces del padre (sin posicionales: gotchas 394/654). Si no aparecen las 3 fuentes (paleta, TBTool, SM_Tip), se detiene.
- **Verificación nodo por nodo** en el script: la firma (type_id, pines, fuentes y valores) de cada nodo de `V7MountPalette` tiene que ser igual a la de `MountPalette` del padre, salvo la clase, el spawn y el cast. Si no coincide, **no guarda**. En PIE (StartPIE aparte): a ≥ 3 s, `Palette` = `BP_TBPaletteV7_SC` y ninguna `BP_TBPalette` viva.
- Prueba en seco: las fases `sondear_montar`, `montar` (con el resguardo y con la rama buena: `Setup :self TBTool :Palette _asbp :TipComp SM_Tip`), `mando`, `zonas` y `prueba`, sin errores; DSL de `V7MountPalette` balanceado (21/21). Hallado en seco: un `.get(k, default)` sobre el resultado de una herramienta (gotcha 337), ya corregido.

## Acta 18a (MEC, 13:40; solo lectura)
- **Volcados:** `out/tk18_BP_TBDirector_NC.dsl.txt` (118 grafos), `tk18_BP_TBPalette.dsl.txt` (59), `tk18_BP_DrawPalette_SC.dsl.txt` (28), `tk18_tbdirector_viejo.json` (instancia `TBDirector` de `V7_Surrounding`: 209 propiedades, sin tags). En la celda nadie la referencia (barrido de los 22 actores).
- **Decisión para 18b:** `MountPalette` crea la paleta con un **literal** (`SpawnActorBPTBPalette "/SC_Draw/Blueprints/BP_TBPalette.BP_TBPalette_C"`), no con una variable, así que el dato de instancia no sirve. `ArtSense` es una función de `BP_TBPalette` sin retorno: se sobrescribe como evento en una hija, pero solo corre si la paleta creada es esa hija. Opciones para REV:
  - **(a) Recomendada:** `BP_TBDirectorV7_NC` con la receta del Tick: cuando `Palette` es válida y su clase es la de hoy, la destruye y repite los 6 pasos de `MountPalette` con `BP_TBPaletteV7_SC`: crear, `SetPalette`, colgar del `LeftGrip` con SnapToTarget, `TBTool.Setup(paleta, SM_Tip)`, colgar `SM_LHand` y `SetVisibility`. Es una copia corta de un grafo de 6 nodos, y `BP_TBPaletteV7_SC` sobrescribe `ArtSense` y pone la clase V7 del arte en `ArtAnchor`.
  - **(b)** Dejar la paleta de hoy, cambiar solo la clase de su `ArtAnchor` y anular sus zonas por dato en tiempo de ejecución (`PickUp`/`PickDown`), con las zonas V7 en el arte llamando a `ArtColorAct`/… de la paleta. Hay más escritores y es más frágil.
- **Restore de las 12:53 (pedido del director):** `BP_SeqRig_SC.uasset` y `BP_TBDirector_NC.uasset` son hoy **idénticos byte a byte** al autosave de las 12:08. Sus grafos `MountQCtrl`, `QCtrlHand`, `InstallCtrl`, `MakeTrigR`, `TrigStep` y `FixHands` son **idénticos** a mis volcados de 11:50-12:05. En ninguno de los dos hay variables ni grafos V7 (`out/tk18_restore_*.json`). → **No hay cambios míos** ni en disco ni en memoria (solo hice lecturas). Quedan sucios por leerlos: **NO guardar** `BP_SeqRig_SC`, `BP_TBDirector_NC`, `BP_TBPalette`, `BP_DrawPalette_SC`.
- **Regla de 60 s:** una corrida de `grafos` (TBDirector + TBPalette en la misma llamada) duró **60,9 s**, por encima de la regla: el presupuesto solo se miraba entre BP. Las siguientes fueron de una BP por llamada (17,9 s, 1,2 s). El script ya corta por BP.
