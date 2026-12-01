# Plan: Entorno Lomas · prueba de entorno detallado para Quest 3 (2026-11-21)

> **Qué es:** el análisis de dirección de arte y técnico, y el plan de construcción, de una prueba de entorno nueva
> (lomas surreales tipo SixNFive / Surface 2020) para ver si un entorno más detallado, con texturas y paletas trabajadas,
> corre bien en el Quest 3 standalone. **Solo el entorno**: sin metaball, sin respiración, sin etapa.
> **Pedido:** Beltrán, 2026-11-21. **Referencias:** `docs/entorno-lomas/ref/sixnfive_2..5.webp`.
> **Para quién:** el agente que construye con el MCP `unreal` (este documento no usó el MCP: nada de esto está construido).
> **Datos de las paletas para los scripts:** [`paletas.json`](paletas.json) (hex y lineal).

---

## 0. Resumen de decisiones

| Tema | Decisión | Por qué |
|---|---|---|
| Estructura | **Una malla por loma** (9 lomas + la isla del asiento), cada una con el material de **una** familia. No un disco único con un "mega material" | Cada píxel corre solo el shader corto de su familia (en el Adreno un shader se paga por sus registros, no por la rama que corre: gotcha 645). Las lomas detrás del usuario se descartan por frustum. Y cada loma es un actor que Beltrán mueve y escala mirando |
| Relieve y morphing | Altura **analítica en el vertex shader**, normal recalculada con 2 vecinos en el vértice, luz por píxel. La receta del valle de Breath y de Alma Lab | Es lo que hoy anda a 72 fps. El color por vértice (V3 de Attracting) y la normal por `ddx`/`ddy` (V2) ya fallaron |
| Agua | **Mundo espejo**: cada loma se dibuja otra vez con Z invertida bajo el plano del agua, y la mitad baja de la esfera del cielo dibuja el cielo reflejado con la "superficie" del agua calculada en el shader. **Sin plano de agua, sin translúcidos, sin capturas** | Reflejo exacto en estéreo, que sigue el morphing, con **una sola capa opaca por píxel**. Cuesta vértices (baratos aquí), no fill-rate |
| Materiales | 4 familias opacas y unlit: **satén** (brillo anisótropo analítico), **pasto o terciopelo** (hebra por textura + borde de pelusa), **veteado** (vetas que siguen las curvas de nivel) y **arena lisa**. Una textura de detalle RGBA compartida | 1 o 2 muestras de textura por píxel y 60-110 instrucciones |
| Pelo de verdad | **No como base.** Flecos de mechones de geometría opaca en 2 lomas (hito 6) y 2 cascarones enmascarados en una loma solo como experimento medido | Cascarones = sobredibujo sobre una escena fill-rate bound |
| Cielo y niebla | Degradado analítico de 3 colores + resplandor + cirros de una textura; niebla por distancia y altura dentro de cada material. Sin `SkyAtmosphere`, sin `ExponentialHeightFog`, sin volumétricos | El mismo cielo tiene que servir para el reflejo y para el color de la niebla; las paletas no son físicas |
| Paletas | 4 preajustes en `MPC_EntornoLomas`, que escribe `BP_EntornoLomas_SC`; perilla `Palette` en Details y botones en el visor | Cambiar de paleta = escribir ~22 colores una vez, sin tocar materiales |
| Presupuesto | Escena completa **≤ 8,0 ms** de GPU (`App=`), o sea **≤ 4,3 ms sobre el piso de 3,7 ms** de una escena vacía (Alma Lab). Estimado: 2,7-4,7 ms | Deja ≥ 3,5 ms para una etapa dentro de los 11,5 ms recomendados |
| Nivel | Nuevo: `/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas`. No es copia de `Test_Breath` | Copiar Breath arrastra el ensayo, el rig y el metaball. No se toca nada de Breath, `Core/` ni `Config/` |

---

## 1. Análisis visual de las referencias

La página del proyecto (sixnfive.com, Surface Wallpapers 2020) solo trae el contexto del encargo y los créditos (Ezequiel Pini,
con Joan Garcia Pons en CGI; dirección creativa de Samuel Clarke en Microsoft); no describe técnica ni paleta. Los nombres de
archivo de sus 11 imágenes sugieren las variantes *platinum*, *sandstone*, *ice blue* y *black*: **las paletas salen de los
acabados de un producto** (aluminio anodizado, tela tipo Alcantara, negro mate). Es una inferencia, pero explica la lógica de
las imágenes: cada loma es una **muestra de material**, no un accidente geográfico.

### 1.1 Qué las hace funcionar

1. **Pocas formas, grandes.** De 3 a 5 lomas por imagen, cada una con una sola curva larga en S. No hay detalle de forma:
   todo el detalle es de superficie.
2. **Una loma, un material.** El contraste no es de geometría sino de acabado: pasto seco contra satén contra pasto frío
   (ref. 2); negro veteado contra pasto blanco contra pasto dorado (ref. 4); duna lisa contra pasto gris contra roca (ref. 5).
3. **Los bordes entre materiales son siempre siluetas u orillas.** Nunca se ve dónde una loma "se apoya" sobre un suelo de
   otro material: o nace del agua, o su pie queda tapado por la cresta de la loma de adelante. Es la regla de composición
   más útil para nosotros, porque elimina las costuras y las mezclas de materiales dentro de una misma superficie.
4. **Silueta dura contra cielo blando.** El cielo es un degradado casi sin rasgos (un azul saturado arriba, casi blanco y
   tibio en el horizonte, algún cirro tenue). La cresta de cada loma es un borde nítido. Ese contraste de nitidez es lo que
   se lee como "real".
5. **Horizonte bajo y mucho cielo.** El primer borde de terreno aparece al 56-61 % de la altura de la imagen (medido): el
   cielo ocupa más de la mitad.
6. **Luz baja, lateral y blanda.** Sol a 15-25° de elevación, de costado. Casi sin sombras duras: el terminador es ancho
   y la sombra **tiene color** (el del cielo), nunca es negra. En el pasto la relación luz/sombra es de apenas 1,2-1,6 : 1
   (ref. 4: dorado en luz `#B39F80`, en sombra `#9B8A6D`). Una sola franja de sombra larga y suave cruza el primer plano
   (refs. 3 y 4).
7. **Paletas cortas.** Dos matices y neutros: el matiz de las lomas y su complementario apagado en el cielo. Saturación
   baja (10-35 %), valor alto, y **un** ancla oscura (el satén pizarra, las lomas negras, la roca). La ref. 3 agrega un
   acento mínimo de color puro (el arbusto rojo `#E44234`, menos del 0,1 % de la imagen).
8. **Perspectiva atmosférica sutil.** Las lomas lejanas tienden al color del horizonte, pero poco: la escena es nítida
   hasta el fondo. La niebla aquí es un velo, no un muro.
9. **Agua como espejo lechoso.** Refleja el cielo y las lomas casi sin distorsión, un poco desenfocada en vertical (ref. 5),
   con ondas muy chicas solo cerca de la orilla (ref. 2) y un tinte propio. La orilla es una curva orgánica.

**Los cuatro acabados, mirados de cerca:**

| Acabado | Qué se ve | Qué lo produce |
|---|---|---|
| **Satén** (loma pizarra, ref. 2) | Una banda de brillo larga y suave que baja por la arista de la duna, y estrías finísimas paralelas | Reflexión **anisótropa**: la superficie está "cepillada" en una dirección y el brillo se estira perpendicular a ella |
| **Pasto seco / pelo** (refs. 2, 3, 4) | Hebras peinadas pendiente abajo, puntas más claras que la base, mechones de tamaño irregular, y una **silueta peluda** | Millones de hebras reales con sombra propia. Lo que el ojo lee a más de 40 m: (a) estrías direccionales, (b) variación por mechones, (c) borde claro a contraluz, (d) la silueta irregular |
| **Veteado** (lomas negras, ref. 4) | Líneas tipo veta de madera o estrato que **siguen la forma** de la loma, oscuro sobre oscuro, visibles solo por un relieve mínimo | Un patrón de curvas de nivel deformadas, con un relieve que agarra la luz rasante |
| **Liso mate** (dunas de la ref. 5, arena de la ref. 3) | Degradado puro de luz, grano muy fino, alguna piedrita | Difuso suave; el detalle es el grano |

### 1.2 Colores medidos (promedio de 24 × 24 px; hex sRGB y lineal)

En el APK no hay tonemapper (`r.MobileHDR=False`): el valor **lineal** que sale del shader se codifica a sRGB y eso es lo
que se ve. Por eso se anotan los dos.

