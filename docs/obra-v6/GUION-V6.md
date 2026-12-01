# Soul Charger V6 · Guion técnico (animatic)

> Fable 5.2, 2026-11-21. La obra entera, de principio a fin, como guion de cortometraje.
> Responde a `BRIEF-BELTRAN-2026-11-21.md` y a cada punto **A** / **R** de la crítica de `ANALISIS-V6.md` §3 (códigos **C**) y a sus bugs (códigos **B**).
> Los textos de voz van **exactos, en inglés**. Los tiempos son los valores iniciales de `DA_Partitura_V6`: se ajustan ahí, no en los grafos.
> Los textos poéticos de Vicente Manzano se conservan; lo que se reescribe es lo funcional (instrucciones, cierres, transiciones).

---

## 0. Cómo leer este guion

- **Voz**: `V6_nn` = clip de Alma (lista completa en §12). Entre paréntesis, de qué asset actual viene el texto.
- **Gatillo → reacción**: nada pasa "porque sí". Cada fila dice qué lo dispara: un **evento** (el usuario hizo algo, terminó una voz, cargó una celda) o un **tiempo de la Partitura** (nombre de la fila).
- **Capa A / capa B** (regla 2.1 del documento maestro): la capa A pasa siempre y cierra sola; la capa B es lo que el usuario agrega. Cada escena dice qué pasa **si no hace nada**.
- **K** = etapa: 0 Entering · 1 Recognizing · 2 Loving · 3 Attracting · 4 Surrounding.
- Duración nominal: **17:30**. Con el corte de 15 minutos (§15): **15:20**.

---

## 1. La gramática de la obra (lo que la hace "una película")

Cinco reglas que se cumplen en todas las escenas. Si algo las contradice, está mal.

1. **Alma presente = escucha y mira. Alma se retira = es tu turno.**
   Alma aparece dos veces por etapa, y cada vez con un trabajo:
   - **Bloque de entrada**: bienvenida al centro → se corre al costado mientras entra el panel → acompaña las instrucciones → se retira con la frase que entrega el turno.
   - **Bloque de cierre**: reaparece al costado → nombra lo que se le da al alma → **mira la carga** → invita a seguir → se disuelve en el velo.
   Durante la práctica no hay cuerpo de Alma: su voz viene del lugar. Así nunca hay una Alma callada mirando. (C11, C13, C14, C16, B16)
2. **Toda voz gatilla algo que se ve, y lo que se ve empieza antes de que la voz termine.**
   El panel entra sobre las últimas palabras de la bienvenida; el alma sale del HUD un segundo antes de que termine la frase de cierre; el velo empieza a cerrar sobre la invitación. (C10, C15, B14)
3. **Lo que el usuario tiene que hacer no lo cierra un reloj; lo que es de la obra no espera al usuario.**
   Las instrucciones avanzan cuando el usuario **hace** el gesto. Si no lo hace: una ayuda de voz, después la obra baja la exigencia y sigue. Nadie queda trabado y nadie queda afuera. (C12, C21, C23)
4. **Nada se teletransporta a la vista.**
   El alma del usuario es **un solo cuerpo** que viaja: del Hall al HUD, del HUD al frente y de vuelta, y al final como cometa hasta los resultados y la constelación. Lo que tiene que desaparecer, **se va a algún lado** (el dibujo se des-dibuja hacia el alma; el hang se desarma por sus rieles; Alma se disuelve en el velo). (B01, B06, B07)
5. **Un solo tipo de corte: el velo de color.**
   Entre etapas, un velo del color de la etapa que viene (como la luz de Turrell) cierra, sostiene el título y abre. No hay negro entre etapas. El único oscuro de la obra es el del final, y es continuo. (C10, B02, B04)

---

## 2. El panel de instrucciones (modelo Inner Canvas, para todas las etapas)

**Qué es.** El marco de Inner Canvas: rectángulo redondeado translúcido gris verdoso con borde fino, **137 × 75 cm, a 150 cm, 2 cm bajo los ojos**, mirando al usuario. Entra en 0,5 s (con `SND_IC_PaletteIn`) y sale en 0,45 s. Texto blanco horneado (Avenir Book), sin placas.

**Diagramación** (igual en todas las etapas):

```
┌──────────────────────────────────────────────────────────────┐
│  ENTERING                                           ● ○      │  ← nombre de la etapa (6 cm) y pasos
│                                                              │
│              [ maqueta animada con actores reales ]          │  ← 60 % del alto
│                 etiquetas finas con línea y punto            │
│                                                              │
│        Rest your sensor on your belly                        │  ← una línea por paso (4,4 cm)
└──────────────────────────────────────────────────────────────┘
```

- **La voz explica; el panel muestra.** La línea de abajo es la versión corta de lo que dice Alma, nunca un párrafo.
- **La maqueta** es un objeto real animado por script (el mando `BP_QuestCtrl_SC` a escala 1,8, la paleta real, un aro que late con tu latido). No hay video ni dibujos animados por cuadros.
- **Confirmar que se entendió = hacerlo.** Cuando el usuario cumple el paso, el borde del panel se enciende 0,3 s, suena un "ok" suave y pasa al siguiente. No hay botón "entendido".
- **Después pasa a ser parte de la experiencia**: al cerrar, el elemento vivo de la maqueta (el aro de la respiración, el aro del latido) **sale del panel** hacia el lugar donde vive el objeto real mientras el marco se funde.
- **Topes**: cada paso tiene una ayuda de voz (`Instr_AyudaA[K]`) y un tope (`Instr_Tope[K]`) tras el cual la obra sigue sola.

| Etapa | Tipo de panel | Maqueta | El usuario confirma… |
|---|---|---|---|
| Hall · la mano | interactivo | el mando se acerca a una luz y la toca | tocando la luz con una mano |
| Hall · el alma | interactivo | el mando con el gatillo latiendo y un láser a una ameba | apuntando y gatillando |
| Entering | interactivo, 2 pasos | torso en línea fina + el mando que se apoya bajo las costillas; después un aro que respira contigo | apoyando el sensor 1,5 s y respirando 2 veces |
| Recognizing | interactivo, 1 paso | el mismo torso + el mando sobre el corazón; un aro que late | sintiendo 3 pulsos con la mano en el pecho |
| Loving | **solo narrativo** | una ameba, una línea de mirada y puntos que se acercan o se dispersan | en la obra misma: sosteniendo la mirada 1,5 s |
| Attracting | interactivo, 1 paso | el mando golpea un disco: suave, onda chica; fuerte, onda grande | tocando 3 notas en el hang real |
| Surrounding | narrativo + primer trazo | el tutorial de Inner Canvas: paleta y pincel reales, etiquetas, un trazo que se dibuja | con su primer trazo |
| Resultados | pista (sin marco) | — | apuntando a una ventana |

---

## 3. Dos secuencias que se repiten

### 3.1 La transición entre etapas (de `bStageDone` a la bienvenida siguiente)

`t` = segundos desde que la etapa K avisa que terminó. Responde a C10, C11, C14, C15, C16.

