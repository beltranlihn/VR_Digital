# HUD v3 + contenedor de carga (`SK_HUD3_SC`, `SK_Contenedor3_SC`)

## Propósito
Rehacer con cuidado el HUD2 y el contenedor del paquete v2, que en Unreal se veían blancos y planos, con normales manchadas, malla visible en la lámina y sombras de la escena. Mismo diseño de la v9: píldora, dos cunas, ventana del EEG y "piedra en capas". En las 3 opciones de carga ganó la **B: segmentos de piedra**.

## Estado
- 2026-11-23: aprobado en `web/hud-lab`.
  - El HUD: *"Perfeecto"*.
  - La opción B y el armado: *"Super. Ahí está"*.
- 📦 Paquete en `VR_Test/Saved/ClaudeScripts/ParaImportar/HUD3/` (LEEME, prueba reimportada y video).
- Video y fotos en `D:\Studio\02_Proyectos\06_VR Development\Soul Charger - Modelos nuevos/8 HUD y contenedor/`.
- ⬜ Unreal: Beltrán se lo pasa él mismo al Director.

## Construcción (`HUD3/scripts/gen_hud4.py`, Blender sin interfaz)
- **Analítica.** Cada pieza es una isla con la costura duplicada:
  - **torneadas:** cunas, aros, cápsulas y el contenedor suelto entero;
  - **filas a lo largo del contorno:** banda, canto y paredes de la espalda;
  - **filas a lo largo de la ventana:** el marco;
  - **CDT uniforme** solo en lo plano: la cara, la placa de atrás, la lámina y la tapa de cada segmento.
- Normales exactas.
- **Ventana exacta:** recta, arco concéntrico a la cuna y empalme r 0,12. El SDF aproximado dejaba esquinas poligonales y muescas.
- **Zona de la cuna:** cuna (hasta 0,80 RC), aro de carga (0,80–0,90) y cara. La opción B tiene 5 segmentos sobre un piso celeste.
- **Oclusión horneada** con BVH: 64 a 96 rayos, 2 pasadas de suavizado, costuras promediadas.
  - Los segmentos NO proyectan oclusión porque se mueven; antes dejaban manchas en la cara.
- **Contenedor suelto:** espalda en lente semielipsoide. El tambor hondo hacía bandas.
- **Contrato del material:** unlit, el volumen viene de los UV:
  - UV1 (jd, pieza), UV2 (carga, cinta), UV3 (AO, nx), UV4 (ny, nz);
  - V guardado como 1 − valor, porque Unreal invierte V.
- **Lab** `web/hud-lab`: muestra las mismas mallas (`*.bin`) con la misma fórmula, las almas con el sombreado de Alma y el armado por grupos.

## Regenerar
```
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud4.py -- web/hud-lab "hud:A,hud:B,hud:C,cont:A,cont:B,cont:C"
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/HUD3/scripts/export_hud4.py -- VR_Test/Saved/ClaudeScripts/ParaImportar/HUD3 web/hud-lab/presets/Beltran_2026-11-23.json
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/HUD3/scripts/verify_hud4.py -- VR_Test/Saved/ClaudeScripts/ParaImportar/HUD3 <salida>   (QUICK=1)
```

## Trampas pagadas
- La espalda armada como superficie de alturas sobre CDT, con paredes empinadas, salía abollada. Va torneada.
- Lo que se mueve (los segmentos) no puede proyectar oclusión horneada.
- **El orden del armado:** primero lo blanco del frente. Si la espalda llega primero, se ve su interior como un bulto oscuro.
- **Reimportar:** las tomas también animan el transform del objeto armature. Para girarlo hay que usar un padre.
- **Clip de cámara:** `clip_start` 0,1 m abría agujeros falsos en tomas cercanas. Va 0,002.
- **Hueco del índice de pieza:** si se saltea un número (6 = gotas, sin uso), hay que mapear pieza → color.
