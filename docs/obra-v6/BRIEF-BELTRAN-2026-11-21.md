# Soul Charger V6: pedido de Beltrán (2026-11-21)

> Viene de tres notas de voz de Beltrán del 2026-11-21, transcritas y ordenadas sin cambiar lo que pidió.
> Es **el pedido** de la versión nueva. Donde choque con los documentos anteriores (guion V5, guía de
> dirección, memorias), **manda este documento**.

---

## 0. La misión
- **Recrear Soul Charger de principio a fin**, en una versión nueva, para **presentarla en Cannes**.
- La base es la Obra actual (`/Game/SoulCharger/Obra/L_SoulCharger_Obra`). Ya recorre la obra de principio a
  fin, pero tiene **muchos glitches y bugs**. A eso se suma lo aprendido en Barcelona Design Week (Digital
  Sanctuary), Inner Canvas, las pruebas de Mind y las de Attracting con el instrumento (el hang).
- Lo que se busca, con palabras de Beltrán:
  - muy **orgánica** de principio a fin;
  - muy **coherente estéticamente**;
  - **coherente** en cuándo se interactúa y cuándo no;
  - **UX muy bien pensada**: entendible y fácil, con explicaciones que además sean **lindas**;
  - animaciones **sin glitches**, sin "espacios en vacío" donde no se sabe qué pasa después;
  - **"un juego que es una película"**: nada que distraiga porque se siente raro;
  - "como la edición de una película", **un animatic que sucede perfecto**;
  - **guion de cortometraje**: "calmo pero ágil", que nada quede parado ni se sienta awkward.
- **Permisos explícitos**:
  - trabajar como guionista y como developer profesional, **repensar el guion**;
  - **regenerar las voces** que haga falta con ElevenLabs;
  - **generar efectos de sonido** con ElevenLabs donde sean pertinentes;
  - analizar la obra a fondo, incorporar todo lo de este pedido, encontrar todo lo que se puede mejorar y
    construir la versión nueva;
  - **trabajar toda la noche** para que quede muy pulida;
  - **probar en las gafas**, que están conectadas, para medir la optimización.

## 1. Cómo se trabaja
1. **El análisis, el plan, la propuesta de guion y la propuesta de desarrollo** los hace **Fable 5.2 en
   esfuerzo alto**, como agente orquestador. Fable analiza también **lo que ya está hecho** de Soul Charger y
   encuentra los errores narrativos y de animación y qué se puede mejorar, además de integrar lo nuevo.
2. Cuando el plan esté listo, empieza el desarrollo, que hace **Opus 5.5 en esfuerzo alto**. Puede activar a
   los distintos agentes del proyecto y avanzar en paralelo lo que se pueda, **siempre sin romper ni crashear
   Unreal**.

## 2. Lo que hay que integrar sí o sí

### 2.1 Instrucciones: el modelo de Inner Canvas, para todas las etapas
- Inner Canvas resolvió perfecto el menú de instrucciones, cómo funciona la experiencia y cómo se le explica
  al usuario qué hacer.
- Funciona muy bien así: **la voz explica**, mientras **el panel** (su formato, su **tamaño** y su
  **ubicación**) se complementa **con animaciones explicativas** de lo que hay que hacer. Es mucho mejor que
  todo lo que se probó antes y queda como **referencia para todos los niveles**.
- Gráficamente, Inner Canvas es **elegante y está bien resuelto**: todos los menús de instrucciones tienen que
  quedar así de elegantes.
- **Soul Charger es sentado**: no hay que delimitar el espacio (en Inner Canvas la voz lo explica; acá se saca).
- **La mano se elige al inicio de Soul Charger** (allí se toma el control). En las etapas siguientes eso se
  omite: **el mesh del control cambia solo según la mano que se use** y se pasa directo a las instrucciones de
  la etapa.
- En cada etapa hay que decidir cómo se interactúa con el panel: si es **solo visual y narrativo** (con la voz)
  y después pasa a ser parte de la experiencia, o si **el usuario tiene que hacer algo** con él.

### 2.2 Surrounding (dibujo) = el de Inner Canvas
La etapa de dibujo de Inner Canvas está muy bien resuelta y se incorpora a Soul Charger.

### 2.3 Attracting = el nivel nuevo con el hang
- Se reemplaza por el nivel nuevo del instrumento (el hang), que ya está probado, testeado y optimizado.
- Hay que **proponer y desarrollar**, calzando con toda la narrativa de Soul Charger:
  - instrucciones simples, y **cómo avanza el usuario** o cómo indica que las entendió;
  - la parte narrativa que **invita a tocar**, y cómo responde la obra a lo que hace el usuario;
  - **qué voces aparecen al terminar de tocar**;
  - **cómo se va el hang**, animado;
  - **cuándo aparece Alma**;
  - el guion de esa parte;
  - **el paso a la etapa de carga**.

