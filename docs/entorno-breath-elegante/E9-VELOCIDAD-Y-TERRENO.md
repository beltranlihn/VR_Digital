# E9 — El "cambio de seed" al respirar y el terreno más barato (2026-11-23)

## 1. El bug de velocidad

**Lo que dijo Beltrán en el visor:**
> "al cambiar la velocidad del terreno cuando inhalo o exhalo, es como que cambiara de seed […] intensísimo"

### Lo que se revisó
- **El APK tenía la fase integrada.** Es de 2026-11-23 00:59, posterior a lo guardado en E7 (material 21:40, BP 22:00).
- **Traza por cuadro en PIE** con la respiración falsa del rig: 412 muestras de los parámetros del MID del terreno (`e9/trace_pie.json`).
  - `PSwell2.w` = 1 en todos los cuadros: el shader usa la fase integrada.
  - `PSwell2.z` (la fase) avanza en continuo al ritmo de `MorphSpeed` (4 a 10).
- **Altura reconstruida de 41 vértices tipo** (Dz 8 m, fase por vértice 0..1) con esos parámetros:
  - desplazamiento máximo por cuadro 39 cm, continuo;
  - con la ley vieja (velocidad × tiempo) habría saltos de hasta 8,4 m en un cuadro.
- **Lo demás que se mueve con el tiempo** (Swell `SwellSpeed`, viaje `TravelSpeed`, fusión de poses `PoseBlendSpeed`, ondas del PS): usa velocidades fijas. Ninguna velocidad modulada por la respiración multiplica a `GameTime`.
- **La vuelta de fase en 3337 = 47·71** es continua para las dos ondas. El material está en `MFPM_Full_MaterialExpressionOnly`.

### La causa
- Con el mapeo de E7b, cada respiración llevaba la **amplitud** de la ondulación (`MorphAmt` 0,14 ↔ 0,83, ×6) y el relieve (`ReliefScale` 0,7 ↔ 1,4).
- Al inhalar la ondulación casi se aplanaba. Al exhalar se volvía a inflar con la fase de ese momento, y salía un paisaje distinto en cada respiración: el "cambio de seed".
- Con `MorphAmt` 0,83 y velocidad 10, las crestas suben y bajan ~6 m en ~1,5 s.

### El arreglo
- **Perilla nueva `BreathShapeAmt`** (C-Respiracion, **0**). Cuánto sigue la forma (MorphAmt, ReliefScale) a la respiración.
  - Con 0 la forma queda en Reposo (0,485 y 1,05). **Solo respira la velocidad**: inhalar 4 (más lento), exhalar 10 (más rápido), con fase integrada.
  - La aplica la función nueva `BreathShape`, después de `BreathMix` en el Tick y en el Construction Script.
- Las perillas Inhale/Exhale de forma no se tocaron. Si se quiere un poco de forma con la respiración, 0,1-0,2.
- Verificado en PIE con la respiración falsa del rig: `MorphSpeed` 4,0 a 8,2, `MorphAmt` fijo 0,485, `ReliefScale` fijo 1,05, cero errores.

## 2. El terreno en sectores, con densidad por azimut

**El pedido de Beltrán:**
> "Los vértices puedes aprovechar de bajar en todo lo que no veo directamente, ya que siempre estoy mirando al frente"

### Columnas
- De las 640 columnas de la malla E5f se elige un subconjunto **igual para todas las filas**. La malla sigue siendo una grilla: **sin T-junctions ni grietas**.
- Paso por zona:

  | Zona | Paso |
  |---|---|
  | \|az\| ≤ 65° | 1 (el frente queda idéntico) |
  | ≤ 115° | 2 |
  | ≤ 130° | 3 |
  | Atrás | 4 |

- Las 197 filas se conservan: las crestas y su silueta dependen de ellas. Quedan 431 columnas.

### Componentes
- **9 componentes:** `GroundS0..S7` (sectores de 45°, el S0 centrado en el frente) y `GroundSC` (la planicie del asiento, R < 11 m, todo el círculo).
- **Por qué el centro va aparte:** si las filas de adentro quedaran en los sectores, la caja de cada sector tocaría la cámara y ninguno se descartaría.
- La columna y la fila de borde se repiten en los dos vecinos, con los mismos datos y el mismo shader: no hay grieta.
- **Mallas:** `SM_ElegE9S0..S7_SC` y `SM_ElegE9SC_SC` (`tools/entorno_elegante/e9_sectores.py` → `gen_eleg_sectores.py` en Blender).
- **UV6** (el texel de las texturas de poses) se conserva por vértice original. Las texturas de poses no cambian y la fusión de las 3 poses sigue igual en cada sector.

### Bounds
- Por sector, la envolvente de lo que hace el VS: poses B y C (dr, dz), relieve con k en [0; 2,6] y viaje.
- Margen de 2 m en XY y 5 m en Z (`out/e9/sectores.json`).
- Antes la malla única tenía ±250 m XY / ±200 m Z de extensión: nunca se descartaba nada.

### Vértices

| Malla | Vértices |
|---|---|
| E5f (antes) | 126.081 |
| E9 total | 86.875 (−31 %) |

| Sector | Vértices |
|---|---|
| S0 (frente) | 19.008 |
| S1 | 18.048 |
| S7 | 20.352 |
| S2 | 8.448 |
| S6 | 9.216 |
| S3, S5 | 3.264 c/u |
| S4 (atrás) | 2.688 |
| SC (centro) | 2.587 |

