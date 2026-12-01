---
name: brief-pico-experiencia-2026-11-11
description: Brief por notas de voz (11-11) de la nueva experiencia para Pico. Solo absorber; NO empezar a trabajar hasta que Beltrán confirme
metadata:
  node_type: memory
  type: project
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-12T16:10:03.272Z
---

**2026-11-11.** Beltrán manda notas de voz con datos e ideas de una experiencia nueva para Pico.
**Regla de la sesión:** solo absorber. No planificar ni tocar nada hasta que diga que inicie. Después se arma el plan y se desarrolla.

## Nota 1: lo que vio con la demo en el Pico 4 Enterprise
- El empaquetado funcionó, pero iba laggeado. Él cree que por los cuadros (90 Hz).
- El **menú y Draw funcionaron**. Al terminar Draw y recargar todo, la pantalla quedó en un **glitch de colores**: sonaba el audio del menú y la app quedó pegada.
- Reiniciando la app, **Heart funcionó**. Al terminar pasó lo mismo: no logró reiniciarse.
- **A Breath nunca logró entrar**: se quedaba en glitch de colores al cargarla.
- → Las tres fallas son en un **cambio de nivel**.
- El **forward vector** en Pico queda apuntando un poco más arriba que en Quest. Hay que ajustarlo.
- En Draw, la paleta y el motion controller están bien ubicados respecto de las manos, pero **un par de cm más abajo**.
- La **pelotita del pincel** (de donde sale el trazo) queda pegada al mando. En el APK de Quest estaba separada.

## Nota 2: qué es la experiencia
- **Evento corporativo.** Es la **experiencia de dibujo para 8 personas a la vez**: una simplificación y, a la vez, una reconstrucción, porque cambia el formato.
- **No es multiusuario.** Cada visor tiene su propio APK y su experiencia adentro; nadie ve a los demás.
- **Hay un build de Windows en un PC.** Los 8 visores le mandan el movimiento de las manos y el gatillo. El PC muestra **los dibujos de las 8 personas en tiempo real**, en pantalla dividida en 8, como un catálogo. Cada recuadro tiene una **cámara fija** que muestra el espacio completo del dibujo.
- **De pie, ya no sentada.** Hay un límite de **3 × 3 m** para caminar y explorar el dibujo.
- **La estética es la misma del nivel de dibujo** (Test_Draw / Draw de la demo).
- Para no reinventar: ya existe un espejo en Windows por OSC → [[robot-espejo-windows]] (BP_MirrorLink_SC).

## Nota 3: el recorrido, que se llama **"Inner Canva"**
1. Arranca directo en el nivel de dibujo ("el mar verde"). El título "Inner Canva" usa la estética de los títulos de etapa (en la Obra esta etapa era "Surrounding"). Abajo va el logo de Alma Digital (`Recursos/Marca e interfaz/Asset/1x/Logo Alma Digital.png`).
2. Dos botones: **English / Español**. Se elige apuntando, con la mecánica de siempre. Título y botones se van con animación.
3. **Teclado para el nombre**: aparece un campo de texto y se escribe apuntando. Solo letras, sin números ni caracteres especiales, más ESPACIO, BORRAR y OK.
4. Con OK, el teclado se va y empieza la experiencia. Un **HUD** aparece mientras la voz da la bienvenida y explica:
   - Al centro, donde antes iba la onda neuronal: **el nombre**.
   - A la derecha: **el timer**.
   - A la izquierda, en vez de la protoameba: un **círculo verde de tinta** que se achica a medida que se gasta.
5. La voz dice que hay un espacio para dibujar. En ese momento **se marca el límite 3 × 3** alrededor y pide **tomar el sensor con la mano hábil**. Al tomarlo aparece la paleta, y sigue la misma explicación de mecánica de Draw.
6. Se dibuja hasta que se acaba **el tiempo o la tinta**. Entonces el dibujo desaparece y **reaparece al centro, más grande, envolviendo al usuario y dando vueltas**. Después **se recarga el nivel**.
- **Orden:** primero el APK del Pico, después el build de Windows. Plan → guion → desarrollo, cuando Beltrán confirme.
- **Organización:** duplicar BPs, niveles y elementos en una carpeta **`InnerCanva`** dentro del mismo proyecto. Así no se desordena Soul Charger.
- **Piezas que ya existen para reusar:**
  - L_Demo_Menu bilingüe: tags `demo_en`/`demo_es`, `?Lang=es`.
  - `BP_DemoVoice_SC`: VO EN/ES + subtítulos.
  - `BP_DemoHudKit_SC`.
  - `BP_DemoFlow_SC`: tomar el sensor = mano hábil, timer, trazo de práctica.
  - El final de Draw con presentación.
  - Títulos de la Obra.
  - `BP_MirrorLink_SC`: el robot, por ahora con un solo visor.

