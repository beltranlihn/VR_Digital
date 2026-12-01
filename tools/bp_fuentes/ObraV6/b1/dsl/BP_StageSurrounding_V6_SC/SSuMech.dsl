(fn SSuMech ()
  ;; VERIFICAR: bIntroPending (lo pone StageIntro, cosecha tb_stageintro.dsl) y bReady del director del dibujo. Si GetIntroPending
  ;; no existe, quedarse con GetReady solo.
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (if (and (Variables|Z-Estado|GetWaitTB) (and (Class|BPTBDirectorNC|GetReady (Variables|Z-Estado|GetTB)) (not (Class|BPTBDirectorNC|GetIntroPending (Variables|Z-Estado|GetTB)))))
        (CallFunction|SSuStart))
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPTBDirectorNC|GetStageDone (Variables|Z-Estado|GetTB)))
        (Variables|0-Contrato|SetStageDone true)))))
