# Cuaderno de INT · V7

## Dónde quedé (16:55, PAUSA de la integración por pedido de Beltrán: "quiero terminar el lab"; no tocar MCP hasta aviso)
- **24-11 17:28 · TK-70a devuelto** (galería ResolucionPct 120).
- **24-11 15:47 · TK-66 devuelto** (NitidezXR solo en Android; crash de VR Preview por HMDRenderTarget con Link).
- **24-11 14:02 · TK-63 devuelto** (CS del claro = MCCapas/MCTunel/MCWrite; viewport = juego).
- **24-11 12:59 · TK-61d devuelto** (Flow 0,6/15/0 + SmallHideR 0; a 0,2 no se van las esferitas visibles).
- **24-11 12:52 · TK-61a devuelto** (MostrarGotas off; quedan pelotitas en Mid y Near → ART/MAT).
- **24-11 12:37 · TK-60b devuelto** (túnel Rep conectado y verificado; acta turnos/TK-60b). Espera medición del director en el Quest.
- **24-11 12:29 · TK-60b plan escrito** (túnel Rep: 5 componentes RepX, SlideMix 1 + CPD0 SlideK, interruptor TunelRepetible en caliente, FlowMix 0, banco MPApply). Espera turno tras QA 12:45 y MAT TK-60.
- **24-11 10:45 · TK-58b devuelto** (flujo de MAT conectado: MCHead + Flow*; motas alfa×ActMotes y cubo cercano 300; acta turnos/TK-58b). Espera visor/medición del director.
- **24-11 10:35 · TK-57 CANCELADO** (sin masas que se muevan). Me toca: conectar el cambio de shader de MAT (TK-58) en el BP cuando llegue, y afinar las motas (TK-55: `MotasFactor`, `MotasViajan`; pendiente opacidad × ActMotes).
- **24-11 10:32 · TK-57 plan escrito** (turnos/TK-57): el material mide desde Object Position (pivote del componente) → copias movidas llevan su luz, bandas y oleaje con ellas; camino M (MAT: switch HeadDesdeParam + HeadCm, sin tocar HLSL) o P (compensar por copia). Espera turno y mallas de ART.

- **24-11 10:27 · TK-55 fase A devuelta** (motas viajan a 90 cm/s desde el claro, bandas 450/0,8, oleaje 2, corriente 1, cercanas 0,6; acta en turnos/TK-55). El director empaqueta y mide; fase B (mallas periódicas) es de la sesión Mind. Integración sigue en pausa (TK-30/34/36).
- **Estado del editor al soltarlo:** `Test_QuestCtrl`, PIE detenido, 0 sucios míos. `L_SoulCharger_V7` tal como lo guardé (16:48/16:53): sin disclaimer, constelación frente a `StopStart`, director con Attracting = `V7_Attracting` (secuenciador) y Loving = `V7_Loving`. Los subniveles **no** se registraron: el director descartó sus cambios.
- **Hecho hoy y guardado:**
  - TK-26: estrellas mate.
  - TK-29: resultados en Hall2 con `HallLight(true)` en `V7Final`.
  - TK-35:
    - a: `bDisclaimer` false;
    - b: la salida a `StopStart` (`V7EnterExit` paso 2);
    - b2: constelación movida, 31 actores, antes en `out/tk35_constelacion_antes.json`, fila I9;
    - c: lectura de los subniveles de la Obra (6 Dynamic/Blueprint, Initially Loaded/Visible off, transform 0), en `out/tk35_sub_lectura.json`.
