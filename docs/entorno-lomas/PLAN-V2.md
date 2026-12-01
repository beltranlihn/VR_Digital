# Plan v2: Entorno Lomas = el mundo de Breath con la composición y las paletas de SixNFive (2026-11-21)

> Para el agente que construye con el MCP `unreal`. Este documento es análisis y plan: no se tocó Unreal para escribirlo.
> Sigue al plan anterior ([`PLAN-ENTORNO-LOMAS.md`](PLAN-ENTORNO-LOMAS.md), ya construido: tracker
> `.claude/skills/unreal-vr/blueprints/BP_EntornoLomas_SC.md`). Las reglas del proyecto de su §4.0 siguen valiendo enteras.

**Devolución de Beltrán sobre la v1** (parafraseada del encargo, que llegó en inglés): la composición y la paleta están, pero
es muy aburrida de ver en VR. Pide mezclarla con los shaders de las lomas de Breath y con todo su entorno (la niebla y las
partículas que le daban profundidad); que se sienta grande, con cosas lejos y cosas cerca; sin pasto, porque en VR no se va a
lograr un pasto lindo; lomas muy orgánicas como las de Breath, pero con estas composiciones y con paletas más lindas; y que le
faltan niebla, partículas y algo que dé atmósfera.

Nota de lectura: la frase sobre que "estas lomas también son más lindas porque están bien resueltas" se lee aquí como las de
**Breath** (silueta suave, luz por píxel). Si se refería a las nuevas, el plan igual conserva lo que la v1 tiene bien resuelto
(forma autoral por actor, arista, lóbulo de satén).

---

## 0. Resumen de decisiones

| Tema | v1 (hoy) | v2 | Por qué |
|---|---|---|---|
| Estructura | 10 lomas sueltas sobre un espejo | **Un terreno continuo** (el disco y el campo de alturas de Breath) **+ las lomas de autor encima** ("héroes") | Lo orgánico de Breath es que todo es UNA superficie que ondula. Los héroes dan la composición de SixNFive |
| Capas de profundidad | 1 (todo entre 93 y 520 m) | **6**: mirador 0-15 m · héroes cercanos 8-60 m · héroes medios 100-200 m · colinas del campo 45-260 m · anillo lejano 280-590 m · cordilleras pintadas en el cielo (1-2 km) | En el visor, más allá de ~30 m no hay estéreo: la profundidad la dan lo cercano, la niebla, los solapes y las partículas |
| Niebla | Velo de 0,10 a 200 m, hacia un color fijo | **La de Breath**: distancia + altura integrada en el rayo, hacia el color del cielo en esa dirección, 0,6-0,8 a 200 m en la base y cimas despejadas | Es lo que Beltrán pide. Las cimas que salen de la bruma son la capa más barata que existe |
| Partículas | Ninguna | **`BP_ValleyLife_SC` tal cual** (6.144 motas de 1,3 a 110 m, ráfagas con sonido) + una capa de polen cerca | Ya anduvo a 72 fps en el valle y no cuesta relleno |
| Pasto | Textura de hebra + flecos de geometría | **Fuera.** Terciopelo por sombreado: borde claro rasante, moteado de matas con relieve falso, silueta que se funde | Los flecos se ven como confeti (H6) y la hebra solo se resuelve a menos de 30 m |
| Agua | Mundo espejo (cada loma duplicada con Z −1) | **Laguna de bruma dentro del sombreado del terreno**: refleja el cielo y el resplandor, con ondas, orilla que sigue las curvas de nivel y la bruma encima. Sin reflejo de lomas | El espejo perfecto partía la composición en dos y duplicaba las puntas. Ahorra 10 mallas |
| Asiento | Ojo a 3 m sobre una isla plana | **Ojo a 5,2 m sobre la cresta de una duna (el mirador)** que cae delante | Con el ojo a 1,2 m de un llano, todo lo plano se aplasta contra el horizonte; el borde de la duna a 6-10 m es el paralaje más fuerte de la escena |
| Luz | `Wrap` 0,45, sombra = color × 0,65 | El modelo de `ValleyPS`: interpolar entre el color de sombra y el de luz de la paleta, `SlopeDark`, cimas, lóbulo rasante; sombra larga falsa en la falda de cada héroe | La v1 no esculpe: 30 % de contraste contra 2,4-7× de Breath |
| Blueprints | — | **Sin cambios de grafo hasta el hito de cierre.** Los shaders nuevos leen la `MPC_EntornoLomas` que el director ya escribe | Menos riesgo; lo que se itera son materiales |

---

## 1. Qué hace orgánico y profundo al entorno de Breath

Fuentes leídas: `blueprints/BP_BreathValley_SC.md`, `BP_ValleyLife_SC.md`, `BP_AttractWorld_SC.md` (V3 y V4);
`.claude/skills/unreal-vr/scripts/hlsl/ValleyHeightVS.hlsl`, `ValleyGradVS.hlsl`, `ValleyPS.hlsl`, `DustVS.hlsl`, `DustPS.hlsl`;
`valley_model.py`; las memorias `entorno-organico-ondular-la-superficie`, `attracting-tres-versiones-2026-11-16`,
`degradados-animados-quest-dos-causas`. Según `docs/CATALOGO.md`, `L_Demo_Breath` e Inner Canvas usan este mismo valle y
esta misma capa de vida (no hay otro "entorno de Breath").

### 1.1 Assets (todos en `/Game/SoulCharger/Mechanics/Breath/`)

| Asset | Qué es |
|---|---|
| `Blueprints/BP_BreathValley_SC` | Componentes `Ground` y `Sky` (esfera × 2000, `bTreatAsBackgroundForOcclusion`), 36 perillas (`ApplyLook`), capa viva |
| `Materials/M_BreathValley_SC` + `MI_BreathValley_SC` | Unlit, opaco, `MFPM_Full_MaterialExpressionOnly`. Tres Custom: `ValleyHeightVS` → WPO, `ValleyGradVS` → VertexInterpolator, `ValleyPS` → Emissive |
| `Meshes/SM_BreathValleyV2_SC` | Disco polar de 640 m de radio, 21.601 vértices (60 cm hasta 10,8 m, celdas cuadradas hasta 60 m) |
| `Blueprints/BP_ValleyLife_SC` + `Materials/M_ValleyDust_SC` / `MI_ValleyDust_SC` + `Meshes/SM_ValleyDust2_SC` | El polvo: 6.144 quads en una malla, un draw call, cero CPU por mota |
| De Attracting V4 (`Mechanics/Harp/`): `M_AttractValley_SC`, `MI_AttractValley_SC`, `SM_AttractValleyM_SC` (41.281 vértices) | El valle copiado y adaptado: la receta que la v2 repite |

### 1.2 Las seis razones

1. **Una sola superficie.** Las colinas no son objetos: son un campo de alturas sobre un disco continuo que empieza bajo los pies.
   No hay bases, ni bordes, ni puntas. Es la regla de la memoria *ondular LA SUPERFICIE*.
2. **El campo es una suma de 4 dunas senoidales con umbral** (`DuneLow` −0,35, `DuneHigh` 1,2): bajo el umbral queda llano, así
   que hay lomas que se solapan, collados y llanos entre ellas. Todas las rampas son **quínticas** (C2: pendiente y curvatura 0 en
   los extremos), por eso ninguna loma "arranca" con un quiebre.
3. **Tres bandas por distancia**, escritas en el shader: llano exacto en 0 y quieto hasta 15 m · colinas medias de 45 a 260 m
   (`HillAmp` 22 m, longitudes de onda de 100-240 m) · anillo lejano de 280 a 590 m (`FarBase` 26 m + `FarAmp` 55 m) que
   garantiza un horizonte cerrado y esconde el borde de la malla.
