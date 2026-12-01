# BPC_ArmadoV7_SC — armado y desarmado común de los modelos V7 (ObraV7/Blueprints/)

- **Ruta**: `/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC` (ActorComponent).
- **Dueño**: ANI. Diseño: `docs/obra-v7/estudio/notas/ANI.md` §2 · DECISIONES ANI-2 · REV §2 aprobado con notas (B1: las piezas nuevas no llevan a la vez tags de `BPC_AppearLuz_SC` y `ArmadoUso`).
- **Estado (2026-11-23, TK-05a)**: 🟢 construido, compila sin errores, guardado · ⬜ prueba con el sensor (TK-05b) · ⬜ visor.
- **Fuentes**: `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/armadov7_src.dsl` + `build_armadov7.py`; salidas `ObraV7/out/ani/armadov7_dsl.json`, `ga_*.dsl`, `armadov7_readback.txt`.

## Contrato
| | |
|---|---|
| Llamadas | `Armar()` · `Desarmar()` · `SetDuraciones(DurA, DurD)` (para los valores de la Partitura `Armado_Dur`/`Desarmado_Dur`) |
| Estado | `bArmado` (lo pedido) · `Fase` 0 desarmado · 1 armando · 2 armado · 3 desarmando · `ArmadoT` (s, línea del armado) |
| Eventos | `OnArmado` · `OnDesarmado` |
| Tags en el dueño | `ArmadoSK` (SkeletalMesh con las tomas) · `ArmadoUso` (estáticas de P0, visibles solo armado y quieto) · `ArmadoOnda` (mallas con `OndaOpacidad`) |

## Registro de variables (todas en categoría Default)
| Variable | Rol |
|---|---|
| `AnimArmar` / `AnimDesarmar` (AnimSequenceBase, editable) | las tomas del paquete. Sin toma: el componente igual oculta/muestra |
| `ArmarDur` 1,5 / `DesarmarDur` 1,2 (editable) | tiempo real; la pose avanza en los segundos de su toma (`P = Len·u/Dur`) |
| `bStartArmado` true (editable) | estado inicial sin animar |
| `bSeguirAparicion` false (editable) | modo puente: sigue el `BPC_AppearLuz_SC` del dueño por estado (`AppearT ≥ 0,999 y Dir ≥ 0` o `Playing y Dir > 0`) |
| `OndaMax` 0,75 · `OndaInA` 0,1 · `OndaInB` 0,7 · `OndaOut` 0,3 (editable) | ondas: suben después del armado, bajan dentro del desarmado. 🔴 Sus getters se llaman `GetOndainA`/`GetOndainB` (el editor pone `in` en minúscula) |
| `bDemo` · `DemoPausa` 1,2 (editable) | solo nivel de prueba: alterna con pausa |
| `bArmado` `bPrep` `bIni` · `Fase` · `U` `P` `ArmadoT` `LenA` `LenD` `Onda` `Onda0` `T0` `Esp` · `SK` `Usos[]` `Ondas[]` `Luz` | estado |

## Grafos (orden)
- `BeginPlay → ArmBoot` (junta por tags, estado inicial, `ArmLen`, `ArmLuz`, `ArmSK`: modo single node, `AlwaysTickPoseAndRefreshBones`, `SetTickGroup PrePhysics`, el SK tickea después del componente, `ArmAnim`, `ArmApply`).
- `Tick → ArmTick(min(dt, 0,0333))`: `ArmPuente` → `ArmDemo` → avanza `U` (no en el cuadro de preparación) → `ArmFin` (fin de fase + log + dispatcher) → `ArmApply` (único escritor de lo visible) → `ArmSKApply` (`SetPosition`, `ArmadoT` al material del SK, oculto del SK).
- `Armar`/`Desarmar`: interrupción con el punto equivalente (`ArmadoT` continuo); desde desarmado, un cuadro de preparación con el SK oculto (sin destello de la pose vieja).
- Log sin pantalla: `ARMADO <dueño>: armado en X s` / `desarmado en X s`.

