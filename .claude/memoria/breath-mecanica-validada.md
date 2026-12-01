---
name: breath-mecanica-validada
description: La mecánica de respiración de Soul Charger (BP_BreathProbe) quedó validada y funcionando bien; arquitectura final del detector + comportamiento de la caja
metadata: 
  node_type: memory
  type: project
  originSessionId: 34772209-5bc5-45e2-8698-3b27cf79f3fc
  modified: 2026-11-14T17:34:11.881Z
---

**El mecanismo de respiración de `BP_BreathProbe` FUNCIONA bien (validado por el usuario, ~test 25).** No rediseñar; solo ajustar valores si hace falta. Detalle test-por-test en `.claude/skills/unreal-vr/blueprints/BP_BreathProbe.md`.

**Arquitectura final en dos capas — no confundirlas:**
1. **Detección de dirección** (en `Step`, el ZigZag): band-pass de la inclinación del mando → `Phase` (+1 inhalando / −1 exhalando / 0 indeterminado). Es frágil y el `read_graph_dsl` la representa CON PÉRDIDAS → **no reescribir `Step` desde el read; editar quirúrgico**. El eje va FIJO (`bLockAxis=true, LockedAxis=1, bInvert=true`).
2. **Comportamiento de la caja** (en la función aparte **`UpdateLevel(DT)`**): dos estados tipo flecha de teclado. Inhalando→objetivo máximo, exhalando→objetivo mínimo, Fase=0→congela donde está, fuera de umbral→base. Interpola a **velocidad constante** con `FInterpToConstant` (RiseTime=FallTime=5 → 5 s de extremo a extremo). **Esta es la que el usuario quería; ya está armada así, no tocar.**

**Regla de oro reaprendida (varias veces):** cuando el usuario dice "funciona bien, solo cambia X", cambiar SOLO X. Y con dos diseños plausibles, **confirmar cuál en UNA línea antes de revertir/rediseñar**. Ver [[no-hablar-en-argentino]] para el tono.

**Params clave:** `TurnFrac=0.25` (mata rebotes de fase), `ActivateDelay=0.5` (entrada rápida), `MinExcursion=0.035` (bajado desde 0.05 para señal débil), `RiseTime=FallTime=5`. Doc de variables para el usuario: `Soul-Charger-Variables-Respiracion.md`.

**El gremlin de fondo, sin resolver:** la señal varía 2-4× entre sesiones según cómo se apoye el mando (Excursion ~0.016-0.03 débil vs ~0.13 buena). **`TurnFrac` alto rechaza ruido pero mata sesiones débiles; bajo cataliza rebotes.** Tensión sin ganador universal. El usuario DESCARTÓ el prop físico. Si "no me lo toma": mirar `Exc` en el log — si `Dlt` es >50% de `Exc`, el umbral está demasiado alto para esa señal → bajar `MinExcursion`. **La palanca más grande es la COLOCACIÓN del mando, no un número.**

**Fixes listos, no aplicados:** (1) barrera de tiempo mínimo entre cambios de estado (~1 s dwell) para rebotes — en `UpdateLevel`, sin tocar detector. (2) umbral auto-adaptativo de verdad: que el piso de `Dlt` escale con la señal medida al entrar, para no depender de adivinar el número por sesión — toca el detector.

**Plan de reconstrucción limpia** (mañana, ~22-26 vars en vez de 64): `docs/historia/raiz-2026-07/Soul-Charger-Plan-Reconstruccion.md` (estaba en la raíz hasta el 11-14). Idea clave: **fijar el eje → todo pasa de vector a float y desaparece la auto-selección de eje**. Doc de variables para el usuario: `Soul-Charger-Variables-Respiracion.md`.

