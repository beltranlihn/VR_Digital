---
name: no-compilar-con-pie-corriendo
description: compile_blueprint con PIE vivo colgó el editor y hubo que matarlo; el orden es StopPIE → compilar → StartPIE
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e73baea3-4356-4aff-a748-295eb724a4ce
  modified: 2026-08-11T22:46:30.841Z
---

Nunca llamar `compile_blueprint` con PIE corriendo. El 2026-08-11 dejó el editor sin responder, con la memoria creciendo (11,7 → 12,0 GB en 20 s) y la CPU al palo; a los ~7 minutos no había vuelto y hubo que `Stop-Process`.

**Why:** recompilar con una sesión de PIE viva re-corre `BeginPlay` sobre las instancias del mundo y toca clases que el juego está usando. Además mete **errores falsos** en el log (precargas duplicadas, refs nulas) que después se persiguen de gusto: comparar el timestamp del error con el del compile antes de investigarlo.

**How to apply:** el orden es siempre `StopPIE` → `compile_blueprint` → `StartPIE`. Y `save_assets` **antes de cada `StartPIE`**: es lo que hizo que matar el editor no costara nada. Para diagnosticar un cuelgue sin MCP, `Get-Process UnrealEditor | Select Responding, WorkingSet64, CPU` **dos veces**: si la memoria crece, no se recupera sola.

Está documentado en la skill (`SKILL.md`, sección del bucle de verificación) — ver [[no-reimplementar-scripts-de-la-skill]] y [[debugging-instrumento-sin-validar]].

**Recaída 2026-09-21 (V3), y cómo pasó:** lancé un PIE **para medir** (dónde caía el pawn con `DebugStartRoom 2`), y **no lo cerré** antes de ponerme a arreglar. Después hice tres `compile_blueprint` de `BP_Director_Story` con ese PIE vivo. Cada compilación reinstanció el director **dentro del PIE** y volvió a correr `DebugBoot`: tres saltos de debug en la misma sesión. El log le mostró a Beltrán decenas de `Accessed None` en `Picker.Awake` (candidatas ya destruidas) y `WinnerRef`, que eran solo de eso. Encima, ese PIE mío lo atribuí a él ("tu PIE") y le creí la "verificación" que hice sobre la sesión reinstanciada. La prueba limpia posterior dio cero errores.
👉 **Un PIE que se abre para medir se cierra en la MISMA tanda de llamadas** (StartPIE → leer → StopPIE). Antes de compilar, contar actores `UEDPIE`: si hay, primero `StopPIE`. Y un "no puedo guardar, el asset no existe" en medio de una sesión es la señal de que hay un PIE abierto.
