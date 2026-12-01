# Diseño del flujo V7: Hall, portal, blanco y final directo (V7-014)

> INT, 2026-11-23 03:30. **Diseño, no construcción.** Base: `GUION-V7.md` (NAR, con D20 revocada) · `PLAN-V7.md` §1.5, §3 · trackers `BP_HallDirector_SC.md`, `BP_Obra_SC.md` · fuentes `Saved/ClaudeScripts/Hall/dsl/*.dsl` (09-30) y la cosecha de la Obra `ObraV6/src/harvest/obra_*.dsl` (11-21).
> Lo marcado **[V]** se confirma leyendo el grafo VIVO en el turno TK-08 (solo lectura) antes de escribir una línea: las `.dsl` del Hall son anteriores a varios cambios del 10-01.
> Revisión previa: REV. Tareas que salen de acá: V7-106, V7-207, V7-208 (y el gancho de V7-301/302).

---

## 0. Resumen en seis líneas
1. **Hall:** hija `BP_HallDirectorV7_SC` de `BP_HallDirector_SC`. Sobreescribe **5** funciones (`HallEnterIntro`, `HallEnterReturn`, `HallEnterExit`, `HallDoor`, `HallTickDoors`) y suma 3 propias. La Obra la sigue encontrando con `GetActorOfClass(BP_HallDirector_SC)` (probado en TK-01: la de la hija corre, llamada por el tipo del padre).
2. **Director:** una sola cirugía nueva en `BP_ObraV7_SC`, el nodo `V7Flow(Dt)` al final de la rama `Booted` de `TickAll`, después de `FinalFlow`. Todo lo nuevo vive en grafos nuevos: `V7Veil`, `V7Final` y `V7Salida`. `V7Panel` y `V7Objetos` se agregan después, como llamadas dentro de `V7Flow`.
3. **Blanco:** lo escribe `V7Veil` con el velo de la Obra (`Veil`, `M_TourVeil_SC`), **solo dentro de dos ventanas**, y lee el estado de la hija. Afuera de las ventanas no escribe nada.
4. **Portal:** un actor `BP_PortalV7_SC` (ART/ANI) que **solo** maneja la hija: lo coloca en su TargetPoint, lo arma y lo oculta.
5. **Final directo:** `V7Final` salta el pawn a `StopCard` bajo el negro, en el primer cuadro de la fase 11. `HallEnterReturn` de la hija solo dice `VO_34a` y marca `bReturnDone`.
6. **Tiempos nuevos:** una clase nueva `BP_PartituraV7_SC` (solo las perillas `P_V7`) y su DA `DA_PartituraV7`. `DA_Partitura_V7` (las 60) no se toca.

---

## 1. Dónde viven los tiempos nuevos (decisión PLAN §1.7)
| Opción | Por qué no / por qué sí |
|---|---|
| Hija de `BP_Partitura_SC` | `DA_Partitura_V7` ya existe con la clase del padre y no se le puede cambiar la clase. Habría que crear un DA nuevo y recargar las 60, y eso pone en riesgo lo que el humo M0 ya probó |
| Variables "Partitura V7" en `BP_ObraV7_SC` | No las ve la hija del Hall sin conocer al director. Y un tiempo dejaría de estar en un Data Asset |
| ✅ **Clase aparte `BP_PartituraV7_SC` (PrimaryDataAsset) + `ObraV7/Partitura/DA_PartituraV7`** | Las 60 quedan donde están. El director y la hija tienen una variable `PartituraV7` (CDO) y leen el DA directo: `Class|BPPartituraV7SC|GetX` (trampa 1 de `BP_Partitura_SC`: el DSL quita los `_`). Sin copias en variables y sin `LoadPartitura` nuevo |

Perillas: exactamente `P_V7` de `tools/unreal/partitura_v7_def.py`, con los nombres de NAR. Falta una (§5.3): **`SalidaP_EsperaAlma`** no hace falta si se confirma [V3]. El documento `PARTITURA-V7.md` sale de ese archivo (V7-208).
⚠ El editor web de la Partitura (`partitura_export_job.py`) lee un solo DA: el segundo no lo ve. Queda anotado; no es de esta noche.

