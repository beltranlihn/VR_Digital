# Attracting · plan de Contraluz V2 (trama de luz, ambientación y cierre)

2026-11-17 · dirección de arte, shader móvil y jurado. Solo lectura: no se tocó Unreal ni ningún archivo fuera de este informe.
Leído: `CLAUDE.md`, guion V5 §7.4, `BP_AttractWorld_SC.md` entero, `ANALISIS-FABLE-2026-11-17.md` (G1-G10, F1-F7), `gen_air.py`, `aw_src.dsl`, `aw_defaults.py`, `gen_cocoon.py`, las fotos de las 8 versiones y de las otras etapas, y los trackers de `BP_Harp_SC`, `BP_ChladniFloor_SC`, `BPC_AppearLuz_SC`, `BP_HallAmbience_SC`, `BP_HallLights_SC` (+ `HallGroovesPS.hlsl`), `BP_ValleyLife_SC`, `BP_HeartDust_SC`, `BP_FluidMedium_SC`, `BP_DrawSea_SC` (+ `DrawDustVS.hlsl`), `BP_AttractStreams_SC`.

Todos los costos de este documento son **estimaciones sin medir**; los números de look son puntos de partida para el visor.

---

## 1. Lectura de la devolución

### Qué se pide, en una frase
Que Contraluz deje de ser un paisaje que responde y pase a ser **un lugar que se teje**: cada nota sale del instrumento, viaja por un puente de luz hasta su montaña y deja encendido un tramo de una trama; el eco vuelve **por ese mismo riel** y se ve llegar; el aire tiene materia (polvo) que acusa cada nota; y al final el instrumento se entrega, lo que se envió regresa y envuelve al usuario en un toro de luz.

### Qué conservar de Contraluz (aprobado: no se degrada)
- La clave: penumbra ciruela que amanece en ámbar; una sola familia de tono.
- Lomas anchas que ruedan, bruma como dibujante, pozos de luz detrás de la bruma, espejo mojado que refleja el cielo analítico.
- La brújula del hang (`VoiceAz`): golpear a la izquierda enciende la izquierda.
- El eco de 8 s con el mismo sonido y el final en Ganzfeld.

### Qué le falta hoy (visto en `con_b_grid.jpg` y dicho por el director)
- **Del pie del usuario hasta las lomas (0-150 m) no hay nada**: un espejo oscuro vacío. No hay escala cercana ni aire.
- **La causalidad no se ve.** El brillo actual (`Sheen`) es una banda ancha que además viaja del horizonte al usuario, al revés de lo que el director entiende ("sale de donde toco y va a las montañas").
- **El eco se oye pero no se ve venir.** El pozo destella cuando la nota ya sonó.
- **El cierre es un corte**: `SetActorHiddenInGame` y el hang invisible sigue tocándose.

### Qué rescatar de las otras
| De | Qué | Dónde entra |
|---|---|---|
| **La espiral** | La legibilidad del bucle: se **ve** la nota viajando y suena al llegar a una línea de lectura | Los pulsos de vuelta sobre los rieles; la línea de lectura es el propio hang |
| **Velos** | El pulso que corre y el cierre en cúpula de la coda | La cúpula de velos se enciende **solo en la coda** (`VeilGain` movido por `Coda`): el cielo baja a envolver |
| **Astro** | "Lo disperso se junta en un cuerpo" y el camino de luz en el espejo | El cuerpo final es el **toro**: el polvo de todo el llano se reúne alrededor del usuario |
| **Capullo** | Celdas Voronoi que crecen por el lado tocado, de abajo hacia arriba; quedar envuelto | La trama usa el mismo vocabulario de celdas, pero como aristas de sal en el suelo; el orden de cierre de la coda |
| **Skyspace** | El óculo: una abertura que se cierra al final | El hueco del toro visto desde adentro es el óculo; es lo último que se llena de ámbar |
| **Salar / Hall** | Polígonos de sal (`T_SaltCells_SC`) y la "onda que enciende las líneas" (`GrooveFront`) con núcleo fino + halo | Textura de la trama y receta de la línea (`HallGroovesPS`: `core * saturate(w / 2aa)` + `exp(-d / halo)`) |

### Tensiones y riesgos
1. **Trama = rejilla de interfaz (F1, F2, F3).** Se evita si la trama es **física**: aristas de sal que ya están ahí, sin luz, y que la luz revela. Dentro del reflejo de un pozo se leen **oscuras a contraluz** (mate sobre espejo); en la penumbra, **claras**. Sin retícula regular (Voronoi con deformación), sin blanco puro, se enciende **celda a celda** con borde irregular, no con aerógrafo.
2. **Nueve rieles = abanico de rayos (F1, F3).** Se evita con meandro propio por riel, con rieles que **no están siempre dibujados** (se ven como estela después de un pulso y como vena tenue) y que **se deshacen en delta** al llegar a las lomas. Además conviene desparejar `VoiceAz` en la instancia (p. ej. 0, −104, +97, −70, +76, −47, +41, −19, +14).
3. **Saturación.** Pulsos de ida, de vuelta, estelas, pozos, polvo y velos a la vez es demasiado. Jerarquía fija de brillo: pozos (grandes, blandos) > cabeza del pulso (chica, lo más claro del cuadro) > estela > trama > polvo. Los velos solo en la coda.
4. **Legible contra sutil.** La trama es sutil; **el pulso no**: es lo único que tiene que verse sin buscarlo.
5. **Comodidad del toro.** Un campo que gira alrededor del eje vertical induce sensación de giro propio. Reglas en §4.4.
6. **Costo.** El píxel del suelo ya es el más caro de la etapa (3 evaluaciones de `hfunc` con 9 voces cada una). Lo nuevo se paga abaratando eso (§6, paso 2).
7. **G3 ("nada en el medio").** Se respeta: la trama es textura del suelo y el polvo es aire; no se agregan objetos medianos.

