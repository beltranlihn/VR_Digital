# BP_BreathBlobMesh_SC + M_BreathBlobMesh_SC — el metaball de Breath como MALLA deformada (prueba)

**Ruta:** `/Game/SoulCharger/MetaballMesh/Blueprints/BP_BreathBlobMesh_SC`
- Materiales: `Materials/M_BreathBlobMesh_SC` (opaco) y `M_BreathBlobMesh_A2C_SC` (borde suave).
- Malla: `Meshes/SM_BreathBlobMesh_SC`.
- Fondo: `M_FondoLila_SC`.

**Colocado en:** `Maps/Test_MetaballMesh` como `Metaball_Mesh` (380, 0, 157,18), la misma posición que `Entering_Blob` en Test_Breath.

**Nació:** 2026-11-23. Es una **copia** de [[BP_BreathBlob_SC]] y de `M_BreathBlob_SC`. Los originales (plugin SC_Breath) y `MPC_Breath` **no se tocaron**.

**Estado:**
- 🟢 Compila sin errores en PCD3D_SM6 y ES31.
- 🟢 PIE limpio: el rig monta, sin `Accessed None`.
- 🟢 Capturas del editor con la respiración simulada (`docs/metaball-optimizado/hoja_unreal_malla.png`).
- ⬜ VR Preview con el sensor (Beltrán).
- ⬜ Costo medido en Quest.

## Por qué
El raymarch cuesta 7,09 ms en el Quest. La prueba offline (`docs/metaball-optimizado/ANALISIS.md`) mostró que una malla deformada en el VS, con **el mismo campo** y **el mismo sombreado**, reproduce las uniones, los desprendimientos y los degradados. La única diferencia es el borde exterior: el raymarch tiene una franja suave de unos 2 px; la malla con MSAA queda más nítida.

## Qué cambia respecto del original (solo el dibujo)
- **Componente `Volume`:**
  - malla `SM_BreathBlobMesh_SC` en vez de la esfera proxy;
  - `BoundsScale` 1,5;
  - el material del template apunta al nuevo.
  - `ApplyProxy` sigue igual: escala el componente por `fit` y empuja `ProxyStretch`. La malla tiene radio 50 u locales, así que el alcance se ajusta solo con `fit`: unos 2,6 m con los valores actuales.
- **Construction Script:** el `CreateDynamicMaterialInstance` toma su `SourceMaterial` de la **variable nueva `BlobMaterial`** (`E - Calidad`, instance-editable, default `M_BreathBlobMesh_SC`). Para comparar en el visor se cambia a `M_BreathBlobMesh_A2C_SC` en la instancia.
- **Todo lo demás es idéntico al original:** el MID, todas las perillas con los mismos nombres, `ApplyBreath`/`ApplyFlow`/`BlobMorph`/`BlobApplyEnv`, la entrada y salida (`EnvT`), `BlobMotionStep` (Motion, GradPhase) y la lectura de `MPC_Breath`.
- **Instancia en Test_MetaballMesh:**
  - los 44 valores copiados de `Entering_Blob` de Test_Breath (verificado: 0 diferencias);
  - **`bAutoAppear` = true**: no hay etapa que llame a `BlobAppear`.

## La malla
`SM_BreathBlobMesh_SC`: **6 icoesferas de nivel 5**, con 10.242 vértices cada una. En total son **61.452 vértices y 122.880 triángulos**, en un solo static mesh y un solo draw call.
- Radio 50 u.
- `UV0.x` = `UV1.x` = índice de la gota (0..5); el lightmap va en UV2.
- Sin Nanite.
- Generada con `tools/metaball_opt/gen_blob_mesh.py` (numpy → Blender → FBX, V invertida como en `gen_polvo_mesh.py`).

## El material (copia de M_BreathBlob_SC, cirugía)
- **Opaco, Unlit, TwoSided**, full precision (heredada).
- **WPO** = Custom `BreathBlobMeshVS` (fuente: `tools/metaball_opt/hlsl/BlobMeshVS.hlsl`) → `Transform` (local → mundo, vector).
  - **Entradas:** `LP` (PreSkinnedPosition), `UV` (TexCoord 1), `Stretch` (`ProxyStretch`.R), `ParA`/`ParB`/`ParC` (los mismos Append del raymarch), `CamL` (cámara en espacio del SDF, `Multiply_4`) y `EdgeG` (`EdgeGrow`, `EdgePixAngle`).
  - **El cálculo:**
    1. Recalcula los 6 centros y radios igual que el Custom_0.
    2. Traza desde el centro de su gota hacia afuera: 12 iteraciones de `s += −F`.
    3. Hace 2 pasos de Newton con paso acotado a ±4·tol.
    4. Si el punto ya no es de su gota, lo recorta a la frontera de su celda con 10 pasos de bisección.
  - **Gotas sobrantes:** si `BlobCount` < 6, las icoesferas de más colapsan.