| Ref. | Zona | Hex | Lineal |
|---|---|---|---|
| **2** | cielo alto / medio / horizonte | `#9EC0E7` / `#B6D0EC` / `#F4F1F9` | (0,346, 0,533, 0,801) / (0,471, 0,632, 0,844) / (0,911, 0,880, 0,948) |
| | satén: sombra / base / banda de brillo | `#2F4058` / `#4E5F74` / `#637286` | — / (0,077, 0,115, 0,176) / (0,127, 0,170, 0,241) |
| | pasto seco | `#BD9A84` … `#C9AA95` | (0,511, 0,324, 0,234) … (0,590, 0,407, 0,302) |
| | pasto frío: sombra / luz | `#5A6E86` / `#6F849C` | (0,104, 0,158, 0,240) / (0,160, 0,235, 0,336) |
| | agua: media / cerca / reflejo de la loma | `#B0BAC9` / `#BFB7C2` / `#4F5F72` | (0,435, 0,497, 0,588) / (0,524, 0,477, 0,544) / (0,079, 0,115, 0,169) |
| **3** | cielo alto / medio / horizonte | `#9DB7DA` / `#D4C7CB` / `#F5DACC` | (0,339, 0,477, 0,703) / (0,665, 0,575, 0,602) / (0,920, 0,705, 0,610) |
| | lomas: sombra / luz | `#E49E7E` / `#EEAD8C` | (0,778, 0,342, 0,209) / (0,859, 0,420, 0,265) |
| | arena: luz / cerca / sombra larga | `#C0AAA1` / `#B9A9A5` / `#7E7D83` | (0,531, 0,404, 0,358) / (0,488, 0,397, 0,380) / (0,212, 0,205, 0,228) |
| | agua / reflejo de loma / acento | `#C0C7C9` / `#BA806D` / `#E44234` | (0,528, 0,575, 0,589) / (0,492, 0,218, 0,154) / — |
| **4** | cielo alto / medio / horizonte | `#BACCDB` / `#D2DBE0` / `#EDE9E6` | (0,493, 0,606, 0,711) / (0,651, 0,711, 0,747) / (0,853, 0,821, 0,797) |
| | loma negra: sombra / veta / cara en luz | `#131615` / `#252523` / `#272B2C` (hasta `#6D6E6C` en la cresta) | (0,007, 0,008, 0,008) / (0,019, 0,019, 0,017) / (0,021, 0,025, 0,026) |
| | pasto blanco | `#ADAEA8` … `#B6B3AC` | (0,419, 0,424, 0,394) … (0,471, 0,453, 0,417) |
| | pasto dorado: sombra / luz | `#94836A` / `#CEB793` | (0,300, 0,229, 0,145) / (0,617, 0,474, 0,294) |
| **5** | cielo alto / medio / horizonte / nube | `#769AC2` / `#B1BFD2` / `#DDDFE3` / `#E9EDF2` | (0,183, 0,326, 0,543) / (0,445, 0,523, 0,649) / (0,727, 0,738, 0,768) / (0,822, 0,850, 0,895) |
| | duna lisa / pasto gris / roca | `#C0C7D2` / `#8F9AA0` … `#B9C3CB` / `#606972` … `#707880` | (0,531, 0,571, 0,648) / (0,278, 0,323, 0,354) … / (0,119, 0,143, 0,171) … |
| | agua: media / cerca / reflejo | `#8D9DAC` / `#8497A5` / `#687A89` | (0,270, 0,340, 0,417) / (0,231, 0,312, 0,378) / (0,139, 0,195, 0,252) |

🔴 **Restricción del panel:** el Quest no distingue nada por debajo de 13/255. El negro de la ref. 4 (`#131615`) está justo
en ese piso: en el visor las vetas desaparecerían. Las familias oscuras se autoran más arriba (base ≥ `#232726`).

### 1.3 Las 4 paletas del test

Cada paleta llena las **mismas 22 ranuras** (así cualquier loma funciona con cualquier paleta). Entre paréntesis, el lineal.
P1-P4 salen de las refs. 2, 3, 4 y 5. El cénit es un poco más profundo que el borde superior de cada imagen, porque en VR
el cielo sigue hasta arriba. Mínimo de canal de toda la tabla: 35/255.

| Ranura | P1 · Laguna pizarra | P2 · Amanecer durazno | P3 · Carbón y oro | P4 · Hielo azul |
|---|---|---|---|---|
| `SkyZenith` | #8FB4E3 (0,275, 0,456, 0,768) | #8FAEDB (0,275, 0,423, 0,708) | #A9C0D4 (0,397, 0,527, 0,658) | #6A90BE (0,144, 0,279, 0,515) |
| `SkyMid` | #B6D0EC (0,468, 0,631, 0,839) | #D4C7CB (0,658, 0,571, 0,597) | #D2DBE0 (0,644, 0,708, 0,745) | #B1BFD2 (0,440, 0,521, 0,644) |
| `SkyHorizon` | #F4F1F9 (0,905, 0,880, 0,947) | #F5DACC (0,913, 0,701, 0,604) | #EDE9E6 (0,847, 0,815, 0,791) | #DDDFE3 (0,723, 0,738, 0,768) |
| `SunGlow` | #FBE9E4 (0,965, 0,815, 0,776) | #FFE3CF (1,000, 0,768, 0,624) | #F6EEDF (0,922, 0,855, 0,738) | #EEF1F6 (0,855, 0,880, 0,922) |
| `CloudCol` | #F7F6FB (0,930, 0,922, 0,965) | #F3E4E6 (0,896, 0,776, 0,791) | #F4F2EE (0,905, 0,888, 0,855) | #E9EDF2 (0,815, 0,847, 0,888) |
| `FogCol` | #EEEDF6 (0,855, 0,847, 0,922) | #F1D9D0 (0,880, 0,694, 0,631) | #E6E4E1 (0,791, 0,776, 0,753) | #D5DAE1 (0,665, 0,701, 0,753) |
| `WaterBody` | #A9B4C6 (0,397, 0,456, 0,565) | #BFC8CC (0,521, 0,578, 0,604) | #C3CCD2 (0,546, 0,604, 0,644) | #8496A6 (0,231, 0,305, 0,381) |
| `WaterShallow` | #C2B6BC (0,539, 0,468, 0,503) | #C9B3AC (0,584, 0,451, 0,412) | #BDB6A8 (0,509, 0,468, 0,392) | #9FACB8 (0,347, 0,412, 0,479) |
| `SatinShadow` | #36445A (0,037, 0,058, 0,102) | #6F4F5E (0,159, 0,078, 0,112) | #25292D (0,018, 0,022, 0,026) | #43546B (0,056, 0,089, 0,147) |
| `SatinBase` | #4E5F74 (0,076, 0,114, 0,175) | #9A6F78 (0,323, 0,159, 0,188) | #3A3F44 (0,042, 0,050, 0,058) | #5F738C (0,114, 0,171, 0,262) |
| `SatinHi` | #A9B8CC (0,397, 0,479, 0,604) | #EFC9C0 (0,863, 0,584, 0,527) | #9BA3AA (0,328, 0,366, 0,402) | #C6D2E0 (0,565, 0,644, 0,745) |
| `GrassARoot` | #A07C66 (0,351, 0,202, 0,133) | #CF8463 (0,624, 0,231, 0,125) | #8F7C60 (0,275, 0,202, 0,117) | #7C8990 (0,202, 0,250, 0,279) |
| `GrassATip` | #D6B8A2 (0,672, 0,479, 0,361) | #F0B596 (0,871, 0,462, 0,305) | #D2BA94 (0,644, 0,491, 0,296) | #BCC7CE (0,503, 0,571, 0,617) |
| `GrassARim` | #F1DDCB (0,880, 0,723, 0,597) | #FFD9BF (1,000, 0,694, 0,521) | #F0E2C4 (0,871, 0,760, 0,552) | #E6EDF2 (0,791, 0,847, 0,888) |
| `GrassBRoot` | #50637A (0,080, 0,125, 0,195) | #B9897F (0,485, 0,250, 0,212) | #97968F (0,309, 0,305, 0,275) | #8A9BB0 (0,254, 0,328, 0,434) |
| `GrassBTip` | #8FA4BA (0,275, 0,371, 0,491) | #E3BDB0 (0,768, 0,509, 0,434) | #CFCCC3 (0,624, 0,604, 0,546) | #C2CEDC (0,539, 0,617, 0,716) |
| `GrassBRim` | #C7D6E6 (0,571, 0,672, 0,791) | #F8E1D8 (0,939, 0,753, 0,687) | #F2F0EA (0,888, 0,871, 0,823) | #EAF0F6 (0,823, 0,871, 0,922) |
| `VeinBase` | #2B3440 (0,024, 0,034, 0,051) | #4A3A44 (0,069, 0,042, 0,058) | #232726 (0,017, 0,020, 0,019) | #5A636C (0,102, 0,125, 0,150) |
| `VeinLine` | #4B596B (0,070, 0,100, 0,147) | #7A5F68 (0,195, 0,114, 0,138) | #3E4443 (0,048, 0,058, 0,056) | #7D8791 (0,205, 0,242, 0,283) |
| `SandShadow` | #9D9AAC (0,337, 0,323, 0,412) | #8B8892 (0,258, 0,246, 0,287) | #A19E98 (0,356, 0,342, 0,314) | #98A4B6 (0,314, 0,371, 0,468) |
| `SandLit` | #CFC6CC (0,624, 0,565, 0,604) | #C8B4AD (0,578, 0,456, 0,418) | #D9D3C6 (0,694, 0,651, 0,565) | #C6CDD8 (0,565, 0,611, 0,687) |
| `Accent` | #D9826B (0,694, 0,223, 0,147) | #E2452F (0,760, 0,059, 0,028) | #C9A24B (0,584, 0,361, 0,070) | #2F4A6B (0,028, 0,069, 0,147) |