| t | Se ve | Se oye | Gatillo → reacción |
|---|---|---|---|
| 0,0 | La mecánica ya cerró por su propio camino. Las herramientas dejan las manos | — | `bStageDone` → `StageOutro()` |
| 0,2 | **Alma aparece al costado** (`sc<K>_alma_side`, 1,2 s) | — | `Cierre_AlmaA` |
| 1,0 | Alma late con su voz | **frase de cierre** (nombra qué se le da al alma) | `Cierre_VozRetardo` |
| fin de voz − 1,0 | **El alma sale del HUD**: tiembla 0,35 s y vuela al frente (1,2 s) creciendo, con su anillo | soplo de salida | `Carga_SaleAntesFinVoz` |
| + 1,55 | El anillo se abre. **La esencia de la etapa** (motas de luz del color de la etapa) fluye desde el centro de la escena hacia la cavidad K, que se llena en 3,5 s. Las cavidades de las etapas anteriores **siguen encendidas** | carga que sube, cada etapa un poco más aguda | `Carga_Dur[K]` |
| + 5,05 | Pulso de asiento: la cavidad queda fija, onda suave, toque háptico | campana suave | `Carga_Asienta` |
| + 5,65 | **El alma vuelve al HUD** (1,2 s) achicándose, y se acomoda con un pequeño rebote | soplo de vuelta | `Carga_Vuelta`, `Carga_Nido` |
| + 7,15 + 0,3 | Alma, que miró la carga, habla | **invitación** (sin nombrar la etapa siguiente) | `Invita_Retardo` |
| fin de voz − 1,2 | **El velo empieza a cerrar** con el color de la etapa que viene (2,5 s). Alma se disuelve cuando el velo va por el 60 % | colchón de transición | `Invita_VeloAntesFinVoz`, `Trans_VeloCierra` |
| velo pleno | Debajo del velo: sale la celda K, entra la K+1, el usuario se reubica. **Sobre el velo se revela el título** de la etapa (1,2 s) | nota de cristal | `Trans_TituloRevelaA` · carga de la celda |
| velo pleno + 3,0 (y celda lista) | **El velo abre** (2,5 s) al entorno nuevo; el título se va en los primeros 1,2 s | — | `Trans_VeloMinimo` + evento "celda visible" (tope `Trans_CargaTope`) |
| apertura + 1,0 | **Alma aparece al centro** (`sc<K+1>_alma_in`) | — | `Alma_EntraTrasVelo` |
| apertura + 2,0 | — | **bienvenida** de la etapa nueva | `Alma_VozRetardo` |

**Silencios de voz resultantes**: ≈6,5 s durante la carga (llenos de acción y sonido) y ≈6,3 s de velo y título (con nota y colchón). Hoy son 12,3 s y 9,9 s casi vacíos. De cierre a bienvenida: ≈23 s (hoy ≈28 s); de mecánica a mecánica, sin contar instrucciones: ≈30 s (hoy 37–40 s).

**Si la celda tarda en cargar**: el velo y el título se quedan; nada se ve trabado porque el velo es un color parejo pegado a la cabeza.

### 3.2 Los colores y las frases de cada carga

| K | Etapa | Frase de cierre (nombra lo que se entrega) | Esencia que fluye al anillo | Invitación |
|---|---|---|---|---|
| 0 | Entering | `V6_17` *"Beautifully done… you and this place breathed as one. Let's give this breath to your soul."* | el aliento (la esfera de respiración se encoge y se vuelve luz) | `V6_18` *"Now… let's listen a little deeper."* |
| 1 | Recognizing | `V6_25` *"Well done… your heart has spoken. Let's give its rhythm to your soul."* | el pulso (una onda de la membrana) | `V6_26` *"Now… let your thoughts become quiet."* |
| 2 | Loving | `V6_38` *"Look how bright it has become. Let's give this stillness to your soul."* | la luz de la ameba central | `V6_39` *"Now… let's wake the body."* |
| 3 | Attracting | `V6_46` *"Let's charge this melody into your soul."* | los puntos de luz de las notas | `V6_47` *"One last stage. Now… you create."* |
| 4 | Surrounding | `V6_60` *"Let's give your creation to your soul."* | el dibujo, que se des-dibuja hacia el anillo | (carga final, §10) |

---

## 4. Inicio y Hall (≈ 2:10)

Responde a C01–C09. El Hall se conserva como lugar y como ritual; se aprieta el ritmo y se explican los tres gestos.

| # | t aprox. | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|---|
| H1 | 0–13 s | Negro. Se revela **SOUL CHARGER**, la bajada y los logos. Se van a los 10 s | música Ambient 1 | Partitura `Titulo_*` (sale a 10 s en vez de 17) | — |
| H2 | 11–31 s | Viaje en la niebla azul (20 s), que baja a oscuro; al final se enciende el Hall y se ve la puerta | `V6_01` *"What resonates inside you when you hear the word 'soul'?… What does it mean to you?"* · pausa · `V6_02` *"As you get comfortable in your seat, take a moment to listen… What is the sound of your soul?"* | pasos 1–5 de `BP_HallDirector_SC`; `JourneyTime` 20 | — |
| H3 | 31 s | El **timbre** late con luz. Debajo aparece una pista de texto: **"Touch the bell and hold"** | — | paso 6 → pista | a los 12 s (`FW_Bell`) el timbre suena solo |
| H4 | | La mano toca el timbre: se hunde, suena, y a 1,5 s (`BellHold`) la puerta Oeste se abre | timbre | contacto sostenido → puerta | — |
| H5 | +9 s | Entramos (6 s). **Alma aparece al centro** | `V6_03` *"Hi… I'm Alma. Here, your body speaks… and this place listens."* | pasos 9–11 | — |
| H6 | | Alma se corre al costado. Frente al usuario flota **una luz con forma de sensor**, girando. Entra el **panel**: título *CHOOSE YOUR HAND*, maqueta del mando que se acerca y toca la luz, línea *"Touch the light with the hand you want to use"* | `V6_04` *"Before we begin, reach out and touch this light with the hand you'd like to use. It will become your sensor… your connection with this place."* | paso 12 → panel | a los 10 s `V6_04h` *"Just reach out… and touch it."*; a los 15 s (`FW_Tool`) se elige la derecha |
| H7 | | **Tocar la luz**: la luz entra en el mando de esa mano, que **se transforma en el sensor** (0,3 s), con un pulso háptico. El panel se enciende y se funde. Desde aquí la obra recuerda la mano: en ninguna etapa se vuelve a preguntar | clic cálido | contacto → `bRightHanded` → mando-sensor | — |
| H8 | | Cinco almas aparecen en arco. **Panel**: *CHOOSE YOUR SOUL*, maqueta del mando con el gatillo latiendo y un láser fino hacia una ameba; etiquetas *Point* y *Pull the trigger*. Sale un láser de la mano elegida | `V6_05` *"Now, choose the soul that best represents you today. Point at the one that calls you… and pull the trigger."* | paso 14 | a los 10 s `V6_05h` *"Point at one… and pull the trigger."*; a los 20 s (`FW_Choose`) se elige la del centro |
| H9 | | **Elegir**: destello suave; las otras cuatro se apagan y se van. La elegida viene al frente y **su anillo se forma alrededor**, con cinco cavidades vacías. El panel se va | `V6_06` *"This is your soul."* | gatillo sobre un alma | — |
| H10 | | **Cinco baldosas** se elevan en cascada, una con cada palabra; con cada una **parpadea una cavidad** del anillo. Con la última frase parpadean las cinco | `V6_07a…e` *"Five stages await you: breath… heart… mind… sound… and movement."* · `V6_07f` *"Each one will charge a part of your soul."* | pasos 17–22 (un clip por baldosa) | — |
| H11 | | Las baldosas bajan. **El alma vuela con su anillo hasta el HUD** (1,6 s), que nace con una onda de luz, y se acomoda en su lugar | `V6_08` *"It will travel with you… right here. Now, follow me."* | pasos 23–25 | — |
| H12 | | Alma va a la puerta Este; el vidrio se enfría al color de Entering; la puerta se abre y avanzamos (8 s). Sobre los últimos 2,5 s **cierra el velo** del color de Entering y aparece **ENTERING** | colchón de transición | pasos 26–30 → `bHallDone` → transición §3.1 | — |

