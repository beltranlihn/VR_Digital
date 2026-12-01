# TK-02 · MEC · importar los paquetes

## Plan
- **Objetivo:** importar Sensor v4, Mando v2, Paleta terrazas, Contenedor + HUD2 y Hall2 a `ObraV7/Modelos/<Paquete>/` siguiendo cada `LEEME.md`; medir y comparar contra el LEEME; armar `Test_V7Modelos` (negro, sin sistemas).
- **Tareas del tablero:** V7-101.
- **Riesgo:** B (importar y un nivel de prueba). No toca ningún BP ni ningún nivel existente.
- **Revisión previa de REV:** no hace falta (riesgo B).
- **Cuándo:** después de M0 (V7-004), que crea `ObraV7/`.
- **Assets que se CREAN** (todo en `/Game/SoulCharger/ObraV7/Modelos/`):
  - `SensorBio/`: `SK_Sensor4_SC` (+ Skeleton + 2 AnimSequence → `A_Sensor4_Armado_SC`, `A_Sensor4_Desarmado_SC`), `SM_Sensor4_SC`, `SM_Sensor4Waves_SC`, `T_Sensor4_BC/N/M`.
  - `MandoV2/`: `SK_Mando2_R_SC`, `SK_Mando2_L_SC` (+ 3 AnimSequence cada uno → `A_Mando2_{Armado,Desarmado,Gatillo}_SC` y `_L_`), `SM_Mando2_Cuerpo_R/L_SC`, `SM_Mando2_Gatillo_R/L_SC`, `SM_Mando2Perla_SC`, `T_Mando2_BC/N/M`.
  - `PaletaDibujo/`: `SK_PaletteTerr4_SC` (+ 14 morphs + 2 AnimSequence → `A_PaletteTerr4_{Armado,Desarmado}_SC`), las 11 `SM_PaletteTerr4_*_SC`, `T_PaletteTerr4_BC/N/M`.
  - `ContenedorHUD/`: `SK_Contenedor_SC`, `SK_HUD2_SC` (+ morphs + 2 AnimSequence cada uno → `A_Contenedor_*_SC`, `A_HUD2_*_SC`), las 5 `SM_Contenedor_*_Est` y las 6 `SM_HUD2_*_Est`.
  - `Hall2/`: las 11 `SM_Hall2_*_SC` y `T_Hall2_{Base,Boveda,Capsula,Piso}_Luz`.
  - Nivel `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (copia de `Shared/QuestController/Test_QuestCtrl`: sin luces, `BP_XRGameMode`), con una instancia estática de cada objeto.
- **Assets que se MODIFICAN:** ninguno fuera de los creados.
- **Nivel abierto que necesito:** `Test_QuestCtrl` (neutro) para importar; después `Test_V7Modelos`.
- **Fuentes y scripts ya escritos:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/importar_v7101.py` (no pisa nada que exista; resultado a `ObraV7/out/v7101_import.json`).
- **Duración estimada:** 35 min.
- **Pasos:**
  1. Conexión, `IsPIERunning`, paquetes sucios, `is_dirty` del nivel abierto.
  2. Correr el script de importación.
  3. Ajustes que el import por MCP no expone, por `set_properties` sobre cada asset y verificados leyendo de vuelta:
     - mallas estáticas: `Generate Lightmap UVs` ✗ (UV1 es el PieceId) y `Use Full Precision UVs` ✓ en las del contenedor y el HUD;
     - Skeletal Mesh del contenedor y del HUD: `Use Full Precision UVs` ✓ en el LOD 0;
     - texturas: `_BC` sRGB ✓; `_N` compresión Normalmap sin invertir el verde; `_M` sRGB ✗, y en la paleta con compresión que **conserve el alfa**; Hall2 `_Luz` sRGB ✓.
  4. Renombrar las AnimSequence con `AssetTools.move`.
  5. Medir cada malla (`get_bounds`, `get_triangle_count`, `get_morph_target_names`, `get_bone_names`, número de mallas) contra el LEEME. Tabla en `ObraV7/out/v7101_medidas.json` y en el acta.
  6. `Test_V7Modelos`: duplicar el neutro, colocar una instancia de cada objeto, contar actores antes y después, captura de la fila.
  7. Guardar con rutas explícitas solo lo creado.
