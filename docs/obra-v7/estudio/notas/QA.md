# Cuaderno de QA · V7

> La primera sección se **reescribe**; las demás solo crecen.

## Dónde quedé (14:30)
- Tarea en curso: ola 2 (TK-24) y V7-210, interpenetración.
- Último hecho verificado (Acta 2, de 14:13 a 14:28): humo V7 OK; interpenetración con controles válidos y 0 pares confirmados; láser PASA.
- 14:30: la tabla `TAMANOS` ya tiene las medidas reales del contenedor que pasó MEC (6,83 × 6,83 × 3,22 cm, origen en z −1,125). Probado en seco: OK. `interpenetracion_min.py` está regenerado. Detalle en TK-24 §7.
- TestOnly esperados: 32 (Q3).
- Siguiente, con turno:
  1. trazas del contenedor en las cargas 14/24/34/44/54 y en resultados 62, con el grande visible (`Pivot` > 0,5); el chico al costado del HUD es por diseño;
  2. lado a lado de Hall2 con la Obra, con `bPhotos`;
  3. el resto de la ola 2: el negativo "afuera" de la respiración, V7-204, V7-301 y V7-203 si entra.
- 15:41: pedido del director, el círculo negro al final del título de cada etapa. Hipótesis y prueba en `turnos/TK-37-QA-titulo-negro.md`; script `src/qa/corto/titulo_negro.py` (+ `_min`), probado en seco OK. Sospecha 1: la piel de Alma V7 (opaca, unlit) en su aparición, en `AlmaIn` (T ≥ 4,7), con el lado de sombra contra el velo claro. Sospecha 2: el aura vieja (AlphaComposite: con color 0 pinta negro).
- 16:07: después del segundo crash (15:57, ANI), regla 4: el return de un script lleva solo claves de texto y valores simples, y un asset por script.
  - Revisé los 16 scripts de `src/qa` y `src/qa/corto`: todos devolvían dicts y listas anidados. Ahora `run()` envuelve a `_run()` con `_plano()`: lo anidado sale como texto JSON de hasta 1.500 caracteres y el detalle sigue en el .json de `out/`. Ninguno crea assets.
  - `mock_interpenetracion.py` ahora exige un return plano. Probados en seco después del cambio: interpenetración OK, título negro OK y cabeza como antes.
  - `hall_oculto.py` y `pie_*.py` arrancan PIE adentro: quedan marcados NO USAR (regla 1) y los reemplaza `corto/`.
- 16:07: control nuevo del humo, **V7 clases**: `tools/unreal/clases_v7.py`. Corre el commandlet `CompileAllBlueprints` con `-AllowListFile`, limitado a los 24 Blueprints de `ObraV7/Blueprints` (Lab y _poc incluidos).
  - Pasa con 0 errores, 0 que no cargan y los 24 compilados. Si compila menos de los que hay en la carpeta, FALLA (si no, un 0 no prueba nada).
  - `smoke_obra_v7.py` lo corre antes del `-game`. `--sin-clases` lo salta y el reporte dice NO CORRIDO; `--clases-log` analiza un log ya escrito.
  - Probado sin editor con un log simulado (24/24 OK; si falta uno, FALLA). Falta la primera corrida real. No lleva control positivo de clase rota, porque no creo assets: el control es el conteo.
- 17:54: pedido del director: la VERIFICACIÓN VISUAL del lab de objetos antes de llamar a Beltrán (falló dos veces en el visor con los logs en OK). Ticket `turnos/TK-40-QA-objetos-visual.md`. Corre cuando MEC termine (~18:15).
  - Captura de juego sin assets nuevos: `tools/obra_v7/grab_ventana.py` (PrintWindow de la ventana del editor; control positivo a las 17:51, OK).
  - Instante exacto: el mundo del PIE se congela con `TimeDilation` 0,0001 al `U` pedido, con `src/qa/corto/objetos_visual.py`.
  - Hojas lado a lado con `tools/obra_v7/hoja_objetos.py` (amarillo ≤ 0,2 % y silueta relativa).
  - Cuadros del video en `caps/ref/`. Todo probado en seco.
