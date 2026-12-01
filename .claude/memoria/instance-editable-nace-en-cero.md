---
name: instance-editable-nace-en-cero
description: "lo que está serializado en la INSTANCIA le gana al Blueprint — variables, componentes, transforms de componente y templates de child actor; TODO lo agregado al BP después de poblar el nivel llega incompleto"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e73baea3-4356-4aff-a748-295eb724a4ce
  modified: 2026-08-12T12:59:19.155Z
---

En Soul Charger, **toda variable instance-editable nueva nace en 0 / false / array vacío en los actores YA COLOCADOS**, aunque la clase tenga otro default. Los siete casos hasta el 2026-08-12: el bob de `BP_Walker` · `bIsHUD` de `BP_ProtoSoul` (la ameba no seguía la mirada) · `HallDuration`/`FinalDuration` del director (timer de 0 s = **no dispara nunca**, la obra clavada en el Hall) · `ClearFadeTime`/`TitleFadeOut` de la intro (fundido de duración 0 = **pantalla negra todo el rato**) · `ButtonDistance` · `MenuLabels` (los botones spawnearon **sin texto**).

**Why:** al colocar un actor, Unreal serializa las propiedades de ese componente/actor tal como estaban en ese momento. Cambiar el CDO después **no alcanza**. Y lo insidioso es que un 0 casi nunca da error: da un timer que no dispara, un fundido que no avanza, un array vacío. Se ve como "no pasa nada".

🆕 **Cosecha del 2026-08-18 (5 casos más en una sola jornada, todos en `BP_Bell` / `BP_Director_Movement`):** `HapticEffect` vacío → sin vibración · `AppearTime`/`LeaveTime` en 0 → el timbre aparecía de golpe · `FXReleaseFrac` en 0 → división por cero en la envolvente de la caminata · `TouchRadius` y `RingBrightness` con los valores viejos.
💡 **Defensa barata que salió de ahí:** cuando el 0 se usa como DIVISOR, envolverlo en `Max(x, 0.05)` en el grafo. No arregla el dato, pero convierte un crash o un salto instantáneo en algo degradado y visible.

🔴🔴 **El hermano peor, y es OTRO mecanismo: el *component instance data*.** No son variables, son **componentes**: un actor colocado **antes** de que el componente estuviera configurado conserva los **defaults del MOTOR**, no los del Blueprint, y Unreal los reaplica **después** del Construction Script. El 2026-08-18 el `RingW` de un `BP_Bell` colocado tenía **`WidgetClass = None`** (el anillo se veía perfecto en el viewport del BP y **no existía** en el nivel ni en PIE, sin un solo error), más `DrawSize` 500×500 y escala 1,0 — un quad de **5 metros** donde debía haber 40 cm.
👉 **Ante "funciona en el Blueprint y no en el mundo", lo PRIMERO es diffear el componente de la instancia contra el del CDO**, no teorizar sobre renderizado (se perdió rato mirando blend mode, orientación y backface culling, que estaban bien). Detalle técnico en `references/gotchas.md` §129-130.

**How to apply:** al agregar una variable instance-editable → setear el CDO **y** cada actor colocado → **verificar con `get_properties` sobre la INSTANCIA**, nunca sobre la clase. Si su valor en 0 rompe algo en silencio, agregarle una aserción a `BP_SelfTest` (ya hay 4 de este tipo). Es un caso particular de [[soul-charger-declarado-no-aplicado]], pero tan repetido que merece su propia regla.

⚠ **Y al escribir sobre una INSTANCIA, un campo por llamada.** Un struct completo (`{"x":800,"y":800}`) aplica **sólo uno de los campos** sobre la instancia, aunque sobre el CDO entre entero (`gotchas.md` §116). El patrón seguro es: escribir campo a campo → releer → repetir hasta que coincida con el CDO.

## 🆕🔴🔴 Cosecha del 2026-08-19: la regla es MÁS GENERAL de lo que decía este archivo
Cinco bugs en una tarde, todos la misma cosa vista desde ángulos distintos. La formulación correcta es:

> **TODO lo que se agrega a un Blueprint DESPUÉS de que sus actores están colocados llega incompleto a las instancias.**

No son sólo las variables. Son, en orden de aparición ese día:
1. **Variables nuevas** → nacen en 0 / false / vacío (lo que ya decía este archivo).
2. **Componentes nuevos** → aparecen en las instancias, pero **con las propiedades de FÁBRICA**: se propagan en el instante del `add_component` y configurar el archetype después ya no las alcanza.
3. **Transform de componente** → ídem: rotación 0 y escala 1 en el nivel mientras el BP las tiene bien. Síntoma: *"en el BP se ven distintos y en el world todos iguales"*.
4. **`ChildActorTemplate`** → queda en `None`, **no es escribible por API**, y **vuelve a `None` en CADA compile del Blueprint hijo**. Y engaña: el preview del BP sí usa el template, así que se ve bien en el editor y falla sólo en Play.
5. **Actores hijos ya spawneados en el mundo del editor** → PIE los DUPLICA tal cual; no los re-crea del template. Son una copia más, y es la que se juega.

