# TK-55 · INT · Test_V7Mind: que se sienta avanzar (análisis y plan, sin editor)

Beltrán: *"hay que hacer que la animación del entorno y las partículas nos den la sensación de que vamos avanzando"*. Hoy no se siente avance. La sesión Mind está desconectada; el director le dejó la pregunta.

## 1. Qué hace hoy `AdvanceCm` (leído en `ParaImportar/MindClaro/hlsl/ClaroWPO.hlsl` y `ClaroPS.hlsl`, LEEME §4/§6)
- **La geometría NO se acerca.** Las 7 capas son mallas fijas en el mundo. El LEEME §6.1 lo dice así: *"El mundo no se mueve: viajan hacia él el oleaje, las bandas de luz y las motas."*
- **En el WPO**, `AdvanceCm` solo **corre la fase de un patrón**:
  - `x = p0.x + adv` entra en el oleaje (dos ondas sobre la normal) y en el balanceo (`Sway`);
  - el patrón viaja hacia el espectador a 70 cm/s, pero cada vértice solo sube y baja sobre su normal. Por fórmula, la amplitud es **≤ 10 % del radio local y ≤ 3 % de la longitud de onda** (λ 4,6-16 m), o sea unos centímetros de una masa de metros;
  - lo que se ve es una respiración lenta de la superficie, no un desplazamiento.
- **En el PS**, `AdvancePulseCm` mueve las **bandas de luz**:
  - una cada `PulseGapCm` 800 cm, de `PulseWidthCm` 140, con `PulseAmt` 0,6, multiplicativa y solo del lado iluminado;
  - a 70 cm/s pasa **una banda cada ~11 s**: es suave y espaciada.
- **Por qué no se lee como avance:**
  - el avance se percibe por el **paralaje**: lo cercano pasa rápido a los costados y lo lejano casi no se mueve. Acá ninguna masa cambia de lugar, así que el paralaje es cero;
  - el único flujo visible es una ondulación de pocos cm y una banda cada 11 s;
  - las motas no viajan: en nuestra copia `bTravel` está en **false** (en Drift lo prende el director de Mind con `MdTravel`). Lo que se mueve es la deriva lateral de la corriente (`currentSpeed` 2,5, `currentYaw` 20, `driftVel` ≈ (−20, 2,7, 1,9) cm/s), sin relación con los 70 cm/s del claro.

## 2. Las motas: lo que trae `BP_FluidMedium_SC` (los valores copiados de Drift, `out/tk51_fluido_drift.json`)
- **Viaje:**
  - `bTravel` (false aquí);
  - `travelSpeed` 25 cm/s;
  - `travelYaw` −180 y `travelPitch` 0: hacia −X, de frente hacia la cabeza (+X es el frente). Justo lo que hace falta;
  - `travelEase` 4 / `travelEaseOut` 2: rampa de entrada y de salida;
  - `travelVel` lo calcula el BP: (−25, 0, 0).
- **Corriente:** `currentSpeed` 2,5, `currentYaw` 20, `currentPitch` 8, `meander` 35, `turbulence` 0,45, y `flowAmp`/`flowScale`/`flowSpeed`.
- **Tres capas** con paralaje propio por profundidad:
  - `MotesNear`/`Mid`/`Far`;
  - `nearSize` 0,45 / `midSize` 1,3 / `farSize` 6;
  - `nearAlpha` 0,45 / `midAlpha` 0,45 / `farAlpha` 0,35;
  - `moteBright` 0,75 y `moteSparkle` 0,08;
  - `streakTime` 0: sin estelas, y así se queda (Beltrán: nada de rayas).
- **No tenemos la fuente del fluido** (es de `Mind/`, no se toca). Que `travelSpeed` se lea en cada cuadro se verifica en PIE: se cambia en caliente y se mira `travelVel`.

## 3. Propuesta, barata para el Quest (Mind va a 72 con la GPU al límite)
**A · Motas que vienen de frente (el cambio más fuerte y casi gratis: no agrega píxeles).**
- En la instancia del fluido de `Test_V7Mind`:
  - **`bTravel` true** y `travelYaw` −180 (ya está): las motas pasan junto a la cámara de frente, con el paralaje natural de las 3 capas;
  - `currentSpeed` 2,5 → **1,0**, para que la deriva lateral no tape la dirección del viaje.
- **Un solo escritor de la velocidad:** `BP_MindClaro_SC` escribe en cada cuadro `Motes.travelSpeed` = `AdvanceSpeed` · (1 + `ActAdvance`·ca) · `MotasFactor`.
  - Así las motas y el claro van a la **misma** velocidad y aceleran juntos con la actividad;
  - usa la referencia `Motes`, que hoy no está enlazada (falta enlazarla);
  - solo si el fluido no la escribe por su cuenta.
- **Densidad cerca de la cámara:** `nearAlpha` 0,45 → **0,6**, el resto igual. Es solo opacidad: no agrega partículas.

**B · Bandas de luz más legibles** (el mismo costo de PS; solo valores):
- `PulseGapCm` 800 → **450**: una banda cada ~6,4 s a 70 cm/s. La escribe el BP (TK-53d).
- `PulseAmt` 0,6 → **0,8**. La escribe el BP.
- `PulseWidthCm` 140 → 110: es del material (MAT).

**C · Oleaje:** `SwellAmt` 1,5 → **2,0** (la escribe el BP). La fórmula ya acota la amplitud por radio y por λ, así que no aparecen crestas. Con eso la ola que viaja se ve más.

