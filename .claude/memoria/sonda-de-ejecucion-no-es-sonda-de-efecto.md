---
name: sonda-de-ejecucion-no-es-sonda-de-efecto
description: "Un print que confirma que una linea corre no prueba que haya hecho efecto: hay que verificar el ARGUMENTO, no el paso"
metadata:
  node_type: memory
  type: feedback
---

Verifiqué en PIE que `InstallInput` corría —el `PrintString` salía limpio— y declaré el rig
instalado. En el visor no dibujaba. La llamada **sí se ejecutaba**, pero `EnableInput` tenía el
PlayerController en el pin `self` y el parámetro `PlayerController` vacío: se instalaba el input
**sobre el objeto equivocado**. Como un `APlayerController` es un `AActor`, el tipo calzó y el
Blueprint compiló sin una sola advertencia.

**Why:** una sonda puesta en la cadena de ejecución sólo prueba que el intérprete pasó por ahí.
No dice sobre qué objeto actuó, ni si el parámetro llegó. Compilar tampoco: el sistema de tipos
de Blueprint acepta un subtipo en el pin equivocado. Entre las dos verificaciones quedó un hueco
por el que pasó el bug entero, y costó un viaje al visor.

**How to apply:** para dar por verificada una llamada, mirar **los pines** con
`get_node_infos` — quién alimenta `self` y si el pin del parámetro tiene `connected_pins: []`.
Vale para toda función con target implícito (`EnableInput`, `AttachComponentToComponent`,
`SetVisibility`…). Y cuando la sonda deba probar efecto, que imprima **el resultado observable**
(el nombre del padre al que quedó colgado algo, el valor leído de vuelta), no un literal.
En el DSL el **primer argumento es el target**, así que `(Fn X)` sobre una función con parámetro
objeto casi siempre significa "target = X, parámetro vacío". Gotcha 394.

Relacionado: [[soul-charger-declarado-no-aplicado]], [[debugging-instrumento-sin-validar]],
[[verificar-estado-estable-no-spawn]], [[estado-2026-09-26-rig-autoinstalable]].
