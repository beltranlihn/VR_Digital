(fn MdTravel (On)
  (Utilities|IsValid (Variables|C-Mundo|GetFluid)
    (:"Is Valid"
      (Class|BPFluidMediumSC|SetTravel :self (Variables|C-Mundo|GetFluid) :bTravel On))))