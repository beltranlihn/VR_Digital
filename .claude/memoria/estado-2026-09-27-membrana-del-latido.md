---
name: estado-2026-09-27-membrana-del-latido
description: "2026-09-27: membrana del latido v6 APROBADA en visor (\"Super. Estamos.\"), 72-73 fps — un solo pum suave a 1/2 del ritmo, esferas ameba sin glitches, 45 perillas en el actor; Beltrán afinó HeartPush 24,4 / OrbAmoeba 0,08 (no pisar); commit f870f16; ⚠ el APK aprobado difiere del commit en la forma de la esfera central"
metadata:
  node_type: memory
  type: project
  originSessionId: c446011a-16db-437f-98d9-ae5398d95d85
  modified: 2026-09-30T04:04:06.186Z
---

**Dónde quedó (2026-09-27, 23:25):** la etapa del ritmo cardíaco tiene su pieza visual — la "membrana del latido" — **aprobada en visor por Beltrán** (*"Super. Estamos."*). Nivel `/Game/Test_Heart`, APK `com.almadigital.heart` (v6, 23:11). Todo en `/Game/SoulCharger/Mechanics/Heart/Scape/`: `M_HeartScape_SC` (un master, `Part` 0 membrana / 1 esfera central / 2 cielo / 3 esferas que emergen por ISM), `MI_HeartScape_SC`, `BP_HeartScape_SC`, mallas `SM_HeartMembraneLite_SC` (32.641 v.) y `SM_HeartOrb_SC`. HLSL versionado en `.claude/skills/unreal-vr/scripts/hlsl/Heart*.hlsl`. **Tracker: `blueprints/BP_HeartScape_SC.md`** (tabla de perillas, grafos, historia v1→v6). Plan: `docs/historia/PLAN-MEMBRANA-DEL-LATIDO-2026-09-27.md`.

🆕 **2026-09-30 (noche del nivel final, orden de Narrativa):**
- Contrato de etapa en `BP_HeartManager_SC` (`StageIntro`/`StageBegin`/`StageOutro`, `bStageDone` a los `StageBeats` 75, `bContractTest`).
- La esfera brota del agua en Intro y se hunde en Outro (`SphereGo`).
- Pulso con CADA sonido (`BeatDivider` 1; `bDemo` estaba en true → false).
- Paleta blanca-rojiza.
- PIE ok. Sin visor ni commit.
- Beltrán había subido la esfera a `HeartSize` 68 / `HeartHeight` 113: son suyos, no pisarlos.
- Detalle y antes → después en los dos trackers.

**Estado del actor:**
- **Entrada para el sensor real: `OnHeartBeat(Intensity)`** en cada latido cardíaco (antirrebote 0,3 s, muestra 1 de cada `BeatDivider` = 2). ✅ **Enganchado 2026-09-29** en `Test_Heart`: `BioHub` + `HeartManager` colocados, `Assign OnHeartBeat` → `OnHeartBeat(-1)` (−1 = intensidad aprobada), `bDemo` false, PIE ok. El manager tiene `TourSleep`/`TourWake` (contrato de `Test_Recorrido`) y el modo sin sensor es `bFakeBeat` (en false).
- 45 perillas editables en el actor (categorías 1-8), aplicadas por el Construction Script (`ApplyLook` → `LookTo` + `LookExtra`): se ven al instante en el viewport.
- 🎛️ **Beltrán afinó a mano (guardado en `Test_Heart`): `HeartPush` 24,4 y `OrbAmoeba` 0,08.** Son SUS valores — no pisarlos. El APK instalado todavía tiene 14 / 0,3; el próximo empaquetado lleva los suyos.

⚠ **El APK aprobado (23:11) NO es igual al commit `f870f16`:** se cocinó antes de guardar el último cambio del material (gotcha 474). En el visor la esfera central tiene las frecuencias de ameba del secuenciador (más grumosa, "coliflor"); en el editor y en el commit tiene lóbulos más grandes y suaves (2,6/3,4/2,0/4,2). ✅ **Decidido 2026-09-29: la SUAVE** (la del editor/commit). El próximo APK ya la lleva, solo hay que empaquetar desde disco.
**Verificación adversarial de la v6 (workflow `wf_e59bf576-c73`, resultado en el scratchpad `verif_v6_result.md`)** — pendientes para una v7 de robustez: ~~la esfera se hunde en el agua tras el empuje~~ → ✅ **intencional** (Beltrán 2026-09-29: "sí, que se hunda un poco"); no tocar; divisor por paridad → un latido espurio a 0,4 s da un "pum-pum" (dividir por tiempo); PushSpeed < ~0,9 vuelve a meter un salto de un cuadro por el truncamiento a 3 latidos (sumar en CPU o acotar); el espectador sale del PlayerStart solo en el Construction Script (en V3 llega por el director: usar la cámara al nacer cada esfera); bultos reciclados vivos ≥ 85 lpm; esferas chicas re-tapadas ≥ 75 lpm; menores (salida temprana de esferas muertas, `continue` → índice dinámico, FadeStart ≥ 1, normal del estirón, entradas muertas).

**Rendimiento en visor:** 72-73 fps, App mediana ≈ 11 ms (GPU 76-87 %), igual desde la v4. Historia: v1 58-66 fps → el banco mostró que el costo eran los **vértices** (gotcha 454) → malla lite + corte por onda → 72.

**Lo que se aprendió en la jornada (gotchas 446-467):** 465 = el "chispazo" era un cuadro doble por orden de escritura en el BP (ver [[chispazo-de-un-cuadro-es-orden-de-escritura]]); 460-462 y 466-467 = trampas del MCP/DSL (MeshComponent, parámetro posicional → self, homónimas en `find_node_types`, categorías con espacios, `GetActorOfClass` en el mundo de la miniatura).

**Commit:** `f870f16` en `core/esqueleto` (solo Heart; las líneas de otras sesiones en los docs compartidos quedaron sin commitear). **Pendiente:** la v7 de robustez de arriba, enganche del sensor y las decisiones abiertas del §8 del plan (posición del usuario, narrativa de ascenso, qué pasa fuera del umbral del pecho).

**Why:** todo por vertex shader y sin raymarch porque el raymarch fue lo que mató el presupuesto de Attracting (12,28 ms). **How to apply:** al retomar Heart, leer el tracker; para probar en visor con otros valores, empaquetar (receta en el tracker) — los ajustes del actor viajan en el nivel. Coordinar el editor por mensaje con las sesiones Breath y Mind antes de PIE/guardados/empaquetado.

Relacionado: [[pulso-visual-a-la-mitad-del-ritmo]] · [[chispazo-de-un-cuadro-es-orden-de-escritura]] · [[no-pisar-valores-del-editor]] · [[beltran-autora-mirando]] · [[banco-medicion-perfmode]] · [[estado-2026-09-18-modos-metaball-y-pulso]] · [[script-que-falla-borra-el-nivel]]

**09-30 noche (turno 1):** `StageBeats` 75 → 38 (instancia de Test_Heart + CDO; pedido de Beltrán tras probar la Obra). "Faltaban las lunas": no es un bug del contrato, **sin latidos no hay ni pulsos ni lunas** (el manager solo late con el mando en el pecho; `bDemo` del mar apagado desde 09-30). Aprobado por Narrativa: latido de respaldo (BackupAfter 8 s; 1 s con BioHub bFakeSignal) → plan en el scratchpad de la sesión Heart, turno 2. En el mismo turno: `SayClip` + reacción suave en BP_Alma_SC y el look de la maqueta V3 en 7 Almas (ver tracker BP_Alma_SC).
