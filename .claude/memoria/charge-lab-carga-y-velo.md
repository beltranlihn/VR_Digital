---
name: charge-lab-carga-y-velo
description: "24-11: web/charge-lab = la carga etapa por etapa (HUD3 + contenedor + protoameba blanca que toma el color de cada etapa, audioreactiva a Charge1) y el VELO nuevo (A Layers / B Light field); Beltrán dijo que el velo de la Obra era horrible"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-24T20:38:31.823Z
---

**El pedido (2026-11-24).** Un lab para la animación de carga con el HUD, el contenedor y la protoameba:
- la protoameba es **blanca con sombreado gris** por defecto;
- en cada carga **reacciona al sonido de carga** y toma la paleta de la etapa que acaba de cargar;
- conserva ese color hasta la carga siguiente;
- se tiene que ver cómo sale del HUD, se ubica al frente, carga y vuelve, en todas las etapas hasta la carga final.

A mitad del trabajo, Beltrán agregó: *"El velo que ya existía en la obra era horrible. Propón algo considerando la estética que estamos trabajando"*.

**Qué se hizo:** `web/charge-lab/`, con su README. Se abre en 8769 (`alma-lab`) o en 8771.
- Usa las mallas y el material aprobados de `hud-lab` (`hud_B`, `cont_B`, preset Beltran_2026-11-23) y el sombreado de Alma para la ameba.
- Suenan los sonidos reales de la Obra.
- Todo es función de un solo reloj, así que se puede recorrer con la barra.
- **Interpretación:** lo que sale es el **contenedor con la ameba**, no el HUD entero. Opción por defecto *Glide*: el contenedor se levanta de la cuna y vuela. La opción *Pop* es el teletransporte de hoy.
- **El color entra desde el segmento de su etapa** (la dirección se lee de la malla). Hay una opción para que el final muestre los 5 colores juntos (apagada por defecto).
- **Velo:**
  - **A · Layers** (propuesta): anillos de piedra en capas que se cierran como un iris, con un disco de luz al centro; el color nuevo entra desde el centro y abre desde el centro.
  - **B · Light field** (Ganzfeld).
  - El HUD y la ameba quedan por encima del velo.
- Guion visual: `scratchpad/charge_shots/charge_lab_recorrido.jpg`, enviado al teléfono.

**Trampas pagadas:**
- **Tamaño en el vuelo:** escalar con el reloj lo dejaba enorme a mitad de camino, o como un punto al volver. Lo que se interpola en escala logarítmica es el tamaño en la vista, y la escala real sigue a la distancia.
- **Sonido de carga:** `Charge1` sube muy suave durante 4 s y tiene UN golpe a los ~7 s, justo cuando el contenedor se va. Con la envolvente lineal la ameba no reaccionaba mientras cargaba; se comprimió a ^0,6.
- **Color de la etapa:** el pastel del HUD es tan pálido que la ameba quedaba blanca; la paleta da un paso hacia el color hondo.

**Arreglos de Beltrán (24-11, el mismo día):**
- Pidió *"debe teletransportarse, con un poquito de vibración antes de salir y volver"*. El modo **Teleport** (pop, el de hoy) pasó a ser el de por defecto:
  - el contenedor del HUD y la ameba tiemblan cada vez más (0,3 cm), se encogen, se hinchan ×1,25 y hacen pop;
  - la ameba nace al frente girando;
  - antes de volver, tiembla 1,2 cm, hace pop y renace en la cuna con rebote.
- Pidió que el contenedor vibre un poco mientras carga: 3 mm por defecto, más con el sonido.
- Pidió *"la ameba, a medida que se va tiñendo, debe ser audioreactiva como Alma cuando hay un voiceover"*. Se portó la reacción de voz de Alma (propuesta A · Membrane, valores TestAlma: react 2,07, anillos por sílaba 0,055 / 1,5 / 0,26 / 1, frontBulge 0,07, bodySwell 0,02, shiver 0,01, speedBoost 1,4, voiceRim 0,8).
  - Lleva el mismo análisis de `audio.js`, corrido offline sobre `Charge1`: 9 sílabas, una de ellas en el golpe.
  - Solo reacciona la parte ya teñida.
  - El tinte de la voz va al tono claro de la etapa (0,18, porque con el 0,07 de Alma no se veía sobre un color de etapa).
