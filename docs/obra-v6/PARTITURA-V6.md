# Partitura de Soul Charger V6 · `DA_Partitura_V6`

> Generado por `tools/unreal/gen_partitura_v6_doc.py` desde `tools/unreal/partitura_v6_def.py`. No editar a mano.

**Qué es:** el único lugar donde viven los tiempos narrativos de la V6 (transiciones, Alma, instrucciones, el pedido de
cierre de cada etapa, la carga, el final, los resultados, los créditos). La leen el director `BP_ObraV6_SC` y los guiones
de etapa (`BP_Stage<Etapa>_V6_SC`) al arrancar. Es una clase propia (`BP_PartituraV6_SC`): no comparte filas con la
Partitura de la Obra (`DA_Partitura_Obra`).

**Cómo se ajusta:** en el editor, abrir `/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6` (doble clic), cambiar el
número, **guardar**. No hace falta tocar ningún Blueprint. Después: `python tools/unreal/smoke_obra_v6.py` y probar en el visor.

**Unidades:** segundos del reloj del director (`PT` = tiempo dentro de la fase actual), salvo `Entering_Ciclos` (un conteo).
Las perillas *por etapa* son 5 números en orden: Entering, Recognizing, Loving, Attracting, Surrounding. `Loving_Tut`,
`Surr_Tut` y `Res_Voz63_Cues` son arreglos de su propio largo (pasos de un tutorial o marcas de un clip).

**En el DSL** los guiones bajos desaparecen: `Carga_Dur` se lee `Class|BPPartituraV6SC|GetCargaDur` sobre el DA.

## 1 Inicio y Hall

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Titulo_RevelaIni` | 3 | El título SOUL CHARGER empieza a revelarse (igual a la Obra). |
| `Titulo_RevelaFin` | 6,5 | El título termina de revelarse. |
| `Bajada_RevelaIni` | 5 | La bajada empieza a revelarse. |
| `Bajada_RevelaFin` | 7,5 | La bajada termina de revelarse. |
| `Logos_RevelaIni` | 6 | Los logos empiezan a revelarse. |
| `Logos_RevelaFin` | 8 | Los logos terminan de revelarse. |
| `Titulo_SaleIni` | 10 | Título, bajada y logos empiezan a irse (antes que en la Obra: C01). |
| `Titulo_SaleFin` | 12,5 | Título, bajada y logos terminan de irse. |
| `Titulo_Fin` | 13 | Se oculta el actor del título. |
| `Hall_VeloAbreIni` | 3,5 | El velo negro empieza a abrir a la niebla del Hall. |
| `Hall_VeloAbreFin` | 5,5 | El velo termina de abrir en el Hall. |
| `Hall_IntroA` | 3 | Cuándo el director le dice al Hall que arranque (HallIntro). |
| `Hall_AnilloForma` | 1,2 | El alma nace sobre la elegida: cuánto tarda en formarse el anillo (Born). |
| `Hall_Parpadeo` | 0,5 | Duración del parpadeo de una cavidad del anillo (Blink). |
| `Hud_Vuelo` | 1,6 | El alma vuela al HUD achicándose (GoHud). |
| `Hall_AyudaA` | 10 | Cuándo suenan las ayudas V6_04h y V6_05h si el usuario no hizo el gesto. |

## 2 Transicion

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Trans_VeloCierra` | 2,5 | El velo cierra al color de la etapa siguiente (fase 2). |
| `Trans_TituloRevelaA` | 0,6 | Con el velo pleno, cuándo empieza a revelarse el título de la etapa. |
| `Trans_TituloDur` | 1,2 | Cuánto dura la revelación del título de la etapa. |
| `Trans_VeloMinimo` | 3 | Mínimo de velo pleno antes de abrir (aunque la celda ya esté visible). |
| `Trans_VeloAbre` | 2,5 | El velo abre la etapa (fase 4). |
| `Trans_CargaTope` | 8 | Tope de espera a que la celda cargue con el velo pleno. |

