---
name: no-pisar-valores-del-editor
description: "Los valores de instancia que Beltran deja en los niveles de test son los FINALES del proyecto: no pisarlos ni limpiarlos; al portar, copiar la instancia, no el default del BP"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 58b6deef-0646-4d89-9949-0501101fc94b
  modified: 2026-08-25T13:46:23.335Z
---

Pedido explicito de Beltran (2026-08-25): *"Cuando edites, no cambies la ubicacion o los parametros
que yo deje en el editor. Para no perderlos"*.

**Why:** el MCP maneja SU editor, y el trabaja en paralelo ajustando cosas a mano. Mientras yo construia
`BP_BreathRing_SC` el habia afinado radio, divisiones, tiempos, grosores y la posicion del actor; cada
vez que yo seteaba una propiedad de instancia o movia el actor "para capturar", le pisaba el trabajo.

**How to apply:**
- **Antes de tocar nada**, leer y registrar los valores de instancia y la transform del actor; al terminar,
  releerlos y confirmar que quedaron iguales.
- Para verificar visualmente, mover **la camara** (`SetCameraTransform`), nunca el actor.
- Los defaults van en el **CDO**, no en la instancia.
- Excepcion legitima: una variable **nueva** que nacio en 0 por el motor no es un valor suyo — inicializarla
  al default es restaurar la intencion, no pisar. Avisarselo igual.
- Y cuando el codigo dependa de una variable instance-editable nueva, poner **guarda** (0 -> default), asi
  la instancia vieja no se rompe sin que yo la toque. Ver [[instance-editable-nace-en-cero]].

**Regla ampliada (2026-09-30, vía Narrativa, para todas las sesiones):** los valores que Beltrán deja en cada **nivel de test de etapa** (paletas, colores, instancias) son los **FINALES del proyecto**.
- Nadie los pisa ni los "limpia".
- **Al portar algo al nivel final se copian los valores de la INSTANCIA, no los defaults del BP.**
- Un nivel suyo sin guardar (dirty) no se guarda ni se descarta: no cambiar de nivel hasta que él lo guarde (caso `L_TBTest_SC`).
