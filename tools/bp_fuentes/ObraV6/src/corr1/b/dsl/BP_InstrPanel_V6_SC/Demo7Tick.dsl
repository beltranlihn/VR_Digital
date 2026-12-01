;; Sin ciclo propio: DemoStep solo si Demo7Play puso DemoT >= 0 (a los 7,8 s DemoStep deja DemoT en -1).
;; El gatillo late mientras esta encendida la etiqueta 5 (como TutTick de IC).
(fn Demo7Tick ()
  (bind tt (Variables|Default|GetT))
  (if (>= (Variables|Default|GetDemoT) 0.0)
    (CallFunction|DemoStep))
  (if (and (< (Variables|Default|GetDemoT) 0.0) (Utilities|Array|Get(acopy) (Variables|Default|GetOn) 5))
    (Class|BPQuestCtrlSC|SetTrigger :self (Variables|Default|GetPed) :Amount (+ 0.5 (* 0.5 (Math|Trig|Sin(Radians) (* tt 5.0))))))
  (if (Variables|Default|GetClosing)
    (CallFunction|Demo7Out)))
