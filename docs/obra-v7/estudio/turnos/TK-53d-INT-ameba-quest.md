# TK-53d · INT · la ameba para el Quest en BP_MindClaro_SC (horneado repartido en N cuadros) + AdvancePulseCm

Fuente: `VR_Test/Saved/ClaudeScripts/ParaImportar/MindClaro/LEEME.md` §10 (la ameba horneada; §10.3 el Tick) y §11.2 (`AdvancePulseCm`). Assets de ART/QA/MAT (turnos anteriores): `SM_AmebaQ_SC`, `SM_AmebaQLite_SC`, `SM_AmebaQMotes_SC`, `T_AmebaAttr_SC`, `T_AmebaAttrLite_SC`, `RT_AmebaSurfaceA/B/C_SC`, `M_AmebaBake_SC`, `M_AmebaQ_SC` y `M_AmebaQMotes_SC`. Todo en `ObraV7`. Este ticket toca solo `BP_MindClaro_SC`, `BP_MindPerf_SC` y `Test_V7Mind`.

## Diseño (copia del pseudocódigo del LEEME §10.3)
- **Componentes nuevos:**
  - `AmebaQ`: malla Ligera `SM_AmebaQLite_SC` por defecto, `M_AmebaQ_SC`, Bounds 4.
  - `AmebaQMotes`: `SM_AmebaQMotes_SC`, `M_AmebaQMotes_SC`, Bounds 4.
  - `BakeHolder`: Plane oculto con `M_AmebaBake_SC`, solo para tener el MID del horneado. Es el mismo truco que `SkelHolder` de TK-51d, porque el DSL no deja usar los setters de MID con escalares (gotcha 142).
  - Todos en (230, 0, −12), escala 1, Cast Shadow ✗, sin colisión.
  - La ameba vieja (`Ameba` y `AmebaMotes`) se queda.
- **Perillas, 8-Ameba:**
  - **`AmebaQ`** (bool, true): true = la del Quest y la vieja oculta; false = la vieja, como hasta hoy, con el esqueleto en cada cuadro.
  - **`MallaCompleta`** (bool, false): false = `SM_AmebaQLite_SC` + `T_AmebaAttrLite_SC`; true = `SM_AmebaQ_SC` + `T_AmebaAttr_SC`. **Cada malla con SU textura**: el `Attr` del horneado cambia junto con la malla.
  - **`BakeN`** (int, 8; 1, 2, 4, 8 o 16): se fija al arrancar. Si no es potencia de 2 o pasa de 16, se usa 8 y se avisa en el log.
  - Estado (Z-Estado): `BakePhase` (int), `RTA`, `RTB`, `RTC` (TextureRenderTarget2D), `MIDQ`, `MIDQMotes`, `MIDBake`.
- **`MCAmebaQBoot`** (en `MCBoot`, si `AmebaQ`):
  - pone la malla según `MallaCompleta`;
  - crea los MID (`CreateDynamicMaterialInstance` del **componente**; `SetTextureParameterValue` sobre MID ya anda en el proyecto);
  - `Attr` del horneado según la malla;
  - dibuja el esqueleto una vez con el `ShapeClock` inicial;
  - **hornea ENTERO** (Draw Material to Render Target) A, B y C.
- **`MCAmebaQ(Dt)`** (en el Tick, si `AmebaQ`; reemplaza al esqueleto de cada cuadro):
  - si `BakePhase` == 0: rota A ← B, B ← C, C ← la A vieja; dibuja el esqueleto (`Activity`, `ShapeClock`) en `RT_AmebaSkeleton_SC`; `Clock` del horneado = `ShapeClock`;
  - filas = 128 / N ; y0 = `BakePhase` · filas;
  - `BeginDrawCanvastoRenderTarget(C)` → `Canvas|DrawMaterial(MIDBake, ScreenPosition (0, y0), ScreenSize (256, filas), Coord (0,0)-(1,1))` → `EndDrawCanvastoRenderTarget`. Con N = 1, un Draw Material to Render Target entero;
  - en `AmebaQ` y `AmebaQMotes`: `SurfA` = A, `SurfB` = B, `Blend` = `BakePhase`/N; en `AmebaQMotes` además `Clock` = `ShapeClock` (el vivo);
  - `BakePhase` = (`BakePhase` + 1) mod N.
