---
name: estado-2026-09-07-voidfield-giro
description: "BP_VoidField_SC pasó de deriva 2D a GIRO por esfera (6 perillas E - Giro); verificado en viewport, falta visor y sigue sin commitear"
metadata: 
  node_type: memory
  type: project
  originSessionId: 4e90c9f4-3819-4c48-969b-a48e35166655
  modified: 2026-09-07T16:05:17.434Z
---

2026-09-07 (3ª tanda de la jornada, después del túnel de anillos): Beltrán pidió "arreglar el BP_VoidField — control para animar las esferas con los puntitos; cada esfera debe poder girar en sentidos y velocidades distintas para lograr el parallax".

Hecho: la **deriva 2D se eliminó entera** (material y BP) y se reemplazó por **giro real por cascarón** con `RotateAboutAxis` sobre `normalize(LocalPosition)`. Perillas nuevas en cat. `E - Giro`: `SpinSpeed0/1/2` (grados/seg, **el signo es el sentido**) y `SpinAxis0/1/2`. La función `ApplyVoidDrift` se borró; ahora es `ApplyVoidSpin`. Ya no hay multiplicadores hardcodeados por capa.

Se encontró de paso un bug que llevaba semanas: los `+137°`/`+251°` de la deriva vieja eran **vueltas enteras** para el nodo `Cosine` del material (`Period=1`), así que **las tres capas derivaban en la misma dirección**. Anotado en `gotchas.md` §312-314.

**Why:** el paralaje es lo único que vende la escala infinita del vacío, y con las tres capas moviéndose igual nunca existió.

**How to apply:** los defaults (1,2 / −0,7 / 0,35 °/s y tres ejes inclinados) son **un punto de partida, no una decisión autoral** — Beltrán los elige mirando (una celda del patrón ≈ 360/Tiling ≈ 2°, así que por debajo de 0,2 °/s no se percibe). 🔴 Verificado solo en el viewport del editor (2 capturas a 9 s: 25 % de píxeles distintos, sin polos ni costuras); **falta el visor**, que es el único lugar donde se juzga el paralaje. 🔴 **Nada commiteado** — sigue la racha de jornadas sin commit. Ver [[estado-2026-09-07-ring-tunnel]] y [[beltran-autora-mirando]].
