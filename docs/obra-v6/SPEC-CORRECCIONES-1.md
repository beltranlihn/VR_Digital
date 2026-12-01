# Soul Charger V6 · Especificación de las Correcciones 1

> 2026-11-21. Para el agente de desarrollo (Opus) que implementa [`CORRECCIONES-1.md`](CORRECCIONES-1.md).
> Cubre los ítems **3 Heart, 4 Hall, 5 Dibujo, 8 Loving, 7 Attracting y 2 Audio**. Los ítems 1 (velo) y 6 (carga final y viaje) los está
> implementando otro agente: acá solo se revisan (§1).
> Hecho sin Unreal: todo sale de las fuentes, los trackers, los registros y los `.umap` leídos como texto. Donde algo no se pudo
> confirmar sin el editor, dice **qué lectura hacer con el MCP y qué dato la confirma**.
> Borradores de DSL y de valores: `VR_Test/Saved/ClaudeScripts/ObraV6/src/corr1/` (`heart/`, `hall/`, `dibujo/`, `loving/`,
> `attracting/`, `audio/` y `spec_corr1b.json`). No pisan nada del otro agente (`gen1.py`, `spec_corr1.json`, `dsl_corr1_dir.json`, `cur/`).

## 0. Reglas de esta tanda

- **Se porta, no se reinventa.** Cada arreglo nombra la función de la Obra, de BDW o de Inner Canvas de la que sale.
- **Un grafo que ya existe no se reescribe.** Cada cambio es una **función nueva** (`write_graph_dsl` en un grafo vacío) más una
  **cirugía mínima** para llamarla: un nodo insertado, un nodo reemplazado o un valor de pin. Las cirugías están contadas en cada ítem.
  Después de cada cirugía: leer el grafo, `clean_orphans.py`, compilar.
- **Estructura** (variables y funciones nuevas) con `Test_QuestCtrl` abierto, toda junta, antes de escribir grafos.
- **Un valor nuevo del CDO no llega a las instancias ya colocadas** (informe de la fase C): escribirlo también en la instancia y releerlo.
- **Un literal pasado a una función de otro Blueprint se pierde** (`dsl.md` §4): se cablea desde una variable (por eso aparecen
  `bYes`) y se relee con `get_pin_value`.
- **Ningún asset compartido se modifica**: `BP_HeartManager_SC`, `BP_HallDirector_SC`, `BP_AttractWorld_SC`, `BP_Harp_SC`,
  `BP_TBDirector_NC`, `BP_DrawPalette_SC`, `BP_FluidMedium_SC`, `BP_DemoAmb_SC` y `BP_ProtoSoul_SC` quedan como están. Se tocan
  solo los Blueprints de `ObraV6/`, los valores de **instancia** de las celdas `V6_*` y `DA_Partitura_V6`.
- **Nada que vea el usuario va pegado a la cabeza**, salvo el HUD. Hay un caso pendiente de decisión en Loving (§8, riesgos).
- **Un gesto se da por probado con input real**: en el visor, o con la mano movida por script hasta la zona, sin `bAuto`.

## 0.1 La causa de cada ítem, en una línea

| # | Causa verificada | Dónde |
|---|---|---|
| 3 Heart | La V6 **no tiene `BP_BioHub`** en ningún nivel: T10 lo quitó de la copia de BDW y el persistente nunca tuvo uno. El umbral del latido es `bHeartZone = bBioOk && …`: sin BioHub no abre nunca, ni con la mano, ni forzado, ni con el respaldo | `V6_*.umap` (0 referencias), `out/t10_quitar_v6_recognizing.json`, `BP_Sensor_Soul.md` §Modo 2 |
| 4 Hall | `Born` nace **al elegir** (el alma todavía está en el arco de elección, cerca del usuario), en el **origen de los bounds** y con el tamaño de los **bounds** del actor. La Obra lo hacía cuando el alma **ya llegó** a `hall_soul_present`, con `Size / 0,15` | `t12/soul_src.dsl` `Born`, `b3/.../SHaMech.dsl`, `harvest/obra_hallringstep.dsl` |
| 5 Dibujo | **No hay dos tutoriales**: `BP_ICTutor_IC` y `BP_ICFlow_IC` no están en `V6_Surrounding`. La maqueta 7 del panel tiene un **ciclo propio** (9 s de etiquetas + 7,8 s de trazo) que en IC no existe: se repite, crea un **trazo nuevo por vuelta** y solo destruye el último. Los colores salen del **CDO** de `BP_TBDirector_NC`, no de la instancia | `b3/.../BP_InstrPanel_V6_SC/DemoTick.dsl`, `t13/gen_panel_dsl.py`, `ic_tutor2_dsl.py` |
| 8a | En el modo 1 (Aguas quietas), `LfDone` muestra la palabra de cada amebita entregada si `bWords` | `b3/.../LfDone.dsl`, `LfWord.dsl` |
| 8b | El foco **suma** luz (`L = carga + … + FocusLight × Focus`): con la ameba cargada, mirar o no mirar casi no cambia nada | `b3/.../LfMain.dsl` |
| 8c | Las "siluetas lejanas" **no son actores**: son las capas `FarCells` / `MidCells` de `BP_FluidMedium_SC` (`FarCellCount` 20, `MidCellCount` 5 en la copia de `Test_Mind_Still`). En Drift Beltrán ya las había apagado el 11-20 | `out/t01_mind_diffs.json`, `BP_MindDirector_SC.md` línea 133 |
| 8d | Las amebitas llegan a `MergeGap` **30 cm del centro** de la ameba (dentro de su cuerpo) y se vacían en `MergeTime` 1,2 s | `b3/.../LfStill.dsl` |
| 7 | El hang se va en los **últimos 6 s** de una coda de 36 s, por los rieles de la V4 (0,6 s + 9 × 0,3 s + vuelo). Los cometas de la melodía vuelven **bajo el hang** (`HangOff` = cuerpo del hang − 20 cm), que es el diseño de la V4 | `b3/.../SAtCoda.dsl`, `AttractWorlds/g_AwPadFly.dsl`, `aw_src.dsl` `AwWellPush` |
| 2 | El director V6 no lleva ninguna cama (la función `AmbTick` del plan no se construyó); solo funde los `BP_DemoAmb_SC` que traen 3 celdas. 7 efectos existen como asset y nadie los llama | `INVENTARIO-AUDIO-V6.md`, `t14/.../V6CellFadeAudio.dsl` |

---

## 1. Revisión de los ítems 1 y 6 (los implementa el otro agente)

