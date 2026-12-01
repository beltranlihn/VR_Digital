---
name: estado-2026-09-27-anillo-carga
description: "SM_ChargeRing_SC: anillo contenedor de la ameba (5 cavidades de luz = 5 etapas) modelado headless en Blender, importado con sus 2 materiales unlit en Mechanics/ChargeRing; falta veredicto, Blueprint y visor"
metadata:
  node_type: memory
  type: project
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-27T21:48:30.747Z
---

**2026-09-27 — chat "modelos 3D y assets" (en paralelo a otro agente que trabajaba un nivel).** Primer asset: el anillo contenedor de la proto ameba, pedido por Beltrán con referencia visual (anillo metal mate, 5 hendiduras de luz, vacío central, bisel en todo, **igual por ambas caras**).

- Hecho: `/Game/SoulCharger/Mechanics/ChargeRing/` → `SM_ChargeRing_SC` (19k tris, sin colisión), `M_/MI_ChargeRing_Frame_SC` (metal unlit con luz fingida + la luz tiñe las paredes), `M_/MI_ChargeRing_Light_SC` (carga por etapa por UV). Guardado con rutas explícitas. **Sin commitear.**
- Fuente: `blender-3d/scripts/gen_charge_ring.py` (headless; Blender GUI no estaba abierto) + tracker `blender-3d/assets/charge-ring.md` (contrato de UV, parámetros, verificación).
- Orden de etapas = el de la referencia, antihorario desde arriba-izq: Entering, Recognizing, Loving, Attracting, Surrounding (coincide con los colores oficiales).
- ⬜ Falta: veredicto de Beltrán sobre la forma · Blueprint/función que lo ponga alrededor de la ameba y empuje `Charge_<Etapa>` · visor.

**Why:** los anillos animados actuales "no se ven ordenados"; esto los reemplaza por un objeto físico.
**How to apply:** antes de retocar, leer el tracker; el script es la fuente (regenera determinista), reimportar = borrar el asset y `import_file` (no sobrescribe). Ver [[no-preguntar-cada-ajuste]] y [[script-que-falla-borra-el-nivel]].
