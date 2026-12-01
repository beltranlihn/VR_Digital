# TK-04 · MAT · materiales de los objetos y de Hall2

> Plan antes del turno; acta al devolver.

## Plan
- **Objetivo:** construir los materiales nuevos de los cinco paquetes ya importados por MEC, asignarlos a sus mallas y verificarlos lado a lado con `preview/` de cada paquete.
- **Tareas del tablero:** V7-102 (sensor y ondas, mando, paleta, contenedor y gotas, HUD2 con gotas y lámina) y V7-103 (Hall2). Si MEC ya importó el panel y el portal, también la parte MAT de V7-109 (`PKG=panel`, `PKG=portal`: `M_PanelInstr_SC`, `M_PanelInstrLamina_SC`, `M_Portal_SC`, `M_PortalMembrana_SC`), después del Hall2 y solo si queda tiempo.
- **Riesgo:** B (materiales nuevos y un nivel de prueba; ningún BP, ningún nivel de la obra).
- **Revisión previa de REV:** **aprobado con notas** (03:17, notas/REV.md: M-a máximo 2 MPC por material, comprobado en el dryrun; M-b, el paso 5).
- **Depende de:** V7-101 devuelto (MEC: mallas y texturas en `/Game/SoulCharger/ObraV7/Modelos/<Paquete>/`, `Test_V7Modelos` armado). Si las rutas de MEC son otras, se corrige `MOD` en `plan_v7_mat.py`, se regeneran los planes y se repite el `check` (2 min).
- **Assets que se CREAN** (todos en `/Game/SoulCharger/ObraV7/Materials/`):
  - `MPC_V7Mate_SC` (las perillas del modelo mate, una sola vez para todos los objetos).
  - `SensorBio/`: `M_Sensor4_SC`, `MI_Sensor4_SC`, `M_Sensor4Waves_SC`.
  - `MandoV2/`: `M_Mando2_SC`, `MI_Mando2_SC`.
  - `PaletaDibujo/`: `M_PaletteTerr4_SC`.
  - `ContenedorHUD/`: `M_Contenedor_SC`, `M_ContenedorCarga_SC`, `M_ContenedorTop_SC`, `M_ContenedorCargaTop_SC`, `M_HUD2_SC`, `M_HUD2Carga_SC`, `M_HUD2Lamina_SC`.
  - `PanelInstr/` y `Portal/` (solo si entra V7-109): `M_PanelInstr_SC`, `M_PanelInstrLamina_SC`, `M_Portal_SC`, `M_PortalMembrana_SC`.
  - `Hall2/`: `M_Hall2_Luz_SC`, `M_Hall2_Color_SC`, `M_Hall2_LineaLuz_SC`, `MI_Hall2_{Boveda,Piso,Base,Capsula,Negro,Punto,CirculoPiso,Cielo,Vidrio}_SC`.
