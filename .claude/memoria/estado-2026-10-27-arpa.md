---
name: estado-2026-10-27-arpa
description: "2026-10-27/28: BP_Harp_SC (arpa tocable, sinte Karplus-Strong armado por Builder API de MetaSounds) en Test_Harp; PIE + .wav afinado; falta visor; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: ca3a02ec-3605-46d9-b676-cdc939b77b3d
  modified: 2026-10-28T19:57:49.548Z
---

Beltrán probó Virtuoso en el Quest y pidió un arpa así para el secuenciador: tocar con las manos, cuerdas que vibran y suenan, un par de efectos, háptica, dos manos, polifónica. Estética elegante de Soul Charger, *"no un arpa neón fea como la de Virtuoso"*.

Construido entero por MCP: `/Game/SoulCharger/Mechanics/Harp/` (BP, `M_HarpString_SC`, `SM_HarpString_SC`, `Maps/Test_Harp`). Ficha: `blueprints/BP_Harp_SC.md`. Investigación: `docs/investigacion/INVESTIGACION-SINTE-ARPA-ARPEGIADOR-2026-10-27.md`.
- **Sinte sin asset:** el BP lo arma en `BeginPlay` con la Builder API. La receta de la voz son arreglos (`9-Sinte`), así que el timbre se cambia con datos. Gotchas 600-605.
- **Verificado:** `fails=0`; mano de prueba `bDebugStrum`; `.wav` con `bRecordWav`, afinado tras compensar el +1 muestra del Delay; en PIE encuentra los dos mandos.
- ⬜ Visor con Beltrán (VR Preview de `Test_Harp`) · ⬜ latencia del APK (config de audio en la sección de Windows) · ⬜ CPU en Quest · ⬜ arpegiador · ⬜ sin commit.

**Why:** es el arranque del rediseño del secuenciador (Attracting) hacia algo "tipo Virtuoso".
**How to apply:** antes de tocar el arpa, leer su ficha. Para cambiar el timbre, cambiar los arreglos `9-Sinte` (no los grafos). La función de efectos se llama `BuildFX_0`. Relacionado: [[estado-2026-09-30-attracting-obra]], [[no-lanzar-agentes-en-paralelo]].

**2026-10-28:** mandos de la Obra en vez de manos (la cabeza del mando toca la cuerda), ondulación más notoria; y **sonidos por índice**: perilla `SoundIndex` (0 arpa, 1 pluck tipo Juno con chorus), recetas en los mismos arreglos con columna `VSnd/LSnd/DSnd`. Beltrán: *"Está súper el HARP"*. Regla nueva: [[no-cambiar-de-nivel-para-editar-bp]].

**2026-10-28 (tarde):**
- **Sonido 2: pad cálido sostenido.** El brillo sigue la altura de la mano, relativo a donde tocó.
- **Latch con el gatillo:** la cuerda tomada sigue sonando mientras se mantiene el gatillo, así que con dos manos se arma un acorde de 4. El input es copia del de `BP_SeqRig_SC` (`IA_Shoot_*` + `IMC_Weapon_*`).
- Verificado en PIE escribiendo `bTrigR` en el actor de PIE.
- ⬜ Falta probar el gatillo real en el visor.
- **Snap en el pad:** la cuerda atrapa la mano cerca y la suelta con histéresis.
- **Luz de la cuerda tocada propia:** antes dependía de la vibración (0,6 s).
- **Esfera:** 3,5, con color por nota musical y vibración más rápida en las agudas.
- Verificado en PIE. ⬜ Falta el visor.
- **Grip:** toma una segunda nota por mano. El latch pasó a 4 ranuras (`Latch1`), así se toca un acorde de 6. El grip viene de `IA_Grab_*` de `IMC_Default`.
- **Release del pad:** 1,2 s.
- **Esfera:** 4 cm más arriba (`SparkLift`) y tamaño 4,5.
- **Escala:** [0,2,4,7,9,11].
- Verificado en PIE. ⬜ Falta el grip real en el visor.
- **Chorus de verdad (`BuildFX3`):** 2 voces por lado. El anterior tenía 0,5 ms de profundidad y no se oía. `SndChorus` [0,3; 0,6; 0,8], `fails=0`. Sin medir en `.wav`.
- Beltrán: *"muy fuerte"*. Bajado a `SndChorus` [0,2; 0,4; 0,5] y `ChorusDepth` 2 ms.
- Ataque del pad: 0,45 s, curva 1,1 (medido en `.wav`).
- **Halo:** sube por la cuerda desde la esfera; un toque = un pulso, sostenida = tren de pulsos. Lo dibuja el material (`HarpHalo`) con edades relativas. Verificado con capturas en Simulate.
- **HANG (`InstrumentType` 1):** mismos sintes en formato handpan.
  - Mallas de Blender headless (`gen_hang.py`): hormigón de la paleta y luz en la ranura como el timbre (Beltrán: *"estética de Soul Charger, como la paleta de Drawing"*).
  - Cada pad se hunde en su eje. Anillo que se abre con el golpe y vibra mientras se sostiene.
  - Notas en zigzag con el ding más grave.
  - Verificado en Simulate. Test_Harp quedó en modo hang. ⬜ Visor.
  - Después: perilla `PadAttack` (ficha −1009, al mínimo, 10 ms medido) y pads del color de su nota (sombreado de los botones de color de la paleta).
  - Beltrán subió el actor a z 168.
