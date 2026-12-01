"""partitura_v7_def.py - las perillas de tiempo de Soul Charger V7.

V7-006 (NAR, 2026-11-23). Copia de partitura_def.py (las 60 de la Obra, SIN CAMBIOS) mas las perillas nuevas de la V7.
Diseno de cada momento: docs/obra-v7/GUION-V7.md (la seccion va en la descripcion de cada perilla).

Cada entrada: (nombre, tipo, valor inicial, categoria, que hace).
  tipo 'f'  = segundos (float)
  tipo 'a5' = 5 valores, uno por etapa (Entering, Recognizing, Loving, Attracting, Surrounding)
Los valores son los de CREACION. Se cambian en el editor, no aca: este archivo es la definicion y el valor de partida.

Dos listas:
  P_OBRA = las 60 de la Obra. Viven en DA_Partitura_V7 (duplicado de DA_Partitura_Obra, clase BP_Partitura_SC, que no se toca).
  P_V7   = las nuevas. Donde viven (hija BP_PartituraV7_SC con su Data Asset, o categoria "Partitura V7" en BP_ObraV7_SC)
           lo decide INT en V7-014 (PLAN-V7 1.7). Los nombres no cambian con el destino.
  P      = P_OBRA_V7 + P_V7: P_OBRA con CAMBIOS_V7 aplicados (Etapa_Tope[3], por el hang) + las nuevas.
Unidades: segundos del reloj del director. PT = tiempo dentro de la fase. Los pasos del Hall son los de HallEnterIntro.
Los ritmos internos del Hall que hoy son perillas de BP_HallDirector_SC (IntroHold, JourneyTime, EnterTime, Pace*, VOAir,
cortafuegos) NO estan aca: se conservan en la instancia de la copia V7_Hall.
"""
P_OBRA = [
 # 1 Inicio y Hall
 ("Aviso_Dur", "f", 19.0, "1 Inicio y Hall", "Duración del aviso de prototipo (fase 16), si bDisclaimer."),
 ("Titulo_Aparece", "f", 2.5, "1 Inicio y Hall", "Cuando se coloca el título SOUL CHARGER en el Hall (PT de la fase 9)."),
 ("Titulo_RevelaIni", "f", 3.0, "1 Inicio y Hall", "El título empieza a revelarse."),
 ("Titulo_RevelaFin", "f", 6.5, "1 Inicio y Hall", "El título termina de revelarse."),
 ("Bajada_RevelaIni", "f", 5.0, "1 Inicio y Hall", "La bajada (subtítulo) empieza a revelarse."),
 ("Bajada_RevelaFin", "f", 7.5, "1 Inicio y Hall", "La bajada termina de revelarse."),
 ("Logos_RevelaIni", "f", 6.0, "1 Inicio y Hall", "Los logos empiezan a revelarse (JHU +0,3 s, IDEAS +0,6 s)."),
 ("Logos_RevelaFin", "f", 8.0, "1 Inicio y Hall", "Los logos terminan de revelarse."),
 ("Titulo_SaleIni", "f", 17.0, "1 Inicio y Hall", "Título, bajada y logos empiezan a irse."),
 ("Titulo_SaleFin", "f", 19.5, "1 Inicio y Hall", "Título, bajada y logos terminan de irse."),
 ("Titulo_Fin", "f", 20.0, "1 Inicio y Hall", "Se oculta el actor del título."),
 ("Hall_VeloAbreIni", "f", 3.5, "1 Inicio y Hall", "El velo negro empieza a abrir a la niebla del Hall."),
 ("Hall_VeloAbreFin", "f", 5.5, "1 Inicio y Hall", "El velo termina de abrir en el Hall."),
 ("Hall_IntroA", "f", 3.0, "1 Inicio y Hall", "Cuando la Obra le dice al Hall que arranque (HallIntro)."),
 ("HUD_EEGRetardo", "f", 1.0, "1 Inicio y Hall", "Cuánto después de nacer el HUD nace la línea del EEG."),
 # 2 Cada etapa
 ("Etapa_VeloAbreIni", "f", 1.0, "2 Cada etapa", "El velo de color empieza a abrir la etapa (T)."),
 ("Etapa_VeloAbreFin", "f", 4.0, "2 Cada etapa", "El velo termina de abrir la etapa."),
 ("Etapa_TituloRevelaIni", "f", 0.5, "2 Cada etapa", "El título de la etapa empieza a revelarse."),
 ("Etapa_TituloRevelaFin", "f", 1.8, "2 Cada etapa", "El título de la etapa termina de revelarse."),
 ("Etapa_TituloSaleIni", "f", 4.6, "2 Cada etapa", "El título de la etapa empieza a irse."),
 ("Etapa_TituloSaleFin", "f", 5.6, "2 Cada etapa", "El título de la etapa termina de irse."),
 ("Etapa_TituloOculto", "f", 5.7, "2 Cada etapa", "Desde aca el título de la etapa queda oculto."),
 ("Alma_Entra", "f", 5.5, "2 Cada etapa", "Cuando entra Alma (fin de la fase 0; el reloj de la etapa salta a 9 en ese momento)."),
 ("Alma_VozRetardo", "f", 1.5, "2 Cada etapa", "Cuánto espera Alma para empezar a hablar al llegar."),
 ("Alma_TrasVoz", "f", 3.0, "2 Cada etapa", "Cuánto queda Alma después de su voz antes de las instrucciones."),
 ("Instr_Dur", "a5", [8.5, 6.0, 6.0, 6.0, 0.6], "2 Cada etapa", "Tiempo de instrucciones antes de StageBegin, por etapa."),
 ("Instr_EsperaMax", "f", 20.0, "2 Cada etapa", "Attracting: tope de espera a las voces de la consigna antes de empezar."),
 ("Etapa_Tope", "a5", [240.0, 180.0, 120.0, 240.0, 205.0], "2 Cada etapa", "A los N s de mecánica la Obra le PIDE a la etapa que cierre por su propio camino (Attracting guarda la melodía, Surrounding presenta el dibujo)."),
 ("Corte_Espera", "f", 30.0, "2 Cada etapa", "Si la etapa no cerro N s después del pedido, se cierra igual (tope de seguridad)."),
 ("Salida_Dur", "a5", [2.5, 2.5, 2.5, 2.5, 2.5], "2 Cada etapa", "Salida de la etapa (StageOutro) antes de la carga; nunca menos que la voz + Salida_TrasVoz."),
 ("Salida_TrasVoz", "f", 0.6, "2 Cada etapa", "Margen después de la voz de felicitacion antes de la carga."),
 ("Carga_Dur", "a5", [4.0, 4.0, 4.0, 4.0, 6.0], "2 Cada etapa", "Duración de la carga del anillo por etapa (la ultima es la carga final)."),
 ("Carga_Minima", "f", 1.0, "2 Cada etapa", "Mínimo de la fase de carga antes de poder cerrarla."),
 ("Despedida_Retardo", "f", 0.9, "2 Cada etapa", "Cuánto espera Alma para invitar a la siguiente etapa."),
 ("Despedida_TrasVoz", "f", 1.3, "2 Cada etapa", "Cuánto queda Alma después de la invitación antes de irse."),
 ("Velo_CierreDur", "f", 2.5, "2 Cada etapa", "Cuánto tarda el velo en cerrar la etapa antes de pasar a la siguiente."),
 # 3 Modo simulado y cortes
 ("Sim_EtapaMax", "f", 90.0, "3 Simulado", "Con bSimulated: a Attracting y Surrounding se les pide cerrar a los N s (en vez de Etapa_Tope)."),
 # 4 Final
 ("Final_NegroRampa", "f", 2.0, "4 Final", "En la carga final, cuánto dura la rampa a negro (termina con la carga)."),
 ("Regreso_HallA", "f", 0.3, "4 Final", "Cuando, ya en negro, se salta al Hall para el regreso."),
 ("Regreso_VeloIni", "f", 0.2, "4 Final", "Regreso: el velo empieza a abrir."),
 ("Regreso_VeloFin", "f", 1.4, "4 Final", "Regreso: el velo termina de abrir."),
 ("Regreso_PezA", "f", 1.6, "4 Final", "Regreso: cuando el alma sale como pez y el Hall la sigue."),
 ("Res_AlmaA", "f", 0.5, "4 Final", "Resultados: cuando llega Alma y empieza su lectura (VO_34b)."),
 ("Res_PezMin", "f", 1.8, "4 Final", "Resultados: mínimo antes de que el alma se asiente en su anillo."),
 ("Res_PezMax", "f", 3.4, "4 Final", "Resultados: el alma se asienta a mas tardar a los N s."),
 ("Res_GusanoA", "f", 2.0, "4 Final", "Resultados: cuando suena la melodía (gusano)."),
 ("Res_Explorar", "f", 25.0, "4 Final", "Resultados: tiempo para explorar después de la lectura de Alma."),
 ("Res_InvitaRecorte", "f", 1.2, "4 Final", "Los botones aparecen N s antes de que termine la invitación a compartir."),
 ("Res_BotonesVoz", "f", 1.8, "4 Final", "Cuánto después de aparecer los botones habla Alma (VO_36p)."),
 ("Res_SalidaRetardo", "f", 0.5, "4 Final", "Cuánto después de elegir se va el cuadro."),
 ("Res_Cortafuegos", "f", 30.0, "4 Final", "Si nadie elige SHARE/DON'T SHARE en N s, se elige solo."),
 ("Res_Tope", "f", 150.0, "4 Final", "Cortafuegos de toda la fase de resultados."),
 ("Comp_Nado", "f", 4.0, "4 Final", "SHARE: cuánto nada el alma hasta la puerta."),
 ("Comp_Lejos", "f", 3.0, "4 Final", "SHARE: cuánto tarda el alma en irse por la puerta."),
 ("Salida_HallA", "f", 0.5, "4 Final", "Cuando arranca la salida del Hall hacia la constelación."),
 ("Const_AlmaLlega", "f", 5.0, "4 Final", "Constelación: cuando aparece tu alma (si compartiste)."),
 ("Const_Voz35", "f", 8.0, "4 Final", "Constelación: cuando suena VO_35b."),
 ("Const_Voz37TrasVoz", "f", 0.6, "4 Final", "Constelación: margen entre VO_35b y VO_37."),
 ("Creditos_Dur", "f", 60.0, "4 Final", "Duración de la constelación con créditos."),
 ("Fundido_Dur", "f", 3.5, "4 Final", "Fundido final antes de reiniciar la obra."),
]

