# TK-32 · MEC · el cuadro de resultados con la malla del panel de instrucciones (pedido de Beltrán, 13:55)

## Plan
- **Objetivo:** *"En el cuadro de resultado final, adáptalo para que sea el mesh nuevo que creamos de instrucciones"*. El cuadro pasa a la malla del panel aprobado (`SM_PanelInstr_SC`, 137 × 75 cm, R 1,5 m). El **contenido no cambia**: imágenes, textos, el dibujo, SHARE/DON'T. La melodía va en puntitos (INT, TK-30).
- **Qué hay hoy y dónde vive** (trackers `BP_ResultsArt_SC.md` y `BP_JourneyContent_SC.md`; se relee en vivo con la fase `leer`):
  - **Marco** `BP_ResultsArt_SC` (`/Game/SoulCharger/Shared/Results/Blueprints/`), en el persistente, con la cara en +X y el ancho en Y. Tiene `Glass` (lámina), las 4 ventanas `WinCalm/Heart/Breath/Melody` en z 26/3/−18/−38 (con colisión QueryOnly Destructible para el **láser del hover**), `Rim`, `Trace`, la cajita `Tip` (z 62,5) y `Appear` (`BPC_AppearLuz_SC`, la entrada "luz primero", `K*` para fundir el contenido).
  - **Contenido** `BP_JourneyContent_SC`: 6 quads con render targets (título 43,25 · calma 26 · ritmo 3 · respiración −18 · melodía −38 · tip 62,5; 103 cm de ancho), material **aditivo** unlit, sort 7. El director lo cuelga del marco (SnapToTarget) en `ResultsShow` y castea el padre a `BP_ResultsArt_SC` para los `K*`.