---

## 2. La hija del Hall: `BP_HallDirectorV7_SC`
`/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC`, hija de `/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC`. Reemplaza a la instancia `HallDirector` de `V7_Hall`, en el mismo lugar, con **todos** sus valores de instancia copiados y releídos (receta de TK-01: diff instancia vs CDO). El label, el tag y las flechas van igual. Las flechas `Stop*` son componentes heredados y sus overrides de instancia también se copian.

### 2.1 Qué se sobreescribe (lista cerrada)
Todas son funciones sin retorno, así que se sobreescriben **como evento** (`add_event "<Nombre>"` → `Event<Nombre>`, gotchas "Herencia de Blueprints"). La `HallTickSteps` del padre las llama sobre `self` y corre la de la hija.
| Función | Por qué | Qué cambia |
|---|---|---|
| `HallEnterIntro` | Sin timbre, con puerta corrediza y salida por portal | Copia del grafo **vivo** [V1] con los pasos 4-9 y 25-30 cambiados (§2.3). Los pasos 0-3 y 10-24 se copian tal cual |
| `HallEnterReturn` | Final directo | Dos pasos: voz y fin (§4.2) |
| `HallEnterExit` | Salida final por el portal | Cuatro pasos (§5.2) |
| `HallDoor(East, Open)` | La única puerta es la de Hall2 y es de entrada | §2.4 |
| `HallTickDoors(DT)` | Hoy gira las hojas y escribe `MPC_Hall_SC.DoorColor`; Hall2 corre su puerta | §2.4. Además llama a `V7HallTick(DT)` al final: es el gancho de cada cuadro, sin tocar el `EventTick` del padre |

**No** se tocan: `HallIntro`/`HallReturn`/`HallExit` (son eventos custom, la API), `HallWalk`/`HallTickWalk` (la caminata trapecio es la de la Obra), `HallTickSteps`, `HallTickTouch` (sensor y elección), `HallTickPick`, `HallTickLead`, `HallTickTiles`, `HallSay`, `HallLight`, `HallBoot`.

### 2.2 Lo nuevo de la hija (funciones y variables propias)
| Nombre | Qué es |
|---|---|
| `V7Boot()` | Se llama una vez desde `V7HallTick` si `bV7Booted` es false. Cachea por tag: `Hall2` (tag `hall2`, `BP_Hall2_V7_SC`), `Portal` (tag `hall_portal_v7`, `BP_PortalV7_SC`), los TargetPoints `hall_portal` y `hall_portal_final`. Calcula `PuertaMundo` (la puerta de Hall2 en el mundo: `Hall2.TransformLocation(0, 833, 195)`) y `AdentroDir` (de la puerta al centro). Sin Hall2 o sin portal, **todo sigue igual sin lo visual**: cada uso va con `IsValid` |
| `V7HallTick(DT)` | Por estado, cada cuadro (gotcha 527): la puerta de Hall2, las olas, el armado del portal del inicio y `DoorE` de la salida (§2.3, §2.4) |
| `V7PortalFinal()` | La llama `V7Salida` del director: coloca el portal en `hall_portal_final` y lo arma (§5.1) |
| `PartituraV7` (ref al DA) · `bV7Booted` · `bOlaHecha` · `bPortalArmado` · `bV7SalidaLibre` (la escribe solo el director, §5.3) · refs `Hall2`, `Portal`, `TpPortal`, `TpPortalFinal` · `PuertaMundo`, `AdentroDir` | — |