P_V7 = [
 # 5 V7 Hall2: la entrada (GUION-V7 2)
 # Hall2_LuzDur se quito (REV F-2): la luz de Hall2 dura el FadeSeconds (3) de la instancia de BP_HallLights_SC en V7_Hall, valor de Beltran.
 ("Hall2_PausaPuerta", "f", 1.5, "5 V7 Hall2", "Paso 6 (donde estaba el timbre): quietos frente a la puerta iluminada antes de que se abra."),
 ("Hall2_PuertaDur", "f", 2.0, "5 V7 Hall2", "La puerta corrediza recorre sus 370 cm en N s, con smoothstep (LEEME de Hall2). Vale para abrir y cerrar."),
 ("Hall2_Ola1", "f", 0.0, "5 V7 Hall2", "Primera ola de luz por los anillos, en s desde que el pawn cruza la puerta (D8)."),
 ("Hall2_Ola2", "f", 2.4, "5 V7 Hall2", "Segunda ola de luz, en s desde que el pawn cruza la puerta (D8)."),
 # 6 V7 Portal y blanco (GUION-V7 4)
 ("Portal_ArmaRetardo", "f", 1.0, "6 V7 Portal y blanco", "Paso 25: el portal empieza a armarse N s despues del comienzo de VO_07 (queda armado con 'Follow me')."),
 ("Portal_AlmaSale", "f", 1.5, "6 V7 Portal y blanco", "Paso 27: desde que Alma entra al portal hasta que empezamos a avanzar."),
 ("Portal_CaminataDur", "f", 8.5, "6 V7 Portal y blanco", "Paso 28: caminata hasta la membrana (~6,5 m; tope 1,2 m/s y 0,5 m/s2: Dur >= distancia/1,2 + 2,75)."),
 ("Blanco_Ini", "f", 4.5, "6 V7 Portal y blanco", "El fundido a blanco empieza a los N s de la caminata al portal."),
 ("Blanco_Fin", "f", 7.5, "6 V7 Portal y blanco", "Blanco pleno a los N s de la caminata. Regla (N16): Blanco_Fin <= Portal_CaminataDur - BrakeTime de la instancia del Hall (hoy 1): la frenada (~1 m/s2) tiene que caer entera bajo el blanco."),
 ("Blanco_Sostiene", "f", 1.0, "6 V7 Portal y blanco", "Paso 29: blanco pleno antes de pasar al color de la etapa."),
 ("Blanco_AColor", "f", 2.0, "6 V7 Portal y blanco", "Paso 29: el blanco pasa al color del velo de Entering (CTop/CHor del ensayo); despues bHallDone (D11)."),
 # 7 V7 Armados (GUION-V7 5.2; los usa BPC_ArmadoV7_SC)
 ("Armado_Dur", "f", 1.5, "7 V7 Armados", "Armado de todos los objetos (sensor, mando, paleta, contenedor, HUD2, panel, portal). El panel aprobado arma en 1,6 s: lo resuelve ANI."),
 ("Desarmado_Dur", "f", 1.2, "7 V7 Armados", "Desarmado de todos los objetos."),
 # 8 V7 Panel de instrucciones (GUION-V7 5.1)
 ("Panel_Retardo", "f", 0.5, "8 V7 Panel", "El panel entra N s despues de StageBegin (junto con el fantasma)."),
 ("Panel_Tope", "a5", [20.0, 20.0, 0.0, 20.0, 20.0], "8 V7 Panel", "El panel se va con el primer gesto correcto o, a mas tardar, N s despues de StageBegin. 0 = esa etapa no tiene panel (Loving)."),
 ("Panel_Fade", "f", 0.4, "8 V7 Panel", "Fundido del texto del panel al entrar y al salir (TextoOpacidad 0 <-> 1 en N s; FadeTime de BP_InstrPanelV7_SC). Decision del director 06:55, regla de oro 4."),
 # 9 V7 Final directo (GUION-V7 6.1; Regreso_HallA/VeloIni/VeloFin/PezA siguen siendo los de la Obra)
 ("Regreso_VozA", "f", 1.6, "9 V7 Final", "Fase 11: VO_34a suena a PT N (con el negro ya abierto y la ameba saliendo del contenedor, Regreso_PezA). 1,6 por INT: antes pedia una cirugia fuera de la lista cerrada."),
 ("Regreso_TrasVoz", "f", 0.5, "9 V7 Final", "Fase 11: desde el fin de VO_34a hasta bReturnDone (empiezan los resultados)."),
 # 10 V7 Salida final por el portal (GUION-V7 6.2-6.3; Beltran: Hall2 solo tiene puerta de entrada). Usa ademas Portal_CaminataDur y Blanco_*;
 #    Salida_HallA (Obra) marca el comienzo de la caminata y Comp_Nado/Comp_Lejos (Obra) llevan el alma al portal en SHARE.
 ("SalidaP_PortalA", "f", 1.0, "10 V7 Salida final por el portal", "El portal del final (hall_portal_final) empieza a armarse N s despues de la eleccion (SHARE o DON'T SHARE)."),
 ("SalidaP_BlancoANoche", "f", 3.0, "10 V7 Salida final por el portal", "Con el blanco pleno y el pawn ya en StopExit, el blanco baja a la noche de la constelacion en N s; despues bExitDone."),
]

 # 11 V7 Attracting = el hang (Beltran 23-11 13:25; GUION-V7 5.0). Valores de DA_Partitura_V6 / partitura_v6_def.py, sin inventar.