- Además de los colores, cada paleta trae 6 escalares (también en `paletas.json`): `SunAz`, `SunEl`, `GlowAmt`, `FogDist`, `CloudAmt` y `MinRefl`
  (cuánto espejo es el agua de cerca). Valores de partida: P1 (75°, 18°, 0,5, 900 m, 0,25, 0,45) · P2 (60°, 10°, 0,8,
  700 m, 0,35, 0,40) · P3 (95°, 16°, 0,35, 1200 m, 0,10, 0,50) · P4 (110°, 22°, 0,3, 800 m, 0,45, 0,55).
- Una quinta paleta opcional, **"Malva de Breath"**, con los colores del valle actual (`ColLit` `#B0C0EE`, `ColSheen`
  `#EEE2F5`, horizonte `#CED1EC`): sirve de puente para comparar con lo que ya está aprobado.

---

## 2. Cómo lograrlo en Quest

**Reglas que valen para todo** (aprendidas y medidas en este proyecto):
- Opaco y unlit. Cero luces, cero translúcidos apilados, cero post-proceso. La luz se calcula en el material.
- Lo que deforma va en el **vértice**; al píxel le llega la normal interpolada y hace solo el sombreado.
- Ruido por **textura con mipmaps**, nunca por hash calculado en un material que llena la vista (el Hall bajó a 42 fps).
- `MFPM_Full_MaterialExpressionOnly` en todos los materiales: hay distancias de más de 65.504 cm, y el hash del tramado
  da NaN en fp16.
- Sin listas indexadas en lazos (12 fps en el Adreno). Sin `atan2`, `asin`, `acos` ni `pow` de exponente variable por
  píxel. Las ramas que agrupan zonas enteras llevan `[branch]`, y **ninguna muestra de textura va dentro de una rama**.
- Nunca sumar colores: solo interpolar (sin tonemapper, lo que pasa de 1 se quema).
- Cada perilla de medición es un **escalar** (`DbgCut`), no un static switch. En un material con texturas, el corte del
  banco solo ahorra si las muestras usan `Texture2DSampleGrad` con las derivadas calculadas **antes** del corte; si no, el
  compilador aplana la rama y el estado "píxel plano" mide lo mismo que el completo.

### 2.1 Lomas: malla, morphing y normal

**Malla.** Un disco unidad (radio 100 cm, plano, z = 0) generado como una **grilla N × N llevada al círculo con el mapeo
concéntrico** (Shirley-Chiu): quads parejos, sin polo ni abanico central, y el borde cae exacto sobre el círculo. No lleva
UV ni normales útiles: el shader calcula todo desde `LocalPosition.xy / 100`. Seis assets diminutos:
`SM_LomaDisc_<N>_SC` con N = 97, 65, 49, 33, 25 y 17 (9.409, 4.225, 2.401, 1.089, 625 y 289 vértices).

**LOD.** El usuario está sentado: la distancia a cada loma no cambia. El LOD se elige **una vez por loma** según su
distancia (tabla de la §4.4), sin cambios en vivo ni saltos. El espejo de cada loma usa la malla de la mitad de lado.

**Cuántos vértices:** 46.500 en total (≈ 90.000 triángulos), contando los espejos. Lo que queda detrás del usuario se
descarta por frustum, así que mirando al frente corren unos 40.000. Referencia: el valle de Breath son 21.600
(Test_Breath a 72) y el de Attracting V4, 41.300 (72 con todo lo demás encendido).

**Forma (por loma, en coordenadas de huella `q` dentro del disco unidad).** La loma es un actor: su posición, su giro en yaw
y su escala X/Y **son** la huella. El Construction Script empuja al material el centro y los dos semiejes en mundo
(`C`, `AxU`, `AxV`), y la altura va aparte en cm (`Height`), porque el WPO se suma en mundo y no se escala con el actor
(gotcha 166).
1. **Casquete:** `b = 1 − |q|²`. Vale 0 en el borde con pendiente finita: la loma corta el agua en una orilla nítida.
2. **Cima corrida:** `qa = q − Apex · b`. Mueve la cima sin mover el borde: da la asimetría de duna.
3. **Arista de duna:** una "carpa" suavizada sobre una línea de cresta curva (`Shape`), para la loma de satén.
4. **Huella orgánica:** el borde se deforma con un **mapa armónico** (`q · (1 + a₂·Re(q²) + a₃·Re(q³))`). Es un polinomio:
   sin trigonometría y suave en el centro. La orilla deja de ser una elipse.

**Morphing (lo que pidió: "lentamente ondulando y haciendo morphing").** Todo es **multiplicativo sobre el casquete**, así
que el borde sigue en z = 0 y la orilla nunca se despega del agua:

| Movimiento | Qué hace | Período | Amplitud |
|---|---|---|---|
| Onda viajera (`UndA`) | Una ondulación recorre la loma a lo largo: la línea de cresta "repta" | 22-34 s por loma | 12-16 % de la altura |
| Onda estacionaria (`UndB`) | Un vientre que sube y baja en su lugar, cruzado a la anterior | 17-29 s | 6-10 % |
| Deriva de la cima (`Apex`) | La loma se inclina y se recuesta | 37 y 53 s (coprimos) | ±0,12 de la huella |
| Huella (`Rim`) | La orilla cambia despacio | 61-89 s | ±0,05 |

- **Se tiene que notar.** En Breath, períodos de 31-83 s con pocos grados quedaron por debajo de lo perceptible y hubo que
  duplicar la velocidad. Aquí la loma principal (46 m de alto a 199 m), con un período de 30 s, sube y baja ±1,85° con un
  pico de **0,39°/s** (unos 10 px/s en el visor) y sus rasgos se corren de lado a ~2,3°/s. Con 22 s: 0,53°/s y ~3,1°/s.
- **Confort.** La isla del asiento y todo lo que esté a menos de 15 m **no se mueve** (regla del valle). Perilla global
  `MorphSpeed`: el director integra un desfase de tiempo (`TimeOfs`), como `SwellTimeOfs` en el valle, para que cambiar la
  velocidad no haga saltar la fase.
- **Sin parpadeo:** todo es analítico y continuo; no hay ruido de celdas (el `Noise` de textura en un WPO da terrazas:
  gotcha 287).
- **Anclado al mundo:** cada onda vive en las coordenadas de huella de **su** loma, fijas en el mundo. Nada depende de la
  cámara ni de la pantalla (lo único en espacio de pantalla es el tramado, que es estático). El tiempo se reduce con `frac`
  antes de cada `sin` y se lee de `View.GameTime` dentro del Custom: así también se anima en el editor sin Play.

**Normal.** El vertex shader evalúa la posición en el punto y en **2 vecinos** (`q + δ` en cada eje) y hace el producto
cruz, como `M_AlmaLab_SC`. La luz sigue la forma en cada cuadro sin derivar nada a mano. Costo: 3 o 4 evaluaciones por
vértice de una función de unas 45 operaciones con 2 `sin`. Si al medir pesa, se pasa a gradiente analítico (palanca, §5).

**Un solo campo para todo** (criterio de Beltrán del 09-07): la altura normalizada `p` y la coordenada de huella `q` viajan
al píxel por `VertexInterpolator`, y de ahí salen **también** el peinado del pasto, la curva de las vetas y el degradado de
color base → cima. La textura se ancla a `q` (sin desplazar: gotcha 285) y se deforma un poco con `p`, así las vetas y las
hebras acompañan a la loma cuando cambia.

**Límites.** Malla plana con WPO: `PositiveBoundsExtension` y `NegativeBoundsExtension` = (40, 40, 12000) en cada asset
(gotcha 134: `BoundsScale` no sirve en una malla plana). `ObjectPositionWS` no se usa (devuelve el centro de los límites,
gotcha 646): el centro lo empuja el Blueprint.

### 2.2 Material por loma

Base común de las 4 familias (misma cola de código): luz *wrap* (`(N·L + w)/(1 + w)`, w 0,35-0,6), sombra **con color**
(interpolar de `…Shadow` a `…Base`, nunca a negro), cimas un poco más claras y base un poco más oscura por `p` (contacto
con el agua), niebla, reflejo (si es el espejo) y tramado.

| Familia | Técnica | Texturas | Instrucciones (meta) |
|---|---|---|---|
| **Satén** | Brillo **anisótropo analítico** tipo Kajiya-Kay: `T` = dirección del cepillado proyectada sobre la superficie, `sinTH = √(1 − (T·H)²)`, y **dos lóbulos de tope plano** (`exp(−x²)`, sin `pow`): uno ancho (la banda larga) y uno angosto (el filo). Las estrías: un canal de la textura con UV muy anisótropa (3 × 180 repeticiones) que modula el brillo ±15 % y el color ±4 % | 1 muestra | ≤ 90 |
| **Pasto / terciopelo** | Albedo de dos tonos (`Root` → `Tip`) según la hebra de la textura (estrías peinadas pendiente abajo) + variación por mechones (segunda muestra, 8 veces más grande) + **borde de pelusa**: `(1 − N·V)⁴`, más fuerte a contraluz, que aclara hacia `Rim` cerca de la silueta + sombra entre hebras al mirar de frente (`1 − FiberAO·(1 − hebra)·N·V`) | 2 muestras | ≤ 110 |
| **Veteado** | Vetas tipo madera sobre UV de huella con la V desplazada por `p` (**siguen las curvas de nivel**). El relieve no se calcula con `ddx`/`ddy`: la textura trae la derivada de la veta ya horneada en el canal A, y se multiplica por la componente de la luz a través de la veta | 1 muestra (+1 opcional a escala grande) | ≤ 70 |
| **Arena lisa** | Mate + grano fino (canal B a escala chica) + rizaduras de 8-12 cm como perturbación de la normal, **apagadas antes de los 25-30 m** | 1-2 muestras | ≤ 80 |

