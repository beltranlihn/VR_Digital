# Panel de instrucciones: `PN_*` (APROBADO 2026-11-22)

**Pedido de Beltrán (2026-11-22):**
- Un panel de instrucciones en la línea de los objetos nuevos (sensor v4, paleta terrazas, mando v2), del tamaño y a la distancia del marco de Inner Canvas.
- En piezas, para que **aparezca y se forme desde el centro en 0 hasta su forma final**: no tanto transformer, y *"sin que se sienta que fue un stretch de escala"*.
- *"Propón la forma, curvaturas, si tiene marco y cómo es"*.
- Después: *"no es necesario que sea tan imponente el marco, puede ser algo sutil"*.
- Y: *"el fondo del panel será de un color blanco translúcido, sobre el cual pondremos instrucciones"*.

Estado: 🟢 **APROBADO** (*"Super"*, 2026-11-22): forma, curvatura, marco sutil, lámina blanca translúcida y armado desde el centro.
- `.blend` congelado: `PanelInstr/Panel_APROBADO.blend`; renders y video en `PanelInstr/renders/v1/`.
- Fuente: `scripts/gen_panel.py`, con copia en `tools/bp_fuentes/PanelInstr/`.
- 📦 **Paquete para importar** (2026-11-23, estudio V7, V7-008): `ParaImportar/PanelInstr/` (ver abajo).

## Medidas de partida (Inner Canvas, `BP_ICTutor_IC`)
- `Frame` 137 × 75 cm (`FrameW/H`), a `Dist` 150 cm del ojo, `Below` 2 cm.
- La paleta (`PalScale` 0,91) y el mando (`PedScale` 1,8) van ~7 cm por delante (`FrameX` 7).

## Concepto
- **Silueta**: superelipse n 3,5, de 137 × 75 cm. Esquinas orgánicas, no de televisor.
- **Curvatura**: horizontal, R 1,5 m centrado en el ojo. Todo queda a la misma distancia de lectura y los bordes vienen ~15 cm hacia el usuario. En vertical es recto.
- **Capas** (paleta B de la familia: blancos y divisiones oscuras):
  - **Losa**: una lámina de 1,5 cm, #E4E0D9, con el canto suave.
  - **Junta del estrato**: 3 mm, #4A4744, en el mismo plano del frente.
  - **Marco**: #F2F0EC. Frente de 8 mm, labio y un derrame (bisel) de 8,5 mm que baja 5,5 mm.
  - **Línea fina** (1,5 mm) al borde de la luz.
  - **Ventana**, 7 mm más honda que el frente.
