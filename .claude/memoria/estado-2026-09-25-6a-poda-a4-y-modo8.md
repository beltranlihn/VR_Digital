---
name: estado-2026-09-25-6a-poda-a4-y-modo8
description: "A4 (poda por gota) construida y corriendo en visor; el reloj fp16 cerrado por sesion larga; el secuenciador confirmado como el costo; el modo 8 del banco CUELGA la app (incognita)"
metadata:
  node_type: memory
  type: project
---

# Estado 2026-09-25 (6a): la poda esta puesta y corre; el modo 8 cuelga

Continua [[estado-2026-09-25-5a-cadena-en-presupuesto-y-reloj-fp16]].

## ✅ CERRADO: el trabado del reloj no era el problema
Sesion larga real de 18 min (59.148 cuadros, `perf/sesion-larga-2026-09-25-1642/`): primer tercio
20,38 ms, ultimo 19,16 → **deriva −1,22 ms contra un ruido de 5,74**. Sin degradacion con el tiempo,
y Beltran tampoco la sintio. Muere la hipotesis termica y el sintoma no reaparecio. El fix de
`View.GameTime` se queda, ahora con evidencia.

## 📊 El costo esta MEDIDO y es el secuenciador, no las esferas
El histograma de la sesion es **bimodal**, no una campana:
- **13-15 ms / 28 % de los cuadros** = secuenciador FUERA del campo de vision (72 Hz clavados).
- **19-22 ms / 30 %** = secuenciador DENTRO. Mediana 18,6; p90 23,3; **44 % de los cuadros > 19,4 ms**.
En una pantalla de 72 Hz, pasar de 13,9 ms pierde el vsync → **36 Hz efectivos**. De ahi las "varias
lineas" del puntero que reporto Beltran, y el diente de sierra (es reproyeccion, no aliasing: su
propio test lo probo — misma esfera nitida al subirla fuera del secuenciador).
⚠ **Y las esferas NUNCA se optimizaron**: corren bien porque cubren poca pantalla. Corregir ese
supuesto cambia el plan.

## 💡 El FFR costaba ~4 ms (medido de rebote)
`xr.OpenXRFBFoveationLevel` **3 → 0** por pedido de Beltran ("los bordes borrosos, ahora se nota
mucho"; la aprobacion de la manana fue con 4 min, esta observacion es con tiempo y gana). Verificado
en device (`LastSetBy: SystemSettingsIni`). Manana con FFR 3 el modo 0 daba 15,57; ahora 19-20,5.
**Lugar de reposo recomendado: FFR 1**, que tuvo semanas sin notarlo.

## 🟢 A4 construida: la PODA POR GOTA
En `M_SlotChain_SC` (167 → 199 lineas, backup en `scripts/hlsl_backups/..._pre-A4.hlsl`): test
punto-recta por pixel + compactacion de `P`/`R`/`PU`, margen exacto (`1+1.31*WobA` + `2*Smth`), y
**salida sin marchar un solo paso si no sobrevive ninguna gota** (casi todo el borde del tubo).
✅ Compila y ✅ **corre en visor sin colgarse**. ⬜ **Cuanto rinde: SIN MEDIR.**

## 🟢 CERRADO despues: STEPS NO ALCANZA, hay que cambiar de tecnica
Medido (`perf/steps-2026-09-25/`, resolucion **0,05 ms** — la mejor del proyecto, porque Beltran
miro igual todo el tiempo): modo 0 = **18,72** · modo 1 (Steps a la mitad) = **15,78** · modo 3
(piso) = **13,87** (pegado al cap, 22 % igual pasa de 14,4).
Despeje asumiendo que el march escala con Steps: **march = 5,88 ms**; piso real + costo FIJO de los
blobs = 12,84 → **margen real 1,06 ms**. Para entrar, el march tendria que bajar 82 % (Steps 32 → 6),
que destruye la superficie. **`Steps` descartado con datos.** Y el FFR tambien, por Beltran: baja
demasiado la calidad percibida. → va el **enfoque C**, presupuesto < 5,88 ms.

## 🔴 El modo 8 del banco CUELGA LA APP — incognita abierta
`ke * Perf8` (la poda apagada) cuelga a los segundos: **game thread en `S` con 14 s de CPU** =
bloqueado, GPU en 0, sonido siguiendo. `ke * Perf0` y `ke * Perf1` sobreviven → **no es cambiar de
modo, es el modo 8**. 🟢 **Y eso EXONERA la poda**: el modo que sobrevive es justamente el que la
tiene encendida. Le eche la culpa al shader dos veces y las dos me corrigio un dato, no mi
razonamiento (Beltran abriendo la app a mano, y despues el propio bisect). Y no cierra: su flujo deberia ser identico al original y el branch es uniforme.
**Sin mecanismo identificado — no reclamarlo resuelto.** Las 3 cosas a revisar con Unreal abierto
estan en el tracker [[BP_SlotChain_SC]] (quien mas lee `PerfMode`; que quedo en el pin
`ParameterValue`; el HLSL generado de esa rama). **Mientras tanto: NO disparar `ke * Perf8`.**
El A/B de la poda se hace contra los **20,5 ms de la sesion larga** (mismo FFR 0, solo cambia la poda).

## Proceso: dos causas de cuelgue eliminadas del banco
El casco va PRIMERO y la app se abre A MANO desde la biblioteca (lanzarla con `am start` la deja sin
sesion de VR y dispara el deadlock de suspension de UE). Los scripts ahora se **enganchan** a la app
que corre; `-Lanzar` es opt-in. ADB por Wi-Fi no sirve en esta red (aisla clientes: misma subred,
ping no pasa). Gotchas 383-385. Leccion: [[eco-del-evento-no-es-prueba-de-vida]].

## Estado del repo
🔴 **Dos dias sin commitear.** Sin contar lo de la manana: material con la poda, `BP_PerfSwitch_SC`
con Perf8, `AndroidEngine.ini` (FFR 0), scripts nuevos (`quest_sesion_larga.ps1`,
`resumen_sesion_larga.py`, `quest_bisect_poda.ps1`, `quest_culpable.ps1`, `quest_modo.ps1` con prueba
de vida), tracker, gotchas 383-385, `toolsets.md`.
