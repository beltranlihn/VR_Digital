---
name: soul-charger-esqueleto-estado
description: "estado del esqueleto de Soul Charger al 2026-08-13: recorrido en un spline unico, salas en paradas reales, modo diseno con anchors, y que falta probar en visor"
metadata: 
  node_type: memory
  type: project
  originSessionId: 94fecb90-ebc3-43ab-802e-b1f7ec9b1b6a
  modified: 2026-08-13T18:25:07.010Z
---

Rama `core/esqueleto`. 🔴 **Lo canonico esta en el REPO** — plan vivo `docs/historia/PLAN-2026-08-13.md`, estado `docs/historia/ESTADO-STAGES.md`, trackers `.claude/skills/unreal-vr/blueprints/` (`_INDEX.md` primero), trampas `references/gotchas.md`. Esta nota es solo el mapa de alto nivel para retomar rapido.

## Arquitectura vigente (post-reestructura del 2026-08-13)
- **Un solo spline cubre todo el viaje**: `BP_Journey` (Core/Movement/), componente `Route` con **8 paradas** arrastrables en el viewport — 🆕 2026-08-13 noche (tras el primer visor): X = **−2300** (aparicion lejos en el vacio, = PlayerStart y menu) · **−650** (llegada a 1,5 m de la puerta del Center; la puerta se deriva sola de esta parada + `DoorAhead` 150 = −500, el timbre es el anchor `BellSpawn` en −615/25/130) · 0 (Hall) · 1200 · 2400 · 3600 · 4800 · 6000. `LegTimes` hoy `[10,5,8,8,8,8,8]` — **el tramo 1 se CAMINA** (entrada al Hall tras el timbre, sin fade ni teleport). Todo por `GetLocationAtSplineInputKey` (nunca por distancia). ⚠ Escribir `SplineCurves` sobre una instancia arrastrada NO aplica (instance data la restaura en silencio): receta = CDO (`Route_GEN_VARIABLE`) + remove/add de la instancia (gotchas.md).
- 🆕 **La sala siguiente aparece JUNTO con la compuerta** (feedback visor 2026-08-13): `ShowNextRoom`/`PlaceNextTry`/`PlaceNextRoom` en el director la muestran, pintan y dejan a luz 0.35 al revelarse la puerta (y en `CorridorArrive` para el Hall) — ya en su lugar, porque la posicion viene del mapa. Y **las particulas del vacio** se apagan al llegar a la puerta del Center (`VoidParticlesOff`) y vuelven en `FinishObra` (`VoidParticlesOn`).
- **Mapeo del director**: `StageIndex n → parada n+2`. El **corredor es el tramo 0** (`StartCorridor` → `WalkLeg(0)`). `BP_Walker` camina con smoothstep y snapea al llegar.
- 🔴🔴 **EL MAPA ES LA AUTORIDAD DE POSICION (decision de Beltran 2026-08-13 noche)**: cada `L_Room_*` guarda su sala en su posicion mundial real (0·1200·…·6000, puerta +460). **El director NO mueve nada en runtime**. Contrato: **mapa = parada del Journey** — si se muda una sala, se mudan ambos.
- 🔴🔴 **LEVEL STREAMING CLASICO (2026-08-13 noche 2)**: los 6 `L_Room_*` son **sublevels registrados** del persistente (panel Levels, metodo Blueprint — paso manual de Beltran, el MCP no puede tocar esa lista). El director usa `GetStreamingLevel` + `SetbShouldBeLoaded/Visible` (sin nodos latentes). Murieron `RoomSerial`, `OptionalLevelNameOverride` y los `Preview_*` (se ven los niveles reales en el editor). ⚠ Trampas del retipado de `CurLevel`/`NextLevel` documentadas en el tracker del director (setters de propiedad = valor primero en el DSL; nombres fantasma al re-crear grafos).
- 🆕 **Anchors de Breath corregidos**: `WidgetSpawn`/`BoxSpawn` estaban en el Hall (X=150/100) y Entering vive en 1200 → **el widget de instrucciones nacia 10 m detras del pawn** (por eso Beltran nunca lo vio). Ahora 1350/1300. Regla: los anchors son coordenadas de MUNDO — al arrastrar una parada, mover sus anchors con ella.
- **Modo diseno** (pedido de Beltran, para autorar la arquitectura en el editor): `BP_Anchor` (Core/Debug/, hijo de `TargetPoint` para no tocar ningun buscador) ×14 reemplazo a los TargetPoints — esfera fantasma + rotulo con su propio tag, ambos hidden in game. Y **6 `Preview_<SALA>` visibles con sus colores** en las 6 paradas, via `bEditorPreview` en `BP_Room` (se auto-destruye en BeginPlay; verificado que NO se replican en PIE — `bIsEditorOnlyActor` no sirve, un LevelInstance igual carga).
- **Breath ya no pide tomar el sensor**: llega puesto desde el Hall (`ForceAttachToHand` en `BP_BreathSensor_V2`, llamado desde `BP_Instructions.SpawnSensorInHand`); el widget salta directo a la pagina 2.

