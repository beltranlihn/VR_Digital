# tk50_aplicar.py (MEC 01:00) · TK-50d: plan de fases para el turno (corridas en linea como TK-48/49; una fase por llamada,
# < 60 s, idempotentes). Fuente: out/tk50_dsl.json (tk50_gen.py; MakeRotFromZX ya calculado, error 0).
#   'previo'  SOLO LECTURA: nivel Test_V7Objetos, is_dirty, 24 actores; rutas de SK_Hang2_SC, A_Hang2_Armado/Desarmado_SC,
#             SM_Hang2_Boton_0..8_SC y materiales (MAT); ids: SetRelativeScale3D, SetCustomPrimitiveDataFloat (<CPD>),
#             Class|BPHarpSC|Pluck (<PLUCK>; get_node_type_pins: I, Speed, Right) y que BP_Harp_SC tenga InstrumentType,
#             SoundIndex, HapticScale y VelFull (para VozSpeed = 0,3 * VelFull).
#   'crear'   BP_Hang2Galeria_SC: vars/objs, Piedra (SkeletalMesh) + Boton0..8 (StaticMesh, loc/rot de 'botones' por TEXTO,
#             escala 0,0001 de arranque, castShadow false), funciones H2B0..8, H2Tick(Dt), H2Init; compila; guarda.
#   'escribir' H2B0..H2B8 (de a 3 por llamada), H2Init, H2Tick · 'cablear' BeginPlay -> H2Init, Tick -> H2Tick.
#   'voz'     una instancia de BP_Harp_SC (SIN modificar el asset) en (0, 0, -1000), oculta en juego, InstrumentType 1,
#             SoundIndex 3, HapticScale 0 (como la voz del eco de Attracting). Si BP_Harp_SC necesita otras perillas de
#             instancia para el hang (las 7 de Test_AttractingHang), se copian de esa instancia leyendolas, no se inventan.
#   'colocar' BP_Hang2Galeria_SC en (30, 70, 65), yaw 145, pitch 15 hacia el usuario (perilla = el transform del actor),
#             Voz = la instancia de arriba, tomas del Hang2. Verificar la INSTANCIA (TK-46). 24 -> 26 actores.
#   'prueba'  Simulate: capturas de la entrada (0,3 / 0,9 / 1,9 / 3,0 s) desde el ojo (0, 0, 120) mirando al hang, y log
#             'HARP synth ready, fails=0' de la voz; las notas al brotar se oyen (no se pueden verificar sin escuchar:
#             se cuenta LastPluck de la voz).
# TOQUE (punto 3): NO sale tal cual. El toque del hang de hoy vive dentro de BP_Harp_SC (PadStep / PadHitOne sobre SUS pads:
#   PadLoc/PadUp/PadRad + HangLoc/HangRot) y la reaccion visual es de sus propias mallas. Para tocar los botones del Hang2
#   haria falta o reconfigurar esos datos de la voz para que coincidan con los botones (y reaccion visual nueva en el Hang2
#   leyendo LastPluck) o un detector propio: trabajo nuevo. Queda para despues.
FASE = 'previo'
