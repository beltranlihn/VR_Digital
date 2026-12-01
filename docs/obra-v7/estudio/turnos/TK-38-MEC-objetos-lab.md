# TK-38 · MEC (+ ANI) · laboratorio de objetos en la mano: `Test_V7Objetos` + `BP_ObjetosLab_SC` (Beltrán 16:00, PRIORIDAD 1)

## Pedido
Antes de seguir construyendo, Beltrán quiere **ver los modelos nuevos y comprobar su ubicación en las manos**. Hay tres objetos flotando delante, al alcance de la mano: el **mando v2**, el **sensor v4** y la **paleta terrazas**. Si una mano toca uno, el objeto va a **esa** mano, la mano desaparece y el objeto se **arma** en ella (1,5 s, sonido In). Si una mano que ya tiene un objeto toca otro, se **intercambian**: el anterior se desarma (1,2 s, sonido Out) y vuelve a su lugar, y el nuevo se arma en la mano.

## Regla clave: la ubicación en la mano se COPIA de los rigs, no se inventa
| Objeto | De dónde sale la pose (fuente única) | Valores ya leídos |
|---|---|---|
| Mando v2 | `BP_SeqRig_SC.MountQCtrl`: el mando cuelga del **grip** (`MotionController<R/L>Grip` del pawn) con `SetActorRelativeTransform(QCtrlLoc<R/L>, QCtrlRot<R/L>, QCtrlScale)`; valores de la **instancia** `GAL_12_SeqRig` (`V7_Attracting`) | R: loc (5,686; 0,54; −1,678), rot (p −13,566; y −83,539; r 64,231) · L: loc (5,877; −1,567; −2,05), rot (0; −95; 65) · escala 1,0875 (`out/tk16_seqrig_viejo.json`) |
| Sensor v4 | `BP_UserTool_SC`: la raíz del actor es el marco del sensor y va en el grip con `SensorXfR/L` (instancia de `V7_Entering` / persistente V7) | se leen en la fase `fuentes` |
| Paleta terrazas | `BP_TBDirector_NC.MountPalette`: `BP_TBPalette` en el **`LeftGrip`** (SnapToTarget) → `PlacePalette` (`PaletteOffset`, `PaletteRot`, instancia del `TBDirector`) → `ArtAnchor` con `ArtOffset` (0; −6; −12) / `ArtRot` (0; −90; −90) / `ArtScale` → arte V7 (`PiezasRaiz` con escala X = signo, **P18-1**). En la derecha, el espejo que aplica `MirrorPalette` | se leen en la fase `fuentes` (instancia del `TBDirector` de `V7_Surrounding` / de IC si TK-36 la cambia) |
- **Si una pose está mal, se corrige en su fuente** (la instancia del rig) y el laboratorio se **re-sincroniza** con la fase `fuentes`, que vuelve a copiar los valores. Así queda bien en toda la obra. El laboratorio guarda el **origen** de cada valor (nivel, actor, propiedad).