Fuente revisada: `src/corr1/gen1.py` (16:50), `out/corr1_graf.json`, `out/pie_finalb.json`, `out/lal_v6_viaje.log`.

**Sigue la descripción de Beltrán:**
- Velo **fijo en el mundo**: `V6VeilTick` lo ubica cada cuadro en `VeilLoc` = asiento + 120 cm, con `CTop`/`CHor` de la etapa (como `EnterStage` de la Obra); `V6Boot` lo agranda (escala 100).
- Título colocado **una sola vez** (`V6TitlePlace`, al entrar a la fase 3) frente al yaw de ese momento; viaja rígido con el pawn bajo el velo cerrado (`V6PawnTo`).
- Viaje: el alma adelante y el pawn detrás, hacia `StopReturn` del Hall. Ley de velocidad `v = min(v + a·dt, vmax, max(√(2·a·d), vmin))`: aceleración suave, tope y **frenada física**. Polvo `NS_SpaceDust_SC` sembrado en el mundo; `V6DustTick` (polvo pegado a la cámara) salió de `V6Run`. El velo negro abre de 1,5 a 6 s del viaje: el entorno se devela de a poco.
- Medido en el log: `V6 VIAJE fin t=10,53 pawn vmax=120,0 amax=51,5 alma vmax=120,0 amax=61,8` (cm/s y cm/s²). Viaje ≤ 12 s.
- Prueba de cabeza (`pie_finalb.json`), en la carga final (`C1_f10`): con ±40° y ±20 cm, velo, título, pawn, guía y alma no cambian de posición.

**Cinco observaciones para ese agente:**
1. **`V6F10` sigue llamando a `V6SoulOverVeil`** (no está en su lista de funciones; el log lo muestra: `SOUL6 OverVeil` en el mismo cuadro que `FinalCharge`). Es el cambio de materiales que `CORRECCIONES-1` nombra como causa de que el alma "desaparece y reaparece". Beltrán pide que nada cambie de material ni de actor. Hace falta una tira cuadro a cuadro de las fases 10 → 11 → 12 que muestre el alma visible sin corte; si hay salto, hacer el relevo mientras se ve el cuerpo del HUD (`bHudLook`), como en las cargas.
2. **Aceleración sobre el límite**: el pawn da 0,515 m/s² y el alma 0,62 m/s²; el pedido es ≤ 0,5. `TravAcc` 50 → 45 y volver a medir los dos.
3. En la prueba de cabeza la **rotación** del alma cambia (yaw 180 → 175,5) porque mira a la cámara. La posición no cambia. Si se quiere el criterio estricto ("la pose de mundo no cambia"), fijar la orientación al empezar el viaje.
4. **La prueba de cabeza del viaje no concluye nada**: en `C1_viaje` y `C1_hall` las muestras "antes" y "después" se tomaron con el pawn avanzando (el pawn se movió 77 y 153 cm entre una y otra), así que no separan el movimiento del viaje del de la cabeza. Repetirla comparando la posición **relativa** alma − pawn y polvo − mundo, o con el reloj detenido.
5. Los efectos `SFX_V6_VeilClose`, `VeilOpen`, `Title`, `Comet` y `Arrive` no están en sus grafos. Van aparte, por flancos, sin tocar sus funciones (§2.2): se escriben **después** de que termine.

---

## 3. Heart: nunca reconoció la mano en el pecho

### 3.1 Causa verificada
- **No hay `BP_BioHub` en la V6.** `grep` de `BP_BioHub` en los 7 `.umap` de `ObraV6/`: 0. En `L_Demo_Heart` y en `Test_Heart`: presente.
  `out/t10_quitar_v6_recognizing.json` lo lista entre los quitados (lo pedía la tabla de niveles de T10 en `PLAN-DESARROLLO-V6.md`), y
  `L_SoulCharger_V6` es copia de `L_SoulCharger_Obra`, que tampoco lo tiene: en la Obra el BioHub llega **dentro de la celda** `Test_Heart`.
- El latido lo detecta `BP_HeartManager_SC`, que es el modo 2 de `BP_Sensor_Soul` sacado a un actor. Su umbral, documentado en
  `BP_Sensor_Soul.md` (Modo 2, `HeartZoneFx`): **`bHeartZone = bBioOk && ZoneTimer ≥ ActivateDelay`**. `bBioOk` lo pone `CacheBio`
  cuando encuentra un `BP_BioHub` (`GetActorOfClass`). Las variables `bBioOk` y `BioRef` están en la instancia (`Demo2/dump_dh.json`).
  `HeartBeatStep` entero cuelga de `bHeartZone`: sin umbral no hay latido, ni pulso, ni sonido, ni `BeatCount`.
- **La evidencia de la V6 coincide**: no hubo un solo pulso en ningún modo.
  - Revisión a `Speed` 1 con `bAuto` (`bFakeBeat` + `bForceZone`): "no llega ningún pulso, ni por `BeatCount` ni por la envolvente"; cerró por `Instr_Tope` a los 40,0 s (`out/revision_etapas.md`).
  - En la práctica, las únicas voces fueron las de reloj (silencios de 36 y 54 s): `V6_22` (primer pulso) y `V6_24` (pulso 8) no sonaron nunca.
  - `out/robot_receptor_145801.log` (sin `bAuto`): `HEART: latido de respaldo (sin mano)` a los 30 s del `StageBegin`, y en los 2,1 s que siguen hasta el cierre no suena `V6_22`, que va con el primer pulso. Con la zona forzada el primer pulso sale a los 0,35 s.
  - En la Obra y en BDW el mismo manager late en PIE con el respaldo (`BP_HeartManager_SC.md`, 10-01; `BP_DemoFlow_SC.md`, 10-20). La única diferencia de mundo es el BioHub.
- **Confirmación pendiente (2 lecturas, 5 minutos)**: el grafo `HeartZoneFx` de `BP_HeartManager_SC` no está volcado en ninguna fuente.
  1. `read_graph_dsl` de `HeartZoneFx` (y de `ReadBPM`): tiene que aparecer `bBioOk` en la condición de `SetbHeartZone`.
  2. PIE de `L_SoulCharger_V6` con `DebugStage` 1: `get_properties` del manager en el mundo de PIE → `bBioOk` false, `bioRef` None, `bReady` true.
  Si (1) no muestra `bBioOk`, la causa es otra y quedan dos sospechosas, que el arreglo de abajo cubre igual: la mano medida
  (`bAutoHand` false + `bRightHand` del Hall, mientras la Obra usa `bAutoHand` true) y la validez del tracking en `bQuiet`.