- **Trampa:** `acos` en el origen del anillo hace una punta (se veía un piquito). Se resolvió con `sqrt(a² + 0,08²)`.
- localStorage pasó a `chargeLab.v2`.

**Tercera ronda (24-11).** Beltrán: *"El contenedor debe desaparecer cuando se va al frente. La intensidad de lo audioreactivo mucho más. Agregarle algún efecto de halo o algo elegante cuando aparece y desaparece"*.
- **El contenedor del HUD desaparece:** cuna, aro y segmentos (`membrana_R`, `aro_R`, `seg0-4`, huesos propios en SK_HUD3) se encogen a 0 alrededor del centro de la cuna y renacen con la ameba. Queda el nido (el pod azul).
  - En *Glide*, el que vuela ES el del HUD: se intercambian en la misma pose.
- **Reacción más fuerte:** react 2,8 y tope 2,4 (Alma: 2,07 y 1,6); anillos 0,11; frontBulge 0,16; bodySwell 0,06; speedBoost 2,4; tinte 0,4; borde 1,6.
  - Para que no atraviese la cuna, la deformación se pondera hacia la cara que mira al usuario (`free = smoothstep(-0,2; 0,5; dot(p, V))`).
  - 🔴 Con `free` más ancho (-0,45; 0,25), la silueta se salía por el costado hacia el aro.
- **Halo:** plano hacia la cámara, adelantado 0,9 R para quedar sobre la cara del HUD, con mezcla premultiplicada que aclara hacia su color. Al irse, el anillo se cierra y termina en chispa justo en el pop; al nacer, brillo central y el anillo se abre (×2 R).
  - 🔴 En la primera versión quemaba a blanco y se veía el borde cuadrado del plano. Se resolvió con menos intensidad y con un fundido a 0 en el borde del plano.
- localStorage `chargeLab.v3`.

**Cuarta ronda (24-11).** Beltrán pidió dos cosas:
- **Vibración:** *"mientras esté en grande en la fase de carga, que esté vibrando intenso de principio a fin, automático, independiente del audio; al llegar al HUD ya no vibra"*. Ahora vibra parejo 8 mm desde que nace al frente hasta que se va, sin audio.
- **Repaso después de Surrounding:** *"vuelve a hacer todas las cargas de manera rápida, un poco más intenso, pasando por todos los colores, girando el contenedor y parando al término de cada una… felicidades, cargaste todas"*.
  - Los segmentos se vacían y vuelven las 5 cargas, de 1,15 s cada una.
  - En cada una, el contenedor gira y frena con el segmento de la etapa arriba: ángulo j·72° + vueltas enteras.
  - Anillo de luz y `ProtoSelect` en cada parada; reacción ×1,35.
  - El negro empieza después del repaso. La opción de los 5 colores juntos pasa al final del repaso.
- 🔴 Con la reacción fuerte, el tinte de la voz hacia el tono CLARO lavaba los colores a blanco. Va hacia el tono medio de la etapa.
- localStorage `chargeLab.v4`.

**Quinta ronda (24-11, "va mejor").**
- **Mientras carga:** vibra SOLO el contenedor. La ameba queda en la pose sin el temblor (`S.cont.rest`) y solo reacciona.
- **En el repaso:** la ameba sí vibra con el contenedor, de principio a fin. La reacción es continua: piso 0,85 + pulso, y reacciona en todo el cuerpo (`sV2.y`).
  - 🔴 Antes se "reseteaba la forma" en cada color: el envolvente caía a 0 entre cargas y la reacción iba atada a la máscara del color nuevo, que arranca en 0.
- **Final:** la ameba se va (crece un poco, se achica y queda el anillo de luz). El contenedor (`TABLE_CONT` de hud-lab, al revés) y el HUD se desarman juntos mientras cierra el negro. Ya no queda el contenedor girando sobre el negro.
- localStorage `chargeLab.v5`.

