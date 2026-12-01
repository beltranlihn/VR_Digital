# TK-57 · INT · Tramos repetibles en el claro de Mind (fase B del avance) · ❌ CANCELADO 10:35

> **Cancelado (10:35, director):** Beltrán no quiere masas que se muevan. El avance lo dan las motas y la superficie de las masas ondulando y fluyendo hacia atrás (shader: MAT, TK-58). El fondo y la ameba quedan fijos. Nada se construyó. El dato del §0 (Object Position = pivote del componente) pasa a MAT.

- **Pedido (director, 24-11):** Floor, Mid y Drops como tramos repetibles de L = 30 m (los genera ART, TK-56: `src/art/claro_repetible/PROPUESTA.md`). Near, NearBack, Far y Shell quedan fijas. En `BP_MindClaro_SC`: copias por capa, movimiento hacia −X, salto de 3·L, perillas por capa y `RepetirOn`, y la ondulación sin sumarse dos veces.
- **Estado:** plan sin editor (10:32). Espera el turno: Beltrán está en VR Preview. Faltan las mallas de ART (~2 h).

## 0. 🔴 Hallazgo que cambia el plan: el material mide todo desde la pieza, no desde la cabeza
El material `M_MindClaro_SC` saca `Head` del nodo **Object Position** (comprobado en el `.uasset`: `MaterialExpressionObjectPositionWS`, no Actor Position). Object Position es el **pivote de cada componente**. Hoy todos los componentes están en la cabeza y eso no importa, pero **una copia movida a X = s tiene a su "cabeza" en s**. Con eso:

| Qué | Dónde (HLSL) | Qué pasa en una copia movida |
|---|---|---|
| Niebla, bruma, brillo del claro | PS: `dist`, `dv` = Cam − WP | **bien** (se restan los dos) |
| **Luz de envoltura** (16 m adelante) | PS: `lp − wp`, `wp` = WP − Head | **mal:** cada copia lleva su propia luz 16 m delante de su pivote. La luz viaja con el tramo y cambia de golpe al saltar |
| **Bandas de luz** | PS: `frac((PX + Advance)/gap)`, `PX` = x local | **mal:** cortes en cada junta (30 m no es múltiplo de 4,5 m) |
| **Oleaje y vaivén** | WPO: `x = p0.x + adv`, `p0` local | **se suma dos veces** (el tramo avanza a v y la onda a v encima: 2v) y **corta en la junta** si las copias no reciben un `adv` coherente |
| Bruma baja de los valles | PS: `wp.z` | bien (las copias no cambian de altura) |

ART escribió "`M_MindClaro_SC` no cambia". Con Object Position, **sí hace falta algo**. Hay dos caminos:

### Camino M (recomendado): un cambio de cableado del material, sin tocar el HLSL → pedido a MAT
- En `M_MindClaro_SC`, la entrada `Head` de los dos Custom (`ClaroWPO` y `ClaroPS`) pasa por un **Static Switch `HeadDesdeParam`** (false por defecto = Object Position, como hoy). Si está en true, la entrada es un **Vector Parameter `HeadCm`**. Los `.hlsl` no cambian ni una letra.
- Una **instancia `MI_MindClaroTramo_SC`** con el switch en true, para las copias. Las capas fijas siguen con el material de siempre: no cambia nada para ellas.
- El BP escribe `HeadCm` = la posición del actor (la cabeza), igual en todas las copias.
- **Resultado:** todas las copias comparten el marco de la cabeza. La luz queda fija en el mundo, la niebla igual, y las bandas y el oleaje son continuos en las juntas y en el salto (no dependen del pivote). Además, el `adv` del oleaje se mide contra el mundo, así que se controla con un número (ver §3).
- **Costo:** una permutación más del material y ningún costo por píxel.

### Camino P (si MAT no puede): compensar por copia desde el BP, sin tocar el material
Cada copia tiene su propio MID (OnMaterials), así que se le pueden escribir valores propios en cada cuadro:
- `AdvanceCm` = m·L + f·`AdvanceCm` (m = índice del tramo en la cadena: continuidad en las juntas).
- `AdvancePulseCm` = fmod(m·L + f·`AdvanceCm`, gap).
- `LightDistCm` = luz base − s (s = desplazamiento de la copia).
- **Contras:** el BP pasa a escribir `LightDistCm` en las copias (hoy es del material: hace falta un espejo de ese valor en el BP, o leerlo del MI al arrancar). El oleaje salta en el cambio de tramo (pasa 30 m detrás, no se ve). Son 3 escritores más por copia.
- Lo dejo como respaldo. **Pregunta al director: ¿M (pedido a MAT, ~15 min de su lado) o P?**

