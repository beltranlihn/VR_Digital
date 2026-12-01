(fn V7EnterReturn ()
  (switch int (Variables|Default|GetStep)
    (:0
      (CallFunction|HallAlmaHide)
      (Variables|Default|SetDoorWT 0.0)
      (Variables|Default|SetDoorET 0.0)
      (Variables|Default|SetTitles false)
      (CallFunction|HallSay :I 19)
      (Variables|Default|SetStepDur (+ (- (Variables|Default|GetStepDur) (Variables|Default|GetVOAir)) (Class|BPPartituraV7SC|GetRegresoTrasVoz (Variables|Default|GetPartituraV7)))))
    (:1
      (Variables|Default|SetReturnDone true)
      (Variables|Default|SetMode 0)
      (Development|PrintString "HALL: HallReturn terminado (bReturnDone)" :bPrintToScreen false))))
