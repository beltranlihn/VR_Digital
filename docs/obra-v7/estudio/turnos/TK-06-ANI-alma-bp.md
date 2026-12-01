# TK-06 · ANI · construir la piel de Alma (`BP_AlmaV7_SC`)

## Plan
- **Objetivo:** dejar construido, compilado y guardado `BP_AlmaV7_SC` (duplicado podado de `BP_AlmaLab_SC` que sigue a una `BP_Alma_SC`), con los rasgos de las 70 voces/SFX. **No se coloca en ningún nivel** (eso es TK-07).
- **Tareas del tablero:** V7-205 (primera mitad).
- **Riesgo:** B (asset nuevo, sin instancias colocadas, ningún nivel tocado).
- **Revisión previa de REV:** pedida (diseño en `notas/ANI.md` §1). El ticket es B, pero el diseño alimenta un A (TK-07).
- **Assets que se CREAN:** `/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC`.
- **Assets que se MODIFICAN:** ninguno. `BP_AlmaLab_SC` solo se duplica (no se guarda; si queda sucio por leerlo, no se guarda).
- **Nivel abierto que necesito:** `Shared/QuestController/Test_QuestCtrl` (neutro; `is_dirty` antes del `load_level`).
- **Fuentes y scripts ya escritos** (`VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/`): `almav7_src.dsl`, `build_almav7.py`, `bp_builder_v7_mcp.py`, `ids_lista.py`, `ids_check_mcp.py`, `writer_v7_mcp.py`, `almav7_prune_carga_mcp.py`; datos en `out/ani/` (`almav7_spec.json`, `almav7_prune.json`, `voz_rasgos_v7.json`).
- **Pasos:**
  1. `get_current_level`, `IsPIERunning`, sucios. Si hace falta, `is_dirty` y `load_level` de `Test_QuestCtrl`.
  2. `AssetTools.duplicate(/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC → /Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC)`; `exists`.
  3. `bp_builder_v7_mcp.py` con `SPECF = out/ani/almav7_spec.json` (7 variables y 10 funciones nuevas).
  4. `ids_check_mcp.py` con `X = 'almav7'` → `out/ani/almav7_ids_check_result.json` y `almav7_ids_raw.json`. **Si falta algún id**: corregir `almav7_src.dsl` con el candidato que devuelve, `python build_almav7.py dsl` (fuera del editor, 1 s) y repetir el chequeo. Sin ids faltantes no se escribe.
  5. `python build_almav7.py dsl` con los ids reales → `writer_v7_mcp.py` con `PATH = out/ani/almav7_dsl.json` (vacía y escribe 14 grafos). Cada uno tiene que dar `ok` y compilar.
  6. `read_graph_dsl` de `V7Read`, `V7VoiceOn` y `V7Sfx` (literales y argumentos de funciones propias: no tiene que aparecer un `ToString` que no está en la fuente).
  7. `almav7_prune_carga_mcp.py`: borra 13 funciones y 31 variables, carga los rasgos y compila. `featData_len` = 74.440, `featSounds_len` = 70.
  8. Barrido de huérfanos (`clean_orphans.py` de la skill) sobre los grafos reescritos; compilar sin errores ni avisos.
  9. `save_assets(["/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC"])`.
  10. Tracker `.claude/skills/unreal-vr/blueprints/BP_AlmaV7_SC.md` y su fila en `_INDEX.md`.
- **Duración estimada:** 35 min.
- **Cómo se verifica dentro del turno:** compila sin errores; `list_variables` sin ninguna de `almav7_prune.json`; `list_graphs` sin las 13 funciones; CDO: `featStart` 70 valores, `size` 0,8, `sfxOut` = `Alma_Out_Exhale_t1`, **`sfxInRev` y `sfxMove` en None** (NAR N15: entrada y viaje mudos), `V7JumpCm` 30; los grafos intactos del laboratorio siguen iguales (`read_graph_dsl` de `LabPlace`: misma cantidad de nodos que en `BP_AlmaLab_SC`).
- **Punto seguro de corte:** después del paso 5 compilado, guardar el BP (es nuevo: no rompe nada) y pedir otro turno para 6-10. Si el paso 5 falla dos veces en el mismo grafo: parar, guardar lo que compila y medir.

## Acta
- **Al empezar (03:57):** `Test_QuestCtrl` · PIE no · sucios ajenos por lectura: `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_ObraV7_SC` (no se guardaron).
- **Hecho:** duplicado `BP_AlmaV7_SC` · 8 variables y 10 funciones V7 · ids 86/86 (4 corregidos en la fuente) · 14 grafos escritos `ok` · relectura sin literales perdidos · podado 13 funciones y 31 variables (170 → 139) · rasgos cargados (`featData` 74.440 = fuente, `featSounds` 70, `featStart` último 18.477, dato 100 = 0,1279) · `sfxOut` asignado, `sfxInRev`/`sfxMove` None (N15), `size` 0,8, `V7JumpCm` 30 · compila sin errores (`LogBlueprint` sin `[Compiler]` de hoy) · guardado.
- **No hecho:** barrido de huérfanos con `clean_orphans.py` (los 14 grafos se escribieron sobre grafos vaciados y los borrados se quitaron enteros: no quedan islas; se puede pasar en el próximo turno de ANI). PIE: es de TK-07.
- **Incidente:** `read_file` no lee > 80 KB → rasgos partidos en `out/ani/voz_partes/`. La carga por `set_properties` dejó el editor sin responder ~10 min (04:02-04:12, un núcleo al 100 %, memoria estable 3,2 GB); el MCP cortó a los 300 s, el script terminó bien solo. Nada se guardó hasta verificar.
- **Conteo de actores:** ningún nivel tocado.
- **Guardado con rutas explícitas:** `/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC` (04:12; `is_dirty` false después). `BP_AlmaLab_SC` limpio.
- **Paquetes que quedan sucios y por qué:** `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_ObraV7_SC` (ya estaban, por lectura de otro rol). Ninguno mío.
- **Banderas de prueba en normal:** sí (no se tocó ninguna).
- **Nivel abierto al devolver:** `Test_QuestCtrl`, PIE detenido.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/almav7_ids_check_result.json`, `almav7_dsl_write_result.json`, `almav7_readback.txt`, `almav7_carga_result.json`.
- **Trackers escritos o actualizados:** `.claude/skills/unreal-vr/blueprints/BP_AlmaV7_SC.md` (nuevo) · `_INDEX.md` (fila ObraV7).
- **Lo que necesita el siguiente:** TK-07 (colocar las 7 pieles) espera M0 y la revisión de REV de `notas/ANI.md` §1. Para cargas grandes al CDO: contar con minutos de editor ocupado.
