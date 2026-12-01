# TK-53a · ART · importar la ameba para Quest (turno 03:12-03:25)

- Los 3 FBX de `ParaImportar/MindClaro/AmebaQuest` venían en METROS (UnitScaleFactor 100). Los pasé a cm con `fbx_a_cm.py` a `ObraV7/import_cm/MindClaro/AmebaQuest/`; al compararlos con el original, los UV (texeles enteros) dieron idénticos (diferencia 0).
- Un `execute_tool_script` por asset, idempotentes, sin PIE. Nivel abierto Test_V7Mind, sin tocar. Sin colisión, sin lightmap UV, Import Normals, sin materiales. Valores por defecto del FBX restaurados. Bounds del asset +50 cm (el LEEME pide además Bounds Scale ~4 en el actor). Guardado por ruta, solo lo nuevo.
- `/Game/SoulCharger/ObraV7/Modelos/MindClaro/`:
  - SM_AmebaQLite_SC: 60 × 60 × 60 cm · 16.056 tris.
  - SM_AmebaQ_SC: 60 × 60 × 60 cm · 54.816 tris.
  - SM_AmebaQMotes_SC: 60 × 61,9 × 61,9 cm · 4.000 tris · 8.000 vértices.
  - T_AmebaAttr_SC y T_AmebaAttrLite_SC: 256 × 128, **TC_HDR_F32 (HDR High Precision, RGBA32F)**, sRGB off, NoMipmaps, Nearest, TEXTUREGROUP_UI (leídos de vuelta).
- ⚠ **Vértices partidos en UE:** SM_AmebaQ_SC tiene 63.983 vértices de render (el FBX trae 27.544) y SM_AmebaQLite_SC 18.570 (el FBX, 8.136).
  - En Blender no hay ninguna esquina con normales ni UV distintos (27.544 únicos en el original y en la copia en cm).
  - Causa probable: con Import Normals, UE calcula las tangentes (MikkTSpace) desde UV0, y UV0 son texeles enteros que saltan de un vértice a otro: cada esquina recibe otra tangente y UE la parte.
  - Las copias llevan el mismo UV0, así que el horneado no se rompe. Pero el WPO (con lectura de textura) corre ~2,3 veces más vértices que lo medido en el LEEME §10.4.
  - Arreglo propuesto: reexportar con tangentes calculadas desde un UV auxiliar suave (planar, en la última capa) e importar con Import Normals and Tangents. Otra vía es que QA, en las Build Settings (TK-53b), apague Recompute Tangents y mida.

- **Cierre (03:20):** QA apagó Recompute Tangents en TK-53b → SM_AmebaQ_SC 27.544 y SM_AmebaQLite_SC 8.136 vértices. No hay reexport.