- **En espera, con su punto seguro:**
  - **TK-30 (hang):**
    - hechos: `V7_AttractingHang` (copia de `V6_Attracting`, `MsaaStage` 0, tag `attract_valle`), `BP_AttractWorldV7_SC` (valle por tag, compila) y `BP_AttractHangV7_SC` (solo variables; sondas en `out/tk30_sonda.json`);
    - falta: fases `hang`/`eventos` de `src/tk30/tk30_p3_build.py` (sustituir `__CATP__`=Z-Estado, `__CATD__`=Default, `__AWDONE__`=`Class|BPAttractWorldSC|GetStageDone`, `__GETCVAR__`=`Development|GetConsoleVariableIntValue`); en la celda, AW → hija (`src/mec/reponer_hija.py`), `BP_SeqRigV7_SC`, el adaptador y ocultar `BP_StageAttracting_V6_SC`; el guardia N17 (`dir_V7Cues.dsl.txt` en `TickAll`, 1 nodo); el director a la celda (`tk30_director_celda.py`, `SOLO` inst y después cdo); PIE; dos humos; los puntitos D34 (zona de MEC en `BP_ResultsArtV7_SC`).
  - **TK-34 (Loving = La corriente):** aprobado con condiciones (ticket al día). Fuentes en seco en `src/tk34/`; falta todo en el editor.
  - **TK-36 (Surrounding con el formato de IC, partes 36a-c):** sin leer el ticket de MEC todavía (`turnos/TK-36-MEC-surrounding-formato-ic.md`).
  - TK-21a/21b (`V7Panel`) y TK-22 (portal P1): scripts listos de antes.
  - TK-35 c: registrar los subniveles es a mano, con los valores de arriba, si la integración vuelve.
- **Pendientes de verificación:** humo V7 después de TK-29 y TK-35 (los cambios en `BP_ObraV7_SC`, `BP_HallDirectorV7_SC` y `L_SoulCharger_V7`); foto de los créditos desde `StopStart`.
- **Reglas vigentes:** las 4 del crash (script < 60 s, PIE/`load_level` sueltos, sin PIE con el humo `-game`, return plano y un asset por script); turno = línea en TURNO + mensaje del director.

## Hallazgos
- 04:20 · La instancia del Hall en `V7_Hall` tiene 8 valores de Beltrán distintos del CDO: `JourneyTime` 23, `OutTime` 8, `ExitTime` 7, **`BrakeTime` 1**, `TileLiftCm` 15, `TileGlowMax` 0,662, `TestFromStep` 6, `IntroHold` 17. Con `BrakeTime` 1, la caminata al portal frena a ~1 m/s² (bajo el blanco pleno). Aviso a QA y NAR en TK-10.
- 02:50 · Quién referencia `BP_Obra_SC` (deps.py): `L_SoulCharger_Obra`, `BP_StageRunner_SC`, `BP_HallRunner_SC`. `DA_Partitura_Obra` ← `BP_Obra_SC`, `BP_StageRunner_SC`. Nadie más: el director es casi hoja.
- 02:50 · 🔴 Los ensayos deciden `IsObra` con `GetAllActorsOfClass("/Game/SoulCharger/Obra/BP_Obra_SC.BP_Obra_SC_C") > 0` (`runner.json` RBoot, `hallrunner.json` HRBoot). Con un director DUPLICADO, los 6 ensayos creen que están solos y corren dentro de la V7 (Alma de ensayo, voces, `RWake` → StageEnv/TourWake, velo propio, `OpenLevel(LevelName)` con `Loop`). Arreglo: marca inerte `BP_ObraMarcaV7_SC`, hija de `BP_Obra_SC` (BeginPlay sobreescrito sin llamar al padre), oculta en el persistente V7.
- 02:50 · El director carga celdas con `LevelPaths`, clasifica con `LevelNames[k]` o `SCTour<k>` (variables, no literales) y lee la Partitura de la variable `Partitura`. Literales de nivel en grafos: solo 2 `OpenLevel "L_SoulCharger_Obra"` en `RunObra` (fases 3 y 15). Fuente: `ObraV6/src/harvest/obra_*.dsl`.
- 02:50 · `BP_StageRunner_SC` tiene `Partitura` y `LevelName` instance-editables: en las copias se apuntan a `DA_Partitura_V7` y a `V7_<Etapa>`.

