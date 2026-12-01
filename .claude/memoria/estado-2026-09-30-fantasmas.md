---
name: estado-2026-09-30-fantasmas
description: "v2 A MEDIO CONSTRUIR, PAUSADA 10-01 03:45 (reproductor escrito; falta el grabador y el estudio; retomar por TURNO-V2.md). Sistema de FANTASMAS (instrucciones grabadas por Beltrán): CONSTRUIDO y probado en PIE sin visor (reproducción + grabación → DA); falta la sesión de grabación con Quest Link"
metadata:
  node_type: memory
  type: project
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-30T14:45:56.253Z
---

2026-09-30 noche, encargo de Beltrán vía Narrativa: *"quiere terminar esta noche una primera versión completa"*.
Plan: `docs/historia/PLAN-FANTASMAS-2026-09-30.md`. Fuentes: `.claude/skills/unreal-vr/scripts/ghost/` (hoja: `TURNO.md`). Tracker: `blueprints/BP_GhostPlayer_SC.md`.

**Hecho en el turno (~14:20-15:00):**
- Todo en `/Game/SoulCharger/Mechanics/Ghost/`: `M_Ghost_SC`, `BP_GhostTake_SC`, 10 `DA_Ghost_*`, `BP_GhostPlayer_SC`, `BP_GhostRecorder_SC`.
- `L_GhostRec_SC`: 15 actores; `GhostPreview` + `GhostRecorder`, los dos `TestOnly`.
- Todo compila con warnings as errors y está guardado.
- PIE sin visor: el reproductor recorre sus estados; el grabador hace REC → 181 cuadros → OK → escribe el DA; el respaldo JSON funciona.
- DA restaurado y `AutoPlayId` None.
- También `SketchAppear`/`SketchVanish` en `BP_TBDirector_NC` (compila; falta probarlo con un dibujo real).

**Falta:**
- Sesión de grabación con Beltrán (Quest Link, `TURNO.md` §6), con el editor en mí para los respaldos: `ghost_dump.py` con `SOLO_RESPALDO = True` durante el PIE y `False` al final.
- Copiar `*_take.json` a `scripts/ghost/takes/`.
- Sonidos `AppearSound`/`VanishSound`: los asigna Narrativa.
- Integración en la Obra: Narrativa.

**2026-10-01: diseño v2 acordado con Beltrán** → `docs/historia/PLAN-FANTASMAS-V2-2026-10-01.md` (sin construir todavía).
- 7 instrucciones (Bell, Take, Pick, Breath, Heart, Attract, Draw). Loving, Save y Share quedan sin uso (no borrar sin pedido).
- Ancla por objeto: un fantasma COLOCADO por nivel de test (= celda de la Obra), que Beltrán ve en el editor y mueve. `FollowTag` para timbre y sensor. Breath y Heart, a la cabeza.
- Cada mano fantasma lleva lo mismo que el usuario: mano (Bell, Take), mando (Pick), sensor (Breath, Heart), mando + SAVE en la izquierda (Attract), mando + paleta en la izquierda (Draw).
- Blanco azulado translúcido; solo el gatillo con color y brillo. Esfera y trazo fantasma reconstruidos desde el mando (el formato de 28 floats no cambia).
- Pedidos de Beltrán para la grabación: cuenta 3-2-1 visible en la estación con bip de inicio; la PRIMERA PRUEBA es guiada: él graba Bell, para el Play, yo guardo y le muestro el resultado en el editor del mismo nivel lo antes posible.

**2026-10-01 ~03:45 — v2 a MEDIO CONSTRUIR y PAUSADA por Beltrán** ("primero la narrativa completa; las animaciones al final"):
- Guardado: material v2, clase de la toma y 10 DA, y el reproductor ESCRITO y compilando. El grabador está armado pero sus funciones están vacías.
- Narrativa ya sabe cómo se integra (API Play/Stop, un fantasma por nivel de test, quién lo prende y lo apaga) y lo pasa al documento de la obra.
- **Punto de retome:** sección PAUSA de `.claude/skills/unreal-vr/scripts/ghost/TURNO-V2.md`: arreglos del revisor → escribir el grabador → estudio → prueba del timbre con Beltrán.
- Al retomar, pedirle el turno del editor a Narrativa.

