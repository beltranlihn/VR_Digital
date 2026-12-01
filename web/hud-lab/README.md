# HUD Lab

Es el HUD de la obra y el contenedor de carga, rehechos con cuidado el 2026-11-23. Se abre con el servidor `alma-lab` en **http://localhost:8769/web/hud-lab/**.

- **Lo que se ve acá es lo que va a Unreal.** Las mallas (`hud_*.bin`, `cont_*.bin`) las genera `VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud4.py`, y el material es la misma fórmula unlit del LEEME del paquete. No hay luces de escena: el volumen sale de los tonos de las piezas, las juntas y el sombreado horneado.
- **Selectores:**
  - *HUD* o *Loose container* (el contenedor suelto);
  - la carga: *A · Channel* (canal), *B · Segments* (segmentos, la elegida) y *C · Lines* (líneas).
- **Botones:**
  - *Assemble* y *Disassemble*: el armado por grupos (perilla *Assembles in*);
  - *Charge it*: simula la carga de las 5 etapas.
- **Las almas** usan el sombreado de Alma (`alma-lab`), con los valores de Beltrán. En la obra vienen de Unreal.
- **Valores aprobados:** `presets/Beltran_2026-11-23.json`.
- **Paquete para Unreal:** `VR_Test/Saved/ClaudeScripts/ParaImportar/HUD3/` (LEEME).

## Regenerar las mallas del lab
```
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud4.py -- web/hud-lab "hud:A,hud:B,hud:C,cont:A,cont:B,cont:C"
```
