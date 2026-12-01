---
name: bp-una-responsabilidad-pawn-liviano
description: "Preferencia de arquitectura del usuario: cada sistema en su propio Blueprint, mantener el VR Pawn liviano — no llenarlo de lógica."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 4b0907d9-32b8-4c00-a286-fa51146be8e3
  modified: 2026-07-22T10:04:44.208Z
---

El usuario prefiere **cada sistema/mecánica en su propio Blueprint** (actor o componente) y mantener el **VR Pawn liviano** — que el pawn NO acumule la lógica de las mecánicas.

**Why:** En su proyecto de dibujo anterior (el TiltBrush propio) **sobrecargó el VRPawn** metiéndole toda la lógica de los pinceles y quedó un desorden difícil de mantener ("cargué mucho el VR Pawn... no llenar el VR Pawn de mierdas"). Confirmó explícitamente que prefiere el enfoque de separar responsabilidades.

**How to apply:** Al armar una mecánica nueva, crear un **BP dedicado** para ella (como ya se hizo con `BP_BreathSensor_V2`, `BP_HeartSensor`, `BP_BreathStageManager`, etc. — ver [[soul-charger-stages-progress]]). El pawn solo maneja input/posesión y **delega** (spawnea el actor de la mecánica y le llama Start/End, o expone la punta/mano que el otro BP lee). Nueva mecánica = nuevo BP, NO más nodos en el pawn. Esto aplica directo al futuro sistema de dibujo de Movement (ver [[movement-drawing-system]]): el `BP_Stroke` hace toda la geometría; el pawn solo dispara y provee la posición de la mano.
