(fn V6CellUnload ()
  ;; descarga la celda actual. La fase 3 espera a que su tag de prueba (CellProbe) desaparezca antes de cargar la otra
  ;; (R09: una celda a la vez). VERIFICAR NODO: el plan dice UnloadLevelInstance y la gotcha de Level Streaming nombra
  ;; "Default|UnloadLevelInstance", pero ninguna fuente que compilo lo usa. Se escribe el metodo de ULevelStreaming
  ;; SetIsRequestingUnloadAndRemoval(true) (descarga y quita el streaming level); si el DSL no lo encuentra, buscar con
  ;; find_node_types "UnloadLevelInstance" y "SetIsRequestingUnloadAndRemoval" y usar el que exista.
  (Variables|Z-Estado|SetUnloadTag (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellProbe) (Variables|Z-Estado|GetCurIdx)))
  (Variables|Z-Estado|SetLoaded false)
  (Variables|Z-Estado|SetCellVis false)
  (Utilities|IsValid (Variables|Z-Estado|GetCurLS)
    (:"Is Valid"
      (LevelStreaming|SetIsRequestingUnloadandRemoval :self (Variables|Z-Estado|GetCurLS) :bInIsRequestingUnloadAndRemoval true)
      (Development|PrintString (Utilities|String|Append "V6: descarga la celda " (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellName) (Variables|Z-Estado|GetCurIdx))) :bPrintToScreen false))))
