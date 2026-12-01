# E7 — La respiración maneja el Entorno Elegante (sin el metaball)

Pedido de Beltrán (2026-11-22): *"Analiza cómo se utiliza la mecánica, que en Breath controla parámetros de un metaball"*. Que el entorno elegante respire con la misma mecánica, sin cambios bruscos.

## 1. Análisis: cómo respira el metaball en Breath (leído antes de construir)

**Las tres piezas no se conocen entre sí** (`VR_Test/Plugins/SC_Breath/LEEME.md`).

| Pieza | Qué hace | Qué publica / qué lee |
|---|---|---|
| `BP_BreathRig_SC` (el sensor) | El mando apoyado en la panza entra al **umbral** cuando cumple tres condiciones: posición, quietud y cara del sensor contra el estómago (`FacingOK`). Al entrar vibra. | Escribe **`MPC_Breath`**: `Signed`, `On`, `FlowIn`, `FlowOut`. Variables: `bBreathing`, `BreathFollow`, `BreathOn`, etc. |
| `BP_BreathBlob_SC` (el metaball) | Respira con el usuario. | **Lee solo `MPC_Breath`** (`Signed`, `On`); no conoce al rig. |
| `BP_Pacer_SC` | La guía. | — |
| `BP_BreathStage_SC` (el orquestador de la Obra) | Los encuentra con `GetActorOfClass`. Prende el rig con **`SetRigActive(true)`** en `StageBegin` (el rig nace con `bStartActive` false). | **No le pasa la señal al metaball**: el metaball la toma del MPC. Del rig, la etapa lee `BreathFollow` solo para el puntaje. |

**Las señales que salen del rig:**
- **`Signed`** va de −1 a +1, con **+ al inhalar** y − al exhalar.
  - Normalizada al rango de cada usuario (`NormRange`): toda panza llega a ±1.
  - **Ya viene suavizada** por `FollowBreath`, una **frenada física**: velocidad ∝ √distancia, llega exacta y sin cola. Tarda `BreathFollowTime` 3 s en ir de un extremo al otro, con arranque `BreathFollowAttack` 0,12 s.
- **`On`** va de 0 a 1 y es la presencia en el umbral, suavizada con tau ~0,5 s. Fuera del umbral vale 0.
- **`FlowIn` / `FlowOut`**: progreso integrado de la inhalación y de la exhalación. Sirven para modular velocidades.

**Cómo las usa el metaball (la forma de suavizar que se copia):**
1. **El suavizado está en la señal, no en el consumidor.** El metaball usa `Signed` tal cual (ya seguida) y la mezcla con `On`.
   - Fórmula: `lerp(autónomo, respirado, saturate(On·BreathAttract))`. Fuera del umbral sigue su vida y, al entrar, pasa al usuario con un fundido de ~1 s.
2. **Mapeo sin quiebre**: `m = 1 + S·lerp(−Out, In, smoothstep((S+1)/2))`. Regla de la galería: nada de biofeedback lleva un clamp duro ni una función por tramos con quiebre.
3. **Velocidades = fase integrada, nunca `Time × Speed`.**
   - El metaball acumula `GradPhase += Motion·GradSpeed·dt` en su Tick: se frena en los sostener y nunca salta.
   - Regla del manager: *"nunca multiplicar un Speed que el shader usa como Time × Speed (salta la fase entera)"*.

## 2. La conexión con el Entorno Elegante

- **Señal:** `BP_EntornoElegante_SC` lee **`MPC_Breath` (`Signed`, `On`)**, igual que el metaball, el valle y el aire de la Obra. Nada nuevo en el sensor.
- **El rig:** se colocó en `Test_EntornoElegante` con la configuración de instancia de `Test_Breath` (`Elegante_BreathRig`).
  - Comparadas sus 88 variables contra el Blueprint, la instancia de Test_Breath solo difiere en `bShowControllers`, `bShowSensors` y `bHideHands` = false. En Test_Breath el sensor visible lo dibuja `BP_UserTool_SC`.
  - El entorno hace de orquestador: en `BeginPlay` lo encuentra con `GetActorOfClass` y llama `SetRigActive(true)`, igual que `BP_BreathStage_SC`.
