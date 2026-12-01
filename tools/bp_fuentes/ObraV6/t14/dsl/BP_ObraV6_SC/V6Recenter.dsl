(fn V6Recenter ()
  ;; VERIFICAR NODO: RecenterSeated de BP_VRPawn_SC (lo usa HallStart de la Obra, cosechado: obra_hallstart.dsl, con el cast
  ;; en forma de ramas). Aca el cast va puro, como el CastToBP_HUDArt_SC de Demo2/kit_dsl.py. Si el write se queja, usar el
  ;; cast con ramas (:then ...).
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (Class|BPVRPawnSC|RecenterSeated (Utilities|Casting|CastToBP_VRPawn_SC (Game|GetPlayerPawn 0))))))
