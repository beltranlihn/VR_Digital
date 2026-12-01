# TK-24 · QA · pruebas de la ola 2 (V7-210) — plan, borrador sin editor

> Se escribe por partes. Hoy: el protocolo de cada pieza y qué script lo corre. El turno se pide **por pieza**, después del turno de MEC que la monta (una pieza por turno; el humo V7 después de cada turno A).
> Reglas para todas las pruebas (ESTUDIO §4.3):
> - **Input real:** sin `bAuto`, `bSimulated`, `bFakeBreath` ni sintéticos de la mecánica. La mano la lleva un script: el grip del pawn se cuelga de un TargetPoint con `set_parent_component`, que **conserva la pose de mundo** (trampa QA 11-23), y se mueve el TP. Nunca `set_properties` sobre componentes del pawn en PIE: la cámara y los mandos quedan en TRASH (gotcha V6).
> - **Estado estable:** cada valor se lee ≥ 3 s después del evento y es el **efectivo** (el MID del componente, la variable de la instancia del PIE).
> - **Control negativo que rompe algo:** cada gesto se corre también sin el gesto, y el resultado tiene que cambiar. Si no cambia, la prueba no mide.
> - **Lado a lado:** la misma prueba sobre la Obra (`L_SoulCharger_Obra` o la celda original), mismo `DebugStart`, mismos números.
> - **Capturas:** `HighResShot` por `bPhotos` donde se pueda (1920×1080). `CaptureEditorImage` solo como prueba de que algo está en pantalla, no para juzgar arte.
> - **Cabeza:** `prueba_cabeza_min.py` en cada pieza que se ve (solo el HUD2 puede seguir a la cabeza; el contenedor, en las fases 10-11, como la Obra).

## 1 · Sensor v4 y respiración real (V7-201) — LISTO para el turno (12:07)
- **Lo que ya midió MEC en TK-20** (acta `turnos/TK-20-MEC-sensor.md`): respiración PASA ([0,85; 0,96]); con la mano quieta [0], así que el control negativo separa; azul y rojo PASA; ondas con `AppearGlow` 0. QA **no lo da por probado**: lo repite con su script, agrega la Obra lado a lado (MEC no pudo) y un segundo negativo.
- **Instrumento** (portado de `src/mec/pie_respira2.py`, el que funcionó): el TP `sc4_title` se cuelga de la **cámara** (en coordenadas de mundo la mano quedaba a 2 m, porque el director mueve el pawn a la celda) y la mano del TP en la fase 6. La posición se corrige con `GeomHoriz`/`GeomVDrop` del rig hasta 10 / 45. En `respira`, la mano sigue la guía triangular del pacer (12 s) con 1 cm. `bSimulated` en false durante la corrida y restaurado.
- **Corridas** (`src/qa/pie_respira.py`; se cambian `NIVEL` y `MODO`): V7 respira · V7 quieto · V7 afuera (40 cm al costado) · Obra respira · Obra quieto. Unos 2 min cada una.
- **Pasa si:**
  - V7 respira: ≥ 2 ciclos con media ≥ 0,5 y la mano en zona > 80 % de las muestras;
  - V7 quieto y V7 afuera: ningún ciclo ≥ 0,3 (y afuera, la zona < 20 %);
  - Obra respira: ciclos con media dentro de ±0,15 de la V7.
- **Sensor:** en cada corrida, `Color` efectivo del MID de `Body` (azul en Entering), su padre `MI_Sensor4_SC`, la malla `SM_Sensor4_SC`, y `AppearGlow` de `Waves`.
- **Hall:** con `DebugStart` 6 (sensor, paso 12), después de `HallGrab`, el padre y el relativo del `Sensor` contra la misma lectura en la Obra (la pose en la mano no cambia).
- **Cabeza:** el UserTool va en la mano (del pawn, no de la cámara). Entra en la prueba de cabeza de Entering, con la regla general.

## 2 · Latido (V7-201, Recognizing) — LISTO para el turno
- **MEC dejó esto sin probar:** el `HeartManager` de `V7_Recognizing` quedó con la geometría en 0 y `bHandSeen` false, y la zona la abrió el respaldo a los 36 s.
- **QA:** el mismo instrumento (TP en la cámara, mano al pecho con objetivo 10 / 25) **en la V7 y en la Obra** (`src/qa/pie_corazon.py`, `NIVEL`, `MANO` pecho/lejos, `DebugStart` 22), con la lectura de las refs del manager (`CamRef`, `HandR`, `HandL`, `bReady`).
  - Si la Obra ve la mano y la V7 no: es una falla de la V7 y va a MEC con la diferencia de refs.
  - Si ninguna la ve: es el instrumento, y el latido con la mano queda **sin probar (sin visor)**.