### 2.3 `HallEnterIntro` de la hija: pasos viejo → nuevo
La numeración se conserva (GUION §0): un paso que sobra queda en 0 s. Así `TestFromStep`, `DebugStart`, `BP_HallRunner_SC` y las marcas del humo siguen apuntando al mismo momento.
| Paso | Hoy (`.dsl` 09-30 + tracker 10-01) | V7 |
|---|---|---|
| 0-3 | Igual | **Igual** (copia del vivo) |
| 4 | `HallSay 2` (VO_01c) + `HallLight(true)` + pasos 2D | **Igual**. `HallLight` prende `BP_HallLights_SC`, que escribe `MPC_Hall_SC.HallLight`. Hall2 se ilumina **si su material lee ese parámetro** (traspaso a MAT, §7). 🔴 (REV F-2) La duración es el `FadeSeconds` de la instancia de `BP_HallLights_SC`, que es un valor de Beltrán: **nadie lo pisa**. `Hall2_LuzDur` se quita de `P_V7` (aviso a NAR; el valor de hoy se lee en TK-08 y se anota en `PARTITURA-V7.md` como referencia) |
| 5 | Espera la llegada + `PaceArrive` | **Igual** |
| 6 | `HallSpawnBell` + VO_01d + cortafuegos `FW_Bell` | `StepDur = Hall2_PausaPuerta`. Sin timbre (`bBellLive` nunca se enciende, así `HallTickTouch` no lo mira) |
| 7 | Campana + `Vanish` del timbre + `PaceBellRing` | `StepDur = 0` (paso vacío) |
| 8 | `HallDoor(Oeste, 1)` + `PaceDoorOpen` | **Igual** (la sobreescrita: §2.4). Total: `Hall2_PuertaDur` + `PaceDoorOpen` |
| 9 | Caminata a `StopInside` (`EnterTime`) + `PaceAlmaAppear` | **Igual**. La ola la dispara `V7HallTick` al cruzar (§2.4) |
| 10-24 | Alma, sensor, almas, títulos, HUD | **Igual** (copia del vivo [V1]). `HallTiles` se sigue llamando: mueve `TileCur`, que enciende las gotas y los títulos. Las baldosas van ocultas (V7-105) |
| 25 | `HallSay 18` (VO_07) | **Igual**. `V7HallTick` arma el portal en `hall_portal` cuando `StepTime ≥ Portal_ArmaRetardo` (latch `bPortalArmado`) |
| 26 | `HallAlmaMove hall_alma_exit` + `MPC DoorColor` + `PaceFollowMe` | `HallAlmaMove hall_alma_exit` + `PaceFollowMe`. `hall_alma_exit` se mueve a la membrana del portal (dato, V7-105). La escritura de `DoorColor` **se conserva** (REV G-2: `MI_Hall2_Vidrio_SC` es hija de `M_Hall_Glass_SC`, que lee `DoorColor`): el vidrio de Hall2 se comporta como el de hoy |
| 27 | `HallAlmaHide` + `HallDoor(Este, 1)` + `PaceDoorOpen` | `HallAlmaHide` (Alma se va en el portal) + `StepDur = Portal_AlmaSale`. Sin puerta |
| 28 | Caminata a `StopFar` (`OutTime`) + `PaceLightsOffOut` | `HallWalk(To = raíz de hall_portal, Dur = Portal_CaminataDur)` + `WaitWalk` true + `Gate` false (espera la llegada). El blanco lo pone `V7Veil` (§3) |
| 29 | `HallLight(false)` + espera la llegada | `StepDur = Blanco_Sostiene + Blanco_AColor`. `Portal.Ocultar`. **Sin** `HallLight(false)`: Hall2 queda encendido bajo el blanco, para el regreso directo (§4) |
| 30 | `HallDoor(Este, 0)` + `bHallDone` + `Mode 0` (ya sin destruir el sensor [V1]) | `bHallDone` + `Mode 0` + log, como el vivo. Sin `HallDoor` |

**Caminatas** (se miden, QA V7-107): la de entrada es la de la Obra (≈ 1,6 m/s, aprobada en el visor: se mide y no se cambia). La del portal usa el mismo trapecio (`AccelTime` 2,5 · `BrakeTime` 3): con D ≈ 6 m y `Portal_CaminataDur` 8,5, v_max = D / (Dur − 2,75) ≈ 1,04 m/s, aceleración ≈ 0,42 m/s² y frenada ≈ 0,35 m/s². Cumple el tope de 1,2 m/s y 0,5 m/s². Si se mueve el portal: `Dur ≥ D/1,2 + 2,75` (GUION §4).
`HallExitEarly` (la Obra corta la caminata con x ≥ 760) no dispara, porque el portal queda en x ≈ +300.

