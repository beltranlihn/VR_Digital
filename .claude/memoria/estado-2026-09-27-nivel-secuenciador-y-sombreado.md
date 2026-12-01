---
name: estado-2026-09-27-nivel-secuenciador-y-sombreado
description: "2026-09-27: nivel Test_Sequencer, sombreado por pixel, color de sombra/brillo, agarre con pulso y DOMO del director (esferas repartidas + sonidos expuestos). Todo sin commitear"
metadata:
  node_type: memory
  type: project
  originSessionId: 7da94bc3-eb24-4d52-87d3-8670b6f92aec
  modified: 2026-09-27T00:55:25.259Z
---

# Estado 2026-09-27 — `Test_Sequencer` + el sombreado por pixel

Continua [[estado-2026-09-26-malla-invisible-en-quest]]. 🔴 **Todo sin commitear** (base `8605ecb`).

## 1. Nivel nuevo `/Game/Test_Sequencer` — solo el secuenciador
Duplicado de `TestMeshes` (que queda **intacto**) y podado: **154 -> 52 actores**, 4,5 MB -> 300 KB.
Queda: `GAL_12_Sequencer`, 8 `Slot_*`, `BlobChain`, `OrbDirector`, `SaveMelody`, `Sensor`, las
**23 anclas**, `PerfSwitch`, el shell violeta, AudioHub/BioHub/HapticHub, los dos ControllerRig,
luz, PlayerStart y los de motor. Se fueron las estaciones GAL_0..11, el `GAL_DIRECTOR` con sus
botones, y los managers de respiracion y latido.
- **PlayerStart** movido a `362700, 100000, 0` (la posicion del ancla de estacion).
- ✅ Validado en PIE: `SEQ: esferas=20` + `SEQ: pad ON, paso 0 alineado`, sin errores. **Arranca
  sin el director de galeria** (solo referencia `BP_Director_Story`, que no esta colocado).
- ⚠ Unreal cambio **solo** `EditorStartupMap` y `GameDefaultMap` a este nivel — es
  `VR_Test/Config/`, o sea config compartida. Beltran lo sabe y lo dejo asi.
- 🔴 **Las 23 anclas NO sobran**: 20 con tag `orb_attracting` son **una esfera cada una**
  (`SpawnOrbs` las recorre), mas `orb_intro_attracting` y `seq_final_attracting`. La unica
  prescindible es `GAL_12_Anchor` (sin tag, la usaba el director borrado) — **sigue colocada**,
  Beltran no dijo que la saque.

## 2. Las "pelotitas blancas duplicadas": era el raymarch parkeado
`GAL_12_SlotChain` estaba a `z = 100070` (1 km arriba) pero **sus cores seguian abajo**: su
construction script los coloca por posicion de MUNDO de los slots, asi que subir el actor movio
solo el `Volume`. Gotcha 410. Se resolvio sacandolo en el nivel nuevo. 💡 Lo cerro Beltran en un
paso: **seleccionar la pelotita sobrante y mirar que marca el Outliner**.

## 3. Sombreado de las esferas — normal POR PIXEL
🔴 **Dos cirugias mias antes de leer el material que ya andaba.** Ver
[[leer-la-funcion-que-ya-anda]]. El raymarch (`M_SlotChain_SC`) usa **el mismo half-lambert**
(`dot*0.5+0.5`) y la **misma** luz (0.4/0.3/0.866): la curva nunca fue el problema. Lo que lo hace
3D es que **devuelve la normal** y la luz se resuelve por pixel. La malla la resolvia por vertice y
sobre 642 vertices el wobble se promedia — la deformacion sobrevive en la **silueta** y desaparece
del sombreado, que es textual lo que reporto Beltran.

✅ Aplicado en `M_BlobOrb_SC`: `Custom_3` (`BlobOrbNormalPS`) en el **pixel shader**, mismo
gradiente de 4 taps. `Pos` = `TransformPosition_0 (LocalPos) + Custom_0`, por un `VertexInterpolator`
nuevo (🔑 `Custom_0` devuelve `destino - LocalPos` en **local**; a mundo lo pasa el `Transform_0`
que va a WPO). Cuesta muchisimo menos que el raymarch: 4 taps de una gota vs 32 pasos x 8 gotas.

**Perillas, ahora en el panel de `GAL_12_OrbDirector`** (grupo `1-Color`, las empuja `ApplyLook`):
`LightDir` (0.4/0.3/0.866) · `ShadeContrast` **0.5 = identico al raymarch**, 1.0 = lambert puro ·
`ShadeFloor` 1.0 = no oscurece (es **lo unico que baja luminancia**; el resto solo interpola tono
entre los dos colores). Sugerido para que aparezca sombra: 0.75 / 0.6.
- ⚠ Siguen existiendo en `MI_BlobOrb_SC` pero **el director los pisa**: autorar en el director.
- ⚠ `LightDir` es **espacio local**: si la esfera gira, la luz gira con ella (era igual en el
  raymarch). Pasarla a mundo haria que la sombra barra los bultos — ofrecido, sin respuesta.

