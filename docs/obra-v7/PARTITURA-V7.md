# Partitura de Soul Charger V7

> Generado por `tools/unreal/gen_partitura_v7_doc.py` desde `tools/unreal/partitura_v7_def.py`. No editar a mano.

**Qué es:** el lugar donde viven los tiempos narrativos de la V7. Son **dos** Data Assets en `/Game/SoulCharger/ObraV7/Partitura/`:

| Data Asset | Clase | Qué tiene | Quién lo lee |
|---|---|---|---|
| `DA_Partitura_V7` | `BP_Partitura_SC` (la de la Obra) | las 60 perillas de la Obra, **sin cambios** | `BP_ObraV7_SC.LoadPartitura` y los ensayos de las celdas `V7_*` |
| `DA_PartituraV7` | `BP_PartituraV7_SC` | las 20 perillas **nuevas** de la V7 (Hall2, portal y blanco, armados, panel, final, salida final) | `BP_ObraV7_SC` (`V7Veil`, `V7Salida`) y `BP_HallDirectorV7_SC`, directo del DA (variable `PartituraV7`) |

Por qué dos: el primero ya existía con la clase de la Obra y no se le puede cambiar la clase sin recrearlo. Recrearlo pondría en riesgo lo que el humo M0 ya probó (`estudio/DECISIONES.md` I2).

**Cómo se ajusta:** en el editor, abrir el DA (doble clic), cambiar el número y **guardar**. No hace falta tocar ningún Blueprint. Después: `python tools/unreal/smoke_obra_v7.py`.

**Unidades:** segundos. `PT` = tiempo dentro de la fase del director. Los pasos del Hall son los de `HallEnterIntro`. Las perillas *por etapa* son 5 números: Entering, Recognizing, Loving, Attracting, Surrounding.

**En el DSL** los guiones bajos desaparecen: `Blanco_Ini` se lee `Class|BPPartituraV7SC|GetBlancoIni` sobre el DA.

## 1. Las perillas nuevas de la V7 · `DA_PartituraV7`

### 5 V7 Hall2

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Hall2_PausaPuerta` | 1,5 | Paso 6 (donde estaba el timbre): quietos frente a la puerta iluminada antes de que se abra. |
| `Hall2_PuertaDur` | 2 | La puerta corrediza recorre sus 370 cm en N s, con smoothstep (LEEME de Hall2). Vale para abrir y cerrar. |
| `Hall2_Ola1` | 0 | Primera ola de luz por los anillos, en s desde que el pawn cruza la puerta (D8). |
| `Hall2_Ola2` | 2,4 | Segunda ola de luz, en s desde que el pawn cruza la puerta (D8). |

### 6 V7 Portal y blanco

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Portal_ArmaRetardo` | 1 | Paso 25: el portal empieza a armarse N s despues del comienzo de VO_07 (queda armado con 'Follow me'). |
| `Portal_AlmaSale` | 1,5 | Paso 27: desde que Alma entra al portal hasta que empezamos a avanzar. |
| `Portal_CaminataDur` | 8,5 | Paso 28: caminata hasta la membrana (~6,5 m; tope 1,2 m/s y 0,5 m/s2: Dur >= distancia/1,2 + 2,75). |
| `Blanco_Ini` | 4,5 | El fundido a blanco empieza a los N s de la caminata al portal. |
| `Blanco_Fin` | 7,5 | Blanco pleno a los N s de la caminata. Regla (N16): Blanco_Fin <= Portal_CaminataDur - BrakeTime de la instancia del Hall (hoy 1): la frenada (~1 m/s2) tiene que caer entera bajo el blanco. |
| `Blanco_Sostiene` | 1 | Paso 29: blanco pleno antes de pasar al color de la etapa. |
| `Blanco_AColor` | 2 | Paso 29: el blanco pasa al color del velo de Entering (CTop/CHor del ensayo); despues bHallDone (D11). |

### 7 V7 Armados

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Armado_Dur` | 1,5 | Armado de todos los objetos (sensor, mando, paleta, contenedor, HUD2, panel, portal). El panel aprobado arma en 1,6 s: lo resuelve ANI. |
| `Desarmado_Dur` | 1,2 | Desarmado de todos los objetos. |

### 8 V7 Panel

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Panel_Retardo` | 0,5 | El panel entra N s despues de StageBegin (junto con el fantasma). |
| `Panel_Tope` | [20, 20, 0, 20, 20] | El panel se va con el primer gesto correcto o, a mas tardar, N s despues de StageBegin. 0 = esa etapa no tiene panel (Loving). |
| `Panel_Fade` | 0,4 | Fundido del texto del panel al entrar y al salir (TextoOpacidad 0 <-> 1 en N s; FadeTime de BP_InstrPanelV7_SC). Decision del director 06:55, regla de oro 4. |

