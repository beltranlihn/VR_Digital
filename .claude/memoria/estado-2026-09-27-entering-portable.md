---
name: estado-2026-09-27-entering-portable
description: "2026-09-27 (cierre): Entering portable VALIDADO en visor en Test_Entering (rig + metaball + pacer + etapa + fondo liso + banco de medición); APK com.almadigital.entering instalado (20:54). Sin commitear. Traspaso para el próximo agente."
metadata:
  node_type: memory
  type: project
  originSessionId: 8c9dac66-9985-48f2-b0ad-4c76bf588735
  modified: 2026-09-28T17:49:20.727Z
---

# Estado 2026-09-27 — Entering portable (CIERRE, traspaso)

Beltrán dio **permiso general para ajustes sin preguntar** ([[no-preguntar-cada-ajuste]]). Otro agente sigue con otras tareas: esto es el traspaso.

## Qué hay y dónde (todo guardado, ⬜ SIN COMMITEAR)
- Nivel **`/Game/Test_Entering`** (el editor lo tenía cargado; lo liberé para la sesión HeartRate, que iba a abrir `/Game/Test_Heart`).
- `Mechanics/Breath/`: **`BP_BreathRig_SC`** (controller: umbral + señal + háptica + mandos/sensores en la mano elegida), **`BP_BreathBlob_SC` + `M_BreathBlob_SC`** (metaball modo 0), **`BP_BreathStage_SC`** (orquesta). `Mechanics/Pacer/BP_Pacer_SC` (halo, sonidos, pausas). `Core/Debug/BP_PerfEntering_SC` (banco). Fondo `Entering_Fondo` = `BP_Ganzfeld_SC` con **`M_GanzSolid_SC`** (liso, azules).
- Trackers al día: `BP_BreathRig_SC.md`, `BP_BreathBlob_SC.md`, `BP_BreathStage_SC.md`, `BP_PerfEntering_SC.md`, `BP_Ganzfeld_SC.md`, `BP_Pacer_SC.md`; gotchas 427-447.

## Validado en visor hoy (Beltrán)
- Respiración: normalización de rango + **frenada física** (`BreathFollowTime` 3, `BreathFollowAttack` 0,12) — "funciona perfecto".
- Bordes del metaball: cobertura desde el umbral (`EdgeAA` 1,5; gotcha 444). Degradado orgánico (`FlowAmt`/`FlowScale` en el BP, `MotionIdle` 0,25, fase cada 16π).
- 🧭 **Sensor tiene que apuntar al estómago** (`FacingOK`, `FacingMin` 0,34, `FacingHyst` 0,25; objetivo = −CameraForward horizontal; cara = −Right(GripR)/+Right(GripL)): bien puesto entra, al revés/hacia el frente no. Mano izquierda solo PIE.

## Medido (`quest_entering_perf.ps1` + `resumen_entering.py`, métrica `App=` de VrApi)
- Etapa sin fondo **~9,3-9,6 ms, 72 fps**; metaball ~7 ms a 456 MHz (≈5,2 a 640). Fondo LÍQUIDO (M_Ganzfeld fluido) = ~14-17 ms → 39 fps → Beltrán eligió el **fondo liso** (sin medir en Entering, esperado ~3-4 ms). Opción guardada: líquido en render target equirectangular.
- 🔴 `BP_VRPawn_SC` fuerza `xr.SecondaryScreenPercentage.HMDRenderTarget 100` en BeginPlay (gotcha 445): todas las mediciones son al 100%; es `Core/`, decide Beltrán.

## Investigación del océano de Heart como entorno (sin decidir)
`docs/investigacion/INVESTIGACION-OCEANO-ENTERING-2026-09-27.md`: traer Heart tal cual NO entra con el metaball; la BASE de Heart (cielo + mar plano) midió ~10 ms en su banco → el fork adaptado (oleaje direccional) queda **dudoso aun a 640 MHz**. Paso 0 antes de decidir: medir el fondo liso actual (`-Modos 0,4`) y de dónde sale la base de Heart (cielo vs mar). 6 preguntas abiertas para Beltrán en el doc.

