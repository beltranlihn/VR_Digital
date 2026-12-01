---
name: verificar-recorte-del-elemento
description: "Verificar un cambio visual se hace recortando y ampliando EL ELEMENTO en tres estados, no comparando el cuadro entero ni diffeando pixeles de una escena animada"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c1bc374b-cad3-4a58-b100-e69f0ac28d32
  modified: 2026-09-25T10:02:28.274Z
---

Para decir *"se ve igual"* despues de tocar un material, shader o efecto, **la comparacion se hace
sobre el ELEMENTO recortado y ampliado (x2), en TRES estados: antes · con el cambio · restaurado** —
nunca sobre la captura completa del viewport.

**Why:** el 2026-09-25 declare "capturas identicas antes/despues" tras tocar el march de
`M_SlotChain_SC`, y el metaball de la cadena **habia desaparecido por completo**. Es un lavado
palido translucido de bajo contraste en una banda angosta del cuadro; a tamano completo su ausencia
no cambia la impresion general, porque los slots, los iconos y las 20 esferas de colores dominan la
lectura. Lo detecto Beltran mirando su propio viewport, no mi verificacion. Con el recorte ampliado
la diferencia fue obvia al primer vistazo.

**How to apply:**
- **Antes de tocar** el shader, guardar el recorte de referencia del elemento (mismo encuadre). Es
  el control positivo; sin el no hay forma honesta de comparar despues.
- Recortar el bounding box del elemento en cada estado, `resize x2`, apilar con etiquetas.
- El tercer estado (restaurado) es lo que prueba **causalidad**, no coincidencia.
- 🚫 **El diff numerico de pixeles no sustituye esto** cuando la escena anima por `Time`: mide la
  animacion. Medido: "antes vs restaurado" (mismo material) dio 4,7% de pixeles distintos, el mismo
  orden que "antes vs roto".
- 🚩 **Un PIE verde no cuenta como verificacion visual**: el log mide logica, no pixeles. La corrida
  decia `esferas=20`, `pad ON` y cero `Accessed None` con el metaball muerto.
- Si el elemento es de bajo contraste, mirarlo ademas contra un fondo que contraste, o subirle el
  brillo temporalmente para juzgar presencia/ausencia.

Relacionado: [[verificar-estado-estable-no-spawn]] · [[debugging-instrumento-sin-validar]] ·
[[estado-2026-09-24-6a-cirugia-shader-attracting]]
