;; = TutDemo de IC: las etiquetas se van y arranca el reloj de DemoStep. UNA vez por panel (bDemo7Done); si quedara un trazo de
;; antes, se destruye (Kill trae su IsValid).
(fn Demo7Play ()
  (if (and (== (Variables|Default|GetDemoId) 7) (not (Variables|Default|GetDemo7Done)))
    (Variables|Default|SetDemo7Done true)
    (CallFunction|Kill :A (Variables|Default|GetStroke))
    (for i (range 6)
      (Utilities|Array|SetArrayElem (Variables|Default|GetOn) i false))
    (Variables|Default|SetDemoT (Variables|Default|GetT))
    (Variables|Default|SetDemoPrev -0.001)
    (Development|PrintString "PANEL6 demo7: demostracion (una vez)" :bPrintToScreen false)))
