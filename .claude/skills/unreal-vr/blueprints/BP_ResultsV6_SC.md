# BP_ResultsV6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_ResultsV6_SC.BP_ResultsV6_SC` · **parent**: Actor · **en nivel**: sí: `L_SoulCharger_V6` (oculto hasta la fase 13)
- **Propósito**: el panel de resultados "YOUR JOURNEY": cuatro ventanas (BREATH, HEART, FOCUS, MELODY), la franja de texto al apuntar y los planos para apuntar (guion §11).
- **Estado (2026-11-21, B2)**: 🟢 construido (duplicado de `BP_DemoResults_SC` + grafos de `src/b2/`), colocado en `L_SoulCharger_V6` (`Results_V6`), probado en PIE en las ramas SHARE y KEEP. 🟡 La franja de la frase (`Strip`) no se ve en PIE (ver Pendiente). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Mallas `SM_DemoResults_*`: `WinBreath`, `WinPulse` (HEART), `WinEEG` (FOCUS), `WinCalm` (MELODY, la alta). Canvas a 2 px/mm reducido a 1 px/mm, Quicksand, rótulos de 24–26 mm.
- Planos de colisión por ventana y dos esferas invisibles (alma, dibujo), tag `Aimable`, tipo `ECC_Destructible`.

## Variables
- Datos de cada etapa (`Res*` de los guiones); ventanas con `--` si una etapa no entrega su dato (como la demo sin señal).
- Franja al pie del marco (letra de 26 mm) con los seis pares título + frase de `GUION-V6.md` §11.2, horneados en el Canvas una vez. Respaldo en atlas: `tools/obra_v6/out/T_V6TextsRes.png` + `texts_rects_v6_res.json` (claves `res_*`).

## API (según el plan)
- `Build(step)` — arma una ventana por cuadro, oculto, durante el viaje.
- `Show()` · `Light(k)` (con `Res_Voz63_Cues`) · `Hover(id)`.

## Grafos
- Desde `results_dsl.py`. Composición de §11.1 relativa a `StopCard`: panel a 160,95 cm y 8 cm abajo · `V6SoulRestTP` a 27° izquierda, 1,5 m · `V6SketchTP` a 27° derecha, 1,5 m (esfera de 36 cm, 12°/s) · Alma a 45° izquierda, 2,2 m, escala 0,5 · botones a 1,5 m, 42 cm abajo, ±16 cm, inclinación 15°.

## Hecho cuando (criterio del plan)
- PIE desde `DebugStage` 6, ramas SHARE y KEEP: capturas de la composición completa, de un hover (frase legible) y del final. Sin errores.

## Plan B
- Si el panel nuevo no queda: `BP_DemoResults_SC` sin modificar con sus tres ventanas (respiración y pulso reales; la tercera oculta) y la composición nueva.

## Fuentes a cosechar
- `results_dsl.py` (demo), `BP_DemoResults_SC`.

## Done ✅
- (nada todavía)

## TODO / next
- Construir según la tarea T27; al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Solo datos medidos (R11): sin NEURAL ACTIVITY ni CALM INDEX simulados.

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.

## B2 (2026-11-21, agente Unreal)
- **Construccion**: `AssetTools.duplicate(path, new_path)` de `BP_DemoResults_SC`; se le quitaron las 18 funciones `Res*`/`Draw*` de la demo. 🔴 Hay que **vaciar el EventGraph del duplicado antes de agregar componentes**: llama a `ResBoot`/`ResTick` borradas, el BP no compila y `add_component` falla (el componente se crea igual, pero sin propiedades).
- **Componentes nuevos**: `Strip` (Plane 80 x 9 cm, `M_DemoResPane_SC`, local (0, 0, +33): ENCIMA del marco, porque debajo chocaba con los botones a 42 cm; rotacion (Yaw 90, Roll 90) para mirar al usuario, que esta en +X del actor), `PanelHit` (caja fina, Destructible QueryOnly, oculta), `SoulHit`, `SketchHit` (esferas ocultas que `Show` lleva a `V6SoulRestTP` / `V6SketchTP`).
- **Medido**: el marco va de x 2 a 8 cm y z +-24,5 cm (bounds de `SM_DemoResults_WinCalm_SC`); MELODY en -Y (a la derecha del usuario). Paneles armados en el viaje (`RESULTADOS V6: panel armado`), 4 ventanas con `--` sin datos (la prueba saltea las etapas).
- **Hover**: con `HoverR` ampliado en PIE (prueba sin mandos) `HoverId` = 1 (HEART) y la ventana se aclara; el punto del laser se ve.
- **Pendiente**: la franja no aparece en PIE aunque `bVisible` true, `Fade` 1 y `Card` = el RT correcto (`TextureRenderTarget2D_7`). Descartadas la orientacion (probadas dos) y los parametros del MID. Sospecha: el RT de la franja queda vacio (`RVDrawStrip`, paso a 2x y reduccion) o el `Op`/`Boost` del material. 🔴 Ojo: los cambios del CDO en `Strip` NO pasaron a la instancia colocada (se fijaron a mano en la instancia).

## Fase C (2026-11-21): la franja ya se ve (plan B)
- El texto sale del atlas `T_V6TextsRes` (importado en `ObraV6/Textures`, con los ajustes de `T_V6Texts`) a traves de `MI_V6Text_Res_SC` (hijo de `M_V6Text_SC`, que es de dos caras). Ya no sale del render target, que quedaba vacio.
- Variables nuevas: `StripRect[6]` = (x, y, w) del atlas y `StripMeta[6]` = (VS, ancho cm, alto cm). Las llena el CDO desde `texts_rects_v6_res.json` y `texts_meta_v6_res.json`.
- `RVHoverSet` pone `Rect`, `VS` y la escala del plano segun el elemento apuntado. `RVTick` muestra la franja solo con `HoverId` >= 0. `RVEnsure` crea el MID desde `MI_V6Text_Res_SC`.
- `Strip`: (0, 0, +33), rotacion (Yaw -90, Roll 90), igual que `EndText`. Verificado en PIE: «Every beat you felt with your hand on your chest.» se lee (`caps/T27_hover_frase.png`). Solo muestra la frase, sin el titulo.
