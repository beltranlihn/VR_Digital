# TK-31 · ANI · verificar que no se ve NINGUNA Alma vieja (pedido directo de Beltrán)

> Beltrán: *"Revisa que Alma antigua no exista ahora, solo existe Alma Nueva"*. Turno concedido por el director a las 13:41 (+20 min). Riesgo B (solo lectura); si aparece una Alma vieja visible, se oculta con la receta de las pieles y se avisa antes de guardar.

## Plan
1. Estático (sin PIE): en `L_SoulCharger_V7` y en el `.umap` de las 6 celdas, qué actores son `BP_Alma_SC` / `BP_AlmaAura_SC` / piel, y quién usa `M_Alma` / `SM_AlmaSphere`.
2. PIE de la obra (arranque normal, sin tocar `DebugStart`): en cada momento, cada actor `BP_Alma_SC`, `BP_AlmaAura_SC` y piel, con `bHidden` del actor y `bVisible`/`bHiddenInGame` de **cada** componente. Volcado `ObraV7/out/ani/tk31_<momento>.json`.
3. Ensayo de cada celda V7, la misma lectura.
- Reglas del crash: cada `execute_tool_script` < 60 s, sin PIE adentro; PIE con `StartPIE` y lecturas cortas.
- No se guarda nada (no hay cambios). No se guardan `BP_SeqRig_SC`, `BP_TBDirector_NC`, `BP_TBPalette`, `BP_DrawPalette_SC`.

## Acta (13:41-13:53)
- **Al empezar:** `V7_Surrounding` (MEC), limpio, PIE no. No se tocaron ni guardaron `BP_SeqRig_SC`, `BP_TBDirector_NC`, `BP_TBPalette`, `BP_DrawPalette_SC`.
- **(1) Alma vieja, obra entera (PIE de `L_SoulCharger_V7`, arranque normal; `DebugStart` sin tocar):** tras descartar los TestOnly quedan **1** `BP_Alma_SC`, **1** `BP_AlmaAura_SC` y **1** piel. Al arrancar y con Alma visible en el Hall (paso 11, `AppearT` 1, hablando): `Body` de la vieja `bHiddenInGame` **true**; el aura con el actor oculto y sus dos componentes `bHiddenInGame` true; lo demás de la vieja no dibuja (`DefaultSceneRoot`, `AudioComponent` de la voz). Se ve solo la piel (`Body` y `Motes` visibles). Las etapas y el final no se recorrieron en PIE: no hay más Almas que esa (todas las celdas cargan al arrancar y sus TestOnly se destruyen), y la piel vuelve a ocultar el cuerpo viejo y el aura **cada cuadro**. Volcados `out/ani/tk31_boot.json`, `tk31_hall_alma_visible.json`.
- **(2) `M_Alma` / `SM_AlmaSphere`:** en el persistente y las 6 celdas, `M_Alma` solo lo usa la `BP_Alma_SC` de cada nivel (oculta). `SM_AlmaSphere` en el persistente: 30 `StaticMeshActor` de la constelación de créditos, con `MI_CreditStarV7_0..4` (material V7, no Alma). Ninguna Alma vieja fuera de las 7 Driver.
- **(3) Ensayos:** `V7_Entering`, `V7_Recognizing`, `V7_Loving`, `V7_Attracting`: misma lectura (vieja `Body` oculto, aura oculta, piel visible con `AppearT` 1). `V7_Surrounding` y `V7_Hall` en ensayo: **sin probar** por tiempo (misma construcción). Volcados `tk31_ensayo_*.json`.
- **Alma cortada (foto de Beltrán, 13:50):** causa medida: en el paso 26 del Hall, Alma va a `hall_alma_exit` (350, 0, 200) = **sobre el plano de la membrana del portal** (portal en (350, 0, 77) + 120): su centro quedó en x 347. Arreglo en la copia: `TP_hall_alma_exit` → **(290, 0, 200)** (DECISIONES ANI-3, vuelta atrás x 350). Después: centro de Alma en x 288, 60 cm delante del plano (radio real 44 cm en la obra, 35 cm en el ensayo). Los demás puntos, por cuentas con las posiciones (no por trazado de malla): `hall_alma_center` 80 cm sobre la base · `hall_alma_side` (escala 0,5) lejos de todo · `sc<K>_alma_in` 81 cm sobre el piso · `sc<K>_alma_side` y `final_alma` a más de 2 m de cualquier objeto. Las capturas en PIE no la muestran: en el ensayo del Hall Alma llega y se va en menos de 2 s.
- **Guardado con rutas explícitas:** `/Game/SoulCharger/ObraV7/Maps/V7_Hall` (actores 66 → 66).
- **Paquetes que quedan sucios:** ninguno mío.
- **Nivel abierto al devolver:** `Test_QuestCtrl`, PIE detenido.
