# Metaball de Breath: ¿se puede pasar de raymarch a malla deformada? (2026-11-22)

Solo análisis y prueba offline. No se tocó ningún asset ni se guardó nada en Unreal.

## Veredicto: SÍ, con condiciones

**La unión y el desprendimiento se replican.** La malla usa el mismo campo, calculado con el mismo código, y dibuja los mismos cuellos: se forman, se afinan y se cortan en el mismo cuadro que el raymarch.

Evidencia: 50 cuadros tomados alrededor de 5 eventos reales de unión o corte. Los eventos son de reposo, de la rampa de inhalar, de la rampa de exhalar y del exhalar sostenido. La malla tiene icoesferas de nivel 5 y la variante "celda" (ver más abajo).
- **Diferencia de silueta:** p50 de 0 px y p99 de 1 px. 1 px de la prueba equivale a unos 0,9 px del visor.
- **Cantidad de piezas:** en los 50 cuadros, la malla muestra las mismas piezas que el raymarch. Ninguna unión ni corte se adelanta o se atrasa.
- **Grietas:** 2 px en total en los 50 cuadros. **Membranas:** 0 px.
- **Color dentro del cuerpo:** p99 de 4,6/255.
- **Cuellos finos:** la malla los sigue hasta 0,01 u de profundidad en el eje. Lo único que pierde L5, y solo en un cuadro, es el hilo de 1-2 px del instante exacto en que dos gotas se tocan al inhalar. L6 lo recupera. Ver `hoja_cuello_zoom.png`.

Hojas:
- `hoja_estados.png`: reposo, inhalar y exhalar (raymarch y malla) más una captura real del editor.
- `hoja_union_desprendimiento.png`: 5 secuencias con raymarch, malla y diferencia.
- `hoja_union_desprendimiento_propuesta_literal.png`: la misma comparación con el descarte por píxel.
- `hoja_cuello_zoom.png`: el cuello más fino de cada secuencia, a ×3.
- Números: `metrics.json`.

## ¿El sombreado se ve igual de rico? SÍ en el cuerpo y en los cuellos; el borde exterior queda más nítido (`hoja_sombreado.png`)
Porté el sombreado completo del material vivo. La cola del Custom_0 es:
- la normal por diferencias, con o = Rad·0,06;
- el giro por `GradPhase`;
- la luz que se balancea, 0,7·sin(0,375·GPh);
- el campo de flujo con fuerza `FlowAmt + Motion`.

El grafo que sigue es `dot(n, L)·0,5+0,5` → lerp `ColorShadow`/`ColorLight` → × `Brightness` → emisivo, con opacidad = cobertura. **No hay fresnel, rim ni wrap.** Los valores son los reales de la instancia. La malla usa **ese mismo código** en el PS.

Resultados a 1200 px (1 px ≈ 1 px del visor):
- **Validación:** el raymarch offline, en el mismo instante que una captura real del editor, difiere en el cuerpo **p50 1,5 / p99 2,7 sobre 255**. El instante se ajustó por silueta (IoU 0,44 contra 0,12 al azar; Alma tapa parte).
- **Malla contra raymarch, en el cuerpo:** **p50 0,2-0,3 / p99 1,0-3,9 sobre 255**. Se midió en reposo, inhalar, exhalar, una unión y un desprendimiento con `Motion` 0,95. Los degradados, la luz que barre y las manchas del flujo son indistinguibles en los recortes ×2.
- **Borde: p50 2-5 / p99 58-80, y es la diferencia real.** El raymarch tiene una **franja suave de unos 2 px hacia afuera** (`EdgeAA` 1,5: unos 2,05 px parciales por px de silueta, un halo leve). La malla con MSAA queda en unos 0,7 px: **más nítida, sin halo**.
- **Translucidez:** no hay nada más que reproducir. El cuerpo del raymarch es opaco (cobertura 1); la translucidez solo existe en esa franja.
- **Contornos internos:** donde un lóbulo tapa a otro, la malla queda **mejor**. El raymarch los dibuja binarios y se ve la escalera en los ×2 de la unión y del exhalar.
- **Si Beltrán quiere conservar la franja suave**, hay una opción todavía sin probar: material Masked con *alpha to coverage* y alfa por |n·v|, que suaviza 1-2 px sin perder la profundidad. Se decide en el visor.

Las imágenes a 1200 px quedan en `sombreado_1200_*.png`: el par raymarch | malla de cada fila. Código: `tools/metaball_opt/mb_shading.py`, `run_shading.py` y `fit_editor_time.py`.

