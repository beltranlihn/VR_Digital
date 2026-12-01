---
name: estado-2026-09-27-celula-loving
description: "Célula de Loving (BP_LovingCell_SC, TODO procedural por malla desplazada). V4 2026-09-28 APLICADO en el editor: núcleo ameba (pseudópodos), hebras suaves, AMEBA TRANSLÚCIDA EXTERIOR (OuterShell), sombreado del secuenciador (SeqShade), perillas de color (7-Color), fondo gradiente M_GanzSolid_SC; falta juicio, visor, medición, commit"
metadata:
  node_type: memory
  type: project
  originSessionId: 0bcb4442-6b5b-4595-9e4b-527a4cce18fc
  modified: 2026-09-28T13:06:56.301Z
---

Pedido de Beltrán (2026-09-27): efecto para **Loving** = constelación de grupos de metaballs + núcleo ameba + membrana translúcida que se separa (EEG alto) / conecta (EEG bajo), con imágenes de ChatGPT como referencia. **Eligió explícitamente "todo procedural"** (descartó el híbrido con VAT horneado).

**Decisión con panel de investigación** (workflow: 4 investigadores web + 3 arquitectos + juez): malla con vértices desplazados, la técnica del gusano del secuenciador (la que "corre perfe en el APK"). Niagara Fluids/Grid3D = SM5 (no Quest); refracción/DepthFade no existen con MobileHDR off; raymarch medido 12,28 ms.

**Construido** en `/Game/SoulCharger/Mechanics/Loving/` (sin tocar ningún nivel): 4 lienzos + `M_LovingCentre/Balls/Arm/Bridge_SC` + `BP_LovingCell_SC` (20 componentes, 7 funciones). La forma entera sale de `VR_Test/Shaders/Loving/LovingLib.ush` (fuente única, inyectada con `scripts/compose_loving.py`); el BP solo integra tiempo y resortes. Detalle: tracker `blueprints/BP_LovingCell_SC.md`; gotchas 453-459.

🟢 Visto en el viewport del BP a S=0,3: se parece mucho al "Estado 1 – separados" de la referencia.
⬜ **Barrido 0→1 SIN verificar**: el preview del BP no re-corre el CS tras compilar por MCP (gotcha 455) — hace falta colocarlo en un nivel. Beltrán dijo que daría acceso a un nivel cuando el otro agente lo libere.
🟢 **Núcleo envuelto en membrana** (pedido de Beltrán: "la esfera central también debe estar envuelta"): componente `CentreFilm` + `M_LovingCentreFilm_SC` + función `PushCentreFilm`; la raíz de los brazos cruza esa membrana y hay recorte mutuo + línea de Plateau. Compila, guardado; ✅ VISTO junto al resto en el BP (Beltrán reabrió la pestaña: por MCP el preview no incorpora componentes nuevos, gotcha 459). Unión brazo↔membrana con relevo simétrico y ameba exacta (`FilmFade.x` 0,5). Guardado. Revisión adversarial de shaders lanzada (workflow).
✅ Todo guardado y releído (el PIE del otro agente había bloqueado `save_assets` un rato). ⬜ PIE, visor (dos ojos), medición, capa A (3 presets), sin commitear.

**Why:** Beltrán quiere autoría procedural y en vivo; el mismo campo en todos los materiales es lo que hace que las costuras coincidan.
**How to apply:** para ajustar el look, editar la librería y reinyectar; no hacer cirugía en el BP. Al retomar: guardar primero, después colocar el actor (+X hacia el usuario) y barrer `GlobalState` en la instancia. Relacionado: [[estado-2026-09-26-malla-invisible-en-quest]] · [[banco-medicion-perfmode]] · [[no-preguntar-cada-ajuste]].

**Noche 2026-09-27 — VIDA (pedido: "muy viva… flotando… se acercan y se alejan… como celulas o conexiones neuronales; elegante").**
Panel de diseno (3 miradas + sintesis + critico) → plan de 4 fases; revision adversarial de la membrana (12 confirmados, 0 refutados).
- 🟢 Fase 1 CONSTRUIDA en el BP (compila con warnings_as_errors, guardada 23:07): nucleo flota (CoreC → LV0), cada grupo con su vaiven,
  resortes viscosos + arrastre rigido con calma (Kappa), actitud de la figura, temperamento con la calma, orden de dibujo con histeresis,
  PreviewTime. Perilla nueva FloatAmount. DSL versionado: `scripts/loving_life_phase1.dsl`.