4. **Altura y pendiente en el vértice, luz por píxel.** `ValleyGradVS` da el gradiente exacto (derivadas de cada quíntica escritas
   a mano); `ValleyPS` arma la normal por píxel y calcula: `wrap` 0,3 · oscurecer por pendiente (`SlopeDark` 1,2) ·
   **interpolar** de `ColShadow` (0,061 0,117 0,352) a `ColLit` (0,434 0,527 0,855) · cimas más claras (`CrestLight` 0,2 · hf²) ·
   brillo rasante de tope plano `exp(−(N·V/SheenW)⁴)` (`Sheen` 0,28) que se apaga con la niebla. Tres colores y nada más.
   Attracting V3 lo confirmó por la negativa: el mismo relieve con el color final por vértice se veía "horrible".
5. **La niebla es la mitad de la imagen.** Por distancia + de altura exponencial **integrada a lo largo del rayo**
   (`FogStart` 800, `FogDist` 20000, `FogMax` 0,93, `HFogDist` 15000, `HFogFall` 2500), y tiende al **color del cielo en esa
   dirección**, con su resplandor (`GlowAz` 20, `GlowEl` 2, `GlowAmt` 0,8). Resultado: cada colina es un escalón de valor más
   claro que la de adelante, y contra el resplandor las colinas se funden en rosa. El horizonte no tiene costura.
6. **Todo se mueve, lento y en capas.** Las colinas medias respiran en amplitud (`MorphAmt` 0,45, `MorphSpeed` 2: 20-40 s); un
   oleaje de 4 ondas mueve la geometría solo desde 280 m (`SwellAmp` 2800, 15-23 s) y en el llano viaja **solo como luz**
   (`SwellShade` 1000: se inclina la normal, no la altura). El polvo meandrea (7 cm cerca, hasta × 10 lejos), brilla contra el sol
   bajo (dispersión hacia adelante, `SunG` 0,55), y cada 40-70 s pasa una ráfaga con su sonido.

Escala: el usuario ve suelo continuo de 0 a 590 m, polvo de 1,3 a 110 m, y siluetas a 90-520 m, todo dentro de una esfera de 1 km.

### 1.3 Lo que Attracting V4 enseñó al reusarlo (medido en el Quest)

- `Test_Breath` y el valle con su material original en otro nivel (`V4x`) dan **72 fps**. V4 (valle de 41 mil vértices + capa
  propia + 3 capas de polvo + hang): 72 sostenidos con MSAA 2x, GPU de la app ~9-11 ms; con MSAA 4x, 68-69.
- La malla de 21.601 vértices dejó "la punta de las montañas geométrica": la silueta la dan los vértices → malla media de 41.281.
  La de 67.921 dio 47 fps antes de arreglar el vértice.
- Listas locales indexadas en un lazo (píxel o vértice) = 12 fps / 7,3 ms. Sin lazos ni arreglos; y un shader se paga por sus
  registros, no por la rama que corre (gotcha 645).
- Apagar los translúcidos casi no cambia nada (el polvo es barato), **salvo** motas grandes a 1-4 m de los ojos: 13-15 fps.
  Tope de tamaño angular (`MaxAng` 0,05) y nada de velos translúcidos grandes.
- El override de material en la instancia del valle no sobrevive a su Construction Script, y `ObjectPositionWS` es el centro de
  los bounds (gotcha 646).

---

## 2. Por qué la v1 aburre en el visor

Mirando `caps/H4_comparacion.png`, `H5.png`, `H6.png`, `tools/entorno_lomas/lomas.json` y los `hlsl/`:

| # | Causa | Evidencia |
|---|---|---|
| 1 | **Es un cuadro pintado en una esfera.** Entre el borde de la isla (9-14 m) y unos 35 m solo hay agua; la masa de la loma más cercana está a 60-93 m | Disparidad estéreo estimada (63 mm entre ojos, ~25 píxeles por grado): 1-1,5 píxeles a 60-93 m, medio píxel a 200 m. Mover la cabeza 15 cm tampoco cambia nada. Todo lo que no es la isla se percibe plano |
| 2 | **Casi no hay niebla.** `FogStart` 80 m, `FogDist` 700-1.200 m, y encima se atenúa con la altura de la loma | Ver la tabla de abajo: 0,10 a 200 m contra 0,83 de Breath. Las lomas a 93, 200 y 520 m tienen casi el mismo valor: no hay escalones |
| 3 | **La niebla va a un color fijo** (`FogCol`), no al cielo de esa dirección | No hay resplandor ni contraluz: la atmósfera no tiene luz propia |
| 4 | **No hay partículas ni nada que se mueva en el aire** | El morphing existe (38 % de píxeles cambian) pero ocurre lejos y solo |
| 5 | **Cada loma es un objeto aislado**: un domo elíptico con `Shape.x` (campana) 0,35-0,55, que llega al agua con pendiente | Las puntas de lente de H5 (dos puntas enfrentadas). El espejo las duplica: almendras |
| 6 | **Superficies uniformes.** La textura va en el disco unidad `q`, estirada sobre 150 × 70 m; la hebra solo se resuelve a menos de 30 m y no hay nada tan cerca | En H4 cada loma es un degradado liso de un color |
| 7 | **La luz no esculpe.** `Wrap` 0,45 y la sombra es el mismo color × (0,62 0,66 0,76) | Contraste luz/sombra de ~1,5×; en Breath `ColLit`/`ColShadow` es 2,4× en azul y 7× en rojo. Sin sombras arrojadas |
| 8 | **Los flecos**: 2.000 mechones de 3 hojas se leen como triángulos de confeti | H6, columna derecha |
| 9 | **El espejo duro**: reflejo perfecto y simétrico, horizonte como un corte de navaja | H5: la mitad baja repite la alta; no se mezcla con la atmósfera |
| 10 | **La isla**: plano pálido con un rayado regular (rizaduras rectas, paralelas, de una sola longitud) que ocupa el 40 % bajo de la vista | H6, H5 |
| 11 | **Poca escala**: lo más lejano está a 520 m con niebla 0,31 y no hay nada detrás | No hay capa que se pierda |

Niebla calculada con las fórmulas de cada shader (base de la loma / cima):

| Distancia | Breath (perillas actuales) | v1 P1 | **v2 "bruma baja"** (§3.3) |
|---|---|---|---|
| 35 m | 0,24 / 0,23 | 0,00 | 0,10 / 0,09 |
| 100 m | 0,61 / 0,54 | 0,02 / 0,01 | 0,53 / 0,34 (cima a 26 m) |
| 200 m | 0,83 / 0,77 | 0,10 / 0,06 | 0,80 / 0,63 |
| 300 m | 0,90 / 0,87 | 0,17 / 0,11 | 0,88 / 0,77 |
| 450-520 m | 0,92-0,93 | 0,24-0,31 | 0,91 / 0,72 (cima a 80 m) |

---

## 3. La propuesta: el híbrido

### 3.1 Qué se reusa tal cual y qué se adapta

Regla: **no se toca ningún original** de `Mechanics/Breath/` ni de `Mechanics/Harp/`. Lo que hay que modificar se duplica dentro
de `/Game/SoulCharger/EntornoLomas/`; lo que no, se coloca tal cual.