## Cómo se ve (valores leídos de `Entering_Blob` y su MID en Test_Breath)
Perillas de la instancia:
- 6 gotas, `BlobRadius` 13,58 y `SizeVariation` 0,45, lo que da radios de 7,5 a 19,7 u (1 u = 2,2 cm).
- `Smoothness` 9, `Spread` 19,46 y `Curl` 19,37 a 0,42 rad/s.
- `Brightness` 1,12.
- `ColorLight` (0,92, 0,89, 1) y `ColorShadow` (0,05, 0,06, 0,29), con la luz fija (0,42, −0,57, 0,71).
- En la instancia, `FlowAmt` vale 0: las manchas del campo de flujo solo aparecen con `Motion`, que va de 0,25 a 0,95.

Los tres estados:
- **Reposo (On 0):** manda el reloj `Attract = lerp(0,05, 0,92, sin(0,18·T))`. Como `sin` llega a −1, el lerp extrapola, y en un ciclo de unos 35 s el factor de apertura `1−Attract` va de **×0,08** (una masa grumosa) a **×1,82** (gotas abiertas). Encima, cada gota recorre su propia curva del curl, con período de unos 15 s y una amplitud del tamaño del spread. Resultado: gotas mate, claras arriba a la izquierda y azul profundo abajo a la derecha, que se rozan, se funden y se sueltan todo el tiempo. Hubo 149 cambios de topología en 120 s, no todos visibles de frente.
- **Inhalar (On 1, Signed +1):** el spread queda ×0,15, el curl ×0,3 y el radio ×1. Es una sola masa ovalada que se deforma despacio como una ameba, con lóbulos apenas marcados.
- **Exhalar (On 1, Signed −1):** el spread queda ×1,6, el curl ×1,5 y el radio ×0,85. Son 6 gotas sueltas que flotan. El curl grande las sigue acercando, así que se pegan y se sueltan de a pares: 112 eventos en 120 s.
- **Transiciones (rampa de unos 4 s):** al inhalar, las gotas convergen y se funden una por una. Al exhalar, la masa se estira y va soltando gotas por cuellos que se afinan y cortan en unos 0,3 s.

## Qué lo hace rico
- **El smooth-min es ancho.** `Smoothness` 9 vale unos 2/3 del radio. El puente aparece **antes** de que las esferas se toquen y nace ya grueso y redondo, así que no se ven bolas pegadas.
- **Los tamaños son desiguales** (×0,55 a ×1,45) y cada gota tiene su propio desfase del curl: no hay simetría ni ritmo mecánico.
- **La luz es fija y el material es mate:** cada lóbulo repite el mismo degradado claro a azul, y eso da lectura de volumen y de pliegue en las uniones.
- **El corte es rápido:** el cuello se adelgaza y se corta en pocos cuadros, como una gota de agua. Al exhalar es más rápido que al unirse.

Todo eso es **propiedad del campo**, no del raymarch. La malla usa el mismo campo con el mismo código, así que hereda todo. El sombreado (GradPhase, el balanceo de la luz, el campo de flujo) también depende de la normal y de la posición local, y se copia tal cual al PS.

## El formato, y las dos correcciones a la propuesta
- **Vértice (VS):** trazado desde el centro de su gota hacia afuera, avanzando `s += −F`, seguido de 2 pasos de Newton con paso acotado.
  - El trazado es seguro porque el gradiente del smooth-min secuencial es una combinación convexa de vectores unitarios: |∇F| ≤ 1 y nunca cruza la superficie.
  - Con 10 iteraciones, los vértices de la superficie propia quedan a menos de 0,17 u de la isosuperficie (máximo medido).
  - **Corrección 1:** sin acotar el paso, Newton saltaba a la gota vecina en los rayos rasantes.
- **Normal:** analítica, ∇F en el píxel, con el mismo bucle.
- **Corrección 2 (variante "celda", la recomendada):** en vez de descartar píxeles en el PS (la propuesta literal), el VS recorta el vértice a la frontera de su celda.
  - La celda de la gota j es la región donde j es la más cercana.
  - El tramo que no es de la gota queda **dentro** del cuerpo y lo tapa el z-buffer. La gota vecina dibuja su lado.
  - Sin `clip`/`discard` se conserva el early-Z en Adreno.
  - La propuesta literal (descarte por píxel) **también funciona**: 1 px de grieta en L5. Pero en L4 dejó 35 px de membrana, y el discard en Adreno cuesta el early-Z.
