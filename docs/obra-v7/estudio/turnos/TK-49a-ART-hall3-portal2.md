# TK-49a · ART · importar Hall3 + Portal2 (turno 00:05-00:22)

- Preparado sin editor con `ObraV7/src/art/preparar_paquete.py` (los dos en cm, UnitScaleFactor 1). En Blender: Sala 1500 × 1535 × 760, la hoja centrada en su origen y el portal 250 × 90 × 250 (antes de la actualización).
- Import: un `execute_tool_script` por asset, idempotentes. Sin lightmap UV, sin colisión (`bAutoGenerateCollision` ✗ + `remove_collisions`). Valores por defecto del FBX restaurados y leídos de vuelta (SM: LightmapUVs ✓ · AutoCollision ✓ · Combine ✗ · ImportNormals; SK: morphs ✗ · 0,015 · ComputeNormals).
- **Hall3** → `/Game/SoulCharger/ObraV7/Modelos/Hall3/`: 7 SM (Sala, Base, Entrada, Exterior, Haz, Hoja, SueloLuz), sin duplicados, guardados.
  - Sala: X −750..750 · Y −750..785 · Z 0..760 = **1500 × 1535 × 760 cm** ✓.
  - Hoja: **centrada en su origen** (±146 en X y Z, 0 en Y) ✓. Base 250 × 233 × 26.
- **Portal2** (del paquete ACTUALIZADO, cuenco hondo) → `/Game/SoulCharger/ObraV7/Modelos/Portal2/`:
  - SK_Portal2_SC: **250,3 × 153 × 250,3 cm** ✓ (control nuevo). 9 huesos en UE = los 8 del FBX + el nodo del rig, que UE agrega como raíz (igual que en HUD3: 19 → 20). Sin Physics Asset.
  - A_Portal2_Armado_SC 2,200 s (132 cuadros) ✓ · A_Portal2_Desarmado_SC 1,767 s (106) ✓, renombradas.
  - SM_Portal2_SC: misma caja; 24.492 triángulos en UE (el LEEME dice 24.748 en el FBX: UE quita las caras degeneradas).
- No se tocaron Test_V7Objetos (abierto, sin cambios), Hall2 ni Portal (V7). PIE no se arrancó. Full Precision UVs: para QA.