**Por qué UV proyectada desde la huella y no triplanar:** una loma es un campo de alturas con pendientes de hasta ~30°. La
proyección vertical estira como mucho 1/cos 30° = 1,15. El triplanar costaría 3 muestras por textura para resolver paredes
que aquí no existen.

**Pelo de verdad: qué entra y qué no.**

| Opción | Qué da | Costo | Veredicto |
|---|---|---|---|
| Solo superficie (tabla de arriba) | La lectura de pasto a más de 40 m: estrías, mechones, borde claro. La silueta queda lisa | El de la tabla | **Base** |
| **Flecos de geometría opaca** (`SM_LomaTufts_SC`: 2.000 mechones de 3 hojas triangulares por loma, plantados sobre la misma función de altura; más densos cerca de la orilla y la cima) | Silueta peluda de verdad, juncos en la orilla, hojas sueltas sobre el cuerpo. Bordes resueltos por MSAA, sin alfa | 18.000 vértices por loma con 1 evaluación de altura; relleno ≈ +14 % sobre la superficie de esa loma. Estimado **+0,3-0,6 ms** con 2 lomas | **Hito 6**, con perilla `TuftDensity` |
| 2-3 cascarones enmascarados con alpha-to-coverage | Paralaje real de pelo a media distancia | Cada cascarón vuelve a rellenar toda la loma, y el enmascarado estorba el descarte temprano. Estimado **+1,0-1,8 ms** con 3 lomas | Solo experimento A/B en **una** loma |
| Pelo con 16-32 cascarones, o tarjetas con alfa | El pelo de la referencia | 16-32 capas de sobredibujo sobre una escena fill-rate bound | **No** |
| Pasto de hojas a menos de 10 m | Pasto real cerca | A 1-5 m en estéreo se nota cada hoja; es lo que Beltrán rechazó en el campo de fur del 09-07 si el relieve no acompaña | **Se evita por composición**: cerca del usuario hay arena y agua, como en las refs. 2, 3 y 5 |

Honestidad: lo de SixNFive son hebras reales en un render offline. En el Quest se alcanza **la lectura** de pelo desde
~40 m en adelante, no la hebra individual de cerca.

### 2.3 Cielo

Una esfera de 1000 m (`/Engine/BasicShapes/Sphere` × 2000) con `bTreatAsBackgroundForOcclusion` (se dibuja al final: los
píxeles tapados por lomas no pagan el cielo). Es la receta del valle. La función `SkyColor(d)`:
- degradado de 3 colores (`SkyHorizon` → `SkyMid` → `SkyZenith`) por la elevación;
- resplandor hacia el sol cerca del horizonte (un producto punto elevado a la 4.ª con multiplicaciones);
- **cirros** de `T_LomaSky_SC` (canal R) con proyección plana `d.xy / (d.z + 0,12)`: convergen en el horizonte con
  perspectiva correcta, sin `atan2` y sin costura; derivan despacio con el viento;
- banco de nubes bajo (canal G) en una franja de 0-8° para la paleta P4.

Meta: ≤ 60 instrucciones y 1 muestra. `SkyAtmosphere` existe en móvil, pero cuesta sus LUT y no permite paletas no
físicas ni evaluar el reflejo con la misma función.

### 2.4 Niebla

Dentro de cada material: `fog = FogMax · (1 − e^(−(Dist − FogStart)/FogDist))`, atenuada con la altura
(`e^(−z/HFogFall)`), y `col = lerp(col, FogCol, fog)`. Es un velo: la loma más lejana (520 m) queda en ~0,3-0,5, no
desaparece. Un `exp` o dos por píxel. No hay niebla volumétrica (oficialmente no corre en Quest) ni `ExponentialHeightFog`.

### 2.5 Agua

| Opción | Cómo | Calidad | Costo |
|---|---|---|---|
| **W2 · Mundo espejo (elegida)** | Cada loma tiene un segundo componente con escala Z −1 y `MirrorSign` −1: la misma función de altura, hacia abajo. La mitad baja de la esfera del cielo evalúa `SkyColor` con la dirección reflejada. **No hay plano de agua.** La "superficie" es una función compartida `Water()`, que usan el cielo bajo y las lomas espejo: calcula el punto del plano z = 0 que atraviesa el rayo y aplica Fresnel artístico (`MinRefl`), tinte `WaterBody`, bruma de horizonte y bajío de arena con rizaduras junto a la isla | Reflejo **exacto**, con paralaje estéreo real, que sigue el morphing. El cielo reflejado sí se ondula (se perturba la dirección reflejada con la normal de las ondas); las lomas reflejadas no se pueden distorsionar por píxel: se les da un bamboleo por vértice que crece con la profundidad | Vértices: +35 % (los espejos usan la malla chica). Relleno: **una capa opaca por píxel**. `Water()` ≈ +25 instrucciones y 1 muestra en los píxeles de agua |
| W3 · W2 + plano translúcido | Un plano encima que pinta fondo de arena y ondas con alfa = 1 − reflectancia | Bajío y superficie más ricos cerca | +1 capa translúcida sobre ~35 % de la vista: estimado **+0,8-1,5 ms**. Solo experimento |
| W1 · Plano opaco con cielo analítico | El plano refleja solo el cielo | Faltan las lomas en el reflejo, que es justo lo que se ve en las referencias | El más barato; se ve mal |
| Textura de reflejo capturada una vez | Panorama horneado desde el ojo espejado | Válido para lomas quietas; **no sigue el morphing** y la simetría se rompe justo en la orilla, donde se mira | Barato; descartado por el morphing |
| `PlanarReflection` o `SceneCapture` en vivo | — | — | Redibuja la escena entera cada cuadro: no |

Detalles de W2 que hay que respetar:
- **La loma real termina exacto en z = 0** (por eso el casquete con borde en 0 y morphing multiplicativo). No hay geometría
  real bajo el agua que tape al espejo.
- **Luz del espejo:** misma cuenta con `L.z` invertida (equivale a ver la loma real desde el ojo reflejado).
- **Culling:** la escala Z negativa del componente invierte el orden de los triángulos; los materiales quedan de una cara.
- **Ondas chicas:** amplitud por `saturate(1 − distancia/RippleFade)` y por el ángulo rasante. Lejos, el agua es un espejo
  liso; así no hay patrones subpíxel.
- **Niebla del reflejo:** la distancia al punto espejado ya es el largo real del camino reflejado.
- **Composición "seca"** (ref. 4, sin agua): se ocultan los espejos y se muestra un disco de suelo opaco de la familia arena
  (hito 7, opcional).

### 2.6 Detalle rico sin aliasing

| Clase | Riesgo aquí | Cura |
|---|---|---|
| Silueta de malla | Crestas contra el cielo, flecos | MSAA 4x (lo que hay). Los flecos se ensanchan con la distancia para no bajar de ~1,5 px |
| Textura en ángulo rasante | Estrías del satén y del pasto vistas casi de canto | Mipmaps + anisotropía + trilineal: `TEXTUREGROUP_World` ya está sobrescrito con `MipFilter=linear` en el perfil del Quest 3, y `r.MaxAnisotropy` vale 16. La escala se autora por loma para que la estría más fina mida 2-3 px en su punto más cercano |
| Patrón analítico (rizaduras, ondas) | Moiré a distancia | Fundido explícito: desaparece antes de que su período baje de ~4 px |
| Brillo especular | Chispas | Solo lóbulos anchos; ningún brillo fino |
| Promedio de mipmaps | Que el color medio cambie cuando la textura se promedia | La textura siempre entra como modulación centrada (`tex − 0,5`) |
| Bandas de 8 bits | Cielo, agua y niebla son degradados enormes y pálidos | Tramado estático R2 o hash sobre `SvPosition` al final de cada shader, `DitherAmt` 1,5 (el del valle). `DitherTemporalAA` no sirve (no hay TAA) |
| Compresión | Bloques de ASTC en ruido suave | Mirarlo en el visor; si se nota, la textura de detalle va sin comprimir (1024² RGBA = 5,6 MB con mips) |

### 2.7 Texturas (2, procedurales, hechas offline con numpy)

- **`T_LomaDetail_SC`**, 1024², RGBA, lineal (sRGB apagado), con mipmaps, periódica:
  - R = hebra / estría (ruido filtrado anisótropo por FFT, como `gen_sand_texture.py`);
  - G = vetas (`sin` de una coordenada deformada con ruido fractal, con número entero de ciclos);
  - B = manchas y mechones (ruido de varias octavas);
  - A = derivada de las vetas a través de la veta (centrada en 0,5).
- **`T_LomaSky_SC`**, 1024², RGBA, lineal, con mipmaps, periódica: R = cirros · G = cúmulos · BA = normal de las ondas.
- Generador: `tools/entorno_lomas/gen_loma_textures.py`. No se bajan texturas de terceros.

