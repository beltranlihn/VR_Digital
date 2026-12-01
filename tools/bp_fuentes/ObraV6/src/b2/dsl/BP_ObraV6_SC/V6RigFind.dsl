(fn V6RigFind ()
  ;; el BP_SeqRig_SC de la mano elegida (DemoRig / DemoRigL del persistente, T10) y su laser de resultados
  (for _r (Actor|GetAllActorsOfClass "/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C")
    (if (== (Class|BPSeqRigSC|GetRightHanded _r) (Variables|Z-Estado|GetRight))
      (Variables|Z-Estado|SetRig _r)))
  (Utilities|IsValid (Variables|Z-Estado|GetRig)
    (:"Is Valid"
      (Class|BPSeqRigSC|ResultsBeam (Variables|Z-Estado|GetRig) true)
      (Development|PrintString "V6: laser de resultados" :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - no hay BP_SeqRig_SC de esa mano" :bPrintToScreen false))))
