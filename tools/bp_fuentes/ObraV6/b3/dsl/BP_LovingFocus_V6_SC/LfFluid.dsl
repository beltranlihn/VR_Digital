;; (FOCO) el fluido: velocidad de las manos (como MdStep) y su EEG = el foco (se aclara y se aquieta con foco)
(fn LfFluid ()
  (Utilities|IsValid (Variables|C-Mundo|GetFluid)
    (:"Is Valid"
      (Variables|Z-Estado|SetHandV (Math|Float|Max(Float) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVL (Variables|C-Mundo|GetFluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVR (Variables|C-Mundo|GetFluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
      (Class|BPFluidMediumSC|SetEEG :self (Variables|C-Mundo|GetFluid) :EEG (Variables|Z-Foco|GetFocus)))))
