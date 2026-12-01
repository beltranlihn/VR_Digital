# Hall v2 "switch": `H2_*` (PROPUESTA 2026-11-22)

**Pedido de Beltrán (2026-11-22):** rehacer el Hall, minimal, elegante y surreal, que se vea increíble en VR. Referencias en `Desktop/Ref` (13 imágenes):
- espacio blanco circular con óculo y haz;
- disco que flota en el centro;
- anillos de luz en el techo;
- platos con el disco corrido;
- cuencos inclinados;
- relieves de guijarro en la pared.

- **Una sola entrada** (la versión anterior tenía entrada y salida).
- **Afuera todo es negro.** Al acercarse se nota solo la estructura con la puerta; el resto del edificio sigue "invisible". Es la misma mecánica del Hall actual: el lugar aparece en la oscuridad y, al entrar, se revela que es un edificio.
- **Puerta circular de vidrio esmerilado**, borrosa, que deja ver un interior iluminado. Se abre **entera hacia la derecha** y se esconde.
- **El título va a la derecha**, en la estructura. Boceto en 2D: un switch (píldora, círculo a la izquierda, "SOUL CHARGER CENTER" a la derecha).
- **Adentro:** espacio concéntrico, haz arriba, forma orgánica y una circularidad al centro donde habla Alma.
- Correcciones con la maqueta de SketchUp:
  - *"pensaba un poco más así la proporción de la entrada"*: una **cápsula** que sale del edificio con profundidad, larga (~3:1) y baja, con la puerta en el eje del edificio; el edificio es una cúpula negra baja y ancha;
  - *"el interior me lo imagino más minimal, sin tanto detalle"*;
  - *"el interior se me hace un poco plano, se ve un gris continuo"* → dos opciones para comparar: **A sombreado** (menos relleno, el óculo modela la bóveda, AgX Medium High Contrast) y **B líneas** (24 meridianos finos #A39E96 del piso al óculo + anillos en el piso en r 3,2 y 5,6; `HL_LINES=1`);
  - *"la puerta de acceso debería tomar el mismo ancho del muro, no ser un pasillo"* → la cúpula pasa a ser una **cáscara delgada** que envuelve el Hall (interior R 8 m, muro 35 cm) y la cápsula se apoya contra el muro con 53 cm de canto: el paso es de ~65 cm.

Estado: 🟡 v4: la base calzada con su foto (espiral), y el interior con cantos redondeados, sombra impresa y líneas de luz. Falta que Beltrán la vea · ⬜ Quest/Unreal.

## Propuesta
**Afuera:**
- **Cápsula** de 11,4 × 3,8 m, con 53 cm de canto, apoyada contra el muro. La puerta atraviesa solo el ancho del muro, sin pasillo.
  - Frente blanco #ECE9E3, banda lateral gris #8E8C88 y labio #B9B6B0.
  - Título "SOUL CHARGER / CENTER" en Microgramma (la letra del boceto, `microgrammanormal.ttf`), en tinta #3A3A3C.
- **Puerta**: Ø 3,2 m, centro a 1,95 m, en el eje del edificio y hundida 30 cm en el frente.
  - Hoja de vidrio esmerilado: transmisión, rugosidad 0,42 y algo de emisión cálida.
  - Corre 3,7 m hacia +X dentro de la cápsula y queda detrás del título, como la perilla del switch.
- **Edificio**: cáscara negra delgada (el interior desplazado 35 cm), de 16,7 m de ancho y ~7,8 m de alto. Material negro de emisión 0: no refleja nada, así que no se ve.

**Adentro, minimal:**
- Piso plano y un cove (R 1).
- **Una sola curva** (superelipse n 3,2) que sube del muro (R 8 m) al óculo (R 1,3 m, cima 7,4 m). Sin aristas, terrazas ni cornisa.
- Opción B: meridianos y anillos en el piso (ver arriba).
- **Óculo** con cielo emisivo y el **haz**. En la vista previa, el haz es un cono emisivo transparente (fresnel + degradé vertical), como el `BP_LightShaft_SC` de Unreal. El volumen real se leía como una columna gris.
- **Disco** Ø 3,1 m que **flota** a 35 cm del piso, con una línea de luz de Alma debajo. Alma, de marcador, a 1,55 m.
- La luz de relleno de la vista previa es una esfera emisiva invisible a cámara. En Unreal va horneada en el material unlit, como el Hall de hoy.

## Construcción (`VR_Test/Saved/ClaudeScripts/Hall2/scripts/gen_hall2.py`, headless)
- Uso: `blender --background --factory-startup --python gen_hall2.py -- <dir> <muestras> <vistas>`.
  - Variables de entorno: `HL_RES`, `HL_WALK=1` (recorrido de 11 s a 24 fps), `HL_WALK_STEP`.
- Vistas:
  1. afuera lejos
  2. afuera cerca
  3. puerta abriéndose
  4. umbral
  5. adentro (donde frena el usuario, a 4,3 m del centro)
  6. mirando arriba
  7. hacia la puerta
  8. corte en sección
  9. corte axonométrico
  10. volumen (cielo y suelo grises, como la maqueta)
- La cáscara es UN perfil revolucionado y cerrado (interior → labio del óculo → cúpula negra → fondo). Se le hace un booleano EXACTO con el cilindro del vano.
- Versiones anteriores:
  - `gen_hall2_v1_terrazas.py`: terrazas, cornisa, estanque y surcos;
  - `gen_hall2_v2_capsula_pasillo.py`: cápsula de 3,2 m con túnel.
- 🔴 **Trampas pagadas:**
  - Un **tubo barrido** con el vector de referencia elegido en el primer punto da **NaN** en un círculo: la tangente se vuelve paralela a la referencia. Eso puede dejar NEGRO todo el render de Cycles. Arreglo: las curvas son planas, así que se usa la normal del plano (SVD) como eje fijo.
  - Al agrandar la cápsula, el cilindro del vano tiene que atravesar también la cúpula exterior: si no, la pared negra queda cruzada en el pasaje.
  - En Blender 5.2, el booleano no tiene `FAST`: es `FLOAT`, `EXACT` o `MANIFOLD`. Para los cortes se usa media cáscara revolucionada (más robusto).
  - Un Bash con `<<'EOF'` largo y comillas raras se cortó ("unexpected EOF"). Los parches van en un archivo `.py` aparte.

## v3 (2026-11-22): el interior de sus refes y la base orgánica
Beltrán, sobre la versión minimal: *"lo encuentro super pobre. El interior lo pensaba más como estas refes, y la base central mucho más orgánica"*. Mandó tres referencias:
- una cúpula de hormigón con un óculo grande de borde grueso, marcas de encofrado y puntitos;
- una sala blanca con el aro de luz en el techo y un círculo en el piso;
- un cuenco de borde volado.

Sobre el plato con el disco interior corrido dijo: *"incluso esta forma está linda para la base"*.

- **Óculo grande**: Ø 5 m (`OCULUS_R` 2,5), con **aro** vertical de 1 m (`RIM_H`) en material claro con algo de emisión; la bóveda llega al óculo a 6,5 m.
  - El cielo va **dentro del aro**: arriba asomaba desde afuera como un arco blanco.
- **Encofrado**: anillos finos #DCD7CF cada ~0,55 m de arco, a lo largo de la bóveda.
- **Puntitos** #8F8A83 (los pasantes): filas a 1,7 m y a 4,4 m, más una fila dentro del aro.
- **Piso** con algo de brillo (rugosidad 0,32) y un círculo fino en r 5,2.
- **Base orgánica** (`build_base`), un plato a partir de la referencia:
  - contorno de huevo de 4,2 × 3,6 m;
  - borde con cresta a 0,32 m y canto grueso redondeado;
  - valle a 0,12 m y **disco interior Ø 2 m elevado a 0,50 m, corrido 32 cm hacia atrás**: el borde queda más ancho adelante, como en la referencia.
  - Se arma como una malla polar desde el centro del disco: el radio exterior se toma del contorno en cada ángulo.
- Alma flota sobre el disco, a 1,75 m.

## v4 (2026-11-22): la base = SU foto del plato (`base_param.py` + `base_study.py`)
Beltrán, sobre el plato ovalado de la v3: *"no coincide nada con mi foto... analiza muy bien mi foto... a la izquierda es plana, se agranda hacia la derecha, y el del centro está en diagonal. Es una forma mucho más orgánica paramétrica. La tuya se ve bastante pobre"*. Y después: *"es como una especie de espiral paramétrico entre dos formas orgánicas"*.

**La foto se MIDE, no se mira.** Encima se le puso una grilla de píxeles (`scratchpad/ref_grid.png`) y se leyeron las coordenadas del plato y del disco:
- **El disco está CENTRADO en el plato**: va de 228 a 515 en un plato de 114 a 635. A ojo parecía corrido hacia atrás, pero era la perspectiva sumada a su altura.
  - Tres versiones salieron mal por "corrido hacia atrás": v1 a v3 del estudio, y la v7 del Hall.
- **El disco está INCLINADO, alto a la izquierda**: su lado izquierdo queda 37 px más alto que el derecho, mientras el plato está casi a nivel (5 px). Ese es el "en diagonal".
- **El borde hace lo contrario**: bajo y plano a la izquierda, y crece hasta una cresta a la derecha. La torsión entre las dos inclinaciones es la "espiral".
- Alrededor del disco hay **dos medialunas opuestas**, como un yin-yang:
  - un hueco hondo bajo el canto vivo del disco, a la izquierda y adelante-izquierda;
  - una cuchara cóncava bajo la cresta, a la derecha y atrás-derecha.
- El canto exterior es grueso (~0,085 del radio), recto y parejo.

**El modelo** (`base_param.base_geometry`) es una malla polar desde el centro del disco:
- El disco es un plano inclinado.
- El corte se define en **6 direcciones** (0, 60, 120, 180, 240 y 300°) con siete valores:
  - `zc`/`qc`: altura y posición de la cresta;
  - `dv`/`qv`: hondura y posición del valle;
  - `step`: caída bajo el canto;
  - `rnd`: radio del canto del disco;
  - `pw`: qué tan a pique cae.
- Entre las direcciones se interpola con pesos de von Mises (`kappa` 4).
- Perfil: disco → caída cóncava `(1-t)^pw` hasta el valle → S hasta la cresta → S hasta el canto → redondeo chico → canto vertical.

**Cómo se calzó con la foto** (`base_study.py`, con `scratchpad/run_base.sh <tag> '<json>'` y `cmp_base.py`):
- **La cámara del estudio replica la de la foto**: elevación ~22°, lente 42,5, `shift_y` 0,021.
  - `cmp_base.py` arma foto | estudio | superposición al 50 % y un recorte ampliado. También imprime la caja del plato en las dos, para calzar el encuadre.
- **La luz también importa**: viene de atrás a la derecha, y el mundo va casi negro. Sin eso, los huecos no se leen y la comparación engaña.
  - Valores: área de 1,6 a (2,4, 2, 1,7), mundo 0,025, AgX Medium High Contrast.
- En el Hall, `gen_hall2.py` importa `base_param` y lo escala ×2,2: el plato queda de 4,4 × 4,1 m y Alma va sobre el centro del disco.
- Respaldos: `base_study_v1.py` (plato chato), `base_study_v2_keys4.py` (4 direcciones, disco corrido) y `gen_hall2_v4_plato_corrido.py`.

## v9 (2026-11-22): interior cálido, luz rasante en la base, base de 2,5 m
- **Base con relieve.** Con el óculo encima, la luz cenital aplanaba la base y no se leía la espiral.
  - Se agregó la `H2_LuzRasanteBase`: luz de área cálida baja, desde atrás a la derecha, como en la foto. Va escalada con `BASE_S`.
  - Con **light linking**, esa luz solo ilumina la base. A su vez, la base queda fuera del foco, el cielo y el relleno (colección `H2_BaseSinCenital` en `EXCLUDE`).
  - En Unreal esa luz va horneada en la textura de la base, que es unlit.
  - Trampa: `collection_objects[nombre]` no admite búsqueda por nombre; hay que recorrerla.
- **Interior cálido.** Beltrán: *"trata de que este interior sea un poco más cálido. Está muy clínico"*.
  - Colores: interior #E3D3BF, piso #D6C4AE (rugosidad 0,45), base #EADFD0, aro #EFE2CF.
  - Luces cálidas:
    - líneas de luz ámbar #FFD3A0;
    - cielo #FFEFD9 a 18;
    - foco #FFE4C2 a 14 kW;
    - relleno #FFE2C2 a 0,045.
  - Exposición −0,35.
  - Alma sigue azulada.
  - El blanco anterior quedó en `gen_hall2_v8_blanco.py`.
- **Base de 2,5 × 2,3 m.** Beltrán: *"la base que mida 2,5 de ancho, si no es muy grande"*.
  - `BASE_S` 1,25; el disco queda a ~0,19 m y la cresta a ~0,26 m.
  - Alma sigue a 1,75 m: falta decidir si baja.
- **Sin video del recorrido.** Beltrán: *"no me interesa, es demasiado tiempo"*. Solo las 12 vistas, en `renders/v9/`.
- Las fuentes están copiadas en `tools/bp_fuentes/Hall2/`.

## Paquete para Unreal (2026-11-22): `ParaImportar/Hall2/`
Beltrán: *"Alma sácala porque esa entrará desde Unreal. Guarda este modelo listo para que luego el director lo pueda integrar"*. Alma ya no está en el modelo. **Al Director, solo cuando Beltrán lo diga.**

**Cómo se genera:**
```
HL_EXPORT=1 HL_NCOL=128 HL_BAKE_SAMPLES=1024 HL_TEX=2048 blender -b -P gen_hall2.py -- renders/export 16 none
blender -b -P verify_hall2.py -- ParaImportar/Hall2 renders/v9
```

**Cómo se hornea la luz.**
- El proyecto tiene `r.MobileHDR=False`: sin tonemapper, lo que muestra Unreal es el color emisivo tal cual.
- Por eso cada pieza iluminada lleva **una textura con su luz final**: COMBINED solo con difuso directo + indirecto + emisión (sin brillos, que dependen de la vista).
- La textura se guarda con `Image.save_render(scene=…)`, así sale con el **mismo look del render** (AgX Medium High Contrast, exposición −0,35) y con dither.
- En Unreal: Unlit, Emissive = textura.
- El Hall anterior usaba otro método: luz por vértice en UV2/UV3.

**Trampas pagadas en el horneado:**
- **Las normales.** Cycles pinta las dos caras, así que en el render no se notaba, pero el piso y parte de la bóveda miraban hacia afuera: el piso salió NEGRO (0,0002). `orient()` las fija por pieza:
  - la bóveda, hacia un punto interior (es "estrellada" desde (0, 0, 2,5));
  - el exterior, hacia afuera;
  - el piso, +Z; el título, −Y;
  - los sólidos, con `recalc`.
- **Las costuras.** Con Smart UV + margen EXTEND aparecían GRIETAS oscuras en escalera en los bordes de las islas.
  - Primer paso: margen `ADJACENT_FACES`, más dilatación de todo lo no horneado (alfa 0) antes de suavizar. Atenuaba, pero no alcanzaba.
  - Arreglo de fondo: **UV paramétrica**.
    - Bóveda: u = ángulo, con la costura en la puerta; v = recorrido del perfil. Textura de 4096 × 1024.
    - Base: u = fila, v = recorrido de la fila.
    - Paso de la puerta y labio: cada uno en su franja.
  - El wrap de la textura vuelve continua la costura en u.
- **El punto oscuro en el centro del disco.** En v = 0 el filtrado, que repite, mezclaba con la última fila. Se arregla con un margen en v (0,006).
- **La cara de abajo de la base** se borra: no se ve y ocupaba un cuarto de la textura.

**Verificación.** `verify_hall2.py` reimporta los FBX en un Blender limpio, con materiales solo emisivos, vista Standard y 0 rebotes. Renderiza las cámaras del render y las compara en `preview/`.
- Luz: cielo 22, foco de 18 kW a 40°, relleno 0,06, exposición −0,2 y AgX Medium High Contrast. Con el óculo grande, los valores anteriores quemaban todo.
- Vistas nuevas: 11 contrapicado (como la primera referencia) y 12 base.
- La versión minimal (v2) quedó en `gen_hall2_v3_minimal.py`.