Notas:
- **La mano** (brief §2.1): se elige aquí, tocando. "Sensor" se nombra por primera vez cuando el mando se transforma, así en Entering *"your sensor"* ya significa algo. (C05)
- **El anillo se explica mostrándolo** (C07, C15): el usuario ve las cinco cavidades vacías y oye "each one will charge a part of your soul" antes de la primera carga.
- **Los únicos relevos son invisibles**: al elegir, el alma del Hall se reemplaza por el alma viajera en el mismo cuadro y con el mismo aspecto, tapado por el destello de la elección; y cada vez que entra o sale del HUD, el cambio ocurre en el mismo lugar, al mismo tamaño y con el mismo material. Para el usuario es un solo cuerpo hasta el final. (C08, B01)

---

## 5. Etapa 1 · ENTERING (respiración de BDW) (≈ 2:45)

Entorno: el valle (`BP_BreathValley_SC`) con su aire y su vida, tal como está. Mecánica y breathwork: los de `L_Demo_Breath`. Responde a C20–C22.

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| E1 | El velo abre al valle. Alma al centro | `V6_10` *"This is Entering. Imagine your breath like gentle waves… moving naturally within you."* (= `VO_10`) | §3.1 | — |
| E2 | Sobre "within you" Alma se corre al costado y entra el **panel** (paso 1 de 2): torso en línea fina con un punto de luz bajo las costillas; el mando-sensor se desliza y se apoya plano. Línea: *"Rest your sensor on your belly"* | `V6_11` *"Rest your sensor on your belly, just below your ribs."* | fin de `V6_10` − 1,5 s → panel + `BreathRig.SetRigActive(true)` | a los 12 s `V6_11h` *"A little lower… flat against your belly."*; a los 25 s pasa solo |
| E3 | **Sensor apoyado 1,5 s** (`bZone`): borde encendido, "ok". El punto de luz del torso se abre en **un aro que respira con el usuario**. Línea: *"Breathe slowly. The circle follows you"* | `V6_12` *"Now breathe, slowly. See? The circle follows you."* | umbral del rig → paso 2 | — |
| E4 | **Dos respiraciones**: "ok". El aro **sale del panel** y crece hacia el frente, donde se convierte en la esfera de respiración; el marco se funde. Aparece la guía (pacer) | — | `Breaths` ≥ 2 (o 20 s) → `StageIntro()` | pasa a los 20 s |
| E5 | La esfera y el valle se mueven con cada respiración (exploración, 20 s). **Alma se retira** al terminar la frase | `V6_13` *"Take a moment to explore… breathe as you like, and notice how everything moves with you."* (= `VO_11b`) | fin de voz → `Disappear`; +2 s → `StageBegin()` | la esfera se mueve chica y apagada (capa A) |
| E6 | La guía marca el ritmo | `V6_14` *"Now, let's breathe together. In through your nose… and out slowly through your mouth, as if through a straw. I'll guide you."* · `V6_15a` *"Three… two… one…"* · `V6_15b` *"Inhale."* | `V6_14` a `Entering_Explora` − (duración + 0,8); `V6_15b` cae exacto en el arranque del pacer | — |
| E7 | **3 ciclos 5-3-8** (inhalar, sostener, exhalar). La esfera crece y florece; el valle sube y baja | cada fase con su voz: `V6_16a` *"Breathe in."* · `V6_16b` *"Hold."* · `V6_16c` *"And breathe out… slowly."* | fases del pacer (`BreathCue` / `BreathSay` de la demo) | el pacer y la voz siguen; el valle responde menos |
| E8 | **Ciclo largo 5-3-10-5** | `V6_16d` *"One last time… breathe in deeply."* · `V6_16b` · `V6_16e` *"Now a long, slow exhale… all the way out."* · `V6_16f` *"Hold… with your lungs empty."* | penúltimo ciclo | — |
| E9 | **Suspiro 5-6**. La guía se apaga; la esfera queda respirando sola | `V6_16g` *"Breathe in through your nose."* · `V6_16h` *"And let it go, with a sigh… and a smile."* · `V6_16i` *"Now let your breath return to its natural rhythm."* | último ciclo → `bStageDone` | a `Etapa_Tope[0]` 110 s se pide el cierre |
| E10 | Cierre y carga (§3.1): `V6_17`, el aliento fluye al anillo, `V6_18` | | | |

**Instrucciones**: panel interactivo de 2 pasos. Lo que Beltrán llamó "horrible" (la tarjeta de la demo) desaparece; se conserva **su lógica**, que funcionaba: avanza con el umbral real y con la respiración real.

---

## 6. Etapa 2 · RECOGNIZING (latido de BDW) (≈ 2:30)

Entorno: el mar y la membrana del latido (`BP_HeartScape_SC`), polvo de la demo. Responde a C23, C24.

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| R1 | El velo abre al mar en calma. Alma al centro | `V6_20` *"This is Recognizing. Here, we listen to the heart."* | §3.1 | — |
| R2 | Alma al costado. **Panel** (1 paso): el torso, ahora con el punto de luz sobre el corazón; el mando-sensor se apoya ahí. Línea: *"Place your sensor on your heart"* | `V6_21` *"Place your sensor on your chest, over your heart… and stay still for a moment."* | fin de `V6_20` − 1 s → panel + `StageIntro()` | a los 12 s `V6_21h` *"A little higher… and very still."* (= `VO_16h`) |
| R3 | **Mano en el pecho y quieta**: el punto del torso se vuelve **un aro que late**; el mando vibra con cada pulso | latido | zona del pecho → `StageBegin()` (el latido corre ya en la instrucción, como en BDW) | a los 30 s entra el latido de respaldo (`BackupAfter`) |
| R4 | **Tres pulsos sentidos**: "ok"; el aro sale del panel hacia el horizonte y **sube la esfera** del latido (3 s). El marco se funde y Alma se retira | — | `HeartPulses` ≥ 3 (o 25 s) | pasa a los 25 s |
| R5 | Cada latido es **una** ola en la membrana, un sonido y un pulso en la mano | `V6_22` *"Can you hear your heartbeat?… Can you feel its rhythm?"* (= `VO_17a`) | primer pulso con la esfera arriba | sin mano en el pecho no hay pulso; vuelve al apoyarla |
| R6 | La escena respira con el pulso | `V6_23` *"Your heart has kept time for you, every moment of your life… quietly, without asking. Rest here, and thank it."* (= `VO_DH5`) | `Recog_Poema1A` 40 s | — |
| R7 | La esfera hace su vuelta (órbita) | `V6_24` *"Does gratitude flow through your heartbeat?"* (= `VO_17c`) | `OrbitAtBeat` y ≥ 10 s desde `V6_23` | — |
| R8 | 19 pulsos: la esfera baja, el mar vuelve | — | `StageBeats` → `bStageDone` | a `Etapa_Tope[1]` 105 s se pide el cierre |
| R9 | Cierre y carga: `V6_25`, una onda de la membrana fluye al anillo, `V6_26` | | | |

**Honestidad del dato** (R11): sin sensor cardíaco externo, el pulso que se siente lo marca la obra cuando la mano está en el pecho. La voz invita a sentir, no afirma medir. En resultados se muestra **cuántos latidos se sintieron**, no un BPM (salvo que haya señal real del Muse).

---

## 7. Etapa 3 · LOVING, el ejercicio de foco (≈ 2:20)

