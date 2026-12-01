# Hall v9 "switch": listo para importar (Quest 3)

Beltrán lo cerró el 2026-11-22: *"Guarda este modelo listo para que luego el director lo pueda integrar"*. **Cómo y cuándo se integra lo decide Beltrán.**

**Sin Alma:** *"Alma sácala porque esa entrará desde Unreal"*. Se coloca sobre el centro del disco de la base (ver abajo).

**Afuera todo es negro.** Solo se ve la cápsula, con la puerta circular de vidrio esmerilado y el título. La puerta corre entera hacia la derecha y se esconde detrás del título.

**Adentro:**
- bóveda de yeso cálido con óculo grande y aro;
- 17 anillos de luz ámbar que se encienden en ola al entrar;
- filas de puntitos;
- un círculo en el piso;
- la base del plato (Ø 2,5 m) con su espiral.

Se genera con `Hall2/scripts/gen_hall2.py` corrido con `HL_EXPORT=1`, que llama a `export_hall2.py`. La forma de la base vive en `base_param.py`. La prueba de este paquete es `verify_hall2.py`. Copia de las fuentes en `tools/bp_fuentes/Hall2/` y tracker en `.claude/skills/blender-3d/assets/hall2.md`.

## Cómo está hecha la luz (leer primero)
- El proyecto es unlit y tiene `r.MobileHDR=False`: sin tonemapper, la pantalla muestra el color emisivo tal cual.
- Por eso cada pieza iluminada trae **una textura `_Luz` con su luz final horneada en Cycles** (difuso directo + indirecto + emisión).
- La textura **ya tiene aplicado el look del render**: AgX Medium High Contrast, exposición −0,35 y dither contra las bandas.
- **En Unreal: material Unlit, Emissive = la textura, y nada más.** No se multiplica por un albedo ni se le aplica tonemapper. Si se ve distinto que en `preview/`, primero revisar que la textura esté en sRGB y que MobileHDR siga apagado.
- La base lleva horneada su **luz rasante** (baja, desde atrás a la derecha, como la foto de Beltrán), y la base no recibe la luz cenital. Así se lee la espiral.

## Archivos
| Archivo | Triángulos | Tamaño (cm, X × Y × Z) | Material | Textura |
|---|---|---|---|---|
| `SM_Hall2_Boveda_SC.fbx`: muro, cove, bóveda, aro del óculo, paso de la puerta y su labio | 32.700 | 1600 × 1664 × 765 | `M_Hall2_Boveda_SC` | `T_Hall2_Boveda_Luz` (4096 × 1024) |
| `SM_Hall2_Piso_SC.fbx` | 4.480 | 1431 × 1431 × 1 | `M_Hall2_Piso_SC` | `T_Hall2_Piso_Luz` (2048) |
| `SM_Hall2_Base_SC.fbx`: la base, centrada en el Hall | 20.928 | 250 × 233 × 26 | `M_Hall2_Base_SC` | `T_Hall2_Base_Luz` (2048 × 1024) |
| `SM_Hall2_Capsula_SC.fbx`: fachada, labios y título | 11.982 | 1142 × 58 × 382 | `M_Hall2_Capsula_SC` | `T_Hall2_Capsula_Luz` (2048) |
| `SM_Hall2_Exterior_SC.fbx`: la cúpula negra | 6.551 | 1670 × 1661 × 803 | `M_Hall2_Negro_SC` | — (negro) |
| `SM_Hall2_Puerta_SC.fbx`: hoja de vidrio esmerilado, **origen en su centro** | 508 | 336 × 4 × 336 | `M_Hall2_Vidrio_SC` | — |
| `SM_Hall2_LineasLuz_SC.fbx`: 17 anillos de luz como cintas de 1 cm | 6.528 | 1599 × 1599 × 588 | `M_Hall2_LineaLuz_SC` | — (animable) |
| `SM_Hall2_Puntos_SC.fbx`: 261 pasantes del encofrado (discos de Ø 3,2 cm) | 1.566 | — | `M_Hall2_Punto_SC` | — |
| `SM_Hall2_CirculoPiso_SC.fbx`: círculo fino del piso, r 5,2 m | 512 | 1042 × 1042 × 0 | `M_Hall2_CirculoPiso_SC` | — |
| `SM_Hall2_Cielo_SC.fbx`: disco emisivo dentro del aro del óculo | 126 | 502 × 502 | `M_Hall2_Cielo_SC` | — |
| `SM_Hall2_Haz_SC.fbx`: cono del haz de luz | 256 | 485 × 485 × 710 | `M_Hall2_Haz_SC` | — |
| **Total** | **86.137** | | | |

También:
- `piezas.json`: cajas en cm de Unreal, el pivote y el recorrido de la puerta, la lista de anillos (radio y altura) y la fórmula de la ola.
- `Hall2_Quest.blend`: las mismas piezas en Blender, para revisar.
- `preview/`: la prueba. `verificacion_render_vs_paquete.jpg` pone lado a lado el render de Cycles y el paquete reimportado en un Blender limpio, con materiales solo emisivos y vista "Standard" (= unlit sin tonemapper).