- **Assets que se MODIFICAN:** solo los slots de material de las mallas importadas por MEC en `/Game/SoulCharger/ObraV7/Modelos/{SensorBio,MandoV2,PaletaDibujo,ContenedorHUD,Hall2}/` (dentro de `ObraV7/`, acordado con MEC en su cuaderno). Se **leen** sin modificar: `MPC_Hall_SC`, `MPC_HUD_SC`, `M_Hall_Glass_SC`, `MI_Hall_Glass_SC`, `MI_HUD_Glass_SC`.
- **Nivel abierto que necesito:** `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (solo para las capturas; los materiales no dependen del nivel). Nada de estructura de BP.
- **Fuentes y scripts ya escritos** (`VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/`):
  - `hlsl/*.hlsl` (V7Lib + 13 cuerpos) · `plan_v7_mat.py` → `out/mat/plan_<pkg>.json` · `apply_v7_mat.py` (modos `check`, `mpc`, `masters`, `instances`, `assign`).
  - `dryrun_v7_mat.py`: **TODO OK** (04:25): los 23 Custom compilan con `dxc` (ps_6_0, 0 avisos) y el script, contra el editor simulado de la skill, conecta todas las entradas, enlaces y salidas, y es idempotente (2 vueltas, misma cantidad de expresiones).
- **Duración estimada:** 35 min (el tiempo lo ponen los `recompile`).
- **Orden dentro del turno:**
  1. `get_current_level` · `IsPIERunning` · paquetes sucios (si el nivel abierto está sucio por otros, no se carga otro nivel: se avisa).
  2. `PKG=sensor MODE=check` (y los otros cuatro): todo lo que falta y los **slots reales** de cada malla. Si un slot no se llama como en el plan, se corrige `assign` en el plan (sin tocar materiales).
  3. `PKG=familia MODE=mpc` → releer `vectorParameters`.
  4. Por paquete (sensor → mando → paleta → contenedor → hall2): `masters` → `recompile` de cada maestro con corte del log (`wc -l` antes, grep de lo nuevo por `Failed to compile|missing input|error`) → `instances` → `assign`.
  5. REV M-b: leer el default de `AppearGlow` (y de `Active`) en `/Game/SoulCharger/Mechanics/BioSensor/M_BioSensorWaves_SC` y ponerlo igual en `M_Sensor4Waves_SC`. El plan de hoy (`plan_sc_materials.py`) dice 1; las ondas no se ven porque `BPC_AppearLuz_SC.Prepare` lo baja a 0.
  6. Vidrio: leer `MI_Hall_Glass_SC` (`get_properties` de sus valores) y, si `GlassColor`/`GlassGlow` no son los nombres o el valor de hoy no se parece, ajustar `MI_Hall2_Vidrio_SC` a los valores de hoy con el color del LEEME.
- **Cómo se verifica dentro del turno:**
  - el log sin errores nuevos después de cada `recompile` (lo que manda, no `list_parameters`);
  - `list_parameters` de cada maestro = los del plan; `params_sobrantes` vacío;
  - flags releídos (blend, una o dos caras, `bDisableDepthTest` en los Top, precisión Full, `bUsedWithSkeletalMesh` / `bUsedWithMorphTargets`);
  - **valor efectivo**: `get_scalar_parameter` en `MI_Sensor4_SC` y `MI_Mando2_SC`, y en un componente colocado en `Test_V7Modelos`;
  - **lado a lado con `preview/`**: una captura por objeto en `Test_V7Modelos`, recorte ×2 del elemento, contra `foto_cerca.png` de cada paquete y `verificacion_render_vs_paquete.jpg` de Hall2 → hoja de contactos en `ObraV7/caps/mat/`. El ajuste de tono se hace en `MPC_V7Mate_SC` (una vez para todos), no en cada material.
  - Gotas: en `Test_V7Modelos`, una MID de prueba con `Charge_*` = (1, 1, 0,6, 0, 0) como el LEEME: se ve la gota arriba y la de la derecha llenas, la de abajo a la derecha al 60 %, en horario.
- **Punto seguro de corte:** después de cualquier paquete completo (masters + recompile sin errores + instances + assign + guardado). El orden pone primero lo que MEC necesita para V7-201..204.
- **Guardado:** solo con rutas explícitas: la lista de "se crean" + las mallas de `ObraV7/Modelos/` tocadas por `assign`. Nunca `save_assets([])`.

## Acta (04:30)
- **Al empezar:** `Test_QuestCtrl` (sin cambios propios) · PIE detenido · sucios ajenos: los 3 de INT (no tocados ni guardados).
- **Hecho:**
  - `MPC_V7Mate_SC` creado; los 7 vectores, releídos.
  - 18 maestros creados con `apply_v7_mat.py` (8 paquetes): todas las entradas de cada Custom conectadas, enlaces y salidas completos, sin parámetros sobrantes, flags releídos (Opaque/Translucent/Additive, dos caras donde va, `bDisableDepthTest` en los Top, precisión Full, `bUsedWithSkeletalMesh` y `bUsedWithMorphTargets`). 12 MI con sus valores (`1 de 1`, `2 de 2`).
  - 50 mallas de `ObraV7/Modelos/` con su material en cada slot (todas `n de n`); los nombres de slot coinciden con el plan.
  - Recompile de los 18 con corte del log (línea 1.739.269): **0 errores, 0 `missing input`** después del recompile final. Los "missing input" de antes son de los pasos intermedios del armado.
  - REV M-a: ningún maestro lee más de 2 MPC (el dryrun lo comprueba). REV M-b: el `AppearGlow` y el `Active` de hoy (`Shared/BioSensor/Materials/M_BioSensorWaves_SC`) valen **1 y 1**; los nuevos también. Cerrado.
  - Vidrio: `MI_Hall_Glass_SC` de hoy tiene `GlassColor` naranja (1; 0,62; 0,30), `GlassGlow` 0,7, `OpacityMin` 0,35, `MilkMax` 0,55. `MI_Hall2_Vidrio_SC` queda con el color del LEEME (#F4F1EC), `GlassGlow` 0,6 y la misma lechosidad de hoy (0,35 / 0,55).
  - Valor efectivo leído: `MI_Mando2_SC.ColorPincel` = (0,397; 0,533; 1) = #A9C1FF · `MI_Sensor4_SC.ArmadoT` = 1,5.
  - `Test_V7Modelos`: 6 actores nuevos para mirar (`SK_Sensor4`, ondas, `SK_Mando2_R`, `SK_Contenedor`, `SK_HUD2`, `SK_PaletteTerr4`, a z 150).
- **Correcciones durante el turno:**
  - `MaterialExpressionCustomPrimitiveData` no existe en 5.8. El dato de la pieza (CPD 0) pasa a ser el parámetro escalar `PieceOffX` con `bUseCustomPrimitiveData` e índice 0: es lo que escribe `SetCustomPrimitiveDataFloat`.
  - `PreSkinnedLocalPosition` se llama `MaterialExpressionPreSkinnedPosition`.
  - Esos dos errores de validación volvieron como error de la herramienta entera. El script se repitió completo y es idempotente. Sin `Undo` en el log.
- **No hecho:**
  - La prueba de las gotas con `Charge_*` = (1, 1, 0,6, 0, 0): queda para V7-204, con el ChargeFx de verdad.
  - Hall2 y portal/panel lado a lado: compilan y tienen material, pero no se capturaron (Hall2 mide 16 m: necesita su celda).
  - Junta con *Full Precision UVs* sin probar a distancia (MEC no pudo activarla).
- **Conteo de actores:** `Test_V7Modelos` 13 → 19 (los 6 míos). `Test_QuestCtrl`: sin cambios.
- **Guardado con rutas explícitas:** 81 assets: 30 de `ObraV7/Materials/`, 50 mallas de `ObraV7/Modelos/` (solo cambió el slot) y `Test_V7Modelos`. Después del guardado ninguno queda sucio.
- **Paquetes que quedan sucios y por qué:** solo los 3 de INT, que no son míos.
- **Banderas de prueba en normal:** no se tocó ninguna.
- **Nivel abierto al devolver:** `Test_QuestCtrl`. PIE detenido.
- **Evidencia:** `ObraV7/caps/mat/v7m_oblicua.png` (fila completa) y `hoja_v7m_objetos.jpg` (sensor · mando · contenedor · HUD2 · paleta, de cerca). Todos con su material nuevo, ninguno con el material por defecto. `git status` fuera de `ObraV7/` = la base + trackers de otros roles.
- **Trackers:** los materiales no tienen tracker de BP; las fichas están en `notas/MAT.md`.
- **Lo que necesita el siguiente:** MEC (V7-201..204) usa las rutas de Traspasos. ANI (TK-05) tiene `ArmadoT` en sensor, mando, paleta y membrana del portal (1,5 = armado). Los Top del contenedor y el riesgo del orden de triángulos se miran en V7-204 con el negro final.