**2026-10-01 tarde: v2 CONSTRUIDA y primera grabación de Beltrán.**
- Tomas guardadas con respaldo JSON: Bell, Take, Pick, Breath y Attract. Heart y Draw quedaron sin toma.
- Lo que reportó Beltrán ya está arreglado:
  - el cuerpo del mando y el sensor eran invisibles por `PerInstanceCustomData` (gotcha 575): ahora la pose actual va en `CurR/CurL`;
  - mientras graba ve el mando o el sensor;
  - en Attracting, la esfera se puede agarrar en vivo;
  - en Draw, la mano izquierda muestra solo la paleta;
  - Bell y Take duran 3 s.
- Falta: que Beltrán vuelva a grabar, sobre todo Heart, Draw y Attract, y pasarle a Narrativa el DemoId, el nivel y el tag de cada fantasma.

**Why:** el input del proyecto es frágil: solo `IA_Shoot_*` llega confiable a un actor. Por eso el grabador va por mirada y lee gatillo y grip por `IA_Hand_IndexCurl/Grasp_*`. Guardar assets en PIE falla.

**How to apply:**
- Un script que falla deshace TODO lo que escribió, también en los BP (gotcha 557): re-correr el escritor idempotente y releer.
- Antes de escribir un DSL grande, verificar TODOS los ids exactos con un solo script (gotcha 558).
- Otra vez el `bind` puro: [[bind-del-dsl-no-es-asignacion]] (`RcDebug` reseteaba antes de usar).

Relacionado: [[estado-2026-09-30-trazo-incremental]], [[editor-compartido-avisar-y-tomar-prioridad]], [[script-que-falla-borra-el-nivel]], [[input-vr-receta]].

## 2026-10-01 tarde: 3 crashes y estudio rehecho
- `L_GhostRec_SC` guardado quedó envenenado (ISM con datos por instancia que no cuadran con `NumCustomDataFloats`): crasheaba al abrir, también con `load_asset`. Movido a `VR_Test/Saved/GhostBackup/L_GhostRec_SC_CRASH_2026-10-01.umap`.
- Rehecho: duplicado de `Test_QuestCtrl` + `GhostRecorder` (tag TestOnly) + `ghost_studio.py` con GUARDAR=False → chequeo de los 28 ISM (todos 0 floats / 0 datos) → guardado. 40 actores.
- `Ghost_PICK` con `bAutoPlay` = true SIN guardar (para que Beltrán lo vea en PIE). Al grabar de nuevo, apagarlo.
- Beltrán pidió "mucho cuidado": no abrir niveles sin chequear; avisar antes de cualquier paso que pueda crashear.
- ✅ Beltrán lo probó en PIE: "se ve bien". Encargada la integración a Narrativa (2 mensajes, 10-01 tarde): prioridad SOBRE los subtítulos, `bShowText` = false en la experiencia por ahora, offsets de colocación y API v2 (`Play(Mirror)`/`Stop()`). Yo no toco el editor; Narrativa pide cambios.
- 📍 10-01 tarde: los 7 COLOCADOS y guardados en sus celdas (Test_Hall ×3 con FollowTag hall_bell/hall_sensor/soul_idx_0; Test_Entering, Test_Heart, Test_Sequencer, L_TBTest_SC en los ojos = PlayerStart+120). Enganche en BP_Obra_SC.GhostTick (Narrativa). Editor liberado a Narrativa para el PIE desde el timbre. Detalle en el tracker BP_GhostPlayer_SC.md.
- ⏩ 10-01 noche: 2ª vuelta de Beltrán en la Obra → texto VACÍO con bShowText false (el color 0 dejaba letras negras visibles), `PlayRate` 1,25 (nueva) + `LoopGap` 0,4. Escrito y releído en las 7 instancias; 6 paquetes guardados. Un script mío falló (get_properties de var inexistente escapa del try) → Deshacer revirtió el DebugStart de Narrativa 3→5; lo repuse y guardé (gotchas 579-580). Obra abierta, guardada, DebugStart 3.
- 🔁 10-01 noche: `LoopEnd` nueva (s de la toma; ≤0 = entera). Breath 4,9 / Heart 4,2 (el sensor se asienta a 4,87 / 4,13 s, medido en la toma suavizada) → el bucle es solo el acercamiento. Hecho todo con llamadas sueltas (nada de scripts que escriban); coordinado con Mesh 3D ("EDITOR TUYO"). Obra guardada, DebugStart 3.