## Nota 4 (respuestas) + ARRANQUE (Beltrán: "te doy permiso para iniciar"; agentes permitidos si hace falta)
- Referencia: la demo BDW. El nombre es **Inner Canvas** (con s).
- Duración: **3 min** desde que se empieza a dibujar.
- Voces: las propongo y las genero yo con ElevenLabs. ✅ Hechas el 11-11: 24 wav en `Content/InnerCanvas/Audio/VO`; textos en `tools/innercanvas/vo_ic.json`.
- Teclado en español con **Ñ**.
- PC:
  - Muestra el nombre, el tiempo y la tinta de cada visor.
  - **Sin imagen guardada.** Al terminar, el dibujo queda girando 360° hasta que ese visor arranca una sesión nueva.
- Visores: todos de la misma empresa. Router propio. La numeración del 1 al 8 se ordena después.
- Paredes del límite que se encienden al acercarse: aprobado.
- Cuidado con el editor: no compilar ni editar BPs con PIE corriendo.
- **El visor real es un PICO 4 Ultra Enterprise.** El logcat lo dice: runtime "Pico XRRuntime", perfil `pico4_controller`.
- Pose en Pico: el láser y la punta cuelgan del Aim; el mando y la paleta, del Grip; los offsets se ajustaron con Meta. Detectar Pico con `GetVersionString` contiene "pico" y corregir solo ahí, con perillas leídas de `UECommandLine.txt`. Falta medir en el visor.
- Plan en el repo: `docs/innercanvas/PLAN-INNER-CANVAS.md`.

## Estado al cierre del 11-11 (noche)
- **APK Pico hecho** (`com.almadigital.innercanvas`, 123 MB, 22:26) con la corrección de poses: `BP_ICFlow_IC` PicoBoot/PicoAim/PicoTB/PoseTick + `AimFixR/L`, sin tocar SeqRig ni TBDirector. Valores de partida pitch −15°, adelante 5 cm, arriba 2 cm, ajustables con `instalar_pico_ic.ps1 -SoloLinea -Extra "-PicoAimPitch=…"`; `-PoseDump` para medir. Probado sin visor con `-PicoFix=1`.
- **Pantalla del PC hecha**: `L_InnerCanvas_Wall` + `BP_ICWall_IC`/`BP_ICWallHUD_IC`/`BP_ICWallGM_IC`, `.exe` en `VR_Test/Saved/Packaged/Win64_InnerCanvas` (`tools/innercanvas/empaquetar_pantalla.py`). Probada con `tools/innercanvas/simular_visores.py` en `-game` y en el `.exe`.
- Falta: visor (Beltrán), numerar visores, IP fija del PC, commit (no pedido).
- Tracker: `.claude/skills/unreal-vr/blueprints/InnerCanvas.md`.
- Un `save_assets([])` (guardar todo) re-guardó 3 BPs de SC_Draw que estaban sucios solo por lecturas (mismo tamaño que git, ruido): smoke de la Obra para confirmar.

## Cierre 2026-11-12 01:16
- Todo guardado (1064 assets de /Game y plugins sin nada sucio) y editor cerrado limpio con CloseMainWindow; PC apagado a pedido de Beltrán.
- Para cerrar sin diálogo se re-guardaron 4 BPs de plugin sucios solo por lecturas (`BPC_TBTool_NC`, `BP_TBPalette`, `BP_TBDirector_NC`, `BP_SeqRig_SC`): mismo tamaño que antes = ruido. `BP_TBPalette` aparece ahora como M en git por eso.
- Sin commit (no pedido). Mañana: poses PICO en el visor (`-PoseDump` en Quest y Pico, ajustar `-PicoGripUp`), gatillo/presión en PICO, modelo de mando Touch vs PICO.

## 2026-11-12 (evento mañana 11-13; prioridad Pico, Quest en pausa)
- Pedidos de Beltrán hechos y probados sin visor:
  - Cámara del PC frontal.
  - Dibujo en el PC: se va y vuelve girando, sin crecer.
  - Visor: sin agrandar, 2 vueltas, se des-dibuja, despedida y fundido.
  - Colores verdes en el PC.
  - Sin mesa redonda.
  - PC en pantalla completa 4K.
