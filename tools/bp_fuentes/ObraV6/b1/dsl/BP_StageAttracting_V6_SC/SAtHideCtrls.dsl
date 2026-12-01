(fn SAtHideCtrls ()
  ;; los BP_QuestCtrl_SC que el hang monto en los grips quedan colgados del pawn (spawneados: sobreviven a la celda).
  ;; Provisorio hasta Release (T24b): se OCULTAN (no se destruyen) los que cuelgan del pawn.
  ;; VERIFICAR NODO: Actor|GetAttachParentActor no aparece en las fuentes que compilaron (GetAttachParent si, para
  ;; componentes). Si no existe, comparar (Transformation|GetAttachParent (raiz del mando)) con los grips del pawn, o esperar
  ;; a Release.
  (for _q (Actor|GetAllActorsOfClass "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C")
    (if (== (Actor|GetAttachParentActor _q) (Game|GetPlayerPawn 0))
      (Rendering|SetActorHiddenInGame _q true)))
  (Development|PrintString "V6 StageAttracting: se ocultan los mandos del hang" :bPrintToScreen false))
