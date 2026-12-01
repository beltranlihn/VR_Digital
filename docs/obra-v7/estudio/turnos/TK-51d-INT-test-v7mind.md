# TK-51d · INT · Test_V7Mind: el claro de masas de Mind en un nivel de prueba nuevo (+ el lugar de la ameba)

Pedido de Beltrán (por el director, 00:2x): *"vas a crear un nuevo level de prueba y vas a integrar todo lo que está haciendo el agente de Mind… hazlo en un nivel nuevo porque es de prueba"*. Paquete: `VR_Test/Saved/ClaudeScripts/ParaImportar/MindClaro/` (LEEME leído entero: §4 el Tick, §5 las perillas, §6 qué prueba Beltrán, §7 el presupuesto). Los materiales los hace MAT (`ObraV7/Materials/MindClaro/M_MindClaro_SC` y `M_MindClaroSky_SC`). Este ticket solo escribe en `ObraV7`: no toca `Mind/`, la Obra, `Test_Mind_Drift` ni los plugins `SC_*`.

## Contrato con MAT (director 00:3x)
- El BP escribe en los **dos** MID, **cada cuadro**: `AdvanceCm`, `Ph` (un vector: f1, f2, f3, sway) y, ya escalados por la actividad, `SwellAmt`, `PulseAmt`, `GlowAmt`, `HazeGlow` y `FogDistCm`.
- En el cielo se escriben solo `GlowAmt` y `HazeGlow`.
- Todo lo demás (color, luz, bruma, oleaje, avance…) es del material: **un solo escritor por parámetro**.
- La esfera del cielo la pone el BP: la del motor, a ×300 (~15.000 cm).

## Plan
Reglas: scripts < 60 s, sin PIE adentro; `StartPIE`/`StopPIE`/`load_level` sueltos; `return` plano; un asset por script; idempotentes (cada script corre dos veces). Fuentes en `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk51/`, todas en seco OK con `src/seco.py` (4 modos).

- **P0 · leer** (`tk51_leer_nivel.py`, con `load_level` suelto y `is_dirty` antes):
  - `Test_V7Objetos`: la referencia de VR Preview. GameMode del `WorldSettings`, `PlayerStart`, luces, niebla y cielo.
  - `Test_QuestCtrl`: la base candidata. Si su GameMode es el mismo y tiene menos actores, es la base; si no, `Test_V7Objetos`.
  - Gotcha 453: un nivel nuevo no puede salir de duplicar un mapa del motor.
- **P1 · el nivel** (`tk51_nivel.py`):
  - `duplicar`: BASE → **`/Game/SoulCharger/ObraV7/Maps/Test_V7Mind`**, con otro nivel abierto. Se guarda.
  - `ajustar`, con `Test_V7Mind` abierto:
    - negro: toda luz direccional o de otro tipo, niebla, atmósfera, cielo y post de la copia queda **oculta** (tag `V7Off` + `bHidden` + componentes invisibles; en las copias se oculta, no se borra);
    - el `PlayerStart` va a (0, 0, z de `Test_V7Objetos`) con yaw 0: +X al frente;
    - el GameMode de `Test_V7Objetos` si difiere;
    - se guarda.
- **P2 · las 7 mallas** (`tk51_importar.py`, **una por llamada**) → `ObraV7/Modelos/MindClaro/`, con lo del LEEME §2:
  - escala 1, Combine no, **Generate Lightmap UVs NO** (pisaría un canal de datos), **Import Normals**, sin colisión;
  - los defaults del importador FBX se ponen antes y se devuelven después, releídos;
  - se anotan vértices, triángulos y bounds contra `capas.json`;
  - **Use Full Precision UVs** no se puede escribir por propiedad: va con la herramienta de QA (`src/qa/corto/fullprec_uno.py`, TK-48b), una malla por llamada. **Pido a QA** las 7, o la corro yo con su script tal cual.
