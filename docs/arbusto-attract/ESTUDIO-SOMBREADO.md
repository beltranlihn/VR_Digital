# Estudio de sombreado — arbustos de láminas de Attracting (2026-11-23)

Pedido de Beltrán: "colorear como si le llegara luz, que se note un sombreado", y la aclaración: **"es colorear cada planta"**:
cada arbusto se lee como un volumen iluminado (un lado claro hacia el sol, un lado en sombra, el degradado recorre la planta
entera), y encima, suave, el detalle de las láminas. Sigue mate, luminoso y con colorido.

Laboratorio de este estudio: `web/arbusto-lab-sombreado/` (copia de `web/arbusto-lab/`, que no se tocó; usa sus datos).
`python .claude/serve_nocache.py 8781 web` → `http://localhost:8781/arbusto-lab-sombreado/index.html`. En la consola:
`LAB.set({ model: 0|1|2|3 })` (0 = lo de hoy, 1 = A, 2 = B, 3 = C elegido), `LAB.set({ yaw, pitch, pos, light, sh, sh2, pal })`.

Imágenes: `estudio/sombreado_comparacion.jpg` (referencia / hoy / propuesta, hacia el sol y de costado) y
`estudio/sombreado_modelos.jpg` (los tres modelos, C de cerca, C de espaldas al sol, y el término de luz solo).

## 1. Qué hace que la referencia se vea iluminada y luminosa a la vez

Medido sobre `9.webp` (mar de láminas) con `tools/arbusto_attract/color_match.py` y con parches de 24 px:

| Zona de una misma planta | L* | C* | h |
|---|---|---|---|
| Cara al sol (crema-durazno) | 77–81 | 37–40 | 52–59° |
| Cuerpo / terminador (coral-durazno, lo MÁS saturado) | 65–73 | 35–46 | 43–46° |
| Lado en sombra (rosa, hacia lila arriba) | 57–62 | 28–33 | 16–37° |
| Fondo de pliegue (coral vivo) | 57 | 41–46 | 30–40° |

Toda la zona de plantas: L* p5 / p50 / p95 = **52 / 66 / 80** (rango 29), croma ≈ 33 constante, tono 32° → 36° → 49°.

1. **La luz viene de un lado y de atrás** (sol bajo a la derecha, contraluz parcial). Cada planta tiene un lado crema y un
   lado rosa-lila: el degradado va a la escala de la PLANTA, no de la lámina. Las láminas solo lo modulan.
2. **El valor sí cambia, y bastante: 22–29 puntos de L*** entre luz y sombra. Lo de hoy ("luminosa") tiene un rango de ~12:
   por eso no se sabe de dónde viene la luz. La paleta calibrada (intento 3) tenía las medianas correctas, pero repartidas por
   lámina y pliegue, no por planta: se leía como arcilla.
3. **Es luminosa porque el croma NO baja en la sombra** (C* ≈ 30 a L* 57) **y el tono gira ~35°**: de amarillo-durazno en la
   luz a rosa en la sombra. Una sombra gris o marrón tendría C* < 15. El máximo de croma está en el terminador y en los
   pliegues (luz que atraviesa y rebota entre láminas), no en la luz.
4. **Sin bandas**: el terminador ocupa casi media planta. Sin brillos: lo más claro es crema, no blanco (L* ≤ 82).
5. **Bordes**: del lado de la sombra, mirando hacia el sol, los cantos finos se encienden en durazno (L* 75, C* 45): un halo
   alrededor de un centro rosa. Del lado de la luz los cantos son apenas más crema.
6. **Pliegues**: más oscuros y MÁS saturados a la vez (multiplicar por un tinte cálido, no mezclar hacia un marrón).

## 2. Modelos probados (mismas mallas "rosa", mismas 2 texturas, mismo sol `norm(0.95, -0.30, 0.20)`)

| Modelo | Qué hace | Resultado |
|---|---|---|
| Hoy (`model 0`) | Rampa por la normal mezclada 0,55 hacia la radial, valores altos, transmisión en toda la cara de sombra | Luminosa y plana: rango de L* ≈ 12. De costado no se distingue el lado del sol |
| A (`model 1`) | La planta como UNA bola: rampa de 3 colores sobre la normal radial de la planta + pliegues multiplicados | El volumen se lee, pero las láminas quedan pintadas, sin modelado propio; con lóbulos grandes se vería como un globo |
| B (`model 2`) | "Físico": hemisferio de cielo + sol envuelto sobre la normal a medias + transmisión | Rosa uniforme: con ambiente alto el sol no separa los lados, y subirlo quema. Es el mismo problema de hoy |
| **C (`model 3`, elegido)** | **Luz a escala de planta** (bola + barrido a lo largo de la luz) con **voto minoritario de la lámina** + cielo; rampa de color con sombra de dos tonos; pliegues multiplicados; transmisión solo en cantos y en el anillo exterior | Lado claro y lado en sombra evidentes desde cualquier ángulo; sombras rosa-lila; halo durazno a contraluz; sin vetas de cerca |

