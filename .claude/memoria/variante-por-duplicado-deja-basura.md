---
name: variante-por-duplicado-deja-basura
description: "Beltran rechaza los BP que exponen variables que no hacen nada. Duplicar un BP para hacerle una variante es comodo para mi y caro para el: hereda decenas de perillas muertas"
metadata:
  type: feedback
---

Cuando haga falta una **variante** de un Blueprint existente (el haz de luz en version negra, por ejemplo), la salida facil es duplicar el BP y cambiarle el material. Beltran lo rechazo explicitamente: *"hay un suelo, infinitas variables que no son de este BP"* (2026-09-04).

**Why:** el duplicado hereda TODAS las perillas del original — en `BP_ShadowShaft_SC` eso fueron 7 categorias completas (pozo de piso, fuente, laser, MPC, gradiente, wobble, autofloor) que en un cono negro no hacen absolutamente nada. Beltran autora **mirando el panel de detalles** (ver [[beltran-autora-mirando]]): una variable que no hace nada no es neutral, es ruido que lo obliga a probar para descubrir que no sirve. Lo mismo vale para las variables que quedan muertas cuando una mecanica se reemplaza — el estudio de sombra conservo las 12 de la sombra falsa que ya no se usaba.

**How to apply:**
- Antes de duplicar, preguntarse si la variante necesita el 80% del original. Si no, **BP propio y minimo** (regla ya conocida: [[bp-minimo-disenar-antes-de-construir]]).
- Si el duplicado es la via correcta, **borrar las variables y funciones que no aplican** como parte del mismo trabajo, no como limpieza posterior.
- Cuando una mecanica se reemplaza dentro de un BP (la sombra plana por el haz volumetrico), **borrar las variables de la mecanica vieja en la misma pasada**.
- Y componentes: apagar un componente por visibilidad es un parche; si el diseno ya no lo incluye, sacarlo del BP.
