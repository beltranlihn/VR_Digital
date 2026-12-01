---
name: estado-2026-08-28-paquete-y-apk
description: 2026-08-28 - el paquete ameba+dibujo+esferas quedó proporcional y anclado, el OSC real conectado en el puerto 10000, y se empaquetó el APK "SoulCharger" en el escritorio para la prueba de punta a punta en visor
metadata:
  type: project
---

**2026-08-28.** Tres tandas sobre el final de la obra, todo verificado por medición en PIE con cero `Accessed None`, **todo guardado y SIN COMMITEAR**.

1. **El paquete** (ameba + dibujo + esferas como una sola pieza, según el boceto de Beltrán): la diagramación pasó de centímetros fijos a **proporciones del halo** (`LayoutPackage()`), y el dibujo y las esferas se attachean a **anclas que llevan la escala de la ameba**. `TP_portrait_soul` bajó de escala 1,0 a **0,3** para que no se agrande al pasar al retrato. El viaje al corazón usa smootherstep sobre `CatchTime` = 3 s (se borró `CarrySpeed`).
2. **El dibujo desaparece** al atraer la ameba (`ArmCarry` → `DropMyDraw` → `Sensor.DropSignature`), con guarda `HasDraw`.
3. **OSC real**: puerto **10000**, `/muse/calm`, `/muse/heart_rate`, `/muse/sensor_active`.

**Why:** el detalle técnico es canónico en el repo (`blueprints/BP_ProtoSoul_SC.md`, `BP_Portrait_SC.md`, `BP_Sensor_Soul.md`, `BP_BioHub.md`, `gotchas.md` §257-261, `docs/historia/PLAN-CIERRE-2026-08-27.md` §10). Esto es sólo el puntero de estado.

**🔴 Las dos trampas del día, ambas de instancia contra CDO:** el `bFakeSignal` del BioHub estaba en **true en la instancia** del nivel (habría pisado la señal real), y su puerto era el **8000 — el mismo del servidor MCP**. Y las variables nuevas del alma nacieron en cero en las 5 amebas colocadas, por sexta vez.

**How to apply:**
- APK en `C:\Users\beltr\Desktop\SoulCharger\Android_ASTC\` (Development, ASTC, `com.almadigital.soulcharger`). **FULL COOK de 1008 paquetes, sin errores** — no es un cook incremental viejo. Se instala con `Install_VR_Test-arm64.bat`. Se borraron las carpetas viejas `SoulChargerV2` y `SoulCharger_APK`.
- Estado del build: `DebugStartRoom = -1`, `bAutoTest = false`, `StepTimes = [0,90,240,0,300,300]`, `ExploreSeconds = 60`, robot apagado, todas las flags de debug en false. **Beltrán pidió explícitamente el -1** (es la excepción a [[no-tocar-flags-debug-del-director]] para esta corrida).
- Cambio propio a avisar: el cono de apuntado de la constelación pasó de 9° a **14°**, por el precedente del picker (10° era demasiado estrecho en visor).
- ⬜ El OSC **no se probó con un emisor real**. Si no llega nada: firewall/red → puerto → tipo del argumento → dirección exacta.

Relacionado: [[estado-2026-08-27-cierre-f1-f5]] · [[instance-editable-nace-en-cero]] · [[soulcharger-version-limpia-v2]]