- **Cómo se verifica dentro del turno:** tamaños (sensor 11,6 × 9,3 × 4,4 cm; mando 6,7 × 10,7 × 8,2 cm sin perla; paleta 35,1 × 31,2 × 5,5 cm; contenedor Ø 6,83 × 3,08; HUD 25,6 × 6,83 × 3,16) y triángulos (sensor 4.500, ondas 1.408; mando 12.246 con todo, cuerpo 10.850, gatillo 898, perla 498; paleta 19.798; contenedor 16.400; HUD 32.632) con ±1 %; morphs: paleta 14 `plano_*`, contenedor y HUD 45; animaciones con su duración (1,5 / 1,2 / 0,2 s; contenedor y HUD 1,6 / 1,2 s); slots de material con el nombre del LEEME; UV1 sin regenerar (canales de UV leídos).
- **Punto seguro de corte:** después de cada paquete importado y guardado. Si falta tiempo, Hall2 primero (de él dependen MAT e INT), después contenedor + HUD, sensor, mando y paleta.

## Acta (03:58)
- **Al empezar:** `Test_QuestCtrl` abierto · PIE detenido · sucios por lectura de INT: `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_ObraV7_SC` (no los toqué ni los guardé).
- **Hecho:**
  - **Hall2 completo**: 11 mallas + 4 texturas en `/Game/SoulCharger/ObraV7/Modelos/Hall2/`. Triángulos y cajas = `piezas.json` (Boveda 32.698 de 32.700). Un slot por malla con el nombre del LEEME. El import agregó un canal de lightmap nuevo (`LightMapCoordinateIndex` 2): **UV0 y UV1 (número de anillo) intactos**. Texturas en sRGB.
  - **Texturas** de sensor, mando y paleta (9): `_BC` sRGB · `_N` Normalmap sin invertir · `_M` sRGB ✗ (`TC_Default`, la paleta conserva el alfa). Leído antes y después.
  - **Nivel** `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (copia del neutro, con sus 4 mandos y la paleta de hoy para comparar). Sin objetos nuevos colocados todavía.
- **No hecho (bloqueado):** las mallas de **sensor, mando, paleta, contenedor/HUD2, portal y panel**. Sus 21 FBX declaran `UnitScaleFactor=100` (geometría en metros); Hall2 declara 1 (cm). El import por MCP no convierte unidades ni deja elegir escala: el sensor entró **100 veces más chico** (caja 0,116 × 0,09 × 0,04), la malla estática con **120 triángulos de 4.500** (vértices fundidos) y las ondas no se crearon (*"all of its polygons are degenerate"*). Lo borré (no estaba guardado). Corrección: ART reexporta con la unidad de Hall2; chequeo sin Unreal: `python VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/fbx_unidad.py` tiene que dar "todos en cm".
- **Hallazgo del import de esqueletales:** el hueso raíz sale como `SK_Sensor4_SC_Rig` (el objeto armature) por encima de `root`, y las AnimSequence se llaman `SK_<Malla>_Anim_SK_<Malla>_Rig_<toma>`: hay que renombrarlas con `AssetTools.move` (previsto). A confirmar con el reimport.
- **Incidente sin daño:** dos `execute_tool_script` devolvieron error a nivel de herramienta (una importación fallida y una consulta a un asset inexistente), aunque cada llamada estaba en `try/except BaseException`: esos errores **no se atrapan**. Log revisado: **ningún `Undo Execute tool script`** en este turno (el último es del 22-11, 23:37). Ningún actor tocado (no se cargó otro nivel).
- **Conteo de actores:** sin cambios (no se cargó ni se tocó ningún nivel; `Test_V7Modelos` es copia de un nivel limpio, `is_dirty` false).
- **Guardado con rutas explícitas:** las 24 de Hall2 y texturas + `Test_V7Modelos`. Verificado en disco.
- **Paquetes que quedan sucios y por qué:** los 3 de INT (por lectura). Ninguno mío.
- **Banderas de prueba en normal:** no se tocó ninguna.
- **Nivel abierto al devolver:** `Test_QuestCtrl`. PIE detenido.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/v7101_medidas.json` · `VR_Test/Saved/Logs/VR_Test.log` (líneas del `FBXImport: Error` de las ondas).
- **Lo que necesita el siguiente:** MAT puede hacer Hall2 (V7-103) ya. Los materiales de objetos (V7-102) pueden empezar sin mallas (las texturas están), pero el lado a lado necesita el reimport. Para el reimport pido un turno corto (~20 min) cuando ART reexporte.
