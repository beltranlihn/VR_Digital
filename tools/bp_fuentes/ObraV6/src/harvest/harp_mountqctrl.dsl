(fn MountQCtrl (Left)
  (bind _handl (Variables|Z-Estado|GetHandL))
  (bind _handr (Variables|Z-Estado|GetHandR))
  (bind _returnvalue (select Left _handl _handr))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (bind _returnvalue_1 (Game|SpawnActorBPQuestCtrlSC "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C" (Transformation|GetWorldTransform _returnvalue) "AlwaysSpawn" "MultiplyWithRoot" 0 0))
      (|SetbLeft Left _returnvalue_1)
      (Class|BPQuestCtrlSC|ApplyHand _returnvalue_1)
      (Class|BPQuestCtrlSC|ApplyTrigger _returnvalue_1)
      (Transformation|AttachActorToComponent _returnvalue_1 _returnvalue "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
      (Transformation|SetActorRelativeTransform _returnvalue_1 (Math|Transform|MakeTransform (select Left (Variables|3-Toque|GetQCtrlLocL) (Variables|3-Toque|GetQCtrlLocR)) (select Left (Variables|3-Toque|GetQCtrlRotL) (Variables|3-Toque|GetQCtrlRotR)) (Math|Vector|MakeVector (Variables|3-Toque|GetQCtrlScale) (Variables|3-Toque|GetQCtrlScale) (Variables|3-Toque|GetQCtrlScale))))
      (if Left
        (Variables|Z-Estado|SetQCtrlL _returnvalue_1)
        (else
          (Variables|Z-Estado|SetQCtrlR _returnvalue_1))))))
