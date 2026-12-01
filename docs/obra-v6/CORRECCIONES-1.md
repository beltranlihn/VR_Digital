# Soul Charger V6 · Correcciones 1 (Beltrán, 2026-11-21, tras probar el APK de las 15:17)

> Veredicto: "está como el pico; estaba mejor la versión vieja". Esta lista viene de su prueba en el visor.
> La estética de las instrucciones la va a dibujar Beltrán: no entra en esta tanda.

## Por qué salió así (causas de fondo)

1. **Se rehízo lo que ya funcionaba.** El guion V6 rediseñó tres cosas que la Obra ya tenía resueltas: el velo de transición, el anillo del Hall y el viaje final. Los agentes construyeron ese diseño nuevo en vez de portar el código y los valores de `BP_Obra_SC`.
2. **Cosas pegadas a la cabeza.** El velo (una esfera de 30 cm pegada a la cámara), el título (se recoloca cada cuadro frente al yaw de la cámara), el cometa ("pegado a la cámara") y el polvo del viaje (pegado a la cámara por `V6DustTick`). En el editor, sin visor, la cámara no se mueve, así que todo eso se veía igual que algo fijo en el mundo. En el visor sigue a la cabeza y marea.
3. **`bAuto` simuló los gestos.** Las pruebas pasaron con la respiración, el latido y el dibujo simulados. Nadie probó la mano real en el pecho.
4. **Los niveles duplicados traen sus propios sistemas.** `V6_Surrounding` es una copia de `L_InnerCanvas`, con su tutorial, y encima corre la maqueta 7 del panel. Los dos tutoriales corrieron a la vez.

## Cada error: causa y arreglo

| # | Error (en palabras de Beltrán) | Causa | Arreglo |
|---|---|---|---|
| 1 | Transición: una esfera pegada a la cabeza con el título que sigue al mirar; alrededor, negro y se ve cargar el nivel | `Veil` es una esfera de 30 cm pegada a la cámara; `V6TitleTick` recoloca el título cada cuadro según el yaw de la cámara | **Portar el velo de la Obra** (`EnterStage` / `FlowVeil`): una esfera **fija en el mundo**, centrada en el asiento a 120 cm, con los colores de la etapa (`CTop`/`CHor`). El título se coloca **una sola vez**, al cerrar, y no sigue la cabeza. El velo no abre hasta que la celda avisa que está lista; se entra gradual, como antes |
| 2 | Faltan audios en varios niveles; falta el ambiente de fondo | El fundido de la V6 busca `BP_DemoAmb_SC` con tag `v6_amb`, que solo traen las copias de BDW. Loving, Attracting, Surrounding y el Hall quedaron sin cama. Además, 7 efectos no tienen variable | **Inventario** del audio de cada celda original (Obra, `Test_*`, demo) contra la V6, y reponer la cama de fondo de cada etapa como estaba en la Obra. Conectar los 7 efectos que faltan |
| 3 | Heart: nunca reconoció la mano en el pecho, no se pudo avanzar | La instrucción espera 3 pulsos. El `BP_HeartManager` de la copia de BDW queda con `SetAutoHand(false)` y sin el director de la demo que activaba la zona. Con la mano real nunca llega un pulso. Solo se probó con `bAuto` | **Diagnosticar con input real**: posición de la mano contra la zona del pecho, en el log. Avanzar por **zona** (la mano quieta en el pecho), como en BDW y en la Obra, y no por pulsos. Latido de respaldo, y un tope corto que nunca bloquee |
| 4 | Hall: el anillo que explica las etapas es gigante y ocupa toda la sala | El alma de la V6 usa su pose grande (`BigXf`) inventada, no la escala que ya tenía la Obra | Copiar el **tamaño y la posición** del anillo del Hall de la Obra (`Test_Hall` / `BP_HallDirector_SC`) |
| 5 | Dibujo: la animación de instrucciones se repitió, usó otros colores, dibujó dos veces y su dibujo nunca desapareció | Dos tutoriales a la vez: la maqueta 7 del panel y el tutorial propio de la copia de Inner Canvas. El trazo fantasma del tutorial no se borra porque la V6 se saltó el paso de IC que lo limpia | **Un solo tutorial**, el de Inner Canvas tal como anda en IC (paleta y colores de IC). Fuera la maqueta 7. Borrar el trazo de práctica al terminar |
| 6 | Carga final y viaje: la protoameba desaparece y reaparece, se va mucho rato a velocidad monumental; partículas pegadas a la cabeza: mareo | El guion V6 inventó un viaje falso: cometa y polvo pegados a la cámara, más un cambio de materiales (`OverVeil`) que hace parpadear al alma | **Rehacer la secuencia como la describe Beltrán** (sección siguiente), todo fijo en el mundo y a velocidades suaves |
| 7 | Attracting: la salida del hang tiene que ser rápida; las partículas con la melodía tienen que llegar al frente del usuario | La salida usa el desarme por rieles (lento). Los cometas de la melodía van al hang (diseño de la V4) | Salida del hang **rápida** (perilla de duración, ~1,5 s de partida). Al final, los cometas con la melodía llegan a un punto **frente al usuario**, a la altura de los ojos, y ahí suena *"this is your melody"* |

