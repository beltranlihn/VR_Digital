---
name: prototipo-web-sigue-a-unreal
description: Regla de Beltrán (2026-09-29) para TODAS las sesiones: el prototipo web narrativo sigue a Unreal; quien cambia un mesh o una interacción de la obra avisa a Narrativa, y Narrativa lo integra
metadata:
  type: feedback
---
El prototipo web narrativo (`web/prototipo-narrativo/`, procedimiento en su README.md) se mantiene al día con Unreal: todo mesh o interacción que cambie allá y aparezca en la obra se integra también acá.

**Why:** Beltrán usa el prototipo para decidir tiempos y narrativa; si queda atrás de Unreal, decide sobre algo que ya no existe.

**How to apply:**
- **Sesiones de etapa o de modelado** (Breath/ENTERING, Heart/RECOGNIZING, Mind/LOVING, Secuencer/ATTRACTING, Drawing/SURROUNDING, Mesh 3D): al cambiar un mesh o una interacción, mandar a **Narrativa** un aviso de 1-2 líneas (qué cambió; para un mesh, el asset y la ruta del .blend, escala/pivote/slots). Cambios solo de rendimiento sin efecto visual: mencionarlos, no hace falta más.
- **Narrativa** integra: mesh → `blender -b <.blend> --python .claude/skills/blender-3d/scripts/export_glb_web.py -- web/prototipo-narrativo/modelos/<SM>.glb`, publicar el `.glb.json` (los artifacts no sirven .glb) y su `install…()` en world.js con el provisorio de respaldo; interacción → en guion.js/timeline.js; anotar en la tabla del README.
- Integrado a la fecha: SM_ChargeRing_SC; SM_QuestCtrl_SC (mando nuevo, v17: sensor + fantasmas; en Blender el mando ya mira bien, sin girarlo); ENTERING (aliento, polvo, valle) y LOVING (FluidTop) del 2026-09-29. Paleta 3D (v18, por proximidad; sin íconos); SM_BioSensor_SC (v21: ENTERING y RECOGNIZING, mano + fantasma, aros al apoyarlo). Pendiente: Hall. Cola del editor (22:xx): Mesh 3D importando QuestController → después Drawing integra el mando al dibujo.

Relacionado: [[narrativa-orquestador-manda]], [[web-shader-uniform-sin-declarar]], [[estado-2026-09-29-guion-v5]].
