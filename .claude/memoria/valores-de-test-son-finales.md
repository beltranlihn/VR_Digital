---
name: valores-de-test-son-finales
description: "Los valores que Beltrán deja en cada nivel de test de etapa (paletas, colores, instancias) son los FINALES que van al proyecto final"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-30T00:34:49.682Z
---

Beltrán, 2026-09-30: "todos los valores que yo dejé en esta etapa (paletas de colores, etc.) son los que van a quedar en el proyecto final". Va a hacer una pasada por cada nivel de test de etapa (L_TBTest_SC = Surrounding/dibujo, Test_Entering, Test_Heart, Test_Fluid, Test_Sequencer, Test_Hall…) y lo que quede ahí es lo que se lleva al nivel final.

**Why:** él autora mirando en el editor/visor ([[beltran-autora-mirando]]); los valores de instancia de esos niveles son la versión aprobada, no los defaults de los BPs.

**How to apply:** al armar el nivel final o portar una mecánica, copiar los valores de la INSTANCIA del nivel de test (diffear instancia vs CDO, ver [[instance-editable-nace-en-cero]]), nunca los defaults. Ninguna sesión pisa ni "limpia" valores de esos niveles ([[no-pisar-valores-del-editor]]); sus niveles los guarda él. El prototipo web también toma esos valores como canónicos ([[prototipo-web-sigue-a-unreal]]).

**Excepción (Beltrán, 2026-09-30):** los valores que son **andamio de prueba** no son finales. Ejemplo: la espera de 3 s de la paleta del dibujo era solo para diagnosticar que la animación no se veía si ocurría apenas cargado el nivel; en la obra no va. Antes de copiar un valor raro (esperas, flags, tiempos acortados), preguntarse si es autoría (estética, tiempos de la experiencia) o un parche de test, y decidir como director. Ver [[noche-2026-09-30-director-general]].
