(fn SHaPulse ()
  ;; el pulso haptico de la mano que tomo la luz (SeqRig.Pulse, como Grab de la demo: un instante despues, para que el corte de
  ;; haptica del cuadro del agarre no se lo coma)
  (for r (Actor|GetAllActorsOfClass "/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C")
    (if (== (Class|BPSeqRigSC|GetRightHanded r) (Variables|0-Contrato|GetRightUse))
      (Variables|Z-Estado|SetRig r)))
  (Utilities|IsValid (Variables|Z-Estado|GetRig)
    (:"Is Valid"
      (Class|BPSeqRigSC|Pulse :self (Variables|Z-Estado|GetRig) :bRight (Variables|0-Contrato|GetRightUse)))))