- **PS** = el Custom_0 reescrito como `BreathBlobMeshPS` (fuente: `hlsl/BlobMeshPS.hlsl`).
  - **Entradas:** `RayOrigin`, `PixPos` (`WorldPosition` → World→Local × `ProxyStretch`), `ParA`/`ParB`/`ParC`, `Edge` (`EdgeAA`) y `Flow`.
  - **Es el sombreado del raymarch TAL CUAL:** la normal por diferencias con o = Rad·0,06, el giro por GradPhase, la luz que se balancea, el campo de flujo y `FlowAmt + Motion`. Devuelve `float4(nrm, alfa de borde)`.
  - El resto del grafo no cambió: dot L → lerp `ColorShadow`/`ColorLight` → × `BreathBright` → emisivo. Opacity desconectada.
- **Parámetros nuevos:**
  - `EdgeGrow` (0 en el opaco, 1 en el A2C: infla la isosuperficie 1 px) y `EdgePixAngle` 0,0011 (`E - Calidad`).
  - **Simulación de respiración** (`Z - Simulacion`): `SimEnable` (**0 = apagada**), `SimSigned` y `SimOn`. Un `Lerp` entre los `CollectionParameter` del MPC y estos valores alimenta las entradas `S`/`On` de los cuatro Custom de respiración.
  - Para capturar: poner `SimEnable` 1 en el **material** (defaults), capturar y volver a 0. Se entregó en 0, con Motion 0 y GradPhase 0.
- **`M_BreathBlobMesh_A2C_SC`:** el mismo material en Masked, `bUseAlphaToCoverage` true, `OpacityMask` = alfa del PS y `EdgeGrow` 1.
  - El alfa es `saturate(|n·v| / fwidth(|n·v|) / EdgeAA)`: unos 1,5 px de rampa en la silueta.
  - ⚠ Solo hace algo con MSAA (Quest / Mobile Preview). En el render de PC del editor se ve como Masked duro.

## Instrucciones (fxc, ps_5_0/vs_5_0, -O3; `tools/metaball_opt/out/_vs.asm` y `_ps.asm`)
- **VS:** 405 slots estáticos, con 3 bucles sin desenrollar (trazado, celda y bisección).
  - Dinámicas: unas 1.000-1.500 por vértice; hasta unas 1.800 en los vértices que se recortan a la celda.
  - Por cuadro: 61.452 vértices × 2 vistas.
- **PS:** 431 instrucciones, todo desenrollado (24 `sqrt`, 18 `sincos`). Es la normal por diferencias, idéntica al raymarch.
  - Para ahorrar, se puede pasar a la normal analítica, que es 1 sola evaluación del campo en vez de 4.
- **Estimado en Quest: unos 0,4-0,6 ms**, contra 7,09 del raymarch. Falta medirlo con `quest_entering_perf.ps1`.

## Nivel Test_MetaballMesh
Duplicado de Test_Breath y vaciado: de 25 actores quedaron 11.
- **Quedan:** WorldSettings (`BP_XRGameMode`), PlayerStart, `BP_BreathRig_SC` (configuración de Test_Breath **+ `bStartActive` = true**, porque no hay etapa que lo active), el blob nuevo y `Fondo_Lila` (esfera de 50 m con `M_FondoLila_SC`, horizonte `#D9CFE8` → cénit `#8B9DD0`, perfil NoCollision).
- **Se borraron:** valle, aire, vida, pacer, etapa, Alma, StageRunner, TargetPoints, UserTool, GhostPlayer, PerfEntering, Ganzfeld (se veía negro sin etapa) y el blob raymarch.

