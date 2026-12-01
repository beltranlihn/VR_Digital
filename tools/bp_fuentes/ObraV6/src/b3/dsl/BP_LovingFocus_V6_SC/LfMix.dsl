;; Apagada = lerp(original, SleepTint, SleepMix) x SleepDim; con luz L vuelve al original (L > 1 lo pasa: latido) y con la
;; carga se entibia hacia WarmCol (WarmMix x min(L, 1)). Conserva el alfa.
(fn LfMix (C L)
  (bind (r g b a) (Utilities|Struct|BreakLinearColor C))
  (bind lit (Math|Color|Lerp(LinearColor) (* (Math|Color|Lerp(LinearColor) C (Variables|7-Carga|GetSleepTint) (Variables|7-Carga|GetSleepMix)) (Variables|7-Carga|GetSleepDim)) C L))
  (return (Math|Color|NewOpacity(LinearColor) (Math|Color|Lerp(LinearColor) lit (* (Variables|7-Carga|GetWarmCol) (+ 0.4 (* 0.6 L))) (* (Variables|7-Carga|GetWarmMix) (Math|Float|Min(Float) L 1.0))) a)))
