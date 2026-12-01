# TK-33 · ANI · sonidos nuevos de aparición y desaparición de los objetos (pedido de Beltrán, 14:15)

## Plan
- **Pedido:** los 6 wav de `C:\Users\beltr\Desktop\Soul Charger - Modelos nuevos\FX\` suenan cuando aparece y cuando se va cada objeto nuevo, en el mismo evento que su animación. **Un sonido por evento:** cada uno **reemplaza** al de hoy en la copia V7, no se suma. Los clics de la paleta no se tocan. Panel, contenedor, HUD2 y portal no cambian.
- **Riesgo:** B (assets nuevos en `ObraV7/Audio/Objetos/` y datos de instancia del `BP_UserToolV7_SC`).
- **REV: APROBADO CON NOTAS** (`notas/REV.md` l. 459), todas incorporadas:
  - **T33-a** · `ArmSonido` no suena con el puente (`bSeguirAparicion`), aunque se llenen `SonidoIn`/`SonidoOut`. Nunca dos sonidos.
  - **T33-b** (decide el director) · el sensor del Hall (`hall_sensor`, `BP_BioSensorArt_SC` en `V7_Hall`) también pasa a `BreathSensorIn_SC`/`BreathSensorOut_SC`, por dato de instancia de su `Appear`. El mismo objeto suena igual en todas partes.
  - **T33-c** · en V7-302, el mando del UserTool lleva `SonidoOut` None (el paso a sensor ya suena). Escrito en el tracker de `BPC_ArmadoV7_SC`.
  - **Del director** · `ToolApply` se confirma en el grafo vivo del padre (solo lectura, `BP_UserTool_SC` no se guarda): un solo caso por cambio de modo (1 `MandoSound`, 2 `Appear.Appear`, 3 `Appear.Vanish`).
  - **T33-d** · NAR actualiza la tabla de sonidos de `GUION-V7` §8 (traspaso en `notas/ANI.md`).
- **Fuentes:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/tk33/` (`importar_fx.py`, `tk33_sonidos_mcp.py`) y `src/ani/armadov7_src.dsl` (`ArmSonido`).

### 1 · Importación, sin procesar
`importar_fx.py` copia los wav **byte a byte** (se verifica el SHA-1) a `VR_Test/Content/SoulCharger/ObraV7/Audio/Objetos/` y el editor los importa solo (gotcha 434). Nada de loudnorm, filtros ni recortes. Los 6 son 24 bits, 48 kHz y estéreo; el proyecto ya importó wav de 24 bits (`SND_Demo_AmbBreath`).
| Origen | Asset | Duración |
|---|---|---|
| `BreathSensorIn.wav` | `BreathSensorIn_SC` | 3,50 s |
| `BreathSensorOut.wav` | `BreathSensorOut_SC` | 3,13 s |
| `MotionControllerIn.wav` | `MotionControllerIn_SC` | 3,38 s |
| `MotionControlerOut.wav` (una sola l en el original) | `MotionControllerOut_SC` | 3,00 s |
| `PaletteIn.wav` | `PaletteIn_SC` | 2,75 s |
| `PaletteOut.wav` | `PaletteOut_SC` | 2,88 s |
Configuración de reproducción copiada de `Tomado` (el sonido de objeto de hoy): `attenuationSettings` (`ATT_Objeto_SC`), `soundClassObject` y `loadingBehavior`. No toca el audio. Nota: los sonidos duran 2,75-3,5 s y el armado 1,5 s: arrancan juntos y el sonido sigue después. La regla de Beltrán es que ninguna animación espera a un sonido.