### 9 V7 Final

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Regreso_VozA` | 1,6 | Fase 11: VO_34a suena a PT N (con el negro ya abierto y la ameba saliendo del contenedor, Regreso_PezA). 1,6 por INT: antes pedia una cirugia fuera de la lista cerrada. 🔴 **Sin efecto propio:** la voz entra cuando la Obra llama `HallReturn` (a `Regreso_PezA`, 1,6). Adelantarla pediría una cirugía en `ReturnCheck` (fuera de la lista cerrada). Ver `DISENO-FLUJO-V7.md` §4.2 (REV G-3). |
| `Regreso_TrasVoz` | 0,5 | Fase 11: desde el fin de VO_34a hasta bReturnDone (empiezan los resultados). |

### 10 V7 Salida final por el portal

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `SalidaP_PortalA` | 1 | El portal del final (hall_portal_final) empieza a armarse N s despues de la eleccion (SHARE o DON'T SHARE). |
| `SalidaP_BlancoANoche` | 3 | Con el blanco pleno y el pawn ya en StopExit, el blanco baja a la noche de la constelacion en N s; despues bExitDone. |

**Quitada:** `Hall2_LuzDur` (REV F-2). Hall2 se ilumina con el `FadeSeconds` de la instancia de `BP_HallLights_SC` en `V7_Hall` (3 s, valor de Beltrán), que escribe `MPC_Hall_SC.HallLight`.

## 2. Las perillas de la Obra · `DA_Partitura_V7` (sin cambios)

Descripción completa: [`docs/PARTITURA.md`](../PARTITURA.md). En la V7 cambia el **momento** en que se notan algunas, no su valor:

- `Regreso_HallA`, `Regreso_VeloIni`, `Regreso_VeloFin`, `Regreso_PezA`: ahora son el final directo. Bajo el negro, el pawn salta a `StopCard` (`V7Final`), el negro se abre y ya estamos frente a los resultados.
- `Salida_HallA`: el comienzo de la caminata al portal del final.
- `Comp_Nado`, `Comp_Lejos`: en SHARE, el alma nada hasta el portal del final.

### 1 Inicio y Hall

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Aviso_Dur` | 19 | Duración del aviso de prototipo (fase 16), si bDisclaimer. |
| `Titulo_Aparece` | 2,5 | Cuando se coloca el título SOUL CHARGER en el Hall (PT de la fase 9). |
| `Titulo_RevelaIni` | 3 | El título empieza a revelarse. |
| `Titulo_RevelaFin` | 6,5 | El título termina de revelarse. |
| `Bajada_RevelaIni` | 5 | La bajada (subtítulo) empieza a revelarse. |
| `Bajada_RevelaFin` | 7,5 | La bajada termina de revelarse. |
| `Logos_RevelaIni` | 6 | Los logos empiezan a revelarse (JHU +0,3 s, IDEAS +0,6 s). |
| `Logos_RevelaFin` | 8 | Los logos terminan de revelarse. |
| `Titulo_SaleIni` | 17 | Título, bajada y logos empiezan a irse. |
| `Titulo_SaleFin` | 19,5 | Título, bajada y logos terminan de irse. |
| `Titulo_Fin` | 20 | Se oculta el actor del título. |
| `Hall_VeloAbreIni` | 3,5 | El velo negro empieza a abrir a la niebla del Hall. |
| `Hall_VeloAbreFin` | 5,5 | El velo termina de abrir en el Hall. |
| `Hall_IntroA` | 3 | Cuando la Obra le dice al Hall que arranque (HallIntro). |
| `HUD_EEGRetardo` | 1 | Cuánto después de nacer el HUD nace la línea del EEG. |