- **Hallazgo aparte**: el manager de la copia trae `VO16`, `VO16h`, `VO17a` y `VO17c` (voces de la Obra). En BDW quedaban mudas
  porque no había Alma (`AlmaCheck`). En la V6 hay Alma y el manager habla por ella: en `out/robot_receptor_145801.log` hay un
  `ALMA: SayClip` un cuadro después de `HEART: StageBegin` (14:02:05,347, 3,8 s de voz) que el guion V6 no pide (su `V6_22`
  espera un pulso); en el emisor aparece otro a 0,2 s de terminar `V6_21`. Es `VO_16` de la Obra, dicho encima del guion V6.

### 3.2 Qué ya funcionaba y cómo se porta
| | Obra (`Test_Heart`) | BDW (`L_Demo_Heart`) | V6 hoy |
|---|---|---|---|
| BioHub | en la celda | en el nivel (simulado + Muse) | **no hay** |
| Mano | `bAutoHand` true: evalúa las dos y toma la que está en la caja | `bAutoHand` false + la mano que **acaba de tomar** el sensor | `bAutoHand` false + la mano del Hall |
| Detección (`SenseHeart`) | caja cabeza → mando: horizontal ≤ `HeartHorizMax` 25 cm, caída `HeartVDropMin` 10 a `HeartVDropMax` 45 cm; **quietud** `StillLin` 14 cm/s, `StillAng` 45 °/s, `StillTau` 0,3; tracking válido; entra a los `ActivateDelay`, sale a los `DeactivateDelay` | igual; instancia con `ActivateDelay` 0,35, `DeactivateDelay` 0,15, `BeatDiv` 2, `StageBeats` 19, `OrbitAtBeat` 8, `BackupAfter` 30 | igual (es la copia) |
| Paso de las instrucciones | no hay compuerta (reloj) | `bHeartZone` 1,5 s (10-20 tarde); después 3 pulsos o `ZoneWait` 30 s | 3 pulsos o `Instr_Tope` 40 s |
| Respaldo | `BeatBackup`: 30 s sin pulsos y sin mano vista → `bForceZone` + `bFakeBeat` 60 lpm | igual | igual, pero sin BioHub no hace nada |

Se porta: el **BioHub de BDW** con sus valores, la mano **ambidiestra de la Obra**, la compuerta **por zona** del paso `:3` original de BDW.

### 3.3 Arreglo
**Nivel `V6_Recognizing`** (un `.umap`; +1 actor):
1. Colocar un `BP_BioHub` (`/Game/SoulCharger/Core/Signals/BP_BioHub`) con **todos** los valores de la instancia de `L_Demo_Heart` (leerlos con el MCP: `bFakeSignal`, `FakeHz`, `FakeHold`, direcciones OSC). No va al persistente: el HUD y otras celdas no lo esperan ahí.
2. Instancia `BP_HeartManager_SC_C_0`: `BackupAfter` 30 → **12**; `VO16`, `VO16h`, `VO17a`, `VO17c` → **None**. El resto queda como BDW.

**`BP_StageRecognizing_V6_SC`** (borrador `heart/heart_gate.dsl`):
- Variables nuevas: `ZoneT`, `NoZoneT` (float), `bForced` (bool), `GatePh` (int, −1) en `Z-Estado`; `ZoneHold` 1,5, `HeartForceAt` 18, `bYes` true en `A-Autor`.
- Funciones nuevas: `SReGate`, `SReGateStep(Dt)`, `SReUnforce`.
  - Las instrucciones cierran cuando la **zona se sostiene `ZoneHold` s** (o con los 3 pulsos de `SReInstr`, lo que llegue primero).
  - Respaldo del guion: `HeartForceAt` s con el manager despierto y sin zona → `bForceZone` + `bFakeBeat`. Cubre el hueco de `BeatBackup`: con la mano vista por geometría pero sin quietud, su respaldo no se arma nunca.
  - Al cambiar de fase del guion se deshace lo forzado, y la práctica vuelve a pedir la mano real.
- Cirugías (2): en `SReMech`, `SReGate` como primer nodo; en `SRePrep`, el pin `bAutoHand` del nodo `SetAutoHand` pasa a **true**.

**Partitura**: `Instr_Tope[1]` 40 → **25**. Línea de tiempo resultante sin mano: respaldo del manager a los 12 s, zona, compuerta a los ~14 s; peor caso (mano mal puesta), 18 + 1,5 s; tope 25 s.

### 3.4 Verificación
1. **Control negativo primero** (antes de colocar el BioHub): PIE con `DebugStage` 1, sin `bAuto`; por script, `bIgnoreTracking` true en el manager del mundo de PIE y el mando derecho llevado a la caja (cámara + (15, 10, −30) cm). Esperado: `bHeartZone` false, `BeatCount` 0. Eso deja medida la causa.
2. Con el BioHub: mismo script. Esperado: `bBioOk` true; `bHeartZone` true a los 0,35 s; `V6 StageRecognizing: mano en el pecho (zona sostenida): bInstrReady` a ≈ 1,9 s; pulsos cada 2 s; `V6_22` con el primero.
3. Mano izquierda en la caja y derecha lejos: también abre (ambidiestro).
4. Sin mover la mano: `HEART: latido de respaldo (sin mano)` a los 12 s y compuerta a ≈ 14 s. Con la mano en la caja pero moviéndola (velocidad > 14 cm/s por script): `latido de respaldo del guion` a los 18 s.
5. Lado a lado: `L_Demo_Heart` (BDW) y el ensayo de `Test_Heart` (Obra) en el momento "mano en el pecho + primer pulso".
6. **Beltrán en el visor**: mano en el pecho → vibración y pulso al instante; el panel se va solo; mover la mano corta el latido; con la otra mano también funciona; no se oye ninguna voz de la Obra.

### 3.5 Riesgos
- Dos BioHub a la vez no puede haber: solo `V6_Recognizing` tiene uno. Si más adelante Loving necesita `EEGIn`, se coloca en su celda.
- Con `bFakeSignal` el BPM es el simulado (60–70): `ResBeats` cuenta pulsos sentidos, no un pulso real (ya estaba dicho en el tracker).
- `bAutoHand` true vibra en la mano que está en la caja; el sensor se dibuja en la mano elegida. Si el usuario usa la otra, late igual: es lo que pasa en la Obra.
- No se toca `BP_HeartManager_SC`: BDW, la Obra e Inner Canvas no cambian.