- **Tres pesos suaves que suman 1:**
  - `Inhale = On·smoothstep(0, 1, S)`.
  - `Exhale = On·smoothstep(0, 1, −S)`.
  - `Rest = 1 − Inhale − Exhale`.
  - Fuera del umbral (`On` 0) o en el medio de la respiración (`S` ≈ 0) manda `Rest`. Sin quiebre en 0, nunca negativos.
- **Seguidor de los pesos:** encima va la **misma frenada física del rig** (`v* = signo(d)·(2/T)·√|d|`, `v = FInterpTo(v, v*, 1/0,12)`, sin pasarse). Tiene perillas `WeightRiseTime` (subida) y `WeightFallTime` (bajada); 0 = sin seguidor extra. Suaviza sobre todo la entrada y salida del umbral (`On`).
- **Valores:** cada parámetro y cada color = `Rest·wR + Inhale·wI + Exhale·wE`.
- **MorphSpeed sin saltos:**
  - Antes el shader hacía `frac(MorphSpeed·GameTime/47)`.
  - Ahora el BP integra la fase (`MorphPhase += MorphSpeed·dt` en el Tick; vuelve a 0 cada 47·71 = 3337, donde las dos ondas del shader cierran la vuelta juntas) y se la pasa al material en `PSwell2.z`.
  - `PSwell2.w` = 1 avisa al shader que use la fase integrada. En el editor sin Play vale 0 y el viewport sigue animando con el tiempo, como antes.
- **Simulación** (`bSimBreath`, apagada al entregar): solo para capturas en el editor.
  - Fija `S` y `On` (`SimS`, `SimOn`) o los hace correr con un período (`SimPeriod`, `SimTime` para el editor).
  - La prueba de verdad es el sensor real en VR Preview: lección de V6, donde el modo automático tapó fallas del input real.

(Perillas, números y verificación: sección 3, al cierre de la construcción.)

## 3. Construido (2026-11-22)

**Nivel**
- `Elegante_BreathRig` (`BP_BreathRig_SC`) colocado. Pasan de 13 a 14 actores; no se sacó nada.
- **No choca con `Elegante_Rig` (`BP_SeqRig_SC`):**
  - El rig de respiración no dibuja mandos (`bShowControllers`/`bShowSensors` false) y no esconde manos (`bHideHands` false).
  - No tiene input propio; solo lee la pose del grip.
  - El secuenciador no toca `MPC_Breath`.
- No se tocó nada del plugin SC_Breath ni `MPC_Breath`.

**Material `M_ElegTerreno_E5_SC`**
- `ElegWPO5` y `ElegVS` usan `mph = (PSwell2.w > 0,5) ? PSwell2.z : MorphSpeed·Tt`, unas 2 instrucciones más en el VS.
- Fuentes actualizadas en `tools/entorno_elegante/hlsl/`.

**BP `BP_EntornoElegante_SC`**
- Funciones nuevas:

  | Función | Qué hace |
  |---|---|
  | `BreathSense` | `MPC_Breath` o la simulación → `BrS`, `BrOn` |
  | `BreathTargets` | los pesos objetivo |
  | `BreathFollowIn` / `BreathFollowEx` | la frenada física de cada peso |
  | `BreathMix` | calcula `MorphAmt`, `MorphSpeed`, `ReliefScale` (ahora son salidas, `Z-Respiracion`) |
  | `BreathPushMov` | empuja `PMov` y `PSwell2` |
  | `BreathPushColors` | empuja los 10 colores, más `Mote`/`FTop`/`FMid`/`FBot` de las motas |
  | `BreathEditor` | lo que corre en el Construction Script |
  | `BreathBegin` | en BeginPlay: busca el rig y llama `SetRigActive(true)` |
  | `BreathTick` | el Tick |

- **Construction Script:** `BreathEditor` → (lo de siempre) → `BreathPushMov` → `BreathPushColors`.
- **Costo por cuadro:** 2 lecturas del MPC, la matemática de los pesos y 2 `SetColorParameterValueOnMaterials` (`PMov`, `PSwell2`).
  - Los 10 colores y las 4 del MPC de motas se mandan **solo si los pesos se movieron más de 1e-4**.
  - En reposo, cero llamadas de color.
  - Sin medir en el Quest; estimado < 0,1 ms de CPU del hilo de juego.

### Perillas (instancia de Test_EntornoElegante)

