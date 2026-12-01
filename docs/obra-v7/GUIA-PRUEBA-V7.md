# Guía de prueba · Soul Charger V7

> Una página para la prueba de Beltrán (NAR, 2026-11-23, sobre `GUION-V7.md`, `estudio/TABLERO.md` y `DUDAS-BELTRAN.md`).
> **Construido** = el equipo lo hizo y corre en el humo. **Probado** = QA lo verificó. Lo que no está construido figura como *(falta)*.

## Abrir y dar Play
1. Abrir `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` (Content Browser → `SoulCharger/ObraV7`).
2. **VR Preview** con el visor puesto. Arranca desde el negro, como la Obra.
3. Para saltar a un momento: en el outliner, `Obra_V7` → categoría **Debug** → `DebugStart`. Los puntos son los de la Obra:
   - `1` Hall · `2-9` pasos del Hall;
   - `10-14` Entering · `20-24` Recognizing · `30-34` Loving · `40-44` Attracting · `50-54` Surrounding;
   - `60` última carga · `61` regreso · `62` resultados · `63` SHARE · `64` créditos.

   🔴 Al terminar, dejarlo en **−1**.
4. En el panel Levels aparecen niveles de la Obra (`Test_*`) colgados del persistente: no cargan en juego, se pueden ignorar.

## Qué cambió frente a la Obra, de punta a punta
| Momento | Qué vas a ver | Estado |
|---|---|---|
| Llegada | Mismo viaje y mismas voces. **Hall2** se ilumina al acercarnos (3 s, tu `FadeSeconds`). **Sin timbre**: una pausa frente a la puerta, que se abre sola | construido · probado en PIE |
| Entrada | Al cruzar la puerta, **dos olas de luz** suben por los anillos (0 s y 2,4 s) | construido · probado en PIE |
| Adentro | Alma, sensor, elección, explicación y HUD como hoy. **Sin baldosas**: los cinco títulos de etapa aparecen de a uno (D5) | construido |
| Alma | **Alma Lab** es ahora el Alma de la obra, en todas sus apariciones. Al irse suena su exhale; al entrar y al viajar queda muda | construido · falta revisión y prueba |
| Salida del Hall | *"Follow me"*: aparece el **portal** del otro lado de la base, Alma entra, avanzamos, todo se funde a un **blanco cálido** que pasa al color de Entering, y después el título como hoy | construido (portal estático, sin armado) · caminata medida: 1,0 m/s |
| Etapas | Entering, Recognizing y Surrounding: como la Obra, con sus mismos tiempos | como la Obra |
| Loving | **La corriente** (`Test_Mind_Drift`), como la aprobaste el 11-20: amebitas con palabras; al mirar una, su palabra queda bajo tu ameba y la hace crecer. ~92 s. Voces de la Obra (`VO_20`, `VO_22`, `VO_23`, `VO_23b`). Sin panel | *(falta: INT, TK-34)*; hasta entonces se ve la Mind con EEG |
| Attracting | **El hang** (`Test_Attract_ContraluzV4`), como lo dejó la V6: sube frente a ti, *"Strike a note…"*, llamada y respuesta, coda de 36 s con tu melodía llegando al frente, y el hang se va rápido. 95 s de práctica. Voces: tus mezclas donde existen; `V6_41/42/43` donde no (D35) | *(falta: INT, TK-30)*; hasta entonces se ve el secuenciador |
| Final | Última carga → negro → **ya estamos adentro**, frente a los resultados (sin puerta ni caminata), con *"As you gently return…"* | construido |
| Salida final | Después de SHARE / DON'T SHARE: **portal → blanco → noche** → constelación y créditos. En SHARE el alma entra primero al portal | construido · falta la prueba de cabeza |

**Huecos de la ola 2** (si no se llega, se ve la pieza de la Obra):

| Pieza | Estado |
|---|---|
| Sensor v4 | *(falta)* |
| Mando v2 | *(falta)* |
| Paleta "terrazas" | *(falta)* |
| Contenedor + HUD2 | *(falta)* |
| Shader de Alma Lab en las almas del Hall | *(falta)* |
| Panel de instrucciones | *(falta)* |
| Armados de los objetos | *(falta)* |
| Metaball verificado | *(falta)* |