P_V7 += [
 ("Attr_HangSube", "f", 2.4, "11 V7 Attracting (hang)", "StageIntro: el hang sube desde -90 cm en N s (V6 A1)."),
 ("Attr_AyudaInactivo", "f", 15.0, "11 V7 Attracting (hang)", "Tras N s sin notas suena V6_43 'Touch a note... the place will answer.' (2 veces como maximo) (V6 A5)."),
 ("Attr_FraseSola", "f", 35.0, "11 V7 Attracting (hang)", "Tras N s sin notas el lugar toca una frase solo (AW.bDebugNotes) hasta la primera nota del usuario (V6 A5)."),
 ("Attr_PoemaA", "f", 35.0, "11 V7 Attracting (hang)", "VO_27b ('Can you feel your magnetism?...') a los N s de StageBegin si hay >= 8 notas (GUION-V6 A6)."),
 ("Attr_PoemaTope", "f", 50.0, "11 V7 Attracting (hang)", "Tope de VO_27b aunque no haya 8 notas (GUION-V6 A6)."),
 ("Attr_Voz45A", "f", 6.0, "11 V7 Attracting (hang)", "VO_28 ('Listen... this is your melody.', = V6_45) a los N s de coda."),
 ("Attr_HangSeVa", "f", 1.5, "11 V7 Attracting (hang)", "Duracion de la salida del hang por sus rieles (CORRECCIONES-1 #7: rapida)."),
 ("Attr_HangSaleA", "f", 0.5, "11 V7 Attracting (hang)", "El hang se va N s despues de que llego la melodia a sc3_melody."),
 ("Attr_HangSaleTope", "f", 20.0, "11 V7 Attracting (hang)", "Tope: el hang se va a los N s de coda aunque la melodia no haya terminado de llegar."),
 ("Attr_CodaCola", "f", 2.5, "11 V7 Attracting (hang)", "Con el hang oculto y VO_28 terminada, a los N s cierra la etapa (bStageDone)."),
]

 # 12 V7 Loving = La corriente (Test_Mind_Drift; Beltran 23-11; GUION-V7 5.0b). Los tiempos de la MECANICA (StartDelay 2, RevealTime 2,5,
 #    StageTime 80, EndHold 10) quedan en la instancia de Test_Mind_Drift (valores finales, un solo duenio). Aca solo las voces, con los
 #    valores que tenia la celula de la Obra en Test_Mind (VO22At / VO23At / VOWait). Etapa_Tope[2] 120 no cambia (seguridad > 92 s).