| Pieza | Origen | En v2 |
|---|---|---|
| Campo de alturas y gradiente | `ValleyHeightVS`, `ValleyGradVS` | **Tal cual** (dentro del material duplicado). Único recableo: la entrada `SwellTimeOfs` pasa a leer `MPC_EntornoLomas.TimeP.x`, así el botón MORPH del panel sigue mandando |
| Material del terreno | `M_BreathValley_SC` | **Duplicado** → `Materials/M_LomasValle_SC`. Se cambia solo el Custom de píxel (§5.3 A); `Part` queda en 0 y `GustLeanVS` con sus `Gust*` en neutro, sin tocarlos. Receta: la de `M_AttractValley_SC` (`tools/bp_fuentes/AttractWorlds/gen_materials.py` → spec → `mat_builder.py` / `upd_customs.py`) |
| Perillas del valle | CDO de `BP_BreathValley_SC` (las mismas 36 que copió `MI_AttractValley_SC`) | `MI_LomasValle_SC`: copiar los valores **del CDO**, no los defaults del material (`MorphAmt` 0,45, `MorphSpeed` 2, `SwellAmp` 2800, `SwellSpeed` 2…) |
| Malla del terreno | `SM_AttractValleyM_SC` (41.281 vértices) | **Duplicada** → `Meshes/SM_LomasTerreno_SC` (conserva los `BoundsExtension`). Va en un `StaticMeshActor` `Lomas_Terreno` en (0, 0, 0), escala 1, **sin rotar** (el shader trabaja en local y la laguna en mundo: para girar las colinas se usa `HillSeed`), sin colisión ni sombra |
| Actor del valle | `BP_BreathValley_SC` | **No se usa** en el nivel final: su Construction Script rehace el MID y la paleta no se vería sin Play. Solo se coloca de forma temporal en el hito V1 (control y foto de comparación) |
| Polvo | `BP_ValleyLife_SC` + `SM_ValleyDust2_SC` | **Tal cual**, colocado en el ojo del asiento. Material: `M_LomaDust_SC` (duplicado de `M_ValleyDust_SC`, §5.3 E) puesto como override del componente `DustMesh` en la instancia |
| Ráfagas y su sonido | `BP_ValleyLife_SC` (`SND_VidaGustA/B/C`) | Tal cual. La franja en el valle no aplica (no hay `BP_BreathValley_SC`: la referencia es opcional). Los soplos tampoco (sin `MPC_Breath` activa) |
| Cielo | `M_LomaSky_SC` (v1) | Duplicado → `M_LomaSkyV2_SC`: sin la mitad de agua, con cordilleras pintadas (§5.3 D). La función `FSky.Col` de `sky_struct.hlsl` pasa a ser **la única** función de cielo: la usan el domo, el terreno y los héroes |
| Lomas de autor | `BP_Loma_SC`, `LomaWPO`, `LomaNrm`, mallas `SM_LomaDisc_*` | **Vértice tal cual.** Cambian los valores (forma, posición) y el píxel (4 materiales nuevos). `Mirror` y `Tufts` apagados por instancia |
| Director y panel | `BP_EntornoLomas_SC`, `BP_LomasPanel_SC`, `MPC_EntornoLomas` | Tal cual hasta el cierre. Se agregan 2 vectores a la MPC que el director **no** escribe (se ajustan en el asset) |
| Aliento, metaball, ensayo | `BP_BreathAir_SC`, `BP_BreathBlob_SC`, `BP_StageRunner_SC` | No se usan |
| Trama, pozos, cometas, toro | Attracting V4 | No se usan |

### 3.2 Profundidad: seis capas

Convención: X adelante, Y derecha, **el llano y el agua en z = 0**, el ojo en (0, 0, 520).

| Capa | Distancia | Qué es | Qué aporta |
|---|---|---|---|
| 0 Mirador | 0-15 m | La loma `Isla` rehecha: duna de 40 × 26 m, cresta a 4,0 m bajo el asiento, cae delante. Rizaduras de arena. Quieta | Estéreo real, paralaje al mover la cabeza, y un **borde de oclusión** a 6-10 m |
| 1 Héroes cercanos | 8-60 m | La orilla (lengua de arena de 1,3 m), una loma baja de terciopelo a la izquierda (5,6 m: su cresta queda en la línea del horizonte) y una a la derecha (9,5 m) | Tamaño legible; siluetas que se recortan contra la laguna |
| 2 Héroes medios | 100-200 m | La duna oscura de satén (30 m de alto a ~105 m) con un hombro que la solapa; la veteada y la duna lisa a los lados; dos detrás | La composición de SixNFive; el ancla oscura de la imagen |
| 3 Colinas del campo | 45-260 m | Las colinas medias de Breath, en 360°, teñidas por familia | Lo orgánico; relleno entre héroes; respiran |
| 4 Anillo lejano | 280-590 m | El anillo de Breath, con niebla 0,75-0,9; lo mueve el oleaje | Horizonte cerrado; la capa que se pierde |
| 5 Cordilleras pintadas | "1-2 km" | Dos perfiles analíticos en el shader del cielo, a 2-6° de elevación, 8-14 % más oscuros que el cielo | Lo que queda detrás de lo último; cuesta ~15 instrucciones solo en la franja baja del cielo |

Lo que ata las capas:

- **Niebla** (§3.3), con la altura integrada: las bases se disuelven y las cimas salen. En la capa 2, la duna oscura tiene 0,53 en
  la base y 0,34 en la cresta: sigue siendo el ancla.
- **Polvo** en tres escalas (§3.4): el paralaje entre motas a 2 m y a 60 m es la señal de volumen que la v1 no tiene.
- **Solapes**: cada héroe pisa a otro o a una colina del campo (collados), nunca flota solo.

### 3.3 Niebla y luz en el aire

- Fórmula: la de `ValleyPS` sin cambios, en el terreno y en los héroes (los héroes con `z0 = CP.z`, `z1 = WP.z`).
- Color: `FSky.Col(dirección)` sin nubes. El campo `FogCol` de la paleta deja de usarse como destino, y la línea de bruma
  del horizonte que el cielo de la v1 mezclaba hacia `FogCol` (al 80 %) se quita: aplanaba el resplandor justo donde más se ve.
- Perillas del director en la instancia: `FogStart` 2500, `FogMax` 0,92, `HFogFall` 1400, `Wrap` 0,3.
- `HFogDist = FogDist × AtmP.x` (`AtmP.x` 0,25 en la MPC). `FogDist` sale de la paleta: ver §3.9.
- **Bancos de bruma** (`AtmP.y` 0,35): la densidad de la niebla de altura se modula con dos senos de 300-370 m que derivan en
  ~50 s. Las colinas lejanas aparecen y se apagan por zonas. Son los "velos de luz" sin un solo translúcido.
- **Rayos de luz** (`AtmP.z`, **0 por defecto**): un abanico suave en la función de cielo, alrededor del azimut del sol y a baja
  elevación; como la niebla tiende a ese color, pasan por delante de lo lejano. Riesgo conocido: los cirros v1 de este mismo test
  se leyeron como "salto al hiperespacio". Se entrega una captura A/B y decide Beltrán.

### 3.4 Partículas

| Capa | Distancia | Asset | Ajuste |
|---|---|---|---|
| Polvo | 1,3-110 m | `BP_ValleyLife_SC` + `SM_ValleyDust2_SC` (5.120 de base + 1.024 de ráfaga) | Colores desde la paleta (`ColLit` = `SunGlow`, `ColDim` = `CloudCol`), sol desde `SunDir`. Como el ojo está 4 m más alto que en Breath, parte de la nube queda flotando sobre la laguna: es lo que se busca |
| Polen | 2-14 m | Segunda instancia de `BP_ValleyLife_SC` con la malla `SM_LomaPollen_SC` (160 quads, `gen_valley_dust.py` con `N_BASE` 160, `N_GUST` 0, radios 200-1400) | `DustSizeDeg` 0,5 (tope 0,7: lección de la coda de V2), `SizeVar` 0,5, `MeanderCm` 25, `Twinkle` 0. Sus ráfagas y su sonido apagados (una sola fuente de viento) |
| Lejos | — | Los bancos de bruma (§3.3) | — |
| Aves | 150-400 m | **No por defecto.** Si Beltrán las quiere: 5-7 quads en una malla con el patrón de `M_AttractMote_SC` (trayectoria cerrada sin Niagara) | Riesgo de adorno; SixNFive es vacío y sereno |

Sin Niagara: el proyecto ya resolvió las partículas con una malla de quads y el vértice sin estado (`DustVS`), y es lo medido.

### 3.5 Textura sin pasto

Cada material de la referencia, traducido a algo que el Quest puede sombrear. Regla común: **interpolar entre los colores de la
paleta, nunca multiplicar ni sumar**; el detalle se mide en centímetros de mundo (no en `q`), así la mata o la rizadura mide lo
mismo en todas las lomas; y todo detalle se apaga con la distancia antes de bajar de ~6 píxeles por ciclo.

