# BP_ChargeFxV7_SC — el contenedor de carga (V7)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ChargeFxV7_SC` · **hija de** `BP_ChargeFx_SC` · TK-17a (MEC, 2026-11-23).
- **Estado:** 🟢 compila (0 errores) · R-CS efectivo verificado (suelto) · ⬜ sin colocar (TK-17b) · ⬜ PIE (cargas, final).

## Qué agrega (la coreografía de carga es la del padre)
- Componentes nativos `CuerpoMembrana`, `CuerpoAro`, `CuerpoCanto`, `CuerpoEspalda`, colgados de `Ring` (transformada 0).
- **`V7FxApply`** (después de `Parent: ConstructionScript`, que es vacío): `Ring` = `SM_Contenedor_Gotas_Est` + `M_ContenedorCarga_SC`, escala 6,25, pitch −90 (cara +Z hacia +X del actor), corrido (−2,125; 0; 0) para que el centro de `Soul` quede en la cuna. Cuerpos con `M_Contenedor_SC`. `V7SoulMat`: la ameba con `MI_ChargeSoulV7_SC`.
- Eventos sobrescritos: `FinalLook` → `V7Final` y `NormalLook` → `V7Normal` (las mismas órdenes que el padre; gotas `M_ContenedorCargaTop_SC`/`M_ContenedorCarga_SC` con sort 32611/0, cuerpos `M_ContenedorTop_SC`/`M_Contenedor_SC` con 32610/0, halos como el padre). `TopSorts(On)` → `V7Sorts` (mismos sorts; ameba `MI_ChargeSoulTopV7_SC`/`MI_ChargeSoulV7_SC`).
- `Charge_*` se sigue escribiendo sobre `Ring` (ahora las gotas): `RunCharge`/`StepBig`/`ResetRings`/`ObraDbgPrep` sin cambios. Nadie escribe la transformada de `Ring` en tiempo de ejecución (solo la de `Pivot`).

## Pendiente
- PIE (17b): cada carga con `DebugStart`; `FinalLook`/`NormalLook` leídos; lado a lado con la Obra.
- `FinalLook` cambia el material de `Ring` y se pierde su MID con `Charge_*`. Es lo mismo que hace hoy el padre: verificar que las 5 gotas sigan encendidas en resultados.
- V7-206: `Soul` con clase `BP_ChargeSoulV7_SC` (no existe; hoy el material lo ponen `V7SoulMat`/`V7Sorts`).
