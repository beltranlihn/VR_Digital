# TK-56 · ART · claro de Mind repetible (opción 2), importación

- **Turno:** 12:25–12:45 (mensaje del director 12:24). Nivel abierto: `Test_Arbustos`, sin cambiar ni tocar. PIE: False en cada script.
- **Origen:** `ObraV7/import_cm/MindClaroRep/` (versión 2: copias k = -1..3, recortada a x ∈ [-24, 72] m; datos re-horneados con difusión en metros, `out_v2r`).
- **Scripts:** `ObraV7/src/art/imp_MindClaroRep/01..05` (uno por malla, idempotentes, defaults del FBX restaurados, 1–3 s cada uno).
- **Destino:** `/Game/SoulCharger/ObraV7/Modelos/MindClaroRep/`. Guardadas por ruta solo las 5 SM nuevas.

| Malla | Tamaño (cm, sin el margen de bounds) | Vértices FBX | Vértices UE | Tris |
|---|---|---|---|---|
| SM_MindClaroRep_Near_SC | 9638 × 2061 × 1486 | 37.567 | 59.755 | 69.853 |
| SM_MindClaroRep_Floor_SC | 9997 × 2638 × 1312 | 6.887 | 9.824 | 13.382 |
| SM_MindClaroRep_Mid_SC | 9672 × 2248 × 1788 | 35.708 | 54.920 | 66.977 |
| SM_MindClaroRep_Far_SC | 9727 × 5825 × 5497 | 18.726 | 24.886 | 33.274 |
| SM_MindClaroRep_Drops_SC | 9556 × 1643 × 1111 | 10.441 | 16.390 | 17.859 |
| **Total** | | **109.329** | 165.775 | **201.345** |

- Bounds Extension +/-2500 cm en los tres ejes. Sin colisión. Slot `M_MindClaro_SC` (solo el nombre: no se creó material).
- ⚠ **Recompute Tangents:** no hay opción en la importación FBX de malla estática; UE calcula tangentes desde UV0 (datos) y parte vértices.
  Se apaga en las Build Settings junto con Full Precision (QA, script `src/qa/corto/fullprec_tangentes.py`): los vértices tienen que volver a los del FBX.

## TK-56c · reimportación v3 (13:45–14:00)

- v3 = Near y Mid sin esferitas con cuello y con lóbulos más gordos (`gen_rep.py fat=near,mid`, composición idéntica); Floor re-horneado.
- `StaticMeshTools.import_file` sobre un nombre existente falla ("already exists") y no hay herramienta de reimportar: se usó el botón
  **Reimport Mesh** del editor de malla (SlateInspector; sin diálogo, ~4 s). Conserva la ruta (las referencias siguen) y los Build Settings.

| Malla | Tris antes → después | Vértices UE | Vértices FBX | Full Precision | Recompute Tangents |
|---|---|---|---|---|---|
| Near | 69.853 → 63.220 | 33.702 | 33.652 | ON | OFF |
| Mid | 66.977 → 59.192 | 31.274 | 31.256 | ON | OFF |
| Floor | 13.382 → 13.382 | 6.887 | 6.887 | ON | OFF |

- Bounds Extension 2500 cm, sin colisión, guardadas solo las 3. ⚠ El nivel Test_V7Mind figura sucio al final (no se midió al empezar); no se guardó.
