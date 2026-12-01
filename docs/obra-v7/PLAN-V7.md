# Soul Charger V7 · plan del producto

> Escrito el 2026-11-23 (madrugada) por el arquitecto de producción. **Solo plan: nada de esto está construido.**
> Cómo trabaja el equipo: [`estudio/ESTUDIO.md`](estudio/ESTUDIO.md) · tareas: [`estudio/TABLERO.md`](estudio/TABLERO.md) · dudas: [`DUDAS-BELTRAN.md`](DUDAS-BELTRAN.md).
> Lo que este plan da por leído: `CLAUDE.md`, `docs/REGLAS-DE-ORO.md`, `docs/GUIA-DE-DIRECCION.md`, `docs/obra-v6/CORRECCIONES-1.md`.
> Lo marcado **[verificar]** es una hipótesis razonada sobre trackers y documentos; el dueño de la tarea la confirma leyendo el grafo antes de construir.

---

## 0. El pedido en una página

Una versión nueva y completa de Soul Charger (Hall → Entering → Recognizing → Loving → Attracting → Surrounding → resultados, SHARE, constelación, créditos) con:

| # | Elemento nuevo | Fuente |
|---|---|---|
| 1 | Modelos 3D: paleta "terrazas", mando v2, sensor v4, contenedor + HUD2, Hall2, panel de instrucciones | `VR_Test/Saved/ClaudeScripts/ParaImportar/<Paquete>/LEEME.md` · trackers `.claude/skills/blender-3d/assets/` |
| 2 | Hall nuevo (Hall2), sin timbre, con portal de salida a blanco | Hall2 + portal por modelar |
| 3 | Alma = Alma Lab (audio-reactiva); su shader también en la protoameba | `/Game/SoulCharger/AlmaLab/` · `docs/alma-lab/PASO-A-UNREAL.md` |
| 4 | Metaball de malla en Breath | ya activo en `Test_Breath` (`bMeshMode`) |
| 5 | Final: última carga → negro → ya adentro del Hall con los resultados | — |

Y una condición que manda sobre todas: **mantener las mecánicas** y no repetir la V6.

---

## 1. Decisiones de arquitectura

### 1.1 La base es la OBRA, no la V6
**Decisión.** La V7 parte de `L_SoulCharger_Obra` + `BP_Obra_SC` + sus 6 celdas. De la V6 solo se toman lecciones y herramientas (humo, medición, variante de APK).

**Por qué.**
- La Obra corre de punta a punta, tiene prueba de humo y Beltrán la prefirió ("estaba mejor la versión vieja").
- Las cuatro causas del fracaso de la V6 nacen de escribir un director nuevo y copiar celdas de otros proyectos. Partiendo de la Obra, las cuatro quedan fuera por construcción.
- Lo que la V6 arregló bien ya está descrito como "portar de la Obra" en `CORRECCIONES-1.md`: es la misma dirección.

### 1.2 Siempre hay una V7 que corre entera
**Decisión.** El primer hito (M0) es un **clon exacto** de la Obra en la carpeta nueva, con la prueba de humo en OK. A partir de ahí, cada elemento nuevo entra **de a uno**, con humo entre uno y otro y un respaldo de archivos en cada hito verde. Si la noche se acaba, lo que no esté verificado no entra y la V7 sigue corriendo.

