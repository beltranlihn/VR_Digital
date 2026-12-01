# E4 · Notas: qué cambió en `Test_EntornoElegante` y por qué (2026-11-22)

El encargo: el pedido de Beltrán sobre las fotos E2 ("arregla lo que estimes conveniente para que se vea bien") y la crítica
del coordinador (formas, contraste, separación de capas, línea de borde y banding). Sigue sin niebla (`AerialAmt` 0). No se hizo
APK ni commit.

## 1. Formas: composición "E" (malla nueva `SM_ElegE2_SC`)
La composición está en `tools/entorno_elegante/comps_e4.py`, que la registra en `boceto_modelo.COMPS`. La composición A de Fable
no se tocó.

| | A (E1-E3) | E (E4) |
|---|---|---|
| Altura de las oleadas en las capas medias (2-6) | 4-11,5° en 70-120° de ancho | 6-14° en 60-95° de ancho: más altura por ancho, con sesgo de hasta 0,4 |
| Barlovento (la cara que mira al asiento) | `mw` 1,6-2,4 (filo duro, caras de 72,7°) | `mw` ~1,0: cara suave que se curva hasta el filo |
| Sotavento | `ml` 0,6-2,0 | `ml` 1,0-1,5 (más tenso que el barlovento) |
| Valle (`f`) | 0,45-0,55 | 0,26-0,45: barlovento largo, por eso la pendiente baja |
| Espaciado de las capas 3-4 | pellizco `a` 0,45-0,5 | `a` 0,3 y `G4` 0,80: el héroe del centro tiene espacio para subir |
| Sol | az 40°, el 18° (contraluz desde el frente) | **az −135°, el 13°**: bajo y detrás a la derecha del asiento |

Por qué ese sol: con contraluz de frente, toda cara que mira al asiento queda en sombra y el frente se ve gris parejo (lo probé:
`E4a_*` en `VR_Test/Saved/ClaudeScripts/EntornoElegante/caps/`). Con el sol bajo detrás a la derecha, al frente las caras quedan
en luz cálida y cada cresta proyecta una sombra larga sobre el pie de la capa de atrás. Al darse vuelta, el sol queda de
contraluz con su resplandor.

**Malla**: 640 sectores × 169 anillos = **108.161 vértices / 215.680 triángulos** (antes 97.921 / 195.200). Tres cambios:
- **Sectores repartidos por curvatura** (`sectores_curv`). La densidad es ∝ √(curvatura de la silueta visible): el error de una
  cuerda es e″·paso²/8, así que se empareja. El paso va de 0,27° a 1,43°, sin saltos.
- **Barlovento más apretado arriba**: `WIND_EXP` 2,2 y 1-2 anillos más en las capas medias.
- **Filas vecinas de la cresta a 0,0025 r** (antes 0,0012 r). La línea de luz mide ~3,5 px en el Quest.

**Aserciones** (`python eleg_check.py E`): TODO OK (la última corrida fue sin `--controles`; los dos controles positivos fallan
como deben en la corrida anterior).

| Aserción | E1 (A) | E4 (E) |
|---|---|---|
| Silueta de las crestas, p99 | 0,034 px | **0,025 px** (máx 0,035) |
| Faceta del horizonte, p99 | 0,258 px | **0,041 px** (máx 0,063) |
| Giro de la poligonal | 1,64° | 1,68° |
| Pendiente máxima | **72,7°** ❌ | **57,7°** |
| Penumbra de Sun en lo visible | 0,40 (al límite) | **0,26** |
| Quiebres en azimut (Sun, Tuck, N, H) | 4 en Sun ❌ | **0** |
| Asiento (r < 5 m) | 17,4° | 17,4° |
| Movimiento | 0,12°/s | 0,16°/s (0,25°/s con `MorphSpeed` 1,5) |

**Correcciones de la herramienta**, para que la medida diga la verdad:
- El horizonte "del modelo" se muestreaba en una grilla radial que salta la arista del filo; ahora es además el de las crestas
  exactas.
- La faceta se mide sin el corrimiento parejo de ~0,2 px que dejan las filas R − ε. Ese corrimiento no dibuja polígonos.
- Solo cuentan las crestas que asoman.

**Cambios en el modelo**:
- El mínimo suave del valle ahora también escala con la distancia entre crestas (`SMIN_R` 0,12). Antes dejaba un pliegue de
  pocos grados en el fondo cuando dos crestas se cruzan.
- La sombra y el metido pasan por un filtro de horneado más largo a lo largo del anillo.
- La penumbra mínima es de 5 celdas.
- La autosombra cercana queda para N·L.

## 2. Contraste
- **Sol bajo** (13°) y **detrás a la derecha** (ver arriba).
- `Wrap` 0,35 → **0,12**, `ShadowAmt` 0,85 → **1,0**, `OccAmt` 0,7 → **0,8**, `TuckAmt` 0,85 → **1,0**, `DeepAmt` 0,9 → **1,0**,
  `Exposure` **1,05**.
- **P1 nueva** en `MI_ElegTerreno_SC` (las demás paletas la heredan salvo los colores propios). Luz clave cálida y limpia, sombra
  azul con color, nunca negra:

