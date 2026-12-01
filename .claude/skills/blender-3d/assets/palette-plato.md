# Paleta de dibujo rediseñada: "plato esculpido" (PROPUESTA, 2026-11-21/22)

Pedido de Beltrán: rediseñar la paleta física de la etapa de dibujo (hoy `SM_DrawPalette_*`, ver [draw-palette.md](draw-palette.md)) en el lenguaje del sensor aprobado ([bio-stones.md](bio-stones.md)), con un armado "re cool".

**Elementos obligatorios** (los dijo él): 4 pinceles, 4 colores, tamaño de pincel, **un solo botón de borrar** (no deshacer/rehacer) y un **visor** del pincel y color elegidos. Todo en **una sola estructura**, con texto en cada grupo: COLORS, BRUSHES, BRUSH SCALE, ERASER.

## Lo que aprendimos en las vueltas (reglas de él)
1. Disco con botones alrededor → *"control de juguete"*.
2. "Flujo" (piedra alargada, filas y canal fino) → *"difícil de usar"*. Se elige **TOCANDO**: botones grandes. El slider fino *"será un infierno"*. Lo poco orgánico, también fuera.
3. El visor **no puede parecer un botón**. Tiene **menos presencia** que los botones (*"son más importantes los botones"*).
4. Los elementos tienen que **tomar forma y distribuirse según la forma de la paleta**. Cada cosa invita a apretarla.
5. Referencias de forma (fotos suyas): platos de cerámica en triángulo suave con un **cuenco descentrado de borde barrido** y un plato con una **meseta que emerge** con valle esculpido. Hay que seguir también la línea del sensor: **piezas y líneas que marcan la geometría**, que no se vea plano.
6. El tamaño de pincel **con slider**, pero táctil (canal ancho + perilla grande).
7. **Texto bien puesto**: horizontal, legible, en el hueco de cada grupo.

## Estado actual (v4 del plato): ⬜ veredicto
`VR_Test/Saved/ClaudeScripts/DrawPaletteV5/`:
- `scripts/gen_palette_plato.py`: el generador.
- `scripts/plato_layout.py`: layout compartido, Python puro.
- `scripts/gen_ink_plato.py`: lámina de tinta con PIL del sistema.
- Texturas: `T_PalettePlato_Ink.png` (R = ícono en el visor, G = nombres), `T_PaletteM_Dot.png` y `T_PaletteF_Erase.png`.

**La forma:**
- **Plato** en triángulo suave, 315 × 280 mm, canto fino; estrato inclinado en el canto, blanco arriba y azul pálido abajo.
- **Mesetas** (Ø 44): emergen con un valle barrido, más hondo hacia el canto. Arriba llevan un **cojín encastrado** (otra pieza) con la hendidura de luz; el elegido sube 3 mm y su anillo brilla más.
  - colores sobre el lado izquierdo, pinceles sobre el derecho;
  - borrador (Ø 34) en la punta.
- **Slider**: canal tallado por el lado de abajo, que se ensancha de 7 a 21 mm. La luz llena el fondo hasta la perilla (cojín Ø 27 con un punto del tamaño actual) y hay un punto chico y uno grande en las puntas.
- **Visor**: cuenco chico (68 × 52) con labio barrido, pantalla del color elegido, el ícono del pincel y un anillo de luz.
- **Junta de contorno** alrededor del visor: separa la pieza central.

**Técnica:**
- El plato es UNA malla en grilla polar.
- Los relieves son un campo de alturas por suma de funciones 2D: mesetas, valles, encastres, canal (distancia + parámetro de arco a una polilínea), cuenco y junta.
- Los colores y la luz van por atributos de vértice, para que los bordes salgan suaves. Los textos van en una lámina en planta.

## Pendiente
- Armado animado: el plato aparece liso y las formas **emergen** de la superficie (morph del campo de alturas por elemento). Después caen los cojines, la perilla se desliza y la luz recorre.
- Versión Quest: malla baja + normal map, material `matte.js`.

## v5 "terrazas" (2026-11-22) → `scripts/gen_palette_terrazas.py` + `terrazas_layout.py` + `gen_ink_terrazas.py`
- Beltrán sobre el plato:
  - *"piensa en utilidad: lo que más usa el usuario es cambiar pincel y color, debe ser lo más fácil de apretar"*;
  - *"textos que sigan la dirección de los botones"*;
  - *"quitemos el visor: solo elementos seleccionables"*.
