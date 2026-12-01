# Contenedor de la proto ameba + HUD nuevo: listos para importar (Quest 3)

Beltrán, 2026-11-23: *"Guarda este modelo listo para que el director lo integre"*. **Cómo y cuándo se integra lo decide Beltrán.**

- **Sin esferas.** La ameba (`BP_ProtoSoul_SC`) y el dato de la etapa (contenedor izquierdo del HUD) entran desde Unreal.
- **El contenedor reemplaza al anillo de carga.** Es casi del tamaño de la ameba: ella se hunde en una cuna (la membrana) y la rodean 5 cargas en forma de **gota**, que nacen finas y terminan gruesas en sentido horario.
- **El HUD es una píldora** con un contenedor en cada extremo (derecha: la ameba con las cargas; izquierda: el dato de la etapa) y, al centro, la **ventana del EEG** lo más grande posible, con una lámina translúcida. El gráfico lo pone el widget.
- **Lenguaje "piedra en capas"**, el de la familia (sensor v4, paleta): cara y canto blancos, junta oscura fina e inclinada, espalda celeste pálido retirada.

**Fuentes** en `Contenedor/scripts/`:
- `gen_contenedor2.py`: la forma, en SDF.
- `anim_contenedor.py`: la vista previa de la aparición.
- `export_contenedor.py`: este paquete.
- `verify_contenedor.py`: la prueba.

Copia en `tools/bp_fuentes/Contenedor/`. Tracker: `.claude/skills/blender-3d/assets/contenedor-hud.md`.

## Archivos
| Archivo | Qué es |
|---|---|
| `SK_Contenedor_SC.fbx` | **El contenedor para animar.** Esqueleto `root` + `espalda` (interruptor, ver abajo), dos secciones: cuerpo (`M_Contenedor_SC`) y gotas (`M_ContenedorCarga_SC`). Trae los **morph targets** de la aparición y del peso, y las 3 animaciones. 13.640 triángulos. |
| `SK_HUD2_SC.fbx` | **El HUD para animar.** Esqueleto `root` + `canto` + `espalda` (interruptores). Tres secciones: cuerpo (`M_HUD2_SC`), gotas (`M_HUD2Carga_SC`, en el contenedor derecho) y lámina de la ventana (`M_HUD2Lamina_SC`). Morph targets y 3 animaciones. 20.538 triángulos. |
| `SM_Contenedor_Piezas_SC.fbx` · `SM_HUD2_Piezas_SC.fbx` | Lo mismo, armado y como mallas estáticas (para usarlo sin animación). Mismo origen. |
| `T_Contenedor_BC/_N.png` · `T_HUD2_BC/_N.png` | Color (sRGB, con las juntas y la espalda celeste pintadas) y normal map (**DirectX**) horneados desde el modelo alto. 2048. |
| `piezas.json` | Triángulos por pieza, tamaños y los tiempos de cada pieza en el armado. |
| `ContenedorHUD_Quest.blend` | Todo en Blender, para revisar. |
| `preview/` | La prueba: cada FBX reimportado en un Blender limpio, con un material que imita al de Unreal, reproduciendo las **animaciones importadas** (armado + peso). Videos `*_importado_armado_peso.mp4` y cuadros. |

## Ejes, tamaño y origen
- **La cara mira a +Z y X va a lo largo**, igual que el HUD de hoy (`BP_HUDArt_SC`). Unreal espeja la Y; se ve igual.
- **El HUD mide 25,6 × 6,8 × 3,1 cm locales**, el mismo largo que el HUD de hoy. Se escala con la misma perilla (`HudScale` 0,44).
- **El contenedor mide Ø 6,8 × 2,7 cm**, igual a los del HUD. Al desprenderse se cambia 1:1 y después se agranda al frente.
- Centros de los contenedores en el HUD: **(±9,39; 0; 0) cm**. El origen del contenedor suelto es su centro.

## Importar en Unreal
**`SK_*.fbx`** como Skeletal Mesh:
- Import Morph Targets ✓ · Import Animations ✓.
- Normals: Import Normals and Tangents. ⚠ Si durante el armado el sombreado se ve raro, es porque las normales no siguen a los morphs: reimportar con **Compute Normals** (la malla es toda lisa).
- Uniform Scale 1 · Create Physics Asset ✗.
- Renombrar las AnimSequence a `A_Contenedor_Armado_SC`, `A_Contenedor_Desarmado_SC`, `A_Contenedor_Peso_SC` (y lo mismo con `HUD2`).

**`SM_*_Piezas_SC.fbx`**: Static Mesh, con Generate Lightmap UVs ✗.

**Texturas:**
- `_BC`: sRGB ✓.
- `_N`: Normalmap, sin invertir (ya va en DirectX).

## Materiales
| Material | Qué lleva |
|---|---|
| `M_Contenedor_SC` · `M_HUD2_SC` (cuerpo) | El unlit del proyecto con el sombreado falso, igual que `M_Sensor4_SC`: BC + normal map. No tiene luz propia. |
| `M_ContenedorCarga_SC` · `M_HUD2Carga_SC` (gotas) | El contrato de UV (abajo). Pastel de la etapa donde no cargó; luz (emisivo) de la etapa donde sí. |
| `M_HUD2Lamina_SC` | Translúcido unlit, como `MI_HUD_Glass_SC` del HUD de hoy (opacidad ~0,3). El widget del EEG va encima. |

