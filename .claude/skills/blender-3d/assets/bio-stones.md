# Sensores de Breath y Heart como objetos de diseño: `SM_BreathStone_SC` + `SM_HeartStone_SC` (PROPUESTA)

**Pedido de Beltrán (2026-11-21):**
- *"Crisis con el arte"*: lo 3D se siente "mesh genérico de videojuego VR", mientras que Alma (su shader mate azul claro), el metaball de Breath y el mar de Heart sí son elegantes.
- Los sensores de Breath y Heart se ven "muy perkin". Tienen que parecer un **producto de diseño high end**:
  - hermoso, ergonómico, minimal, wellness;
  - **mate blanquecino suave**, con geometría orgánica y detalles finos, "casi ensamblado por Apple";
  - optimizado para Quest;
  - que se entienda que va en el estómago o en el corazón.
- Referencias: **Six N. Five** (sixnfive.com: piedra y cerámica mate, monolitos, luz suave) y **Studio Above&Below, Quantum Lens** (objetos que flotan sobre una membrana con ondas; azul cobalto → blanco lavanda; disco de luz).

Estado: 🟡 v1 enviada (4 fotos), esperando su opinión · ⬜ versión Quest · ⬜ Unreal.

## Concepto
- **Una piedra blanca sobre una base azul pálido más chica.** La panza de la piedra se mete hacia adentro, así que queda una sombra que la hace flotar (el lenguaje de producto de AirTag y Mac mini). La junta entre las dos es la línea de partición, con una ranura de 0,35 mm.
- **La cara de contacto** es la base. Al centro tiene una **lente que sobresale como el diafragma de un estetoscopio**: lechosa, con anillos grabados de 0,16 mm y un canal de luz en el color de Alma.
  - **Breath**: guijarro ancho (150 × 108 × 41 mm), cúpula inclinada hacia atrás, cuenco de la palma. Lente R 32 con 11 anillos finos (la respiración que se expande).
  - **Heart**: guijarro con forma de corazón suave (94 × 84 × 34 mm). Lente R 18 corrida 3,5 mm hacia la punta, con un punto de luz al centro y 3 ondas (el latido).
- **En la obra (foto C):** la base se enciende y la luz se derrama bajo la piedra. De la lente salen ondas hacia el cuerpo, la idea de `SM_BioSensorWaves_SC`.

## Construcción (`VR_Test/Saved/ClaudeScripts/BioStones/scripts/gen_bio_stones.py`, headless)
- `blender --background --factory-startup --python gen_bio_stones.py -- <dir> A,B,C,D <muestras>`; 160 muestras ≈ 22 s por toma.
- Un **perfil (ρ, z) barrido alrededor de un contorno en planta R(θ)**:
  - cúpula: superelipse;
  - panza y base: polilínea con filetes (`fillet_path`);
  - detalles: desplazamientos a lo largo de la normal del perfil (junta, lente, ranura, canal, grabados).
- **Mapeo del contorno, que costó 3 vueltas:**
  - **cerca del canto, DESPLAZAR** (`R(θ) + ρ − Rref`), para que los filetes y el retiro de la base sean constantes en todo el contorno;
  - **hacia el polo de arriba, ESCALAR**, para no tener radios negativos;
  - en la **cara de contacto**, pasar al **círculo** con una rampa **LINEAL**.
- 🔴 **Pliegues**: con smoothstep y poco espacio entre el pie de la base y la lente, el radio deja de bajar y la malla se dobla. Se veían rajitas oscuras en el eje corto y en la hendidura del corazón.
  - Condición: el largo de la rampa tiene que ser mayor que |R(θ) − Rref| máx.
  - Control en el reporte: `fold_check.folds` = 0.
