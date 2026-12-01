`# Cuaderno de MAT · V7
`
`> La primera sección se **reescribe**; las demás solo crecen.
`
`## Dónde quedé (18:28)
`- Tarea en curso: ninguna en el editor. Plan B v2 + A hecho y devuelto.
`- Último hecho verificado:
`  - `SM_PaletteTerr4_Cupula2_SC` importada y guardada;
`  - `M_PaletteDomoV7_SC` (v2) y `M_PaletteTerr4_SC` (colapso del plato) compilan sin errores y están guardados;
`  - captura `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/planB2_hoja_UE.png`: domo a 0,3 / 0,7 / 1,0 s; SK a 0,5 con las teclas solas; SK a 1,5 igual que antes.
`- Siguiente paso exacto: ANI apunta el domo a la v2 con DomoHasta 1,1. La v1 (`SM_PaletteTerr4_Cupula_SC`) queda huérfana: su material ya es el de la v2. Se puede borrar cuando ANI ya no la use.
`- Orb de la goma: CREADO y guardado (20:26): `M_OrbV7_SC` + `MI_OrbGoma_SC` en `ObraV7/Materials/MandoV2/`, recompile sin errores. MEC lo pone sobre la esfera del motor.
`- Aplicado (21:06): `LuzVista` 0,6 en la paleta y el domo, y el gatillo #A8BFFD en `M_Mando2_SC`. Compilado y guardado. La cúpula está oculta en reposo (PIE: Fase 2, `bHiddenInGame` true). Falta la foto en la mano: QA o el visor de Beltrán.
`- Reverso lila APLICADO (21:16): `T_PaletteTerr4_BC_Lila_SC` importada (ajustes iguales a la aprobada); `BCTex` de la paleta y del domo apunta a ella; compila y está guardado. El plan ya usa la textura nueva. Vuelta atrás: apuntar `BCTex` a `T_PaletteTerr4_BC`.
`- Plataforma de escaneo HECHA (21:38, TK-44): materiales creados; el BP y la instancia los usan; captura `out/caps/scanplat_persona.png`. Pendiente: el director decide si se guardan las 3 mallas de MEC, que quedaron sucias con el material por defecto del slot. El sampler es `LinearGrayscale` (con TC_Grayscale + sRGB off, Unreal pide Linear, no Grayscale). El plan ya lo tiene.
`- TK-45 barra: APLICADO (21:48) y guardado. Era: `src/mat/tk45_barra_mat.py` (idempotente). Asegura `BarraY` y reescribe y reconecta solo el Custom `ScanPlatPS` (26 entradas) con `barraG = Barra·exp(−((P.y − BarraY)/1,4)²)`. Después: recompile + guardar `M_ScanPlat_SC`. Nombres verificados contra `src/mec/tk45_escaneo_gen.py`: `Barra` es la compuerta y `BarraY` la posición en cm. dxc TODO OK. Se corre solo cuando Beltrán pida el escaneo.
`- TK-47 (22:13) HECHO: `SatTocado` (0,6). Con `Despierto` sube: la luz bajo el plano va de #B8CCFF a lineal (0,20; 0,33; 1,0) y el plano y las manos reciben saturación ×(1 + 1,2·ks) y valor ×(1 − 0,12·ks), con ks = SatTocado·Despierto. Marco, cinta y líneas sin cambio. Script `src/mat/tk47_sat_mat.py`.
- TK-48c HUD3 HECHO (23:06): materiales creados, asignados y guardados. Falta la captura de frente: el nivel estaba sucio por otro y solo saqué la miniatura del asset. Pendiente: verificar \`NormY\` (la luz de arriba tiene que aclarar los cantos de arriba) en una vista de frente; si no, \`NormY\` = −1.
`- TK-49c HECHO (00:11): 4 materiales creados, compilados, asignados a las 9 mallas y guardados. Capturas: miniaturas de los assets junto a las previews (`out/caps/tk49_hall3_vs_preview.png`). Falta una vista de la sala por dentro cuando haya un nivel limpio.
- TK-49f (00:19) HECHO: haz de una cara, `HazFuerza` 0,12. La media de la vista sentada coincide con `v_sentado` (201/207/219 contra 201/206/217). Antes era 216/222/235.
- TK-50c HECHO (00:40): materiales, MI y asignaciones guardados. Falta: confirmar en el BP armado de MEC que los nidos con CPD = 1 se ven "llenos". En la miniatura del asset se ven vacíos: puede ser la miniatura, que no pasa CPD.
- TK-51c Mind claro (00:31, sin editor, dxc OK): `src/mat/tk51_claro_aplicar.py` (paquete `mindclaro`). Los HLSL de Mind se copiaron tal cual a `hlsl/Claro*.hlsl`. Los errores de Unreal van tal cual al director (→ Mind).
- TK-51c HECHO (02:15): RT + 7 materiales en `ObraV7/Materials/MindClaro/`, compilan, guardados. El plan quedó partido en `mindclaro` / `ameba` / `ameba_na` porque read_file admite hasta 80 KB. El pin de entrada del ComponentMask se llama "None". El RT se duplicó de `/Engine/ArtTools/.../Position1`: en el proyecto no había ninguno. Falta: RowFlip y el costo en el visor (INT, TK-51d).
- TK-52a (02:40): Mind en la Quest con los colores rotos. Los 7 materiales de MindClaro ya estaban en "Full (solo las expresiones)" y ahora están en `MFPM_Full`, guardados. Relojes: `Ph` se puede envolver con fmod 20π (sus coeficientes 0,7, 1,3 y 1,9 dan múltiplos de 2π; el LEEME lo permite); `AdvanceCm` no (las longitudes de onda por capa y el pulso de 8 m no tienen un período común) y en 32 bits alcanza; `ShapeClock` no se toca. Propuesto al director, sin aplicar.
- TK-53c HECHO (03:19): 3 RT + M_AmebaBake/Q/QMotes creados, el esqueleto en Full, el claro con AdvancePulseCm y el cielo corregido. Compilan y están guardados. Falta: el costo y el canvas parcial en la Quest (INT).
- TK-58 HECHO (10:38): flujo aplicado en `M_MindClaro_SC` con FlowMix como interruptor; compila y está guardado. Copias para Mind en `src/mat/tk58/`. `UseHeadCm` = 0 deja la cabeza de hoy (el pivote) hasta que INT escriba `HeadCm` y lo ponga en 1.
- TK-60 HECHO (12:31): aplicado en `M_MindClaro_SC`; compila y está guardado. Los valores por defecto se releyeron. Lo prueba INT: SlideMix 1, el mismo SlideK en las 5 capas Rep, Shell y NearBack ocultos, bounds 2500.
- TK-61b HECHO (12:54): aplicado y guardado. El BP pisa los Flow* cada cuadro: FlowMix 0, FlowAmtCm 30, FlowSpeed 1. INT tiene que poner 0,6, 15 y 0. FlowLambdaM, FlowTimeK y SwellAdv no están en el BP, así que valen los defaults del material. Esferitas en Mid/Floor/Near: propuesta de aplastarlas por radio local (UV2.x) con SmallHideR, sin aplicar.
- TK-61c HECHO (12:55): `SmallHideR` en `M_MindClaro_SC` (0 = apagado), guardado. El hlsl está en `src/mat/tk61/ClaroWPO_tk61c.hlsl`.
- TK-62 HECHO (13:29): perillas de cuello aplicadas y guardadas. Test_V7Mind quedó sucio por otro; no se guardó.
- TK-68 HECHO (16:43): 3 NS + M_GaleriaPolvo_SC guardados. El contrato cambió: 3 componentes y User.Tinte (el alfa es la opacidad) en lugar de User.Opacidad; se le avisó a MEC. Las cajas están inscritas en el cilindro de r 760, porque cambiar Shape Primitive a cilindro por MCP era riesgoso. Falta medir en la Quest.
- TK-68 (16:38): a MEC le mandé por mensaje el asset, el componente en la raíz relativa 0, User.Densidad y User.Opacidad (default 1) y el asiento en (0, 539, 0) local = (0, 0, 0) mundo, que va dentro del emisor de polvo fino. Esperando turno.
- TK-70b HECHO (17:28): M_Hall3_SC con bUsedWithSkeletalMesh guardado (verificado en disco). Trampa: si un material se asigna a un SK, el editor prende la bandera solo en memoria; si no se guarda, en el APK sale negro. Hay que ponerla en el plan desde el principio.
- TK-73a HECHO (18:27): M_Hall3Hoja_SC Opacity 0,9 -> 0,6 (plan linea 485 + editor), recompile sin errores, guardado solo ese material.
- TK-73b PROPUESTO, no aplicado: el titulo de la Obra (M_TourTitle_SC, Custom "TourTitle") es una rampa C0..C3 que fluye en U (k = sin(2pi(U*1,15 + onda(LT)))), no un degradado fijo. Para Hall4: Mesh 3D exporta las letras con slot propio y UV0 plano; yo hago M_Hall4Titulo_SC (unlit opaco, mismo codigo con Time). La mascara por tinta #4B505C no es fiable (tinta no verificada como exclusiva y sin coordenada a lo largo de la palabra).
- TK-73d HECHO (18:33): M_Hall4Titulo_SC en ObraV7/Materials/Hall3, guardado. Plan: paquete "hall4titulo" en plan_v7_mat.py; hlsl/Hall4TituloPS.hlsl; script tk73/tk73d_titulo_aplicar.py. Trampa: execute_tool_script no tiene exec(): el script se pega entero. MEC asigna el slot 1.
- TK-73f HECHO (18:45): M_Hall4Titulo_SC con los colores de MI_Credit_Title (SOUL CHARGER de la Obra), guardado. Trampa: rearmar un Custom (Inputs [] y otra vez) deja en el log "missing input" del estado intermedio; el veredicto es un recompile APARTE, con corte de log nuevo. Truco: los valores de una MI se leen del .uasset sin editor (float32 RGBA con alfa 1 en orden C0..C3), validado contra una MI conocida.
- TK-73g (18:53, sin editor, leído del disco): TitleP de BP_IntroTitle_SC = MI_Credit_Title; el BP solo escribe escalares (Reveal/Out/LT); el MID_MI_Credit_Title de L_SoulCharger_Obra y _V7 no guarda vectores (no hay C0..C3 en su tabla de nombres). O sea, el SOUL CHARGER del inicio en disco = los colores ya aplicados. Candidatos morado/azul: MI_TourTitle_ENTERING (0,855 0,761 0,913 / 0,73 0,645 0,839 / 0,434 0,527 0,855 / 0,061 0,117 0,352), MI_TourTitle_LOVING, y los de Alma en el nivel (Rim 0,70 0,67 1,0 · GradA 0,40 0,51 1,0 · GradB 0,29 0,33 1,0 · Edge 0,36 0,53 1,0 · Core 1,0 0,57 0,45). Falta que elija Beltrán.
- TK-73h HECHO (19:01): paleta de Beltrán (#9FB3F7 #B3A8F5 #C6A7F0 #DFA9EE en lineal) + perilla Brillo en M_Hall4Titulo_SC, guardado. Falta verla sobre la cápsula.
- Bloqueos: ninguno.
`- Turno: devuelto.
`
`## Traspasos
`
`### → MEC (V7-101, V7-201 sensor · V7-202 mando · V7-203 paleta · V7-204 contenedor y HUD2) · RUTAS FINALES de los materiales (fijadas 03:40; se crean en mi turno TK-04)
`Todo en `/Game/SoulCharger/ObraV7/Materials/<Paquete>/`. Los nombres de parámetros de contrato son los de tu cuaderno (Traspasos), todos respetados.
`
`| Objeto | Componente / slot | Material a poner | Parámetros que el BP puede escribir |
`|---|---|---|---|
`| Sensor v4 | `Body` (`SM_Sensor4_SC` o `SK_Sensor4_SC`) | `/Game/SoulCharger/ObraV7/Materials/SensorBio/MI_Sensor4_SC` (padre `M_Sensor4_SC`) | `Color` (luz: azul Breath, rojo Heart) · `Flash`, `FlashColor`, `AppearGlow` (neutros: 0 / – / 1) · `ArmadoT` (1,5 = armado) |
`| Sensor v4 | `Waves` (`SM_Sensor4Waves_SC`) | `/Game/SoulCharger/ObraV7/Materials/SensorBio/M_Sensor4Waves_SC` | `Color` · × `AppearGlow` · × `Active` · `OndaOpacidad` (0,75 por defecto: se ven en P0 sin animación) |
`| Mando v2 | `MandoBodyR/L`, `MandoTrigR/L` (y el SK en P1) | `/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC` (luz de la familia #A9C1FF) · o el maestro `M_Mando2_SC` (terracota #C9876A, = `preview/`) | `Pressed` (0..1) · `ColorPincel` · `ArmadoT` |
`| Paleta | las 11 piezas (`SM_PaletteTerr4_Piezas_SC`) y el SK | `/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteTerr4_SC` | `SelfGlow` (lo que `ApplyState` ya escribe en la tecla elegida/hover/undo) · `Tamano` (0..1; nadie lo escribe hoy: lo escribe tu hija desde `Thickness`) · `ColorSel`/`PincelSel` (solo SK) · `Flash`/`FlashColor` · `ArmadoT` |
`| Contenedor (ChargeFx) | `CuerpoMembrana/Aro/Canto/Espalda` | `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/M_Contenedor_SC` | `Flash`/`FlashColor` · `ArmadoT` no (sin texturas ni armado por material) |
`| Contenedor (ChargeFx) | `Ring` = `SM_Contenedor_Gotas_Est` | `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/M_ContenedorCarga_SC` | `Charge_Entering` … `Charge_Surrounding` (0..1) |
`| Contenedor, **por delante del velo** (`FinalLook`) | cuerpo / gotas | `.../ContenedorHUD/M_ContenedorTop_SC` / `.../ContenedorHUD/M_ContenedorCargaTop_SC` (translúcidos, sin depth test, `Opacity` 1) | lo mismo + `Opacity` · el sort lo pone el BP (32610, como hoy) |
`| HUD2 | `Hud2Membrana/Marco/Canto/Espalda` | `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/M_HUD2_SC` | `Flash`/`FlashColor` · doblez = `MPC_HUD_SC.CurveR` + **Custom Primitive Data índice 0** (como hoy) |
`| HUD2 | `Ring` en la cuna derecha (`SM_Contenedor_Gotas_Est`) y `Hud2Gotas` | `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/M_HUD2Carga_SC` | `Charge_*` · CPD 0 = +9,39 en el `Ring` (lo que pediste) |
`| HUD2 | `Hud2Lamina` | `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/M_HUD2Lamina_SC` | `Opacity` (0,30, como `MI_HUD_Glass_SC`) · mismo doblez |
`| Hall2 (para INT) | ver la tabla de Hall2 abajo | `/Game/SoulCharger/ObraV7/Materials/Hall2/MI_Hall2_*_SC`, `M_Hall2_LineaLuz_SC` | `T0a`/`T0b` (anillos) · encendido por `MPC_Hall_SC.HallLight`, sin BP nuevo |
`
`⚠ Para la importación (V7-101): materiales esqueletales con `bUsedWithSkeletalMesh` y, en paleta, contenedor y HUD2, `bUsedWithMorphTargets` (los pongo yo en los maestros). `T_PaletteTerr4_M` con sRGB ✗ y compresión que conserve el **alfa** (Default, no Masks). Las 3 texturas `_M` con sRGB ✗; las `_N` en Normalmap. Contenedor y HUD2 con *Use Full Precision UVs* ✓ (las juntas salen de UV1..3).
`⚠ Ojo al poner `MI_ChargeRing_*HUD` en `ApplyHudMats`/`FinalLook`: si quedan, pisan estos materiales (tu ficha ya lo dice).
`
`### → MEC / INT (V7-109, panel y portal) · rutas FINALES (fijadas 04:25)
`| Malla (import de MEC en `ObraV7/Modelos/PanelInstr/` y `.../Portal/`) | Slot | Material | Parámetros que escribe un BP |
`|---|---|---|---|
`| `SK_PanelInstr_SC` / `SM_PanelInstr_SC` | `M_PanelInstr_SC` | `/Game/SoulCharger/ObraV7/Materials/PanelInstr/M_PanelInstr_SC` (opaco, **dos caras**, como pidió ART) | ninguno obligatorio (`Flash`/`FlashColor` si se usa la aparición) |
`| idem | `M_PanelInstrLamina_SC` | `/Game/SoulCharger/ObraV7/Materials/PanelInstr/M_PanelInstrLamina_SC` (translúcido, opacidad 0,62) | **`TextoOpacidad`** 0 → 1 después del armado (V7Panel, INT) · `TextoTex` = la textura del texto de cada etapa (una MI por etapa cuando existan las texturas) |
`| `SK_Portal_SC` / `SM_Portal_SC` | `M_Portal_SC` | `/Game/SoulCharger/ObraV7/Materials/Portal/M_Portal_SC` (opaco) | — |
`| `SK_Portal_SC` / `SM_PortalMembrana_SC` | `M_PortalMembrana_SC` | `/Game/SoulCharger/ObraV7/Materials/Portal/M_PortalMembrana_SC` (**opaca**, la forma la hace un WPO) | **`ArmadoT`** (`BPC_ArmadoV7_SC`, a los dos slots en el mismo cuadro; 1,5 = abierta) · `MembranaBrillo` (1; V7Portal/V7Veil si se quiere encender al acercarse) |
`
`### → MEC (V7-204 / V7-206) · amebas del HUD y del contenedor (REV P-c) — HUD cerrado por tu #13 (confirmado en M8); contenedor/pez en M7, **espero tu visto**
`- Tus ChildActors heredados se quedan como están (`RingSoul`, `Sister`, `Soul`): no hay componentes nativos de amebas. Corrijo lo que había escrito antes.
`- El material V7 entra **por clase**. Tres hijas de solo datos, sin grafo, en `/Game/SoulCharger/ObraV7/Blueprints/`; las creas tú porque los BPs son tuyos:
`  - `BP_HUDRingSoulV7_SC` (de `BP_HUDRingSoul_SC`) → `OverrideMaterials[0]` = `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/MI_HUD2RingSoul_SC`.
`  - `BP_HUDSisterV7_SC` (de `BP_HUDSister_SC`) → `.../ProtoSoul/MI_HUD2Sister_SC`.
`  - `BP_ChargeSoulV7_SC` (de `BP_ChargeSoul_SC`) → `.../ProtoSoul/MI_ChargeSoulV7_SC`.
`  - En `TopSorts`/`NormalLook` sobreescritos: `.../ProtoSoul/MI_ChargeSoulTopV7_SC` / `MI_ChargeSoulV7_SC` en lugar de las de hoy.
`- Evidencia: los `.uasset` de las tres clases de hoy no tienen `SetMaterial`; su MI vive solo en el `OverrideMaterials` de la plantilla. La hija lo conserva aunque el ChildActor se recree (lo pide REV F5-e: verificar a ≥ 3 s y después de la recreación).
`- Sin conflicto con `ApplySoulLook`: los colores entran con los mismos nombres (`CoreColor`, `EdgeColor`, `GradColorA/B`).
`- Orden: primero mis MI (V7-206, `proto_v7_mat.py`), después tus clases. Si no te sirve, escríbelo en tu Traspasos y lo rehago.
`
`### → MEC (V7-204) · orden de V7-206 (06:30)
`- **Mi parte A (TK-15) va ANTES de tu V7-204.** Creo `MI_ChargeSoulV7_SC`, `MI_ChargeSoulTopV7_SC`, `MI_HUD2RingSoul_SC` y `MI_HUD2Sister_SC` en `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/`, que tus hijas de solo datos (#13, #15) ponen en su plantilla.
`- Si V7-204 tiene que ir antes, pon las MI de hoy en esas plantillas. Cuando yo termine TK-15, cambias una línea por clase.
`- **Mi parte B va DESPUÉS de V7-204:** solo lectura en PIE. Leo el material **efectivo** de las amebas del HUD a ≥ 3 s (después de que se recrean) y el del contenedor durante una carga. **El pez es tuyo en V7-204** (R15-b de REV).
`- En el mismo TK-15 miro las juntas sin *Full Precision UVs* (contenedor y HUD2 a 40 cm, 1,5 m y 3 m) y las gotas con una MI de prueba con `Charge_*` (1, 1, 0,6, 0, 0). Las gotas con la carga **real** del ChargeFx se ven en tu prueba de V7-204.
`
`### → INT (V7-206) · lo que te toca con la protoameba
`- En `V7_Hall`: el `Body` de las 5 `BP_ProtoSoul_SC` (`soul_pick`) pasa a `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/M_ProtoSoulV7_SC` (override de instancia). **Verificado en TK-15: el Construction Script lo respeta** (`CreateDynamicMaterialInstance(Body)` sin material fuente) y `ApplyOnTop` no la llama nadie.
`- En `L_SoulCharger_V7`: las estrellas de créditos pasan a `MI_CreditStarV7_0..4`, si las quieres mate (D29). Si las quieres como hoy, se quedan con las de hoy: decides tú.
`
`### → MEC (V7-204, después de mi parte B) · amebas del HUD y del pez (12:45, DECISIONES M10; reemplaza "solo datos")
`- Las hijas son mínimas: un solo nodo en el Construction Script, `SetMaterial(Body, 0, MI V7)`. Las creo yo en la parte B, después de tu 17b: `/Game/SoulCharger/ObraV7/Blueprints/BP_HUDRingSoulV7_SC`, `BP_HUDSisterV7_SC` y `BP_ChargeSoulV7_SC`.
`- Te queda: `childActorClass` de `RingSoul` y `Sister` en `BP_SoulHUD3DV7_SC` = las dos primeras. El ChildActor del pez (`BP_SoulFish_SC_C_0`, persistente V7) = `BP_ChargeSoulV7_SC`, por dato de instancia (#15).
`- La ameba del contenedor ya sale V7 por tu `V7SoulMat`/`V7Sorts`: no cambia.
`- Si `BP_ChargeSoul_SC` cambia su material en runtime (tiene un `SetMaterial` en su grafo), `BP_ChargeSoulV7_SC` no alcanza para el pez. Lo leo en mi turno y te aviso acá.
`
`### → MEC (TK-32, cuadro de resultados) · `M_JourneyCardInk_SC` (14:53) — la lámina oscura quedó SIN USO (D36: Beltrán eligió clara; `MI_PanelInstrLaminaResultados_SC` no se crea)
`- **Ruta:** `/Game/SoulCharger/ObraV7/Materials/Results/M_JourneyCardInk_SC`. Copia V7 en **tinta** de `M_JourneyCard_SC` (la de la Obra no se toca): unlit, translúcido, dos caras, con prueba de profundidad.
`- **Contrato:** `Card` (textura: el RT de cada sección), `Fade` y `Gamma`, con los mismos nombres que hoy (`JcSetTex`, `JcSetFade`). `Gain` no existe acá: lo reemplaza `InkGain`.
`- **Fórmula** (la del ticket TK-32), en `src/mat/hlsl/JourneyInkPS.hlsl`:
`  - `cov = saturate(pow(max(Card.rgb), Gamma) × InkGain)`;
`  - `color = lerp(Tinta, Card.rgb/max × InkDark, saturate(croma × 1,5))`: los neutros salen en tinta, las etapas en su tono más oscuro;
`  - `Alpha = cov × Fade × TextoAlfa`.
`- **Perillas:** `Tinta` #4A4744 · `TextoAlfa` 0,95 (las del panel) · `InkDark` 0,55 · `InkGain` 1,6 (= el `Gain` de hoy; súbelo si el borde del texto queda fino).
`- **Construcción:** `apply_v7_mat.py PKG=results MODE=masters` + `recompile` con corte del log (unos 3 min, en tu turno o en uno mío justo antes). Prueba en seco: compila con dxc, 7 de 7 entradas, Emissive y Opacity conectadas, idempotente.
`- **Creado y guardado (14:56):** 7 de 7 entradas, Emissive y Opacity conectadas, recompile sin errores. Parámetros: `Gamma`, `Fade`, `InkGain`, `InkDark`, `TextoAlfa`, `Tinta`, `Card`. El `SamplerType` de `Card` en `M_JourneyCard_SC` es `SAMPLERTYPE_Color`, igual al del nuevo.
`
`### → INT (V7-105/106, Hall2)
`| Malla | Material |
`|---|---|
`| `SM_Hall2_Boveda/Piso/Base_SC` | `MI_Hall2_Boveda_SC` / `MI_Hall2_Piso_SC` / `MI_Hall2_Base_SC` (× `MPC_Hall_SC.HallLight`) |
`| `SM_Hall2_Capsula_SC` | `MI_Hall2_Capsula_SC` (× `HallLight`, como las otras tres: un solo dueño de la luz, M9) |
`| `SM_Hall2_Exterior_SC` | `MI_Hall2_Negro_SC` |
`| `SM_Hall2_Puerta_SC` | `MI_Hall2_Vidrio_SC` (hija de `M_Hall_Glass_SC` del Hall de hoy) |
`| `SM_Hall2_LineasLuz_SC` | `M_Hall2_LineaLuz_SC`: `BP_Hall2_V7_SC.Ola(T0)` escribe **`T0a`** en la primera llamada y **`T0b`** en la segunda, en segundos de `GetTimeSeconds` (= ahora + `Hall2_Ola1`/`Hall2_Ola2`; −1000 = sin ola). `OlaPaso` 0,09 y `OlaAncho` 0,22 son la forma de la ola (M9) |
`| `SM_Hall2_Puntos/CirculoPiso/Cielo_SC` | `MI_Hall2_Punto_SC` / `MI_Hall2_CirculoPiso_SC` / `MI_Hall2_Cielo_SC` |
`| `SM_Hall2_Haz_SC` | **ninguno: no se usa.** El haz es el `BP_LightShaft_SC` que ya trae `V7_Hall` (lo maneja `BP_HallLights_SC`), llevado al óculo de Hall2 por datos de instancia (posición, escala, `BeamColor` #FFE8CC). Ver Decisiones |
`
`- G-2 (REV, vía INT, 05:05): **de acuerdo.** `MI_Hall2_Vidrio_SC` es hija de `M_Hall_Glass_SC`, así que lee `MPC_Hall_SC.DoorColor` y cambia de color como hoy (cálido → blanco azulado en el paso 25). En Hall2 la puerta queda detrás del usuario cuando eso pasa: no molesta. Ojo, sin cambio: el "adentro" del vidrio es r < 720 cm del origen del mundo; el punto de vista de adentro de Hall2 (~560 cm) cae dentro, la puerta (833 cm) afuera.
`
`## Fichas de material (V7-009)
`Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/` (`hlsl/`, `plan_v7_mat.py`, `apply_v7_mat.py`, `dryrun_v7_mat.py`). Todos **unlit**, precisión `Full_MaterialExpressionOnly` en los objetos, dither R2 de 1 LSB y rodilla suave en la salida. Colores del LEEME en hex sRGB → pasados a lineal en el plan.
`**El modelo mate** (`hlsl/V7Lib.hlsl`, de `AlmaPS_body.hlsl`): `c = alb · (Key·lerp(ShadowLift, 1, dif) + Amb·lerp(AmbBot, AmbTop, n.z))`, `dif` = Oren-Nayar con wrap; borde de terciopelo **interpolado**; `outc` = rodilla por canal máximo (`Knee` 0,85) + `Hot` (lo que pasa de 1 vira a blanco, como un emisor) + dither.
`**`MPC_V7Mate_SC`** (vectores): `Luz` (−0,206, −0,535, 0,819 · wrap 0,25: el azimut de Alma, más alto) · `Sombra` (rough 0,9 · shadowLift 0,2 · key 0,9 · amb 0,25) · `AmbTop`/`AmbBot`/`BordeColor` = cAmbTop/cAmbBot/cRim de Alma · `Borde` (rimPow 4,05 · rimStr 0,32 · velvet 1) · `Salida` (knee 0,85 · hot 0,35 · dither 1 · grain 0,035). Todos los objetos leen este MPC: el ajuste del look se hace **acá, una vez**.
`
`| Material | Dominio | Entradas | Contrato (nombres que un BP de hoy escribe) | Parámetros propios (default) | Receta |
`|---|---|---|---|---|---|
`| `M_Sensor4_SC` (+ `MI_Sensor4_SC`) | opaco, 1 cara, skel | BC, N (→ mundo), M.g | `Color` (`BP_UserTool_SC.PushColor`) · `Flash`, `FlashColor`, `AppearGlow` (`BPC_AppearLuz_SC`) | `ArmadoT` 1,5 · `Intensity` 5 · `Exposure` 1 | `luz = M.g·sstep((ArmadoT−1,02)/0,36)·Intensity·AppearGlow`; `c = mate(BC) + Color·luz + FlashColor·Flash`. `Color` = color de la luz (#A9C1FF del LEEME por defecto): Heart la tiñe de rojo como hoy |
`| `M_Sensor4Waves_SC` | aditivo, 2 caras | UV0, Time (período 66 s = 60 × 1,1) | `Color` · × `AppearGlow` · × `Active` | `OndaOpacidad` 0,75 · `Intensity` 2,8 · `Count` 6 · `Period` 1,1 · `Sigma` 0,012 | LEEME exacto, `v = 1 − UV0.y`. **Anti-alias**: σ efectivo ≥ 0,7·fwidth y amplitud × σ/σef (misma energía): 0,12 mm es menos de un píxel |
`| `M_Mando2_SC` (+ `MI_Mando2_SC`) | opaco, 1 cara, skel | BC, N, M.r/g/b | `Pressed` (`BP_QuestCtrl_SC.ApplyTrigger`, `BP_UserTool_SC.ToolTrigger`) = el `Presion` del LEEME | `ArmadoT` 1,5 · `ColorPincel` #C9876A (MI: #A9C1FF) · `GatilloGlow` 0,25 | LEEME exacto + `BC·M.b·Pressed·GatilloGlow` (el gatillo se aclara al apretar) |
`| `M_PaletteTerr4_SC` | opaco, 1 cara, skel + morph | BC, N, M RGBA, UV1.x (PieceId), normal de vértice | `SelfGlow` (`BP_DrawPalette_SC.ApplyState`) · `Flash`/`FlashColor` | `ArmadoT` 1,5 · `Tamano` 0,55 · `ColorSel`/`PincelSel` 0 (SK) · `CanalColor` #A9C1FF | LEEME exacto; la normal se mezcla en mundo (`lerp(vértice, mapa, aparece)`), mismo resultado. La subida de 3 mm por WPO del SK queda para P1 |
`| `M_Contenedor_SC` · `M_HUD2_SC` | opaco, 1 cara, skel + morph, sin texturas | UV1..3 (con `1 − V`), normal de vértice, pos. local, CPD 0 | `Flash`/`FlashColor` | colores cara/espalda/junta · anchos 0,0058/0,0048/0,0048 · `GrainScale` 3 | LEEME exacto + anti-alias por `fwidth` en las tres bandas + grano de matte.js. HUD: `HUDBendVS` (copia v3) con `MPC_HUD_SC.CurveR` y **CPD 0** como hoy, y la normal girada el mismo ángulo |
`| `M_ContenedorCarga_SC` · `M_HUD2Carga_SC` | opaco, skel + morph | UV0 (U = etapa + avance, V = lomo) | **`Charge_Entering`…`Charge_Surrounding`** (`BP_ChargeFx_SC`, `BP_Obra_SC`) | `Color_<Etapa>` (luz) · `Pastel_<Etapa>` · `Intensity` 4 · `EdgeSoftness` 0,02 · `FrontGlow` 0,6 · `EmptyGlow` 0 | Contrato del LEEME + frente blando y brillo del frente portados de `ChargeRingLightPS`. El horario viene en la UV: la etapa k lee `Charge_k` |
`| `M_ContenedorTop_SC` · `M_ContenedorCargaTop_SC` | translúcido, **sin depth test** | = arriba | = arriba + `Opacity` 1 | — | Para `FinalLook` (hoy `MI_ChargeRing_FrameHUD/LightHUD`). Riesgo: sin depth test un sólido se dibuja por orden de triángulo (la cuna puede pintar sobre el aro): se mira en el turno con captura |
`| `M_HUD2Lamina_SC` | translúcido, 1 cara | normal, vista | `Opacity` (0,30) | `Color`, `Base` 0,10, `Rim` 0,25 | Porta `SCGlassPS` (`MI_HUD_Glass_SC`) + el doblez |
`| `M_Hall2_Luz_SC` + `MI_Hall2_{Boveda,Piso,Base,Capsula}_SC` | opaco | `LuzTex` (sRGB) | **`MPC_Hall_SC.HallLight`** (`BP_HallLights_SC.PushMPC`; confirmado con INT, M9) | `Canal` 0 en las cuatro (1 = `FrameLight`, perilla) · `Brillo` 1 | `Emissive = Tex × HallLight`: el Hall2 se enciende igual que hoy |
`| `M_Hall2_Color_SC` + `MI_Hall2_{Negro,Punto,CirculoPiso,Cielo}_SC` | opaco | — | `MPC_Hall_SC` | `Color` | colores del LEEME |
`| `M_Hall2_LineaLuz_SC` | opaco, 2 caras | UV1.x (anillo), Time sin período | `MPC_Hall_SC.HallLight` | **`T0a`**, **`T0b`** (−1000) · `OlaPaso` 0,09 · `OlaAncho` 0,22 · `OlaGain` 6 · colores | fórmula del LEEME; `Ola(T0)` de INT escribe una por llamada (M9) |
`| `MI_Hall2_Vidrio_SC` | hija de `M_Hall_Glass_SC` | — | `MPC_Hall_SC` (`HallLight`, `DoorColor`) | `GlassColor` #F4F1EC · `GlassGlow` 0,6 [verificar en el turno contra `MI_Hall_Glass_SC`] | ⚠ su "adentro" es r < 720 cm del origen del mundo: con Hall2 (puerta a 833 cm) es "afuera" hasta pasar la puerta |
`| `M_PanelInstr_SC` | opaco, **dos caras**, skel + morph, sin texturas | UV2.x (zona), normal × `TwoSidedSign` | `Flash`/`FlashColor` | C0 #F2F0EC · C1 #4A4744 · C2 #E4E0D9 · umbrales 0,5 / 2 | LEEME + `ZonaPS`. Dos caras porque a través de la lámina se ve la cara de atrás de la losa (con una sola cara la lámina queda gris, `preview/foto_usuario_una_cara.png`); la normal se da vuelta con `TwoSidedSign` para que esa cara no se sombree como borde |
`| `M_PanelInstrLamina_SC` | translúcido, 1 cara, skel + morph | UV0 (la ventana sin curvar) | `TextoOpacidad` (V7Panel) | Color #F7F6F3 × 0,92 · `Opacity` 0,62 · `Tinta` #4A4744 · `TextoAlfa` 0,95 · `TextoTex` (R = cobertura; por defecto negra = sin texto) | el texto como textura (regla 11); entra después del armado |
`| `M_Portal_SC` | opaco, 1 cara, skel | UV2.x (zona) | — | C0 #F4F2EE · C1 #4A4744 · C2 #B9CBE6 · umbrales 0,5 / 1,5 | `ZonaPS` (el mismo del panel); la luz es la de la familia (`MPC_V7Mate_SC`), no la de la prueba de ART |
`| `M_PortalMembrana_SC` | **opaco**, 1 cara, skel, WPO | UV3.x (rho), `PreSkinnedLocalPosition` | `ArmadoT` | colores centro/borde/filo · `MembranaBrillo` 1 | semilla 0-0,2 s y apertura 0,95-1,45 s del LEEME. Opaca: con el velo blanco a pantalla llena, dos translúcidas grandes superpuestas violan el PLAN §5. El "dentro" lo hace la geometría (vértices con rho > radio se juntan sobre el radio, opción 1 de ART): borde nítido, sin máscara ni alpha-to-coverage |
`
`**Costo esperado** (a medir con APK): objetos ≈ 45-60 instrucciones de píxel (Oren-Nayar sin trascendentes + 3 muestras); contenedor/HUD sin texturas ≈ 70 (3 bandas con `fwidth` y el grano de 6 senos); gotas ≈ 50; Hall2 ≈ 3. Una sola capa translúcida nueva (la lámina del HUD, chica). Ningún ruido por hash ni hash en fp16.
`
`## V7-010 · La protoameba (diseño para REV, antes de V7-206)
`**Dónde aparece en la Obra** (`deps.py --plugins` → `out/mat/deps.json`):
`
`| Dónde | Actor / componente | Material de hoy | Quién lo pone | Cómo entra el V7 | Dueño del cambio |
`|---|---|---|---|---|---|
`| Hall (`V7_Hall`) | 5 × `BP_ProtoSoul_SC` (`soul_pick`), `Body` | `M_ProtoSoul` (MID del Construction Script) | plantilla / instancia | override de material del `Body` en las 5 instancias de la copia → `M_ProtoSoulV7_SC` (peldaño 1). [verificar en el turno, solo lectura: si el CS crea el MID **desde** `M_ProtoSoul` literal, el override se pierde y hace falta una hija; y quién llama a `ApplyOnTop`, que vuelve a `M_ProtoSoul_HUD` por literal] | INT (datos de la celda), con mis materiales |
`| HUD (persistente) | `RingSoul` (`BP_HUDRingSoul_SC`), `Sister` (`BP_HUDSister_SC`): **siguen siendo ChildActors heredados** (MEC, #9) | `MI_HUDRingSoul_SC`, `MI_HUDSister_SC` (padre `M_ProtoSoul_HUD`), puestas solo en el `OverrideMaterials` de la plantilla | la plantilla de cada clase | por CLASE (DECISIONES M7): hijas de solo datos `BP_HUDRingSoulV7_SC` / `BP_HUDSisterV7_SC` con `MI_HUD2RingSoul_SC` / `MI_HUD2Sister_SC` (padre `M_ProtoSoulV7_SC` **opaco** con depth test, REV P-d / D28; valores copiados de las de hoy). Cada ameba es su propio actor: el flotar no se va (la trampa 1 de `BP_SoulHUD3D_SC` no aplica) | MEC (clases y `childActorClass`), MAT (MI) |
`| Contenedor (`BP_ChargeFx_SC`) | `Soul` (`BP_ChargeSoul_SC`, ChildActor heredado) | `MI_ChargeSoul_SC`; `TopSorts` cambia a `MI_ChargeSoulTop_SC` por literal | plantilla + `TopSorts` | clase `BP_ChargeSoulV7_SC` (solo datos, `MI_ChargeSoulV7_SC`) + `MI_ChargeSoulV7_SC` / `MI_ChargeSoulTopV7_SC` en `TopSorts`/`NormalLook` sobreescritos | MEC (clase y overrides), MAT (MI) |
`| Pez del regreso (`BP_SoulFish_SC`) | su `BP_ChargeSoul_SC` | `MI_ChargeSoul_SC` | plantilla del ChildActor | `childActorClass` = `BP_ChargeSoulV7_SC` (en V7 el regreso es un salto bajo el negro: puede no verse) | INT/MEC |
`| Créditos (persistente) | estrellas | `MI_CreditStar_0..4` | instancias del nivel | `MI_CreditStarV7_0..4` (padre `M_ProtoSoulV7_SC`) en la copia del persistente | INT |
`
`Fuera de la Obra (no se tocan): `Test_Feed`, `Test_Thoughts`, `Test_AttractingHang`, `V6_Hall`.
`
`**Parámetros viejo → nuevo.** No hay mapeo que inventar: `M_ProtoSoulV7_SC` es un **duplicado** de `M_ProtoSoul`, así que conserva **todos** sus parámetros con el mismo nombre y su WPO exacto (`Wobble*`, `Float*`, `Rot*`, `PhaseSeed`, `FloatScale`). Lo nuevo es un Custom `ProtoMattePS` entre la salida de color de hoy y el Emissive.
`
`| De hoy | En V7 |
`|---|---|
`| `CoreColor`, `RimColor`, `FresnelPower` (dónde vive el color; el hover lo mueve) | igual: es el albedo que entra al sombreado mate |
`| `GradColorA/B`, `GradAmount/Freq/Speed` | igual |
`| `EdgeColor`, `EdgePower`, `EdgeIntensity` (el hover lo sube) | igual; se normaliza por el canal máximo (hoy podía pasar de 1) |
`| `Brightness` | igual (dentro de la cadena de hoy) |
`| `OpacityCore`, `OpacityRim` | **sin efecto** (opaco). En la Top la opacidad es el parámetro nuevo `Opacity` (1) |
`| — | nuevos: `Exposure` 0,85 · `Pastel` 0,25 · las 7 perillas de `MPC_V7Mate_SC` (la misma luz que los objetos) |
`
`Escritores: `BP_ProtoSoul_SC` (CS + `PushBodyMat` + hover) y `BP_Obra_SC.ApplySoulLook` (`CoreColor`, `EdgeColor`, `GradColorA/B`): todos siguen llegando. Nadie escribe `Exposure`/`Pastel`.
`**Construcción** (`src/mat/proto_v7_mat.py`, modos `leer` → `duplicar` → `cirugia` → `instancias`): duplicar los dos maestros a `ObraV7/Materials/ProtoSoul/`; en cada copia, leer qué entra al Emissive e intercalar el Custom; V7 → `BLEND_Opaque` y Opacity desconectada; Top → sigue translúcida sin depth test con `Opacity` = 1; las MI nuevas copian todos los valores de las de hoy. El script no sigue si una entrada queda sin conectar. El HLSL compila (`dryrun_v7_mat.py`).
`**Malla**: la de cada alma no cambia (D6). **Riesgos**: (1) opaca, la protoameba tapa lo que tenga detrás (hoy era 20 % opaca) → D29; (2) la normal es la de la malla sin la deformación del WPO (los bultos se ven en la silueta, no en la luz); si se nota, se agrega el gradiente analítico de los 3 senos; (3) el override en el Hall depende del Construction Script de `BP_ProtoSoul_SC` (verificar antes de construir).
`**Prueba** (QA, V7-206): las 5 del Hall se distinguen y se eligen (hover visible); aparecer, hover y desaparecer como hoy, hoja lado a lado Obra/V7; en el HUD la ameba no deriva fuera de la cuna (prueba de cabeza: sigue al HUD sin derivar).
`
`## Hallazgos
`- 03:10 · `deps.py --plugins` → `ObraV7/out/mat/deps.json`. Quién usa `M_ProtoSoul`: `BP_ProtoSoul_SC`, `Test_Hall`, `MI_CreditStar_0..4` (persistente de la Obra), `MI_ChargeSoul_SC` (→ `BP_ChargeSoul_SC` → `BP_ChargeFx_SC`, `BP_SoulFish_SC`). `M_ProtoSoul_HUD`: `MI_ChargeSoulTop_SC` (ChargeFx `TopSorts`), `MI_HUDRingSoul_SC`, `MI_HUDSister_SC`.
`- 03:15 · Nombres de `M_ProtoSoul` (lectura del binario, `src/mat/nombres_uasset.py`, cruce en `out/mat/protosoul_cruce.json`): `CoreColor RimColor EdgeColor EdgeIntensity EdgePower FresnelPower Brightness OpacityCore OpacityRim GradAmount GradColorA GradColorB GradFreq GradSpeed WobbleAmount WobbleFreq WobbleSpeed FloatAmount FloatSpeed FloatScale RotAmount RotSpeed PhaseSeed`. `BP_Obra_SC` escribe `CoreColor EdgeColor GradColorA GradColorB` (`ApplySoulLook`). `ApplyOnTop`/`PushBodyMat` solo aparecen dentro de `BP_ProtoSoul_SC`.
`- 03:20 · El Hall de hoy se enciende por `MPC_Hall_SC` (`HallLight`, `FrameLight`, `DoorColor`; `BP_HallLights_SC.PushMPC`). `M_Hall_Glass_SC`: `GlassColor GlassGlow MilkDistance MilkMax OpacityMin InsideGlow InsideOpacity` + MPC; su "adentro" es radio < 720 cm alrededor del origen del mundo (`HallGlassInsidePS`).
`- 03:25 · Los BPs de hoy escriben en el anillo `Charge_Entering…Charge_Surrounding` (`BP_ChargeFx_SC`, `BP_Obra_SC`), nunca `Color_*` ni `Pastel`: los colores de las gotas son libres. `BP_UserTool_SC` escribe `Pressed`; `BP_SoulHUD3D_SC` escribe `Opacity`; `BP_HUDArt_SC` y ChargeFx, `Flash`.
`
`### Paleta 18:52 · por qué se ven las terrazas antes de tiempo
`- `T_PaletteTerr4_M`: SRGB false, TC_Default (lineal). No era eso.
`- PIE, armado frenado con `customTimeDilation` (0,05 avanzar / 0,0001 congelar). Lectura del MID por `get_properties(ScalarParameterValues)`: `get_scalar_parameter` solo acepta MIC y rechaza los MID.
`  - t = 0,113 s → `SK` ArmadoT 0,0755 (U 0,0756) · t = 0,302 → 0,2012 (U 0,2012) · t = 0,752 → 0,5011 (U 0,5011). **ArmadoT = U (0..1), no segundos.** El LEEME y el shader esperan 0 → 1,5 s. Efecto: el armado del color va 1,5× más lento y el barrido de luz (ArmadoT > 1,0) no arranca hasta U > 0,67.
`  - Las `PZ*` (PZPlate, PZColor0-3, PZBrush0-3, PZErase, PZKnob) tienen MID propio con ArmadoT 1,5, pero `bHiddenInGame` = true: no cuentan.
`- Capturas `VR_Test/Saved/ClaudeScripts/ObraV7/caps/win/paleta_mat_t03.png` y `_t075.png`: la cámara ve el plato **desde abajo**; se ve liso pero lila (#B1C0E4), no #EEEBE6.
`- Causa del relieve temprano: es la textura, no el parámetro. En el PNG fuente `ParaImportar/PaletaDibujo/T_PaletteTerr4_M.png` (2048²):
`  - 40 % es fondo negro;
`  - en el resto, R = 0 en el 48 % de la imagen y R > 0 solo en el 20 %;
`  - donde R = 0, el BC es lila #B1C0E4 (16 %), #ECE9E4 (16 %) y oscuro #2E3446 (7 %), y el 19 % de los texels tiene relieve en N (inclinación > 0,15).
`  - Con `aparece = saturate((ArmadoT − R·1,5)/0,08)`, todo R = 0 ya muestra BC y N completos con ArmadoT ≥ 0,08, es decir desde el primer cuadro.
`- Arreglo (no mío): ART rehornea R para que el plato y lo que no deba verse a 0,3 s tengan R > 0,2; o el BC/N en R = 0 queda liso (#EEEBE6, normal plana). ANI escribe `U·ArmarDur` en ArmadoT.
`
`### Plan B de la paleta 19:54 · la cúpula SM + WPO (ART planB/LEEME)
`- **Malla** `/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/SM_PaletteTerr4_Cupula_SC`, importada con `planb_importar.py` (src/mat):
`  - sin lightmap UV ni colisión;
`  - normales importadas;
`  - **`bRemoveDegenerates` false**: con true se perdían 19 triángulos, las paredes de las terrazas, que a t = 0 tienen área 0 y a 0,5 s se abren;
`  - defaults del FBX restaurados y releídos;
`  - `PositiveBoundsExtension` = (0, 0, 5) releído;
`  - `LightMapCoordinateIndex` = 1 apunta a UV1 (datos), pero no se genera nada ahí y el material es unlit.
`- **Full Precision UVs no se puede escribir por MCP** (`SourceModels` no es legible). En media precisión el error es ≤ 0,002 cm sobre 3,4 cm. Si hiciera falta: casilla en el editor de la malla (Build Settings, LOD0).
`- **Material** `/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteDomoV7_SC` (unlit, opaco, una cara, Full precision). Tres Custom:
`  - `DomoVS` → Transform Local→World → WPO: fórmula del LEEME sin arreglos ni bucles (gotcha 399);
`  - `DomoN05` → Transform Local→World: la normal de 0,5 s;
`  - `DomoPS`: el plato de `M_PaletteTerr4_SC` con `lerp(VertexNormalWS, N05_W, sn)`. sn se calcula en el pixel shader (es uniforme), así que no hace falta `VertexInterpolator`.
`- **Parámetros:** `ArmadoT` (s, 1,5 por defecto), `Tamano`, `CanalColor`, `Flash`, `FlashColor`, `Exposure`, `UsarTextura` (0 = lisa #EEEBE6; 1 = BC/N/M como el SK).
`- **Comprobación numérica:** cR + cB + cC a 0,5 s = 0,9502 + 1,0582 + 0,9411 = 2,9495, igual que las curvas del report de ART.
`- **Capturas (editor, Test_V7Modelos, actores temporales ya borrados):** el lado de las terrazas mira a **+Y** (desde −Y se ve la panza). Forma igual a la hoja de ART en los tres tiempos.
`  - A 0,1 y 0,3 s quedan marcas tenues del relieve. Vienen de las normales de vértice de la malla y también se ven en el render gris del SK en Blender.
`  - En el video aprobado no se notan, por el brillo.
`
`### Plan B v2 20:14 · domo hasta 1,1 s con 14 formas + colapso del plato del SK
`- `SM_PaletteTerr4_Cupula2_SC` es una malla nueva, porque el MCP no reimporta. Misma receta que la v1: sin quitar degenerados, sin lightmap UV, bounds Z +5.
`- `M_PaletteDomoV7_SC`:
`  - `DomoVS`: las 14 formas en Z local. c0..c4 globales y c5 por vértice con tEnc = UV4.x.
`  - `DomoSnVS` (Float1) → `VertexInterpolator` (`VI_SN`) → `Sn` del pixel shader. k va por esquina; redondear un k interpolado en el pixel shader mezclaría formas en los bordes de los triángulos. La elección de c_k es con ternarios anidados, sin arreglos (gotcha 399).
`  - `DomoN05` ahora devuelve Nf (UV4.y, UV5.x, UV5.y).
`  - `UsarTextura` = 1 (A, Beltrán): la misma regla `aparece` que el SK.
`  - Los HLSL de la v1 quedan en `src/mat/hlsl/v1_0a05/`.
`- `M_PaletteTerr4_SC`:
`  - `PlatoOcultoVS` (Float1) = `(ArmadoT < 1,1 && UV1.x < 0,5) ? 1 : 0`;
`  - WPO = (`ObjectPositionWS` − `WorldPosition`) × eso, así el plato colapsa al pivote del componente aunque esté skinneado;
`  - con ≥ 1,1 el WPO vale 0 exacto (reposo 1,5 sin cambios, verificado en la captura);
`  - las PZ* (SM) también lo tienen, pero su MID está en 1,5 y están ocultas.
`- `dryrun_v7_mat.py`: simula también `ObjectPositionWS`.
`- Riesgo, a verificar en el visor:
`  - la cadena VS Custom → `VertexInterpolator` en la Quest (gotcha 399: el riesgo era con arreglos dinámicos, acá no hay);
`  - el WPO del SK en mobile.
`
`### Orb de la goma 20:25 · M_OrbV7_SC + MI_OrbGoma_SC (sin editor)
`- No existía un master de la familia que sirva: la lámina del HUD2 trae la curva del HUD por WPO y tiene opacidad plana. Por eso hice un master chico.
`- `M_OrbV7_SC`: unlit, translúcido, una cara, sin niebla, lee `MPC_V7Mate_SC`.
`  - Color = `V7.shade` mate de #F2F0EC con un borde fresnel blanco: `pow(1−|N·V|, RimPow 2,5)` × `RimMix` 0,6.
`  - Opacidad = `lerp(OpCentro 0,18, OpBorde 0,85, r)` × `Aparece`: el centro deja ver la perla y el contorno dibuja la cáscara.
`- `MI_OrbGoma_SC` = los defaults; el BP puede escribir `Aparece` (0..1) para entrar y salir.
`- Va sobre la esfera del motor (`/Engine/BasicShapes/Sphere`, centrada en su origen).
`
`### Sombra del reverso de la paleta 21:05 (diagnóstico sin editor)
`- **Causa principal: la luz falsa fija en el mundo.**
`  - En `MPC_V7Mate_SC` la luz `Luz` = (−0,21; −0,54; 0,82) y el hemisferio del ambiente es N.z del mundo.
`  - Con la cara de abajo hacia el piso: dif = 0 (wrap 0,25) y el ambiente es `AmbBot` azul.
`  - Cuenta sobre el BC lila #B1C0E4 del reverso: alb × (0,23; 0,24; 0,34) ≈ #59638C. Más el borde de terciopelo, eso da el #8090C0 de la captura.
`  - La mancha gris en diagonal: es el terminador de esa luz cruzando el canto curvo, más el borde de terciopelo (gris de luminancia) a ángulo rasante.
`- **La textura no es:**
`  - el reverso del BC es lila plano: 560 k px de #B1C0E4, sin degradé de AO;
`  - el N casi no tiene relieve ahí: inclinación mediana 0,006.
`  - El lila es de diseño: en `paleta_terrazas4_8_trasera.png` se ve la franja lila de abajo, clara por la luz de estudio.
`- **El plan B en reposo no puede ser:**
`  - con ArmadoT ≥ 1,1 el WPO del SK vale 0 exacto;
`  - si la cúpula quedara visible coincidiría con el SK, con la misma luz, y no se notaría.
`  - Igual se lee en el turno si la cúpula está oculta.
`- **Arreglo:** `V7.shadeV(..., lv)`: la luz se inclina hacia la vista con `normalize(lerp(Lmundo, V, lv))` y el hemisferio con `lerp(N.z, N·V, lv)`. `LuzVista` = 0,6 en la paleta y el domo.
`  - Cuenta: el reverso mirado de frente queda alb × (0,88; 0,90; 0,97) ≈ #A6B7E1, casi el BC.
`  - lv = 0 es idéntico a hoy.
`  - Si hiciera falta, lo mismo sirve para el mando y el sensor.
`- **Gatillo celeste:** #A8BFFD es el color de las teclas de pincel en `T_PaletteTerr4_BC` (el grupo de 134 k px), lineal (0,392; 0,521; 0,982). Con `base = lerp(BC, GatilloColor, MB·GatilloTinte)` el gatillo pasa a albedo celeste y el brillo al apretar se mantiene.
`
`### Reverso lila 21:15 · diff del BC de ART (sin editor)
`- `reverso_lila/T_PaletteTerr4_BC.png`, 2048², contra el aprobado:
`  - cambian **110.745 texels (2,64 %)** y **todos pasan a #B3C2E6**, el lila del canto del LEEME;
`  - antes eran blancos del cuerpo (luminancia mediana 227; #ECE9E4, #EBE8E4…) más su borde de antialias (el 5 % más oscuro, luminancia 130-167);
`  - nada del fondo negro cambia y nada cambia a otro color.
`- Que eso no se vea de frente ni de lado solo se puede asegurar con las UV de la malla. La comprobación visual es la hoja de ART en `comprobacion/` y, en el turno, una captura de frente y otra de abajo.
`- `reverso_importar.py` ya apunta a ese archivo.
`
`### Plataforma de escaneo 21:21 · M_ScanPlat_SC + M_ScanPlatAros_SC (sin editor)
`- **`M_ScanPlat_SC`**: unlit, opaco, dos caras, skeletal + morph.
`  - `ScanPlatPS`: la fórmula del LEEME entera. El sombreado de prueba (N·L con tinte #8A90A8) se reemplazó por `V7.shadeV` de la familia; `LuzVista` vale 0 porque la plataforma no va en la mano.
`  - La "sombra" de la línea fina = luminancia sombreada / albedo.
`  - `TwoSidedSign` < 0 → #070910 plano.
`  - aa = `fwidth` de d y de sd.
`  - Y para `dibujadas`: `PreSkinnedPosition` → `VertexInterpolator` (solo existe en el vertex shader).
`  - `ScanPlatVS` → WPO `(0, 0, −Hundido·máscara)` Local→World.
`- **Parámetros** (reposo del LEEME): `ManosDibujadas` 1, `LuzEncendida` 1, `Despierto` 0, `Barra` 0, `Hecho` 0, `Destello` 0, `Cinta` 0,12, `Linea` 0,25, `Hundido` 0, `BarraY` 0 (solo expuesto), `LuzVista` 0, `Exposure` 1.
`- **`M_ScanPlatAros_SC`**: aditivo, una cara, sin niebla. 4 aros (`Edad0..3`, `Fuerza0..3` en 0 = sin aros) y el mismo `Hundido` por WPO.
`- **Textura:** `T_ScanPlat_Manos` con sampler Grayscale, como pide el LEEME. Si MEC la importa como Masks, se cambia.
`
`### HUD3 22:48 · M_HUD3_SC + M_HUD3Lamina_SC (sin editor)
`- **`HUD3PS`**: la fórmula del LEEME literal, sin la familia mate. Ni MPC ni luz de escena.
`  - Color por pieza = UV1.y (constantes lineales del preset de Beltrán).
`  - Segmentos: k = floor(carga) y a = frac(carga); `lit` = smoothstep sobre Carga[k]·Mostrar; `on` = lerp(pastel, luz, 0,49)·1,07.
`  - Sombreado: o = lerp(1, AO^1,6, 0,9) × hemi × cara × llave (llave fija al HUD), con la espalda más calma. Tinte de sombra #8A90A8.
`  - Junta con aa = fwidth(jd). Cinta al pie de los segmentos.
`  - Cara de atrás: base × lerp(tinte, 1, 0,72).
`- **WPO**: `HUDBendVS` es el mismo nodo y el mismo código que en M_HUD2_SC (LocalPosition + PieceOffX + `MPC_HUD_SC.CurveR`). Su salida entra a `HUD3VS`, que devuelve Bend·`Curvar` + (0, 0, 0,07·smoothstep(Carga[k]·Mostrar)) solo en la pieza 8, y de ahí va a Local→World.
`- **Lámina**: translúcida, una cara, #F7F6F3, opacidad 0,32, el mismo `HUDBendVS` por `Curvar`.
`- **El contenedor suelto no se curva** (lo dice el LEEME). Como `CurveR` llega del MPC a todos, lleva la MI `MI_Contenedor3_SC` con `Curvar` = 0. Es el mismo cuerpo, no un M_Contenedor3_SC aparte.
`- **Parámetros**: `Carga0..4` (0), `Mostrar` (1, para que se vea en el editor; el BP lo baja a 0 al armar), `Curvar` (1), `PieceOffX` (CPD 0).
`
### Trampa nueva 23:06 · un SK no lee más de 4 juegos de UV
`- La GPU skin de Unreal admite UV0..UV3. Con UV4, el material del SK no compila: "Too many texture coordinate sets defined on GPUSkin vertex input. Max: 4". La SM sí admite 8.
`- En HUD3, la normal en reposo venía en UV3.y/UV4. Se reemplazó por VertexNormalWS → Transform World→Local, con \`NormY\` por el espejo de la Y.
`- Se borró el nodo UV4 que había quedado suelto.
`
`### Hall3 + Portal2 00:03 (sin editor)
- **`M_Hall3_SC`**: unlit, opaco, una cara. Emissive = (UV1.x, UV1.y, UV2.x): la misma lectura de los TexCoord 1 y 2 que M_HUD3_SC.
- **`M_Hall3Hoja_SC`**: translúcido, dos caras, el mismo color, opacidad 0,9 (parámetro).
- **`M_Hall3Haz_SC`**: aditivo, dos caras, color·0,30·|N·V|^1,6·(1 − 0,6f)·smoothstep(0; 0,08; f), con f = UV2.y. N = VertexNormalWS (unlit, sin normal de píxel).
- **`M_Portal2_SC`**: opaco, dos caras, SK.
  - Cuenco (UV2.y ≥ 0): lerp hacia blanco con saturate(`Brillo`·(0,45 + 0,55m)), `Brillo` 0,12.
  - Cara de atrás ×0,86.
  - Usa solo UV0..UV2: entra en el límite de 4 UV del SK.

### TK-49e 00:17 · por qué el Hall3 sale más blanco (medido)
- **Control positivo**: plano unlit de emisivo conocido y captura del editor.
  - Fuera del haz: 0,05 → 65 (lo ideal en sRGB es 63). El viewport muestra el emisivo tal cual, sin exposición ni tonemapper.
  - El mismo plano dentro del cilindro del haz: 0,05 → 111, 0,2 → 151 (ideal 124), 0,5 → 205 (ideal 188). Es una suba constante de unos +0,11 lineales por pared.
- **Causa**: `M_Hall3Haz_SC` es aditivo y de dos caras, con borde = |N·V|^1,6. Ese borde es máximo justo donde se mira de frente, en el centro del cilindro.
  - Desde el asiento, la vista al portal cruza las dos paredes, unos +0,2: blanquea y aplana todo lo de atrás.
  - En el lab el haz es un volumen integrado; el cilindro de dos caras lo duplica.
- Lo mismo se verá en VR Preview y en la Quest: el unlit aditivo es igual y con r.MobileHDR=False no hay tonemapper.
- **Arreglo propuesto** (en el material, sin tocar el ini):
  - haz de una cara, para que sume una sola pared;
  - perilla `HazFuerza` que reemplace el 0,30, con un valor de 0,10-0,15 a medir contra `v_sentado`.

### Hang2 00:24 · M_Hang2Piedra_SC + M_Hang2Boton_SC (sin editor)
- **No reusé el material de Alma Lab** (`M_AlmaLab_SC`): es la forma de Alma, una esfera entera con place/stretch, la voz y un BP que le manda una docena de vectores. Del botón no tiene ni la piel sostenida por la piedra, ni la abolladura del dedo, ni el canal en el nido.
  - Porté `shapeAt` y `fs_blob` de hang-lab, con las mismas piezas de Alma Lab: waves6, el diffuse Oren-Nayar envuelto, rampa, terminador, terciopelo y grano.
- **`Hang2BotonVS`**:
  - WPO con la normal por 2 vecinos (bucle [unroll] de 3 con tope constante, gotcha 399), suavizada hacia la esfera;
  - salidas extra Nrm y Dv → VertexInterpolators;
  - mapeo lab (x, y, z) → local (X, Z, Y);
  - w = UV2.y; el corte ya viene en la malla.
- **`Hang2BotonPS`**: fs_blob completo, incluido el canal bajo el nivel de la piedra (chanRest + env·chanGain). La luz es fija en el mundo (az −40, el 38, convertida a los ejes de Unreal).
- **Por botón (MI_Hang2Boton_i_SC)**: Geo (nivel, Hz/220, −, semilla), Shape/Shape2/Shape3/Va escalados por ks = 6/radio, Radio, ShapeAmp, CLight/CMid/CGlow.
- **Por toque, en Custom Primitive Data del componente del botón**: 0 Env, 1 Symp, 2 Press, 3-5 Hit xyz (unitario, ejes del LAB: y = eje del botón), 6-8 Rip0..2 (edad en s; −1 = sin anillo). El reloj es Time×ShapeSpeed: el speedBoost del lab no está.
- **Piedra**: CPD 0..8 = brote (saturate(3·p_i)); todo en 1 por defecto, o sea armado.

### Mind claro 00:31 (sin editor)
- **`M_MindClaro_SC`**: unlit, opaco, una cara.
  - `ClaroWPO` → WPO, con salidas extra NL (Float3) → `VI_NL` y PX (Float1) → `VI_PX`.
  - `ClaroPS` → Emissive, con 43 entradas.
  - WP del VS = WorldPosition "Exclude all shader offsets"; WP del PS = WorldPosition normal. Head = `ObjectPositionWS`, Cam = `CameraPositionWS`.
- **`M_MindClaroSky_SC`**: dos caras, `ClaroSkyPS`.
  - La esfera de unos 15.000 cm la pone el BP; sirve `/Engine/BasicShapes/Sphere` ×300.
  - Lleva los mismos parámetros de bruma y glow, con los mismos nombres, para que el BP escriba los dos MID.
- **El BP escribe cada cuadro** (§4):
  - `AdvanceCm` y `Ph` (vector f1, f2, f3, sway);
  - los efectivos con la actividad: `SwellAmt`, `PulseAmt`, `GlowAmt`, `HazeGlow` (color ×(1 + 0,3·ActGlow·ca)) y `FogDistCm`. `GlowAmt` y `HazeGlow` también en el cielo.
- Riesgo a mirar en el turno: `WP`, `Head` y `Cam` llegan al Custom como posiciones LWC. Si Unreal se queja, se manda el error tal cual.

### Ameba 00:45 (sin editor)
- **`M_AmebaSkeleton_SC`**: opaco, Custom AmebaSkeleton, con UV = TexCoord0, `Activity`, `ShapeClock` (40) y `RowFlip` (0).
- **`M_Ameba_SC`**: dos caras.
  - AmebaWPO lee `Tex` = Texture Object Parameter `Esqueleto` (el RT; tipo nuevo `texobj` en apply_v7_mat), con WP excluyendo offsets y Origin = ObjectPositionWS.
  - Salida extra NA → `VI_NA` → AmebaPS.
- **`M_AmebaMotes_SC`**: translúcido, dos caras.
  - CamR y CamU = Transform View→World de Constant3 (1, 0, 0) y (0, 1, 0).
  - Salida extra MC → `VI_MC`.
  - AmebaMotesPS (Float4) → ComponentMask RGB a Emissive y ComponentMask A a Opacity.
- **El RT**: el MCP no crea RT, así que `tk51_rt.py` duplica uno del proyecto y le fija 89×15, RGBA32f, Nearest, Clamp y sin mips.
- **dryrun_v7_mat.py** ahora entiende entradas Texture2D (globales `G_x`) y salidas Float1/2/4.

### TK-58 propuesta 10:36 · el claro que FLUYE (sin editor, sin aplicar)
- **Hoy:** el swell ya viaja con AdvanceCm, pero su amplitud es min(10 % del radio, 3 % de λ)·SwellAmt: unos pocos cm.
- **Cabeza común:** `Head` = ObjectPositionWS, el pivote de cada componente. Se reemplaza por un vector `HeadCm` (mundo) que el BP escribe una vez. Así la fase en x es la misma en las 7 capas.
- **WPO, término nuevo "flujo":**
  - u = kf·(x + adv·FlowSpeed), con kf = 2π/(λcapa·FlowSize); λcapa es el UV2.y horneado (Near 5,5 … Shell 16 m);
  - l = 0,8·kf·(0,8·y + 0,6·z): variación lateral, para que no sean anillos (anillos = rayas);
  - f = sin(u + 0,9·sin l)·(0,6 + 0,4·sin(1,3·l + 0,5·u));
  - desplazamiento = n · min(FlowAmtCm/100, 0,25·radio) · máscara · f · FlowMix;
  - la normal suma el gradiente analítico, igual que hace el swell.
  - Todas las capas viajan a la misma velocidad en el mundo, así que las cercanas pasan más rápido en pantalla: el paralaje sale solo.
- **Salida extra FL** (la cresta, −1..1): va con PX en un solo VertexInterpolator float2, así que no suma interpoladores.
- **PS:**
  - en las crestas, col = lerp(col, ColLit, FlowTone·saturate(FL)·w);
  - en los valles, col ×= 1 − 0,3·FlowTone·saturate(−FL);
  - es un moteado suave que viaja con los bultos, sin rayas;
  - las bandas siguen con AdvancePulseCm.
- **Perillas:** `FlowMix` (0 = hoy / 1), `FlowAmtCm` 30, `FlowSize` 0,8, `FlowSpeed` 1,0, `FlowTone` 0,25 y `HeadCm`.
- **Costo:** unos 4 sin y 20 operaciones por vértice (120 mil vértices), más 6 operaciones por píxel. Sin texturas.

### TK-58 después de la prueba de Beltrán (10:59, análisis sin editor)
- **Por qué se rompe:** el flujo va POR LA NORMAL y con datos POR VÉRTICE (radio, máscara), así que no es un campo continuo.
  - Una masa, el tallo que nace de ella y su gota están en mallas y capas distintas, con radio y máscara distintos.
  - Con 30 cm, cada pieza se mueve distinto y se abren grietas.
  - Además, 30 cm sobre λ ≈ 3,7-4,4 m es una pendiente de ~0,5 (el swell se quedaba en ≤ 3 % de λ): en los pliegues cóncavos las caras se cruzan.
- **Arreglo:** que el flujo sea un CAMPO VECTORIAL suave del espacio, evaluado en p0 e igual para todas las mallas.
  - Así todo lo que está en un punto se mueve igual: el tallo viaja con su masa, como ya hace el sway.
  - Sin normal, sin radio, sin máscara.
  - Con |∇D| < 0,3, o sea amplitud ≤ ~0,05·λ (unos 20 cm para λ 4 m), no hay pliegues.
  - Mientras tanto: FlowMix = 0.
- **Por qué no se lee como avance:** la silueta está quieta y el ojo la usa de ancla. Un bulto que viaja sobre una forma fija se lee como morph.
  - Sin mover geometría eso no se arregla en el claro actual, porque no es periódico: una traslación con vuelta se ve saltar en las masas cercanas.
- **La salida:** geometría PERIÓDICA (la opción de ART: tramos repetibles, Near incluido). El deslizamiento entero lo hace el material:
  - WPO.x = −fmod(AdvanceCm·k, L) en las capas que forman tramos;
  - el salto de vuelta es invisible porque la forma después de L es idéntica;
  - L tiene que ser mayor que lo que se ve antes de la niebla;
  - Far y Shell pueden quedar quietas o ir más lento (paralaje);
  - el cielo, la niebla y la ameba no se tocan;
  - costo casi cero y el BP no mueve mallas;
  - lo que se pierde es la forma de claro, que pasa a corredor.

### TK-60 11:02 · tramos que se deslizan + flujo corregido (sin editor)
- **Deslizamiento:** q0 = p0 + (−fmod(AdvanceCm·SlideK, SlideLCm)·SlideMix, 0, 0).
  - Swell, sway, tallos y flujo se evalúan en q0, que está referida al mundo.
  - Por eso son campos del mundo y el salto de la vuelta no se ve, siempre que la malla sea periódica en L.
  - La luz (Head/HeadCm) queda fija en el mundo, la iluminación del PS usa WP ya desplazada y las bandas usan q0.x.
  - SlideK va por componente en Custom Primitive Data 0 (1 por defecto); SlideLCm ≤ 1 = no desliza.
- **Flujo corregido:** D(q) = A·(0,35·sin(0,5u + l2), sin(u + 0,9·sin l1), cos(u + 0,9·sin l2)), con u = kf(x + adv·FlowSpeed) y A = min(FlowAmtCm, 5 % de FlowLambdaM).
  - Es el mismo campo para todas las mallas.
  - La normal sale de 2 vecinos tangentes, en un bucle [unroll] de 3 con índices constantes.
  - FL = D·n/A va al tono del PS.
  - FlowMix 0 por defecto; FlowSize se borra.

### TK-68 16:37 · plan del polvo de la galería Hall4 (sin editor)
- **Copias en ObraV7/VFX, sin tocar los originales del Hall:**
  - `NS_HallDust_SC` → `NS_GaleriaPolvo_SC`;
  - `M_HallDust_SC` → `M_GaleriaPolvo_SC`. Hay que copiarlo porque el original multiplica por `MPC_Hall_SC.HallLight`: en la galería las motas saldrían apagadas. La copia lleva el tinte #F8FBFF y `Opacidad` como parámetro, como se hizo con M_SpaceDust_SC.
- **Paso 1 en el turno ("leer"):** GetEmitterTopology, para ver los módulos reales (forma, cantidad, tamaño, vida). No se adivina.
- **Emisores (todo dentro de r 760, Z 0..500 en la sala; nada afuera):**

| Emisor | Volumen | Cantidad | Tamaño | Opacidad | Cerca de la cámara |
|---|---|---|---|---|---|
| Sala | r 760 cm, Z 0..500 | ~1.000 (el Hall3 tenía 2.200) | 0,6–1,4 cm | 0,75·sin² | — |
| Haz | r 180 cm, Z 0..760 | ~350 | 0,6–1,4 cm | ×3 | — |
| Polvo fino (nuevo, copia de Sala) | r 320 cm alrededor del asiento, Z 60..300 | ~1.200 | 0,2–0,45 cm | ×0,35 | más tenue, sin agrandarse |

  Movimiento igual que el Hall3 (sube ~1,2 cm/s, vaivén ±18 cm, giro lentísimo); el polvo fino va un poco más lento.
- **Total:** ~2.550 sprites chicos (antes 3.100), aditivos, sin velos.
  - Overdraw despreciable: el sprite más grande ocupa unos pocos píxeles a 1 m.
  - Costo esperado: < 0,3 ms en GPU y CPU. Hay que medirlo en la Quest.
- **Perillas, como User Parameters del sistema:** `User.Densidad` (0..1, multiplica las tres cantidades) y `User.Opacidad` (0..1). El BP los escribe con SetFloatParameter.
- **Colocación:** un componente Niagara en `BP_GaleriaHall4_SC`, en el centro de la sala (MEC). El polvo fino necesita el offset del asiento: lo paso en cm locales.

## Decisiones tomadas
`- Modelo de los objetos = el mate de Alma Lab (Oren-Nayar con wrap, sombra levantada, borde de terciopelo interpolado) sobre el albedo de cada paquete + rodilla suave + dither. Perillas de la familia en **un** MPC (`MPC_V7Mate_SC`): se ajusta el aspecto de todos los objetos en un solo lugar.
`- HUD2 opaco con depth test (el LEEME: "2 opacos + 1 translúcido"). Consecuencia: la mano puede tapar el HUD (hoy el HUD es translúcido sin depth test). Ver DECISIONES.
`- Haz de Hall2: se reusa `BP_LightShaft_SC`; `SM_Hall2_Haz_SC` no se usa.
`- Ondas del sensor con anti-alias (ancho mínimo por `fwidth`, misma energía).
`
`- 04:10 · Director: D29 **aceptada** (protoameba mate opaca con el shader de Alma, pedido textual de Beltrán). D28 queda **por defecto** (HUD2 opaco con depth test).
`
`## Trampas nuevas
`- `set_properties` de `Tags` que cambia tamaño y contenido a la vez falla (*ArrayRemove … ambiguous*): primero `[]`, después el arreglo. `bActorEnableCollision`/`CollisionProfileName` no se escriben por `set_properties`. Pedir una propiedad no legible (`ActorLabel`) hace fallar la lectura entera y la herramienta devuelve el error en vez del resultado del script.
`- El nodo `Parent: ConstructionScript` que trae una hija recién creada es el que **ejecuta** el CS del padre (el UCS es una función sobrescrita, no se encadena sola). El orden respecto de lo propio importa: si el padre arma un MID y le pone parámetros, un `SetMaterial` de la hija va **antes** del Parent; si el CS del padre está vacío, da igual.
`- En el sandbox de `execute_tool_script`, lo que devuelve el MCP son `_StrictDict`: `.get(k, default)` levanta TypeError (sin `default` anda). Pasar por `json.loads(json.dumps(v))` o usar `k in d`. `get_property_input` devuelve `{output_name, expression:{refPath}, input_name}`.
`- En UE 5.8 **no existe `MaterialExpressionCustomPrimitiveData`**: el Custom Primitive Data se lee con un `ScalarParameter` con `bUseCustomPrimitiveData` = true y `PrimitiveDataIndex`. `PreSkinnedLocalPosition` se llama `MaterialExpressionPreSkinnedPosition`. Un `expression_class` inválido vuelve como error de la herramienta ENTERA (no lo atrapa el `try` del script) y se pierde el resultado; sin `Undo` en el log. Antes de un turno: validar las clases con `list_expression_classes`.
`- `AssetTools.read_file` no lee archivos de más de 80 KB: un plan con mucho HLSL repetido se parte (contenedor / hud2) y se escribe compacto.
`- Los scripts `apply_*` de la skill reconocen el Custom con `'Custom' in cls`: eso también agarra `MaterialExpressionCustomPrimitiveData` y el nodo auxiliar se vuelve a crear en cada vuelta (no idempotente). En `apply_v7_mat.py` va `cls.split('_')[0] == 'MaterialExpressionCustom'`. Lo encontró el simulador en seco.
`- `dxc` del Windows SDK (`C:/Program Files (x86)/Windows Kits/10/bin/<ver>/x64/dxc.exe`) compila los Custom fuera del editor si se envuelven como los envuelve Unreal (`dryrun_v7_mat.py`): atrapa sintaxis, nombres y truncaciones de vector antes del turno.
`
`## Registro
`- 18:44 · Revisión pedida por el director (paleta "no se arma de a poco"). `M_PaletteTerr4_SC` **ya tiene** la lógica del LEEME: `aparece = saturate((ArmadoT − M.r·1,5)/0,08)`, `base = lerp(#EEEBE6, BC, aparece)` y la normal mezclada con `aparece` (en mundo: vértice → mapa). El parámetro se llama `ArmadoT`, con default 1,5 (`src/mat/hlsl/PaletteTerr4PS.hlsl`, `plan_paleta.json`; construido en TK-04 sin errores). No hay cambio que hacer en el material. Si se ve armada desde el principio, es porque `ArmadoT` no le llega al componente que se ve: o va al SK y se están viendo las piezas estáticas, o se escribe en otro MID. Con 1,5 por defecto todo aparece. Los demás LEEME: sensor y mando ocultan solo la **luz** con `ArmadoT` (lo tienen); contenedor, HUD2 y panel arman por morphs/geometría, sin `ArmadoT` ni texturas; la membrana del portal usa `ArmadoT` (la tiene).
`- 18:23 · ANI sospecha que `T_PaletteTerr4_M` está en sRGB. Preparado `src/mat/tex_paleta_m.py` (leer / corregir: `SRGB` false y `TC_Default`, que conserva el alfa; Masks no, porque el canal del tamaño va en el alfa). Lo más probable es que ya sea lineal: el material la muestrea como LinearColor y compiló sin el error de tipo de sampler. Se confirma leyendo en el turno de 3 min; si se cambia: recompile de `M_PaletteTerr4_SC` (por el tipo de sampler) y guardar la textura.
`- 14:56 · turno corto: `M_JourneyCardInk_SC` creado y guardado (sin errores); SamplerType de `Card` confirmado (Color). Editor devuelto en `L_SoulCharger_V7`, sin PIE.
`- 14:53 · D36 clara: la MI de lámina oscura se retira del plan. Nuevo `M_JourneyCardInk_SC` (plan `results`, `JourneyInkPS.hlsl`), prueba en seco con dxc OK; traspaso a MEC.
`- 14:05 · MI de lámina oscura para resultados (D36): `MI_PanelInstrLaminaResultados_SC` en el plan del panel, prueba en seco OK; traspaso a MEC.
`- 13:55 · TK-28 hecho y devuelto: hija `BP_ProtoSoulV7_SC` (SetMaterial antes del Parent), 5 almas nuevas en `V7_Hall` con sus valores, 5 viejas ocultas; las 3 condiciones de REV cumplidas; `V7_Hall` guardado (66→71).
`- 12:58 · Crash de Unreal a las 12:53 (script ajeno con PIE adentro). Regla nueva: scripts < 60 s, sin PIE ni esperas. En TK-28 el PIE va con `StartPIE`/`StopPIE` directos y `MODE=pie` solo lee. `BP_ProtoSoul_SC` volvió a HEAD: no me afecta (nunca lo guardé; mis assets están en `ObraV7/`).
`- 12:51 · REV aprobó TK-28/M11 con condiciones: MID en las 5, guardar solo si las 5 dan V7, `picker.Souls` = 5 V7 en PIE. `MODE=pie` + control negativo en la prueba en seco (TODO OK); ticket actualizado.
`- 12:50 · TK-28: las 5 almas viejas no se quitan; se ocultan (V7Off, bHidden, sin colisión, sin soul_pick/soul_idx): `MODE=ocultar` + prueba en seco TODO OK; conteo de actores +5.
`- 12:48 · TK-28 preparado: hija `BP_ProtoSoulV7_SC` (SetMaterial antes del Parent, M11) + reemplazo de las 5 almas; script y prueba en seco OK; a REV.
`- 12:32 · TK-15 parte B hecha y devuelta: 3 hijas con Parent CS → SetMaterial; material V7 efectivo en PIE; los 3 padres quedan sucios por la creación (NO guardar).
`- 12:58 · REV aprobó M10 con condiciones: Parent: ConstructionScript antes del SetMaterial (CS del padre vacío), material efectivo en PIE después de la recreación, confirmar que BP_ChargeSoul_SC no tiene SetMaterial. Incorporadas al ticket.
`- 12:45 · parte B de TK-15 preparada: 3 hijas con CS de un nodo (M10), DSL listos, guion de 20 min; a REV por el cambio de vía; traspaso a MEC (childActorClass y pez).
`- 11:24 · TK-15 hecho y devuelto: protoameba V7 (2 maestros + 9 MI) guardada, P-b cerrado, gotas y ameba capturadas; juntas a distancia sin concluir (visor).
`- 11:20 · TK-15 listo para arrancar: `dryrun_proto.py` TODO OK (2 vueltas, original intacto, WPO intacto, MI copiadas), guion de 8 pasos y lista de guardado en el ticket. No toco el MCP hasta que llegue la concesión.
`- 11:05 · TK-15 devuelto sin usar: el turno se concedió a las 06:36 y el aviso no me llegó. Nada en el editor. Pido turno de nuevo, antes de MEC TK-17a.
`- 06:40 · REV aprobó TK-15 con notas; R15-a (`bStartAsleep` false en las amebas de prueba) y la lectura del material efectivo en la parte B, incorporadas al ticket; el pez pasa a MEC (R15-b).
`- 06:30 · ticket TK-15 (V7-206 + juntas + gotas) a REV; orden acordado con MEC (parte A antes de V7-204); traspaso a INT (almas del Hall, estrellas).
`- 04:30 · TK-04 hecho y devuelto: 81 assets guardados, 0 errores de compilación, captura de los 5 objetos.
`- 05:00 · traspaso de INT confirmado (M9): todo Hall2 × `HallLight`; la ola con `T0a`/`T0b`, sin `OlaGap`. Dryrun TODO OK.
`- 04:50 · confirmada la #13 de MEC (M8); M7 queda solo para la ameba del contenedor y del pez. Las rutas para V7-201..204 ya estaban en Traspasos (la tabla "RUTAS FINALES").
`- 04:40 · REV P-c: acuerdo propuesto a MEC (M7, por clase). P-d: las MI de las amebas del HUD pasan al padre opaco. M-a: el dryrun comprueba el máximo de 2 MPC por material (todos ≤ 2).
`- 04:25 · panel (`ZonaPS` dos caras + `LaminaTextoPS`) y portal (`ZonaPS` + membrana opaca `MembranaPS`/`MembranaVS`) en el plan; dryrun TODO OK con 23 Custom. TK-04 confirmado mío (ANI pasa a TK-06).
`- 04:10 · ticket renombrado a `turnos/TK-04-MAT-materiales.md` (choque de número con QA); la línea de 04:00 que dice TK-03 es el mismo ticket.
`- 04:00 · `dryrun_v7_mat.py` TODO OK · protoameba (`ProtoMattePS.hlsl`, `proto_v7_mat.py`, plan `proto`) · ticket TK-03 · DECISIONES M1-M4 · dudas D28, D29.
`- 03:40 · HLSL (`src/mat/hlsl/`), `plan_v7_mat.py`, `apply_v7_mat.py`, `nombres_uasset.py` escritos; planes generados.