## Loving (8), segundo mensaje de Beltrán

| # | Pedido | Arreglo |
|---|---|---|
| 8a | Ya no van textos con palabras | Apagar las palabras de las amebitas (vienen de La corriente / Drift) en `BP_LovingFocus_V6_SC` |
| 8b | Al mirar nuestra ameba, el foco tiene que notarse **mucho más** | Más contraste entre foco y distracción: brillo, tamaño o pulso y calma del ruido. Respuesta más rápida al mirar. Perillas de instancia |
| 8c | Sacar las siluetas lejanas de amebas del entorno | Ocultar en `V6_Loving` esos actores del fondo, con `bHiddenInGame` y sin borrarlos |
| 8d | Las amebitas que cargan no tienen que acercarse hasta tocar la nuestra; desde un poco más lejos envían su energía hasta desaparecer | Distancia mínima de acercamiento (perilla, ~60 cm de partida). Desde ahí, chorro de partículas hacia la central mientras la amebita se apaga y desaparece (sin fundirse en la central) |

## La secuencia final, como la pide Beltrán (6)

1. Se carga Surrounding → **se va a negro**.
2. El anillo **rebota con luces**, mostrando la carga de cada etapa (esto quedó bien).
3. El anillo **se desprende y desaparece**, y **desaparece el HUD**. Queda la protoameba **sola**.
4. La protoameba empieza a **avanzar suave, como un cometa**, y la seguimos. Acelera suave, tiene velocidad tope y frena físico ([`movimiento-frenada-fisica`]). Ni ella ni nosotros cambiamos de material ni de actor: nada desaparece.
5. Las **partículas del entorno se develan de a poco**. Están fijas en el mundo, nunca pegadas a la cabeza.
6. Aparece el Hall, **se abre y entramos**. Ahí se muestran los resultados.

Valores de partida, a ajustar mirando: velocidad tope ≈ 1,2 m/s, aceleración ≤ 0,5 m/s², viaje ≤ 12 s. Se miden en el log (velocidad máxima y aceleración del pawn y del alma).

## Cómo cambia la verificación (para que no vuelva a pasar)

- **Prueba de cabeza**: en el PIE se gira y se mueve la cámara (±40° de yaw, ±20 cm). Se comprueba que el velo, el título, las partículas y el alma **no** cambien su pose de mundo. Solo el HUD puede seguir a la cabeza.
- **Velocidades medidas**: tope y aceleración del pawn y del alma en el viaje, en el log.
- **Lado a lado con la Obra**: cada momento corregido se captura en la Obra original y en la V6, en el mismo instante.
- **Gestos reales**: Heart, el dibujo y el hang se dan por buenos solo con input real (en el visor, o con la mano movida por script hasta la zona, sin `bAuto`).
- **Lo que ya andaba en la Obra se porta, no se reinventa.**

## Orden y reparto

1. El velo (1) y la secuencia final (6): son lo que marea y lo más visible. Agente de Unreal (Opus).
2. Heart (3): hoy bloquea la obra. Opus.
3. El anillo del Hall (4) y el dibujo (5). Opus.
4. Loving (8) y Attracting (7). Opus.
5. Audio (2): primero el inventario, que hace un agente liviano (Sonnet); después la conexión.
6. Prueba de humo, prueba de cabeza, APK. Instalo y aviso: **Beltrán revisa**.

Aparte, sin tocar la obra: las voces "pegadas al micrófono". Comparar el espectro de una voz cruda de la Obra, la mezclada por Beltrán y una de la V6. Generar una prueba sin `use_speaker_boost` para que Beltrán compare.