Base: `Test_Mind_Still` (la quietud trae a las amebitas, que cargan a la central). Se convierte en foco, como pide el brief §2.4. Responde a C25–C27.

### 7.1 La mecánica

- **Foco** `F` (0 a 1) = el usuario **mira la ameba central** (la dirección de su cabeza cae dentro de un cono de 10°; se pierde al salir de 14°) **y está quieto** (cabeza y manos; los mismos umbrales de Still). Sube en 0,7 s y cae cuatro veces más rápido.
- **Con foco**: la ameba central **se enciende** (más luz, más cálida), su ruido baja y su forma se redondea; el fluido de toda la escena **se aclara y se aquieta**; las amebitas de alrededor **se acercan de a una** y se funden en ella (7 s cada una): cada fusión es un pulso de luz, una nota de cristal, una vibración suave y **una palabra** que aparece un momento **dentro** de la ameba (CALM, TRUST, PATIENCE, GRATITUDE, CLARITY, PRESENCE), para que leerla sea seguir mirando.
- **Sin foco** (mirar a otro lado o moverse): en medio segundo **su luz se apaga**, **el ruido sube en ella y en toda la escena** (el fluido se revuelve, las amebitas retroceden y tiemblan), entra un murmullo grave, la vibración se corta, y **no carga**. Aparece un **punto guía** tenue donde apunta la cabeza, con un hilo hacia la ameba: muestra el camino de vuelta. Al volver, el punto se desvanece y todo se calma otra vez.
- **No hay punto de mira permanente**: cuando hay foco, no hay nada que distraiga.
- La ameba central está a la altura de los ojos y crece de forma lineal con lo cargado, sin achicarse (decisiones del 11-20).

### 7.2 La escena

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| L1 | El velo abre al fluido, movido. Al frente, una ameba chica y dormida; alrededor, lejos, seis amebitas tenues. Alma al centro, delante | `V6_30` *"This is Loving. Here, there is nothing to do… only one place to rest your attention."* | §3.1 | — |
| L2 | Alma al costado. **Panel narrativo**: una ameba, una línea de mirada que se posa en ella (se enciende, los puntos se acercan) y que se va (se apaga, los puntos se dispersan). Línea 1: *"Look at the light and stay with it"*. Línea 2: *"If you drift away, just come back"* | `V6_31` *"Look at the light in front of you… and simply stay with it."* · `V6_32` *"When your gaze rests and your body is still, everything around you grows calm. If you drift away… it stirs. Just come back."* | tabla `Loving_Tut` de la Partitura (panel narrativo: avanza con la voz) | — |
| L3 | El panel se funde. Alma **se disuelve hacia la ameba**, que queda sola al frente | `V6_33` *"Rest your eyes on it… and let everything else go."* | fin de `V6_32` → `StageIntro()`; fin de `V6_33` → Alma se retira | — |
| L4 | **Primera mirada sostenida 1,5 s**: la ameba se enciende, la escena se aquieta por primera vez | `V6_34` *"There… stay with it."* · tono que se asienta | `F` > 0,8 durante 1,5 s → `StageBegin()` | a los 10 s empieza igual |
| L5 | Las amebitas llegan de a una: pulso, palabra, vibración | notas de cristal que suben | fusión de cada amebita | **gracia**: si en 35 s no se fundió ninguna, el cono se abre a 14°/20° y el umbral de foco baja |
| L6 | (si se distrae 3 s) todo se revuelve; punto guía | `V6_35a` *"…and come back. Gently."* (la segunda vez: `V6_35b` *"It's alright… come back to the light."*) | `F` < 0,3 durante 3 s; máximo 2 veces, 20 s entre una y otra | — |
| L7 | La ameba ya brilla a medias | `V6_36` *"Where your attention rests… light gathers."* | segunda fusión (y Alma libre) | a los 40 s |
| L8 | Todo muy quieto | `V6_37` *"And relax… and relax… and relax."* | cuarta fusión | a los 62 s |
| L9 | La sexta se funde: la ameba llena de luz cálida, la escena en calma total, 4 s | — | 6 fusiones → cierre → `bStageDone` | a `Etapa_Tope[2]` 90 s las que faltan llegan solas en 2 s; la ameba queda menos brillante |
| L10 | Cierre y carga: Alma reaparece al costado, `V6_38`; la luz de la ameba fluye al anillo; `V6_39` | | | |

**Instrucciones**: panel solo narrativo (16 s). La confirmación ocurre en la experiencia: la primera mirada sostenida la pone en marcha, y la obra responde en el acto, que es la mejor explicación.

---

## 8. Etapa 4 · ATTRACTING, el hang (≈ 3:05)

Base: `Test_Attract_ContraluzV4` (valle oscuro, trama orgánica, pozos de luz, cometas que vuelven al hang, eco). Responde a C28, C29 y al brief §2.3.

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| A1 | El velo abre al valle en penumbra. Alma al centro. Sobre "waiting for you", **el hang sube** frente al usuario, a la altura del regazo (2,4 s), con un brillo que lo recorre | `V6_40` *"This is Attracting. Every sound here is waiting for you."* | §3.1; fin de voz − 1,5 s → `StageIntro()` | — |
| A2 | Alma al costado. **Panel**: el mando golpea un disco con la punta: suave (onda chica), fuerte (onda grande). Línea: *"Strike a note with the tip of your controller"*. En las manos del usuario, **las manos se vuelven los dos mandos** (aparecen con luz) | `V6_41` *"Strike a note with the tip of your controller. Soft or strong… it listens."* | `StageIntro()` → el hang se activa | a los 10 s `V6_41h` *"Go on… touch any note."*; a los 22 s (`Instr_Tope[3]`) sigue solo |
| A3 | **Tres notas**: cada una hunde su tecla, abre su aro y manda un pulso por el suelo hasta el horizonte. A la tercera, "ok", el panel se funde | hang | 3 notas → `StageBegin()` | — |
| A4 | Entra el bordón. El valle empieza a aclarar con cada nota. **Alma se retira** | `V6_42` *"Now play… and listen to what comes back."* | `StageBegin()` | — |
| A5 | **Llamada y respuesta**: cada nota florece como un pozo de luz en el horizonte y **vuelve** 4 a 8 s después como eco, por su riel, hasta entrar bajo el hang. Las motas se juntan y giran con el progreso | hang + ecos + bordón que crece | mecánica V4 sin cambios | si pasan 15 s sin tocar: `V6_43` *"Touch a note… the place will answer."* (máx. 2). Si pasan 35 s: **el lugar toca una frase lenta por su cuenta** hasta que el usuario toque |
| A6 | El mundo responde cada vez más | `V6_44` *"Can you feel your magnetism?… What are you attracting?"* (= `VO_27b`) | `Attr_PoemaA` 35 s y ≥ 8 notas (si no, a los 50 s) | — |
| A7 | **Coda** (36 s): el valle pasa a ámbar; el mundo toca **todas las notas guardadas**; las motas forman un anillo que gira. El hang sigue ahí y se puede tocar | `V6_45` *"Listen… this is your melody."* (= `VO_28`) a los 6 s de coda | `Etapa_Tope[3]` 95 s → `StageRequestEnd()` → coda | sin notas guardadas, la coda toca la frase del lugar |
| A8 | **El hang se va** (últimos 6 s de la coda): las teclas se desprenden de aguda a grave y se van por sus rieles hacia el horizonte; la del centro, última; el cuerpo se hunde. Los mandos se disuelven y **vuelven las manos** | notas que se deshacen hacia arriba | coda − 6 s → desarme (`AwDismantle`); fin de coda → `bStageDone` | — |
| A9 | Donde estaba el hang queda un punto de luz. **Alma aparece** al costado. Los puntos de luz de las notas vuelan al anillo | `V6_46` *"Let's charge this melody into your soul."* (= `VO_29`) | §3.1 | — |
| A10 | Invitación | `V6_47` *"One last stage. Now… you create."* (= `VO_30`) | | |

