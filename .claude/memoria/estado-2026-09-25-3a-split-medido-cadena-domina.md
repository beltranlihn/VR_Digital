---
name: estado-2026-09-25-3a-split-medido-cadena-domina
description: "SPLIT MEDIDO: la CADENA domina (>=8,93 ms, >=61%) contra 5,81 exactos de las 20 esferas; solo-esferas clava 72 fps; el plan se reordena a cadena primero"
metadata:
  node_type: memory
  type: project
  originSessionId: 2cfa6a98-aa59-486a-906e-63a5c1a4cb2b
  modified: 2026-09-25T12:51:10.934Z
---

# Estado 2026-09-25 (3ª): el split se corrió — LA CADENA es el costo dominante

Continúa [[estado-2026-09-25-2a-split-banco]]. Corrida 14:47, 8 fases, FFR 3 activo,
resolución del instrumento 0,25 ms. CSVs en `perf/split-2026-09-25/`.

## Los números
- modo 0 (todo): **22,83 ms** · modo 4 (solo cadena): **17,02** · modo 5 (solo esferas):
  **13,90 EN EL CAP** (sep 0,01) · modo 3: 13,89 en el cap.
- **Esferas: 5,81 ms EXACTO** (= m0 − m4, sin cap de por medio).
- **Cadena: ≥ 8,93 ms, COTA INFERIOR** (m5 capado). Reparto ≥61% cadena / 39% esferas.

## Las tres lecturas
1. 🔴 **La expectativa era la inversa** (yo aposté a las esferas). La cadena — UN objeto — es
   el problema: caja proxy diagonal ~500 para gotas de ~40 + inner loop 9 gotas × 32 pasos.
2. **Solo-esferas = 72 fps clavado**: las 20 esferas raymarcheadas TAL CUAL entran… pero AL RAS
   (mediana en el cap, ~36% de cuadros en banda) — sin margen.
3. **Matar las esferas no alcanza** (17,02 > 13,9): la cadena necesita trabajo SÍ O SÍ.

## Plan reordenado (en `docs/historia/PLAN-PERF-ATTRACTING.md`)
1. **Cadena primero, cero costo visual, iterando con `-Modos 0,4`** (el modo 4 es el A/B
   directo de la cadena): (a) proxy ceñido (tubo/cápsula en vez de `SM_ChainProxy_SC` caja);
   (b) A4 poda por gota (marchar solo las ≤4 relevantes).
2. **C esferas después** (premio exacto 5,81) para ganar margen — piso+esferas queda al ras.
   Antes del primer vértice: leer `ApplyLook` (lóbulo = P[1]/Rad0.y, no P[8]).
3. FFR 3: ⬜ **falta el veredicto de periferia de Beltrán**. m0 dio 22,83 vs 26,19 de ayer con
   FFR 1, pero es entre sesiones → no reclamable.

## Método que quedó pagado
- `resumen_modos.py` ahora marca `>=` cuando una fase del split queda en el cap (la mediana
  capada es cota superior → el costo derivado del OTRO lado es cota inferior). El costo del
  lado no capado sale EXACTO por resta contra m0.
- `-Modos` del ps1 acepta el argumento como texto y extrae dígitos (cmd parte por comas y
  PS leía "4,5,3" como 453 con separador de miles).
- APK 14:39 instalado con modos 4/5 + FFR3, OBB byte a byte, smoke con eco de Perf4/5 y
  `Set CVar xr.OpenXRFBFoveationLevel:3` verificado en el boot. Sin commitear todo el día.
