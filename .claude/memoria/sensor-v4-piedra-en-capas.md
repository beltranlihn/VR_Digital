---
name: sensor-v4-piedra-en-capas
description: "2026-11-21: sensor único Breath/Heart APROBADO (v4 'piedra en capas' + ondas finas + armado de 1,5 s en 5 piezas); paquete listo para el Director, pero se pasa SOLO cuando Beltrán lo diga"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-21T22:45:14.271Z
---

El sensor nuevo de Breath (estómago) y Heart (pecho) quedó **aprobado** el 2026-11-21. Beltrán: "Super".
- **Forma**: un solo guijarro de 116 × 93 × 44 mm partido por juntas inclinadas, como estratos:
  - el agarre azul grisáceo, con la cinta de luz en su hendidura;
  - el cuerpo blanco cálido;
  - la pieza de contacto azul pálido, con el centro saliente lechoso y su anillo de luz.
- **Ondas finas**: 6 anillos con la forma de la lente, que se apagan a ~6 cm (pidió no más de 10).
- **Armado "transformer" de 1,5 s**: base → mitades del cuerpo → mitades de la tapa; nacen, crecen, encajan con rebote y al final se enciende la luz.

**Todo el paquete** (archivos, medidas, colores de los materiales, parámetros de las ondas, tabla de tiempos y curvas del armado, y el plan para Quest) está en el tracker `.claude/skills/blender-3d/assets/bio-stones.md`, sección **"📦 PAQUETE PARA EL DIRECTOR"**.
- El generador es `VR_Test/Saved/ClaudeScripts/BioStones/scripts/gen_sensor_v4.py`. Se espeja en `tools/bp_fuentes/BioStones/` con `/commit`.
- El `.blend` es `Sensor_v4.blend` y el video es `renders/sensor_v4_armado.mp4`.

**Why:** Beltrán dijo *"guarda la memoria… para pasárselo al director más adelante cuando yo te diga"*.
**How to apply:**
- **No mandarlo al Director por iniciativa propia.** Cuando Beltrán lo pida, pasar al Director la sección del tracker. La sesión "Director" está en `list_sessions`; solo sesiones de este proyecto ([[comunicar-solo-con-sesiones-del-proyecto]]).
- Reemplaza a `SM_BioSensor_SC` en los dos rigs.
- Material: modelo mate de Alma ([[alma-lab-webgpu]]).
- Contexto de la dirección de arte: [[direccion-de-arte-objetos-2026-11-21]] y [[objetos-no-figurativos-y-mostrar-solo-el-objeto]].

**📦 LISTO PARA IMPORTAR (11-22, pedido de Beltrán):** `VR_Test/Saved/ClaudeScripts/ParaImportar/SensorBio/`.
- Contiene el SK con 5 huesos, las tomas armado (1,5 s) y desarmado (1,2 s), el SM armado, las ondas en baja, las texturas BC/N/M y un `LEEME.md` con todo.
- Cuando Beltrán hable con el Director, el Director importa desde esa carpeta siguiendo el LEEME. Beltrán le explica él mismo la integración.
