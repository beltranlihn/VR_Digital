# TK-50a · ART · importar Hang2 (turno 00:34-00:49)

- Origen: `ParaImportar/Hang2` reexportado a las 00:24 (en cm; SK y SM con 4 UV, sin UV0).
- Un `execute_tool_script` por asset, con IsPIERunning comprobado antes de cada import (siempre False). Idempotentes. Sin colisión (`bAutoGenerateCollision` ✗ + `remove_collisions`). Sin lightmap UV. Valores por defecto del FBX restaurados y leídos de vuelta.
- `/Game/SoulCharger/ObraV7/Modelos/Hang2/`: 14 assets, sin duplicados, guardados.
  - SK_Hang2_SC: **52,4 × 52,4 × 13,9 cm** ✓. 13 huesos en UE = los 12 del FBX + la raíz del rig (como en HUD3 y Portal2). Sin Physics Asset.
  - A_Hang2_Armado_SC **1,5 s** (90) ✓ · A_Hang2_Desarmado_SC **1,2 s** (72) ✓, renombradas.
  - SM_Hang2_SC: 52,4 × 52,4 × 13,9, base en Z 0.
  - SM_Hang2_Boton_0..8_SC: **centrados en XY en su origen**; el casquete queda de Z 11,1-14,2 (botón 0) a 6,0-8,7 (botón 8): el origen es el centro de su esfera (comprobado en Blender por ajuste de esfera: centro a ≤ 0,07 cm del origen).
- Nivel abierto Test_V7Objetos, sin tocar. PIE no arrancado. No se tocaron Harp/ ni Test_Attract_ContraluzV4. Full Precision UVs: para QA.
