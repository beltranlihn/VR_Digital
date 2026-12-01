# BP_ProtoSoulV7_SC — las almas de la elección del Hall con el material V7 (MAT, 2026-11-23, TK-28)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ProtoSoulV7_SC` · padre `/Game/SoulCharger/Core/ProtoSoul/BP_ProtoSoul_SC` (no se tocó).
- **Única responsabilidad:** que el MID que arma el padre nazca de `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/M_ProtoSoulV7_SC` (mate de Alma Lab, D29) con todos sus parámetros (colores del alma, hover, deformación, flotar).
- **Estado:** 🟢 compila (`warnings_as_errors`), guardada. **Colocada en `V7_Hall`** (5 instancias, `soul_pick` + `soul_idx_0..4`, con los 7 valores de autor de las viejas: `CoreColor`, `EdgeColor`, `GradColorA/B`, `OpacityCore/Rim`, `Size`). Medido: el MID del `Body` de las 5, en el editor y **en PIE** = `MID_M_ProtoSoulV7_SC_0` con padre `M_ProtoSoulV7_SC`; `BP_SoulPicker_SC.Souls` en PIE = las 5 nuevas. ⬜ Visor.

## Grafos
- **Construction Script** (cirugía, DECISIONES M11): `entrada → SetMaterial(Body, 0, M_ProtoSoulV7_SC) → Parent: ConstructionScript`. 🔴 El `SetMaterial` va **ANTES** del padre: el CS del padre hace `CreateDynamicMaterialInstance(Body)` sin material fuente (toma el actual) y le pone ~20 parámetros; un `SetMaterial` después lo pisaría.
- Sin variables, funciones ni eventos propios.

## Las 5 viejas en V7_Hall
No se borraron (regla del proyecto): `BP_ProtoSoul_SC_C_0..4` quedan con tag `V7Off` (sin `soul_pick`/`soul_idx`), `bHidden`, `Body`/`HoverGizmo` en `bVisible` false; su `Body` ya era `NoCollision`. Datos de antes: `VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/tk28_antes.json`. Para volver: devolverles los tags y la visibilidad y ocultar las nuevas.

## Trampas de esta construcción
- `set_properties` de un arreglo (`Tags`) que cambia de tamaño y de contenido a la vez falla (*ArrayRemove … ambiguous*): primero `[]`, después el arreglo nuevo.
- `bActorEnableCollision` y `CollisionProfileName` no se escriben por `set_properties`.
- `ActorLabel` no se lee; el CDO de los componentes no es `Default__X_C.Body`. Pedir una propiedad que no se puede leer hace fallar toda la lectura y la herramienta devuelve el error en lugar del resultado.
- En Simulate, `BP_HallDirector_SC` da `Accessed None … Pawn` (no hay pawn): es del Hall de hoy, no de esta clase.
