(fn ChargeSnd (K)
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Obra/Blueprints/BP_ChargeFx_SC.BP_ChargeFx_SC_C"))
  (bind _outactors (Actor|GetAllActorsWithTag "ObraChargeTarget"))
  (if (== K 4)
    (Class|BPTBDirectorNC|SetChargeSound 0 _returnvalue)
    (Audio|PlaySoundAtLocation "/SC_Base/Audio/ChargeFinal.ChargeFinal" (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _outactors)))
    (else
      (Class|BPTBDirectorNC|SetChargeSound "/SC_Base/Audio/Charge1.Charge1" _returnvalue))))
