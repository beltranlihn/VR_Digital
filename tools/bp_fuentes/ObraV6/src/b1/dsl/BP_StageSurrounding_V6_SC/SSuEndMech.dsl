(fn SSuEndMech ()
  ;; TimeUp: guarda y presenta (sin dibujo, bStageDone directo). Si el pedido llega antes de arrancar, arranca primero.
  (if (Variables|Z-Estado|GetWaitTB)
    (CallFunction|SSuStart))
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPTBDirectorNC|StageRequestEnd (Variables|Z-Estado|GetTB)))))
