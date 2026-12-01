---
name: mate-suave-color-no-valor
description: "Beltrán 23-11: lo que hice 'se ve demasiado brillante y metálico'; las refes son mate, suaves, con colorido elegante. Mate = la forma cambia de COLOR, no de valor"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 117d6936-44cf-4a76-b9b2-f47892feb3a0
  modified: 2026-11-23T20:58:03.726Z
---

Lo que se lee como metal en un material sin brillo:
- mucho contraste de valor dentro de una lámina;
- una banda de terminador marcada;
- pliegues finos de la normal leídos con una rampa dura (vetas como de metal cepillado);
- sombras que se van a oscuro (marrón, lila sucio).

Lo que pide (las referencias del campo de Attracting, en la línea de Breath, Heart y Draw):
- luz casi de cielo: muy envolvente, sin terminador, sin brillo de borde;
- la variación es de COLOR: del lado del sol durazno → crema; del lado contrario rosa-lila casi igual de claro; pliegues coral cálido (nunca oscuros); bordes crema que se calientan a naranja a contraluz (transmisión fingida);
- la normal del sombreado se acerca a la forma grande (~0,55) para que los pliegues chicos no hagan vetas;
- clave alta: en las referencias la luminancia va de 114 a 212, sin oscuros.

**Calibración medida (23-11, `tools/arbusto_attract/color_match.py`, CIELAB por zonas).** Objetivos tomados de las referencias:

| Zona | L* | C* | Tono h |
|---|---|---|---|
| Pliegue | 49–55 | 29–34 | ~30° |
| Cuerpo | 62–65 | 29–32 | ~35° |
| Lado iluminado | 73–77 | 28–33 | ~48° |
| Rango de tono en los arbustos | | | 22–51° |
| Luz máxima (p95) | ~80 | | |
| Cielo arriba | | | lila |
| Horizonte | 73–81 | 25–34 | durazno |

- Paleta del lab ajustada a eso: el pliegue y el cuerpo coinciden; el lado iluminado sigue con menos saturación (C 21).
- Ojo: mirar solo la mediana dio un terracota parejo. Hay que medir también el RANGO de tono y de saturación. Y cuidado con pasarse: se puede terminar en "naranja con manchas magenta".

**23-11, "se ve muy opaca":** calibrar contra los píxeles más oscuros de la referencia dio arcilla. La referencia es LUMINOSA: tiene luz propia, como un pétalo a contraluz. Lo que funcionó (`bushShade` en `web/arbusto-lab/main.js`):
- los valores se mantienen altos y la saturación SUBE hacia la sombra;
- transmisión fingida: las caras que dan la espalda al sol se encienden en durazno cuando se mira hacia él, más en los bordes;
- pliegues coral vivo (#d86e62), no marrón;
- sol bajo DE FRENTE a la vista (contraluz, como en las referencias);
- casi sin compresión de brillos al pasar a pantalla.

Sigue siendo opaco.

**23-11: "colorear como si le llegara luz, que se note un sombreado; es colorear CADA PLANTA"** → estudio de Fable (`docs/arbusto-attract/ESTUDIO-SOMBREADO.md`).
- Modelo C, ya integrado en `web/arbusto-lab`: la luz se calcula a ESCALA DE LA PLANTA. Se combinan una normal radial desde el centro de la instancia (normalizada por su radio y su media altura, que viajan en la instancia), un barrido a lo largo de la luz, la normal de la lámina con poco peso (0,2) y el cielo.
- Terminador muy ancho; rampa de sombra rosa → cuerpo coral-durazno → durazno-crema; pliegues multiplicados por un tinte cálido; transmisión en los bordes a contraluz.
- Medido: el rango de L* de la planta es 28, contra 29 de la referencia (antes era 12). Paleta `peach2`.

**Why:** lo dijo al ver el laboratorio y las maquetas del estudio (23-11), que usaban la rampa de Alma con terminador y contraste.
**How to apply:** en cualquier objeto o entorno nuevo de esta estética (arbustos de Attracting, V7), partir de `bushShade` en `web/arbusto-lab/main.js` y no de la rampa de 3 tonos con terminador. Relacionado: [[attracting-jardin-arbustos]], [[entorno-elegante-lecciones]].
