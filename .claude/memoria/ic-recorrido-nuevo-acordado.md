---
name: ic-recorrido-nuevo-acordado
description: "Inner Canvas — orden nuevo del inicio acordado con Beltrán el 2026-11-12 (láser para elegir, tocar solo para tomar el control, dibujar al instante). CONSTRUIDO el 2026-11-12 noche (probado en PIE con perillas de prueba; falta VR Preview / visor)."
metadata:
  node_type: memory
  type: project
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-12T17:44:47.480Z
---

**2026-11-12 tarde.** Beltrán encontró el inicio "lento y enredado": el control se tomaba, el tutorial lo quitaba y volvía a
aparecer, y quedaban 21 s con las herramientas en la mano sin poder dibujar (medido en el log: de OK a dibujar, 51 s).
Acordamos este recorrido y pidió guardarlo "para hacerlo así después". **Construido esa misma noche** (bloque `RECORRIDO` en `ic_flow2_dsl.py`; detalle en el tracker `InnerCanvas.md`). En la prueba sin visor: del nombre al dibujo, unos 46 s.

1. **Título.** El piso del espacio 3 × 3 ya está marcado desde el principio (suave).
2. **Idioma con láser y gatillo**, igual que el teclado. Se vuelve a `PickLang` de `ic_flow_dsl.py` (versión 11-11 con láser,
   hover y `ResPressN`). Los botones van a un panel bajo el título. Pista: "Apunta y aprieta el gatillo · Point and press the trigger".
   Los láseres salen de las manos: los rigs tienen `bShowControllers` false, así que no se ve ningún control.
3. **Nombre** con láser. El teclado aparece al elegir idioma, junto con la bienvenida (IC_01) + IC_13.
4. **OK →** se va el teclado y **aparece el HUD** con el nombre, 5:00 y la tinta llena. Voz: IC_06 recortada, sin
   "El espacio es tuyo". **El reloj NO corre todavía.**
5. **Espacio:** las 4 paredes se encienden un momento y vuelven a modo cercanía. Voz: frase NUEVA corta, unos 4 s
   ("Este es tu espacio de dibujo. Puedes caminar dentro de él.").
6. **Tutorial** de hoy (paleta y control de ejemplo al frente, etiquetas con la voz, demo), con las frases más seguidas.
   Los láseres se apagan: manos libres.
7. **Fin de la demo:** el MISMO control de ejemplo flota hacia el usuario (no aparece otro) + IC_04 "Toca el control…
   con tu mano hábil". La paleta de ejemplo se queda.
8. **Lo toca (único "tocar"):** se va la paleta de ejemplo, el control queda en esa mano (= mano hábil), aparece la paleta
   en la otra y **arranca el reloj**. Voz NUEVA: "El lienzo es tuyo." / "The canvas is yours." Se dibuja de inmediato.

- **Salen:** el control flotando al principio con su voz, la toma antes del teclado, IC_02 largo, IC_03 ("No hay nada que
  hacer bien"), IC_22 ("Ahora están en tus manos") e IC_06 al empezar a dibujar.
- **Voces nuevas** (ES/EN, misma voz ElevenLabs, `tools/innercanvas/gen_vo_ic.py`): la del espacio corta y "El lienzo es tuyo".
- **Pendiente de Beltrán:** si deshacer y rehacer se quedan en el tutorial (no contestó; por defecto quedan).
- Se estimó en unas 2 h con pruebas en `-game`. Va en `ic_flow2_dsl.py` (`IntroTick`, `GuideTick`, `TutAct`, `FlowTut`, `Grab`).

Relacionado: [[brief-pico-experiencia-2026-11-11]].