- **Diseño mínimo (peldaño 3, hija):** `ObraV7/Blueprints/BP_ResultsArtV7_SC`, **hija de `BP_ResultsArt_SC`** (el director y el contenido la encuentran y la castean igual; cero cirugía).
  - Componente nuevo `Panel` (`SM_PanelInstr_SC`, slot 0 `M_PanelInstr_SC`, slot 1 `MI_PanelInstrLamina_Results_SC`) en la raíz, girado (yaw −90: la cara +Y del panel mira al +X del cuadro), escala 1/0,65 y corrido −7 cm locales (−4,55 cm de mundo). Así la lámina cóncava queda **detrás** del contenido plano en todo su ancho: en el borde del contenido la lámina avanza 3,78 cm y queda 0,4 cm detrás.
  - **El cuadro entero se escala a 0,65** (dato de la instancia). El contenido de hoy (103 × 96 cm) queda en 67 × 62 cm, dentro de la ventana (~131 × 69). El panel queda en sus 137 × 75 aprobados. Las bandas del hover/láser son Z local: no cambian.
  - Del marco viejo: `Glass`, `Rim` y `Trace` **sin malla** (como la píldora, #14: nadie más escribe esas mallas). Las 4 ventanas **ocultas, pero con su colisión** (el láser de resultados sigue eligiendo calma/ritmo/respiración/melodía igual). La cajita del tip queda como hoy, arriba.
  - **Visibilidad del panel:** un solo escritor, `V7ResTick` (después de `Parent: Tick`), que lo muestra con `Appear.AppearT` > 0,01. El armado de 1,6 s con el SK entra en P1 con ANI, como en TK-19.
  - **Lámina de resultados:** `MI_PanelInstrLamina_Results_SC` (hija de `M_PanelInstrLamina_SC`, `TextoOpacidad` 0). **Duda D36 para Beltrán:** el contenido es luz aditiva y sobre la lámina blanca no se leería. **Por defecto, la lámina oscura solo en resultados**, como el vidrio de hoy. → **Traspaso a MAT:** los valores de esa MI (de referencia, el vidrio de hoy: Color (0,55; 0,60; 0,85), Base 0,10, Opacity 0,55).
- **Traspaso a INT (TK-30, D34): dónde caen los puntitos de la melodía.** En coordenadas **locales del cuadro** (`BP_ResultsArtV7_SC`; si se cuelgan del actor, la escala 0,65 se aplica sola): centro **(0,6; 0; −38)**, ancho **Y ±51,5**, alto ±9,5, **normal +X** (se ven desde +X). En mundo: z −24,7 cm del centro del cuadro, ±33,5 cm de ancho. Delante de la lámina, con x ≥ 0,6 local. Hasta que suene, la tarjeta del contenido solo pone el título "♪".
- **Riesgo:** A (actor colocado en el persistente, láser y hover de resultados). **A REV.**
- **Assets que se CREAN:** `ObraV7/Blueprints/BP_ResultsArtV7_SC`, `ObraV7/Materials/PanelInstr/MI_PanelInstrLamina_Results_SC`. **Se MODIFICA:** `L_SoulCharger_V7` (el cuadro se repone con la hija: mismo conteo).
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/tk32_resultados.py`, fases `leer` → `crear` → `colocar`. Cada corrida < 60 s y sin PIE adentro. Probado en seco: las 3 fases sin errores y el DSL balanceado (38/38, 7/7).
- **Va junto o después de TK-19** (reusa la malla, los materiales y la forma de entrar del panel).
- **Duración:** ~20 min (leer 3 · crear 5 · colocar 4 · PIE 8).

### Verificación (StartPIE aparte, lecturas cortas)
- `DebugStart` 62 (resultados): a ≥ 3 s del `ResultsAppear`, `Panel` visible con `SM_PanelInstr_SC`; `Glass/Rim/Trace` sin malla; ventanas ocultas con `QueryOnly`. El contenido, colgado del cuadro, con **escala de mundo 0,65** (si el director lo cuelga con otra regla de escala, se ve acá y se corrige en la instancia). Captura desde el asiento: el contenido dentro de la ventana y delante de la lámina.
- **Láser** (con el rig V7): apuntando a cada banda, `SetTip` recibe calm/heart/breath/melody como hoy. El láser no choca con el panel (`NoCollision`).
- `DebugStart` 63 (SHARE): los botones, el dibujo y el alma **en sus lugares de hoy**. Si alguno está colgado del cuadro, ahora queda escalado a 0,65: se mide en la fase `leer` (grafos del director que nombran el cuadro) antes de colocar.
- Conteo de actores en el persistente (igual), guardado con rutas explícitas; humo V7 por QA.

### D36 respondida (Beltrán 14:45: "La lámina va clara") → propuesta de lectura del contenido (MEC 14:5x, a REV)
- **Cambio en el script:** el slot 1 del panel es `M_PanelInstrLamina_SC`, la lámina clara de las instrucciones (su `TextoTex` por defecto es negra, o sea sin texto). Ya no se crea `MI_PanelInstrLamina_Results_SC` y MAT no usa `MI_PanelInstrLaminaResultados_SC`. Probado en seco.
- **El problema:** `M_JourneyCard_SC` es **aditivo**. Suma luz: sobre el blanco de la lámina (#F7F6F3, opacidad 0,62) los textos crema y las líneas de color desaparecen.
- **Propuesta (1), "tinta", con la misma idea con que se escribe el texto de las instrucciones.** La lámina pinta su texto con `Tinta` #4A4744 × `TextoAlfa` 0,95 sobre su blanco. El contenido hace lo mismo, por tarjeta, en una **copia V7** del material: `ObraV7/Materials/Results/M_JourneyCardInk_SC` (la hace MAT; `M_JourneyCard_SC` de la Obra **no se toca**). Translúcido, unlit, dos caras, con prueba de profundidad y los **mismos parámetros** que hoy (`Card`, `Fade`, `Gamma`), así el BP del contenido sigue escribiendo igual:
  - cobertura `cov = saturate(pow(max(Card.rgb), Gamma) × InkGain)`. Las tarjetas se dibujan sobre negro con los colores premultiplicados, así que el brillo es la cobertura;
  - color = `lerp(Tinta, normalize(Card.rgb) × InkDark, saturate(croma × 1,5))`, con `croma = (max − min) / max`. Los textos neutros (crema, gris) pasan a la **tinta de las instrucciones**; los colores de etapa (líneas de calma y latido, anillos, puntitos) **conservan su tono**, más oscuro (`InkDark` 0,55), para leerse sobre el blanco;
  - opacidad = `cov × Fade × TextoAlfa` (0,95, el mismo valor que el texto del panel).
  - Perillas: `InkGain` (bordes suaves del texto) e `InkDark`.
- **Cómo entra sin tocar la Obra:** el material es un **literal** dentro de `JcEnsure` (`CreateDynamicMaterialInstance … :SourceMaterial "…M_JourneyCard_SC"`), así que no hay dato de instancia. → `ObraV7/Blueprints/BP_JourneyContentV7_SC`, **hija de solo receta del Tick** (#20): después de `Parent: Tick`, cuando ya existen los MID de `Build` y el de la sección i no es de tinta, `CreateDynamicMaterialInstance(Cards, i, M_JourneyCardInk_SC)` (que lo asigna), `Card` = `RTs[i]` y `MIDs[i]` = el nuevo. `JcFadeStep` sigue escribiendo `Fade` en `MIDs` cada cuadro, así que los fundidos `K*` andan igual. Una vez por `Build`. El director la encuentra y la castea como hoy; si el contenido está colocado en el persistente, se repone con sus valores (fase `colocar`).
- **Por qué no la otra vía (2), hornear el contenido en el `TextoTex` de la lámina:** la lámina tiene **una** textura de cobertura y **un** color de tinta. Los resultados son 6 tarjetas con los colores de cada etapa, el tip se funde aparte y los puntitos de la melodía (INT) se prenden al sonar. Habría que componer todo en una textura y se perderían los colores y los fundidos.
- **Riesgos / a mirar en el PIE:** bordes del texto más finos que hoy (subir `InkGain`); el orden translúcido (contenido sort 7, por encima de la lámina); el recorte desde el asiento (nota 2 de REV) ahora **sobre blanco**.

### Tinta: vía aprobada por REV (15:0x), aplicada al script (14:54)
- **`BP_JourneyContentV7_SC` sobrescribe `JcTarget` entera** (sin Parent, como la PoC de TK-01): `JcTarget(S, Wpx, Hpx)` no tiene retorno, así que va como evento, `EventJcTarget` → `V7JcTarget(S, Wpx, Hpx)`. Son los 7 nodos del padre, con `SourceMaterial` = `M_JourneyCardInk_SC`. **Un solo creador y un solo escritor de los MID** (`JcEnsure` llama a `JcTarget` una sola vez por sección): no hay cuadro con la tarjeta vieja.
- `JcSetTex`/`JcSetFade` se escriben con **nombres de pin leídos en vivo** del grafo del padre (la fuente vieja los tenía posicionales con `self`: gotchas 179/459).
- `tk32_resultados.py`: fases `sondear_tinta` → `crear_tinta`. Esta última verifica **nodo por nodo** contra `JcTarget` del padre (solo cambia `SourceMaterial`) y no guarda si hay diferencia. Si falta el material de MAT, se detiene.
- **Orden de dibujo:** `Panel` con `TranslucentSortPriority` 1 (en `V7ResApply`); las tarjetas (`Cards`) siguen en 7, por encima de la lámina.
- **Reserva (no escrita):** el cambio por Tick, solo si la vía no anda, con las 3 condiciones de REV (copiar todo `JcSetTex` + el `Fade` actual, un solo cambio por `Build`, captura del primer cuadro sin destello).
- Prueba en seco: el resguardo (pines inesperados → para), la rama buena (`JcSetTex :M :T`, `JcSetFade :M :F`, el evento conectado con S/Wpx/Hpx, nodo por nodo igual) y el DSL balanceado (14/14). `crear` sigue OK.

### Notas de REV (aprobado, 13:5x) → se suman a la verificación del PIE
1. **Escala del contenido colgado:** `BP_JourneyContent_SC` con **escala de mundo 0,65** (leída en el actor colgado a ≥ 3 s de `ResultsShow`). Si el director lo cuelga con otra regla de escala y queda en 1, se corrige en la instancia antes de seguir.
2. **Legibilidad (textos un 35 % más chicos):** recorte **desde el asiento**, con la cámara del pawn. `CaptureViewport` en PIE saca la vista del editor (probado en TK-17b), así que va el método que ya anduvo con este contenido: `bPhotos` del director → `HighresScreenshot`, recorte ×2 del título, de los números de calma/ritmo y del texto del tip. Si no se leen: **a Beltrán junto con D36, sin mover la distancia del cuadro.**
3. **Entrada "luz primero":** con `Glass/Rim/Trace` sin malla, el trazo de luz (`AppearTrace`) y el cuerpo (`AppearBody`) del marco ya no se ven. Medir en el PIE `AppearT`, `KTitle…KMelody` y la visibilidad de `Panel` cada ~0,2 s durante los 2 s de la entrada (lecturas cortas sueltas). Se espera que el panel se prenda en seco en `AppearT` 0,01 y el contenido se funda con sus `K*` como hoy. Si se ve brusco (recorte antes, durante y después), anotarlo: el armado del SK (P1, ANI) lo reemplaza. No se agrega un fundido nuevo sin pedirlo.

### Vuelta atrás
Reponer `BP_ResultsArt_SC` desde `out/tk32_cuadro_viejo.json` (transform y escala de antes).

## Acta
- (se completa al devolver)