---

## 4. Hall: el anillo que explica las etapas es gigante

### 4.1 Causa verificada
- `BP_StageHall_V6_SC.SHaMech` llama a `SHaBorn` **el cuadro en que `ChosenSoul ≥ 0`**: el alma elegida todavía está en el arco de elección, cerca del usuario (`Size` 0,15, agrandada por el hover).
- `BP_SoulV6_SC.Born` (`t12/soul_src.dsl`, líneas 93–103) pone el actor en el **origen de los bounds** de la elegida y calcula la escala con
  `d = 2 × la mayor extensión de GetActorBounds(Chosen)`, `S = (d/100) / BodyBig`. Los bounds de `BP_ProtoSoul_SC` incluyen componentes que no son el cuerpo (el gizmo del hover, la raíz de los anillos viejos), así que `d` es mayor que el alma.
- Después de nacer queda quieta ahí (`Mode` 1 → 2): nunca va a `hall_soul_present`. Resultado: un anillo sobredimensionado y pegado al usuario, en vez de uno a medida en el centro del Hall. En `caps/REV_Hall.png` se ve el borde del anillo cruzando toda la vista.
- **Dato a leer en PIE para dejarlo medido** (una lectura): escala y posición de `Soul_V6` después de `SOUL6 Born`, y `get_actor_bounds` de la `HallSoul_N` elegida.

### 4.2 Qué ya funcionaba (Obra, `HallRingStep` de `BP_Obra_SC`, 2026-10-01)
- **Cuándo**: Hall en modo 1, pasos 15 a 23, y la elegida ya dejó de viajar (`bTraveling` false) o el paso llegó a 17.
- **Dónde**: `GetActorLocation(elegida)` = `TP_hall_soul_present`, **(0, 0, 160)** en el Hall, bajo el óculo.
- **Tamaño**: escala del anillo = `HallRingFit (1) × Size × escalaX / (0,15 × BigScale (1))`. El alma copia la escala X del punto como `Size`: en `Test_Hall` es **0,7** (Beltrán la subió de 0,3 el 10-01 a la noche). Da **4,667**: un hueco de 41 cm por cada 30 cm de alma (96 cm de hueco para un alma de 70 cm). Verificado en PIE el 10-01 con `Size` 0,3: escala 2,0.
- Vuelta al HUD con `bHudBorn` (paso 24).

### 4.3 Arreglo (borrador `hall/hall_ring.dsl`)
- **`BP_SoulV6_SC`**: variable `HallRingFit` 1,0 (`2-Perillas`, también en las instancias `Soul_V6` y `SoulV6_Test`). Función nueva **`BornObra(Chosen)`**: igual a `Born`, con la posición y la fórmula de la Obra; el cuerpo queda del tamaño de la elegida aunque se mueva `HallRingFit`. Imprime `SOUL6 BornObra S=…`.
- **`BP_StageHall_V6_SC`**: variables `bRingDone`; `RingFrom` 15, `RingForce` 17, `RingUntil` 24. Funciones nuevas `SHaRing` (cada cuadro, el disparo de la Obra) y `SHaRingGo`.
- Cirugías (2): `SHaRing` al final de `SHaTick`; en `SHaMech` se puentea el nodo `CallFunction|SHaBorn` (el panel 2 se sigue yendo al elegir).
- El nivel no cambia. Si Beltrán lo quiere más chico: la escala de `TP_hall_soul_present` (alma y anillo juntos, como en la Obra) o `HallRingFit` (solo el anillo).

### 4.4 Verificación
- PIE de `L_SoulCharger_V6`, Hall en automático: `SOUL6 BornObra S=4.667` después del paso 15; posición del actor = la del TP. Los parpadeos (pasos 17–22) y `GoHud` siguen en orden.
- Lado a lado con la Obra (`L_SoulCharger_Obra`, `DebugStart` 6) en el paso 18, desde la cámara del pawn: mismo tamaño aparente del anillo y misma posición.
- Prueba de cabeza: el anillo no cambia de posición al girar ±40°.
- **Beltrán**: el anillo rodea al alma, al centro del Hall, y deja ver la sala.

### 4.5 Riesgos
- Entre la elección y el anillo, la elegida viaja sola al centro (como en la Obra): unos 4 s sin anillo. El panel 2 ya se fue.
- `GetSize` y `GetTraveling` de `BP_ProtoSoul_SC` tienen colisión de nombres en el catálogo: confirmar con `get_node_infos` que `self` es Proto Soul.
- `Born` queda sin uso en el Hall, pero no se borra (lo usa la prueba de `Test_SoulV6`).

---

## 5. Dibujo: la animación de instrucciones

### 5.1 Causa verificada
- **La hipótesis de los dos tutoriales no se cumple.** `V6_Surrounding.umap` no tiene `BP_ICTutor_IC` ni `BP_ICFlow_IC` (0 referencias; `out/t10_quitar_v6_surrounding.json` los lista como quitados). `BP_TBDirector_NC.StageIntro` no trae tutorial. El único tutorial es la **maqueta 7 del panel**.
- **Se repite y dibuja dos veces**: `DemoTick` (rama `id 7`) corre un ciclo propio: etiquetas con `q = 9 × frac(T/9)`, y a `q > 8,85` arranca `DemoStep` (7,8 s); al terminar, vuelve a empezar. En Inner Canvas no hay ciclo: el director llama `TutShow(k)` con cada frase y `TutDemo` **una vez**. Con el panel abierto 21,8 s (`Surr_Tut[4]`): primer trazo a los 12,85 s y **segundo a los 21,85 s**, cuando el panel ya se está cerrando.
- **El dibujo no desaparece**: `DemoStep` crea un `BP_TBStroke` nuevo en cada vuelta y pisa la variable `Stroke`. `DemoClear` destruye solo el último: el primero queda huérfano en el mundo. En IC lo borra `OutStep` → `StrokeOut` (el trazo se des-dibuja en 0,4 s) y `TutHide`.
- **Otros colores**: `gen_panel_dsl.py` cambió `TB.SlotColorA/B` (la paleta real del nivel) por las variables `SlotA/SlotB` del panel, cargadas con los colores del **CDO** de `BP_TBDirector_NC`. Lectura para confirmarlo: `SlotColorA` de `BP_TBDirector_NC_C_0` en `V6_Surrounding` contra el CDO (tienen que diferir).
- Además `SSuTut` no hace lo que el guion §9 pedía (S3–S5: etiquetas con cada voz y una demostración): solo cambia la línea de texto.

