(fn V6HideCell ()
  ;; el oceano "se esconde debajo de la oscuridad": oculta y apaga el tick de todo lo que NO estaba en el censo del arranque
  ;; (Known = el persistente), salvo el director del dibujo, sus trazos y su mesa (el dibujo vuelve en resultados) y el pawn.
  ;; VERIFICAR NODO: Utilities|Array|ContainsItem (no aparece en las fuentes que compilaron; si no existe: Array|Find >= 0).
  (bind _tb (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
  (for _a (Actor|GetAllActorsOfClass "/Script/Engine.Actor")
    (bind _nm (Utilities|GetObjectName _a))
    (if (and (not (Utilities|Array|ContainsItem (Variables|Z-Estado|GetKnown) _a)) (and (!= _a _tb) (and (!= _a (Game|GetPlayerPawn 0)) (and (not (Utilities|String|Contains _nm "TBStroke")) (and (not (Utilities|String|Contains _nm "DrawTable")) (not (Utilities|String|Contains _nm "SeqRig")))))))
      (Rendering|SetActorHiddenInGame _a true)
      (Actor|Tick|SetActorTickEnabled :self _a :bEnabled false)))
  (Development|PrintString "V6: se oculta el entorno de V6_Surrounding (queda el dibujo)" :bPrintToScreen false))