Números (`tools/arbusto_attract/color_range.py`: solo píxeles de planta; capturas de C con cielo y arena en gris neutro para
no contaminar la medida):

| | L* p5 / p50 / p95 | rango | oscuro 20 % (L · C · h) | medio | claro 20 % |
|---|---|---|---|---|---|
| Referencia 9.webp | 52 / 66 / 80 | 29 | 54,7 · 33,6 · 32° | 66,5 · 32,6 · 36° | 78,2 · 32,1 · 49° |
| **C de costado** | 52 / 64 / 81 | **28** | 53,7 · 36,4 · 27° | 63,6 · 35,0 · 39° | 78,4 · 29,5 · 60° |
| C hacia el sol | 52 / 61 / 77 | 25 | 53,5 · 35,9 · 27° | 61,1 · 34,2 · 34° | 74,3 · 32,8 · 53° |
| Hoy, de costado (medido con su entorno, sin gris) | 67 / 74 / 80 | 12 | 68,6 · 35,6 · 35° | 73,6 · 31,9 · 39° | 78,2 · 22,4 · 45° |

Diferencia que queda: la luz de C sale ~10° más amarilla que la referencia (h 60 contra 49) y el cuerpo 2–3 puntos más
oscuro. Se corrige con la paleta (`light` un punto más rosado, p. ej. `[255, 208, 178]`), no con el modelo. Ese ajuste no
se volvió a medir.

## 3. Por qué funciona C

- `kBall`: normal radial de la planta (posición dentro de la planta, normalizada por su tamaño). Da la bola.
- `kSweep`: la misma posición proyectada sobre la dirección de la luz. Es un plano que barre la planta: las láminas que están
  DENTRO de la mitad lejana quedan en sombra aunque su normal mire al sol. Es la sombra propia de la planta sin sombras
  proyectadas, y es lo que la normal radial sola no da.
- `kLam`: la normal de la lámina, con solo 20 % del peso. Modela los pliegues sin las vetas del intento 1 (venían de leer la
  normal chica al 100 % con una rampa dura; se ve en el recuadro de depuración de `sombreado_modelos.jpg`).
- Cielo: `Nb.z` aclara las copas y deja las panzas en coral.
- La sombra tiene dos tonos por altura: rosa cálido abajo (rebote de la arena), rosa-lila arriba (cielo).
- La transmisión se limita a los cantos (`rr`) y al anillo exterior (`kSweep` cerca de 0): a contraluz queda un centro
  rosa-lila con halo durazno, o sea, volumen. En lo de hoy la transmisión cubría toda la cara de sombra y la aplanaba.

**Con lóbulos grandes y lisos** funciona igual o mejor (menos ruido en `kLam`; se puede subir su peso a 0,3).
**Límite:** el término de planta supone un bulto más o menos convexo, con centro y tamaño conocidos. Para un "mar" continuo
de láminas (referencia 9) o racimos muy alargados hace falta hornear una **normal suavizada a escala grande** (malla alta con
~40 pasadas de suavizado → normal en espacio de objeto, guardada en los 2 canales libres de `_maps`, B y A: sin textura
nueva, del orden de 1 min de horneado por forma en `export_web.py`) y usarla en lugar de `Nb`. Con las formas de hoy no hace
falta.

Dato nuevo por forma (no es textura): **radio en planta y media altura** de la malla (`meta.extent`). En el laboratorio
viaja en el hueco libre del dato de instancia (`b.w`).

## 4. Función WGSL final (reemplaza `bushShade` y la paleta `peach`)

