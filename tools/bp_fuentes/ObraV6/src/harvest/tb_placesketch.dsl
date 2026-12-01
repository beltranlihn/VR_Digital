(fn PlaceSketch (Xf Size)
  (bind _self self)
  (bind _tbtool (Variables|Default|GetTBTool))
  (bind _sketchtarget (Variables|03SKETCH|GetSketchTarget _tbtool))
  (CallFunction|PlaceSketchBounds _self)
  (Utilities|IsValid _sketchtarget
    (:"Is Valid"
      (CallFunction|PlaceSketchWith _self Xf Size (Transformation|GetActorTransform _sketchtarget)))
    (:"Is Not Valid"
      (CallFunction|PlaceSketchWith _self Xf Size (Math|Transform|MakeTransform (Math|Vector|MakeVector 0.0) (Math|Rotator|MakeRotator 0.0) (Math|Vector|MakeVector 1.0 1.0 1.0))))))