**Investigación de referencia (skill):** `references/motion-controller-data.md` (qué datos/nodos da el mando) + `references/motion-detection-thresholds.md` (filtros y tipos de umbral, con fuentes). Hallazgos que cambian el diseño de mañana:
- `GetLinearVelocity`/`GetAngularVelocity` son **BlueprintPure cacheados por tick** → se pueden llamar desde cualquier `EventTick`, no necesitan el evento `OnMotionControllerUpdated`.
- La pose y la velocidad que da OpenXR están **PREDICHAS** al display time (`xrWaitFrame`), no son muestra cruda del IMU → el "ruido" ya incluye el predictor de Meta.
- 🔴 `bTracked`/`bValid` en UE solo miran `VALID_BIT`, **no** el `TRACKED_BIT` del spec → un mando en dropout puede reportar VALID=true con datos dead-reckoned. Blueprint no puede distinguirlo (haría falta plugin nativo). Relevante para el reseed.
- **Aim pose** mejor que Grip para sacar la inclinación (Aim tiene forward limpio `-Z`; Grip es anatómico). Los espacios LOCAL/STAGE están **alineados a gravedad** → usar `Up.Z`/`Forward.Z` como inclinación está justificado por spec, independiente del tracking origin.
- Umbrales para el detector mínimo: quietud = **gate sobre velocidad angular CRUDA** (no filtrada); "¿respira?" = **histéresis** sobre amplitud del band-pass; "¿inhala/exhala?" = **ZigZag/turning points**; amplitud en vivo = **envelope follower** (más barato que RMS). **One-Euro Filter NO reemplaza el band-pass** (no quita deriva DC y sigue el movimiento rápido, lo contrario de lo que queremos).

---

## Zona segura (gate de posición) — implementada en V2, pendiente validar en visor
**Objetivo:** que el umbral NO se active si la mano está quieta pero fuera del estómago. **Conclusión clave tras 2 tests con log:** ni la orientación del mando ni la de la cabeza sirven (el usuario puede reclinarse → estómago hacia arriba, y puede girar/inclinar la cabeza libre durante la respiración). Lo único robusto es la **geometría cabeza→mando libre de orientación** (solo posiciones + gravedad).

**Dos medidas (world-space, magnitud → invariantes al rumbo/facing):**
- `vdrop` = HeadLoc.Z − CtrlLoc.Z (cuánto está el mando por debajo de la cabeza).
- `horiz` = |(CtrlLoc − HeadLoc) proyectado al plano horizontal| = VectorLength(dx,dy,0).
Cabeza = `Camera|GetCameraLocation` del `Game|GetPlayerCameraManager 0` (posición del casco, estable al girar la cabeza porque el cráneo casi no se desplaza). Mando = `Transformation|GetWorldLocation` del AttachedController.

**Regla:** `insafe = (horiz ≤ SafeHorizMax) AND (SafeVDropMin ≤ vdrop ≤ SafeVDropMax)`. Se suma al gate: `inthr = active AND insafe AND (amp ≥ MinAmplitude)`.

**Datos que la calibraron (test 7 poses, unidades = cm):** correctas horiz 5–30 / vdrop 40–50; incorrectas cada una se sale ≥1 dim: muslo (vdrop 57, más abajo), posabrazo (horiz 41), mano arriba (vdrop −20, ¡sobre la cabeza!), mano adelante (horiz 46, vdrop 21). **Defaults CDO+instancia:** `SafeHorizMax=33`, `SafeVDropMin=30`, `SafeVDropMax=54` (instance-editable). Confirmado: la pose reclinada y la de girar-la-cabeza cayeron limpias dentro.

**El margen más ajustado es `horiz`** (correcta reclinada 30 vs muslo 34, ~4 cm). Por eso el tope `SafeVDropMax=54` es red de seguridad: aunque un reclinado fuerte suba el horiz, el muslo igual se caza por estar más abajo. Afinar con más personas si hace falta.

