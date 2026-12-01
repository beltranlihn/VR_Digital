(fn V6CellUnload ()
  (Variables|Z-Estado|SetUnloadTag (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellProbe) (Variables|Z-Estado|GetCurIdx)))
  (|SetbLoaded false)
  (|SetbCellVis false)
  (Utilities|IsValid (Variables|Z-Estado|GetCurLS)
    (:"Is Valid"
      (LevelStreaming|SetIsRequestingUnloadAndRemoval (Variables|Z-Estado|GetCurLS) true)
      (Development|PrintString (Utilities|String|Append "V6: descarga la celda " (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellName) (Variables|Z-Estado|GetCurIdx))) false))))