| Categoría | Perilla | Inhale | Exhale | Rest |
|---|---|---|---|---|
| `C-Respiracion` | `MorphAmt*` | 0,14 | 0,83 | 0,485 |
| | `MorphSpeed*` | 4 | 10 | 7 |
| | `ReliefScale*` | 0,7 | 1,4 | 1,05 |
| | `WeightRiseTime` / `WeightFallTime` | 1,5 s / 2 s (0 = sin seguidor extra) | | |
| `C-Respiracion Inhale` / `C-Respiracion Exhale` | `ColLit` `ColMid` `ColShadow` `ColDeep` `ColRim` `ColSheen` `ColFar` `SkyZenith` `SkyHorizon` `SkyGlow` + `Inhale`/`Exhale` | más claro y fresco (×(0,95; 1; 1,07) y 14 % hacia blanco) | más cálido (×(1,05; 0,97; 0,86) y ×0,96) | **las de `4-Color`, exactas** |
| `C-Simulacion` | `bSimBreath` **false** · `SimS` 0 · `SimOn` 1 · `SimPeriod` 0 (0 = `SimS` fijo; >0 = respiración de ese período) · `SimTime` (para el editor) | | | |

- Los colores de Inhale y Exhale son el punto de partida para que Beltrán los autorice mirando.
- Antes de E7 la instancia tenía `MorphAmt` 0,833 · `MorphSpeed` 9,85 · `ReliefScale` 1,49. Ahora esos tres son la salida de la mezcla, y la exhalación quedó en 0,83 / 10 / 1,4.

### Verificado
- **Editor, simulación fija:**
  - Reposo / inhalar / exhalar se distinguen: diferencia media de píxel con el reposo 7,5 y 9,9 niveles.
  - Tira de 8 cuadros: los pesos pasan 1 → 0,95 → 0,5 → 0 → 0,5 → 0,95 → 1 y el relieve 1,4 → 1,38 → 1,23 → 1,05 → 0,88 → 0,72 → 0,7.
- **PIE con simulación de 10 s:**
  - El seguidor va detrás del objetivo: bajada `wEx` 0,32 con objetivo 0,01.
  - **La fase no salta:** avanzó 12,5 en 2,87 s con velocidad entre 4,3 y 5,6, y 20,2 en 2,16 s con velocidad entre 10 y 8.
- **PIE sin simulación:**
  - Log `ELEGANTE: rig de respiracion encontrado` → `BREATHRIG: activo` → `mandos y sensores montados` → `BREATH: listo`.
  - Pesos en 0, sin errores.
- **Cadena real rig → MPC → entorno** con `bFakeBreath` del rig, prendido solo en el actor de PIE: `BrOn` 0,999, `BrS` −0,29, `wEx` 0,76, `MorphSpeed` 9,3.
- **Cero `Accessed None`.**

### Pendiente: que lo pruebe Beltrán en VR Preview con el sensor real

**Chequeo rápido de pendiente** (`eleg_model`, pose E5A, relieve escalado):

| `ReliefScale` | Pendiente máxima | p99,9 |
|---|---|---|
| 1,0 | 58,5° | — |
| 0,7 | 52,5° | — |
| 1,4 | 64,3° | 61,4° |

- Con 1,4 pasa en ~4° el tope de 60° de E5f, en las caras de barlovento más empinadas.
- Con la ondulación de exhalar (MorphAmt 0,83) el factor local llega por momentos a 1,4 × 1,83 = 2,56, unos 76° en puntos sueltos. No coinciden todos a la vez porque la fase es por vértice.
- `ReliefScale` solo cambia alturas: los anillos no se cruzan (radios fijos). Las crestas se tapan entre sí como antes.
- Si se ve una cara "parada" al exhalar, las perillas son `ReliefScaleExhale` o `MorphAmtExhale`.

## 4. Cómo se prueba en VR Preview
1. Abrir `Test_EntornoElegante` y darle VR Preview. `bSimBreath` tiene que estar apagado.
2. **Mando derecho** apoyado en la panza, con la **palma mirando al cuerpo**: la cara plana del sensor mira hacia donde mira la palma.
   - Va por debajo del pecho: 33 a 63 cm por debajo de los ojos y a no más de 23 cm hacia adelante.
   - Quieto 1,5 s: **vibra = entró al umbral**.
   - No se ve un sensor: los mandos que se ven son los del secuenciador. En Test_Breath el sensor lo dibuja `BP_UserTool_SC`.
