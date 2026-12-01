# TK-43 · QA · prueba del modo goma (TK-42 de MEC) moviendo la PALETA

## Plan
- **Objetivo:** verificar TK-42 en `Test_V7Objetos`. Moviendo los grips, MEC no logró que la perla cayera sobre la tecla ERASER. Aquí se mueve la **paleta**: se calcula su transformada para que la perla del mando R quede en el centro de cada zona.
- **Riesgo:** B. Solo lee. Escribe únicamente en el mundo del PIE (grips, `Base0`/`Base4` y la posición del actor de la paleta), que se descarta con el `StopPIE`.
- **Turno:** después de ART y MEC con el orb A, hacia las 21:10. Unos 15 min.
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/qa/corto/goma.py` (+ `goma_min.py` para pegar). Llamadas cortas, return plano.

### Cómo pone la perla en la zona
- Las zonas de TK-18b están en cm del modelo, en el marco de `PiezasRaiz` del arte (`BP_DrawPaletteV7_SC`), el mismo que usa `Paleta`; la escala y el espejo van dentro. Centros:
  - ERASER (0; −12,2; z 5,4);
  - Brush2 (3,291; 7,991; z 3,35);
  - Color1 (−2,788; −0,422; z 4,25);
  - "fuera": 15 cm sobre el ERASER.
- **Lazo cerrado** (hasta 5 pasos):
  1. Se lee la perla (`Punta` del lab) en ese marco.
  2. Se calcula dónde está hoy en el mundo el centro de la zona.
  3. Se traslada el actor de la paleta (de mundo, sin girar) en la diferencia.
  4. Se repite hasta quedar a 0,3 cm o menos.
  Así no importa cómo cuelga la paleta de `PalAncla` ni el espejo: se mide en el mismo marco que la lógica.
- **Probado en seco a las 20:35** contra un PIE simulado, con la paleta girada y en los dos lados (escala X de `PiezasRaiz` +0,635 y −0,635): converge en todos los pasos y la secuencia da los estados esperados.

### Secuencia y criterios
`StartPIE` → `preparar` (los dos objetos tomados y armados) → `ir` fuera → **erase** → fuera → **brush2** → fuera → **erase** → fuera → **color1**. Captura de la ventana (`grab_ventana.py`) en erase, brush2 y color1.

| Paso | Tiene que dar |
|---|---|
| erase | `bModoGoma` true · `SelectedBrush` −1 · `OrbR` visible · `HoverUndo` true |
| brush2 | `bModoGoma` false · `OrbR` oculto · `SelectedBrush` 2 |
| color1 (desde la goma) | `bModoGoma` false · `SelectedBrush` = el de antes de la goma (`BrushAntes`, 2) · `SelectedColor` 1 |
| cada cambio | una línea nueva en `LogBlueprintUserMessages` con "LAB CLIC" o "LAB GOMA" (`GetLogEntries` antes y después de cada paso) |
| fuera (control negativo) | `HoverUndo` false, `HoverBrush` −1 y `HoverColor` −1 |

**Si el lazo no converge, ese paso no vale**, y lo digo como problema de la prueba, no como FALLA de MEC.

## Acta (20:43 a 20:51)
- `Test_V7Objetos`, la paleta en la izquierda y el mando R en la derecha, los dos armados (`Est0`/`Est4` = 2, Punta = `SM_Mando2Perla_SC`). Orb A de MEC: `OrbR` (cuerpo) + `OrbRCara` (cara). El lazo llegó en todos los pasos en 1 movimiento (error 0,0 cm en el marco de `PiezasRaiz`).
- Estados leídos en PIE, 0,6-0,7 s después de llegar a cada zona:
  | Paso | bModoGoma | SelectedBrush | BrushAntes | OrbR | Veredicto |
  |---|---|---|---|---|---|
  | fuera (al empezar, negativo) | false | 1 | 0 | oculto, escala 0 | PASA (sin hover) |
  | **erase** | **true** | **−1** | 1 | **visible**, escala 1 (y `OrbRCara` visible) | **PASA** · `HoverUndo` true |
  | fuera | true | −1 | 1 | visible | sigue en goma, como debe (salir es solo con pincel o color) |
  | **brush2** | **false** | **2** | 1 | **oculto**, escala 0 | **PASA** |
  | erase (2.ª, con el lab lento) | true | −1 | 2 | visible | PASA |
  | brush2 → fuera → erase (3.ª, congelada a mitad del cierre) | true | −1 | 2 | escala 0,505 | captura de la mitad |
  | fuera | true | −1 | 2 | visible, escala 1 | — |
  | **color1** (desde la goma) | **false** | **2 (= BrushAntes)** | 2 | **oculto** | **PASA** · `SelectedColor` 1 |
- **Clics (log):** uno por cambio y ninguno en los "fuera". Seis cambios, seis líneas: `LAB GOMA on` 19.47.21 · `LAB CLIC pincel` 19.48.38 · `LAB GOMA on` 19.49.31 · `LAB CLIC pincel` 19.50.31 · `LAB GOMA on` 19.50.33 · `LAB GOMA off color` 19.51.04 (UTC). **PASA.**
- **Animación del orb:** con el lab a 0,02, la escala del orb fue 0,16 → 0,39 → 0,58 → 0,73 → 0,84 → 0,93 → 0,99 → 1,03 → 1,05 cada 0,8 s reales. Pasa un poco de 1: hay un rebote al cerrar. A 0,02, 5 s reales son 0,1 s de juego, así que el cierre real parece de ~0,1-0,15 s, no de 0,35. Es una observación para MEC; no la mido más fino.
- **Capturas** (para Beltrán, `caps/hoja_goma_orb.jpg`):
  - `caps/win/goma_orb_cerrado_rec.png`: orb cerrado sobre la perla del mando R, de cerca (cuerpo + cara, con la costura);
  - `caps/win/goma_orb_mitad_rec.png`: a mitad del cierre (escala 0,505, lab congelado), con la perla en la tecla ERASER y las dos piezas a medio cerrar;
  - `caps/win/goma_brush2_rec.png`: abierto, ya fuera de la goma: solo la perla sobre el pincel 2;
  - `caps/win/goma_color1_rec.png`: después del color 1.
  - Vistas completas: `caps/win/goma_erase.png`, `goma_brush2.png`, `goma_color1.png`.
- **Límite:** para tomar las capturas puse la perla en el centro de la tecla, a la altura de la zona, así que en la de la mitad queda medio hundida en la tecla. En el uso real la punta se acerca desde arriba.
- **Nivel:** `Test_V7Objetos` abierto, `is_dirty` falso, PIE detenido, nada guardado. Script extra: `src/qa/corto/goma_seq.py` (recorre varias zonas por llamada y congela el orb a mitad).
