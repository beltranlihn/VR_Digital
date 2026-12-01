(fn SEnLoadP ()
  (Utilities|IsValid (Variables|A-Autor|GetPartitura)
    (:"Is Valid"
      (Variables|C-Partitura|SetEnteringExplora (Class|BPPartituraV6SC|GetEnteringExplora (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetEnteringCiclos (Class|BPPartituraV6SC|GetEnteringCiclos (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetEnteringCuentaAntes (Class|BPPartituraV6SC|GetEnteringCuentaAntes (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetInstrAyudaA (Class|BPPartituraV6SC|GetInstrAyudaA (Variables|A-Autor|GetPartitura))))))