- 03:00 · La instancia del director de la Obra tiene `LevelPaths/LevelNames/Partitura` escritos TAMBIÉN en la instancia (no solo en el CDO): cambiar solo el CDO no alcanzaba. Única otra diferencia instancia/CDO: `AmbVolumes` 0,38 ×9 (se copió). Sin refs a actores. `out/dir_obra_diff.json`.
- 03:00 · P3 de REV: `Title` y `Veil` cuelgan los dos de `DefaultSceneRoot` (hermanos); `Title` no cuelga de `Veil`. `out/tk01_reponer.json` → `comp`.
- 03:01 · `LoadPartitura` imprimía el nombre del DA como literal "(DA_Partitura_Obra)"; el humo V7 (V4) exige "(DA_Partitura_V7)". Se cambiaron los 2 textos (solo log).
- 03:03 · Censo: las 6 celdas copia = origen en nombre, clase, tags y label. El persistente difiere solo en los nombres de los actores hijos de `ChildActorComponent` (HUD: `BP_HUDArt/HUDSister/ChargeSoul`, re-generados al duplicar como `*_C_0` en vez de `*_GEN_VARIABLE_*`): misma clase, label y cantidad.
- 03:04 · PoC: una función sin retorno del padre, sobreescrita como evento en la hija y llamada sobre una referencia de tipo padre (`GetActorOfClass(padre)`), ejecuta la de la hija. `BP_PocV7_SC.md`.

## Decisiones tomadas
- Marca inerte en vez de director hija o copias de los ensayos (DECISIONES I1).

## Traspasos
- **Director · subniveles de `L_SoulCharger_V7` (06:50).** Grep del `.umap` guardado: el persistente V7 registra **exactamente 6** niveles de streaming, todos de la Obra. **Sacar los 6** (panel Levels → seleccionar → Remove Selected → Yes → guardar `L_SoulCharger_V7`):
  1. `/Game/SoulCharger/Hall/Maps/Test_Hall`
  2. `/Game/SoulCharger/Mechanics/Breath/Maps/Test_Breath`
  3. `/Game/SoulCharger/Mechanics/Heart/Maps/Test_Heart`
  4. `/Game/SoulCharger/Mechanics/Mind/Maps/Test_Mind`
  5. `/Game/SoulCharger/Mechanics/Sequencer/Maps/Test_Sequencer`
  6. `/Game/SoulCharger/Mechanics/Draw/Maps/Test_Draw`
  **Que QUEDE: ninguno.** Las celdas `V7_*` **no** están registradas como subniveles: el director las carga en el arranque con `LoadLevelInstance` desde `LevelPaths` del CDO de `BP_ObraV7_SC`. El panel Levels tiene que quedar solo con el persistente.
  **Verificación con el MCP (y sin editor):** (a) grep del `.umap` guardado: 0 apariciones de esas 6 rutas (`grep -a -c "Maps/Test_" L_SoulCharger_V7.umap` → 0); (b) `AssetTools.get_dependencies` de `L_SoulCharger_V7`: ninguna `Test_*`; (c) `load_level L_SoulCharger_V7` → `find_actors`: 0 actores de `Test_Hall.Test_Hall` (antes eran 51); (d) humo V7 OK con V2 (las 6 celdas `V7_*` resueltas y ninguna de la Obra).