## Diseño mínimo
- **Nivel** `/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos`: fondo negro, sin geometría, `BP_XRGameMode` (el pawn de siempre: `BP_VRPawn_SC`), **`BP_ManosV7_SC`** (manos de IC, TK-27) y un `BP_ObjetosLab_SC`. Tres TargetPoints `lab_mando`, `lab_sensor` y `lab_paleta` a ~45 cm al frente y 30 cm bajo los ojos, separados 30 cm, al alcance de las dos manos.
- **`BP_ObjetosLab_SC`**, **una responsabilidad**: quién tiene qué objeto y dónde va.
  - **Estado:** `Dueño[3]` (−1 flotando, 0 derecha, 1 izquierda), `EnMano[2]` (índice del objeto, o −1), `Fase[3]`.
  - **Toque:** la distancia del grip de cada mano (o de la punta del índice, si el socket existe en la mano de IC) al centro del objeto, < 9 cm, **por flanco** (una vez al entrar). Mientras una mano tiene una transición en curso, no toma otra.
  - **Secuencia:** tocar → **la mano se oculta** → al cuadro siguiente (ya no se ve) el objeto se cuelga del grip de **esa** mano con la pose de su fuente (lado R o L) → `Armar()` (sonido In). **Intercambio:** el objeto que tenía la mano hace `Desarmar()` (sonido Out); con `OnDesarmado` vuelve a su TargetPoint y se arma ahí (flotando). El nuevo se arma en la mano, como arriba.
  - **Único escritor de la visibilidad de las manos** (`HandRight`/`HandLeft` del pawn): la mano se ve solo cuando no tiene objeto. `BP_ManosV7_SC` escribe malla, material e índice, **no** la visibilidad. En el nivel no hay otros rigs.
  - **Flote:** los objetos flotando suben y bajan ±0,8 cm (período 4 s), escritos por este BP. Los que están en la mano los mueve solo el grip.
  - **Gatillo del mando** en la mano: `SetTarget(max(IA_Shoot, Clamp(IA_Hand_IndexCurl)))` en cada Tick del lado que lo tiene, **un solo escritor** (vía B, la misma de `tk_gatillo.py`). `EnableInput` como `ManosInit`.
- **Los objetos** (uno por actor, por el contrato de `BPC_ArmadoV7_SC`, que junta por **tags del dueño**). **Pedido a ANI (por el director):**
  - **mando v2:** `BP_QuestCtrl_SC` vestido como en `V7SkinMando` (cuerpo y gatillo v2, `MI_Mando2_SC`) + el SK `SK_Mando2_R/L` con sus tomas para el armado. ¿Lo cuelga ANI como componentes con tags (`ArmadoSK`, `ArmadoUso`) en un actor de objeto, o hay ya una pieza armable del mando de P1?;
  - **sensor v4:** `SK_Sensor4_SC` + estáticas con tags (TK-05b);
  - **paleta:** `SK_PaletteTerr4_SC` + las 11 piezas.
  - Cada uno con `BPC_ArmadoV7_SC` en **modo directo** (`bSeguirAparicion` false, `bStartArmado` true para los que flotan) y los sonidos de TK-33 (mando: `MotionControllerIn/Out_SC`; sensor y paleta: los suyos).
  - Si ANI ya tiene un actor "objeto armable" por modelo (de TK-05b), **se reusa** y el laboratorio solo lo spawnea y lo mueve.
- **Fuera del alcance:** la lógica de las mecánicas (respirar, dibujar, el láser). Es solo ver y ubicar.

## Fases del script (`src/mec/tk38_objetos_lab.py`, cada una < 60 s, sin PIE adentro)
1. `fuentes` (lectura): las poses de las 3 fuentes con su origen → `out/tk38_poses.json`.
2. `nivel`: `Test_V7Objetos` (copia de `Test_QuestCtrl`, ya oscuro y vacío; conteo) + los 3 TargetPoints + `BP_ManosV7_SC`.
3. `crear`: `BP_ObjetosLab_SC` (variables con las poses copiadas y su origen, toque, secuencia, visibilidad de las manos, flote, gatillo); compilar con 0 errores; guardar.
4. `colocar`: el laboratorio y los 3 objetos de ANI en el nivel.
5. **PIE** (StartPIE aparte, lecturas cortas): con la punta llevada por script a cada objeto (como en TK-20), el objeto pasa a esa mano, la mano se oculta, `Fase` 1 → 2 en 1,5 s y `ARMADO …` en el log; el intercambio; la pose relativa al grip **=** la de la fuente (leída). Después, **visor con Beltrán**.

## Punto seguro
Después de `crear` (BP compilado y guardado, sin colocar). El nivel nuevo no toca nada existente.


