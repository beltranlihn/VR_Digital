---
name: scan-lab-plataforma-manos
description: "2026-11-23: plataforma flotante para escanear las manos, en web/scan-lab (WebGPU): superelipse 'piedra en capas' + lámina con dos manos (SDF) + barra de escaneo + aros de luz desde el canto; propuesta, falta su veredicto"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-23T18:27:17.806Z
---

**Pedido de Beltrán (23-11):** una plataforma que flota frente a nosotros. Ponemos las manos, se enciende y escanea emitiendo aros de luz. Tan elegante como el sensor de Breath, con un plano que tenga la silueta de las manos. "Ábrelo en WebGPU también".

**Hecho:** `web/scan-lab/`, en el servidor `alma-lab` (8769), en `/web/scan-lab/`; el README tiene todo.
- 54 × 32 × 4,5 cm, superelipse n 3,4, inclinada 14°.
- Capas de la familia: cara blanca, canto definido, banda, junta con cinta de luz, base celeste retirada.
- Lámina lechosa con dos manos hechas con un SDF 2D (palma + cápsulas).
- Escaneo: wake → barra (2 pasadas) que enciende las líneas de las manos → aros con la forma de la plataforma → destello y acorde.

**v2 (23-11):** "no se ve elegante como el sensor o la paleta (líneas y bordes muy finos marcando las piezas); las manos horribles y geométricas".
- Ahora: contorno orgánico tipo poroto, volumen mullido y todas las líneas a distancia constante del contorno (hairline + escalón con cinta de luz + plano). La junta va en el costado, con la base celeste retirada.
- Manos REALES: la mano del GLB de Descargas, abierta en el rig (`scratchpad/hand_pose.py`, pulgar −14°), silueta dorsal → SDF suavizado → textura.
- Lección: las siluetas figurativas se sacan de un modelo real; nunca se arman con cápsulas.

**Guardado (23-11):** "está bien, guarda los parámetros que tengo en Chrome".
- Leídos de su localStorage (`scanLab.v2`) → `web/scan-lab/presets/Beltran_2026-11-23.json` (colores lineales).
- Además son los defaults del lab: 58 × 34, n 2,95, bend 1,6, alto 4,25, canto 1,05, junta 0,51, base 0,08, canto inferior 1,45, lente 1,95, inclinación 18,5.
- Pidió la zona de las manos un poco más oscura que el plano: `sWell` #c8d2ea. El lab migra a `scanLab.v3` y reemplaza el sWell viejo si no lo había tocado.

**23-11:**
- Al tocarla, el plano se hunde (resorte, 0,35 cm) y se ilumina más fuerte, desde abajo y desde el borde.
- Perilla `frame` para hacer el marco más delgado respecto del plano.

**23-11 (2.º guardado):** preset `presets/Beltran_2026-11-23b.json` (marco 0,53, manos más oscuras, hundimiento y luz) = defaults del lab. Los aros de luz salen a la altura del plano y bajan con él cuando se hunde (antes salían de la junta del costado).

**23-11:** "cuando suelto se corta de la nada; debería desvanecerse".
- Ahora todo se desvanece en `fadeOut` (1,2 s): barra (queda quieta y se apaga), líneas de las manos, luz, cinta y zumbido.
- El progreso se reinicia recién al terminar el desvanecido.
- Regla: ningún efecto de luz se corta en seco; siempre se desvanece.

**23-11:** "el scan debe suceder a la altura donde bajó el plano".
- La luz, la barra y la cinta ahora empiezan al pie del escalón (`dFoot`). Antes la cinta y el borde iluminado quedaban en la parte alta del escalón, que no baja.
- Preset `c` (sin flotar, hundimiento 0,26) = defaults actuales.

**23-11:** armado en la web, botones Assemble/Disassemble.
- v1: capas enteras escaladas desde el centro → "uu quedó horrible".
- v2: base, costado y marco en MITADES que llegan girando (sensor/mando), y el plano gota → disco → píldora → esquinas (panel); tabla en el README.
- Regla: el armado de la familia es por mitades que encajan y frentes que crecen sin estirar; nunca inflar capas enteras.
- Trampa: `asm` es palabra reservada en WGSL (se usó `apr`).
- Trampa (v2 en Chrome: "se desarmó en un mesh poligonal", un rombo gigante): con piezas movidas en el vertex shader sobre UNA malla, los triángulos que unen dos piezas se estiran entre ellas. Arreglo: id de pieza como punto en un círculo (varying) + "encajada"; el fragment descarta el triángulo mixto mientras alguna no esté en su sitio. Yo había dicho "verificado": revisar SIEMPRE T=0 y varios T con capturas, no solo el final.

- Velocidad: armado 0,9 s, desarmado 0,72 s (perilla `asmTime`). Beltrán: "Perfe".

**📦 LISTO PARA IMPORTAR (2026-11-23):** `VR_Test/Saved/ClaudeScripts/ParaImportar/PlataformaEscaneo/` (LEEME, SK con 6 mitades por hueso + 37 morphs del plano, SM, aros, textura SDF de manos, prueba reimportada). Video y fotos en `D:\Studio\02_Proyectos\06_VR Development\Soul Charger - Modelos nuevos/7 Plataforma de escaneo/`. Tracker `.claude/skills/blender-3d/assets/scan-plat.md`. Al Director SOLO cuando Beltrán diga.

El hang queda guardado como estaba (`web/hang-lab`, versión A): [[hang-lab-botones-alma]]. Línea de diseño: [[direccion-de-arte-objetos-2026-11-21]], [[sensor-v4-piedra-en-capas]].
