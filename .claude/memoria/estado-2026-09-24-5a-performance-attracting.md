---
name: estado-2026-09-24-5a-performance-attracting
description: "2026-09-24 noche: la estacion Attracting MEDIDA EN VISOR por primera vez. Corre a 40 fps donde necesita 72 y esta confirmado FILL-RATE BOUND por el test oficial de Meta. Masked en vez de translucido dio solo 12,9% y se revirtio por look. Ademas: particulas a velocidad constante, casilla AttractOn, ReturnSpeed al director, 16 perillas muertas borradas y las 36 del director agrupadas."
metadata:
  node_type: memory
  type: project
  originSessionId: 07978b97-38fa-41ef-8c17-798f89f083c9
  modified: 2026-09-24T17:31:02.196Z
---

Continuacion de [[estado-2026-09-24-2a-puntero-y-constelacion]], misma estacion **`GAL_12`** de
`/Game/TestMeshes`.

🔴 **Canonico en el repo: [`docs/historia/PERF-ATTRACTING-2026-09-24.md`](docs/historia/PERF-ATTRACTING-2026-09-24.md)** —
todos los numeros, el metodo, lo probado, las palancas sin probar y las trampas. **Beltran pidio
explicitamente retomar el analisis de performance en una sesion nueva**, a ver si con ojos frescos
aparece un enfoque mejor. Ese documento es el punto de entrada; no hace falta re-medir la linea de base.

## 📉 Lo grande: la estacion no llega a 72 Hz, y ya sabemos por que
**24,85 ms de mediana contra un presupuesto de 13,9** (40 fps donde necesita 72), el 100 % de los cuadros
fuera. **Fill-rate bound, confirmado con el test oficial de Meta**: al 30 % de resolucion clava 13,89 ms.

🔑 **El GameThread parecia el culpable y no lo era.** `GameThreadTime` iba pegado al `FrameTime` y
`WorldTickMisc` marcaba 18 ms — la lectura obvia es "CPU bound". Pero al bajar la resolucion ese numero
cayo a 7 ms: **era el GameThread bloqueado esperando a la GPU, no trabajo**. El trabajo de CPU real son
~3,5 ms de `TickActors`. Optimizar Blueprints aca no sirve.

**Palancas medidas:** VRS foveation +7,6 % (dentro del ruido, que es ~4 % entre corridas) · resolucion
85 % +25,1 % · las dos juntas +25,6 % (**no se suman**, atacan el mismo recurso).

## 🔴 Masked: idea de Beltran, bien razonada, resultado flojo
El aporto la hipotesis (*"estamos trabajando casi todo mate, podriamos sacar los translucidos"*) y al
abrir el material aparecio el dato que la respaldaba: **`ChainTransparency` de las esferas estaba en 0**,
o sea que ya eran opacas y pagaban el pipeline translucido a cambio de nada. Aun asi **rindio solo
12,9 %**, porque *masked no evita que el raymarch corra*: solo permite descartar las gotas tapadas.
Se revirtio — reporto *"se ve bastante pixelado"*.

⚠ **Queda una ambiguedad sin resolver y es lo primero a retomar:** "pixelado" puede ser el silueteado duro
de masked **o** la fase B del test, que corre al 30 % de resolucion y se ve pixelada por diseno. Las dos
van seguidas en la misma sesion. Si era la fase B, hay un 12,9 % gratis sobre la mesa.

**La palanca que falta y ataca la causa:** `Steps` del raymarch — **32 en la cadena, 28 en las esferas**,
iteraciones por pixel cubierto. No depende del solapamiento como masked. Sin probar.

## 🎛️ Lo demas de la jornada
- **Particulas a velocidad CONSTANTE**: el motor paso de fuerza a velocidad fija al nacer
  (`AddVelocity` "From Point" con speed **negativa** hacia `User.Target`), `Drag` apagado y
  `PointAttractionForce` en 0 conservado solo como matador. La vida se calcula (`recorrido/velocidad`),
  asi el cono termina siempre en el mismo sitio. Perilla nueva `AttractSpeed`.
- **`AttractMax` se borro**: era una trampa (cualquier valor bajo 80 apagaba el efecto entero).
  La emision ahora es solo `Grabbed`.
- **Casilla `AttractOn`** para dejar el efecto fuera, y **`ReturnSpeed`** (3 → 1,5) subida al director:
  vivia escondida en el CDO de la esfera y Beltran no podia tocarla.
- **16 perillas muertas borradas.** La causa estaba en un solo sitio: `ApplyLook` empujaba **la lista de
  parametros del material viejo de ameba** y de 20 empujes llegaban 5. Beltran habia estado arrastrando
  sliders que no hacian nada.
- **Las 36 variables del director agrupadas** en 10 categorias (`0-General`, `1-Color`, `2-Esfera`,
  `3-Forma`, `4-Giro`, `5-Constelacion`, `6-Particulas`, `7-Movimiento`, `8-Editor`, `Z-Interno`).
- **APK de TestMeshes empaquetado, instalado y medido** (`com.almadigital.TESTMESHES`). Instrumental
  nuevo y probado: `quest_perf.ps1`, `quest_ab.ps1`, `quest_phases.ps1`, `read_csv_perf.py`.

## Estado al cerrar
🟢 Todo guardado y el material **revertido a su estado aprobado** (`BLEND_Translucent`).
🔴 **NADA commiteado desde `4df277e`** — ya son dos jornadas enteras en disco.
⬜ El APK que quedo instalado en el visor **todavia tiene masked**; el proyecto no.

Relacionado: [[filtro-de-medicion-tambien-es-hipotesis]] · [[medir-a-la-segunda-hipotesis]] ·
[[debugging-instrumento-sin-validar]] · [[verificar-estado-estable-no-spawn]] ·
[[no-pisar-los-valores-del-editor]] · [[beltran-autora-mirando]]
