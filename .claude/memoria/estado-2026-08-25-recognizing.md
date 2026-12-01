---
name: estado-2026-08-25-recognizing
description: La etapa Recognizing V2 quedó completa y validada en visor por Beltran (sensor modo latido + ascensor por pulsos); commiteada en core/esqueleto
metadata: 
  node_type: memory
  type: project
  originSessionId: 80758b37-668a-4c25-9ef4-a17da5065d94
  modified: 2026-08-25T16:29:14.320Z
---

**2026-08-25 (tarde): la etapa RECOGNIZING de la version limpia quedo CERRADA y validada en visor por Beltran** ("logradisimo"). Todo lo canonico esta en el repo: trackers `BP_Elevator_SC.md` (nuevo), `BP_Sensor_Soul.md` (modo 2 completado), `BP_Director_Story.md`, `BP_InstructionsPanel_SC.md`, `_INDEX.md` y `docs/historia/ESTADO-STAGES.md`.

Lo que es: sensor en modo latido desde las instrucciones (zona de pecho + zumbido que LATE con `BeatEnv` + audio HeartBeat + circulo en la pagina 4), y `BP_Elevator_SC`: los meshes tagueados `rise` suben con un kick por medio latido; dos muros `rise_top`/`rise_bottom` marcan la distancia; cierre por `StepTimeDone` con cortafuegos de 240 s.

Iteraciones de visor que pidio Beltran (ya aplicadas): el pulso haptico fuerte va DENTRO del zumbido (`lerp(0.25, 1, BeatEnv)` — `PlayHapticEffect` era pisado por el `SetHapticsByValue` de cada tick), y la llegada es **frenada fisica `v = LandRate*sqrt(restante)` con piso 35 cm/s** — la v1 exponencial la rechazo: "no llega nunca".

**Why:** al retomar Recognizing o construir la proxima etapa (Loving/Attracting V2), partir de estos trackers; el patron ascensor/cierre es reusable.
**How to apply:** leer `blueprints/BP_Elevator_SC.md` antes de tocar la etapa; el truco de PIE sin visor (HeartVDropMin=0 en la instancia) esta documentado ahi. Relacionado: [[soulcharger-version-limpia-v2]], [[estado-2026-08-25]].