## 🏞️ VALLE de colinas (2026-09-27 noche) — reemplaza al fondo liso
Idea de Beltrán (imagen de referencia: dunas lavanda mate, cielo pálido con resplandor rosa, luna tenue). Spec única: `docs/historia/PLAN-VALLE-ENTERING-2026-09-27.md`. `Mechanics/Breath/Valley/`: `SM_`/`M_`/`MI_`/`BP_BreathValley_SC`, tracker `blueprints/BP_BreathValley_SC.md`. Colocado en `Test_Entering` como `Entering_Valle` (15 actores); **Ganzfeld oculto, no eliminado** (pedido explícito). PIE: sombra falsa sigue al metaball (`ShadowScaleRef` **1,0**, no 2,2: la escala del blob es 0..1). `PerfFondo` del banco ahora oculta el valle. Captura enviada a Beltrán. ⬜ visor, ⬜ medido (estimado 1,2-2,5 ms), ⬜ `PreviewBreath` −1 (gotas vs piso). El workflow `valle-entering` dejó previews `_bajo50/_cerca/_propuesta` en `Saved/ClaudeScripts/`: revisar su resultado antes de tocar el HLSL.

### ✅ 2026-09-28 16:15 — ajustes directos pedidos por Beltrán (aplicados y guardados)
- **Niebla** subida ("le falta más humo") → hoy vive en las perillas del BP (`7-Niebla`: 800 / 20000 / 0,93 / 15000 / 2500); MI sin overrides.
- **Pacer gris** → causa alpha² en `M_Pacer_SC` (translúcido con emisivo×alpha). Parámetro + perilla `EmissiveAlpha` (default 1 = viejo); Entering en 0 = blanco. Detalle en `BP_Pacer_SC.md`.
- **Perillas del valle**: 36 en el BP (`ApplyLook` en el CS), `MorphAmt` 0,15→0,3 ("animación de ondulación"). ⚠ Al aplicar el PLAN del workflow `respiracion-entorno`: su DSL/diseño NO sabe de `ApplyLook` ni de estas perillas (se escribió en paralelo) → reconciliar (no duplicar variables con el mismo nombre; las perillas son la capa autoral, lo "Live" multiplica encima).

### 🔁 2026-09-28 ~19:20 — CAPA DE VIDA en diseño (workflow `vida-valle`, run `wf_fe3a4b29-8d9`, solo disco)
Beltrán: "está lindo pero le falta algo para que se sienta más vivo: partículas tipo polvo o ráfagas de viento". Propuesta aceptada: **polvo suspendido** (motas finísimas a varias distancias, brisa) + **ráfagas** cada 30-60 s (polvo se arremolina, franja de luz en el llano, bruma, soplo de viento con sonido sintetizado). Salida: `docs/historia/PLAN-VIDA-VALLE-2026-09-28.md` + código/malla/WAV/preview GIF en `Saved/ClaudeScripts/vida/`. Después: segundo workflow que lo aplica en el editor (coordinar con Mind).

### ✅ 2026-09-28 ~19:10 — RESPIRACIÓN SOBRE EL ENTORNO APLICADA (PIE ok, ⬜ visor, ⬜ Quest)
- Valle vivo: `M_BreathValley_SC` 82 parámetros (9 fuentes vivas por preshader), `BP_BreathValley_SC` + 11 vars `L-Respira` + `LiveMPC/PushLive/StepLive/PreviewLive` (StepLive tras StepShadow; PreviewLive tras ApplyLook).
- Aliento: `/Game/SoulCharger/Mechanics/Breath/Air/` (`SM/M/MI/BP_BreathAir_SC`), actor **`Entering_Aire`** en (0,0,120), carpeta Entering → **16 actores**. Se monta en la cámara del pawn en runtime vía `CamRef` del rig.
- PIE: montado, Flow/Tin/RateBpm/LiveS correctos con bFakeBreath; giro 30° → reaparece ~1 s. Simulate limpio. Trackers, _INDEX, assets-existentes, MECANICAS-PORTABLES, gotchas 487 (read_graph_dsl ensucia el BP) y 488 (girar la cámara de PIE por set_properties despega el aire; usar set_actor_transform del pawn) al día.
- 🔴 **Sin git**: `Test_Entering.umap`, `Mechanics/Breath/Valley/`, `Air/` y los docs nuevos están `??`. Respaldos en `Saved/ClaudeScripts/capa_viva_backup/` (P4 + `post_valle/`). Proponer commit a Beltrán.
- Pendiente (fase S, con Beltrán): APK Development, `quest_entering_perf.ps1 -Modos 0,4,5,6` (PerfE5/E6 NO existen en BP_PerfEntering_SC todavía), visor con ruido real (`ke * AirDbg`), decisiones §14.

