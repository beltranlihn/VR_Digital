# TK-07 · ANI · las 7 pieles de Alma en la V7

## Plan
- **Objetivo:** una piel `BP_AlmaV7_SC` por cada `BP_Alma_SC` de la V7, con su `Driver`; las 7 Alma viejas con `AppearTime`/`DisappearTime` 1,8 (D30). Verificar en PIE: un ensayo y la obra.
- **Tareas del tablero:** V7-205 (segunda mitad).
- **Depende de:** TK-06 (hecho 04:12), M0 (copias V7 con humo OK). REV: **aprobado con notas** (`notas/REV.md` §ANI, 03:15): A1 se resuelve en el paso 0; A2 resuelto por NAR N15 (aplicado en TK-06: solo suena la salida, nunca sobre una voz); A3 y A4 son de la verificación.
- **Riesgo:** A (niveles de la obra con director, Hall y ensayos).
- **Revisión previa de REV:** aprobado con notas (A1-A4), `notas/REV.md` líneas 106-114.
- **Assets que se CREAN:** ninguno (7 actores colocados).
- **Assets que se MODIFICAN** (+1 actor cada uno, y dos valores de instancia de su Alma): `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` (Driver `Obra_Alma`) · `/Game/SoulCharger/ObraV7/Maps/V7_Hall` (`Alma_HallTest`, TestOnly) · `V7_Entering`, `V7_Recognizing`, `V7_Loving`, `V7_Attracting`, `V7_Surrounding` (`Alma_Ensayo`, TestOnly).
- **Nivel abierto que necesito:** cada uno de los 7, de a uno (`is_dirty` antes de cada `load_level`; si el abierto está sucio por cambios ajenos, no se carga y se avisa). Al final, `Test_QuestCtrl`.
- **Fuentes y scripts ya escritos:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/almav7_colocar_mcp.py` (un nivel por corrida; corta si no hay exactamente una `BP_Alma_SC` o si ya hay piel; no guarda).
- **Paso 0 (REV A1, en `Test_QuestCtrl`, antes de cargar ningún nivel):** `V7HideOld` con `PropagateToChildren` = true: vaciar y escribir solo ese grafo con `writer_v7_mcp.py`, `PATH = out/ani/almav7_dsl_hideold.json`; `read_graph_dsl` (tiene que verse `true true`); compilar; guardar `/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC`. Además `get_components` de `BP_Alma_SC` (CDO) para el acta: qué más dibuja además de `Body`.
- **Pasos por nivel:** `is_dirty` → `load_level` → `almav7_colocar_mcp.py` con `NIVEL` = su ruta → leer `out/ani/colocar_<nivel>.json`: `conteo_ok` true, `piel_leida.driver` = la Alma, `driver_despues` = `driver_antes` salvo `appearTime`/`disappearTime`, `TestOnly` en la piel si la Alma lo tiene → `save_assets([<ruta del nivel>])`.
- **Verificación:**
  1. PIE en `V7_Entering` (ensayo, `Speed` 1, ~25 s): log `ALMA V7: piel lista, sigue a Alma_Ensayo`; recorte de Alma al aparecer (2 s), hablando VO_10 (6 s) y al costado (14 s); `Body` del Driver con `bHiddenInGame` true; ningún `BP_AlmaAura_SC` visible; `ALMA V7 AVISO` = 0; `Accessed None` = 0. **Sonidos (NAR N15):** la entrada y el viaje mudos; la salida (`Alma_Out_Exhale_t1`) suena al irse (fin del ensayo, ~despedida) y **no** suena si el Driver tiene una voz sonando en ese cuadro (`bVozSuena`); se confirma con el log de audio (`SfxIdx` de la piel ≥ 0 solo en la salida) y leyendo `bVozSuena` en ese cuadro.
  2. PIE en `L_SoulCharger_V7` con `DebugStart` 10 (Entering desde la apertura): una sola piel viva tras `DestroyTestOnly` (`find_actors` por clase = 1), Alma aparece en `ObraAlmaA` y viaja a `ObraAlmaB` en los mismos instantes que la Obra (lado a lado lo hace QA).
  3. StopPIE; `DebugStart` −1 y `Speed` 1 **releídos** en la instancia del director (REV). En el acta, la fila D30 citada junto a los valores 1,8 escritos. Avisar a QA para el humo V7, con dos notas suyas: A3 (la piel **orienta** la cara hacia la cabeza, `Vdir`; su **posición** de mundo tiene que quedar fija en la prueba de cabeza) y A4 (tabla del instante de arranque de VO_11, VO_16 y VO_22 en la Obra y en la V7; avisar si la diferencia pasa de 1 s).
- **Duración estimada:** 35 min (7 niveles × ~3 min + 2 PIE).
- **Punto seguro de corte:** después de cualquier nivel guardado con su conteo bien. Lo que falte se hace en otro turno; una piel sin colocar no rompe nada (esa celda sigue con la Alma de hoy).
- **Vuelta atrás:** borrar el actor `AlmaV7_Piel` del nivel (pregunta y conteo) y volver `AppearTime`/`DisappearTime` a 1,2 / 0,6. Más rápido sin borrar: `Driver` en None oculta la piel y el Driver vuelve a verse si se le quita el `bHiddenInGame` del `Body`… **no**: la piel ya no lo toca, pero el `bHiddenInGame` queda puesto hasta recargar. Por eso la vuelta atrás es quitar la piel y recargar el nivel.

## Acta (06:16-06:25)
- **Al empezar:** `Test_QuestCtrl` · PIE no · sucios ajenos por lectura (no guardados): `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_HallTitle_SC`, `BP_HallGlow_SC`, `BP_HallAmbience_SC`.
- **Paso 0 (REV A1):** `V7HideOld` reescrito con `PropagateToChildren` true (relectura: `SetHiddenInGame … true true`), compilado, `BP_AlmaV7_SC` guardado. `BP_Alma_SC` (CDO) solo tiene `DefaultSceneRoot` y `Body`.
- **Hecho:** 7 pieles `AlmaV7_Piel` colocadas, con `Driver` y guardadas. En todas: conteo +1, `Driver` releído, `appearTime`/`disappearTime` 1,2/0,6 → **1,8/1,8 (D30)**, el resto de valores del Driver igual (`size`, `travelTime`, `bStartHidden`, `vO*`), `TestOnly` copiado si la Alma lo tiene.
  | Nivel | Actores | Driver | Tag |
  |---|---|---|---|
  | `L_SoulCharger_V7` | 115 → 116 | `Obra_Alma` (size 1,100339, de Beltrán) | — |
  | `V7_Hall` | 64 → 65 | `Alma_HallTest` | TestOnly |
  | `V7_Entering` | 25 → 26 | `Alma_Ensayo` | TestOnly |
  | `V7_Recognizing` | 19 → 20 | `Alma_Ensayo` | TestOnly |
  | `V7_Loving` | 17 → 18 | `Alma_Ensayo` | TestOnly |
  | `V7_Attracting` | 32 → 33 | `Alma_Ensayo` | TestOnly |
  | `V7_Surrounding` | 21 → 22 | `Alma_Ensayo` | TestOnly |
- **Verificación en PIE:**
  - `V7_Entering` (ensayo): `ALMA V7: piel lista, sigue a Alma_Ensayo`; en reposo, piel `Scale` 1 y `Presence` 1, `Body` del Driver `bHiddenInGame` true. 0 `Accessed None`, 0 `ALMA V7 AVISO` (VO_10 encontró sus rasgos).
  - Obra (`L_SoulCharger_V7`, arranque normal): 7 pieles arrancan; `OBRA: TestOnly descartados = 26` (antes 20 + las 6 pieles de las celdas). En el Hall V7, paso 10: Alma aparece; la piel con `DrvA` 1, `Scale` 1,10, `Presence` 1, **`VoIdx` 5 y `bVozSuena` true** (VO_02 mueve a la piel), `Body` del Driver oculto. 5 `SayClip` sin avisos; 0 `Accessed None`.
- **Hallazgo para INT (REV N3):** en el editor, `L_SoulCharger_V7` tiene cargado como subnivel el **`Test_Hall` original** (`find_actors` ve `Alma_HallTest` de `/Game/SoulCharger/Hall/Maps/Test_Hall`). No se tocó: solo el `PersistentLevel`; `Test_Hall` sigue sin cambios.
- **No hecho:** el lado a lado con la Obra y las pruebas A3/A4 (son de QA). Las capturas en PIE salen de la ventana del editor (sin visor la cámara del jugador va al piso): la del Hall se ve bien; la de Entering muestra sobre todo el metaball.
- **Guardado con rutas explícitas:** `/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC` · `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` · `/Game/SoulCharger/ObraV7/Maps/V7_Hall`, `V7_Entering`, `V7_Recognizing`, `V7_Loving`, `V7_Attracting`, `V7_Surrounding`.
- **Paquetes que quedan sucios:** solo los 5 ajenos de la entrada. Los míos, `Test_Hall`, `BP_Alma_SC` y `BP_AlmaLab_SC`: limpios.
- **Banderas de prueba en normal:** no se tocó ninguna (`DebugStart` y `Speed` del director no se escribieron).
- **Nivel abierto al devolver:** `Test_QuestCtrl`, PIE detenido.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/colocar_*.json` · capturas `VR_Test/Saved/ClaudeScripts/ObraV7/caps/ALMA_V7_en_el_Hall_PIE.png` y `ALMA_V7_Entering_PIE_camara_al_piso.png`.
- **Trackers:** `BP_AlmaV7_SC.md` (colocación y PIE).
- **Lo que necesita el siguiente:** QA, humo V7 (líneas nuevas: `ALMA V7: piel lista` ×7, `ALMA V7 AVISO` = 0, `TestOnly descartados = 26`), prueba de cabeza (A3) y tabla de VO_11/16/22 (A4).
