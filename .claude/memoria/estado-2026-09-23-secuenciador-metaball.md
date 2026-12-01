---
name: estado-2026-09-23-secuenciador-metaball
description: "2026-09-23: jornada entera sobre la estacion 12. Manana: BP_SlotChain_SC afinado entero. Tarde: BP_OrbDirector_SC (el director del look de las amebas) y la esfera anclada que ADOPTA centro y tamano de su gota en vivo (el flotar se mudo del shader al BP). Todo aprobado en el momento; NADA commiteado y el nivel SIN GUARDAR"
metadata:
  node_type: memory
  type: project
---

Jornada de iteracion en vivo con Beltran (el probaba con las gafas puestas y aprobaba cada paso). Todo sobre **`BP_SlotChain_SC` + `M_SlotChain_SC`** (`Core/Attracting/`), la estacion **`GAL_12`** de `/Game/TestMeshes`.

**Lo que quedo hecho y aprobado** (detalle canonico en el tracker `blueprints/BP_SlotChain_SC.md`):
- 🟢 El metaball ya **no bloquea el beam** (era su proxy: un convex hull de 120x340x120 sobre toda la fila).
- 🟢 **Pulso suave** (`PulseSmooth`), **tercer color que tiñe la gota que pulsa** (`ColorPulse`/`TintSpread`/`TintGain`), **variacion de tamaños**, **flotado por gota**, **onda de union sin direccion** (`Swell*`), **piso de tamaño** (`MinScale`), **`EndBoost`**.
- 🟢 **Slots invisibles en play** (`bHideInGame` en `BP_SeqSlot_SC`, default false = obra intacta) y **esferas ancladas al centro del blob** (`OrbZOffset` en `BP_Sequencer_SC`, default 12 = obra intacta).
- 🟢 **Los blobs siguen a los slots**: `PushCenters` en el Tick + el CS del slot le avisa al chain (asi Beltran explora formas moviendo slots en el viewport).
- 🟢 Arco final: circulo de **radio 70 cm** con centro 30 cm delante del pawn, 126° (±63°), paso 18°; slots centrales a 1,00 m.

🔴 **Nada commiteado y el NIVEL SIN GUARDAR** (las ~15 perillas de la instancia y las posiciones de 9 actores viven en `TestMeshes`).

## Tarde: **`BP_OrbDirector_SC`** — el director de la repartija de amebas
Pedido textual: *"es como un director de la repartija de amebas… variables que se actualicen en tiempo real en el editor para jugar con la estetica y definirlo como arte"*. Detalle canonico en el tracker `blueprints/BP_OrbDirector_SC.md` y el mapa de perillas en `docs/historia/AJUSTES-ESTETICOS-ATTRACTING.md`.

- 🟢 **Un actor (`GAL_12_OrbDirector`) decide el look de TODAS las esferas** — paleta, `Seed` (baraja), rango de tamanos, cuanto y a que ritmo flota cada una, `WobbleAmount`, `Brightness` — y **lo dibuja en el viewport sin dar play**, una previa por ancla `orb_attracting`.
- 🟢 **La previa y las esferas reales llaman a la MISMA funcion `ApplyLook`**: lo que ve Beltran es lo que suena. `BP_SoundOrb_SC.Setup` termina buscando al director; si no hay (la obra), el `Cast` falla y **no cambia nada**.
- 🟢 Material tipo Alma: `M_SoundOrb_SC` (duplicado de `M_ProtoSoul`) sobre `SM_AlmaSphere`, con `PhaseSeed` = indice para que ninguna ameba se deforme en fase con otra.
- 🟢 El color de la esfera **ya no cambia al agarrarla** (era `ColorFree`/`ColorActive`): mantiene el suyo y sube el brillo (`ActiveBoost`). Ese color es tambien el que tine el metaball.
- ⬜ Pendiente: `GrabScale`/`PlacedScale` aplicados, dejar de flotar al agarrar, adoptar el movimiento de la gota al anclarse.

🔴 **La causa real de *"todavia no se ve el material como el de alma"*:** el CDO ya tenia `SM_AlmaSphere` + `M_SoundOrb_SC`, pero **la INSTANCIA colocada seguia con los viejos** (`/Engine/BasicShapes/Sphere` + `MI_AttractOrb`) y las perillas nuevas habian nacido en **0**. Es [[instance-editable-nace-en-cero]] otra vez, y ya van 14+: **ante "no se ve el cambio", diffear instancia vs CDO ANTES de tocar el Blueprint**.