- 18:12: TK-40 devuelto. (a) paleta PASA · (b) mando PASA · (c) perla PASA · (d) tinte PASA. Hojas `caps/hoja_paleta_lado_a_lado.png` y `caps/hoja_mando_lado_a_lado.png`; acta y observaciones en TK-40.
  - Instrumento: `customTimeDilation` del actor congela el armado (el `TimeDilation` del WorldSettings no se escribe).
  - Captura: PrintWindow.
  - Escrituras: `relativeLocation` en texto; rotación solo como dict `pitch`.
- 18:38: TK-40 b devuelto. (a) FALLA con las tomas nuevas: el plato tiene terrazas desde 0,12 s; las curvas de morph no se ven en el juego. Espejo en la derecha PASA. Hojas `caps/hoja_paleta_v2_lado_a_lado.png` y `caps/hoja_paleta_espejo_L_R.png`.
- 18:53: error mío, lo encontró ANI. `U` del Armado está en segundos y yo congelaba en t·2/3, así que las hojas de TK-40 eran de 0,2 / 0,5 / 0,8 s. Corregido y probado en seco. Rehacer las dos hojas a las ~19:20. Lección: leer la unidad de una variable en el tracker o en una lectura, nunca suponerla.
- 19:25: TK-40 c: hoja definitiva de la paleta (6 instantes, con `u ≥ t`). El plato liso a 0,1/0,3 FALLA (relieve 0,25/0,21 del final contra 0,07/0,06 del video). De 0,75 a 1,6 coincide. `caps/hoja_paleta_final_lado_a_lado.png`.
- 19:31: TK-40 d: normales calculadas (CN). A 0,1/0,3 FALLA (relieve 0,28/0,25, con los surcos más nítidos; a 0,1 el video es una cúpula y lo nuestro un plato chato). A 1,6 PASA (idéntico). `caps/hoja_paleta_normales_lado_a_lado.png`.
- 20:03: TK-40 e (B2): relieve a 0,1 y 0,3 PASA (0,114 / 0,100); empalme 0,49 → 0,51 FALLA (salto visible, ≈5 veces el cambio del video); 1,6 PASA; regresión del mando y el sensor PASA; log del domo 0, PASA.
- 20:17: TK-40 f (B v2): relieve 0,1/0,3 = 0,139/0,142, FALLA por poco; 0,7 PASA; empalme 1,09 → 1,11 FALLA (≈12 veces el video: cambia el sombreado del plato); 1,6 PASA; profundidad PASA; regresión PASA.
- 20:37: TK-43, prueba del modo goma de MEC (TK-42) moviendo la paleta con un lazo cerrado en el marco de `PiezasRaiz`: `src/qa/corto/goma.py` (+ `_min`). Probada en seco: converge con y sin espejo, y la secuencia da los estados esperados. Turno hacia las 21:10.
- 20:51: TK-43 devuelto: modo goma PASA en todo (ERASER, pincel, color con vuelta al pincel 2, un clic por cambio, negativo fuera). Capturas del orb cerrado, a mitad y abierto en `caps/hoja_goma_orb.jpg`. Observación: el cierre parece ~0,1-0,15 s con rebote, no 0,35.
- 23:03: TK-48b: Full Precision UVs en las 7 mallas, sin marcar → marcadas, guardadas, ventanas cerradas. El SlateInspector sirve; en las SK el cambio se aplica con un modal al cerrar (bloquea el MCP; hay que avisar antes de cada cierre).
- 00:02: TK-49b preparado (Hall3 ×7 SM + Portal2 SK y SM): `fullprec_uno.py` para las SM y `fullprec_sk.py` (marcar / cerrar con aviso / guardar) para la SK. Turno hacia las 00:22.
- 00:10: TK-49b hecho: 9 mallas (Hall3 ×7, Portal2 SM y SK) marcadas, guardadas y cerradas.
- 00:21: TK-50b preparado (Hang2: SK + SM + 9 botones), con el mismo procedimiento. Espero el turno.
- 00:39: TK-50b hecho: 11 mallas de Hang2 marcadas, guardadas y cerradas.
- 02:10: TK-51b hecho: 9 SM de MindClaro marcadas, guardadas y cerradas. Control: reabiertas después de guardar (`src/qa/corto/fullprec_verificar.py`), marcadas y `is_dirty` false.
- 03:17: TK-53b hecho. Las 3 AmebaQ con Full Precision. Con Recompute Tangents apagado, Lite y Q vuelven exactamente a los vértices del FBX (8.136 y 27.544); en Motes no cambia (8.000) y quedó como estaba. Script `src/qa/corto/fullprec_tangentes.py`.
- 12:30: TK-56b: MindClaroRep ×5 con Full Precision ON y Recompute Tangents OFF. Floor queda exacto al FBX (6.887); Near, Mid, Far y Drops quedan entre +56 y +382 vértices sobre el FBX: queda otra partición, no la de tangentes. `fullprec_tangentes.py` ahora tiene `REVERTIR`.
- 14:56: TK-64b hecho: Hall4 + Portal3 (8 SM + 2 SK) con Full Precision; Recompute ya estaba apagado por ART; los vértices no cambian. Script nuevo `src/qa/corto/fullprec_fp.py` (solo Full Precision).
- Bloqueos: ninguno (el congelado se levantó; el editor lo tiene INT). Turno: no tengo (TK-40 devuelto a las 18:12); TK-37 sigue pedido (35 min).

