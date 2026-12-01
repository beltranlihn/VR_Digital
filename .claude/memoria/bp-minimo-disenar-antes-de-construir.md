---
name: bp-minimo-disenar-antes-de-construir
description: "Regla permanente de Beltrán (2026-08-18) — todo Blueprint se diseña ANTES de construirlo y se hace con la mínima cantidad de nodos, funciones y variables"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 349b4d49-7d90-4eb8-9ca9-3646ee5ab979
  modified: 2026-08-18T10:57:30.728Z
---

**De ahora en adelante, todo Blueprint y todo grafo se construye con la MENOR cantidad posible de nodos, funciones y variables.** Y antes de escribir el primer nodo hay que **analizar bien qué requiere, cómo se construye y con cuántas funciones** — tener claros los elementos mínimos y recién ahí ejecutar. Nada de inventar nodos y agregar piezas sobre la marcha.

Matiz explícito de Beltrán: **si hacen falta más variables para tener control, perfecto** — las perillas de autor no son grasa. Lo que sobra son las funciones-por-paso y el estado interno redundante. *"Si después lo necesitamos complejizar, lo complejizamos, pero a partir de la base de que tenemos que utilizar la menor cantidad de nodos para llegar al objetivo."*

**Why:** salió de [[BP_Bell]] (2026-08-18). Se construyó incrementalmente, pieza por pieza, y quedó en **22 funciones y 31 variables para un botón**. Beltrán lo leyó y listó en 9 líneas todo lo que el botón hace realmente — animación por cercanía, audios, material, hundido por hover, ring, háptica + detección de mano, animación de salida, destroy, señal a la puerta por tag. Su diagnóstico: *"Demasiada data para un simple boton"*. Tenía razón: el colapso identificado lo deja en **11 funciones** sin perder una sola funcionalidad, porque yo había hecho **una función por paso** en vez de una por responsabilidad.

Y no es sólo estética: un BP inflado **esconde bugs**. El bug del nodo podado (`AnyHandClose` como expresión dentro de un `return`, ver `references/gotchas.md` §125) sólo pudo existir porque había una llamada entre dos funciones que debieron ser una. Fundirlas lo elimina de raíz.

🔎 **Research en la doc de Epic (2026-08-18) — el matiz que NO hay que olvidar:** Epic **no dice en ninguna parte** que menos nodos sea más rápido. El coste real está en *"executing each individual node … is slower than executing a line of C++ … but once execution is inside a node, it's just as fast"* — o sea en el **salto entre nodos y en cuán seguido corre el grafo**, no en su tamaño. Y **Blueprint Nativization fue eliminada en UE5**, así que no hay atajo. 👉 **La regla se defiende por legibilidad, mantenibilidad y superficie de bugs — no por performance.** No venderla como optimización. Lo que SÍ es optimización medible: cachear pures compartidos y usar timers/delegados en vez de Tick. Todo en `references/bp-lean-construction.md` §(a0) y §(g).

**How to apply:**
1. Antes de construir: escribir la lista de **responsabilidades reales** (como hizo Beltrán) y mapear **una función por responsabilidad**, no por paso. Decirle el plan y recién ahí construir.
2. Separar variables **de autor** (instance-editable, las perillas que él pidió: tiempos, distancias, colores, audios, tags) de **estado interno**. Recortar sólo el estado interno; las perillas no se tocan.
3. Cachear los pures compartidos en vez de repetirlos — la palanca #1 de `references/bp-lean-construction.md`.
4. Sospechar de: funciones de 1-2 nodos, pares `X`/`ApplyX` que siempre se llaman juntos, dos bools que siempre valen lo mismo, y funciones que sólo se llaman desde un único sitio.

Relacionado: [[bp-una-responsabilidad-pawn-liviano]] (cada mecánica en su propio BP — sigue vigente; esto es sobre el INTERIOR de cada BP), [[no-reimplementar-scripts-de-la-skill]], [[buscar-por-sintoma-no-por-hipotesis]].