### 1.3 Carpeta nueva y qué no se toca
| Qué | Dónde |
|---|---|
| Assets de la V7 | `/Game/SoulCharger/ObraV7/` → `Blueprints/ Maps/ Materials/ Meshes/ Textures/ Anim/ Audio/ Partitura/ Modelos/<Paquete>/` |
| Nivel de arranque | `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` |
| Celdas | `/Game/SoulCharger/ObraV7/Maps/V7_Hall` · `V7_Entering` · `V7_Recognizing` · `V7_Loving` · `V7_Attracting` · `V7_Surrounding` |
| Nivel de pruebas de modelos | `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (negro, sin sistemas) |
| Documentos | `docs/obra-v7/` |
| Fuentes de scripts y salidas | `VR_Test/Saved/ClaudeScripts/ObraV7/{src,out,caps}` (git lo ignora; al cierre se copia a `tools/bp_fuentes/ObraV7/`) |
| Herramientas | `tools/obra_v7/` y `tools/unreal/smoke_obra_v7.py` |

**No se modifica ningún asset fuera de `ObraV7/`**: ni la Obra, ni Hall, ni Mechanics, ni Shared, ni Core, ni los plugins `SC_*`, ni Demo, Inner Canvas, V6 o AlmaLab. Tampoco `DefaultEngine.ini` ni `DefaultGame.ini`. La comprobación es mecánica: `git status` contra la lista base `out/git_antes.txt` (tarea V7-003).

### 1.4 La escalera de intervención (cómo entra algo nuevo sin tocar la mecánica)
Para cada elemento se elige **el peldaño más bajo que alcance**. Subir un peldaño se anota en `DECISIONES.md` con el motivo.

| Peldaño | Qué es | Cuándo |
|---|---|---|
| 1 · Datos de instancia | En la copia V7 del nivel: malla o material del componente, perillas, TargetPoints | El BP no fija la malla en su Construction Script y el material nuevo respeta los nombres de parámetros que el BP ya empuja |
| 2 · Piel | Un actor nuevo, solo visual, que sigue al actor lógico y lee su estado. El actor lógico queda con el cuerpo invisible | El aspecto nuevo tiene vida propia (Alma) y la lógica no debe cambiar |
| 3 · Clase hija | Un Blueprint hijo en `ObraV7/Blueprints/`, colocado en lugar del padre. Cambia componentes y sobreescribe funciones puntuales | Hay que cambiar comportamiento, pero el director y otros BPs lo llaman por su clase. Una hija **es** del tipo del padre: las llamadas tipadas y los `GetActorOfClass` siguen funcionando sin tocar una línea (precedente: gotcha 564; receta de override por MCP: gotchas 340-341) |
| 4 · Duplicado con cambio de referencias | Copia del BP y reconexión de cada llamada | Último recurso. Exige revisión previa y humo |
| ✗ | Reescribir una mecánica o un director desde cero | Nunca |

🔴 **Trampas conocidas de esta vía:**
- `ChildActorComponent`: recompilar la clase del hijo deja el template en `None` en los actores colocados (gotchas 167-170). El HUD de hoy usa tres. Lo nuevo va con **componentes nativos**.
- Una instancia colocada antes de agregar un componente o una variable no los hereda bien (gotchas 111, 212): al cambiar una clase, se **repone** el actor en la copia V7, después de leer y conservar sus valores de instancia.
- El Construction Script de un BP puede pisar la malla puesta en la instancia (`BP_QuestCtrl_SC` lo hace): ahí el peldaño 1 no sirve.

### 1.5 El director: duplicado, con UN solo punto de cirugía
**Decisión.** `BP_ObraV7_SC` es un **duplicado** de `BP_Obra_SC`. Es una hoja (las etapas no lo conocen) **[verificar con `tools/unreal/deps.py`: quién referencia `BP_Obra_SC`]**.

Todo lo nuevo del flujo vive en **grafos nuevos**, colgados de un orquestador `V7Flow(Dt)` que se llama **una vez, al final de `TickAll`**, después de `FinalFlow`. Es el patrón con que la propia Obra agregó `FinalFlow`: `RunObra` no se toca y lo que escribe el último grafo gana ese cuadro.

| Grafo nuevo | Qué hace |
|---|---|
| `V7Veil` | El blanco del portal y el negro del final nuevo. Escribe el velo **solo** dentro de sus ventanas (un escritor por estado: fuera de ellas no escribe) |
| `V7Portal` | Arma el portal, mueve al pawn a través de él y lo desarma |
| `V7Final` | Final directo: bajo el negro, el pawn ya queda adentro del Hall |
| `V7Panel` | Muestra y retira el panel de instrucciones según la fase y la etapa |
| `V7Objetos` | Dispara armados y desarmados de los objetos que no tienen ya un dueño |

Reglas: se resuelve **por estado cada cuadro**, no por flanco (gotcha 527). Ningún tiempo va como literal: todos a la Partitura.

**Cirugías previstas en grafos existentes del duplicado** (lista cerrada; cualquier otra pasa por revisión previa):
1. las rutas de las 6 celdas y el nivel de reinicio (`OpenLevel`) **[verificar: literal o arreglo, y cómo `ClassifyOne` reconoce cada celda]**;
2. la referencia al Data Asset de la Partitura;
3. un nodo: la llamada a `V7Flow` al final de `TickAll` (ojo con las islas huérfanas heredadas: trampa 1 y 12 del tracker).

### 1.6 Cómo se copian las celdas sin arrastrar sistemas duplicados
El error de la V6 fue copiar celdas de **otros** proyectos (demo, Inner Canvas), que traían su propio tutorial y su propio director. Acá:

1. **Solo se duplican los 6 niveles que la Obra ya usa** (`Test_Hall`, `Test_Breath`, `Test_Heart`, `Test_Mind`, `Test_Sequencer`, `Test_Draw`). El director ya sabe limpiarlos (`DestroyTestOnly`, tag `TOUR`).
2. **Censo antes y después** (tarea V7-001): actores por clase y por tag en el origen y en la copia. Tienen que coincidir.
3. **Tabla "un dueño por función"** por celda: quién da instrucciones, quién escribe el velo, quién pone el ambiente, quién monta el mando, quién lleva el reloj. Tiene que haber exactamente uno. La revisa REV antes de cada turno que agregue un actor con Tick.
4. **En las copias se oculta, no se borra** (`bHiddenInGame`, sin colisión, sin tick, tag `V7Off`). Borrar un actor exige ticket y conteo.
5. Cada copia conserva su **ensayo** (`BP_StageRunner_SC`, `TestOnly`), apuntado a `DA_Partitura_V7` y con su `LevelName` nuevo: cada etapa se prueba sola.
6. 🔴 Trampa de la V6: el duplicado del nivel persistente hereda los 6 subniveles de la Obra en el panel Levels. No cargan al inicio y el MCP no los quita. Se dejan anotados; si molestan al cocinar, se quitan a mano.

### 1.7 La Partitura
- `DA_Partitura_V7` = duplicado de `DA_Partitura_Obra` (misma clase): los 60 tiempos de hoy, sin cambios.
- Los tiempos **nuevos** (portal, blanco, armados, Hall2) van en una clase hija `BP_PartituraV7_SC` con su Data Asset, o como variables de categoría *Partitura V7* en `BP_ObraV7_SC` si la hija complica la lectura **[decide INT en V7-014]**. `BP_Partitura_SC` no se toca.
- Definición en `tools/unreal/partitura_v7_def.py` y documento generado `docs/obra-v7/PARTITURA-V7.md`.

---

## 2. Cómo entra cada elemento nuevo

Para todos los objetos: **P0 = el modelo estático con la mecánica intacta. P1 = la versión con esqueleto y su armado (1,5 s) y desarmado (1,2 s).** P0 se cierra y se prueba antes de empezar P1.

| Elemento | Hoy en la Obra | Entrada propuesta | Vuelta atrás |
|---|---|---|---|
| **Sensor v4** | `BP_UserTool_SC` (duplicado de `BP_BioSensorArt_SC`): el mando se convierte en sensor en Entering; Heart lo tiñe de rojo; `Release` al salir. En el Hall, el objeto que se toma (`HallSpawnSensor`, `BP_SensorOrb_SC`) | Peldaño 3: `BP_UserToolV7_SC` hija, con `SK_Sensor4_SC` + `SM_Sensor4Waves_SC`. La raíz del actor sigue siendo el marco del sensor (lo exige `BPC_AppearLuz_SC`). `ToSensor`, `SetSensorColor` y `Release` conservan firma y tiempos. La detección de respiración y la zona del corazón **no se tocan** | Reponer la instancia del padre |
| **Mando v2** | `BP_QuestCtrl_SC` (plugin `SC_Base`, visual pasivo con `SetTrigger`), montado por `BP_UserTool_SC`, `BP_SeqRig_SC` y el dibujo | P0: las piezas estáticas `SM_Mando2_Cuerpo_*` y `SM_Mando2_Gatillo_*` en una hija `BP_QuestCtrlV7_SC`, con los datos de bisagra de `piezas.json`. `SetTrigger` igual. **[verificar cómo monta cada rig al mando: clase fija, variable o componentes propios]**. P1: `SK_Mando2_*` con la toma del gatillo (posición = valor × 0,2 s) | Volver a la clase padre en el rig |
| **Paleta "terrazas"** | `BP_DrawPalette_SC` (arte y estado) + la interacción del sistema `SC_Draw` (`BP_TBDirector_NC`): 4 colores, 4 pinceles, Undo, Redo, perilla | Hija `BP_DrawPaletteV7_SC` con las 11 piezas de `SM_PaletteTerr4_Piezas_SC` en los mismos componentes lógicos (`Color0..3`, `Brush0..3`, `Knob`). **ERASER ocupa el lugar de `Undo` y llama a la función de undo de hoy. `Redo` queda sin tecla.** El sistema de dibujo no cambia | Paleta de hoy |
| **Contenedor** (reemplaza al anillo) | `BP_ChargeFx_SC` con `SM_ChargeRing_SC`: se desprende del HUD, viaja, carga `CavParam` con `StageColor`, vuelve; en el final va delante de la cámara y a resultados | P0: hija `BP_ChargeFxV7_SC` con la malla `SM_Contenedor_Piezas_SC`. El material de las gotas se construye con **los mismos nombres de parámetros** que `M_ChargeRing_Light_SC` (`Charge_Entering`…): así `RunCharge`, `FinalLook` y `RingShow` siguen sirviendo. ⚠ Las gotas van en sentido horario; el anillo iba antihorario: el orden lo fija el material, no el BP. La ameba va en la cuna: 0,34 cm sobre el origen, radio 2,46 cm (proporcional a la escala) | Anillo de hoy |
| **HUD2** | `BP_SoulHUD3D_SC` (hija de `BP_SoulHUD_SC`) con tres `ChildActor` (píldora, alma del anillo, hermana) | Hija nueva de `BP_SoulHUD_SC` (no de `BP_SoulHUD3D_SC`): `BP_SoulHUD3DV7_SC` con `SK_HUD2_SC` como componente nativo, la curva por WPO (`HudCurve` +56) y `HudScale` 0,44. Conserva del padre el pegado a la cabeza, el widget del EEG y el nacimiento. El HUD es **lo único** que puede seguir a la cabeza | HUD de hoy |
| **Panel de instrucciones** | En la Obra las instrucciones son voz + fantasmas (`GhostTick`); no hay panel en las etapas | BP **nuevo** `BP_InstrPanelV7_SC` (marco + lámina + textos como textura). Un TargetPoint `sc<K>_panel` por celda, **fijo en el mundo** a 1,5 m del asiento. Lo maneja `V7Panel`. Los fantasmas siguen como en la Obra. Ver duda D3 | Apagar `V7Panel` |
| **Hall2** | `Test_Hall` + `BP_HallDirector_SC` | Ver §3 | — |
| **Alma Lab** | `BP_Alma_SC` (`ObraAlmaA/B` en el persistente, una en el Hall, una por ensayo) | Ver §4 | Alma de hoy |
| **Protoameba con el shader de Alma Lab** | `BP_ProtoSoul_SC` + `M_ProtoSoul` (5 en el Hall), `BP_HUDRingSoul_SC`, `BP_HUDSister_SC`, `BP_SoulFish_SC` | Ver §4 | Material de hoy |
| **Metaball de malla** | `Entering_Blob` en `Test_Breath` con `bMeshMode` = true | Viene en la copia `V7_Entering`. Solo se verifica el cruce con el aro del pacer y con Alma (duda D12) | `bMeshMode` = false en la copia |

**Componente común de armado.** Un solo componente, `BPC_ArmadoV7_SC`, para todos los modelos: reproduce la AnimSequence de armado o desarmado sobre el Skeletal Mesh y empuja `ArmadoT` al material en el mismo cuadro (durante el desarmado, `1,5 − 1,25·u`, como indican los LEEME). API: `Armar()`, `Desarmar()`, `bArmado`. Los tiempos salen de la Partitura. Se construye y se prueba una vez (con el sensor) y después se aplica igual a los demás.

---

## 3. El Hall nuevo, el portal y el final

### 3.1 Arquitectura
- `V7_Hall` = duplicado de `Test_Hall`. Trae al director del Hall, las 5 almas (`soul_pick`), el selector, el HUD de prueba, las luces y la niebla.
- La arquitectura vieja (`SM_HallShell_SC`, hojas, baldosas, timbre) se **oculta** (tag `V7Off`).
- Actor nuevo `BP_Hall2_V7_SC`: las 11 mallas de Hall2, la puerta corrediza y la ola de luz de los anillos. Es arquitectura pasiva con dos funciones: `Puerta(Abrir)` y `Ola(T0)`.
- 🔴 **Hall2 se coloca girado para que su puerta quede donde hoy está la puerta de entrada (−X).** Así el eje del recorrido de hoy sirve sin cambios y solo se mueven las paradas (son `ArrowComponent` que se arrastran).
- Director: **hija** `BP_HallDirectorV7_SC` de `BP_HallDirector_SC`. Conserva la API que lee la Obra: `HallIntro`, `HallReturn`, `HallExit`, `bHallDone`, `bHudBorn`, `bReturnDone`, `bExitDone`, `DoorW`, `DoorE`, `ChosenSoul`, `bRightHanded`, `LeadActor`, `StopExit`. Sobreescribe las funciones de secuencia y de puerta. Las fuentes de hoy están en `VR_Test/Saved/ClaudeScripts/Hall/dsl/*.dsl` (28 grafos): se diseña **sin abrir el editor**.

### 3.2 Entrada (reemplaza los pasos 0-9 de `HallEnterIntro`)
| Paso | Qué pasa | De dónde sale |
|---|---|---|
| 0 | Negro. Pawn en `StopStart`, puerta cerrada, Hall apagado, Alma oculta | paso 0 de hoy |
| 1 | Nos acercamos: caminata con perfil trapecio (frenada física) | `HallWalk` de hoy, misma curva |
| 2-4 | VO_01a/b/c mientras avanzamos | igual |
| 5 | **Se ilumina** el Hall2 a medida que nos acercamos (fachada y labios de la cápsula) | reemplaza "se enciende el portal" |
| 6 | **Nos paramos frente a la puerta**. Sin timbre: no existen los pasos 6 y 7 de hoy ni VO_01d / VO_01h | — |
| 7 | **La puerta se abre**: corre +X 370 cm en 2 s, smoothstep | LEEME de Hall2 |
| 8 | **Entramos**: caminata hasta `StopInside`. Al cruzar, dos olas de luz suben por los anillos (duda D8) | LEEME de Hall2 |
| 9 | La puerta se cierra detrás | paso 11 de hoy |

`DoorW` sigue siendo "cuánto abrió la puerta de entrada" (la Obra lo usa para el ambiente del Hall).

### 3.3 Adentro (pasos 10-25 de hoy: se conservan)
Alma aparece sobre el centro del disco de la base · toma del sensor · elección del alma · explicación de las cinco etapas · nace el HUD. Mismas voces, mismos cortafuegos, misma mecánica.
- Hall2 **no tiene baldosas**. La explicación de las etapas (VO_06a..g) conserva los cinco títulos de etapa de hoy (`Title0..4`, texturas `MI_TourTitle_*`), que aparecen de a uno con su color. Ver duda D5.
- Alturas y distancias de Alma, del sensor y de las almas: las de hoy, relativas al asiento. Se ajustan solo si Hall2 las tapa.

### 3.4 Salida por el portal (reemplaza los pasos 26-30 y `HallExit`)
1. Alma invita (VO_07) y **aparece el portal** frente al usuario, con su armado de 1,5 s.
2. El pawn avanza hacia él con la misma caminata (aceleración suave, velocidad tope, frenada física). Tope de partida: 1,2 m/s y ≤ 0,5 m/s².
3. Mientras avanza, **todo se funde a BLANCO**: el velo de la Obra (esfera fija en el mundo, `M_TourVeil_SC`) con `CTop`/`CHor` en blanco y `Floor` en 0. Lo escribe `V7Veil`.
4. Con el blanco pleno: se cambia de celda, y el blanco **pasa al color del velo de la etapa** antes de que se revele el título (el título de hoy está pensado sobre el color del cielo de la etapa: duda D11).
5. `DoorE` pasa a significar "cuánto avanzó la salida por el portal" (la Obra silencia el ambiente con `DoorE` > 0,05).

El mismo portal sirve al final: después de SHARE / DON'T SHARE, portal → blanco → constelación y créditos. En SHARE, el alma sale por el portal (duda D14).

**El portal (por diseñar y modelar, tarea V7-007).** Familia "piedra en capas": caras blancas, junta oscura fina, espalda celeste pálido; nada figurativo. Punto de partida: un aro vertical por capas, de ~2,2 m, con una membrana de luz blanca adentro que crece hasta llenar la vista. Presupuesto: ≤ 10.000 triángulos, 1 material opaco + 1 membrana unlit. Armado desde el centro en 1,5 s y desarmado en 1,2 s. Se cierra en 90 minutos: una versión simple y limpia vale más que una ambiciosa a medias.

### 3.5 El final
Hoy: última carga con rampa a negro → fase 10 (se va el HUD) → fase 11 (regreso por la oscuridad, puerta, caminata) → fase 12 (resultados).

V7: **última carga → negro → el negro se abre y ya estamos adentro, frente a los resultados.**
- La fase 11 queda en un salto bajo el negro: `HallReturn` (sobreescrita en la hija) teletransporta al pawn a `StopCard`, deja el Hall encendido y marca `bReturnDone` enseguida. Sin puerta ni caminata.
- La coreografía de resultados (el pez que nada hasta su lugar, el cuadro, los botones, las voces) es la de hoy.
- Tiempos: `Regreso_HallA`, `Regreso_VeloIni`, `Regreso_VeloFin`, `Regreso_PezA` en `DA_Partitura_V7`.
- 🔴 En las fases 10-11 de hoy el anillo va delante de la cámara (`FinalRing`). Es de la Obra y se conserva tal cual; **cualquier cosa nueva** en ese tramo pasa la prueba de cabeza.

---

## 4. Alma Lab y la protoameba

### 4.1 Alma
**El problema.** `BP_AlmaLab_SC` tiene otra API (`Appear`, `Disappear`, `MoveNext`, `Speak`, `StopVoice`) y otra forma de recibir la voz (rasgos precalculados por clip). El director, el Hall y los ensayos llaman a `BP_Alma_SC` (`AppearAt`, `MoveTo`, `SayClip`, `PlayClip`, `Disappear`) en decenas de lugares.

**Decisión de partida: PIEL (peldaño 2).** `BP_AlmaV7_SC` = duplicado de `BP_AlmaLab_SC` con una referencia `Driver` a una `BP_Alma_SC`.
- El `Driver` sigue haciendo todo lo de hoy (posiciones, tiempos, voces); solo su cuerpo queda invisible.
- La piel copia cada cuadro la posición del `Driver`, detecta cuándo aparece, viaja o se va, y corre las animaciones de Alma Lab (entrada `exhale_rev`, salida `exhale` 1,8 s, viaje `glide`).
- La voz: lee qué clip suena en el `Driver` y su tiempo, y busca los rasgos de ese clip. Hay que **precalcular los rasgos de todas las voces de la obra** (`tools/alma_lab/unreal/precalc_voz.py` sobre los wav de `Obra/Audio` y `Hall/Audio`; se puede hacer sin editor).
- Una piel por cada `BP_Alma_SC` que la obra muestra: `ObraAlmaA`, `ObraAlmaB`, la del Hall y la de cada ensayo.

**Alternativa si la piel no queda estable:** clase hija de `BP_Alma_SC` que sobreescribe las cinco funciones (peldaño 3). La elección se cierra en V7-012, con revisión.

**Riesgos a verificar:** que la duración de aparición y de viaje de la piel no desfase lo que el director espera; que el cuerpo del `Driver` no reaparezca (un solo escritor de su visibilidad); el costo con dos Almas presentes (medido: ~0 ms en reposo, ~0,5 ms hablando, por Alma).

### 4.2 Protoameba
- Material nuevo `M_ProtoSoulV7_SC`: el sombreado mate de `M_AlmaLab_SC` (luz falsa, terminador, rim, ambiente), con los **nombres de parámetros que `BP_ProtoSoul_SC` ya empuja** mapeados adentro. Así el BP no cambia (peldaño 1). Sin reactividad a la voz y sin motas de partida.
- Dónde aparece la protoameba y con qué material: inventario con `tools/unreal/deps.py` (quién usa `M_ProtoSoul` y sus instancias) en V7-010.
- Malla: icoesfera nivel 4 para las cinco del Hall; nivel 3 para las del HUD. La de nivel 5 de Alma (20.480 triángulos) no se multiplica por cinco.
- Ver duda D6: si las cinco almas conservan sus mallas distintas o pasan todas a la esfera deformada de Alma Lab.

---

## 5. Presupuesto de rendimiento (Quest 3, 72 Hz, 13,9 ms)

**Meta por tramo** (la misma que usó la V6): **≥ 71 fps de promedio y `App` ≤ 11,5 ms**. Cuadros repetidos solo con el velo pleno.

Reglas duras: todo unlit, sin luces dinámicas ni posproceso nuevo; texturas ≤ 2048; **una sola capa translúcida grande a la vez** (velo, lámina del panel o membrana del portal: nunca dos superpuestas a pantalla llena).

| Tramo | Lo nuevo que se ve | Triángulos nuevos | Techo del costo nuevo (estimado, a medir) |
|---|---|---|---|
| Hall | Hall2 (86.137, 11 mallas), 5 protoamebas, Alma, HUD2 al final, portal | ~135.000 | `App` total ≤ 9,5 ms |
| Entering | HUD2, mando → sensor, Alma, panel, metaball de malla (medido 2,9-3,2 ms contra 7,0 del raymarch) | ~75.000 | etapa ≤ 11,0 ms; es la más pesada |
| Recognizing | HUD2, sensor, Alma, panel | ~65.000 | ≤ +1,2 ms sobre la Obra |
| Loving | HUD2, Alma, panel | ~60.000 | ≤ +1,0 ms |
| Attracting | HUD2, 2 mandos (12.246 c/u; los de hoy tienen 17.752), Alma, panel | ~80.000 | ≤ +1,0 ms |
| Surrounding | HUD2, mando, paleta (19.798), Alma, panel | ~85.000 | ≤ +1,2 ms; los trazos mandan |
| Cargas | contenedor (16.400) | +16.400 | ≤ +0,3 ms |
| Final | Hall2, cuadro de resultados, HUD2, Alma, portal | ~135.000 | ≤ 10,0 ms |

Por pieza: HUD2 32.600 triángulos y 3 materiales (≤ 0,4 ms) · Alma ≤ 0,5 ms hablando (medido) · panel ≤ 0,8 ms mientras está (una lámina translúcida de 137 × 75 cm a 1,5 m, como la de Inner Canvas) · portal ≤ 0,6 ms · sensor y mandos ≤ 0,2 ms cada uno.

**Cómo se mide.** Sin APK no hay número real: en el editor solo se cuentan triángulos y llamadas de dibujo por tramo. Con APK `v7`: `tools/obra_v7/medir_v7.sh`, dos pasadas, tabla por tramo (una línea de base son dos pasadas). Si un tramo no llega: primero se apaga lo nuevo de a una pieza para encontrar cuál pesa; no se toca la mecánica.

---

## 6. Variante de empaquetado

- Entrada nueva en `VARIANTES` de `tools/unreal/empaquetar_obra.py`, calcada de `v6`: paquete **`com.almadigital.soulchargerv7`**, nombre "Soul Charger V7", carpeta `Android_ObraV7`, `quest=True`, mapas = `L_SoulCharger_V7` + las 6 celdas, mapa de inicio `L_SoulCharger_V7`. El empaquetador cambia el ini solo mientras cocina y lo restaura.
- `instalar_quest.ps1 -Variante v7`: app aparte, no pisa ninguna instalada.
- Primero siempre `--en-seco`. Development, nunca Shipping.
- **Cuándo se empaqueta: duda D9.** Por defecto, al final de todo y solo con la V7 probada y revisada. Las versiones entregadas van a `Packagings/Soul Charger V7/`.

---

## 7. Para que mañana Beltrán pruebe de principio a fin

### Imprescindible (en este orden; cada hito deja una V7 que corre entera)
| Hito | Qué | Se da por bueno con |
|---|---|---|
| **M0** | Clon de la Obra en `ObraV7/` | Humo V7 OK · humo de la Obra OK · censo de las copias = censo del origen |
| **M1** | Hall2 con la entrada nueva (sin timbre), salida por portal a blanco, final directo | Humo V7 OK · prueba de cabeza del velo, el portal y el título · velocidades del pawn medidas |
| **M2** | Alma Lab como Alma · contenedor + HUD2 · sensor, mando y paleta (P0, mecánica intacta) · metaball verificado | Por pieza: gesto con input real, lado a lado con la Obra, estado estable |
| **M3** | Panel de instrucciones en todas las etapas · armado y desarmado de cada objeto (P1) · shader de la protoameba | Una sola fuente de instrucciones por etapa · armados medidos (1,5 s / 1,2 s) |
| **M4** | Verificación total y entrega | Revisión por etapa a velocidad 1 · humo V7 y Obra · `git status` limpio fuera de `ObraV7/` · guía de qué mirar |

**Regla de corte.** Cuando el director marque el cierre, lo que no tenga revisión y prueba **no entra**: se vuelve al último hito verde y se lista en el informe como pendiente. Una V7 con menos piezas nuevas pero que corre es el resultado correcto; una con todo pero rota, no.

### Deseable (solo si M4 está verde)
- APK `v7` instalado y medición por tramo en el visor.
- Sonidos propios de los armados, la puerta y el portal.
- La línea fina en las costuras del metaball.
- Celdas alternativas detrás del mismo contrato: Attracting V4 (el hang) y Loving sin EEG (duda D1).
- Robot de Windows para grabar.

### Lo que este plan NO hace
No cambia mecánicas, no genera voces nuevas (duda D10), no toca la Obra, la demo, Inner Canvas ni la V6, y no hace commits.
