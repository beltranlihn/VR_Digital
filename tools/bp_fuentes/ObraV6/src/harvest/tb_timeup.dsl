(fn TimeUp ()
  (bind _tbtool (Variables|Default|GetTBTool))
  (Utilities|IsValid _tbtool
    (:"Is Valid"
      (if (> (Utilities|Array|Length (Class|BPCTBToolNC|GetStrokeHistory _tbtool)) 0)
        (Variables|Z-Tinta|SetInkUsed (Math|Float|Max(Float) (Variables|Z-Tinta|GetInkUsed) (Variables|10TINTA|GetInkMeters)))
        (Development|PrintString "TB: se acabo el tiempo - se guarda el dibujo y se presenta" false)
        (CallFunction|InkEnd self)
        (else
          (Development|PrintString "TB: se acabo el tiempo sin dibujo - queda lista para cerrar (bStageDone)" false)
          (|SetbStageDone true))))
    (:"Is Not Valid"
      (|SetbStageDone true))))
