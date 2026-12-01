# tk73e_entrada.py (MEC) · TK-73e: SM_Hall4_Entrada_SC reimportado por ART con 2 slots (0 = capsula, 1 = letras).
# Preparado SIN editor; se aplica en el turno (despues de ART y MAT). Todo dentro de try/except: ningun fallo dispara el Undo
# automatico (leccion de TK-72: el Undo se llevo la instancia de la galeria).
# Fases (una llamada cada una; idempotentes; < 60 s):
#   'previo'   SOLO LECTURA: IsPIERunning false; nivel = Test_V7Objetos, is_dirty; 33 actores; find_assets de M_Hall4Titulo_SC
#              (MAT, en /Game/SoulCharger/ObraV7) y de M_Hall3_SC; StaticMaterials de SM_Hall4_Entrada_SC (2 slots: nombres);
#              OverrideMaterials del componente Entrada en el CDO (Entrada_GEN_VARIABLE) y en la INSTANCIA
#              (BP_GaleriaHall4_SC_C_1.Entrada): el slot 0 tiene que seguir siendo M_Hall3_SC (si se perdio, se repone).
#   'aplicar'  OverrideMaterials = [M_Hall3_SC, M_Hall4Titulo_SC] en el CDO y en la instancia (la instancia no siempre toma el
#              cambio del CDO: TK-46/TK-72c); compilar; releer los dos y comparar; 33 actores; guardar BP + nivel SOLO con todo OK.
#   'prueba'   Simulate; captura desde la parada (Llegada_Parada (-923, 0) a la altura de la cabeza, z 157, yaw 0) mirando la
#              capsula -> out/tk73e_titulo.png; StopPIE; 33 actores.
INST = '/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos.Test_V7Objetos:PersistentLevel.BP_GaleriaHall4_SC_C_1'
CDO_ENTRADA = '/Game/SoulCharger/ObraV7/Blueprints/BP_GaleriaHall4_SC.BP_GaleriaHall4_SC_C:Entrada_GEN_VARIABLE'
MESH = '/Game/SoulCharger/ObraV7/Modelos/Hall4/SM_Hall4_Entrada_SC'
CAPTURA = {'location': {'x': -923, 'y': 0, 'z': 157}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}}
ACTORES = 33
