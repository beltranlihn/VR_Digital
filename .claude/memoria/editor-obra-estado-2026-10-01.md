---
name: editor-obra-estado-2026-10-01
description: "Veation VR Studio (editor web de la obra): app F0+F1, auditoría (anexo 18) y acople con DA_Partitura_Obra del director vía obra/unreal/ (LEEME.md); sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: c5fe4ce1-f688-4688-b3d0-60d97942b228
  modified: 2026-10-15T15:56:56.640Z
---

Sesión "Web editor design y arquitectura" (2026-10-01 → 02). Beltrán quiere convertir el prototipo narrativo en un **editor de gameplay/narrativa** para su socio (editor de cine), sincronizado con Unreal.

**10-01 · Diseño:**
- Auditoría, plan y maqueta. El plan está en `docs/editor-obra/PLAN-EDITOR-OBRA-2026-10-01.md` y los anexos 01-17 en `docs/editor-obra/anexos/`; el 17 es el sistema de integridad.
- Maqueta en `web/editor-obra/mockup/`.

**10-02 · App ejecutable (pedido: "Empieza a construir la app. Que sea algo ejecutable"):**
- **Dónde y cómo se abre:** `web/editor-obra/app/` se sirve con `tools/editor/serve_editor.py` (puerto 8767, `--open`). En Windows, doble clic en `tools/editor/abrir-editor.bat`. El `launch.json` lo llama `editor-obra`.
- **Partitura:** `obra/score/score.json` (rev 2), con historial en `obra/score/history/`. La extrae `tools/score/extract_v1.mjs` (pisa las ediciones) y la verifica `tools/score/golden_test.mjs` (665/665).
- **Datos de Unreal:** `obra/unreal/contract.json` (capa C3) y `obra/unreal/roles.json` (perillas, con `match` por key).
- **Probado en el navegador:**
  - mover, pista nueva, solape rechazado, recortar, mover momento;
  - borrar con reparación;
  - tarjeta de impacto con motivo y "≠ APK";
  - alinear el timeout con Unreal sin preguntar;
  - Shift+A, sonido vacío con WAV (sube al inbox y lo renombra);
  - guardar, borrador recuperado, modos, 2 pestañas, menús.
- **Gotchas del 10-02:**
  - el iframe del 3D se roba el foco: el editor reenvía su teclado;
  - en Windows hay que poner `allow_reuse_address=False` para detectar el puerto ocupado;
  - el prototipo necesita un `resize` después de ocultarle la UI;
  - las capturas del panel del navegador llegan un cuadro tarde.
- **Sin commit.**
- **Pendiente:**
  - F0 que necesita Unreal (`harvest_score.py`, traza PIE), en la cola de Narrativa;
  - puente F3/F4;
  - nodos (F5);
  - decisiones abiertas del §6 del plan.

**10-02 tarde · Auditoría de la app:**
- **Dónde:** `docs/editor-obra/anexos/18-auditoria-app.md`. Fue un workflow de 8 agentes y Beltrán lo pidió con /workflow-authoring.
- **Bug crítico, mío:** `applyDeleteRepair` no re-ancla los MOMENTOS anclados a elementos (20 de 73). Borrar PASO manda 2.7b a 0:00. Reproducido.
- **Resto del veredicto:**
  - al guardar gana el último;
  - la integridad grita en cada VO y calla en el 58 % de los elementos y en el ripple; la huella va sin valor y la regla de 15:00 está muerta;
  - el 3D y el audio no reflejan lo editado.
- **Plan:** 5 lotes, sin empezar. Lote 1 = no perder ni corromper nada.
- **Decisiones pendientes de Beltrán:** el ancla de 2.R4 y 5.R4, si `score.json` pasa a mandar sobre `guion.js` y si mover una VO es un aviso informativo.

**10-02 noche · Veation VR Studio + acople con Unreal:**
- **Nombre:** el software se llama **Veation VR Studio**, pedido por Beltrán. La marca está en `web/editor-obra/app/brand/`: el aro y el punto de VEATION más el horizonte de una esfera.
- **Cómo se abre:** con `abrir-editor.bat` en una ventana propia (Edge `--app`). Tiene manifest y se puede instalar.
- **El .exe real** (pywebview + PyInstaller) se ofreció, sin instalar nada.
- **El director (sesión "Director", antes Narrativa) reordenó el proyecto:** los tiempos de la Obra viven en `DA_Partitura_Obra` (60 perillas).
- **El acuerdo** está en `obra/unreal/LEEME.md`:
  - manda el DA;
  - la web propone en `partitura_propuesta.json`, con `valores` (solo lo que cambia) y `motivos`;
  - Unreal exporta `partitura.json`, `perillas.json` y `traza.json`.
- **Lo mío:**
  - `partitura_binding.json`, en borrador y pendiente de que lo valide el director;
  - `js/partitura.js`;
  - la pestaña Timing;
  - contract v1.
- **Sin commit.**