### (histórico) 2026-09-28 17:45 — APLICANDO el plan en Unreal (workflow `aplicar-respiracion-entorno`, run `wf_0c08753d-b25`)
Fases secuenciales con verificador: Valle (V1-V13) → Aliento (E1-E14) → PIE (T1-T9 + trackers). La S (APK/banco/visor) queda para Beltrán. Mind avisado de no usar el editor; al terminar, avisarle. Si se corta: reanudar con `resumeFromRunId` (ver primero el journal y el estado real del editor: canario, qué quedó creado).

### ✅ 2026-09-28 17:30 — PLAN LISTO (rev. 2, revisado y corregido), falta el editor
`docs/historia/PLAN-RESPIRACION-ENTORNO-2026-09-28.md` (§11 = receta del editor P/V/E/T/S, ~2 h 15 min; §14 = 8 decisiones con default recomendado). Todo lo de disco hecho y verificado: `BreathAirVS/PS.hlsl` + `BreathAir_check.py` 40/40, `gen_breath_air.py` → `Saved/ClaudeScripts/aliento/SM_BreathAir_SC.fbx` (2048 quads), `apply_breath_air_material.py`, `breath_air.dsl` (BP_BreathAir_SC, actor propio que toma `CamRef` del rig; el rig NO se toca), `valley_live.dsl` (LiveMPC/PushLive/StepLive/PreviewLive; se engancha DESPUÉS de ApplyLook), `valley_build.json` con 9 fuentes vivas por preshader (Valley_check 90/90), `dsl_sim.py`/`dryrun_material_script.py`. Preview del aliento: `Saved/ClaudeScripts/aliento/` (GIF enviado). Banco: modos 5/6 (aire) en el .ps1, PERO `BP_PerfEntering_SC` no tiene PerfE5/E6 todavía.

### (histórico) EN CURSO (2026-09-28 14:20): la respiración controla el entorno
Pedido de Beltrán: "que la respiración controle más cosas sutiles del entorno, surreal, minimal, inmersivo (humo, partículas, lo que se te ocurra)" → luego "Arma el plan de implementación; cuando llegue conecto Unreal y tomas el proyecto". Workflow `respiracion-entorno` (run `wf_f7f0298f-a67`, script en `workflows/scripts/respiracion-entorno-wf_f7f0298f-a67.js`, se reanuda con `resumeFromRunId`): investigación (hecha) → 3 propuestas → síntesis (`docs/investigacion/IDEAS-RESPIRACION-ENTORNO-2026-09-28.md`) → plan (`docs/historia/PLAN-RESPIRACION-ENTORNO-2026-09-28.md` + código en disco, neutro = v2 idéntico) → 2 revisores → corrección. Respaldo exacto de la v2 aplicada: `Saved/ClaudeScripts/valle_v2_aplicada_backup/`. Presupuesto libre ~2 ms: luz/niebla/color sí, geometría al ritmo de la respiración NO (marea). 🔴 **Decisión de Beltrán (efecto primario): ALIENTO VISIBLE** — al inhalar entran partículas muy pequeñas y suaves a la boca, al exhalar salen de la boca; **anclado a la cabeza del pawn** (si mueve la cabeza siguen entrando a su boca). Sin tocar el pawn: el rig lo engancha a la cámara en runtime. Cuidar confort de objetos cercanos (≥12-15 cm de los ojos, abajo del campo visual). Editor: coordinar con Mind (fluido cerebral en `/Game/Test_Fluid`).