3. Respirar lento:
   - **Al inhalar**, el entorno se aclara y enfría, el relieve se aplana (0,7) y la ondulación se calma (4).
   - **Al exhalar**, se entibia, el relieve se ahonda (1,4) y la ondulación crece y se acelera (10). Las motas siguen el color del aire.
   - Llegar a cada extremo toma ~3-4 s (el seguidor del sensor).
4. Sacar la mano: en ~2 s vuelve al reposo, sin saltos.
5. Lo que hay que mirar: que nada salte al cambiar de fase (velocidad, color, relieve) y que la entrada y salida del umbral sean suaves.
   - Si se siente lento, bajar `WeightRiseTime`/`WeightFallTime`.
   - Si no se nota, separar más los colores Inhale/Exhale.

Hoja: `caps/E7_hoja_respiracion.png`.

## E7b (2026-11-22): sincronía como el metaball

**Lo que dijo Beltrán en VR Preview:** *"detecta la respiración pero no logro que se sincronice"*. Ya había bajado él los tiempos a 0,068 / 0,062.

**Causas (confirmadas):**
1. **Doble suavizado.** `Signed` ya viene seguida por el rig (3 s) y había un seguidor extra encima.
2. **Respuesta muerta.** Los pesos eran `smoothstep(S)`, que no se mueve ni en el reposo ni en los extremos. Justo donde la respiración cambia de dirección el entorno quedaba quieto.

**Arreglo:**
- **El mapeo exacto del metaball** (función nueva `BreathMap`, llamada desde `BreathTargets`):
  - `param = Rest + On·S·lerp(Rest − Exhale, Inhale − Rest, smoothstep((S+1)/2))`.
  - Con S = +1 da Inhale, con −1 da Exhale y con 0 da Rest.
  - ⚠ El signo del primer término es `Rest − Exhale`, no `−(Rest − Exhale)`: es el `−Out` del metaball con `Out = Exhale − Rest`. Con el otro signo, exhalar daría `2·Rest − Exhale`.
  - En pesos: `wI = On·S·a`, `wE = −On·S·(1−a)`, `wR = 1 − wI − wE`. Los mismos pesos para los colores.
  - Como en el metaball, a mitad de una fase el peso contrario queda levemente negativo (≤ 8 %). No hay quiebre en ningún punto.
  - `On` entra igual que en el metaball (`BreathAttract` 1). El fundido de ~1 s al entrar al umbral es el de `On` en el rig.
- **Sin seguidor extra:** `WeightRiseTime` = `WeightFallTime` = 0 en CDO e instancia. La perilla sigue y 0 = sin seguidor.
- **Mismo cuadro:** `AddTickPrerequisiteActor(rig)` en `BreathBegin`. El entorno hace su Tick después del rig, así lee el `Signed` de ESE cuadro y no el anterior.
- **El rig:** el de Test_Breath tiene `BreathFollowTime` 3 y `BreathFollowAttack` 0,12, igual que el CDO y que el nuestro. No hay otra configuración que copiar.
- **Colores:** se mandan cuando el peso se aleja más de 1e-4 del ÚLTIMO enviado (no del cuadro anterior). Un movimiento lento acumula y se envía: no se congela.

**Medición:**

| Medida | Antes | E7b |
|---|---|---|
| PIE, respiración falsa del rig: `BrS` − `BreathFollow` del rig, mismo cuadro | — | 3e-8 |
| PIE: `ReliefScale` − fórmula(`BrS`), mismo cuadro | — | 0 |
| Desfase del parámetro contra la señal (correlación, respiración de 6 s) | **472 ms** con el seguidor entregado (1,5/2 s); 0 ms con el de Beltrán (0,068/0,062) | **0 ms**, mismo cuadro, cero agregado |
| Tras cada giro de la respiración, tiempo hasta mover el 5 % del recorrido | 1014 ms (entregado) / 611 ms (Beltrán) | **444 ms** (= lo que tarda la propia señal) |
| Tiempo por ciclo casi quieto en el reposo, alrededor de la mitad de la respiración | 748 ms | 359 ms |

**Cómo se siente esperable:**
- Igual que el metaball: el relieve, la ondulación y el color siguen a la señal del sensor cuadro a cuadro.
- Al empezar a inhalar, el entorno empieza a aplanarse y enfriarse enseguida.
- Lo único que suaviza es la frenada física del sensor: llegar a cada extremo toma unos 3 s, y el arranque es inmediato.
