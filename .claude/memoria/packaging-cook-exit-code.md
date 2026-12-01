---
name: packaging-cook-exit-code
description: "packaging Quest falla \"Cook failed\" aunque el cook tuvo éxito — diagnóstico exit code 1 vs result 0"
metadata: 
  node_type: memory
  type: project
  originSessionId: 34772209-5bc5-45e2-8698-3b27cf79f3fc
  modified: 2026-07-22T12:14:53.191Z
---

Al empaquetar para Quest, UAT puede reportar **"Cook failed / Unknown Cook Failure"** aunque el cook **sí funcionó**. Señal clave: en el Cook log aparece `LogCook: Display: Done!` y `Commandlet ... finished execution (result 0)` (éxito), pero el **proceso sale con código 1**. Causa: bajo `-CrashForUAT`, **cualquier log de verbosidad `Error:` hace exit 1**, aunque el cook en sí no falle.

**Diagnóstico:** abrir el Cook log (la ruta la imprime UAT, tipo `Saved/Cooked.../.../Cook-*.txt`) y buscar líneas `Error:`. Cada una cuenta para el exit 1.

**🔴 GameFeatureData — hay DOS errores opuestos según el estado del plugin (leer completo):**
La regla `PrimaryAssetTypesToScan` de `GameFeatureData` en `DefaultGame.ini` y el plugin **GameFeatures** (que es `EnabledByDefault:false`, hay que habilitarlo a mano) tienen que estar **coordinados**. Cuatro combinaciones, dos válidas y dos rotas:
- ✅ **sin regla + plugin OFF** → nada escanea GameFeatureData → limpio. **(estado correcto para esta obra, que NO usa GameFeatures)**
- ✅ regla + plugin ON → la clase carga, la regla es válida → limpio.
- ❌ plugin ON + sin regla → `Error: Asset manager settings do not include a rule for GameFeatureData` (el de 2026-07-19).
- ❌ **regla + plugin OFF** → `Error: Failed to load class /Script/GameFeatures.GameFeatureData` + `Ensure AssetBaseClassLoaded [AssetManagerTypes.cpp:82]` (el de **2026-07-22**).

- **2026-07-19:** estaba en el estado ❌ "plugin ON + sin regla" → se **agregó la regla** (quedó en el estado ✅ "regla + plugin ON", porque entonces GameFeatures estaba activo).
- **2026-07-22:** el plugin GameFeatures aparecía **deshabilitado** (no está en el `.uproject`; `EnabledByDefault:false`) pero la regla seguía → estado ❌ "regla + plugin OFF". Fix aplicado: **removida la regla** de `DefaultGame.ini` (comentada, sección `[/Script/Engine.AssetManagerSettings]`) → estado ✅ "sin regla + plugin OFF". El cook de Niagara/material (esfera de respiración) pasó limpio — NO era la causa. **Regla:** decidir por el plugin — si NO usás GameFeatures, mantené la regla FUERA; si lo habilitás, volvé a poner la regla.
2. ⚪ **No-fatal** — `LogHttpListener: Error: HttpListener unable to bind to 127.0.0.1:8000`. Es el plugin `ModelContextProtocol` (el MCP que usamos) intentando abrir el puerto 8000 durante el cook mientras el editor principal ya lo tiene. **Confirmado no-fatal:** el build siguiente funcionó con el editor+MCP corriendo. Si algún día SÍ bloquea, desactivar el plugin `ModelContextProtocol` antes de empaquetar (también es lo correcto para un release: no querés un server HTTP de dev en el APK) o empaquetar con el editor cerrado — pero eso corta la sesión MCP.

**Calidad del build:** `BuildConfiguration` estaba en `PPBC_Development`. Para máxima calidad/perf del build final → `Shipping` (en el diálogo de Package o en `DefaultGame.ini`). Ver [[soul-charger-target-quest]], [[video-packaging-quest]].