### 5.2 Qué ya funcionaba (Inner Canvas, `ic_tutor2_dsl.py`)
`TutShow(K)` enciende la etiqueta K cuando el director dice su frase · `TutDemo` apaga las etiquetas y arranca `DemoStep` una vez (toca un color, toca un pincel, dibuja un trazo en S, vuelve; 7,8 s) · `OutStep` achica paleta y mando y des-dibuja el trazo · los colores son los de la instancia del director de dibujo.

### 5.3 Arreglo (borrador `dibujo/dibujo_tutorial.dsl`)
- **`BP_InstrPanel_V6_SC`**: variable `bDemo7Done`. Funciones nuevas:
  - `Demo7Tick`: sin ciclo; `DemoStep` solo mientras `DemoT ≥ 0`; al cerrar, paleta, mando y trazo se achican con `K` y `StrokeOut` (el `OutStep` de IC). `DemoClear` (ya existe) destruye los tres al final.
  - `Demo7Play`: el `TutDemo` de IC, una sola vez por panel.
  - `SetSlots(A, B)`: los colores de la paleta real.
  - Cirugía (1): en `DemoTick`, la salida True del `Branch` de `id == 7` pasa a `Demo7Tick`.
- **`BP_StageSurrounding_V6_SC`**: variables `LabN`, `bYes`, `LabGap` 0,8. Funciones nuevas `SSuPanelUpC1` (= `SSuPanelUp` + `SetSlots` antes de la maqueta), `SSuTutC1`, `SSuLab`, `SSuLine`, `SSuDemo`.
  - `Surr_Tut[0]` 0,8: `V6_51` · `[1]` 4,6: `V6_52` + etiquetas Color, Brush, Size en cascada · `[2]` 9,4: `V6_53` + Undo, Redo · `[3]` 13,6: `V6_54` + `Demo7Play` · `[4]` 21,8: `bInstrReady`. El trazo termina a los 21,4 s; al cerrarse el panel se des-dibuja y se destruye.
  - Cirugías (2): en `StageIntro`, `SSuPanelUp` → `SSuPanelUpC1`; en `SSuMech`, `SSuTut` → `SSuTutC1`.
- La Partitura no cambia. En V6 no hay trazo de práctica del usuario (la tinta arranca en 0 en `SSuStart`): lo que había que borrar era el trazo de la demostración.

### 5.4 Verificación
- PIE con `DebugStage` 4. Cada segundo, contar los actores `BP_TBStroke` en el mundo: 0 hasta los 17,6 s del panel, **1** durante el trazo, **0** un segundo después de `PANEL6 closed`. Antes daba 2 y quedaba 1.
- En el log, `PANEL6 demo7: demostracion (una vez)` aparece una sola vez.
- Colores de las 4 teclas de la paleta de muestra = `SlotColorA` de la instancia.
- Lado a lado con `L_InnerCanvas` en el momento del trazo de la demostración.
- **Beltrán**: las etiquetas aparecen con cada frase, un solo trazo, los colores de su paleta, y al irse el panel no queda nada en el aire.

### 5.5 Riesgos
- El panel de prueba de `Test_SoulV6` (`TestDemo` 7) deja de animarse solo: muestra la paleta y el mando quietos.
- `BP_DrawPalette_SC` y `BP_TBStroke` no se tocan: Inner Canvas y la demo no cambian.
- `PanelLabel` con `bOn` cableado desde `bYes`: releer el pin.

---

## 8. Loving

### 8.1 Causas verificadas
- **8a**: `LfDone` (modo ≠ 0) pone `WordAt` y el material de la palabra cuando `bWords` es true; `LfWord` la muestra junto a la ameba. Las palabras sobre cada amebita (`LfMoteWord`) solo corren en el modo 0 y no afectan.
- **8b**: `LfMain` calcula `L = e + PulseLight × Pulse + RecvLight × Recv + FocusLight × Focus` (`e` = curva de la carga) y `LfMix` mezcla "apagada" → "original" con `L`. Al empezar (carga 0) el foco lleva de 0 a 0,6; con carga 0,8, de 0,8 a 1,4: las dos se ven encendidas. El ruido sube solo `× (1 + NoiseStir (1) × (1 − Focus))` y está topado en 2. El foco sube con `FocusRise` 1,5 (≈ 0,7 s).
- **8c**: capas `FarCells` (siluetas en quads, a 7–11 m) y `MidCells` (amebas medias) de `BP_FluidMedium_SC_C_0`; la instancia copiada de `Test_Mind_Still` tiene `FarCellCount` 20 y `MidCellCount` 5. En `Test_Mind_Drift` Beltrán las dejó en 0 el 11-20 ("solo quiero la principal"). `PushCells` las aplica en el Construction Script y en `BeginPlay`.
- **8d**: en `LfStill`, el destino de cada amebita es `mc + dirección × MergeGap`, medido **desde el centro** de la ameba, con `MergeGap` 30. La ameba mide más que eso (escala 0,7 × 0,45…0,75). Al llegar se vacía en `MergeTime` 1,2 s (`LfDeliver`), se encoge `ShrinkBy` 0,55 y desaparece en su lugar (`LfMote`, estado 2): no se mueve hacia adentro.

### 8.2 Arreglo
**Valores** (instancia `LovingFocus` de `V6_Loving` **y** CDO; lista completa en `spec_corr1b.json` → `valores.loving`):

| Pedido | Perilla | Antes → después |
|---|---|---|
| 8a | `bWords` | true → **false** |
| 8b | `FocusLight` | 0,6 → 0,9 |
| | `FocusFloor` (nueva) | 0,15: sin foco, la luz baja al 15 % de la que tenga |
| | `FocusScale` (nueva) | 0,08: con foco la ameba crece 8 % |
| | `LightTol` | → 9999 (así `LfMain` deja de escribir la luz; un solo escritor) |
| | `NoiseStir` · `AgitActive` · `AgitCalm` | 1 → 2,5 · 1 → 1,4 · 0,35 → 0,15 |
| | `SleepDim` | 0,55 → 0,35 (apagada más oscura) |
| | `FocusRise` · `FocusFallMul` | 1,5 → 3 · 4 → 2,5 (responde en ≈ 0,35 s) |
| | `GazeDeg` · `GazeOut` | 10 → 13 · 14 → 18 (el cono cubre el cuerpo de la ameba; a mirar en el visor) |
| | `StirVol` · `HapFocus` | 0,5 → 0,8 · 0,15 → 0,25 |
| 8d | `MergeGap` | 30 → **radio de la ameba cargada + 60** (medirlo con `get_actor_bounds`; partida 110) |
| | `MergeTime` · `ShrinkBy` | 1,2 → 3 · 0,55 → 0,85 (envían energía más tiempo y se consumen) |

