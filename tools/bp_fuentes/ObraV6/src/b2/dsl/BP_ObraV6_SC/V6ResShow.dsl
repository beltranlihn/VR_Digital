(fn V6ResShow ()
  (Utilities|IsValid (Variables|Z-Estado|GetResults)
    (:"Is Valid"
      (Class|BPResultsV6SC|Show (Variables|Z-Estado|GetResults))
      (Development|PrintString "V6: aparece el panel de resultados" :bPrintToScreen false))))