## Cómo probar en VR Preview
1. Abrir `/Game/SoulCharger/MetaballMesh/Maps/Test_MetaballMesh` → VR Preview.
2. El blob aparece solo (`bAutoAppear`). El rig de respiración arranca activo en la mano derecha: sensor en la panza, cara plana contra el estómago.
3. **Inhalar** junta las gotas en una masa; **exhalar** las separa.
4. **Para comparar el borde:** seleccionar `Metaball_Mesh` → `E - Calidad` → `BlobMaterial` = `M_BreathBlobMesh_A2C_SC`.
5. **Para comparar con el raymarch:** abrir Test_Breath, que sigue intacto.
6. ⚠ VR Preview usa el render de **PC**, a menos que el Preview Rendering Level sea Android. El A2C y el costo solo se juzgan en el Quest.

## Pendiente
- Medir en el Quest.
- Decidir con Beltrán si el borde nítido sirve o si hace falta el A2C.
- Si se aprueba, llevarlo a SC_Breath (plugin) en vez de este folder de prueba.

## 📏 2026-11-23 — medido en el Quest (A/B en el mismo APK, `com.almadigital.metaballmesh`)
**Montaje:**
- En `Test_MetaballMesh` hay además una instancia del raymarch ORIGINAL, `Metaball_Raymarch_AB` (`BP_BreathBlob_SC`), con los mismos valores, `EnvT` 0 y `bAutoAppear` false: sin el flag no aparece.
- **`BP_MBPerf_SC`** (`MBPerf`) solo actúa con **`-MBPerf`** en `UECommandLine.txt` (o con `bForcePerf` para PIE).
  - Apaga el rig y fija `MPC_Breath` (`On` 1; `Signed` 0, o −1 en las fases de exhalar).
  - Cada 25 s alterna malla / raymarch / ninguno / malla_exhalar / raymarch_exhalar, y escribe `MBPERF fase=...`.
  - En cada fase pone los dos blobs a 3,8 m delante de la cámara, así se miden en cuadro sin importar cómo esté apoyado el visor.
- **Scripts:** `tools/metaball_opt/medir_mbperf.sh` y `parse_mbperf.py`. Variante `metaballmesh` en `empaquetar_obra.py` y en `instalar_quest.ps1`.

**Números:** App = ms de GPU de VrApi, mediana. Dos pasadas a 72 fps, GPU en nivel 2 (456 MHz).

| fase | App ms (pasada 1 / 2) | GPU% | costo (− ninguno) |
|---|---|---|---|
| ninguno | 2,24 / 2,18 | 0,23 | — |
| malla | 6,25 / 6,51 | 0,52 | **4,0 / 4,3 ms** |
| raymarch | 9,33 / 9,09 | 0,75 | **7,1 / 6,9 ms** (= los 7,09 de septiembre: el instrumento está validado) |
| malla_exhalar | 6,20 / 6,42 | 0,52 | 4,0 / 4,2 ms |
| raymarch_exhalar | 9,98 / 9,72 | 0,78 | 7,7 / 7,5 ms |

- **La malla cuesta unos 4,1 ms contra unos 7,0 del raymarch: un 42 % menos (1,7× más barata). NO es el 10-25× estimado.** La estimación de 0,4-0,6 ms se quedó corta unas 8 veces.
- **Hipótesis a medir** (ninguna verificada):
  1. **Overdraw del PS caro:** material TwoSided, 6 icoesferas superpuestas con paredes interiores y un solo draw sin orden → el PS de 431 instrucciones se ejecuta varias veces por píxel.
  2. **El VS** (61.452 vértices × 2 vistas, más el binning) con bucles divergentes.
- **Palancas, por orden:**
  - normal analítica (1 evaluación del campo en vez de 4) y una sola cara;
  - L4 (15.372 vértices);
  - menos iteraciones (10).
- Medir cada una con `DbgCut`-style en el mismo APK antes de decidir.

## ⚡ 2026-11-23 — optimización con el look idéntico (medida en el Quest)
- **En el nivel:** `Metaball_Mesh` usa `M_BreathBlobMesh_Opt_SC` (una cara, VS con 10 pasos de trazado y 6 de bisección) + `SM_BreathBlobMesh_Opt_SC`. Es el mismo L5 con los triángulos **girados al revés que la v1**.
  - 🔴 La v1 (`SM_BreathBlobMesh_SC`) quedó con las caras hacia ADENTRO. Con dos caras no importaba; con una sola se veía el interior.
  - `gen_blob_mesh.py ... keep` genera el giro correcto.