| Referencia | Qué es en la foto | v2 (material) | Cómo |
|---|---|---|---|
| Loma de pasto seco (ref. 2 y 3), arbusto azul (ref. 2), pasto blanco (ref. 4) | Pelo largo: borde luminoso, puntas claras, matas | **Terciopelo** `M_LomaVelvet_SC` (familias 1 y 2) | (a) **borde de pelusa**: `(1 − N·V)⁴` hacia el color `Rim`, más fuerte a contraluz; (b) **moteado de matas**: canal B de `T_LomaDetail_SC` a escala de 2-4 m, alargado 2:1 según la pendiente; (c) **relieve falso**: la misma textura muestreada otra vez corrida hacia el sol (2 muestras): cara al sol clara, cara opuesta oscura; (d) **silueta que se funde**: el último tramo del borde va al color del cielo, así el canto no se ve duro. Sin hebra, sin flecos |
| Duna pizarra (ref. 2), nieve (ref. 5) | Satén: una banda de brillo que recorre la arista | **Satén** `M_LomaSatin_SC` (familia 0) | El lóbulo Kajiya-Kay de dos anchos de la v1 (lo mejor resuelto que tenía), ahora sobre la base de `ValleyPS`. Una muestra de estría solo a menos de 60 m |
| Lomas negras veteadas (ref. 4) | Vetas finas que siguen la forma | **Veta** `M_LomaVein_SC` (familia 3) | Las vetas son **curvas de nivel del propio relieve**: `sin(2π·VeinN·p + deformación)`, con el ancho antialiasado por `fwidth`. Como salen del mismo campo que deforma, respiran con el morphing (regla *un solo campo para todo*). Relieve: el coseno de la misma fase, del lado del sol |
| Arena mojada y dunas lisas (ref. 3 y 5) | Mate, con rizaduras de viento y orilla húmeda | **Arena** `M_LomaSand_SC` (familia 4: mirador y orilla) | Rizaduras analíticas en la normal, de 24-30 cm, que **serpentean** (fase deformada por un seno largo y por la textura), con amplitud por parches y perfil asimétrico; plenas hasta 6 m, apagadas a 22 m. Banda húmeda más oscura junto al agua |
| El llano y las colinas del campo | — | `M_LomasValle_SC` | Arena en el llano; en las colinas, la pareja sombra/luz de la familia A o B según un campo lento de azimut y distancia (§5.3 A): los cambios de familia caen siempre en los llanos |

### 3.6 Agua

Opciones consideradas:

| Opción | Resultado |
|---|---|
| Dejar el mundo espejo | Es lo que no funciona: simetría dura, puntas duplicadas, 10 mallas más |
| Quitar el agua | La composición pierde el plano claro del centro y la paleta pierde `WaterBody`/`WaterShallow`. Queda el llano de arena, que es Breath con otro color |
| **Laguna dentro del sombreado del terreno** | **Recomendada** |

La laguna: todo punto del terreno que esté dentro de una máscara orgánica (elipse deformada, perilla `Isle` del director, que
pasa a significar "centro y radios de la laguna") **y** bajo la cota `ShoreH` es agua. Como la cota sale del campo de alturas, la
orilla sigue las curvas de nivel, las colinas del campo salen del agua como islas y la orilla respira con ellas.
Color: mezcla de Fresnel entre `WaterBody` (mirando abajo) y el cielo de la dirección reflejada, que trae el resplandor: un
camino de luz hacia el sol. Dos trenes de ondas inclinan la dirección reflejada y se apagan a `RippleFade`. Banda de arena
húmeda en la orilla. La niebla de altura va encima: el agua es lo más bajo, así que la orilla lejana se pierde.
Valores de partida: `Isle` = centro (7500, 500), radios (6200, 4000) cm; `ShallowW` 0,25; `ShoreH` 30 cm.
No refleja lomas. Si después de verla se echa de menos, hay un paso opcional barato: reflejar las cordilleras pintadas
(son analíticas) y una mancha oscura por héroe ribereño; no antes de medir.

Con el ojo a 5,2 m, una laguna de 18 a 130 m ocupa de −16° a −2,3°: se ve como superficie, no como una raya.

### 3.7 Composición

- **Puntas cortadas:** `Shape.x` = 1 en todos los héroes (perfil `e²`: pendiente 0 en el borde); huella 25 % más grande que la
  loma visible; el actor hundido 30-40 cm bajo el llano (sin superficies coincidentes); la falda se funde al color de la arena
  del terreno (`BaseBlend`); y la bruma baja tapa la unión.
- **Formas menos "gota":** `Rim` con armónicos de 0,12-0,25 (huella de riñón o lengua), `Apex0` corrido 0,3-0,45 (barlovento
  suave, sotavento corto), cresta curva (`Shape.y` 0,2-0,35) y ondas de 1,5-2,5 ciclos con amplitud 0,10-0,18 (hombros).
  Todo son perillas que `BP_Loma_SC` ya tiene.
- **Solapes:** el hombro pisa a la duna de satén; la loma derecha pisa a una colina del campo.
- **Mirador:** el asiento no va en el centro de la duna: va sobre la cresta, con el borde delantero a 6-10 m. Pendiente
  delante ≤ 20°, continua (es una duna, no un balcón). La arista suave (`Shape.w` ≤ 0,3): con celdas de ~0,8 m una arista
  filosa dentea.
- **Paralaje desde el asiento:** lo dan el borde del mirador contra la laguna, la orilla (8-25 m), el polen y el polvo.
- **Composición de partida** (`tools/entorno_lomas/lomas_v2.json`, a afinar en V0 con el modelo; metros):

| Actor (rótulo v1 → papel) | Fam. | Centro | Semiejes | Yaw | Alto | Lod |
|---|---|---|---|---|---|---|
| `Isla` → Mirador | 4 | (−9, 3) | 40 × 26 | 25 | 4,4 | 0 |
| `L9_LenguaArena` → Orilla | 4 | (17, 10) | 13 × 6 | 55 | 1,3 | 2 |
| `L2_PastoCalido` → Cercana izquierda | 1 | (30, −24) | 21 × 12 | 35 | 5,6 | 1 |
| `L3_PastoFrio` → Cercana derecha | 2 | (52, 36) | 30 × 17 | 110 | 9,5 | 1 |
| `L1_Saten` → Duna ancla | 0 | (105, −30) | 85 × 42 | 40 | 30 | 1 |
| `L6_Fondo` → Hombro de la ancla | 2 | (150, 25) | 70 × 35 | 95 | 16 | 2 |
| `L4_Veteada` → Media derecha | 3 | (190, 150) | 150 × 80 | −30 | 55 | 2 |
| `L5_DunaLisa` → Media izquierda | 0 | (170, −190) | 140 × 75 | 35 | 45 | 2 |
| `L8_AtrasIzquierda` → Atrás | 3 | (−130, −90) | 110 × 60 | −15 | 34 | 2 |
| `L7_AtrasDerecha` → Atrás | 1 | (−70, 110) | 70 × 45 | 40 | 20 | 2 |

  Vértices: 36.490 en héroes + 41.281 del terreno + 24.576 del polvo + ~640 de polen ≈ 103 mil (la v1 con flecos: 82.500).

### 3.8 Morphing

Se queda, y en capas, con la regla de confort de Breath (velocidad vertical aparente ≤ 0,5°/s; nada se mueve a menos de 15 m):

| Qué | Movimiento |
|---|---|
| Mirador y orilla | Quietos (`bStatic`). Solo viaja la luz del oleaje por el llano (`SwellShade`) |
| Héroes cercanos | Ondas de la v1 con amplitud ≤ 0,08 y períodos de 23-32 s |
| Héroes medios | Como en la v1 (0,10-0,18) |
| Colinas del campo | Respiran (`MorphAmt` 0,45, 20-40 s) |
| Anillo lejano | Oleaje (15-23 s) |
| Aire | Meandro del polvo, ráfaga cada 40-70 s, bancos de bruma (~50 s), cirros, ondas del agua |

Todo el tiempo de los shaders es `View.GameTime + TimeP.x`: el botón MORPH (1 → 2 → quieto) sigue valiendo para todo.

