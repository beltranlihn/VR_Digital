---
name: estado-2026-08-14-guion
description: "Jornada del guión (2026-08-14/15): qué se construyó, los 3 hitos commiteados, y la decisión de Beltrán de integrar OSC AL FINAL"
metadata: 
  node_type: memory
  type: project
  originSessionId: 3cfc782f-fe68-4362-94d9-8d023947444d
  modified: 2026-09-01T17:35:01.778Z
---

**El guión llegó (2026-08-14).** Plan activo: `docs/historia/PLAN-GUION-2026-08-14.md` (9 decisiones + mapeo por acto + orden).

**Construido ese día (confirmado funcionando por Beltrán):**
- `DebugStartStage` — salto directo a etapa, ~2,6 s.
- BioHub con 3 señales OSC (EEG calma 0-1 @60Hz, BPM float, sensor int 0/1) + sim LFO activa.
- `BP_SoulHUD`+`WBP_SoulHUD` — HUD físico UMG con onda EEG por OnPaint+DrawLines, attach DIRECTO a la cámara del pawn, anchor TP_HudAnchor + cubo de cabeza, preview `bEditorPreview`. El UMGToolSet del MCP funciona (crear WBP, árbol, slots).
- Cierre: proto ameba ANCLADA al slot vía `BecomeHud()` + `TP_AmebaAnchor` (32,76 cm verificados); HUD validado en editor y Play.

**Hitos commiteados esa jornada:**
- ✅ Ceremonia de carga (`be5d485`) y rework de Entering / Acto 4 (`3bf1f3f`, `BP_BreathPacer` ritmo guiado 4/4/4×5; muere el cierre por conteo). Canónico: `blueprints/BP_Ceremony.md`, `BP_BreathPacer.md`.
- ✅ Acto 5 (Recognizing) reworkeado (`9bf2fe4`): `Progress` 0→1 con 10 saltos ease-out por latido O drift lento fuera del umbral — los dos caminos llegan.
- ✅ 2026-08-15: explicación de etapas del Hall (`BP_StageIntro`+`WBP_StageIntro`, `22ecddf`) — el widget es SOLO las píldoras con los nombres; la ameba y los anillos son un `BP_ProtoSoul` **REAL** al lado (corrección explícita de Beltrán: *"que sean reales, tal como las usamos en el world"*).

🔴 **DECISIÓN DE BELTRÁN (2026-08-14): OSC se integra AL FINAL, con toda la mecánica lista.** Hasta entonces se usan las variables de referencia existentes (BioHub con LFO, `BP_OSCReceiver.HeartRate` fijo 75.5); no tocar esa cadena. (Nota: el OSC real de /muse/* llegó el 2026-08-28 — ver [[estado-2026-08-28-paquete-y-apk]].)

Pendientes que quedaron agendados entonces: framework audio+haptics (1.d), carga final de la etapa 5, anillo Niagara por pulso de Recognizing, textos en inglés de `BP_TouchInstrPanel`. Próximo paso de aquel momento: Acto 6, Loving.
