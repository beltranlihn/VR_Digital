(fn SEnIntroMech ()
  ;; el mando de la mano elegida es el sensor (ya lo es desde el Hall: idempotente)
  (Utilities|IsValid (Variables|Z-Estado|GetTool)
    (:"Is Valid"
      (Class|BPUserToolSC|ShowMando :self (Variables|Z-Estado|GetTool) :Right (Variables|0-Contrato|GetRightUse))
      (Class|BPUserToolSC|ToSensor :self (Variables|Z-Estado|GetTool) :Color (Variables|A-Autor|GetSensorColor)))))
