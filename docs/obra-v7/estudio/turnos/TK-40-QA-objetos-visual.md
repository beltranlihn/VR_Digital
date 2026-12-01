# TK-40 · QA · verificación VISUAL del lab de objetos (Test_V7Objetos), antes de llamar a Beltrán

## Plan
- **Objetivo:** el lab le falló dos veces a Beltrán en el visor, aunque los logs de PIE daban OK. Ahora se **mira la vista de juego**. Hay que comprobar tres cosas:
  - (a) la paleta terrazas se arma en la mano izquierda;
  - (b) el mando R se arma;
  - (c) la punta es la PERLA del mando v2, delante de la nariz.
  Cada una se compara con el video del paquete de ART. **Si no coincide, FALLA y no se le pasa a Beltrán.**
- **Riesgo:** B. Solo lee. Lo único que escribe es en el mundo del PIE, que se descarta con el `StopPIE`: `TimeDilation` del WorldSettings, `relativeLocation`/`relativeRotation` de los grips y `Base0`/`Base4` del lab. No se guarda nada.
- **Nivel:** `ObraV7/Maps/Test_V7Objetos` (cuando MEC termine TK-39, ~18:15). `is_dirty` antes de `load_level`.
- **Duración estimada:** 25 min.
- **Punto seguro de corte:** después de cualquier objeto (`MODO 'normal'` → `StopPIE`).

### Por qué así (sin assets nuevos)
- `CaptureViewport` en PIE dibuja el mundo del editor, y el MCP no tiene `HighResShot`. La captura la hace **Windows**: `tools/obra_v7/grab_ventana.py` usa `PrintWindow` sobre la ventana del editor, que tiene el PIE en el viewport, y funciona aunque otra ventana la tape.
  - Control positivo hecho a las 17:51: la ventana del editor sale completa, 1936 × 1216, con el viewport dibujado (`caps/win/control_grab_editor.png`).
- Para que la captura sea el instante pedido, el mundo del PIE se **congela** en ese instante (`TimeDilation` 0,0001). Corre a 0,05 hasta el `U` del armado (`U` = t / 1,5) y ahí se congela. Así, el estado leído y la imagen son el mismo cuadro, sin sincronizar relojes.
  - Después del armado (t = 1,6), el tiempo se mide con el reloj del `GameState` desde el primer cuadro en `Fase` 2.

### Pasos (scripts cortos; ninguno arranca PIE ni pasa de 30 s)
1. `StartPIE` (llamada aparte) en `Test_V7Objetos`.
2. `objetos_visual.py` `MODO 'preparar'`: los dos grips delante de la cámara. **Control:** el grip releído tiene que quedar a menos de 1 cm de donde se pidió; si el PIE lo pisa, no hay prueba.
3. **(a) paleta:** `MODO 'tomar'` `OBJ 'paleta'` `T_OBJ 0.3` → `grab_ventana.py captura obj_paleta_t0_3` → `MODO 'hasta'` 0,75 → captura → 1,2 → captura → 1,6 → captura.
4. **(b) mando:** lo mismo con `OBJ 'mando'` (mano derecha).
5. **(c) punta:** `MODO 'punta'` con el mando armado, más una captura con la perla a la vista.
   - Pasa si el componente `Punta` del lab es `SM_Mando2Perla_SC`, es visible y está a ≤ 1 cm de su lugar (piezas.json: centro (6,00; ±0,77; 1,07) cm en el marco del mando, 28 mm delante de la nariz), y **no** hay ningún `SM_Tip` visible (el punto del control original).
   - Se listan además todas las mallas visibles a ≤ 5 cm de la perla.
6. `MODO 'normal'` → `StopPIE`.
7. Hojas: `python tools/obra_v7/hoja_objetos.py paleta x0 y0 x1 y1 0.3=... 0.75=... 1.2=... 1.6=...` (y `mando`). El recorte se elige mirando la primera captura y es el mismo para las cuatro.

### Referencias (sacadas con ffmpeg, en `VR_Test/Saved/ClaudeScripts/ObraV7/caps/ref/`)
- `ref_paleta_t0_3 / 0_75 / 1_2 / 1_6.png`: de `paleta_terrazas4_version_quest_armado_desarmado.mp4` (3,37 s). El armado empieza en t = 0 del video y termina hacia 1,4.
- `ref_mando_t*.png`: de `mando_v2_version_quest_armado_gatillo_desarmado.mp4` (4,5 s). Armado de 0 a ~1,1; la perla nace en la nariz y se separa hacia 1,2-1,5.
- `hoja_pal_10fps.png` y `hoja_man_10fps.png`: los videos enteros a 10 cuadros por segundo.