---

## 2. La experiencia de punta a punta

Tiempos con `LoopLen` 8 s, `RailOut` 1,2 s, `RailBack` 2,0 s.

| Momento | Ve | Oye / siente |
|---|---|---|
| **Entrada, t = 0** | Penumbra ciruela, brasa en el horizonte, lomas que ruedan. A contraluz de la brasa se adivinan aristas de sal en el espejo: la trama existe, apagada (*"Every sound around you is waiting for you"*). Motas finísimas que solo se ven contra la brasa. El hang flota delante | Bordón A |
| **Primera nota** | Mismo cuadro: anillo del pad y **pozo raíz** que late bajo el hang. 0-0,5 s: una onda de presión cruza el polvo hacia ese lado. 0-1,2 s: un punto de luz sale de debajo del hang y corre por su riel hacia el horizonte, dejando encendidas las aristas que pisa. 1,2 s: llega y **el pozo florece** detrás de la bruma; las lomas de ese lado crecen | La nota; háptico |
| **1,2-6 s** | La estela se enfría y queda un sendero tenue de polígonos entre el usuario y esa montaña; el polvo de ese sector brilla contra el pozo | Cola de la nota |
| **Primer eco (+6 a +8 s)** | A los +6 s el pozo **exhala**. Un punto de luz baja por el riel, acelera al acercarse y entra bajo el hang **en el instante en que suena** (+8 s). El pad de esa nota se enciende solo | La nota, más suave |
| **20-40 s** | 3-5 rieles; sus tramas se tocan y aparecen **puentes** entre sectores; se descubre que cada pad tiene su montaña | Bordón B con `Progress` 0,35 |
| **Mitad (60-100 s)** | El llano tejido en buena parte. Mirando al frente se **lee la música que viene**: los dos segundos siguientes del bucle son puntos de luz acercándose. Polvo visible contra varios pozos | Bordón C con 0,7 |
| **Lleno** | Banda de amanecer continua; trama completa también atrás | — |
| **Coda (30 s, §5)** | El hang se desarma: cada pad parte por su riel a su montaña; el cuerpo se hunde en el espejo. El mundo toca solo. El polvo de todo el llano viene en espiral y forma un toro que gira despacio; la bruma avanza, los velos cierran la cúpula | La melodía, 3 vueltas; `VO_28` |
| **Final** | Campo ámbar total; lo último en llenarse es el óculo del toro | Cola del bordón; silencio |

---

## 3. La trama (matriz de luz)

### 3.1 Dos jerarquías, como la nervadura de una hoja
- **Rieles** (9, uno por voz): la vena principal. Curva en el suelo desde el **pozo raíz** (bajo el hang) hasta el pie del pozo de luz de esa voz. Son el puente y el camino del eco.
- **Retículo**: polígonos de sal entre los rieles (Voronoi horneado, `T_SaltCells_SC`). Es lo que se revela y lo que hace los puentes.

Referencias: nervadura de hoja, delta de río, micelio, y las juntas del Hall. No una malla de alambre.

### 3.2 Coordenadas log-polares
La trama se evalúa en `(azimut, ln r)` alrededor del usuario, no en una retícula cartesiana:
- **Tamaño angular casi constante**: celdas de ~25 cm a 2 m, de 4 m a 30 m y de 40 m a 300 m. La misma trama cubre desde los pies hasta las laderas, donde se ve drapeada sobre el relieve: ese es el "patrón revelado en la topografía". Con celdas uniformes de 1,5 m, a 30 m ya serían ruido bajo el píxel.
- **Convergen en el usuario**: las aristas radiales se mantienen nítidas hasta el horizonte y las tangenciales se apagan solas (suavizado por huella), así que lejos la trama se vuelve un rayado fino hacia el usuario. Los rieles salen de la propia geometría.
- En este espacio un riel es casi una recta: la matemática es barata.

Riesgo: que se lea como telaraña o diana. Mitigación: deformación del dominio proporcional a `r` (`LatWarp`), estiramiento radial (`LatStretch` 1,5) y, obligatorio, **previsualización en numpy desde el asiento antes de abrir Unreal** (§6, paso 0). Si aun así se ve radial de más, plan B: retícula cartesiana de 2,2 m con apagado a 25 m (cambia solo `uvL`).

