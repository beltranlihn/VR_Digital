---
name: reordenamiento-carpetas-2026-10-02
description: "Content/ reordenado 2026-10-02 — Mechanics/{Breath,Heart,Mind,Sequencer,Draw} por tipo, Hall/, Shared/, Core/, Obra/; niveles Test_Breath/Mind/Draw; memorias viejas usan rutas viejas"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-10-02T19:00:39.908Z
---

El 2026-10-02 (pedido de Beltrán: "las mecánicas ordenadas por Draw, Breath, Heart, Sequencer, Mind" y "ordenar bien dónde van guardados los assets") se reordenó todo `/Game`:
- `/Game/SoulCharger/Mechanics/{Breath,Heart,Mind,Sequencer,Draw}/` con subcarpetas por tipo (`Blueprints/ Materials/ Meshes/ Textures/ Audio/ Input/ VFX/ UI/ Data/ Maps/`). Draw = ex `/Game/NeuralCanvas` + DrawPalette + Drawing/Scape. Mind = Loving + Fluid. Sequencer = Sequencer + Core/Attracting(C) + SaveMelody. Breath = Breath + Pacer.
- `/Game/SoulCharger/Hall/` (+ Bell), `Shared/<Pieza>/` (HUD, Results, Ghost, UserTool, Appear, BioSensor, ChargeRing, QuestController, Subtitles), `Core/` (Alma, Pawn, ProtoSoul, Signals con OSC, Light, Audio, Pointer, Input, UI, Debug), `Obra/` (nivel en la raíz + Blueprints/ Partitura/ Titles/ Audio/ Materials/).
- Niveles renombrados: Test_Entering → **Test_Breath**, Test_Fluid → **Test_Mind**, L_TBTest_SC → **Test_Draw**. CoreRedirects de las rutas viejas en `DefaultEngine.ini`.
- Mapa viejo → nuevo de cada asset: `tools/unreal/reorden_contenido_2026-10-02.json`. **Las memorias anteriores a esta fecha nombran rutas viejas**: traducirlas con ese mapa antes de usarlas.

**Why:** el proyecto estaba desordenado (niveles sueltos en la raíz, NeuralCanvas aparte, carpetas de pruebas) y Beltrán quiere poder ajustar y migrar cada mecánica.

**Plugins (decisión de Beltrán 2026-10-02: "Plugins, empezar por Draw"):** el sistema de dibujo vive en `VR_Test/Plugins/SC_Draw` (`/SC_Draw/`) y lo compartido por las mecánicas portables en `SC_Base` (`/SC_Base/`: QuestController, Appear, sonidos de interfaz, pedestal). `Mechanics/Draw/` quedó solo con la etapa (Test_Draw, océano). La misma noche: **`SC_Breath`** (sensor, metaball, pacer; la etapa BP_BreathStage_SC con voces + valle/aire/vida se quedó) y **`SC_Sequencer`** (entero; queda solo Test_Sequencer). **Heart y Mind NO**: sus etapas están pegadas a Alma/voces/UserTool/pawn y la membrana/el fluido apuntan a ellas → cirugía con Beltrán y visor (lista en docs/MECANICAS-PORTABLES.md §0). Para cada una: cortar voces de Alma y cruces → mover con `reorden_job.py` → re-guardar niveles con ResavePackages `-map=A+B` → `verificar_plugins.py` → prueba de humo (gotcha 586).

**How to apply:** asset nuevo → carpeta de su mecánica + subcarpeta de su tipo; si lo usan dos mecánicas, a `Shared/` (o a `SC_Base` si es de una mecánica portable). Para mover assets: `tools/unreal/mcp/reorden_job.py` (gotcha 583: niveles con duplicate, subniveles con CoreRedirects + ResavePackages). ✅ Limpieza con el editor cerrado HECHA (2026-10-02 noche: 161 redirectores + 59 archivados fuera del proyecto; /Game = SoulCharger + XRFramework + XRMannequins; prueba de humo OK después). Ojo: `limpiar_con_editor_cerrado.py` toma las rutas viejas de `tools/unreal/reorden_*.json` y `plugin_*.json` → ahí solo van mapas EJECUTADOS (`plan_plugin.py --registrar` después de mover). Ver [[mecanicas-exportables-mandato]].