## 1. Lo que necesito de ART (confirmar antes de importar)
1. **Pivote** de cada tramo en x = 0 del tramo, con el tramo en [0, L] hacia +X. Y y Z en el marco del claro (la cabeza en el origen), en cm, rotación 0. Así una copia en X = s cubre [s, s+L].
2. **Nombres** de las mallas: propongo `SM_MindClaroTramo_{Floor,Mid,Drops}_SC` en `ObraV7/Meshes/MindClaro/`. ¿Quién importa? (en paquetes anteriores lo hizo el director).
3. **Drops nacen de Mid** ("los tallos se generan con su masa"). Por eso **Drops no puede ir a otra velocidad que Mid**: los tallos se despegarían de sus masas. Lo mismo para Mid sobre Floor, si las masas tocan el suelo (se deslizarían).
   - La perilla por capa existe, pero **la dejo en 1 y la marco "no tocar salvo prueba"**.
   - El paralaje ya sale solo del 3D: una masa a 3 m pasa más rápido por la vista que una a 20 m, a la misma velocidad. Lo que tiene sentido cambiar es lo de **lejos** (Far y Shell: fijas, o ×0,1).
4. **¿UV5 con el pivote de masa** (para "crecer al entrar")? Solo si MAT lo usa; el BP no lo necesita.

## 2. Copias y salto (BP_MindClaro_SC)
- **Componentes:** 4 por capa: `TrFloor0..3`, `TrMid0..3`, `TrDrops0..3` (prefijo `Tr`: no chocan con variables). Cada uno con su malla de tramo, `MI_MindClaroTramo_SC` (camino M) o `M_MindClaro_SC` (P), Bounds Scale 1,2, Cast Shadow ✗, sin colisión, Movable.
- **¿Por qué 4 y no 3?** Con 3 copias (cubren 3L = 90 m), justo antes del salto la última copia de atrás termina en x ≈ 0. **Debajo y detrás del asiento no queda suelo** durante unos instantes de cada período (cada ~33 s a 90 cm/s), y mirando abajo se ve el hueco.
  - Con 4 copias y la ventana empezando 8 m detrás (`RepAtrasCm` 800), detrás de la cabeza siempre hay ≥ 8 m de tramo. El frente salta entre 82 y 112 m, donde la niebla tapa ≈ 86 %+ en vez del 76 % de 60 m (el riesgo 1 de ART).
  - **El costo casi no sube:** la copia de atrás queda fuera del campo de visión y se descarta (frustum) salvo si uno se da vuelta. Las de adelante son las mismas.
  - Perilla `RepCopias` (3 o 4; la 4.ª se oculta con 3). **Por defecto, 4.** Si el director quiere 3 exactas, se pone 3 y se acepta el hueco o lo tapa NearBack.
- **Posición sin estado** (idempotente, sin deriva). En cada cuadro, por capa, con D = la distancia recorrida por la capa:
  - `D += dt · AdvanceSpeed · (1 + ActAdvance·ca) · FactorCapa`, guardada con fmod(D, N·L) para que no crezca;
  - para la copia i: `x_i = fmod(i·L − D + RepAtras + N·L·k, N·L) − RepAtras` (k grande para que el fmod sea de un positivo);
  - `SetRelativeLocation(x_i, 0, 0)`.
  - Con eso "una copia que queda a más de RepAtras detrás salta N·L adelante" sale solo: con N = 3 y RepAtras = L es exactamente la regla del pedido.
- La velocidad usa **la misma integral que `AdvanceCm`** (`AdvanceSpeed`, `ActAdvance`, `ca`). Así las motas del fluido (TK-55: `AdvanceSpeed × MotasFactor`), las bandas y los tramos van juntos.

## 3. Ondulación (que no se sume dos veces)
- **Camino M:** el oleaje se mide contra el mundo. Su fase sobre el tramo es `AdvanceCm_escrito − D`. A las copias les escribo `AdvanceCm_tramo = D + OleajeViaja · AdvanceCm` (lo mismo en las copias de una capa: continuo en juntas y saltos).
  - `OleajeViaja` = 0: la onda queda **pegada a las masas** (solo respiran por `Ph`). Avanzan a v, sin doble.
  - `OleajeViaja` = 1: la onda corre encima a v (2v en total: lo de "se suma dos veces").
  - **Propuesta: 0,25 por defecto** (la piel sigue viva sin que la onda se adelante a la masa). Se decide en el visor.
- **Bandas:** `AdvancePulseCm_tramo` = fmod(`AdvanceCm_tramo`, gap). Las bandas viajan con las masas (más un 25 %).
- **Capas fijas** (Near, NearBack, Far, Shell): siguen recibiendo `AdvanceCm` como hoy (es la única sensación de avance que tienen). Es el `MCWriteMasas` actual, sin cambios.
- **Camino P:** lo mismo, con m·L en vez de D (§0).