### 3.3 Geometría de un riel
Para la voz `i` (`f = i/8`), con `lr = ln(r / RailR0)`, `RailR0` 0,5 m:
- Largo: `Lr_i = ln(RailFar * lerp(1, 0.45, f) / RailR0)`; `RailFar` 140 m (graves a 140 m, agudos a 63 m: lo mismo que hoy usa el `Sheen`).
- Coordenada de viaje: `t = lr / Lr_i` (0 en la raíz, 1 en el pozo). Viajar uniforme en `t` es viajar uniforme en `ln r`: el punto pasa la mitad del tiempo entre el horizonte y 10° bajo él, y la otra mitad barre hasta el hang. Se ve nacer lejos y llegar rápido.
- Azimut: `Z_i + RailMeander * smoothstep(0.05, 0.35, t) * (sin(2.1*lr + 1.7*i) + 0.5*sin(4.3*lr + 2.9*i))`, `RailMeander` 5°. Sale recto del hang y serpentea después.
- Distancia lateral en ángulo visto: `dl = |Δaz| * 0.01745 * r / sqrt(r² + 1.2²)`. Núcleo `RailCore` 0,22°, halo `RailHalo` 1,4°.

### 3.4 Qué dato viaja del Blueprint al material
Sobre lo que ya existe (`Ch`, `Fl`, `Fa`, `Az`, `Prog`, `Coda`), cuatro juegos nuevos de 3 vectores RGBA (9 voces):

| Parámetro | Qué es | Lo usa |
|---|---|---|
| `Fu0..2` | Edad desde el último toque **del usuario** (s, tope 8). `Fa` sigue siendo "cualquier sonido" | Pulso de ida, estela, florecer del pozo |
| `Ea0..2`, `Eb0..2` | Segundos que faltan para que **llegue** un eco de esa voz (dos ranuras; 99 = ninguna) | Pulso de vuelta, exhalación del pozo |
| `Rv0..2` | Revelado: sigue a `Shown` con un paso bajo de `RevTau` 2,5 s (en la coda va a 1) | Trama persistente, vena |

`Rv` existe para que la trama **no aparezca antes que el pulso**: `Shown` sube en ~1 s (resorte), el pulso tarda 1,2 s; con el paso bajo el revelado "se revela como una foto" después de la estela.

### 3.5 La sincronía con el eco (lo que hace que se lea como secuenciador)
El eco es determinista: una nota guardada con fase `EvPh` suena cada vez que el bucle cruza esa fase. Entonces el pulso de vuelta se **lanza `RailBack` segundos antes**:
- `AwEcho` dispara cuando `frac(Clock / LoopLen)` cruza `EvPh`.
- El lanzamiento usa la misma prueba de cruce con `frac((Clock + RailBack) / LoopLen)` y las mismas condiciones evaluadas a futuro: `(Clock + RailBack − EvBorn) > 0.5 * LoopLen` y (`EvLives > 0` o `Phase == 2`).
- Al cruzar: `PulA[v] = Clock + RailBack + EchoLead` si la ranura A está libre (`PulA[v] < Clock`); si no, la B; si no, ese eco viaja sin verse (solo late la raíz al sonar). Así un pulso nunca aparece a mitad de riel.
- `EchoLead` (0,08 s): retraso visual para compensar la latencia de audio del Quest (~90 ms + 25 ms del golpe del hang). Se afina en visor.
- Por cuadro: `Ea[v] = PulA[v] − Clock` si es > 0; si no, 99.

Cada nota tocada vuelve exactamente a los 8, 16 y 24 s (`EchoLives` 3); su pulso de vuelta se ve desde los 6, 14 y 22 s.

### 3.6 Bosquejo del píxel del suelo (dentro de `air_ps`, rama `isG`, antes de la niebla)
Todo bajo `if (LatGain + PulseGain > 0.0)`: Contraluz V1 y los demás estilos no pagan nada. `U[9]`, `EA[9]`, `EB[9]` y `RV[9]` se desempaquetan de `Fu`, `Ea`, `Eb` y `Rv` igual que `S[9]` de `Ch` (salida RGBA de cada VectorParameter).