### 2.4 Puerta, ola y `DoorW`/`DoorE` (la API que lee la Obra no cambia de significado)
`HallDoor(East, Open)` de la hija:
- **Oeste y `Mode` 1** (la entrada): `DoorWT = Open`. Si `Open > 0,5`, `DoorOpen` a 0,8 con `ATT_Objeto_SC` en `PuertaMundo` (como el `HallDoor` vivo [V2]; cómo suena al cerrar se copia del vivo).
- **Oeste en cualquier otro modo** (resultados, SHARE, salida final): `DoorWT = Open` **y nada más**. Sin sonido y sin mover la puerta de Hall2. 🔴 Así queda resuelta la espera de SHARE: la Obra llama `HallDoor(false, 1)` [V3] y `DoorW` sube a 1 en `DoorTime`, pero la puerta de Hall2 no se mueve.
- **Este**: `DoorET = Open` y nada más (no hay puerta Este).

`HallTickDoors(DT)` de la hija:
- `DoorW → DoorWT` con `FInterpToConstant`, rapidez `1/Hall2_PuertaDur` en `Mode` 1 y `1/DoorTime` en el resto. `DoorE → DoorET` como hoy, **salvo** en `Mode` 1 con `Step` ≥ 28: ahí `DoorE = WalkT / WalkDur` (el avance de la salida por el portal; la Obra silencia `AMB_03` con `DoorE` > 0,05). Un escritor por estado: esta función es la única que escribe `DoorW` y `DoorE`.
- **Sin** el giro de las hojas `hall_leaf` (el Hall viejo va oculto). **Con** la escritura de `MPC_Hall_SC.DoorColor` del vivo, copiada tal cual (REV G-2: la lee el vidrio de Hall2).
- Al final llama `V7HallTick(DT)`.

`V7HallTick(DT)`, en `Mode` 1:
- **Puerta de Hall2**: `Hall2.SetPuerta(smoothstep(DoorW))`. La hija es la única que la escribe y solo en `Mode` 1. Fuera de la entrada la puerta queda cerrada (`DoorW` volvió a 0 en el paso 11).
- **Ola** (D8): con `Step` 9, `!bOlaHecha` y `dot(pawn − PuertaMundo, AdentroDir) > 0` (cruzó el umbral) → `Hall2.Ola(Hall2_Ola1)` y `Hall2.Ola(Hall2_Ola2)` (Hall2 programa las dos sobre su propio reloj) → `bOlaHecha`.
- **Portal del inicio**: ver el paso 25.

### 2.5 Qué necesita la hija de otros (contratos)
| De | Qué |
|---|---|
| INT V7-105 (yo) | `BP_Hall2_V7_SC` con tag `hall2`, colocado girado yaw 90° (puerta en −X), con `SetPuerta(A)` (la hoja en `(0,833,195)` + A·370 cm en X local) y `Ola(T0)` (escribe `T0` en la MID de `M_Hall2_LineaLuz_SC`; la fórmula está en `piezas.json`). TargetPoints `hall_portal` (~+350, 0, piso; mirando a −X) y `hall_portal_final` (≈ −350, 0; mirando a +X). `hall_alma_exit` en la membrana de `hall_portal`. `StopDoor` corrida a ~−1080 (GUION §2) |
| ART/ANI (V7-007, V7-109) | `BP_PortalV7_SC` con tag `hall_portal_v7`, oculto al nacer, con `Armar()` (1,5 s, que suene `VR_shep_scale_up_01` en el portal: el sonido es del portal), `Ocultar()` y `bArmado`. La hija lo mueve con `SetActorLocationAndRotation` al TargetPoint antes de armar |
| MAT (V7-103) | Los cuatro materiales de luz de Hall2 multiplican su emisivo por `MPC_Hall_SC.HallLight` (el que ya escribe `BP_HallLights_SC`). Así "Hall2 se ilumina" queda en el peldaño 1 y no hay un segundo dueño de la luz del Hall [V4: nombre exacto del parámetro] |

---

## 3. `V7Veil`: el blanco (director)
Lo escribe el velo de la Obra (`Veil`). Sigue la **posición** de la cámara (`TickAll`) y nunca su giro: es D19, y lo verifica la prueba de cabeza de QA. `V7Flow` corre después de `FinalFlow` (y de `FlowVeil`, que está adentro), así que dentro de su ventana el último en escribir es `V7Veil`. **Fuera de las ventanas no escribe.**