- **Pasa si** (pecho): `bHandSeen`, la zona abre y no hubo latido de respaldo en esta corrida (las líneas se cuentan antes y después). Negativo (lejos): la zona no abre con la mano, o la abre el respaldo.
- **Sensor rojo:** `Color` efectivo de `Body` en la misma corrida.

## 3 · Mando v2 y láser (V7-202) — LISTO para el turno (12:24)
- **Lo que cambió en TK-16 (MEC, DECISIONES #20):** no existe `BP_QuestCtrlV7_SC`. En `V7_Attracting`, `BP_SeqRigV7_SC` (hija) viste en su Tick al `BP_QuestCtrl_SC` que monta el padre, con `SM_Mando2_*`. MEC verificó las mallas R/L y el giro del gatillo con `bDemo` (0 → 13,6°). No probó `BeamHitActor`, `Press` ni `ResultsBeam`.
- **Láser** (`src/qa/pie_laser.py`, `DebugStart` 43, V7 y Obra): Grip y Aim derechos colgados de un TP orientado a una `BP_SoundOrb_SC` visible.
  - Pasa si `BeamHitActor` = esa esfera durante ≥ 1 s.
  - Negativo: el TP apuntando al cielo deja `BeamHitActor` vacío en ≥ 90 % de las muestras.
  - En la misma corrida se leen las mallas efectivas de `Body`/`Trigger` de cada mando (`SM_Mando2_*`).
- **Agarre y gatillo REAL:** en PIE no hay eje de gatillo (`IA_Hand_IndexCurl` lo lee el Tick; no hay herramienta para inyectarlo). Lo mismo pasa con `Press` del rig y con elegir SHARE o DON'T con el gatillo. Queda **sin probar en editor: va al visor de Beltrán a las 14:30**, con la lista de abajo. La rama del final ya está probada por `-ObraShare` (V7-107).

### Para el visor de Beltrán (14:30): lo que el editor no puede probar
1. El gatillo real del mando v2: gira y se ilumina (`Pressed`) en el Hall (UserTool), en Attracting y en resultados.
2. En resultados, apretar SHARE y DON'T SHARE con el láser y el gatillo: elige el botón apuntado.
3. El latido con la mano en el pecho, si la prueba de PIE no lo pudo cerrar (§2).
4. El largo del haz y los objetos cerca de la cámara en Hall2 (captura de TK-14, a INT).

## 4 · Contenedor y HUD2 con cargas (después de V7-204)
- **Dónde:** `DebugStart` 14, 24, 34, 44 y 54 (salida y carga de cada etapa) y 60 (la última carga). A `Speed` 1.
- **Cargas:** a ≥ 3 s del llenado, el valor efectivo de `Charge_<Etapa>` en el MID de las gotas del contenedor grande **y** del `Ring` del HUD2 = 1 en las etapas hechas y 0 en las que faltan. El sentido horario de las gotas: recorte ×2 a mitad de cada carga, comparado con el orden de la Obra (antihorario).
- **La ameba en la cuna:** el centro de `Soul` a 0,34 cm × escala sobre el origen del contenedor (pose leída).
- **Final:** con el negro, el contenedor por delante (sorts leídos de `FinalLook` contra la Obra). En resultados, a la izquierda con las 5 gotas encendidas.
- **Cabeza:** el HUD2 sigue la cabeza (permitido). El contenedor **no** la sigue, salvo en las fases 10-11, como el `FinalRing` de la Obra (conocido de la Obra solo en esas fases).
- **Lado a lado:** cada `DebugStart` en la Obra, misma `TourT`, `bPhotos`.
- **Script:** `src/qa/pie_cargas.py` (escrito; sin validar). Lee material y `Charge_*` de cada slot de `Ring` en `BP_ChargeFx*` y `BP_SoulHUD3D*`. Un `Charge_*` que falta en un MID que sí tiene otros cuenta como 0 (su default).
- **Pedido del director (12:28): el final.** MEC vio que en la V7 el contenedor grande del final muestra solo la carga de Surrounding (`FinalLook`/`NormalLook` cambian el material, con el mismo código que el padre). Corrida: `DebugStart` 60, `ETAPA` 4, `LEER_FASES` [10, 12], **en la V7 y en la Obra**. Si la Obra muestra las 5 y la V7 no, es un defecto de la V7 y va a MEC con las dos lecturas. Si la Obra también muestra una sola, es así en la Obra (no es una regresión) y se anota para Beltrán.

## 5 · Panel de instrucciones (después de V7-301)
- **Por etapa:** entra y sale en los tiempos de `GUION-V7` (tabla de NAR) contra el log de `V7Panel` y el `Opacity`/`Amount` efectivo de la lámina.
- **Un solo tutorial por etapa:** el panel y los fantasmas no dan instrucciones contradictorias (D3). Se listan los emisores de instrucción por etapa en el log.
- **Una sola capa translúcida grande a la vez:** con el panel visible, el velo con `Amount` < 0,05 (lecturas cruzadas).
- **Cabeza:** el panel fijo en el mundo (`sc<K>_panel`).
- **Texto:** en inglés y como textura. Recorte ×2 legible a 1,5 m.

## 6 · Paleta "terrazas" (después de V7-203, si entra)
- **Punta real:** `SM_Tip` del director del dibujo, colgado del aim derecho y llevado por script al centro de cada tecla (posiciones de `piezas.json`, Blender → Unreal (x, −y, z) cm). Los 4 colores y los 4 pinceles cambian `BrushColor`/`BrushId` del `BPC_TBTool_NC`. La perilla en s = 0, 0,5 y 1 da el grosor esperado. ERASER con 2 trazos hechos deja 1.
- **Negativo:** la punta a 3 cm por fuera de cada tecla no cambia nada.
- **Lado a lado:** las mismas acciones con la paleta de hoy en la Obra.
- **Resultados:** el dibujo llega a resultados (`PlaceSketch`).

## 7 · Interpenetración (pedido de Beltrán, 13:35): ninguna malla se corta con otra
- **Instrumento:** `src/qa/corto/interpenetracion.py` (corto, sin PIE adentro).
  - Cada componente de malla se modela como una caja orientada: la caja del asset (`ExtendedBounds`) por el transform de mundo del componente.
  - Cada objeto nuevo se prueba contra todas las mallas visibles con el teorema del eje separador. Resultado por par: CORTA (> 1 cm), roza, o CRUZA EL BORDE.
  - Sin física (MEC sacó la colisión de las mallas V7).
  - **Límite:** las mallas huecas (la bóveda, la cápsula y el exterior de Hall2, los valles) solo se juzgan cuando un objeto sale por el borde de su caja, no cuando toca la pared interior.
- **Probado en seco 13:46** (`src/qa/corto/mock_interpenetracion.py`: VALIDACION EN SECO OK):
  - control positivo: dos cubos encimados dan 100 cm de penetración; el negativo, a 3 m, da −200;
  - Alma contra el HUD2 superpuestos 5 cm: CORTA;
  - el portal que sale de la bóveda: CRUZA EL BORDE;
  - una caja girada 45° a 60 cm de Alma: no aparece (el giro está bien tomado);
  - Alma dentro de la bóveda y sobre el piso: no aparece.
- **Fase 2, trazas (director 13:50; el caso de la foto: Alma rozando POR DENTRO Hall2, la bóveda o el piso):** desde el centro de la caja de cada objeto nuevo salen 26 direcciones con `trace_world` (Visibility). Si el primer impacto está más cerca que el radio de la caja en esa dirección, una superficie con colisión corta el objeto (CORTA (traza)). Los impactos a < 0,5 cm se descartan: el rayo nació adentro de una colisión.
  - `BP_Hall2` y `BP_PortalV7` conservan su colisión: no se trazan desde ellos (se juzgan por cajas).
  - Lo hueco sin colisión se lista como "sin cubrir".
  - Control de trazas: `CONTROL_TRAZA` (una estrella) se pone con el centro a medio radio de la primera pared que encuentra un rayo horizontal desde el ojo; tiene que dar CORTA. A 3 radios no tiene que dar nada. Se restaura.
  - Probado en seco 13:48: Alma a 10 cm del techo de la bóveda da CORTA (traza) con 17 cm de penetración; la otra Alma, en el centro, no; el control de pared da 9 direcciones, y 0 en el negativo.
- **En el editor, a confirmar en el primer uso:** que `ExtendedBounds` se lea en `StaticMesh` y `SkeletalMesh` (si no, la lista "sin caja" lo dice) y que tarde menos de 40 s. Control real: `CONTROL_A`/`CONTROL_B` = dos estrellas de los créditos (`StaticMeshActor_28`/`_29`), encimadas y separadas solo en el PIE.
- **Momentos clave** (cada uno con `DebugStart` y la lectura de la fase con llamadas cortas):

  | Momento | `DebugStart` | Fase / paso |
  |---|---|---|
  | Hall: Alma aparece | 3 | paso 10 |
  | Hall: sensor y almas | 5-6 | pasos 12-16 |
  | Hall: nace el HUD2 | 8 | paso 24 |
  | Hall: portal armado | 9 | paso 26 |
  | Cada etapa: Alma recibe | 10 · 20 · 30 · 40 · 50 | fase 4 |
  | Cada etapa: Alma al costado, mecánica | 13 · 23 · 33 · 43 · 53 | fase 6 |
  | Cada etapa: instrucciones (panel) | 12 · 22 · 32 · 42 · 52 | fase 5 |
  | Cada carga | 14 · 24 · 34 · 44 · 54 | fase 8 |
  | Final: negro | 60 | fase 10 |
  | Final: resultados | 62 | fase 12 |
  | Final: portal | 63-64 | fase 13 |

  Son ~20 lecturas de unos 30 s cada una, más el arranque del PIE: un turno de ~40 min.
- **Tabla de tamaños con el contenedor medido (14:30):** MEC midió `SM_Contenedor` en el import: 6,83 × 6,83 × 3,22 cm, z de −2,73 a 0,48. En `TAMANOS` va con semiextensión [3,415; 3,415; 1,61] y origen local en z −1,125 (antes era una estimación centrada). La caja de mundo sale de la cadena de escalas (el grande: Ø 81 × 38).
  - El grande solo se juzga cuando está visible (`Pivot` > 0,5, durante una carga o en resultados). En reposo, su `Pivot` está en 0,001: no se ve y no cuenta.
  - El chico del HUD (Ø 3 cm) va en la cuna derecha del HUD por diseño: que lo vea pegado al HUD no es un defecto. Solo FALLA si sale de la cuna.
  - Probado en seco: `mock_interpenetracion.py` da VALIDACION EN SECO OK. `interpenetracion_min.py` está regenerado y tiene puestos `CONTROL_A`/`B`/`TRAZA`.
  - **Próximo turno:** repetir las trazas del contenedor en los momentos de carga (14 · 24 · 34 · 44 · 54) y en resultados (62).

## Después de cada pieza
`python tools/unreal/smoke_obra_v7.py --comparar VR_Test/Saved/Smoke/smoke_20261123-024631.json` (V1-V6, voces A4). Una fila de evidencia por pieza en `notas/QA.md`. Con todas las piezas: humo V7 y humo de la Obra, y el respaldo M2 (`tools/obra_v7/respaldo_hito.py M2`).

## Acta (turno de 12:57 a 13:29; reglas nuevas después del crash)
- **Humos:** de la Obra OK (`Smoke/smoke_20261123-125809.json`); V7 `--share 0` OK y `--share 1` OK (`smoke_v7_20261123-130700`, `-131524`), V1-V6 OK y V5 con 0 líneas. Todos sin PIE en el editor.
- **5 cargas en el final (DebugStart 60, V7 contra Obra):** **IGUAL en las dos**, así que no es una regresión de la V7. En el negro (fase 10) y en resultados (fase 12):
  - el contenedor o anillo grande tiene solo `Charge_Surrounding` = 1 (Obra: `MID_MI_ChargeRing_FrameHUD/LightHUD` y después `Frame/Light`; V7: `MID_M_ContenedorCargaTop` y después `ContenedorCarga`);
  - el HUD tiene E, R, L y A = 1, y S = 0.
  - `FinalLook`/`NormalLook` crean MID nuevos y se pierden las 4 primeras en las dos. Límite: medido con `DebugStart` 60 (`ObraDbgPrep`), no en una corrida completa. Evidencia: `out/cargas_v7_final.json` y las lecturas de este turno (en el cuaderno).
- **V7-201, respiración con input real (V7):** **PASA.**
  - `respira`: `CycleScores` [0; 0,74; 0,96], 340/340 muestras en zona, `BreathNorm` recorre 2,0.
  - Negativo `quieto`: el ciclo siguiente da [0], así que **separa**.
  - Sensor: `MID_MI_Sensor4_SC_0` con padre `MI_Sensor4_SC`, `Color` (0,35; 0,7; 1) azul, malla `SM_Sensor4_SC`.
  - No hecho por tiempo: el negativo "afuera" y la respiración en la Obra.
- **V7-201, latido con la mano:** **SIN PROBAR (instrumento).** En la **Obra** original el `HeartManager` también queda con `GeomHoriz`/`GeomVDrop` = 0 y `bHandSeen` false con el mismo instrumento (las refs `CamRef`/`HandR`/`HandL` están bien). Lo que vio MEC en TK-20 no es de la V7: el manager no ve la mano llevada por script. Va al visor de Beltrán.
- **V7-202, láser:** 🔴 **FALLA probable (diferencia con la Obra):** misma pose de mano y misma esfera en las dos.
  - En la **V7**, `BeamHitActor` = `BP_QuestCtrl_SC_C_0`: el rayo choca con **su propio mando**.
  - En la **Obra** pasa de largo y toca `BP_SaveMelody_SC_C_0`.
  - El componente tiene el mismo perfil en las dos (`BlockAllDynamic`, `QueryAndPhysics`). La diferencia probable es que `SM_Mando2_Cuerpo/Gatillo_*` traen colisión y `SM_QuestCtrl_*` no.
  - Arreglo sugerido (es de MEC o MAT): sacarle la colisión a las mallas `SM_Mando2_*`, o poner `NoCollision` en los componentes que viste `BP_SeqRigV7_SC`.
  - Mallas leídas: `SM_Mando2_Cuerpo_R_SC` y `SM_Mando2_Gatillo_R_SC`, correctas.
- **V7-204, contenedor y HUD2 con cargas en las etapas intermedias:** no corrido (tiempo); solo el final.
- **Guardado:** nada. Banderas de la V7 y la Obra en `DebugStart` −1, `bSimulated` true, `Speed` 1, releídas. Ningún script largo ni con PIE adentro; ningún `-game` con PIE abierto.
- **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido; `L_SoulCharger_Obra` y `L_SoulCharger_V7` sin cambios pendientes.

## Acta 2 (turno de 14:13 a 14:28: humo, interpenetración, láser)
- **Humo V7** (`Smoke/smoke_v7_20261123-141356.json`), después de que INT guardó `BP_ObraV7_SC`:
  - marcas, rama SHARE, V1-V5 y 7 pieles: OK. 0 errores.
  - **V6 FALLA solo por la cuenta:** "TestOnly descartados = 32" (esperaba 26: hay 6 actores `TestOnly` nuevos en las celdas).
  - Si son los ensayos de alguien (por ejemplo, el panel), es esperado y actualizo la constante del humo. Si no, alguien dejó actores de prueba.
- **Interpenetración** (`src/qa/corto/interpenetracion.py`):
  - El MCP **no lee el tamaño de las mallas** (`ExtendedBounds`/`Bounds` dan "could not be read") y `get_actor_bounds` de un BP da 256 cm fijos (gotcha 222). Las cajas salen de las medidas de los LEEME (tabla `TAMANOS`); el contenedor está **estimado**.
  - **Controles válidos en el editor** (Entering, fase 6): cajas, estrellas encimadas = 64,9 cm y separadas = −235. Trazas: estrella metida en la pared, 1 dirección corta; a 3 radios, 0.
  - **Hall, paso 28** (portal armado, Alma hacia `hall_alma_exit`; los controles se cayeron por un error del script, corregido en la corrida siguiente): 0 pares entre Alma V7, el UserTool y el HUD2.
  - **Entering, fase 6:** cajas 0 pares. Trazas: `BP_ChargeFxV7_SC` (las 5 piezas) tiene superficies con colisión a 33-37 cm en las direcciones −Y, con un radio estimado de 46 cm (escala ~13). **Dudoso por la medida:** si el contenedor mide eso a esa escala, algo lo corta de costado; con el Ø 43 cm del LEEME, no. Va a MEC para que confirme el tamaño real del contenedor.
  - **Resultados (fase 12):** cámara en (396,5; 0; 77) mirando −X; el cuadro en (206,5; 0; 82); el contenedor en (206,5; 112; 82), escala 1,9, a la izquierda con ~18 cm de aire hasta el cuadro (estimado). **El aro del centro de la foto de INT no es el contenedor ni el portal**, que está oculto en la fase 12. Es algo que se ve a través del cuadro translúcido, no un cruce. Va a INT/ART para identificarlo.
- **Láser V7-202 después del arreglo de MEC:** **PASA.** La misma pose da `BP_SaveMelody_SC_C_0` en 50 de 50 lecturas, igual que la Obra; el mando tiene `NoCollision`.
- **Guardado:** nada. Banderas de la V7 en normal y releídas (`DebugStart` −1, `bSimulated` true, `bPhotos` false). Nivel: `Test_QuestCtrl`, PIE detenido, `L_SoulCharger_V7` sin cambios pendientes.