## 4. El giro: **solo en play**, y funciona
`UpdateSpin(DT)` corre en el **Tick de la esfera** y las perillas se copian en su `Setup`: las de
previa del editor son mallas estaticas que no tickean. Medido en PIE: delta ~140 grados entre dos
muestras del `Body` de 3 esferas. Valores sanos (20,5 / 150 / 4). `SpinFast` **solo mientras se
sostiene**.

## Deuda
- ⬜ Beltran tiene que ajustar `ShadeContrast`/`ShadeFloor` a ojo.
- ✅ Huerfanas de `M_BlobOrb_SC` limpiadas (ver seccion 5).
- ⬜ El **gusano** (`M_BlobMesh_SC`) sigue con sombreado por vertice. Mismo trasplante si lo pide.
- ⬜ Medir las esferas en device: referencia a batir **5,81 ms**.

## 5. Tarde: color de sombra, brillo y la vuelta a casa (sin commitear)
- **`ShadowColor`/`ShadowTint`** en el director: es un **relleno** (`+ color × tint × (1 − luminancia)`), no un lerp — con su `ShadeFloor` en 0,036 un lerp previo al oscurecido quedaba negro. `ShadowTint` 0 = neutro. Beltrán ya lo estaba moviendo en vivo (0/0,21/0,3 · 0,52).
- **`Brightness`** → `ChainBrightness`; en la instancia nació en 0 (gotcha 420) y se puso en 1 antes de cablear.
- **Esfera que vuelve a casa**: se mantiene en `AnchorSize` y crece en los últimos `GrowDist` cm (CDO 50, en Class Defaults de `BP_SoundOrb_SC`). ⬜ sin probar en play.
- 🔴 **Gotcha 418**: un script fallido que no cambió nada deshace la **transacción anterior**; me desconectó el material y lo guardé roto. Detectado releyendo pines. Lecturas y guardados → llamadas directas.
- ✅ Huérfanos limpiados: 84 expresiones, todas alcanzables. 🔴 El primer intento **crasheó Unreal** (borrado dentro de un script con 6 `None` en la lista, gotcha 421); tras recargar, uno por llamada directa anduvo. Los valores de Beltrán sobrevivieron (Brightness 1,32; sombra 0/0,21/0,3 · 0,52).
- 🟢 Vuelta a casa probada por Beltrán ("se vuelve chica"); pidió crecer antes → `GrowDist` 100.
- **Agarre**: `GrabKick` (pulso + tamaño de tomada de golpe) + `HoldGrab` (quieta `GrabDelay` 0,3 s, luego viaja). ⬜ sin visor.

## 6. DOMO: el director reparte las esferas (sin commitear)
- El actor `GAL_12_OrbDirector` **es el centro del domo** (movido a la PlayerStart, z 120). Perillas en `5-Constelacion`: `OrbCount` 20, `DomeRadius` 350, `DomeElevMin/Max` 0/80, `DomeArc` 360; desorden = el `Spread` de siempre. Sonidos en `9-Sonido`: `OrbClips` (20) + `PadSound`; el secuenciador los copia en `Boot` (`PullSounds`).
- 🔑 El look se indexa por **esfera** (`LookIndex`), no por sonido → las repetidas no salen gemelas, y previa = juego (verificado en PIE, coordenadas idénticas; repetición verificada con 24).
- ⚠ Su `Spread.z` 197 (de cuando eran dos filas) baja esferas al piso — sugerido 40–60. ⬜ Las 20 anclas `orb_attracting` siguen colocadas, sin uso: preguntar antes de sacarlas.

## 7. Cierre del dia — agarre validado, `GrabSpeed` al panel
- 🟢 **Agarre VALIDADO por Beltran** (*"funciona super"*): pulso sobre el tamaño ACTUAL → quieta `GrabDelay` 0,3 s → viaja y encoge por **progreso del recorrido** (`TrackGrab`, monotono). El primer intento lo hice mal: salto instantaneo a `AnchorSize` (ver [[pedida-ambigua-en-direcciones-opuestas]]).
- `GrabSpeed` (velocidad de acercamiento) pasa al panel del director, `7-Movimiento`, **1,5** (antes 3 escondido en el CDO; con el domo las esferas estan mas lejos y llegaban muy rapido). La copia `Setup`.
- Beltran ya esta jugando con el domo: **`OrbCount` 68**.
- ⬜ Las 20 anclas `orb_attracting` siguen sin uso (preguntar antes de sacarlas). ⬜ Sugerido bajar `Spread.z` 197. ⬜ **TODO sin commitear** (base `8605ecb`).
- Perillas que viven en **Class Defaults de `BP_SoundOrb_SC`** (no en el director): `GrowDist` 100, `GrabDelay` 0,3.