- **`AdvancePulseCm`** = fmod(`AdvanceCm`, max(`PulseGapCm`, 50)), a las 7 capas en cada cuadro (`MCWriteMasas`).
  - Para eso el BP necesita `PulseGapCm`: perilla nueva en 5-Avance, **800**, que el BP **también escribe** en el material. Así el gap de las bandas y su fmod salen del mismo número: un escritor, el BP.
  - ✅ **Aprobado por el director:** el BP es el único escritor de `PulseGapCm` (800); MAT ya está avisado. También se aprobó `-MindBakeN=<n>`.
- **MINDPERF** (`BP_MindPerf_SC`): sigue funcionando. Los nombres de componente pasan a la ameba activa y suma una fase:
  1. `todo` (ameba Q)
  2. `sin_ameba` (Q oculta + sin esqueleto ni horneado; el banco escribe `PerfNoAmeba`, que `MCAmebaQ` también respeta)
  3. `sin_motas_ameba`
  4. `sin_fluido`
  5. `sin_cielo`
  6. `solo_near`
  7. `nada`
  8. **`ameba_vieja`** (`AmebaQ` false en caliente: la vieja visible y con esqueleto cada cuadro; la Q oculta)
  - Costo de la Q = todo − sin_ameba; de la vieja = ameba_vieja − sin_ameba.
  - Para elegir N (LEEME §10.4): medir la Ligera con N = 1 → C1; N = la potencia de 2 ≥ C1/1,5 ms.
  - `BakeN` también por línea de comandos: `-MindBakeN=<n>` (`ParseParamValue`), para medir N = 1 y N = 8 con el mismo APK.

## Riesgo (§10.2/10.3) y cómo se prueba
- **Con N > 1, el canvas parcial tiene que conservar las filas ya escritas en C.** Si no, salen franjas de basura.
- **PIE con N = 8 y con N = 1:** capturas de la ameba de cerca (como `tk51_ameba_vp.png`) y comparación con `preview/ameba_quest_completa_vs_ligera.png`. Franjas con N = 8 que no aparecen con N = 1 = es el canvas.
- Además: el log limpio (sin errores de BP ni de shader); `Blend` recorre 0 → 7/8; la rotación de los RT a 1 ciclo por N cuadros.

## Plan de turno (scripts < 60 s, sin PIE adentro, return plano, un asset por script, idempotentes)
1. **Nivel neutro** (`Test_V7Mind` tiene el BP colocado: gotcha 402). Fase `vars` (las perillas nuevas) → `comps` (los 3 componentes nuevos) → `grafos`:
   - `MCAmebaQBoot`, `MCAmebaQ`, `MCAmebaQSurf`, `MCAmebaQBake`;
   - cambios en `MCBoot`, `MCTick`/`MCAmeba` (rama vieja/Q) y `MCWriteMasas` (+`AdvancePulseCm`, `PulseGapCm`).
   - Cada fase compila y guarda solo `BP_MindClaro_SC`.
2. `BP_MindPerf_SC`: `MPApply`/`MPLog` con 8 fases, más `-MindBakeN`. Compila y guarda.
3. `Test_V7Mind`: PIE N = 8 (capturas) → instancia `BakeN` 1 → PIE (capturas) → `BakeN` vuelve a 8 y se relee. Se guarda solo si queda limpio. Banco con `ForcePerf` y fases cortas: las 8 líneas MINDPERF.
4. Acta, línea en TURNO, tracker.