---

## 3. Presupuesto y medición

### 3.1 Metas

| Concepto | Meta | Referencia |
|---|---|---|
| GPU de la app (`App=` de VrApi), escena completa | **≤ 8,0 ms** (ideal ≤ 7,0) | Alma Lab con la escena vacía: 3,7 ms · V6: 9,3 ms · recomendado por tramo: 11,5 ms · cuadro a 72 Hz: 13,9 ms |
| Entorno solo (escena − piso de 3,7 ms) | **≤ 4,3 ms** | Valle de Breath: estimado 1,2-2,5 ms |
| FPS | 72 sostenidos, MSAA 4x, `HMDRenderTarget` 125, foveación 0 | La configuración actual del proyecto, sin tocar `Config/` |
| Draw calls | ≤ 30 (21 de base: 10 lomas × 2 + cielo) | Meta: 700-1000 |
| Vértices / triángulos | ≤ 50.000 / ≤ 95.000 de base; ≤ 90.000 / ≤ 110.000 con flecos en 2 lomas | Meta: 1,3-1,8 M de triángulos |
| Instrucciones de píxel | cielo ≤ 60 · agua ≤ 110 · satén ≤ 90 · pasto ≤ 110 · veteado ≤ 70 · arena ≤ 80 | `ValleyPS`: 162 líneas, 44 entradas, a 72 fps |
| Muestras de textura por píxel | ≤ 2 | — |
| Capas sombreadas por píxel | 1,0 de diseño; ≤ 1,3 medido con el sobredibujo entre lomas | — |

### 3.2 Estimado por pieza (sin medir: son cuentas, no datos)

| Pieza | Cobertura | Estimado |
|---|---|---|
| Cielo (mitad alta) | ~35 % de los píxeles | 0,4-0,6 ms |
| Agua (cielo bajo + `Water()`) | ~30 % | 0,8-1,2 ms |
| Lomas y sus reflejos (píxel) | ~15-25 % | 0,6-1,0 ms |
| Isla (arena, cerca) | 10-20 % al mirar abajo | 0,3-0,6 ms |
| Vértices (46.500 × 3-4 evaluaciones × 2 vistas + binning) | — | 0,5-1,0 ms |
| Sobredibujo entre lomas | — | 0,1-0,3 ms |
| **Total base** | | **2,7-4,7 ms** |
| Flecos en 2 lomas (hito 6) | | +0,3-0,6 ms |
| Experimentos: cascarones en 1 loma · plano de agua translúcido | | +0,4-0,6 ms · +0,8-1,5 ms |

### 3.3 Cómo se mide

- **APK propio:** variante `entornolomas` (§4.7). Development, no Shipping.
- **Un solo instrumento, dentro de una sesión.** `BP_EntornoLomas_SC` tiene la variable `DbgCut` y la cambia en vivo un
  comando de consola por adb (`set BP_EntornoLomas_SC_C DbgCut N`, con `android.intent.action.RUN`), como en Attracting V4.
  Los estados se alternan cada ~20 s, ida y vuelta: comparten pose y temperatura.

| `DbgCut` | Qué apaga | Qué mide la resta |
|---|---|---|
| 0 | nada | la escena |
| 1 | las lomas y sus espejos (ocultos) | lomas completas = 0 − 1 |
| 2 | solo los espejos | reflejo de lomas = 0 − 2 |
| 3 | píxel de las lomas plano (color liso + tramado, sale al principio) | píxel de lomas = 0 − 3 |
| 4 | morphing y normal (vértice barato) | vértices = 3 − 4 |
| 5 | flecos | flecos = 0 − 5 |
| 6 | cielo y agua planos | cielo + agua = 1 − 6 |
| 7 | todo oculto | piso de la app (comparar con los 3,7 ms de Alma Lab) |

- **Banderas de arranque** en `UECommandLine.txt` (receta de Alma Lab: `GetCommandLine` + `ParseParam`): `-LomasNoMorph`,
  `-LomasNoMirror`, `-LomasNoTufts`, `-LomasMsaa2`, `-LomasCycle` (cambia de paleta sola cada 40 s). En Git Bash, con
  `MSYS_NO_PATHCONV=1`. El archivo se borra al terminar.
- **Script:** `tools/entorno_lomas/medir_lomas.sh`, copia adaptada de `tools/obra_v6/medir_v6.sh` (arranque, guardias,
  visor sin nadie, `logcat` filtrado, tabla) y de `VR_Test/Saved/ClaudeScripts/AttractWorlds/medir_cortes.sh` (los cortes
  en vivo). No se reescriben: se copian y se cambia el paquete y el comando.
- **Se lee `App=` en ms, no solo los FPS**: un costo de vértice se esconde mientras los FPS estén clavados en 72.
- **Dos poses**, con el visor fijo en un soporte: mirando al horizonte y mirando ~35° hacia abajo (agua + isla). El costo
  de una escena fill-rate bound depende de hacia dónde se mira.
- **La línea de base son dos pasadas.** Su separación es la resolución del instrumento: una resta menor que eso no se
  informa como costo.
- **Guardia de saturación:** si todos los estados quedan en una franja pegada a 13,9 ms, o un estado que dibuja menos mide
  más, el instrumento no mide costo. Se repite con la carga subida por igual (`HMDRenderTarget` 150).
- **Control positivo del canal:** `t.MaxFPS 30` primero; si los FPS no bajan a 30, los comandos no están llegando.

---

## 4. Plan de construcción (para el agente con el MCP)

### 4.0 Reglas del proyecto que aplican aquí

1. Leer antes: `SKILL.md` de `unreal-vr`, `docs/REGLAS-DE-ORO.md`, y los trackers `BP_BreathValley_SC.md`,
   `BP_AlmaLab_SC.md` y `BP_AttractWorld_SC.md` (las secciones de V3 y V4: ahí está lo medido).
2. **No tocar** `Test_Breath`, `BP_BreathValley_SC`, `M_BreathValley_SC`, `Core/`, `VR_Test/Config/` ni la Obra. Todo es
   nuevo, dentro de `/Game/SoulCharger/EntornoLomas/`.
3. Antes de cada `load_level`: mirar si el nivel abierto tiene cambios sin guardar; si los tiene, preguntar. No cambiar de
   nivel si Beltrán tiene uno abierto trabajando.
4. Cambios de estructura de un Blueprint (variables, funciones, componentes) con `Test_QuestCtrl` abierto, no con el nivel
   donde está colocado.
5. Scripts de `execute_tool_script` con `try/except BaseException` y resultado a un json. Datos largos (HLSL, specs) leídos
   de disco con `AssetTools.read_file`. Contar actores antes y después de cada tanda.
6. `StopPIE` antes de compilar, importar o guardar. Una textura que cambia se importa con nombre nuevo (gotcha 649).
7. Reusar los constructores que ya existen, sin reescribirlos: `tools/bp_fuentes/AttractWorlds/` (`gen_materials.py` →
   `spec_*.json` → `mat_builder.py` / `upd_customs.py`; `bp_builder.py`) y `tools/alma_lab/unreal/` (`writer_mcp.py`,
   `build_almalab.py`, `cap_almalab.py`).
8. Fuentes en `tools/entorno_lomas/` (copia de trabajo en `VR_Test/Saved/ClaudeScripts/EntornoLomas/`).
9. **No empaquetar ni instalar sin la orden de Beltrán.** Mientras tanto: capturas de cada hito (y al teléfono, según la
   regla de fotos de avance). Sin agentes en paralelo.
10. Al terminar: tracker `blueprints/BP_EntornoLomas_SC.md`, fila en `_INDEX.md`, y entradas en `docs/MAPA-DEL-PROYECTO.md`
    y `docs/CATALOGO.md`. Sin commit hasta que Beltrán lo pida.

### 4.1 Assets

