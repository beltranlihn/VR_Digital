# Scan Lab: la plataforma que escanea las manos

Laboratorio WebGPU, hermano de `web/hang-lab/`. Se abre en `http://localhost:8769/web/scan-lab/` (servidor `alma-lab`).

## El pedido (Beltrán, 2026-11-23)
- Una plataforma que flota frente a nosotros, donde ponemos las manos para que las escanee.
- Con las manos puestas se enciende y escanea, emitiendo aros de luz.
- Tan elegante como el sensor de Breath.
- Un plano con la silueta de las manos que indique dónde ponerlas.

## El diseño, v2 (segundo pedido del 23-11)
Beltrán: "no se ve elegante como el sensor o la paleta, que tenían líneas y bordes muy finos para marcar las piezas; las manos están horribles y geométricas".
- **Contorno orgánico:** un canto rodado apenas en forma de poroto de 56 × 33 cm. El frente cede hacia tu cuerpo (`bend`) y atrás es más lleno. Ya no es un rectángulo.
- **Volumen mullido:** 4,6 cm de alto, canto superior de radio 1,5, lado con una leve panza, junta fina a 2/3 de la altura, base celeste retirada con canto de radio 1 y una lente debajo.
- **Todo a distancia constante del mismo contorno**, como las terrazas de la paleta:
  - en la cara, una línea finísima;
  - 0,6 cm más adentro, el escalón del plano, con su cinta de luz (línea oscura en reposo, luz al escanear);
  - adentro, el plano lechoso hundido 3 mm.
  - Cada fila de la malla es una paralela al borde, así las líneas y escalones quedan nítidos.
- **Las manos son reales:** la silueta de una mano 3D (`Downloads/free_pack_-_vr_hands_rigged.glb`), abierta en el rig, con los dedos estirados y separados y el pulgar afuera.
  - Se renderiza desde el dorso y se pasa a un campo de distancia suavizado (`hand_sdf.bin` + `.json`, 0,05 cm por texel, mano de 18,8 cm).
  - La izquierda es su espejo. En Unreal es la misma textura de distancia en el material.
  - Cada mano es una impresión suave con una línea fina y una segunda línea paralela por fuera.
- **Al tocarla** (23-11; la luz, la barra y la cinta viven en el plano hundido, desde el pie del escalón, nunca arriba):
  - el plano se hunde 3,5 mm con un resorte suave y vuelve al sacar las manos; la pared del escalón se estira y la cara queda fija;
  - se enciende desde abajo, más notorio (`glowOn`), con luz que entra desde el borde del escalón (`edgeGlow`).
- **Perilla del marco** (`frame`, multiplicador): hace más delgado o más ancho el borde blanco entre el canto y el plano. La línea fina y el canto redondo se achican con él para seguir sobre la cara plana (`eff()` en `body.js`).
- **El escaneo:**
  1. Las manos llegan: se enciende la cinta, el plano toma luz desde abajo y las líneas de las manos despiertan.
  2. Una barra de luz recorre el plano (2 pasadas). Las líneas de las manos se encienden a medida que la barra pasa sobre ellas, con un halo suave.
  3. Salen **aros de luz** con la forma de la plataforma **a la altura del plano**: siguen al plano cuando se hunde, se alejan y se apagan.
  4. Al terminar: un destello, dos aros finales y las manos quedan encendidas.
  5. Al sacar las manos, todo se apaga.
- **Sonido:** síntesis propia (un zumbido suave al escanear, un ping por aro y un acorde al terminar).

## Armado y desarmado (botones **Assemble** / **Disassemble**)
Segunda versión (23-11). La primera, inflando capas enteras desde el centro, fue un "uu quedó horrible". Ahora sigue a la familia:
- **en MITADES, como el sensor y el mando**: cada mitad nace (escala `back(p, 1,25)` desde 0), llega desde su lado (`1 − back(p, 0,55)`) y gira hasta encajar (`back(p, 0,9)`);
- **el plano, como la ventana del panel**: gota → disco → píldora cuyos extremos ruedan → esquinas. Lo que no nació espera sobre el frente de crecimiento con área cero, sin estirar nada.

| Pieza | Tiempo (s) | Llega desde (cm) | Gira |
|---|---|---|---|
| Base, mitad izquierda | 0,00 – 0,55 | (−7, −4, 0) | 38° en z |
| Base, mitad derecha | 0,06 – 0,61 | (7, −4, 0) | −38° en z |
| Canto y costado, mitad de atrás | 0,14 – 0,70 | (0, −1,5, −7) | −34° en x |
| Canto y costado, mitad de adelante | 0,20 – 0,76 | (0, −1,5, 7) | 34° en x |
| Marco, mitad izquierda (baja girando) | 0,38 – 0,96 | (−6, 4, 0) | −42° en z |
| Marco, mitad derecha | 0,44 – 1,02 | (6, 4, 0) | 42° en z |
| Plano: gota → disco → píldora → esquinas | 0,58 – 1,22 | | |
| Las manos se dibujan de la muñeca a los dedos | 1,05 – 1,42 | | |
| Se enciende la luz | 1,10 – 1,46 | | |

- Mientras se arma, el interior de cada mitad (su corte) se ve con el gris oscuro de las juntas de la familia.
- Velocidad: la tabla está escrita en un reloj de 1,5 s; la perilla *Assembles in* (por defecto 0,9 s) lo acelera o lo frena. Tiempo real = tiempo de la tabla × perilla / 1,5.
- Desarmado: el mismo reloj al revés, en el 80 % del tiempo de armado (0,72 s por defecto).
- Sonido: un tic por mitad, un acorde con la luz y dos notas bajas al desarmar.
- Para Unreal (Blender): 6 mitades con huesos + el plano con morphs (como la ventana del panel), en tomas de 0,9 s y 0,72 s (o lo que diga la perilla).

## Presets guardados
- `presets/Beltran_2026-11-23.json`: el primero.
- `presets/Beltran_2026-11-23b.json`: marco más delgado (0,53), manos más oscuras, el plano que se hunde.
- `presets/Beltran_2026-11-23c.json`: lo anterior sin flotar y con el plano hundiéndose 0,26 cm. Es el default actual.

## Uso
- Mantén el clic sobre la plataforma = manos puestas. **Hands on** (o la tecla H) las deja puestas.
- Arrastrar para mirar · rueda para el zoom · vistas Player, 3/4, Side y Top (tecla V) · perillas en el panel.
- `__scan.pause()` / `__scan.advance(seg)` para revisar cuadros con la pestaña oculta. Luego `__scan.pause(false)`.

## Paso a Unreal (cuando se apruebe)
1. En Blender, la plataforma por piezas: cara, banda, junta con cinta, base y lámina, con armado y desarmado como en la familia.
2. La lámina lleva el material con el SDF de las manos y la barra.
3. Los aros van en una malla plana alrededor, con el material de bandas.
4. El BP pasa `Wake`, `Progress`, `Done` y las edades de los aros.
