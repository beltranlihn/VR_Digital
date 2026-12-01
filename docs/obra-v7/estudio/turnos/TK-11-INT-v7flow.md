# TK-11 · INT · V7Flow en el director: blanco, final directo, salida final (V7-207 parte 1)

## Plan
- **Objetivo:** completar el flujo V7 sin modelos. Con esto, el Hall termina en blanco y pasa al color de Entering, el final es directo (bajo el negro ya estamos frente a los resultados) y la salida final va por el portal a blanco y después a la noche. Requiere TK-10 hecho (la hija colocada en `V7_Hall`).
- **Diseño:** `docs/obra-v7/DISENO-FLUJO-V7.md` §3-§6 (REV, aprobado con notas 03:29; V5 resuelto: `RunObra` reescribe el velo en cada cuadro, así que no hace falta "cierre").
- **Riesgo:** A (el director). **Revisión previa de REV:** APROBADO CON NOTAS (notas/REV.md, "Revisión TK-11"): entra después de TK-10; T11-a (variables nuevas leídas y corregidas en la INSTANCIA) y `TickAll` con +1 nodo e islas intactas.
- **Assets que se CREAN:** ninguno. **Que se MODIFICAN:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC`: 6 variables nuevas, 4 grafos nuevos (`V7Flow`, `V7Veil`, `V7Final`, `V7Salida`) y **un nodo** en `TickAll` (la cirugía 3 de la lista cerrada del PLAN §1.5).
- **Nivel abierto:** `Shared/QuestController/Test_QuestCtrl` (gotcha 402: el director está colocado en `L_SoulCharger_V7`).
- **Fuentes:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk11/` (`LEEME_TK11.md`, `dir_*.dsl` escritos a mano, `jobs/p5.py`, `jobs/p6.py` generados con `build_tk11.py`).
- **Fases:**
  5. Leer `ShareChoose` (a archivo, para confirmar el `ShareSt` de la elección) · variables y CDO (`PartituraV7` = `DA_PartituraV7`, `BlancoV7` = 1,0 / 0,92 / 0,82, `V7ElegidoAt` −1) · los 4 grafos vacíos · **sonda** (getters de la hija desde el director y setter `SetV7SalidaLibre`; si no resuelven, se para) · cuerpos · compilar.
  6. La cirugía: un `CallFunction|V7Flow` en el `then` del **único** `FinalFlow` que sigue a `FinalRing`, con `Dt` = la misma fuente que el `Dt` de `RunObra`. El script verifica que haya exactamente un candidato y un `RunObra` alcanzable, y que el `then` esté libre; si no, no toca nada. Compilar, leer `TickAll` a archivo y guardar **solo** si compiló.
  6.b (T11-a) `jobs/p7.py`: lee `PartituraV7`, `BlancoV7` y `V7ElegidoAt` en la **instancia** `BP_ObraV7_SC_C_0` de `L_SoulCharger_V7` (sin abrir el nivel). Si alguna quedó en None o en 0, la escribe, la relee y guarda el persistente. Va al acta. (En `p6`, `TickAll` se cuenta antes y después: tiene que dar +1 exacto, que es la prueba de que las islas huérfanas siguen intactas. Si no da +1, no se guarda.)
  7. Humo V7 en otro proceso (`--speed 4`). Además: un PIE corto a `DebugStart` del final, si el humo deja dudas.
- **Duración estimada:** 20-25 min + el humo.
- **Cómo se verifica:** compilación sin errores · `tk11_tickall_despues.dsl.txt` con un solo `V7Flow` agregado · humo V7 OK con `OBRA V7: final directo` en el log y las marcas de la hija (`HallReturn terminado`, `HallExit terminado`). Nadie fuera de las ventanas escribe el velo (lo prueba QA con la prueba de cabeza y las capturas del blanco en V7-107).
- **Punto seguro de corte:** después de la fase 5: los grafos existen pero nadie los llama (sin la fase 6, la V7 se comporta como con TK-10).
- **Cortafuegos de diseño:** si `ShareSt` no marca la elección, en la fase 13 el portal se pide igual y la salida queda libre: la salida final nunca se traba.

