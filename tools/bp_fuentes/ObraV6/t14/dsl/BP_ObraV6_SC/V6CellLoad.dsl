(fn V6CellLoad ()
  ;; carga la celda NextIdx (0 Hall, 1-5 las etapas) con LoadLevelInstance (gotcha de Level Streaming: no hace falta
  ;; registrarla). Nombre unico por carga (V6Cell<n>): el Hall se carga dos veces. Aplica el RenderPct de la celda.
  ;; VERIFICAR NODO: LevelStreaming|LoadLevelInstance(byName) aparece en el grafo de BP_StageTour (dump en
  ;; Saved/ClaudeScripts/obra/spawn/bp_stagetour_sc.dsl.txt) con 4 posicionales (LevelName, Location, Rotation, nombre).
  ;; Se escribe igual; si el write pide otras claves, mirar get_node_type_pins. La salida es el LevelStreamingDynamic.
  (Variables|Z-Estado|SetLoadN (+ (Variables|Z-Estado|GetLoadN) 1))
  (Variables|Z-Estado|SetCurIdx (Variables|Z-Estado|GetNextIdx))
  (Variables|Z-Estado|SetLoaded true)
  (Variables|Z-Estado|SetCellVis false)
  (bind (_lok _lls) (LevelStreaming|LoadLevelInstance(byName) (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellPath) (Variables|Z-Estado|GetCurIdx)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0) (Math|Rotator|MakeRotator 0.0 0.0 0.0) (Utilities|String|Append "V6Cell" (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetLoadN))))) (Variables|Z-Estado|SetCurLS _lls)
  (Variables|Z-Estado|SetPctIdx (select (>= (Variables|Z-Estado|GetFase) 10) 6 (Variables|Z-Estado|GetCurIdx)))
  (CallFunction|V6RenderPct)
  (Development|PrintString (Utilities|String|Append "V6: pide la celda " (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellName) (Variables|Z-Estado|GetCurIdx))) :bPrintToScreen false))
