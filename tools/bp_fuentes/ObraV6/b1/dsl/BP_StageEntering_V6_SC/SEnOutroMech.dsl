(fn SEnOutroMech ()
  ;; la etapa cierra su metaball; el sensor deja la mano (Release, como la demo)
  ;; (dos IsValid seguidos no se pueden: el segundo va en las dos ramas del primero)
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Class|BPBreathStageSC|StageOutro (Variables|Z-Estado|GetBS))
      (Utilities|IsValid (Variables|Z-Estado|GetTool)
          (:"Is Valid"
            (Class|BPUserToolSC|Release (Variables|Z-Estado|GetTool)))))
    (:"Is Not Valid"
      (Utilities|IsValid (Variables|Z-Estado|GetTool)
          (:"Is Valid"
            (Class|BPUserToolSC|Release (Variables|Z-Estado|GetTool)))))))