- Director · antes de cocinar (REV N3): quitar a mano en el panel Levels los 6 subniveles heredados de `L_SoulCharger_V7` (abre el `Test_Hall` ORIGINAL en el editor). Lo hago yo con el turno y el permiso de mouse del director, o el director; el MCP no puede.
- REV/NAR · V7-406 (guía): en el ensayo de cada celda el panel de instrucciones no aparece (lo enciende `V7Panel`, del director V7). Se ve con Play en `L_SoulCharger_V7`.
- MEC · TK-19: `Panel_Fade` (0,4) estará en `DA_PartituraV7` antes de TK-19 (TK-21a). **Lo escribe `V7Panel` en `FadeTime` del panel** antes de cada `Show`/`Hide` (decisión del director 06:25): el panel no lee la Partitura. Necesito `FadeTime` (float) en la clase.
- **MEC · TK-19 / V7-301 (contrato del panel, un solo escritor por cosa):** `V7Panel` (director, INT) decide **cuándo**: llama `Show(K)` y `Hide()` solo en los cambios (latch `V7PanelK`), con el mismo `GDoneK` que apaga al fantasma, `Panel_Retardo` y `Panel_Tope[K]` de `DA_PartituraV7`. `BP_InstrPanelV7_SC` (MEC) decide **cómo**: es el único que escribe su visibilidad, su MI, `TextoOpacidad` y su fundido; no lee input ni la Partitura de tiempos de la obra. Lo que necesito de la clase: `Etapa` (int, instance-editable, 0/1/3/4), `bShown` (bool, lectura), `Show(K)` (parámetro **`K`** int) y `Hide()`. Sin categoría en esas variables (o decime la categoría): el DSL las lee como `Class|BPInstrPanelV7SC|GetEtapa` / `GetShown`. El armado (P1) lo integra ANI dentro del panel, sin cambiar esa API. Mi ticket: `turnos/TK-21-INT-v7panel.md`, después de TK-19.
- Director/NAR · V7-304 (propuesta, se decide mirando): (a) **dejarlo como está**: Hall2 se enciende en 3 s (`FadeSeconds` de Beltrán) al empezar `VO_01c`, a unos 6-8 m de la puerta; (b) **progresivo con la caminata**: subir `FadeSeconds` de la instancia de luces al tramo que queda de caminata (~10 s). Es un valor de Beltrán: solo con su visto bueno, y no hace falta tocar ningún BP; (c) la ola: `Hall2_Ola1/Ola2` (Partitura V7) y `OlaPaso`/`OlaAncho`/`OlaGain` (MAT, en `M_Hall2_LineaLuz_SC`). No propongo un segundo escritor de `MPC_Hall_SC.HallLight`.
- QA · V7-107: humo `--share 0/1` (marcas en el acta de TK-11); control V5 = 0 `HALL V7: salida por cortafuegos`; prueba de cabeza del blanco (ventanas A y B); frenada al portal con `BrakeTime` 1 contra `Blanco_Fin`.
- MAT · V7-103: los materiales de luz de Hall2 multiplican el emisivo por `MPC_Hall_SC.HallLight` (lo escribe `BP_HallLights_SC`); la MID de las líneas de luz con los parámetros de la ola. 🔴 El vidrio de Hall2 (`MI_Hall2_Vidrio_SC`, hija de `M_Hall_Glass_SC`) lee `MPC_Hall_SC.DoorColor` (REV G-2): la hija del Hall **conserva** la escritura de hoy (cálido → blanco azulado en el paso 25-26). Si MAT no quiere ese cambio de color en Hall2, que lo diga antes de TK-10. `DISENO-FLUJO-V7.md` §2.3-2.5, §7.
- ART/ANI · V7-007/109/302: API del portal `BP_PortalV7_SC` (tag `hall_portal_v7`; `Armar`, `Ocultar`, `bArmado`; el sonido de armado lo toca el portal). §2.5.
- NAR · V7-006: `Hall2_LuzDur` se quita de `P_V7` (REV F-2: la luz de Hall2 dura el `FadeSeconds` de Beltrán en la instancia de luces; TK-08 lo lee). `Regreso_VozA` no se puede cumplir sin cirugía en `ReturnCheck` (la voz entra a `Regreso_PezA` 1,6); `SalidaP_EsperaAlma` no hace falta. §4.2, §5.3.
- QA · V7-107: marcas del humo del Hall, velocidades al portal, prueba de cabeza en las ventanas A y B, `FinalRing` en un regreso de ~6 s. §7.
- V7-014 / V7-207 (INT, yo): D20 revocada (director 03:01): al final también se sale por el PORTAL (GUION-V7 §6.2-6.3). En SHARE la Obra llama `HallDoor(Oeste, 1)` y espera `DoorW` ≥ 0,99: en la V7 esa espera tiene que cumplirse sin mover la puerta de Hall2 (es solo de entrada).
- QA (V7-004): el humo V7 corre sobre lo guardado; la marca `BP_ObraMarcaV7_SC` imprime "V7 MARCA: ..." (no "OBRA").