- **Borde total: 3 cm.** La primera versión tenía 7 cm y una abertura honda; Beltrán la encontró "imponente".
- **Ventana (lámina)**: 🟢 **BLANCO TRANSLÚCIDO** (`PN_WIN=C`, la que va): blanco #F7F6F3, opacidad 0,62, unlit.
  - Las instrucciones van encima, en tinta oscura (#4A4744, el color de las divisiones). Avenir en la vista previa.
  - Es una sola capa translúcida grande, como el `M_ICPanel_IC` de Inner Canvas.
  - Las opciones que se descartaron siguen en el script: A (luz en degradé cobalto → lavanda) y B (pizarra mate).

## Armado (desde el centro, sin estirar)
- La ventana nace como una gota y crece como un disco hasta el alto de la ventana.
- Después se vuelve una **píldora**, cuyos extremos redondos **ruedan** hacia los costados sin deformarse.
- Al final, las esquinas se llenan hasta la superelipse.
- Los anillos de adentro van primero (`u^γ`, γ 1,8 → 1). Mientras crece hay un domo leve, que no se ve en la luz unlit.
- El marco nace como un hilo en el borde y se levanta con `back` 0,7. La losa crece detrás y toma espesor.
- Todo se curva al ensancharse, entre 0,45 y 1,2 s.
- Duración 1,6 s; el desarmado es al revés, en 1,2 s.
- **Topología fija**: contorno de 512 muestras por longitud de arco; perfil barrido hacia afuera a distancia constante; ventana y espalda con anillos polares. Para Unreal, la misma malla con morph targets (como el relieve de la paleta).

## Construcción (`VR_Test/Saved/ClaudeScripts/PanelInstr/scripts/gen_panel.py`, headless)
- Uso: `blender --background --factory-startup --python gen_panel.py -- <dir> <muestras> <vistas>`.
  - Variables de entorno: `PN_RES`, `PN_WIN=A|B`, `PN_ANIM=1` (cuadros del armado), `PN_TIMES=t1,t2,..` (tiempos sueltos).
- Vistas:
  1. usuario
  2. tres cuartos
  3. canto
  4. desde arriba
  5. sin luz
  6. perfil de canto
  7. contexto (paleta y mando aprobados 7 cm delante, título y dos rótulos con línea y punto, en Avenir)
  8. contexto de cerca
- 🔴 Un texto plano sobre un panel cóncavo hacia el ojo se va **detrás** de la ventana (la tangente queda más lejos que el círculo). El texto se convierte en malla y se curva con la misma función del panel.
- Malla de render: ~98k tris. NO es la de Quest.

## 📦 Paquete para Unreal (2026-11-23, estudio V7, V7-008): `ParaImportar/PanelInstr/`
- **Fuente**: `VR_Test/Saved/ClaudeScripts/ObraV7/blender/panel/scripts/export_panel.py`.
  - Lee `gen_panel.py` hasta "materiales y escena" y lo ejecuta con el muestreo bajo, con parches de texto de los `linspace` de cada tramo del perfil (si un parche no encuentra su línea, aborta).
  - Así el contorno, los perfiles, `pose_params`, `build_positions` y `bend` son los aprobados, sin copia.
  - `Panel_APROBADO.blend` no se toca: md5 igual antes y después (`ObraV7/blender/panel/aprobado_md5_antes.txt`).
- **Muestreo**: contorno 512 → 128 · anillos de la ventana 36 → 8 · anillos de la espalda 14 → 8 · perfil del marco 27 → 15 · perfil de la losa 22 → 14. Las filas que son un punto (centro de la ventana y de la espalda) van con un solo vértice.
- **Una malla, 2 slots** (`M_PanelInstr_SC` cuerpo · `M_PanelInstrLamina_SC` lámina). UV0 de la lámina = el rectángulo de la ventana armada sin curvar (0..1) para la textura del texto. UV2.x = zona (0 marco · 1 junta · 3 losa).
- **Armado** = 22 morphs (cuadros clave de 0 a 1,48 s), manejados por propiedades del esqueleto, como el contenedor v2. Mezcla lineal; error máximo 4,6 mm.
  - `A_PanelInstr_Armado_SC` 1,6 s · `A_PanelInstr_Desarmado_SC` 1,2 s. Un hueso `root`.
- 10.496 tris. Caja armada 132,6 × 16,6 × 75,0 cm, igual exportada y reimportada. Origen = centro de la ventana; el ojo queda a 150 cm en +Y de Unreal y 2 cm arriba.
- **Verificación**: `verify_panel.py -- <ParaImportar/PanelInstr> <preview> <uv_test.png>` (≈85 s): reimporta, reproduce las tomas importadas, fotos, una cara y textura de prueba en UV0.
- 🔴 **Trampas pagadas:**
  - **A través de la lámina se ve la cara de ATRÁS de la losa** (la espalda cierra el panel y mira hacia atrás). Cycles pinta las dos caras, así que en el render aprobado se veía blanco. En Unreal, con un material de una cara, la lámina queda gris sobre el fondo. → `M_PanelInstr_SC` **Two Sided**.
  - **Con malla baja, la espalda asomaba por delante de la ventana a mitad del armado** (en la alta corre a 0,5 mm; con anillos largos, la cuerda de la curva cruza). → 4 mm más atrás mientras `sd` < 1. En reposo queda igual.
