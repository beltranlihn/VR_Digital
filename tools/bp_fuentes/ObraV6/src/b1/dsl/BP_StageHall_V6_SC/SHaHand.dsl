(fn SHaHand ()
  ;; la mano elegida: el mando de esa mano pasa a ser el sensor (UserTool.ShowMando + ToSensor, como Grab de la demo) y se
  ;; oculta el sensor del Hall que quedo en la mano (tag hall_sensor, como HandsTick de la Obra). T20b agrega SeqRig.Pulse
  ;; 0,12 s despues y SFX_V6_HandChosen.
  (Variables|0-Contrato|SetRightUse (Class|BPHallDirectorSC|GetRightHanded (Variables|Z-Estado|GetHD)))
  (for _a (Actor|GetAllActorswithTag (Variables|A-Autor|GetSensorTag))
    (Rendering|SetActorHiddenInGame _a true))
  (Utilities|IsValid (Variables|Z-Estado|GetTool)
    (:"Is Valid"
      (Class|BPUserToolSC|ShowMando :self (Variables|Z-Estado|GetTool) :Right (Variables|0-Contrato|GetRightUse))
      (Class|BPUserToolSC|ToSensor :self (Variables|Z-Estado|GetTool) :Color (Variables|A-Autor|GetSensorColor))
      (Development|PrintString "V6 StageHall: mano elegida: el mando es el sensor" :bPrintToScreen false))))
