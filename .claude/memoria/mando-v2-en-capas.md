---
name: mando-v2-en-capas
description: "2026-11-22: APROBADO (paleta B, blancos + divisiones oscuras) el motion controller en la línea 'piedra en capas' (MandoV2); solo gatillo, sin botón de Meta; ninguna división pasa por el gatillo; clip del gatillo apretándose"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-22T16:59:05.909Z
---

Beltrán pidió (2026-11-22) una propuesta del **motion controller** en la línea de diseño del sensor v4 y la paleta, con la punta del dibujo (la pelotita que flota adelante). Lo que le molesta del mando actual:
- no está hecho de piezas para un armado animado;
- tiene una parte negra;
- le faltan líneas que definan la geometría sin luz direccional.

**Reglas que dio al ver los borradores:**
- **Solo se usa el gatillo**: nada de botón de Meta ni joystick en la tapa.
- **Ninguna división pasa por el gatillo** (el botón).
- **El gatillo tiene que tener su animación de apretarse.**

Sobre la versión con tapa azul grisáceo, cinta de luz en la hendidura, mango blanco y pie azul pálido dijo *"por acá va súper"*. En otro mensaje de ese mismo rato dijo *"qué feo los colores; tonos blancos y divisiones más oscuras nomás"*. Se renderizaron las dos paletas para que elija mirando ([[pedida-ambigua-en-direcciones-opuestas]]) y **eligió la B**: solo blancos, divisiones gris oscuro y sin luz en la hendidura.

🟢 **APROBADO** el 2026-11-22 (*"Perfe, estamos con este modelo"*), después de ver el armado de 1,5 s y el desarmado de 1,2 s:
- piezas: pie → cáscaras → cuello → tapa → gatillo → emisor;
- la perla nace del emisor.

Paquete: `ParaImportar/MandoV2/` (LEEME).

**Dónde está:**
- Tracker: `.claude/skills/blender-3d/assets/mando-v2.md`.
- Fuente: `VR_Test/Saved/ClaudeScripts/MandoV2/scripts/gen_mando_v2.py`.

**Why:** misma dirección de arte que el resto de los objetos ([[direccion-de-arte-objetos-2026-11-21]]).
**How to apply:** sigue la misma cadena que el sensor y la paleta:
1. armado y desarmado de 1,5 s por piezas;
2. el hueso del gatillo con su toma de apretar;
3. el paquete en `ParaImportar/`.

Al Director solo cuando Beltrán lo diga.
