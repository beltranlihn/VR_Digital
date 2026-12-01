# TK-65 · ART · reimportar encima Hall4 (Sala, Exterior) y Mind ambicioso (Near, Mid)

- Nivel abierto: `Test_V7Objetos` (sin cambiar ni tocar). PIE: False. Botón **Reimport Mesh** del editor de malla (desde la ruta guardada en el asset).
- MD5 del origen guardado en cada asset = MD5 del FBX nuevo (las 4).

| Malla | Tris antes → después | Vértices UE | Vértices FBX (geométricos / con costuras de UV y normal) | FP | RT | Bounds ext |
|---|---|---|---|---|---|---|
| SM_Hall4_Sala_SC | 60.274 → 60.274 | 38.671 | 38.161 / 38.772 | ON | OFF | 0 |
| SM_Hall4_Exterior_SC | 13.885 → 12.093 | 6.440 | 6.453 / 6.511 | ON | OFF | 0 |
| SM_MindClaroRep_Near_SC | 63.220 → 117.457 | 61.349 | 61.313 | ON | OFF | 2500 |
| SM_MindClaroRep_Mid_SC | 59.192 → 113.064 | 58.762 | 58.735 | ON | OFF | 2500 |

- Recompute Normals también OFF en las 4. Sin colisión. Guardadas por ruta, sin sucios.
- ⚠ `Test_V7Objetos` queda marcado sucio por el refresco de los componentes: NO se guardó. `Test_V7Mind` limpio.
- Respaldo del túnel (+40 %): `import_cm/MindClaroRep/respaldo40/` (copiar encima y Reimport Mesh).

## TK-56e · respaldo +40 % (el ambicioso no entró: 71,4 fps de media, mínimo 62)
- FBX del respaldo copiados encima en `import_cm/MindClaroRep/`; el ambicioso guardado en `import_cm/MindClaroRep/ambicioso80/`.

| Malla | Tris antes → después | Vértices UE | Vértices FBX | FP | RT | Bounds |
|---|---|---|---|---|---|---|
| SM_MindClaroRep_Near_SC | 117.457 → 92.987 | 48.926 | 48.887 | ON | OFF | 2500 |
| SM_MindClaroRep_Mid_SC | 113.064 → 84.336 | 44.152 | 44.122 | ON | OFF | 2500 |

- Total del claro: 241.838 tris (Floor 13.382, Far 33.274, Drops 17.859 sin cambio). Test_V7Objetos sin tocar y limpio.

## TK-69 · Hall4 Sala y Entrada (arreglo de Mesh 3D, FBX 16:47)

| Malla | Tris antes → después | Vértices UE | Vértices FBX (malla / con costuras) | MD5 origen | FP | RT |
|---|---|---|---|---|---|---|
| SM_Hall4_Sala_SC | 60.274 → 60.522 | 38.917 | 38.407 / 39.018 | 6bdb0abb… = FBX | ON | OFF |
| SM_Hall4_Entrada_SC | 17.222 → 18.242 | 13.159 | 13.125 / 13.125 | 8afdc622… = FBX | ON | OFF |

- Entrada: +34 vértices en UE (0,26 %), probablemente puntos duplicados que UE no suelda; no son tangentes (RT OFF).
- ⚠ Test_V7Objetos estaba limpio antes y quedó sucio después de reimportar: no se guardó.

## TK-73c · SM_Hall4_Entrada_SC con 2 slots (FBX 18:30, MD5 dbca859d… = origen en UE)
- Slots: `M_Hall4_SC_002` (cápsula, mismo nombre que antes) y `M_Hall4Titulo_SC` (letras). 18.242 tris; 13.159 vértices en UE (FBX 13.125; los mismos +34 que en TK-69).
- Full Precision ON, Recompute Tangents/Normals OFF, sin colisión. Guardada solo la malla. Test_V7Objetos ya estaba sucio al empezar: no se guardó.
