# TK-49b · QA · "Use Full Precision UVs" en Hall3 (7 SM) y Portal2 (SK + SM)

## Plan (00:05, sin editor)
- El procedimiento es el de TK-48b, ya probado en 7 mallas.
- **Mallas:** las 7 SM de `/Game/SoulCharger/ObraV7/Modelos/Hall3/`, más `SK_Portal2_SC` y `SM_Portal2_SC` de `/Portal2/`.
  - A las 00:02 las carpetas todavía no están en disco (las importa ART).
  - Al empezar el turno, los nombres exactos se leen con `AssetTools.find_assets({folder_path, name: ''})`.
- **SM** (`src/qa/corto/fullprec_uno.py`, una malla por llamada): abrir → filtrar "full precision" → marcar → releer → "Apply Changes" de Build Settings → releer con los widgets nuevos → guardar solo esa ruta → cerrar solo su ventana.
- **SK** (`src/qa/corto/fullprec_sk.py`, en tres pasos):
  1. `marcar`: abre, marca y relee, sin cerrar.
  2. Aviso al director en 1 línea ("cierro SK_Portal2_SC, OK pendiente").
  3. `cerrar`: aparece el modal de LOD; el director da OK.
  4. `guardar`: se guarda y se comprueba `is_dirty` false.
- **Control:** la casilla releída en Slate con los widgets nuevos y, al final, las 9 mallas con `is_dirty` false. ObjectTools no lee la propiedad.
- No se guarda nada fuera de estas 9 rutas.

## Acta (00:05 a 00:10)
| Malla | Antes | Después |
|---|---|---|
| SM_Hall3_SueloLuz_SC, SM_Hall3_Hoja_SC, SM_Hall3_Haz_SC, SM_Hall3_Exterior_SC, SM_Hall3_Entrada_SC, SM_Hall3_Base_SC, SM_Hall3_Sala_SC | sin marcar | marcadas (Apply Changes de Build Settings; releídas con widgets nuevos; guardadas) |
| SM_Portal2_SC | sin marcar | marcada (ídem) |
| SK_Portal2_SC | sin marcar | marcada (modal de LOD con OK del director a las 00:09; guardada de nuevo) |
- Las 9 mallas terminan con `is_dirty` false. Solo queda abierta la ventana principal (y el Message Log). No se guardó nada fuera de estas 9 rutas.