## Procedimiento M0 (V7-004), listo para cuando INT guarde el clon
1. `python tools/obra_v7/referencias_v7.py --json VR_Test/Saved/ClaudeScripts/ObraV7/out/referencias_M0.json`. Espero 0 pistas en `BP_ObraV7_SC`, `L_SoulCharger_V7` y `V7_*`. Si hay pistas, las leo una por una; un comentario también da pista.
2. `python tools/unreal/smoke_obra_v7.py --comparar VR_Test/Saved/Smoke/smoke_20261123-024631.json`. Tiene que dar OK en marcas, 0 errores y V1-V4 OK. En los mensajes, el único distinto admitido es el de la partitura; cualquier `HALLRUN:` o `ENSAYO:` de más es el aviso de los ensayos.
3. `python tools/unreal/smoke_obra.py`: la Obra sigue en OK después del clon.
4. `git status --porcelain` contra `out/git_antes.txt`. Fuera de `ObraV7/`, `docs/obra-v7/` y `tools/` no puede cambiar nada.
5. Con 1-4 en verde: `python tools/obra_v7/respaldo_hito.py M0`.
6. En la fila de V7-004: la prueba, el resultado y las rutas.

## Hallazgos
- 03:30 · `set_parent_component` en PIE **conserva la pose de mundo**: no deja la cámara con relativo 0, como creía el script de la V6. La primera corrida de la prueba de cabeza giraba la cámara alrededor de un TP que estaba a ~9,6 m, y aun así el HUD y el control salían "siguiendo". Lo descubrió el `PlayerCameraManager`, que se movía 660 cm en las poses de giro. Lección: un control que sigue a cualquier cosa no valida la pose; hay que leer la vista.
- 03:33 · `BP_BreathAir_SC` (Entering) sigue la cabeza en giro y en traslación. Es de la Obra y está pedido por Beltrán (tracker: "attached a la cabeza del pawn para que si muevo la cabeza sigan entrando a mi boca"). `BP_HallFog_SC` sigue la posición del ojo sin girar, como el velo.
- 03:35 · En el PIE del editor, `L_SoulCharger_Obra` y `L_SoulCharger_V7` cargan el `Test_Hall` heredado como subnivel del editor (51 actores), pero ese subnivel **no entra al PIE**: hay un solo `BP_HallDirector_SC` (SCTour5).
- 03:38 · Un proceso `-game` (el humo) reescribe `DefaultEngine.ini` al arrancar (hora 03:20:26) con el **mismo** contenido (md5 6f49a44e…, igual que la base). No es un cambio, pero aparece como modificado por fecha.
- 02:45 · Base de git: `out/git_antes.txt` (139 líneas, `git status --porcelain`) + `out/git_antes_meta.txt` (HEAD 0240076, rama `core/esqueleto`). `Content/SoulCharger/ObraV7/` todavía no existía a esa hora.
- 02:50 · 🔴 **Los dos ensayos reconocen a la Obra por la clase exacta `BP_Obra_SC`.** `BP_StageRunner_SC.RBoot` y `BP_HallRunner_SC.HRBoot` hacen `IsObra = GetAllActorsOfClass("/Game/SoulCharger/Obra/BP_Obra_SC.BP_Obra_SC_C") > 0` (fuente: `VR_Test/Saved/ClaudeScripts/obra/runner.json` y `hallrunner.json`). `BP_ObraV7_SC` es un **duplicado**, no una hija: en la V7, `IsObra` queda en false y los ensayos **tickean** hasta que el director los destruye (`DestroyTestOnly`). En el humo de la Obra esa ventana es de ~300 cuadros, ~2 s (arrancan en los cuadros 151-210 y se descartan en el 448: `VR_Test/Saved/Smoke/smoke_20261123-021430.log`). Dentro de esa ventana:
  - `BP_HallRunner_SC.HRStep` a RT ≥ 1,0 s llama **`HRStartHall` → `BP_HallDirector_SC.HallIntro()`** (el Hall arrancaría por el ensayo, antes que el director), y pone su velo pegado a la cámara (`SetWorldLocation(Veil, CameraLocation)`), y el ambiente (`HRAmb`);
  - `BP_StageRunner_SC.RStep` a RT 0,1 s llama `RWake` → `BP_BreathStage_SC.StageEnv` y `BP_LovingCell_SC.TourWake`; con `IsObra` false también deja **visible su velo** (`RBoot`).
  Esto es "dos dueños por función" en el clon M0. El humo V7 lo detecta: sus mensajes aparecen solo en la V7 (`+ [BP_HallRunner_SC] HALLRUN: HallIntro ...`). Traspaso a INT abajo.