### 2 · Dónde y cuándo suena cada uno (P0, vía vieja `BPC_AppearLuz_SC`)
| Objeto | BP (copia V7) | Evento | Sonido de hoy → nuevo |
|---|---|---|---|
| Sensor aparece | `BP_UserToolV7_SC` (instancia colocada), componente `Appear` (`BPC_AppearLuz_SC`) | `ToSensor` (Entering `StageIntro` + 1,5 s) → `Appear.Appear` | `AppearSound` `ProtoSelect` → **`BreathSensorIn_SC`** |
| Sensor se va | ídem | `Release` (Recognizing `StageOutro`) → `Appear.Vanish` | `VanishSound` `VR_shep_scale_down_02` → **`BreathSensorOut_SC`** |
| Mando aparece (en la mano, Hall) | `BP_UserToolV7_SC`, variable `MandoSound` | `ShowMando` | `Tomado` → **`MotionControllerIn_SC`** |
| Mando se va (se vuelve sensor) | — | `ToSensor`, el mismo cuadro en que el sensor aparece | **ninguno**: un sonido por evento, ya suena `BreathSensorIn_SC` |
| Sensor del Hall aparece / se va (T33-b) | instancia `hall_sensor` (`BP_BioSensorArt_SC`) en `V7_Hall`, su `Appear` | `HallSpawnSensor` → `Appear` | `ProtoSelect` → **`BreathSensorIn_SC`** · `VanishSound` → **`BreathSensorOut_SC`** |
| Paleta aparece / se va | `BP_DrawPaletteV7_SC` (la hija que construye MEC en TK-18b), su `Appear` | `TourWake` / `StageOutro` de Surrounding | `AppearSound` `VR_shep_scale_up_02` → **`PaletteIn_SC`** · `VanishSound` `VR_shep_scale_down_02` → **`PaletteOut_SC`**. Los clics (`SelfGlow`/`ApplyState` y sus sonidos) no cambian |
- Se escribe en la **instancia** del `BP_UserToolV7_SC` de cada nivel V7 que lo tenga (peldaño 1). La plantilla del componente vive en el padre `BP_UserTool_SC` (`Appear_GEN_VARIABLE`), que no se toca. Cada propiedad va en su propia llamada y se relee.
- **Paleta:** hoy la paleta V7 todavía no existe (TK-18b de MEC). Los dos sonidos se ponen en su hija cuando se construya (traspaso a MEC). Si la paleta nueva no entra, la paleta de hoy queda con sus sonidos de hoy: es del plugin `SC_Draw`, que no se toca.
- **Mando de los rigs** (Attracting, resultados, dibujo): hoy aparece sin sonido. Su "se va" (`MotionControllerOut_SC`) y su aparición en los rigs entran con el armado P1 (V7-302), en modo directo (abajo). En P0 no hay evento de aparición en los rigs donde ponerlo sin tocar sus grafos.

### 3 · Con el armado (P1): `BPC_ArmadoV7_SC`
- Dos perillas nuevas: **`SonidoIn` / `SonidoOut`** (SoundBase, None por defecto) y una función **`ArmSonido`**, llamada al principio de `Armar()` y `Desarmar()`. Suena solo si el pedido cambia de estado (armar desde desarmado o desarmando; desarmar desde armado o armando), en la posición del dueño, en el mismo cuadro en que arranca la animación (1,5 / 1,2 s).
- **Un sonido por evento:**
  - **modo directo** (mando de los rigs, contenedor, panel, portal): suenan `SonidoIn`/`SonidoOut` si se asignan (para el mando, `MotionControllerIn_SC`/`MotionControllerOut_SC`);
  - **modo puente** (sensor, paleta, HUD): suena el `AppearSound`/`VanishSound` del `BPC_AppearLuz_SC` del dueño (sección 2) y `SonidoIn`/`SonidoOut` quedan en None.
- Cambio en el turno: agregar las 2 variables (`bp_builder_v7_mcp.py` con `out/ani/armadov7_spec.json`, idempotente) y vaciar y escribir `ArmSonido`, `Armar` y `Desarmar` (`writer_v7_mcp.py` con `out/ani/armadov7_dsl_tk33.json`). Ningún otro grafo cambia.