### 2.4 Loving (Mind) = la versión 2, convertida en etapa de FOCO
- De las versiones de Mind, la más interesante es **la 2**: a medida que uno se queda quieto, **las amebas de
  alrededor van cargando a la del centro**.
- Hay que cargarla mucho más hacia una **etapa de foco** y **ajustar el guion**:
  - el usuario tiene que **observar la ameba central**: así se asume que está en foco y **las amebas de
    alrededor empiezan a cargarla**;
  - **cuando la miras**, la ameba **se activa o se ilumina un poco** (para mostrar que hay que seguir
    mirándola) y **todo empieza a calmarse**;
  - **cuando miras a otro lado o te mueves mucho**, **se apaga su luz**, **se activa su noise y el de toda la
    escena**, todo se mueve y se desestabiliza, y **no carga**;
  - es un ejercicio de foco: "por favor mantente concentrado al frente, y relaja, y relaja, y relaja";
  - la **voz** habla del foco de manera poética e invita a quedarse quieto, con instrucciones en el formato de
    Inner Canvas.
- Tiene que quedar **mucho mejor** que lo que hay ahora.

### 2.5 Entering (respiración) y Recognizing (latido) = las de Barcelona Design Week
- Las que se hicieron para BDW (la demo Digital Sanctuary) están muy bien resueltas y se adoptan.
- Ahí las instrucciones **funcionaban, pero eran horribles visualmente**. Hay que repensar la interacción con
  ellas y cómo se ven, con el modelo de Inner Canvas (narrativa, gráfica, tamaño y animación del panel).

## 3. Estética
- **Se mantienen, porque están muy bien resueltas**: la estética del mundo de la respiración, la del ritmo
  cardíaco, etc. Es decir, todos los environments y sus elementos.
- **Lo que todavía está al debe**:
  - **Las protoamebas**: el shader se ve **muy neón, muy brillante**. Tienen que encajar en la estética elegante
    del resto de las experiencias.
  - **Alma**: también tiene que encajar mejor en la estética de los environments. Probablemente alcance con
    **ajustar bien el shader**, sin cambiarla por completo.
- **Manos**: se sacan las del VR Template y se usan **las manos nuevas que ya están en Inner Canvas**.

## 4. Glitches y bugs de la Obra actual que hay que resolver
1. **El paso entre etapas**:
   - Alma se demora mucho en hablar, se queda callada, o dice un mensaje y después no sucede nada.
   - Todo tiene que estar timeado como un guion de cortometraje: qué pasa cuando habla Alma y qué gatilla cada
     cosa. Calmo pero ágil.
2. **El fin de cada etapa**: cómo se explica, cómo sale la protoameba del HUD y aparece al frente, cómo se
   carga y cómo vuelve cuando termina. Todo orgánico, como un animatic.
3. 🔴 **El glitch más importante, el final**:
   - Al terminar el dibujo viene **la carga final** (muy impactante). Después **se desprende el anillo** y **la
     ameba parte como un cometa** hasta entrar al hall, donde se muestra el panel de resultados.
   - En la versión actual, en esa parte:
     - termina la carga y la ameba desaparece y vuelve a aparecer;
     - se va a negro y vuelve a aparecer el escenario;
     - hay demasiados cortes: las cosas desaparecen, reaparecen y se ven dos veces.
   - Tiene que ser continuo, **como una película**. Hay que **analizar muy bien cómo está hecha esa parte**.
4. **El hall de resultados**:
   - El panel aparece con **caída de frames**.
   - **No se alcanza a leer**: se ve en mala calidad, está mal posicionado y **muy lejos**.
   - **El dibujo se ve gigante a un lado y la ameba gigante al otro**: la composición se ve muy dura.
   - Hay que **proponer**:
     - la composición: dónde va cada elemento;
     - las **mecánicas de interacción**: si se apunta o no, y **qué texto aparece al apuntar** para poder
       leerlo, etc.
5. **Alma**: sus apariciones y desapariciones tienen que estar muy bien hechas.

---