**Cómo indica el usuario que entendió**: tocando tres notas. **Cómo responde la obra**: en el instante (tecla, aro, pulso, háptica) y con retraso (el eco que vuelve). **Qué voces hay al terminar**: `V6_45` en la coda, `V6_46` con Alma. **Cómo se va el hang**: desarmándose por los mismos rieles por donde viajó su sonido. **Cuándo aparece Alma**: cuando la última tecla se fue. **El paso a la carga**: su melodía, hecha puntos de luz, es lo que llena la cuarta cavidad.

---

## 9. Etapa 5 · SURROUNDING, el dibujo de Inner Canvas (≈ 3:05 hasta el fin del dibujo)

Base: el dibujo de Inner Canvas (plugin `SC_Draw` con sus valores) sobre el océano `BP_DrawSea_SC`. Sentado: sin límites de espacio. Responde a C30–C33.

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| S1 | El velo abre al océano. Alma al centro | `V6_50` *"This is Surrounding, the final stage of your journey. Use this space as a canvas… to create your own world."* (= `VO_31`) | §3.1 | — |
| S2 | Alma al costado. **Panel** (tutorial de Inner Canvas): la paleta real y el mando-pincel grandes dentro del marco | `V6_51` *"This is your palette… and this is your brush."* | `Surr_Tut[0]` 0,8 | — |
| S3 | Etiquetas en cascada, cada una con su línea y su zona resaltada: **Color**, **Brush**, **Size** | `V6_52` *"Choose a color, a brush, and the size of your stroke."* | `Surr_Tut[1]` 4,6 | — |
| S4 | Etiquetas **Undo** y **Redo** | `V6_53` *"These two undo, and bring back, your last stroke."* | `Surr_Tut[2]` 9,4 | — |
| S5 | Las etiquetas se van. **Demostración**: la punta del pincel toca un color, toca un pincel, y dibuja un trazo en S con el gatillo apretado | `V6_54` *"Touch the palette with the tip of the brush to choose. Then hold the trigger… and draw."* | `Surr_Tut[3]` 13,6 | — |
| S6 | El panel se funde. **La paleta y el pincel aparecen en las manos** del usuario (la mano elegida en el Hall dibuja). Alma se retira | `V6_55` *"The canvas is yours."* | `Surr_Tut[4]` 21,8 → `StageIntro()`; +0,6 → `StageBegin()` | a los 12 s sin trazo: `V6_55h` *"Hold the trigger… and move your hand."* |
| S7 | **Dibujo libre.** El reloj de la etapa arranca con el primer trazo. No hay reloj a la vista: la tinta que queda se ve en el arco de la paleta | música del océano | primer trazo (o 12 s) | sin trazos, la etapa cierra igual y el final usa solo la luz del océano |
| S8 | — | `V6_56` *"A painting of love, a dance of life, an image of the soul."* (= `VO_32`) | `Surr_Poema1A` 35 s (y no dibujando en ese instante: espera hasta 4 s a que suelte el gatillo) | — |
| S9 | — | `V6_57` *"Can your emotions become visible textures?"* (= `VO_32b`) | `Surr_Poema2A` 80 s | — |
| S10 | El arco de tinta late | `V6_58` *"Take your time… a few last strokes."* | 20 s antes de `Etapa_Tope[4]` (135 s), o tinta ≤ 15 % | — |
| S11 | La paleta y el pincel se disuelven; vuelven las manos. **El dibujo se junta**: se des-dibuja y vuelve a dibujarse más chico, frente al usuario, y da una vuelta lenta (9 s). Alma todavía no está: es su voz | `V6_59` *"Now let it rest… and look at what you carried inside."* | tiempo o tinta → `StageRequestEnd()` → presentación → `bStageDone` | — |

**Instrucciones**: el tutorial de Inner Canvas comprimido de 27 a 22 s (cinco frases en vez de nueve) y sin la elección de mano. La confirmación es el primer trazo.

---

## 10. El final continuo (≈ 0:35 de carga y viaje)

Un solo plano, sin cortes. Responde a C40, C41 y a B01–B09. `F` = segundos desde que termina la presentación del dibujo (`bStageDone` de Surrounding).

| F | Se ve | Se oye | Gatillo → reacción |
|---|---|---|---|
| 0,2 | **Alma aparece** al costado y mira el dibujo, que sigue girando despacio | — | `bStageDone` de Surrounding + `Cierre_AlmaA` |
| 1,0 | — | `V6_60` *"Let's give your creation to your soul."* | `Cierre_VozRetardo` |
| 3,0 | **El alma sale del HUD** y vuela al frente (1,2 s). Su anillo se abre: cuatro cavidades encendidas, una vacía | soplo de salida | `Carga_SaleAntesFinVoz` |
| 4,2–8,2 | **El dibujo se des-dibuja** trazo a trazo; su luz corre hacia el anillo y **llena la quinta cavidad** | carga que sube | `Carga_Dur[4]` 4 s |
| 8,2–11,2 | **Las cinco encendidas.** El anillo empieza a girar, cada vez más rápido; el halo crece; los mandos vibran en aumento. A la vez **el océano se apaga hacia la oscuridad** y Alma se disuelve con él. Quedan el alma y su anillo, brillando solos | crescendo | `Final_Giro` 3 s · `Final_NegroRampa` 3 s |
| 11,2 | **Estallido de luz** cálida que llena la vista medio segundo y se retira | `V6_61` *"Your soul is fully charged."* **sobre el estallido** | fin del giro |
| 13,4 | **El anillo se desprende**: se abre, se aleja del alma en cinco arcos de luz y se deshace en chispas (1,2 s) | cristal que se suelta | fin de `V6_61` · `Final_AnilloSuelta` |
| 14,6 | El alma, sola y libre, respira en la oscuridad (0,8 s). Se encoge apenas (0,3 s)… | silencio breve | `Final_Pausa`, `Final_Anticipo` |
| 15,7 | …y **parte como un cometa**, hacia adelante y arriba, dejando una estela. Polvo de estrellas empieza a correr hacia el usuario: **vamos detrás de ella**. El cometa se mantiene a la vista, adelante, meciéndose | vuelo: viento suave y destellos; la música sube | `Final_Viaje` 9 s |
| (16–25) | *(Debajo de la oscuridad: el océano se esconde, entra la celda del Hall, el usuario se reubica frente a la puerta Este, se arma el panel de resultados. Nada de esto se ve: el polvo y el cometa están pegados a la mirada)* | | carga de `V6_Hall` |
| 24,7 | El polvo ralea. **De la misma oscuridad emergen las luces del Hall** (1,5 s): estamos afuera, frente a la puerta Este, que se abre. El cometa la cruza | — | celda lista y `Final_Viaje` cumplido → `HallReturn` |
| 26–33 | **Entramos detrás del cometa** (6 s). Frena con suavidad, como algo con peso, y se queda flotando a la izquierda de donde aparecerá el panel | `V6_62` *"As you gently return… notice what has changed."* (= `VO_34a`) | caminata de regreso del Hall |
| 33 | La puerta se cierra detrás. → §11 | | `bReturnDone` |

