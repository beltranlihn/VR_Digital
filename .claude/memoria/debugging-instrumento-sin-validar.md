---
name: debugging-instrumento-sin-validar
description: La autopsia del beam invisible — un día perdido por confiar en un instrumento de medición nunca validado y por encima de la observación directa del usuario
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 5b390e6d-55f9-4d72-b47a-f5a4b1f23bd8
  modified: 2026-08-05T11:33:54.515Z
---

El 2026-08-04 se perdió **un día entero** depurando por qué un beam de Niagara no se veía, y el 2026-08-05 lo mismo se resolvió en **20 minutos**. La diferencia no fue conocimiento técnico sino **método**. Las tres fallas, en orden de daño:

1. **Instrumento sin control positivo.** Construí un aparato de medición (capturas del viewport del editor + medición de píxeles vía subagente) y **nunca lo validé contra algo que supiera visible**. Dio 13 negativos seguidos y los tomé como evidencia. Un instrumento que jamás produjo un verdadero positivo **no distingue "no está" de "estoy ciego"**.
2. **Ignoré al usuario como oráculo.** Beltrán dijo dos veces, textual, que el asset se veía sin problema en su viewport. Seguí confiando en mis capturas por encima de su observación directa.
3. **Edité en cadena un `.uasset` sin versionar** (`??` en git), 8 veces, sin respaldo. Cuando quise volver al estado bueno conocido ya no existía: un problema de diagnóstico se volvió corrupción irreversible.

Además: cambié dos variables por experimento en al menos una ronda, y **nunca me salí del marco** "por qué no dibuja" — la solución real era estructural (poner el componente Niagara en el actor que ya estaba attacheado a la mano, y el origen salía gratis de la transform).

**Why:** el costo asimétrico es brutal. Validar el instrumento cuesta 1 iteración; omitirlo costó un día. Y anuncié como "causa raíz" una cadena donde solo el primer eslabón estaba medido y el resto era inferencia no verificada — que además era falsa.

**How to apply:**
- Antes de creerle a cualquier medición (captura, log, parser, script): **hacela detectar algo que sé que está presente**. Sin control positivo, un negativo no es evidencia.
- **Si el usuario reporta algo que contradice mi herramienta, gana el usuario.** Parar y reconciliar, no seguir con mi hipótesis. Para VFX/VR el oráculo es **el visor**; pedir un test de 5 minutos no es molestar, es el camino corto.
- **Antes de la primera edición de un asset binario: commitear o copiar el `.uasset` al scratchpad.** Si está untracked, decirlo y frenar ANTES, no después.
- Un experimento = **una variable**.
- **Regla de parada: 3 fallas del mismo bucle → el problema es el marco, no el próximo intento.** Preguntar "¿estoy midiendo bien?" y "¿esto tiene que vivir acá?".
- Al reportar, separar **medido** de **inferido**. Una inferencia sin verificar no se anuncia como hallazgo.

El detalle completo, con el caso concreto, está en la skill: `.claude/skills/unreal-vr/references/workflow.md` §0. Ver también [[soul-charger-declarado-no-aplicado]] — es la misma familia de error: confundir lo declarado con lo efectivo.

🔁 **Recurrencia 2026-08-25 (3ª vez):** una captura del viewport sacada **inmediatamente después de recompilar un material** mostró los anillos desaparecidos, y casi quedó documentado que `BLEND_Translucent` no servía — cerrando el único camino que resolvía el pedido de Beltrán. Era el **shader todavía compilando**: con 4 s de espera el mismo cambio se ve perfecto. El control positivo barato (volver al modo anterior y ver si la captura sí muestra algo) habría costado una llamada. Detalle en `gotchas.md` §218.

🔁 **Recurrencia 2026-09-27 (4ª vez): dije "compiló limpio" con un instrumento que no puede
detectar el fallo.** Verifiqué un material con `MaterialInstanceTools.list_parameters` — método que
yo mismo había escrito en `toolsets.md` como *"si el nombre está ahí, compiló"*. Devolvía los 43
parámetros mientras el material tiraba `Failed to compile Material for platform PCD3D_ES31, Default
Material will be used in game`. Se lo afirmé a Beltrán **dos veces**.

Y al ir al log casi me equivoco en el otro sentido: los errores que encontré eran de **7 segundos
antes**, de un compile intermedio en el que un pin todavía no estaba conectado. Leerlos sin mirar la
hora habría dado un falso negativo.

👉 **El método bueno, que costó 3 llamadas:** `wc -l` del log → `recompile` → grepear **sólo las
líneas nuevas**. El corte por línea es lo que convierte el log en instrumento; sin él se leen
errores de otro momento. Y el mensaje real del compilador de materiales
(`(Node Custom) ... missing input 12 (LDir)`) **no llega al buffer de `LogsToolset`**: está en
`VR_Test/Saved/Logs/VR_Test.log` y se busca con Grep.

🔑 **Lo general: un chequeo que devuelve lo mismo con el sujeto sano y roto no es un chequeo.**
Antes de usar algo como verificación, preguntarme *"¿qué se vería si esto estuviera mal?"*. Si la
respuesta es "igual", no sirve. Corregido también en la skill (`toolsets.md`).
