---
name: orden-proyecto-2026-11-14
description: "Orden del 2026-11-14 (pedido de Beltrán tras 5 semanas dispersas): qué se movió, archivó y borró, y dónde está cada cosa ahora. Tag respaldo-pre-orden-2026-11-14 = el antes"
metadata:
  node_type: memory
  type: project
  originSessionId: 61db169f-40e4-4a2e-a3e4-d8082d24d44d
  modified: 2026-11-14T19:20:15.395Z
---

**Pedido:** "volvamos a tener todo en orden, el mapa claro, el esqueleto bien armado". Revisar primero, documentar, después
ordenar. Respaldo: commit f84d512 + tag `respaldo-pre-orden-2026-11-14` (smoke de la Obra OK antes y después).

**Dónde está cada cosa ahora**
- **Mapa general:** `docs/MAPA-DEL-PROYECTO.md` (los 3 proyectos, los 23 niveles y cómo probarlos, Content, plugins, empaquetar,
  tools).
- **Catálogo** de BPs, materiales y Niagara: `docs/CATALOGO.md`. Se genera con `python tools/unreal/gen_catalogo.py`; las frases
  están en `tools/unreal/catalogo_desc.json` (editar ahí).
- **Auditoría:** `docs/AUDITORIA-ESTRUCTURA-2026-11-14.md`, hallazgos H1-H11.
- **docs/:** solo lo vigente. Planes, informes, auditorías viejas, guion V4 y los docs de diseño de julio de la raíz →
  `docs/historia/` (los de julio en `historia/raiz-2026-07/`). `INVESTIGACION-*`/`IDEAS-*` → `docs/investigacion/`. 340 enlaces
  reescritos (también en memorias).
- **Índice de BPs:** `blueprints/_INDEX.md` solo con lo vigente (123 BPs cuadrados con el disco); la historia en `_HISTORIA.md`.
- **Fuentes de los BPs escritos por DSL** (Inner Canvas, demo, Hall, arpa, Focus, Thoughts…): viven en `VR_Test/Saved/ClaudeScripts`,
  que git ignora. Copia en `tools/bp_fuentes/` con `tools/unreal/respaldar_fuentes_bp.py`, que `/commit` corre solo.
- **Recursos:** `Marca e interfaz/` (logos, QR, psd/ai), `3D/Blender` (ex `New Assets`), `Audio/{Calibration,Sonidos,VoiceOvers}`.
  `Recursos/LEEME.md` explica cada carpeta.
- **README** de la raíz = mapa de la carpeta.
- **`skills/unreal-vr/scripts/LEEME.md`** clasifica los ~140 scripts (no se movieron).

**Qué se sacó**
- 65 assets huérfanos (+11 fuentes) → `_Deprecated/Content-2026-11-14/`, con MANIFEST. Volver con
  `archive_unused.py --restore Content-2026-11-14`. Eran:
  - cartas e instrucciones viejas de la demo;
  - fuentes `F_ICW*` sin uso;
  - `BP_DemoInstr_SC`, `BP_AuthorMark_SC`, `BP_Subtitles_SC`, `DA_Partitura_Demo`, 3 `DA_Ghost_*`;
  - 5 voces `VO_*c/d`, 4 FX placeholder (Beltrán: "archivar todo");
  - `Content/Fab/Hand`.
- Los 3 `SND_Pacer*` de `SC_Breath` quedaron: plugin portable.
- 51 nodos huérfanos en 9 BPs: todos con el DSL idéntico, compilados y guardados. `BP_ProtoSoul_SC` NO se tocó (61 nodos de
  anillos y tarjeta apagados a propósito).
- **Borrado:**
  - caché de Fab del launcher: 5,3 GB (Lyra + 3 proyectos de dibujo);
  - 39 builds intermedios: 32 GB. Queda el último de cada app;
  - `Packaging/` de la raíz. La demo solo en inglés quedó en `Packagings/Digital Sanctuary V1.0/Solo ingles (2026-10-23)`.
- **git rm:** `Recursos/DrawingToolkit`, `GDXR`, `Test_3DDraw` (copias de Fab, 813 MB; siguen en el tag).
- `perf/` → `_Deprecated/perf-2026-09`.
- **NO tocar:** `EEG Alma Center/` (repo propio) ni `docs/EEG-ALMA-CENTER-INVESTIGACION-Y-PLAN.md` (otra sesión).

**Arreglos de herramientas**
- `deps.py --plugins`.
- `archive_unused.py` ya no se corta en `Content/Collections`.
- `empaquetar_obra.py`: variante `innercanvasquest` y `DisableRHIThread=False` en toda variante no PICO (H5).
- `/commit` apunta al repo y la rama reales.

**Arreglado después (11-14, pedido de Beltrán):** los 32 avisos de `BP_ICSpace_IC.SpaceBoot` en la pantalla de Inner Canvas. Un
`select` puro evaluaba el `Get(0)` de un arreglo vacío; ahora es un `if` (gotcha 644). Re-escrito solo `SpaceBoot` desde
`ic_space_dsl.py` con el escritor del proyecto (vaciar la función + `write_graph_dsl`).

**Después (11-14):**
- H11 revisado: los "duplicados" están todos en uso.
- Renombrados en SC_Base: `M_ControllerMain_SC` (ex `M_ControllerOld_002`), `M_ControllerSecond_SC` (ex `_001`) y
  `M_AnchorGhost_SC` (ex `M_ProtoSoul_Amoeba`).
- **`BP_SeqRig_SC` se QUEDA en `SC_Sequencer`** (decisión de Beltrán). Hace cast a `BP_SoundOrb_SC` (GrabStart/End) y a
  `BP_SaveMelody_SC` (BeginHold/EndHold, `MountButton` por clase) y usa `M_SeqCtrl_SC`. Pasarlo a SC_Base crearía una dependencia
  circular. Solo se haría si el rig va a otro proyecto sin el secuenciador: interfaz `BPI_RigTarget_SC` en SC_Base, variables a
  `Actor`, `MountButton` por tag, mover rig + `M_SeqCtrl_SC` y probar Attracting en visor.

**Pendiente (decide Beltrán):**
- H11: casi gemelos `BP_ChargeTest_SC`/`BP_ChargeFx_SC`, `NS_FocusMotes_SC`=`NS_OrbHalo_SC`, `M_ProtoSoul` vs
  `M_AnchorGhost_SC`, `M_ControllerOld_*`.
- Aislar el plugin PICO.

Relacionado: [[semana-2026-11-07-a-11-14]], [[packagings-carpeta-de-versiones]], [[reordenamiento-carpetas-2026-10-02]].
