---
name: no-reimplementar-scripts-de-la-skill
description: "Los scripts y referencias de la skill se copian TAL CUAL, no se reescriben de memoria — reimplementar clean_orphans.py \"a ojo\" borró la cadena de input de un Blueprint"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 5b390e6d-55f9-4d72-b47a-f5a4b1f23bd8
  modified: 2026-08-05T16:47:27.728Z
---

El 2026-08-05, corriendo la limpieza de huérfanos en el stage Touch, **reimplementé `clean_orphans.py` de memoria** dentro de un `execute_tool_script` en vez de copiar el archivo. Mi versión detectaba los nodos de entrada con un match por **subcadena** sobre `['FunctionEntry','Event','CustomEvent','Tunnel']`. Los nodos de Enhanced Input se llaman **`K2Node_EnhancedInputAction_N`** y **no contienen "Event"** → los tomó por huérfanos y **borró toda la cadena de input de `BP_AimBeam`**: los 2 eventos de trigger, sus 4 branches y las llamadas a `TryGrab`/`TryRelease`.

🔴 **El script del repo ya estaba bien**: su `ENTRY` es una tupla de prefijos `K2Node_*` que incluye `K2Node_EnhancedInputAction`. No había un bug en la herramienta — lo introduje yo al no usarla.

**Why:** la skill es la memoria acumulada del proyecto, con casos límite que ya costaron sesiones descubrir. Reescribir "lo mismo" de memoria tira esos casos límite a la basura y encima da la falsa sensación de estar usando la herramienta validada.

**How to apply:**
- Si la skill tiene un script (`scripts/*.py`) o una firma/receta en `references/`, **leer el archivo y copiarlo literal**. Adaptar solo el parámetro de entrada (el BP o el grafo objetivo).
- Lo mismo vale para las firmas de tools: usar `references/toolsets.md`, no la memoria de cómo se llamaban los pines.
- **Antes de correr algo destructivo sobre `.uasset`: commitear.** Fue lo que salvó este caso y el del nivel el mismo día.
- Respetar las redes de seguridad que el script ya trae: `clean_orphans.py` compara el DSL antes/después y devuelve `identical`. **Si sale `False`, NO guardar** — ahí fue donde se detectó el desastre.

Relacionado: [[debugging-instrumento-sin-validar]] (misma familia — el instrumento estaba bien y lo que fallaba era mi confianza sin verificar) y [[soul-charger-declarado-no-aplicado]].