## Parte ANI (15:50, sin editor, para el turno)
**Objetos armables** (uno por modelo, assets nuevos en `/Game/SoulCharger/ObraV7/Blueprints/Lab/`; no se reusa TK-05b porque esa prueba era un actor suelto en `Test_V7Modelos`, no un BP spawneable):
| BP | Componentes (raíz = el marco del objeto, el mismo de los rigs) | Armado (modo directo) |
|---|---|---|
| `BP_ObjMandoRV7_SC` / `BP_ObjMandoLV7_SC` | `SK` `SK_Mando2_R/L_SC` (`ArmadoSK`) · `Cuerpo` `SM_Mando2_Cuerpo_R/L_SC` + `MI_Mando2_SC` (`ArmadoUso`) · `Gatillo` `SM_Mando2_Gatillo_R/L_SC` en la bisagra (±1,565; 2,432; −0,145) (`ArmadoUso`) | `A_Mando2_(L_)Armado/Desarmado_SC` · `MotionControllerIn/Out_SC` |
| `BP_ObjSensorV7_SC` | `SK` `SK_Sensor4_SC` · `Cuerpo` `SM_Sensor4_SC` (`ArmadoUso`) · `Ondas` `SM_Sensor4Waves_SC` (`ArmadoOnda`) | `A_Sensor4_*` · `BreathSensorIn/Out_SC` |
| `BP_ObjPaletaV7_SC` | `SK` `SK_PaletteTerr4_SC` solo: armada y quieta se ve el SK en su pose de reposo | `A_PaletteTerr4_*` · `PaletteIn/Out_SC` |
Todos: `BPC_ArmadoV7_SC` llamado `Armado`, `bSeguirAparicion` false, `bStartArmado` **true** (flotan armados), 1,5 / 1,2 s.
**Función nueva en el componente:** `ArmarDesdeCero()`: pasa a desarmado sin animar, oculta todo en el mismo cuadro y arma (cuadro de preparación, toma de 1,5 s, `SonidoIn`).

**Lo que llama el laboratorio, en este orden** (siempre sobre el componente `Armado` del actor del objeto; `GetComponentByClass(BPC_ArmadoV7_SC)`):
1. **Al colocar** cada objeto en su TargetPoint: nada (nace armado y quieto). Opcional, una vez: `SetDuraciones(Armado_Dur, Desarmado_Dur)` de la Partitura.
2. **Toque con la mano H, sin objeto en H:** cuadro N: el lab oculta la mano H. Cuadro N+1: `AttachActorToComponent(objeto, Grip de H, SnapToTarget ×3)` → `SetActorRelativeTransform(pose de la fuente, lado H)` → **`Armado.ArmarDesdeCero()`**. Suena In. A los 1,5 s, `OnArmado`.
3. **Toque con H que ya tiene el objeto A, sobre el objeto B:** `A.Armado.Desarmar()` (suena Out, 1,2 s; A sigue colgado de H). En **`A.OnDesarmado`**: `DetachFromActor(KeepWorld)` → A a su TargetPoint (`SetActorLocationAndRotation`) → **`A.Armado.ArmarDesdeCeroMudo()`** (reaparece flotando, **en silencio**: decisión del director 15:55) → **B** como en el paso 2 (la mano sigue oculta). Mientras H tiene una transición en curso (`Fase` de su objeto 1 o 3), no toma otra.
4. **Mando en la mano:** el gatillo es el componente `Gatillo` del objeto: el lab lo gira sobre `HingeAxis` (R (0,976; −0,218; −0,008), L con x negada) por valor × 14°, un solo escritor. Con el objeto armado y quieto (`Fase` 2) se ven `Cuerpo` y `Gatillo`; durante el armado se ve el SK.
5. **No llamar** `Armar()` sobre un objeto ya armado para "re-armarlo": no hace nada (es por estado). Para eso está `ArmarDesdeCero()`.

**Funciones nuevas del componente:** `ArmarDesdeCero()` (con `SonidoIn`, para la mano) y `ArmarDesdeCeroMudo()` (sin sonido, para volver a flotar). `ArmSonido` no suena si `bMudo` (solo vive dentro de esa llamada) o con el puente.