**8b, función nueva** `LfFocusFx` (borrador `loving/loving_foco.dsl`): corre después de `LfStep`; calcula la luz con el foco **multiplicando** (`L = base × lerp(FocusFloor, 1, Focus) + FocusLight × Focus`), llama a `LfLook` cuando cambia más de `FocusTol`, y escala la ameba `× (1 + FocusScale × Focus)` sobre lo que `LfMain` acaba de escribir. Variables nuevas: `FocusFloor`, `FocusScale`, `FocusTol` (`F-Foco`), `LightF` (`Z-Foco`, −1). Cirugía (1): en el `EventGraph`, `LfFocusFx` colgada de la salida de `LfStep`. `LfMain` no se toca.

**8c**, instancia `BP_FluidMedium_SC_C_0` de `V6_Loving`: `FarCellCount` 20 → **0** y `MidCellCount` 5 → **0**. No hay actores que ocultar. Si Beltrán quiere conservar las amebas medias (las cercanas, de 6 a 10 m), dejar `MidCellCount` en 5: lo que pidió sacar son las lejanas.

### 8.3 Verificación
- Par de capturas con el foco en 1 y en 0, a carga 0, 0,5 y 1 (forzando `Focus` y `ChargeT` en PIE): la luminancia media del recorte de la ameba tiene que diferir ≥ 3 veces **en las tres cargas**. Hoy a carga 1 casi no difiere.
- Foco real sin `bAuto`: girar la cámara por script 30° fuera de la ameba y volver; `Focus` baja de 0,8 en < 0,3 s y vuelve en < 0,6 s.
- 8d: en el log, la distancia mínima de cada amebita a la superficie de la ameba (distancia al centro − radio): ≥ 40 cm durante toda la etapa, también en el cierre (fase 2, cuando llegan todas juntas).
- 8c: recorrido de 360° en capturas: ninguna silueta. 8a: ninguna palabra en toda la etapa.
- Cuadros por segundo en el visor: `LfLook` ahora corre cada vez que cambia el foco (6 colores + `PushLook`); medir con `medir_v6.sh` que Loving sigue en 72.
- **Beltrán**: al mirar la ameba se enciende y crece claramente y la escena se aquieta; al apartar la vista se apaga y se agita; las amebitas se quedan lejos y se consumen mandando luz.

### 8.4 Riesgos
- 🔴 **El punto guía `LfDot` va pegado a la dirección de la cabeza** (aparece sin foco, a `DotDist` 180 cm). Es una mira, pedida en Drift el 11-20, pero choca con la regla de esta tanda. Decisión de Beltrán: dejarlo, o apagarlo (`DotSize` 0 en la instancia).
- Con `LightTol` 9999, si `LfFocusFx` no queda llamada, la ameba no cambia de luz nunca: verificar el `EventGraph` después de la cirugía.
- `MergeGap` grande con la ameba a 195 cm: las amebitas del lado del usuario quedan a ~85 cm de la cara. Si molesta, bajar a radio + 40.
- `BP_MindDirector_SC` y los niveles `Test_Mind_*` no se tocan.

---

## 7. Attracting

### 7.1 Causa verificada
- **Salida lenta**: `SAtCoda` arranca el desarme a `EndHold − Attr_HangSeVa` (36 − 6 = 30 s de coda) y llama a `AwDismantle(t)` con su reloj en tiempo real. La animación es la de la V4: `AwPadFly` suelta un pad cada `PadStagger` 0,3 s después de 0,6 s fijos (el último a los 3,3 s), cada uno vuela `PadFlyTime`, y el cuerpo se hunde 90 cm (`BodyFrom`, `BodySinkTime`).
- **Los cometas van al hang**: en `M_AttractDust_SC` (`DustW`), los cometas de vuelta terminan en `OP + HangOff`. `AwWellPush` empuja `HangOff` cada cuadro = cuerpo del hang − `EyePos` − `HangDrop` (20 cm): bajo el hang. En la coda, `AwEcho` toca todas las notas guardadas y cada una lanza su cometa de vuelta `RailBack` 2 s antes, así llega cuando la nota suena. Con el hang delante y abajo, la melodía "llega" a un punto que el usuario no mira.

### 7.2 Qué ya funcionaba
La coda de la V4 (72 fps, aprobada el 11-18): rieles, cometas, toro de polvo, y el desarme `AwCodaHang` + `AwDismantle`. Se reusa entera: solo cambian **cuándo** se va el hang, **a qué velocidad** corre su reloj, y **dónde** está la casa de los cometas. Todo desde el guion V6, que ya es dueño de ese reloj.

### 7.3 Arreglo (borrador `attracting/attracting_coda.dsl`)
- **`BP_StageAttracting_V6_SC`**: variables `HomeFrom`, `bRiseSnd`, `LeaveAC`; `HomeTag` (`sc3_melody`), `HomeBlend` 1,5, `HangLeaveLead` 0,6, `HangLeaveSpan` 5,4, `SfxHangRise`, `SfxHangLeave`, `SfxVol` 0,6. Funciones nuevas:
  - `SAtCodaC1(Dt)`: el hang se va a `Attr_HangSaleA` s de coda; `Tc = HangLeaveLead + t × HangLeaveSpan / Attr_HangSeVa` (la misma animación, comprimida a `Attr_HangSeVa` s); agrega el prerequisito de tick con el mundo.
  - `SAtHome`: después de `AwDismantle`, escribe `HangOff` en los `AirComps` del mundo: de la casa del hang (guardada al empezar, porque el cuerpo se hunde) al TargetPoint `sc3_melody`, en `HomeBlend` s. El guion tickea después del mundo, así que gana su escritura.
  - `SAtLeaveSnd`: `SFX_V6_HangLeave` con `FadeOut` de `Attr_HangSeVa` s desde que empieza. No alarga la salida.
  - `SAtRiseC1(Dt)`: `SFX_V6_HangRise` una vez al subir + `SAtRise`.
  - Cirugías (2), en `SAtMech`: `SAtCoda` → `SAtCodaC1`, `SAtRise` → `SAtRiseC1`.
