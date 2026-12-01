# B0 · Inventario del valle de Breath en `Test_EntornoElegante` (2026-11-22)

Punto de partida para el plan. Nivel: `/Game/SoulCharger/EntornoElegante/Maps/Test_EntornoElegante` (duplicado de
`Test_Breath`, sin la mecánica). Capturas desde el asiento (ojo en 0, 0, 120; suelo en z −90,4): `caps/B0_*.png`.

## De dónde sale (las tres versiones comparadas)
| Nivel | Malla del suelo | Look |
|---|---|---|
| `Test_Breath` y `L_Demo_Breath` | `SM_BreathValleyV2_SC` (21.601 v) | perillas del CDO de `BP_BreathValley_SC`, **idénticas** en los dos niveles |
| `Harp/Test_Attract_ContraluzV4` | **`SM_AttractValleyM_SC` (41.281 v)** | paleta cálida de Attracting (`MI_AttractValley_SC` + rieles) |

**Mejor versión = malla de V4 + material y paleta de Breath.** La de 21 mil vértices dejaba "la punta de las montañas geométrica".

## Piezas del nivel (12 actores)
| Actor | Asset | Notas |
|---|---|---|
| `Elegante_Valle` (StaticMeshActor) | `EntornoElegante/Meshes/SM_ValleElegante_SC` (copia de `SM_AttractValleyM_SC`) + `MI_ValleElegante_SC` | z −90,4 (como el valle de Breath). Sin sombra; perfil `NoCollision` |
| `Elegante_Cielo` (StaticMeshActor) | `/Engine/BasicShapes/Sphere` ×2000 + `MI_ValleEleganteCielo_SC` (hijo, `Part` 1) | `bTreatAsBackgroundForOcclusion` activado |
| `Elegante_Vida` | `BP_ValleyLife_SC` **original** (0, 0, 120) | polvo `SM_ValleyDust2_SC` + `MI_ValleyDust_SC` encendido. Ráfagas con sonido cada 40-70 s |
| `Elegante_Rig` | `BP_SeqRig_SC` (`bMountButton` false) | GameMode `BP_XRGameMode` (World Settings), PlayerStart en 0, 0, 0 |
| La luz | — | No hay actores de luz: el valle es *unlit* y la "luz" son `LightAz` 20 / `LightEl` 25 del material |

Sin `BP_BreathValley_SC`: el nivel pierde las perillas en vivo (`ApplyLook`), la capa que respira, la aceleración al exhalar,
la sombra falsa y la inclinación de la franja por ráfaga. Las 36 perillas quedaron escritas en `MI_ValleElegante_SC`.
**Niebla apagada:** `FogMax` 0 en el MI (la Obra usa 0,93). No hay actores de niebla. El polvo no tiene niebla.

## Mallas
| Malla | Vértices | Triángulos | Densidad |
|---|---|---|---|
| `SM_ValleElegante_SC` | 41.281 | 82.368 | Disco **polar** de 640 m, 192 sectores (**1,875° cada uno**) × 215 anillos. Llano: un anillo cada 60 cm hasta 10,8 m (18 anillos). Zona de celdas cuadradas hasta 60 m (53 anillos). Zona de colinas con aspecto 0,5 hasta 590 m (140 anillos). 4 anillos detrás. Paso radial: 0,5 m a 15 m · 1,5 m a 45 m · 1,6 m a 100 m · 4,2 m a 260 m · 7,3 m a 450 m · 12,8 m a 590 m. El arco del sector crece con la distancia: 3,3 m a 100 m, 8,5 m a 260 m y 19 m a 590 m. No tiene LOD |
| Cielo `Sphere` | 559 | 960 | esfera de radio 1 km; el color es por píxel |
| `SM_ValleyDust2_SC` | 24.576 | 12.288 | 6.144 quads (5.120 entre 1,3 y 110 m + 1.024 de ráfaga), un draw call |