### Criterio (FALLA si cualquiera falla)
- En cada instante se ve el **modelo animado** en el estado del video: la paleta crece desde el plato y las teclas entran entre 0,7 y 1,2; el mando entra en piezas que se juntan.
- No es aceptable: el modelo estático desde el primer cuadro, nada visible o el modelo viejo.
- **Sin anillo amarillo:** amarillo saturado ≤ 0,2 % del recorte. El video tiene 0.
- **(c):** el veredicto `PASA` de `MODO 'punta'` y la perla visible en la captura.
- Validación en seco de las herramientas, a las 17:55:
  - `objetos_visual.py` contra un PIE simulado: todos los modos, return plano;
  - `hoja_objetos.py`: con el video pegado como "nuestro", amarillo 0 % y siluetas iguales. Con un anillo amarillo dibujado: 1,4 %, FALLA.

**Límite:** la vista de PIE no es la del visor: no es estéreo, no tiene la lente y el FOV es otro. Lo que se juzga es el modelo y su animación, no el tamaño en el ojo. Los cuatro instantes son ±0,01 s en el armado; el de 1,6 es ±0,1 s (por el reloj del GameState).

## Acta (turno de 17:56 a 18:12, hora del sistema)
- **Al empezar:** `Test_V7Objetos` abierto (lo devolvió MEC), PIE detenido.
- **Veredicto por punto:**
  | Punto | Veredicto | Evidencia |
  |---|---|---|
  | (a) armado de la paleta en la mano izquierda | **PASA** | `caps/hoja_paleta_lado_a_lado.png`. Se ve el SK armándose (`BP_DrawPaletteV7_SC.Armado`, U 0,20 / 0,51 / 0,80 / Fase 2): plato → terrazas → teclas de pincel → teclas de color y perilla. El final es igual al del video. Amarillo 0,00 % en los cuatro instantes. Sin anillo ni el aparecer viejo |
  | (b) armado del mando R | **PASA** | `caps/hoja_mando_lado_a_lado.png`. Las piezas llegan y encajan (0,3: cáscaras y pie sueltos; 0,75: cuerpo con la tapa oscura llegando; 1,2 y 1,6: cerrado). Amarillo 0,00 %. La vista es desde atrás del mando |
  | (c) la punta es la perla, delante de la nariz | **PASA** | `Punta` del lab = `SM_Mando2Perla_SC`, visible, colgada de la raíz del mando en (0,77; 5,996; 1,065) cm: el centro de `piezas.json` en los ejes del import (la nariz es +Y de la malla). En la vista de costado (`caps/win/obj_mando_lado.png`) flota adelante de la nariz. No se ve ningún punto viejo |
  | (d) la perla se tiñe con ColorPincel | **PASA** | El MID de la perla (`MID_MI_Mando2_SC_0`) tiene `ColorPincel` = `keyColors[selectedColor]` (1: 0,82/0,63/0,32). Control causal: con `selectedColor` 3, a los 1,5 s el MID pasa a 0,40/0,52/0,70 y la perla se ve azul (`caps/win/perla_dos_colores.png`: ámbar → azul) |
- **Observaciones para MEC/ANI (no hacen fallar):**
  1. **Paleta, tiempo:** las teclas entran unos 0,25 s más tarde que en el video. A 0,75 el video ya tiene teclas de pincel y la nuestra todavía no; a 1,2 el video ya tiene teclas de color y la nuestra solo las de pincel. A 0,3 la nuestra ya muestra las terrazas grabadas y el video, una cúpula lisa. Hay que mirar si la toma `A_PaletteTerr4_Armado` dura lo mismo que el video, o si `P = Len·u/Dur` la estira.
  2. **Paleta, color:** las teclas de color salen más saturadas que en el video, que las tiene pastel. Puede ser la luz del nivel negro o el material.
  3. **Perla:** el tinte es suave (la perla queda casi blanca con un velo del color), como dice el LEEME: `lerp(BC, ColorPincel, M.r·0,55)`. Que Beltrán diga si alcanza.
  4. **Lab:** escribir una propiedad de un **componente** del lab en PIE (`PalAncla`) vuelve a correr su Construction Script. `LabPrev` lee `Obj0..Obj4` sin `IsValid` y da "Accessed None" ×45; además, la mano izquierda volvió a verse. Pasó por una escritura de QA, no por el uso normal, pero `LabPrev` debería proteger `Obj<k>`.
