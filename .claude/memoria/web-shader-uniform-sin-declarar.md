---
name: web-shader-uniform-sin-declarar
description: En el prototipo web (three.js), un uniform usado sin declarar rompe el material en silencio (negro o invisible); verificar renderer.info.programs antes de publicar
metadata:
  type: feedback
---
Dos veces seguidas (2026-09-29, v9 y v10 del prototipo) agregué un uniform a un ShaderMaterial y lo usé sin declararlo en el GLSL: el interior del Hall quedó negro y después desaparecieron las partículas. Beltrán lo vio antes que yo. Mi prueba no lo cazó porque solo miré la etapa que había tocado.

**Why:** three.js no lanza excepción; el programa no compila y el objeto deja de dibujarse. El chequeo de sintaxis de JS y la lectura de consola después de cargar no alcanzan.

**How to apply:** después de tocar cualquier shader del prototipo, recorrer la obra entera con `SC.seek` (para que compilen todos los materiales) y revisar `renderer.info.programs.filter(p => p.diagnostics && !p.diagnostics.runnable)` = []. Recién ahí publicar. Relacionado: [[estado-2026-09-29-guion-v5]].
