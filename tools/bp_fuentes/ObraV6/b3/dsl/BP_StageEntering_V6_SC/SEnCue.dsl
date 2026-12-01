;; BreathCue de la demo (flow_dsl.py) con las voces V6: en los dos ultimos ciclos cambia los tiempos del pacer (ciclo largo
;; FinIn/FinHold/FinEx/FinEmpty; suspiro SighIn/SighEx); cada cambio de fase dice su voz (SEnCueSay); al terminar, V6_16i.
(fn SEnCue ()
  (Utilities|IsValid (Variables|Z-Estado|GetPacer)
    (:"Is Valid"
      (if (Class|BPPacerSC|GetRunning (Variables|Z-Estado|GetPacer))
        (bind ci (Class|BPPacerSC|GetCycleIndex (Variables|Z-Estado|GetPacer)))
        (bind n (Class|BPPacerSC|GetCycles (Variables|Z-Estado|GetPacer)))
        (if (and (== ci (- n 2)) (not (Variables|Z-Estado|GetSetF1)))
          (Variables|Z-Estado|SetSetF1 true)
          (Class|BPPacerSC|PacerSetTimes :self (Variables|Z-Estado|GetPacer) :In (Variables|A-Autor|GetFinIn) :H1 (Variables|A-Autor|GetFinHold) :Ex (Variables|A-Autor|GetFinEx) :H2 (Variables|A-Autor|GetFinEmpty)))
        (if (and (== ci (- n 1)) (not (Variables|Z-Estado|GetSetF2)))
          (Variables|Z-Estado|SetSetF2 true)
          (Class|BPPacerSC|PacerSetTimes :self (Variables|Z-Estado|GetPacer) :In (Variables|A-Autor|GetSighIn) :H1 0.0 :Ex (Variables|A-Autor|GetSighEx) :H2 0.0))
        (if (!= (Class|BPPacerSC|GetCurPhase (Variables|Z-Estado|GetPacer)) (Variables|Z-Estado|GetLastPh))
          (Variables|Z-Estado|SetLastPh (Class|BPPacerSC|GetCurPhase (Variables|Z-Estado|GetPacer)))
          (CallFunction|SEnCueSay))
        (else
          (if (and (Variables|Z-Estado|GetSetF2) (not (Variables|Z-Estado|GetSaidNat)))
            (Variables|Z-Estado|SetSaidNat true)
            (CallFunction|SEnSay :Clip (Variables|A-Autor|GetVo16i))))))))
