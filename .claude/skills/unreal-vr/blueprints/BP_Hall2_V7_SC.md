# BP_Hall2_V7_SC — la arquitectura de Hall2 (pasiva)

- **refPath**: `/Game/SoulCharger/ObraV7/Blueprints/BP_Hall2_V7_SC.BP_Hall2_V7_SC` · Actor · creado 2026-11-23 (INT, TK-13) con `ObraV6/src/build_v6.py` y la spec `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk13/spec_tk13.json`.
- **Instancia**: `V7_Hall` → `BP_Hall2_V7_SC_C_0`, label `Hall2`, en (0, 0, 30) (piso medido con un rayo desde el PlayerStart), **yaw 90** (la puerta del paquete mira a +Y y queda en −X del mundo, donde estaba la puerta Oeste). Tag `hall2` (CDO).
- **Componentes nativos** (sin `ChildActor`), todos en (0,0,0) salvo `Puerta` en (0, 833, 195): `Exterior` (`MI_Hall2_Negro_SC`), `Boveda`, `Piso`, `Base`, `Capsula` (los 4 × `MPC_Hall_SC.HallLight`), `Puerta` (`MI_Hall2_Vidrio_SC`, lee `DoorColor`), `LineasLuz` (`M_Hall2_LineaLuz_SC`), `Puntos`, `CirculoPiso`, `Cielo`. Sin sombras ni colisión. `SM_Hall2_Haz_SC` no se usa (el haz es el `BP_LightShaft_SC` de la celda).
- **Funciones** (las llama SOLO la hija del Hall): `SetPuerta(A)` → `Puerta` relativa = (clamp(A)·370, 833, 195) · `Ola(T0)` → `T0a` en la 1.ª llamada y `T0b` en la 2.ª (= `GetGameTimeInSeconds` + T0) en `LineasLuz` (`SetScalarParameterValueOnMaterials`). Variable `OlaN` (categoría Hall2: getter `Variables|Hall2|GetOlaN`).
- Sin Tick ni BeginPlay propios. La luz la escribe `BP_HallLights_SC` (MPC), no este actor.