### 2 Cada etapa

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Etapa_VeloAbreIni` | 1 | El velo de color empieza a abrir la etapa (T). |
| `Etapa_VeloAbreFin` | 4 | El velo termina de abrir la etapa. |
| `Etapa_TituloRevelaIni` | 0,5 | El título de la etapa empieza a revelarse. |
| `Etapa_TituloRevelaFin` | 1,8 | El título de la etapa termina de revelarse. |
| `Etapa_TituloSaleIni` | 4,6 | El título de la etapa empieza a irse. |
| `Etapa_TituloSaleFin` | 5,6 | El título de la etapa termina de irse. |
| `Etapa_TituloOculto` | 5,7 | Desde aca el título de la etapa queda oculto. |
| `Alma_Entra` | 5,5 | Cuando entra Alma (fin de la fase 0; el reloj de la etapa salta a 9 en ese momento). |
| `Alma_VozRetardo` | 1,5 | Cuánto espera Alma para empezar a hablar al llegar. |
| `Alma_TrasVoz` | 3 | Cuánto queda Alma después de su voz antes de las instrucciones. |
| `Instr_Dur` | [8,5, 6, 6, 6, 0,6] | Tiempo de instrucciones antes de StageBegin, por etapa. |
| `Instr_EsperaMax` | 20 | Attracting: tope de espera a las voces de la consigna antes de empezar. |
| `Etapa_Tope` | [240, 180, 120, 240, 205] | A los N s de mecánica la Obra le PIDE a la etapa que cierre por su propio camino (Attracting guarda la melodía, Surrounding presenta el dibujo). |
| `Corte_Espera` | 30 | Si la etapa no cerro N s después del pedido, se cierra igual (tope de seguridad). |
| `Salida_Dur` | [2,5, 2,5, 2,5, 2,5, 2,5] | Salida de la etapa (StageOutro) antes de la carga; nunca menos que la voz + Salida_TrasVoz. |
| `Salida_TrasVoz` | 0,6 | Margen después de la voz de felicitacion antes de la carga. |
| `Carga_Dur` | [4, 4, 4, 4, 6] | Duración de la carga del anillo por etapa (la ultima es la carga final). |
| `Carga_Minima` | 1 | Mínimo de la fase de carga antes de poder cerrarla. |
| `Despedida_Retardo` | 0,9 | Cuánto espera Alma para invitar a la siguiente etapa. |
| `Despedida_TrasVoz` | 1,3 | Cuánto queda Alma después de la invitación antes de irse. |
| `Velo_CierreDur` | 2,5 | Cuánto tarda el velo en cerrar la etapa antes de pasar a la siguiente. |

### 3 Simulado

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Sim_EtapaMax` | 90 | Con bSimulated: a Attracting y Surrounding se les pide cerrar a los N s (en vez de Etapa_Tope). |

### 4 Final

| Perilla | Valor inicial | Qué hace |
|---|---|---|
| `Final_NegroRampa` | 2 | En la carga final, cuánto dura la rampa a negro (termina con la carga). |
| `Regreso_HallA` | 0,3 | Cuando, ya en negro, se salta al Hall para el regreso. |
| `Regreso_VeloIni` | 0,2 | Regreso: el velo empieza a abrir. |
| `Regreso_VeloFin` | 1,4 | Regreso: el velo termina de abrir. |
| `Regreso_PezA` | 1,6 | Regreso: cuando el alma sale como pez y el Hall la sigue. |
| `Res_AlmaA` | 0,5 | Resultados: cuando llega Alma y empieza su lectura (VO_34b). |
| `Res_PezMin` | 1,8 | Resultados: mínimo antes de que el alma se asiente en su anillo. |
| `Res_PezMax` | 3,4 | Resultados: el alma se asienta a mas tardar a los N s. |
| `Res_GusanoA` | 2 | Resultados: cuando suena la melodía (gusano). |
| `Res_Explorar` | 25 | Resultados: tiempo para explorar después de la lectura de Alma. |
| `Res_InvitaRecorte` | 1,2 | Los botones aparecen N s antes de que termine la invitación a compartir. |
| `Res_BotonesVoz` | 1,8 | Cuánto después de aparecer los botones habla Alma (VO_36p). |
| `Res_SalidaRetardo` | 0,5 | Cuánto después de elegir se va el cuadro. |
| `Res_Cortafuegos` | 30 | Si nadie elige SHARE/DON'T SHARE en N s, se elige solo. |
| `Res_Tope` | 150 | Cortafuegos de toda la fase de resultados. |
| `Comp_Nado` | 4 | SHARE: cuánto nada el alma hasta la puerta. |
| `Comp_Lejos` | 3 | SHARE: cuánto tarda el alma en irse por la puerta. |
| `Salida_HallA` | 0,5 | Cuando arranca la salida del Hall hacia la constelación. |
| `Const_AlmaLlega` | 5 | Constelación: cuando aparece tu alma (si compartiste). |
| `Const_Voz35` | 8 | Constelación: cuando suena VO_35b. |
| `Const_Voz37TrasVoz` | 0,6 | Constelación: margen entre VO_35b y VO_37. |
| `Creditos_Dur` | 60 | Duración de la constelación con créditos. |
| `Fundido_Dur` | 3,5 | Fundido final antes de reiniciar la obra. |

## 3. Lo que NO está en la Partitura (y dónde vive)

- **Los ritmos internos del Hall** (`IntroHold`, `JourneyTime`, `EnterTime`, `OutTime`, `Pace*`, `VOAir`, `AccelTime`, `BrakeTime`, cortafuegos `FW_*`): valores de instancia de `BP_HallDirectorV7_SC` en `V7_Hall`. Los copié de la instancia de Beltrán en TK-10.
- **Dónde pasa cada cosa:** los TargetPoints de cada celda (`sc<K>_*`); en `V7_Hall`, `hall_portal`, `hall_portal_walk`, `hall_portal_final`, `hall_portal_final_walk` (y `hall2_umbral` desde TK-13). Se mueven en el viewport.
- **El color del blanco:** `BlancoV7` de `BP_ObraV7_SC` (#FFF6EA, lineal 1,0 / 0,92 / 0,82). Es un color, no un tiempo.

