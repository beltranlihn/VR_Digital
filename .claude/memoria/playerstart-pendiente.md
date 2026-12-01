---
name: playerstart-pendiente
description: Pendiente acordado con Beltrán el 2026-08-28 - el arranque en el PlayerStart al reiniciar la experiencia se termina de afinar más adelante, no ahora
metadata:
  type: project
---

**Pendiente diferido a pedido de Beltrán (2026-08-28):** afinar **el arranque en el PlayerStart** cuando la experiencia se reinicia sola para el próximo usuario. Probó el APK y *"funciona bastante bien"* — así que lo que hay alcanza por ahora y **no hay que volver a tocarlo sin que él lo pida**.

**Why:** el pawn usa `SetTrackingOrigin(Stage)` y nunca recentraba, así que al recargar el nivel el usuario no caía exactamente en el PlayerStart (aparecía donde estuviera su cuerpo dentro del Guardian). El 2026-08-28 se agregó un recentrado automático al arrancar (`ArmRecenter` + `RecenterSeated` al final del `BeginPlay` del pawn, con 0,5 s de retardo). **Mitiga el problema pero no está afinado en visor.**

**How to apply:**
- Lo canónico está en el repo: [`blueprints/BP_VRPawn_SC.md`](la skill unreal-vr) — perillas `RecenterOnStart` (bool) y `RecenterDelay` (0,5 s).
- Si al retomarlo la obra aparece **girada** respecto de la sala, las palancas son el `Yaw` del nodo (hoy 0) o pasar `Options` a sólo `Position` en vez de `OrientationAndPosition`.
- 🔴 `BP_VRPawn_SC` está en `Core/` = **asset compartido**: coordinar antes de tocarlo.

Relacionado: [[estado-2026-08-28-paquete-y-apk]]
