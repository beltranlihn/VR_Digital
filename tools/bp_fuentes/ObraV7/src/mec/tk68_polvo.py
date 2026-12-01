# tk68_polvo.py (MEC 16:10) · TK-68 (lado MEC): NS_GaleriaPolvo_SC (lo crea MAT) como componente Niagara de BP_GaleriaHall4_SC.
# Preparado SIN editor; se aplica en el turno, cuando MAT termine. Fases (una por llamada, idempotentes, < 60 s):
#   'sondear'   ruta real de NS_GaleriaPolvo_SC (find_assets 'NS_GaleriaPolvo_SC' en /Game/SoulCharger/ObraV7) y el id del nodo
#               que escribe un parametro User float en un NiagaraComponent (candidatos: SetVariableFloat / SetFloatParameter;
#               se elige el de NiagaraComponent con get_node_type_pins: pines InVariableName + InValue).
#   'componente' en BP_GaleriaHall4_SC: NiagaraComponent 'Polvo' (Asset = NS_GaleriaPolvo_SC, AutoActivate true) en el centro de
#               la sala = origen del actor (0, 0, 0 en coordenadas del Hall4) + el offset del asiento que pase MAT (perilla
#               PolvoOffset, Vector editable, se suma a la relativa en H4Polvo). Vars Densidad y Opacidad (float, editables,
#               defaults los que diga MAT). El BP esta colocado: Test_V7Objetos abierto (regla de Beltran); conteo 27 -> 27.
#   'escribir'  funcion NUEVA H4Polvo (no se reescribe H4Init: se agrega una llamada aparte, sin tocar lo que anda):
#                 (fn H4Polvo ()
#                   (<SETRELLOC> Polvo PolvoOffset)
#                   (<NSFLOAT> Polvo "User.Densidad" Densidad)      ; el nombre exacto del parametro se confirma con MAT
#                   (<NSFLOAT> Polvo "User.Opacidad" Opacidad))
#               Unico escritor de la relativa del Polvo y de sus dos parametros User.
#   'cablear'   EventGraph: despues de la llamada a H4Init en BeginPlay, una llamada a H4Polvo (cirugia: exec de salida del nodo
#               H4Init -> H4Polvo; si la salida ya esta conectada, no se toca). Compila; guarda solo si compila limpio.
#   'prueba'    Simulate: el componente activo, los dos parametros en el MID/sistema (lectura), captura desde la cabeza (0, 0, 157)
#               mirando al portal; instancia del nivel con las perillas en su valor (TK-46: lo nuevo nace en 0 en la instancia).
# Ojo: nombres H4* propios (H4Polvo) para no chocar con funciones homonimas de otras clases (TK-64c).
FASE = 'sondear'
# 16:20 DATOS DE MAT (TK-68): asset /Game/SoulCharger/ObraV7/VFX/NS_GaleriaPolvo_SC. Componente en la RAIZ del BP, relativa (0,0,0),
#   rot 0: los volumenes ya van en el espacio local del BP (sala r 760 Z 0..500, haz r 180 Z 0..760, polvo fino en el asiento
#   (0,539,0) local, puesto por MAT dentro del emisor). => SIN PolvoOffset: H4Polvo solo escribe los dos User params.
#   User.Densidad y User.Opacidad: float 0..1, default 1,0 (perillas Densidad = 1, Opacidad = 1). Se escriben con
#   SetFloatParameter / SetVariableFloat en el componente. Si MAT cambia los user params, rever las perillas de la instancia.
# 16:45 CONTRATO NUEVO DE MAT (reemplaza el de arriba): 3 sistemas y 3 componentes Niagara en BP_GaleriaHall4_SC (rot 0):
#   PolvoSala  = /Game/SoulCharger/ObraV7/VFX/NS_GaleriaPolvo_SC      relativa (0, 0, 0)      alfa por defecto 0,35
#   PolvoHaz   = /Game/SoulCharger/ObraV7/VFX/NS_GaleriaPolvoHaz_SC   relativa (0, 0, 0)      alfa por defecto 1,0
#   PolvoFino  = /Game/SoulCharger/ObraV7/VFX/NS_GaleriaPolvoFino_SC  relativa (0, 539, 60)   alfa por defecto 0,12 (el asiento)
#   User.Densidad (float, 1) -> SetFloatParameter en los tres; User.Tinte (LinearColor) -> SetColorParameter: RGB del default
#   (0,94; 0,96; 1,0) y A = alfa_default * Opacidad. Perillas del BP: Densidad (1), Opacidad (1, multiplica el alfa de cada uno).
#   H4Polvo (unico escritor de los parametros de los 3 componentes):
#     (fn H4Polvo ()
#       (<NSFLOAT> PolvoSala "User.Densidad" Densidad) (<NSFLOAT> PolvoHaz "User.Densidad" Densidad) (<NSFLOAT> PolvoFino "User.Densidad" Densidad)
#       (<NSCOLOR> PolvoSala "User.Tinte" (MakeColor 0.94 0.96 1.0 (* 0.35 Opacidad)))
#       (<NSCOLOR> PolvoHaz  "User.Tinte" (MakeColor 0.94 0.96 1.0 (* 1.0 Opacidad)))
#       (<NSCOLOR> PolvoFino "User.Tinte" (MakeColor 0.94 0.96 1.0 (* 0.12 Opacidad))))
#   RGB confirmado por MAT: el mismo en los tres, (0,94; 0,96; 1,0) lineal = #F8FBFF; solo cambia el alfa.
