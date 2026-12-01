---
name: soulcharger-version-limpia-v2
description: "Desde 2026-08-17 se trabaja en L_SoulCharger (MapsV2), rehaciendo las mecánicas limpias en un nivel nuevo; el persistente viejo queda como referencia"
metadata: 
  node_type: memory
  type: project
  originSessionId: 32c11e2c-d7e5-43b0-bceb-03f6f13bc78d
  modified: 2026-08-17T14:20:32.466Z
---

**El nivel de trabajo es `/Game/SoulCharger/MapsV2/L_SoulCharger`**, no `L_Persistent`. La etapa de desarrollo es **replicar las mecánicas de manera limpia y ordenada en un nivel nuevo** — no modificar lo viejo. `L_Persistent` y sus Blueprints (`BP_Journey`, `BP_Walker`, `BP_StageDirector`, `BP_Door`, `BP_Vignette`) **quedan intactos como referencia**: de ahí se copia lo que ya está probado, pero se construye nuevo.

**Why:** Beltrán lo pidió así el 2026-08-17 — *"me gustaría empezar a armar algo más en limpio"*. El esqueleto viejo acumulaba parches y decisiones superadas; el nuevo se arma con una mecánica por Blueprint, palancas editables por instancia y todo verificado.

**How to apply:**
- Los 6 sublevels (`MapsV2/RoomsV2/L_{Hall,Entering,Recognizing,Loving,Attracting,Surrounding}_SC`) están registrados en el persistente y hoy **se cargan y descargan bajo demanda**, uno por vez, con [[BP_Director_Rooms]].
- Lo construido en limpio, todo con tracker en `.claude/skills/unreal-vr/blueprints/`: **`BP_Director_Movement`** (recorrido por spline + caminata + pasos + viñeta propia), **`BP_Director_Music`** (ambientes con crossfade), **`BP_Door_SC` + `WBP_DoorTitle`** (una puerta por sublevel, con título en arco), **`BP_Director_Rooms`** (fundido a negro → descarga → carga → "se encienden las luces") y **`BP_Bell` + `WBP_BellRing`** (el timbre de hold 3 s con anillo `RadialSlider`).
- 🎬 **La transición entre salas es un solo dimmer global**: `MPC_Room.RoomLight` (Material Parameter Collection) multiplica BaseColor y Emissive de todos los materiales de sala, así la sala que entra **nace negra** y no hay flash en el primer frame. ⚠ `GetScalarParameterValue` de una MPC **devuelve 0 siempre** desde Blueprint: la colección es un canal de ESCRITURA hacia los materiales, no un lugar donde leer estado — el director le **empuja** el valor a las puertas.
- 🚶 **Caminata configurada (2026-08-18)**: `LegWalkIntensity = [1,1,1,0,0,0,0,0]` — efecto sólo en la llegada al Hall y en la entrada al Hall; de sala en sala no hay bob ni pasos. La viñeta SÍ sigue en todos los tramos (es confort anti-mareo, decisión explícita de Beltrán).
- 🔴 **Lo viejo NO se toca pero tampoco se ignora**: antes de construir cualquier mecánica, grepear `blueprints/_INDEX.md` **por el sustantivo del pedido** ("timbre", "botón") además de por su función — el timbre ya existía como `BP_MenuButton` y se reconstruyó igual, pero por decisión informada, no por no haberlo encontrado.
- 🔴 **Los valores de instancia que ajusta Beltrán son datos de autor.** Al reponer un actor se pierden: leer sus overrides y subirlos al CDO antes. Ver [[no-tocar-el-world-sin-permiso]].
- El contrato de posiciones sigue vigente: **el mapa de cada sala es la autoridad**, y las paradas del recorrido deben coincidir.