## ✅ ETAPA 1 COMPLETA Y VALIDADA (usuario: "funciona de maravilla")
`BP_BreathSensor_V2` cierra la Etapa 1: tomar sensor → attach a la mano → reconocer umbral (quieto + amplitud + zona segura personal) → háptico continuo + audio Umbral en loop con fade 1s + prints UMBRAL IN/OUT. Zona segura con **calibración personal por distancia** (torso-invariante) + gate **entry-only** (una vez respirando, mueve la cabeza libre). Params finales instance-editable: `SafeHorizMax=33`, `SafeVDropMin=24`, `SafeVDropMax=56` (bootstrap), `SafeTol=15` (tolerancia distancia personal). Siguientes etapas (pendientes): reconocer inhalar/exhalar (ZigZag) → comportamiento de caja/visual + audio inhale/exhale; y el **sensor ficticio** (media-cúpula que reemplaza el modelo del mando, guía la colocación).

## Calibración personal (torso-invariante) — VALIDADA
**Por qué:** un umbral fijo de altura no cubre todos los torsos (panza-de-alto ≈ muslo-de-bajo). **Solución:** el PRIMER umbral captura `CalDist` = distancia cabeza→panza del usuario (≈ su largo de torso). Se calibra la DISTANCIA, no la posición, porque la distancia se mantiene casi igual recto vs reclinado (recto 44.6, reclinado 50.3 en los datos) pero cambia entre personas → invariante a estatura SIN perder flexibilidad de postura.

**Gate tras calibrar (`bCalibrated=true`):** `insafep = |dist − CalDist| ≤ SafeTol  AND  horiz ≤ SafeHorizMax  AND  vdrop ≥ SafeVDropMin`. La distancia personal rechaza muslo/posabrazo (quedan ~21 cm más lejos); `horiz` (absoluto) rechaza mano-adelante/costado y deja pasar reclinado; `vdrop≥min` (absoluto) rechaza mano-arriba. **Bootstrap (primer umbral, `bCalibrated=false`):** usa la zona absoluta de siempre (`insafeabs`, horiz/vdrop box). `insafe = select(bCalibrated, insafep, insafeabs)`. Sigue siendo entry-only (`safeok = bBreathing OR insafe`).

**Captura (v2 — fase de calibración dedicada, VALIDADA in-visor 2026-07-18, "funciona excelente"):** el primer umbral ya NO emite inhale/exhale ni audio. Mientras `not bCalibrated`, un branch aparte (`incal = active AND insafe`) corre un temporizador `CalTimer`; cuando `CalTimer ≥ CalHold` (default 2.5s de quieto en la zona) → `SetCalDist(dist)`, `SetCalibrated(true)`, reset `CalTimer`, pulso háptico de confirmación (`SetGrabPulse 0.2`), print `CALIBRATED dist=X`. Si sale de la zona antes de completar, `CalTimer` se resetea a 0. Al terminar NO pone `bBreathing` → "se suelta solo" (nunca entró al umbral real). Recién en la fase activa (`bCalibrated=true`) corre el gate normal (InTimer/ActivateDelay/amok → UMBRAL IN → DetectBreathDir). **Por qué:** el primer umbral confundía inhale/exhale porque los filtros (SlowV/FastV/Amplitude) arrancaban fríos; los 2.5s de hold ahora los calientan Y capturan CalDist sin emitir datos basura — también mata el warm-up de ~10s (la calibración no espera amplitud). Mapea al setup durante las instrucciones de la experiencia: calibras, se suelta, y cuando estés listo re-entras y ahí empieza la mecánica real. Tras calibrar hay un **lockout** de `CalGap` (default 2.0s): la fase activa arranca un timer `CalCooldown = CalGap` y bloquea `inthr` (`AND (not lockout)`, con `lockout = CalCooldown > 0` decrementándose por DT) hasta que expira — así la separación entre "calibrado" y "primer umbral real" se ve con claridad. Vars nuevas: `CalTimer`(float,0), `CalHold`(float, default 2.5), `CalCooldown`(float,0 runtime), `CalGap`(float, default 2.0). `bCalibrated`/`CalDist` arrancan false/0 en cada Play. `SafeTol`(float, instance-editable, default 12/15). `dist = VectorLength(dx,dy,dz)` = sqrt(horiz²+vdrop²).