| | Antes | Ahora |
|---|---|---|
| `ColLit` | `#F4F6F6` | `#FBF6EC` |
| `ColMid` | `#D2DAE0` | `#E3DFD9` |
| `ColShadow` | `#A9B6C1` | `#8C9AAE` |
| `ColDeep` | `#7F8E9C` | `#4F6079` |
| `ColRim` | `#FFFFFF` | `#FFFDF8` |
| Cielo | — | cenit `#CFD9E2`, horizonte `#F3F2EE`, resplandor `#FFF3E2` |

- **Rango de luminancia del terreno al frente** (p2 / p50 / p98): E2 0,61 / 0,78 / 0,83 → **E4 0,46 / 0,67 / 0,89**.
  Las referencias van de 0,45-0,71 a 0,92-1,0.

## 3. Separación de capas (perspectiva tonal, no niebla)
- **Metido más ancho y más temprano**: `TUCK_C0` 3° → 4° y `TUCK_G0` 1,2° → 0,9°. La base de cada capa que asoma sobre otra se
  oscurece más.
- **Escalonado de valor por capa** en el píxel, con el pack `PCapas`: `DepthAmt` 0,55, capas 2,5 → 8,5, `DepthLift` 0,45.
  - Usa el índice de capa horneado (`LPS.z`), así que va por escalones: cada capa es un poco más clara y con menos contraste que
    la de adelante.
  - No depende de la distancia del píxel ni mezcla aire. Las perillas nuevas son `DepthAmt` y `DepthLift`, en `4-Color`.

## 4. Línea de borde punteada
- **Filas más anchas** (0,0025 r).
- En el píxel, la línea se **desvanece cuando mide menos de ~1,5 px**: `laa = saturate((0,5/fwidth(Line) − 0,8)/1,6)`. Ya no
  titila. Recorte: `caps/E4_filos_cerca_x2.png`.

## 5. Banding de las normales de 8 bits
- La **normal va ahora en UV5**: float, media precisión, en ejes de Unreal.
- El Custom nuevo `ElegNrm` la reconstruye (z = √(1 − x² − y²)) y un Transform local → mundo la pasa a `ElegPS`. Sirve también
  si se gira el actor.
- El tramado de 1,5 LSB sigue. Recorte ×2 de una cara grande: `caps/E4_banding_x2.png`, sin escalones visibles.

## 6. Costo (fxc SM5, cota estática de las dos ramas)
| Custom | E1 | E4 |
|---|---|---|
| `ElegWPO` (vértice) | 26 | 27 |
| `ElegVS` (vértice) | 68 | 69 |
| `ElegPS` (píxel) | 120 | **134** (+14: línea antialiasada y perspectiva tonal) |
| `ElegNrm` (píxel) | — | **7** |
| `ElegSkyPS` (píxel) | 52 | 52 |

Además:
- Una UV más interpolada (UV5).
- Vértices +10,5 % (108 mil, dentro del tope de 110 mil).
- Sin medir en el Quest.

## 7. Movimiento y reel
- El BP congela el reloj para grabar: `bFreezeTime` y `FrozenT` (en `9-Medicion`) empujan `PSwell2.y` y `PMov.z`.
  `View.GameTime` se reemplaza por `FrozenT`.
- **Quedan en false / 0**: la respiración corre sola.
- **Reel**: `docs/entorno-breath-elegante/reel/E4_reel_entorno_elegante.mp4`.
  - H.264, 1920×1080, 30 fps, 38 s, 1140 cuadros.
  - Recorrido: 0-4 s quieto al frente · 4-16 s giro a atrás · 16-21 s quieto · 21-33 s giro de vuelta · 33-38 s quieto.
  - El tiempo de la respiración es real: cuadro f → T0 + f/30.
  - Se grabó cuadro a cuadro con `CaptureViewport`.
  - El viewport mide 1070×862: se recortó al centro 16:9 y se escaló ×1,79 (Lanczos). Por eso el reel es algo más blando que
    1080p nativo.
- Los cuadros están en `VR_Test/Saved/ClaudeScripts/EntornoElegante/reel/` (936 MB, se pueden borrar).

## 8. Capturas (`docs/entorno-breath-elegante/caps/`)
- `E4_frente.png`, `E4_izquierda.png`, `E4_derecha.png`, `E4_atras.png` y `E4_hoja_4vistas.png`
- `E4_antes_despues_frente.png` (E2 contra E4)
- `E4_hoja_vs_referencias.png`
- `E4_silueta_cielo_x2.png`, `E4_filos_cerca_x2.png`, `E4_banding_x2.png`
- `E4_reel_contacto.png` (8 cuadros del reel)

## 9. Qué queda para mirar en el visor
- El contraste en el panel real: el viewport no es el Quest.
- Si `DepthAmt` 0,55 aplana demasiado el fondo.
- Si la mezcla de luz cálida al frente y contraluz detrás se siente coherente.
- La línea de luz a 3,5 px: en el Quest es más ancha que en el monitor.
- El costo con `PerfMode`: medirlo en el APK cuando Beltrán lo pida.
