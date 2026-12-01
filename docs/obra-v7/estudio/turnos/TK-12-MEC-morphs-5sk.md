# TK-12 · MEC · morphs y normales de los 5 SK referenciados (contenedor, HUD2, paleta, sensor, mando R)

## Plan
- **Objetivo:** reimportar `SK_Contenedor_SC` (45 morphs), `SK_HUD2_SC` (45), `SK_PaletteTerr4_SC` (14), `SK_Sensor4_SC` y `SK_Mando2_R_SC` (sin morphs: solo por las normales y tangentes del FBX) en sus mismas rutas, con su esqueleto, sus tomas y los materiales de MAT. Lo bloqueaban los actores de muestra de MAT en `Test_V7Modelos` (acta de TK-09).
- **Autorización:** del director (04:40) para **quitar y volver a colocar** los 6 actores de muestra que MAT puso esta noche en `Test_V7Modelos` (nivel de prueba V7, no de Beltrán).
- **Tareas:** V7-101 (cierre); habilita V7-302 (P1) de contenedor, HUD2 y paleta.
- **Riesgo:** B (nivel de prueba V7 y assets de `ObraV7/Modelos/`).
- **Cuándo:** después de TK-10 y TK-11 de INT.
- **Assets que se MODIFICAN:** `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (6 actores: quitar y reponer). Se **rehacen** (borrar + importar): los 5 SK, sus `_Skeleton` y sus tomas (`A_Contenedor_*`, `A_HUD2_*`, `A_PaletteTerr4_*`, `A_Sensor4_*`, `A_Mando2_{Armado,Desarmado,Gatillo}_SC`; **no** las `A_Mando2_L_*`).
- **Nivel abierto:** `Test_V7Modelos` (con `is_dirty` del nivel actual antes del `load_level`). Al devolver: `Test_QuestCtrl`.
- **Scripts:** `ObraV7/src/mec/muestras_tk12.py` (modos `leer` / `quitar` / `reponer`) · `ObraV7/src/mec/morphs_tk09.py` (un SK por corrida, con `BORRAR`; lee y repone los materiales).
- **Duración:** 25 min. **Corte seguro:** después de `leer` (no cambió nada) o después de `reponer` + guardado de cada SK.

### Pasos
1. Copia del ini del editor a `out/EditorPerProjectUserSettings_antes_TK12.ini` (nota 1 de REV en TK-09).
2. Conexión, `IsPIERunning`, `is_dirty` de `Test_QuestCtrl` → `load_level(Test_V7Modelos)`. Conteo de actores (esperado 19).
3. Una llamada directa para confirmar el nombre de la propiedad de malla del `SkeletalMeshComponent` (`SkeletalMeshAsset` en 5.x) en uno de los actores; si es otro, se corrige `SKMESH_PROP`.
4. `muestras_tk12.py` en modo **leer** → `out/tk12_muestras.json`: clase, etiqueta, transform de mundo, padre y, por componente, malla y `OverrideMaterials`. Se revisa que sean los 6 de MAT (no más).
5. Defaults del FBX como en TK-09: `bImportMorphTargets` true, `NormalImportMethod` `FBXNIM_ImportNormalsAndTangents`, `MorphThresholdPosition` 0,0001 en los dos objetos por defecto; releer.
6. Modo **quitar** → canario 19 → 13. Guardar `Test_V7Modelos` **solo después** de reponer (paso 8).
7. `morphs_tk09.py` con `BORRAR = True` para `ContenedorHUD`, `ContenedorHUD2`, `PaletaDibujo`, `SensorBio`, `MandoR` (de a uno). Cada corrida: `get_referencers` vacío fuera de su carpeta → borrar → importar → renombrar tomas → reponer materiales → verificar morphs **por nombre**, caja, tomas y materiales iguales.
8. Modo **reponer** → canario 13 → 19; transform, etiqueta y materiales releídos e iguales al json. Si alguno tenía padre (las ondas colgadas del sensor), volver a colgarlo con `set_parent_component`.
9. Restaurar los defaults del FBX (false · 0,015 · `FBXNIM_ComputeNormals`) y releer.
10. Guardar con rutas explícitas: los 5 SK con sus esqueletos y tomas + `Test_V7Modelos`. `diff` del ini contra la copia (`bAutoStartServer=True` igual). Log: sin `Undo Execute tool script` ni `FBXImport: Error`.
11. Volver a `Test_QuestCtrl` (`is_dirty` de `Test_V7Modelos` en false antes).

### Criterios
- Contenedor y HUD2: 45 morphs con los nombres `cuerpo_0..19` + `gota0_0..gota4_4`. Paleta: 14 (`plano_terrC`, `plano_terrB`, `plano_borr`, `plano_canal`, `plano_enc0..8`, `plano_rampa`). Si falta alguno, se anota cuál (como en el panel) y se pasa a ART.
- Cajas = las de TK-02b. Tomas: 1,6 / 1,2 s (contenedor, HUD2), 1,5 / 1,2 s (paleta, sensor), 1,5 / 1,2 / 0,2 s (mando R).
- Materiales de cada slot = los del acta de TK-04 (los lee el script antes de borrar).
- `Test_V7Modelos` con los mismos 6 actores, en el mismo lugar y con los mismos materiales; 19 actores en total.

## Acta (06:12)
- **Al empezar:** `Test_QuestCtrl` (no sucio) · PIE detenido · sucios ajenos por lectura de INT: `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_HallTitle_SC`, `BP_HallGlow_SC`, `BP_HallAmbience_SC` (no tocados ni guardados). Ini copiado (`out/EditorPerProjectUserSettings_antes_TK12.ini`).
- **Muestras** (`out/tk12_muestras.json`): `V7M_Sensor`, `V7M_Mando`, `V7M_Contenedor`, `V7M_HUD2`, `V7M_Paleta` (`SkeletalMeshActor_0..4`) y `V7M_SensorOndas` (`StaticMeshActor_0`). Sin padres, `OverrideMaterials` vacíos (los materiales de MAT están en el asset). Propiedad de malla confirmada: `SkeletalMeshAsset`.
- **Quité solo los 5 `SkeletalMeshActor`** (19 → 14). Las ondas usan una malla estática que no se rehacía: quedaron en su lugar.
- 🔸 **Desvío del plan, con motivo:** `get_referencers` sigue el nivel **guardado**, así que después de quitar los actores seguía viendo la referencia. Guardé `Test_V7Modelos` en el estado intermedio (14 actores) antes de borrar los SK, para no disparar el cuadro modal de "assets en uso". El estado de antes estaba en el json y se repuso en el mismo turno.
- **Reimportados** con los defaults del FBX en morphs sí · umbral 0,0001 · `FBXNIM_ImportNormalsAndTangents` (`out/tk12_reimport.json`):
  | SK | Morphs (por nombre) | Caja (cm) | Tomas (s) | Materiales de MAT |
  |---|---|---|---|---|
  | `SK_Contenedor_SC` | **45 / 45**, sin faltantes ni sobrantes | 6,8 × 6,8 × 3,2 ✓ | 1,6 / 1,2 ✓ | 2 slots, iguales ✓ |
  | `SK_HUD2_SC` | **45 / 45** ✓ | 25,6 × 6,8 × 3,3 ✓ | 1,6 / 1,2 ✓ | 3 slots, iguales ✓ |
  | `SK_PaletteTerr4_SC` | **14 / 14** ✓ | 35,1 × 31,2 × 5,4 ✓ | 1,5 / 1,2 ✓ | 1 slot, igual ✓ |
  | `SK_Sensor4_SC` | — (normales) | 11,6 × 9,3 × 4,4 ✓ | 1,5 / 1,2 ✓ | igual ✓ |
  | `SK_Mando2_R_SC` | — (normales) | 6,7 × 13,7 × 8,9 ✓ | 1,5 / 1,2 / 0,2 ✓ | igual ✓ |
  Las tomas `A_Mando2_L_*` no se tocaron.
- **Repuestos** los 5 actores (14 → 19): misma transform de mundo (comparada campo a campo), misma etiqueta, misma malla y hasta el mismo nombre de actor.
- **Defaults del FBX restaurados** (false · 0,015 · `FBXNIM_ComputeNormals`, leído).
- **Ini:** solo cambió la lista de niveles recientes (`MRUItem1..3`) por el `load_level`: es del editor, no de la importación, y no se restaura. `bAutoStartServer=True` (línea 880) igual.
- **Log:** sin `Undo Execute tool script`, sin `FBXImport: Error`.
- **Guardado con rutas explícitas:** 22 (5 SK + 5 esqueletos + 11 tomas + `Test_V7Modelos`). `Test_V7Modelos` no quedó sucio.
- **Paquetes que quedan sucios:** ninguno mío; los 5 de INT siguen como estaban.
- **Nivel abierto al devolver:** `Test_QuestCtrl`. PIE detenido.
- **Sin probar:** que las tomas muevan los morphs (falta un actor animado: ANI en V7-302). `SK_PanelInstr_SC` sigue con 19 de 22 (pregunta a ART en `notas/MEC.md`, Traspasos).
