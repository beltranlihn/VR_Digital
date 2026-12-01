---
name: breath-counting-system
description: "Sistema de conteo de respiraciones (0→MaxBreathCount) que cierra la etapa Breath: dónde vive cada pieza y por qué"
metadata: 
  node_type: memory
  type: project
  originSessionId: 4b0907d9-32b8-4c00-a286-fa51146be8e3
  modified: 2026-07-20T13:58:43.707Z
---

Implementado 2026-07-20 en `BP_BreathSensor_V2` (Content/SoulCharger/Stages/Breath/). Spec del usuario: cada sostenida de `bInhaling` ≥4s (variable `ContinuousInhaleTime`) suma 1 a un contador; al llegar a `MaxBreathCount` (variable, default 5) el sensor desaparece y deja de funcionar, la esfera (`Box_Breath`) va a escala 0, funde a negro y el nivel reinicia. El conteo arranca recién cuando `BP_Instructions` llama `Sensor.StartBreathStage()` al terminar sus 5 páginas (no antes — durante las instrucciones el sensor ya está activo para calibración/preview).

**Reparto de responsabilidades** (deliberado, no arbitrario):
- **`BP_BreathSensor_V2`** — cuenta, se auto-oculta y se auto-detiene al completar. Es dueño de su propio apagado.
- **`BP_BreathStageManager`** (BP nuevo, colocado permanente en el nivel como `BP_IntroFade`) — escucha (por polling, no dispatcher) que el sensor complete, y orquesta lo que NO es responsabilidad del sensor: esfera a 0, fade a negro (reusa `BP_FadeSphere`), `OpenLevel` para reiniciar.
- **`Box_Breath`** — sigue siendo consumidor tonto, solo le agregamos que si `Sensor.bStageComplete` es true, prioriza escala 0 sobre su lógica normal.

**Por qué no un Event Dispatcher** (el plan original lo proponía): se cambió a polling porque es el patrón que YA usan `Box_Breath` y `BP_Instructions` en todo el proyecto para leer estado cruzado entre actores — nunca se probó un Event Dispatcher de BP acá, y el polling de un bool por frame no cuesta nada.

Detalle completo, variables, y gotchas de la sesión (paréntesis en type_id rompen el DSL, `find_node_types` no indexa variables recién creadas de otra clase) en los trackers de la skill: [[unreal-vr]] → `blueprints/BP_BreathSensor_V2.md`, `blueprints/BP_BreathStageManager.md`, `blueprints/Box_Breath.md`.

✅ **Validado end-to-end con el usuario en el visor (2026-07-20)**: log leído completo — 5× "Respiracion N/5" con detección de inhale/exhale estable, fade (`BP_FadeSphere` spawneado por el manager) ejecuta, `LogLoad: LoadMap` confirma el reinicio real del nivel ~2s después (coincide con `FadeDuration`), cero errores. Ciclo completo funcionando, no solo compila.

🔴 **Bug preexistente encontrado y arreglado en el camino (no relacionado con este sistema, pero bloqueaba probarlo):** `BP_Instructions` nunca rearmaba `bArmed` tras la primera página — el evento `Completed` del trigger estaba sin cablear. Cualquier página posterior que dependiera de sostener el trigger quedaba permanentemente estancada. Detalle completo en `instructions-widget.md`.