- 🟢 Arreglos de shader inyectados: membrana del nucleo recorta contra ArmField3 del grupo mas cercano (+ entrada LV4), puentes con dC,
  vecinos en el dC del brazo, fase de la ameba con velocidades FIJAS (CoreWob dentro de CentreR), pb*keepC, muñon del puente desde 0,
  NeckBreath/Calm, BridgeSetup alcanzar/cerrar.
- 🛠 Herramientas: compose_loving.py resuelve dependencias + orden topologico; `scripts/check_loving_hlsl.py` compila sin editor (DXC del SDK).
- ⬜ Fase 2 escrita (`scripts/loving_life_phase2.dsl`), sin aplicar (editor ocupado por Heart). ⬜ Beltran debe REABRIR la pestaña del BP
  y activar Simulation para ver el movimiento. ⬜ Medir en visor antes de fases 3-4.
- Coordinacion: la sesion Heart comparte el editor; pedir ventana por SendMessage antes de compilar/guardar; nada de PIE ni cambio de nivel.
- 2026-09-28: fase 2 verificada (sim Python) y corregida (RShift 0,82 por el Fraction CON signo de GroupTarget, contacto retenido, CS con doble Simulate, orden por cercania). NIVEL `/Game/Test_Loving` creado (copia de Test_Heart sin HeartScape), celula en (170,0,115) yaw 180; propuesta mostrada (propuesta_estados.png + GIF). El disco gris lejano era el BILLBOARD del editor. Pendiente estetico: brotes = espinas oscuras, S=1 anillo "molecular". Instancia sin guardar (PIE de Beltran activo).
- 2026-09-28 (V3, feedback "la unión es fea, picos feos, hebra delgada, más curl separadas, bolas vivas, perillas de brazos y size variation, entorno etéreo, sombreado 3D, partículas como segunda membrana"): TODO APLICADO y capturado (`Saved/ClaudeScripts/Loving/v3/`: estados, GIF separada, 8 grupos SV 1). Puentes apagados por `bBridges` (BridgeGate), hasta 10 grupos (30 pines 6→10 + PushMore), `SizeVariation`/`StrandCurl` vía LV5 (LifeExtra), partículas = `SM_LovingDust_SC` + `M_LovingDust_SC` (sprites posicionados en el VS con la misma librería, NO Niagara — ofrecer Niagara si lo prefiere), `Loving_Ganzfeld` en Test_Loving (fluido, WaveShade 0). Todo guardado (BP, 6 materiales, malla, Test_Loving). Detalle en el tracker, sección V3; gotchas 475-477. ⬜ juicio, ⬜ visor + medición (el Ganzfeld fluido cuesta ~13 ms; alternativa M_GanzSolid_SC), ⬜ sin commitear.
- 2026-09-28 tarde (V4b, en `Test_Fluid`; Beltrán: "se ven muy planas" / "está como una pelota, debería ser una ameba"): luz `LightDir` (−0,551 −0,401 0,732) en 3 materiales, colores del metaball en `AmoebaColor1/2`, `BallContrast` 0,6, `OuterOpacity` 0,32; ameba `CoreWob` 0,26 → **0,75 con tope 0,85** (la curvatura manda) + literal `RMin` del BP 0,75 + piso del ancla del ensanche `2,7·A·rEnd²/Rc` (ArmSetup y OuterEnv). Las 3 verificaciones Python TODO OK (umbrales de curvatura relajados con criterio de aristas). Todo guardado. Detalle: tracker, sección V4b. ⬜ juicio, visor, commit.
- 2026-09-28 (V4, workflow de 9 agentes: 4 diseños + integración + 3 verificaciones adversariales + corrección; 13 hallazgos, 10 corregidos): núcleo ameba con pseudópodos (`CentreR` nueva, cotas certificadas), hebras con una comba larga, envoltura exterior translúcida (`OuterShell` + `M_LovingOuter_SC`, sort 40, una capa), sombreado del secuenciador (`SeqShade`, parámetros renombrados ShadeHigh/ShadeLow/ShadowFill/ShadeFloorRim/ShadeAO), perillas de color `7-Color` + `PushLook` (CS y BeginPlay), fondo = gradiente (`M_GanzSolid_SC`, pedido de Beltrán: el Ganzfeld fluido pesa en Quest). BP `RMin` 0,26 / 0,5. TODO aplicado y guardado; capturas en `Saved/ClaudeScripts/Loving/v4/`. 🔴 La instancia colocada no heredó el componente nuevo ni las variables (gotcha 478). ⚠ El actor está en y = −67,5 (lo movió Beltrán). Costo estimado de vértices ~4,1 ms con 5 grupos (proxy, sin medir). ⬜ juicio, ⬜ visor + A/B por componente, ⬜ manos/HUD bajo la envoltura (sort 100 en Core/, coordinar), ⬜ sin commitear.


