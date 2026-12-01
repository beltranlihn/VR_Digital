(fn SAtLoadPC1 ()
  (Utilities|IsValid (Variables|A-Autor|GetPartitura)
    (:"Is Valid"
      (Variables|C-Partitura|SetAttrHangSaleA (Class|BPPartituraV6SC|GetAttrHangSaleA (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetAttrHangSaleTope (Class|BPPartituraV6SC|GetAttrHangSaleTope (Variables|A-Autor|GetPartitura)))
      (Variables|C-Partitura|SetAttrCodaCola (Class|BPPartituraV6SC|GetAttrCodaCola (Variables|A-Autor|GetPartitura))))))
