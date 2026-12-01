---
name: script-que-falla-borra-el-nivel
description: Un execute_tool_script que falla dispara un Undo que puede CRASHEAR el editor, no solo perder trabajo; materiales y niveles nunca dentro de un script
metadata:
  type: feedback
---

**El asesino es el UNDO, no el script.** Cuando un `execute_tool_script` falla, el log muestra `LogEditorTransaction: Undo Execute tool script` — y ese rollback es lo que rompe. Medido el 2026-09-25 construyendo `BP_TBStroke`: **dos crashes de Unreal, mecanismo idéntico**. Primero deshizo expresiones de un Material → `EXCEPTION_ACCESS_VIOLATION` en `UnrealEditor_MaterialEditor`. Después deshizo un nivel duplicado y a medio cargar → misma excepción en `UnrealEditor_RenderCore`.

**Why:** el rollback deshace estado pesado del editor que **otro subsistema todavía referencia** (el grafo del Material Editor, un world enganchado al renderer) sin avisarle a nadie. Con variables, funciones y `write_graph_dsl` el Undo es barato: en esa misma sesión varios scripts de ese tipo fallaron sin ninguna consecuencia.

**How to apply:**
- **Materiales y NIVELES nunca dentro de `execute_tool_script`.** `create_material`, `add_expression`, `connect_expressions`, `duplicate` de `.umap`, `load_level`, `add_to_scene` → cada uno en su **propia llamada directa** `call_tool`. Un fallo así es atómico, sin Undo multi-paso.
- En un script: lecturas y validación primero, mutaciones al final y baratas.
- 🔴 **Guardar después de CADA tanda que ande** (`save_assets` con rutas explícitas). El primer crash se llevó 38 variables y un componente por no haber guardado; el segundo costó **cero** porque cada paso estaba guardado.
- No reconstruir encima de un asset que acaba de sufrir un Undo: **borrarlo y recrearlo**. El primer crash pasó justo por eso (introspección de pines sobre un material recién revertido).
- `load_level` falla si el nivel **actual** tiene cambios sin guardar, y en un script ese fallo se vuelve el crash. Chequear `is_dirty` antes, y si está sucio **preguntar** en vez de guardarle el nivel a otro.

Detalle en `references/gotchas.md` §383-384. Relacionado: [[estado-2026-09-25-4a-pincel-tiltbrush]], [[no-tocar-el-world-sin-permiso]].