### 3.9 Perillas por paleta

Datos del director (`PalData`, solo valores) y de la MPC. Los colores de `paletas.json` no cambian.

| | P1 Laguna pizarra | P2 Amanecer durazno | P3 Carbón y oro | P4 Hielo azul |
|---|---|---|---|---|
| `FogDist` (antes 90000 / 70000 / 120000 / 80000) | 45000 | 24000 | 60000 | 36000 |
| Carácter de la bruma | baja, cimas limpias | espesa de amanecer | aire claro, gráfico | media |
| `SunAz` / `SunEl` | 75 / 18 | 60 / 10 (sombras largas) | 95 / 16 | 110 / 22 |
| `GlowAmt` | 0,5 | 0,8 | 0,35 | 0,3 |
| Duna ancla (familia 0) | pizarra | malva | carbón | azul acero |
| Terciopelo A / B | arena cálida / azul gris | naranja / rosa | oro / blanco hueso | gris verdoso / celeste |
| Laguna | plena, lila | charcos tibios (`MinRefl` 0,4) | **salar**: `WaterBody` y `WaterShallow` llevados hacia la arena, `MinRefl` 0,2 | la más espejada (`MinRefl` 0,55) |
| Polvo | dorado sobre lavanda | el más visible (contraluz) | escaso (`DustAlpha` 0,6) | blanco frío |

Perillas globales nuevas (defaults de la MPC; pasan a ser perillas del director en el cierre):
`AtmP` = (`HFogRatio` 0,25 · `BankAmt` 0,35 · `RayAmt` 0 · `SilAmt` 1) y `LandP` = (`FamK` 1,2 · `FamR` 0,5 · `FamLen` 14000 cm · `ShoreH` 30 cm).
Perillas que cambian de sentido sin cambiar de nombre hasta el cierre: `Isle` = laguna; `ShallowW` = suavidad de la orilla.

---

## 4. Presupuesto

Meta (la del plan anterior): **GPU de la app ≤ 8,0 ms** (`App=` de VrApi), es decir ≤ 4,3 ms sobre el piso de 3,7 ms de una escena
vacía (Alma Lab), a 72 fps.

Lo medido que sirve de referencia:

| Dato | Valor | De dónde |
|---|---|---|
| Escena vacía | 3,7 ms | Alma Lab |
| `Test_Breath` y valle original en otro nivel | 72 fps | controles de V4 |
| V4 entera (valle de 41 mil vértices con capa propia, polvo, hang) | 72 fps con MSAA 2x, 9-11 ms; 68-69 con MSAA 4x | tracker de Attracting |
| MSAA 4x → 2x | 57-60 → 72 fps en V3 | tracker de Attracting |
| Polvo translúcido | casi nada, mientras ninguna mota sea grande cerca | V2 de Attracting |
| **La v1 de este entorno** | **sin medir** | — |

Estimado de la v2 (cuentas, no datos):

| Pieza | Cobertura | Estimado |
|---|---|---|
| Terreno, píxel (el de Breath − cielo, luna y sombra + familia, laguna, rizaduras y bancos) | 40-50 % | 1,0-1,8 ms |
| Cielo v2 (sin agua) | 35-45 % | 0,4-0,6 ms |
| Héroes, píxel | 15-25 % | 0,5-1,0 ms |
| Vértices: terreno 41 mil + héroes 36 mil, dos vistas | — | 0,6-1,2 ms |
| Polvo y polen | — | ≤ 0,3 ms |
| Sobredibujo de los héroes sobre el terreno (el terreno se dibuja primero) | — | 0,1-0,4 ms |
| **Total del entorno** | | **2,6-5,3 ms** → escena **6,3-9,0 ms** |

El rango alto no entra en 8,0. Orden de recortes, de menos a más visible, cada uno medido por separado:

1. `HoleR`: el terreno bajo el mirador devuelve un color plano (ya en el borrador).
2. `MsaaStage` 2 (existe en el director; es lo que usó V4).
3. Sombra larga de los héroes apagada (switch estático por MI).
4. Terciopelo con una muestra (sin relieve falso) a más de 60 m.
5. Bancos de bruma y ondas del agua apagados.
6. Malla del terreno de 21.601 vértices (`SM_BreathValleyV2_SC`) y héroes un LOD abajo.
7. Cordilleras pintadas apagadas.

Topes de diseño: sin lazos ni arreglos en ningún Custom; ≤ 2 muestras de textura por píxel; cada píxel con una sola capa opaca;
ningún translúcido que no sea polvo; motas ≤ 0,7°. El instrumento se valida antes de creerle (control `t.MaxFPS 30`, dos pasadas
de línea de base), como ya hace `medir_lomas.sh`.

---

## 5. Plan de construcción

### 5.0 Reglas

- Las de `PLAN-ENTORNO-LOMAS.md` §4.0, y además:
- **Respaldo antes de empezar**: copiar `VR_Test/Content/SoulCharger/EntornoLomas/` a
  `VR_Test/Saved/ClaudeScripts/EntornoLomas/backup_v1/` (está sin commitear: es la única copia de la v1).
- **Se trabaja sobre `Test_EntornoLomas`** (no hay copia de nivel: los Blueprints son compartidos y la v1 queda en las capturas
  H0-H7 y en el respaldo).
- **Antes de recolocar las lomas**, leer sus transforms y compararlos con `lomas.json`. Si alguno difiere, lo movió Beltrán:
  anotarlo y preguntar antes de pisarlo.
- **No se borra ningún actor de la v1.** Los 10 actores `BP_Loma_SC` se reusan (tabla §3.7). Lo temporal que el agente coloque
  (el valle de control de V1) lo retira el propio agente. Contar actores antes y después de cada tanda.
- **Ningún cambio de grafo ni de variables en los Blueprints hasta V9.** Hasta ahí solo: materiales nuevos, valores de
  instancia, datos del CDO (`Mats`, `PalData`) y la MPC.
- Cada Custom se arma y se compila fuera de Unreal con `tools/entorno_lomas/build_codes.py` (dxc, fxc, glslc) y se anota su
  cuenta de instrucciones antes de pegarlo.
- No empaquetar ni instalar sin la orden de Beltrán. Capturas de cada hito, también al teléfono. Sin agentes en paralelo.

### 5.1 Qué sale y qué entra

| Sale (se apaga, no se borra) | Entra |
|---|---|
| `Tufts` en todas las lomas (`bTufts` false) y `M_LomaTuft_SC` | `Lomas_Terreno` (`SM_LomasTerreno_SC` + `MI_LomasValle_SC`) |
| `Mirror` en todas (`bMirror` false) | `Lomas_Polvo` y `Lomas_Polen` (dos `BP_ValleyLife_SC`) |
| Los materiales de la v1 en `Mats[0..4]` del CDO de `BP_Loma_SC` | `MI_LomaSatin_SC`, `MI_LomaVelvetA_SC`, `MI_LomaVelvetB_SC`, `MI_LomaVein_SC`, `MI_LomaSand_SC` en esos mismos 5 lugares |
| `M_LomaSky_SC` en el componente `Sky` del director | `MI_LomaSkyV2_SC` |
| El agua del cielo y la isla plana | La laguna del terreno y el mirador |
| Botón GRASS | Botón ATMOS (V9) |

Los assets de la v1 que quedan sin uso (`M_LomaPasto_SC`, `M_LomaTuft_SC`, `SM_LomaTufts_SC`, `T_Lomas_Grass_Text`…) no se
borran: se listan en el tracker para que Beltrán decida.

### 5.2 Hitos

Poses de captura fijas, desde el ojo (0, 0, 520): **frente** (yaw 0, pitch −4), **izquierda** (−70), **derecha** (70), **atrás**
(180), **abajo-frente** (pitch −25), y el **recorte de ~40°** de `hoja_comparacion.py` para comparar con H4. Capturas en
`docs/entorno-lomas/caps/V<n>_*.png`.