## Auditoria del 2026-08-13 (commits `bc0399a`, `e721cf4`, pusheados, arbol limpio)
Obra completa verificada de punta a punta: tramos 2→6 aterrizan exacto en las paradas 3..7, salas en 1200/2400/3600/4800/6000, `FinishObra` → disolucion, barrido doble ("Accessed None" + "not valid") en cero. 14 huerfanos barridos (todos en `BP_StageDirector`) con `clean_orphans.py` copiado tal cual.

## Heart real en Recognizing (noche 8) — patron Breath aplicado
`BP_HeartSensor` gano `ForceAttachToHand` (copia de V2) y `BP_HeartInstructions` gano `SpawnSensorInHand` (pagina 0 → sensor a la mano habil; su SpawnSensor del case 1 eliminado). El detector corre INVISIBLE (poll CheckHeart lo esconde); widget 5 paginas → calibracion → zona segura head-relative (esfera debug on) → late a BPM OSC (test 75.5) → DriveDescent(bWasInZone): columnas solo en zona → cierre a MaxBeatCount (4 test/15 real) via bStageComplete|bFinishing (el poll de 0.25s le gana al cierre-de-nivel viejo de 2s del sensor y el cleanup lo destruye). 🔴 Anchors SensorSpawn/WidgetSpawn/BoxSpawn ya NO estan en el persistente: DENTRO de cada sublevel (per-sala por visibilidad). MaxBreathCount de Breath = 1 (test rapido, subir despues).

## El negro al llegar: LA FUENTE DEFINITIVA la mostro el VIDEO de Beltran (noche 7)
Los frames revelaron que era LA LUZ DE LA SALA cayendo en el instante exacto de EnterRoom: `ConfigureRoom → BP_Room.Configure → InitRoom → SetLight(InitialLight)` — **Configure re-inicializa la luz por dentro**. Fix: ConfigureRoom ya no llama Configure en la llegada (la sala ya viene configurada del pre-show); solo RampLight desde la luz actual. ⚠ Leccion doble: (1) leer el CUERPO de las funciones llamadas — "Configure" tambien apagaba la luz; (2) **pedir video del visor temprano**: 30 s de frames valieron mas que 3 diagnosticos por log.

## El negro al llegar: TRES fuentes, no una (leccion 2026-08-13 noche 6)
El "se va a negro y vuelve" del visor tenia 3 causas apiladas y arregle solo la primera declarando exito: (1) el Fade de GoBlack (quitado en noche 5), (2) **la viñeta del walker en VignetteMax=1.0** — opacidad TOTAL en el punto medio de cada tramo (bajada a 0.35), y (3) **el GC forzado de UnloadOldRoom** 0.3s tras llegar — hitch a ojos abiertos = parpadeo negro en visor (descarga DIFERIDA: salas viejas quedan ocultas; los placeholders no pesan; decidir la estrategia real midiendo en device). StartFade interpola desde la opacidad actual (Fade(0.0) inocuo). ⚠ Antes de decir "arreglado": enumerar TODAS las fuentes posibles del sintoma.

## Fixes del 2º visor (2026-08-13 noche 5) — ✅ HECHOS, falta re-test
(1) `GoBlack` ya NO funde a negro (el fundido al llegar al centro era resto del modelo viejo; con pre-show el swap ocurre a espaldas). (2) **Recognizing v2**: panel instrucciones + umbral de quietud (sensor persistente en zona pecho pawn+145 r28 + quieto <3cm/0.25s → BP_Descent baja y pulsa 60bpm; fuera del umbral NADA; cierre por InZoneTime>=RecogSeconds). (3) **Attracting v2**: panel instrucciones, beam celeste por DrawDebugLine en BP_AimBeam (solo Development, visual real pendiente), y cierre REAL: dispatcher OnConfirmed del SaveButton bindeado con nodo Assign → StageDone. 🔴 Correccion de Beltran: **sin meshes ni actores colocados — TODO por TargetPoints como L_Touch**: 5 anchors `SlotSpawn0..4` (la etapa spawnea los BP_SeqSlot con StepIndex por punto, antes del AttractDirector) + **20 BubbleSpawn** (arco ±95, r150-210, z105-185). La mesa visual = BP_SeqTable, pendiente como siempre.