- **Mirando al frente** se dibujan S0, S1, S7, S2, S6 y SC: ~77,7 k (−38 %). S3, S4 y S5 quedan fuera del frustum.
- **Mirando atrás:** ~29 k.

### BP
- `ApplySectors` (al final del CS y en BeginPlay):
  - con `bTerrainSectors` (9-Medicion, **true**) esconde `Ground` y muestra los sectores;
  - les pone **el mismo MID de `Ground`**. Todo lo que ya empujaba parámetros a `Ground` (look, colores, respiración por cuadro) llega a los 9 sin tocar esas funciones.
- `Ground` (la malla E5f) queda oculto. Con `bTerrainSectors` false vuelve el terreno de antes.

### Look idéntico
- Capturas desde los ojos (z 120, mirada −2°), tiempo congelado, motas ocultas, viejo contra nuevo.
- Se excluye el metaball, que se anima solo: lo delata una segunda captura igual del viejo.

| Yaw | p99 | p99,9 | máx | px > 2 niveles | px > 8 niveles |
|---|---|---|---|---|---|
| 0 (frente) | 0 | 0 | 0 | 0 | 0 |
| ±35 | 0 | 1 | 8-13 | 20-42 | 0-8 |
| ±70 | 0 | 1 | 10 | 98-117 | 2-12 |
| ±100 | 1 | 2 | 11-12 | 423-621 | 13-70 |
| 180 | 1 | 3 | 16 | 1119 de 922 k | 71 |

- **Frente:** 0 píxeles distintos.
- **Costados y atrás:** diferencias de 1-3 niveles en p99,9, siluetas corridas ≤ 1 px en algunas crestas. Es la densidad más baja, que Beltrán aceptó atrás.
- El píxel de 186 en yaw −70 es el ícono de un actor del editor, no el terreno.

### VS más barato
- **No se hizo en esta pasada.**
- La fusión de poses se calcula en dos Custom (WPO e interpoladores). Unreal genera el WPO y los interpoladores en funciones separadas, así que unirlos no comparte el cálculo.
- Lo que más pesa son los vértices, y eso es lo que se bajó.

## 3. Medición A/B en el Quest

### El medidor
- **`BP_ElegTerrPerf_SC`** (`Elegante_TerrPerf` en el nivel). Solo actúa con `-TerrPerf` (o `bForcePerf`).
- Apaga el rig (respiración en reposo) y alterna cada 25 s:

  | Fase | Qué dibuja |
  |---|---|
  | `nuevo_frente` | los 9 sectores |
  | `viejo_frente` | la malla E5f |
  | `sin_terreno_frente` | sin terreno |
  | `nuevo_atras` | los 9 sectores |
  | `viejo_atras` | la malla E5f |
  | `sin_terreno_atras` | sin terreno |

- Gira el pawn para que la cámara mire a yaw 0 (frente) o 180 (atrás).
- Escribe `MBPERF fase=…`: se lee con los parsers de `tools/metaball_opt/`.
- Verificado en PIE (fases de 3 s): las 6 fases con la visibilidad correcta, cero errores.

### Cómo se mide
- Script: `bash tools/entorno_elegante/medir_terrperf.sh 2 25`. Es una copia de `medir_mbperf.sh`: guardias, visor sin nadie, `UECommandLine.txt` y limpieza al final. Normaliza con `parse_norm.py`.
- Terreno = fase − `sin_terreno` de la misma dirección.

**Fase 7 `todo_frente`** (pedido del coordinador; DSL preparado en `VR_Test/Saved/ClaudeScripts/EntornoElegante/e9/terrperf_fase7.dsl`, se aplica cuando se libere el MCP):
- Terreno nuevo, motas y metaball: el total que ve Beltrán.
- En las fases de terreno las motas van ocultas.
- `medir_terrperf.sh` ya usa 7 fases.

### Resultados (2026-11-23)
- **Condiciones:** APK conjunto con el Opt2 del metaball, cocinado de cero (799 paquetes), 2 pasadas, 0 errores de Blueprint.
- **Archivos:** log `tools/entorno_elegante/out/e9/terrperf_20261123-015608.raw` y salida `medir_run.txt`.
- **Cómo se calcula:** terreno = fase − `sin_terreno` de la misma dirección.

| | Crudo (ms) | Normalizado a 456 MHz (ms) |
|---|---|---|
| Terreno frente, viejo | 3,42 | 5,42 |
| Terreno frente, nuevo | **2,69** (−0,73, −21 %) | **4,54** (−0,88, −16 %) |
| Terreno atrás, viejo | 5,23 | 6,11 |
| Terreno atrás, nuevo | **3,14** (−2,09, −40 %) | **3,05** (−3,07, −50 %) |
| **Todo, frente** (terreno nuevo + metaball + motas) | **10,88** | **12,96** |

**Ojo con los relojes:**
- La GPU cambia de nivel entre fases (456/492/545 MHz).
- `viejo_atras` dio 12,01 y 8,89 normalizado en las dos pasadas. Atrás es la cifra más ruidosa.
- La normalización (App × MHz/456) es la del otro agente. La versión cruda es la otra mitad de la verdad.

**Lectura:**
- Lo que queda del terreno de frente (~2,7 ms crudos) es sobre todo píxel: cubre media pantalla con un PS de 120 instrucciones.
- Bajar más vértices adelante ya no rinde mucho. La próxima palanca sería el PS, siempre sin cambiar el look.
