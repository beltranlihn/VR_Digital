---
name: cargar-por-etapa-no-cargar-y-esconder
description: "Beltrán 10-01: cada cosa se spawnea/carga cuando se necesita; nada de cargar todo al arranque y esconderlo (en Quest lo escondido igual cuesta)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-30T22:09:18.643Z
---

Regla de Beltrán (2026-10-01, ~00:00): "hay que procurar hacer muy bien el sistema de spawn de cada cosa. No solo cargar y esconder. Porque muchas cosas cargadas pero escondidas igual consumen." Y: "pensé que habíamos construido la obra así desde el principio pensando en optimizar para Quest. Es lo lógico."

**Why:** la Obra carga las 5 celdas al arranque y las apaga (SetVisibleInSceneCaptureOnly, sin tick ni colisión, audio en pausa). Fue mi recomendación del 09-28 para evitar tirones en las transiciones. Igual cuesta: Attracting da 66 fps en el recorrido y 72 sola. Además todo ocupa RAM, y lo cargado "nace" antes de apagarse (así salió el glitch de títulos y música al dar Play).

**How to apply:**
- Todo actor o nivel nuevo entra al mundo cuando su momento llega y sale cuando termina. Quien spawnea algo lo destruye (ver el aura de Alma).
- Para las etapas, el diseño pendiente es: la siguiente se carga en segundo plano (sin entrar al mundo), entra en el negro de la transición y la anterior se descarga. Los resultados que necesita el final se guardan antes de descargar.
- No proponer "cargar y ocultar" como solución de rendimiento.

Relacionado: [[noche-2026-09-30-director-general]], [[soul-charger-target-quest]].
