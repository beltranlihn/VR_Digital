(fn SLoRes ()
  ;; FOCUS: segundos en foco, segundos de practica y amebitas reunidas
  (Utilities|IsValid (Variables|Z-Estado|GetLF)
    (:"Is Valid"
      (Variables|Y-Resultados|SetResFocusSec (Class|BPLovingFocusV6SC|GetFocusSec (Variables|Z-Estado|GetLF)))
      (Variables|Y-Resultados|SetResFocusTotal (Class|BPLovingFocusV6SC|GetFocusTotal (Variables|Z-Estado|GetLF)))
      (Variables|Y-Resultados|SetResMerged (Class|BPLovingFocusV6SC|GetMerged (Variables|Z-Estado|GetLF))))))