```
// --- coordenadas de la trama: una vez por píxel ---
float2 pw  = p + LatWarp * r * float2(sin(azP * 0.0349 + 1.3), sin(azP * 0.0524 + 4.1));
float  rw  = max(length(pw), 0.3);
float  lr  = log(rw / RailR0);
float2 uvL = float2(atan2(pw.y, pw.x) * LatCells / 6.2831853,
                    lr * LatCells / (6.2831853 * LatStretch)) / 8.0;   // LatCells múltiplo de 8 (48): sin costura
float  e   = Texture2DSampleLevel(LatTex, LatTexSampler, uvL, 0).r;    // 0 = arista
float  aaL = clamp(fwidth(e), 0.004, 0.5);                             // continuo en la costura de atan2
float  line = (1.0 - smoothstep(LatW - aaL, LatW + aaL, e)) * saturate(2.0 * LatW / aaL);
float  lhal = exp(-e / LatHalo);
float  kang = r / sqrt(r * r + 1.44);

// --- 9 rieles: reemplaza el bucle del Sheen ---
float rev = 0.0; float3 tint = 0; float3 rail = 0;
for (int i = 0; i < 9; i++) {
  float f = i / 8.0; float3 wc = lerp(WellLo, WellHi, f);
  float t  = lr / log(RailFar * lerp(1.0, 0.45, f) / RailR0);
  float on = step(0.0, t) * (1.0 - smoothstep(1.0, 1.15, t));
  float da = azP - Z[i] - RailMeander * smoothstep(0.05, 0.35, t)
                 * (sin(2.1 * lr + 1.7 * i) + 0.5 * sin(4.3 * lr + 2.9 * i));
  da -= 360.0 * round(da / 360.0);
  float dl = abs(da) * 0.01745 * kang;
  float core = exp(-(dl / RailCore) * (dl / RailCore)), halo = exp(-dl / RailHalo);
  // ida: cabeza con frenada (ease-out), cola hacia la raíz
  float x  = saturate(U[i] / RailOut); float to = 1.0 - (1.0 - x) * (1.0 - x);
  float xo = t - to;
  float ho = ((xo > 0.0) ? exp(-(xo / PulseHead) * (xo / PulseHead)) : exp(xo / PulseTail))
             * (1.0 - smoothstep(RailOut, RailOut + 0.3, U[i]));
  // estela: tiempo desde que la cabeza pasó por t (inversa de la curva)
  float tp = U[i] - RailOut * (1.0 - sqrt(1.0 - min(t, 1.0)));
  float wk = step(0.0, tp) * exp(-tp / WakeTau);
  // vuelta: dos ranuras, uniforme en ln r, cola hacia el pozo
  float hi = 0.0;
  for (int k = 0; k < 2; k++) {
    float eta = (k == 0) ? EA[i] : EB[i];
    float xi = t - eta / RailBack;
    hi += ((xi < 0.0) ? exp(-(xi / PulseHead) * (xi / PulseHead)) : exp(-xi / PulseTail))
          * step(eta, RailBack) * smoothstep(RailBack, RailBack - 0.3, eta);
  }
  rail += wc * on * (core * (PulseGain * (ho + hi) + VeinGain * RV[i]) + halo * 0.35 * PulseGain * (ho + hi));
  // revelado alrededor del riel: se abre hacia el pozo (delta)
  float w  = (RevW0 + RevW1 * RV[i]) * lerp(1.0, 2.2, saturate(t));
  float ev = exp(-(da / w) * (da / w)) * on * (RV[i] + WakeGain * wk + 0.6 * hi);
  rev += ev; tint += wc * ev;
}
// --- la trama: se enciende celda a celda, borde irregular ---
float thr    = 0.5 + 0.5 * sin(uvL.x * 41.0) * sin(uvL.y * 34.0);     // con T_AttractCells: el azar de la celda (canal G)
float cellOn = saturate((rev + LatAll * pr * pr - 0.45 * thr) / 0.25);
float nearF  = smoothstep(RootR * 0.6, RootR * 1.6, r);               // centro calmo
float3 lcol  = tint / max(rev, 0.001);
// 1) mate dentro del reflejo (siempre: la trama existe aunque no esté encendida)
fres *= 1.0 - LatMatte * line * nearF;            // antes de: col = lerp(base, Q[1], fres)
// 2) emisivo revelado + rieles + pozo raíz
col += lcol * cellOn * nearF * LatGain * (line + 0.25 * lhal);
col += rail;
float fs = 0.0; for (int i = 0; i < 9; i++) fs += Fv[i];
col += lerp(WellLo, WellHi, 0.5) * exp(-(r / RootR) * (r / RootR)) * (RootGain * min(fs, 1.5) + 0.15 * pr);
```

**En el cielo (pozos):** el destello deja de ser inmediato y pasa a ser la llegada del pulso, y el pozo exhala al lanzar el eco:
```
float wf = smoothstep(RailOut - 0.25, RailOut, U[i]) * exp(-max(U[i] - RailOut, 0.0) / 1.8);   // florece al llegar
float xa = RailBack - EA[i], xb = RailBack - EB[i];                                            // exhala al lanzar
float br = ((xa > 0.0 && EA[i] < 90.0) ? (xa / 0.35) * exp(1.0 - xa / 0.35) : 0.0)
         + ((xb > 0.0 && EB[i] < 90.0) ? (xb / 0.35) * exp(1.0 - xb / 0.35) : 0.0);
c += wellCol * lobe * (S[i] * Glow + (0.2 * Fv[i] + wf) * FlashGain + br * EchoBreath);
```
Queda un 20 % de respuesta inmediata en el pozo; la respuesta de < 100 ms que exige el análisis la dan el pad, el pozo raíz y la salida del pulso, que están donde mira quien toca. El retardo de 1,2 s del pozo es lo que da **escala** (relámpago y trueno).

### 3.7 Cómo se llena el lugar
- Por voz: la ventana revelada crece con `Rv` (de `RevW0` 5° a 5 + `RevW1` 20°) y se abre hacia el pozo.
- Entre voces: las ventanas se suman; donde se solapan la trama pasa el umbral antes: esos son los puentes.
- Global: `LatAll * Prog²` revela también lo que no tiene voz (detrás del usuario). En la coda `Rv` va a 1.