**Caveat conocido:** si el usuario calibra en una postura y luego sale y re-entra en otra MUY distinta, la distancia puede correrse; `SafeTol=12` cubre recto↔reclinado normal. Futuro si molesta: EMA lenta de CalDist mientras `bBreathing`. El bootstrap absoluto aún tiene el límite de torso para el PRIMER umbral (mitigable ensanchando el box, ya que post-cal la distancia corrige).

🔑 **Refinamiento tras test in-visor (las 4 incorrectas OK, reclinado OK, pero girar-la-cabeza desactivaba):** al mover la cabeza el CASCO se desplaza (está adelante del cuello) y la geometría cabeza→mando se corre — en la pose de girar-cabeza el `vdrop` llegó a 55.7 (>54) aunque el mando estaba quieto en la panza. Perseguirlo con números NO sirve: la pose correcta-moviendo-cabeza se **solapa** con el muslo en vdrop 50-56. **Solución (aplicada):** la zona segura gatea la **ENTRADA, no la permanencia**. `safeok = bBreathing OR insafe` → `inthr = active AND safeok AND amok`. Para prender exige zona; una vez prendido, `bBreathing` la waivea y puedes mover la cabeza libre; si sacas el mando de la panza, la amplitud cae y se desactiva sola. Resolvió sin tocar los umbrales.

**Método de medición usado (reutilizable):** log temporal throttled (0.5s, var `DbgT` que luego se borra) que imprime con `PrintString` la orientación completa + `Camera|GetCameraLocation/Rotation`; se lee con `LogsToolset.GetLogEntries` (categoría `LogBlueprintUserMessages`); se parsea con PowerShell (`parse.ps1` en scratchpad: segmenta por UMBRAL IN/OUT, promedia 21 floats por muestra vía regex `-?\d+\.\d+`, calcula la geometría).

## Etapa 2 — inhalar/exhalar (DetectBreathDir) — construida, pendiente validar
Función aparte `DetectBreathDir` (para no saturar `Step`; `Step` solo la llama por tick tras actualizar BreathV). **ZigZag simplificado de un solo extremo con margen adaptativo** (destilado del BP viejo, sin RunMax/RunMin/Phase/arm-window separados):
- Estado `bInhaling` (bool). Rastrea `RunExtreme` (el max si inhala, el min si exhala).
- `margin = Amplitude × DirFrac` (auto-escala con la fuerza de respiración → robusto entre sesiones; DirFrac=0.3 instance-editable). Es el "pequeño margen para que no sea tan sensible".
- Inhalando: si `BreathV < RunExtreme − margin` → flip a Exhale (print "Exhale"), else RunExtreme=max. Exhalando: si `BreathV > RunExtreme + margin` → flip a Inhale (print "Inhale"), else RunExtreme=min. Solo corre si `bBreathing`. Printea solo en el **cambio** de estado.
- `Step` reinicia `RunExtreme = BreathV` en el flanco UMBRAL IN (arranque limpio por sesión; bInhaling se autocorrige en el 1er ciclo). Vars nuevas: `bInhaling`, `RunExtreme`, `DirFrac`. **Descartado el enfoque de derivada** (amplifica jitter ~20×, ver test 85 viejo) — ZigZag es lo correcto.
- 🔴 **Inversión de signo por mano (el `bInvert` anticipado):** el usuario reportó Inhale/Exhale al revés con la derecha. Como las dos manos sostienen el mando espejado, la polaridad de `BreathV` se invierte entre manos. Fix hand-aware en `DetectBreathDir`: `_sign = select(bIsRightHand, 1.0, -1.0)` (derecha=+1, izquierda=−1, confirmado tras la 2ª prueba donde AMBAS salieron invertidas → los signos estaban al revés), y todo el ZigZag opera sobre `BreathV × _sign`. El reset de RunExtreme en Step (raw) se autocorrige en 1 tick vía el min/max, no hace falta tocarlo.