- **Lo que aprendí del instrumento** (queda en `objetos_visual.py` y en el cuaderno):
  - `TimeDilation` del WorldSettings **no** se escribe por MCP. Funciona `customTimeDilation` del actor del objeto: su `Armado` y su SK se congelan con 0,0001.
  - `relativeLocation` sí se escribe en texto `(X=..,Y=..,Z=..)`. `relativeRotation` en texto no se aplica, y como dict aplica solo el `pitch`. `RelativeLocation` como dict aplica solo la `x`.
  - Sin visor, la cámara de PIE está en el pawn (z 2) y no se puede girar. El punto de vista se elige con la mano: grip izquierdo en (30; −2; −16) con pitch 60 para ver la paleta desde arriba, y derecho en (36; 12; −6) para el mando.
  - Mi `PERLA_LOCAL` suponía la nariz en +X. Es +Y (ejes del import FBX). El veredicto de (c) sale de la lectura y de la captura, no de esa constante. Ya está corregida en el script: (0,77; 5,996; 1,065) cm, y el mock vuelve a dar PASA.
- **Conteo de actores / guardado:** sin cambios en el nivel del editor (`is_dirty` falso). No se guardó nada.
- **Banderas:** nada que volver a su valor: todo se escribió en el mundo del PIE, que se descartó con el `StopPIE`.
- **Nivel abierto al devolver:** `Test_V7Objetos` (el de MEC, como pidió el director). PIE detenido.
- **Límite:** la vista de PIE no es la del visor (sin estéreo, sin lente, otro FOV y la cámara a la altura de las manos). Se juzga el modelo y su animación.

## Acta 2 (turno de 18:36 a 18:38): la hoja (a) con las tomas de la paleta reimportadas con curvas de morph
- **Criterio del director:** a 0,3 s el plato tiene que verse LISO, como la cúpula del video, y las terrazas se forman entre 0,3 y 0,7 s.
- **(a) FALLA.** Hoja `caps/hoja_paleta_v2_lado_a_lado.png` (paleta a escala 0,635, mano izquierda, U 0,20 / 0,50 / 0,80 / Fase 2):
  - a 0,3 s el plato ya tiene las terrazas y los huecos de las teclas grabados, igual que antes del reimport (`caps/hoja_paleta_lado_a_lado.png`). El video, en cambio, muestra la cúpula lisa;
  - **control a 0,12 s** (`caps/win/obj2_paletaR_t0_12.png`, U 0,08): el plato todavía está creciendo de tamaño y ya tiene las terrazas. Así que no es que se formen antes de tiempo: en el juego no se ve ningún efecto de las curvas de morph;
  - de 0,75 a 1,6 s es igual que en la corrida anterior: teclas de pincel y después las de color; el final coincide con el video; amarillo 0 %.
- **Pista para MEC (no verificada):** el `Armado` maneja el SK en single node con `SetPosition`. Hay que confirmar que en ese modo las curvas de la toma llegan a los morph targets del SK reimportado: que el SK tenga los morph y que las curvas lleven el mismo nombre.
- **Espejo (paleta en la mano DERECHA): PASA.** `caps/hoja_paleta_espejo_L_R.png`: izquierda | derecha armadas. ERASER, BRUSH SCALE, COLORS y BRUSHES se leen derecho en la derecha; el orden de las teclas sale espejado, como corresponde. Escala de la derecha (0,635; −0,635; 0,635).
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado.

## Corrección 18:53 (error del instrumento, lo encontró ANI)
- `hasta` congelaba con `U·ArmarDur ≥ t`, pero `U` del `Armado` ya está en **segundos**. Las capturas de las actas 1 y 2 rotuladas 0,3 / 0,75 / 1,2 eran en realidad de **0,2 / 0,5 / 0,8 s** (la de 1,6, Fase 2, está bien). De ahí salía la observación de las "teclas 0,25 s tarde": se retira.
- Lo que **sigue en pie:** a 0,2 s, y con el control de U 0,08 s, el plato ya muestra las terrazas. Así que el FALLA del acta 2 (plato no liso) se mantiene: la máscara o el morph siguen sin efecto.
- Arreglado: `objetos_visual.py` y `_min` comparan `u ≥ t` y rotulan `t_armado = u`. El mock con U en segundos da 0,30 / 0,75 / 1,215 / Fase 2.
- Las dos hojas (paleta y mando) se rehacen cuando ART tenga la máscara de la paleta (~19:20).

