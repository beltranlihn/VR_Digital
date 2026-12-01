(fn V6HandsTick (Dt)
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _array_element (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _array_element) "Hand")
          (bind _asabp_mannequins_xr (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _array_element)))
          (bind _asabp_mannequins_xr_1 (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _array_element)))
          (Class|ABPMannequinsXR|SetPoseAlphaIndexCurl (Math|Interpolation|FInterpTo (Class|ABPMannequinsXR|GetPoseAlphaIndexCurl _asabp_mannequins_xr_1) (select (Utilities|String|Contains (Utilities|GetObjectName _array_element) "HandRight") (select (Input|EnhancedActionValues|GetIA_Shoot_Right) 1.0 0.0) (select (Input|EnhancedActionValues|GetIA_Shoot_Left) 1.0 0.0)) Dt (Variables|A-Autor|GetHandCurlRate)) _asabp_mannequins_xr))))))
