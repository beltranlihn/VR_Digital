# BP_ChargeSoulV7_SC — hija mínima de BP_ChargeSoul_SC con el material V7 (MAT, 2026-11-23, V7-206)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ChargeSoulV7_SC` · padre `/Game/SoulCharger/Shared/HUD/Blueprints/BP_ChargeSoul_SC` (no se tocó).
- **Para qué:** la ameba del pez del regreso (ChildActor de BP_SoulFish_SC_C_0 en el persistente V7, dato de instancia), con el sombreado mate de Alma Lab (`M_ProtoSoulV7_SC`, D29).
- **Única responsabilidad:** que la malla `Body` use `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/MI_ChargeSoulV7_SC`.
- **Estado:** 🟢 compila (`warnings_as_errors`), guardada. Material efectivo leído en PIE (Simulate, `Test_V7Modelos`, instancia suelta): `overrideMaterials[0]` = `MI_ChargeSoulV7_SC`. ⬜ Dentro del HUD/pez, después de la recreación del ChildActor: prueba de QA en V7-204.

## Grafos
- **Construction Script** (cirugía de nodos, no `write_graph_dsl`): `entrada → Parent: ConstructionScript → SetMaterial(Body, 0, MI_ChargeSoulV7_SC)`. El CS del padre está vacío (leído en TK-15: `out/mat/amebas_grafos.txt`).
- EventGraph: el del padre (latido por escala en `Tick`). Sin variables ni funciones propias.
- Fuente: `VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/bp/BP_ChargeSoulV7_SC_CS.dsl`.

## Por qué así (DECISIONES M10, aprobado por REV con condiciones)
- La plantilla heredada (`OverrideMaterials` del `Body`) no se escribe por MCP (acta 17a de MEC). El nodo `Parent: ConstructionScript` ejecuta el CS del padre (vacío) y después va el `SetMaterial`, en cada construcción, también cuando el ChildActor se recrea en runtime: **un solo escritor del material**.
- Los colores del alma siguen llegando por `BP_Obra_SC.ApplySoulLook` (`Set*ParameterValueOnMaterials`, mismos nombres: el material V7 es un duplicado de `M_ProtoSoul`).
- El padre no escribe su material en ningún grafo (barrido del `.uasset` y lectura del grafo).

## Quién la usa
MEC pone esta clase como `childActorClass` (ver `notas/MEC.md`).