**Asimetría izquierda vs derecha en el PRIMER umbral (bootstrap):** con la izquierda el usuario apoya el sensor más abajo (vdrop típicamente >56), así que el bootstrap (`vdrop≤SafeVDropMax`) costaba engancharse; la personal (sin tope de altura) ya no molesta después. Deducido lógicamente (personal comparte horiz/vdrop-min con bootstrap; lo único extra es el tope vdrop). Fix: `SafeVDropMax` 56→**62**. El muslo sigue rechazado por horiz (34>33). Margen belly-izq/muslo se vuelve angosto pero solo importa en la 1ª colocación (guiada); post-cal la distancia los separa con holgura.

## Primer umbral lento (~3-10s) — es el filtro de amplitud calentándose, NO tocar
Diagnosticado con log (`WU Amp/Min/Lin/Ang/safe/thr`): en el primer umbral la zona segura y la quietud están OK desde el inicio (`safe=true`, quietud lista en ~1s); el cuello de botella es `Amplitude` que arranca en **0 (frío)** y sube por el EMA (TauAmp=4) hasta cruzar `MinAmplitude=0.003`. Respiración fuerte → ~3.6s; suave → hasta ~10s (la amplitud de régimen queda apenas sobre el mínimo). Después queda caliente → entradas siguientes instantáneas. **Decisión: dejarlo.** Acelerarlo (envelope de ataque rápido) sube la amplitud ~1.5× y obliga a re-tunear `MinAmplitude`/`DirFrac`, frágil contra la variación 2-4× entre sesiones. Palanca de menor riesgo si molesta: bajar `MinAmplitude` un poco. Es benigno (unos segundos de asentamiento al inicio, 1 vez por sesión).

## Háptico de agarre (GrabHapticEffect) — conflicto de canal háptico
`GrabHapticEffect` (`/Game/XRFramework/Haptics`, un `HapticFeedbackEffect_Curve`) se dispara con `Game|Feedback|PlayHapticEffect` en `PlayGrabHaptic` (función limpia: `if bIsRightHand → "Right" else default "Left"`, el pin `Hand` de PlayHapticEffect/SetHapticsByValue defaultea a **"Left"**), llamada al final del evento `AttachTo`. **Se agregó quirúrgico** (create_node del CallFunction + connect al `then` del print SN2), NO reescribiendo el EventGraph (su read tiene los prefijos de clase corruptos — reescribir rompería los getters de grip).

🔴 **GOTCHA verificado (UE source): `SetHapticsByValue` hace `ActiveHapticEffect_<Hand>.Reset()`** → resetea el efecto de `PlayHapticEffect` de esa mano. El `Step` llamaba `SetHapticsByValue(0)` **cada tick** fuera de umbral → mataba cualquier PlayHapticEffect. Se pasó el háptico del umbral a **edge-driven** (var `bHapticOn`: amplitud por tick mientras `bBreathing`; el 0 una sola vez en el flanco de salida) para no pisar.

🔴 **PERO aun sin clobbering, `PlayHapticEffect` + `HapticFeedbackEffect_Curve` NO se sintió en Quest standalone** ("la función corre pero no se siente"). `SetHapticsByValue` SÍ funciona (el háptico del umbral se siente). **Solución final: el grab se hace con `SetHapticsByValue`, no con PlayHapticEffect.** `PlayGrabHaptic` ahora solo setea `SetGrabPulse(0.2)` (var runtime `GrabPulse`); el `Step` decrementa `GrabPulse` por tick y, mientras >0, aplica `SetHapticsByValue(amp=1.0)` fuerte en la mano `bIsRightHand` (un solo escritor del canal, sin conflicto). Regla: **en Quest, para hápticos usar `SetHapticsByValue`, no `PlayHapticEffect` con curva.** El asset `GrabHapticEffect` quedó sin usar.

⚠️ `Utilities|IsValid` (multi-exec) **termina el flujo de exec** de su bloque → cualquier statement después es "Unreachable code". Poner los `Set*` ANTES del IsValid, no después.

