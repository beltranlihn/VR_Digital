---
name: entorno-elegante-lecciones
description: "Lo que Beltrán aprobó y rechazó en el entorno elegante (22-11): polvo siempre claro, nada de velos o rayas, sin anillos cerrados, escala vasta, portar lo que ya anda (motas de Mind, mapeo del blob); verificar a simple vista"
metadata:
  node_type: memory
  type: feedback
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-22T21:58:01.429Z
---

Reglas que salieron de su prueba en VR Preview del entorno elegante ([[entorno-breath-elegante]]), 2026-11-22:

1. **Polvo y partículas SIEMPRE claros y translúcidos, nunca oscurecidos.**
   - Las motas "en sombra" pardas se vieron "sucias".
   - Los velos de arena de las crestas se leyeron como "líneas como de sombras en las lomas, horribles".
   - Él quiere "partículas translúcidas moviéndose suave".
2. **Cuando ya existe algo que le gusta, se porta tal cual.**
   - Mi polvo propio (4 capas) no le gustó; las motas de Mind portadas, sí.
   - La respiración solo se sincronizó al copiar EXACTO el mapeo del metaball de Breath.
   - Las estelas que agregué al aire de la boca las rechazó: "déjalo como estaba originalmente".
3. **Un efecto nuevo tiene que verse a simple vista desde todas las direcciones.**
   - "Discreto por defecto" terminó en "ni se notan".
   - Verificar sin multiplicar, desde 4 direcciones más una mirando hacia arriba, antes de entregar.
4. **Escala: "estar al centro de un lugar re grande".**
   - La primera fila de lomas va a ≥ 30 m.
   - Nada de anillos cerrados alrededor del asiento: se lee como el labio de un cráter.
   - La altura crece desde el frente hacia atrás, para ver la extensión.
5. **El movimiento debe "sentirse siempre nuevo"**: la misma loma que sube y baja en el mismo lugar es predecible.
6. **Respiración: el cambio de estado es instantáneo pero suave.**
   - La única suavidad es la del rig. No se agregan seguidores encima.
   - Velocidades = fase integrada, nunca tiempo × velocidad.
7. **Proceso:**
   - Él prueba en VR Preview; no toco el MCP mientras está adentro. El agente revisa `IsPIERunning` antes de cada tanda.
   - Estimar tiempos con la duración medida de la tanda anterior, no con una cifra fija. Me repetí "30-40 min" y él lo notó.

**Why:** cada una de estas reglas vino de una corrección suya en el visor el mismo día.
**How to apply:** en cualquier entorno, partícula o mecánica de respiración nueva de la obra o la V6, partir de estas reglas antes de proponer.
