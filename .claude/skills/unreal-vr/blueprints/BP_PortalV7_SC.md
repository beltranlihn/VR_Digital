# BP_PortalV7_SC — el portal de la V7 (P0, estático)

- **refPath**: `/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC.BP_PortalV7_SC` · Actor · creado 2026-11-23 (INT, TK-13), spec `src/tk13/spec_tk13.json`.
- **Instancia**: `V7_Hall` → `BP_PortalV7_SC_C_0`, label `Portal_V7`, tag `hall_portal_v7`, **oculto en juego** (CDO `bHidden`). La hija del Hall lo lleva a la pose de `hall_portal` o de `hall_portal_final` y llama `Armar()`.
- **Componentes**: `Aro` (`SM_Portal_SC` + `M_Portal_SC`) y `Membrana` (`SM_PortalMembrana_SC` + `M_PortalMembrana_SC`; `ArmadoT` por defecto = abierta), los dos con **yaw −90 y z +120** (REV C13-2: la cara del paquete mira a +Y y el origen es el centro de la abertura. Así mira a +X del actor, con el centro a la altura de los ojos, `EyeRef` 120). Verificado con capturas desde `StopInside` y `StopCard` (`out/caps/tk13b_2_*.png`, `tk13b_3_*.png`).
- **API**: `Armar()` → visible + `VR_shep_scale_up_01` en el portal + log `PORTAL V7: armado (P0, estatico)` · `Ocultar()` → oculto · `bArmado` (categoría Portal: `Variables|Portal|SetArmado`).
- **P1 pendiente**: `SK_Portal_SC` + `A_Portal_Armado/Desarmado_SC` + `ArmadoT` animado con `BPC_ArmadoV7_SC` (ANI, V7-104/302), sin cambiar la API.