## Box_Breath — consumidor de prueba del sensor (patrón reutilizable)
`BP_Box_Breath` (Actor, en `/Game/SoulCharger/Stages/Breath/`) prueba que otro BP consuma las señales. **Patrón de consumo = POLLING** (elegido sobre event dispatchers por simplicidad y por no tocar el sensor validado; futuro upgrade a dispatchers si hay muchos consumidores):
- Var `Sensor` (ref a `BP_BreathSensor_V2_C`). BeginPlay: `Actor|GetActorOfClass` (ActorClass=`...BP_BreathSensor_V2_C`) → `Utilities|Casting|CastToBP_BreathSensor_V2` → SetSensor.
- Tick: lee cross-BP con `Class|BPBreathSensorV2|GetBreathing` y `GetInhaling` (target=Sensor; las vars públicas de un BP se leen así desde otro). `target = select(bBreathing AND bInhaling, 3, 1)` (inhale→3, exhale/neutral→1). `CurrentScale = FInterpTo(CurrentScale, target, DeltaSeconds, InterpSpeed)`. `SetRelativeScale3D(Box, MakeVector(cur,cur,cur))`.
- Vars: `Sensor`, `CurrentScale`(1), `TargetScale`(1), `InterpSpeed`(4, instance-editable). Componente `Box` (StaticMesh=Cube). Instancia `Box_Breath_Test` en L_Test_Breath a escala 0.2 (el mesh cubo es 1m → escala 1-3 sería 1-3m; con world scale 0.2 queda 20-60cm).
- **Plantilla para niagara/luces/etc.:** cualquier BP hace GetActorOfClass+Cast del sensor y lee `GetBreathing`/`GetInhaling`.

## 🔴 MIS ERRORES en esta saga (para no repetirlos)
1. **Descarté mi propia sospecha correcta.** Al leer el detector vi el gate `(if Phase>=0)` que envolvía TODO y pensé "se traba en −1"; lo descarté como "el read miente". **ERA REAL** (test 22): la fase se clavaba en −1, el mapeo posicional lo tapaba. **Lección: si el código LEÍDO dice que algo se rompe, verificarlo con el LOG antes de descartarlo.**
2. **Un feedback que no depende de la variable X no puede validar X.** El mapeo posicional (no usa el signo de Phase) tapó el bug del detector por 2 tests. Ya lo sabía del test 2 y lo repetí. **Antes de decir "funciona", verificar que el feedback DEPENDE de lo que se quiere validar.**
3. **Ignoré una advertencia explícita del subagente.** Fable dijo "centrar SOLO la amplitud, NO el ZigZag"; centré las dos y rompí el aguante (test 14). **Un "no toques X" en un diagnóstico es parte del fix, no un comentario.**
4. **Estabilizar ≠ corregir.** Congelé el eje activo (test 15) para dar estabilidad, pero le di PERMANENCIA a una elección no confiable → inversión permanente (test 16). **Si el mecanismo de elección no es confiable, congelarlo empeora el fallo.**
5. **Subir un `tau` nunca es gratis.** Subí `TauSlow` a 90 para el aguante (test 8) y eso creó la ceguera de 90 s ante ajustes de postura (test 18). **Mueve el problema, no lo borra.**
6. **Adiviné cuál versión revertir sin confirmar** (test 24 → 24b): revertí a posicional, el usuario quería la de objetivo. **Con dos diseños plausibles, preguntar en UNA línea antes de tocar.**
7. **Afiné sin diagnosticar** (test 25): cambié `TurnFrac` cuando el problema no era ese; después el usuario frenó. **Leer el log ANTES de tocar valores.**
8. **`write_graph_dsl` sobre un grafo grande y frágil desde el `read` con pérdidas rompe cosas.** El método seguro: extraer el bloque nuevo a una FUNCIÓN aparte (write en grafo vacío) + cirugía mínima de una llamada. Así se hizo `UpdateLevel`.

