---
name: filtro-de-medicion-tambien-es-hipotesis
description: "El filtro que limpia una medicion es una hipotesis mas y hay que validarlo igual que al instrumento. Un filtro construido sobre una premisa no verificada no da un numero malo: RECHAZA datos buenos y parece rigor."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 07978b97-38fa-41ef-8c17-798f89f083c9
  modified: 2026-09-24T17:31:21.022Z
---

**La regla: cuando escribo codigo que DESCARTA muestras, ese criterio es una hipotesis y se valida
antes de usarlo.** Un instrumento mal calibrado da un numero equivocado y se nota. Un **filtro** mal
fundado hace algo peor: **tira datos buenos y se ve como rigor metodologico.**

**El caso (2026-09-24, midiendo la Quest).** Una captura con el visor en la mesa salio con
`FrameTime` 24,67 ms y `MaxFrameTime` 33,33 ms constante. Deduje que `MaxFrameTime` = 33,33 delataba
"casco sin usar" (cap de 30 fps) y escribi el analizador para descartar esos cuadros. Sonaba prolijo.

🔑 **`MaxFrameTime` vale 33,33 SIEMPRE, con el visor puesto o no.** No indica nada. Beltran jugo un
minuto entero, mi analizador declaro *"MEDICION NO VALIDA, repetir con el casco puesto"* y le hice
perder una pasada. Los datos estaban perfectos: mirando la serie temporal a mano, su minuto se veia
clarisimo (tramos de 14-22 ms entre mesetas de 25).

**Why:** valide que el CsvProfiler grababa (control positivo del instrumento) pero **no valide el
criterio de limpieza**. Le crei a una correlacion vista en UNA captura — donde ademas no habia
contraejemplo posible, porque en esa captura el visor nunca estuvo puesto.

**How to apply:**
- Antes de filtrar, preguntar **que valor toma la senal en el caso contrario**. Si nunca observe el
  caso contrario, no tengo filtro: tengo una corazonada.
- Preferir **controlar la ventana** antes que detectarla a posteriori. La solucion que si funciono fue
  que el script arranque a grabar despues de una cuenta regresiva: la validez la garantiza el
  procedimiento, no una columna.
- Cuando exista, usar un control que cambie **por construccion** con lo que se esta probando: en el
  test A/B de resolucion, `RenderTargetPoolSize` cambia solo si la resolucion cambio de verdad. Eso si
  es un control; `MaxFrameTime` era una coincidencia.
- Y si el filtro rechaza datos que el usuario dice haber generado bien, **creerle a el y sospechar del
  filtro** — es [[verificar-estado-estable-no-spawn]] aplicado al analisis.

Relacionado: [[debugging-instrumento-sin-validar]] · [[medir-a-la-segunda-hipotesis]] ·
[[verificar-estado-estable-no-spawn]] · [[estado-2026-09-24-5a-performance-attracting]]
