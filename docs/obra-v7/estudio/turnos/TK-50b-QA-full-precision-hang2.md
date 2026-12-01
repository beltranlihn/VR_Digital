# TK-50b · QA · "Use Full Precision UVs" en Hang2 (1 SK + 10 SM)

## Plan (00:20, sin editor)
- Mismo procedimiento que TK-48b y TK-49b (16 mallas hechas sin fallas).
- **Mallas** (`/Game/SoulCharger/ObraV7/Modelos/Hang2/`): `SK_Hang2_SC`, `SM_Hang2_SC` y las 9 `SM_Hang2_Boton_N_SC`.
  - A las 00:20 la carpeta todavía no está en disco (la importa ART).
  - Al empezar el turno, los nombres se leen con `find_assets({folder_path, name: ''})`.
- **SM:** `src/qa/corto/fullprec_uno.py`, una por llamada (abrir → filtrar → marcar → Apply Changes de Build Settings → releer → guardar → cerrar).
- **SK:** `src/qa/corto/fullprec_sk.py`: `marcar` → aviso "cierro SK_Hang2_SC, OK pendiente" → `cerrar` (modal; OK del director) → `guardar`.
- **Control:** casilla releída en Slate, y al final las 11 mallas con `is_dirty` false. Solo se guardan estas 11 rutas.
- **Turno:** después de ART y de que Beltrán termine de probar; lo confirma el director.

## Acta (00:30 a 00:39)
| Malla | Antes | Después |
|---|---|---|
| SM_Hang2_SC | sin marcar | marcada (Apply Changes de Build Settings; releída con widgets nuevos; guardada) |
| SM_Hang2_Boton_0_SC … SM_Hang2_Boton_8_SC (9) | sin marcar | marcadas (ídem) |
| SK_Hang2_SC | sin marcar | marcada (modal de LOD con OK del director a las 00:38; guardada de nuevo) |
- Las 11 terminan con `is_dirty` false. Solo quedan abiertos la ventana principal y el Message Log. No se guardó nada fuera de estas 11 rutas.
