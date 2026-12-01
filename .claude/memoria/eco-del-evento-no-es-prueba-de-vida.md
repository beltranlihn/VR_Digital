---
name: eco-del-evento-no-es-prueba-de-vida
description: "Que un evento conteste prueba que llego, no que la app siga viva un segundo despues; con esa confusion el banco mide una app congelada y devuelve numeros plausibles"
metadata:
  node_type: memory
  type: feedback
---

El banco de PerfMode usaba como control positivo el eco del `PrintString` del Blueprint: mandaba
`ke * PerfN`, veia "PERF: modo N" en logcat y seguia adelante. **Ese eco solo prueba que el evento
llego y se ejecuto.** No dice nada del cuadro siguiente.

**El caso (2026-09-25, Attracting):** el modo 8 imprimia su eco **y a los segundos colgaba la app**.
El script anunciaba "modo 8 responde: OK" y se ponia a grabar CSVs de una app congelada. Tres viajes
al visor de Beltran se fueron en eso, y yo le eche la culpa al shader dos veces.

**Why:** un control positivo que verifica el canal equivocado es peor que no tener control, porque
produce confianza. Es la misma familia que [[debugging-instrumento-sin-validar]] y
[[control-negativo-que-no-rompe-no-es-control]]: el instrumento hay que validarlo contra lo que
realmente se quiere afirmar.

**How to apply:**
1. **Dos chequeos separados, no uno:** "el evento llego" (eco del print) y "el motor SIGUE
   atendiendo N segundos despues" (eco de una cvar de solo lectura por consola). Reportarlos por
   separado.
2. **El probe va por un canal DISTINTO del sospechoso.** Si lo que se prueba es `ke`, no se puede
   usar `ke` de probe: se confunde el instrumento con el objeto medido.
3. **Validar el probe en los dos sentidos antes de creerle:** que conteste con la app sana y que
   diga "muerta" con la app colgada. Las dos cosas, o no es un probe.
4. Ante un cuelgue, **el estado del hilo decide la causa** antes de cualquier hipotesis: game thread
   en `S` con poco CPU = bloqueado (deadlock), no shader lento. Ver gotcha 384.