P_V7 += [
 ("Lov_Voz22A", "f", 15.0, "12 V7 Loving (La corriente)", "VO_22 ('Observe your thoughts...') a los N s de mecanica, si Alma esta libre (Obra: VO22At)."),
 ("Lov_Voz23A", "f", 42.0, "12 V7 Loving (La corriente)", "VO_23 ('Which thought carries a quiet wisdom today?') a los N s de mecanica, si Alma esta libre (Obra: VO23At)."),
 ("Lov_VozEspera", "f", 8.0, "12 V7 Loving (La corriente)", "Si Alma no esta libre, cada voz espera hasta N s y se salta (Obra: VOWait, regla A3)."),
]

# Cambios a los valores de la OBRA en DA_Partitura_V7 (solo la copia; partitura_def.py y DA_Partitura_Obra no se tocan).
# Por el hang en Attracting (GUION-V7 5.0), con los valores que fijo la V6 (partitura_v6_def.py).
CAMBIOS_V7 = {
 "Etapa_Tope": [240.0, 180.0, 120.0, 95.0, 205.0],  # Attracting 240 -> 95 (la practica del hang en la V6; sin SAVE, cierra por pedido)
}
P_OBRA_V7 = [(n, t, CAMBIOS_V7.get(n, v), c, d) for (n, t, v, c, d) in P_OBRA]
assert set(CAMBIOS_V7) <= set(p[0] for p in P_OBRA)