- 02:55 · El humo de la Obra **no puede ver el nivel de reinicio**: en modo humo el director sale con `QuitGame` en la fase 15 antes del `OpenLevel "L_SoulCharger_Obra"`. Lo cubre `tools/obra_v7/referencias_v7.py` (búsqueda en los binarios guardados).
- 02:55 · `DefaultEngine.ini` tiene hoy `GameDefaultMap=/Game/InnerCanvas/Maps/L_InnerCanvas` y `PackageName=com.almadigital.CALIBRATION`: no afecta al humo (el mapa va en la línea de comandos) ni al APK (el empaquetador lo reescribe mientras cocina), pero un `-game` sin mapa abriría Inner Canvas.

## Herramientas (V7-003)
| Herramienta | Ruta | Validada con |
|---|---|---|
| Base de git | `VR_Test/Saved/ClaudeScripts/ObraV7/out/git_antes.txt` | — |
| Humo V7 | `tools/unreal/smoke_obra_v7.py` | 7 controles sobre el log de la Obra (abajo) |
| Referencias a la Obra en los binarios de `ObraV7/` | `tools/obra_v7/referencias_v7.py` | control positivo: sobre `Content/SoulCharger/Obra/` da 5 archivos con pistas (`out/control_referencias/obra.txt`) |
| Prueba de cabeza (PIE, `execute_tool_script`) | `VR_Test/Saved/ClaudeScripts/ObraV7/src/qa/prueba_cabeza.py` | sin editor: `src/qa/mock_cabeza.py` (4 casos). En PIE: pendiente (TK-03) |
| Medición en el Quest | `tools/obra_v7/medir_v7.sh` + `tools/obra_v7/tabla_medir_v7.py` | `bash -n`; la tabla, con un log sintético (fases reales del humo + líneas VrApi con el formato real de la V6) |
| Respaldo por hito | `tools/obra_v7/respaldo_hito.py M<n>` (`--verificar`) | probado sobre una copia en el scratchpad: crea, no pisa, verifica y detecta un archivo nuevo |
| Capturas | `tools/obra_v7/caps.py` (base64 → png, recorte ×2, hoja, tres estados) | probado con capturas de la V6 |
| Variante de APK `v7` | `tools/unreal/empaquetar_obra.py` (`VARIANTES["v7"]`) · `tools/unreal/instalar_quest.ps1 -Variante v7` | `--en-seco` y `-Simular` (`out/empaquetar_v7_enseco.txt`, `out/instalar_v7_simular.txt`). Copias de antes de tocarlos: `out/antes_qa/` |

