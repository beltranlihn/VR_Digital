# Arbusto de Attracting — prototipo offline (2026-11-23)

Estudio de un arbusto surreal de láminas que **crece** cuando pasa el cometa de una nota del hang y después
**sigue vivo**. Referencias de Beltrán: el Bloom de Windows 11 (Six N. Five), un video de su crecimiento
(`curls_hero_05_anim_19_light2.mp4`) y una hoja del modelo 3D (bola azul de láminas finas apiladas).
Nada de esto está en Unreal todavía.

## Qué se descartó y por qué
| Archivo | Idea | Resultado |
|---|---|---|
| `arb_model.py` | rosetas de pétalos | se lee como una rosa: figurativo, geométrico |
| `arb_curl.py` | pilas de láminas enrolladas | tubos rígidos |
| `arb_ruffle.py` | discos rizados (campo de alturas) | varios paquetes se cruzan; uno solo parece una maqueta de terrazas |
| `arb_peony.py` | casquetes anidados sobre una esfera | masa sin capas |

Lección: una lámina descrita como "altura" sobre un plano o una esfera no puede doblarse sobre sí misma, y esos
dobleces son lo que hace orgánica a la referencia.

## Lo que funciona: deformación por FLUJO (`arb_flow.py`)
- Se parte de un **capullo cerrado** de 12 casquetes lisos anidados (`build_bud`) y se lo arrastra por un
  **flujo suave**: el rotacional de una suma de senos (curl, sin divergencia) más una apertura radial suave desde
  el centro (`velocity_bud`).
- El flujo de un campo suave es biyectivo: **nada se cruza nunca**, aunque los pliegues vuelvan sobre sí mismos.
- **Crecer = cuánto tiempo fluyó** (`flow_bud`, con arranque rápido y asentamiento largo). Las capas de afuera
  van un poco atrasadas (`lag`): arrastre natural.
- **Vida** = el campo deriva muy despacio (`drift`).
- **Refinado adaptativo** (`arb_refine.py`): se corta en el capullo cada arista que termina larga en el arbusto
  abierto, hasta que ninguna supere 3,5 cm. Evita las astillas sin inflar la malla donde no hace falta.

## ✅ Lo que funcionó de verdad: simulación de TELA en Blender (`blender/flor_tela.py`)
La forma por fórmula o por flujo nunca llegó a la referencia. La simulación sí: es una flor de discos de tela
anidados en espiral, cada disco de 2 láminas, fijos en su centro, que nace de un capullo cerrado. El borde de cada
disco crece más que el centro (encogimiento negativo, animado), así que se pandea en U grandes y lisas, y la
autocolisión impide que las láminas se crucen. **La animación del crecimiento es la propia simulación.**
```
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender/flor_tela.py -- out/tela/flor14L2.npz n=14 layers=2 lay_gap=0.005 r_core=0.10 r_out=0.26 cap0=50 cap1=78 NR=18 NT=64 bend=320 grow=2.0 quality=10 pin_rho=0.25 frames=140 grow_frames=105
SMOOTH=10 python render_tela.py views out/tela/flor14L2.npz out/tela/flor14L2_vistas.png blue
```
- Corre en segundo plano (`-b --factory-startup`): no toca la sesión de Blender abierta ni guarda nada.
- 32k vértices, ~25 min de simulación. `render_tela.py` suaviza cada cuadro (Taubin) para sacar las arrugas finas.
- Trampas de la API de tela (peso del encogimiento al revés, centro degenerado): skill blender-3d, `gotchas.md`.
- Descartado: `flor_petalos.py` (pétalos anclados por la base: salió papel arrugado).

## De la simulación al campo (laboratorio WebGPU `web/arbusto-lab`, servidor `arbusto-lab` puerto 8772)
1. `export_web.py <sim.npz> <nombre> <discos capas NR NT>`: 3 LOD de crecimiento (VAT de 32 cuadros clave **espaciados
   por apertura visual**, no por tiempo de simulación) + oclusión y distancia al borde por vértice.
2. `NAME=<nombre> bash bake_form.sh`: Blender en segundo plano (`blender/bake_low.py`). Mallas reducidas **cercana**
   (decimación 0,2, ~8–14k tris, mapas 1024), **media** (0,05, ~2–3,5k, 512) y **lejana** (0,013, ~500–900, 256).
   Hornea normales en espacio de objeto y (oclusión, borde) desde la malla alta.
   - UV `uv=grid`: cada lámina de la simulación (grilla polar) se despliega como un disco en su casilla, una isla sin
     costuras. Con Smart UV la malla se partía en islas y duplicaba casi la mitad de los vértices.
   - Campo de 150 (3 formas, ~90 visibles): 134–155k vértices y 200–237k tris por ojo, el nivel de Breath medido en el Quest.
   - 🔴 Las imágenes se vuelcan como `pixels` a .npy y el PNG se arma fuera de Blender: `image.save()` no guarda una
     imagen generada con ruta relativa, y `save_render` aplica AgX.
3. En el campo: **mientras crece**, VAT; **ya crecido**, la malla horneada cercana o lejana (estática + ondulación del material).
   - Crecimiento: de 0 (emerge de la arena) con frenado hasta detenerse (ease-out); la ondulación entra durante el frenado.
   - Sombreado: el modelo mate de Alma (`web/alma-lab/matte.js`, valores de TestAlma), sin especular.
- Formas: `flor_chica` (9 pétalos), `flor14` (14) y `flor_grande` (16, algo alargados). Pesos en `FORMS_WANTED` (main.js).

## Sombreado (`arb_light.py`, `arb_render3.py`)
Mate, dos caras, sin especular: luz del cielo × oclusión ambiental real (36 direcciones, por cada cara) + sol con
sombra real (mapa de profundidad) + un terciopelo muy leve en los bordes. Normales de la superficie ya deformada.

## Cómo pasaría a Unreal (sin construir)
- Hornear el crecimiento en una **VAT** (posición + normal + oclusión por cuadro), 1 por variante (semilla).
- La vida: un desplazamiento pequeño en el vertex shader.
- Por instancia, solo la hora de nacimiento.
- Mallas de prueba: 40–140 mil vértices por arbusto (demasiado para un campo): hace falta LOD.

## Uso
```
python run_seeds.py out/semillas_azul.png blue 0 1 2 3        # hoja de semillas
python run_video.py <seed> <blue|peach> out/vid_<seed> <part> <nparts>   # cuadros del video, en paralelo
```
