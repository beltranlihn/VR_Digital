# E8 — El aliento de Breath en el Entorno Elegante: puntitos + estelas

Pedido de Beltrán (2026-11-22): traer las partículas que entran y salen de la boca en Breath. *"Funcionaban pero eran un poco simples, solo puntitos; se debiera sentir como aire que entra y sale de nuestra boca"*. De la propuesta aprobó SOLO la capa B (estelas), *"mezclada también con particulitas como la versión original"*.

## 1. Análisis de `BP_BreathAir_SC` (leído antes de construir)

Fuentes: tracker `BP_BreathAir_SC.md` y los shaders `.claude/skills/unreal-vr/scripts/hlsl/BreathAirVS.hlsl` / `BreathAirPS.hlsl`.

### La malla y el dibujo
- `SM_BreathAir_SC`: 2048 quads (768 de inhalar y 1280 de exhalar) en UNA malla, un draw call.
- Cada quad es una mota. Sus semillas van en UV1-UV3: lugar en la cinta, profundidad, punto del disco, corriente y fase.
- El VS calcula centro, alfa y tamaño **sin estado**. Lo que no se ve colapsa a tamaño 0.

### Dónde vive
- `AirMesh` cuelga de la **cámara del pawn**: la toma de `BP_BreathRig_SC.CamRef` con `GetActorOfClass` y le hace `AttachComponentToComponent` con Snap. El actor necesita el rig en el nivel, y ya está desde E7.
- Todo se calcula en el local de la cámara:
  - **La boca** = `MouthL` (`MouthFwd` 6 cm adelante, `MouthDown` 9 cm abajo).
  - **Un marco con retardo** (`LagM` y los ejes `LagA/LagR/LagU`, con `LagPos` 0,1 s y `LagRot` 0,25 s). Hace que lo emitido no quede pegado a la cabeza.

### Las trayectorias
- **Inhalar:**
  - Nacen en un volumen adelante: `InTilt` 24° bajo la mirada, 40-95 cm, cono 18° × 8°.
  - Viajan por una Bézier que pasa por un **foco** (`FocusDist` 34 cm, `FocusTilt` 16°) y terminan en la boca exacta.
  - Aceleran al llegar (`InAccel`) y giran un poco (`InSwirl`).
- **Exhalar:**
  - Pluma desde la boca, `OutTilt` 18° bajo la mirada, de 40 a 95 cm.
  - Frena (`OutDecel`), se abre (`OutSpread` 18°, `OutFlat` 0,45), sube apenas (`Buoy`) y tiene turbulencia (`Turb`).
  - El frente `Fout` la despliega desde la boca.

### Las señales
- Lee **solo `MPC_Breath`** (`Signed`, `On`). No usa `FlowIn/FlowOut`: tiene su propio transporte.
  - Velocidad de la respiración = `dS/dt` con tope (`VelMax`) y pasabajos (`VelTau` 0,15 s).
  - Modo inhalar / exhalar / pausa con histéresis (`VelEnter` 0,10 / `VelStay` 0,04).
- **Fases integradas** `Tin`/`Tout`: avanzan solo en su modo, a ritmo `InRate/OutRate`. Si el usuario sostiene el aire, el flujo se frena. Nunca tiempo × velocidad.
- **Envolventes:** `Ein`/`Eout` (`RiseTau` 0,3 / `HoldTau` 2,5 / `CrossTau` 0,5 s).
- **Presencia:** `Glob` (`GlobTau` 0,5 s), y se apaga solo con un giro de cabeza imposible (`TurnFade0/1` 400/800 °/s).

### Confort (por ojo)
- Invisible a menos de `NearMin` 22 cm del ojo; plena desde `NearFull` 45.
- Invisible por encima de −4° respecto de la mirada (`ElevMax`).
- Lo rápido en la vista se apaga (`SpeedFade` 90/180 °/s).
- Tamaño angular con tope y piso de 0,2°.

### La configuración de Test_Breath
- `Entering_Aire` hereda TODO del CDO: la instancia solo difiere en variables de estado (`Tin`, `Tout`, `Glob`…).
- Los ajustes de Beltrán del 09-29 viven en `MI_BreathAir_SC`: `InSpreadH` 18, `OutStart` 40, `PlumeLen` 95, `FrontLead` 6, etc.
- La etapa no le pasa valores: el aire se monta solo cuando encuentra el rig.

### Una nota sobre "fijo en el mundo"
- El aire original NO es fijo en el mundo: vive en el local de la cámara, con el marco con retardo como ancla.
- Sin estado no se puede guardar dónde nació cada partícula. El retardo es la aproximación:
  - la pluma nace en la boca exacta y se pasa al marco con retardo a lo largo de su vida (`bs = Mx + (Mg − Mx)·smoothstep(0, 0,6, s)`);
  - los ejes van con retardo.
- Se porta tal cual. La prueba de cabeza mide cuánto se lleva la cabeza a lo emitido.