### 3.8 Paleta y calidad de línea
- Color: el de la voz que reveló (`WellLo` terracota `#EA8A55` en graves, `WellHi` crema `#FBE0B8` en agudos). Una familia.
- Trama: `LatW` 0,045 (≈ 1 cm a 3 m), halo `LatHalo` 0,2, `LatGain` 0,35 (nunca más de un tercio sobre el suelo), `LatMatte` 0,5.
- Pulso: cabeza `PulseHead` 0,018 en `t`, cola `PulseTail` 0,10, `PulseGain` 1,0 (lo más claro del suelo, sin llegar a blanco: el tope `col /= max(1, m)` ya existe). Estela `WakeTau` 3 s, `WakeGain` 0,5. Vena `VeinGain` 0,12.
- Raíz: `RootR` 1,4 m, `RootGain` 0,6.

---

## 4. Ambientación

### 4.1 Principio: polvo a contraluz
El polvo casi no tiene luz propia: **se ve contra los pozos** (dispersión hacia adelante, como en `BP_ValleyLife_SC`). En t = 0 solo se adivina contra la brasa; cada pozo encendido hace visible el aire de su dirección. La ambientación reacciona a lo tocado por construcción, sin lógica extra, y es la identidad de Contraluz, no partículas genéricas.

### 4.2 Capas
| Capa | Con qué | Cuántas | Dónde | Tamaño | Movimiento |
|---|---|---|---|---|---|
| **Cercana** (motas) | `SM_DrawDust_SC` (1.200 quads; esquina en UV0, semillas en UV1/UV2) + material nuevo `M_AttractDust_SC` | 1.200 | 0,7-7 m, de −1,1 a +2,2 m respecto de los ojos | 0,4 cm; mínimo 1,3 px | Vaivén de 5 cm, períodos de 50-70 s |
| **Media** (polvo sobre el llano) | la misma malla y material, otro componente | 1.200 | 6-70 m, de −1,1 a +9 m | 2,2 cm; mínimo 1,5 px | Vaivén de 40 cm; deriva azimutal ≤ 0,2°/s |
| **Destellos de sal** | no es geometría: en el píxel del suelo, sobre los vértices de la trama | — | 2-60 m | — | Titilan al paso del pulso (necesita `T_AttractCells_SC`, canal B) |
| **Lejana** (opcional) | tercer componente | 1.200 | 50-300 m, rasante | 12 cm | Casi quieta |

Distribución **log-uniforme en distancia** (`r = RMin * pow(RMax / RMin, s1)`): misma densidad por octava, como `SM_ValleyDust2_SC`. Se reutiliza la malla de Draw tal cual (solo lectura; la usan la Obra, la demo e Inner Canvas, no se toca). El material nuevo sigue la receta de `M_AttractMote_SC` / `M_HeartDust_SC`: unlit, **AlphaComposite** (no aditivo: al final el fondo es ámbar claro y lo aditivo se lava), dos caras, todo en el vértice, posiciones en **espacio local** del componente (el nivel está a 362.700 cm del origen), quad orientado al ojo, `View.GameTime` adentro.

### 4.3 Reacción a las notas (sutil)
1. **Onda de presión.** Cada nota (tocada o eco: usa `Fa`) empuja el polvo de su sector hacia afuera y un poco arriba, con retardo por distancia: `a = max(A[i] − rh / WaveSpd, 0)`, `b = (a / 0.4) * exp(1 − a / 0.4)`; desplazamiento `Kick * b / (1 + rh / 3 m)`, `Kick` 5 cm, `WaveSpd` 12 m/s, ventana de 55°. Curva suave sin salto en `a = 0`. Se ve el sonido cruzar el aire.
2. **Brillo.** `alfa = Alpha * (Base + ScatGain * Σ S[i] * pow(saturate(dot(dirMota, dirPozo_i)), ScatPow) + TwGain * b)`, color de `DustCol` `#E9C7A8` a `DustHot` `#FFF2DC`.

### 4.4 El toro de la coda
**Qué significa:** durante la etapa el usuario envía luz a las montañas. En la coda entrega el instrumento y **lo enviado vuelve**: el polvo de todo el llano viene en espiral y lo rodea. Es Attracting literal, y cierra con la imagen de carga de la obra.

**Paramétrico** (por mota, en local; centro a `TorZ` −35 cm de los ojos):
```
k   = smoothstep(0, 1, saturate(TorAmt * (1 + TorStag) − TorStag * s1));   // las cercanas llegan primero
th  = az + TorA * (0.8 + 0.4 * s4);                                        // cada mota gira desde SU azimut
ps  = 6.2831853 * s3 − TorB * (0.7 + 0.6 * s4);                            // sube por dentro, baja por fuera
rho = TorMinor * (0.7 + 0.3 * frac(s4 * 7.13));
rt  = TorMajor + rho * cos(ps);      zt = TorZ + rho * sin(ps) * TorSquash;
rc  = lerp(rh + empuje, rt, k);      zc = lerp(zh, zt, k);                 // interpolación CILÍNDRICA: espiral, nunca una cuerda
centro = float3(rc * cos(th_k), rc * sin(th_k), zc) + vaivén * (1 − 0.7 * k);   // th_k = az + (th − az) * k
```
`TorMajor` 260 cm, `TorMinor` 150 cm, `TorSquash` 0,9, `TorStag` 0,6. `TorA` y `TorB` son fases que **integra el Blueprint** (para acelerar y frenar sin saltos) y llegan en un vector `Tor` = (`TorAmt`, `TorA`, `TorB`, alfa). Convergen las capas cercana y media (2.400 motas); la lejana se queda y se la lleva la bruma. Cada eco que llega hace latir el toro del lado de su voz (el término `TwGain * b` ya lo hace): **se carga con la melodía**.

