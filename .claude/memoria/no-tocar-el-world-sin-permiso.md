---
name: no-tocar-el-world-sin-permiso
description: "Nunca borrar, reemplazar ni recolocar actores del nivel sin que Beltrán lo pida explícitamente; \"limpiar el blueprint\" es el BP, no el editor"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 32c11e2c-d7e5-43b0-bceb-03f6f13bc78d
  modified: 2026-08-17T10:43:45.768Z
---

**Regla precisada por Beltrán (2026-08-17): COLOCAR sí, SACAR se pregunta.**
- ✅ **Agregar** un actor al nivel: adelante, sin preguntar.
- 🔴 **Eliminar, reponer (borrar+recolocar) o recolocar** algo que ya está: **pedir permiso siempre.**
- Y cuando pide *"limpia y ordena el blueprint"* se refiere **al Blueprint en el que estoy trabajando**: nodos huérfanos y variables que ya no se usan. No al editor, no al nivel.

**Why:** el 2026-08-17 perdió los valores de la viñeta que había afinado a mano, dos veces. Una porque saqué y repuse el `BP_Director_Movement` por decisión propia (para arreglar un componente que en la instancia estaba vacío), y otra porque un `execute_tool_script` fallido disparó un Undo que borró el actor y lo repuse heredando del CDO. En los dos casos la instancia nueva llegó con los defaults del Blueprint y le pisó el trabajo de ajuste. Él ajusta en la instancia mientras yo trabajo, en paralelo, así que cualquier reposición le borra lo suyo.

**How to apply:**
- Reponer un actor, `remove_from_scene`, mover o recolocar algo del nivel → **pedir permiso primero**, explicando por qué hace falta.
- Antes de cualquier tanda que pueda tocar el nivel, leer los overrides de la instancia; si igual hay que reponer (con permiso), **subir esos valores al CDO primero** para que la instancia nueva nazca con ellos.
- El canario de actores (contar antes y después) sigue siendo obligatorio: es lo que detecta el daño de los Undo. Ver [[script-que-falla-borra-el-nivel]].
- Sus ajustes de instancia son **datos de autor**, no valores de prueba: no sobrescribirlos ni "normalizarlos" nunca.

**Ampliación 2026-09-04 — la forma en que rompí la regla sin querer, y las dos reglas duras que salieron:**
Buscando "mis cubos de prueba" filtré por `"StaticMeshActor" in refPath` y el filtro agarró también uno de Beltrán (label `Cylinder`): le cambié posición y escala. No fue una decisión, fue un filtro perezoso — la regla no se rompe solo por decidir tocar algo, también por no acotar a qué se le pega el script.
- 🔴 **Identificar actores por `ActorTools.get_label`, o mejor por el refPath que devolvió el spawn.** Nunca por substring del nombre de clase: `add_to_scene_from_asset(name=...)` NO nombra el actor (el interno queda `StaticMeshActor_N`, con índices reciclados); el `name` va al label.
- 🔴 **No hay Undo por MCP** (probados `Undo`/`UndoTransaction`/`EditorUndo`/`ExecuteConsoleCommand`: no existen) y `load_level` se niega si el nivel tiene cambios sin guardar. O sea: **un cambio de nivel equivocado no lo puedo revertir yo.** Por eso: guardar los ASSETS por ruta explícita apenas están listos (así descartar el nivel entero no cuesta trabajo), NO guardar el nivel, y avisarle enseguida para que él lo reabra descartando cambios.
- Y decírselo de entrada, en el primer mensaje después del error, no al final del informe.
