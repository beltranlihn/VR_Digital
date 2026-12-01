(fn MountPalette ()
  (bind _leftgrip (Variables|Default|GetLeftGrip))
  (bind _sm_lhand (|GetSM_LHand))
  (Utilities|IsValid _leftgrip
    (:"Is Valid"
      (bind _returnvalue (Game|SpawnActorBPTBPalette "/SC_Draw/Blueprints/BP_TBPalette.BP_TBPalette_C" (Math|Transform|MakeTransform (Math|Vector|Vector_Zero)) "AlwaysSpawn" "MultiplyWithRoot" 0 0))
      (bind _asbp_tbpalette (Utilities|Casting|CastToBP_TBPalette _returnvalue))
      (Variables|Default|SetPalette _asbp_tbpalette)
      (Transformation|AttachActorToComponent _asbp_tbpalette _leftgrip "None" "SnapToTarget" "SnapToTarget" "KeepWorld")
      (Class|BPCTBToolNC|Setup _asbp_tbpalette (Variables|Default|GetTBTool) (|GetSM_Tip))
      (Transformation|AttachComponentToComponent _sm_lhand _leftgrip)
      (Rendering|SetVisibility _sm_lhand true))))