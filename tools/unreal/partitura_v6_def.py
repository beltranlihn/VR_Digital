"""partitura_v6_def.py - la lista de perillas de tiempo de Soul Charger V6 (DA_Partitura_V6).

Copia del patron de partitura_def.py (la Partitura de la Obra), con la tabla de
docs/obra-v6/PLAN-DESARROLLO-V6.md §1.7.

Cada entrada: (nombre, tipo, valor inicial, categoria, que hace).
  tipo 'f'  = segundos (float)
  tipo 'a5' = 5 valores, uno por etapa (Entering, Recognizing, Loving, Attracting, Surrounding)
  tipo 'a'  = arreglo de float de otro largo (pasos de un tutorial, marcas de un clip)
Los valores son los de CREACION del asset. Se cambian en el editor abriendo DA_Partitura_V6, NO aca: este archivo es la
definicion (nombres, categorias, documentacion) y el valor con el que se creo el asset.
Todos los tiempos son segundos del reloj del director V6 (PT = tiempo dentro de la fase).
En el DSL los guiones bajos desaparecen: `Carga_Dur` se lee `Class|BPPartituraV6SC|GetCargaDur`.

  python tools/unreal/gen_partitura_v6_doc.py   -> docs/obra-v6/PARTITURA-V6.md
"""
P = [
 # 1 Inicio y Hall
 ("Titulo_RevelaIni", "f", 3.0, "1 Inicio y Hall", "El título SOUL CHARGER empieza a revelarse (igual a la Obra)."),
 ("Titulo_RevelaFin", "f", 6.5, "1 Inicio y Hall", "El título termina de revelarse."),
 ("Bajada_RevelaIni", "f", 5.0, "1 Inicio y Hall", "La bajada empieza a revelarse."),
 ("Bajada_RevelaFin", "f", 7.5, "1 Inicio y Hall", "La bajada termina de revelarse."),
 ("Logos_RevelaIni", "f", 6.0, "1 Inicio y Hall", "Los logos empiezan a revelarse."),
 ("Logos_RevelaFin", "f", 8.0, "1 Inicio y Hall", "Los logos terminan de revelarse."),
 ("Titulo_SaleIni", "f", 10.0, "1 Inicio y Hall", "Título, bajada y logos empiezan a irse (antes que en la Obra: C01)."),
 ("Titulo_SaleFin", "f", 12.5, "1 Inicio y Hall", "Título, bajada y logos terminan de irse."),
 ("Titulo_Fin", "f", 13.0, "1 Inicio y Hall", "Se oculta el actor del título."),
 ("Hall_VeloAbreIni", "f", 3.5, "1 Inicio y Hall", "El velo negro empieza a abrir a la niebla del Hall."),
 ("Hall_VeloAbreFin", "f", 5.5, "1 Inicio y Hall", "El velo termina de abrir en el Hall."),
 ("Hall_IntroA", "f", 3.0, "1 Inicio y Hall", "Cuándo el director le dice al Hall que arranque (HallIntro)."),
 ("Hall_AnilloForma", "f", 1.2, "1 Inicio y Hall", "El alma nace sobre la elegida: cuánto tarda en formarse el anillo (Born)."),
 ("Hall_Parpadeo", "f", 0.5, "1 Inicio y Hall", "Duración del parpadeo de una cavidad del anillo (Blink)."),
 ("Hud_Vuelo", "f", 1.6, "1 Inicio y Hall", "El alma vuela al HUD achicándose (GoHud)."),
 ("Hall_AyudaA", "f", 10.0, "1 Inicio y Hall", "Cuándo suenan las ayudas V6_04h y V6_05h si el usuario no hizo el gesto."),
 # 2 Transicion
 ("Trans_VeloCierra", "f", 2.5, "2 Transicion", "El velo cierra al color de la etapa siguiente (fase 2)."),
 ("Trans_TituloRevelaA", "f", 0.6, "2 Transicion", "Con el velo pleno, cuándo empieza a revelarse el título de la etapa."),
 ("Trans_TituloDur", "f", 1.2, "2 Transicion", "Cuánto dura la revelación del título de la etapa."),
 ("Trans_VeloMinimo", "f", 3.0, "2 Transicion", "Mínimo de velo pleno antes de abrir (aunque la celda ya esté visible)."),
 ("Trans_VeloAbre", "f", 2.5, "2 Transicion", "El velo abre la etapa (fase 4)."),
 ("Trans_CargaTope", "f", 8.0, "2 Transicion", "Tope de espera a que la celda cargue con el velo pleno."),
 # 3 Alma
 ("Alma_EntraTrasVelo", "f", 1.0, "3 Alma", "Bienvenida: Alma aparece N s después de que abre el velo."),
 ("Alma_VozRetardo", "f", 1.0, "3 Alma", "Bienvenida: cuánto espera Alma para hablar al aparecer."),
 ("Instr_SolapeVoz", "f", 1.5, "3 Alma", "Las instrucciones arrancan N s antes de que termine la voz de bienvenida."),
 ("Alma_AlLadoDur", "f", 3.0, "3 Alma", "Bienvenida: Alma se corre al costado N s antes de que termine su voz (= TravelTime de BP_Alma_SC); el panel de instrucciones abre cuando llegó, para que Alma no lo tape."),
 ("Cierre_AlmaA", "f", 0.2, "3 Alma", "Cierre de etapa: cuándo vuelve Alma al costado."),
 ("Cierre_VozRetardo", "f", 0.8, "3 Alma", "Cierre: cuánto espera Alma para decir su voz de cierre."),
 ("Invita_Retardo", "f", 0.3, "3 Alma", "Invitación a la etapa siguiente: retardo de la voz después de la carga."),
 ("Invita_VeloAntesFinVoz", "f", 1.2, "3 Alma", "El velo empieza a cerrar N s antes de que termine la invitación."),
 # 4 Cada etapa (x5)
 ("Instr_AyudaA", "a5", [12.0, 12.0, 0.0, 10.0, 12.0], "4 Cada etapa", "Cuándo suena la ayuda de instrucciones si no hubo gesto (0 = sin ayuda), por etapa."),
 ("Instr_Tope", "a5", [45.0, 20.0, 30.0, 22.0, 45.0], "4 Cada etapa", "Tope de las instrucciones: a los N s se da por confirmado (bInstrReady), por etapa. Recognizing 40 -> 20 (CORRECCIONES-1 #3: nunca bloquea)."),
 ("Etapa_Tope", "a5", [110.0, 105.0, 90.0, 95.0, 135.0], "4 Cada etapa", "A los N s de práctica el director le PIDE a la etapa que cierre (StageRequestEnd), por etapa."),
 ("Corte_Espera", "f", 45.0, "4 Cada etapa", "Tope de seguridad después del pedido de cierre (≥ EndHold 36 de Attracting)."),
 # 5 Carga
 ("Carga_SaleAntesFinVoz", "f", 1.0, "5 Carga", "La carga arranca N s antes de que termine la voz de cierre."),
 ("Carga_Aviso", "f", 0.35, "5 Carga", "Aviso del alma en el HUD antes de volar."),
 ("Carga_Vuelo", "f", 1.2, "5 Carga", "Vuelo del HUD al TP de carga."),
 ("Carga_Dur", "a5", [3.5, 3.5, 3.5, 3.5, 4.0], "5 Carga", "Llenado de la cavidad, por etapa (la última es la carga final)."),
 ("Carga_Asienta", "f", 0.6, "5 Carga", "Asiento después del llenado."),
 ("Carga_Vuelta", "f", 1.2, "5 Carga", "Vuelta del alma al HUD."),
 ("Carga_Nido", "f", 0.3, "5 Carga", "Asiento en el nido del HUD (relevo)."),
 # 6 Entering
 ("Entering_Explora", "f", 20.0, "6 Entering", "Tiempo de exploración libre de la respiración."),
 ("Entering_Ciclos", "f", 5.0, "6 Entering", "Ciclos del pacer (3 + largo + suspiro). Es un conteo, no segundos."),
 ("Entering_CuentaAntes", "f", 0.2, "6 Entering", "Margen entre \"one\" e \"Inhale\"."),
 # 7 Recognizing
 ("Recog_Poema1A", "f", 40.0, "7 Recognizing", "Cuándo suena el primer poema."),
 ("Recog_Poema2Min", "f", 10.0, "7 Recognizing", "Mínimo entre el primer y el segundo poema."),
 # 8 Loving
 ("Loving_Tut", "a", [0.5, 6.5], "8 Loving", "Pasos del panel narrativo (segundos)."),
 ("Loving_InicioTope", "f", 10.0, "8 Loving", "Tope de espera al primer foco."),
 ("Loving_Gracia", "f", 35.0, "8 Loving", "Período de gracia de la práctica."),
 ("Loving_Voz36A", "f", 40.0, "8 Loving", "Cuándo suena V6_36."),
 ("Loving_Voz37A", "f", 62.0, "8 Loving", "Cuándo suena V6_37."),
 ("Loving_CierreQuieto", "f", 4.0, "8 Loving", "Quietud de la imagen final antes de bStageDone."),
 ("Loving_DistraeA", "f", 3.0, "8 Loving", "Segundos de distracción antes de la ayuda."),
 ("Loving_DistraeEntre", "f", 20.0, "8 Loving", "Mínimo entre dos ayudas por distracción."),
 # 9 Attracting
 ("Attr_HangSube", "f", 2.4, "9 Attracting", "El hang sube y aparece."),
 ("Attr_PoemaA", "f", 35.0, "9 Attracting", "Cuándo suena el poema."),
 ("Attr_PoemaTope", "f", 50.0, "9 Attracting", "Tope del poema."),
 ("Attr_AyudaInactivo", "f", 15.0, "9 Attracting", "Ayuda tras N s sin tocar."),
 ("Attr_FraseSola", "f", 35.0, "9 Attracting", "Frase sola."),
 ("Attr_Voz45A", "f", 6.0, "9 Attracting", "Cuándo suena V6_45."),
 ("Attr_HangSeVa", "f", 1.5, "9 Attracting", "Duración de la salida del hang (sus rieles comprimidos) y del fundido de SFX_V6_HangLeave. Antes 6 (CORRECCIONES-1 #7)."),
 ("Attr_HangSaleA", "f", 0.5, "9 Attracting", "El hang se va N s después de que llegó la melodía (cada nota guardada sonó una vez en la coda y su cometa llegó al frente)."),
 ("Attr_HangSaleTope", "f", 20.0, "9 Attracting", "Tope: el hang se va a los N s de coda aunque la melodía no haya terminado de llegar."),
 ("Attr_CodaCola", "f", 2.5, "9 Attracting", "Con el hang oculto y V6_45 terminada, a los N s cierra la etapa (la coda corta)."),
 # 10 Surrounding
 ("Surr_Tut", "a", [0.8, 4.6, 9.4, 13.6, 21.8], "10 Surrounding", "Pasos del tutorial del dibujo (segundos)."),
 ("Surr_AyudaA", "f", 12.0, "10 Surrounding", "Ayuda si no hay trazo."),
 ("Surr_Poema1A", "f", 35.0, "10 Surrounding", "Cuándo suena el primer poema."),
 ("Surr_Poema2A", "f", 80.0, "10 Surrounding", "Cuándo suena el segundo poema."),
 ("Surr_AvisoAntes", "f", 20.0, "10 Surrounding", "Aviso de cierre N s antes del tope."),
 ("Surr_Presenta", "f", 9.0, "10 Surrounding", "Presentación del dibujo (vuelta lenta)."),
 # 11 Final
 ("Final_Giro", "f", 3.0, "11 Final", "Carga final: giro creciente antes del estallido."),
 ("Final_NegroRampa", "f", 3.0, "11 Final", "El entorno va a oscuro."),
 ("Final_AnilloSuelta", "f", 1.2, "11 Final", "El anillo se desprende."),
 ("Final_Pausa", "f", 0.8, "11 Final", "Pausa con el alma libre."),
 ("Final_Anticipo", "f", 0.3, "11 Final", "Anticipo antes de partir (Depart)."),
 ("Final_Viaje", "f", 12.0, "11 Final", "Tope del viaje de vuelta al Hall (termina al llegar; CORR1 6)."),
 ("Final_VeloAbreIni", "f", 1.5, "11 Final", "Durante el viaje: cuándo empieza a abrirse el velo y se develan las partículas (s desde el inicio del viaje)."),
 ("Final_VeloAbreFin", "f", 6.0, "11 Final", "Durante el viaje: cuándo termina de abrirse el velo."),
 ("Final_SigueRetardo", "f", 0.8, "11 Final", "Cuánto después del alma arranca el pawn a seguirla."),
 # 12 Resultados
 ("Res_PanelA", "f", 0.6, "12 Resultados", "Cuándo aparece el panel."),
 ("Res_AlmaA", "f", 1.2, "12 Resultados", "Cuándo aparece Alma."),
 ("Res_AlmaPosa", "f", 1.5, "12 Resultados", "El alma se posa (RestAt)."),
 ("Res_Voz63_Cues", "a", [4.191, 5.283, 6.56, 7.906, 9.137], "12 Resultados", "Marcas de V6_63 (breath, heartbeat, focus, melody, what you carry): enciende cada ventana."),
 ("Res_Explorar", "f", 18.0, "12 Resultados", "Tiempo para explorar con el láser."),
 ("Res_AyudaA", "f", 8.0, "12 Resultados", "Ayuda V6_66 si no elige."),
 ("Res_Cortafuegos", "f", 25.0, "12 Resultados", "Si nadie elige SHARE/KEEP en N s, se elige KEEP."),
 ("Res_Tope", "f", 120.0, "12 Resultados", "Cortafuegos de toda la fase de resultados."),
 # 13 Compartir
 ("Comp_Nado", "f", 4.0, "13 Compartir", "SHARE: cuánto nada el alma hasta la puerta."),
 ("Comp_Guarda", "f", 0.9, "13 Compartir", "KEEP: el alma va al pecho y se disuelve."),
 ("Salida_HallA", "f", 0.5, "13 Compartir", "Cuándo arranca la salida del Hall."),
 # 14 Cierre
 ("Const_AlmaLlega", "f", 5.0, "14 Cierre", "Constelación: cuando llega tu alma."),
 ("Const_Voz", "f", 6.0, "14 Cierre", "Constelación: cuándo suena la voz."),
 ("Const_TrasVoz", "f", 0.6, "14 Cierre", "Margen después de la voz."),
 ("Creditos_Dur", "f", 45.0, "14 Cierre", "Duración de la constelación con créditos."),
 ("Fin_Espera", "f", 20.0, "14 Cierre", "Texto final: a los N s se reinicia (OpenLevel)."),
 ("Fundido_Dur", "f", 3.5, "14 Cierre", "Fundido final."),
]
NAMES = [p[0] for p in P]
assert len(set(NAMES)) == len(NAMES)