- **Layout**: todo en **arcos concéntricos** (centro común arriba del plato, `C = (0, 170)`), anidados como estratos.
  - Terraza 1 (la más cercana, r 258): 4 **colores** Ø 52.
  - Terraza 2 (un escalón arriba, r 178): 4 **pinceles** Ø 52, con el ícono girado con la fila.
  - Canal en arco (r 118): **tamaño**, se ensancha de 7 a 21 mm, con luz hasta la perilla.
  - Punta: **borrador**.
- **Terrazas**: cápsulas en arco (medio ancho 39, flanco 5) que suben 3,5 y 6,5 mm. Llevan una línea oscura al pie y un valle barrido por delante.
- 🔴 Una fila curva paralela al CANTO no sirve para una segunda fila: la curva interior es muy cerrada y los cojines se pisan. Sirven los arcos concéntricos con un centro común.
- **Textos**: letra por letra sobre el arco (Avenir Heavy, tinta #56627F), **del lado de afuera de cada terraza** (abajo de los cojines). Del lado de adentro, los cojines los tapaban en 3/4.
- 337 × 300 mm · ⬜ veredicto · después, el armado.

## v6 "terrazas 2" (2026-11-22) → `gen_palette_terrazas2.py` + `terrazas2_layout.py` + `gen_ink_terrazas2.py`
- Beltrán sobre la v5:
  - *"pinceles abajo; como la paleta se agranda hacia abajo, que tomen un ancho mayor, proporcional"*;
  - *"me gusta cómo dividiste las zonas"*;
  - *"el texto lo curvaría y abriría el espacio para que quepa mejor"*;
  - *"ver si los botones tienen que ser circulares o una forma que acompañe la figura"*.
  - *"Creo que va por aquí"*.
- **Botones-SEGMENTO**: caja redondeada en coordenadas (arco, radio) alrededor del centro común; los lados se abren en abanico.
  - Colores (r 176): 54 × 42 mm, esquinas r 11.
  - Pinceles (r 260): 63 × 48 mm, esquinas r 12.
  - Los cojines salen del sdf: contorno por bisección de rayos, después el barrido con desplazamiento/escala.
  - El ícono del pincel gira con su segmento (rotación del mapeo = −45° − φ).
- **Terrazas asimétricas**: margen de atrás 5 y de adelante 15. El adelante es la franja del NOMBRE.
- 🔴 **Nombres como PIE (abajo de los botones), nunca como título arriba**: desde el punto de vista del usuario, los botones de la fila tapan lo que está detrás. Pasó dos veces (v5 y el primer intento de v6).
- Centro común C = (0, 178); plato R0 156 (351 × 312 mm). Margen al canto ≥ 8,6 mm en las esquinas de la terraza de pinceles.

## v7 "terrazas 3" (2026-11-22) → `gen_palette_terrazas3.py` + `terrazas3_layout.py` + `gen_ink_terrazas3.py`
- Beltrán: *"va interesante por ahí"*. Pidió cuatro cosas:
  - *"los elementos de más arriba en pendiente, para no chocar con los de abajo al estirar la mano"* (ergonomía: tocar el slider sin rozar un pincel);
  - *"hiciste el mismo botón movido en diagonal: que cada botón tome la diagonal correcta en su forma"*;
  - *"los textos siempre del mismo tamaño"*.
- **Cuña**: la cara de arriba sube con y, `RAMP` lineal de 0 en y −130 a +34 mm en y 150. Queda pinceles ≈ 6 → colores ≈ 15 → slider ≈ 23 → borrador ≈ 31.
  - Se aplica como corte vertical ponderado por altura (`Z += ramp(y)·ss(1, zE, Z)`): el fondo queda plano y la pared de atrás crece.
  - Los cojines y la perilla se inclinan con la pendiente (`rotation_x = atan(dramp/dy)`).
- **Botones con su diagonal**: ancho ANGULAR constante (`da = Δφ·Rp`), así los lados siguen los radios del centro común y cada uno se abre distinto, en cuña. Las puntas de afuera de los extremos de cada fila se redondean con radio ≈ medio alto: cierran la fila como la terraza.
- **Textos**: los cuatro con la misma altura de mayúscula (5 mm). ERASER también va como pie curvo, y su cojín queda sin texto.
- Vista 6 = lateral (muestra la cuña). ⬜ veredicto · después, el armado.

## v8 "terrazas 4" (2026-11-22): offsets CONSTANTES desde un mismo trazado → `gen_palette_terrazas4.py` + `terrazas4_layout.py`
- Beltrán, con recortes de la v7: *"esquinas que se superponen, una diagonal que va a un lado y otra a la otra, un margen de curvatura que no funciona con la curvatura del otro… el encaje va bien, es el tema de los offsets"*.
- 🔴 **Causa**:
  - lados de botón con ancho ANGULAR constante → separaciones en V (más angostas hacia el centro común);
  - redondeos de los extremos con otro centro que la terraza → margen variable.
- **Regla (vale para todo diseño de producto acá): todo sale de UN trazado y se deriva por offsets.**
  1. Eje de la terraza = arco de radio Rp entre ±ψ. `spine_dist` es exacta, con remates redondos en las puntas.
  2. **Terraza** = eje con offset de `hr + TERR_M` (6). Margen igual en todo el contorno.
  3. **Celdas**: divisorias RECTAS por el centro común en ±δ y 0. Con `δ = w/Rp`, las cuatro celdas miden lo mismo en el eje.
  4. **Botón** = celda encogida `GAP_HALF` (3,5) y redondeada `rc`. Se arma con una caja generalizada sobre restricciones casi ortogonales: `hypot(max(cᵢ,0)) + min(max cᵢ, 0) − rc`. Así las separaciones son paralelas (7 mm) y la punta del botón extremo es concéntrica con la terraza.
  5. **Hendidura** = botón con offset de 1,3, pareja. **Línea** de la terraza = su sdf en 0,4.
- **Nombres**: sobre el plato, a 8 mm del borde de su terraza, todos con mayúscula de 5 mm.
- 🟢 Beltrán: *"Super"*. Forma APROBADA.

### Canto de la base: capas orgánicas (2026-11-22) 🟢
- Pedido: *"contornos que permitan entender la geometría por el lado, si no se verá blanco plano sin luz direccional"*.
- ❌ Primero hice curvas de nivel horizontales: *"super feo"*. Una línea a altura fija corta la cuña en diagonal y no tiene que ver con la forma.
- 🟢 Lo que quedó: **dos costuras a una FRACCIÓN de la altura local del canto** (0,24 y 0,62 de `Tcol`, la altura del canto en esa columna). Así siguen la cuña y el contorno, como capas de la misma pieza.
  - Abajo de la primera, banda azul `#B3C2E6`; entre las dos, un tono medio `#DCD6CC`.
  - Las filas de la malla del canto se alinean a las costuras; si no, quedan dentadas.
- Beltrán: *"Eso sí"*.

### Armado de 1,5 s (2026-11-22) → `PAL_ANIM=1 PAL_FPS=30 PAL_RES=640x480` (10 muestras) → `renders/armado/arma_###.png` + `renders/paleta_armado.mp4`
- El plato se **esculpe solo**. Cada relieve se guarda como componente aparte en `COMP` (terrazas, borrador, encastres, canal) y en cada cuadro se suma con su curva. La malla se reescribe con `foreach_set('co')`, sin keyframes.
- Tiempos (`ANIM_T` + `pad_time`, en segundos):
  - 0–0,32: el plato aparece (escala 0,25→1 y espesor 0,2→1).
  - 0,18–0,55: sube la cuña.
  - Terrazas: primero pinceles (0,30–0,58), después colores (0,40–0,68), con rebote 1,4.
  - 0,50–0,78: el canal. 0,56–0,82: la meseta del borrador.
  - Botones: caen 45 mm girando ±70°, 0,30 s cada uno, en orden [1,2,0,3]. Pinceles desde 0,60 (cada 0,055 s), colores desde 0,80, borrador a 1,06. Cada encastre se hunde 0,10 s antes que su botón.
  - 1,00–1,32: la perilla nace en la punta fina del canal y se desliza hasta su valor.
  - 1,00–1,45: una luz recorre la paleta de atrás hacia adelante.
- 🔴 **Los colores pintados también se revelan con su relieve.** Si no, las líneas y los anillos de luz se ven desde el primer cuadro sobre el plato liso.
  - Atributo `Reveal`: el tiempo en que aparece el color de cada punto.
  - Valor `TIME` en el material: mezcla de cuerpo → `Col` en 0,08 s.
  - Los nombres tienen su propia compuerta (0,72–0,92).
- Pendiente: versión en buena calidad si la pide.

## 📦 PAQUETE PARA EL DIRECTOR (aprobado el 2026-11-22; se pasa SOLO cuando Beltrán lo diga)
Paleta de la etapa de dibujo (Surrounding). Reemplaza al arte de `BP_DrawPalette_SC` (plugin `SC_Draw`; tracker `unreal-vr/blueprints/BP_DrawPalette_SC.md`). Mantiene los mismos 4 colores y los mismos 4 pinceles.

**Archivos** (locales en `VR_Test/Saved/ClaudeScripts/DrawPaletteV5/`, ignorados por git):
- 🔒 `PaletteTerrazas4_APROBADA.blend`: la versión aprobada, congelada (108 MB). Tiene las 11 mallas y los materiales de la vista previa. `PaletteTerrazas4.blend` lo pisa cada corrida del generador.
- `scripts/gen_palette_terrazas4.py` + `terrazas4_layout.py` + `gen_ink_terrazas4.py`: la fuente.
  - Copia en el repo: `tools/bp_fuentes/DrawPaletteV5/scripts/`.
  - Todo el trazado sale de `terrazas4_layout.py`. Si cambia, primero se corre `gen_ink_terrazas4.py` (Python del sistema, con PIL) para rehacer `T_PaletteTerr4_Ink.png`, y después el generador.
  - Uso: `blender --background --factory-startup --python gen_palette_terrazas4.py -- <dir> <muestras> <vistas>`. Para el armado: `PAL_ANIM=1 PAL_FPS=30 PAL_RES=640x480`.
- Texturas:
  - `T_PaletteTerr4_Ink.png`: los nombres. Canal G, mapeo de objeto de 340 × 310 mm.
  - Iconos de pincel: `../DrawPalette/icon_{TaperedMarker,OilPaint,Light,WetPaint}.png`. Son los mismos `T_Ico_0/5/3/6` del proyecto.
- `renders/`:
  - `paleta_terrazas4_{1,2,4,5,6,8}_*.png`: vistas;
  - `paleta_armado.mp4`: armado de 1,5 s en baja calidad;
  - `armado/arma_###.png`: los cuadros.

**Modelo:** 351 × 312 × 47 mm, en mm del trazado.
- 🔴 La paleta vieja mide Ø 18 cm. Antes de llevarla a Unreal, Beltrán decide la escala. Escalar parejo no cambia nada del diseño, porque todo sale de offsets.
- Origen en el centro del plato. +Y = atrás (lo alto de la cuña); el centro común de las filas está en (0, 178).
- Botones y perilla tienen su origen en el centro y van inclinados 6,9° en X: la pendiente de la cuña (34 mm en 280 mm).

| Malla | Medida (mm) | Posición (mm) | Notas |
|---|---|---|---|
| `SM_PaletteTerr4_Plate_SC` | 351 × 312 × 47 | 0, 0, 0 | 5,35 M tris; slot único con atributos `Col`, `Glow`, `Flow`, `Reveal` |
| `_Brush0..3_SC` | ≈ 61 × 48 × 10,6 | ±96,6/−63,4 · ±32,9/−79,9 | 101-104 k tris; iconos TaperedMarker, OilPaint, Light, WetPaint |
| `_Color0..3_SC` | ≈ 51 × 42 × 10,6 | ±80,8/21,7 · ±27,9/4,2 | 91-94 k tris; terracota #C9876A, ocre #D6B36A, salvia #93B096, azul #7F9DCB |
| `_Erase0_SC` | 34 × 34 × 10,6 | 0, 122 | 43 k tris |
| `_ScaleKnob_SC` | 26 × 26 × 10,6 | sobre el canal, valor 0,55 | 38 k tris |

- Trazado (en `terrazas4_layout.py`):
  - **colores**: Rp 176, medio alto 21, ancho 56, escalón 3,5, esquina 8;
  - **pinceles**: Rp 260, medio alto 24, ancho 66, escalón 6,5, esquina 9;
  - separación entre botones 7 mm, margen de terraza 6, hendidura de luz 1,3;
  - **canal del tamaño**: radio 118, ±70 mm de arco, ancho de 3,5 a 10,5 (fino → grueso);
  - **borrador** en (0, 122), r 17;
  - **cuña** de 0 a 34 mm entre y −130 e y 150;
  - **nombres** con mayúscula de 5 mm, curvos, como pie de su grupo.
- 🔴 Para Quest: malla baja por pieza + **normal map horneado** desde la alta. Las hendiduras, el canal y las capas del canto llevan su color **pintado**, en vértice o textura; no hay que confiar en la luz (lo mismo que el sensor).
  - Referencia: el plato ~3-6 k tris y cada botón ~0,5-1 k.

**Materiales** (mate de Alma, `web/alma-lab/matte.js`, unlit opaco; colores en sRGB):
- `Body` #EEEBE6 (cuerpo blanco cálido)
- `Band` #B3C2E6 (capa de abajo del canto, azul pálido)
- tono medio #DCD6CC (capa entre las dos costuras)
- `Grip` #9DAACB (botones de pincel)
- `Gap` #2E3446 (hendiduras, canal, costuras)
- `Light` #A9C1FF, emisivo (anillos de luz de las hendiduras)
- `Pale` #E2E6EF
- Tinta de los nombres: #56627F.
- Seleccionado (vista previa: color 2, pincel 1): el botón emite su propio color × 0,3. En Unreal, lo mismo, más subir el botón como hace hoy `KeyLift`.

**Interacción que pide el diseño:**
- Se elige **tocando**.
- El slider de tamaño es la perilla en su canal: izquierda fino, derecha grueso.
- 🔴 **UN solo ERASER** en lugar de undo/redo. Qué hace exactamente (borrar el último trazo, borrar todo o una goma) lo define Beltrán al pasarlo: no inventar.

**Armado en 1,5 s** (tiempos en `ANIM_T` y `pad_time` del generador; detalle en la sección del armado, más arriba):
| Qué | Tiempo (s) | Curva |
|---|---|---|
| Plato: aparece (escala 0,25→1, espesor 0,2→1) | 0,00-0,32 | `back(p, 1,0)` |
| Cuña sube | 0,18-0,55 | smoothstep |
| Terraza de pinceles / de colores emerge | 0,30-0,58 / 0,40-0,68 | `back(p, 1,4)` |
| Canal del tamaño / meseta del borrador | 0,50-0,78 / 0,56-0,82 | `back(p, 0,8)` / `back(p, 1,4)` |
| Encastre de cada botón se hunde | 0,10 s antes de su botón | smoothstep |
| Pinceles caen 45 mm girando −70°, orden [1,2,0,3] | desde 0,60, cada 0,055; 0,30 s cada uno | pos `back(p, 0,5)`, giro `back(p, 0,9)`, escala `back(p, 1,3)` |
| Colores, igual pero girando +70° | desde 0,80, cada 0,055 | ídem |
| Borrador | 1,06 | ídem |
| Nombres (tinta) | 0,72-0,92 | lineal |
| Perilla: nace en la punta fina del canal y se desliza a su valor | 1,00-1,32 | `back(p, 0,6)` |
| Luz que recorre de atrás hacia adelante | 1,00-1,45 | smoothstep |

- 🔴 Cada detalle pintado (líneas, anillos de luz, nombres) aparece **con su relieve**, nunca antes.
- En Unreal, el relieve que emerge del plato no se puede reescribir vértice a vértice como en Blender. Se resuelve con piezas: terrazas, canal y meseta como mallas propias que suben desde adentro del plato, más `World Position Offset` o morph si hace falta. Los botones y la perilla son Static Mesh con Timeline/Tick y estas curvas, igual que el sensor.

### ✅ LISTO PARA IMPORTAR (2026-11-22): `VR_Test/Saved/ClaudeScripts/ParaImportar/PaletaDibujo/`
- Pedido de Beltrán: *"deja los modelos listos para que, cuando hable con el Director, le diga que los importe, y que sepa cuáles son las animaciones"*.
- **Todo lo que necesita el Director está en el `LEEME.md` de esa carpeta**: archivos, cómo importar, huesos, PieceId, animaciones con sus tiempos, material con sus fórmulas y la perilla.
- `SK_PaletteTerr4_SC.fbx`:
  - 19.798 triángulos y un material (`M_PaletteTerr4_SC`);
  - 11 huesos: `root` + 9 teclas + `perilla`;
  - **14 morph targets `plano_*`** para el relieve;
  - 2 tomas: `A_PaletteTerr4_Armado_SC` (1,5 s) y `A_PaletteTerr4_Desarmado_SC` (1,2 s, el armado al revés).
- `SM_PaletteTerr4_Piezas_SC.fbx`: las 11 piezas estáticas. Texturas `T_PaletteTerr4_BC/_N/_M` de 2048: la normal en DirectX; la máscara con R = aparición, G = luz, B = barrido y A = canal del tamaño.
- Fuente: `gen_palette_terrazas4.py` con `PAL_EXPORT=1` → `export_terrazas4.py` + `QuestExport/quest_export.py`.
- Verificación: `QuestExport/verify_import.py` reimporta el FBX en un Blender limpio con un material que imita al de Unreal → `preview/paleta_importada_armado_desarmado.mp4` + fotos de abajo y de cerca.
- Decisiones:
  - el **relieve va con morph targets, no con huesos** (Unreal no recalcula normales con huesos);
  - el normal map se apaga hasta que su relieve aparece;
  - sin selección ni luz de canal horneadas: las pone el material en Unreal.
- Arreglo en el modelo alto: las líneas de capas del canto pintaban de Gap la **cara de abajo** donde el canto es bajo; ahora solo van en la pared lateral (`sidem *= ss(-0.7, -0.4, N.z)`). No cambia ninguna vista aprobada. `PaletteTerrazas4_APROBADA.blend` conserva el error abajo; el que vale es el exportado.
