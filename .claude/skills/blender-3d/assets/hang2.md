# Hang 2 "Neotone" con botones de piel de Alma: `SK_Hang2_SC` + `SM_Hang2_Boton_*_SC` (2026-11-24)

**Pedido de Beltrán:** *"te pones a trabajar en el Neotón, en la versión que tiene los botones tipo ameba. Diseñale una buena animación de entrada y lo dejas listo también para cargar en el Unreal"*. Es la versión A del Hang Lab; la historia del diseño está en la memoria `hang-lab-botones-alma`.

## Dónde
- **Lab:** `web/hang-lab/` (botón Appear/Leave). Exporta con `__hang.exportPackage('hang2_export.json', 768)`.
- **Paquete:** `ParaImportar/Hang2/` (LEEME, `piezas.json`, `preview/`).
- **Scripts:** `Hang2/scripts/gen_hang2.py`, `verify_hang2.py`, `piezas_hang2.py`. Copia en `tools/bp_fuentes/Hang2/`.

## Contrato
**La piedra:**
- SK con 12 huesos (una pieza = una isla = un hueso) y la animación de las piezas (1,5 s / 1,2 s).
- Color horneado en UV con **dos versiones**, nido vacío y con su botón, más el índice del botón más cercano. El material las mezcla con Custom Primitive Data 0..8 (el brote de cada botón).
- Las juntas son cintas de 1,2 mm.

**Los botones:**
- 9 SM con origen en el centro de su esfera y +Z = el eje.
- UV con la esfera unitaria y el peso de piel.
- El material de piel de Alma lo arma el Director desde `shaders.js`.
- **Todo en cm.**

## Trampas pagadas
- 🔴 **Un Skeletal Mesh de Unreal acepta como máximo 4 canales UV.** El primer paquete traía 5 (UV0 planar + 4 de datos) y el Director lo atajó. Se sacó el UV0 planar, así que la piedra va con UV0..UV3 de datos. Va para todos los SK de la familia (el HUD3 trae UV0..UV4).
- **`asm` es palabra reservada de WGSL** (la misma trampa de la plataforma de escaneo).
- **El decimate de Blender con `vertex_group` solo decima lo que está en el grupo:** la protección invertida dejó 169k–200k triángulos. Sin grupo da el objetivo exacto. Los dientes de las paredes de los nidos se arreglan exportando más fino (768 columnas) antes de decimar.
- **`new_from_object(..., preserve_all_data_layers=True)` exige `depsgraph=`.** Sin él devuelve una malla vacía.
- **Un nido vacío con su gap oscuro se ve como un agujero negro.** Se hornea un color "vacío", sombreado con la normal suave de la cúpula, y se mezcla con el brote.

## Números
| Pieza | Triángulos |
|---|---|
| Piedra | 52.127 (48k + 4,1k de juntas) |
| Cada botón | 2.072 |

Caja: 52,4 × 52,4 × 13,9 cm. Estado: 🟢 paquete listo (2026-11-24). **Al Director, cuando Beltrán lo diga.** El Director ya lo pidió.