- **"No estrellado":**
  - Reposo: 1 punto de superficie en 742.000.
  - Inhalar y exhalar sostenidos: 0.
  - Transiciones: 8 en 100.000 (5 de 80 cuadros).
  - Esos casos ya quedan dentro de las grietas medidas, que son despreciables.

### Resolución de la malla (50 cuadros de evento)
| Nivel | Vértices por gota (×6) | Silueta p99 (peor) | Grietas (total / mayor) |
|---|---|---|---|
| L3 | 642 | 3,6 px | 572 / 36 px ✗ |
| L4 | 2.562 | 1 px | 28 / 4 px |
| **L5** | **10.242** | **1 px** | **2 / 1 px** |
| L6 | 40.962 | 0 px | 1 / 1 px |

**L5 es el punto justo. L4 es aceptable si hace falta ahorrar.**

## Costo estimado en Quest 3 (sin medir; hay que confirmarlo con `quest_entering_perf.ps1`)
- **VS:** cada evaluación del campo cuesta unas 100 instrucciones (6 gotas), y un vértice suma unas 1.500-2.300 (12 iteraciones de trazado, 2 de Newton y la celda).
  - L5: 61.000 vértices × 2 vistas × ~1,5 (pasada de binning) ≈ 185.000 invocaciones, unos **0,35-0,55 ms**.
  - L4: unos **0,1-0,15 ms**.
- **PS:** unas 210 instrucciones por píxel (∇F más el sombreado actual). Sobre unos 100.000 px por ojo, con un overdraw de 1,5, da unos **0,1 ms**.
- **Total: unos 0,25 ms (L4) a 0,65 ms (L5), contra los 7,09 ms medidos del raymarch: entre 10 y 25 veces menos.** Es del mismo orden que Alma Lab (unos 0,5 ms).
- El raymarch cuesta tanto porque paga por cada píxel del proxy, una esfera de 2,45 m de radio a 3,8 m que cubre buena parte del ojo. La malla paga solo por los vértices y los píxeles de las gotas.

## Riesgos
1. **El orden con el pacer cambia.** Hoy el blob es translúcido con `TranslucencySortPriority` 10 para verse **por delante** del pacer aunque el pacer esté más cerca. Opaco, el pacer translúcido que quede delante se pinta encima. Hay que revisar la composición o el pacer.
2. **El VS por vista y por binning:** el costo de L5 es estimado. Si se pasa, se baja a L4 o a 10 iteraciones (las dos medidas bien).
3. **Bounds:** el WPO mueve los vértices hasta unas 110 u. Hay que agrandar `BoundsScale`; si no, se recorta por frustum.
4. **Borde:** con MSAA el borde sale de la geometría, y queda **mejor** que el `EdgeAA` actual, incluidos los contornos internos de un lóbulo sobre otro, que hoy son binarios. Pero se ve distinto. `EdgeAA` deja de existir.
5. **Validación:** la reproducción offline se comparó contra el editor solo a ojo (`hoja_estados.png`; Alma tapa parte de la captura). La forma es el mismo código, verificado idéntico al Custom vivo. La prueba que falta es la del visor.
6. Dato de paso, que también pasa hoy: `Time` envuelve cada 600 s. En ese instante las gotas saltan de lugar una vez. En la Obra solo importa si Breath corre después del minuto 10 del nivel.

## Plan si se aprueba
1. **Malla:** generar un solo static mesh con 6 icoesferas L5 (y una variante L4), con el índice de la gota en UV1.
2. **Material** `M_BreathBlobMesh_SC`, opaco, Unlit y full precision, en SC_Breath:
   - **WPO:** un Custom con `MB_ProjectVertex`, traducido directo de `tools/metaball_opt/MB_BlobMesh.hlsl`.
   - **Centros:** los 6 float4 salen del mismo bucle y de los mismos Custom de respiración que hoy.
   - **Emisivo:** `MB_Normal` más el sombreado actual, copiado del Custom_0.
3. **`BP_BreathBlob_SC`:** un componente nuevo con un interruptor raymarch/malla, con los mismos parámetros del MID. Así `BlobMorph`, `ApplyFlow` y la entrada y salida siguen igual, y el raymarch queda de respaldo. El tracker se actualiza.
4. **Comparación en el editor**, lado a lado con capturas, y después la medición en Quest. Al visor solo cuando Beltrán lo pida.

Código: `tools/metaball_opt/` (`mb_field.py` el campo, `mb_raymarch.py` el port del raymarch, `mb_mesh.py` la malla, `run_analysis.py` las hojas y métricas, `MB_BlobMesh.hlsl` el borrador para Unreal). Correr con `python tools/metaball_opt/run_analysis.py` (unos 6 min).

