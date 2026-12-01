;; Las manos de Inner Canvas (SKM_ICMano8, PolyOne "Free Pack - VR Hands", CC-BY 4.0: credito en el cartel) en vez de las de VR
;; Template: malla en los componentes HandRight/HandLeft del pawn, MI_Hand_SC (blanca translucida de la Obra) y escala 0,9. Copia
;; de BP_ICFlow_IC.FHands (2026-11-20, pedido de Beltran). El pawn de la Obra no se toca: se cambia en juego, al empezar la etapa.
(fn LfHands ()
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c "/Game/InnerCanvas/Hands/SKM_ICMano8_R.SKM_ICMano8_R")
          (Rendering|Material|SetMaterial _c 0 "/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC")
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector 0.9 0.9 0.9)))
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c "/Game/InnerCanvas/Hands/SKM_ICMano8_L.SKM_ICMano8_L")
          (Rendering|Material|SetMaterial _c 0 "/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC")
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector 0.9 0.9 0.9)))))))
