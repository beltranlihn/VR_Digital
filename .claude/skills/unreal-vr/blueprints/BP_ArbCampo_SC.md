# BP_ArbCampo_SC — un grupo del campo de arbustos (Mechanics/Arbustos/Blueprints)

> Creado 2026-11-24 (TK-71). **Estado: 🟡 colocado en `Test_ArbustosCampo` (9 actores `ArbCampo_<Forma><T1|T2|T3>`, 299 arbustos), compila con warnings_as_errors; falta el juicio de Beltrán en VR Preview y medir en el visor.**

## Qué es
Un actor vacío que, en su **Construction Script**, crea un `HierarchicalInstancedStaticMeshComponent` con la malla `Mesh`, el material `Mat` y las instancias `Xf`. Existe porque `PerInstanceSMData` no se puede escribir por MCP (ver `references/toolsets.md` › ObjectTools).

| Variable (instance editable) | Tipo | Rol |
|---|---|---|
| `Mesh` | StaticMesh | `SM_Arb<Forma>T<n>_SC` (niveles de detalle por anillo) |
| `Mat` | MaterialInterface | `MI_ArbCampo<Forma>_SC` (padre `M_ArbCampo_SC`) |
| `Xf` | Array de Transform | las instancias (cm, yaw, escala); la planta va hundida `-pivot_cm·escala` |

CS: `AddHierarchicalInstancedStaticMeshComponent` → `SetStaticMesh` → `SetMaterial 0` → `SetCastShadow false` → `SetCollisionEnabled NoCollision` → `AddInstances(Xf)`.

## Cómo se rehace
`python tools/arbusto_attract/unreal/gen_campo.py [seed]` (escribe `plan_campo.json`), luego `ue_campo.py` por `execute_tool_script` con el nivel abierto (idempotente, busca los actores por etiqueta).
La animación (ola, crecimiento, perillas) vive en el material: `hlsl/ArbCampoVS.hlsl` + `MPC_ArbCampo_SC`.

## Session log
- 2026-11-24: creado; 9 actores colocados; ola y pivote verificados por capturas.