- **P3 · `BP_MindClaro_SC`** (`tk51_bp.py`, una fase por llamada, `Test_QuestCtrl` abierto):
  - `crear`: el BP vacío. Solo eso en esa llamada (crash 15:57).
  - `comps`:
    - las 7 capas (StaticMesh, `M_MindClaro_SC`, **Bounds Scale 1,2**, sin colisión ni sombra);
    - `Sky` (Sphere ×300, `M_MindClaroSky_SC`);
    - **`AmebaSlot`** (Scene a **(230, 0, −12)**, **escala 0,14**: el lugar de la ameba de la tanda 2).
  - `vars`, perillas por categoría con los defaults del LEEME (solo las que usa el BP):
    - **3-Bruma:** `HazeGlow` #B797BD (0,4735; 0,3095; 0,5089) · `FogDistCm` 3400 · `GlowAmt` 0,9.
    - **4-Movimiento:** `SwellAmt` 1,5 · `SwellSpeed` 1 · `SwaySpeed` 1.
    - **5-Avance:** `AdvanceSpeed` **70** · `PulseAmt` 0,6.
    - **6-Actividad:** `ActAdvance` 0,5 · `ActGlow` 0,35 · `ActFog` 0,3 · `ActSwell` 0,5 · `ActPulse` 0,7 · `ActMotes` 0,5. Además, **`Activity` 0,5** (la vista previa manual), **`RandomSignal`** (el modo aleatorio del lab: cada `RandMin` 2 a `RandMax` 6,5 s un objetivo al azar), `Smooth` 1,6.
    - **7-Motas:** `Motes` (ref al fluido) · `MotesBase`.
    - **Z-Estado:** `AdvanceCm`, `PhA..PhD`, `Act`, `ActV`, `Target`, `Ca`, `Clock`, `NextRand`, `MIDMasas`, `MIDSky`. El MID no se llama `MID`, porque choca con el componente `Mid`: UE no distingue mayúsculas.
  - `grafos` (`src/tk51/dsl/`):
    - `MCBoot`: `AdvanceCm` 0, `Ph` 0 y `Act` = `Activity`; **un** MID creado en `Near` y puesto en las otras 6; el MID del cielo.
    - `MCTick(Dt)`, integración del LEEME §4:
      - resorte crítico, w = 2/`Smooth`;
      - ca = clamp((act − 0,5)·2);
      - `AdvanceCm` += dt·`AdvanceSpeed`·(1 + `ActAdvance`·ca);
      - `Ph` += dt·(0,21; 0,13; 0,17)·`SwellSpeed` y 0,16·`SwaySpeed`;
      - dt con tope 0,05.
    - `MCWriteMasas`/`MCWriteSky`: las escrituras del contrato.
    - `MCMotes`: la opacidad de las motas × (1 + `ActMotes`·ca), tope 1. Queda **vacío** si P0 no encuentra la perilla de opacidad en `BP_FluidMedium_SC`; no se adivina.
    - Los `IsValid` van al final de su función (gotcha 590).
  - `eventos`: `BeginPlay` → `MCBoot`; `Tick` → `MCTick(DeltaSeconds)`.
  - Los setters de MID van con `:self`/`:ParameterName`/`:Value`: es la forma del MID, que ya compila en el Hall. El riesgo de que agarre el de la MPC está en las gotchas 142/291. **Plan B** si el compilador lo rechaza: `Set{Scalar,Vector}ParameterValueOnMaterials` sobre los componentes.
- **P4 · colocar** (`tk51_colocar.py`, `Test_V7Mind` abierto):
  - `cabeza`: con `StartPIE` suelto, lee la raíz del pawn. La cabeza es raíz + 120, la convención V7 de TK-13. Después `StopPIE` suelto.
  - `bp`: `BP_MindClaro_SC` en la cabeza, **rotación 0, escala 1** (los Custom lo suponen).
  - `motas`: el `BP_FluidMedium_SC` **aprobado** de `Test_Mind_Drift`. Sus propiedades se leen por refPath, **sin abrir Drift ni tocar el original**. Se coloca uno nuevo con el mismo desfase respecto de la cabeza (en Drift, (0, 0, 120)) y se copian las que difieren, salvo las referencias a actores de Drift (se anotan). Releído.
  - `enlazar`: `Motes` = esa instancia.
  - Si el fluido necesita actores de Drift para vivir (célula, director de Mind), **se avisa y no se fuerza**: el director dijo "si encaja sin tocar el original".
- **P5 · PIE** (lecturas sueltas):
  - `MINDCLARO: listo`; los MID con su padre `M_MindClaro_SC`/`M_MindClaroSky_SC`;
  - `AdvanceCm` sube ~70 cm/s con `Activity` 0,5;
  - con `RandomSignal`, `Act` sigue al objetivo sin saltos;
  - nada a menos de 2,75 m de la cabeza;
  - prueba de cabeza (las masas fijas en el mundo);
  - fotos de las 6 miradas para comparar con `preview/lab_*.png`.