### El humo V7, qué agrega sobre el de la Obra
Mismas marcas y mismo criterio de errores que `smoke_obra.py`, y además prueba que lo que corrió es la V7:
V1 todas las líneas del director son de `BP_ObraV7_SC` y ninguna de `BP_Obra_SC` · V2 se resuelven las 6 celdas `ObraV7/Maps/V7_*` y ninguna de la Obra · V3 se carga `L_SoulCharger_V7` y nunca `L_SoulCharger_Obra` · V4 `partitura cargada (DA_Partitura_V7)`.
Con `--comparar <smoke de la Obra>`: diferencia de tiempo por marca (aviso > 5 s) y **mensajes (PrintString) que aparecen solo en una de las dos** (números como `#`, clase sin `V7`). En M0 tiene que dar 0 y 0, salvo la línea de la partitura.

### Controles del humo V7 (02:49-03:00, `out/control_smoke/`)
| Caso | Esperado | Resultado |
|---|---|---|
| A · log de la Obra tal cual | FALLA V1-V4 | FALLA V1, V2, V3, V4 ✓ |
| B · log sintético V7 (la Obra con nombres V7) | OK | OK, 36 marcas a 0 s, 1 mensaje distinto (la partitura) ✓ |
| C · B con Heart apuntando a la Obra | FALLA V2 | FALLA V2 ✓ |
| D · B con una línea de `BP_Obra_SC` | FALLA V1 | FALLA V1 ✓ |
| E · B sin la marca de créditos | FALLA marcas | FALLA (faltan créditos, fundido, fin) ✓ |
| F · B + `LoadMap` de la Obra | FALLA V3 | FALLA V3 ✓ |
| G · B + `HALLRUN: HallIntro` | aparece en "solo en V7" | aparece ✓ (no hace fallar: es un aviso que se lee) |

## Decisiones tomadas
- 03:00 · **Prueba de cabeza con las reglas D19 del director:** solo el HUD sigue la cabeza; el velo (`*.Veil`) puede seguir la posición del ojo pero no el giro; el resto no puede seguir ninguna de las dos. Se mide aparte contra las poses de giro (±40° de yaw) y de traslación (±20 cm a los lados, +20 adelante y +20 arriba). El velo y el título son **componentes** del director (tracker `BP_Obra_SC`, línea 25), así que esos actores se miran por componente (pose de mundo con la cadena de relativos). Los bounds del actor no los separan.
- Controles dentro de cada corrida: (1) la cámara tiene que haberse movido (se relee el rig); (2) el HUD, si está, tiene que salir siguiendo; (3) `CONTROL_PEGAR` cuelga un actor de la cámara a propósito y tiene que salir siguiendo; (4) aviso si el velo no sale siguiendo la traslación (en la Obra sí la sigue: P2 de REV).
- Los mensajes distintos de la Obra son **aviso**, no fallo: a partir de M1 la V7 cambia a propósito. En M0 los leo uno por uno.