| Asset (`/Game/SoulCharger/EntornoLomas/…`) | Qué es | Cómo se hace |
|---|---|---|
| `Maps/Test_EntornoLomas` | El nivel | Nuevo y vacío. `PlayerStart`, GameMode y World Settings **leídos de `Test_AlmaLab`** (el nivel mínimo que ya se empaquetó bien), no supuestos |
| `Meshes/SM_LomaDisc_{97,65,49,33,25,17}_SC` | Discos de grilla concéntrica, radio 100 cm, planos | `tools/entorno_lomas/gen_loma_meshes.py`, con `gen_breath_valley.py` de plantilla (Blender sin interfaz → FBX en metros con `apply_unit_scale`). Sin colisión, sin UV de lightmap, sin Nanite. Verificar con `get_bounds` y la cuenta de vértices; poner las extensiones de límites |
| `Meshes/SM_LomaTufts_SC` (hito 6) | 2.000 mechones × 3 hojas; la raíz de cada uno (en coordenadas de huella) y su semilla van en UV1 y UV2 | Mismo script; plantilla: `gen_valley_dust.py` |
| `Textures/T_LomaDetail_SC`, `T_LomaSky_SC` | §2.7 | `gen_loma_textures.py` → PNG → `TextureTools.import_file`. sRGB apagado, `TEXTUREGROUP_World`, mips del grupo |
| `Materials/MPC_EntornoLomas` | Estado global: 22 colores de la paleta, `SunDir`, niebla, agua, la huella de la isla para el bajío (`IsleC`, `IsleInvR`), `TimeScale`, `TimeOfs`, `DbgCut` | Los materiales la leen con `CollectionParameter` |
| `Materials/M_LomaSaten_SC`, `M_LomaPasto_SC`, `M_LomaVeta_SC`, `M_LomaArena_SC` | Las 4 familias: mismos Custom de vértice, distinto Custom de píxel | Un generador (`gen_lomas_materials.py`) arma los 4 specs desde un solo HLSL común. Opaco, unlit, una cara, `MFPM_Full_MaterialExpressionOnly` |
| `Materials/MI_LomaPastoA_SC`, `MI_LomaPastoB_SC` y una MI por familia | `PastoA` y `PastoB` leen ranuras distintas de la paleta (`GrassA*`, `GrassB*`) | — |
| `Materials/M_LomaSky_SC` | Cielo (mitad alta) y agua (mitad baja) | Mismo generador; va sobre la esfera del motor |
| `Materials/M_LomaTuft_SC` (hito 6) | Flecos: opaco, unlit, dos caras; color de la raíz a la punta por la V | — |
| `Blueprints/BP_Loma_SC` | Una loma: componentes `Real` y `Mirror` (+ `Tufts`) | §4.3 |
| `Blueprints/BP_EntornoLomas_SC` | El director del entorno: paletas, sol, cielo, tiempo, medición | §4.5 |
| `Blueprints/BP_LomasPanel_SC` (hito 7) | Botones en el visor | Copia del patrón de `BP_AlmaLabPanel_SC` (botones `BP_ShareButton_SC` + láser `BP_SeqRig_SC`) |

### 4.2 Borradores de HLSL

Son borradores: antes de cablear, se validan con un modelo en numpy y se compilan con `dxc`/`fxc`, como `Valley_check.py`.
Las funciones auxiliares van dentro de un `struct` (un Custom es el cuerpo de una función).

**Vértice: posición de un punto de la huella** (común a `LomaWPO` y `LomaNrm`):
```hlsl
struct FLoma
{
  // q: punto del disco unidad. C, AxU, AxV: centro y semiejes de la huella en mundo (cm). Hcm: altura (negativa en el espejo).
  // Shape = (campana, curva de la cresta, filo de la cresta, cuánto de arista) · UndA/UndB = (kx, ky, -, amplitud)
  // Rim = (a2c, a2s, a3c, a3s) · phA = fase de la onda viajera (0..1) · phB = coseno de la estacionaria
  float3 Pos(float2 q, float3 C, float3 AxU, float3 AxV, float Hcm, float2 Apex, float4 Shape,
             float4 UndA, float4 UndB, float4 Rim, float phA, float phB, out float p)
  {
    float b   = 1.0 - dot(q, q);                       // casquete; SIN saturate: los vecinos del borde lo necesitan
    float2 qa = q - Apex * b;                          // cima corrida; en el borde (b = 0) no cambia nada
    float e   = 1.0 - dot(qa, qa);
    p = e * lerp(1.0, max(e, 0.0), Shape.x);           // 0 = casquete (orilla nítida) · 1 = campana (borde tangente)
    float s   = qa.y - Shape.y * sin(3.14159265 * qa.x);            // distancia a la línea de cresta, curvada
    float tent = saturate(1.0 - Shape.z * sqrt(s * s + 0.02));      // carpa suavizada
    p *= lerp(1.0, tent, Shape.w);
    float wA = sin(6.2831853 * frac(dot(q, UndA.xy) - phA));        // viajera
    float wB = sin(6.2831853 * frac(dot(q, UndB.xy))) * phB;        // estacionaria
    p *= 1.0 + UndA.w * wA + UndB.w * wB;              // multiplicativo: el borde sigue en 0
    float h2 = Rim.x * (q.x * q.x - q.y * q.y) + Rim.y * (2.0 * q.x * q.y);                     // Re(q^2)
    float h3 = Rim.z * (q.x * q.x * q.x - 3.0 * q.x * q.y * q.y)
             + Rim.w * (3.0 * q.x * q.x * q.y - q.y * q.y * q.y);                               // Re(q^3)
    float2 qw = q * (1.0 + h2 + h3);                   // huella orgánica (mapa armónico, sin trigonometría)
    return C + AxU * qw.x + AxV * qw.y + float3(0.0, 0.0, Hcm * p);
  }
};
```
**`LomaWPO`** (float3 → World Position Offset). Entradas: `LP` (LocalPosition), `WP` (Absolute World Position sin offsets),
los parámetros de la loma, y `TimeScale`, `TimeOfs` y `DbgCut` de la colección:
```hlsl
float Tt = View.GameTime * TimeScale + TimeOfs;        // TimeScale no se cambia en vivo: el director integra TimeOfs
float2 q = LP.xy * 0.01;
float k  = (DbgCut == 4.0) ? 0.0 : 1.0;                // banco: vértice barato
float phA = frac(Tt / max(UndT.x, 1.0) + Seed);
float phB = cos(6.2831853 * frac(Tt / max(UndT.y, 1.0) + Seed * 1.7));
float2 Apex = Apex0.xy + k * Apex0.zw * float2(sin(6.2831853 * frac(Tt / 37.0 + Seed)),
                                               sin(6.2831853 * frac(Tt / 53.0 + Seed * 2.3)));
FLoma F; float p;
float4 A = UndA; A.w *= k; float4 B = UndB; B.w *= k;
float3 P = F.Pos(q, C, AxU, AxV, Height * MirrorSign, Apex, Shape, A, B, Rim, phA, phB, p);
return P - WP;
```
**`LomaNrm`** (float3 → `VertexInterpolator`): las mismas líneas, más
`P1 = F.Pos(q + float2(0.01, 0), …)`, `P2 = F.Pos(q + float2(0, 0.01), …)` y
`return normalize(cross(P1 − P, P2 − P)) * MirrorSign;` (verificar el signo con una loma de prueba: la normal real apunta
hacia arriba). Un tercer interpolador lleva `float4(q, p, 0)`.

