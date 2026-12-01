(fn V6ResBuildTick ()
  ;; un paso de Build por cuadro, oculto, durante el viaje (y el regreso, por el arranque de debug 6). bResBuilt <- GetBuilt
  ;; (sin panel: true, para no trabar el viaje).
  (Utilities|IsValid (Variables|Z-Estado|GetResults)
    (:"Is Valid"
      (if (not (Class|BPResultsV6SC|GetBuilt (Variables|Z-Estado|GetResults)))
        (Class|BPResultsV6SC|Build :self (Variables|Z-Estado|GetResults) :Step (Variables|Z-Estado|GetBuildStep))
        (Variables|Z-Estado|SetBuildStep (+ (Variables|Z-Estado|GetBuildStep) 1)))
      (Variables|Z-Estado|SetResBuilt (Class|BPResultsV6SC|GetBuilt (Variables|Z-Estado|GetResults))))
    (:"Is Not Valid"
      (Variables|Z-Estado|SetResBuilt true))))