## Acta (devuelto 05:27)
- **Al empezar (05:13, extensión del director):** `Test_QuestCtrl`, PIE no.
- **Hecho:**
  1. `BP_ObraV7_SC`: 7 variables (`PartituraV7`, `BlancoV7`, `bV7Salto`, `bV7PortalPedido`, `bV7Libre`, `bV7Cmd`, `V7ElegidoAt`). CDO escrito y releído. Sonda OK. 5 grafos nuevos (`V7Veil`, `V7Final`, `V7Salida`, `V7Cmd`, `V7Flow`). Compila sin errores.
  2. `-ObraShare=N` (pedido de QA, aprobado por el director): `V7Cmd` lo lee una vez y escribe `DebugShare`, con el log `OBRA V7: SHARE elegido = N`. El primer intento falló (`ParseParamValue` en un `if` conecta su `OutValue` y no el bool) → `not IsEmpty(OutValue)`. Mientras tanto quedó escrito el `V7Flow` sin esa llamada, que después se vació y se reescribió con ella.
  3. **La cirugía:** `TickAll` pasó de **76 a 77 nodos** (+1, islas huérfanas intactas). Un solo candidato: el `FinalFlow` que sigue a `FinalRing`. `Dt` sale de la misma fuente que el `Dt` de `RunObra`. Compiló y se guardó (`out/tk11_tickall_despues.dsl.txt`).
  4. **REV T11-a:** en la INSTANCIA `BP_ObraV7_SC_C_0` del persistente, `PartituraV7` = `DA_PartituraV7`, `BlancoV7` = 1 / 0,92 / 0,82 y `V7ElegidoAt` = −1. No hubo que corregir nada; `AmbVolumes` sigue en 0,38.
  5. `ShareChoose` → `ShareGo 7` (leído): la condición `ShareSt ≥ 7` de `V7Salida` es correcta.
  6. **REV RT10-a/b, en la hija:** `V7EnterExit` paso 0 quedó vacío, y `V7HallTick` es el único que escribe la compuerta. Si dispara el cortafuegos, el log dice exactamente `HALL V7: salida por cortafuegos`. Ese texto está en el binario guardado. Grafos vaciados (62 y 30 nodos borrados) y reescritos; la hija se volvió a guardar.
  7. **Humo V7 `--speed 4`: OK** (`VR_Test/Saved/Smoke/smoke_v7_20261123-051739.json`). 0 errores de Blueprint, 0 `Accessed None`, V1-V5 OK (**V5: 0 líneas de cortafuegos**). En el log: `OBRA V7: final directo …`, `HALL V7: se arma el portal del final`, y la salida final sale por `bV7SalidaLibre` en 1,5 s (paso 0 → 1), no por el cortafuegos.
- **No hecho:** la prueba de las dos ramas de SHARE (`--share 0/1`), que corre QA fuera del turno. La prueba de cabeza y las capturas del blanco (QA, V7-107).
- **Paquetes que quedan sucios:** `BP_HallDirector_SC` y `BP_HallLights_SC`, de la lectura de TK-08: **NO guardarlos**. `BP_ObraV7_SC` y `BP_HallDirectorV7_SC` están guardados, con `is_dirty` false.
- **Banderas de prueba en normal:** sí (`DebugShare` −1 en la instancia; solo cambia con `-ObraShare`).
- **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido.
- **Trackers:** `BP_ObraV7_SC.md` (sección V7Flow) y `BP_HallDirectorV7_SC.md` (trampa 7: compuerta y cortafuegos).
- **Para QA:** humo con `--share 0` y `--share 1`. En los dos tiene que aparecer `OBRA V7: SHARE elegido = N`, `se arma el portal del final` y `HallExit terminado`, con 0 `HALL V7: salida por cortafuegos`. En SHARE la salida espera a que el alma se apague (`ShFade`, unos 7 s).
