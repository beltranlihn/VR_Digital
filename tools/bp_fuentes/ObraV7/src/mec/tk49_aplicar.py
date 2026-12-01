# tk49_aplicar.py (MEC 00:25) · TK-49d: plan de fases para el turno (las corridas van en linea, como TK-45/46/48, una fase
# por llamada, < 60 s, idempotentes: cada execute_tool_script puede correr DOS veces). Fuente: out/tk49_dsl.json (tk49_gen.py).
#   'previo'   SOLO LECTURA: nivel Test_V7Objetos, is_dirty, 23 actores, y LUCES/NIEBLA: listar actores por clase
#              (DirectionalLight, PointLight, SpotLight, RectLight, SkyLight, ExponentialHeightFog, PostProcessVolume,
#              SkyAtmosphere, VolumetricCloud). No se agrega nada; si hay algo, se informa.
#   'rutas'    find_assets de SM_Hall3_* (7), SK_Portal2_SC, A_Portal2_Armado/Desarmado_SC y los materiales de MAT
#              (M_Hall3_SC, M_Hall3Hoja_SC, M_Hall3Haz_SC, M_Portal2_SC): si una malla no trae su material en el slot, se pone
#              override en el componente. Ids: SetRelativeLocation (<SETRELLOC>), SetRelativeScale3D (<SETRELSCL>).
#   'crear'    BP_GaleriaHall3_SC (Actor) en ObraV7/Blueprints: vars, objs, 8 componentes (COMPS: malla, castShadow false,
#              ubicacion relativa con el formato de TEXTO de Unreal), funciones GalInit/GalBase/GalPuerta/GalPortal/GalTick vacias
#              (+ Dt), editables y defaults; compila; guarda. El BP es nuevo: no hay instancia que se reinstancie.
#   'escribir' FUNC: GalBase, GalPuerta, GalPortal, GalInit, GalTick (hojas antes; cada uno solo si el grafo esta vacio).
#   'cablear'  BeginPlay -> GalInit, Tick -> GalTick(DeltaSeconds); compila; guarda solo si compila limpio. Ojo con la
#              colision de nombres de funcion (TK-48: el read del EventGraph muestra otra clase): verificar el type_id '|GalX'.
#   'colocar'  una instancia en (260, 0, 0) yaw 90 (COLOCAR); transform por texto en el root y RELEER; verificar en la
#              INSTANCIA mallas y perillas (TK-46: lo agregado despues de colocar nace vacio en la instancia). 23 -> 24 actores.
#   'prueba'   Simulate: capturas desde el ojo (0, 0, 120) mirando +X (al portal), mirando a los objetos (pitch -30),
#              y desde afuera (detras de la entrada, W(-1400, 0, 200) mirando +X) contra Hall3/preview/v_sentado.png.
FASE = 'previo'
# 00:35 Portal2 nuevo (director): cuenco hueco de 1,47 m detras de la cara (caja 250 x 153 x 250), mismo lugar (0, -440, 145);
#   el fondo llega a Y_hall -587. La sala mide 1535 de hondo (~ +/-767 en Y), pero el banco esta a r 595 (alto 45) y la pared
#   sube en curva: a la altura del portal (Z 20..270) el margen es de solo ~8 cm contra el banco. Verificacion en 'prueba':
#   (1) bounds del componente Portal (X/Y/Z de mundo) contra la sala; (2) captura desde AFUERA por detras de la pared del fondo,
#   W(1600, 0, 145) mirando -X: si el cuenco atraviesa la cascara negra (Exterior), se ve; (3) captura de costado a ras del banco,
#   W(640, 300, 60) mirando -Y. Si corta, se informa al director (no se mueve el portal sin orden).