## 5. A qué assets se refiere cada cosa (lo resolvió Claude contra el proyecto; Fable lo confirma)
| Pedido | Asset hoy | Dónde leer |
|---|---|---|
| La Obra actual | `/Game/SoulCharger/Obra/L_SoulCharger_Obra`, director `BP_Obra_SC`, `DA_Partitura_Obra`, celdas `Test_*` | `docs/GUIA-DE-DIRECCION.md`, `docs/PARTITURA.md`, tracker `blueprints/BP_Obra_SC.md`, `tools/bp_fuentes/obra/` |
| Instrucciones e interacción de Inner Canvas, dibujo de Inner Canvas, manos de Inner Canvas | `/Game/InnerCanvas/Maps/L_InnerCanvas` (+ `_Wall`, la pantalla del PC), BPs `*_IC` | tracker `blueprints/InnerCanvas.md`, `docs/innercanvas/`, `tools/bp_fuentes/InnerCanvas/`, memorias `ic-recorrido-v2-marco`, `ic-recorrido-nuevo-acordado`, `brief-pico-experiencia-2026-11-11` |
| Respiración y latido de BDW | `/Game/SoulCharger/Demo/Maps/L_Demo_Breath`, `L_Demo_Heart` (+ `L_Demo_Menu`, `L_Demo_Draw`), BPs `BP_Demo*_SC` | trackers `BP_Demo*.md`, `docs/demo/`, `tools/bp_fuentes/Demo*`, memoria `demo-bdw-2026-10-16` |
| Attracting con el hang | `/Game/SoulCharger/Mechanics/Harp/Maps/Test_Attract_ContraluzV4` (`BP_AttractWorld_SC`, Mode 9; 72 fps sostenidos en el Quest) | tracker `blueprints/BP_AttractWorld_SC.md`, `tools/bp_fuentes/AttractWorlds/`, memoria `attracting-tres-versiones-2026-11-16` |
| Mind "versión 2" | Casi seguro **`Test_Mind_Still`** ("Aguas quietas", Mode 1 de `BP_MindDirector_SC`: la quietud trae las amebitas). Orden en que se construyeron: 0 Drift, **1 Still**, 2 Lantern. ⚠️ El 11-20 había elegido Drift (La corriente): este pedido lo reemplaza. | tracker `blueprints/BP_MindDirector_SC.md`, `tools/bp_fuentes/MindVersions/`, memoria `mind-tres-versiones-2026-11-16` |
| Protoameba | `BP_ProtoSoul_SC` y sus materiales (Core) | tracker `blueprints/BP_ProtoSoul_SC.md` |
| Alma | `BP_Alma_SC`, `BP_AlmaAura_SC` (toda su vida está en el material) | trackers, memoria `alma-arquitectura` |
| Carga, HUD y anillo | `BP_SoulHUD_SC`/`BP_SoulHUD3D_SC`, `BP_SoulRing_SC`, `BP_ChargeTest_SC`, Shared/ChargeRing | trackers |
| Final y resultados | `BP_ResultsPanel`, `BP_ResultsArt_SC`, `BP_ShareButton_SC`, `BP_Constellation_SC`, `BP_Credits`, `Test_Results`, `Test_Hall` | trackers, `docs/GUIA-DE-DIRECCION.md` |

## 6. Reglas del proyecto que siguen valiendo
- **Target**: Quest 3 standalone, 72 Hz, renderer móvil (CLAUDE.md §2).
- **Textos dentro del visor en inglés.** Documentos y conversación en español neutro (no argentino).
- **Voces de ElevenLabs sin procesar**: el nivel se ajusta en Unreal y no se tocan los volúmenes de Beltrán
  (clave en `~/.secrets/elevenlabs.txt`, voz de Alma "Soul Charger Woman").
- **Los créditos son los oficiales** (no se inventan).
- **Los tiempos van en la Partitura o el timeline**, nunca en números sueltos dentro de los grafos, y nunca
  atados a lo que dura un sonido.
- **Los valores que Beltrán ajustó en los niveles de test son finales**: se copian, no se reinventan.
- **Una función nueva no puede degradar una que ya está aprobada.**
- **La versión riesgosa va aparte**: la V6 vive en assets y niveles nuevos, y en el visor como **una app
  aparte** (variante propia de `empaquetar_obra.py`). No pisa la Obra, la demo ni Inner Canvas.
- **Unreal**:
  - un solo agente le habla al editor a la vez;
  - antes de cada `load_level`, revisar `is_dirty`;
  - StopPIE antes de compilar;
  - nunca llamar al MCP por HTTP propio;
  - si el editor crashea, seguir `unreal-crash-protocolo`;
  - contar los actores antes y después de cada tanda de scripts.
- **Fotos del avance al teléfono** (SendUserFile) a medida que avanza cada parte.
