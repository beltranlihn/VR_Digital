(fn V6UnloadKeep ()
  ;; el final: V6_Surrounding (el dibujo) convive con V6_Hall hasta los creditos; aca se descarga (fase 17).
  (Utilities|IsValid (Variables|Z-Estado|GetKeepLS)
    (:"Is Valid"
      (LevelStreaming|SetIsRequestingUnloadandRemoval :self (Variables|Z-Estado|GetKeepLS) :bInIsRequestingUnloadAndRemoval true)
      (Development|PrintString "V6: descarga V6_Surrounding (fin del dibujo)" :bPrintToScreen false))))