## Acta (03:2x, INT)
- **`BP_MindClaro_SC`** (compila, guardado):
  - **Componentes:** `AmebaQ_M` (Ligera por defecto, `M_AmebaQ_SC`, Bounds 4), `AmebaQMotes` (`M_AmebaQMotes_SC`, Bounds 4) y `BakeHolder` (oculto, `M_AmebaBake_SC`). El componente se llama `AmebaQ_M` porque `AmebaQ` choca con la perilla (UE no distingue mayúsculas).
  - **Perillas, 8-Ameba:** `AmebaQ` (true), `MallaCompleta` (false), `BakeN` (8). En 5-Avance, `PulseGapCm` (800). Estado: `BakePhase`, `RTA/B/C` (= `RT_AmebaSurfaceA/B/C_SC`), `RTTmp`, `MIDQ`, `MIDQMotes`, `MIDBake`.
  - **`MCAmebaQBoot`:**
    - `-MindBakeN=` (se descarta fuera de 1..16);
    - malla y `Attr` según `MallaCompleta`;
    - los MID de los componentes;
    - el esqueleto una vez;
    - **horneado entero en A, B y C**;
    - las texturas `SurfA`/`SurfB`;
    - la visibilidad vieja/Q.
  - **`MCAmebaQ`, en cada cuadro:**
    - con `BakePhase` 0: rota A←B←C←A y dibuja el esqueleto + `Clock` del horneado;
    - franja = `BeginDrawCanvasToRenderTarget(C)` + `Canvas|DrawMaterial(MIDBake, (0, fase·128/N), (256, 128/N))` + `End`; con N = 1, un Draw Material entero;
    - `Blend` = fase/N; `Clock` de las motas = `ShapeClock`;
    - fase+1 mod N.
  - `MCAmeba` elige la rama Q o la vieja; las dos respetan `PerfNoAmeba`.
  - **`MCWriteMasas`:** `AdvancePulseCm` = fmod(`AdvanceCm`, max(`PulseGapCm`, 50)) y `PulseGapCm`, a las 7 capas en cada cuadro.
- **`BP_MindPerf_SC`:** 8 fases; la 8 es **`ameba_vieja`** (`AmebaQ` false en caliente: la vieja visible y con esqueleto, la Q oculta). Las demás fases usan la Q. `medir_mindperf.sh` pasa a `NFASES` 8 y `parse_mindperf.py` suma `ameba_vieja`.
- **PIE (Test_V7Mind):**
  - **N = 8:** `BakeN` 8 en el log (`MINDCLARO: ameba Q horneada en A B C, BakeN=8`); la fase avanza (7) y los RT rotan (`RTA` = C, `RTC` = B); la malla es `SM_AmebaQLite_SC`.
  - **N = 1:** la ameba sale idéntica. **Ninguna franja de basura en ninguno de los dos.**
  - **Capturas** (`VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`):
    - `tk53_ameba_n8_vp.png` y `tk53_ameba_n1_vp.png`: la ameba de cerca, cuerpo, brazos con bulbos y el contorno de motas. Comparadas con `preview/ameba_quest_completa_vs_ligera.png`: el mismo material de dos colores, y la Ligera se ve lisa a esa distancia;
    - `tk53_frente_n8_vp.png`: el frente, comparado con `preview/lab_front.png`.
  - **MINDPERF** con `ForcePerf` y fases de 1,5 s: las **8 líneas**, `fase=1 todo` … `fase=8 ameba_vieja`, y vuelve a empezar. En `ameba_vieja` se leyó `AmebaQ` false, la vieja visible y la Q oculta.
  - **Log:** 0 `Accessed None`, 0 errores de Blueprint y 0 de shader. Los únicos "Error:" son `GetCurrentLevel … play mode`, de una llamada de herramienta durante el PIE.
- **Devolución:**
  - `Test_V7Mind` abierto, guardado y limpio (16 actores);
  - instancias vueltas a los valores por defecto (`BakeN` 8, `AmebaQ` true, `MallaCompleta` false, `PulseGapCm` 800; banco `ForcePerf` false, 10 s / 2 s), releídas.
- **Pendiente:** medir en el visor (N = 1 → C1 → elegir N), el canvas parcial en el Quest (en PIE conserva las filas) y la malla completa (no se probó en PIE).
