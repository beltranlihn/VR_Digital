# TK-64a · ART · importar Hall4 y Portal3 (14:45–15:10)

- Nivel abierto `Test_V7Mind`: sin cambiar ni tocar (`is_dirty` False al final). PIE: False en cada script.
- Scripts: `ObraV7/src/art/imp_Hall4/`, `imp_Portal3/` (preparar_paquete.py; los FBX ya venían en cm, UnitScaleFactor 1). Uno por asset, idempotentes, defaults del FBX restaurados.
- Import Normals (SM) / Normals and Tangents (SK, como Hall3/Portal2), sin colisión, sin physics asset, sin materiales (solo los nombres de slot).
- Recompute Tangents apagado en las 8 SM (botón Apply Changes de Build Settings, por SlateInspector). En los SK no se tocó.
- Full Precision UVs: lo pone QA.

| Asset | Tamaño (cm) | Triángulos UE (LEEME) | Vértices UE (RT off) | Animación |
|---|---|---|---|---|
| SM_Hall4_Sala_SC | 1870 × 1905 × 687 | 60.274 (60.274) | 38.671 | |
| SM_Hall4_Exterior_SC | 1882 × 1882 × 693 | **13.885** (14.692) | 7.475 | |
| SM_Hall4_Entrada_SC | 1124 × 90 × 325 | 17.222 (17.222) | 12.137 | |
| SM_Hall4_SueloLuz_SC | 2600 × 1950 × 0 | 6.962 (6.962) | 3.600 | |
| SM_Hall4_Hoja_SC | 302 × 0 × 302 | 1.152 (1.152) | 641 | |
| SM_Hall4_Haz_SC | 378 × 378 × 687 | 1.536 (1.536) | 873 | |
| SM_Hall4_Base_SC | 250 × 250 × 22 | **21.838** (22.414) | 12.526 | |
| SK_Hall4_Base_SC | 250 × 250 × 22 | (22.414) | — | 3 huesos + raíz del rig |
| A_Hall4_Base_Bucle_SC | | | | 24 s, 1440 cuadros |
| A_Hall4_Base_Aparece_SC | | | | 1,4 s, 84 cuadros |
| A_Hall4_Base_Desaparece_SC | | | | 1,4 s, 84 cuadros |
| SK_Portal3_SC | 250 × 153 × 250 | (24.748) | — | 8 huesos + raíz del rig |
| SM_Portal3_SC | 250 × 153 × 250 | **24.492** (24.748) | 14.870 | |
| A_Portal3_Armado_SC | | | | 2,2 s, 132 cuadros |
| A_Portal3_Desarmado_SC | | | | 1,767 s, 106 cuadros |

- ⚠ Tres SM llegan con menos triángulos que el LEEME: el build de UE quita triángulos degenerados (probablemente de las cintas finas de las juntas). Lo revisa Mesh 3D si se ve alguna junta cortada.