**Comodidad (obligatorio):**
- Radio interior 110 cm: nada pasa a menos de un brazo; apagado por cercanía bajo 60 cm por si el usuario se inclina. La interpolación cilíndrica garantiza que ninguna trayectoria cruce la cabeza.
- La parte baja del tubo (−170 cm) queda bajo el suelo (−120 cm) y el suelo opaco la tapa: el toro se ve como un arco que sale del espejo. Si se lee cortado, subir `TorZ` o bajar `TorMinor`.
- Velocidad máxima: toroidal **5°/s**, poloidal **14°/s**. Domina la circulación poloidal, que es simétrica a izquierda y derecha y no empuja a girar.
- Contracorriente: un 30 % de las motas (`TorCounter`) gira al revés a media velocidad y cancela buena parte del flujo neto.
- Entrada y salida con rampa: 6 s para acelerar, 4 s para frenar; llega **quieto** al Ganzfeld.
- El mundo fijo (horizonte, trama) sigue visible mientras el toro gira; la bruma lo tapa recién cuando el toro ya frena.
- Motas chicas y espaciadas, sin textura de campo completo.

---

## 5. El cierre

### 5.1 Bloqueo de la entrada
`BP_Harp_SC` no tiene perilla para apagarse y toda la detección cuelga de su Tick (`HarpTick2` → `HandTick*` → `PadStep` → `Pluck`). Receta ya probada con la voz del eco (gotcha 635): `AddTickPrerequisiteActor(Harp, self)` en el arranque y, desde que empieza la coda, `SetActorTickEnabled(Harp, false)` **en cada cuadro**. No se toca ningún grafo del hang. Los mandos montados siguen en las manos (son actores aparte) y el sinte sigue sonando su cola. La voz del eco no cambia: la melodía continúa.

### 5.2 El desarme: cada nota vuelve a su montaña
Sin escalar a cero (lo que `BPC_AppearLuz_SC` vino a reemplazar): los pads **se van volando por su riel** y los achica la perspectiva.
- **Pads** (`HangPads[i]`, voz `PadNote[i]`): orden de agudos a graves, uno cada `PadStagger` 0,3 s, el ding al final.
  - 0-0,4 s: se despega 6 cm por su eje (`PadUp`) con `ease_out_back`, `Flash` 1 y `GrooveGlow` al máximo; se oculta su anillo.
  - 0,4-2,4 s: vuela por el riel de su voz: `r(u) = 0.35 m * pow(RailFar_i / 0.35, u)`, azimut del riel (misma fórmula del meandro), altura de la del hang a 25 cm sobre el suelo en el primer tercio; giro lento. Al final mide 1-2 px y se oculta.
  - Al despegar se marca `LastU[voz] = Clock` y `Flash[voz] = 1`: el pulso de ida **sale delante del pad y le abre el camino**, el pozo florece a los 1,2 s, el pad llega detrás y el polvo recibe su onda. Nueve partidas en abanico: la flor se abre.
- **Cuerpo** (`HangBody`): con los nueve bolsillos vacíos, baja recto 90 cm en 2,4 s (ease-in-out) y gira 20°; el suelo opaco lo tapa al cruzar el espejo (sin alfa). El pozo raíz sube a recibirlo; al tocar, todas las voces laten (`Flash` 0,6) y un pulso sale por los nueve rieles a la vez: el instrumento se vuelve trama. Después `SetActorHiddenInGame(Harp, true)`.
- Alternativa canónica para el cuerpo (opcional): `BPC_AppearLuz_SC.Vanish()` (párpado → rendija). Obliga a agregar el componente y los tags a `BP_Harp_SC` (cambio de estructura de un BP colocado en más de 9 niveles): no para esta vuelta.

### 5.3 Línea de tiempo (reloj de coda `tc`; propuesta `EndHold` 30 s)
La fase 2 arranca **en el comienzo de un compás** (cuando la fase del bucle da la vuelta): la repetición es una pasada limpia. Espera máxima 8 s.

| `tc` (s) | Qué pasa |
|---|---|
| 0 | Entrada bloqueada. Los 9 pads se encienden. `Rv` → 1 (`RevTau` 2,5) |
| 0,6-3,0 | Parten los 8 pads, uno cada 0,3 s; cada vuelo dura 2,4 s |
| 3,4 | Parte el ding por el riel del frente; el pozo central florece a los 4,6 y el ding llega a los 5,8 |
| 4,0-6,4 | El cuerpo se hunde; pulso por los 9 rieles; el hang se oculta |
| 6-8 | Trama completa; ventana para `VO_28` *"Listen… this is your melody."* |
| 8-20 | `TorAmt` 0 → 1: el polvo viene en espiral. Velocidad 0 → máx. entre 8 y 14 |
| 12-26 | `Coda` 0 → 1: avanza la bruma, los velos cierran la cúpula (`VeilGain` = `VeilCoda * Coda`), ámbar desde `Coda` 0,6 (≈ `tc` 20) |
| 22 | Último lanzamiento de ecos (el último llega a los 24): 3 pasadas completas |
| 22-26 | El toro frena hasta quedar quieto y sus motas se funden en la luz |
| 26-30 | Ganzfeld ámbar; cola del bordón → `bStageDone` |