## Higiene 2026-08-13 (cierre de jornada)
Barrido de huerfanos sobre los 8 BPs tocados (director + 6 stages + BP_Descent): 1 solo huerfano (getter suelto en HallScan), identical=True, todo compilando. 63 grafos ordenados con `arrange_nodes` (⚠ hallazgo: la tool NO toma un grafo — toma `nodes` array; receta = find_nodes(title:"") → pasar los refPaths). Obra guardada y commiteada; equipo reiniciado al cierre.

## Lo que falta
- 🔴 **Test en visor de Beltran** del flujo completo con la mecanica corregida (eleccion por hover+trigger, alturas nuevas, recorrido por paradas).
- **Dos objetos en la mano durante Entering** (el `BP_Sensor` del Hall + el `BP_BreathSensor_V2`) — preexistente, se resuelve con la unificacion de sensores del §9.3.
- ~~`CorridorLength`~~ ✅ resuelto 2026-08-13 tarde: la puerta del Center se deriva de la parada 1; `CorridorLength` quedo SIN USO (borrar la variable cuando se pueda).
- Dos FAILs del SelfTest son de timing del arnes (corre antes de que exista la primera sala), no del producto.
- Codigo muerto en `BP_Walker`: `StartWalk`/`UpdateWalk`/`BuildPath`.
- Los previews muestran solo `BP_Room`, no el contenido futuro de cada sala: se revisita con sublevels reales cuando Beltran diseñe las salas.

## Decisiones de obra que siguen firmes (revision del 2026-08-12 con Beltran)
6 salas, no 7 — el final no es una sala: al terminar Surrounding **no hay avance**, la arquitectura se deshace en el lugar. Un `.umap` propio por sala (`RoomMaps`). Puerta cerrada hasta llegar. Recognizing: el pawn no se mueve, el entorno desciende. Alma ≠ Proto Soul. Intro con voz mientras se camina.

## Altura (la experiencia es SENTADA)
Camara medida en Z≈185 con el pawn en Z=0. Referencias colocadas a esa altura: candidatas 172, sensor 155. Medir siempre el `CameraComponent` directo — un actor attacheado con KeepWorld arrastra offset. 🆕 **`StaticMeshActor_0` del persistente (cubo 15 cm en (0,0,185), Hidden In Game) es LA REFERENCIA OFICIAL de cabeza sentada de Beltran** para posicionar botones/UI — no borrarlo.

## Narrativa: Alma acompaña en cada sala (2026-08-13) — ✅ HECHO
**Alma viajera implementada y verificada**: el DIRECTOR es su dueño (`AlmaRef` + `MoveAlma`/`AlmaToPoint`/`HideAlma`; hooks en EnterRoom/EndStage); el Hall ya no la spawnea ni la destruye. Anchors `AlmaSpawn` DENTRO de cada sublevel. ⚠ En FinishObra queda oculta — la despedida del final (paso 5) debe re-mostrarla. Regla: spawns/puntos propios de una sala = anchor DENTRO de su mapa; los del recorrido/menu = persistente.

## Sensores persistentes = LA herramienta (decision de Beltran 2026-08-13 noche 4) — ✅ HECHO
Los 2 `BP_Sensor` existen desde el Hall y en cada sala **solo cambia su accion**: el director llama `ConfigureSensors` en cada EnterRoom (`SetMode(StageIndex)` + visibilidad autoral `SensorShow`). Breath: la deteccion (`BP_BreathSensor_V2`) corre INVISIBLE en la misma mano. Attracting: los `BP_TouchSensor` se eliminaron; la etapa activa los beams (`EquipBeams`, `bGrabEnabled` true en CDO — afecta tambien a `L_Touch`). Surrounding: el pincel sigue aparte (refactor futuro). Verificado por log: modos 1→5 en ambos sensores.

## Paso 4 COMPLETO (2026-08-13 noche): las 6 etapas son subclases reales
Hall + Entering ya estaban; se sumaron **Recognizing** (BP_Descent: columnas que bajan = ilusion de ascenso; falta latido real), **Loving** (3 preguntas Text ingles, cierra sola por camino real), **Attracting** (ecosistema de Touch COLOCADO en L_Room_Attracting: 5 slots+boton+2 sensores+2 beams+8 BubbleSpawn; la etapa spawnea BP_AttractDirector; falta R6 FINISH MELODY→cierre) y **Surrounding** (spawnea BP_BrushTool que trae su canvas; cierre por cortafuegos). Tracker compartido: `blueprints/BP_Stage_Subclases.md` (incluye 5 trampas nuevas del DSL: AddEvent|EventDestroyed por create_node, pin exec de eventos = index 1, elif anidado, statements tras if caen en la ultima rama, IsValid no-final = unreachable).

Relacionadas: [[verificar-estado-estable-no-spawn]] · [[instance-editable-nace-en-cero]] · [[no-compilar-con-pie-corriendo]] · [[soul-charger-target-quest]] · [[soul-charger-stages-progress]]