## Acta 3 (19:22 a 19:25): hoja definitiva del armado de la paleta, en el lab real
- `Test_V7Objetos` (cargado desde `Test_V7Morph`, que estaba limpio). Paleta `BP_DrawPaletteV7_SC` a escala 0,635 en la mano izquierda: grip en (30; −2; −12) con pitch 72, mirando la cara de arriba desde adelante. Congelado con `u ≥ t`: U = 0,101 / 0,300 / 0,500 / 0,751 / 1,201 / Fase 2.
- **Hoja:** `caps/hoja_paleta_final_lado_a_lado.png` (nuestro | video, 6 instantes; el video a 0,1 y 0,5 se sacó nuevo con ffmpeg).
- **Plato liso a 0,1 y 0,3 s: FALLA.**
  - A simple vista: en los dos instantes se ven los surcos de las terrazas y los huecos de las teclas. En el video, la cúpula está lisa.
  - Medida: el relieve dentro del plato (bordes del filtro FIND_EDGES, sin la silueta), relativo al relieve del final, da nuestro 0,25 (0,1 s) y 0,21 (0,3 s), contra 0,07 y 0,06 del video. El nuestro arranca con un cuarto del relieve final y el video casi sin nada.
  - El plato ya está casi de tamaño completo a 0,1 s, igual que el video (silueta 0,66 y 0,66).
- **0,5 s:** las terrazas suben en los dos. **0,75:** entran las teclas de pincel en los dos. **1,2 y 1,6:** coinciden (teclas de color, perilla). Amarillo: 0 % en los seis instantes.
- Con la herramienta corregida, el desfase de tiempo de las teclas desaparece (era el error mío de `u·dur`).
- **Para ANI/ART:** si los morph se dibujan, el estado inicial del morph (o la máscara) no alcanza a tapar los surcos: el plato arranca con alrededor del 25 % del relieve final.
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado.

## Acta 4 (19:28 a 19:31): la paleta con normales calculadas (`_tmp42/SK_PaletteTerr4_SC_CN`)
- Misma pose y misma cámara que en el acta 3: el transform de la paleta es idéntico, (32,91; −1,89; −5,33), rotación (−1,28; 60,55; 22,78). El SK leído en PIE es `SK_PaletteTerr4_SC_CN`. U = 0,101 / 0,301 / 0,751 / Fase 2.
- **Hoja:** `caps/hoja_paleta_normales_lado_a_lado.png`. Comparación a 0,1 s (antes | nuevo | video): `caps/cmp_t01.png`. Comparación a 1,6 s (antes | nuevo): `caps/hoja_paleta_1_6_antes_vs_normales.png`.
- **Relieve relativo al final** (criterio ≤ ~0,10):
  | t | nuevo | antes (acta 3) | video |
  |---|---|---|---|
  | 0,1 | **0,283** | 0,250 | 0,068 |
  | 0,3 | **0,253** | 0,213 | 0,064 |
  | 0,75 | 0,772 | 0,741 | 0,662 |
- **0,1 y 0,3: FALLA.** Los surcos de las terrazas y los huecos de las teclas siguen marcados; con las normales nuevas se ven más nítidos, no menos.
  - Además, la **forma** no coincide: a 0,1 s el video muestra una cúpula alta y convexa, y la nuestra es un plato chato y ancho con los surcos. No es solo sombreado: parece que el morph no aplana (o no levanta la cúpula) en el juego.
- **1,6: PASA.** Igual que antes: diferencia media 0,00/255, 0 % de píxeles distintos. Era de esperar, porque armada se ven las estáticas de P0, no el SK.
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado.

