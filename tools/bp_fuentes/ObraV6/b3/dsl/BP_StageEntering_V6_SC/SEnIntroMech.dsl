(fn SEnIntroMech ()
  ;; el sensor en la mano y el rig activo (BreathTick de la demo, fase 2)
  (Utilities|IsValid (Variables|Z-Estado|GetBRig)
    (:"Is Valid"
      (Class|BPBreathRigSC|SetRigActive :self (Variables|Z-Estado|GetBRig) :bOn true)
      (Utilities|IsValid (Variables|Z-Estado|GetTool)
          (:"Is Valid"
            (Class|BPUserToolSC|ShowMando :self (Variables|Z-Estado|GetTool) :Right (Variables|0-Contrato|GetRightUse))
            (Class|BPUserToolSC|ToSensor :self (Variables|Z-Estado|GetTool) :Color (Variables|A-Autor|GetSensorColor)))))))
