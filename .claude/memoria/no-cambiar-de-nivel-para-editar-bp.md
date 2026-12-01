---
name: no-cambiar-de-nivel-para-editar-bp
description: "Beltrán 10-28: no cambiar de nivel para editar un BP; hacerlo con el nivel que él tiene abierto (manda sobre la regla 3 de CLAUDE.md)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca3a02ec-3605-46d9-b676-cdc939b77b3d
  modified: 2026-10-28T10:29:33.250Z
---

*"Pero no cambies de nivel. Hazlo en el mismo si es el mismo BP"* (2026-10-28, arpa en `Test_Harp`).

**Why:** cambiar de nivel le saca de donde está trabajando y probando, y el 10-27 un `load_level` mío descartó sus cambios sin guardar ([[load-level-descarta-cambios-del-usuario]]).

**How to apply:** los cambios de estructura de un BP (variables, funciones) se hacen con el nivel que esté abierto, aunque tenga el actor colocado. Para cubrir el riesgo que motivó la regla 3 (el reinstanciado se come el actor, gotcha 402): `is_dirty` + guardar antes, compilar sin errores, contar los actores después y no guardar el nivel si falta alguno. Para probar sin visor, poner las banderas de prueba en el CDO (no en la instancia de su nivel) y devolverlas al terminar.
