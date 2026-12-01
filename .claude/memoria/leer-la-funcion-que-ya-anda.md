---
name: leer-la-funcion-que-ya-anda
description: "2026-09-03: seis horas perdidas en el input del dibujo por leer la TABLA RESUMEN de la doc en vez del grafo de la función que ya funciona en visor; y los 4 errores propios que compilaron en silencio esa jornada"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 23cf0f4c-da35-4ef8-ac4d-63ee9a9afc07
  modified: 2026-09-03T13:32:54.139Z
---

Para montar el dibujo en un pawn nuevo hacía falta que un actor del nivel recibiera el gatillo. En el proyecto **ya existe** una función que hace exactamente eso y está probada en gafas: **`BP_Sensor_Soul.EnsureInput`** (7 nodos). En vez de leerla, me guié por la tabla resumen de `references/assets-existentes.md`, que además está equivocada en dos puntos. Resultado: **seis horas y cinco pasadas de visor de Beltrán**. Cuando finalmente leí `EnsureInput`, el bug apareció en un minuto.

**Why:** una tabla resumen dice *qué* asset se usa, no *cómo* se cablea. Y en este proyecto el input es frágil y nadie recuerda por qué anda el que anda (ver [[no-pisar-valores-del-editor]] y la nota de "NO TOCAR LOS IMC"). El grafo que corre en el visor es la única fuente de verdad.

**How to apply:** ante *"necesito input / grab / puntero / fade"*, el primer paso es **`read_graph_dsl` de la función del BP que ya lo hace andar**, y copiarla nodo por nodo. La doc sirve para saber **qué** BP mirar, no para reemplazar la lectura.

## Los 4 errores propios que compilaron limpio y no dieron ni un warning
Todos míos, todos en esa jornada, todos silenciosos:
1. 🔴 **Un argumento posicional en una función miembro cae en el pin `self`.** `(Input|EnableInput pc)` puso el PlayerController en el pin **`self`** (que espera el *Actor*) y dejó `PlayerController` **vacío** — y tipa bien, porque un PlayerController *es* un Actor. La forma correcta es la del sensor: `(Input|EnableInput self pc)`. **Consecuencia: el actor nunca entró en la pila de input.**
2. 🔴 **Un pin de exec de ENTRADA acepta varias conexiones.** Al reconectar `InitDraw` después del Delay dejé el cable viejo puesto → el `BeginPlay` se cerró en **bucle** (se veía en el log: el print cada 0,2 s) y cada vuelta re-spawneaba el canvas, borrando el dibujo. El `read_graph_dsl` lo mostraba como una cadena **lineal**.
3. **El índice de pin de un parámetro no es 1, es 2**: en una llamada a función propia, el pin 1 es `self`. Escribí el literal `true` en `self` y el parámetro quedó en su default.
4. Le creí a `get_properties` cuando devolvió `mappings: []` en `IMC_Weapon_Right`; el binario grepeado **sí tiene** `OculusTouch_Right_Trigger_Click`. Con eso afirmé, falso, que `IA_Shoot_*` no estaba mapeada.

👉 **La defensa única para los cuatro: después de tocar un grafo, verificar los PINES con `get_node_infos`, no el `read_graph_dsl`.** El read miente por diseño (inlinea puros, oculta ramas, y **etiqueta funciones propias como si fueran de otro Blueprint** — mostró `Class|BPSensorSoul|DrawPress` y `Spline|AddPoint` para funciones locales correctas). Es la misma familia que [[verificacion-post-write-y-asercion-espacial]] y [[dsl-colision-nombres-funcion]].

💡 **Y lo que sí funcionó como método**: prints con NOMBRE y una pasada de Beltrán. `RIGDRAW INIT` + el orden de `PIE: Server logged in` en el log probaron en 10 segundos que el `BeginPlay` del actor corre **antes** de que exista el PlayerController; y 944 líneas de `RIGDRAW AX 0.0` probaron que **las teclas XR no llegan al buffer clásico** (`IsInputKeyDown`/`GetInputAnalogKeyState` siempre 0 para el mando) y que el poll de tecla no es una vía. Ver [[iterar-en-vivo-con-beltran-en-visor]].

🔁 **Recurrencia 2026-09-27 (2ª vez, y esta vez me lo tuvo que decir Beltrán).** Las esferas de
malla se veían planas. Vi que su `Custom` cerraba con un **half-lambert** (`dot*0.5+0.5`),
decidí que esa curva era el problema y **hice dos cirugías de material** (luz de 3 puntos +
Fresnel de borde, después un camino de luminancia) sin mejorar nada. Recién cuando él escribió
*"Ya lo habíamos construido en las esferas originales que tenían el material de raymarch"* fui a
leer `M_SlotChain_SC` — y usa **exactamente el mismo half-lambert y la misma dirección de luz**.
La curva nunca fue el problema: el raymarch **devuelve la normal** y resuelve la luz **por píxel**,
la malla la resolvía por vértice.

**Lo que más duele:** el síntoma que él dio la primera vez —*"solo se nota la deformación por el
contorno"*— **ya contenía el diagnóstico**. Silueta sí (los vértices están desplazados) y sombreado
no es la firma exacta de algo resuelto por vértice. Lo leí como "falta contraste" y me fui a la
curva.

👉 **Dos reglas concretas que salen de esto:**
- Cuando lo nuevo es un **port** de algo que ya existía y aprobado, el primer paso no es mirar el
  código nuevo: es **abrir el viejo y diffear**. La pregunta no es "¿qué está mal acá?" sino
  "¿en qué se diferencia del que gustaba?".
- **El síntoma del usuario es un dato técnico, no una queja a traducir.** "Se nota en el contorno
  pero no en la superficie" es información sobre *dónde* se evalúa algo. Antes de proponer un
  arreglo, preguntarme qué arquitectura produciría **exactamente** ese síntoma.
