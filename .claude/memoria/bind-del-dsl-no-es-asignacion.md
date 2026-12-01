---
name: bind-del-dsl-no-es-asignacion
description: "Un bind del DSL de Blueprints es una consulta diferida, no un valor: el nodo puro se re-evalua en cada uso y puede leer estado ya mutado"
metadata:
  type: feedback
---

El boton de undo **disparaba y no borraba**. `UndoPop` estaba escrito asi:

```
(bind _s (Array|Get historial I))        ; nodo PURO
(Array|RemoveIndex historial I)          ; <- corre PRIMERO
(IsValid _s (:"Is Valid" (DestroyActor _s)))
```

**El `Array Get` no corre donde esta escrito.** Un nodo puro se inlinea justo antes de cada nodo
impuro que lo consume, o sea **despues** del `RemoveIndex`. Para entonces el indice ya no existe →
`None` → `IsValid` falla → no destruye nada. La funcion se LEE perfecta y hace lo contrario.

**Por que importa:** yo leo el DSL como si fuera codigo secuencial y `bind` como una asignacion.
No lo es. Es un nombre para la SALIDA DE UN PIN, y el pin se consulta cuando hace falta.

**Como aplicarlo:** ante cualquier `bind` de un `Array Get` / `Length` / getter que aparezca
**antes** de un `Add`/`Remove`/`Clear`/`Set` sobre la misma fuente en la misma funcion, asumir que
lee el estado POSTERIOR. O se consume antes de mutar, o se guarda en una **variable** (impura).

**Y la firma del sintoma**, que es la misma de [[sonda-de-ejecucion-no-es-sonda-de-efecto]]:
la sonda prueba que la funcion CORRIO, los pines prueban que la llamada esta BIEN CABLEADA, y aun
asi no pasa nada. Cuando esos dos estan verdes, el sospechoso es **el orden de evaluacion**, no el
texto. Gotcha 409.
