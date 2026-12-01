(fn ShareExit ()
  (bind _outactors (Actor|GetAllActorsOfClass "/SC_Draw/Blueprints/BP_TBStroke.BP_TBStroke_C"))
  (for _array_element _outactors
    (Rendering|SetActorHiddenInGame _array_element true))
  (Variables|Interno|SetHallCalled false)
  (CallFunction|ObraVO2D "/Game/SoulCharger/Hall/Audio/VO_35a.VO_35a")
  (Development|PrintString "OBRA: salida del Hall" false)
  (Variables|Interno|SetPhase 13)
  (Variables|Interno|SetPT 0.0))