### Pasos del turno (con TK-05b y TK-25)
1. `python importar_fx.py` (copia con turno). Esperar los 6 `exists` en `/Game/SoulCharger/ObraV7/Audio/Objetos/`.
2. Con `Test_QuestCtrl`: componente (paso 3 de arriba), compilar, `read_graph_dsl` de `ArmSonido`, guardar `BPC_ArmadoV7_SC`.
3. Leer `ToolApply` vivo de `BP_UserTool_SC` (`read_graph_dsl` a `out/ani/tk33_toolapply.txt`; no se guarda el padre).
4. Por cada nivel V7 con `BP_UserToolV7_SC` y en `V7_Hall` (sensor del Hall) (`is_dirty` → `load_level`): `tk33_sonidos_mcp.py` con `SECO = True`, comparar, `SECO = False`, releer y guardar el nivel con su ruta. Guardar los 6 SoundWave con sus rutas.
5. Prueba: PIE del ensayo de `V7_Entering` (el sensor aparece) y de `V7_Recognizing` (se va). Log de audio: `GetLogEntries` con el nombre del asset (`LogAudio` / `ActiveSound`) en el cuadro del evento; `Accessed None` = 0. En TK-05b, con `SonidoIn`/`SonidoOut` asignados en la instancia de prueba, el sonido sale en el mismo cuadro que `ARMADO …: armar`.
- **Duración:** 20 min.
- **Vuelta atrás:** las propiedades de instancia a sus valores de hoy (anotados en `out/ani/tk33_<nivel>_seco.json`); los assets nuevos no los usa nadie más.

## Prueba en seco (sin editor, 14:30)
`python importar_fx.py --dry`: los 6 archivos se leen (2 canales, 24 bits, 48 kHz, 2,75-3,5 s), destinos libres, SHA-1 anotados. `build_armadov7.py spec/dsl`: 31 variables, 17 funciones; `ArmSonido` expande sin macros. `tk33_sonidos_mcp.py` tiene modo `SECO` (solo lectura).

## Acta (14:56-15:01, sin PIE por orden del director)
- **Al empezar:** `L_SoulCharger_V7` (MAT), limpio, PIE no.
- **(1) Importados** los 6 wav, copia byte a byte (SHA-1 igual), en `/Game/SoulCharger/ObraV7/Audio/Objetos/`: `BreathSensorIn_SC` 3,5 s · `BreathSensorOut_SC` 3,125 · `MotionControllerIn_SC` 3,375 · `MotionControllerOut_SC` 3,0 · `PaletteIn_SC` 2,75 · `PaletteOut_SC` 2,875. Configuración de reproducción copiada de `Tomado`: `ATT_Objeto_SC` y `ForceInline` (releído). El audio no se tocó.
- **(2) Sensor del UserTool** (`L_SoulCharger_V7`, `BP_UserToolV7_SC_C_0.Appear`): `AppearSound` `ProtoSelect` → `BreathSensorIn_SC`, `VanishSound` `VR_shep_scale_down_02` → `BreathSensorOut_SC` (releído). **Sensor del Hall** (`V7_Hall`, `BP_BioSensorArt_SC_C_0` "Sensor", `hall_sensor`): **hoy su `Appear` no tenía sonido (None/None)**; por la decisión del director (T33-b) pasa a `BreathSensorIn_SC`/`BreathSensorOut_SC` (releído; actores 71 → 71).
- **(3) Mando en la mano del Hall:** `MandoSound` `Tomado` → `MotionControllerIn_SC` (releído).
- **(4) `BPC_ArmadoV7_SC`:** `SonidoIn`/`SonidoOut` (None) + `ArmSonido` con la guarda del puente (T33-a); `Armar`/`Desarmar` la llaman al principio. Id real `Audio|PlaySoundatLocation` (con `at` minúscula). Escrito `ok`, relectura correcta, compila sin errores, guardado.
- **No hecho:** la paleta (espera TK-18b de MEC; traspaso en `notas/ANI.md`) · `ToolApply` vivo (paso 3: no hizo falta escribir nada en el padre y el tiempo era para lo pedido; queda para la próxima lectura) · PIE (lo prueba Beltrán en el visor y después QA).
- **Guardado con rutas explícitas:** los 6 `SoundWave` · `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` · `/Game/SoulCharger/ObraV7/Maps/V7_Hall` · `/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC`.
- **Paquetes sucios:** ninguno mío. **Nivel abierto al devolver:** `L_SoulCharger_V7` (pedido), PIE detenido, `DebugStart` −1 y `Speed` 1 releídos.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk33_L_SoulCharger_V7.json`, `tk33_V7_Hall.json`.