**Píxel: cola común** (niebla, espejo, tramado). `Dist` = distancia real al píxel; `WPz` = altura del píxel:
```hlsl
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);          // tramado estático (el de ValleyPS)
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (DbgCut == 3.0) { return ColBase + dith; }                           // banco: píxel plano
// ... color de la familia en "col" ...
float fog = FogMax * (1.0 - exp(-max(Dist - FogStart, 0.0) / max(FogDist, 1.0)))
          * exp(-abs(WPz) / max(HFogFall, 1.0));
col = lerp(col, FogCol, fog);
float graz = saturate(dot(V, float3(0.0, 0.0, 1.0)));                   // 0 = rasante
float f1 = 1.0 - graz; float f2 = f1 * f1;
float refl = MinRefl + (1.0 - MinRefl) * f2 * f2 * f1;                  // Fresnel artístico
float3 wet = lerp(WaterBody, col, refl * ReflKeep);
col = lerp(col, wet, saturate(-MirrorSign));                            // solo el espejo
return col + dith;
```
**Píxel: satén** (`BrushDir` = `AxU` normalizado):
```hlsl
float3 n = normalize(N);
float3 Ls = float3(SunDir.xy, SunDir.z * MirrorSign);
float3 T = normalize(BrushDir - n * dot(BrushDir, n));
float3 Hh = normalize(Ls + V);
float th = dot(T, Hh);
float sinTH = sqrt(saturate(1.0 - th * th));
float x1 = (1.0 - sinTH) / max(LobeW1, 1e-3);
float x2 = (1.0 - sinTH) / max(LobeW2, 1e-3);
float lobe = LobeA1 * exp(-x1 * x1) + LobeA2 * exp(-x2 * x2);
float ndl = saturate((dot(n, Ls) + Wrap) / (1.0 + Wrap));
float streak = Texture2DSample(Tex, TexSampler, Qh.xy * BrushUV).r - 0.5;      // BrushUV = (3, 180)
float3 col = lerp(SatinShadow, SatinBase, ndl) * (1.0 + GrainAmt * streak);
col = lerp(col, SatinHi, saturate(lobe * (0.35 + 0.65 * ndl) * (1.0 + BrushAmt * streak)));
```
**Píxel: pasto / terciopelo:**
```hlsl
float3 n = normalize(N);
float3 Ls = float3(SunDir.xy, SunDir.z * MirrorSign);
float ndv = saturate(dot(n, V));
float fib   = Texture2DSample(Tex, TexSampler, Qh.xy * FiberUV + float2(0.0, Comb * Qh.z)).r;   // la hebra sigue la forma
float clump = Texture2DSample(Tex, TexSampler, Qh.xy * ClumpUV).b;
float tip = saturate(0.7 * fib + 0.5 * clump + TipByHeight * (Qh.z - 0.5));
float3 alb = lerp(GrassRoot, GrassTip, tip);
float ndl = saturate((dot(n, Ls) + Wrap) / (1.0 + Wrap));
float3 col = lerp(alb * ShadowTint, alb, ndl);
col *= 1.0 - FiberAO * (1.0 - fib) * ndv;                      // sombra entre hebras, mirando de frente
float r1 = 1.0 - ndv; float r2 = r1 * r1;
float back = saturate(0.5 - 0.5 * dot(V, Ls));                 // a contraluz
col = lerp(col, GrassRim, saturate(RimAmt * r2 * r2 * lerp(RimBack, 1.0, back) * (0.4 + 0.6 * fib)));
```
**Píxel: veteado** (`n`, `Ls` y `ndl` como en el satén; `VeinAxis` = `AxV` normalizado):
```hlsl
float4 t = Texture2DSample(Tex, TexSampler, float2(Qh.x * VeinUV.x, Qh.y * VeinUV.y + VeinWarp * Qh.z));
float emb = (t.a - 0.5) * dot(Ls, VeinAxis) * Emboss;          // relieve horneado en la textura, no ddx/ddy
float3 col = lerp(VeinBase, VeinLine, saturate(t.g * VeinAmt)) * lerp(ShadowMul, 1.0, ndl) * (1.0 + emb);
```
**Cielo y agua (`M_LomaSky_SC`).** `dv` = dirección de la mirada; `E` = posición de la cámara:
```hlsl
struct FSky
{
  float3 Col(float3 d, float3 Zen, float3 Mid, float3 Hor, float3 Glow, float3 Sun, float MidEl, float GlowAmt,
             float GlowH, float cl, float3 CloudCol, float CloudAmt)
  {
    float z  = saturate(d.z);
    float t1 = saturate(z / max(MidEl, 1e-3));
    float t2 = saturate((z - MidEl) / max(1.0 - MidEl, 1e-3));
    float3 c = lerp(Hor, Mid, t1 * t1 * (3.0 - 2.0 * t1));
    c = lerp(c, Zen, sqrt(t2));
    float2 hz = d.xy * rsqrt(max(dot(d.xy, d.xy), 1e-8));
    float g = saturate(dot(hz, Sun.xy)); g *= g; g *= g;               // sin pow
    float ge = saturate(1.0 - z / max(GlowH, 1e-3));
    c = lerp(c, Glow, saturate(GlowAmt * g * ge * ge));
    return lerp(c, CloudCol, saturate(CloudAmt * cl * saturate(z * 8.0)));
  }
};
// cuerpo:
float up  = step(0.0, dv.z);
float tW  = E.z / max(abs(dv.z), 1e-4);                                 // distancia hasta el plano del agua
float2 X0 = E.xy + dv.xy * tW;                                          // punto del agua (solo vale con up = 0)
float rAmp = (1.0 - up) * RippleAmt * saturate(1.0 - tW / max(RippleFade, 1.0));
float2 rn = (Texture2DSample(SkyTex, SkyTexSampler, X0 / RippleSize + Wind2 * Tt).ba - 0.5) * rAmp;
float3 d  = normalize(float3(dv.xy + rn, abs(dv.z)));                   // arriba: la mirada; abajo: el reflejo ondulado
float cl  = Texture2DSample(SkyTex, SkyTexSampler, d.xy / (d.z + 0.12) * CloudScale + Wind * Tt).r;
FSky S; float3 c = S.Col(d, …, cl, …);
// agua: Fresnel artístico, cuerpo del agua, bajío junto a la isla y bruma de horizonte
float f1 = 1.0 - saturate(-dv.z); float f2 = f1 * f1;
float refl = MinRefl + (1.0 - MinRefl) * f2 * f2 * f1;
float3 w = lerp(WaterBody, c, refl);
float shal = saturate(1.0 - (length((X0 - IsleC.xy) * IsleInvR.xy) - 1.0) / max(ShallowW, 1e-3));
w = lerp(w, WaterShallow, shal * (1.0 - refl) * ShallowAmt);
return lerp(w, c, up) + dith;
```
Las dos muestras de textura quedan fuera de toda rama. `Tt` para el viento se reduce con `frac` sobre una UV periódica.

### 4.3 `BP_Loma_SC` (una loma)

- **Componentes:** `Real` (malla según `Lod`), `Mirror` (la malla de la mitad de lado, escala relativa (1, 1, −1)) y,
  si `bTufts`, `Tufts`. Sin colisión ni sombras.
- **Perillas** (instance-editable, mismo nombre que el parámetro del material; categorías sin espacios, gotcha 466):
  - `1-Forma`: `Family` (0 satén · 1 pasto A · 2 pasto B · 3 veteado · 4 arena), `Lod` (97/65/49/33), `Height` (cm),
    `Apex0`, `Shape`, `Rim`, `Seed`;
  - `2-Movimiento`: `UndA`, `UndB`, `UndT`, `bStatic` (la isla);
  - `3-Detalle`: las escalas de UV y las cantidades de su familia; `bMirror`, `bTufts`, `TuftDensity`.
- **Construction Script → `ApplyLook()`:** elige malla y MI por `Family`, crea los MID y empuja `C`, `AxU`, `AxV` (del
  transform del actor: posición, yaw, escala X e Y × 100), `Height`, `MirrorSign` (+1 / −1) y el resto. Se ve en vivo al
  mover o escalar el actor en el viewport.
- **Sin Tick.** El tiempo corre dentro del shader.
- 🔴 Un MID creado antes de que el material ganara un parámetro no lo honra: después de cambiar un material, recargar el
  nivel antes de juzgar.

### 4.4 Composición desde el asiento

Unidades en metros (× 100 para Unreal). X adelante, Y derecha. El agua es z = 0. El usuario está sentado sobre la isla, con
el piso de tracking en su cima (z = 1,8 m) y los ojos a ~3,0 m del agua. Sol de partida: azimut 75° (derecha), elevación 18°.

| Loma | Familia | Centro (x, y) | Distancia · azimut | Semiejes · yaw | Altura | Elevación de la cima | Malla (real / espejo) |
|---|---|---|---|---|---|---|---|
| Isla (asiento) | arena | (−2, 0) | — | 14 × 9 · 10° | 1,8 m, cima plana de 1,5 m de radio, **quieta** | — | 65 / 33 |
| L1 · la de satén | satén | (190, −60) | 199 m · −18° | 150 × 70 · 25° | 46 m | 12,2° | 97 / 49 |
| L2 · pasto cálido | pasto A | (55, −75) | 93 m · −54° | 70 × 45 · −20° | 14 m | 6,8° | 65 / 33 |
| L3 · pasto frío | pasto B | (150, 95) | 178 m · 32° | 90 × 60 · 15° | 22 m | 6,1° | 65 / 33 |
| L4 · la veteada | veteado | (330, 240) | 408 m · 36° | 220 × 120 · −30° | 85 m | 11,4° | 49 / 25 |
| L5 · duna lisa | arena | (300, −260) | 397 m · −41° | 200 × 110 · 35° | 60 m | 8,2° | 49 / 25 |
| L6 · fondo | pasto B | (520, 30) | 521 m · 3° | 260 × 90 · 5° | 40 m | 4,1° | 33 / 17 |
| L7 · atrás derecha | pasto A | (−120, 200) | 233 m · 121° | 120 × 80 · 40° | 30 m | 6,6° | 49 / 25 |
| L8 · atrás izquierda | veteado | (−220, −160) | 272 m · −144° | 160 × 90 · −15° | 48 m | 9,4° | 49 / 25 |
| L9 · lengua de arena | arena | (30, 40) | 50 m · 53° | 28 × 16 · 60° | 3,5 m | 0,6° | 65 / 33 |

- **Por qué estas escalas.** Las referencias están tomadas con teleobjetivo (lomas de ~6° de alto llenan un quinto de la
  imagen). En el visor (campo de ~96° vertical) esas mismas proporciones se verían diminutas. Para que se sienta **vasto**
  sin que se venga encima, las cimas principales quedan a 11-12° y las demás entre 4° y 9°. El valle de Breath llega a ~8°.
- **Línea de horizonte:** el agua llega hasta el infinito y se funde con el cielo en la bruma. Queda a la altura de los
  ojos, como en las referencias.
- **Regla de composición:** toda loma nace del agua o de detrás de otra. L2 tapa el pie izquierdo de L1 (el encuadre de la
  ref. 2). Mirando al frente se ven a la vez satén, pasto cálido y pasto frío.
- **Cerca del usuario solo hay arena y agua.** El pasto empieza a 50 m.
- Los valores de la tabla son el punto de partida: después Beltrán mueve y escala los actores mirando, y **sus valores de
  instancia pasan a ser los finales**.

### 4.5 `BP_EntornoLomas_SC` (director y perillas)

- **Componentes:** `Sky` (esfera × 2000, `bTreatAsBackgroundForOcclusion`, sin colisión).
- **Perillas** (instance-editable):
  - `1-Paleta`: **`Palette`** (0-3), `PaletteFade` (segundos del fundido entre paletas, 6), `bCycle`, `CycleEvery` (40 s);
  - `2-Luz`: `SunAz`, `SunEl`, `Wrap`, `GlowAmt` (si `bSunFromPalette` está apagado, mandan estas);
  - `3-Cielo`: `MidEl`, `GlowHeight`, `CloudAmt`, `CloudScale`, `WindSpeed`;
  - `4-Niebla`: `FogStart`, `FogDist`, `FogMax`, `HFogFall`;
  - `5-Agua`: `MinRefl`, `ReflKeep`, `RippleAmt`, `RippleSize`, `RippleFade`, `ShallowW`, `ShallowAmt`;
  - `6-Movimiento`: `MorphSpeed` (1 = lo autorado), `bMorph`;
  - `9-Medicion`: `DbgCut`, `MsaaStage` (0 = no tocar · 2 = MSAA 2x mientras el nivel vive; vuelve a 4 en `EndPlay`).
