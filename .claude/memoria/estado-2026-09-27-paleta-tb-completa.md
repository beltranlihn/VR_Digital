---
name: estado-2026-09-27-paleta-tb-completa
description: "Estado del pincel Tilt Brush en Neural Canvas: paleta de 4 pinceles con rueda de color, slider de grosor, UNDO+REDO y muestra; punta esferica; Petal resuelto por aristas duras"
metadata:
  type: project
---

**Neural Canvas, `/Game/Drawing/TB/`.** Sesion larga de visor con Beltran (2026-09-26/27).

## Lo resuelto y validado en visor
- 🟢 **Petal se abre en petalos.** La causa era `m_HardEdges: 1` del prefab: TB emite **dos
  vertices coincidentes por angulo con normales de cara distintas**, y el empuje del petalo va
  **por la normal** → los vertices de una arista se separan y el tubo se rasga. Con normales
  suaves compartidas jamas se abre. Emisor nuevo `EmitTubeHard` (2N vertices/anillo);
  `EmitPassTube` quedo huerfano. Spikes tambien lleva aristas duras.
- 🟢 **El color nunca estuvo mal**: midiendo los pixeles de su captura, el nucleo de los trazos
  daba (255,140,50) EXACTO. Lo que se veia "rojizo" era un pincel **aditivo sobre fondo azul**
  (el B del fondo no baja de 112). Y el preview Android **no aplica tonemapper**.

## La paleta hoy (`BP_TBPalette`, secciones de UN ProceduralMesh)
`BrushIds` = **[0, 5, 3, 6]** (TaperedMarker, OilPaint, Light, WetPaint) — array **editable en el
panel**; los 9 presets e iconos siguen guardados. Secciones: `0..n-1` pinceles, `n` rueda de
color, `n+1` barra de grosor, `n+2` undo, `n+3` muestra de color, `n+4` **redo**.
Distribucion: rueda + muestra a la derecha del usuario, undo + redo a la izquierda (Y=+6.5,
Z=0 y -4.6). `M_TB_Redo` es `M_TB_Undo` duplicado con `p.x = -p.x` en el `Custom`: el glifo
espejado, asi las dos flechas se leen opuestas sin depender de como caiga el espejado.

🔴 **La paleta se ve ESPEJADA** (componente con Yaw 180): su numeracion es la fila invertida, y
**todo mapeo pantalla→dato hay que revisarlo uno por uno**. Ya mordio tres veces: el signo del
`atan2` de la rueda, el `OneMinus` de la barra, y el `(HalfW - dy)` del arrastre.

## Grosor
Curva real de TB (`BrushLerp.Default = SqrtRadius`): **se interpola en la RAIZ del tamano**.
`BrushSize = (lerp(sqrt(min), sqrt(max), t'))^2` con `t' = lerp(SizeLo=0.5, SizeHi=1.5, Size01)`
— `Lerp` no clampea, asi que arriba **extrapola** por encima del maximo del pincel. Minimos en el
array `SizeMins[9]`. Se ajusta con el **stick derecho** (tecla cruda `GetInputAnalogKeyState`,
porque `IMC_Default` no mapea ese eje) **y arrastrando la barra con la punta**.

## El rig
`SM_Tip`: esfera de 0,6 cm en `RightAim` que es **origen del trazo Y puntero de seleccion**, y
toma el color del pincel cada cuadro. 🔑 **`InstallTip` la configura ENTERA en runtime** (malla,
material, escala, offset) desde variables del BP — porque una instancia ya colocada no hereda
componentes nuevos y **rechaza las escrituras devolviendo `true`** (gotcha 396/404). Ese patron
es el que hay que llevarse a Soul Charger.

## Undo / Redo — el undo NO destruye, ESCONDE
🔑 **Asi lo hace TB** (`SketchMemoryScript.StepBack/StepForward` sobre dos pilas, y
`Stroke.Uncreate()/Recreate()`), y es lo que habilita el redo: un actor destruido no se puede
rehacer. `UndoPop` -> `StashStroke` (`SetActorHiddenInGame(true)` + push a `RedoStack`);
`RedoPop` lo vuelve visible y lo devuelve a `StrokeHistory`. **`BeginStroke` arranca con
`ClearRedo`**, que destruye los escondidos antes de vaciar la pila — tambien copiado de TB
(`MemorizeBrushStroke` llama `ClearRedo` y este hace `Dispose`).
⚠ En `RedoPop` el orden es obligatorio: usar el `Array Get` **antes** del `RemoveIndex`
([[bind-del-dsl-no-es-asignacion]]).

## El piso del slider: `SizeLo` = 0.5 (y la leccion de la pedida ambigua)
*"El valor minimo del slider que sea .25 del actual"* lo lei como un cuarto del VALOR (0.25 ->
0.0625) y queria lo **contrario**: SUBIR el minimo para que no saliera tan delgado. Hoy en **0.5**.
🔑 **La curva es al cuadrado**, asi que un cuarto del valor no es un cuarto del grosor; y el piso
de cada pincel es su minimo real de TB (`SizeMins`), que no se puede pasar por abajo. Para el
pincel 0 (min 0.05 / max 2.0): t=0.0625 -> 0.089 cm, t=0.25 -> 0.272, **t=0.5 -> 0.671**, t=1.5
-> 4.04. Light casi no se mueve porque su piso (0.75) esta muy arriba: **el mismo `SizeLo` da
rangos muy distintos segun el pincel.**
⚠ Al dar numeros de grosor, leer el **maximo real del preset** de la tabla del tracker — asumirlo
me hizo reportar un efecto mas suave del real.

## El arranque: nada seleccionado era UN solo hecho, no dos sintomas
La paleta no mostraba pincel elegido **y** dibujaba "con no se cual": las dos cosas eran
`Selected = -1` (el highlight es `Selected == i`, y `PushSelection` esta guardado con `>= 0`) y
`BrushIndex = -1`, que en `ApplyPreset` es **la rama Default** = el look viejo aprobado, ninguno
de los 9. ✅ Arreglado con **dos defaults en cero, sin un nodo nuevo**, porque `TestSlot` solo
escribe `Selected` cuando hay algo cerca (su `if` no tiene rama falsa) → un default distinto de
-1 sobrevive. Por el espejado el slot 0 se ve arriba a la **derecha**.

## Pendiente
- ⬜ **Visor**: que el **redo** dispare y que el trazo reaparezca (el undo ya esta 🟢), y el
  grosor minimo nuevo. Verificado solo en PIE (la paleta spawneada tiene 9 secciones, la 8 con
  `M_TB_Redo`).
- ✅ Sondas `UNDO FIRE` / `UL_N` / `UL_D`: **sacadas**.
- ⬜ Light: el halo es **bloom HDR** y `r.MobileHDR=False`. Decision de Beltran: fondo oscuro o
  encender HDR.
- 🔴 Neural Canvas **sin git** (decision suya) y el backup manual es del 2026-09-24: todo
  `Drawing/TB/` es posterior.
Relacionado: [[revisar-siempre-contra-tiltbrush]], [[estado-2026-09-26-rig-autoinstalable]].
