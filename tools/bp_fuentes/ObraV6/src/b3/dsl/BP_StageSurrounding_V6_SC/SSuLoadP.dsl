(fn SSuLoadP ()
  (Utilities|IsValid (Variables|A-Autor|GetPartitura)
    (:"Is Valid"
      (Variables|C-Partitura|SetSurrTut (Class|BPPartituraV6SC|GetSurrTut (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetSurrAyudaA (Class|BPPartituraV6SC|GetSurrAyudaA (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetSurrPoema1A (Class|BPPartituraV6SC|GetSurrPoema1A (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetSurrPoema2A (Class|BPPartituraV6SC|GetSurrPoema2A (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetSurrAvisoAntes (Class|BPPartituraV6SC|GetSurrAvisoAntes (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetEtapaTope (Class|BPPartituraV6SC|GetEtapaTope (Variables|A-Autor|GetPartitura))))))