## Construido en Unreal (2026-11-23): `Test_MetaballMesh`
Todo está en `/Game/SoulCharger/MetaballMesh/`. SC_Breath y MPC_Breath no se tocaron.
- **Malla:** `SM_BreathBlobMesh_SC`, 6 icoesferas L5 con 61.452 vértices, 1 draw call.
- **Materiales:** `M_BreathBlobMesh_SC` (opaco) y `M_BreathBlobMesh_A2C_SC` (alpha to coverage).
- **Blueprint:** `BP_BreathBlobMesh_SC`, copia del original que solo cambia el dibujo, más la perilla `BlobMaterial` para elegir el material.
- **Nivel:** `Test_MetaballMesh`, con el blob en la misma posición y con los mismos valores que en Test_Breath, el rig de respiración y un fondo lila.
- **Capturas** del editor con la respiración simulada: `hoja_unreal_malla.png` y `unreal_*.png`.
- **Instrucciones (fxc):** VS de 405 slots (1.000-1.500 dinámicas por vértice) y PS de 431. El costo estimado en el Quest es de unos 0,4-0,6 ms, todavía sin medir.
- **Detalle y cómo probarlo en VR Preview:** `.claude/skills/unreal-vr/blueprints/BP_BreathBlobMesh_SC.md`.

## Medido en el Quest (2026-11-23, A/B en el mismo APK, dos pasadas)
**La malla cuesta unos 4,1 ms de GPU (4,0 / 4,3) contra unos 7,0 ms del raymarch (7,1 / 6,9), a 72 fps con la GPU en nivel 2.**
- Es un 42 % menos (1,7× más barata), pero **no** los 0,4-0,6 ms que estimé: la estimación se quedó corta unas 8 veces.
- El raymarch dio lo mismo que la medición de septiembre (7,09 ms), así que el instrumento está validado.
- Las dos pasadas de la base difieren 0,06 ms.
- Tabla completa: `medicion_quest_mbperf.txt`.
- **Hipótesis del exceso, sin verificar:**
  - overdraw del PS de 431 instrucciones: TwoSided, 6 mallas superpuestas con paredes interiores;
  - el VS ejecutado 2 vistas × binning.
- **Las palancas siguientes** (normal analítica, una cara, L4) hay que medirlas una por una.

## Optimización sin cambiar el look (2026-11-23): medido en el Quest, una palanca por fase en el mismo APK
Costo = App (mediana) − ninguno. Dos pasadas a 72 fps, GPU en nivel 2. La base difiere 0,02 ms entre pasadas.

| Variante | Costo ms (pasada 1 / 2) | ¿Look igual? |
|---|---|---|
| Malla actual (dos caras, 12 pasos, L5) | 4,41 / 4,15 | — |
| **Optimizada = una cara + 10 pasos (L5)** | **2,85 / 3,21** | **sí:** 0 píxeles distintos offline en reposo, inhalar, exhalar, unión y cuello |
| Solo una cara | 3,20 / 3,27 | sí (0 px) |
| Solo 10 pasos | 3,93 / 3,95 | sí (0 px; diferencia máxima 0,4/255) |
| L4 (15.372 vértices, dos caras) | 1,58 / 1,48 | **no del todo:** grietas de hasta 4 px en algunos cuadros de cuello (offline: 28 px contra los 2 px de L5) |
| Diagnóstico: PS sin campo | 3,25 / 3,70 | no (solo diagnóstico) |
| Diagnóstico: VS sin trazado | 3,05 / 3,00 | no (solo diagnóstico) |
| Raymarch | 6,97 / 6,98 | — |

**Diagnóstico: el costo lo pone sobre todo la CANTIDAD de vértices y triángulos (61k × 2 vistas + binning), no el PS.**
- Sin cálculo de campo en el PS se ahorran solo 0,5-0,9 ms.
- Sin el trazado del VS se ahorran unos 1,2 ms.
- Con 4 veces menos vértices (L4) se ahorran 2,7 ms.
- Una cara ahorra 1 ms: es el PS de las caras traseras y las paredes interiores.

**Descartados por la regla de "look idéntico":**
- **Normal analítica**, en el PS o en el VS: el p99 en el cuerpo da 2-8/255 y los picos llegan a 50/255 en las uniones. La normal por diferencias (o = Rad·0,06) es la que da el look.
- **L4**, tal como está: tiene grietas en los cuellos.