| Hito | Qué se hace | Entrega y verificación |
|---|---|---|
| **V0** Modelo | Respaldo. `lomas_model.py` aprende el campo de `valley_model.py`, la niebla integrada, la laguna y el ojo a 5,2 m. Se afinan `lomas_v2.json`, `HillSeed` y la laguna: que la orilla lejana cierre contra colinas, que 1-2 colinas salgan del agua, que la superficie del mirador en (0, 0) esté a 400 ± 2 cm con pendiente < 3°, y que ninguna velocidad vertical pase de 0,5°/s | `V0_previa_4_paletas.png`, `V0_arriba.png`, `V0_siluetas_360.png` |
| **V1** Control | Subir el asiento (PlayerStart, panel y `BP_SeqRig_SC`: +220 cm, los tres juntos). Ocultar las lomas y el cielo de la v1. Colocar **temporalmente** un `BP_BreathValley_SC` original (`bShadow` false, z = 400) y `BP_ValleyLife_SC` | `V1_breath_original_*.png` (5 poses): es la columna "valle original de Breath" de la comparación final y el control positivo (si aquí no se ve como en Breath, el problema es del nivel, no de lo que viene) |
| **V2** Terreno con paleta | `SM_LomasTerreno_SC`, `M_LomasValle_SC` (borrador A sin laguna ni rizaduras), `MI_LomasValle_SC`, `M_LomaSkyV2_SC` sin cordilleras, `AtmP` y `LandP` en la MPC, `PalData` con la niebla nueva. Retirar el valle temporal | 4 paletas × frente y atrás. Recorte × 2 del horizonte: la unión terreno-cielo no se ve. **Primera foto para Beltrán: "el mundo de Breath con las cuatro paletas"**. Si la dirección no convence, se para aquí |
| **V3** Héroes | Recolocar las 10 lomas (`lomas_v2.json`), espejos y flecos apagados, `Shape.x` 1, hundidas. Materiales de la v1 con la **cola nueva** (borrador B) | 5 poses en P1. Recorte × 2 de cada base: ninguna punta, ninguna línea de unión |
| **V4** Materiales | Terciopelo, satén, veta y arena con rizaduras (borradores C). `Mats[0..4]` del CDO | Por familia: desde el asiento y a 30 m, P1 y P3. Time-lapse de 10 cuadros moviendo la cámara 10 cm: nada centellea |
| **V5** Laguna | Rama de agua y orilla en el terreno; banda húmeda en la arena | Frente y abajo-frente en las 4 paletas; time-lapse (las ondas se mueven, la orilla cercana está quieta) |
| **V6** Atmósfera | Polvo con `MI_LomaDust_SC`, polen, bancos de bruma, cordilleras pintadas. Rayos solo como A/B | Par con y sin atmósfera (misma pose). Time-lapse del polvo. `V6_rayos_AB.png` |
| **V7** Luz que esculpe | Sombra larga en la falda de los héroes (borrador B2), con switch estático | Par con y sin, en P2 (sol a 10°) |
| **V8** Movimiento | Amplitudes y períodos de §3.8 | Time-lapse 10 × 4,6 s: mirador 0 % de píxeles cambian, héroes cercanos poco, campo y anillo 15-40 %, cielo alto 1-2 % |
| **V9** Cierre | Con un nivel neutro abierto: botón ATMOS (`PanelDo` 5 alterna `DbgCut` 0/5), perillas `AtmP`/`LandP` al director, renombrar `Wobble`/`ShallowW`. `DbgCut` v2 y `medir_lomas.sh`. Tracker, `_INDEX.md`, `MAPA-DEL-PROYECTO.md`, `CATALOGO.md` | **`V2_comparacion.png`**: por paleta, tres columnas lado a lado: **antes** (recorte de H4) · **v2** · **valle original de Breath** (V1). PIE sin errores, log `LOMAS PERF`. Sin commit, sin APK |

`DbgCut` v2 (por `TimeP.y`, sin tocar grafos): 0 todo · 1 sin héroes · 2 píxel del terreno plano · 3 píxel de héroes plano ·
4 vértice barato de héroes · 5 sin atmósfera (niebla 0, polvo colapsado) · 6 cielo plano · 7 todo oculto ·
8 terreno colapsado (vértice).

### 5.3 Borradores de material

Son borradores: se compilan y se verifican con `build_codes.py` antes de pegarlos. `FSky` es el struct de
`tools/entorno_lomas/hlsl/sky_struct.hlsl`, sin cambios. Guardar en `tools/entorno_lomas/hlsl/v2/`.

**A. `LomasTerrenoPS`** (reemplaza a `ValleyPS` en `M_LomasValle_SC`). Se quitan `Part`, `PerfMode`, la rama de cielo, la luna,
la sombra del metaball y las entradas de la capa viva. Los colores entran desde `MPC_EntornoLomas` (salida RGBA del nodo de
colección; gotcha 646). Escalares del MI: `SlopeDark` 1,2 · `CrestLight` 0,2 · `Sheen` 0,28 · `SheenW` 0,3 · `SheenBack` 0,35 ·
`FamDir` · `RipLen` 26 · `RipAmt` 0,22 · `RipFar` 2200 · `HoleR` 600 (se puede subir hasta donde el mirador tape seguro) · `DitherAmt` 1,5.

```hlsl
// VI1 = (dh/dx, dh/dy, h, hf) · LPi = posicion local · CamL = hacia la camara, local · Dist
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
float r2 = dot(LPi.xy, LPi.xy);
if (TimeP.y == 2.0 || r2 < HoleR * HoleR) { return SandLit + dith; }      // banco, y bajo el mirador (nunca se ve)
float Tt = View.GameTime + TimeP.x;
float3 V = normalize(CamL);
float3 dv = -V;
// ---- laguna: dentro de la mascara organica y bajo la cota ShoreH (la orilla sigue las curvas de nivel)
float2 lq = (LPi.xy - Isle.xy) * Isle.zw;
float lm = 1.0 - dot(lq, lq) + 0.18 * sin(3.1 * lq.x + 1.3) * sin(2.3 * lq.y + 0.7);
float wet = smoothstep(0.0, max(WaterP2.y, 1e-3), lm) * (1.0 - smoothstep(0.0, max(LandP.w, 1.0), VI1.z));
float2 rn = float2(0.0, 0.0);
[branch] if (wet > 0.002)
{
  float ra = WaterP.z * saturate(1.0 - Dist / max(WaterP2.x, 1.0));
  float2 rp = LPi.xy / max(WaterP.w, 1.0);
  rn = ra * float2(sin(6.2831853 * (0.8 * rp.x + 0.6 * rp.y) + 0.9 * Tt),
                   sin(6.2831853 * 1.7 * (0.9 * rp.y - 0.5 * rp.x) - 0.7 * Tt));
}
// ---- niebla de Breath (distancia + altura integrada) con bancos que derivan
float fog = 0.0;
[branch] if (Dist > FogP.x && TimeP.y != 5.0)
{
  float Hf = max(FogP.w, 1.0);
  float z1 = max(VI1.z, 0.0);
  float z0 = max(VI1.z + V.z * Dist, 0.0);
  float e0 = exp(-z0 / Hf);
  float dz = z1 - z0;
  float Fh = e0;
  if (abs(dz) > 1.0) { Fh = Hf * (e0 - exp(-z1 / Hf)) / dz; }
  float bank = 1.0 + AtmP.y * sin(LPi.x * 0.00021 + 0.13 * Tt) * sin(LPi.y * 0.00017 - 0.09 * Tt);
  fog = FogP.z * (1.0 - exp(-(Dist - FogP.x) * (1.0 / max(FogP.y, 1.0) + bank * Fh / max(FogP.y * AtmP.x, 1.0))));
}
// ---- cielo: UNA evaluacion. Sirve de destino de la niebla y de reflejo del agua (direccion espejada, con las ondas)
float3 sky = SkyHorizon;
[branch] if (fog > 0.0 || wet > 0.002)
{
  float3 d = normalize(float3(dv.xy + rn, abs(dv.z)));
  float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
  FSky S;
  sky = S.Col(d, SkyZenith, SkyMid, SkyHorizon, SunGlow, sh, SkyP.x, SkyP.y, SkyP.z, 0.0, SkyHorizon, 0.0);
}
// ---- suelo: el modelo de ValleyPS, con la pareja sombra/luz elegida por familia
float3 N = float3(-VI1.x, -VI1.y, 1.0);
[branch] if (Dist < RipFar)                                                 // rizaduras del llano, solo cerca
{
  float2 rd = float2(0.8, 0.6);
  float ph = dot(LPi.xy, rd) / RipLen + 1.6 * sin(dot(LPi.xy, float2(-0.6, 0.8)) / (7.0 * RipLen));
  N.xy += RipAmt * (1.0 - Dist / RipFar) * cos(6.2831853 * ph) * rd;
}
N = normalize(N);
float k = saturate((dot(N, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)) * saturate(1.0 - SlopeDark * (1.0 - N.z));
float r = sqrt(max(r2, 1.0));
float fam = saturate(0.5 + LandP.x * dot(LPi.xy / r, FamDir.xy) + LandP.y * sin(r / max(LandP.z, 1.0)));
float hf = saturate(VI1.w);
float t = hf * hf * (3.0 - 2.0 * hf);                                        // en el llano manda la arena
float3 cS = lerp(SandShadow, lerp(GrassARoot, GrassBRoot, fam), t);
float3 cL = lerp(SandLit, lerp(GrassATip, GrassBTip, fam), t);
float3 col = lerp(cS, cL, k);
col = lerp(col, cL, CrestLight * hf * hf);
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 + 0.5 * dot(dv, SunDir.xyz));
col = lerp(col, lerp(GrassARim, GrassBRim, fam), saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * (1.0 - fog)));
// ---- agua y orilla humeda
float f1 = 1.0 - saturate(-dv.z);
float f2 = f1 * f1;
float3 w = lerp(WaterBody, sky, WaterP.x + (1.0 - WaterP.x) * f2 * f2 * f1);
w = lerp(w, WaterShallow, WaterP2.z * (1.0 - smoothstep(0.0, 0.35, lm)) * (1.0 - f2));
col *= 1.0 - 0.18 * smoothstep(-2.0 * WaterP2.y, 0.0, lm) * (1.0 - wet);    // arena humeda junto al agua
col = lerp(col, w, wet);
return lerp(col, sky, fog) + dith;
```