- **Datos de las paletas:** arreglos de `LinearColor` y de floats en el CDO (`PalColors`: 4 × 22; `PalScalars`: 4 × 6),
  cargados desde `paletas.json` con un script (el MCP no edita structs: por eso arreglos paralelos y no un struct).
- **`ApplyPalette()`** (Construction Script y en vivo): escribe los 22 colores y los escalares en `MPC_EntornoLomas`. En
  Play, `StepPalette` interpola entre la paleta anterior y la nueva durante `PaletteFade`.
  - ⚠ Verificar primero que escribir la colección desde el Construction Script se vea en el editor sin Play. Si no se ve,
    el respaldo es un script (`aplicar_paleta.py N`) que cambia los valores por defecto de la colección.
- **`StepTime`** (Tick): `TimeOfs += dt · (MorphSpeed − 1)` → colección. `TimeScale` queda fijo en 1.
- **`BootFlags`** (BeginPlay): lee las banderas de la línea de comandos (§3.3). **`StepCut`:** aplica `DbgCut` (oculta
  componentes o escribe el escalar en la colección).
- **En el visor (hito 7):** `BP_LomasPanel_SC` con botones `PALETTE 1`-`4`, `MORPH` (velocidad 1 / 2 / 0) y `GRASS`
  (flecos). Textos en inglés, como textura.

### 4.6 Orden, hitos y verificación

Cada hito termina con capturas en `docs/entorno-lomas/caps/` y se le muestran a Beltrán. Las capturas se toman con
`CaptureViewport` pasando el transform **dentro** de `captureTransform` (si no, devuelve un cuadro rancio), desde el ojo
(0, 0, 300 cm). El editor en *Preview Rendering Level → Android Vulkan* para juzgar color y leer instrucciones.

| Hito | Qué se construye | Verificación (qué se mira y contra qué) |
|---|---|---|
| **H0 · Modelo** (sin Unreal) | `tools/entorno_lomas/lomas_model.py`: la función de altura, la composición vista de arriba y un panorama de siluetas desde el asiento; hoja de muestras de las 4 paletas. Compilar los HLSL con `dxc` | Siluetas contra las referencias; borde en z = 0 exacto para todo t; velocidad angular ≤ 0,6°/s; modelo = HLSL |
| **H1 · Cielo y agua** | Mallas, texturas, `MPC_EntornoLomas`, `M_LomaSky_SC`, nivel, director con `ApplyPalette` | 4 capturas (una por paleta) del cielo y el espejo solos. Horizonte sin costura; sin bandas en un recorte ×2 del degradado; control: `DitherAmt` 0 muestra las bandas |
| **H2 · Lomas lisas** | `BP_Loma_SC`, vértice completo, familia arena en todas; colocar las 10 según la §4.4 | Siluetas y escala contra las refs. · simetría real/espejo en la orilla (recorte ×2) · time-lapse de 10 cuadros cada 4,6 s con Realtime: % de píxeles que cambian en la franja de lomas, y **0 %** en la isla y el cielo alto (control) · mirar a 45° y 180° |
| ➜ **Primera medición en el Quest** (con la orden de Beltrán) | Variante `entornolomas`, `medir_lomas.sh` | Dos pasadas de base + cortes 1, 2, 4 y 7. Si vértices + cielo + agua ya pasan de 3 ms, se ajusta **antes** de seguir |
| **H3 · Familias** | Satén, pasto, veteado, detalle de la arena | Por familia: recorte del **elemento** ×2 junto al recorte de la referencia (la banda del satén de la ref. 2, el pasto de la 4, las vetas de la 4, la duna de la 5). Captura rasante para ver aliasing |
| **H4 · Paletas** | Las 4 completas, fundido, ciclo | **Hoja de comparación** (`hoja_comparacion.py`): referencia a la izquierda, captura con encuadre y campo parecidos (FOV ~35°) a la derecha, y debajo los colores medidos de las mismas zonas. Más una vista ancha tipo visor por paleta |
| **H5 · Atmósfera** | Niebla afinada, cirros, banco de nubes, ondas, bajío, bamboleo del reflejo; opcional: la sombra larga (2-3 elipses analíticas dentro de `Water()`) | Lomas lejanas contra el horizonte; el agua cerca de la isla |
| **H6 · Pelo** | Flecos en L2 y L3. Experimentos A/B: 2 cascarones en L2; plano de agua translúcido | Recorte de la silueta con y sin flecos; cada experimento con su número del Quest antes de decidir |
| **H7 · Visor** | Panel de botones; la composición seca (opcional) | Pasada de Beltrán. Medición completa (§3.3) con las 4 paletas |

Se detiene y se consulta si: una familia no se parece después de dos intentos (a la segunda hipótesis se instrumenta, no se
prueba una tercera perilla), o la medición de H2 no entra.

### 4.7 Variante de APK

- En `tools/unreal/empaquetar_obra.py`:
  `VARIANTES["entornolomas"] = dict(pkg="com.almadigital.entornolomas", nombre="Entorno Lomas", carpeta="Android_EntornoLomas", maps=["/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas"], mapa_inicio="/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas.Test_EntornoLomas", quest=True)`
  (igual que `almalab`).
- En `tools/unreal/instalar_quest.ps1`: agregar `entornolomas` al `ValidateSet` y su rama (paquete, carpeta, marca
  `seconds to LoadMap\(.*Test_EntornoLomas`), copiando la de `almalab`.
- Probar primero con `--en-seco`. Es una app aparte: no pisa ninguna instalada.

---

## 5. Riesgos, y qué probar primero si el costo no entra

| Riesgo | Detalle | Mitigación |
|---|---|---|
| **El pasto se lee como "superficie con textura"** | Sin hebras reales, de frente puede verse plano | El borde de pelusa y los flecos atacan lo que más se nota (silueta y contraluz). La composición evita el pasto a menos de 50 m. Si no alcanza: cascarones en **una** loma protagonista, medidos |
| **Escala** | Las referencias son de teleobjetivo; en el visor todo puede sentirse lejano y chico | Cimas a 11-12°; se juzga en el visor en H2, antes de invertir en materiales. Los actores se escalan mirando |
| **Costura del espejo** | Rendija o diferencia de luz entre la loma y su reflejo en la orilla | Misma función y mismo borde; el bamboleo del reflejo vale 0 en la orilla; recorte ×2 en H2 |
| **Reflejo demasiado perfecto** | Las lomas reflejadas no se distorsionan por píxel | Bamboleo por vértice, tinte y `ReflKeep`. Si falta: W3 como experimento |
| **Aliasing en VR** | Estrías rasantes, flecos finos, moiré de ondas | §2.6. Se mira con la cabeza en movimiento, no en capturas |
| **Bandas** | Degradados pálidos enormes en 8 bits | Tramado 1,5 LSB; control con `DitherAmt` 0 |
| **Negros** | El piso del panel (13/255) se come las vetas oscuras | `VeinBase` ≥ `#232726`; P3 se juzga en el visor |
| **Confort** | Lomas que se mueven y agua espejada alrededor de un usuario quieto | Nada se mueve a menos de 15 m; pico ≤ 0,6°/s; horizonte fijo. Si molesta: `MorphSpeed` 0,7 |
| **El editor miente** | Por Link corre el renderer de escritorio; el visor de PIE tiene ~41° de campo | Android Vulkan Preview para el color; el veredicto es el APK |
| **Facetas en el brillo del satén** | La normal se interpola sobre quads de 3 m | Malla 97 en L1; si se notan, 129 solo ahí, o gradiente analítico |
| **Trampas conocidas** | MID rancio · `ObjectPositionWS` = centro de límites · culling de malla plana con WPO · listas en lazos · muestras dentro de ramas · fp16 | Todas tienen su regla en la §2 y la §4 |
| **`DefaultEngine.ini`** | El plugin PICO lo reescribe en cada arranque del editor | Este test no toca `Config/`; la variante se encarga |

**Si el costo no entra, en este orden** (cada paso se mide con `DbgCut` antes de pasar al siguiente):
1. Confirmar que el cielo se dibuja **al final** (fondo) y que el piso de la app está cerca de 3,7 ms.
2. Espejos: quitar los de L6, L7 y L8, o pasar todos a la malla de un cuarto (vértices).
3. Pasto: quitar la segunda muestra (mechones) en las lomas lejanas; cirros apagados en el reflejo.
4. Normal analítica en lugar de 2 vecinos (de 3-4 evaluaciones por vértice a 1).
5. **MSAA 2x mientras dura el entorno** (`MsaaStage` 2). En Attracting V3/V4 fue la diferencia entre 57-60 y 72 fps.
   Hay que juzgar los bordes en el visor.
6. Foveación fija nivel 1 (hoy está en 0).
7. `HMDRenderTarget` 125 → 110, solo si Beltrán acepta la pérdida de nitidez.
8. Lo último: sacar flecos y bajar el número de lomas.

---

## 6. Fuera de alcance

- La etapa Entering (metaball, respiración, voces) y cualquier cambio a `Test_Breath` o al valle actual.
- Llevar este entorno a la Obra o a la V6: se decide después de la pasada de Beltrán y de la medición.
- Sonido.
