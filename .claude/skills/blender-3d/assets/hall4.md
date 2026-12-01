# Hall4 + Portal3 (2026-11-24)

**Qué es:** el Hall "Bowl" con los valores finales de Beltrán en `web/hall-lab` (radio 9,35, banco 19 × 49 con bisel y línea de canto, puerta Ø 290 a 1,80 m con marco, placas), la base nueva en capas como SK con su bucle, y el portal que nace desde su centro.

**Paquetes:** `ParaImportar/Hall4` (Sala, Exterior, SK/SM Base, Entrada, SueloLuz, Hoja, Haz) y `ParaImportar/Portal3` (SK/SM). Cada uno tiene LEEME + piezas.json; la prueba está en `Hall4/preview/`.

**Cómo se regenera:**
1. En el lab, `__hall.exportPackage('hall4_export.json', 128)`, con el receptor del puerto 8790 (scratchpad `save_server.py`).
2. `gen_hall4.py <export> web/hall-lab ParaImportar/Hall4 ParaImportar/Portal3`.
3. `verify_hall4.py ParaImportar/Hall4 ParaImportar/Portal3 ParaImportar/Hall4/preview <export>`.

**Decisiones y trampas:**
- `gen_hall4.py` sale de gen_hall3 por reemplazos (`scratchpad/make_gen_hall4.py`).
- **Lo nuevo:** `build_frame` (la malla del marco, del lab, s = −10), la línea de canto (strip en `benchLineS`), `build_base` + `base_pose_lab` (bucle / aparece) y `portal_pose_lab` (crece desde el centro; huesos en identidad).
- 🔴 **El boolean EXACT de la puerta sobre la cáscara exterior** deja las caras del cilindro dentro del túnel sin color UV (se veían verdes): se borran las caras con Color_RG = 0 (253).
- Base: el plato del SK queda en reposo, sin inclinación, a `plateY0`. El bucle aplica `T(yc)·Ry(ψ)·Rx(α)·Ry(−ψ)·T(−plateY0)`; el anillo gira `−2π/N·fase`.
- Portal: la escala no uniforme del cuenco tiene un mínimo de profundidad de 0,3 (si queda plano, el cuenco y su cáscara chocan).
- En la reimportación, las acciones de Blender se llaman `Rig|Rig|A_...`: hay que buscarlas por subcadena.
- **24-11, tarde: dos defectos que Beltrán vio en VR** (Director, `Test_V7Objetos`). Se arreglaron y se reentregaron solo Sala y Exterior.
  - **Hueco abajo en el círculo de la puerta.** `radius_at` saltaba la pieza 0, y la mitad baja de la curva piso–muro es pieza 0. Por eso el paso arrancaba 23 cm detrás de la pared. En el lab ya estaba bien (`radiusAt`). 🔴 **Lección: un arreglo hecho en el lab hay que llevarlo también al generador.**
  - **Línea negra en el canto del escalón.** La cáscara exterior copiaba el perfil entero desplazado 6 cm, banco incluido. Con 64 lados, la copia del techo de la ranura del pie asomaba hasta 1 cm por delante del frente. Ahora la cáscara salta las filas entre el primer anillo `skip` (el pie del banco) y el siguiente (el fin del asiento).
  - **Prueba nueva:** `Hall4/scripts/diag_ext.py` (copia en `tools/bp_fuentes/Hall4/`) renderiza 28 vistas interiores con y sin la cáscara, y cualquier píxel distinto es un defecto (antes 17.686, ahora 0). Fondo magenta: un píxel magenta es un hueco al vacío.
  - 🔴 Un desplazamiento de 6 cm sobre detalles más chicos (ranura de 8 cm, bisel de 2,5 cm) **se dobla**: la cáscara solo debe seguir las superficies grandes.
- **24-11, noche: las líneas del marco de la entrada de afuera "quedan salidas, no cierran"** (Beltrán en VR). Se reentregaron Entrada y Sala.
  - En el lab, las juntas de la cara son una máscara del shader que solo pinta la cara plana. En el generador eran cintas planas a `zF` hasta `Rp`, pero el borde se redondea (e = 4,5 cm), así que flotaban fuera de la silueta. 🔴 **Lección: al pasar una máscara del lab a geometría, la cinta tiene que seguir la superficie real.** `on_stone(x, y)` da el punto y la normal sobre la cara, el borde y el costado, y `surf_strip` pone el ancho en el plano tangente.
  - Para que cierren: los cortes del lado de la puerta y los dos extremos del aro bajan por el costado hasta la junta del canto (`zF − jz`). Los cortes del lado del cuerpo terminan sobre el aro.
  - **Línea punteada en el borde del labio:** la cara (rayos desde el camino) y el labio (160 lados) muestrean el mismo círculo con vértices distintos. Eso deja rendijas de menos de 1 mm por donde se ve el vacío. Se tapan con un anillo 1,6 mm detrás. 🔴 Dos mallas que comparten un borde curvo tienen que compartir los vértices o llevar un sellador detrás.
  - **Adentro:** el anillo que rodea la puerta se cortaba en `y < benchH + 0.03`. Como la curva es casi plana al pie, eso lo dejaba unos 20 cm antes del asiento. Ahora baja hasta la junta del asiento (s = 9.019), con muestras densas al final.
  - **Prueba:** `diag_ent.py` (6 vistas de la entrada desde los ángulos de las capturas) y `diag_door_in.py` (la puerta desde adentro), las dos con copia en `tools/bp_fuentes/Hall4/`. `diag_ext.py` sigue en 0.
- **24-11, noche: el título va en su propio slot** (pedido del Director para el gradiente del título original).
  - Slot 0 `M_Hall4_SC.002`: el sufijo viene del orden en que se crean los materiales; se conserva para que el reimport no pierda la asignación.
  - Slot 1 `M_Hall4Titulo_SC`.
  - UV0 de las letras: 0..1 por línea, U de izquierda a derecha y V de arriba abajo como textura de Unreal (en Blender se guarda 1 − v).
  - `build_title` deja `mb.uvT`. `verify_titulo.py` compara contra el FBX anterior: la geometría, los colores y el UV0 de la cápsula tienen que dar 0 de diferencia.