- **Partitura**: `Attr_HangSeVa` 6 → **1,5** (pasa a ser la duración de la salida); fila nueva **`Attr_HangSaleA` 0,5** (`BP_PartituraV6_SC`, `DA_Partitura_V6`, `tools/unreal/partitura_v6_def.py`, regenerar `PARTITURA-V6.md`). `Attr_Voz45A` queda en 6: el hang ya se fue, los cometas llegan al frente, y Alma dice *"Listen… this is your melody."*
- **Nivel `V6_Attracting`** (+1 actor): TargetPoint con tag `sc3_melody`, 90 cm al frente de `v6_start`, a la altura de `EyePos.z − 5`. Leer de `BP_AttractWorld_SC_C_0`: `bDismantle` (tiene que estar en false), `PadStagger`, `PadFlyTime`, `BodyFrom`, `BodySinkTime` → `HangLeaveSpan = max(0,6 + 9 × PadStagger + PadFlyTime, BodyFrom + BodySinkTime) − 0,6`, escrito en la instancia del guion.
- **Dos lecturas antes de escribir**: (1) que `AirComps` incluya el componente del cometa (`MI_AttractDustComet_SC`); (2) si la voz del mundo (`Voice`, el `BP_Harp_SC` que toca los ecos) suena espacializada. Si es 3D, moverla al TargetPoint al empezar la salida para que la melodía se oiga al frente; si es 2D, no hace falta.

### 7.4 Verificación
- Notas **reales**: en el visor, o con la mano movida por script sobre los pads (`harp_debughand.dsl`), sin `bAuto`: 3 notas cierran las instrucciones; las notas quedan guardadas (`EvCount`).
- En el log: de `el hang se va (salida rapida por sus rieles)` a hang oculto, ≤ 1,6 s. `SFX_V6_HangLeave` no se oye después de 1,6 s.
- Captura cenital y desde los ojos entre 3 y 10 s de coda: los cometas de vuelta convergen en `sc3_melody`, no bajo donde estaba el hang. Prueba de cabeza: el punto no se mueve.
- Cuadros por segundo de la coda en el visor (era 66–72): el arreglo no agrega geometría.
- **Beltrán**: el hang se va rápido; los puntos de luz llegan delante de él, a la altura de los ojos, cada uno con su nota; se reconoce la melodía que tocó.

### 7.5 Riesgos
- El hang ya **no se puede tocar en la coda** (antes, 30 s). Si Beltrán quiere tocar sobre su melodía, subir `Attr_HangSaleA`.
- La coda dura 36 s (`EndHold`), ahora sin hang. Puede sentirse larga: acortarla es un valor de la instancia (`EndHold`, con `CodaFrom`/`CodaTo` y `TorFrom`/`TorTo` en proporción), decisión de Beltrán.
- `HangLeaveSpan` mal medido deja pads a mitad de vuelo cuando el hang se oculta: verlo en la tira de capturas.
- `BP_AttractWorld_SC` y `BP_Harp_SC` no se tocan (`Test_Attract_*` quedan igual). `BP_Harp_SC` ya figura modificado en git por `Release` (B3): no sumarle nada.

---

## 2. Audio

### 2.1 Camas de fondo: se porta la de la Obra al director
La propuesta del inventario (un `BP_DemoAmb_SC` por celda) tiene dos problemas: ese actor arranca solo en `BeginPlay`, así que en el
persistente sonaría desde el arranque, y al volver al Hall al final sonaría el clip de entrada. La Obra ya lo tenía resuelto con una
sola cama en el director (`AmbPick` / `AmbTo` / `AmbTick`, cosechadas en `src/harvest/obra_amb*.dsl`), y el plan V6 la preveía (`AmbTick`).

- **`BP_ObraV6_SC`** (borrador `audio/audio_director.dsl`; **después** de los ítems 1 y 6, es el mismo Blueprint): funciones nuevas `V6AmbHall`, `V6AmbPick`, `V6AmbTo(K)`, `V6AmbTick`, `V6AmbStart`, `V6AmbFade`. Variables: `AmbClips[9]` (los `Ambient_Clip_1..9`, copiados del arreglo de `BP_Obra_SC`), `AmbVol[9]`, `AmbFadeIn` 3, `AmbFadeOut` 3 y su estado.
- Las celdas con la mezcla de Beltrán (`BP_DemoAmb_SC` con `v6_amb`) siguen como están; ahí el director calla.

| Momento (fase V6) | Cama | Quién |
|---|---|---|
| Título (0–1, hasta `Titulo_Fin`) | 1 Intro | director |
| Hall, caminata y timbre | 2 Start | director |
| Hall desde que abre la puerta Oeste (`DoorW` > 0,3) | 3 Hall | director |
| Entering · Recognizing · Surrounding | `SND_Demo_AmbBreath` · `AmbHeart` · `AmbSurrounding` | la celda (sin cambios) |
| Loving (K 2, fases 2–9) | 6 Mind, 0,8 | director |
| Attracting (K 3) | 8 Salida, **0,6** (no tapar los bordones) | director |
| Carga final (10) | sigue la de Surrounding hasta `V6CellFadeAudio` | la celda |
| Viaje, regreso, resultados, constelación, créditos (11–17) | 9 Credits | director |
| Fin (18) | funde a 0 | director |

- Cirugía (1): en `V6Run`, después de `V6TitleTick`: `V6AmbPick` → `V6AmbTick` → `V6SfxTick`.
- Solo lectura en las tres celdas con cama propia: `Clip` y `Volume` del `BP_DemoAmb_SC`.

### 2.2 Los 7 efectos sueltos
| Efecto | Dónde | Cómo |
|---|---|---|
| `VeilClose` | `V6SfxTick` | al entrar a la fase 2 |
| `Title` | `V6SfxTick` | fase 3, cuando `PT ≥ Trans_TituloRevelaA` |
| `VeilOpen` | `V6SfxTick` | al entrar a la fase 4 |
| `Comet` | `V6SfxComet` | al arrancar el viaje (`bTravOn`), **pegado al alma** (`SpawnSoundAttached`), nunca a la cabeza |
| `Arrive` | `V6SfxTick` | al terminar el viaje (`bTravDone`); el del cometa se funde en 1 s |
| `HangRise` | `SAtRiseC1` (§7) | al empezar a subir el hang |
| `HangLeave` | `SAtLeaveSnd` (§7) | al empezar la salida, con `FadeOut` de `Attr_HangSeVa` s: **no alarga la salida** |

`V6SfxTick` trabaja por flancos de `Fase`, `bTravOn` y `bTravDone`: no toca `V6VeilTick`, `V6TitleTick` ni las funciones del viaje.

