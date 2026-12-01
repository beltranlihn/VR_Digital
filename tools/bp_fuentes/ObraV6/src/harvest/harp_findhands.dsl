(fn FindHands ()
  (bind _returnvalue (Game|GetPlayerPawn 0))
  (bind _motionsource (Class|MotionControllerComponent|GetMotionSource (Utilities|Casting|CastToMotionControllerComponent (Utilities|Array|ForEachLoop (Actor|GetComponentsByClass _returnvalue "/Script/HeadMountedDisplay.MotionControllerComponent")))))
  (Utilities|IsValid (Variables|Z-Estado|GetHandR)
    (:"Is Not Valid"
      (Utilities|IsValid _returnvalue
        (:"Is Valid"
          (for _array_element (Actor|GetComponentsByClass _returnvalue "/Script/HeadMountedDisplay.MotionControllerComponent")
            (bind _asmotion_controller_component (Utilities|Casting|CastToMotionControllerComponent _array_element))
            (if (Utilities|Name|Equal(Name) _motionsource "RightGrip")
              (Variables|Z-Estado|SetHandR _asmotion_controller_component)
              (elif (Utilities|Name|Equal(Name) _motionsource "LeftGrip")
                (Variables|Z-Estado|SetHandL _asmotion_controller_component)))))))))
