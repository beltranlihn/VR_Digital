---
name: ic-recorrido-v2-marco
description: "CONSTRUIDO (PIE ok, falta visor). Inner Canvas — recorrido v2 (2026-11-12 noche, PDF + nota de voz de Beltrán): todo con mano + láser hasta el final; instrucciones dentro de un MARCO con paleta y control grandes, mantos blancos por zona, cartas de mano dominante; sin tomar el control. Reemplaza el recorrido del mismo día."
metadata:
  node_type: memory
  type: project
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-14T16:20:03.918Z
---

**2026-11-12 noche.** Beltrán mandó un PDF (14 láminas, `Downloads/Untitled-1 copy_compressed (1).pdf`) y una nota de voz que
**reemplazan** el recorrido construido esa tarde ([[ic-recorrido-nuevo-acordado]]):

1. Título INNER CANVAS + botones ENGLISH / ESPAÑOL; texto bilingüe "Point and press the trigger to select a language / Apunta y
   presiona el gatillo para seleccionar el idioma". Se elige con mano + láser.
2. Teclado con láser; instrucción ya en el idioma elegido. OK → se va el teclado y aparece el HUD con el nombre.
3. Termina el HUD → entra un **marco** (misma estética que el HUD: borde gris, fondo semitransparente; cabecera con el logo
   INNER CANVAS + "Instructions") con la **paleta y el control grandes por delante**. Marco + paleta + control entran JUNTOS y rápido
   (antes la paleta tardaba en aparecer).
4. Punteo ágil con la voz, uno a uno y acumulando: Color · Brush Type · Brush Size · Undo · Redo · Draw. Cada zona se envuelve en un
   **manto blanco** que deja ver los botones (Beltrán no sabe si textura o pieza de Blender que calce con la malla de la paleta) +
   punto y línea al texto; textos a la izquierda alineados a la derecha y viceversa (diagramación del PDF).
5. Se van los textos; el control toca un botón y dibuja un trazo grande dentro del marco.
6. Se van paleta, control y trazo; en el mismo marco, dos cartas (paleta + control chicos, en espejo): Left Handed / Right Handed,
   "Select your dominant hand". Se elige con el láser.
7. Se va el menú; las herramientas aparecen en las manos, **se esconden las mallas de las manos**, aparece el **contorno del piso**,
   voz, **arranca el reloj**. Ya no se toma ningún control flotante.
8. **Final:** tras las vueltas se va el dibujo → vuelve la niebla blanca y el **título en su lugar original** (mundo, no cámara) y se
   queda ahí. **Un circulito marca el centro siempre**: Beltrán vuelve al centro con las gafas, se las pone a la siguiente persona
   mirando al frente y la reinicia desde el PC.

Le pidió dudas y sugerencias; aceptó todas mis propuestas ("Con todo esto inicia el proceso") y agregó: **aviso de borde** pegado a la
vista ("Vuelve a la zona de dibujo") que aparece cerca de un borde y se va al alejarse; texto de idioma BAJO los botones.

**CONSTRUIDO 2026-11-12 noche** (bloque `RECORRIDO2` en `ic_flow2_dsl.py`, `ic_tutor2_dsl.py`, espacio con círculo + muesca, materiales
`M_ICText_IC`/`M_ICPanel_IC`/`M_ICMantle_IC`, voces IC_26 e IC_27). Probado en PIE con capturas: marco, mantos, 6 etiquetas, demo,
dibujo; del nombre al dibujo 48 s. Falta: VR Preview / visor (tamaños, cartas con láser, muesca hacia el título, aviso de borde).
Detalle técnico en el tracker `InnerCanvas.md` (sección "Recorrido v2"). Relacionado: [[brief-pico-experiencia-2026-11-11]].

**2026-11-13 (madrugada), ajustes de Beltrán probados en VR Preview:** láser bloqueado por colisiones ocultas (planos del tutor, plano
del teclado, pedestal, mesa) → arreglado; cartas con tipo Destructible; paneles a 2,1 m; teclado dentro del marco (logo centrado);
HUD nítido y pegado a su vidrio; logo de Alma blanco. **Guion de voces aprobado:** sin voz en idioma y nombre; bienvenida narrativa
IC_28 con el HUD ("…Tienes cinco minutos para dibujar y expresarte libremente…"); reflexión final IC_29 ("Todos podemos crear; todos
somos artistas. Llévate este lienzo contigo…"). Pendiente: visor real, empaquetar APK + PC, instalar en los Pico.

**2026-11-13 (tarde): sonidos de Beltrán integrados** (Desktop/Sonidos → `InnerCanvas/Audio/SFX/SND_IC_*`, tabla en el tracker
`InnerCanvas.md`). Regla suya: vienen mezclados de Ableton, **no tocar volúmenes en Unreal**. Paletas: sonido al entrar, nada al irse ni
en las cartas. Voces: regeneradas DIRECTO de ElevenLabs sin proceso ([[voces-elevenlabs-sin-proceso]]), ya en Unreal con sus
subtítulos; copias en `Desktop/InnerCanvas_VoiceOver_ElevenLabs`. Pendiente que Beltrán decida si baja el pad (−15,7 LUFS, la voz queda
~1 LU abajo). Después: pad 0,5, hover teclas 0,2, trigger teclas 0,5, hover en las cartas de mano.

**2026-11-13 03:00: APK (02:28) y pantalla Windows (02:29) empaquetados e INSTALADO en las 8 gafas** (`visores_ic.json`, slot 1-8,
`-ICWall=192.168.0.190` = router de Alma, decisión de Beltrán aunque el PC estaba en otra red). Las 8 arrancan. Instalador corregido:
lee el log de la app (logcat lo tapa el eye tracking) y espera a que la app cree su carpeta (gafa 7 había quedado sin poder escribir).

**2026-11-13 ~03:30: pantalla del PC arreglada para el TV 4K** (salía en 720p por la escala de Windows; textos con fuentes 64/32/18;
SIN botones RESET/REINICIAR por pedido de Beltrán: el reinicio desde las gafas anda). Build 03:20 en `Desktop/Inner Canvas Pantalla`
(+ `capturas/`). 37 FPS a 4K con 8 visores simulados. Unreal guardado entero (Save All), cerrado limpio y PC apagado a pedido.
Sin commit (no pedido). El reloj de cada celda no apareció con el simulador: mirar con gafas reales.

**2026-11-13 ~10:40 (día del evento): FUNCIONÓ ("Funcionó super", Beltrán).** Cambios de último momento:
- **4 gafas a la vez** (no 8): la pantalla muestra los visores 1-4 en 2 × 2, celdas apaisadas; las cámaras 5-8 no capturan.
  Cámaras `FOVAngle` 30 (más zoom; puede cortar arriba y abajo).
- Pixelado del TV resuelto (ver [[nitidez-pantalla-pc-dpi-y-canvas]]): `.bat` con `__COMPAT_LAYER=HighDpiAware`, fuentes por tamaño a
  escala 1, captura al doble (3840 × 1976).
- Carpeta final: build 10:37; abrir con `InnerCanvas_Pantalla.bat`. **Desde 11-14 en `VR Unreal/Packagings/Inner Canvas v1.0/Windows
  Pantalla`** (ya no en el escritorio); ver [[packagings-carpeta-de-versiones]].
- Gafas: las 8 con el APK de 02:28, `-ICWall=192.168.0.190` (router de Alma), `visores_ic.json` con las 8 series.
- Pendiente cuando Beltrán lo pida: commit de todo Inner Canvas (nada commiteado desde 98e99ba).