`StageTime`: propongo **120 s** (el cortafuegos que ya trae el guion) + 30 de coda = 2:30. Todos estos tiempos van como variables editables (`C-Cierre`), no como literales, y pasan a `DA_Partitura_Obra` cuando la etapa entre a la Obra (regla 4).

Para escuchar en visor: en la coda suenan **todas** las notas guardadas (hasta 96 en 8 s). Si empasta, perilla `CodaEvents` (solo las últimas 32).

---

## 6. Plan de implementación por pasos

**Marco:** no se pisa lo aprobado. `Mode` nuevo **8 «Contraluz V2»**, nivel `Test_Attract_ContraluzV2` (copia de `Test_Attract_Contraluz`) y `MI_AttractContraluzV2_SC`. Los modos ≥ 3 ya pasan por `AwBootAir` / `AwAir`. En `M_AttractAir_SC` todo lo nuevo entra con valor neutro (`LatGain` 0, `PulseGain` 0, `EchoBreath` 0) y detrás de ramas por uniforme. La MI V2 pone `SheenGain` 0.

**Grafos:** funciones **nuevas** llamadas desde una sola entrada `AwV2(Dt)` (cirugía en `AwStep`: una llamada bajo `Mode == 8`). Única otra cirugía: en `AwPhase`, el `SetActorHiddenInGame` se cambia por `CallFunction|AwCodaBegin` y se agrega la condición del compás. Ojo con las gotchas 644 (`select` no es guarda), 645 (`IsValid` al final de su función) y con que el `bind` no es asignación.

E = esencial para la próxima prueba en visor · N = después.

