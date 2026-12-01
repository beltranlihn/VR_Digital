# Proto Lab: las protoamebas, hijas de Alma

Laboratorio WebGPU de las cinco protoamebas que el usuario elige en el Hall. Misma base que `web/alma-lab/`:
abrir `http://localhost:8769/web/proto-lab/` (servidor `alma-lab` del `.claude/launch.json`) en Chrome o Edge.

## La idea
Las de hoy (`BP_ProtoSoul_SC` + `M_ProtoSoul`, copia del material viejo de Alma) tienen sus mismos problemas: translúcidas,
colores neón, la deformación solo en el borde. Acá son **hijas de Alma**:
- **Lo que heredan (pestaña Family)**: el cuerpo mate y opaco, la luz, la rampa de tres tonos, la **sombra índigo de Alma**
  (con un poco del tono de cada una: `Her hue in her shadow`), la banda lila del terminador, el borde y el relleno.
  Los valores de inicio son los del preset `TestAlma` de Alma.
- **Lo que es de cada una (pestaña Daughters)**: su tono pastel (Dawn rosa, Dusk lavanda, Sky celeste, Mist menta,
  Ember durazno), su semilla, su deformación, sus pétalos (lóbulos alrededor de su eje, con giro), si es alta o achatada,
  su flotar y **su nota**: todos los sonidos suenan con su altura (pentatónica 0, 2, 4, 7, 9 semitonos).
- **Alma** flota detrás, como madre (se puede apagar), y puede hablar (`V6_05`, "choose the soul…") con su reacción de TestAlma.

## Lo que se prueba
| Momento | Qué pasa | Sonido |
|---|---|---|
| Aparecen | una tras otra (Bloom, Rise o Gather) | `Proto_Appear`, con la nota de cada una |
| Hover (apuntar) | sube, crece, se despierta la piel, el color se intensifica (nunca cambia), las otras retroceden un poco | `Proto_HoverOn` / `Proto_HoverOff` |
| Select (clic) | pulso, destello, anillos en la piel | `Proto_Select` |
| Las otras se van | en orden de cercanía (Sink, Drift, Pop o Scatter en motas) | `Proto_Dismiss` |
| Viaja | al centro (grande), a tu pecho (el HUD) o se queda | `Proto_Move` |
| Carga (clic en ella o C) | tiembla, se llena: el noise se acelera, late como un corazón cada vez más rápido, toma su color de carga, las partículas entran en ella; al final se libera (destello, anillos, motas) y sube un **nivel** (0 a 5: cada carga la deja más rica) | `Proto_ChargeRise` → `Proto_ChargePeak` |
| Hold | se queda cargando para ajustar el estado | |

**Flotabilidad**: cada una tiene su bob (cm y período), su balanceo y su fase. La posición la sigue un **resorte amortiguado**
("agua": rigidez en Hz y amortiguación), así que todo lo que la mueve (hover, viaje) llega con inercia y se asienta. Con la
velocidad se estira (volumen constante), deja una gota atrás y se inclina hacia donde va.

Teclas: **R** muestra las cinco · **1-5** elige · **C** carga · **H** hold · **Espacio** Alma habla · arrastrar = mirar.

## Paso a Unreal
1. **Un material maestro de la familia** (`M_ProtoSoulV2`, Unlit + Opaque) con el mismo cuerpo que el de Alma nueva
   (ver `web/alma-lab/README.md`): `waves6` + warp en WPO, normales recalculadas, rampa mate con `LightDir`.
   Lo propio de la protoameba (`shaders.js`): pétalos (`form`: cantidad, profundidad, giro, alto/achatado) y la carga
   (`ch`: llenado, latido, temblor; `ch2`: deformación y color de carga, nivel, hover).
2. **Cinco Material Instances**, una por hija, con sus valores (Scene and save → For Unreal: el JSON trae la familia,
   las cinco y el comportamiento, con nombres de Unreal y colores lineales; `ColShadowEffective` ya trae la sombra mezclada).
3. **El BP** escribe pocos escalares por cuadro: `HoverW`, `ChargeFill`, `HeartPhase` (integrada: el latido se acelera sin
   saltos), `ShapeClock` (integrada), `Level`, `Excite`, `Lift`, `Stretch`/`Lag`. Los tiempos de cada animación son curvas
   de `x = t/duración` en `main.js` (`stepBeing`) → Timelines.
4. **Flotabilidad**: el resorte de `stepBeing` en el Tick del BP (dos subpasos), sobre la posición del actor; el bob y el
   balanceo pueden quedar en el material como hoy (sumas de senos), escalados por el tamaño.
5. **Hover en VR**: la misma idea con el láser (o la mano) y histéresis (entrar a 1,15 del radio, salir a 1,45).
6. **Partículas**: una malla de quads con todo en el vertex shader (como `BP_AlmaAura_SC`): respiración, entrada en la carga y
   estallido. Pocas por hija (140) para el fill rate de Quest.
7. **Sonidos**: `Recursos/Audio/ProtoAmeba/SFX/` (estéreo, sin proceso). La nota de cada hija = `Pitch Multiplier` 2^(semitonos/12).
