# TK-08 · INT · lectura de grafos vivos para V7-106/207 (solo lectura)

## Plan
- **Objetivo:** confirmar en los grafos VIVOS las 8 verificaciones de `docs/obra-v7/DISENO-FLUJO-V7.md` §8 antes de escribir la hija del Hall y `V7Flow`. No se construye nada.
- **Tareas del tablero:** V7-014 (cierre del diseño).
- **Riesgo:** B (solo lectura). No se crea ni se modifica ningún asset.
- **Revisión previa de REV:** APROBADO (notas/REV.md, "Revisión V7-014", 03:29), con F-1/F-2/F-3 sumadas abajo. Entra después de QA (TK-03).
- **Assets que se CREAN:** ninguno. **Que se MODIFICAN:** ninguno. `read_graph_dsl` deja sucios `BP_HallDirector_SC` (original: **no se guarda**) y `BP_ObraV7_SC` (no se guarda; no cambia).
- **Nivel abierto que necesito:** el que haya (no se carga ninguno). Si está sucio por otro, no importa: no se carga ni se guarda nada.
- **Qué se lee** (cada grafo a `VR_Test/Saved/ClaudeScripts/ObraV7/out/tk08_<BP>_<grafo>.dsl` con `write_file`, nada al contexto):
  - `BP_HallDirector_SC`: `HallEnterIntro`, `HallEnterReturn`, `HallEnterExit`, `HallDoor`, `HallTickDoors`, `HallTickWalk`, `HallTickTouch` (solo la rama del timbre), `EventGraph`, y `list_graphs`.
  - `BP_HallLights_SC`: `PushMPC`.
  - `BP_ObraV7_SC`: `ShareAnswer`, `SharePickStep`, `ShareWalkCheck` (si existe), `ShareSwim`, `FlowConst`, `EnterStage`, `RunObra`, `HallExitEarly`, `HallCutWalk`, y `list_graphs`.
  - `BP_HallDirector_SC` además: `HallSpawnBell`, `HallTickLead` (para la fuente propia, F-1).
  - **F-2:** `FadeSeconds` (y `AutoOnDelay`, `bStartDark`, `Shaft`) de `BP_HallLights_SC_C_0` en `V7_Hall` y en `Test_Hall`.
  - **F-3:** todas las variables de `BP_HallDirector_SC_C_0` de `V7_Hall` contra el CDO del padre (a `tk08_halldir_vals.json`); los transforms de `DefaultSceneRoot` y de las 7 flechas `Stop*` (instancia y plantilla); y un barrido de las propiedades de los 57 actores de `V7_Hall` y los 64 del persistente buscando `BP_HallDirector_SC_C_0` (devuelve solo la lista de quién lo referencia).
  - **F-1:** `Hall/dsl_v2/` se compara contra la lectura viva sin editor, después del turno.
  - (V5 lo resolvió REV con la cosecha: no se lee.)
  - (V7 ya resuelto sin editor: `final_fish_door/away` están en el persistente `L_SoulCharger_V7`.)
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk08/leer.py` (try/except BaseException; solo `read_graph_dsl`, `list_graphs` y `write_file`).
- **Duración estimada:** 15 min (el barrido de referencias es lo más largo, dentro de un solo script).
- **Cómo se verifica:** los archivos existen y no están vacíos. `IsPIERunning` false antes. Al final, `is_dirty` de los dos BPs (esperado true por la lectura) y ningún `save_assets`. En el acta: `BP_HallDirector_SC` y `BP_ObraV7_SC` quedan sucios y **no se guardan**; si el editor se cae, "Restore" → Skip.
- **Punto seguro de corte:** cualquiera (no escribe).

## Acta (devuelto 03:54)
- **Al empezar (03:45):** `Test_QuestCtrl`, PIE no, 0 sucios.
- **Hecho:** 20 grafos vivos volcados a `VR_Test/Saved/ClaudeScripts/ObraV7/out/tk08_<bp>_<grafo>.dsl.txt` (`write_file` no acepta `.dsl`; el primer intento falló solo en esas escrituras). `list_graphs` de los 3 BPs. Valores y referencias en `tk08_resumen.json` y `tk08_halldir_vals.json`. Nada creado ni guardado.
- **Resultados:**
  - V3: `ShareWalkCheck` **existe**: en SHARE llama `HallExit` a 1,2 s con `LeadActor` None (`ExitEarly`). Nadie espera `DoorW ≥ 0,99` (grep de los 20 grafos: 0). La compuerta `bV7SalidaLibre` del diseño §5.3 cubre los dos caminos.
  - V2: el `HallDoor` vivo suena solo al abrir (`Open > 0,5`): Oeste en el punto medio de `StopDoor`-`StopInside`, Este al 55 % de `StopReturn`→`StopCard`. `HallTickDoors` vivo escribe `DoorColor` en `Mode` 1 (cálido → frío en el paso 25).
  - V4: `PushMPC` escribe `MPC_Hall_SC.HallLight` y `FrameLight` (ruta `/Game/SoulCharger/Hall/Materials/MPC_Hall_SC`).
  - V6: la elección es `ShareChoose(0|1)`, llamada desde `SharePickStep` (láser, `DebugShare` o cortafuegos `ShareFW`). `CreditsStep` no existe en el V7 (nombre de otra cosa).
  - V9 (F-2): `FadeSeconds` = **3** en `V7_Hall` y en `Test_Hall` (`AutoOnDelay` −1, `bStartDark` true, `Shaft` = `BP_LightShaft_SC_C_0`).
  - V10 (F-3): la instancia del Hall tiene overrides en dos flechas: **`StopInside` x −450,53** (CDO −300) y **`StopCard` x 396,45** (CDO 300); el resto igual al CDO. **Nadie** de los 57 actores de `V7_Hall` ni de los 64 del persistente guarda una referencia a `BP_HallDirector_SC_C_0` (todos lo buscan en runtime por clase).
  - V11 (F-1): `Hall/dsl_v2/HallEnterIntro.dsl` difiere de lo vivo. Además, el read vivo pierde literales: p. ej. `(CallFunction|HallTiles 5)` en `HallEnterExit`, donde la fuente tiene `:V 0.0`. Confirma la trampa 7: la fuente propia se escribe a mano.
  - 🔴 Trampa nueva: el read del director V7 muestra sus llamadas a sí mismo como `Class|BPObraSC|...` (sin "V7"). En el PoC, `Class|BPPocPadreV7SC|...` "no existía". En los grafos V7 se escribe `CallFunction|X` para las llamadas a self, nunca `Class|BPObraSC|X`, que podría resolver al `BP_Obra_SC` original.
- **Paquetes que quedan sucios y por qué:** `BP_HallDirector_SC`, `BP_HallLights_SC` y `BP_ObraV7_SC`, solo por leerlos. **No se guardan.** Si el editor se cae: "Restore" → Skip.
- **Nivel al devolver:** `Test_QuestCtrl`, PIE detenido.
- **Lo que necesita el siguiente:** nada. Para TK-09: las fuentes propias en `ObraV7/src/tk09/`.