| Ventana | Condición (por estado, cada cuadro) | `Amount` | `CTop`/`CHor` | `Floor` |
|---|---|---|---|---|
| **A · salida del Hall** | fase 9 y (hija `Mode` 1 y `Step` ≥ 28, **o** `bHallDone`) (REV G-1: no depende del orden de tick entre la hija y el director) | paso 28: `ease(map(WalkT, Blanco_Ini, Blanco_Fin))` · 29-30: 1 | 28: `BlancoV7` · 29: `lerp(BlancoV7, CTops[0]/CHors[0], ease(map(StepTime, Blanco_Sostiene, Blanco_Sostiene + Blanco_AColor)))` | 0 |
| **B · salida final** | fase 12-13 y hija `Mode` 3 y `Step` ≥ 1 (el paso 0 espera, §5.2) | paso 1: `ease(map(WalkT, Blanco_Ini, Blanco_Fin))` · 2: 1 · 3: `1 − ease(StepTime / SalidaP_BlancoANoche)` | `BlancoV7` | 0 |

- `BlancoV7` = `#FFF6EA`, lineal ≈ (1,0; 0,92; 0,82) (GUION §4). Es una variable de color de autor del director, no un tiempo.
- **Paso del Hall a Entering sin salto:** al final de la ventana A el velo queda en `Amount` 1 con el color de Entering, y `HallLeave` pasa a la fase 0 en el mismo llamado en que la Obra ve `bHallDone` (REV).
- (REV V5, resuelto en la cosecha 11-21) `RunObra` escribe `Amount`, `CTop` y `CHor` en **todas** las fases, en cada cuadro (en las ≥ 10, colores negros), y `V7Veil` corre después. Al salir de una ventana, la Obra vuelve a poner sus valores en el cuadro siguiente: no hace falta un "cierre". Al entrar en la fase 0, `RunObra` escribe `CTops[0]` con `Amount` 1 en T = 0: el paso a Entering es continuo.
- Una sola capa translúcida grande a la vez (PLAN §5): durante A y B el panel no está y la membrana del portal queda debajo del velo.

---

## 4. El final directo
### 4.1 `V7Final` (director)
- Con fase 11 y `!bV7Salto`: `HallTeleport(StopCard)` del Hall (función pública del padre; deja el pawn en la flecha con su yaw 180) → `bV7Salto`. En el mismo cuadro, antes, `HallBack` ya puso el pawn en `StartLoc[5]` y encendió la celda: el salto queda bajo el negro, a `Regreso_HallA` 0,3 de la fase 10. El velo abre después (`Regreso_VeloIni` 0,2 → `VeloFin` 1,4 de la fase 11).
- Se resetea con fase ≠ 11.
- Hall2 está encendido (el paso 29 ya no lo apaga) y su puerta cerrada (`DoorW` 0 desde el paso 11).
### 4.2 `HallEnterReturn` de la hija
La llama `HallReturn`, que lanza la Obra (`ReturnCheck`) a `Regreso_PezA` 1,6 junto con el pez como `LeadActor`.
| Paso | Qué |
|---|---|
| 0 | `HallAlmaHide` · `DoorWT/DoorET` 0 · `SetTitles false` · `HallSay 19` (VO_34a) · `StepDur = (StepDur − VOAir) + Regreso_TrasVoz` |
| 1 | `bReturnDone` · `Mode 0` · log `HALL: HallReturn terminado (bReturnDone)` |
- Sin teletransporte, sin luz, sin puerta y sin caminata. `HallTickLead` del padre (`Mode` 2) pone al pez 1,8 m delante del pawn, como hoy. Después `FlowFinal` lo lleva a `RingSpot`.
- 🔴 **Aviso a NAR:** `VO_34a` entra a 1,6 (cuando la Obra llama `HallReturn`) y no a `Regreso_VozA` 1,4. Adelantarla pediría una cirugía en `ReturnCheck`, fuera de la lista cerrada. Propuesta: borrar `Regreso_VozA` de `P_V7`, o dejarla en 1,6 y documentarla como "igual a `Regreso_PezA`". Lo decide NAR.
- QA: `FinalRing` adelanta el contenedor 1,4 m en 8 s durante la fase 11. Ahora la fase dura ≈ 1,6 + 4,0 + 0,5 = 6,1 s, así que llega a ~75 % del recorrido. Mirar que no salte al empezar los resultados.