## Trampas nuevas
- `set_properties` con `relativeLocation` y `relativeRotation` juntos en la raíz de un BP colocado: la rotación no se aplicó (sí en TargetPoints). Escribirlas por separado y releer.
- `bHiddenEd` no se puede escribir por MCP; para que el editor muestre lo que muestra el juego, `bVisible` false en los componentes.
- Variables creadas con categoría (builder de la V6): el DSL las escribe `Variables|<Categoría>|GetX`.
- `select` evalúa las dos ramas (Accessed None con un `Get` de arreglo vacío en la rama falsa). Getters de variables con `_` en BP: el DSL de escritura los quiere sin `_` (`GetFWChoose`), el read los muestra con `_`. `Variables|Transformation|GetRootComponent` no admite target: para caminar a un TargetPoint se mueve una flecha propia.
- El read del director V7 nombra sus propias llamadas `Class|BPObraSC|X` (sin V7); escribir las llamadas a self con `CallFunction|X`. `write_file` no acepta `.dsl` (usar `.dsl.txt`).
- 🔴 `set_pin_value` (y `compile_blueprint`) NO marcan sucio el paquete: `save_assets` devuelve `true` y no escribe nada. Pasó con los textos de `LoadPartitura` (el humo de las 03:02 corrió con el texto viejo). Las 2 cirugías de `OpenLevel` sí se guardaron porque el `set_properties` del CDO ya había ensuciado el paquete. Arreglo: un `create_node` + `delete_node` (eso sí ensucia) → compilar → guardar → **verificar con grep sobre el .uasset o la fecha del archivo**.
- Los ensayos se apagan por CLASE exacta de `BP_Obra_SC`: un director duplicado no los apaga (marca o hija).
- La instancia de un director duplicado puede tener sus rutas en la instancia: diffear instancia vs CDO antes de creer que el CDO manda.
- `set_properties` de `bActorEnableCollision`/`primaryActorTick` en una instancia: "could not be set" (no se puede por MCP).
- En un BP recién creado, `(Class|BPX|Funcion :self ref)` puede dar "does not exist" aun compilado; `(CallFunction|Funcion :self ref)` funciona.
- `HighResShot` (`bPhotos`) no escribe nada con el editor en segundo plano (PIE corriendo, sin archivo ni línea de log). En PIE sirve `CaptureEditorImage` (capta el viewport de PIE); `CaptureViewport` capta el mundo del EDITOR, no el de PIE, y pide `captureTransform` y `annotations`.
- `overrideMaterials` de instancia en `BP_ProtoSoul_SC` (V7_Hall) no queda: el CS rehace el MID desde `M_ProtoSoul`.
- 🔴 Regla 4 (crash 15:57): el `return` de `execute_tool_script` lleva solo claves de texto y valores simples. Mis scripts envuelven `_run()` en un `run()` que aplana lo anidado a texto JSON. Un asset por script: `*_director_celda.py` tiene `SOLO='inst'|'cdo'` (dos llamadas).

