# tk48_aplicar.py (MEC 23:20) · TK-48d: aplica out/tk48_dsl.json (de tk48_gen.py). NO termina con result=run(). Una FASE por
# corrida (< 60 s), sin PIE adentro, todo idempotente (cada execute_tool_script puede correr DOS veces). Test_V7Objetos abierto
# (regla de Beltran); conteo de actores antes y despues (22 + 1 = 23 con el lab).
# Orden en el turno:
#   'sondear'      ids: SetWorldTransform (<SETWXF>), SetScalarParameterValue de la coleccion (<MPCSET>, pines Collection/
#                  ParameterName/ParameterValue), Class|BPScanPlatVisorSC|Get/SetPedidoN/GetFase; rutas de SK_HUD3_SC,
#                  A_HUD3_Armado/Desarmado_SC, M_HUD3_SC, M_HUD3Lamina_SC y MPC_HUD_SC (find_assets en /Game/SoulCharger);
#                  giro de Art en BP_SoulHUD3D_SC (ARTEROT) -> out/tk48_ids.json.
#   'plat_vars'    BP_ScanPlatVisor_SC: Ciclo/SalidaEspera/TiempoEscaneo/PedidoN/PedidoVisto (+ editables + defaults en CDO e
#                  INSTANCIA: TK-46 = una var nueva nace en 0 en la instancia colocada).
#   'vaciar' FUNC  VisorTick, ScanEstado, ScanMat (una por corrida) · 'escribir' FUNC (solo si el grafo esta vacio).
#   'lab_crear'    BP_ScanHUDLab_SC (Actor): vars, structs, objs, componente Hud3 (SkeletalMesh SK_HUD3_SC, slots 0/1 =
#                  M_HUD3_SC/M_HUD3Lamina_SC, sin sombra, oculto), funciones LabInit/LabCam/LabTick(Dt) vacias; compila; guarda.
#   'lab_escribir' FUNC (LabCam, LabInit, LabTick) · 'lab_cablear' BeginPlay -> LabInit, Tick -> LabTick(DeltaSeconds).
#   'lab_colocar'  un BP_ScanHUDLab_SC en Test_V7Objetos (origen; la pose del HUD la escribe LabTick), con Plataforma = la
#                  plataforma colocada, las tomas del HUD3, y PoseSim = PlayerStart en (x, y) con Z = 120 (cabeza sentada)
#                  y su yaw; DESPUES de colocarlo, verificar en la INSTANCIA cada perilla (y escribirla si nacio en 0).
#   'prueba'       PruebaManos = true en la instancia de la plataforma; Simulate; capturas (a) reposo (b) escaneando
#                  (c) desarmada (d) HUD armado; PruebaManos = false; guardar con 23 actores.
# El cuerpo de cada fase es el mismo de TK-45/46 (tk45_escaneo_aplicar.py y las corridas en linea del acta de TK-46).
FASE = 'sondear'
