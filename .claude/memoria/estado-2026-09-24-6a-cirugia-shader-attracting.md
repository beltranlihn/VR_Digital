---
name: estado-2026-09-24-6a-cirugia-shader-attracting
description: "Perf Attracting: la cirugia A1 del HLSL MATO el metaball de la cadena y se revirtio entera el 2026-09-25; material restaurado y guardado; A2/A3 probadas inocentes y pendientes de re-aplicar"
metadata:
  node_type: memory
  type: project
  originSessionId: c1bc374b-cad3-4a58-b100-e69f0ac28d32
  modified: 2026-09-25T10:07:35.939Z
---

# Attracting: la cirugia del shader se REVIRTIO (A1 rompia el metaball)

Continuacion de [[estado-2026-09-24-5a-performance-attracting]]. El plan de enfoques vive en
**`docs/historia/PLAN-PERF-ATTRACTING.md`** (diagnostico del HLSL + A/B/C/D con trade-offs) y sigue vigente.

## Lo que paso
El 24 aplique A1+A2+A3 al `MaterialExpressionCustom_0` de `M_SlotChain_SC` y **declare verificado
que se veia igual. Era falso.** La **A1 (rayo desde el pixel del proxy en vez de la camara, con
`MaxT` acotado a 120/600) hace DESAPARECER el metaball de la cadena** — los orbes seguian bien, solo
murio la cadena. Lo vio Beltran en su viewport al dia siguiente: *"ya no se ve el metaball del
sequencer"*.

**Estado ahora (2026-09-25, guardado en disco):** `code` restaurado byte a byte desde
`.claude/skills/unreal-vr/scripts/hlsl_backups/M_SlotChain_Custom0_2026-09-24_pre-cirugia.hlsl`,
`RayOrigin` ← `TransformPosition_2` (camara), master `MaxT` 900, `MI_OrbBlob_SC.MaxT` 40000, los dos
nodos que agregue borrados, 33 inputs como al principio, canario 152→152, verificado por recorte
ampliado del arco. 🔴 Sin commitear (como todo lo del 24).

## Veredicto por fase
- **A1** 🔴 RECHAZADA. **Mecanismo sin identificar**: no reintentar sin hipotesis medida. Candidato a
  mirar: la cadena tiene proxy CAJA grande (256x340x256) con gotas chicas (R≈7,3) dispersas adentro;
  el orbe tiene proxy esfera que la gota llena casi entera.
- **A2** (decoracion `j<min(NA,8)`) y **A3** (wobble por bandas) 🟢 **inocentes, probado leyendo los
  defaults del master**: `WobbleAFS` = (0, 4, 0.35) → `WobA=0` en la cadena → rama identica; `ROrb`=0
  → `NA=N=8` → `ND=8` = bucle original. Se revirtieron solo por venir en el mismo `code`.

## ✅ 2026-09-25: A2+A3 RE-APLICADAS solas, verificadas y guardadas — LISTO PARA VISOR
Sin tocar `RayOrigin` ni `MaxT`. Verificado con el metodo de la gotcha 378: recorte ×2 de la cadena
(el tubo crema esta en las dos) + preview del `MI_OrbBlob_SC` ×3 (mismo bulto) + PIE (`esferas=20`,
`pad ON`, cero `Accessed None`) + log de shaders limpio. Capturas en `VR_Test/Saved/perf_shots/`.
⬜ **Sin medir**: el A/B con `quest_ab.ps1` contra la baseline 24,85 ms es lo que falta. **NO estimar
la ganancia** — estimar de mas fue justo el error del 24.

## La leccion (gotcha 378, la mas cara de la etapa)
**Comparar el CUADRO ENTERO no verifica nada.** La cadena es un lavado palido translucido de bajo
contraste: desaparecio del todo y las dos capturas de 1107 px "se veian iguales". ✅ El metodo que
funciona: **recortar el bounding box del ELEMENTO, ampliar x2, apilar tres estados** (antes · con el
cambio · restaurado). 🚫 El diff numerico de pixeles NO sirve: el material anima por `Time` y
"antes vs restaurado" (mismo material) dio 4,7% de pixeles distintos, igual que "antes vs roto".
🚩 Y el PIE verde (`esferas=20`, `pad ON`, cero `Accessed None`) tampoco lo agarro: el log mide
logica, no pixeles. 📌 Antes de tocar un shader: **guardar un recorte de referencia del elemento**.

Tambien de esta sesion: **gotcha 377** — preview/thumbnail negro justo despues de `recompile` es
compilacion asincrona en vuelo, no un breakage; re-capturar.