## Las dos defensas que de verdad funcionan
- 🔴 **Terminar la estructura del Blueprint ANTES de poblar el nivel.** Es la única prevención real.
- 🔴 **Cuando un actor es DUEÑO de otro (o de un componente), que IMPONGA el estado al adoptarlo**, en vez de confiar en lo heredado. Tres nodos en el `BeginPlay` del dueño vuelven el resultado independiente de las cinco copias **y** del orden de `BeginPlay`.
- 💡 **Y el diagnóstico que las caza en una corrida: loguear el CONTEO o el VALOR, no el paso.** `almas encontradas = 0` y `anillos registrados = 0` señalaron solos; un "arranqué" no habría dicho nada.
- 💡 Cuando el síntoma es visual, **leer el valor efectivo del MID** (`OverrideMaterials[0]` → `ScalarParameterValues`), no la variable del Blueprint: pueden discrepar, y mirar sólo la variable manda a buscar en la dirección contraria.

⚠ **Corolario de arquitectura:** el `ChildActorComponent` sufre los cinco modos a la vez porque mete tres saltos (componente → template → actor). Para componer piezas dentro de un actor **en desarrollo**, usar componentes nativos. Detalle en `references/gotchas.md` §159-173.

## 🆕 Cosecha del 2026-09-01 (7 casos mas, todos previstos y escritos a mano)
Al portar los botones y el timbre a zona de toque en caja: `TouchShape` nacia en **(0,0,0)** en las 4
instancias colocadas → caja de volumen cero → **boton muerto**; idem `bStopHand` en false y
`HandReturnSpeed` en 0. Se escribieron a mano en las 4 instancias + el timbre **antes** de probar,
por eso no costo nada.
👉 **La rutina que ya funciona**: agregar la variable → CDO → **recorrer las instancias colocadas en
un solo script** → releer con `get_properties` sobre cada instancia → recien ahi decir que esta hecho.
Con 4-5 instancias es un minuto; el costo de olvidarlo es una sesion de visor perdida.

⚠ **Y la colision entre esto y la autoria de Beltran**: el mismo dia el tenia `TouchShape.z` ya
afinado a mano en dos botones. Al agrandar la caja hubo que **preservar el plano que el habia
autorado** (el frente) y cambiar solo lo demas. Escribir la instancia entera con valores "limpios"
le habria borrado el ajuste. Ver [[no-pisar-valores-del-editor]].

## 🆕 Cosecha del 2026-09-03 (banco de pruebas de mandos) — y una CORRECCIÓN a la regla del struct
Al montar `BP_ControllerRig` en `L_XRTemplate` volvieron los dos mecanismos, con dos vueltas nuevas:
- **Variables agregadas después de colocar los actores**: `bCanDraw` nació en **false** (bloqueaba el dibujo entero), `DrawWidth` en **0** (trazo de ancho cero = invisible) y `DrawColor` en **(0,0,0,0)** (negro transparente). Tres formas distintas de "no pasa nada" en la misma tanda.
- **Componentes agregados después**: el `Breath` de la instancia derecha quedó con `staticMesh = None` y el `Marker` con escala 1 (esfera de **1 metro** en vez de 2 cm) y `castShadow = true`, mientras el CDO tenía todo bien.

🔴 **Corrección a la regla "un campo por llamada": depende del TARGET.**
- Sobre un **componente** de una instancia: el struct completo aplica **sólo el primer campo** (`relativeScale3D` quedó en `(0.02, 1, 1)` = 2 cm de ancho por 1 m de alto). Hay que ir campo por campo.
- Sobre una **variable del actor**: campo por campo **CORROMPE** el struct (un `LinearColor` quedó en `b = -nan`, que puede envenenar la malla). Ahí va el struct **completo en una sola llamada**, y así entró bien.
👉 En los dos casos, releer después. Y `BodyInstance.collisionEnabled` **no entra por ninguna de las dos vías** en una instancia (devuelve éxito y sigue en `QueryAndPhysics`): la salida que funciona es `SetActorEnableCollision(false)` en el `BeginPlay`, un nodo que además cubre todos los componentes del actor de una vez.

**Reincidencia 2026-10-01 (cara en una demo):** agregué 4 perillas instance-editable a `BP_Obra_SC` y solo les puse el default en el CDO. En la instancia del nivel quedaron en 0: la ameba del Hall se escaló a 0 y desapareció, y Alma quedó en tamaño 0 en resultados, frente a una visita. **Regla:** después de `add_variable` + instance-editable, escribir el valor **también en la instancia** (`set_properties` sobre `...PersistentLevel.<Actor>`), releerla y guardar el nivel. Nunca empaquetar sin leer el valor de la instancia.