P = P_OBRA_V7 + P_V7
NAMES = [p[0] for p in P]
assert len(P_OBRA) == 60, len(P_OBRA)
assert len(set(NAMES)) == len(NAMES)
for _n, _t, _v, _c, _d in P_V7:
    assert (_t == "a5") == isinstance(_v, list) and (not isinstance(_v, list) or len(_v) == 5), _n

if __name__ == "__main__":
    print("partitura V7: %d de la Obra + %d nuevas = %d" % (len(P_OBRA), len(P_V7), len(P)))
    _b = dict((p[0], p[2]) for p in P)
    assert _b["Blanco_Ini"] < _b["Blanco_Fin"] < _b["Portal_CaminataDur"], "el blanco tiene que estar pleno antes de llegar"
    BRAKE_TIME_HALL = 1.0  # BrakeTime de la instancia de V7_Hall (valor de Beltran, no se toca)
    assert _b["Blanco_Fin"] <= _b["Portal_CaminataDur"] - BRAKE_TIME_HALL, "la frenada tiene que caer bajo el blanco pleno (N16)"
    assert _b["Regreso_VozA"] >= _b["Regreso_VeloFin"], "VO_34a con el negro ya abierto"
    # Corte_Espera (30, las 5 etapas, aprobado por Beltran) tiene que alcanzar a la coda corta del hang (director 23-11).
    assert _b["Attr_HangSaleTope"] + _b["Attr_HangSeVa"] + _b["Attr_CodaCola"] < _b["Corte_Espera"], "la coda del hang no cabe en Corte_Espera"
    print("ok")
