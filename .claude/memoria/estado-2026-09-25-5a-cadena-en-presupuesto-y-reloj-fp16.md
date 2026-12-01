---
name: estado-2026-09-25-5a-cadena-en-presupuesto-y-reloj-fp16
description: "MEDIDO: el tubo metió la cadena en presupuesto (modo 4 en el cap; modo 0 22,8→15,6). El fix del reloj está aplicado pero NO verificado: el control de los modos 6/7 falló y el diagnóstico fp16 quedó en duda"
metadata:
  node_type: memory
  type: project
  originSessionId: 2cfa6a98-aa59-486a-906e-63a5c1a4cb2b
  modified: 2026-09-25T13:45:42.092Z
---

# Estado 2026-09-25 (5ª): la cadena ENTRÓ en presupuesto; el reloj quedó SIN verificar

Continúa [[estado-2026-09-25-4a-tubo-proxy-cadena]].

## ✅ Lo que SÍ está probado: el tubo (15:23, resolución 0,07 ms, CSVs `perf/tubo-2026-09-25/`)
- **Modo 4 (solo cadena): 17,02 → 13,93 EN EL CAP** — criterio de éxito cumplido.
- **Modo 0 (todo): 22,83 → 15,57** (pasada estable 14,73, 25% en cap). Beltrán en visor: "nunca
  sentí bajo frame rate", "todo mucho más fluido". **~7 ms recuperados sacando píxeles, sin tocar
  una sola fórmula ni el look.**
- ⚠ El marginal de las esferas midió 1,64 hoy vs 5,81 a la mañana → **el fill de las esferas depende
  de CÓMO se juega** (qué tan cerca de la cara se sostienen). Entre sesiones no es comparable.
- **A4 (poda) y C (esferas por malla) pasan de rescate a MARGEN.**

## ⛔ Lo que NO está probado: el trabado del reloj
Síntoma real reportado por Beltrán: las animaciones DEL MATERIAL (wobble/metaball) se van trabando
a medida que avanza la sesión; manos y mundo fluidos; en editor no pasa. Su hipótesis: "algo del
packaging que satura el time" — coincide con [[degradados-animados-quest-dos-causas]] (fp16).

**Fix aplicado** (queda, cuesta cero y es teóricamente correcto): `float Tt = View.GameTime;` dentro
del Custom de `M_SlotChain_SC` + todos los usos `T`→`Tt`. NO se flipeó el master a full precision
(Adreno corre fp16 a 2×: duplicaría el ALU del march).

🔴 **Pero la verificación FALLÓ.** Monté los modos 6/7 (+1024 s al reloj: 6 por camino `half`,
7 por fp32) esperando trabado instantáneo vs fluido. **Beltrán no pudo distinguirlos.**
Y eso no es "no se nota": **a T≈1024 el ulp de un half es exactamente 1,0 s** — el modo 6 tendría
que haberse visto congelado a saltos de un segundo. La conclusión honesta:
1. **El `half` explícito en un Custom node NO produjo fp16 real** (UE lo promueve a float en este
   target) → el control negativo es inválido.
2. Si el half explícito no es fp16 acá, **el diagnóstico fp16 del síntoma tampoco está probado**.
   El mecanismo del trabado podría ser otro.
3. **El fix queda aplicado pero sin evidencia.** No reclamarlo como resuelto.

**El único test decisivo que queda es gratis: una sesión LARGA (15-20 min) con el build actual.**
Si el trabado no vuelve, sirvió; si vuelve, el diagnóstico estaba mal y se empieza de nuevo por el
síntoma (ver [[buscar-por-sintoma-no-por-hipotesis]]).

⚠ Lección repetida: [[debugging-instrumento-sin-validar]]. **Si el control negativo no rompe nada,
no es un control.** Antes de creerle a un control de precisión hay que demostrar que el camino
"malo" efectivamente degrada.

## Otro pendiente de ojo
**La FUSIÓN esfera-slot con el tubo nuevo** (que el estirón de la cadena hacia la esfera no se corte
contra el proxy) — se pidió dos veces y todavía no hay veredicto.

## Estado del repo
🔴 **TODO el día sin commitear**: material + BP_PerfSwitch + SM_ChainProxyTube_SC + nivel + scripts
(`quest_modo.ps1`, `quest_verifica_reloj.ps1`, `-Modos` en perfmodes, split en resumen) + docs.