### ✅ v2 del valle APLICADA en Unreal (2026-09-28 ~05:10)
Malla `SM_BreathValleyV2_SC` (21.601 v, 640 m; la v1 quedó sin uso), material rearmado (71 parámetros) con `scripts/apply_valley_material_A.py`/`_B.py`, Sky escala 2000 + fondo, adelanto ×4 revertido. PIE limpio; movimiento medido en el editor (colinas cambian, cielo y piso 0 %); capturas + GIF enviados a Beltrán. Gotchas 479-480. Preguntas abiertas: **Z −90,4** del actor (¿suya?) y **¿así de llano?** ⬜ visor, ⬜ banco. Tracker `BP_BreathValley_SC.md` al día.

### (histórico) v2 del valle EN CURSO (pausa de Beltrán, 2026-09-28 ~00:00)
Devolución: "debe ondular (no lo veo moverse), muy chico → mucho más grande, colinas lejanas, algo de fog, la línea donde termina el plano muy marcada → más suave". Workflow `valle-v2` (run `wf_237b761f-02c`, script en `workflows/scripts/valle-v2-wf_237b761f-02c.js`, se puede reanudar con `resumeFromRunId`): diagnóstico → construcción (spec+HLSL+malla+previews, sin Unreal) → 4 verificadores → corrección. Respaldo v1 en `Saved/ClaudeScripts/valle_v1_backup/` (incluye `stageB_1.py`/`stageB_2.py` = scripts que arman el material desde `valley_build.json`; ⚠ el 1 solo pone defaults a parámetros NUEVOS: para la v2 hay que actualizar TODOS los defaults). ⚠ **Adelanto temporal a revertir** (anotado en el tracker del valle): actor ×4, CDO `ShadowRadius` 21,25, defaults `MorphSpeed` 4 / `MorphAmt` 0,9 / `FogMax` 0,85. La línea marcada = borde del piso plano de la elipse donde nacen las colinas (a 12-18 m).

## Pendientes naturales
- Medir el fondo liso con el modo 4 del banco. Mano izquierda en visor. Commit de lo propio (hay trabajo de otros agentes en el árbol: Neural Canvas, Loving, Heart). `BP_BreathManager_SC` (galería) no tiene la condición de orientación ni el guard de `FindHandMC`.
- Empaquetar: receta en `docs/WORKFLOW-EQUIPO.md` (tabla "Entering"); cambiar temporalmente GameDefaultMap/PackageName/DisplayName y restaurar; **nada después de los args en la línea del `--%`** (gotcha 438).

Ver [[mecanicas-exportables-mandato]], [[instrumento-saturado-no-mide-costo]], [[movimiento-frenada-fisica-no-exponencial]].

## 2026-09-29 00:30 — capa de vida (polvo + ráfagas), aplicación a medias
- Beltrán aprobó ("Adelante aplica"). EN DISCO Y GUARDADO: `Mechanics/Breath/Life/` SM/M/MI_ValleyDust_SC + `Audio/SND_VidaGustA/B/C` y `SND_VidaSoplo` (ADPCM); la franja (`GustLeanVS` + 5 `Gust*`) en `M_BreathValley_SC` (control negativo OK). Respaldo previo en `Saved/ClaudeScripts/capa_vida_backup/`.
- 🔴 Crash de GPU del editor a las 00:22 mientras un subagente construía `BP_ValleyLife_SC` → el BP NO existe en disco (nunca se guardó). Test_Entering sin el actor.
- Turnos del editor los orquesta la sesión "Narrativa y guion actualizado": Heart → Secuencer → **Breath** → Drawing → Narrativa. Fuera de turno: CERO MCP. En mi turno: guardar el BP apenas compile; al terminar mandar "Breath libera el editor" + actores/arranque-corte/valores de Beltrán a Narrativa, y avisar a Drawing y Heart.
- Pendiente de mi turno: B (BP, con `VR_Test/Saved/ClaudeScripts/vida/receta_bp_rapida.md`), C (colocar `Entering_Vida` en (0,0,120) + vista previa), T (PIE), trackers.

