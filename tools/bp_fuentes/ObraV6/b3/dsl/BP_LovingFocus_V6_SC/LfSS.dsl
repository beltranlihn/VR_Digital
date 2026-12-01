;; smoothstep(A, B, X).
(fn LfSS (A B X)
  (bind t (Math|Float|Clamp(Float) (/ (- X A) (select (== B A) 0.001 (- B A)))))
  (return (* (* t t) (- 3.0 (* 2.0 t)))))