## Tanda 2: la ameba (director 00:4x, LEEME §9.5)
- **Componentes:** `Ameba` (`SM_Ameba_SC` + `M_Ameba_SC`) y `AmebaMotes` (`SM_AmebaMotes_SC` + `M_AmebaMotes_SC`) en cabeza + **(230, 0, −12)**, rotación 0 y **escala 1**.
  - El tamaño es **`ScaleCm` 14** en los materiales (LEEME): no hay escala 0,14 en el componente, así que `AmebaSlot` sale del plan.
  - **Bounds Scale 3.**
  - Las dos mallas van con `tk51_importar.py` (desde `Ameba/`) y Full Precision UVs con la herramienta de QA: **9 mallas en total**.
- **Tick** (`MCAmeba`, después de `MCWrite`): usa la **misma `Act`** que el entorno (un solo resorte).
  - `ShapeClock` += dt·`Tempo` (1,7), desde `ShapeClockStart` 40.
  - `MCAmebaSkel`: MID de `M_AmebaSkeleton_SC` con `Activity`, `ShapeClock` y `RowFlip` (0/1) → **Draw Material to Render Target** (`RT_AmebaSkeleton_SC` 89×15), **cada cuadro**.
  - `MCAmebaMotes`: MID de las motas con `Clock` = `ShapeClock`.
- **Perillas, categoría 8-Ameba:** `Tempo` 1,7 · **`RowFlip`** (bool; si la ameba sale revuelta o "explotada", ponerla en 1) · `ShapeClockStart` 40 · `SkelRT` (el RT de MAT).
- **Contrato de MAT (director 00:5x), confirmado:**
  - el MID del esqueleto recibe `Activity`, `ShapeClock` y `RowFlip`, y se dibuja en `RT_AmebaSkeleton_SC` con Draw Material to Render Target, antes de renderizar;
  - el MID de las motas recibe `Clock` = `ShapeClock`;
  - `SUBS` ya tenía esos nombres;
  - la ameba y las motas leen el RT por su parámetro **`Esqueleto`**, y **`ScaleCm` 14** va en los dos materiales: son del material y el BP **no** los escribe (un escritor);
  - la ruta del RT se da por `ObraV7/Materials/MindClaro/RT_AmebaSkeleton_SC` y se confirma con `exists` en la fase `vars`.
- ~~Pendiente de MAT~~ (resuelto arriba): los nombres exactos de los parámetros (en `SUBS`: `Activity`/`ShapeClock`/`RowFlip`/`Clock`) y la ruta del RT. La fase `sonda` confirma los ids de nodo de `CreateDynamicMaterialInstance` (la de librería, con `Parent`) y de `DrawMaterialtoRenderTarget` antes de escribir.
- 🔴 **Costo (LEEME §9.8):** ~1,1 ms en el PC, sin medir en el Quest (~1.500 lecturas del RT por vértice). Se mide antes que nada; las palancas son de Mind.

## Riesgos anotados
- El presupuesto se mide en el visor (LEEME §7: estimado 3,2-5,5 ms solo el entorno). **APK solo con la orden de Beltrán.**
- Escribir 9 parámetros por cuadro en 2 MID es barato en la CPU. El costo está en el GPU (WPO sobre 120 k vértices, gotcha 454).

## Acta (02:2x, INT)
- **Nivel `/Game/SoulCharger/ObraV7/Maps/Test_V7Mind`** (copia de `Test_QuestCtrl`):
  - mismo GameMode que `Test_V7Objetos` (`BP_XRGameMode`) y el mismo pawn (`BP_VRPawn_SC`);
  - no tiene luces ni niebla (no las traía);
  - `PlayerStart` en (0, 0, 2) con yaw 0, como `Test_V7Objetos`;
  - las 4 `BP_QuestCtrl_SC` y la `BP_DrawPalette_SC` de exhibición quedaron **ocultas** (tag `V7Off` + `bHidden`), no borradas;
  - **15 actores:** 13 de la copia + `BP_MindClaro_SC_C_0` + `BP_FluidMedium_SC_C_0`.