### 2.3 Trampas ya pagadas
- `FadeIn` / `FadeOut` están duplicados en el catálogo: crearlos con `create_node` y `declaring_class` `/Script/Engine.AudioComponent` (tracker `BP_DemoAmb_SC`).
- La duración de un clip es `Class|SoundBase|GetDuration` (la lectura de la Obra la rotula `GeometryCache`).
- Los `Ambient_Clip_*` no hacen bucle: lo hace `V6AmbTick` con crossfade consigo mismo.

### 2.4 Verificación
- En el log, la secuencia `V6: ambiente N` de la obra entera: 1, 2, 3, 0, 0, 6, 8, 0, 9, 0. Ninguna fase con dos camas (la del director y la de la celda).
- Escucha en PIE a `Speed` 1 de cada transición: sin cortes ni silencios; crossfade de 3 s.
- **Beltrán en el visor**: volúmenes de las camas 6, 8 y 9 (nunca ensayadas en la V6) y de los 7 efectos (`SfxVol` 0,6).

### 2.5 Riesgos
- Toca `BP_ObraV6_SC` y su instancia en `L_SoulCharger_V6`: no hacerlo mientras el agente de los ítems 1 y 6 tenga ese Blueprint abierto.
- `bTravOn` / `bTravDone` son variables de ese agente: si las renombra, avisar.
- `SFX_V6_Comet` sin atenuación suena 2D: bajarlo a 0,4 o darle una `SoundAttenuation`.

---

## 9. Orden de ejecución (dos agentes Opus como máximo)

**A = el que usa el MCP de Unreal** (uno solo a la vez). **B = sin editor**: genera fuentes, valida ids contra los catálogos ya
volcados (`out/*types*.json`), escribe los scripts de prueba, y lee los registros que A deja en `out/`.

| Paso | A (editor) | B (sin editor) |
|---|---|---|
| 0 | Termina los ítems 1 y 6. Atiende las 4 observaciones de §1 | Convierte los borradores de `src/corr1/` en un generador (`gen2.py` → spec + DSL en el formato de `split.py`), con los macros `G`/`S` y la validación de ids. Edita `partitura_v6_def.py` |
| 1 | **Lecturas de confirmación**, todas juntas y sin escribir nada: `HeartZoneFx` y `ReadBPM`; `bBioOk` en PIE; BioHub de `L_Demo_Heart`; escala de `Soul_V6` tras `Born` y bounds de la elegida; `SlotColorA` instancia y CDO; radio de la ameba de Loving; perillas de cierre de `BP_AttractWorld_SC_C_0`, `AirComps`, `Voice`; `AmbClips` de `BP_Obra_SC`; `Clip`/`Volume` de los 3 `BP_DemoAmb_SC` | Ajusta las fuentes con esos datos (`HangLeaveSpan`, `MergeGap`, valores del BioHub) |
| 2 | **Estructura**, con `Test_QuestCtrl` abierto: todas las variables y funciones nuevas de los 8 Blueprints + la fila de la Partitura. Compilar | Scripts de prueba por ítem (mano a la zona, conteo de trazos, par de capturas de foco, medición de la salida del hang) |
| 3 | **Heart** (bloquea la obra): control negativo → BioHub y valores en `V6_Recognizing` → grafos y cirugías → pruebas 3.4 | Lee los registros y arma el lado a lado con BDW y la Obra |
| 4 | **Hall** (grafos; el nivel no cambia; instancia `Soul_V6`) → **Dibujo** (grafos; el nivel no cambia) | Idem |
| 5 | **Loving** (valores en `V6_Loving`, grafo) → **Attracting** (TP en `V6_Attracting`, grafos, Partitura) | Idem; actualiza los trackers y `PARTITURA-V6.md` |
| 6 | **Audio** (director + instancia del persistente) | Tabla de la secuencia de ambientes contra el log |
| 7 | `smoke_obra_v6.py`, prueba de cabeza de toda la obra, y el APK cuando Beltrán lo ordene | Informe de la tanda y lista para el visor |

- Cada `.umap` lo edita solo A, uno por vez, contando los actores antes y después: `V6_Recognizing` +1, `V6_Attracting` +1, el resto igual.
- Antes de cada `load_level`: `is_dirty`. Si otro proceso tiene el nivel cargado (`smoke`, `-game`), no se puede guardar.

| Ítem | Se prepara sin editor | Necesita el editor |
|---|---|---|
| 3 Heart | DSL del guion, valores, script de la mano | confirmar el grafo, colocar el BioHub, valores de instancia, pruebas |
| 4 Hall | DSL de las tres funciones | estructura, cirugías, PIE, lado a lado |
| 5 Dibujo | DSL de las ocho funciones | estructura, cirugías, PIE |
| 8 Loving | DSL, tabla de valores | valores de instancia y CDO, medir el radio, capturas |
| 7 Attracting | DSL, Partitura (`partitura_v6_def.py`, doc) | leer las perillas, colocar el TP, DA, cirugías, PIE |
| 2 Audio | DSL del director | todo lo demás, y solo después de 1 y 6 |

## 10. Riesgos abiertos y decisiones de Beltrán

1. **Heart**: la compuerta `bBioOk` está documentada en el sensor del que salió el manager, no leída en su grafo. La lectura del paso 1 la confirma. El arreglo sirve igual si la causa fuera la mano o el tracking.
2. **`V6SoulOverVeil`** sigue en la carga final (§1): puede ser el "desaparece y reaparece". Lo tiene que cerrar el agente de los ítems 1 y 6.
3. **Loving**: el punto guía va pegado a la cabeza; ¿se queda? Y `MidCellCount`: ¿0 como en Drift, o se conservan las amebas medias?
4. **Attracting**: el hang deja de poder tocarse en la coda, que dura 36 s sin instrumento; ¿se acorta?
5. **Hall**: el anillo de la Obra con el alma a 0,7 mide 4,67 de escala. Si a Beltrán le sigue pareciendo grande, se baja con `HallRingFit` o con la escala del TargetPoint.
6. **Audio**: volúmenes de las camas 6, 8 y 9, que la V6 nunca ensayó.
7. **`BP_Harp_SC`** ya está modificado por la V6 (`Release`, B3), contra la regla de no tocar compartidos. No es de esta tanda; conviene revisarlo antes del commit.
8. Nada de esto está probado con visor. Los gestos de Heart, del hang y del dibujo se dan por buenos solo después de la pasada de Beltrán.
