---
name: degradado-frecuencia-contra-tamano
description: "Bajar una perilla al extremo para tapar un sintoma visual puede matar el mecanismo entero — y la consecuencia vuelve semanas despues disfrazada de otro bug"
metadata:
  node_type: memory
  type: feedback
---

2026-09-24, el degradado del trazo. Beltran dijo *"se ve muy como manchas, tipo piel de tigre"* y yo baje `GradFreq` de 0.06 a 0.008. El sintoma se fue y lo di por resuelto.

**Pero 0.008 en espacio de mundo son 7,8 metros de longitud de onda, y un trazo mide 30-80 cm.** O sea que a lo largo del trazo el seno no variaba nada: cada trazo recibia **un unico valor de mezcla, uniforme**. El degradado habia dejado de existir — quedaba un trazo pintado del **promedio** de los dos colores.

La consecuencia volvio tres pasadas despues como *"elegi un color degradado naranjo y se ve amarillo"*: el promedio de verde y naranjo **es** amarillo. Y ataque ese sintoma dos veces mas (primero sospechando del espacio de color, despues subiendo la amplitud del lerp) antes de volver a leer el grafo entero y ver que el problema lo habia creado yo.

**Why:** el diagnostico del primer sintoma era correcto (frecuencia alta = repeticion) pero la solucion no lo era. Cuando una perilla hay que llevarla a un extremo para que algo se vea bien, **casi siempre el mecanismo esta mal elegido, no el valor**. La onda espacial nunca fue la herramienta correcta para "un degradado a lo largo del trazo": lo correcto era una rampa **normalizada al largo del propio objeto**, que no se repite y da los dos colores puros en los extremos.

**How to apply:**
- **Una frecuencia se juzga SIEMPRE contra el tamano de lo que pinta.** La pregunta obligatoria antes de tocar el valor: *sobre que eje varia esto, y cuanto varia en el rango que ocupa el objeto?* Si la respuesta es "casi nada", la perilla esta apagando la funcion, no ajustandola.
- **Si para matar un artefacto hay que llevar una perilla a un extremo, cambiar el mecanismo**, no el numero. Para algo que debe recorrer un objeto una sola vez, la forma canonica es un parametro normalizado 0..1 (`UV / Largo`), no una onda; y si hay que animarlo, **deslizar** la rampa acotada — un `frac` que envuelve deja una costura dura, que es el mismo artefacto de vuelta.
- **Guardar siempre contra el cero**: `max(Largo, 1)`. Los parametros de largo/tamano nacen en 0 y el primer frame divide por cero.
- Pariente de [[medir-a-la-segunda-hipotesis]] y de la 4a trampa de [[dibujo-nc-trampas-material-y-plantilla]] (leer la formula ANTES). Aca hubo **tres** pasadas de sintoma antes de releer el grafo.