- **Sonido 3 = hang por síntesis modal:**
  - 6 modos (1, 1,0016, 2, 2,0035, 3, 4,37) con caída propia + golpe de ruido.
  - Velocidad al cuadrado (~20 dB de dinámica medidos).
  - Escala Re Kurd en `HangSteps`.
  - En el hang se arman solo 9 voces.
  - Test_Harp quedó en hang + sonido 3. ⬜ Visor.
- **Esferas con haz (16.ª vuelta):** cada golpe del hang lanza una esfera de color desde su pad. Serpentea (`OrbPath`) y se pierde a ~12 m, con un haz curvo (SplineMesh) que sigue el vuelo.
  - Beltrán vio la primera versión como *"solo puntos, sin esfera, línea recta"*. Se arregló así: perillas `Core`/`Rim` en `M_HarpSpark_SC`, color de la nota al cuadrado y vuelo flotante.
  - El "recto" era la gotcha 618: un bind usado como vector y como float dejaba la onda en 0.
  - Verificado en Simulate. ⬜ Visor. Perillas en 4-Hang (`Orb*`).
  - El actor se perdió una vez por un script fallido (gotcha 617). Las escrituras de DSL con riesgo ahora van por llamada directa.
- **Sonido 3 rehecho por RESONADORES (17.ª vuelta).**
  - Beltrán: *"no sonaba ni por si acaso a hang pan, era un sinte más"*. Hubo investigación (`docs/investigacion/INVESTIGACION-SONIDO-HANG-2026-10-28.md`) y después *"ármalo"*.
  - **Receta:**
    - Clic por `Trigger Counter.Count`, multiplicado por `Vel³`/`Vel⁴`.
    - 10 `Biquad` pasa-banda: fundamental, octava y quinta con gemelas para el batido, ×7,5 y ×8,16, cuerpo y casco.
    - Chorus del sonido 3 en 0.
  - **Perillas en 4-Hang:** `HangMetal`, `HangShimmer`, `HangDecay` (más `HangT60Tilt` y `HangBodyOther`).
  - **Medido:** T60 3,0 s, batido de 2,7 a 8,3 Hz, inarmónicos que suben con la fuerza.
  - **Trampa clave (gotcha 622):** el float llega un bloque después del trigger. Se arregló con un `Trigger Delay` de 25 ms.
  - ⬜ Visor (¿suena a handpan?, costo).
- **Esferas como cometas (18.ª vuelta).**
  - Beltrán: *"es muy intenso que salgan del botón; más adelante, más suave, como un cometa, sin tanta curva, con impulso desde el hang"*.
  - Ahora nacen `OrbAhead` 18 cm por delante del pad, se encienden suave en `OrbSoft` 0,4 s y salen con impulso (`OrbKick` 320 cm/s, que frena en `OrbDrag` 0,45 s hasta planear a `OrbSpeed` 85).
  - La onda bajó a 4 cm y 0,2 Hz.
  - Verificado en Simulate. ⬜ Visor.
- **Haz de luz desde debajo del hang (19.ª vuelta).**
  - Beltrán: *"parecen espermatozoides, más un haz que un gusanito; que salgan de abajo del hang, así queda libre la zona donde se toca"*.
  - Nacen bajo su pad (`OrbBelow` 4 cm bajo la base) y van rectos (`OrbWave` 0).
  - El haz es más ancho (`OrbTailW` 0,5) y lleva un degradado a lo largo (`Along` nuevo en `M_HarpSpark_SC`, `OrbAlong` −1,5, porque la V va al revés: gotcha 627).
  - La esfera quedó como punta (`OrbSize` 6).
  - Verificado en Simulate. ⬜ Visor.
