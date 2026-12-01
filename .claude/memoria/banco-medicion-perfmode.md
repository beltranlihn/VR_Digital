---
name: banco-medicion-perfmode
description: "Banco de medicion PerfMode en Attracting: MPC + ke * PerfN conmutan el shader en runtime para medir 4 modos en una sola sesion y decidir si la tecnica de blobs es viable"
metadata:
  type: project
---

# El banco de medicion de la tecnica de blobs (2026-09-25) — MONTADO Y VERIFICADO

Beltran: *"Armalo para que podamos decidir si finalmente utilizaremos esta tecnica o no"*. Nacio de
[[linea-de-base-son-dos-pasadas]]: medir dos builds en dos sesiones no sirve (~15% de ruido).

## Que contesta
**`(modo 0) − (modo 3)` = lo que cuesta TODA la tecnica de blobs raymarcheados.** Si es chico, el
coste esta en otro lado; si es grande, dice cuanto presupuesto libera cambiar de tecnica (enfoque C).

## Las piezas (todas nuevas, todas guardadas)
- **`MPC_Perf_SC`** (`Core/Debug/`) — coleccion con el escalar `PerfMode`, **default 0 = la obra**.
- **`M_SlotChain_SC`** — lee `PerfMode` por un `CollectionParameter` → entrada nueva del Custom.
  Modos: 0 actual · 1 Steps/2 · 2 SDF lisa sin wobble · 3 material gratis (no dibuja).
- **`BP_PerfSwitch_SC`** (`Core/Debug/`) + actor `PerfSwitch` en `TestMeshes` — eventos `Perf0..Perf3`.
- **`scripts/quest_perfmodes.ps1`** — 8 fases (4 de ida + 4 de vuelta) en UNA sesion, ~4 min.
- **`scripts/resumen_modos.py`** — promedia, imprime la **resolucion del instrumento** y el veredicto.

## Lo verificado (sin visor)
El material lee la coleccion de verdad: forzando modo 3 el metaball **desaparece**
(`perf_shots/BANCO_modos.png`); modo 0 identico al original por recorte ×2. En el device: instalado y
**los 4 `ke * PerfN` contestan en logcat**. El script repite ese control positivo y **aborta si falla**.

## Lo tecnico que vale recordar (gotcha 380)
- **`ke` (KISMETEVENT) vive en `UEngine::Exec_Dev` bajo `#if !UE_BUILD_SHIPPING`** → Development si,
  Shipping no. Verificado en `UnrealEngine.cpp:5838`.
- **Parametro ESCALAR, nunca static switch** (el switch es de compilacion, no alterna en runtime).
- **MPC y no parametro por material**: una escritura llega a la cadena y a las 20 esferas.
- ⚠ El nodo bueno es el de `KismetMaterialLibrary` — el DSL agarra el de MaterialInstanceDynamic;
  hay que crearlo con `declaring_class`. Y **`parameterId` del CollectionParameter no es escribible**
  (la excepcion escapa del script y dispara Undo; el canario salvo la pasada).

## 🏁 MEDIDO el 2026-09-25 — LA TECNICA ES EL PROBLEMA
| modo | mediana | separacion entre sus 2 pasadas |
|---|---|---|
| 0 actual | **26,19 ms** (38 fps) | 1,92 |
| 1 Steps/2 | 19,02 ⚠ no usable | **8,43** (en una pasada se miro otra cosa) |
| 2 SDF lisa (sin wobble) | **20,77 ms** (48 fps) | 0,11 |
| 3 gratis (no dibuja) | **13,91 = 72 fps** | **0,00** |

**El banco es preciso: resolucion ~1 ms.** La cuenta: 26,19 − 13,91 = **la tecnica cuesta 12,28 ms
ella sola, el 88% del presupuesto del cuadro**.

🔴 **Al leer el 13,91 del modo 3: ES EL CAP de 72 Hz** (46-47% de cuadros en la banda del vsync), no
un costo. Sin blobs la escena entra en presupuesto **con margen que el vsync no deja ver**. Mi script
llego a imprimir el veredicto OPUESTO ("0,01 ms por encima del presupuesto") por comparar la mediana
contra 13,90 sin mirar la distribucion — corregido, pero es la clase de error a vigilar.

### Lo que decide
1. Sin blobs la estacion clava 72 fps: **el resto de la escena no es el problema**.
2. **Ni la version mas barata del shader alcanza**: el modo 2 ya sacrifica wobble, variacion de
   tamanos y swell y se queda en 20,77 ms (48 fps), 50% por encima. **No hay ajuste que lo meta en 13,9.**
3. Bajar Steps rinde MENOS que sacar el wobble → **el costo dominante son las transcendentales**, no
   el numero de pasos.
4. → **A4 y A5 quedan sin sentido. El enfoque C (esferas como malla desplazada) es el camino**, con
   presupuesto medido: el reemplazo tiene que costar **menos de 12,28 ms**. La cadena puede seguir
   siendo raymarch (es 1 objeto contra 20).

⚠ Pendiente: repetir el modo 1 mirando lo mismo que en las demas fases (no cambia la decision).
## Donde quedo todo (2026-09-25, cierre)
- **En la Quest**: APK `com.almadigital.TESTMESHES` con el banco, instalado y funcionando; el material
  queda en **modo 0** (la obra). `BP_GalleryDirector_SC.startAt = 12` → arranca en Attracting.
- **En disco, guardado**: `M_SlotChain_SC` (con A2+A3 y los 4 modos), `MI_OrbBlob_SC`, `MPC_Perf_SC`,
  `BP_PerfSwitch_SC`, y `TestMeshes.umap` (lleva el actor nuevo `PerfSwitch`).
- **`DefaultEngine.ini` RESTAURADO a HEAD** (`PackageName` vuelve a CALIBRATION; para empaquetar
  TestMeshes hay que ponerlo a mano otra vez — es la inconsistencia commiteada de siempre).
- **Scripts nuevos sin commitear**: `quest_perfmodes.ps1`, `resumen_modos.py`, y el backup
  `scripts/hlsl_backups/M_SlotChain_Custom0_2026-09-24_pre-cirugia.hlsl`.
- **CSVs de la medicion**: `perf/modo*_p*.csv` (8 fases).
- 🔴 **Nada commiteado** — ni esto ni lo del 24 (director de orbes, puntero, particulas attract).