## Qué mirar en cada pieza nueva
- **Hall2.** ¿La cápsula y su título se leen enteros desde la parada frente a la puerta? ¿La luz se siente gradual? ¿Las olas se notan sin ser un show?
- **Títulos de etapa sin baldosas.** ¿Se leen alrededor de la base y en orden?
- **Alma Lab.** ¿Aparece y se va donde y cuando la Alma de hoy? ¿Reacciona a cada voz? ¿Nunca se ven dos Almas? ¿El exhale de salida suma o molesta?
- **Portal y blanco.** ¿El portal queda bien ubicado (D22)? ¿El blanco encandila? ¿El paso del blanco al color de la etapa es suave? ¿Algo sigue el giro de la cabeza? (No debería: solo el HUD.)
- **Final directo.** ¿El negro se abre sin salto? ¿*"As you gently return…"* llega con la ameba saliendo, antes de los resultados?
- **Loving (La corriente).** ¿Se entiende que hay que mirar las amebitas, sin panel? ¿`VO_20` (*"…your brain activity"*) suena falsa sin banda (D37)? En resultados, ¿la ventana de calma muestra tu calma de Loving, y queda vacía si no hay datos (nunca una muestra)?
- **Attracting (el hang).** ¿Se entiende tocar con la punta sin fantasma, solo con la voz y el panel? ¿La melodía llega al frente con *"Listen… this is your melody"*? ¿Las voces de la V6 (`V6_41/42/43`) desentonan junto a tus mezclas (D35)?
- **Sonidos nuevos de los objetos** (los tuyos, TK-33). Cada uno reemplaza al de hoy, no se suma:
  - sensor: `BreathSensorIn` al aparecer en Entering y `BreathSensorOut` al irse en Recognizing;
  - mando: `MotionControllerIn` al tomarlo en el Hall; en los rigs, `In`/`Out` con el armado;
  - paleta: `PaletteIn` / `PaletteOut`, con los clics de siempre.

  ¿Suenan en el instante del objeto? ¿Nunca dos a la vez? (Cuando el mando se vuelve sensor suena solo el del sensor.)
- **Salida final.** ¿El alma que entra al portal en SHARE se lee como despedida? ¿La bajada del blanco a la noche es cómoda?

## Lista de cotejo
- [ ] Arranca del negro y llega al Hall sin errores
- [ ] Hall2 se ilumina al acercarnos; sin timbre; la puerta se abre sola
- [ ] Dos olas de luz al entrar
- [ ] Los cinco títulos de etapa se leen (D5)
- [ ] Alma Lab en el Hall y en las cinco etapas, sin doble Alma
- [ ] Portal → blanco → Entering con su título legible (D11)
- [ ] Ningún objeto, velo ni título sigue el giro de la cabeza (solo el HUD)
- [ ] Las cinco etapas cierran solas (Attracting por su coda, no por el tope de seguridad)
- [ ] Loving es La corriente: las amebitas llegan, mirar una deja su palabra bajo tu ameba, cierra sola
- [ ] Attracting es el hang: sube, responde, la melodía llega al frente, se va rápido, vuelven las manos
- [ ] Última carga → negro → resultados adentro, sin caminata
- [ ] SHARE: el alma entra al portal; portal → blanco → noche → créditos
- [ ] DON'T SHARE: lo mismo, sin el alma
- [ ] Sensor, mando y paleta suenan con tus sonidos nuevos, uno por evento (la paleta, solo si entró la nueva)
- [ ] Créditos oficiales completos; vuelve a empezar solo
- [ ] `DebugStart` de vuelta en −1

**Dudas para responder mientras pruebas** (una palabra alcanza; detalle en `DUDAS-BELTRAN.md`):
- D5: títulos sin baldosas
- D6: protoamebas
- D7: altura de Alma
- D8: olas
- D11: blanco y título
- D13: `sheen`
- D21: panel
- D22: lugar del portal
- D23: motas del Hall
- D30: Alma entra y se va en 1,8 s
- D35: voces del hang
- D37: Loving con La corriente (voz de presentación, ventana de calma)