## 4. Perillas (categoría nueva **5b-Tramos**, editables, nombres claros)
| Perilla | Default | Qué hace |
|---|---|---|
| `RepetirOn` | true | tramos que viajan; false = las capas fijas de antes (Floor, Mid y Drops visibles, tramos ocultos) |
| `RepCopias` | 4 | 3 o 4 copias por capa |
| `RepLargoCm` | 3000 | L (tiene que ser igual al de ART) |
| `RepAtrasCm` | 800 | cuánto tramo queda siempre detrás de la cabeza |
| `VelSuelo` / `VelMid` / `VelGotas` | 1 / 1 / 1 | factor de `AdvanceSpeed` por capa (Gotas = Mid: ver §1.3) |
| `OleajeViaja` | 0,25 | cuánto corre la onda sobre las masas que ya avanzan |

- **Al conmutar `RepetirOn`:** `SetVisibility` de las 3 capas viejas y las 12 copias (en cada cuadro; no hace nada si no cambia). **No se borra nada.** Con `RepetirOn` false, las copias tampoco se mueven ni se escriben.
- `RepCopias` 3 oculta la copia 3 de cada capa.

## 5. Grafos (fuente en `src/tk57/dsl/`)
- `MCTramosBoot` (desde `MCBoot`): arma los arreglos `TrComps` (12 componentes), `TrCapa` (0/1/2) y `TrIdx` (0..3); asigna la malla y el material por si el CDO no los tiene; pone D = 0.
- `MCTramos(Dt)` (desde `MCTick`, después del resorte y antes de `MCWrite`): integra D por capa, posiciona, visibilidad.
- `MCWriteTramos` (desde `MCWrite`): para cada copia visible, los mismos parámetros que `MCWriteMasas`, más `AdvanceCm_tramo`, `AdvancePulseCm_tramo` y `HeadCm` (M) o los 3 compensados (P). Un solo escritor por parámetro y por componente: las copias no están en `Capas`.
- `MCCapas` no cambia (las capas viejas siguen ahí, ocultas con `RepetirOn`).
- Banco: en `BP_MindPerf_SC`, una fase `tramos_off` (`RepetirOn` false) contra `tramos_on` (MINDPERF), para medir el costo en el Quest.

## 6. Turno (reglas del crash; scripts < 60 s, idempotentes, un asset por script)
1. Nivel neutro `Test_QuestCtrl`: componentes y variables en `BP_MindClaro_SC`, compilar, guardar (cuento las variables y componentes antes y después).
2. DSL de las 3 funciones nuevas + los enganches en `MCBoot`, `MCTick` y `MCWrite` (cirugía: no reescribir grafos que existen). Compilar, guardar.
3. `Test_V7Mind` (is_dirty antes; 17 actores antes y después): la instancia del claro toma los defaults. Guardar.
4. **PIE:** posiciones de las 12 copias en t y t+5 s (x baja a v, el salto ocurre, siempre ≥ `RepAtrasCm` detrás), `RepetirOn` en caliente (true↔false), 0 `Accessed None`. Capturas: frente, de arriba a la junta (vista del editor), y abajo-atrás desde la cabeza (que no haya hueco). StopPIE aparte.
5. Visor (Beltrán): mareo, sensación de avance, repetición cada ~33 s y 72 fps (MINDPERF tramos on/off).

## 7. Riesgos
1. **El salto al frente:** con 4 copias ocurre a 82-112 m. Si se ve, ART tiene su "crecer al entrar" (UV5 + WPO = MAT).
2. **Mareo:** el suelo que pasa por debajo a 0,9 m/s con la cabeza quieta es "vection" pura. Hay que medirlo en el visor con poca velocidad primero (`AdvanceSpeed` 40-60 como prueba).
3. **Near fijo = ventana de vehículo** (decisión de Beltrán; ART arma la variante).
4. **Camino P:** `LightDistCm` deja de tener un solo escritor en las copias.
5. **El costo:** las copias que se ven dibujan ≈ lo mismo que hoy (85k triángulos). La 4.ª queda detrás, fuera del frustum.

## Preguntas al director
1. ¿Camino **M** (pedido a MAT: switch `HeadDesdeParam` + `HeadCm` + `MI_MindClaroTramo_SC`, sin tocar el HLSL) o **P**?
2. ¿4 copias por defecto (sin hueco bajo el asiento) o 3 exactas?
3. ¿Quién importa las mallas de ART y con qué nombres? ¿Me confirma ART el pivote en x = 0 del tramo?
4. `VelGotas` = `VelMid` fijo (los tallos nacen de Mid): ¿de acuerdo?

## Acta
Cancelado antes del turno: no se tocó el editor.