## Material `M_ValleElegante_SC` (copia de `M_BreathValley_SC`)
- Unlit, opaco, **two-sided**, superficie. 140 expresiones: 4 Custom, 72 escalares y 16 vectoriales.
- El código de los Custom es **idéntico** a `.claude/skills/unreal-vr/scripts/hlsl/Valley*.hlsl` (comparado línea por línea).

| Custom | Etapa | Entradas | fxc SM5 (cota de las dos ramas) | Qué hace |
|---|---|---|---|---|
| `ValleyHeightVS` | vértice → WPO | 30 | 233 slots | altura: 4 dunas con umbral + colinas medias + anillo lejano + oleaje |
| `ValleyGradVS` | vértice → VertexInterpolator | 32 | 368 slots | gradiente exacto (normal) + datos al píxel |
| `ValleyPS` | píxel → Emissive | 44 | 214 slots, 0 texturas | normal por píxel, wrap, pendiente, cimas, brillo rasante, cielo, luna, niebla, tramado |
| `GustLeanVS` | vértice | 8 | — | franja de la ráfaga (neutra: nadie la empuja) |

**Parámetros expuestos (88).** Valores en `VR_Test/Saved/ClaudeScripts/EntornoElegante/out/params_MI_defaults.json`.
- Colinas: `HillAmp` `HillScale` `HillSeed` `HillNear` `HillFull` `HillFade` `HillEnd` `DuneLow` `DuneHigh`.
- Lejos: `FarBase` `FarAmp` `FarScale` `FarSeed` `FarIn` `FarFull` `FarCrest` `FarBack`.
- Movimiento: `Swell*` (9), `MorphAmt` 0,45, `MorphSpeed` 2.
- Luz: `LightAz` `LightEl` `Wrap` `ShadeFloor` `SlopeDark` `Sheen` `SheenW` `SheenBack` `CrestLight`.
- Colores: `ColLit` `ColShadow` `ColSheen`.
- Cielo y luna: `SkyZenith` `SkyHorizon` `SkyGlow` `SkyGradTop` `Glow*` (5) `Moon*` (10).
- Niebla: `FogStart` `FogDist` `FogMax`=**0** `HFogDist` `HFogFall`.
- Otros: `DitherAmt` · `Part` · `PerfMode` · `Shadow*` (`ShadowStrength` 0) · `Live*` (9, neutros) · `BreathTint` · `Gust*` (5) · `SwellTimeOfs`.

Polvo (`MI_ValleyDust_SC`, 34 parámetros): `DustAlpha` `DustSizeDeg` `SunAz/El/G` `FarFade0/1` `Meander*` `Drift*` `ColLit` `ColDim`… El BP
tiene 45 perillas editables (`A-Vida`, `B-Rafagas`, `C-Soplo`, `D-Sonido`, `E-Prueba`).

## Dónde se ven los polígonos hoy (sin niebla)
1. **Silueta de las colinas contra el cielo: es el defecto principal.** La cresta es una poligonal de tramos de **1,875°**, un tramo por
   sector, a cualquier distancia (~40-47 px por tramo en el Quest). Se ven cimas planas y quiebres en los picos (`B0_silueta_x2.png`,
   `B0_silueta_derecha_x2.png`). Donde la cresta corre en dirección radial, la marca el paso de los anillos (1,6-7 m).
   Antes la niebla bajaba el contraste de la silueta. Ahora el borde queda duro, azul oscuro contra el lila.
2. **Sombreado: liso.** La normal se arma por píxel con el gradiente del VS, y no se ven facetas en las laderas ni en las cimas de las capturas.
3. **Hay una línea oscura en el horizonte del llano**, en las cuatro vistas. Mide unos 4 px y es unos 10 niveles más oscura, con una banda clara
   debajo (`B0_atras.png`, y ≈ 397-412). Probablemente es el pie del anillo lejano o el brillo rasante (`Sheen`), que la niebla
   apagaba con `(1 − fog)`. No es un polígono: es sombreado. Queda para el plan.
4. Con la niebla en 0, el halo de la luna (`MoonRadius` 9, `MoonOpacity` 0,55) se lee como un disco grande a la izquierda del frente.