Por qué no hay cortes:
- **Un solo cuerpo**: el alma que estaba en el HUD es la que se carga, la que parte, la que cruza la puerta y la que se posa. (B01)
- **Un solo oscuro**: el que apaga el océano es el mismo que atraviesa el cometa y el mismo del que salen las luces del Hall. No hay velo que cierre y abra, ni Hall apagado a la vista. (B02)
- **Un solo traslado del usuario**, dentro del oscuro, con el polvo y el cometa pegados a la cámara. (B03)
- **El dibujo no "desaparece"**: se entrega. Y vuelve en resultados, dibujándose. (B06)
- **La voz cae en el clímax**, no después. (C40)

---

## 11. Hall de resultados, SHARE, constelación y créditos (≈ 2:05)

### 11.1 Composición (responde a B10–B12, C42)

El usuario queda sentado en `StopCard`. Todo entra en **±30° de la mirada**, salvo Alma. Ángulos desde el frente del usuario; alturas respecto de los ojos.

| Elemento | Dónde | Distancia | Tamaño | Notas |
|---|---|---|---|---|
| **Panel "YOUR JOURNEY"** | centro (0°), centro del panel 8 cm bajo los ojos | **1,61 m** | **100 × 56 cm**, curvo (radio 1,6 m): 34° × 20° | el marco y la técnica de texto de los resultados de BDW, ya probados como nítidos en el Quest |
| **Tu alma** | 27° a la izquierda, 5 cm bajo los ojos | 1,5 m | **16 cm** de diámetro (≈6°), con halo suave, sin anillo | hoy: anillo de 87 cm |
| **Tu dibujo** | 27° a la derecha, 10 cm bajo los ojos | 1,5 m | cabe en una esfera de **36 cm** (≈14°), gira a 12°/s | hoy: escala × 55, a 20°/s |
| **Alma** | 45° a la izquierda, a la altura de los ojos | 2,2 m | escala 0,5 | acompaña la lectura; después se acerca a los botones |
| **Botones SHARE / KEEP** | centro, 42 cm bajo los ojos, separados ±16 cm, inclinados 15° | 1,5 m | los de `BP_ShareButton_SC` | aparecen con la pregunta |
| **Franja de texto** | dentro del panel, banda inferior | — | letra de 26 mm (0,9°) | muestra la frase del elemento apuntado |

El panel tiene **cuatro ventanas** (rótulos de 24–26 mm, número grande de 100 mm):

| Ventana | Muestra | De dónde sale el dato |
|---|---|---|
| **BREATH** | un círculo por ciclo guiado; más lleno = más cerca del ritmo | `BP_BreathStage_SC.GetCycleScores` |
| **HEART** | un punto por latido sentido y el total | cuenta de pulsos con la mano en el pecho |
| **FOCUS** | una barra del tiempo en foco y las 6 luces reunidas | `BP_LovingFocus_V6_SC` |
| **MELODY** | las notas tocadas, como puntos sobre una vuelta | notas guardadas por el hang |

### 11.2 La escena

| # | Se ve | Se oye | Gatillo → reacción | Si no hace nada |
|---|---|---|---|---|
| X1 | **El panel aparece** (luz primero, 1,2 s), ya armado. Alma aparece a la izquierda | entrada de panel | `bReturnDone` + `Res_PanelA` 0,6 · `Res_AlmaA` 1,2 | — |
| X2 | Con cada palabra **se enciende su ventana** (y un tic de cristal): *breath*, *heartbeat*, *focus*, *melody*. Con *"what you carry inside"*, **el dibujo se dibuja** a la derecha, trazo a trazo | `V6_63` *"Welcome back. This is what I could perceive of you: your breath… your heartbeat… your focus… your melody… and what you carry inside."* | marcas de tiempo del propio clip (`Res_Voz63_Cues`) | — |
| X3 | Sale el láser de la mano elegida. Bajo el panel, pista: **"Point to look closer"** | `V6_64` *"Point at anything you'd like to see closer."* | fin de `V6_63` + 0,5 | — |
| X4 | **Al apuntar** una ventana, el alma o el dibujo: el elemento se aclara, suena un toque, y en la franja aparece su frase (tabla de abajo). Sobre **MELODY**, el gatillo **vuelve a tocar la melodía** | hover de BDW | láser sobre el elemento | `Res_Explorar` 18 s; si ya recorrió los seis, sigue 3 s después |
| X5 | Aparecen **SHARE** y **KEEP** | `V6_65` *"Would you like to share your journey? Your soul would join the constellation."* (= `VO_36b`) | fin de la exploración | a los 8 s `V6_66` *"Point at your answer… and pull the trigger."*; a los 25 s (`Res_Cortafuegos`) se elige **KEEP** |
| X6a | **SHARE**: el panel, el dibujo y los botones se funden. El alma se eleva y **va hacia la puerta Oeste**, que se abre a su paso. La seguimos (7 s). El Hall se apaga detrás | `V6_67` *"Your soul will lead the way."* (= `VO_35a`) | gatillo sobre SHARE | — |
| X6b | **KEEP**: todo se funde. El alma **viene hacia el usuario** y se disuelve en su pecho con un pulso cálido en las dos manos. Alma va a la puerta, que se abre; la seguimos | `V6_68` *"Then keep it close. Follow me."* | gatillo sobre KEEP | — |
| X7 | **La constelación**: oscuridad con las luces de quienes pasaron antes. (SHARE) El alma **llega volando** y ocupa su lugar: una luz más | (SHARE) `V6_69` *"Every soul that passed through here left a light. Now, yours is among them."* (= `VO_35b`) · (KEEP) `V6_69k` *"Every soul that passed through here left a light. Yours stays with you."* | `Const_Voz` 6 s | — |
| X8 | **Créditos** (§14) sobre la constelación, 45 s | `V6_70` *"If your soul left you a gift today… what would it be? Hold it softly throughout your day. Thank you for showing up."* (= `VO_37`) | fin de la voz anterior + 0,6 | — |
| X9 | Los créditos se van. Texto solo: **"You can take off your headset now."** Fundido lento | `V6_71` *"You can take off your headset now."* | `Creditos_Dur` | a los 20 s la obra vuelve al inicio |

**Texto al apuntar** (dos líneas, letra de 26 mm; título en mayúsculas + frase):

| Elemento | Título | Frase |
|---|---|---|
| BREATH | YOUR BREATH | One circle for each cycle you breathed with the place. |
| HEART | YOUR HEART | Every beat you felt with your hand on your chest. |
| FOCUS | YOUR FOCUS | The time your attention rested, and the light it gathered. |
| MELODY | YOUR MELODY | The notes you played. Pull the trigger to hear them again. |
| El alma | YOUR SOUL | Charged by your breath, heart, focus, sound and movement. |
| El dibujo | YOUR DRAWING | What you carried inside, given a shape. |

Cambios de criterio:
- **KEEP en vez de DON'T SHARE**: la opción de no compartir deja de ser una negación y tiene su propio final bello.
- **Si nadie elige, no se comparte.** Compartir exige un gesto (coherente con la colaboración de bioética).
- **Solo datos medidos** (R11): desaparecen NEURAL ACTIVITY y CALM INDEX simulados. Si hay Muse real conectado, HEART agrega el pulso por minuto.

---

## 12. Lista de voces (82 líneas, 86 archivos, ≈4.600 caracteres)

**Receta única** (toda la V6 se genera en una tanda, cruda, sin ningún proceso): voz **Soul Charger Woman** (`vJQtyq8I9JyhL0Xpkd5I`), `eleven_multilingual_v2`, stability 0,75, similarity 0,80, style 0, speed 0,925, speaker boost. Salida `pcm_24000` → wav mono. Nivel: una sola perilla en Unreal (`VoiceVol` del director V6). Los assets actuales no se tocan.

