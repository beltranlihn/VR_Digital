# TK-37 · QA · el círculo negro al final del título de cada etapa

## Plan
- **Objetivo:** identificar con evidencia qué es el círculo negro, la esfera que vio Beltrán en VR Preview al final del título de cada etapa. Se identifica el actor y el componente. No se arregla: se devuelve al dueño.
- **Tareas del tablero:** V7-210 (QA de la ola 2). El defecto se anota en la tarea del dueño cuando se sepa quién es.
- **Riesgo:** B. Solo lee. Lo único que escribe es en el mundo del PIE: `TimeDilation` del WorldSettings, y `Driver` de las pieles en el control causal. Ese mundo se descarta con el `StopPIE`. También escribe los `.txt` de las capturas.
- **Assets que se CREAN:** ninguno. **Assets que se MODIFICAN:** ninguno. En la instancia del director, `DebugStart` se cambia y se vuelve a −1 sin guardar.
- **Nivel abierto que necesito:** `L_SoulCharger_V7`. Si entra en el turno, también `L_SoulCharger_Obra` para comparar; los dos se abren solo con `is_dirty` en falso.
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/qa/corto/titulo_negro.py`, con su versión para pegar `titulo_negro_min.py`. Probado en seco a las 15:40: los cinco modos corren contra un editor simulado; el control positivo da visible y el negativo, oculto.
- **Duración estimada:** 35 min.
- **Punto seguro de corte:** después de cualquier etapa (`StopPIE` y `DebugStart` −1).

### Qué puede ser (pensado sin editor, en orden de sospecha)
1. **La piel de Alma V7 (`BP_AlmaV7_SC`) en su aparición.** Al final del título (fase 0, T ≥ 4,7) el director hace `AlmaIn(K)`: lleva `ObraAlmaA`/`B` a `sc<K>_in` y la Alma aparece. Es lo único que nace en ese instante en todas las etapas, y es nuevo en la V7. La Alma vieja era translúcida y luminosa: aparecía desde la nada. La piel nueva es **opaca y unlit** (`M_AlmaLab_SC`) y aparece por escala, desde 0,0005.
   - Su lado en sombra se pinta con `cShadow` (azul oscuro) y la luz es una dirección fija del mundo (`lightAz` −68°, `lightEl` 36°). Si en una celda la cámara mira desde el lado de la sombra, se ve un disco oscuro.
   - Sobre el velo de la etapa, que es claro y de color, ese disco se lee como "un círculo negro". En el Hall el fondo es oscuro y no se nota.
2. **El cuerpo o el aura de la Alma vieja del Driver**, que `V7HideOld` debería tener ocultos. El aura (`M_AlmaAura_SC`) es **AlphaComposite premultiplicado**: si queda visible con color 0 y alfa > 0, pinta **negro**. Es una esfera de 66 a 90 de radio, más grande que Alma.
3. **El plano `Title` del director con algo opaco detrás.** Si el título no es aditivo, una malla opaca que está detrás se ve a través del plano mientras el título se va (4,6 → 5,6).
4. **Lo demás nuevo de la V7 que vive en todas las etapas:** el HUD2 con el contenedor chico, el contenedor grande (`Pivot` 0,001 en reposo) y el protosoul V7 (TK-28).
5. **Poco probable:** el portal y su membrana (ocultos en el CDO, viven en `V7_Hall`), `BP_HallTitle_SC` (solo en el Hall), la esfera del cielo de la celda y el velo (con `Amount` 0 a esa altura de la apertura; la ventana blanca A es solo de la fase 9).

### Cómo se prueba (cada etapa: `DebugStart` 10 · 20 · 30 · 40 · 50)
1. `IsPIERunning` falso · `is_dirty` · `DebugStart` = 10 en la instancia del director → `StartPIE` en una llamada aparte.
2. `MODO 'lento'` apenas arranca: `TimeDilation` 0,1 solo en el mundo del PIE. La ventana de T 4,2 a 7,0 pasa a durar ~28 s. Si al leer ya va por T > 4,2, se detiene y se arranca de nuevo.
3. `MODO 'censo'` en T ≈ 3,5, con el título a la vista: la lista de lo visible frente a la cámara (cono de 60°, hasta 80 m) y de todos los sospechosos.
4. `MODO 'ventana'` de T 4,2 a 7,0: cada cuadro posible, la piel de Alma (`Scale`, `Presence`, `AppearT` del Driver), el aura, el cuerpo viejo, el título y el HUD, con distancia y ángulo. Captura del editor en T 4,2 · 4,7 · 4,9 · 5,2 · 5,6 · 6,2 · 7,0.
5. Si aparece el círculo, va el **control causal**: misma etapa otra vez, con `MODO 'sin_alma'` antes de T 4,2 (Driver None: la piel se oculta por su propia lógica). Si el círculo desaparece, es la piel. Ojo: sin Driver la piel deja de ocultar el cuerpo viejo, que entonces puede verse luminoso. Eso también discrimina.
6. Si entra: la misma ventana en `L_SoulCharger_Obra` (`ETIQUETA 'obra'`). Si ahí no hay círculo, es una pieza de la V7.
7. `MODO 'normal'` → `StopPIE` → `DebugStart` −1 releído.

**Controles:**
- positivo: el plano `Title` del director tiene que salir visible y dentro del cono, y en las capturas se tiene que leer el texto;
- negativo: `BP_PortalV7_SC` tiene que salir oculto;
- captura vieja: dos capturas seguidas con el mismo hash no son resultado.

**Juicio:** el círculo es la pieza que, en las capturas en que se ve el disco oscuro, está visible, en el cono y a la distancia que corresponde, y que en el control causal se lleva el disco con ella. Sin control causal no hay veredicto, solo un sospechoso.

**Límite:** `CaptureEditorImage` es baja resolución (todo el escritorio). Sirve para ver un disco oscuro sobre el velo, no para juzgar el color fino. El color en el visor es de Beltrán.

## Acta
(al devolver)