## Traspasos
- **INT · TK-11 / V7Flow (pedido de REV: probar las dos ramas del final).** El humo va siempre por SHARE: con `bSimulated`, el cortafuegos de `SharePickStep` (`ShareFW`, 30 s) elige 0 = SHARE (fuente: `VR_Test/Saved/ClaudeScripts/obra/dump/obra1002_all.txt`, `SharePickStep` y `ShareChoose`; 0 = SHARE, 1 = DON'T). La Obra ya tiene la perilla `DebugShare` (−1; con 0 o 1 elige a los 3 s de los botones), pero vive solo en la instancia. Propuesta, sin cirugía en grafos viejos: en `V7Flow`, una vez al arrancar, leer `-ObraShare=N` de la línea de comandos (el mismo mecanismo que `ObraCmdLine` con `-ObraSmoke`) y escribirlo en `DebugShare`. Opcional: una línea `OBRA V7: SHARE elegido = N` cuando `ShareSt` pasa a 7. El humo ya la usa si existe.
  - QA ya tiene `python tools/unreal/smoke_obra_v7.py --share 0|1`, que pasa `-ObraShare=N` y comprueba la rama: en SHARE aparece "el alma se desprende del anillo"; en DON'T no aparece. En los dos casos los botones y la fase 13 tienen que llegar. Control: sobre el humo de M0, `--share 0` da OK y `--share 1` da FALLA, como tiene que ser hoy, sin el parámetro (`out/control_smoke/rama_*.txt`).
  - Si INT no lo agrega: plan B en un turno. PIE con `DebugStart` 63 y `DebugShare` 1 en la instancia (sin guardar), y la misma lectura del log.
  - Input real de los botones (láser `BeamHitActor` + gatillo `ResPressN`): `DebugShare` lo salta. Queda **sin probar con input real** hasta el visor, salvo que haya un turno para llevar el mando por script hasta el botón.
- **INT · V7-002** (urgente, está en el turno): los ensayos (`BP_StageRunner_SC`, `BP_HallRunner_SC`) buscan `BP_Obra_SC` por clase exacta; con el director duplicado no lo encuentran y corren ~2 s (Hall: `HallIntro` del director del Hall; etapas: `StageEnv`/`TourWake`; velos visibles). Ver Hallazgos 02:50. Cómo se arregla es tuyo y de REV; QA lo mide con el humo V7 `--comparar`.
- **INT · V7-002**: el `OpenLevel "L_SoulCharger_Obra"` de la fase 15 no lo ve el humo. Lo reviso con `python tools/obra_v7/referencias_v7.py` sobre lo guardado.

## Trampas nuevas
- El MCP no lee el tamaño de una malla (`ExtendedBounds`, `Bounds` e `ImportedBounds` de `StaticMesh` dan "could not be read"), y un error de propiedad dentro de `execute_tool_script` puede comerse el valor de retorno. Hay que preguntar la clase (`get_class`) antes de leer propiedades que dependen de ella.
- `CaptureEditorImage` devuelve todo el escritorio reducido (1280×421 con dos pantallas): no sirve como captura del visor. La buena sale de `HighResShot` (1920×1080); hoy solo lo dispara el director con `bPhotos` (`DbgShot`), sacó una sola en la fase 9.
- `ActorTools.set_parent_component` en PIE conserva la pose de mundo (KeepWorld): no hace snap. Para colgar la cámara de un rig, primero se pone el rig en la pose de la vista, leída del `PlayerCameraManager`, y recién después se cuelga.
- La pose de la vista en PIE se lee del actor `PlayerCameraManager_0` (`get_actor_transform`), no del componente cámara.
- El sandbox de `execute_tool_script` no tiene `exec`: un script largo no se puede cargar desde un archivo con `read_file`, hay que pegar su texto.
- Un duplicado de un BP **no es** del tipo del original: todo `GetActorOfClass`/`GetAllActorsOfClass` que busque al original (ensayos con `IsObra`) deja de encontrarlo. Buscar con `grep -a` en los `.uasset` que el original nombra a su clase (`BP_StageRunner_SC`, `BP_HallRunner_SC`).
- El modo humo no ejecuta el `OpenLevel` de reinicio (sale antes con `QuitGame`).

## Registro
- 14:28 el humo V7 espera ahora `TestOnly descartados = 32` (los 6 extra son los `BP_ManosV7_SC` de MEC, TK-27, uno por celda; confirmado por el director). Releído el humo de las 14:13: **OK** (V6 OK). El tamaño real del contenedor se lo pide el director a MEC.
- 14:28 turno devuelto (TK-24, acta 2):
  - humo V7 OK salvo `TestOnly` 32 contra 26 esperados (aviso);
  - interpenetración: controles válidos; 0 pares en el Hall y en Entering; trazas dudosas en el contenedor (tamaño estimado);
  - el aro de la foto de resultados no es el contenedor ni el portal;
  - láser PASA después del arreglo de MEC.
- 13:48 interpenetración, fase 2 con trazas (26 direcciones por objeto; control de pared), probada en seco; TK-24 §7. Gotcha 354: validar en el editor que algo sin colisión dé `null`.
- 13:46 instrumento de interpenetración listo y probado en seco (TK-24 §7): cajas orientadas y eje separador, control positivo con dos cubos, límite en las mallas huecas. Falta confirmar en el editor que se pueda leer `ExtendedBounds`.
- 13:29 turno de la ola 2 devuelto (acta en TK-24):
  - humos de la Obra y de la V7 (las dos ramas) OK;
  - las 5 cargas del final: igual en la Obra y la V7 (solo Surrounding en el grande), no es regresión;
  - V7-201 respiración PASA, con el negativo que separa;
  - latido sin probar: el instrumento no lo ve tampoco en la Obra;
  - V7-202 láser: el rayo choca con el mando nuevo en la V7 y no en la Obra (probable colisión de `SM_Mando2_*`).
- 12:56 **CRASH de Unreal a las 12:53, durante mi turno de ola 2.**
  - En ese momento corría `execute_tool_script` con `pie_cargas` (Obra, `DebugStart` 60) en el PIE de `L_SoulCharger_Obra`. En paralelo corría un humo `-game` de la V7, empezado a las 12:45:51.
  - No guardé nada. `DebugStart` 60 de la Obra quedó solo en memoria.
  - Resultado antes del crash, V7 final (`out/cargas_v7_final.json`): el contenedor grande tiene solo `Charge_Surrounding` = 1 en las 3 lecturas (fin de la carga, fase 10 y fase 12); el material cambia de `MID_M_ContenedorCargaTop_SC_1` a `MID_M_ContenedorCarga_SC_1`. El HUD2 tiene E, R, L y A = 1, y S = 0. La lectura de la Obra se cortó con el crash.
  - El humo de la V7 (`smoke_v7_20261123-124551`) llegó hasta la fase 14 y el proceso salió a las 12:54:22 sin las marcas `fundido` y `fin`. Todo lo demás dio OK (V1-V6, rama SHARE, voces). No sirve como veredicto: se cortó junto con el crash.
  - 🔴 `Obra/Blueprints/BP_ChargeFx_SC.uasset` (fuera de ObraV7) aparece modificado a las **12:54:35**, después del crash, y no estaba en la base de git. Yo no lo guardé. Avisado al director.
- 12:30 V7-204 suma el final (pedido del director): `pie_cargas.py` con `LEER_FASES` [10, 12], V7 contra la Obra. Orden de la cola: MAT parte B → ajuste de MEC → INT TK-26 → QA.
- 12:24 V7-202 adaptado a la variante B de MEC (TK-16: sin `QuestCtrlV7`; `SeqRigV7` viste en su Tick). El gatillo real y `Press` no se pueden probar en PIE: van al visor de Beltrán (14:30). Lista en TK-24 §3. Turno de ola 2 a las ~13:45, 45 min (201 + 202 + 204).
- 12:12 `pie_laser.py` escrito (V7-202; sin validar; nombres de aim y esferas a confirmar en el turno). `pie_cargas.py` listo para V7-204.
- 12:07 V7-201 listo sin editor (TK-24 §1-2). `pie_respira.py` porta el instrumento de MEC (TK-20: TP en la cámara, mano guiada por el pacer) y agrega la Obra lado a lado, el negativo "afuera" y el color real del sensor. `pie_corazon.py` hace lo mismo en la V7 y en la Obra para saber si la geometría en 0 de TK-20 es del instrumento o de la V7. Turno ~14:30 (después de INT TK-26). Se puede sumar V7-202 si MEC cierra TK-16; V7-204 depende de TK-17.
- 11:24 V7-107, humo después de que el director quitó los 6 subniveles heredados de `L_SoulCharger_V7` (guardado 11:06). **OK las dos ramas:**
  - `--share 0`: `Smoke/smoke_v7_20261123-110713.json`. `--share 1`: `Smoke/smoke_v7_20261123-111535.json`.
  - Marcas en orden, 0 errores. V1-V6 OK, V5 con 0 líneas de cortafuegos. 7 pieles de Alma, 0 avisos, `TestOnly descartados = 26`. Voces VO_11/16/22 a 0,0 / −0,38 / −0,02 s de la Obra.
  - Contra el humo V7 de antes de quitar los subniveles (`smoke_v7_20261123-062611`): mismos mensajes (el único nuevo es `SHARE elegido`) y `actores en celdas = 113` en los dos. Lo que vivía en el `Test_Hall` heredado (Ajustes: Sensor, Timbre, TituloInicio; Fantasmas) no entraba ni al `-game` ni al PIE (TK-03/TK-14: ese subnivel nunca entró al PIE). No se perdió nada en tiempo de juego.
  - `referencias_v7.py`: `L_SoulCharger_V7.umap` ya no nombra las celdas viejas (solo `BP_Obra_SC`, la clase padre de la marca).
- 11:24 scripts de la ola 2 escritos (sin correr): `src/qa/pie_respira.py` (respira / quieta / afuera) y `src/qa/pie_cargas.py` (`Charge_*` efectivos en las gotas del contenedor y del HUD2).
- 06:40 renombrado `TK-15-QA-ola2` → `TK-24-QA-ola2` (TK-15 era de MAT); contador de TURNO.md en TK-25. Antes de crear un ticket hay que leer la línea de numeración de TURNO.md. `TK-12-QA-hall` también comparte número con `TK-12-MEC-morphs-5sk`: queda como está, porque ya figura en el historial.
- 06:37 TK-24 (plan de la ola 2) escrito; `pie_corazon.py` (mano al pecho y control lejos; el respaldo se cuenta solo en esta corrida).
- 06:35 TK-14 devuelto: C13-1 PASA; cabeza con el portal PASA; A3 Alma PASA; A4 y V6 OK en el humo (smoke_v7_20261123-062611.json); una captura HR buena. Falta el lado a lado con capturas buenas.
- 05:50 preparado V7-107b. `hall_oculto.py`: la cáscara (tag `V7Off`) tiene que seguir con `bHidden` 3 s o más después del paso 4, y se captura el haz. Ticket TK-14 escrito (Hall2 lado a lado, cabeza con el portal a la vista, Alma A3/A4).
- 05:45 humo `--share 1` OK (smoke_v7_20261123-053541.json): las dos ramas del final probadas (REV).
- 05:37 TK-12 devuelto (V7-107 en parte). 05:40 A3 y A4 preparados; arreglo del instrumento (actor sin componentes).
- 04:02 RT10-b de REV: el humo V7 tiene un control V5 nuevo. La salida del Hall tiene que dar 0 líneas `HALL V7: salida por cortafuegos`, y ese texto tiene que estar en el binario guardado de `BP_HallDirectorV7_SC`; si no está, un 0 no mide nada. Hoy da FALLA a propósito, porque el texto todavía no existe (lo agrega INT en TK-11). Probado con un binario de prueba: con el texto y 0 líneas da OK; con 1 línea da FALLA (`out/control_smoke/v5_hoy.txt`).
- 03:58 aprobado `-ObraShare` en V7Flow (INT, TK-11). V7-107 en la cola, después de TK-11.
- 03:55 preparado sin editor: las ramas SHARE/DON'T (`smoke_obra_v7.py --share`, propuesta `-ObraShare` para V7Flow) y la medición de la caminata y el velo (`medir_caminata.py` + `analizar_caminata.py`).
- 03:44 el director confirmó Q2. Queda en espera de V7-106 (INT) para hacer V7-107.
- 03:41 TK-03: prueba de cabeza validada (Obra Hall y Entering, V7 Hall); M0 verde (humo V7 a Speed 4, I-b, marca inerte, git, respaldo).
- 02:58 humo de la Obra base OK: 507,5 s, 0 errores; contra el de 02:14, 0 mensajes distintos y 1,2 s de diferencia máxima (`out/ruido_obra_vs_obra.txt`).
- 03:03 prueba de cabeza con las reglas D19; medir_v7, respaldo_hito, caps; ticket TK-03.
- 02:45 base de git.
- 02:47 humo de la Obra (línea de base) lanzado en segundo plano.
- 02:50 variante `v7` en `empaquetar_obra.py` e `instalar_quest.ps1`; en seco y simulado OK.
- 03:00 `smoke_obra_v7.py` y `referencias_v7.py` escritos y validados.
