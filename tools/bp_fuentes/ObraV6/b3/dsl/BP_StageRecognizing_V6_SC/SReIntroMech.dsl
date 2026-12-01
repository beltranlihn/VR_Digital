(fn SReIntroMech ()
  ;; (T22b) GUION §6 R2-R3: el sensor rojizo y el latido YA corre en la instruccion (como en BDW: StageBegin + esfera abajo)
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|StageBegin (Variables|Z-Estado|GetHM))
      (Class|BPHeartManagerSC|ScapeGo :self (Variables|Z-Estado|GetHM) :D 0.0)
      (Utilities|IsValid (Variables|Z-Estado|GetTool)
          (:"Is Valid"
            (Class|BPUserToolSC|ShowMando :self (Variables|Z-Estado|GetTool) :Right (Variables|0-Contrato|GetRightUse))
            (Class|BPUserToolSC|ToSensor :self (Variables|Z-Estado|GetTool) :Color (Variables|A-Autor|GetSensorColor)))))))
