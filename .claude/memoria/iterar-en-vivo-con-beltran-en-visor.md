---
name: iterar-en-vivo-con-beltran-en-visor
description: "Cuando Beltrán está con las gafas, el bucle es él-prueba/yo-leo-el-log — sembrar prints con nombre y pedirle la pasada, no simular en PIE ni teorizar"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: bf3d1343-1d7e-4122-bcac-8b888175e277
  modified: 2026-08-26T16:19:11.658Z
---

Pedido explícito de Beltrán (2026-08-26, sesión de Attracting): *"Si necesitas printear logs y que yo pruebe avisame. Va a ser más rápido"* y *"Estoy con las gafas. Dime que pruebe y lo hacemos. Es más rápido a que tú pelees con el robot"*. Y funcionó: tres pasadas de hipótesis no encontraron el colisionador del beam; UNA pasada suya con el print `BEAM corto contra: <GetDisplayName(HitActor)>` lo nombró (`SoulHUD_SC`, cientos de líneas).

**Why:** el PIE sin visor no reproduce manos, posturas ni la cámara real, y mi robot de posar componentes es lento y parcial. Beltrán con las gafas genera el dato real en segundos, y el VR Preview corre desde el mismo editor → su log queda accesible por MCP.

**How to apply:**
- Ante un bug de visor: primero sembrar **instrumentación con NOMBRE** (qué actor, qué distancia, qué mano — con flanco para no spamear), guardar, y pedirle una pasada concreta ("apuntá al frente con las dos manos, cruzá el beam por tu cara").
- Después leer el log filtrado (los timestamps separan sus corridas de las mías) y corregir. No teorizar más de un intento sin dato.
- Recordar que el `StartPIE` del MCP NO lanza VR Preview (se degrada a viewport): el VR Preview lo lanza él desde el editor.
- Apagar los prints cuando la mecánica quede aprobada.

**Refuerzo 2026-09-02 (jornada de la carta, 8+ rondas de bugs):** el log fue **la única herramienta que resolvió algo**. Cada vez que Beltrán lo mandó, la causa apareció en un minuto; cada vez que yo teoricé sin él, gasté una ronda entera y a veces **rompí algo que andaba**.
- 🔑 **Pedirle el log SIEMPRE, aunque el reporte parezca claro.** "No funcionó el hover" no dice nada; el log decía `SELECCIONADA → sin hover - se suelta` en el mismo suspiro, que era la respuesta entera.
- 🔑 **Una AUSENCIA en el log vale tanto como una línea.** Un print que nunca aparece prueba que esa rama no se ejecuta. Así se descubrió que `ShrinkPrev` operaba sobre una referencia siempre nula.
- 🔑 **Sembrar el print ANTES de escribir el arreglo**, no después de que falle: "confirmá que la rama corre y con qué valores".
- 🔴 **Cuando Beltrán dice "esto ya existe" o "es el mismo sistema que en X", CREERLE y ir a leerlo.** Dijo *"estamos usando el beam, es el mismo sistema que en Attracting"* y tenía razón: el mecanismo era de dos líneas (`BeamHitActor == self`). Yo había construido **cuatro** versiones propias del hover, cada una con más andamiaje que la anterior — y ese crecimiento era, en sí mismo, la señal de que iba por el camino equivocado.
