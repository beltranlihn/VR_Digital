# Portal de salida del Hall V7: `SK_Portal_SC` (PROPUESTA 2026-11-23, estudio V7, tarea V7-007)

**Pedido (PLAN-V7 §3.4, brief de ART):** el portal por el que el usuario sale del Hall mientras todo se funde a blanco; el mismo sirve en el final. Familia "piedra en capas" (caras blancas, junta oscura fina, espalda celeste pálido), mate, nada figurativo. Aro vertical por capas de ~2,2 m con una membrana de luz adentro. Armado desde el centro en 1,5 s y desarmado en 1,2 s, sin que se sienta un estiramiento de escala. ≤ 10.000 triángulos, 1 opaco + 1 membrana unlit. Tope 90 min.

Estado: 🟢 modelado · 📦 paquete en `ParaImportar/Portal/` (reimportado y verificado en Blender limpio) · ⬜ Beltrán no lo vio · ⬜ Unreal (V7-109: importa MEC, material MAT).

## Bocetos (≈15 min, `ObraV7/blender/portal/renders/bocetos*/`)
- **A · aro**: sección pareja, frente y espalda del mismo ancho. → ojo de buey / tapa de lavarropas: la espalda y la junta no se ven de frente.
- **B · terrazas**: banda blanca angosta adelante, banda de atrás más ancha que asoma como escalón. → se lee la familia, pero con 15 cm de hondura parece un tubo.
- **C · guijarro**: contorno que engorda hacia abajo a la derecha. → orgánico, pero sin el escalón vuelve a ser A.
- **Elegido: B2 = B con hondura (26 cm) + la asimetría de C solo en la espalda + cantos más vivos.** De frente: banda blanca, junta oscura y halo celeste que engorda hacia abajo a la derecha (la espiral de la base del Hall2). Hoja: `renders/bocetos2/hoja.jpg`; final: `renders/v7/`.

## Forma (variante `V7` en `portal_geo.py`, metros)
- Abertura r 0,82 (Ø 1,64) · banda blanca hasta r 0,99 · espalda hasta r 1,08 + 0,14·w^1,6 (w máx a −40°: abajo a la derecha, r 1,22).
- Ejes Blender: aro en XZ, origen = centro de la abertura, cara a −Y. Cara blanca en d −0,16 (domo 8 mm), junta inclinada `d = −0,02 + 0,03·z` (estrato), separación 8 mm, espalda retirada 16 mm (línea de sombra) hasta d +0,10.
- Cantos: r 17 mm adelante, 14 mm atrás.
- **Zonas** (una por cara, en UV2.x): 0 cara #F4F2EE · 1 junta #4A4744 · 2 espalda #B9CBE6.
  - La junta visible es una **franja de 1 cm** en la espalda al pie de la banda blanca (de r 0,98 a 1,00) + una franja al borde del túnel en la cara de atrás del frente.
  - 🔴 Las caras ocultas (atrás del frente, frente de la espalda debajo de la banda) son **celestes**, no oscuras: en el armado se ven, y oscuras daban arcos negros grandes (v1 del paquete). Beltrán rechazó el negro en el mando.
- **Piezas**: 3 por estrato, cortes de ancho constante (5 mm: el ángulo del corte se corre `asin(2,5 mm / r)`), tapas de corte oscuras. Cortes frente 18/141/262°, espalda 78/203/322° (no coinciden: piedras trabadas).
- **Membrana**: disco polar (80 × 5 anillos) en d −0,02 (dentro del túnel), rho 0→1 hasta el labio + 6 mm.
- Geometría analítica: perfiles cerrados (tiras con su zona) barridos por ángulo; sin booleanos ni SDF. 128 columnas por vuelta.

## Armado (`export_portal.py`, piezas rígidas con hueso en su centroide)
- Cada pieza nace en el centro (dentro de la luz, 30 cm atrás la espalda, 15 cm el frente), viaja hacia su lugar (`back` 0,45) girando 40° alrededor del eje (`back` 0,9; espalda y frente en sentidos opuestos). Toma su tamaño en la primera mitad del recorrido (`back` 1,0) y después solo viaja: el aro nunca escala entero.
- Tiempos: espalda 0,05-0,75 / 0,12-0,82 / 0,19-0,89 · frente 0,30-1,02 / 0,37-1,09 / 0,44-1,16.
- Membrana por material con `ArmadoT`: semilla de luz (rho 0,05) 0-0,2 s; se abre 0,95-1,45 s.
- Desarmado = armado al revés en 1,2 s (`pose(1,5·(1 − f/n))`), como el sensor.
- Recomendado: membrana **opaca** (WPO o Masked): con el velo blanco serían dos translúcidas a pantalla llena.

## Paquete (`ParaImportar/Portal/`)
- `SK_Portal_SC.fbx` (8.008 tris, 7 huesos, 2 tomas, 2 slots) · `SM_Portal_SC.fbx` (7.288) · `SM_PortalMembrana_SC.fbx` (720) · `piezas.json` · `Portal_Quest.blend` · `LEEME.md` · `preview/`.
- Caja armada 224,9 × 26,8 × 224,2 cm, igual exportada y reimportada.
- UV0 planar · UV1.x PieceId · UV2.x Zona · UV3.x rho. Sin texturas.
- Regenerar: `blender -b --factory-startup -P export_portal.py -- <ParaImportar/Portal> V7` (≈1 s) y `verify_portal.py -- <ParaImportar/Portal> <preview>` (≈45 s). Bocetos: `gen_portal.py -- <dir> A,B,C <muestras> 1,2,3,4 [blend]`.

## Trampas pagadas
- Headless con `--factory-startup`: después de borrar los objetos de la escena por defecto, `view_layer.objects` devuelve `None` hasta `view_layer.update()`; `quest_export.select_only` falla con `'NoneType' object has no attribute 'select_set'`.
- `Object.bound_box` de una malla con esqueleto recién importada mide la pose del cuadro actual (con la toma de armado en el cuadro 1 da solo la membrana): medir con la malla evaluada en el último cuadro.

## Log
- **2026-11-23 02:47-03:01** — bocetos A/B/C, B1/B2, paquete V7, prueba reimportada, LEEME.