---

## 5. La salida final por el portal (D20 revocada)
### 5.1 El portal del final: `V7Salida` (director)
- Elección hecha = `ShareSt` ≥ 7 [V6: confirmar en `SharePickStep` qué número marca la elección]. `V7Salida` guarda `V7ElegidoAt = PT` (latch) y, con `PT ≥ V7ElegidoAt + SalidaP_PortalA`, llama una vez `V7PortalFinal()` de la hija.
- El nado de SHARE: `final_fish_door` y `final_fish_away` pasan a la membrana del portal final y ~1 m detrás. Es un dato, se hace en V7-207, en el persistente `L_SoulCharger_V7` (ahí están, grep 03:33).
- `HallDoor(false, 1)` de SHARE (a 2,5 s en `ShareAnswer`): la hija solo sube `DoorW` (§2.4).
### 5.2 `HallEnterExit` de la hija
La llama `HallExit`: `ExitCheck` en la fase 13, o `ShareWalkCheck` a 1,2 s del SHARE, si sigue vivo [V3].
| Paso | Qué | Avanza |
|---|---|---|
| 0 | Espera: `Gate = bV7SalidaLibre` (la escribe `V7Salida`, §5.3) | cuando el portal ya está armado y el alma de SHARE ya entró |
| 1 | `HallWalk(To = raíz de hall_portal_final, Dur = Portal_CaminataDur)` **sin pasos** (como la salida final de hoy) · `StepDur = Blanco_Fin` | por tiempo (el blanco ya está pleno) |
| 2 | Bajo el blanco: `HallTeleport(StopExit)` (corta la caminata) · `HallLight(false)` · `Portal.Ocultar` · `HallFogSet(true)` · `HallTiles 5 0` · `StepDur = Blanco_Sostiene` | por tiempo |
| 3 | `StepDur = SalidaP_BlancoANoche` (el blanco baja a la noche: §3, ventana B) | por tiempo |
| 4 | `bExitDone` · `Mode 0` · log `HALL: HallExit terminado (bExitDone)` | — |
- `HallTickLead` del padre mueve en `Mode` 3 al `LeadActor` (el pez, ya oculto) y puede llamar `HallDoor(false, 1)`: con la hija es inofensivo.
- La caminata del final va de `StopCard` (x 300, yaw 180) a x ≈ −350: ≈ 6,5 m, con los mismos números de §2.3.
### 5.3 `bV7SalidaLibre` (un escritor: `V7Salida`)
`= V7PortalListo AND (NOT Shared OR ShFade)`, donde `V7PortalListo` = `Portal.bArmado` (o "pasó `SalidaP_PortalA` + `Armado_Dur`" si no hay portal). Así, en SHARE no caminamos hasta que el alma se apagó en el portal (`ShFade`, ≈ 7 s), y en DON'T SHARE caminamos apenas el portal está armado. No hace falta otra perilla.

---

## 6. `V7Flow` y la cirugía del director
- **Cirugía (la única nueva, PLAN §1.5 cirugía 3):** en `TickAll`, rama `Booted`, un `CallFunction|V7Flow` con `Dt` = `Dt × Speed` (el `_returnvalue_1` del grafo), cableado **después** de `FinalFlow`. Se toca solo el nodo alcanzable desde la entrada (`find_nodes` + `get_node_infos`); las islas huérfanas heredadas no se tocan (trampas 1 y 12).
- `V7Flow(Dt)` = `V7Veil()` → `V7Final()` → `V7Salida()`. Más adelante: `V7Panel()` (MEC, V7-301) y `V7Objetos()` (ANI, V7-302), como llamadas nuevas dentro de `V7Flow`, que es un grafo nuevo: no es cirugía de la Obra.
- Variables nuevas del director (categoría `V7`): `PartituraV7`, `BlancoV7`, `bV7Salto`, `V7ElegidoAt` (−1), `bV7PortalPedido`. Los cambios de estructura se hacen con `Test_QuestCtrl` abierto (gotcha 402).
- Todos los tiempos salen de `DA_PartituraV7`. En los grafos nuevos no hay literales de tiempo, salvo los de la geometría del Hall2 (370 cm, la pose de la puerta), que son medidas del paquete.