Columna **Origen**: `=` mismo texto que un asset existente (ese asset es el **plan B** si ElevenLabs falla) · `≈` texto ajustado · `nueva`.

| Clip | Texto exacto | Origen | Dónde |
|---|---|---|---|
| V6_01 | What resonates inside you when you hear the word "soul"?… What does it mean to you? | = `VO_01a` | H2 |
| V6_02 | As you get comfortable in your seat, take a moment to listen… What is the sound of your soul? | = `VO_01c` | H2 |
| V6_03 | Hi… I'm Alma. Here, your body speaks… and this place listens. | = `VO_02` | H5 |
| V6_04 | Before we begin, reach out and touch this light with the hand you'd like to use. It will become your sensor… your connection with this place. | ≈ `VO_03` | H6 |
| V6_04h | Just reach out… and touch it. | ≈ `VO_03h` | H6 |
| V6_05 | Now, choose the soul that best represents you today. Point at the one that calls you… and pull the trigger. | = `VO_04` | H8 |
| V6_05h | Point at one… and pull the trigger. | nueva | H8 |
| V6_06 | This is your soul. | ≈ `VO_05` | H9 |
| V6_07a–e | Five stages await you: breath… / heart… / mind… / sound… / and movement. *(una toma, cortada en 5 por las pausas)* | nueva (reemplaza `VO_06b–f`) | H10 |
| V6_07f | Each one will charge a part of your soul. | ≈ `VO_06g` | H10 |
| V6_08 | It will travel with you… right here. Now, follow me. | ≈ `VO_07` | H11 |
| V6_10 | This is Entering. Imagine your breath like gentle waves… moving naturally within you. | = `VO_10` | E1 |
| V6_11 | Rest your sensor on your belly, just below your ribs. | ≈ `VO_11` + `VO_IB2` | E2 |
| V6_11h | A little lower… flat against your belly. | ≈ `VO_11h` | E2 |
| V6_12 | Now breathe, slowly. See? The circle follows you. | ≈ `VO_IB3` | E3 |
| V6_13 | Take a moment to explore… breathe as you like, and notice how everything moves with you. | = `VO_11b` | E5 |
| V6_14 | Now, let's breathe together. In through your nose… and out slowly through your mouth, as if through a straw. I'll guide you. | ≈ `VO_12` + `VO_DB2` | E6 |
| V6_15a | Three… two… one… | ≈ `VO_12c` | E6 |
| V6_15b | Inhale. | ≈ `VO_12c` | E6 |
| V6_16a | Breathe in. | = `VO_BI2` | E7 |
| V6_16b | Hold. | = `VO_BH` | E7, E8 |
| V6_16c | And breathe out… slowly. | ≈ `VO_BE2` | E7 |
| V6_16d | One last time… breathe in deeply. | = `VO_BF1` | E8 |
| V6_16e | Now a long, slow exhale… all the way out. | = `VO_BF2` | E8 |
| V6_16f | Hold… with your lungs empty. | ≈ `VO_BF3` | E8 |
| V6_16g | Breathe in through your nose. | = `VO_BF4` | E9 |
| V6_16h | And let it go, with a sigh… and a smile. | = `VO_BF5` | E9 |
| V6_16i | Now let your breath return to its natural rhythm. | = `VO_BF6` | E9 |
| V6_17 | Beautifully done… you and this place breathed as one. Let's give this breath to your soul. | ≈ `VO_13` | cierre K0 |
| V6_18 | Now… let's listen a little deeper. | ≈ `VO_14` | invitación K0 |
| V6_20 | This is Recognizing. Here, we listen to the heart. | ≈ `VO_15` | R1 |
| V6_21 | Place your sensor on your chest, over your heart… and stay still for a moment. | ≈ `VO_16` | R2 |
| V6_21h | A little higher… and very still. | = `VO_16h` | R2 |
| V6_22 | Can you hear your heartbeat?… Can you feel its rhythm? | = `VO_17a` | R5 |
| V6_23 | Your heart has kept time for you, every moment of your life… quietly, without asking. Rest here, and thank it. | = `VO_DH5` | R6 |
| V6_24 | Does gratitude flow through your heartbeat? | = `VO_17c` | R7 |
| V6_25 | Well done… your heart has spoken. Let's give its rhythm to your soul. | ≈ `VO_18` | cierre K1 |
| V6_26 | Now… let your thoughts become quiet. | ≈ `VO_19` | invitación K1 |
| V6_30 | This is Loving. Here, there is nothing to do… only one place to rest your attention. | nueva (reemplaza `VO_20`) | L1 |
| V6_31 | Look at the light in front of you… and simply stay with it. | nueva | L2 |
| V6_32 | When your gaze rests and your body is still, everything around you grows calm. If you drift away… it stirs. Just come back. | nueva | L2 |
| V6_33 | Rest your eyes on it… and let everything else go. | nueva | L3 |
| V6_34 | There… stay with it. | nueva | L4 |
| V6_35a | …and come back. Gently. | nueva | L6 |
| V6_35b | It's alright… come back to the light. | nueva | L6 |
| V6_36 | Where your attention rests… light gathers. | nueva | L7 |
| V6_37 | And relax… and relax… and relax. | nueva | L8 |
| V6_38 | Look how bright it has become. Let's give this stillness to your soul. | nueva (reemplaza `VO_23b`) | cierre K2 |
| V6_39 | Now… let's wake the body. | ≈ `VO_25` | invitación K2 |
| V6_40 | This is Attracting. Every sound here is waiting for you. | ≈ `VO_26` | A1 |
| V6_41 | Strike a note with the tip of your controller. Soft or strong… it listens. | nueva | A2 |
| V6_41h | Go on… touch any note. | nueva | A2 |
| V6_42 | Now play… and listen to what comes back. | nueva | A4 |
| V6_43 | Touch a note… the place will answer. | nueva | A5 |
| V6_44 | Can you feel your magnetism?… What are you attracting? | = `VO_27b` | A6 |
| V6_45 | Listen… this is your melody. | = `VO_28` | A7 |
| V6_46 | Let's charge this melody into your soul. | = `VO_29` | cierre K3 |
| V6_47 | One last stage. Now… you create. | = `VO_30` | invitación K3 |
| V6_50 | This is Surrounding, the final stage of your journey. Use this space as a canvas… to create your own world. | = `VO_31` | S1 |
| V6_51 | This is your palette… and this is your brush. | ≈ `IC_14` | S2 |
| V6_52 | Choose a color, a brush, and the size of your stroke. | nueva (reúne `IC_15–17`) | S3 |
| V6_53 | These two undo, and bring back, your last stroke. | nueva (reúne `IC_18–19`) | S4 |
| V6_54 | Touch the palette with the tip of the brush to choose. Then hold the trigger… and draw. | ≈ `IC_21` | S5 |
| V6_55 | The canvas is yours. | ≈ `IC_27` | S6 |
| V6_55h | Hold the trigger… and move your hand. | ≈ `VO_32h` | S6 |
| V6_56 | A painting of love, a dance of life, an image of the soul. | = `VO_32` | S8 |
| V6_57 | Can your emotions become visible textures? | = `VO_32b` | S9 |
| V6_58 | Take your time… a few last strokes. | nueva (reemplaza `VO_32c`) | S10 |
| V6_59 | Now let it rest… and look at what you carried inside. | nueva | S11 |
| V6_60 | Let's give your creation to your soul. | nueva | final |
| V6_61 | Your soul is fully charged. | = `VO_33` | final |
| V6_62 | As you gently return… notice what has changed. | = `VO_34a` | final |
| V6_63 | Welcome back. This is what I could perceive of you: your breath… your heartbeat… your focus… your melody… and what you carry inside. | ≈ `VO_34b` ("calm" → "focus") | X2 |
| V6_64 | Point at anything you'd like to see closer. | nueva | X3 |
| V6_65 | Would you like to share your journey? Your soul would join the constellation. | = `VO_36b` | X5 |
| V6_66 | Point at your answer… and pull the trigger. | = `VO_36p` | X5 |
| V6_67 | Your soul will lead the way. | = `VO_35a` | X6a |
| V6_68 | Then keep it close. Follow me. | nueva | X6b |
| V6_69 | Every soul that passed through here left a light. Now, yours is among them. | = `VO_35b` | X7 |
| V6_69k | Every soul that passed through here left a light. Yours stays with you. | nueva | X7 |
| V6_70 | If your soul left you a gift today… what would it be? Hold it softly throughout your day. Thank you for showing up. | = `VO_37` | X8 |
| V6_71 | You can take off your headset now. | ≈ `IC_31` | X9 |

