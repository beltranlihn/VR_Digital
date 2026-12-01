# tk72d_plan.py (MEC) · TK-72d + TK-73e en el mismo turno (despues de ART, MAT y ANI). Preparado SIN editor.
# Orden del turno (cada fase una llamada, todo en try/except: ningun fallo dispara el Undo automatico):
#   0 'guardar'  LO PRIMERO: IsPIERunning false; nivel = Test_V7Objetos; save_assets SOLO ['/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos']
#                para conservar los mandos de exhibicion que Beltran movio a mano (no se descartan, no se carga otro nivel).
#                Conteo de actores antes (33 esperado) y transform de los BP_QuestCtrl_SC / BP_Obj* movidos (para comparar al final).
#   1 TK-73e     ver tk73e_entrada.py (slot 0 M_Hall3_SC intacto, slot 1 M_Hall4Titulo_SC; CDO + instancia).
#   2 fundido    LlegadaFundido 8 -> 11 (el negro se abre de los 2 s a los 13 s = todo el primer tramo, que dura 13 s; el velo
#                se oculta al terminar ese tramo). CDO + instancia.
#   3 base+Alma  - perilla nueva LlegadaAparece (float, categoria Llegada, 0,45) = fraccion del RECORRIDO del segundo tramo
#                  (Parada -> Asiento) en la que aparecen la base y Alma. Con los puntos de hoy el plano de la puerta (cara de la
#                  capsula, Hall y 1022) cae en 0,48 del tramo: 0,45 = justo al cruzarla.
#                - var interna BaseEspera (bool). H4Init (reescrito desde tk64_gen, igual + esto): si LlegadaAlPlay -> Base oculta,
#                  BaseEspera true y NO reproduce A_Hall4_Base_Aparece; si no, como hoy.
#                - H4Base (unico escritor de la base, reescrito desde tk64_gen): si BaseEspera no hace nada; y con LlegadaAlPlay
#                  el ciclo queda en bucle (no desaparece): condicion de salida de la fase 1 = BaseCiclo AND NOT LlegadaAlPlay.
#                - H4Llegada fase 3: cuando _s3 >= LlegadaAparece y BaseEspera -> BaseEspera false, BaseFase 0, BaseT 0
#                  (H4Base hace Aparece y despues el bucle) + Alma: GetActorOfClass(BP_AlmaGaleria_SC) -> IsValid -> la funcion
#                  que pase ANI (AlmaAparece() o el nombre exacto; se verifica con find_node_types antes de escribir).
#                - BaseFase 0 con BaseT 0 dispara el Play de Aparece en el primer cuadro (como hoy en H4Base: fase 0 al cumplir dur).
#                  Ojo: hoy el Play de la fase 0 ocurre al ENTRAR desde la fase 3; para arrancar se llama Play directo desde
#                  H4Llegada (SetVisibility true + PlayAnimation Aparece) y se deja BaseFase 0, BaseT 0 para que H4Base siga.
#   4 prueba     guardar BP + nivel (con los mandos de Beltran) solo con todo OK; conteo 33; transforms de los mandos iguales a 0.
#                PIE: captura del negro (~1 s), del cruce de la puerta con la base y Alma apareciendo (~13 + 0,3 + 1 + ~3,5 s),
#                y el titulo desde la parada (Simulate, captura en (-923, 0, 157)). Linea en TURNO.md.
# DATO DE ANI (confirmado por el director): AlmaAparece() publica de BP_AlmaGaleria_SC, sin parametros, idempotente.
#   Llamada: (Actor|GetActorOfClass <BP_AlmaGaleria_SC_C>) -> IsValid -> AlmaAparece. Ids a confirmar con find_node_types
#   ('GetActorOfClass', 'AlmaAparece' -> esperado Class|BPAlmaGaleriaSC|AlmaAparece) antes de escribir.
# ANI guarda Test_V7Objetos con los mandos de Beltran en su turno (antes del mio): igual compruebo is_dirty y los transforms.
