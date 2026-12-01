;; Vacia: se va (MState 2, se encoge en 0,8 s) y, si hay palabras, la ameba recibe la siguiente (bWords).
(fn LfDone (I)
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetMState) I 2)
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetMEndAt) I (Variables|Z-Estado|GetClock))
  (if (and (and (Variables|A-Palabras|GetWords) (not (== (Variables|1-Modo|GetMode) 0))) (> (Utilities|Array|Length (Variables|A-Palabras|GetWordMats)) 0))
    (Variables|Z-Estado|SetWordI (select (>= (+ (Variables|Z-Estado|GetWordI) 1) (Utilities|Array|Length (Variables|A-Palabras|GetWordMats))) 0 (+ (Variables|Z-Estado|GetWordI) 1)))
    (Variables|Z-Estado|SetWordAt (Variables|Z-Estado|GetClock))
    (Rendering|Material|SetMaterial (Variables|Z-Estado|GetWordComp) 0 (Utilities|Array|Get(acopy) (Variables|A-Palabras|GetWordMats) (Variables|Z-Estado|GetWordI)))))