## Sonidos (TK-33, construido 15:00)
- `SonidoIn` / `SonidoOut` (SoundBase, None) y `ArmSonido` al principio de `Armar`/`Desarmar`: suena solo si el pedido cambia de estado, en la posición del dueño.
- **Con `bSeguirAparicion` no suena nunca** (REV T33-a): el sonido es del `AppearSound`/`VanishSound` del `BPC_AppearLuz_SC` del dueño.
- **Regla por objeto (REV T33-c):** mando del UserTool en P1: `SonidoOut` **None** (el paso a sensor ya suena `BreathSensorIn_SC`). Mando de los rigs: `MotionControllerIn_SC` / `MotionControllerOut_SC`. Contenedor, HUD2: sin sonido. Panel y portal: los de NAR (`GUION-V7` §8).

## Trampas de esta construcción
- Ids del editor: `Audio|PlaySoundatLocation` (con `at` minúscula), `Actor|GetComponentsbyTag`, `Actor|GetComponentbyClass` (con `by` minúscula), `Animation|GetPlayLength`, `Development|SetHiddeninGame`, `GetOndainA`.
- El EventGraph de un componente nuevo trae 2 nodos (BeginPlay y Tick fantasma): el writer los borró antes de escribir.

## Session log
- 2026-11-23 06:3x (TK-05a, ANI): creado, 29 variables, 16 funciones, 2 dispatchers, defaults del CDO, 79/79 ids (5 corregidos), 17 grafos escritos `ok`, compila sin errores, guardado.
- 2026-11-23 ~21:00 (TK-41, ANI): **domo B2 de la paleta**.
  - Tag `ArmadoDomo` y perillas `DomoHasta` (s de la toma; 0 = sin domo), `bDomoEnDesarme` (false) y `DomoSocket` ("root"). Internas: `Domos[]` y `bDomoVis`.
  - Función nueva `ArmDomoApply`; reescritas `ArmBoot`, `ArmSK`, `ArmApply` y `ArmSKApply` (solo esas 5, el resto sin tocar). En total 37 variables y 20 funciones; compila sin errores en el log.
  - `ArmSK` cuelga los domos del hueso `DomoSocket` (SnapToTarget ×3) solo si `Transformation|DoesSocketExist`. Si no, deja `DomoHasta` en 0 y avisa por log.
  - Un escritor: `ArmApply` → `ArmDomoApply` (domo oculto si no `DomoVis`, y le escribe `ArmadoT`) → `ArmSKApply` (SK oculto también si `DomoVis`).
  - 🪤 Una variable nueva NO llega con su default a las plantillas de componente que ya existían: en `BP_DrawPaletteV7_SC` `DomoSocket` quedó `None`. Hay que ponerla a mano en cada dueño que la use.
  - Dueños con domo: `BP_DrawPaletteV7_SC` y `Lab/BP_ObjPaletaV7_SC`. Cada uno tiene el componente `Domo` (`SM_PaletteTerr4_Cupula_SC` + `M_PaletteDomoV7_SC`, tag `ArmadoDomo`, oculto, sin colisión copiando el `bodyInstance` del SK) y `DomoHasta` 0,5 y `DomoSocket` root en su `Armado`.
  - Fuente: `ObraV7/src/ani/armadov7_src.dsl` (la de antes es `_preB2`).
- 2026-11-23 ~21:20 (TK-41 v2, ANI): + `bSKConDomo` (false por defecto). Con true, el SK no se oculta mientras se ve el domo: las teclas salen del SK y el material colapsa el plato mientras `ArmadoT < 1,1`. `ArmSKApply` tiene 30 nodos. Las dos paletas quedaron con la SM `Cupula2`, `DomoHasta` 1,1 y `bSKConDomo` true.
