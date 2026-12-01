---
name: medir-a-la-segunda-hipotesis
description: "Ante un defecto que Beltran percibe, la SEGUNDA hipotesis no se prueba: se instrumenta. Y cuando lo que reporta es un tamano o una apariencia, medir las DOS cosas que estan en cuadro, no solo la que el nombra."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 07978b97-38fa-41ef-8c17-798f89f083c9
  modified: 2026-09-24T14:42:22.061Z
---

**La regla: una hipotesis fallida es informacion; dos seguidas son una senal de que estoy adivinando.**
A partir de la segunda, dejo de proponer causas y pongo un `PrintString` con nombre, le pido a Beltran UNA
pasada, y **leo yo el log** de `VR_Test/Saved/Logs` con un script. Es barato y cierra la pregunta.

**El caso que lo fijo (2026-09-24, el punto del puntero).** Beltran: *"el punto se ve mas grande cuando
choca con una esfera lejana"*. Mis dos primeras respuestas fueron hipotesis y las dos fallaron:
1. la fuente de la posicion de la camara (la cambie de `GetPlayerCameraManager` al `CameraComponent` del
   pawn) — no era;
2. que fuera contraste y no tamano (baje la opacidad) — tampoco.

Recien a la tercera instrumente. **2232 muestras** dijeron que el tamano angular del punto era **21,3 mrad
constante entre 99 y 382 cm**, o sea invariante al 0,5 %. El punto nunca crecio.

🔑 **Lo que cambiaba era la ESFERA**, que si encoge con la distancia. Beltran estaba leyendo la **proporcion**
entre las dos. Su propia descripcion lo decia y no lo escuche: *"cuando ya la agarro y se empieza a acercar,
vuelve a achicarse el punto"* — eso no describe al punto, describe a la esfera creciendo.

**Why:** las tres respuestas (dos mias y la suya) dieron por hecho que el objeto que cambiaba era **el que
nombraba el reporte**. Un reporte de percepcion nombra lo que molesta, no lo que varia.

**How to apply:**
- Ante *"se ve mas grande / mas chico / distinto"*, medir el tamano angular de **las dos cosas que comparten
  el cuadro**, no solo la mencionada.
- Ante un valor aleatorio que sale **constante y ademas justo en un extremo del rango**, no es mala suerte:
  es el default de algo que no se ejecuto (ver gotcha 371).
- El instrumento se valida antes de creerle: [[debugging-instrumento-sin-validar]]. Ese mismo dia
  `find_actors(name="Sensor_Soul")` devolvio vacio y le crei — habia un actor colocado y entregue un
  puntero invisible por eso.

Relacionado: [[buscar-por-sintoma-no-por-hipotesis]] · [[iterar-en-vivo-con-beltran-en-visor]] ·
[[verificar-estado-estable-no-spawn]] · [[debugging-instrumento-sin-validar]]