- **Costo:** 4,3 → 3,0 ms (el raymarch, 7,0). Detalle por palanca en `docs/metaball-optimizado/ANALISIS.md` y `medicion_quest_palancas.txt`.
- **Medición:** `BP_MBPerf2_SC` reemplazó a `BP_MBPerf_SC` en el nivel. Con `-MBPerf` recorre TODAS las instancias de `BP_BreathBlobMesh_SC` del nivel, más el raymarch y ninguno, 18 s cada una. Escribe `MBPERF fase=<nombre del objeto>`.
  - La tabla nombre → variante está en `VR_Test/Saved/ClaudeScripts/metaball_opt/variantes.json` (la lee `parse_mbperf.py`).
  - **Instancias ocultas** (`bAutoAppear` false): `_C_1` actual, `_C_2` una cara, `_C_3` 10 pasos, `_C_4` L4, `_C_5` PS plano (diagnóstico) y `_C_6` VS barato (diagnóstico).
  - **Materiales de diagnóstico:** `Materials/Diag/`.
- **El costo es de vértices, no del PS.** L4 bajaría a unos 1,5 ms, pero tiene grietas de hasta 4 px en los cuellos: queda descartado por la regla de "look idéntico". La normal analítica también se descartó (p99 de 2-8/255).

## 2026-11-23 — colocado en Test_EntornoElegante (`Elegante_Metaball`)
- Optimizado (Opt), en la misma posición relativa al usuario y con los mismos valores. App `com.almadigital.entornoelegante`.
- En el entorno, el metaball cuesta unos 2-3 ms (todo − sin_metaball, normalizado a 456 MHz). Detalle en el tracker de `BP_EntornoElegante_SC`.

## 2026-11-23 — costuras: `M_BreathBlobMesh_Opt2_SC` (copia de Opt; Opt queda intacta)
- **Causa de la "línea sutil" en las uniones:** en el borde de la zona de cada gota, los triángulos que bajan a la pared interior quedan unos mm dentro del cuerpo, y la normal por diferencias, evaluada ahí, cambia. Diagnóstico offline contra la isosuperficie exacta: `tools/metaball_opt/diag_costura2.py`.
- **Arreglo:**
  - VS: el borde de celda se corta en `gap > Ov` (`SeamOverlap` 2 u): cada malla solapa con la vecina.
  - PS: `SeamSteps` (2) pasos de Newton por el rayo de vista sobre el campo global, antes de sombrear.
  - Perillas en `E - Calidad`. Con `SeamSteps` 0 y `SeamOverlap` 0 queda igual que Opt.
- **Offline:** costura p99 de 3,6-10,9 a 0-0,7/255; fuera de la costura cambia p99 ≤ 0,12/255. fxc: PS 431 → 558, VS 405. Costo estimado +0,2-0,3 ms, sin medir.
- **Asignado** (`BlobMaterial`) en `Elegante_Metaball` (Test_EntornoElegante) y en `Metaball_Mesh` (Test_MetaballMesh). Malla: `SM_BreathBlobMesh_Opt_SC`.
- **Capturas:** `docs/metaball-optimizado/costura_antes_despues_offline.png` y `costura_editor_lineas.png`.
- ⚠ `BP_EntPerf_SC` usa `SetVis("Ground")` por prefijo, y el terreno ahora tiene 9 sectores (`GroundS*`/`GroundSC`) más la Ground vieja oculta: con `-MBPerf` prendería las dos. No usarlo hasta adaptarlo.

## 2026-11-23 — la Obra usa la malla a través de `BP_BreathBlob_SC.bMeshMode`
Test_Breath (la celda de la Obra) NO usa esta clase: usa `BP_BreathBlob_SC` con `bMeshMode` true. Así los que buscan el blob por clase no se rompen.
- Los assets que usa el plugin son copias en `/SC_Breath/Meshes/SM_BreathBlobMesh_Opt_SC` y `/SC_Breath/Materials/M_BreathBlobMesh_Opt2_SC`.
- Esta clase y `/Game/SoulCharger/MetaballMesh/` quedan para Test_MetaballMesh y Test_EntornoElegante.
- ⚠ Hay dos copias del material Opt2. Un cambio en una no llega a la otra: si se sigue optimizando, decidir cuál es la fuente (lo natural es la del plugin).