## 🆕 Estado al 2026-08-19 (pantalla de elección + anillos)
- **`BP_SoulPicker_SC`** — la pantalla de "Start experience". Las 5 candidatas **NO se spawnean**: están **colocadas a mano en el persistente** con el actor tag `soul_pick`, nacen **dormidas** (`Sleep()`), y `Awake()` las despierta. Elección por **hover + gatillo** (`IA_Shoot_*` en `Started`); la elegida viaja a `soul_face`, las otras cuatro se desvanecen y **se destruyen**.
- **`BP_ProtoSoul_SC`** — ganó `Sleep()` / `Reveal()` / `Select()` / `Configure()`, y **los 4 anillos como `ProceduralMeshComponent` NATIVOS** bajo un `RingRoot` que escala con `Size`. `DrawRing(0..3)` es el punto de entrada de la ceremonia; hoy lo suple la **tecla 6**.
- **`M_SoulRibbon_SC`** — el anillo es un **trazo dibujado**: cinta plana con torsión generada en el Construction Script, additive/unlit, con crecimiento por `Reveal`, punta que ilumina, respiración y pincelada que nace y muere en punta. Aprobado por Beltrán.
- 🔴 **Todo lo escalable se compensa con `Size / RingSizeRef`**: la escala del `RingRoot`, el `ScaleComp` de los anillos y el `FloatScale` del cuerpo. **El WPO se suma en espacio de mundo**, así que sin eso el objeto chico se ve con trazos gordos y "nadando".
- ⬜ **Pendiente:** el visor · la ceremonia que llame a `DrawRing` y `Awake` (hoy son teclas) · `SelectSound` sigue en `None` · persistir la elección · las 5 mallas reales de las candidatas.
- 📌 Todo el detalle está en los trackers del repo (`BP_SoulPicker_SC.md`, `BP_ProtoSoul_SC.md`, `BP_SoulRing_SC.md`) — acá sólo el mapa.

## 🆕 Estado al 2026-08-24 (el HUD)
**`BP_SoulHUD_SC` + `WBP_SoulHUD_SC` + `M_HudWidget_SC`** (`Core/HUD/`) — barra de carga, gráfico EEG y punto del latido. **Aprobado por Beltrán: "funciona super".**
- **Un solo widget sobre un lienzo holgado** (él lo puso en 1920×1080 = 76,8 × 43,2 cm a escala 0,04). Empezó como tres componentes separados; se fusionó **porque el `GeometryMode` vive en el componente** y él quería probar el cilíndrico. ⚠ **El cilíndrico se probó y NO sirve a esta escala** (no dibuja con escala 0,04; sí con escala 1, donde el radio queda inservible). Quedó en `Plane`.
- 🔴 **La pose se autora MOVIENDO EL ACTOR EN EL WORLD**, relativo al `BP_FaceAnchor_SC`. El offset se **hornea en el Construction Script** — en Play el FaceAnchor ya no está en su pose de editor porque cuelga del pawn.
- **Señal desde el `BP_BioHub` colocado en el world** con `bFakeSignal` (su `FakeTick` ya era el emulador que Beltrán pidió; no hubo que escribir nada). Carga **derivada** del `Room` del director: +20 % por etapa, sin eventos.
- **Nace animado en la calibración**, con el **VO 5** — que en el director es `VOTaken`, la línea de recién tomado el sensor. El HUD lo detecta solo mirando `Room`/`Sub` del director: **no se tocó `BP_Director_Story`**.
- Detalle completo en el tracker del repo: `blueprints/BP_SoulHUD_SC.md`. Trampas nuevas en `gotchas.md` **§200-208** (material de widget, `PreConstruct`, cilíndrico, componente agregado a instancias ya colocadas, contorno `RoundedBox` que ignora la opacidad, `LinearColor × escalar` que no toca el alfa).

### 💍 El quinto anillo (misma jornada, aprobado)
🔴 **Se REVIRTIÓ la decisión de "Surrounding no lleva anillo".** Beltrán lo pidió de vuelta y ahora son **cinco**: `Ring4` verde, por fuera del naranja, con los mismos parámetros que autoró en las instancias (roll 90 en los cinco, pitch 26, escala 1,72 — la serie va +0,18). Aparece **al cerrar Surrounding**, disparado desde `BeginEnding` del director.
🚩 **No se tocó la numeración de pasos del director**: el `−1` de `RingIndex` en la última sala es lo que la enruta al final, y `RunEnding` arranca en el sub 6 — meter el anillo por el camino normal habría corrido todo y roto el final. El `DrawRing` va dentro de `BeginEnding`, con un retraso antes de cerrar la sala porque el fundido (1,2 s) se comía el anillo (2,5 s).
🚩 **Al sumar un elemento a una serie hay que extender TODOS los arrays paralelos.** El anillo salió invisible con geometría y color correctos: faltaba `RingReveal`, y el índice fuera de rango devuelve 0 = "no dibujado". Ver `gotchas.md` §209.