**Sexta ronda (24-11).** *"La ameba debe empezar a reaccionar apenas empieza a vibrar el contenedor; se demora mucho"*.
- **Causa:** la reacción iba atada al avance del color (4 s) y a la máscara, y `Charge1` empieza a los 2,47 s y suave.
- **Ahora:**
  - `reactAt`: desde que nace al frente hay un piso de 0,4, combinado como 1-(1-piso)(1-sonido) para que el sonido siga moviéndola;
  - la puerta se abre en 0,2 s desde el nacimiento;
  - reacciona entera al 75 % y entera donde entró el color;
  - sale un anillo en la piel al nacer y otro al empezar la carga.
- 🔴 Con `max(piso, sonido)` la reacción quedaba fija: el piso le ganaba al sonido. localStorage `chargeLab.v6`.

**Séptima ronda (24-11).** *"La reacción que no suba ni baje con el sonido. Que sea intensa todo el rato"*.
- Al frente, la reacción es FIJA: `reactLevel` 0,8 × react 2,8, con 0,2 s para entrar y 0,4 s para salir. Los anillos salen a ritmo parejo (`ringRate` 1,6/s, fuerza 0,42), nunca al nacer.
- En el repaso también es fija (× `recapReact`). El sonido ya no maneja la ameba, solo suena.
- 🔴 Con la reacción fija y alta, la ameba hinchada atravesaba el PLANO DEL HALO (adelantado 0,9 R) y se veía un parche de borde duro. Ahora el halo va adelantado 1,4 R.
- 🔴 Anillos de fuerza 0,75 × 2,8 doblaban la piel sobre sí misma.
- localStorage `chargeLab.v7`.

**Escena nueva, "1 · The five stages (Hall)" (24-11).** El pedido: *"la animación de cuando se nos explica qué se hará en cada etapa: el contenedor con la protoameba frente a nosotros, en grande, vibra mientras nos hablan de cada etapa y aparece el título de cada etapa rodeando el contenedor; al terminar desaparecen los títulos y se teletransporta al HUD; títulos redondeados, legibles, con la letra y el tipo de la obra"*.
- Voces de la mezcla final en `VR_Test/Content/SoulCharger/Hall/Audio/VO_05`, `06b-f`, `06g` (.wav).
- **Títulos:**
  - Microgramma, la del título SOUL CHARGER, del sistema: familia "Microgramma", instalada para el usuario.
  - Atlas en canvas: R nítida, G con blur, mipmaps. Arco por título, centrado en su segmento; los de abajo van al revés para leerse derechos.
  - Altura auto-limitada a 64° del círculo.
  - Rampa de 4 colores de la etapa en tonos hondos (sobre el blanco del Hall, los claros desaparecían) y barrido líquido.
  - 🔴 Los barridos tienen que empezar en −0,16, o la primera letra queda "ida".
- **Distancia propia** de 1,9 m y 90 cm. El Hall es un degradé blanco (`wP.w`). El HUD nace después de los títulos y el contenedor del HUD queda oculto hasta el teletransporte.
- localStorage `chargeLab.v9`.
- **Ajuste (24-11):** *"estarán grandes; los textos ajustados para que como anillo estén más cerca"* y *"al cargarse su barrita, la ameba debe teñirse de ese color, como si se estuviera cargando"*.
  - Contenedor de 110 cm; anillo de títulos a 1,2 R (4,6 cm de mayúscula); espaciado entre letras 0,12; margen del atlas 22 px; tope de 68°.
  - La barrita se carga durante la voz (85 % de su duración) y la ameba se tiñe desde ese segmento, con la reacción de una carga (×0,8).
  - Al irse los títulos, la ameba vuelve al BLANCO: es una explicación, no una carga.
  - localStorage `chargeLab.v10`.
