---
name: instrumento-saturado-no-mide-costo
description: "Con todos los modos pegados al cap de vsync, las restas entre modos no miden costo; la inversion (el modo que dibuja menos mide mas) es la prueba dura, y la repetibilidad de una pasada NO es la incertidumbre de la comparacion"
metadata:
  type: feedback
---

# Un instrumento SATURADO no mide costo, aunque los numeros se vean finos

2026-09-26, midiendo la malla del enfoque C: modo 0 (esferas + malla) **14,00 ms**,
modo 5 (solo esferas) **14,23**, modo 3 (nada) **13,90**. El resumen imprimia
"resolucion del instrumento: **0,02 ms**" y la cuenta "cuesta TODA la tecnica: 0,10 ms".
Tentador: 0,10 es 5x la resolucion, parece un costo medido. **Es ruido.**

**Por que:** los tres modos caen en una franja de 0,33 ms pegada al cap de 72 Hz (13,89 ms).
Ahi el numero lo fija el vsync, no el trabajo. Y la prueba dura es la **INVERSION**: el modo 5
dibuja **menos** que el modo 0 y mide **mas**. Eso es fisicamente imposible → lo que separa a
los modos no es costo.

🔴 **La trampa fina: "resolucion" medida como repetibilidad de UNA pasada no es la
incertidumbre de la COMPARACION.** Dos pasadas del mismo modo repiten en 0,02 ms porque el cap
las clava en el mismo lugar; eso no dice nada sobre cuanto se puede confiar en la diferencia
entre dos modos distintos. La cota honesta de incertidumbre es el **ancho de la franja**, o
directamente el tamaño de la inversion. Emparenta con [[filtro-de-medicion-tambien-es-hipotesis]]
y [[linea-de-base-son-dos-pasadas]].

**Que se puede afirmar igual, y es lo que importaba:** el cuadro entra en presupuesto en todos
los modos, o sea corre a 72 Hz. El margen que sobra queda sin medir.

**Como salir del cap si hace falta el numero:** subir la carga **por igual en las dos fases**
(p. ej. `vr.PixelDensity 1.4`) y repetir el mismo A/B. Nunca comparar una fase capada con una
que no lo esta.

✅ `resumen_modos.py` ya trae el **guardia de saturacion**: detecta la franja pegada al cap y la
inversion, y en vez del veredicto viejo (que afirmaba "la tecnica ES el problema", texto heredado
de otro escenario) dice que el instrumento no sirve para medir costo ahi.
