---
name: estado-2026-10-29-focus
description: "2026-10-29: Test_Focus (copia de Test_Mind) con BP_FocusDirector_SC: 4 amebas que se activan sosteniendo la mirada; 3.ª vuelta: partículas atraídas, brazos que se agitan, desincronía por PreviewTime; 4.ª: partículas de 0,35 cm y sin cambio de color del lugar (Beltrán no lo quiso); verificado en Simulate; falta visor, costo y música; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: ca3a02ec-3605-46d9-b676-cdc939b77b3d
  modified: 2026-10-29T16:48:32.282Z
---

Pedido de Beltrán (2026-10-29): una variante de Mind donde, en vez del EEG del Muse, la ameba se activa con **foco de la mirada**. Aprobó así:
- 4 amebas; primero una y después las otras tres;
- la carga baja lento si se aparta la vista;
- constelación al final;
- *"todavía no la música, ya te la pasaré"*.

**Construido:**
- `Mechanics/Mind/Maps/Test_Focus`, con 4 `BP_LovingCell_SC` (rombo: frente, derecha, arriba e izquierda) y `BP_FocusDirector_SC`, más `M_FocusDot_SC`.
- El director escribe el estado, la escala, la posición y los colores de cada célula; **los grafos de la célula no se tocaron**.
- Ficha: `blueprints/BP_FocusDirector_SC.md`. Fuente: `scripts/focus/`.
- El ensayo `BP_StageRunner_SC` se sacó de `Test_Focus`, con OK de Beltrán, porque tomaba una célula. `Test_Mind` no cambió.

**Verificado sin visor:**
- recorrido automático completo (`bDebugAuto`) hasta `bStageDone`, sin errores;
- capturas de amebas dormidas y activas, y del final;
- el punto, correcto en PIE.

**2.ª vuelta, el mismo día.** Beltrán probó en el visor: *"no me gustó nada"*. Cambios:
- 5 brazos, como la de Soul Charger;
- arrancan chicas (0,45) y crecen;
- la carga se nota: agitación que sube y latido de luz;
- activas, más intensas;
- cada una con su reloj, su giro y su forma;
- sin las líneas del final (*"horrorosas"*), sin Alma y sin sonido de carga (*"por ahora ninguno"*).

Verificado en Simulate.

**3.ª vuelta, el mismo día (tarde).** Beltrán: *"siempre con noise en los tentáculos"*, *"que se sienta que se cargan, atrayendo partículas"*, *"todas tenían el mismo seed, esto es un sistema vivo"*, y aparte: *"al cargar una ameba el color del entorno muta, de morados a azules, luego a verdes oscuros…"*.
- Dormidas vivas: `SleepState` 0,5 y `SleepAgit` 0,35.
- La carga se nota:
  - `ActivityDrive` 0 (`Agitation` satura en 1);
  - `Excite` multiplica la vida de la célula (`StrandCurl`, `NoiseAmount`, `OrganicMotion`, `FloatAmount`, `PulseSpeed`);
  - partículas atraídas (`NS_FocusMotes_SC`, copia del halo de Attracting).
- Desincronía:
  - la causa real era `PreviewTime` 0 en las 4 (el `ClockSeed` de la 2.ª vuelta no hacía nada); ahora 13 / 97 / 211 / 343;
  - deriva y balanceo sorteados por ameba;
  - se sacó el vaivén común.
- Entorno: el progreso (suma de cargas) gira el tono del fluido: morado → azul → verde oscuro → ámbar → rosa aurora (`EnvHue`/`EnvSat`/`EnvBright`).
- Verificado en Simulate con capturas; guardado; gotchas 629 y 630.

**4.ª vuelta, el mismo día.** Beltrán: *"las partículas mucho más pequeñas, como las que ya tiene la ameba en los brazos"* y *"no hagamos la gradación de color entre las paletas, no se ve muy bien; mantén el color original todo el rato"*.
- `MoteSize` 1,4 → 0,35 cm (el `DustSize` de la célula).
- El color del lugar se sacó: `FcEnv`/`FcEnvBase`/`FcEnvPaint`/`FcHue` y las 10 variables `Env*`. Respaldo de la versión con color en `focus_src_v3_backup.dsl`. El fluido queda con su paleta original.
- Verificado en Simulate: sin errores; los colores del fluido no cambian al activar una ameba; 19 actores; guardado.

**Pendiente:**
- ⬜ el visor (y si las partículas de 0,35 cm se leen o hay que subir `MoteRate`);
- ⬜ el costo de 4 células de 5 grupos en el Quest, más la nube y los re-empujes;
- ⬜ el micromovimiento del shader sigue en sincronía (`GameTime`): si se nota, desfase por célula en `LovingLib.ush`;
- ⬜ la música (una capa por ameba);
- ⬜ la VO de Alma;
- ⬜ el commit.

**Why:** es una variante de Loving que entrena la atención sin sensor.
**How to apply:** antes de tocarlo, leer la ficha. Para probar sin visor, encender `bDebugAuto` en la instancia **antes** del Play y apagarlo después; **nunca** escribir perillas sobre el actor de PIE (gotcha 628). Relacionado: [[estado-2026-09-27-celula-loving]], [[load-level-descarta-cambios-del-usuario]].
