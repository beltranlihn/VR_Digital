(fn V6HandsTick (Dt)
  ;; el indice de cada mano sigue al gatillo (IA_Shoot_*): PoseAlphaIndexCurl con FInterpTo HandCurlRate (ic_flow2_dsl.py).
  ;; VERIFICAR: EnhancedActionValues necesita input habilitado en este actor (V6Boot hace EnableInput) y el IMC de IA_Shoot.
  (bind _shr (select (Input|EnhancedActionValues|IA_Shoot_Right) 1.0 0.0))
  (bind _shl (select (Input|EnhancedActionValues|IA_Shoot_Left) 1.0 0.0))
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _hc (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _hc) "Hand")
          (Class|ABPMannequinsXR|SetPoseAlphaIndexCurl :self (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _hc)) :PoseAlphaIndexCurl (Math|Interpolation|FInterpTo (Class|ABPMannequinsXR|GetPoseAlphaIndexCurl (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _hc))) (select (Utilities|String|Contains (Utilities|GetObjectName _hc) "HandRight") _shr _shl) Dt (Variables|A-Autor|GetHandCurlRate))))))))
