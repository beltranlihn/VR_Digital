# BP_SeqRigV7_SC — el rig del secuenciador con el mando v2 (V7)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_SeqRigV7_SC` · **hija de** [BP_SeqRig_SC](BP_SeqRig_SC.md) · creada en TK-16 (MEC, 2026-11-23).
- **Colocada en:** `ObraV7/Maps/V7_Attracting` (`BP_SeqRigV7_SC_C_0`, etiqueta `GAL_12_SeqRig`), en lugar de la instancia de `BP_SeqRig_SC` (quitada). Los valores de instancia son los del viejo (`ptrColor`, `ctrlColor`).
- **Estado:** 🟢 compila (0 errores) · PIE: malla y material efectivos R/L, bisagra ±1,565, giro con `bDemo` · ⬜ gatillo real, láser y agarre (QA), recorte lado a lado con la Obra.

## Qué hace y qué no
- **No cambia la mecánica.** Spawn, montaje, láser, agarre y resultados son los del padre. El director y el ensayo la encuentran por `GetActorOfClass(BP_SeqRig_SC)`, así que la hija sirve. No puede haber dos de la familia en un mundo.
- **`EventTick`** = `Parent: Tick` → **`V7SkinTick`**:
  - `V7VestirR` / `V7VestirL`: si `QCtrlR/L` es válido y es distinto de `V7SkinR/L` (o sea, un mando recién montado), llama **`V7SkinMando(bL)`** y lo recuerda en `V7SkinR/L`. Así viste una sola vez por montaje, también después de `SetHandedness`.
  - `V7SkinMando(bL)`: `SetStaticMesh` de `Body`/`Trigger` del mando a `SM_Mando2_Cuerpo_*_SC` / `SM_Mando2_Gatillo_*_SC` y `SetMaterial(0, MI_Mando2_SC)` en los dos. No escribe la pose del gatillo.
  - Después, si `QCtrlL` es válido: **`ApplyTrigger`** del mando izquierdo, en cada Tick.
- Variables nuevas: `V7SkinR`, `V7SkinL` (objeto `BP_QuestCtrl_SC`; no son editables en instancia).

## Por qué así (DECISIONES #18, #20)
- **No hay `Parent: MountQCtrl`**: por MCP no se puede crear el nodo `Parent:` de una función del padre sobrescrita como evento (solo existe para los eventos del motor: `BeginPlay`, `Tick`, `ConstructionScript`). Por eso va por Tick y no con una copia del montaje.
- **`ApplyTrigger` en cada Tick para el izquierdo:** `MountQCtrl` del padre spawnea el mando y lo deja con escala 0 (`SetActorRelativeTransform` con escala 0, y `QCtrlHand` lo hace crecer). Con el padre en escala 0, `SetRelativeLocationAndRotation` no cambia la pose relativa, así que una sola llamada al montar no queda: medido +1,565, la bisagra derecha. Llamándola en cada Tick, queda en cuanto el mando tiene escala. `ApplyTrigger` sigue siendo la única que escribe esa pose: es la misma función del mando y da el mismo resultado. El derecho no lo necesita, porque su bisagra es la del Construction Script.

## Verificado (TK-16, acta en `docs/obra-v7/estudio/turnos/TK-16-MEC-mando.md`)
- `Body` / `Trigger` efectivos a 3,5 s del montaje (R), y después de pasar a zurdo y volver (L y R).
- `Trigger.RelativeLocation` R (1,565; 2,432; −0,145), L (−1,565; 2,432; −0,145). Con `bDemo`: `Value` 0 → 0,99, roll 0 → 13,6°, posición fija. El MID del gatillo tiene de padre `MI_Mando2_SC`.

## Pendiente
- QA con el gatillo real: láser (`BeamHitActor`), `Press`, `ResultsBeam`/`ResPressN`. Recorte ×2 suelto / apretado lado a lado con la Obra.
- El mando del dibujo (`BP_TBDirector_NC.InstallCtrl`/`MakeTrigR/L`) entra con TK-18.
