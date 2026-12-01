---
name: noche-2026-10-01-correcciones-y-apk
description: "Mandato de Beltrán (2026-10-01 ~06:50): arreglar ~35 correcciones de su prueba, hacer APK, instalarlo en el Quest enchufado y testearlo solo; lo muestra hoy"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-10-01T05:33:29.694Z
---

Beltrán se fue a dormir después de probar la Obra entera y dictó 6 notas de voz con correcciones, guardadas tal cual en `docs/historia/NOTAS-BELTRAN-2026-10-01-correcciones.md`. El plan y su avance están en `docs/historia/PLAN-CORRECCIONES-2026-10-01.md`.

Mandato: planificar, implementar todo, empaquetar un APK, **dejarlo instalado en las gafas (quedaron enchufadas) y testearlo en el APK** sin él. Lo muestra hoy: "si no funciona sería un fraude". Esa noche el permiso de instalar el APK es explícito; en otra sesión, vuelve la regla de no instalar sin pedido.

**Why:** los glitches (manos duplicadas, silencios entre ambientes, VO faltantes, Alma hablando antes de aparecer) hacían sentir la obra trabada.

**How to apply:** priorizar lo que rompe el flujo antes que el pulido; verificar cada arreglo en PIE y al final en el APK (logcat); no commitear sin pedido; dejar un informe claro para la mañana. Relacionado: [[narrativa-orquestador-manda]], [[no-lanzar-agentes-en-paralelo]], [[tiempos-por-timeline-no-por-sonido]].

**Resultado (10:05):** APK final (10:01) instalado y probado en el Quest. La obra entera corrió sin errores y se reinicia sola después de los créditos. Informe: `docs/historia/INFORME-NOCHE-2026-10-01.md`.
- La medición en el visor encontró el **Hall a 42 fps**, por ruido procedural a pantalla completa en `M_Hall_Interior_SC`.
- Quedó en **62,5** con la textura de ruido `T_HallNoiseRG_SC` y la junta de baldosas acotada al piso.
- Falta ~1 ms: el haz del óculo, `BP_LightShaft_SC`. No se tocó porque es un look aprobado.
- Receta en `references/materials-vr.md`.

**Lección:** el PIE no mide rendimiento. Cada APK se mide por tramo con `logcat -s VrApi` (`FPS=`, `App=`). Antes de adivinar, se bisecciona en el visor con broadcasts de consola (`ShowFlag.X 0/2`). Ojo: **`logcat -c` borra el buffer que otro script está volcando**; así se perdió el log crudo de la corrida 1.