## Acta 5 (19:58 a 20:03): plan B2 de ANI (TK-41), domo estático de 0 a 0,5 s y cambio al SK
- Misma pose y cámara que en las actas 3 y 4 (transform de la paleta idéntico). U = 0,101 / 0,302 / 0,491 / 0,511 / 1,001 / Fase 2. Visibles: hasta 0,49 se ve `Domo` y el SK está oculto; desde 0,51 se ve el SK y `Domo` está oculto.
- **Hoja:** `caps/hoja_paleta_b2_lado_a_lado.png` (6 instantes; el video a 0,49, 0,51 y 1,0 se sacó con ffmpeg). **Empalme:** `caps/paleta_b2_empalme.png` (0,49 | 0,51).
- **Relieve relativo al final:** 0,1 → 0,114 · 0,3 → 0,100 (video 0,068 / 0,064). **PASA**, justo en el límite de ~0,10. A simple vista es una cúpula lisa, con marcas muy tenues de las terrazas.
- **Empalme 0,49 → 0,51: FALLA.** Hay un salto visible:
  - a 0,49 (domo) las terrazas son blandas y no hay letras;
  - a 0,51 (SK) aparecen de golpe las terrazas definidas, el botón de borrar y las letras ERASER y BRUSH SCALE;
  - medida: diferencia media 2,06/255 y 1,34 % de píxeles con diferencia > 20, contra 0,39/255 y 0,28 % del video en el mismo intervalo (≈ 5 veces más); el relieve salta de 0,19 a 0,37 en 0,02 s (en el video, de 0,235 a 0,256).
- **1,6: PASA.** Idéntico al del acta 3 (diferencia 0,00/255).
- **(b) Regresión: PASA.**
  - Mando R a 0,3 s: piezas llegando, con visibles `SK` sí, `Cuerpo` no y `Gatillo` no, sin domo. A 1,41 s ya está cerrado, igual que en TK-40 (`caps/mando_regresion_tk40_vs_b2.png`).
  - Sensor R: armando a 0,75 s con `SK` sí, `Cuerpo` no, `Ondas` no, y armado en Fase 2; sin domo (`caps/sensor_b2_075_armado.png`).
  - Nota de la prueba: el mando volvió a su base, que yo había puesto en el grip, y en la captura queda encimado con el sensor. El log confirma el intercambio: el mando se desarmó en 1,15 s y se volvió a armar en 1,51 s.
- **(c) Log: PASA.** "sin el hueso del domo" aparece 0 veces en `LogBlueprintUserMessages`. Control positivo: la misma búsqueda con "ARMADO" encuentra las líneas de este turno.
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado.

## Acta 6 (20:10 a 20:17): plan B v2 (cúpula de 0 a 1,1 s, con la textura apareciendo, y SK a la vez con el plato colapsado)
- Misma pose y cámara (transform idéntico). U = 0,111 / 0,301 / 0,701 / 1,005 / 1,091 / 1,110 / Fase 2. Hasta 1,09 se ven `Domo` y el SK; a 1,11 `Domo` está oculto.
- **Hoja:** `caps/hoja_paleta_bv2_lado_a_lado.png`. Empalme: `caps/paleta_bv2_empalme.png` (1,09 | 1,11). Inicio comparado con B2: `caps/cmp_b2_bv2_inicio.png` (B2 0,1 | Bv2 0,1 | Bv2 0,3). Profundidad: `caps/bv2_profundidad_07_10.png`.
- **Relieve a 0,1 y 0,3: FALLA por poco.** Da 0,139 y 0,142 (criterio ≤ ~0,10; B2 daba 0,114 y 0,100; el video, 0,068 y 0,064). A la vista es una cúpula, pero con los contornos de las terrazas y de las teclas dibujados tenues: es la textura que va apareciendo.
- **0,7: PASA.** Entran las teclas de pincel, como en el video (relieve 0,65 contra 0,51).
- **Empalme 1,09 → 1,11: FALLA.**
  - Las teclas siguen sin corte, pero el plato cambia de golpe de sombreado: aparece el borde biselado y los surcos se ven más definidos.
  - Medida: 3,16/255 y 4,27 % de píxeles con diferencia > 20, contra 0,26/255 y 0,29 % del video en el mismo intervalo (≈ 12 veces).
  - Control de ritmo propio: de 1,0 a 1,09 (0,09 s, con las teclas moviéndose) cambia 1,85/255. En los 0,02 s del empalme cambia casi el doble que en esos 0,09 s.
- **1,6: PASA.** Idéntico a las actas anteriores (0,00/255).
- **Pelea de profundidad entre la cúpula y las teclas: PASA** en los cuadros mirados (0,7 y 1,0 ampliados): no hay franjas ni manchas alternadas. Límite: un cuadro quieto no muestra un parpadeo en el tiempo; eso se ve en el visor.
- **Regresión: PASA.** Mando R a 0,3 s igual a la corrida anterior (0,17/255), con `SK` visible y `Cuerpo` y `Gatillo` ocultos. Sensor flotando armado (`Cuerpo` y `Ondas` visibles, `SK` oculto). Ninguno de los dos tiene `Domo`.
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado.

