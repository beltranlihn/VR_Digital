(fn V6HideCell ()
  (bind _returnvalue (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
  (bind _outactors (Actor|GetAllActorsOfClass "/Script/Engine.Actor"))
  (for _array_element _outactors
    (if (and (not (Utilities|Array|ContainsItem (Variables|Z-Estado|GetKnown) _array_element)) (and (Utilities|NotEqual(Object) _array_element _returnvalue) (and (Utilities|NotEqual(Object) _array_element (Game|GetPlayerPawn 0)) (and (not (Utilities|String|Contains (Utilities|GetObjectName _array_element) "TBStroke")) (and (not (Utilities|String|Contains (Utilities|GetObjectName _array_element) "DrawTable")) (not (Utilities|String|Contains (Utilities|GetObjectName _array_element) "SeqRig")))))))
      (Rendering|SetActorHiddenInGame _array_element true)
      (Actor|Tick|SetActorTickEnabled _array_element)))
  (Development|PrintString "V6: se oculta el entorno de V6_Surrounding (queda el dibujo)" false))
