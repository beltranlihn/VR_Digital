---
name: estado-2026-09-30-noche-resultados-baldosas
description: "Noche 09-30 (Mesh 3D bajo Narrativa): cuadro de resultados + baldosas biseladas del Hall hechos en Blender y aprobados; turno de Unreal preparado (scripts en scratchpad results_turn/); pendiente import"
metadata:
  node_type: memory
  type: project
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-30T04:27:10.020Z
---

Noche 2026-09-30, Narrativa dirige (Beltrán duerme; ver [[narrativa-orquestador-manda]]). Dos encargos de Mesh 3D:

1. **Cuadro de resultados** (`blender-3d/assets/results.md`, tracker `unreal-vr/blueprints/BP_ResultsArt_SC.md`).
   - Aprobado por Narrativa.
   - GLB ya en la web: `modelos/SM_Results_SC.glb`.
   - Unreal pendiente de turno.
2. **Baldosas del Hall v3**: bisel de 3,5 cm y faldón de 7 cm (`gen_bake_hall_tiles.py`).
   - Aprobadas por la sesión "Inicio y Hall de acceso".
   - Import pendiente: borrar + importar con el mismo nombre + 5 MI + repuntar `StaticMeshActor_7`. `Test_Hall` solo se guarda si estaba limpio.
   - Pasarle los tris a la sesión Hall.

**Turno preparado** en el scratchpad de la sesión (`results_turn/`): los scripts A, B, C, E, F1, H, I1, I3a, I3b y los `.dsl` (incluido `SetupCollision`).
- Orden: A → C → 5×DSL → E → BPC (F1 + Prepare.dsl + cirugía del Tick) → H → B → `Test_Results` (I1 → `load_level` directo → I3a → I3b) → verificación.
- Láser (Narrativa): ventanas QueryOnly + Destructible + Ignore, casco convexo en las mallas de ventana, tag `Aimable`.

**Autorizado por Narrativa en el mismo turno:**
- `BPC_AppearLuz_SC`: Dt = min(DeltaTime, 1/30) y `Prepare` blindado (v2 en `results_entry_dsl.py`).
- `BP_HUDArt_SC`: `AppearOnPlay` = false por defecto. Leer la plantilla del ChildActor `Art` de `BP_SoulHUD3D_SC` antes y después; si se movió, reescribir true + 3 s y guardar.
- Sonidos `SBubbleHoverOn/Out` SOLO en el `Appear` de `BP_ResultsArt_SC`.

**Why:** plan en `docs/historia/PLAN-NOCHE-2026-09-30.md`. La cola del editor la lleva Narrativa; mi turno va después de Breath.
**How to apply:** no tocar el MCP hasta que Narrativa dé el turno. Al terminar, reportar a Narrativa en 3-5 líneas y a la sesión Hall con los tris.

**Turno hecho (06:30-06:55)**, sin errores en el log:
- Cuadro de resultados: `BP_ResultsArt_SC` + `Test_Results`; verificado en Simulate (entrada y reposo).
- Baldosas reemplazadas: 10.740 tris.
- `BPC_AppearLuz_SC` v2.
- `BP_HUDArt_SC` con `AppearOnPlay` false; la plantilla de Narrativa intacta.

⚠ `BP_SoulHUD3D_SC` quedó sucio por la recompilación del hijo; es de Narrativa y NO lo guardé.

**Anillo de carga (pedido directo de Beltrán, misma noche):** APROBADO ("Mucho mejor" → "Super").
- El cuerpo pasó del metal oscuro al hormigón de la familia de botones.
- El aro exterior del núcleo es luz cálida (`RimLight`).
- Materiales `M_/MI_ChargeRing_Frame(HUD)_SC`, shader v3. Detalle en `blender-3d/assets/charge-ring.md`.
- Falta visor.

**Botones SHARE / DON'T SHARE (encargo de Narrativa, misma noche):**
- Hecho: Blender aprobado, GLB en la web y docs (`share-button.md`, `BP_ShareButton_SC.md`).
- Turno PREPARADO en el scratchpad `share_turn/`: K1 → K2 → 14 DSL (`share_button_dsl.py`) → K3 → K4 en `Test_Results`.
- Antes de escribir `WakeTicks`: verificar el id de `SetComponentTickEnabled` con `find_node_types`.
- Espera turno (cola: … → Drawing/Narrativa → Mesh 3D → Heart).

**Segunda mitad de la noche (Mesh 3D):**
- `BP_ShareButton_SC` (SHARE / DON'T SHARE) construido: 2 instancias en `L_SoulCharger_Obra` (tags `share_yes` / `share_no`, estacionadas en z −5064), tiempos y recorridos como variables `Timing` (PressTime 0,45 · HoverIn/Out 0,12/0,18 · PressDepth 0,4 · HoverLift 0,1), `bDemoPress` solo test (Test_Results). PIE ok; ⬜ visor.
- Hermana del HUD invisible en la Obra = template del ChildActor `Sister` de `BP_SoulHUD3D_SC` con SizeCm/BPM/Amp en 0 → arreglado (Narrativa guardó el BP). EEG sin resolver: datos vivos; sospecha §513, Narrativa prueba `TickWhenOffscreen` en visor.
- Gatillo animado del mando en `BP_UserTool_SC` (`ToolTrigger`, eje `IA_Hand_IndexCurl`, solo Mode 1). ⬜ visor: si `IMC_Hands` entrega el eje en el pawn de la Obra. El mando de resultados (SeqRig) lo hace Secuencer con `BP_QuestCtrl_SC`.
- Nodos trampa: `NegateFloat` suelto no evalúa (gotcha 566); literales = `MakeLiteralFloat` (567); dispatcher homónimo ajeno (564); template de ChildActor compartido con el BP (565).