Meta de costo: no más instrucciones que `ValleyPS` (se le quitan ~45 de cielo, luna y sombra). En el vértice, `DbgCut` 8:
`ValleyHeightVS` devuelve un desplazamiento que lleva todos los vértices al mismo punto.

**B. Cola común de los héroes** (reemplaza a `loma_ps_tail.hlsl`; desaparece la rama del espejo). `h` es la altura normalizada
de la loma (`Qh.z`), `n` su normal, `V` hacia la cámara, `WP`/`CP` en mundo (llano en z = 0).

```hlsl
// la falda se funde con la arena del terreno: mismo modelo de luz, mismos colores -> sin linea de union
float3 sand = lerp(SandShadow, SandLit, saturate((dot(n, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)));
col = lerp(sand, col, smoothstep(0.0, max(BaseBlend, 1e-3), h));
col *= 1.0 - ShadowAmt * Qh.w * (1.0 - 0.6 * smoothstep(0.0, 0.5, h));     // sombra larga (B2), mas fuerte en la falda
float fog = 0.0;
float3 sky = SkyHorizon;
[branch] if (Dist > FogP.x && TimeP.y != 5.0)
{
  float Hf = max(FogP.w, 1.0);
  float z1 = max(WP.z, 0.0);
  float z0 = max(CP.z, 0.0);
  float e0 = exp(-z0 / Hf);
  float dz = z1 - z0;
  float Fh = e0;
  if (abs(dz) > 1.0) { Fh = Hf * (e0 - exp(-z1 / Hf)) / dz; }
  fog = FogP.z * (1.0 - exp(-(Dist - FogP.x) * (1.0 / max(FogP.y, 1.0) + Fh / max(FogP.y * AtmP.x, 1.0))));
  float3 d = normalize(float3(-V.xy, abs(V.z)));
  float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
  FSky S;
  sky = S.Col(d, SkyZenith, SkyMid, SkyHorizon, SunGlow, sh, SkyP.x, SkyP.y, SkyP.z, 0.0, SkyHorizon, 0.0);
}
return lerp(col, sky, fog) + dith;
```

La cabeza común cambia una línea: la luz base de cada familia pasa a ser
`k = ndl * saturate(1.0 - SlopeDark * (1.0 - n.z))` con `Wrap` 0,3, y se usa para **interpolar** entre el color de sombra y el
de luz de la familia.

**B2. Sombra larga, en `LomaNrm`** (vértice; switch estático `bLongShadow`). Dos evaluaciones más de `Pos()` hacia el sol; el
resultado viaja en `Qh.w`.

```hlsl
// Lq = cuanto se mueve q por cada cm de mundo hacia el sol (horizontal). tanEl = SunDir.z / |SunDir.xy|
float2 Sxy = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
float2 Lq = float2(dot(Sxy, AxU.xy) / dot(AxU.xy, AxU.xy), dot(Sxy, AxV.xy) / dot(AxV.xy, AxV.xy));
float tanEl = SunDir.z * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
float t1 = 0.12 * length(AxU.xy);
float t2 = 0.32 * length(AxU.xy);
float pa, pb;
L.Pos(q + t1 * Lq, C, AxU, AxV, Hcm, Apex, Shape, UndA, UndB, Rim, phA, phB, pa);
L.Pos(q + t2 * Lq, C, AxU, AxV, Hcm, Apex, Shape, UndA, UndB, Rim, phA, phB, pb);
float s1 = (Hcm * (pa - p) - t1 * tanEl) / max(0.25 * t1 * tanEl, 1.0);
float s2 = (Hcm * (pb - p) - t2 * tanEl) / max(0.25 * t2 * tanEl, 1.0);
float shade = saturate(max(s1, s2));                                         // 1 = la loma tapa el sol desde este punto
```

Es por vértice y se interpola: la sombra sale suave por construcción. Solo cae sobre la propia malla del héroe (por eso la
huella es 25 % más grande que la loma). Con `Shape.x` = 1, `Pos()` ya vale 0 fuera del disco unidad.

**C. Píxel de cada familia** (lo que va entre la cabeza y la cola).