**10-02 noche · Lote 1 de la auditoría HECHO:**
- **Dónde está:**
  - `js/edits.js`, puro: `planDelete`, `move`, `fixOverlaps` y `validate`;
  - `tools/score/edits_test.mjs` (23 casos);
  - `tools/editor/server_test.py` (13).
- **Guardar:** 409 con revisión y hash base, y la tarjeta de conflicto. Las copias van a `obra/score/copias/`.
- **Pestaña 3D:** solo lectura.
- **Proceso:** el director tiene el paso a Unreal acordado ("con botón y vuelta atrás") en LEEME.
- **Reordenamiento del director:** Test_Entering → Test_Breath, Test_Fluid → Test_Mind, L_TBTest_SC → Test_Draw, el audio del Hall en `/Game/SoulCharger/Hall/Audio`. Ya está aplicado a roles y contract.

**10-02 · Lotes 2 y 3 HECHOS (detalle en anexo 18):**
- **Lote 2:** integridad por efecto, ripple, "≠ APK" derivado, reglas C2 y acciones en Problems.
- **Lote 3:** el 3D reproduce la partitura. Inyecta `SC.EDITS` absolutos en memoria, más `endA` absoluto y `S.live=false`. Lo borrado se silencia como help inactiva. Los 592 clips coinciden exactos.
- **Audio:** `/api/media` y `/media/` en `serve_editor.py`, solo lectura, desde `Recursos/.../Audio` (mezcla final > tomas). Botón Sound; decodifica en el iframe con `w.OfflineAudioContext`.
- 🔴 **Hallazgo:** los largos de VO de la partitura eran estimación por texto. 57/70 no coinciden con la mezcla, y con las grabaciones la obra dura 16:24, no 16:58. En Unreal la VO dura su grabación y la pausa es perilla aparte (`Alma_TrasVoz`, etc.): largo exacto, sin cola de 0,3. Está la acción "Use the recordings…", que corre `golden` por el mismo delta. **NO aplicada:** decide Beltrán.
- **Gotcha:** el panel del navegador integrado oculto no corre `requestAnimationFrame`, así que play y seek "se congelan" ahí. No es un bug.
- **Falta:** FX reales (Carga/ y Pacer/ sin ID) y los lotes 4-5.

**10-02 noche · Lotes 4-5 con workflow (ultracode), CORTADO por el apagado del PC:**
- **Lote 4 parte 1 hecha y verificada:** unsaved honesto, foco, marcadores y notas editables. Es el estado actual en disco: pruebas en verde, carga sin errores.
- **Parte "cambiar el ancla" (C9) a medias:** revertida. Lo parcial quedó en `scratchpad/checkpoints/03-c9-partial-at-stop/`.
- **Pendiente del lote 4:** C9, teclas de NLE (C10a), multiselección (C10b), legibilidad (C11) y FX reales.
- **Lote 5:** el diseño lo hacían dos agentes (A: marcas/compile/traza; B: golden/ids/ramas/esperas/check). Puede haber `lote5-design-*.md` en el scratchpad.
- El script del workflow está en `subagents/.../workflows/scripts/veation-lote4-build-lote5-design-*.js`. Reanudar sacando el chunk c14-c13.
- **Pendiente:** actualizar las rutas de BPs en contract/roles a los plugins SC_Breath/SC_Sequencer (`tools/unreal/plugin_*_2026-10-02.json`).
- **Hay `obra/unreal/traza.json`:** la pasada real dura 1019 s.

**10-05 · Workflow 1 DETENIDO por Beltrán ("ahorrar tokens"):**
- **Hechas y verificadas:** lote 4 completo (ancla, teclas NLE, multiselección/portapapeles, legibilidad, FX reales) y lote 5 base (fixtures + extract seguro, policy.js, marks/calib + pista "Unreal run").
- **Contrato por id (l5-contract-ids):** cortado y revertido. Lo parcial está en `docs/editor-obra/lote5-borrador/contract-ids-parcial/`.
- **Workflow 2 escrito sin lanzar:** `scratchpad/w2.js`, 10 partes (motor v3 → import guion). Los diseños están en `docs/editor-obra/lote5-borrador/`.
- **Falta:** documentar los lotes 4-5 en el anexo 18. Sin commit.

**10-08 · Workflow 2 (Sonnet, run wf_b18e795a-2b1) PAUSADO por Beltrán ("no gastar recursos"):**
- **Hechas y verificadas 10 de 11 partes:** contract-ids, engine3, schema3-read, check, migrate, branches, waits, accepted-entering, reach, bind-compile.
- **Falta:** import (panel guion.js), docs y la auditoría final.
- **Para retomar:** `Workflow({scriptPath: scratchpad/w2.js, resumeFromRunId: 'wf_b18e795a-2b1', args:{w1:...}})`. Lo hecho queda en caché. Los puntos de control están en `scratchpad/checkpoints-w2/`.
- **Servidor 8767 apagado.** Los parciales viejos siguen en `docs/editor-obra/lote5-borrador/` y los borra la parte de docs.

