(fn SReLoadP ()
  (Utilities|IsValid (Variables|A-Autor|GetPartitura)
    (:"Is Valid"
      (Variables|C-Partitura|SetRecogPoema1A (Class|BPPartituraV6SC|GetRecogPoema1A (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetRecogPoema2Min (Class|BPPartituraV6SC|GetRecogPoema2Min (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetInstrAyudaA (Class|BPPartituraV6SC|GetInstrAyudaA (Variables|A-Autor|GetPartitura))))))
