(fn V6CellReady ()
  ;; la celda quedo en el mundo: Hall -> referencia a su director y StagePrepare del guion del Hall; etapa (fase 3) ->
  ;; PawnTo(v6_start) + StagePrepare(bRight, bAuto); arranque de debug 5 -> solo PawnTo.
  (if (== (Variables|Z-Estado|GetCurIdx) 0)
    (Variables|Z-Estado|SetHall (Actor|GetActorOfClass "/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C"))
    (CallFunction|V6HallPrep)
    (elif (== (Variables|Z-Estado|GetFase) 3)
      (CallFunction|V6PawnTo)
      (Variables|Z-Estado|SetVerb 0)
      (CallFunction|V6StageCall)
      (elif (== (Variables|Z-Estado|GetFase) 0)
        (CallFunction|V6PawnTo)))))
