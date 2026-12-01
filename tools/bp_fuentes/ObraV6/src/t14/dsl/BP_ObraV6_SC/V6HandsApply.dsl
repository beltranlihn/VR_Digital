(fn V6HandsApply ()
  ;; las manos de Inner Canvas en el pawn (FHands de ic_flow2_dsl.py): malla SKM_ICMano8_R/L, MI_Hand_SC, escala HandScale.
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c (Variables|A-Autor|GetHandMeshR))
          (Rendering|Material|SetMaterial _c 0 (Variables|A-Autor|GetHandMat))
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector (Variables|A-Autor|GetHandScale) (Variables|A-Autor|GetHandScale) (Variables|A-Autor|GetHandScale))))
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c (Variables|A-Autor|GetHandMeshL))
          (Rendering|Material|SetMaterial _c 0 (Variables|A-Autor|GetHandMat))
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector (Variables|A-Autor|GetHandScale) (Variables|A-Autor|GetHandScale) (Variables|A-Autor|GetHandScale))))))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - sin pawn al arrancar: manos sin cambiar" :bPrintToScreen false))))
