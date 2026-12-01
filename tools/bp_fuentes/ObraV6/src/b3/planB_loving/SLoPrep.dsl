;; PLAN B de T23b (si BP_LovingFocus_V6_SC no queda estable): el Loving minimo de b1 con BP_MindDirector_SC Mode 1 sin
;; modificar; el guion le escribe EEGIn = foco calculado aca (cono de mirada hacia la ameba). El propio MindDirector lo mezcla
;; con su quietud (EEGWeight 0,6 de la instancia): sigue cargando solo cuando se mira Y se esta quieto. Se pierden el punto
;; guia y la luz de foco. Reemplaza SLoPrep y SLoMech del guion de b1 (las variables ya estan en spec_b1).
(fn SLoPrep ()
  (Utilities|IsValid (Variables|Z-Estado|GetMD)
    (:"Is Valid"
      (if (== (Class|BPMindDirectorSC|GetPhase (Variables|Z-Estado|GetMD)) 0)
        (Class|BPMindDirectorSC|SetStartDelay :self (Variables|Z-Estado|GetMD) :StartDelay (Variables|A-Autor|GetHoldDelay)))
      (Class|BPMindDirectorSC|SetEEGIn :self (Variables|Z-Estado|GetMD) :EEGIn 0.0))))