```hlsl
// TERCIOPELO  C0 Root . C1 Tip . C2 Rim (A) . C3..C5 (B)
// FamA = (tamano de mata cm, alargado, relieve, moteado) . FamB = (borde, borde de frente, fundido de silueta, 0 = A / 1 = B)
float2 uvC = float2(Qh.x * length(LU.xyz), Qh.y * length(LV.xyz) * FamA.y) / max(FamA.x, 1.0);
float2 dxC = ddx(uvC), dyC = ddy(uvC);
float2 sU = normalize(float2(dot(SunDir.xy, LU.xy), dot(SunDir.xy, LV.xy)) + 1e-5);
float m0 = Texture2DSampleGrad(Tex, TexSampler, uvC, dxC, dyC).b;
float m1 = Texture2DSampleGrad(Tex, TexSampler, uvC + 0.07 * sU, dxC, dyC).b;
float emb = (m0 - m1) * FamA.z * saturate(1.0 - Dist / 9000.0);              // relieve de las matas, se apaga a 90 m
float tip = saturate(0.5 + FamA.w * (m0 - 0.5) + 0.35 * (h - 0.5));
float3 Root = lerp(C0, C3, FamB.w), Tip = lerp(C1, C4, FamB.w), Rim = lerp(C2, C5, FamB.w);
float3 col = lerp(Root, Tip, saturate(0.12 + 0.88 * k * lerp(0.65, 1.0, tip) + emb));
float r1 = 1.0 - ndv;
float r2 = r1 * r1;
float back = saturate(0.5 - 0.5 * dot(V, SunDir.xyz));
col = lerp(col, Rim, saturate(FamB.x * r2 * r2 * lerp(FamB.y, 1.0, back)));
col = lerp(col, SkyHorizon, FamB.z * r2 * r2 * r2 * r2);                      // la silueta se funde

// VETA  C0 VeinBase . C1 VeinLine . C2 SkyMid      FamA = (numero de vetas, deformacion, ancho, relieve)
float2 uvV = float2(Qh.x * length(LU.xyz), Qh.y * length(LV.xyz)) / 2500.0;
float wv = Texture2DSampleGrad(Tex, TexSampler, uvV, ddx(uvV), ddy(uvV)).g;
float phv = FamA.x * Qh.z + FamA.y * (wv - 0.5) + 0.6 * Qh.x;
float fw = max(fwidth(phv), 1e-4);
float sv = abs(frac(phv) - 0.5);                                              // 0 en el centro de la veta
float line_ = 1.0 - smoothstep(FamA.z - fw, FamA.z + fw, sv);
line_ *= saturate(0.5 * FamA.z / fw);                                         // lejos, la veta se apaga en vez de centellear
float3 col = lerp(C0 * 0.55, lerp(C0, C1, line_), saturate(0.15 + 0.85 * k + FamA.w * line_ * (k - 0.5)));

// ARENA  C0 SandShadow . C1 SandLit      FamA = (largo de rizadura cm, cantidad, fin del fundido cm, parches)
float4 ta = Texture2DSampleGrad(Tex, TexSampler, WP.xy / 900.0, ddx(WP.xy / 900.0), ddy(WP.xy / 900.0));
float ra = FamA.y * saturate(1.0 - Dist / max(FamA.z, 1.0)) * lerp(1.0 - FamA.w, 1.0, ta.b);
float2 rd = float2(0.8, 0.6);
float ph = dot(WP.xy, rd) / max(FamA.x, 1.0) + 1.6 * sin(dot(WP.xy, float2(-0.6, 0.8)) / (7.0 * FamA.x)) + 2.0 * ta.g;
float3 n2 = normalize(n + ra * (cos(6.2831853 * ph) + 0.3 * cos(12.566371 * ph)) * float3(rd, 0.0));
float k2 = saturate((dot(n2, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)) * saturate(1.0 - SlopeDark * (1.0 - n.z));
float3 col = lerp(C0, C1, k2);
```

El satén conserva el cuerpo de `ps_saten.hlsl`; cambia `lerp(C0, C1, ndl) * hb` por `lerp(C0, C1, k)` y la muestra de estría
se apaga a más de 60 m.

**D. Cielo v2** (`SkyPS_body.hlsl` sin `tW`, `X0`, `ruv`, `rn`, `refl`, `shal`, `fw`, la mezcla con el agua ni la línea
`lerp(c, FogCol, …)` del horizonte). Se agrega, después de `S.Col`:

```hlsl
// cordilleras pintadas: dos perfiles sobre el circulo del horizonte, sin atan (funciones de cos y sin del azimut)
[branch] if (dv.z < 0.14 && dv.z > 0.0)
{
  float2 hz = dv.xy * rsqrt(max(dot(dv.xy, dv.xy), 1e-8));
  float rA = 0.078 + 0.020 * sin(9.0 * hz.x + 2.0 * hz.y) + 0.012 * sin(14.0 * hz.y - 5.0 * hz.x + 1.3) + 0.006 * sin(23.0 * hz.x + 0.7);
  float rB = 0.052 + 0.016 * sin(7.0 * hz.y + 3.0 * hz.x + 2.1) + 0.010 * sin(17.0 * hz.x - 4.0 * hz.y);
  float wa = 0.0012;                                                          // ~1,5 px: el canto no dentea
  c = lerp(c, lerp(c, Mid * 0.8, 0.08), AtmP.w * smoothstep(rA + wa, rA - wa, dv.z));
  c = lerp(c, lerp(c, Mid * 0.7, 0.14), AtmP.w * smoothstep(rB + wa, rB - wa, dv.z));
}
```

El anillo lejano tapa el horizonte hasta ~2,5°; por eso los perfiles llegan a 4,5° y 6,6°. Si no asoman lo suficiente: `FarBase` 2600 →
1800 en `MI_LomasValle_SC`. Rayos (`AtmP.z`): dentro de `FSky.Col` no; se suman aquí y en el terreno como un factor del
resplandor, solo si Beltrán elige la variante con rayos.

**E. Polvo** (`M_LomaDust_SC`, duplicado de `M_ValleyDust_SC`). Tres cambios y nada más: `ColLit` y `ColDim` desde la MPC
(`SunGlow`, `CloudCol`); la dirección del sol de `DustVS` desde `SunDir` en lugar de `SunAz`/`SunEl`; y `DbgCut` 5 o 7 →
alfa 0 (los quads con alfa < 0,002 ya colapsan). Verificar con `get_properties` que el override de `DustMesh` en la instancia
sobrevive al Construction Script y al PIE (con el valle de V4 no sobrevivía). Si no: que el director haga `SetMaterial` al
arrancar (patrón `AwBootAir`) y aceptar que en el editor el polvo se ve con los colores de Breath.

### 5.4 Perillas que quedan para Beltrán

| Dónde | Qué |
|---|---|
| Cada `BP_Loma_SC` (mover, rotar, escalar; `Height`, `Shape`, `Rim`, `Apex0`, `UndA/B`, `Family`) | La composición |
| `BP_EntornoLomas_SC`: `Palette`, `FogStart`, `FogMax`, `HFogFall`, `Wrap`, `Isle`, `RippleAmt/Size/Fade`, `MorphSpeed` | Paleta, bruma, laguna, movimiento |
| `MPC_EntornoLomas`: `AtmP`, `LandP` (al director en V9) | Bruma baja, bancos, rayos, cordilleras, reparto de familias, cota de la orilla |
| `MI_LomasValle_SC` | Las 36 perillas del valle de Breath (colinas, lejos, oleaje) |
| `MI_LomaVelvetA/B`, `Satin`, `Vein`, `Sand` (`FamA`, `FamB`, `BaseBlend`, `ShadowAmt`) | El carácter de cada material |
| `Lomas_Polvo`, `Lomas_Polen` (`A-Vida`, `B-Rafagas`) y sus MI | Cantidad, tamaño y ritmo del aire |

---

## 6. Riesgos y dudas abiertas

| Riesgo | Qué hacer |
|---|---|
| **Nada de este entorno está medido en el Quest**, tampoco la v1 | El estimado alto pasa de 8 ms. Cuando Beltrán pida el APK: `medir_lomas.sh` con los cortes v2, dos poses, y los recortes de §4 en orden |
| `BP_ValleyLife_SC` sin rig ni valle | Su tracker dice que las tres referencias son opcionales; se confirma en V1 (PIE sin `Accessed None`, `VIDA: lista`). Si no arranca solo: un componente de polvo propio con las mismas mallas y material |
| La niebla espesa puede apagar las paletas (todo pastel) | Por eso la bruma es baja (cimas limpias) y `FogStart` 25 m. P3 va con aire claro. Se juzga en V2, antes de invertir en materiales |
| El terciopelo puede leerse como "piedra pómez" y no como pelo | El borde y el fundido de silueta hacen el trabajo; el relieve es secundario. Captura por familia en V4 y, si no convence, bajar `FamA.z` antes de tocar otra cosa |
| Altura del asiento (5,2 m sobre el llano) | Pendiente suave y continua, sin borde brusco. Si incomoda: bajar el mirador a 2,5-3 m (la laguna pierde presencia) |
| Uniones héroe-terreno fuera del llano (los medios caen sobre colinas del campo) | A esa distancia la niebla de la base las tapa (≥ 0,5). Revisar con recorte × 2 en V3 |
| El terreno se dibuja antes que los héroes y se sombrea debajo | `HoleR` bajo el mirador; medir el sobredibujo con `DbgCut` 1 contra 0 |
| Aliasing de vetas y rizaduras con la cabeza en movimiento | Los fundidos por `fwidth` y por distancia están en los borradores; solo se juzga en el visor |
