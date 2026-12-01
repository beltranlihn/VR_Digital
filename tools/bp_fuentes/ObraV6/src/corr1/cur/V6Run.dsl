(fn V6Run (Dt)
  (Variables|Z-Estado|SetDtS (* (Math|Float|Min(Float) Dt 0.05) (Variables|B-Debug|GetSpeed)))
  (Variables|Z-Estado|SetT (+ (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetDtS)))
  (Variables|Z-Estado|SetPT (+ (Variables|Z-Estado|GetPT) (Variables|Z-Estado|GetDtS)))
  (CallFunction|V6PrewarmTick)
  (CallFunction|V6CellTick)
  (CallFunction|V6VeilTick)
  (CallFunction|V6TitleTick)
  (CallFunction|V6AlmaTalkCalc)
  (CallFunction|V6AlmaTick (Variables|Z-Estado|GetDtS))
  (CallFunction|V6AlmaTint)
  (CallFunction|V6DustTick (Variables|Z-Estado|GetDtS))
  (CallFunction|V6HandsTick (Math|Float|Min(Float) Dt 0.05))
  (CallFunction|V6Follow)
  (if (and (|GetbFollower) (and (|GetbRemOk) (not (|GetbRemLost))))
    (CallFunction|V6FollowJump))
  (if (or (not (|GetbFollower)) (and (|GetbRemOk) (not (|GetbRemLost))))
    (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetFase)
      (:0
        (CallFunction|V6F00))
      (:1
        (CallFunction|V6F01))
      (:2
        (CallFunction|V6F02))
      (:3
        (CallFunction|V6F03))
      (:4
        (CallFunction|V6F04))
      (:5
        (CallFunction|V6F05))
      (:6
        (CallFunction|V6F06))
      (:7
        (CallFunction|V6F07))
      (:8
        (CallFunction|V6F08))
      (:9
        (CallFunction|V6F09))
      (:10
        (CallFunction|V6F10))
      (:11
        (CallFunction|V6F11))
      (:12
        (CallFunction|V6F12))
      (:13
        (CallFunction|V6F13))
      (:14
        (CallFunction|V6F14))
      (:15
        (CallFunction|V6F15))
      (:16
        (CallFunction|V6F16))
      (:17
        (CallFunction|V6F17))
      (:18
        (CallFunction|V6F18)))))