- Contorno del corazón: el corazón clásico mezclado con un círculo (k 0,56) y filtrado por Fourier (6 armónicos), sin punta ni pliegue duros. Polar desde el centroide (`star_ok`).
- Materiales de la vista previa (Cycles): `Shell` #EEEBE6 r 0,62 con SSS 0,12 · `Base` #A9BBE4 r 0,8 con sheen · `Lens` #E4EAF6 lechosa · `Light` emisivo #A9C1FF.
- Render: ~320k tris (Breath) y ~220k (Heart). **NO es la malla de Quest.**

## Pendiente para Quest (si la aprueba)
- Malla baja de ~2-3k tris por sensor (NTH 64 + perfil diezmado a ~40 puntos) + **normal map horneado** de la alta (junta, ranura de la lente y grabados).
- Material: el modelo mate de Alma (`web/alma-lab/matte.js`: Oren-Nayar + borde de terciopelo, unlit opaco) en blanco cálido.
  - Base y canal de luz emisivos, manejados por la señal: respiración / latido.
- Ondas: reusar `SM_BioSensorWaves_SC` y su material.
- Reemplaza a `SM_BioSensor_SC` (v6) en `BP_BreathRig_SC` y en el rig del latido.

## v2 (2026-11-21): UN solo sensor, sin nada figurativo → `SM_SensorSeed_SC` (`scripts/gen_sensor_seed.py`)
- Beltrán rechazó la v1. Lo figurativo de corazón es "infantil". Pide un objeto ergonómico para adultos, que sirva para el estómago y el pecho. Sobre fondo blanco no se veía, y "solo me interesa el objeto".
- **Forma:**
  - piedra para la palma, 106 × 78 × 39 mm;
  - planta en gota suave (`egg` 0,12: llena atrás, fina adelante), cúpula un poco más alta atrás (`lean` 3);
  - cuenco leve de la palma (1,2 mm) y cintura apenas marcada a los lados (2 mm).
- **Junta** fina bajo el ecuador (z 11,2): arriba blanco cálido, abajo azul pálido de tacto suave.
- **Cara de contacto CÓNCAVA** (3,2 mm, `(1−(r/rf)²)²`, sin pliegue con el filete) para que abrace la panza o el pecho. Lleva una almohadilla lechosa a 11,5 mm del contorno, con ranura, una línea de luz y 8 curvas de nivel grabadas.
- **Fotos**: solo el objeto, fondo #3F4451. El mundo usa Light Path para que la cámara vea el fondo y la luz ambiente sea otra. Vistas: 3/4, perfil, cara de contacto, planta.
- 🔴 Bug pagado: al limpiar los nodos del mundo, `n is not out` borra también la salida (los wrappers de bpy no son idénticos) → fondo negro. Comparar por `name`.
- 217k tris de render · ⬜ veredicto.