**Queda en el nivel:** `Metaball_Mesh` = `M_BreathBlobMesh_Opt_SC` + `SM_BreathBlobMesh_Opt_SC` (giro corregido para una cara), unos 3,0 ms contra 7,0 del raymarch.
- La versión anterior sigue entera en `M_BreathBlobMesh_SC` + `SM_BreathBlobMesh_SC`.
- Las variantes de diagnóstico están en el nivel, ocultas (solo aparecen con `-MBPerf`).

**Siguiente palanca** (la más grande, sin probar): menos vértices **sin grietas**. Por ejemplo:
- una geodésica de frecuencia intermedia, de unos 5-6k vértices por gota;
- o la densidad repartida hacia los cuellos.

Hay que verificarla offline contra el criterio de grietas ≤ L5 antes de llevarla a Unreal.

## En el Entorno Elegante (2026-11-23, app `com.almadigital.entornoelegante`, dos pasadas)
- **Corre a 72 fps estables en todas las fases** (mínimo 72).
- **Con todo visible:** 10,6 ms de GPU (p95 11,1), GPU% 0,84. El sistema sube la GPU a nivel 4 (545-599 MHz); el resto de las fases corre en nivel 2-3.
- **Por capa,** restando fases y normalizando al reloj de 456 MHz (los ms crudos a distinto reloj no se pueden restar). Las dos pasadas difieren hasta ~1,3 ms:
  - terreno ≈ 4,5-5,8 ms;
  - metaball ≈ 1,9-3,2 ms;
  - motas ≈ 0,8-2,0 ms;
  - aliento ≈ 0 ms;
  - cielo + base de la app ≈ 3,2 ms.
- **Contra la etapa Breath original** (9,4 ms, de los cuales 7,1 eran el metaball raymarch, a 456 MHz):
  - el metaball bajó a ~3 ms;
  - el entorno nuevo pesa más que el valle (~6-7 ms entre terreno y motas);
  - en total, ~12,7 ms equivalentes a 456 MHz, que el visor resuelve subiendo el reloj (10,6 ms reales).
- Tabla: `medicion_quest_entorno_elegante.txt`. Capturas: `hoja_entorno_elegante_metaball.png`.

## Costuras (2026-11-23): la "línea sutil" en las uniones, diagnosticada y arreglada offline
- **Causa (medida contra la isosuperficie exacta):**
  - La diferencia se concentra EXACTAMENTE en la costura, donde cambia la gota dueña sin salto de profundidad. Ahí llega a p99 3,6-10,9/255; en el resto del cuerpo es ≤ 0,16.
  - Cerca del borde de su zona, cada malla tiene triángulos que unen un vértice de la superficie con uno recortado a la pared interior. La cuerda queda unos mm **dentro** del cuerpo y la normal por diferencias, evaluada ahí, sale distinta: una línea fina.
  - No es una grieta, ni z-fighting, ni nada por gota (el sombreado ya sale solo del campo global).
- **Arreglo (`M_BreathBlobMesh_Opt2_SC`, la misma malla Opt):**
  1. **VS:** cada malla pasa el borde de su zona `SeamOverlap` = 2 u (unos 4 cm) y queda tapada por la vecina. Costo ~0.
  2. **PS:** antes de sombrear, 2 pasos de Newton sobre el campo global **a lo largo del rayo de vista** (`SeamSteps` = 2) llevan el fragmento al punto exacto que vería el raymarch.
- **Resultado offline (costura contra la ideal, p99):** reposo 3,6 → 0,0 · unión 5,1 → 0,7 · cuello 10,9 → 0,4. **Fuera de la costura, Opt → Opt2 cambia p99 0,07-0,12/255.** Los máximos aislados están en los contornos de oclusión: son antialiasing de borde, existían antes y no cambian.
- **Costo:** el PS pasa de 431 a 558 instrucciones (fxc, con los 2 pasos dentro del bucle) y el VS queda igual (405). El PS completo pesaba ~0,6-0,9 ms, así que se estiman **+0,2-0,3 ms** (Opt ≈ 3,0 → Opt2 ≈ 3,2-3,3 ms). Con `SeamSteps` = 1, la mitad.
- **Recortes:** `costura_antes_despues_offline.png` (ideal / Opt / Opt2 / diferencias ×10) y `costura_diag_offline.png`.
- **Código:** `tools/metaball_opt/hlsl/BlobMeshVS_Opt2.hlsl`, `BlobMeshPS_Opt2.hlsl`, `build_opt2.py` (script de editor, listo), `diag_costura.py`, `diag_costura2.py` y `hoja_costura.py`.