## Importar en Unreal
Todo va como **Static Mesh**:
- Uniform Scale 1.
- Generate Lightmap UVs ✗ (es unlit).
- Normals: Import Normals.
- Combine Meshes ✗.

**Todas las piezas comparten el mismo origen: el centro del piso del Hall.** Se colocan juntas en (0, 0, 0) de un mismo actor. La excepción es la puerta (ver abajo).

**Orientación:** Blender (x, y, z) m → Unreal (x, −y, z) cm. **La entrada queda hacia +Y**: el usuario llega desde +Y (el render del acercamiento arranca a ~33 m) y entra hacia −Y.
- Control: la cápsula debe quedar entre Y = 812 y Y = 870 cm.
- Si queda en −Y, la conversión fue distinta: girar el actor 180° en Z.

**Texturas `T_Hall2_*_Luz`:**
- sRGB ✓.
- Compression Settings: Default. Si en el visor aparecen bloques o bandas en los degradados, subir la calidad de ASTC del proyecto o pasar esa textura a sin compresión (VectorDisplacementmap: 16 MB la de 4096 × 1024).
- Mip Maps ✓.
- **`T_Hall2_Boveda_Luz` y `T_Hall2_Base_Luz` en X: Wrap** (es el valor por defecto). Su u da la vuelta y la costura se cierra con el wrap. No ponerlas en Clamp.

## Materiales (todos Unlit, Opaque salvo el vidrio y el haz)
| Material | Qué lleva |
|---|---|
| `M_Hall2_Boveda_SC` · `_Piso_SC` · `_Base_SC` · `_Capsula_SC` | Emissive = TextureSample(su `T_Hall2_*_Luz`, UV0). Conviene un master `M_Hall2_Luz_SC` con la textura como parámetro y cuatro instancias. |
| `M_Hall2_Negro_SC` | Emissive 0. Sirve el `M_Hall_Exterior_SC` del Hall de hoy. |
| `M_Hall2_Vidrio_SC` | El vidrio esmerilado del Hall de hoy (`MI_Hall_Glass_SC`: translúcido unlit con DepthFade = lechosidad por distancia). En el render: color #F4F1EC, brillo cálido #FFE6C8 a 0,6. |
| `M_Hall2_LineaLuz_SC` | Emissive = lerp(#FFE2BE, #FFFFFF, saturate(Ola)). Two Sided ✓. Ver la ola abajo. |
| `M_Hall2_Punto_SC` | Emissive #6E5E4E. |
| `M_Hall2_CirculoPiso_SC` | Emissive #E2D2BE. |
| `M_Hall2_Cielo_SC` | Emissive #FFF6EA (casi blanco cálido). |
| `M_Hall2_Haz_SC` | El haz del Hall de hoy (`BP_LightShaft_SC` y su material), en color cálido #FFE8CC. El cono trae UV0 con u = ángulo y v = altura (0 abajo, 1 en el óculo). Two Sided ✓, aditivo. En `preview/` está aproximado con un translúcido parejo; el bueno es el del proyecto. |

## La puerta
- `SM_Hall2_Puerta_SC` trae el **origen en el centro de la hoja**. Va en **(0, 833, 195) cm** del actor (cerrada).
- **Se abre corriendo +X 370 cm** en **2 s** con curva smoothstep: se esconde dentro de la cápsula, detrás del título, "como la perilla del switch".
- Es la misma mecánica del Hall de hoy.

## La ola de luz de los anillos
- Cada anillo lleva su número en **UV1.x** (0 = el de abajo, a 0,52 m; 16 = el de arriba, junto al óculo, a 6,40 m). **UV1.y** = 0 a 1 de abajo hacia arriba.
- En el recorrido, al cruzar la puerta suben dos olas por los anillos:
  ```
  Ola = 6 · Σ exp(−((T − T0 − 0,09·anillo) / 0,22)²),  T0 ∈ {0 s, 2,4 s}   (T = segundos desde que se cruza la puerta)
  ```
  Cada anillo se enciende 0,09 s después del de abajo.
- Quietos quedan en #FFE2BE (Ola = 0). Como la pantalla no pasa de 1, la ola los lleva hacia blanco.
- **Cuándo y cómo se dispara la ola lo define Beltrán.** El parámetro `T0` del material lo pone el Blueprint del Hall.

## Alma y el usuario
- **Alma** va sobre el **centro del disco de la base**: (−1,9, 2,5) cm en planta. El disco está a ~19 cm del piso en su centro: es inclinado, más alto a la izquierda. Su altura la decide Beltrán; en el render de prueba estaba a 1,75 m.
- **El usuario**: las vistas de `preview/` están tomadas desde (0, 560, 130) cm, mirando a la base.

## Presupuesto
- 86.137 triángulos en total.
- 11 mallas, cada una con un solo material.
- 4 texturas: 4096 × 1024, 2048 × 1024 y dos de 2048.
- Todo unlit.
- Translúcidos: la puerta y el haz.
