# Alma Lab: laboratorio WebGPU de Alma

Visualizador para decidir cómo se ve, cómo habla, cómo aparece, cómo se va y cómo viaja Alma, antes de llevarlo a Unreal.
Todo lo que corre acá está escrito para poder rehacerse en un material de Quest 3: sumas de senos en el vertex shader,
sin texturas, sin el nodo `Noise`, sin luces de escena y sin translúcidos en el cuerpo.

## Cómo abrirlo
- En Claude Code: `preview_start` con **`alma-lab`** (`.claude/launch.json`) y abrir `http://localhost:8769/web/alma-lab/`.
- A mano, desde la raíz del repo: `python .claude/serve_nocache.py 8769 .` y abrir esa misma URL en **Chrome o Edge** (hace falta WebGPU).
- El servidor sirve la raíz del repo porque las voces y los efectos se leen de `Recursos/Audio/` (no se copian).
- Si se agregan audios: `python tools/alma_lab/build_manifest.py` regenera `audio-manifest.json`.

## Qué hay
| Propuesta | Idea | Qué hace la voz |
|---|---|---|
| **Current** | `M_Alma` + `BP_Alma_SC` tal cual (fórmulas leídas del material el 2026-11-21) | deformación × (1 + `VOReactWobble`·s), brillo, tinte cálido, tamaño |
| **A · Membrane** | habla con la piel | cada sílaba manda un anillo por la superficie desde la cara que te mira; esa cara se hincha; las sibilantes la hacen temblar; la voz la aclara por dentro |
| **B · Chorus** | la voz tiene colores | graves = volumen, medios = lóbulos grandes que giran, agudos = grano fino; las sombras toman el color de la voz (azul, lila, aguamarina) |
| **C · Contour** | el anillo de voz de los agentes de IA, en 3D | la cara hacia ti queda calma; los últimos ~2 s de la onda recorren el contorno; anillo de aire de color detrás |

Además, para todas:
- **Entradas**: Bloom, Drop, Gather, Unfold, Current (escala lineal del BP).
- **Salidas**: Exhale, Implode, Scatter, Rise, Current.
- **Viajes**: Glide, Arc, Fold, Current (EaseInOut). Se estira con la velocidad (volumen constante), la parte de atrás se queda (gota) y tiembla al frenar.
- **Signo de voz (su cara)**: tres puntos, líneas finas (tres ondas con las puntas afinadas), cinco barras o un anillo, al centro de la cara que te mira. Puede ir **sobre la piel** (sigue cada bulto), **dentro de ella** (bajo la piel, con paralaje: en VR cada ojo lo ve desde su lugar y se lee adentro) o **flotando al frente**. Hablando sigue 5 bandas de la voz; pensando hace la ola de los tres puntos o el arco que gira; escuchando respira; en silencio queda tenue. Por defecto: A puntos en la piel, B líneas en la piel, C líneas adentro.
- **Signos 3D** (v3): **Moons** = tres esferitas mate; quietas orbitan sobre ella, hablando vienen al frente y saltan con graves/medios/agudos, pensando giran a su alrededor (pasan por detrás), escuchando esperan cerca. **Orbits** = tres anillos finos 3D a su alrededor; la voz corre por ellos como una onda, pensando giran como un giroscopio, escuchando se cierran. **Raised in her skin** = cualquier signo 2D como relieve real de la piel (la luz lo sombrea; usa la malla nivel 6).
- **Partículas** (v3): Breath, **Voice shells** (cada sílaba suelta una cáscara de partículas hacia ti), **Orbit swarm** (tres anillos de partículas; pensando se vuelven un remolino), **Flow** (hilos que la rodean). Look: puntos suaves, **perlas mate 3D** (esferas iluminadas como ella, opacas con alpha-to-coverage) o **estelas**.
- **Estados de agente** (como en LiveKit Agents UI): Idle, Listening (se inclina hacia ti y se calma), Thinking (más rápida, pulso interno). Speaking es automático cuando suena una voz.
- **Compare 4**: las cuatro a la vez, con la misma voz y la misma animación.
- Cada estilo tiene su sonido (`Sound and motion`), con volumen y retardo; se puede cambiar por cualquier efecto, voz o archivo propio (botón o arrastrando el archivo al escenario).
- `Save`: presets por propuesta, exportar o importar todo, captura PNG y los valores para Unreal (nombres de parámetro y colores **lineales**).