---

## 7. Traspasos
- **MAT (V7-103):** `M_Hall2_Luz_SC` (y sus cuatro instancias) con el emisivo × `MPC_Hall_SC.HallLight` [V4]. `M_Hall2_LineaLuz_SC` con los parámetros de la ola (`T0a`, `T0b`, o lo que diga `piezas.json`) en la MID que crea `BP_Hall2_V7_SC`.
- **ART/ANI (V7-007, 109, 302):** la API del portal de §2.5. El portal no se desarma a la vista (GUION §4): lo tapa el blanco y se oculta.
- **NAR:** `Regreso_VozA` (§4.2). `SalidaP_EsperaAlma` no hace falta (§5.3).
- **QA (V7-107):** marcas del humo del Hall (el paso 6 ya no es el timbre; el Hall termina en el paso 30 sin cruzar la Este); velocidades de las dos caminatas al portal; prueba de cabeza del blanco (ventanas A y B); el `FinalRing` del regreso (§4.2).
- **MEC (V7-301):** `V7Panel` se cuelga de `V7Flow`. Durante las ventanas A y B no hay panel.

---

## 8. Lo que se verifica en el grafo vivo (turno TK-08, solo lectura, ~15 min)
| # | Qué | Dónde | Cambia el diseño si… |
|---|---|---|---|
| V1 | `HallEnterIntro` vivo entero (pasos 0-30) | `BP_HallDirector_SC` | — (se copia de ahí, nunca de la `.dsl`) |
| V2 | `HallDoor` y `HallTickDoors` vivos (sonido al abrir y al cerrar, `DoorColor`) | `BP_HallDirector_SC` | — |
| V3 | ¿Existe `ShareWalkCheck` en `BP_Obra_SC`? ¿Quién espera `DoorW` ≥ 0,99? | `BP_ObraV7_SC` (`ShareAnswer`, `FlowConst`, `ShareSwim`) | si algo espera `DoorW` fuera del Hall, se confirma que la subida de §2.4 alcanza |
| V4 | Qué escribe `BP_HallLights_SC` en `MPC_Hall_SC` | `BP_HallLights_SC.PushMPC` | el nombre del parámetro para MAT |
| V5 | ✅ resuelto por REV en la cosecha: `RunObra` escribe el velo en todas las fases | — | se quitó el cierre de B |
| V6 | El número de `ShareSt` que marca la elección | `SharePickStep` | la condición de §5.1 |
| V7 | ✅ (grep sin editor, 03:33) `final_fish_door`/`final_fish_away` están en el **persistente** `L_SoulCharger_V7` (y en `BP_ObraV7_SC` como tag) | — | se mueven en el persistente V7 (V7-207) |
| V8 | Los `HallEnterReturn`/`HallEnterExit` vivos y su relación con `HallExitEarly`/`HallCutWalk` | los dos BPs | — |
| V9 (F-2) | `FadeSeconds` de `BP_HallLights_SC_C_0` en `V7_Hall` y en `Test_Hall` | instancias | el valor de referencia de la luz de Hall2 |
| V10 (F-3) | Overrides de los componentes del director del Hall (`DefaultSceneRoot`, las 7 flechas `Stop*`) y quién en `V7_Hall` o en el persistente tiene una referencia a `BP_HallDirector_SC_C_0` | instancias | qué se copia y qué se re-apunta al reemplazar |
| V11 (F-1) | `Hall/dsl_v2/` (6 grafos) contra el vivo | — | cuál es la base de la fuente propia |
Salidas a `ObraV7/out/tk08_*.dsl` y `tk08_resumen.json`. `read_graph_dsl` ensucia `BP_HallDirector_SC` y `BP_ObraV7_SC`: el primero **no se guarda**; el segundo se guarda solo si no cambió nada (o tampoco).

