# Cuaderno de ART · V7

> La primera sección se **reescribe**; las demás solo crecen.

## Dónde quedé (16:51)
- **TK-69 hecho**: Hall4 Sala (60.522) y Entrada (18.242) reimportadas encima; FP ON, RT OFF; MD5 = FBX 16:47. Test_V7Objetos quedó sucio (no guardado).
- Nada pendiente. Turno devuelto.

## Plan V7-007 (tope 90 min: 02:47 → 04:17; versión exportable a las 03:47)
1. Bocetos (3) con un solo generador paramétrico, headless, fondo neutro oscuro, solo el objeto.
2. Elegir con el criterio de la familia y modelar uno.
3. Paquete `ParaImportar/Portal/`: SK con piezas rígidas + huesos + 2 tomas (armado 1,5 s, desarmado 1,2 s), estático, membrana aparte, `piezas.json`, `LEEME.md`.
4. `preview/`: el FBX reimportado en un Blender limpio, con material que imita el de Unreal.
5. Tracker `blender-3d/assets/portal-v7.md` + fila en `_INDEX.md`.

Criterios de partida: familia "piedra en capas" (cara #F4F2EE / junta #4A4744 / espalda #B9CBE6), mate, nada figurativo · ≤ 10.000 tris · 1 opaco + 1 membrana unlit · sin texturas (como el contenedor v2: el color sale de un canal UV) · el armado no puede leerse como un estiramiento de escala del objeto entero.

## Hallazgos
- (12:15) Datos por vértice con LOD distinto por copia: el blur en saltos de arista hornea sombras distintas en la copia fina y la gruesa, y al saltar el fmod la sombra cambia de golpe (83/255). Difusión en METROS (alfa por vértice = 0,5·(h/le)²) lo deja en siluetas de 1 px.
- 23:48 · **Importador genérico listo** (galería en el Hall). Se prepara sin editor con `python VR_Test/Saved/ClaudeScripts/ObraV7/src/art/preparar_paquete.py <Nombre>`:
  1. Mide las unidades. Si algo viene en metros, reexporta TODO en cm desde una copia del `.blend` a `ObraV7/import_cm/<Nombre>/` y lo compara con el original (caja, UV, normales, formas, tomas).
  2. Inventario de cada FBX en un Blender limpio.
  3. Genera `ObraV7/src/art/imp_<Nombre>/NN_*.py` (un `execute_tool_script` por asset, idempotente) + `NN_final.py` + `ORDEN.txt`.
  - Plantilla común: `imp_plantilla.py`.
  - SK: morphs ✓ (umbral 0,0001), Import Normals and Tangents, tomas ✓, sin physics.
  - SM: sin lightmap UV, sin colisión (`bAutoGenerateCollision` ✗ + `remove_collisions`), combine si el FBX trae una sola malla.
  - Texturas: sRGB salvo `_N` (Normalmap), `_M` y máscaras.
  - Los valores por defecto del FBX se restauran siempre.
  - El final renombra las tomas (`..._Rig_A_X_SC` → `A_X_SC`) y las piezas (`_Piezas_SC_`), mide todo a `ObraV7/out/imp_<Nombre>_ue.json` y guarda con rutas.
  - Full Precision UVs: no (es de QA).
  - Probado en seco con Hall2 (en cm: 16 scripts) y HUD3 (en metros → cm: 5 scripts, cajas iguales). Nada se importó.
- 23:48 · **Receta de Hall2** (para el hall nuevo):
  - Todo Static Mesh, unlit, opaco (salvo vidrio y haz). Sin luces: la luz va **horneada en texturas `T_*_Luz`**, con el look del render (AgX + exposición, guardadas con `save_render`). `r.MobileHDR=False`, así que se ve el emisivo tal cual.
  - UV paramétricas, sin costuras. Bóveda: u = ángulo con Wrap; las texturas van sRGB ✓, con mips.
  - Origen = centro del piso; la entrada hacia +Y (la cápsula entre Y 812 y 870 cm).
  - Materiales en V7 (MAT):
    - `M_Hall2_Luz_SC`: Emissive = LuzTex × `MPC_Hall_SC.HallLight`;
    - `M_Hall2_Color_SC`: colores planos;
    - `M_Hall2_LineaLuz_SC`: la ola, con `T0a`/`T0b`;
    - vidrio: hija de `M_Hall_Glass_SC`;
    - `SM_Hall2_Haz_SC` no se usa (el haz es `BP_LightShaft_SC`).
  - Import: Lightmap UVs ✗, Import Normals. Hall2 salió en cm porque `export_hall2.py` usaba `FBX_SCALE_NONE`.
- 21:00 · Reverso de la paleta (`ObraV7/blender/cm/paleta_reverso/hoja_reverso.png`): con luz pareja desde abajo, el alto aprobado y el bajo de Quest tienen la suela lila con un SECTOR de atrás, de borde blando y ondulado, del color del cuerpo (blanco, en el BC). En el aprobado ese sector se ve oscuro porque Cycles lo sombrea (queda tapado bajo la cuña); en UE, que es unlit y no tiene oclusión, sale blanco. No es una pieza que asome ni el orden de capas: los dos son cerrados (0 aristas abiertas). Arreglo: oscurecerlo o pintarlo de lila (en el material o en un BC rehorneado en `import_cm`).
- 20:45 · Reverso de la paleta: el BC se horneó como DIFFUSE solo COLOR (sin AO ni sombra) y el N solo trae normales en espacio tangente.
  - Abajo (842 cm², normal Z < −0,5): BC medio 183/196/227 = la capa baja celeste-lila (#B3C2E6) por diseño. N casi plano (desvío medio 3,3/255).
  - Canto (250 cm²): N fuerte (desvío medio 26,6; el 22 % del área > 40) → sensible a la base de tangentes en UE.
  - En Blender el reverso se ve oscuro porque la luz viene de arriba. En UE el sombreado falso lo ilumina según L.
- 19:35 · Paleta: el FBX tiene el mismo orden y número de vértices que el `.blend` (9.921 / 19.798 triángulos; ya es de triángulos) y cada `plano_*` mueve los mismos índices con el mismo delta (0,0000 mm). Diagnóstico para UE: `import_cm/PaletaDibujo/variantes/diag/` (forma `prueba_30cm`, +30 cm en los 7.002 vértices del plato). Plan B (B1 cúpulas por cuadro · B2 una cúpula con WPO): `ObraV7/blender/cm/paleta_t01/PLAN.md`.
- 19:35 · Paleta a t = 0,1 s, con la cámara del video y un material gris (`ObraV7/blender/cm/paleta_t01/hoja_paleta_t01.png`, `paleta_t01.json`):
  - (a) la geometría a t = 0,1 s es un domo LISO: los 14 pesos están en 1 y quitan hasta 3,2 cm (3,7 cm a tamaño final);
  - (b) con las formas en 0 se ve el relieve entero;
  - (c) la geometría de (a) con las NORMALES de (b) reproduce la captura de UE: silueta lisa y surcos marcados.
  - → En UE el morph mueve las posiciones pero no las normales. El sombreado falso usa la normal de la base con terrazas. Arreglo: que UE calcule las normales de los morphs (importar con Compute Normals) o probar la variante glTF, que exporta normales de morph (`export_morph_normal`).
- 19:00 · Máscara de la paleta (`T_PaletteTerr4_M`), medida por cara, por área y por hueso sobre el FBX:
  - **Plato** (`root`): R = 0 en el 75 % del área (cuerpo 31,6 · canto lila 38,3 · capa media 4,6 · hendidura 0,6). R > 0 en el 25 %: terrazas, canal, encastres y luz, con R·1,5 entre 0,12 y 1,01 s (mediana 0,5 s).
  - **Teclas y perilla**: R = 0 en el 100 % (horneadas en negro a propósito: nacen por escala de hueso ≈ 0 hasta su caída, de 0,60 a 1,32 s).
  - El video aprobado usa el atributo de vértice `Reveal` (s) + el nodo `TIME`, con la misma fórmula; la M horneada es `max(Reveal, etiquetas)/1,5`. En el video, a 0,1-0,3 s, el plato se ve blanco liso: el canto lila es la capa de abajo y no se ve desde arriba.
  - Conclusión: la máscara es fiel al aprobado; no hace falta rehornear. Si en Unreal se ven teclas lila u oscuras antes de 0,6 s, es la escala de sus huesos (ANI/importación), no R. `ObraV7/blender/cm/paleta_aprobada_armado_t01-t15.jpg`.
- 18:45 · Paleta (pregunta del director): `SK_PaletteTerr4_SC.fbx`, tanto el original como el de `import_cm`, trae las 14 `plano_*`. Desplazamiento máximo: terrC 0,35 cm · terrB 0,65 · borr 0,40 · canal y enc0-8 0,36 · rampa 3,40 (6.662 vértices). La BASE es el plato terminado; `plano_*` = 1 lo aplana. En la toma de armado los pesos valen 1 hasta el cuadro 19 (0,3 s) y 0 en el cuadro 61. El armado aprobado de Blender (`gen_palette_terrazas4.run_anim`) mueve vértices y apaga el color y el relieve con el nodo `TIME`; no usa modificadores ni otros huesos (solo `root`, que escala 0,25 → 1). Las terrazas que se ven en Unreal a 0,1-0,3 s vienen de la textura BC + N horneadas: el material tiene que ocultarlas con `ArmadoT` (LEEME §Material: `aparece`, `normal = lerp((0,0,1), N, aparece)`).
- 03:06 · Panel: con materiales de una cara la lámina sale GRIS (no se dibuja la espalda, que mira hacia atrás). El blanco aprobado depende de ver la cara de atrás de la losa. `ParaImportar/PanelInstr/preview/foto_usuario_una_cara.png` vs `foto_usuario.png`.
- 03:06 · Panel con malla baja: manchas "( • • )" en la ventana entre 0,45 y 0,65 s (la espalda a 0,5 mm cruzaba por delante). Con 4 mm hacia atrás mientras `sd` < 1, el armado queda limpio. `preview/hoja_armado_desarmado.jpg`; la secuencia coincide con la aprobada (`PanelInstr/renders/v1_anim.png`).
- 03:06 · UV0 de la lámina: con la textura de prueba, el texto se lee derecho y la esquina (0,0) de la imagen queda arriba a la izquierda (`preview/foto_uv0_texto.png`).
- 02:50 · Bocetos A (aro), B (terrazas), C (guijarro): de frente, con 15 cm de hondura, los tres se leen como ojo de buey; la espalda y la junta no se ven. Lo que da la familia de frente es el ESCALÓN (B) con la espalda celeste asomando. `ObraV7/blender/portal/renders/bocetos/hoja_bocetos.jpg`.
- 02:53 · B1/B2 con 26 cm de hondura: se leen las terrazas; B2 (espalda asimétrica, engorda abajo a la derecha) no parece ojo de buey. `renders/bocetos2/hoja.jpg`.
- 02:58 · Paquete v1: en el armado se veían ARCOS NEGROS grandes (caras ocultas en zona junta). Arreglo: las caras ocultas van celestes; la junta queda en franjas de 1 cm donde se ve armada. Armado limpio en `preview/hoja_armado_desarmado.jpg`.
- 03:00 · Membrana: normales hacia −Y de Blender (hacia el usuario) verificadas en `Portal_Quest.blend` (400 caras, ny = −1).

## Decisiones tomadas
- (V7-008) Panel = misma fuente aprobada, ejecutada con muestreo bajo (parches de `linspace`, sin copiar funciones). Armado por morphs como el contenedor v2. Two Sided en el cuerpo. Espalda 4 mm atrás solo durante el armado. Ver A2.
- Portal = variante B2 "terrazas" (ver DECISIONES). Piezas rígidas con huesos (como el sensor), no morphs: más simple de importar y de verificar; el "sin estirar" se cumple porque el aro nunca escala entero y cada pieza toma su tamaño cerca del centro.
- Sin texturas: zona por cara en UV2.x (el contenedor v2 ya probó el criterio).
- Recomiendo membrana opaca (WPO o Masked) por la regla de una sola translúcida grande; la decisión es de MAT.

## Traspasos
- **MAT + ANI · paleta plan B v2 (20:10)**: la cúpula cubre de 0 a 1,1 s (relieve completo a 1,067 s), con canales UV y fórmula nuevos (las 14 formas: todas mueven solo en Z; encastres en un canal con su `tEnc`). Exacta: 0,0000 cm en 22 cuadros, leída como UE. Empalme a 1,1 s con el SK en reposo. Las teclas salen del SK visible desde 0; su plato (`PieceId` 0) se colapsa por WPO mientras `ArmadoT` < 1,1. `ObraV7/import_cm/PaletaDibujo/planB/LEEME.md` (la v1 quedó en `planB/v1_0a05/`).
- **MAT + ANI · paleta plan B2 (19:50)**: `ObraV7/import_cm/PaletaDibujo/planB/` (SM `SM_PaletteTerr4_Cupula_SC.fbx` en cm + LEEME con la fórmula WPO y el empalme). La pose es exacta respecto del SK (0,0000 cm a 0,1/0,3/0,5 s, leída como la lee UE). Las UV vienen listas para UE (ejes de UE y V ya invertida). Import con Full Precision UVs y Bounds +5 cm en Z. Empalme: SM si 0 < ArmadoT < 0,5; SK si ≥ 0,5; el SK reproduce su toma desde 0 aunque esté oculto.
- **MEC · panel, morphs que faltan (04:08)**: `armado_19..21` (1,25 / 1,36 / 1,48 s) tienen desplazamiento **0,0000 cm** en `import_cm/PanelInstr/SK_PanelInstr_SC.fbx`, medido sobre los 5.506 vértices; `armado_18` (1,15 s) mueve 0,198 cm. La forma aprobada llega al reposo en t = 1,2 s (la curva `k` se satura ahí). Unreal los descarta y no se pierde nada: entre 1,15 y 1,25 s la toma lleva `armado_18` de 1 a 0 y termina en el reposo exacto. No hace falta reexportar.
- **MAT · V7-109/V7-206 (panel)**: `M_PanelInstr_SC` opaco **Two Sided**, color por UV2.x (0 marco · 1 junta · 3 losa). `M_PanelInstrLamina_SC` translúcido #F7F6F3 × 0,92, opacidad 0,62. El texto va como textura en UV0 (1,9:1) y conviene mostrarlo recién después del armado. No usa `ArmadoT`.
- **NAR/MAT · textos del panel**: la ventana mide 131 × 69 cm a lo largo de la curva. Una textura de 2048 × 1078 llena la ventana; tinta #4A4744.
- **ANI · V7-302**: el panel dura 1,6 s (aprobado así); si la Partitura dice 1,5, Play Rate 1,067. Sin `ArmadoT`.
- **INT/MEC · V7-301**: origen = centro de la ventana; +Y local hacia el usuario; el ojo a 150 cm en +Y y 2 cm arriba.
- **MEC + MAT · V7-109**: el portal se importa siguiendo `ParaImportar/Portal/LEEME.md` (§Importar, §Materiales). Controles: 7 huesos, 8.008 tris, caja 224,9 × 26,8 × 224,2 cm con el armado en su último cuadro.
- **ANI · V7-011/V7-302**: `ArmadoT` va a los DOS slots del SK (la membrana se abre con él). Tomas `A_Portal_Armado_SC` 1,5 s / `A_Portal_Desarmado_SC` 1,2 s.
- **INT · V7-207 (V7Portal)**: origen = centro de la abertura (Ø 164 cm); la cara mira a +Y de Unreal y está 16,8 cm delante del origen; la membrana, 2 cm delante. Sin colisión. Posible perilla `MembranaBrillo` para que la luz suba al acercarse.

## Trampas nuevas
- (13:45) `StaticMeshTools.import_file` sobre un asset existente falla ("already exists") y el MCP no tiene reimportar. Reimportar encima = botón **Reimport Mesh** del editor de malla por SlateInspector (sin diálogo; conserva ruta y Build Settings). Después el nivel abierto puede quedar marcado sucio: no guardarlo.
- Una malla cuyo UV0 son DATOS (texeles enteros por vértice), importada con Import Normals: UE calcula las tangentes desde UV0 y parte casi cada vértice (AmebaQ: 27.544 → 63.983). Para mallas de datos: Recompute Tangents apagado en las Build Settings (probado por QA en TK-53b: vuelve al conteo del FBX).
- Blender headless: el PRIMER `export_scene.fbx(use_selection=True)` después de crear objetos por datos salió VACÍO (4 KB, reimporta 0 objetos) porque la selección no estaba registrada. Arreglo: `view_layer.update()` + `hide_set(False)` + `select_set` justo antes. Siempre reimportar y contar objetos.
- Cámara de un render de objeto chico (cm): `clip_start` por defecto 0,1 m lo recorta todo → render vacío.
- 🔴 **FBX en metros**: `quest_export.export_fbx` usa `apply_scale_options='FBX_SCALE_UNITS'` → UnitScaleFactor 100. El import por MCP no convierte: todo entra 100 veces más chico (MEC, ola 1). Para Unreal por MCP: escena en cm (unit scale 0,01) + datos ×100 + `FBX_SCALE_NONE` (`ObraV7/blender/cm/reexport_cm.py`). Hall2 salía bien porque usaba `FBX_SCALE_NONE`. **Corregir `quest_export.export_fbx` antes del próximo paquete** (lo decide quien tenga el tracker; hoy no lo toqué).
- "All Actions" del exportador FBX exporta toda acción cuyos canales encajen con los huesos, incluidas las COPIAS de una acción: para sacar las ajenas hay que borrarlas en una corrida propia, no copiarlas y reponerlas. El `SK_HUD2_SC.fbx` original traía las tomas del contenedor por esto.
- Blender 5.2: `Action.fcurves` no existe; las curvas están en `action.layers[].strips[].channelbags[].fcurves`.
- Un panel translúcido que en Cycles se ve blanco porque detrás hay una cara que mira hacia atrás: en Unreal, de una cara, esa cara no existe. Probar siempre con culling de caras traseras (Geometry > Backfacing → transparente).
- Bajar el muestreo de dos superficies casi coplanares y curvadas (0,5 mm) hace que la cuerda de la de atrás cruce a la de adelante. Separarlas mientras están juntas, o mantener el mismo muestreo en las dos.
- Blender headless `--factory-startup`: tras borrar los objetos por defecto, `view_layer.objects` trae `None` hasta `bpy.context.view_layer.update()` (rompe `quest_export.select_only`).
- `bound_box` de una malla con esqueleto recién importada del FBX mide la pose del cuadro actual: medir la malla evaluada en el último cuadro del armado.

## Registro
- TK-56 cancelado (Beltrán: el avance lo dan las partículas y la animación amebosa; las masas no se mueven). Sin generar. Propuesta archivada en `claro_repetible/`. ART libre.
- 10:31 · TK-56: antes de generar, medí que Near fija ocupa el anillo ρ 2,5-9,7 m (360°) en x −0,3…10,5 y baja hasta z −5,28 → lo que avanza en X la atravesaría. Pedí decisión (3 opciones en `claro_repetible/PROPUESTA.md`).
- 10:35 · TK-56: propuesta del claro repetible en `VR_Test/Saved/ClaudeScripts/ObraV7/src/art/claro_repetible/PROPUESTA.md` (segmento de 30 m con Floor + Mid + Drops, 3 copias de actor, suelo con campo periódico, pivote de masa en UV5, ≤ 28k tris por segmento). Espera el sí; Near fijo o repetible lo decide Beltrán.
- 03:20 · TK-53a cerrado: QA apagó Recompute Tangents y AmebaQ / Lite volvieron a 27.544 / 8.136 vértices. No hace falta reexportar.
- 03:14 · TK-53a: ameba Quest importada (3 SM + 2 EXR RGBA32F) en ObraV7/Modelos/MindClaro. ⚠ UE parte vértices (tangentes calculadas desde UV0 de texeles). Acta: `turnos/TK-53a-ART-amebaquest.md`.
- 02:07 · TK-51a: MindClaro importado (9 SM en cm, medidas = LEEME). Acta: `turnos/TK-51a-ART-mindclaro.md`.
- 00:44 · TK-51a tanda 2 (ameba) preparada sin editor. Los 2 FBX de `MindClaro/Ameba` también venían en METROS → pasados a cm en `ObraV7/import_cm/MindClaro/Ameba/`. Ameba Ø 60 cm (= LEEME §9), 3 UV; partículas 4 UV (UV3 = esquina); UV idénticos, normales ≤ 0,04°. Scripts: `ObraV7/src/art/imp_MindClaro_Ameba/` (bounds ±50 cm en el asset por los brazos de ±75 cm; el LEEME pide Bounds Scale 3 en el componente). El claro pasó a `imp_MindClaro_Claro/` (los dos van a `/Game/SoulCharger/ObraV7/Modelos/MindClaro/`).
- 00:36 · TK-50a: Hang2 importado en ObraV7/Modelos/Hang2 (14 assets, medidas OK). Acta: `turnos/TK-50a-ART-hang2.md`.
- 00:33 · TK-51a preparado sin editor. Los 7 FBX de `MindClaro/Claro` venían en METROS (UnitScaleFactor 100) y sin .blend: los pasé a cm con `ObraV7/blender/cm/fbx_a_cm.py` (import/export en un Blender limpio) en `ObraV7/import_cm/MindClaro/Claro/`. Comparados con el original: cajas = las del LEEME (Near 1077 × 1761 × 1339 …), 5 UV iguales (diferencia 0), normales ≤ 0,18°. Scripts: `ObraV7/src/art/imp_MindClaro/` (7 SM + final), con Import Normals, sin lightmap UV, sin colisión y bounds ±30 cm en el asset (oleaje). `preparar_paquete.py` ahora acepta `--sub` y paquetes sin .blend (solo estáticos).
- 00:22 · TK-50a preparado sin editor: `ObraV7/src/art/imp_Hang2/` (12 scripts: SK, 9 botones, piedra SM, final). Control en Blender: piedra 52,4 × 52,4 × 13,91 cm (base en Z 0) · SK con 12 huesos, tomas de 91 y 73 cuadros (1,5 / 1,2 s) · cada botón es un casquete centrado en XY y el ajuste de esfera da su centro en (0, 0, 0,04-0,07) cm, o sea en el origen (radios 14,1 → 8,6 cm). Espera el turno.
- 00:07 · TK-49a: Hall3 (7 SM) y Portal2 actualizado (SK + 2 tomas + SM) importados en ObraV7/Modelos/{Hall3,Portal2}. Medidas OK. Acta: `turnos/TK-49a-ART-hall3-portal2.md`.
- 22:51 · TK-48a (turno de Unreal): HUD3 en cm (`import_cm/HUD3`) e importado en `ObraV7/Modelos/HUD3`: 10 assets guardados, tomas renombradas, sin colisión, valores por defecto del FBX restaurados. 30 morphs (10 con delta 0). Contenedor descentrado +15 cm en Y (viene del paquete). Acta: `turnos/TK-48a-ART-hud3.md`.
- 21:21 · Plataforma de escaneo en cm: `ObraV7/import_cm/PlataformaEscaneo/` (SK con 37 morphs y 2 tomas, SM, SM aros, la textura). Comprobado reimportado: caja armada 58 × 34,07 × 6,2 cm, UV iguales (diferencia 0), normales ≤ 0,04°, tomas iguales; posiciones 0,0001 mm en 9 poses. Originales intactos (md5).
- 21:15 · Reverso todo lila: `ObraV7/import_cm/PaletaDibujo/reverso_lila/T_PaletteTerr4_BC.png` (110.745 texeles a #B3C2E6; el resto, idéntico). Render de comprobación y LEEME para MAT.
- 20:50 · orb de goma A (elegido): paquete en `VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/MandoV2/OrbGoma/` (2 SM en cm, marco de la perla, material del mando por manchas del atlas, LEEME con transformadas y curva). Verificado reimportado con la perla y la textura del mando.
- 20:32 · orb de goma del mando: 2 propuestas (A guijarro sellado 480 tris, B cáscara con ventana 448 tris) en `VR_Test/Saved/ClaudeScripts/ObraV7/blender/cm/orb_goma/` (hoja + LEEME). Espera la elección de Beltrán.
- 02:47 · lectura de arranque cerrada.
- 02:52 · bocetos A/B/C (12 vistas, 1 min).
- 02:55 · B1/B2; elegido B2 → variante `V7`.
- 02:59 · paquete exportado (`export_portal.py`) y verificado reimportado (`verify_portal.py`).
- 03:01 · LEEME, tracker `blender-3d/assets/portal-v7.md`, fila en `_INDEX.md`. V7-007 construido.
- 03:04 · V7-008: `export_panel.py` (fuente aprobada + muestreo bajo + morphs); 1.ª prueba: lámina gris con una cara y manchas a mitad del armado.
- 03:08 · espalda 4 mm atrás durante el armado; prueba reimportada limpia.
- 03:11 · LEEME, tracker `panel-instr.md`, `_INDEX.md`, A2. V7-008 construido.
- 04:00 · urgente: reexportación en cm de los 21 FBX → `ObraV7/import_cm/`; 1.ª comparación 18/21 (tomas ajenas en HUD2 y el mando por copias de acciones).
- 04:03 · una corrida por esqueleto; 21/21 iguales, todos en cm, originales intactos.