Teclas: Espacio habla · A aparece · D desaparece · M viaja al siguiente punto · 1-4 propuesta · C compara.

## Por qué la Alma actual se ve como se ve
Leído del grafo de `M_Alma` (165 nodos):
- **Unlit + Translucent**: núcleo con `OpacityCore` 0,2 (Obra) → se ve el fondo y el aura a través; los colores se mezclan.
- **El Fresnel usa la normal SIN deformar**: el WPO mueve los vértices pero no las normales, así que el sombreado no muestra los bultos; la deformación solo se lee en el borde.
- `Brightness` 1,5 sobre colores cercanos a 1 → recorta a blanco en móvil (sin HDR).
- El aura (`BP_AlmaAura_SC`, 900 motas translúcidas) suma otra capa de transparencias encima.

## Paso a Unreal (cuando se elija una)
1. **Material nuevo, `Opaque` + `Unlit`**, una cara. El color se calcula en el material con un `LightDir` (Vector Parameter): rampa de tres colores (`ColShadow` → `ColMid` → `ColLight`) con luz envuelta (`LightWrap`), banda de terminador, cavidades, relleno cielo/suelo y borde. Sin luces de escena: igual que se ve acá.
2. **WPO** = `shapeAt()` de `shaders.js` en un Custom node (o nodos): 6 ondas planas (`waves6`) + warp de 3 senos. Costo: unos 25 senos por evaluación.
3. **Normales**: evaluar `shapeAt` en dos puntos vecinos (tangentes), producto cruz → `VertexInterpolator` → `Normal` (con *Tangent Space Normal* apagado). Son 3 evaluaciones por vértice; con la icoesfera nivel 5 (10k vértices) es barato en Quest.
4. **Malla**: `SM_AlmaSphere` es nivel 4 (2,6k vértices). A y C necesitan nivel 5 para que los anillos y el contorno se vean suaves.
5. **Audio → material**: `env` = el envelope follower del `AudioComponent` que ya usa `BP_Alma_SC` (curva `1-e^(-g·√x)`). Las bandas y las sílabas pueden salir del mismo follower o, mejor, **precalculadas por clip** con Audio Synesthesia (Loudness / ConstantQ NRT): las voces son fijas.
6. **Signo de voz**: `glyph()` de `shaders.js` es una fórmula cerrada (distancias a puntos, curvas y cápsulas) de 5 bandas + 3 pesos de estado → una Material Function en el pixel shader. "Flotando" = un plano con el mismo material, mirando al centro de la cabeza.
7. **Anillos (A)**: 8 ondas = 2 Vector Parameters por onda (edad, fuerza, origen) que el BP escribe al detectar una sílaba.
8. **Historia de la onda (C)**: 64 valores → una textura 64×1 (render target) que el BP actualiza.
9. 🔴 **En VR, lo que depende de la mirada (C, y la "cara que te mira" de A) se calcula contra el CENTRO de la cabeza**, pasado como parámetro, no contra la cámara de cada ojo: si no, cada ojo vería una forma distinta.
10. Entradas, salidas y viajes: cada curva es una función de `x = t/duración` (`anim.js`) → un Timeline o un Curve Float. La escala, el estiramiento (`stretch`), la gota (`lag`) y la excitación son parámetros del material.

## Archivos
- `index.html` · página y estilos · `main.js` · WebGPU, cámara, estado, interfaz · `shaders.js` · todo el WGSL
- `schema.js` · cada perilla con su valor por defecto y su nombre de Unreal · `audio.js` · voz, efectos, análisis · `anim.js` · entradas, salidas, viajes
- Efectos: `Recursos/Audio/Alma/SFX/` (generador `tools/alma_lab/gen_sfx_alma.py`).
