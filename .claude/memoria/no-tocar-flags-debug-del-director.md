---
name: no-tocar-flags-debug-del-director
description: "DebugStartRoom / bAutoTest de BP_Director_Story las maneja Beltran: mientras iteramos una etapa, DebugStartRoom se DEJA en esa etapa - nunca devolverlo a -1 por prolijidad"
metadata:
  type: feedback
---

**`DebugStartRoom` y `bAutoTest` (instancia de `BP_Director_Story`) las maneja Beltrán, no yo.**

🔴 **Mientras estemos ajustando una etapa, `DebugStartRoom` se queda apuntando a ESA etapa.** No se devuelve a `−1` al terminar mi prueba: él prueba a continuación y necesita el atajo. Ejemplo: iterando el dibujo de Surrounding → queda en **5**.

**Why:** se lo pedí que me lo repitiera dos veces. El 2026-08-25: *"si estamos testeando ahora en hall, es medio lento tener que volver a ajustar ese valor todo el rato"*. Y el 2026-08-31, después de que se lo volviera a romper tres veces en una sesión: *"cuando estemos haciendo ajustes de una etapa, no vuelvas el debug director a −1"*.

⚠ **El modo en que fallé la segunda vez:** él me había pedido `−1` para **un packaging**, y yo tomé ese `−1` como "el valor de Beltrán" y lo restauré después de cada prueba de PIE. Un valor que pedimos para empaquetar **no es** el valor de trabajo. Sólo vuelve a `−1` cuando el objetivo explícito sea **empaquetar o correr la obra entera**.

**How to apply:**
- Antes de PIE, **leer** el valor; si necesito otro, cambiarlo y al terminar dejarlo **en la etapa que estamos trabajando**, no en el default.
- `−1` sólo si él lo pide para un build o una corrida completa.
- Vale igual para cualquier palanca de autoría que él esté ajustando en vivo — ver [[no-pisar-valores-del-editor]] y [[instance-editable-nace-en-cero]]: **manda la instancia**, y sus valores son datos de autor.