## 3 Alma

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Alma_EntraTrasVelo` | 1 | Bienvenida: Alma aparece N s después de que abre el velo. |
| `Alma_VozRetardo` | 1 | Bienvenida: cuánto espera Alma para hablar al aparecer. |
| `Instr_SolapeVoz` | 1,5 | Las instrucciones arrancan N s antes de que termine la voz de bienvenida. |
| `Alma_AlLadoDur` | 3 | Bienvenida: Alma se corre al costado N s antes de que termine su voz (= TravelTime de BP_Alma_SC); el panel de instrucciones abre cuando llegó, para que Alma no lo tape. |
| `Cierre_AlmaA` | 0,2 | Cierre de etapa: cuándo vuelve Alma al costado. |
| `Cierre_VozRetardo` | 0,8 | Cierre: cuánto espera Alma para decir su voz de cierre. |
| `Invita_Retardo` | 0,3 | Invitación a la etapa siguiente: retardo de la voz después de la carga. |
| `Invita_VeloAntesFinVoz` | 1,2 | El velo empieza a cerrar N s antes de que termine la invitación. |

## 4 Cada etapa

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Instr_AyudaA` | [12, 12, 0, 10, 12] | Cuándo suena la ayuda de instrucciones si no hubo gesto (0 = sin ayuda), por etapa. |
| `Instr_Tope` | [45, 20, 30, 22, 45] | Tope de las instrucciones: a los N s se da por confirmado (bInstrReady), por etapa. Recognizing 40 -> 20 (CORRECCIONES-1 #3: nunca bloquea). |
| `Etapa_Tope` | [110, 105, 90, 95, 135] | A los N s de práctica el director le PIDE a la etapa que cierre (StageRequestEnd), por etapa. |
| `Corte_Espera` | 45 | Tope de seguridad después del pedido de cierre (≥ EndHold 36 de Attracting). |

## 5 Carga

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Carga_SaleAntesFinVoz` | 1 | La carga arranca N s antes de que termine la voz de cierre. |
| `Carga_Aviso` | 0,35 | Aviso del alma en el HUD antes de volar. |
| `Carga_Vuelo` | 1,2 | Vuelo del HUD al TP de carga. |
| `Carga_Dur` | [3,5, 3,5, 3,5, 3,5, 4] | Llenado de la cavidad, por etapa (la última es la carga final). |
| `Carga_Asienta` | 0,6 | Asiento después del llenado. |
| `Carga_Vuelta` | 1,2 | Vuelta del alma al HUD. |
| `Carga_Nido` | 0,3 | Asiento en el nido del HUD (relevo). |

## 6 Entering

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Entering_Explora` | 20 | Tiempo de exploración libre de la respiración. |
| `Entering_Ciclos` | 5 | Ciclos del pacer (3 + largo + suspiro). Es un conteo, no segundos. |
| `Entering_CuentaAntes` | 0,2 | Margen entre "one" e "Inhale". |

## 7 Recognizing

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Recog_Poema1A` | 40 | Cuándo suena el primer poema. |
| `Recog_Poema2Min` | 10 | Mínimo entre el primer y el segundo poema. |

## 8 Loving

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Loving_Tut` | [0,5, 6,5] | Pasos del panel narrativo (segundos). |
| `Loving_InicioTope` | 10 | Tope de espera al primer foco. |
| `Loving_Gracia` | 35 | Período de gracia de la práctica. |
| `Loving_Voz36A` | 40 | Cuándo suena V6_36. |
| `Loving_Voz37A` | 62 | Cuándo suena V6_37. |
| `Loving_CierreQuieto` | 4 | Quietud de la imagen final antes de bStageDone. |
| `Loving_DistraeA` | 3 | Segundos de distracción antes de la ayuda. |
| `Loving_DistraeEntre` | 20 | Mínimo entre dos ayudas por distracción. |

## 9 Attracting

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Attr_HangSube` | 2,4 | El hang sube y aparece. |
| `Attr_PoemaA` | 35 | Cuándo suena el poema. |
| `Attr_PoemaTope` | 50 | Tope del poema. |
| `Attr_AyudaInactivo` | 15 | Ayuda tras N s sin tocar. |
| `Attr_FraseSola` | 35 | Frase sola. |
| `Attr_Voz45A` | 6 | Cuándo suena V6_45. |
| `Attr_HangSeVa` | 1,5 | Duración de la salida del hang (sus rieles comprimidos) y del fundido de SFX_V6_HangLeave. Antes 6 (CORRECCIONES-1 #7). |
| `Attr_HangSaleA` | 0,5 | El hang se va N s después de que llegó la melodía (cada nota guardada sonó una vez en la coda y su cometa llegó al frente). |
| `Attr_HangSaleTope` | 20 | Tope: el hang se va a los N s de coda aunque la melodía no haya terminado de llegar. |
| `Attr_CodaCola` | 2,5 | Con el hang oculto y V6_45 terminada, a los N s cierra la etapa (la coda corta). |

## 10 Surrounding

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Surr_Tut` | [0,8, 4,6, 9,4, 13,6, 21,8] | Pasos del tutorial del dibujo (segundos). |
| `Surr_AyudaA` | 12 | Ayuda si no hay trazo. |
| `Surr_Poema1A` | 35 | Cuándo suena el primer poema. |
| `Surr_Poema2A` | 80 | Cuándo suena el segundo poema. |
| `Surr_AvisoAntes` | 20 | Aviso de cierre N s antes del tope. |
| `Surr_Presenta` | 9 | Presentación del dibujo (vuelta lenta). |

## 11 Final

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Final_Giro` | 3 | Carga final: giro creciente antes del estallido. |
| `Final_NegroRampa` | 3 | El entorno va a oscuro. |
| `Final_AnilloSuelta` | 1,2 | El anillo se desprende. |
| `Final_Pausa` | 0,8 | Pausa con el alma libre. |
| `Final_Anticipo` | 0,3 | Anticipo antes de partir (Depart). |
| `Final_Viaje` | 12 | Tope del viaje de vuelta al Hall (termina al llegar; CORR1 6). |
| `Final_VeloAbreIni` | 1,5 | Durante el viaje: cuándo empieza a abrirse el velo y se develan las partículas (s desde el inicio del viaje). |
| `Final_VeloAbreFin` | 6 | Durante el viaje: cuándo termina de abrirse el velo. |
| `Final_SigueRetardo` | 0,8 | Cuánto después del alma arranca el pawn a seguirla. |

## 12 Resultados

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Res_PanelA` | 0,6 | Cuándo aparece el panel. |
| `Res_AlmaA` | 1,2 | Cuándo aparece Alma. |
| `Res_AlmaPosa` | 1,5 | El alma se posa (RestAt). |
| `Res_Voz63_Cues` | [4,191, 5,283, 6,56, 7,906, 9,137] | Marcas de V6_63 (breath, heartbeat, focus, melody, what you carry): enciende cada ventana. |
| `Res_Explorar` | 18 | Tiempo para explorar con el láser. |
| `Res_AyudaA` | 8 | Ayuda V6_66 si no elige. |
| `Res_Cortafuegos` | 25 | Si nadie elige SHARE/KEEP en N s, se elige KEEP. |
| `Res_Tope` | 120 | Cortafuegos de toda la fase de resultados. |

## 13 Compartir

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Comp_Nado` | 4 | SHARE: cuánto nada el alma hasta la puerta. |
| `Comp_Guarda` | 0,9 | KEEP: el alma va al pecho y se disuelve. |
| `Salida_HallA` | 0,5 | Cuándo arranca la salida del Hall. |

## 14 Cierre

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Const_AlmaLlega` | 5 | Constelación: cuando llega tu alma. |
| `Const_Voz` | 6 | Constelación: cuándo suena la voz. |
| `Const_TrasVoz` | 0,6 | Margen después de la voz. |
| `Creditos_Dur` | 45 | Duración de la constelación con créditos. |
| `Fin_Espera` | 20 | Texto final: a los N s se reinicia (OpenLevel). |
| `Fundido_Dur` | 3,5 | Fundido final. |

## Lo que NO está en la Partitura (y dónde vive)

- **Dónde pasa cada cosa** (asiento, Alma, la carga, el título): los TargetPoints `v6_start`, `sc<K>_alma_in`, `sc<K>_alma_side`,
  `sc<K>_charge`, `sc<K>_title` de cada celda `V6_*`; en el persistente `V6LeadTP`, `V6SketchTP`, `V6SoulRestTP`; en
  `V6_Surrounding`, `v6_sketch_home`. Se mueven en el viewport.
- **El color del velo de cada etapa**: `VeilTop`/`VeilHor` de la instancia de `BP_ObraV6_SC`.
- **Los tiempos internos de cada mecánica** (fases del pacer, `ApproachTime`, coda del hang, `HoldTime` de la presentación):
  perillas de su instancia en la celda, como en la Obra.
- **La duración de cada voz**: la marca su clip (`GetDuration`); ninguna animación dura lo que dura un sonido.