## Registro
- 12:46 TK-26: B hecho (30 estrellas a MI_CreditStarV7_k, guardado); A sin efecto (CS rehace MID desde M_ProtoSoul, a MAT); C confirmado: el disco de QA = fantasmas (fotos on/off en out/caps/tk26_*_editor.png).
- 12:55 TK-29 (resultados en Hall2): diagnóstico sin editor = el usuario ya está en Hall2 (StopCard x 396, R 8 m); falta mirarlo. Ticket + tk29_leer.py (A, lectura PIE) + tk29_luz.py (B, condicional) en seco OK; a REV.
- 13:00 Regla 12:53 (script < 60 s, sin PIE adentro): TK-29 A partido en a1..a4 + StartPIE/StopPIE sueltos; b0_quien (nota REV) + hija_check (Restore). TK-21a/21b/22: sin PIE ni esperas (13/28/24 llamadas, 2/4/5 compilaciones); no hace falta partirlos.
- 13:33 TK-30 (Attracting = hang): ticket + 4 fuentes P0/P1/P4 en seco OK. Riesgos nuevos vs V6 (todas las celdas cargadas): AwBootAir toma el valle con GetActorOfClass(BP_BreathValley_SC) -> puede pintar el de Entering; MSAA 2x en AwBoot. Adaptador = hija de BP_Sequencer_SC (sin cirugía).
- 13:38 TK-30 + D34 (Beltrán 13:40): guardar las últimas 8 notas del eco (EvBorn) al pedido de cierre; ResultsShow/Play/Hide del adaptador las muestran y tocan con la voz del eco (Pluck como AwHit). El 'dato de melodía' de hoy no es un arreglo: es el gusano 3D del secuenciador.
- 13:39 TK-30: notas de REV a D34 incorporadas (AW callado antes de ResultsPlay con prueba de 0 notas; bStageDone escrito solo por el adaptador al cerrar la coda corta). Turno: después de MEC TK-18a, MAT TK-28 y mi TK-29.
- 13:49 TK-30: melodía = puntitos (Beltrán 13:55) con el destello del hang (SparkMesh + M_HarpSpark_SC); zona en el cuadro nuevo la da MEC (TK-32).
- 13:52 TK-30: zona de puntitos de MEC: local BP_ResultsArtV7_SC (0,6;0;−38) ±51,5 Y, normal +X, escala 0,65. Turno TK-29 tras MAT (~14:12).
- 14:14 TK-29 hecho: hija OK tras Restore; resultados en Hall2 con luz 0 en DebugStart 62 (nadie la prende si no pasa por el paso 4; la Obra no llama HallLight); V7Final + HallLight(true); foto tk29_resultados_luz.png. Humo QA pendiente.
- 14:59 TK-30 cortado en punto seguro: V7_AttractingHang creada (MSAA 0, valle tag); inventario C30-1 completo; CueAttract (VO_27h) necesita NAR; director sigue en el secuenciador. Sigue TK-34 (Loving = Drift) sin editor.
- 14:58 TK-30 parte 2: guardia N17 (V7Cues reemplaza la llamada StageCues en TickAll; corta solo Stage 3 + Cast al adaptador; bInstrReady = bV6_41Empezo o tope). Fuente dir_V7Cues.dsl.txt.
- 15:00 TK-34 (Loving = La corriente): ticket + 4 fuentes en seco; D35 (palabras/quietud en resultados); I8 en DECISIONES. Riesgos: Drift ya tiene BP_LovingCell_SC (dos dueños), MindDirector arranca en BeginPlay, bFakeEEG del fluido.
- 15:00 D35 (mía) renumerada D38 en DUDAS, TK-34 y DECISIONES (I8); sin números repetidos.
- 15:02 TK-34: condiciones REV incorporadas (lista de entradas, Main del MindDirector, StartDelay por cuadro OK y StageTime desde la etapa, bFakeSignal/bFakeEEG repuestos, MdHands -> hija BP_MindDirectorV7_SC si va ManosV7, 2 humos).
- 15:02 TK-34: manos resuelto con MEC: hija BP_MindDirectorV7_SC con MdHands vacío.
- 15:40 TK-30 p2 cortado: AW hija (valle por tag) y adaptador (vars) guardados; V7_Hall abierto; ensayo del Hall corre solo con Play.
- 15:50 TK-35: a y b hechos (sin disclaimer; salida a StopStart). c sin empezar. Constelación a 16-20 m: decisión pendiente. Editor devuelto en Test_QuestCtrl.
- 15:50 TK-35: b2 constelación (script en seco, fila I9) y c subniveles (registro a mano: gotcha 106; script de lectura de flags) preparados para el próximo turno.
- 16:1x Regla 4 aplicada a los 13 scripts de tk30/tk34/tk35 (return plano + un asset por script); seco OK.
- 16:47 TK-35: subniveles de la Obra leídos (6 Dynamic, Initially Loaded/Visible off). Constelación bloqueada: Test_V7Objetos sucio en el editor.
- 16:53 TK-35 b2 hecho: constelación movida (31/31), L_SoulCharger_V7 guardado; editor en Test_QuestCtrl.
- 00:36 TK-51d (Test_V7Mind + BP_MindClaro_SC): LEEME MindClaro leído; ticket + 5 scripts (leer, nivel, importar x1, bp por fases, colocar) + 7 DSL; seco OK. Contrato MAT incorporado. Espera turno.
- 00:44 TK-51d + ameba (tanda 2) incorporada offline; seco OK.
- 00:45 TK-51d: contrato de MAT de la ameba coincide con SUBS (Activity/ShapeClock/RowFlip/Clock); Esqueleto y ScaleCm son del material.
- 02:23 TK-51d hecho: Test_V7Mind (15 actores) + BP_MindClaro_SC; plan B OnMaterials; RowFlip 0 OK; motas de Drift copiadas (fondo apagado); capturas tk51_*_vp.png.
- 02:45 TK-52b hecho: BP_MindPerf_SC en Test_V7Mind (16 actores), MINDPERF verificado en PIE, fmod en Ph, PerfNoAmeba; medir_mindperf.sh + parse.
- 03:13 TK-53d plan escrito (ameba Q horneada en N cuadros con 3 RT, AdvancePulseCm, MINDPERF 8 fases, -MindBakeN); espera turno. Pregunta a MAT: PulseGapCm pasa a escribirlo el BP.
- 03:13 TK-53d: aprobados PulseGapCm (escribe el BP, 800) y -MindBakeN.
- 03:25 TK-53d hecho: ameba Q horneada N=8 (3 RT), vieja opcional, AdvancePulseCm; MINDPERF 8 fases; PIE N=8/N=1 sin franjas; capturas tk53_*_vp.png.
- 09:27 TK-54b plan (BP_NitidezXR_SC: HMDRenderTarget por perilla 150/125 + foveación off, reaplica 0,5/2/5 s por la gotcha 445 y relee los cvars en el log); espera turno.
- 09:35 TK-54b hecho: BP_NitidezXR_SC en Test_V7Objetos (150, 27 actores) y Test_V7Mind (125, 17); NITIDEZ en PIE.
- 09:39 TK-54d preparado: tk54d_mind_foveacion.py (FoveacionOff false en Test_V7Mind; 125 igual).
- 09:40 TK-54d hecho: FoveacionOff false en Test_V7Mind, guardado.
- 09:44 TK-54e hecho: ResolucionPct 100 en Test_V7Mind.
- 10:23 TK-55 análisis: AdvanceCm solo corre fase de oleaje/balanceo (cm) y bandas (cada 11 s); masas fijas = sin paralaje; motas con bTravel false. Plan: motas viajan a la velocidad del avance (BP escribe travelSpeed), bandas 450/0,8, swell 2, avance 90; paralaje real = pedido shader+mallas periódicas a Mind/MAT.