## 2. Plan (porta, no reinventa)
- **Copias en `/Game/SoulCharger/EntornoElegante/`:** `BP_ElegAire_SC`, `M_ElegAire_SC`, `MI_ElegAire_SC`, `SM_ElegAire_SC`. Los originales de Breath no se tocan.
- **Mismas trayectorias, tiempos y valores** (el MI copiado lleva los ajustes del 09-29).
- **Las estelas van en la MISMA malla y el MISMO draw call.**
  - Una fracción de los quads (`TrailAmount`, por hash de la semilla) se dibuja como trazo y el resto como el puntito original (`DotAmount`).
  - El VS evalúa la trayectoria en `s` y en `s − Δs`, con `Δs = TrailSec · InRate/OutRate`. El trazo mide lo recorrido en los últimos `TrailSec` segundos: largo ∝ velocidad, y 0 si se sostiene el aire.
  - El quad se estira sobre la velocidad proyectada a la vista.
  - Perfil gaussiano: cabeza brillante, cola blanda, borde suave.
  - Al inhalar se afinan al entrar a la boca. Al exhalar se ensanchan con la pluma y se rizan con un curl suave: el `SinCurl` de las motas de Mind, con fase = `Tout`, así se frena en las pausas.
  - Sin estado y sin malla nueva: no hay que tocar `PushAir`, que empuja los 8 vectores en una función (gotcha 465).
- **Color:** `InColor`/`OutColor` del material ← `TintInhale`/`TintExhale` (D-Aliento), claros y translúcidos, en el tono de los colores de inhalar y exhalar de C-Respiracion. Nada oscuro.

## 3. Construido (2026-11-22)

**Actor y assets**
- `Elegante_Aire` (`BP_ElegAire_SC`) en (0, 0, 120). Pasan de 14 a 15 actores; no se sacó nada.
- En Play se monta en la cámara del pawn por el rig (log `AIRE: montado…`), igual que en Breath. Cero errores en PIE.
- Tracker: `BP_ElegAire_SC.md`.

**Sincronía:** la misma señal del rig (`MPC_Breath`), con el transporte de Breath.
- `Tin`/`Tout` avanzan solo en su fase, así que al sostener el aire todo se frena.
- El rizo usa la fase `Tout`, nunca tiempo × velocidad.
- En PIE con la respiración falsa del rig (período 6 s): `InRate` 0,20 y `OutRate` 0,33. Las estelas miden el 10-16 % del camino.
- Es el mismo filtro de Breath (`VelTau` 0,15 s, envolventes 0,3 s). No se agregó ningún seguidor.

**Color**
- Tintes claros en el tono de inhalar (frío) y exhalar (tibio), con intensidad 2: sobre el aire claro del entorno, un blanco a 1 no se lee.
- Nada oscuro.

**Fijo en el mundo:** se porta el mecanismo de Breath.
- La emisión sale de la boca exacta (sigue a la cabeza).
- Lo emitido pasa al marco con retardo (`LagPos` 0,1 s, `LagRot` 0,25 s), así que se queda atrás cuando la cabeza se mueve.
- Sin estado no puede ser 100 % fijo. Si en el visor se siente pegado a la cabeza, la perilla es `LagRot`/`LagPos` (A-Aliento): más alto = más anclado al mundo, menos pegado a la boca.

**Confort**
- `NearMin` 22 cm / `NearFull` 45 cm del ojo, por ojo.
- La estela usa su extremo más cercano al ojo.
- Nada arriba de −4° de la mirada; la pluma va 18° por debajo.

**Costo (Quest)**
- Una malla, un draw call, 2048 quads: igual que Breath.
- Instrucciones (fxc SM5): VS 444 (Breath 261; ~8 k vértices, despreciable), PS 32.
- Píxeles cubiertos: ~0,5 % de la vista solo con puntitos y ~0,9 % con estelas, medido en la captura. Overdraw estimado < 2 %, porque los trazos son finos (0,18 cm, con piso de 0,2°).

**Perillas D-Aliento:** `DotAmount` 1 · `TrailAmount` 0,35 · `TrailLength` 0,5 s · `TrailWidth` 0,18 cm · `PlumeCurl` 2,5 cm · `CurlScale` 12 cm · `TrailAlpha` 0,9 · `TrailThin` 0,6 · `TintInhale` (1,9; 2,0; 2,2) · `TintExhale` (2,2; 1,95; 1,7).

**Hoja:** `caps/E8_hoja_aliento.png`.
- Inhalar y exhalar, con y sin estelas, y recortes ×2.
- Es la vista previa del editor del mismo shader (`PreviewBreath` ±1, `PreviewRate` 0,25). En PIE, `CaptureViewport` dibuja el mundo del editor y no el de PIE, y `CaptureEditorImage` sale a baja resolución.

## 4. Cómo se prueba en VR Preview
1. VR Preview en `Test_EntornoElegante`. Sensor: mando derecho en la panza, palma al cuerpo, quieto 1,5 s hasta que vibre (como en E7).
2. **Inhalar:**
   - Desde un volumen 40-95 cm adelante y abajo, los puntitos y las estelas se juntan hacia un foco.
   - Bajan a la boca y se apagan al acercarse a la cara.
   - Las estelas apuntan hacia donde van y se afinan al entrar.
3. **Exhalar:** la pluma sale de la boca por debajo de la mirada, se abre, se frena y se riza.
4. **Sostener el aire:** todo se detiene. Las estelas se acortan a 0 y queda el último dibujo suspendido.
5. **Mover la cabeza:**
   - La emisión sigue a la boca.
   - Lo ya emitido queda atrás un instante (el retardo del marco).
   - Un giro brusco no lo corta, salvo un salto imposible (`TurnFade` 400/800 °/s).
6. **Qué mirar:**
   - Que se sienta aire y no polvo pegado a la cara.
   - Que la proporción de estelas y puntitos guste: `TrailAmount`/`DotAmount`.
   - El largo de las estelas: `TrailLength`.
   - Que nada moleste cerca de los ojos.