Actualización 2026-09-29 (madrugada): bug de divide-by-zero en `LifeApply` (pin B de `2,0 × _r1c` sin conectar; miles de Script Msg por cuadro en Development). Narrativa aplicó el arreglo neutro (`K2Node_PromotableOperator_114` B = 1e9), compiló y guardó. ⬜ conectar `_r1c` (opción de diseño) con Beltrán y quitar el 1e9. Detalle en el tracker.

**2026-09-29 tarde — TICK optimizado (pedido de Narrativa, recorrido a 72 fps):** 6-8 ms medidos en la Quest → ~1,4-1,9 ms estimado (sin medir). N grupos reales, sin BridgeStep con puentes apagados, refresco escalonado del objetivo (`SimDivider` 3; 1 = exacto), 328 → ~86 empujes a materiales (`StaticDirty`). BP + Test_Fluid guardados, SIN commit (rollback: 76364c2). Detalle en el tracker "TICK OPTIMIZADO" y `scripts/loving_tick_perf.dsl`. ⬜ Narrativa hace APK + mide; si el movimiento se ve raro → `SimDivider 1` primero.
✅ Medido en la Quest (Narrativa): LOVING 71,5 → 72,4 fps promedio (mín 62 → 65); transiciones 2→3 9 → 5 y 3→4 7 → 5 cuadros perdidos; 0 Accessed None. Queda SimDivider 3. Commit del .uasset + Test_Fluid: lo hace Beltrán.

**2026-09-30 (noche, plan de Narrativa) — ETAPA MIND para la Obra, hecha en un turno:** contrato en BP_LovingCell_SC (TourWake esconde · StageIntro nace contraída 3 s ease-out-back + SND_MindAppear · StageBegin despliega + manos + fluido con EEG = S · bStageDone 80 s · StageOutro 3 s anticipación + funde + SND_MindVanish · TourSleep; bContractTest), paleta morada poco saturada (misma luminancia), célula centrada (200, 0, 115), ActivityDrive 1 (agitación efectiva por actividad) + calma más quieta, 2 arreglos de partículas de hebras (azimut propio; umbral propio en hebras cortas), manos F4 en BP_FluidMedium_SC. PIE: fases 1→5 correctas. Todo guardado, SIN commit. Detalle: tracker "ETAPA MIND". ⬜ visor (sonidos, manos, actividad).
**2026-09-30 mediodía (pedido directo de Beltrán):** el mundo se activa con la ameba — BP_FluidMedium_SC.FluidStep con `ActiveBoost` (instancia 2; boost = 1 + 2·a² a corriente y remolinos) + la célula acopla su actividad al fluido SIEMPRE (StageCouple) + EEGSmoothing 6 → 1,5. PIE: corriente 1,7 cm/s calma → 10,1 activa, en sincronía. Guardado, sin commit.

- 2026-10-01: **C2 + VO** — la neurona espera oculta IntroDelay 2 s tras StageIntro (Alma se va al costado) y recién crece; VO_22/VO_23 por Alma.SayClip a 15/42 s de mecánica, solo si Alma está visible y callada; StageDuration 80 → 60. PIE ok (Alma a 2,4 m al aparecer). Guardado, sin commit. Detalle: tracker BP_LovingCell_SC.