### Curvatura del HUD
- **La malla del HUD viene PLANA.** La curva se la pone el mismo doblez del HUD de hoy: `HUDBendVS` (WPO) con `MPC_HUD_SC.CurveR`.
- Con **`HudCurve` +56** (lo que tienen hoy `Test_Hall` y la demo) queda exactamente la curva de las fotos: los extremos hacia el usuario, ≈ ±13°. Así se conserva la perilla.
- Hay que sumar ese WPO al material del cuerpo, de las gotas y de la lámina del HUD. `PieceOffX` = 0, porque la píldora entera está centrada en su origen.
- Si se prefiere la curva fija en la malla, se regenera con `CT_BEND`.

### Gotas de carga: el contrato de UV (como el anillo)
```
etapa  = floor(U)            0..4
avance = frac(U)             0 cola (fina) → 1 cabeza (gruesa), en sentido HORARIO
lomo   = 1 − UV0.y           0 borde → 1 lomo (Unreal invierte la V del FBX)
color  = pastel[etapa] ; emisivo = luz[etapa] · (avance < Carga[etapa]) · Intensidad
```
| Etapa | Dónde (horario desde arriba) | Pastel | Luz |
|---|---|---|---|
| 0 Entering | arriba | #DCE8F8 | #4F8BFF |
| 1 Recognizing | derecha | #F4DADA | #FF5A5A |
| 2 Loving | abajo a la derecha | #E2DAF4 | #9257FF |
| 3 Attracting | abajo a la izquierda | #F7E6D6 | #FF9A3D |
| 4 Surrounding | izquierda | #D6F1E4 | #2FD98C |

- En las vistas previas: Intensidad 4 y Carga = (1, 1, 0,6, 0, 0).
- ⚠ El orden sigue el boceto de Beltrán (horario). El anillo viejo iba antihorario.

## Animaciones (60 fps)
| AnimSequence | Duración | Qué hace |
|---|---|---|
| `A_*_Armado_SC` | **1,6 s** | Aparece por piezas desde el centro, sin estirar nada (ver tiempos). El último cuadro es la pose armada. |
| `A_*_Desarmado_SC` | **1,2 s** | El armado al revés. |
| `A_*_Peso_SC` | **0,7 s** | La membrana **cede** como si llegara la ameba: 0 → 1,06 → 1 (un rebote). |

**Morph targets:**
- `<pieza>_<n>` y `gota<k>_<n>`: los cuadros clave de la aparición. Los manejan las animaciones; no tocarlos a mano.
- **`peso`** en el contenedor; **`peso_izq`** y **`peso_der`** en el HUD: 0 = membrana vacía, 1 = cede bajo la ameba (o el dato). Se pueden usar sueltos desde el BP (al llegar la ameba, o con su latido).

**La pose de reposo** (sin morphs) es el objeto **armado y vacío**.

**Huesos interruptor:** `espalda` (y `canto` en el HUD) están en **escala 0** hasta el cuadro en que su pieza empieza a crecer y pasan a 1. Es solo un encendido: el crecimiento lo hacen los morphs. Ya viene en las animaciones.

**Cómo está hecha la aparición:**
- Cada pieza tiene una serie de cuadros clave. Los vértices que todavía no "nacieron" se juntan sobre el frente de crecimiento: son caras de área 0 y no se ven.
- El frente avanza de un cuadro clave al siguiente con mezcla lineal.

**Tiempos del armado (s):**
| Contenedor | | HUD | |
|---|---|---|---|
| Membrana: gota → disco | 0,00–0,35 | Lámina: gota → disco → píldora que rueda hasta la ventana | 0,00–0,50 |
| Aro (cara + canto): hilo en el borde de la membrana que se expande y se levanta; después baja el canto | 0,15–0,80 | Marco: crece desde la ventana hacia el contorno y se levanta | 0,22–0,72 |
| Espalda: crece hacia atrás | 0,55–1,00 | Membranas: gota → disco | 0,45–0,80 |
| Gotas (de a una, en horario; cada una tarda 0,36) | 0,80–1,60 | Canto · Espalda | 0,55–0,95 · 0,65–1,05 |
| | | Gotas | 0,90–1,60 |

## El desprendimiento ("como el anillo"): propuesta, lo decide Beltrán
- El contenedor suelto y el del HUD tienen **la misma escala y la misma membrana**.
- Una manera de hacerlo:
  1. Cuando arranca la carga, el **contenedor suelto** aparece justo encima del contenedor derecho del HUD.
  2. El del HUD queda como **asiento vacío**: `peso_der` 0, gotas apagadas, sin la ameba.
  3. El suelto viaja al frente y se agranda, con la ameba adentro y `peso` 1.
  4. Ahí sube la luz de las gotas.
  5. Al volver hace el camino inverso. En el último instante se cambia por el del HUD: `peso_der` 1, la ameba en el HUD, las cargas iguales.
- Las cargas (`Carga[0..4]`) conviene leerlas de un mismo lugar (MPC o el BP del HUD), así las dos gotas muestran lo mismo.

## Presupuesto
- **Contenedor**: 13.640 triángulos (cuerpo ~9.800 + gotas ~3.800), 2 secciones opacas, 2 texturas de 2048.
- **HUD**: 20.538 triángulos (cuerpo ~15.800 + gotas ~3.800 + lámina ~900), 2 secciones opacas + 1 translúcida, 2 texturas de 2048.
- Las mallas altas de referencia (SDF) tienen de 140 a 480 mil triángulos por pieza y no se exportan.
