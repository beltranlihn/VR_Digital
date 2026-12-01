# Túnel de Mind (metaballs con poses) — `tools/tunel_mind/gen_tunel.py`

**Estado (2026-11-23):** v1 de las poses hecha y mostrada a Beltrán. Todavía no está en el lab ni en Unreal.

- **Por qué en Blender:** en el lab WebGPU, la pared proyectada en tiempo real sobre una grilla fija salía con normales pobres,
  cortinas y dientes (una malla de una sola capa no puede dibujar dónde una forma tapa a otra). Se pasó al método de Breath:
  malla limpia offline + poses con la misma topología, que se mezclan en el VS.
- **Generación (headless):** `blender.exe -b --factory-startup --python tools/tunel_mind/gen_tunel.py -- <out> step=pose_a|poses|morph res=0.08`
  - Pared = METABALLS de Blender: grilla grande (celda 1,7 m, radios 0,85-1,55, entran 22-85 %) + chicas (×0,5, un tercio de
    las celdas) + **cáscara exterior densa con desorden** (paso 0,55, r 1,0 a R0+1,35), para que la piel interior no tenga huecos
    hacia afuera.
  - Piel interior = todas las componentes con mediana de radio < R0+0,9 (incluye bolitas sueltas). Tramo x de −6 a 26 m. Suavizado
    laplaciano de 6 pasadas con el borde fijo.
  - Malla base = pose A decimada (57.577 vértices, 98.870 caras). Poses B-D = la misma malla: el desplazamiento de las esferas
    (gaussiano 1,1·r) como guía → ajuste a lo largo de la normal (raycast ±0,35, normal de la superficie que coincida) →
    correcciones suavizadas (12 pasadas) → ajuste final corto (±6 cm). Triángulos dados vuelta: 56-73 por pose (0,07 %).
    El ajuste al punto más cercano daba ~1.300 (pliegues).
  - Poses: deriva ±0,15 celda, respiración ±12 %, profundidad ±0,13.
- **Salidas:** `tools/tunel_mind/out/tunel_poses.blend` (objeto `SM_TunelMind`, shape keys A-D), hoja
  `docs/neurona-mind/blender_tunel_poses.png`, morphing `docs/neurona-mind/blender_tunel_morph.mp4`.
- **Pendiente:** bajar vértices para Quest (57k es mucho); hornear normales y luz por pose a textura (como `T_ElegPoses*`);
  definir cómo avanza hacia el usuario (mezcla que viaja por x, o tramos en cadena); llevarlo al lab; las gotas siguen siendo
  piezas propias.

## v2 (2026-11-23, tras "se ve bastante geométrico; el Quest aguanta varios vértices, Breath tenía muchísimos")
- **Rigidez de las metaballs 1,1** (antes 2,0): uniones blandas y líquidas. La 0,8 aplana demasiado la pared.
- **Resolución del polygonizer 0,095 SIN Decimate:** 152.561 vértices, 184.367 caras, triangulación pareja. El Decimate dejaba
  facetas irregulares.
  - ⚠ Trampa: el peso del grupo de vértices del Decimate indica QUÉ se reduce (hace falta `invert_vertex_group`).
- **Suavizado Taubin (λ 0,5 / μ −0,53, 14 iteraciones):** quita la marca de la grilla sin encoger.
- **Poses:** las bolitas chicas se mueven la mitad (sus cuellos no cambian de forma), las correcciones se suavizan 24 pasadas y
  la pose se relaja con Taubin (8 pasadas). Resultado: **0 triángulos dados vuelta** en B, C y D (antes 215 a 650).
- Entregado: `docs/neurona-mind/blender_tunel_poses_v2.png`, `blender_tunel_morph_v2.mp4`; `.blend` en `tools/tunel_mind/out/`.
- Comando: `blender.exe -b --factory-startup --python tools/tunel_mind/gen_tunel.py -- <out> step=poses res=0.095 stiff=1.1`, después `step=morph`.
