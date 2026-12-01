---
name: alma-lab-webgpu
description: "2026-11-21: laboratorio WebGPU de Alma en web/alma-lab (Current + 3 propuestas mate A Membrane / B Chorus / C Contour, entradas, salidas, viajes, sonidos ElevenLabs); Beltrán elige ahí antes de tocar Unreal"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-21T20:08:10.055Z
---

Beltrán pidió (2026-11-21) diseñar la estética de la obra **probando cada elemento en WebGPU primero** y después rehacerlo en Unreal. El primero es Alma: `web/alma-lab/` (servidor `alma-lab` del launch.json, puerto 8769, sirve la raíz del repo; abrir `/web/alma-lab/`).
- Pedido: cuerpo **mate, no translúcido**, azules claros con sombra de color rica, que se note que es un ser que habla (agente de IA), entrada/salida/viaje con sonido, todos los ajustes y audios cambiables. Nada de neón.
- Hechas: Current (réplica exacta de `M_Alma` leída por MCP: unlit translúcido, Fresnel sobre la normal SIN deformar → la deformación solo se ve en el borde) y tres propuestas: A Membrane (anillos por sílaba), B Chorus (bandas → lóbulos y color de sombra), C Contour (la onda recorre el contorno + anillo de aire). Compare 4.
- 11-21 (2.º pedido): **signo de voz** al centro de la cara (tres puntos, líneas, barras o anillo; en la piel, dentro con paralaje, o flotando al frente), por defecto A puntos, B líneas, C líneas adentro.
- 11-21 (3.er pedido: "muy 2D", faltan partículas): signos **3D** (Moons, Orbits, relieve en la piel) y partículas (Voice shells por sílaba, Orbit swarm, Flow; perlas mate 3D o estelas). Defaults: A lunas + ondas, B líneas en relieve + enjambre, C órbitas + estelas. localStorage pasó a `almaLab.v2`.
- Efectos en `Recursos/Audio/Alma/SFX/` (`tools/alma_lab/gen_sfx_alma.py`), crudos. La clave de ElevenLabs ya tiene `sound_generation` (11-21).
- 🔴 La API de efectos devuelve **estéreo**; `gen_sfx_v6.py` lo guardó como mono → los `SFX_V6_*` duran el doble y suenan una octava abajo (el Director lo corrigió el 11-21: encabezados de los 57 wav a estéreo y generador arreglado).
- 11-21: encargo pasado al **Director** (sesión VR Unreal): recrear el preset `web/alma-lab/presets/TestAlma.json` (A · Membrane) en Unreal, nivel de prueba negro, BP_Alma duplicado + material opaco mate, botones láser Speak/Stop/Appear/Disappear/Move, empaquetable. Está en su cola hasta que el editor quede libre.
- 11-21: **Proto Lab** `web/proto-lab/` (mismo servidor): las 5 protoamebas como **hijas de Alma** (pedido de Beltrán: "las de hoy tienen las transparencias feas y el neón de Alma"; "piénsalas como hijas de Alma"): cuerpo, luz y sombra índigo de TestAlma; cada una su tono pastel, semilla, pétalos, alto, flotar y nota (sonidos con pitch). Hover, select, las otras se van, viaje, carga con latido y nivel 0-5; resorte de flotabilidad; Alma detrás. SFX en `Recursos/Audio/ProtoAmeba/SFX` (`tools/proto_lab/gen_sfx_proto.py`). Comparte `audio.js`, `ui.js` y el manifest del alma-lab.
- 11-21 (4.º pedido: "se ven muy metálicas más que mate"): modelo **mate** compartido `web/alma-lab/matte.js` (Oren-Nayar con wrap, normal suavizada hacia la esfera, sombras levantadas hacia el tono medio, borde de terciopelo en vez de rim brillante, grano fijo en la piel que se apaga con la distancia). Lo usan los dos labs; sheen por defecto 0. Los valores (rough 0,9 · normalSoft 0,3 · shadowLift 0,2 · velvet 1 · grain 0,035 · grainScale 170) se agregaron a `TestAlma.json`. El Proto Lab pasó a `protoLab.v2`.
- 11-21: el **Director** confirmó que el agente de Unreal ya armó el material de Alma (3 nodos Custom) con `matte.js` y esos valores; el satinado quedó en 0,1 (lo guardado) para que Beltrán decida en el visor (si se ve metálico, a 0).
- Pregunta abierta: cuando Beltrán guarde un preset del Proto Lab, ¿se lo paso al Director para el mismo nivel de prueba? Se saca de su Chrome (localStorage `protoLab.v2`) a `web/proto-lab/presets/<nombre>.json` (como se hizo con TestAlma).
- Falta: su pasada en el visor de la Alma nueva; elegir y ajustar las protoamebas.

**Why:** quiere decidir mirando, rápido, sin pagar el ciclo de Unreal/visor en cada prueba ([[beltran-autora-mirando]]).
**How to apply:** próximos elementos estéticos = laboratorios hermanos en `web/` con la misma base (WGSL portable: sumas de senos, sin texturas, unlit opaco con luz propia). En VR, lo que depende de la mirada va contra el centro de la cabeza. Relacionado: [[alma-arquitectura]], [[voces-elevenlabs-sin-proceso]], [[elevenlabs-acceso]].