**Turno de ANI (~15 min, con `Test_QuestCtrl`, dentro del bloque de MEC; se guardan solo `ObraV7/Blueprints/Lab/*` y `BPC_ArmadoV7_SC`):** `bp_builder_v7_mcp.py` (`out/ani/armadov7_spec.json`) + `writer_v7_mcp.py` (`out/ani/armadov7_dsl_tk38.json`): `ArmarDesdeCero` → compilar → guardar `BPC_ArmadoV7_SC`. Después `tk38_objetos_mcp.py` con `IDX` 0, 1, 2 y 3 (crea y guarda cada BP; relee cada propiedad). Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/tk38/` (`objetos_spec.py`: prueba en seco OK 15:48, todos los assets existen en disco).

## Acta
- (se completa al devolver)

### Acta parte ANI (15:51-15:57) · 🔴 terminó con Unreal caído
- **Hecho y guardado:** `BPC_ArmadoV7_SC` con `ArmSonido` (respeta `bMudo`), `ArmarDesdeCero` y `ArmarDesdeCeroMudo` (escritos `ok`, relectura correcta, llamadas a self comprobadas con `get_node_infos`, compila sin errores, **guardado** antes de lo que sigue). `BP_ObjMandoRV7_SC` creado, releído y guardado (15:56). `BP_ObjMandoLV7_SC`, `BP_ObjSensorV7_SC` y `BP_ObjPaletaV7_SC` creados en una sola corrida: cada propiedad releída bien (`out/ani/tk38_obj_1..3.json`) y **los 4 `.uasset` quedaron en disco a las 15:56**.
- **Qué falló:** esa corrida devolvió un diccionario con claves numéricas. El sandbox lo rechazó **después** de hacer todo y disparó el `Undo` del script (log 14:56:40 UTC, "Undo Execute tool script"). El Undo dejó a las 3 clases a medias (`ensure SkeletonCompiledBlueprints`, sucias). Al recompilarlas: "ObjectInstance is null". La lectura siguiente de `BP_ObjMandoLV7_SC` hizo caer el editor (`GetAuthoritativeClass: ClassGeneratedBy is null`, 14:57:07 UTC = 15:57).
- **Estado en disco:** los 4 BP de `Lab/` y `BPC_ArmadoV7_SC` se guardaron **antes** del Undo. Los 3 últimos hay que verificarlos al reabrir: que abran, compilen y tengan sus componentes. Si alguno no, se regenera con `tk38_objetos_mcp.py` (`IDX` 1-3, de a uno, borrando antes el `.uasset` roto con el editor cerrado).
- 🔴 **Al reabrir Unreal: NO aceptar "Restore"** de paquetes (memoria `cerrar-unreal-sin-forzar`: pisa los `.uasset` guardados).
- **No guardé nada después del Undo.** No se tocó ningún nivel.
- **Trampa nueva:** `run()` de `execute_tool_script` tiene que devolver un dict con claves **string**. Si no, el sandbox lo rechaza al final y dispara el Undo de todo el script, aunque el trabajo ya esté hecho y guardado.
- **Regeneración (turno siguiente):** `BPC_ArmadoV7_SC` y `BP_ObjMandoRV7_SC` abren y compilan (22 grafos en el componente: las 19 funciones, el EventGraph y 2 dispatchers). `BP_ObjMandoLV7_SC`, `BP_ObjSensorV7_SC` y `BP_ObjPaletaV7_SC` se regeneraron **uno por llamada**, con return de solo texto: componentes y tags releídos, armado con tomas y sonidos, compilan sin errores y quedaron guardados y limpios. Los originales rotos quedan en `Saved/ClaudeScripts/ObraV7/respaldo_crash_1557/` (los movió el director). No se cambió de nivel (`L_InnerCanvas`, limpio).