**D · Velocidad:** `AdvanceSpeed` 70 → **90 cm/s**, como punto de partida para probar. El riesgo principal es el mareo sentado (LEEME §6.1). Si marea, vuelve a 70.

**Perillas para Beltrán** (en `BP_MindClaro_SC`, categoría 5-Avance, todas en vivo):

| Perilla | Inicial | Qué mueve |
|---|---|---|
| `AdvanceSpeed` (VelocidadAvance) | 90 | el claro, las bandas, el oleaje y las motas |
| `MotasFactor` | 1,0 | velocidad de las motas ÷ la del claro: 1 = juntos; >1 = las motas más rápidas, más sensación de viento |
| `MotasViajan` | true | prende o apaga el viaje de las motas |
| `PulseGapCm` | 450 | cada cuánto pasa una banda |
| `PulseAmt` | 0,8 | cuánto se nota la banda |
| `SwellAmt` | 2,0 | la ola que viaja |

## 4. Lo que solo resuelve el shader (pedido para MAT o para la sesión Mind)
- **Paralaje real de las masas (lo que de verdad da "avanzar"):** que las capas **se acerquen y pasen a los costados**, cada una a su velocidad: Near y Floor rápido (×1), Mid ×0,6, Drops ×0,8, Far y Shell casi quietas (×0,1-0,2).
  - **Hace falta una malla periódica en X por capa** (la generación en Blender con repetición, que es de la sesión Mind) y, en `ClaroWPO`, una traslación `−fmod(adv·k_capa, L_capa)` con el corte escondido en la niebla, detrás del asiento o a más de 30 m.
  - Las mallas de hoy no son periódicas: moverlas mostraría el final.
  - **Costo:** es solo WPO (una suma y un `fmod`); la geometría es la misma.
- **Alternativa más simple, si no hay mallas periódicas:** solo el **suelo** como cinta (`Floor` con UV de avance y "olas" de montículos que pasan por debajo). Son las capas que más paralaje dan.
- **El oleaje que viaja,** con más amplitud en las capas cercanas (un `SwellAmt` por capa) en vez de uno global.

## Plan de turno (cuando el director lo dé; reglas del crash)
1. **Fluido en `Test_V7Mind`:** `bTravel` true, `currentSpeed` 1,0, `nearAlpha` 0,6; enlazar `BP_MindClaro_SC.Motes`. Guardar.
2. **`BP_MindClaro_SC`** (con un nivel neutro): perillas `MotasFactor`/`MotasViajan`; en `MCMotes`, `travelSpeed` y `bTravel` cada cuadro (`Class|BPFluidMediumSC|SetTravelSpeed`). Defaults: `AdvanceSpeed` 90, `PulseGapCm` 450, `PulseAmt` 0,8, `SwellAmt` 2,0. Compilar y guardar.
3. **PIE:**
   - leer `travelVel` del fluido (≈ −90·factor en X);
   - capturas desde la cabeza a t y t+1 s (las motas cerca se desplazan hacia la cámara);
   - MINDPERF sin cambios de costo (los valores no agregan píxeles).
4. **Visor (Beltrán):** mareo, sensación de avance y 72 fps.

## Acta
**10:15–10:27 · fase A aplicada (sin tocar shaders).**
- `BP_MindClaro_SC` (con `Test_QuestCtrl`): variables nuevas `MotasFactor` (1,0) y `MotasViajan` (true), categoría **5-Avance**, editables; defaults `AdvanceSpeed` 90, `PulseGapCm` 800 → **450**, `PulseAmt` 0,6 → **0,8**, `SwellAmt` 1,5 → **2,0**. `MCMotes` reescrita (`src/tk55/dsl/MCMotes.dsl.txt`): cada cuadro `SetTravel(MotasViajan)` y `SetTravelSpeed(AdvanceSpeed × (1 + ActAdvance·Ca) × MotasFactor)`. Compilado y guardado.
- `Test_V7Mind` (17 actores antes y después): instancia del claro con los mismos valores; fluido `BP_FluidMedium_SC_C_0`: `CurrentSpeed` 2,5 → **1,0**, `NearAlpha` 0,45 → **0,6**. Guardado.
- **PIE:** el fluido toma `bTravel` true, `TravelSpeed` 90, `TravelVel` (−90,0,0) (de frente: la cabeza mira a +X). **En caliente:** `MotasFactor` 2 en PIE → `TravelSpeed` 180 / `TravelVel` −180 al cuadro siguiente; vuelto a 1 (solo PIE). 0 `Accessed None`.
- **Capturas** (`VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`): `tk55_frente_t0_vp.png` (el frente), `tk55_motas_ab.png` (dos cuadros a ~1 s, reloj 6,30 → 7,32), `tk55_motas_zoom.png` (detalle con contraste: las motas cambian de lugar y el oleaje 2,0 mueve las masas).
- **Ojo:** en las capturas de escritorio las motas se ven finas y pocas; el "pasan junto a la cámara" se juzga mejor en el visor. MINDPERF no se corrió (los valores no agregan píxeles; las motas cercanas a 0,6 sí suman un poco de mezcla).
- **Perillas para Beltrán** (detalles del claro): 5-Avance → `AdvanceSpeed` (velocidad del avance, cm/s), `MotasFactor`, `MotasViajan`, `PulseGapCm` (separación de bandas), `PulseAmt` (intensidad de bandas); 4-Movimiento → `SwellAmt` (oleaje). No se renombraron (otras funciones las leen por nombre).
