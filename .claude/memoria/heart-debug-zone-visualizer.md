---
name: heart-debug-zone-visualizer
description: "Visualizador de debug de la zona segura en BP_HeartSensor (esfera traslúcida verde/rojo) — construido y funcional, pero pendiente hacerlo seguir la cabeza (la zona es head-relative). Plan para mañana."
metadata: 
  node_type: memory
  type: project
  originSessionId: 4b0907d9-32b8-4c00-a286-fa51146be8e3
  modified: 2026-07-20T17:37:13.584Z
---

Sistema de **debug visual de la zona segura** para calibrar el tamaño de la zona sin testear a ciegas. Construido el 2026-07-20 en `BP_HeartSensor` (Stages/Heart). Relacionado con [[breath-counting-system]] y el registro de calibración en `blueprints/BP_BreathSensor_V2.md` (Heart es duplicado de ese sensor).

## Qué se construyó (todo en `BP_HeartSensor`, sin tocar `Step`)
- **Componente `DebugSphere`** (StaticMeshComponent, malla `/Engine/BasicShapes/Sphere`, colisión NoCollision, sombra off, `bVisible=false` por defecto, escala inicial 0.08).
- **Material `M_HeartDebugZone`** (`Stages/Heart/`): translucent + unlit + two-sided; params `Color` (VectorParameter → Emissive) y `Opacity` (ScalarParameter=0.3 → Opacity).
- **Variables nuevas**: `bDebugSafeZone` (bool, default true), `CalLocation` (Vector), `bDebugCalCaptured` (bool), `bWasInZone` (bool). ⚠ getters bool = forma larga sin `b` (`GetDebugSafeZone`, `GetDebugCalCaptured`, `GetWasinZone`).
- **Función `UpdateDebugZone(DT)`**: recomputa la geometría head-relative (misma fórmula que `Step`), setea visibilidad = `bDebugSafeZone AND bCalibrated`, captura `CalLocation` una vez (flanco de `bDebugCalCaptured`), coloca la esfera en `CalLocation` con escala = `SafeTol/50`, la pinta VERDE si `inZone` (las 3 condiciones) / ROJA si no, imprime en pantalla `in= esf= d= cal= h= vd=` (key "DBGZONE", se sobrescribe) y loguea solo los FLANCOS de entrada/salida. `esf=` = contención geométrica del mando en la esfera dibujada (chequeo cruzado que pidió el usuario).
- **Cableado**: llamada `CallFunction|UpdateDebugZone` insertada por cirugía en `EventGraph` después de `UpdateHeartbeat` (exec `UpdateHeartbeat.then → UpdateDebugZone.execute`, `DT ← DeltaSeconds` del EventTick). NO se reescribió el EventGraph (Enhanced Input intacto). Compila limpio, guardado.

## 🔴 EL BUG (reportado al probar) — la esfera queda fija en el mundo
Al inclinarse hacia atrás o moverse, la esfera se queda clavada en el punto del mundo donde se calibró. **Causa raíz:** `CalLocation` se captura como punto de MUNDO fijo y se hace `SetWorldLocation(DebugSphere, CalLocation)`, pero la zona segura real se mide **relativa a la cámara/cabeza** (`|dist−CalDist|≤SafeTol`, `horizDist≤SafeHorizMax`, `VDrop≥SafeVDropMin`, todo desde la cámara viva). Cuando la cabeza se mueve, la zona real se mueve y la esfera no → se separan. Es la salvedad que ya se había anticipado (la zona NO es una esfera en el mundo, es un casquete relativo a la cabeza).

## PLAN PARA MAÑANA (arreglar el follow)
Editar `UpdateDebugZone` para anclar la esfera a la cabeza, no al mundo:

**Opción A (MVP — seguir traslación, sin rotación):**
1. En la captura de calibración, guardar además `CalHeadLoc` = ubicación de la cámara al calibrar, y computar `CalOffset = CalLocation − CalHeadLoc` (vector mundo). (Nueva var `CalOffset` Vector, o guardar `CalHeadLoc`.)
2. Por frame: `spherePos = cameraLoc_actual + CalOffset` → `SetWorldLocation(DebugSphere, spherePos)`.
3. Efecto: la esfera se traslada con la cabeza (te echás atrás → la esfera te sigue). Respeta distancia y VDrop porque el offset (magnitud y z) queda constante respecto a la cabeza. NO rota si girás.

**Opción B (mejor — traslación + yaw, "body-locked"):**
- Guardar `CalHeadYaw` y `CalOffsetLocal` = `CalOffset` rotado por `−CalHeadYaw` en Z. Por frame: `spherePos = cameraLoc + RotateVectorAroundZ(CalOffsetLocal, cameraYaw_actual)`. Mantiene la esfera "adelante tuyo a la altura/distancia calibrada" aunque gires. Necesita un rotate-vector-por-yaw (`RotateVector` con `MakeRotator(0,yaw,0)`).

**Recomendación:** implementar A primero (cambio de 1-2 nodos, arregla directo el lean-back), probar; si girar también lo necesita, sumar B. El COLOR (test real) sigue siendo la verdad de fondo aunque la esfera sea aproximación de la forma.

**Notas de implementación:** `UpdateDebugZone` ya tiene la geometría; el cambio es solo (a) capturar el offset en el bloque de captura y (b) cambiar el `SetWorldLocation` de `GetCalLocation` a `cameraLoc + offset`. Herramientas: cirugía o re-`write_graph_dsl` de la función (es propia, grafo chico → seguro reescribir entera; barrer huérfanos después). Cámara viva = `(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))`, yaw = break del rotator de la cámara.

## Estado al cierre (2026-07-20)
Heart quedó funcional end-to-end con TODOS los ajustes previos (doble háptico, calibración apretada SafeTol=4/SafeHorizMax=20, audio HeartBeat por pulso, /2 del BPM, delay 2s de cierre). Falta: (1) este follow de la esfera, (2) documentar tracker `blueprints/BP_HeartSensor.md` completo, (3) subir `MaxBeatCount` de 4 (test) a 15, (4) limpiar prints de diagnóstico, (5) apagar `bDebugSafeZone` al terminar de calibrar. Ver [[soul-charger-stages-progress]].