- **Cabeza** = raíz del pawn (z 2, medida en PIE) + 120 = **(0, 0, 122)**. `BP_MindClaro_SC_C_0` está ahí, con rotación 0 y escala 1.
- **`BP_MindClaro_SC`:**
  - componentes, con Cast Shadow ✗ y sin colisión:
    - 7 capas (Bounds 1,2);
    - `Sky` (Sphere ×300);
    - `Ameba` y `AmebaMotes` en (230, 0, −12), escala 1, Bounds 3;
    - `SkelHolder` (oculto, con `M_AmebaSkeleton_SC`);
  - 38 variables en 3-Bruma, 4-Movimiento, 5-Avance, 6-Actividad, 7-Motas, 8-Ameba y Z-Estado, con los defaults del LEEME;
  - 11 funciones; `BeginPlay` → `MCBoot`; `Tick` → `MCTick`.
- 🔴 **Cambio de vía (dicho para REV/MAT).** `SetScalarParameterValue :self MID` el DSL lo resuelve a la versión de **MPC** (error *"Unknown input pin self … Collection, ParameterName, ParameterValue"*, gotchas 142/291). Se usó el plan B, **`Set{Scalar,Color}ParameterValueOnMaterials` sobre los componentes**: el mismo contrato, cada cuadro.
  - Claro: `AdvanceCm`, `Ph`, `SwellAmt`, `PulseAmt`, `GlowAmt`, `HazeGlow` y `FogDistCm`, a las 7 capas.
  - Cielo: `GlowAmt` y `HazeGlow`.
  - Esqueleto: `Activity`, `ShapeClock` y `RowFlip`, sobre `SkelHolder`; después `DrawMaterialtoRenderTarget(RT, GetMaterial(SkelHolder, 0))`.
  - Motas: `Clock`.
  - El color × (1 + 0,3·ActGlow·ca) se hace con `Lerp(LinearColor)` desde negro: no hay nodo de color × color.
  - Cada componente tiene su MID (7 en el claro), con los mismos valores.
- **PIE verificado** (sin errores de Blueprint ni de shader en el log del turno):
  - a 4,8 s, `AdvanceCm` 336 (70 cm/s ✓) y `ShapeClock` 48,16 (= 40 + 4,8·1,7 ✓), con `Act` 0,5 y `ca` 0;
  - los MID `MID_M_MindClaro_SC_0` y `MID_M_AmebaSkeleton_SC_0` existen.
  - **`RowFlip` 0 está bien:** la ameba se ve entera (cuerpo, brazos con bulbos y el contorno de motas), nada revuelto.
- **Capturas** (PIE de escritorio con el pawn puesto en la cabeza; la cámara de escritorio queda en la raíz del pawn), en `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`:
  - `tk51_frente_motas2_vp.png`: el claro de frente, con la ameba y las motas. Comparar con `preview/lab_front.png`: la misma composición, el claro y la bruma lila;
  - `tk51_ameba_vp.png`: la ameba de cerca, a 0,9 m;
  - `tk51_frente_ojo_vp.png`: frente sin motas.
- **Motas:** el `BP_FluidMedium_SC` de Drift se copió **sin abrir ni tocar el original** (167 propiedades leídas por refPath) y está en (0, 0, 2), el mismo desfase de la cabeza que en Drift.
  - No se copiaron 3 de estado (`driftVel`, `effFlowSpeed`, `effCurrent`: no se pueden escribir).
  - En **nuestra** instancia se apagaron sus componentes **`Background`, `Veils` y `Shafts`**: el fondo oscuro de Drift tapaba el claro (captura `tk51_frente_motas_vp.png`, con el agujero negro al centro).
- **Pendiente:**
  1. `MCMotes` está vacío: la opacidad de las motas × `ActMotes` necesita elegir la perilla del fluido (`nearAlpha`/`midAlpha`/`farAlpha` o `moteBright`) y quién la escribe. `Motes` no está enlazado.
  2. El viaje de las motas (`bTravel`/`travelSpeed` 25 del fluido) contra el `AdvanceSpeed` 70 del claro.
  3. Las 6 miradas y el visor: lo prueba Beltrán.
  4. Costo en el Quest (LEEME §7/§9.8).
  5. Tracker del BP.
- **Devolución:** `Test_V7Mind` abierto, PIE detenido, 0 sucios. `Test_V7Objetos` y `Test_QuestCtrl` sin tocar y limpios.