**10-14 · Workflow 2 TERMINADO: lotes 1-5 de la auditoría HECHOS.**
- **Lote 5 completo:** contrato por id, motor v3, schema 3, check.js + 422 en el servidor, "Upgrade to schema 3", ramas SHARE, esperas, aceptado con valor + Match Unreal VO_11h, idmap/reach/knobs, Bind to Unreal + compile.mjs, panel "Changes in guion.js".
- **Documentación:** `docs/editor-obra/ADR-001-partitura-y-unreal.md`, `PEDIDOS-AL-DIRECTOR.md`, anexos 19-20 (los diseños) y el anexo 18 con el estado de los lotes 4-5 y 17 decisiones.
- **Pruebas:** 23 archivos `*_test.mjs` + `server_test` en verde. La partitura sigue en rev 2 / schema 2 (el Upgrade es un botón de Beltrán).
- **Sin commit.** `obra/score/score.extracted.json` es salida de herramienta.

**10-15 · Partitura alineada con Unreal (rev 3) y en inglés (rev 4)**, con las respuestas del Director y aplicada con los verbos de la app desde Chrome (claude-in-chrome; los globales de la página se leen con un `<script>` inyectado).
- Lo aplicado: schema 3, voces reales, ciclos "order", felicitación antes de la carga, final SHARE, 8 voces borradas, esperas, `VO_11h` y sincronización con la Partitura. Total 18:10.
- Traducción: 585 textos. Las descripciones de las perillas están en `obra/unreal/partitura_def_en.json`.
- Las pruebas usan `tools/score/fixtures/*-f0.json` (partitura, contrato y enlaces congelados).
- Detalle en el anexo 18.

**10-15 · Modo Simple (por defecto) y Avanzado** (Window ▸ Show technical details; pref `adv`), `js/simple.js` + `simple_test.mjs`. Lo incluye:
- barra de estado en palabras simples;
- Problems en "To review", con la traza de Unreal agrupada;
- Details plegable en el inspector;
- Haptics y Path plegados;
- Quick start la primera vez (`qsSeen`).
Los campos numéricos son de texto: siempre muestran punto y leen la coma como punto. Las capturas están en `docs/editor-obra/capturas/`.

**10-15 · Revisión usuario + desarrollador (Sonnet): 17 hallazgos corregidos**, entre ellos:
- borrar `G_SHARE` queda bloqueado;
- `commit` rechaza lo que empieza antes de 0:00 o pasa de 1 h;
- las preferencias rotas ya no dejan la página en blanco;
- `/obra/` comprueba la ruta de verdad;
- la propuesta ausente responde `200 null`.
Detalle en el anexo 18. Hay 24 pruebas en verde. Decisiones abiertas: la jerga "APK" en el modo Simple y el deshacer de un borrador restaurado.

**10-15 · PUNTO DE RESTAURACIÓN antes de las pruebas de Beltrán:**
- Tag git `veation-alineado-unreal-2026-10-15`, sobre el commit 2135940, subido.
- Copia `obra/score/puntos/score-rev4-alineada-con-unreal-2026-10-15.json`: rev 4, schema 3, sha b02c87582c8d.
- Si pide "volver al punto guardado": restaurar `score.json` desde esa copia o desde el tag. Antes, guardar sus pruebas en `obra/score/copias/`.
- Cuando dé el visto bueno ("estamos listos"): commit nuevo.

**10-15 · Pendiente de commit:** el pedido de Beltrán (cuando una edición da un problema, el editor PROPONE una solución y él la acepta o no) y la mano + Alt+rueda de ISP.
- Soluciones: `js/fixes.js` (`Fixes.propose`) y `fixes_test.mjs`. La tarjeta tiene "Suggested fix · Apply with this fix" (un solo deshacer), el aviso agrega "· Fix it" y Problems muestra "Fix: …" con un menú ▾.
- En modo Simple, la línea del dueño en Unreal va al tooltip.
- Pruebas: 25 en verde. La partitura sigue igual al punto guardado.

**10-15 · Prueba de una sesión de trabajo (2 rondas, Sonnet, sandbox), también pendiente de commit:**
- Sandbox: `VVR_OBRA` en serve_editor.py y una copia de obra/ en el puerto 8768, que ya se detuvo.
- Ronda 1: 24 hallazgos (3 altos: Ctrl+S mientras se escribe, deshacer un WAV, subida que falla callada). Ronda 2: 22 hallazgos. Todo arreglado y verificado. Después cerré a mano el aviso falso de "3D lento", el borrador guardado aparte (ahora una lista) y las rutas en el inspector Simple.
- Nuevos: `js/inbox.js` e `inbox_test.mjs`. Son 26 pruebas.
- Las decisiones de producto abiertas están en el anexo 18, en "Prueba de una sesión de trabajo".

Reglas de UI en [[editor-obra-ui-reglas]]. Relacionado: [[prototipo-web-sigue-a-unreal]], [[estado-2026-09-29-guion-v5]].
