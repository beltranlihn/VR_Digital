# BP_UserToolV7_SC — la herramienta del usuario con el sensor v4 y el mando v2 (V7)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_UserToolV7_SC` · **hija de** [BP_UserTool_SC](BP_UserTool_SC.md) · creada en TK-20 (MEC, 2026-11-23).
- **Colocada en:** `L_SoulCharger_V7` (`BP_UserToolV7_SC_C_0`, etiqueta `UserTool_Obra`) y `ObraV7/Maps/V7_Entering` (`BP_UserToolV7_SC_C_1`, etiqueta `Entering_UserTool_V7`, tag `TestOnly`). Reemplazan a las instancias de `BP_UserTool_SC` (quitadas).
- **Estado:** 🟢 compila (0 errores) · PIE: respiración con input real PASA, color azul/rojo PASAN · ⬜ visor (latido con la mano, gatillo real, pose del sensor nuevo en la mano).

## Qué hace y qué no
- **No cambia la lógica.** Sin variables ni funciones nuevas salvo `V7Apply`. La API (`ShowMando`, `ToSensor`, `SetSensorColor`, `Release`) y los tiempos son los del padre. Todo lo encuentran por `GetActorOfClass(BP_UserTool_SC)` (director, `BP_BreathStage_SC`, `BP_HeartManager_SC`): la hija sirve.
- **Construction Script:** `Parent: ConstructionScript` → **`V7Apply`**:
  - `Body` → `SM_Sensor4_SC` + `MI_Sensor4_SC` (slot 0) · `Waves` → `SM_Sensor4Waves_SC` + `M_Sensor4Waves_SC`;
  - `Button` y `Trace` ocultos en juego (`SetHiddenInGame`; el sensor v4 no tiene botón y el trazo dibujaba el contorno viejo). Nadie más escribe ese flag;
  - `MandoBodyR/L` → `SM_Mando2_Cuerpo_R/L_SC`, `MandoTrigR/L` → `SM_Mando2_Gatillo_R/L_SC`, todos con `MI_Mando2_SC`. La pose (`ToolPose`) y la bisagra del gatillo (1,565; 2,432; −0,145) son las del padre: el mando v2 está en el mismo marco.

## Por qué una hija y no datos de instancia (DECISIONES #19)
El Construction Script del padre (`PushColor`) crea MID de los materiales de la malla de la plantilla y quedan en la instancia. Al cambiar `OverrideMaterials` de la instancia, el actor se reconstruye y los repone: el slot 0 quedaba con el material del sensor viejo (medido: `set_properties` da true y la relectura inmediata da los MID viejos). La plantilla heredada no se puede escribir por MCP (los componentes de la hija apuntan a los del padre), así que la hija lo resuelve **después** del Construction Script del padre. En juego, `PushColor` crea el MID a partir de `MI_Sensor4_SC` (medido: `MID_MI_Sensor4_SC_0`, `Color` azul/rojo).

## Verificado (TK-20, acta en `docs/obra-v7/estudio/turnos/TK-20-MEC-sensor.md`)
- Respiración con la mano real colgada de la cámara (zona: `GeomHoriz` 10, `GeomVDrop` 45): `CycleScores` [0,85; 0,96]; quieta: [0].
- Color: azul (0,35; 0,7; 1) en Entering, rojo (1; 0,34; 0,28) en Recognizing, en el MID del slot 0.
- Ondas: `AppearGlow` 0 antes de la aparición (no dibujan).

## Pendiente
- Visor: pose y tamaño del sensor v4 en la mano (`SensorXfR/L` del padre), latido con la mano, gatillo real.
- P1 (armado, ANI): el sensor esqueletal `SK_Sensor4_SC` y su `BPC_ArmadoV7_SC` entran en esta hija.
