(fn Build (Step)
  ;; PLAN T27: arma una ventana por cuadro, oculto, durante el viaje. 0 RTs · 1 BREATH · 2 HEART · 3 FOCUS · 4 MELODY ·
  ;; 5-11 las franjas (6 frases + la pista) · 12 listo (bBuilt). El director llama Build(BuildStep) y suma 1 hasta GetBuilt.
  (if (and (>= Step 5) (< Step 12))
    (CallFunction|RVDrawStrip :I (- Step 5)))
  (if (>= Step 12)
    (Variables|Z-Estado|SetBuilt true)
    (Development|PrintString "RESULTADOS V6: panel armado" :bPrintToScreen false))
  (switch Utilities|FlowControl|Switch|SwitchonInt Step
    (:0
      (CallFunction|RVEnsure))
    (:1
      (CallFunction|RVDrawBreath))
    (:2
      (CallFunction|RVDrawHeart))
    (:3
      (CallFunction|RVDrawFocus))
    (:4
      (CallFunction|RVDrawMelody))))