**Resumen**: 86 archivos (contando los cinco cortes de `V6_07`): **31 con texto idéntico** a un asset actual, **27 ajustados** y **28 nuevos**. Se dejan de usar: `VO_01b`, `VO_06b–f`, `VO_12`, `VO_20`, `VO_22`, `VO_23`, `VO_23b`, `VO_27`, `VO_27c`, `VO_27d`, `VO_27h`, `VO_32c`, `VO_32d` y las voces de instrucción de la demo e Inner Canvas.

**Marcas de tiempo**: `V6_07` y `V6_63` se piden con el endpoint `with-timestamps`; de ahí salen los cortes de `V6_07a–e` y las cinco marcas de `Res_Voz63_Cues`. Es el único caso en que un tiempo sale de un audio, y es una voz (regla de los tiempos).

---

## 13. Efectos de sonido nuevos (ElevenLabs, `sound-generation`)

Todos provisorios hasta la pasada de Beltrán; se usan sin procesar (solo conversión de formato) y su nivel se ajusta en Unreal. Las animaciones **no** dependen de su duración.

| Asset | Dónde suena | Duración | Prompt |
|---|---|---|---|
| `SFX_V6_VeilClose` | el velo cierra | 2,5 s | soft airy whoosh swelling into a warm sustained pad, gentle, meditative, no percussion |
| `SFX_V6_VeilOpen` | el velo abre | 2,5 s | warm sustained pad gently dissolving into soft open air, calm, meditative, no percussion |
| `SFX_V6_Title` | aparece el título de la etapa | 3 s | single soft glass bell tone with a long shimmering tail, calm, deep, in D |
| `SFX_V6_StepOk` | un paso del panel cumplido | 1 s | tiny gentle positive chime, two soft ascending glass notes, very subtle |
| `SFX_V6_HandChosen` | la luz entra en el mando | 1,5 s | soft magnetic click followed by a warm glowing bloom, gentle, close |
| `SFX_V6_SoulOut` | el alma sale del HUD | 1,2 s | small luminous object whooshing softly forward, delicate sparkling air trail, gentle rising pitch |
| `SFX_V6_ChargeFill` | se llena una cavidad | 3,5 s | warm energy slowly swelling, deep soft hum rising with shimmering harmonics, smooth, ends unresolved |
| `SFX_V6_ChargeSet` | la cavidad queda fija | 1,5 s | soft resonant bell bloom with a warm low pulse, satisfying, calm, short tail |
| `SFX_V6_SoulBack` | el alma vuelve al HUD | 1,2 s | small luminous object gliding softly back and settling, delicate sparkle, gentle falling pitch |
| `SFX_V6_FinalCharge` | giro de la carga final | 3 s | powerful but soft energy crescendo, rising shimmering harmonics and deep swell, building tension, no percussion |
| `SFX_V6_FinalBurst` | el estallido | 4 s | bright warm burst of light, wide shimmering bloom with a deep soft impact and a long airy tail |
| `SFX_V6_RingRelease` | el anillo se desprende | 2 s | delicate glass ring releasing and dissolving into fine sparkles, airy, gentle |
| `SFX_V6_Comet` | el viaje del cometa | 10 s | smooth continuous flight through open space, soft wind and sparkling trail, calm, wide, steady |
| `SFX_V6_Arrive` | el cometa frena y se posa | 2,5 s | gentle deceleration of a glowing object, soft landing bloom, warm and round |
| `SFX_V6_FocusOn` | Loving: se recupera el foco | 1,2 s | calm settling tone, soft low hum resolving into stillness |
| `SFX_V6_FocusStir` | Loving: se pierde el foco (en bucle, sube con la distracción) | 6 s | restless underwater turbulence, low uneasy murmur, soft and continuous, no melody |
| `SFX_V6_HangRise` | sube el hang | 2,5 s | soft metallic shimmer rising, a handpan gently resonating as it emerges, warm |
| `SFX_V6_HangLeave` | el hang se desarma | 5 s | handpan notes dissolving upward one by one into airy shimmer, gentle, descending in pitch |
| `SFX_V6_ResultTick` | se enciende una ventana | 0,8 s | soft glass tick with a tiny shimmer, subtle |

Se reutilizan sin cambios (de Beltrán): `SND_IC_PaletteIn` (entra el panel y las herramientas), `SND_Demo_InOut` (sale el panel, entra el cuadro de resultados), `SND_Demo_HoverOn/Out` (apuntar), `SND_IC_DrawIn/Out` (aparece y se va el dibujo), `SND_Demo_Amb*` y los ambientes del Hall.

---

## 14. Créditos (oficiales, sin cambios)

Bajo el título **SOUL CHARGER** — *A VR interactive biofeedback experience*:

- Created and produced by **Alma Digital Studio**
- Written and directed by **Vicente Manzano**
- Music by **Vicente Manzano**
- Development director: **Beltrán Lihn**
- Development assistant: **Nicolás Perilli**
- In collaboration with the **Johns Hopkins Berman Institute of Bioethics**

Se usan las texturas actuales (`MI_Credit_Title`, `MI_Credit_Sub`, `MI_Credit_CR1…CR6`). No se agrega ni se abrevia nada. (La atribución de las manos de Inner Canvas queda como decisión de Beltrán: ver `RESUMEN-PARA-BELTRAN.md`.)

---

## 15. Duraciones

| Tramo | Nominal | Corte de 15 min | Perilla que lo acorta |
|---|---|---|---|
| Inicio y Hall | 2:10 | 2:10 | — |
| Entering | 2:45 | 2:25 | `Entering_Ciclos` 3 → 2 |
| Recognizing | 2:30 | 2:15 | `Etapa_Tope[1]` 105 → 90 |
| Loving | 2:20 | 2:10 | `Etapa_Tope[2]` 90 → 80 |
| Attracting | 3:05 | 2:40 | `Etapa_Tope[3]` 95 → 70 |
| Surrounding | 3:05 | 2:30 | `Etapa_Tope[4]` 135 → 100 |
| Final continuo | 0:35 | 0:35 | — |
| Resultados, SHARE, constelación, créditos | 2:00 | 1:35 | `Res_Explorar` 18 → 12, `Creditos_Dur` 45 → 30 |
| **Total** | **≈ 17:30** | **≈ 15:20** | |

Sin usuario (nadie hace nada, todos los topes): ≈ 19:30.