| # | Paso | Qué se agrega | Costo Quest (est.) | Verificación sin visor |
|---|---|---|---|---|
| 0 **E** | **Previsualización en numpy** `trama_preview.py` | La función de §3.6 portada, con `T_SaltCells_SC.png`, vista desde el asiento (ojos a 1,2 m, FOV 100°): t = 0, una nota a 0,6 s y a 1,5 s, eco a `eta` 1 s, mitad, lleno | — | 6 láminas. Criterio: no telaraña, no abanico, líneas finas, el pulso se ve sin buscarlo. Si falla, plan B cartesiano |
| 1 **E** | **Datos del eco** (BP) | Variables `A-Trama`: `RailOut`, `RailBack`, `EchoLead`, `RevTau`; estado `LastU`, `SeenU`, `PulA`, `PulB`, `Rv`, `LoopP2`. Funciones: `AwUser` (toque del usuario sin tocar `AwNote`: si `Seen[i] > SeenU[i]` → `LastU[i] = Clock`), `AwRailScan` (cruce adelantado, §3.5) → `AwRailLaunch(V)`, `AwReveal(Dt)`, `AwEta(V, Slot)`, `AwAgeU(I)`, `AwTramaPush` (`Fu`, `Ea`, `Eb`, `Rv` a todos los `AirComps`) | CPU: un segundo recorrido de ≤ 96 eventos por cuadro. Si pesa, fusionarlo con el de `AwEcho` | Simulate con `bDebugNotes` y un print en `AwHit`: `AW eco v=3 eta=…` debe dar 0,08 ± 0,03 s. Sin `Accessed None` |
| 2 **E** | **Rieles y pulsos** (material) + abaratar `hfunc` | `gen_air.py`: bucle de rieles en lugar del `Sheen`, pozo raíz, florecer y exhalación en los pozos. A la vez: gradiente **analítico** de las lomas (5 `sincos` en vez de 15 senos; el bucle `lift` de 9 voces una sola vez por píxel en vez de tres) | Rieles ≈ +0,4-0,7 ms; `hfunc` ≈ −0,3-0,5 ms. Neto ≈ +0,2 ms | Capturas: pulso a mitad de riel, pozo que florece al llegar (no antes), pulso de vuelta a `eta` 1 s. Diferencia de imagen de las lomas antes/después del cambio de `hfunc`: al nivel del ruido |
| 3 **E** | **Trama revelada** | Parámetro de textura `LatTex` = `T_SaltCells_SC` (existente, canal R) + bloque de trama de §3.6. Escalares `LatCells` 48, `LatStretch`, `LatWarp`, `LatW`, `LatHalo`, `LatGain`, `LatMatte`, `LatAll`, `RevW0`, `RevW1`, `WakeTau`, `WakeGain`, `VeinGain`, `RootR`, `RootGain` | 1 lectura de textura + lo ya contado: ≈ +0,2-0,3 ms | Capturas en t = 0 (aristas mate apenas visibles contra la brasa), 1 voz, 5 voces (puentes), lleno; una mirando **hacia atrás** (sin costura); una rasante (sin centelleo lejos) |
| 4 **E** | **Polvo, 2 capas** | `M_AttractDust_SC` (generador nuevo, sobre el de `M_AttractMote_SC`: Custom de vértice → WPO local→mundo, Custom de alfa/color → `VertexInterpolator` → píxel con punto suave). `AwDustComp(Layer)`: componente con `SM_DrawDust_SC`, `BoundsScale` 60, sin sombra ni colisión, `TranslucencySortPriority` bajo; se suma a `AirComps` (recibe `Ch`, `Fa`, `Az`, `Prog`, `Coda` sin código nuevo). Variables `B-Polvo` | 2 draw calls, 9.600 vértices, relleno despreciable: < 0,2 ms | Simulate: polvo visible solo contra pozos encendidos; con una nota, la onda cruza el sector (ráfaga de 6 capturas). Capturas con tamaño ×6 para juzgar la distribución, y volver al valor |
| 5 **E** | **Bloqueo y desarme** | `AwCodaBegin` (una vez: guarda el reposo de los pads, marca `tc`), `AwHangOff` (por cuadro: Tick del hang apagado), `AwRailAz(I, U)` (azimut del riel), `AwPadFly(I)`, `AwBodySink`, `AwCoda(Dt)` (relojes: `tc`, `Coda`, `TorAmt`, velocidad). Variables `C-Cierre`: `PadStagger`, `PadFlyTime`, `BodySinkTime`, `TorFrom`, `TorTo`, `CodaFrom`, `CodaTo`, `EchoStop` | CPU: 9 `SetWorldLocation` durante 6 s | Simulate forzando la coda (`StageTime` 10): ráfaga de 12 capturas del desarme. **PIE con pawn**: mover la mano de prueba sobre el hang en la coda → ningún `HARP pluck` en el log. La voz del eco sigue (`AW eco` continúa) |
| 6 **E** | **Toro** | En `M_AttractDust_SC`: bloque del toro (§4.4) con `Tor`, `TorMajor`, `TorMinor`, `TorZ`, `TorSquash`, `TorStag`, `TorCounter`. `AwTorus(Dt)`: integra `TorA` / `TorB` con la velocidad en rampa y empuja `Tor` | Nada apreciable | Captura cenital (cámara del editor a 12 m) a `TorAmt` 0, 0,5 y 1: anillo limpio, hueco de 110 cm. Captura desde el asiento. Medir en el modelo numpy la distancia mínima mota-cabeza durante toda la transición: ≥ 60 cm |
| 7 **E** | **Línea de tiempo y ajuste** | `EndHold` 30, `StageTime` 120, arranque en compás, `Coda` remapeada a `tc` 12-26, `Rv` → 1 en la coda, `VoiceAz` desparejado en la instancia | — | Corrida completa en Simulate con `bDebugNotes`: hoja de contacto, una captura cada 5 s. `bStageDone` a los 30 s de coda |
| 8 N | **Los pads responden al eco** | `AwPadEcho`: por cuadro, `GrooveGlow` de cada pad = `PadIdleGlow` + `PadHitGlow * Flash[voz] * k`. Como el hang tickea después, su `PadDraw` manda en los pads recién golpeados | CPU mínima | Captura al sonar un eco: el pad encendido sin hundirse |
| 9 N | **Cúpula de velos en la coda** | `VeilGain` = `VeilCoda * Coda` desde el BP; `VeilH0` bajo. El código ya está en el material | ≈ +0,8-1,2 ms, **solo en la coda** (ya sin hang) | Capturas a `Coda` 0,3 / 0,6 / 0,9 |
| 10 N | **`T_AttractCells_SC`** (512², RGB, con mips; adaptar `gen_salt_cells.py`: R borde, G azar de celda, B distancia al vértice) | Revelado celda a celda exacto, destellos de sal en los vértices, mejor lejos | Igual | Comparar con el paso 3 |
| 11 N | Capa de polvo lejana · líneas de flujo del toro (`TorLines`) · rayos desde los pozos · entrada del hang subiendo del espejo (simétrica a la salida) | — | < 0,3 ms | — |

**Presupuesto total estimado:** +0,6 a +1,0 ms de GPU durante la etapa y hasta +2 ms en la coda. Hay que **medir Contraluz V1 primero** (sigue pendiente): si V1 ya está al límite, el paso 2 pasa a ser lo primero.

**Tracker:** actualizar `BP_AttractWorld_SC.md` (Mode 8, funciones, variables) y `_INDEX.md` al terminar; copiar las fuentes a `tools/bp_fuentes/AttractWorlds/`.

---

## 7. Recomendación: las tres decisiones que más pesan

1. **El pulso de vuelta se lanza antes y llega con la nota.** Es lo que convierte el eco en algo que se ve venir y lo que hace que el lugar se lea como secuenciador. Si hay que elegir una sola cosa de este plan, es el paso 1 + 2. La trama sin esta sincronía sería decoración.
2. **La trama es física, no gráfica.** Aristas de sal que ya están, mate contra el reflejo y claras solo donde la luz pasó; log-polar para que llegue de los pies a las laderas; revelada celda a celda. Es la diferencia entre "salar que amanece" y "rejilla de interfaz". Se decide en numpy antes de abrir Unreal.
3. **El cierre es una ofrenda y un retorno, no un apagado.** Los pads parten por sus rieles a sus montañas, el cuerpo vuelve al espejo, y el polvo de todo el llano regresa y forma el toro, con las reglas de comodidad como límite duro (5°/s, hueco de 110 cm, llegar quieto al Ganzfeld). El bloqueo de la entrada sale gratis del mismo paso.
