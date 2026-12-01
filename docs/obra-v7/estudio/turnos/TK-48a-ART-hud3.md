# TK-48a · ART · importar el HUD3 a ObraV7/Modelos/HUD3 (turno 22:47-23:02)

## Plan
- Paquete `ParaImportar/HUD3` (en metros, UnitScaleFactor 100) → copia en cm en `VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/HUD3/`, hecha con `reexport_cm.py` desde una copia del `.blend` (`fbx_unidad.py`: todos en cm).
- Se compararon original y copia, reimportados en un Blender limpio: caja, UV, formas y tomas iguales.
- Import por MCP con el script de MEC (`tk44_importar.py`) adaptado: `ObraV7/src/art/tk48a_importar.py`, más las llamadas sueltas de este acta.
  - Los valores por defecto del FBX (morphs, umbral 0,0001, Import Normals and Tangents) se ponen y se **restauran**.
  - Cada script es idempotente: si el asset existe, no se toca.
- Assets que crea (todos en `/Game/SoulCharger/ObraV7/Modelos/HUD3/`): SK_HUD3_SC (+ _Skeleton), SK_Contenedor3_SC (+ _Skeleton), SM_HUD3_SC, SM_Contenedor3_SC, A_HUD3_Armado_SC, A_HUD3_Desarmado_SC, A_Contenedor3_Armado_SC, A_Contenedor3_Desarmado_SC.
- No modifica nada fuera de esa carpeta. No coloca actores. Nivel abierto: Test_V7Objetos, sin tocar.

## Acta (22:51)
- **Importados y guardados los 10 assets**, sin duplicados (la lista de la carpeta tiene 10).
- Valores por defecto del FBX restaurados y leídos de vuelta: bImportMorphTargets false · morphThresholdPosition 0,015 · FBXNIM_ComputeNormals.
- **SK_HUD3_SC:** caja 25,6 × 6,83 × 3,20 cm ✓ (extent 12,8 / 3,413 / 1,601) · 20 huesos · slots 0 `M_HUD3_SC` (cuerpo), 1 `M_HUD3Lamina_SC` (lámina) ✓ · sin Physics Asset.
  - **30 morphs, no 40.** Los 10 que faltan (`lamina_30..39`) tienen desplazamiento **0,0000 cm** en el FBX: el armado de la lámina ya terminó. UE los descarta y no se pierde nada (es el mismo caso que el panel, `armado_19..21`).
- **Tomas:** A_HUD3_Armado_SC 1,200 s (72 cuadros) ✓ · A_HUD3_Desarmado_SC 0,967 s (58) ✓ · A_Contenedor3_* iguales.
- **SM_HUD3_SC:** 39.714 tris, caja 25,6 × 6,83 × 3,20 cm, 2 slots. **SM_Contenedor3_SC:** 20.442 tris.
  - `remove_collisions` en las dos SM (sin colisión).
- ⚠ **El contenedor NO está centrado en su origen.** SK_Contenedor3 y SM_Contenedor3 tienen el centro en **Y = +15 cm** (UE). Viene del paquete: en `HUD3_Quest.blend` el rig y la SM del contenedor están en y = −0,15 m (puestos al lado del HUD para la vista previa). El LEEME dice "el origen del contenedor suelto es su centro".
  - No se colocó, así que hoy no afecta.
  - Arreglo: al colocarlo, compensar −15 cm en Y del componente; o lo reexporta ART centrado y se reimporta (pedirlo).
- Full Precision UVs: no tocado (lo hace QA en TK-48b).
- Devuelto: PIE detenido (no se arrancó) · nivel Test_V7Objetos (sin cambios) · guardado con rutas explícitas de la carpeta HUD3 · sin paquetes sucios de este turno.