- **Cierre (24-11):** *"cuando se van los títulos, se queda la ameba en blanco medio segundo y vibra y se teletransporta de nuevo al HUD, porque ahí nos van a dar el pase para seguir adelante"*.
  - El HUD nace mientras se van los títulos.
  - La vibración pareja se apaga al irse los títulos. La ameba queda blanca y quieta 0,5 s (`introWhiteHold`); después tiemblan juntos el contenedor Y la ameba, pop y renacen en la cuna.
  - 🔴 Sobre el blanco del Hall, un halo blanco era una mancha: va azul pálido, con el anillo ×0,6 y el centro ×0,35.
  - localStorage `chargeLab.v11`.
- **Continuo (24-11):** *"cada vez que se pasa de una etapa a otra en la explicación se está reseteando la forma; que sea un continuo, y quitémosle la vibración"*.
  - 🔴 **Causa:** la reacción se ponderaba por la máscara del color NUEVO, que vuelve a 0 en cada etapa: es el mismo error que en el repaso. Ahora reacciona entera (`all: 1`), y la luz y el borde de la voz no esperan al color (`sV2.w`, tinte hacia la paleta mezclada `Pm`).
  - 🔴 **Segundo salto, de color:** el color que se iba caía de golpe a su versión en reposo (`palOf(from, 0)`). Ahora cada etapa tiene su propio reloj de brillo (`fromVivid`, en `sMix.w`).
  - `introShake` queda en 0. El temblor del aviso antes del teletransporte se mantiene.
  - localStorage `chargeLab.v12`.
- **Inicio (24-11, "va súper"):** *"que primero aparezca la ameba, luego el contenedor cuando la voz está terminando de decir 'stages', y un poco más lenta la animación de entrada del contenedor"*.
  - La ameba nace sola con un halo suave (`introSoulIn` 1,2 s), y `VO_05` empieza al 60 % de ese nacimiento.
  - En `VO_05.wav` (5,30 s) la frase termina a los 5,12 s. "Stages" va de 4,14 a 5,10 s, y su segunda sílaba empieza hacia los 4,6 s. El contenedor arranca `introAsmLead` 0,7 s antes del final del archivo y se arma en `introAsmTime` 1,8 s (en el HUD tarda 1,2 s).
  - La primera etapa espera a que el contenedor esté formado (+0,3 s).
  - localStorage `chargeLab.v13`.
- *"El HUD existe desde el inicio, eso sí. Pero ahora la animación va bien."* `introHudEarly` queda activado por defecto: el HUD está armado desde t = 0 y su cuna derecha está vacía hasta el teletransporte. localStorage `chargeLab.v14`. **La escena 1 quedó aprobada así.**

**Narrativa nueva del Hall (24-11).** Beltrán: *"esto va a suceder distinto a la narrativa original"*. Antes: sensor → HUD → ameba → anillo → explicación. Ahora:
1. Nos invitan a tocar la plataforma de las manos y nos escanea.
2. Con un efecto en el visor aparece el HUD.
3. La voz dice que estamos escaneados.
4. Aparece suave la protoameba al frente y sigue la escena 1.

**Hecho:** escena 1 = "The scan + the five stages".
- `charge-lab/scan.js` IMPORTA `web/scan-lab` (body, shaders, schema = preset c): misma malla, material y armado por mitades. El escaneo es función de t (el resorte se integra desde h0).
- Manos fantasma: un quad con el SDF de las manos, translúcido, con sombra.
- Barrido del visor: pasada a pantalla completa, solo en la vista Your eyes. El HUD nace al 30 % del barrido.
- La mirada baja 33° hacia la plataforma (40 cm delante, 42 cm abajo; no choca con el HUD) y sube con el barrido.
- Sonidos de síntesis del Scan Lab, renderizados con OfflineAudioContext.
- 🔴 La sombra de las manos debe morir antes de los 3 cm: el SDF termina ahí y se veía su cuadrado.
- El armado deja ver el interior oscuro de las mitades: así está aprobado en el Scan Lab y no se tocó.

