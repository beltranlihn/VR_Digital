---
name: estado-2026-09-25-4a-tubo-proxy-cadena
description: "Proxy ceñido de la cadena HECHO (SM_ChainProxyTube_SC, Blender headless) y verificado sin visor; FFR3 aprobado a ojo; falta medir -Modos 0,4,5,3 (éxito = modo 4 en el cap)"
metadata:
  node_type: memory
  type: project
  originSessionId: 2cfa6a98-aa59-486a-906e-63a5c1a4cb2b
  modified: 2026-09-25T13:17:07.098Z
---

# Estado 2026-09-25 (4ª): el tubo proxy de la cadena — hecho y verificado, midiéndose

Continúa [[estado-2026-09-25-3a-split-medido-cadena-domina]]. FFR 3 **aprobado a ojo** por
Beltrán ("no noté nada raro") → queda en 3, comentario actualizado en `AndroidEngine.ini`.

## Lo hecho
- **`SM_ChainProxyTube_SC`**: tubo 10 anillos × 10 lados (102 verts) por el arco real de C0..C7,
  radio 26, generado con **Blender headless** (`--background --python` — no hace falta el MCP
  vivo para geometría procedural; blender.exe en Program Files\Blender Foundation\Blender 5.2).
  Reemplaza la caja 120×340×120 (gotas R≈13,6 máx en arco ±62 → ~5× menos píxeles de frente).
- El cambio vive en **template Y instancia** (la instancia tenía override → escribir en ambos).
- Caja vieja `SM_ChainProxy_SC` queda como rollback.

## Método de verificación que FUNCIONÓ (sin visor)
El lavado a alpha 0,156 no se resuelve en capturas de editor → **bold temporal**:
`ChainTransparency` 0 en el MID + **modo 4** (cadena aislada del banco) + recorte ampliado,
2 fases del swell. Sin cortes contra el tubo. Restaurado el 0.15575799345970154 exacto.
⚠ `ChainTransparency` es TRANSPARENCIA (1.0 = invisible) — primer intento la borró en vez de
engrosarla. ⚠ El reloj del log del editor corre ~2 h detrás del local (comparar contra los
timestamps de LogModelContextProtocol, no la hora de pared). ⚠ MID: parámetros por
`ObjectTools.set_properties` con `scalarParameterValues` COMPLETO (MaterialInstanceTools
rechaza MIDs).

## La corrección de Beltrán que salvó la verificación
Yo celebré "la cadena renderiza" mirando una bola gigante… **de otra estación** (cámara del
FocusOnActors a 1,5 km del actor). Confirmado después: el master solo lo usan cadena +
MI_OrbBlob (grep .uasset) → el split sigue válido. La cadena real está en (362790, 100000, 70).

## Falta
1. Build con el tubo (corriendo al escribir esto) → instalar → `-Modos 0,4,5,3`.
   **Éxito = modo 4 pegado al cap de 72 Hz** (antes: 17,02 ms).
2. Ojo de Beltrán en visor: **la fusión al acercar una esfera al slot** (la gota 9 puede asomar
   fuera del radio 26 mientras se sostiene cerca). Si se corta: regenerar tubo con más radio.
3. Si no alcanza: A4 (poda por gota). Después C esferas (5,81 ms exactos).