## 8.a Resultado de TK-08 (03:54; detalle en `estudio/turnos/TK-08-INT-lectura.md`)
- V2: el `HallDoor` vivo suena solo al abrir. La hija copia eso: el sonido va en `PuertaMundo` y no hay sonido al cerrar (GUION §3, paso 11: "como hoy" = sin sonido). `DoorColor` se escribe en `HallTickDoors` con `Mode` 1: se copia.
- V3: `ShareWalkCheck` existe (en SHARE, `HallExit` a 1,2 s con `LeadActor` None). Nadie espera `DoorW ≥ 0,99`. §5.3 lo cubre.
- V4: `MPC_Hall_SC.HallLight` (+ `FrameLight`), en `/Game/SoulCharger/Hall/Materials/MPC_Hall_SC`.
- V6: la elección = `ShareChoose`. En `V7Salida`, "elección hecha" = `ShareSt` ≥ 7 [se confirma leyendo `ShareChoose` en TK-11; si no, latch sobre `Shared` o sobre `ShareSt` ≠ 6].
- V9: `FadeSeconds` 3 (en `V7_Hall` y en `Test_Hall`).
- V10: overrides de la instancia del Hall: `StopInside` x −450,53 y `StopCard` x 396,45. Nadie guarda una referencia al director del Hall. La caminata del final (§5.2) arranca en x 396.
- V11: `dsl_v2` difiere de lo vivo y el read pierde literales: fuente propia, a mano (F-1).
- Trampa: las llamadas a self en los grafos V7 se escriben `CallFunction|X`; el DSL nombra la clase V7 como `BPObraSC`.

## 8.b Condiciones de REV antes de TK-10 (03:29)
- **F-1 · Fuente propia de la hija.** No se reescribe desde un `read_graph_dsl` (trampa 7: pierde pines), ni desde `Hall/dsl`, `Hall/dsl_v2` u `obra/step2.json`. Después de TK-08 escribo `ObraV7/src/tk09/hija_HallEnterIntro.dsl` (y las otras 4) **a mano**, en DSL de escritura, usando la lectura viva como referencia paso por paso. Verificación en TK-10: leer la hija y compararla **nodo por nodo** con el padre en los pasos 0-3 y 10-24 (script `cmp_pasos.py`: cuenta y tipo de nodos por caso del `switch`, literales y pines conectados). Si un paso no coincide, la hija no se coloca.
- **F-2 · Sin pisar `FadeSeconds`.** Ver el paso 4 de §2.3.
- **F-3 · Reemplazo de la instancia del Hall.** Se copian: (a) el diff de variables contra el CDO del padre; (b) los transforms de `DefaultSceneRoot` y las 7 flechas `Stop*`, componente por componente, releídos después; (c) el tag, el label y el transform del actor. Las referencias de otros actores a `BP_HallDirector_SC_C_0` (lista de TK-08) se re-apuntan a la instancia nueva y se releen. Conteo de actores antes y después.

## 9. Orden de construcción propuesto (después de REV)
1. **TK-08** (solo lectura, 15 min): §8. Corrijo este documento con lo que salga.
2. **TK-10** (riesgo A, ~40 min, V7-106 parte 1 + V7-208 parte 1): `BP_PartituraV7_SC` + `DA_PartituraV7` (valores de `P_V7`, releídos). La hija con sus 5 overrides y 3 funciones, escrita entera desde fuentes preparadas, con `Test_QuestCtrl` abierto. Después: reemplazo de la instancia de `V7_Hall` (diff instancia vs CDO del padre) y humo V7. **Funciona sin Hall2 y sin portal** (todo lo visual va con `IsValid`), así que no espera a MAT ni a ART.
3. **TK-11** (riesgo A, ~30 min, V7-207 parte 1): variables y grafos `V7Flow`/`V7Veil`/`V7Final`/`V7Salida` en `BP_ObraV7_SC` + el nodo de `TickAll` + humo V7. Con eso el blanco, el final directo y la salida por el portal corren de punta a punta todavía sin modelos.
4. V7-105 (Hall2 colocado) y V7-109 (portal) se enchufan después por tag, sin tocar los grafos.