## Audio (test 25) — quedó funcionando, dos trampas (detalle en gotchas.md)
- El `Sound` del AudioComponent **NO llega del CDO a la instancia colocada** → setear en `<actorInstance>.AudioX`, no solo el template.
- **`set_properties` sobre un COMPONENTE aplica solo la PRIMERA propiedad del JSON** (en el actor sí aplica varias) → una por llamada, o verificar cada una.
- Lógica en `UpdateAudio`: Umbral loop con fade en el flanco de `bBreathing`; Inhale/Exhale con crossfade en el cambio de `Phase`. `AudioFadeTime=1`.

## Audio en BP_BreathSensor_V2 (reconstrucción limpia) — Umbral loop directo, SIN helper
Componente `AudioUmbral` (AudioComponent) agregado con `ActorTools.add_component`. Config: `Sound=/Game/SoulCharger/Stages/Breath/Audio/Umbral.Umbral`, `bAutoActivate=false`, `bAllowSpatialization=false` (2D). El asset `Umbral` ya tiene `bLooping=true` → un solo `Play` loopea. Disparo en los flancos que ya existían en `Step`: `Play` tras "UMBRAL IN", `Stop` tras "UMBRAL OUT".

🔴 **La trampa es MÁS AMPLIA que "el Sound no llega a la instancia" (esto me costó un "no se escucha"):** cuando agregas un componente a la CLASE del Blueprint **después** de que la instancia ya está colocada en el mundo, el componente de la instancia se crea con los **defaults del tipo**, NO con los valores del template. Verificado: la instancia tenía `Sound=None`, `bAutoActivate=true`, `bAllowSpatialization=true` — las tres config del template se ignoraron. → **Setear TODAS las props en el componente de la instancia colocada** (`...L_Test_Breath...:PersistentLevel.BP_BreathSensor_V2_C_0.AudioUmbral`), una por llamada, y **guardar el NIVEL** (`save_assets` sobre `/Game/.../L_Test_Breath`; `save_actor` falla con "not an external actor"). Alternativa más limpia a futuro: agregar el componente ANTES de colocar la instancia, o recolocar la instancia tras editar la clase.

🔑 **Refinamiento de la trampa del DSL (verificado con `get_node_type_pins` en UE 5.8):** los `type_id` de audio viven en `Audio|Components|Audio|*`. El pin `self` de cada método está tipado distinto:
- `Audio|Components|Audio|Play` → `self` = **"Audio Component Object Reference"** ✅ se conecta directo en DSL.
- `Audio|Components|Audio|Stop` → `self` = **"Audio Component"** ✅.
- `Audio|Components|Audio|FadeIn` / `FadeOut` → `self` = **"Synth Component Object Reference"** ❌ NO acepta AudioComponent → por eso `write_graph_dsl` fallaba; SOLO estos dos necesitan el helper `DoFadeIn`/`DoFadeOut` con `create_node`+`declaring_class /Script/Engine.AudioComponent`.
→ Regla: **para loop on/off usar `Play`/`Stop` directo (simple); reservar el helper para cuando se quiera fade**. 

✅ **VALIDADO (usuario "funciona super"):** V2 migró a fade de 1 s. Helpers `DoFadeIn(Comp)`/`DoFadeOut(Comp)` creados con `add_function_graph` + `add_object_function_param` (Comp=AudioComponent) + `create_node Audio|Components|Audio|FadeIn/FadeOut` con `declaring_class /Script/Engine.AudioComponent` (esto tipa `self` a AudioComponent) + `connect_pins` (entry.then→execute, entry.Comp→self) + `set_pin_value` duración=1.0. `Step` llama `(CallFunction|DoFadeIn :Comp (Variables|Default|GetAudioUmbral))` en los flancos. ⚠️ `read_graph_dsl` los muestra como `Class|BPBreathProbe|DoFadeIn` (falso positivo de lectura con pérdidas) — `get_node_infos` confirma `type_id "|DoFadeIn"` con `self`=Self. FadeIn: FadeVolumeLevel=1.0 default; FadeOut: 0.0 default.
