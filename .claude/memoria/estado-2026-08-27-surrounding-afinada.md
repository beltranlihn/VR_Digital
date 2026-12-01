---
name: estado-2026-08-27-surrounding-afinada
description: Surrounding V2 validada en visor por Beltrán y afinada en 4 tandas de ritmo/háptica el 2026-08-27; queda commitear el hito y el backlog F5
metadata: 
  node_type: memory
  type: project
  originSessionId: 23602ad6-1fce-470a-afa8-6038d1dee126
  modified: 2026-08-27T12:23:30.421Z
---

**2026-08-27:** Beltrán probó Surrounding V2 en gafas — **"Funciona super"** — y pasamos el día afinando el ritmo con él reportando y el robot (rutina 3) midiendo. Todo en disco, **sin commitear el hito** (último push: `c75797b`).

Cómo quedó la etapa, de punta a punta:
1. VO de la sala → **2.5 s** (`PanelDelay`) → aparecen instrucciones **y** modo dibujo (le da tiempo a Alma de llegar).
2. Práctica de **3 m** (`PracticeCm=300`) → se **bloquea** el dibujo (gatillo y háptica incluidos) → **3 s** (`PracticeHold`) → el trazo se desvanece en **0.5 s** **junto con** la salida del panel → **1.5 s** (`PracticeExit`) → arranca la experiencia con canvas nuevo.
3. 10 m → bloqueo → **5 s de contemplación** (`AdmireTime`) → disolución lenta (2.5 s) → recién ahí la carga.
4. Háptica: **solo zumbido continuo** mientras se dibuja, en la mano hábil. Los pulsos de gatillo se probaron y **se eliminaron** por pedido suyo.

Tres trampas que costaron una vuelta cada una (canónicas en los trackers del repo): **`ExitTime` del panel maneja la entrada Y la salida** (subirlo para igualar la salida hizo lentísima la entrada → la solución fue acelerar el fade del trazo con `PracticeFadeTime`); el "pulso háptico fantasma" era el **zumbido continuo disparándose un instante** con `bDrawHeld`/`bStroking` viejos al desbloquear; y el `OnFinished` del panel adelantaba el guión, por eso `PracticeHide` pone `WaitFor="none"` y `PracticeGo` avanza con `Next()` a mano.

**Why:** el ritmo lo autoró Beltrán probándolo; los números de arriba son decisiones suyas, no defaults — no "mejorarlos" sin pedido.

**How to apply:** al retomar, `docs/historia/stages/surrounding-v2.md` §Ajustes + trackers de [[BP_Sensor_Soul]] y `BP_Director_Story`. Pendiente: commit del hito (`/commit`), F5 (materiales 4.4 de la paleta, audio del trazo, persistencia de la firma a disco), y la página 9 de `WBP_Instructions` en inglés. Sigue abierta la otra deuda: [[estado-2026-08-26-neuralweb-intermitente]].
