---
name: estado-2026-10-29-feed
description: "2026-10-29: Test_Feed (otro formato del foco, nivel aparte): la ameba principal sola + 6 protoamebas con nombre (AWARENESS, LOVE, ATTRACTION, LIVE, DEEP, MIND) que se cargan con la mirada, se vuelven polvo y la alimentan; BP_FeedDirector_SC; Simulate OK; falta visor, costo y música; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: ca3a02ec-3605-46d9-b676-cdc939b77b3d
  modified: 2026-10-29T17:31:27.967Z
---

Pedido de Beltrán (2026-10-29), con un boceto en papel: otro formato del ejercicio de foco, **en un nivel nuevo para no perder `Test_Focus`**.
- Queda solo la ameba principal al frente.
- Alrededor flota una constelación de amebitas de colores, *"de la onda de las protoamebas"*, cada una con su nombre.
- Se cargan con la mirada; cada una *"desaparece, se convierte en partículas y se va atraída hacia la ameba principal"*, que crece y se ilumina *"como si la estuviéramos alimentando"*.

**Construido:**
- `Mechanics/Mind/Maps/Test_Feed` (copia de `Test_Focus` sin las otras 3 amebas ni su director; 22 actores) + `BP_FeedDirector_SC`.
- 6 `BP_ProtoSoul_SC` colocadas, con colores en la instancia.
- Nombres en Michroma con el material líquido de los títulos de la Obra: `T_Concept_*` y `MI_ConceptTitle_*`, del generador `scripts/feed/gen_concept_titles.py`.
- Ficha: `blueprints/BP_FeedDirector_SC.md`. Fuente: `scripts/feed/`.

**Verificado en Simulate:** recorrido completo hasta `bStageDone`, sin errores; capturas `Saved/ClaudeScripts/Feed/cap_*`.

**Lo que costó, ya escrito:**
- gotcha 631: `Pull` del halo no va hacia `Target`, así que el emisor tiene que viajar;
- gotcha 632: el flanco de aparición con un `bind` releído.

**Pendiente:**
- ⬜ el visor (si "LIVE" es la palabra; el tamaño del nombre y de las amebitas; los 120° de ancho; la estela);
- ⬜ el costo en el Quest;
- ⬜ la música;
- ⬜ la VO;
- ⬜ el commit.

**Why:** es la segunda variante del Loving sin sensor, más narrativa: conceptos que se incorporan.
**How to apply:** antes de tocarlo, leer la ficha. Para probar sin visor, `bDebugAuto` en la instancia antes del Play. Para fotografiar un momento, usar un bucle de capturas dentro de un script (cada captura avanza el mundo ~0,12 s). Relacionado: [[estado-2026-10-29-focus]], [[bind-del-dsl-no-es-asignacion]].