## v3 (2026-11-21): el sensor EN PIEZAS, que se lee sin luz directa → `scripts/gen_sensor_v3.py`
- Beltrán sobre la v2: *"desde arriba solo veo algo blanco y liso, parece un mouse de Apple"*. Pide hendiduras que marquen la estructura de forma orgánica, que se vea hecho de piezas, que se sienta que lo sostenemos y que una cara va al estómago. *"En VR no hay luz directa: la geometría tiene que dar profundidad"*. El sensor original sí se entendía.
- **Estructura** (vuelve a la de su sensor original, hecha orgánica):
  - **cuerpo**: disco en gota suave de 120 × 100 mm, con borde redondeado, ranura de bisel arriba y junta en el canto;
  - **agarre**: una tapa de piedra azul grisácea (#9DAACB) encastrada en un pozo y corrida 3 mm hacia atrás; la **cinta de luz** es la pared del pozo y se ve por la hendidura;
  - **pieza de contacto**: azul pálido, con el **centro saliente** (lente lechosa, 4,5 mm) y un anillo de luz.
- **Las ranuras tienen material OSCURO propio** (`Gap` #2E3446): en Quest, unlit, la profundidad se pinta. La vista 5 (`sin_luz`) es la prueba: colores planos, sin luces.
- Malla: 2 objetos (Body, Grip) con 6 slots: Body, Grip, Band, Gap, Light, Lens. Medida: 120 × 100 × 40 mm.
- 🔴 **Trampas pagadas**:
  - un filete más largo que sus tramos (`crownR` 80 sobre tramos de 7 mm) empuja el perfil hacia afuera; el tamaño saltó a 142 mm. Condición: `r·tan(φ/2)` ≤ la mitad de cada tramo;
  - correr el pozo 6 mm con solo 7 mm hasta el bisel pliega la superficie de atrás; con 3 mm, no.
- Riesgo de lectura: de perfil sigue siendo un disco con tapa, cerca del "sombrero" que él criticó del original. ⬜ veredicto.

## v4 (2026-11-21): MI propuesta, "piedra en capas" → `scripts/gen_sensor_v4.py`
- Beltrán: *"Agrega tu propuesta"*.
- **Forma**: un solo guijarro continuo, sin ala ni tapa encima (116 × 93 × 44 mm).
- **Capas**: lo parten **juntas INCLINADAS**, como estratos. Arriba el agarre (azul grisáceo), al medio el cuerpo blanco, abajo la pieza de contacto (azul pálido) con el centro saliente.
  - Junta del agarre: z = 27 − 0,09·x + 0,03·y, 2 mm de ancho y 1,6 de fondo, con la **cinta de luz** en el fondo.
  - Junta de la base: 0,55 mm.
- 🔴 **Una junta inclinada sobre una grilla de filas horizontales sale DENTADA** (la ranura y el cambio de material en escalera).
  - Arreglo: **filas que siguen la junta**. Por columna se calcula dónde cruza cada junta sobre el perfil denso, con la cúpula inclinada.
  - Las anclas por columna son 0, junta del agarre ± m, junta de la base ± m, cara de contacto y polo. Cada tramo tiene la misma cantidad de filas en todas las columnas.
  - La cara de contacto usa filas idénticas en todas las columnas, para que la lente no se dentee.
  - La ranura y los materiales se calculan por (s − s_junta), alineados con las filas.
- 337k tris de render · ⬜ veredicto.

## v4 + ondas (2026-11-21): APROBADA la forma ("se ve bastante bien")
- Pidió ondas suaves y elegantes, del mismo estilo, que salgan de la cara que va al estómago y muestren hacia dónde apuntar.
- **Malla**: `SM_Sensor4Waves_SC`, una manga abierta que sale del anillo de la lente y se abre en cono (largo 90 mm, `flare` 1,5).
  - Cada anillo tiene la **forma orgánica de la lente** (el mismo contorno escalado), no un círculo.
  - UV: v a lo largo. 76k tris en el render; para Quest bastan unos 2k (64 × 16).
- **Material**: transparente + emisión #B4C8FF.
  - 3 bandas gaussianas (σ 0,022) que viajan por v.
  - Entrada smoothstep 0 → 0,15 y salida 0,45 → 1, sin pulso: la misma regla aprobada para `SM_BioSensorWaves_SC` ("desde opacidad 0, toma el color y se desvanece").
  - Opacidad 0,7, intensidad 2,6.
- Animación: `S4_GIF=8` renderiza 24 cuadros (`renders/gif/`), que se arman como GIF con PIL del Python del sistema → `renders/sensor_v4_ondas.gif`.
- ⬜ Pendiente para Unreal: malla baja + normal map, material mate de Alma (`matte.js`) + emisivos, y las ondas con el material HLSL v3 de las ondas del sensor actual. Reemplaza a `SM_BioSensor_SC` en Breath y Heart.

## Ondas finas + armado tipo transformer (2026-11-21)
- **Ondas**: Beltrán pidió *"mucho más delgadas, más juntas y que no lleguen a más de 10 cm"*.
  - Valores: largo 60 mm, `flare` 0,75, 6 bandas, σ 0,012, entrada 0,12 y salida 0,35 → 1, opacidad 0,75.
- **Armado en 1,5 s** (`S4_ASSEMBLY=1`, `S4_FPS` 30): *"como un transformer: aparecen las piezas, crecen y se encajan, rápido y orgánico"*.
  - **Piezas SÓLIDAS**: `bmesh.ops.bisect_plane` con los planos de las juntas + `holes_fill` (la tapa del corte con el material `Gap`, sombreado plano).
  - 5 piezas: base de contacto, cuerpo en 2 mitades (plano y = 0) y tapa en 2 mitades (plano x = 0). Cada una tiene el origen en su centroide y cuelga de un vacío `ASSEMBLY`.
  - La mitad cortada no deja costura visible al cerrarse: la cara del corte es plana (sharp), así que no entra en el promedio de normales del borde.
  - **Animación calculada cuadro por cuadro en Python**, sin keyframes (en 5.x las curvas viven en `action.layers[0].strips[0].channelbag(slot)`). Cada pieza tiene escala 0 → easeOutBack(1,25), recorrido con easeOutBack(0,55) y giro con easeOutBack(0,9).
  - Escalonado: base 0–0,55 s · cuerpo 0,12–0,78 · tapa 0,40–1,08 · luz 1,02–1,38 (smoothstep de la emisión).
  - GIF: PIL, la paleta del último cuadro, 33 ms por cuadro, el último sostenido 1,4 s → `renders/sensor_v4_armado.gif`.

## 📦 PAQUETE PARA EL DIRECTOR (aprobado el 2026-11-21; se pasa SOLO cuando Beltrán lo diga)
Sensor único para Breath (estómago) y Heart (pecho). Reemplaza a `SM_BioSensor_SC` en `BP_BreathRig_SC` y en el rig del latido.

**Archivos** (locales, `VR_Test/Saved/ClaudeScripts/BioStones/`, ignorados por git; los `.py` se espejan en `tools/bp_fuentes/BioStones/` con `/commit`):
- `scripts/gen_sensor_v4.py`: el generador, que es la fuente.
  - Variables de entorno: `S4_ASSEMBLY=1` (armado), `S4_FPS`, `S4_RES=WxH`, `S4_TAIL=s` (las ondas después del armado), `S4_GIF=8` (loop de ondas).
  - Uso: `blender --background --factory-startup --python gen_sensor_v4.py -- <dir> <muestras> <vistas>`.
- `Sensor_v4.blend`: el sensor entero, las 5 piezas, las ondas y los materiales de la vista previa.
- `renders/`:
  - `sensor_v4_1..8_*.png`: vistas;
  - `sensor_v4_armado.mp4`: armado + luz + ondas;
  - `sensor_v4_armado.gif` y `sensor_v4_ondas.gif`.

**Modelo:** 116 × 93 × 44 mm. Planta en gota (a 58, b 46, n 2,2, egg 0,08). Cúpula superelipse (zE 15, Htop 23, p 2,25), inclinada 3 mm hacia atrás, canto inferior r 12.
- Juntas inclinadas (mm): **agarre** z = 27 − 0,09x + 0,03y (ranura de 2 × 1,6, con luz en el fondo) · **base** z = 7,5 + 0,06x − 0,02y (ranura de 0,55 × 0,5).
- Centro saliente en la cara de contacto: radio 0,4·Rref, alto 1,8 + 2,4 de domo, hendidura de 1,2 con anillo de luz.
- Para Quest: malla baja por pieza (~1-3k tris) + **normal map horneado** desde la alta (ranuras, filetes). Las ranuras llevan su color oscuro **pintado** (slot `Gap`), no confiar en la luz.

**Materiales** (mate de Alma, `web/alma-lab/matte.js`, unlit opaco; los colores son sRGB):
- `Body` #EEEBE6 (cuerpo blanco cálido)
- `Grip` #9DAACB (agarre azul grisáceo)
- `Band` #B3C2E6 (pieza de contacto azul pálido)
- `Gap` #2E3446 (ranuras y caras de corte)
- `Light` #A9C1FF, emisivo (cinta del agarre + anillo de la lente; en la vista previa, intensidad 5)
- `Lens` #DCE4F4, lechosa

La luz y las ondas deberían responder a la señal: la respiración en Breath, el latido en Heart.

**Ondas** (`SM_Sensor4Waves_SC`, una malla translúcida):
- Forma: manga que sale del anillo de la lente y se abre en cono; largo 60 mm (Beltrán: *no más de ~10 cm*), `flare` 0,75; cada anillo tiene la forma de la lente.
- Material (la regla aprobada de `SM_BioSensorWaves_SC`):
  - 6 bandas gaussianas finas (σ 0,012) que viajan por V;
  - entrada smoothstep 0 → 0,12, salida 0,35 → 1, sin pulso;
  - opacidad 0,75, emisión #B4C8FF × 2,8;
  - período ~1,1 s.

**Armado en 1,5 s** ("como un transformer"): 5 piezas SÓLIDAS, cortadas por los planos de las juntas, con la cara del corte en `Gap`. Cada pieza tiene el origen en su centroide y cuelga de un actor raíz.

| Pieza | Tiempo | Viene desde (local, m) | Giro inicial |
|---|---|---|---|
| Base (contacto) | 0,00 a 0,55 s | (0, 0, −0,045) | Z −55° |
| Cuerpo izq. (y < 0) | 0,12 a 0,72 s | (−0,012, −0,062, −0,012) | X 42°, Z −28° |
| Cuerpo der. (y > 0) | 0,18 a 0,78 s | (0,012, 0,062, −0,012) | X −42°, Z 28° |
| Tapa adelante (x < 0) | 0,40 a 1,00 s | (−0,05, 0, 0,045) | Y −55°, Z 30° |
| Tapa atrás (x > 0) | 0,48 a 1,08 s | (0,05, 0, 0,045) | Y 55°, Z −30° |

- Curvas, con p = progreso 0..1 y `back(p, k) = 1 + (k+1)(p−1)³ + k(p−1)²`:
  - escala = `back(p, 1,25)`, desde 0;
  - posición = final + desplazamiento·(1 − `back(p, 0,55)`);
  - giro = giro inicial·(1 − `back(p, 0,9)`).
- La luz enciende con smoothstep entre 1,02 y 1,38 s.
- Las ondas aparecen ~0,1 a 0,7 s después del armado.
- En Unreal: 5 Static Mesh + Timeline/Tick en el BP con estas curvas (la mecánica de aparición del proyecto está en `SC_Base`).

### ✅ LISTO PARA IMPORTAR (2026-11-22): `VR_Test/Saved/ClaudeScripts/ParaImportar/SensorBio/`
- **Todo lo que necesita el Director está en el `LEEME.md` de esa carpeta**: archivos, cómo importar, huesos, animaciones, el material de la luz y el de las ondas.
- `SK_Sensor4_SC.fbx`:
  - 4.500 triángulos y un material (`M_Sensor4_SC`);
  - 6 huesos: `root` + 5 `pieza_*`;
  - 2 tomas: `A_Sensor4_Armado_SC` (1,5 s) y `A_Sensor4_Desarmado_SC` (1,2 s).
- Además:
  - `SM_Sensor4_SC.fbx`: el sensor armado, estático;
  - `SM_Sensor4Waves_SC.fbx`: las ondas en baja (1.408 triángulos). 🔴 En Unreal, v = 1 − UV0.y.
- Texturas `T_Sensor4_BC/_N/_M` de 1024 (M.g = luz).
- Fuente: `gen_sensor_v4.py` con `S4_EXPORT=1` → `export_sensor4.py`.
- Verificación: `preview/sensor_importada_armado_desarmado.mp4` (armado, ondas y desarmado desde el FBX reimportado).
