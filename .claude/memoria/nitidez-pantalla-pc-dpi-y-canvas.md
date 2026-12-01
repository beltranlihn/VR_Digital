---
name: nitidez-pantalla-pc-dpi-y-canvas
description: "Lección cara del 2026-11-13 (Inner Canvas, TV 4K): una build de Windows de Unreal no reconoce la escala de Windows y se estira; mis capturas mostraban lo mismo estirado y le dije a Beltrán 3 veces que se veía bien. Cómo verificar y arreglar."
metadata:
  node_type: memory
  type: feedback
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-13T14:05:24.489Z
---

**Qué pasó:** la pantalla del PC (build Win64 de Unreal) se veía pixelada en el TV 4K. Beltrán mandó fotos 3 veces y yo,
mirando MIS capturas (`CopyFromScreen`) a tamaño reducido, dije que estaba nítido. Las capturas mostraban el MISMO estiramiento
que el TV: de lejos parecían bien.

**Causas reales, en orden:**
1. **El juego no reconocía la escala de Windows.** Unreal en modo juego solo se declara DPI-aware con
   `[/Script/Engine.UserInterfaceSettings] bAllowHighDPIInGameMode=True` (`SlateApplication.cpp`). Con el TV al 300 %, Windows le
   daba 1280 × 720 y lo estiraba ×3: bordes rectos nítidos, letras y trazos en bloques de 3 × 3. `-ini:...` por línea de comandos NO
   alcanzó. **Arreglo probado:** `set __COMPAT_LAYER=HighDpiAware` en el `.bat` antes de `start` (awareness 2, DPI 288, 4K real).
   Abrir siempre con el `.bat`, nunca con el `.exe`.
2. **El texto del Canvas (HUD) no se filtra:** con `:Scale` ≠ 1 salen dientes. Una fuente por tamaño (LegacyFontSize n) a escala 1 y
   posición entera; el raster sale ~1,45× lo estimado: calibrar MIDIENDO.
3. **La captura de escena no tiene antialiasing:** mostrada 1:1 en 4K tiene dientes. RT al doble de la celda + el HUD la reduce a la
   mitad = antialiasing 2×. Costo medido: nada (44 FPS con 4 capturas de 3840 × 1976).

**Why:** perdimos ~1 h el día del evento, con Beltrán apurado ("por favor, un poco de atención"). Lo de "declarado ≠ aplicado" vale
también para la resolución: que la ventana mida 3840 × 2160 no prueba que dibuje en 4K.

**How to apply:**
- Si Beltrán dice que algo se ve mal en SU pantalla o visor, **su foto manda sobre mi captura**. Buscar la diferencia, no defender
  la captura (ver [[verificar-estado-estable-no-spawn]]).
- Nitidez se verifica **ampliando sin filtro (NEAREST ×3-5) un recorte a tamaño real**, o midiendo píxeles vecinos idénticos en
  bordes (nativo ≈ 2-4 %; estirado ×3 ≈ 60-70 %). Y preguntando a Windows: `GetWindowDpiAwarenessContext` de la ventana (0 = no
  reconoce la escala).
- Toda build de Windows de Unreal que vaya a un monitor con escala ≠ 100 %: lanzar con `__COMPAT_LAYER=HighDpiAware` (o activar
  `bAllowHighDPIInGameMode` en una config solo de Windows y verificarlo).
- Tamaños de pantalla: `Screen.Bounds` miente con escala; usar `EnumDisplaySettings` (DEVMODE).
Detalle técnico: tracker `.claude/skills/unreal-vr/blueprints/InnerCanvas.md` ("Pantalla del PC en el TV 4K").