**Voces nuevas (BORRADORES), receta de siempre, sin proceso:**
- `VO_SCAN_A` *"Before we begin, rest both hands on the platform in front of you."* (3,76 s)
- `VO_SCAN_B` *"You've been scanned... Now this place knows you."* (3,39 s)
- Están en `web/charge-lab/audio/`; el generador es `gen_vo_scan.py`.

localStorage `chargeLab.v15`.

**Segunda vuelta del escaneo (24-11):**
- *"Debe terminar la carga del scan. Se va animado y ahí aparece el HUD recién."* Orden: escaneo completo → sacas las manos → la plataforma se desarma MIENTRAS la miras → recién después subes la vista con el barrido del visor y nace el HUD (`visorAfter` cuenta desde que la plataforma se fue).
- *"Cuando aparece el HUD, que tenga el contenedor; cuando la voz dice 'five different stages' se desacopla del HUD y aparece animado donde ya lo teníamos."* El HUD nace con su contenedor en la cuna derecha. En "five" (`introUndockAt` 3,3 s dentro de VO_05; "five" ≈ 3,34, "stages" 4,14–5,10), el contenedor sube 0,5 cm hacia ti y se hincha (0,35 s), hace pop con halo y el sonido `out`, y se forma frente a ti con el armado aprobado (1,8 s). La cuna queda vacía hasta el teletransporte final. Sin HUD en ese momento, vuelve a lo de antes (forma en "stages").

**Escena 2: fondo y final (24-11):**
- 🔴 *"No armes un environment para mostrarme los lugares de las animaciones. Pon un fondo neutro del color y que gradúe de un color a otro para pasar de etapa"*. Los anillos que se cierran (el velo A) "eso no existe ahora y me enreda". Se SACARON del lab el mundo de referencia y el velo (A/B/None): ahora el fondo es un degradé liso del color de la etapa, que pasa del anterior al siguiente en `gradeT` 3,5 s, con el nombre de la etapa.
- Final: tras el repaso, la ameba y su contenedor se juntan (0,6 s) y estallan en partículas. Primero salió una lluvia pareja tipo nieve y después rayos tipo fuegos artificiales: no era "muy orgánico". Lo que quedó: HEBRAS que se despliegan como zarcillos curvándose en el plano de la vista, con las partículas repartidas a lo largo de cada hebra (no se agrupan en grumos), más un polvo fino; colores de la ameba final, de las cinco cargas y del contenedor. Mientras se alejan y se desvanecen (6 s), el verde va a negro (6,5 s). Es una función de t en `vs_part`, sin simulación.
- *"Cuando termina debe vibrar y desaparecer instantáneamente o achicarse rapidísimo. Que se sienta como un plop."* Antes de las partículas: tiembla cada vez más con el aviso del teletransporte (0,8 s, `endTremble`), se hincha ×1,25 y PLOP en 0,1 s (`endPlop`), con los sonidos `hover`/`out`. En el plop sale el polvo de golpe; las hebras salen en los 0,45 s siguientes.

**Guardado para el Director (25-11), a pedido de Beltrán** ("después le voy a pedir al director que las integre"): 📦 `VR_Test/Saved/ClaudeScripts/ParaImportar/AnimacionesCarga/` con LEEME (partitura de las 2 escenas con segundos y sonidos, recetas para Unreal, estado), `partitura_charge_lab.json` (sacado del código: fases cada 0,05 s, eventos, `stages`, P), hojas de 12 cuadros por escena, y `lab_congelado_2026-11-25.zip` (charge-lab + hud-lab + scan-lab + alma-lab + sonidos, rutas desde la raíz del repo). Sus valores en Chrome (`chargeLab.v15`, `hallLab.v10` B) = los de por defecto. NO se integra hasta que él lo pida. El Director (sesión V7) preguntó dónde estaba todo para filmar: se le respondió con las URL, la API `__charge` y el paquete.

**How to apply:** Beltrán elige en el lab. Unreal (material de la ameba con From/To/Fill/FloodDir, velo como shader de cielo) solo con su orden. Relacionado: [[hud3-reconstruccion]], [[alma-lab-webgpu]], [[soul-charger-v7-pedido]].