**Lo que sigue (pedido de Beltran al cerrar la manana):** *"ahora nos pondremos a arreglar las esferas con sonidos"* (`BP_SoundOrb_SC`).
⚠ Dato que va a morder ahi: el proxy es translucido y **hace depth-test en su cara delantera** (gotcha 351), asi que la esfera opaca, que ahora esta DENTRO de la caja, se pinta **por encima** del metaball — la gota no la envuelve.

## Noche: la esfera anclada ES la gota
Detalle canonico en los trackers `BP_OrbDirector_SC.md` y `BP_SlotChain_SC.md`; perillas en `docs/historia/AJUSTES-ESTETICOS-ATTRACTING.md`. Gotchas nuevos: **358-362**.

- 🟢 **Paleta**: 4 selectores de color (`Color1..4`) — *"tal como me has dejado en otros BP"*, no un array — repartidos **al azar** (hash, no ciclo: `(i·3+s) mod 4` se repite cada 4 y se lee como patron). `Seed` re-sortea.
- 🟢 **El color se ve**: hubo que empujar los CINCO slots (`CoreColor`+`RimColor`+`GradColorA/B`+`EdgeColor`); con solo CoreColor las 20 salian blancas con borde naranja.
- 🟢 **Ruido del wobble**: `WobbleFreq` / `WobbleSpeed`. **Anclas escondidas**: `bShowAnchors`.
- 🟢 **Tamanos**: el `Tick` del orbe pisaba la escala → la palanca es `OrbScale`/`BaseScale`, no la escala del componente.
- 🟢 **Anclaje**: `AnchorScale` = tamano EN LA MANO (absoluto, igual para todas; la esfera viaja achicandose). Una vez anclada manda la gota: `GetBlobCenter` + `GetBlobFitScale` · `OrbFit` (0,9), empujados por `PushOrbSizes` en el Tick del chain → centro, tamano y cambio de slot en tiempo real.
- 🔴 **El flotar de las gotas SE MUDO del shader al Blueprint** (`GetBlobOffset`; `PushCenters` manda `FloatAmount = 0` al material). Sin eso la esfera no puede seguir a su gota.

**Abierto para la proxima:**
- El "90%" se lee como **57-71%**: la esfera se dimensiona contra el MINIMO de la gota (le resta `SwellAmount`). Para que se vea llena hay que mudar tambien el `fac` de tamano al BP.
- `SizeVariation` 0,346 + `MinScale` 0,5 → el paso 6 mide el doble que el 2 y el 7; las esferas heredan esa disparidad.
- Las amebas de la previa se ven **muy lavadas** en el viewport; faltan exponer `OpacityCore` y `EdgeIntensity`.
- La previa indexa por **posicion del ancla** y la esfera real por **`ClipId`** → puede no coincidir esfera por esfera.
- El billboard `Sprite` del `BP_Anchor` sigue tapando (se escondieron la esfera verde y el texto, no el icono).

💡 **El metaball NO se dibuja en el viewport del editor** (`PushCenters`/`PushRadii` viven en el Tick con `bBooted`): ninguna captura del editor puede mostrar las esferas dentro de las gotas. Para que Beltran lo evaluara sin gafas sirvio un **esquema a escala** calculado con los valores vivos del nivel, no una captura.

**Why:** dos interpretaciones mias costaron pasadas. (1) Lei mal un `trace_world`: el impacto que crei "atraviesa" era la cara INFERIOR del propio proxy. (2) Con "mesa redonda frente a nosotros" invirti la direccion de la curvatura cuando solo queria **el mismo arco con circulo mas chico** — *"noo wn no entendiste, la direccion estaba bien"*.

**How to apply:** ante "sigue tapando / sigue sin verse", el instrumento valido es **medir, y con un test de identidad**: mover el actor sospechoso y ver si el impacto se mueve con el — un `trace_world` de 2 m devolvio 91 cm y esos 9 cm delataron a la esfera verde del `BP_Anchor`. Cuando pida un cambio de forma, cambiar **un solo parametro** y decir cual. Y ante "no funciona como quiero", releer su frase literal antes de disenar: "el mismo para todas" pedia un ABSOLUTO y yo entregue un factor.

Relacionado: [[beltran-autora-mirando]] · [[instance-editable-nace-en-cero]] · [[iterar-en-vivo-con-beltran-en-visor]] · [[verificar-estado-estable-no-spawn]]
