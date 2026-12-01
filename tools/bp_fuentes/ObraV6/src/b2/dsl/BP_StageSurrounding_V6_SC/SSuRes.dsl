(fn SSuRes ()
  ;; el dibujo: tinta usada y trazos (ResDraw de la demo)
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Variables|Y-Resultados|SetResInk (Class|BPTBDirectorNC|GetInkUsed (Variables|Z-Estado|GetTB)))
      (Variables|Y-Resultados|SetResStrokes (Utilities|Array|Length (Class|BPCTBToolNC|GetStrokeHistory (Class|BPTBDirectorNC|GetTBTool (Variables|Z-Estado|GetTB))))))))
