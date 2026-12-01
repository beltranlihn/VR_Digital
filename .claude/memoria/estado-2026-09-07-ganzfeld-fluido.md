---
name: estado-2026-09-07-ganzfeld-fluido
description: "Ganzfeld reescrito (solo modo 2, simplex 4D, Veil = contorno); jornada cara por reconstruir 6 veces el subsistema equivocado"
metadata: 
  node_type: memory
  type: project
  originSessionId: 4e90c9f4-3819-4c48-969b-a48e35166655
  modified: 2026-09-07T17:34:24.041Z
---

2026-09-07, 4ª tanda. Beltrán pidió dejar **solo el modo 2** de `BP_Ganzfeld_SC` y ocultar las perillas de los otros dos (código intacto, `Instance Editable = false`). Eso salió bien. Después reportó *"las perillas de flow no hacen nada"* y ahí empezó lo caro.

Estado final: modo fluido **reescrito** con **simplex 4D de Ashima/Gustavson** en un nodo `Custom`, y el **Veil derivado del contorno del propio degradado** (ya no es un ruido aparte; se anima solo). Bajó de 6 muestras de ruido a 3. Detalle completo y las fórmulas: tracker `BP_Ganzfeld_SC.md`, sección de cierre.

**Why (lo que hay que no repetir):** hice **seis** reconstrucciones distintas del fluido y Beltrán decía *"sigue igual"* cada vez — porque el pulso venía del **Veil**, una cadena que nunca miré, con `VeilAmount = 3,13` tapando todo. Y escribí ruido de valor a mano en vez de buscar el canónico. Él me lo tuvo que decir: *"busca en internet, te aseguro que está la respuesta"*, y *"haz un análisis primero en vez de ajustar a la loca"*. También me marcó el costo: **~130k tokens gastados demostrando un síntoma que él ya me había dado en cuatro palabras**.

**How to apply:** las tres reglas quedaron canónicas en `gotchas.md` §316b-319 — (1) al **segundo** "sigue igual", parar y preguntar *quién más escribe a este output*; (2) buscar la implementación canónica antes de escribir matemática de shader; (3) el alpha de un `lerp` no es perilla de intensidad, y una perilla autorada fuera de rango es **prueba** de que está mal diseñada. Ver [[beltran-autora-mirando]] y [[nota-en-negativo-provoca-rebuilds]].

🔴 **Pendiente y sin verificar: VISOR y medir el FILL** — superficie opaca a pantalla completa con 3 simplex 4D, es el riesgo real. 🔴 **Nada commiteado** (sigue la racha; ver [[estado-2026-09-07-voidfield-giro]]). ⚠ Le pisé valores de la instancia `GAL_3_Ganzfeld` que estaban autorados sobre el sistema roto (FlowScale 626,7 · FlowSpeed 15,7 · VeilAmount 3,13); los nuevos son punto de partida mío, no decisión suya. ⚠ `GAL_9_Ganzfeld` pasó de modo 0 a 2 al fijar el CDO.