```wgsl
// E: posición del píxel DENTRO de la planta, con el yaw de la instancia aplicado, normalizada por el tamaño de la forma:
//    E = rotZ(yaw) * (op - vec3f(0, 0, hz)) / vec3f(rad, rad, hz)     rad = 0.5 * max(extent.x, extent.y), hz = 0.5 * extent.z
// Nin: normal de la lámina (dos caras), V: hacia la cámara, ao: AO horneado, rr: distancia al canto de la lámina.
fn bushShade(Nin: vec3f, V: vec3f, ao: f32, tint: f32, op: vec3f, gfade: f32, rr: f32, E: vec3f) -> vec3f {
  let L = u.light.xyz;
  // 1. luz a escala de la PLANTA: bola + barrido a lo largo de la luz (las láminas de la mitad lejana quedan en sombra)
  let Nb = normalize(E + vec3f(0.0, 0.0, 0.15));
  let kBall = dot(Nb, L);
  let kSweep = clamp(dot(E, L), -1.0, 1.0);
  // 2. la lámina: voto minoritario (modela los pliegues sin vetas)   3. el cielo: copas más claras que panzas
  let kLam = dot(Nin, L);
  let k = 0.45 * kBall + 0.35 * kSweep + 0.20 * kLam + 0.30 * Nb.z;
  let t = smoothstep(-0.8, 0.8, k);                                   // terminador muy ancho: sin banda
  // rampa de COLOR: sombra (rosa abajo, rosa-lila arriba) -> cuerpo coral-durazno saturado -> durazno-crema
  let sh = mix(pal.ambBot.xyz, pal.ambTop.xyz, smoothstep(-0.5, 0.8, E.z));
  let mid = mix(pal.mid.xyz, pal.alt.xyz, tint * 0.35);
  var c = mix(sh, mid, smoothstep(0.0, 0.55, t));
  c = mix(c, pal.light.xyz, smoothstep(0.45, 1.0, t));
  // pliegues: multiplicar por un tinte cálido = más oscuro Y más saturado (coral vivo, nunca gris)
  c *= mix(vec3f(1.0), pal.term.xyz, (1.0 - ao) * 0.8);
  // cantos finos: luz a través de la lámina, solo del lado de la sombra, mirando hacia el sol y en el anillo exterior
  let edge = smoothstep(0.7, 1.0, rr);
  let toward = pow(clamp(dot(-V, L) * 0.5 + 0.5, 0.0, 1.0), 2.0);
  let through = clamp(0.2 - kLam, 0.0, 1.0) * (0.12 + 0.88 * edge) * toward * smoothstep(-0.85, 0.05, kSweep);
  c = mix(c, pal.rim.xyz, through * 0.6);
  c = mix(c, pal.light.xyz, edge * t * 0.15);                         // del lado de la luz, cantos apenas más crema
  return c * (1.0 + 0.012 * grain3(op * 120.0) * gfade);
}
```

En el laboratorio es `shadeC` (los pesos llegan por `u.sh` / `u.sh2` para poder moverlos en vivo; aquí van ya escritos).

Paleta (sRGB 0–255; `term` es un MULTIPLICADOR, no un color de mezcla; `shadow` ya no se usa en C):

```js
peach2: { mid: [241, 156, 124], light: [255, 214, 174], term: [226, 178, 170], rim: [255, 186, 136],
          ambTop: [198, 134, 160], ambBot: [204, 118, 116], alt: [232, 136, 132],
          /* cielo y arena sin cambios */ }
```

Perillas con sentido para el director: los pesos de `k` (planta / lámina / cielo), el ancho del terminador (±0,8), la
fuerza del pliegue (0,8), la fuerza del halo (0,6) y los 6 colores.

## 5. Traducción a Unreal (material unlit, opaco, Quest)

- **E**: `LocalPosition` (o la posición de objeto después de la VAT) menos `(0, 0, hz)`, dividido por `(rad, rad, hz)`:
  dos escalares por forma en la instancia de material (o `ObjectLocalBounds`). Calcularlo en el **vértice** (Vertex
  Interpolator): 3 floats interpolados.
- **L en espacio local**: el sol es un vector de una Material Parameter Collection (mundo); se pasa a local con
  `TransformVector World→Local` en el vértice, así `E` no necesita el yaw. `kBall`, `kSweep` y `Nb.z` pueden ir por vértice;
  por píxel quedan `kLam` (normal horneada), la rampa, el AO y el canto.
- Cabe en un nodo **Custom HLSL** de ~25 líneas o en ~40 nodos: 3 `dot`, 4 `smoothstep`, 6 `lerp`, 1 `pow`.
  Estimación: **45–55 instrucciones de píxel, las 2 lecturas de textura que ya hay, 0 texturas nuevas**; del orden de lo de
  hoy (sale la mezcla de normales, entra el barrido). Nada depende de la escena: sin luces ni sombras.
- La transmisión depende de la cámara (`V`): cada ojo calcula la suya. El término es ancho (`pow 2`), no un brillo, así que
  la diferencia entre ojos debería ser mínima; si molestara en el visor, usar la posición de la cabeza.

## 6. Lo que no se verificó

- Solo se miró con "All grown" (mallas horneadas, cerca y lejos). El camino de crecimiento (VAT) compila con el mismo `E`,
  pero no se revisó en imagen: mientras crece, `E` usa el tamaño final, así que una planta recién nacida sale toda con el
  color del centro.
- No se probó en el visor ni en Unreal: el costo es una estimación.
- La fila "Hoy" de la tabla se midió con su cielo y su arena (no en gris): sirve como orden de magnitud.
- La paleta azul no se adaptó a C (necesita su `term` multiplicador y sus dos sombras).
- El suelo y la sombra de contacto no se tocaron. Con este sombreado convendría correr la sombra de contacto hacia el lado
  opuesto al sol para reforzar la lectura.