## 2026-09-29 (madrugada) — capa de vida APLICADA + contrato TOUR
- `BP_ValleyLife_SC` rehecho (37 fn, compila limpio) y colocado `Entering_Vida` (0,0,120); nivel 17 actores. PIE: `VIDA: lista`, Glob→1, 1ª ráfaga a los ~16 s con `SND_VidaGustA`, 0 Accessed None. En captura del editor las motas (0,24°) casi no se ven; con 2° sí (material OK). ⬜ juicio en visor de Beltrán (visible vs sutil, §5.3 del plan).
- `BP_BreathStage_SC`: `TourWake()`/`TourSleep()` + `TourCheck` al final del BeginPlay (tag "TOUR" → dormida; también apaga la vida con `bVida`). Dormida verificada en PIE; ⬜ Wake/Sleep en runtime sin probar (MCP no manda `ke`).
- Editor liberado a Narrativa con los datos (labels, GameMode BP_XRGameMode → BP_VRPawn_SC, PlayerStart 0,0,0 yaw 0).
- 🔴 Sin commit: Life/, Valley/, Air/, Test_Entering siguen SIN git.

## 2026-09-29 tarde — ajustes de Beltrán en visor (aplicados, PIE ok, ⬜ visor)
Metaball gris = `BreathBrightOut` −0,5 → 0. Aliento: cono inhalar ±18×±8; exhalar espejo de inhalar (40-95 cm, mota 0,22, sin crecer) y `FrontLead` 6 (tardaba porque nacía en la zona invisible <45 cm del ojo); corte al mover la cabeza = `TurnFade0/1` 6/20 → 400/800 + `LagRot` 0,25. Polvo: malla nueva `SM_ValleyDust2_SC` (6144 motas hasta 110 m), `FarFade` 8000/11000. Colinas: Morph 0,45×2, Swell 2800×2 (pasa topes de confort; 2ª vez que dice "no se mueven": si sigue, el mecanismo es el oleaje solo desde 280 m). Todo en CDO/MI, instancias heredan. Rollback: `Saved/ClaudeScripts/vida/ajustes_0929/rollback_valores_antes.md`. Sin commit.

## 2026-09-30 noche — contrato de la Obra + BP_UserTool_SC (Narrativa director) · 🟢 PIE · ⬜ visor
BP_UserTool_SC (Mechanics/UserTool/, uno solo en la Obra): mando → sensor (ShowMando/ToSensor/SetSensorColor/Release), raíz = marco del sensor, colgado del grip. BP_BreathStage_SC: StageEnv/Intro/Begin/bStageDone/Outro + bContractTest (true en Test_Entering); la Obra NO llama TourWake. Metaball por morfeo (BlobMorph, 8 perillas Morph*, Intro 4 s / Outro 2,5 s). VO_12c "three two one" en Mechanics/Breath/Audio. Rig sin visuales en Test_Entering (bShowControllers/bShowSensors/bHideHands false). Paso 1/30 s en metaball, pacer, herramienta. Pendiente: CycleScores (propuesto), visor. Trackers: BP_UserTool_SC.md, BP_BreathStage_SC.md, BP_BreathBlob_SC.md. Scripts y DSL: VR_Test/Saved/ClaudeScripts/usertool/.
- 2026-09-30 noche (2º turno): CycleScores hecho (Pearson por ciclo guía del pacer vs BreathFollow; vacío sin señal; PIE [0,956, 0,288], el 2º bajo por el instrumento). Flags de test en false al guardar (bContractTest, bShowMandoOnBegin): Play suelto de Test_Entering = flujo viejo sin sensor; tildarlos para probar el contrato.

**2026-09-30 tarde (turno 3):** progreso del pacer (puntos = ciclos + arco horario; M_Pacer_SC entrada `Prog`, BP `PacerPushProg`), agilidad (Explore 12, ToolDelay 0,8, blob Intro 2,5, pacer aparece CON la cuenta → ~88 s), `StageTool` con `Phase >= 10` (en la Obra el sensor no aparecía si StageBegin llegaba antes de ToolDelay). UserTool_Obra = CDO = Test_Entering. ⚠ Heart todavía no llama SetSensorColor/Release (avisado a Narrativa). Sin commit; falta visor.