- Bug arreglado: `GetAttachedActors` puro en un `for` se salteaba la mitad de los trazos.
- Segunda tanda (13:46):
  - HUD del visor 4 cm más arriba (el Pico ve menos hacia abajo).
  - Visor: solo el piso; las paredes aparecen al acercarse.
  - PC: banner INNER CANVAS con la señal de cada visor; sin contorno del espacio.
- Beltrán vio azul y el dibujo doble en mi primera prueba de las 13:05. Era el PC sin los colores del visor y el bug de `GetAttachedActors`; los dos ya estaban arreglados. Nunca cambié el verde del visor. 🔴 Al probar, Beltrán mira las ventanas: no correr versiones viejas a la vista sin avisar.
- APK 13:46 (`Recursos/Inner Canvas/APK/... 2026-11-12 1346`) = RESPALDO con el guion viejo (panel + práctica).
- Tercera tanda (tarde 11-12), nota con dibujo de Beltrán:
  - Idioma tocando; el mando a la mano tocándolo; teclado.
  - Tutorial `BP_ICTutor_IC`: paleta y mando al frente, etiquetas sincronizadas con la voz, demostración sin textos, la paleta se desarma.
  - Herramientas a las manos; espacio; 5 minutos.
  - Final: el dibujo NO se va; texto "quitarte las gafas" + RESET. El operador recentra (`ResetOrientationAndPosition`) y la experiencia vuelve al título.
  - Voces IC_13..IC_22 nuevas e IC_01/04/06 cambiadas.
  - Director escrito desde `ic_flow2_dsl.py`.
  - Beltrán pidió "diagramación ordenada" (dos columnas, sin líneas sobre el texto) y demostración sin textos.
- Falta: visor, poses PICO, numerar visores, IP fija, commit.
- **APK FINAL 15:16** (`Recursos/Inner Canvas/APK/... 2026-11-12 1516`) y `.exe` 15:07. Probado sin visor: dos sesiones completas con RESET, 0 errores. El trazo de la demo sale de la punta del mando, que se dibuja de pie y de perfil.
- **Prueba en la sala de arriba con el router de Alma (11-12 tarde): "Funciona, es bastante fluido".** Pico 1 = PA94Y0MGJ9240807G, Pico 2 = PA94Y0MGJ9240861G (`tools/innercanvas/visores_ic.json`). Beltrán tiene más correcciones de mecánica para después.
- **Cuarta tanda (11-12 ~17 h), pedido de Beltrán:**
  - Botones RESET / REINICIAR por visor en la pantalla del PC; orden por UDP 9301 a la IP de la que llega cada visor.
  - Nuevo cierre en el visor: 2 vueltas, el dibujo se va, mensaje grande "YA PUEDES QUITARTE LAS GAFAS" / "YOU CAN NOW TAKE OFF YOUR HEADSET" en estilo título (Michroma), niebla blanca, el mensaje se va a los 15 s y queda esperando la orden del PC.
  - Botón RESET del visor eliminado; Y ×5 sigue de emergencia.
  - Probado en `-game` (PC → visor real por 127.0.0.1, ES y EN con capturas).
  - Primer mensaje: pastilla de pista, se perdía en la niebla. Lo que va encima del velo tiene que tener prioridad de translucidez > 32600 (como `Title`).
  - APK 17:08 (`Recursos/Inner Canvas/APK/... 2026-11-12 1708`) con la cuarta tanda = RESPALDO, **NO instalado**: Beltrán pidió no instalarlo hasta arreglar varias mecánicas. El `.exe` del PC con los botones tampoco se empaquetó todavía.

- **Quinta tanda (11-12 noche):**
  - **Gatillo animado** del control en la mano (teclado y dibujo) y del dedo índice de la mano virtual: se leen con `IA_Shoot`.
    `IndexCurl` y las teclas XR dan 0 porque OpenXR prioriza `IMC_Weapon` a 1000.
  - **Mano nueva:** "Free Pack VR Hands" de PolyOne, CC-BY 4.0: el crédito va en el **cartel físico** que pone Beltrán, NO dentro del VR. Encajada al esqueleto de Unreal con
    `tools/innercanvas/mano_ic_encaje.py` (v8), blanca translúcida (`MI_Hand_SC`) y escala 0,9, cambiada en tiempo de ejecución
    por `FHands`. Beltrán: "Perfecto".
  - **Pendiente:** el recorrido nuevo del inicio, ver [[ic-recorrido-nuevo-acordado]]. APK y `.exe` sin reempaquetar desde las 17:08.

Relacionado: [[estado-2026-11-11-pico-enterprise]], [[demo-bdw-2026-10-16]].
