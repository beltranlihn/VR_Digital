;; BP_AlmaLabPanel_SC (2026-11-21) - los 5 botones del laboratorio. NO es un sistema nuevo: es el Pick del menu BDW
;; (tools/bp_fuentes/Demo2/flow_dsl.py, PickGo/FinPick) con 5 BP_ShareButton_SC y el laser de BP_SeqRig_SC en modo resultados.
;; Btns[i] -> Alma: 0 Speak · 1 StopVoice · 2 Appear · 3 Disappear · 4 MoveNext. bDemo: aprieta solo (DemoTimes/DemoActs), para PIE.

;;@ EventGraph
(event EventTick (DeltaSeconds)
  (CallFunction|PanelTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))

;;@ PanelTick
(fn PanelTick (Dt)
  (if (and (not (G Started)) (> (Utilities|Time|GetGameTimeinSeconds) (G StartDelay)))
    (S Started true)
    (CallFunction|PanelStart))
  (if (G Started)
    (CallFunction|PanelHover)
    (CallFunction|PanelClick))
  (if (G Demo)
    (S DemoT (+ (G DemoT) Dt))
    (CallFunction|PanelDemo)
    (CallFunction|PanelShots)))

;;@ PanelStart
;; Los botones se ubican respecto de la CABEZA anclada (el origen de Alma, fijado a 0,6 s), como FinShow de la demo:
;; BtnFwd adelante, BtnDown abajo, separados BtnStep, centrados. Asi no tapan a Alma con cualquier altura de asiento.
(fn PanelStart ()
  (Class|BPSeqRigSC|ResultsBeam (G Rig) true)
  (S LastPressN (Class|BPSeqRigSC|GetResPressN (G Rig)))
  (for i (range (Utilities|Array|Length (G Btns)))
    (Transformation|SetActorLocation (AR Btns i) (+ (Transformation|GetActorLocation (G Alma)) (Math|Vector|MakeVector (G BtnFwd) (* (G BtnStep) (- (Math|Conversions|ToFloat(Integer) i) (* 0.5 (Math|Conversions|ToFloat(Integer) (- (Utilities|Array|Length (G Btns)) 1))))) (neg (G BtnDown)))))
    (Class|BPShareButtonSC|Appear (AR Btns i))))

;;@ PanelHover
(fn PanelHover ()
  (S HoverIdx -1)
  (for i (range (Utilities|Array|Length (G Btns)))
    (S TmpHov (and (== (Class|BPSeqRigSC|GetBeamHitActor (G Rig)) (AR Btns i)) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz (AR Btns i))) 0.999)))
    (Class|BPShareButtonSC|SetHover (AR Btns i) (G TmpHov))
    (if (G TmpHov)
      (S HoverIdx i))))

;;@ PanelClick
(fn PanelClick ()
  (if (!= (Class|BPSeqRigSC|GetResPressN (G Rig)) (G LastPressN))
    (S LastPressN (Class|BPSeqRigSC|GetResPressN (G Rig)))
    (if (>= (G HoverIdx) 0)
      (Class|BPShareButtonSC|Press (AR Btns (G HoverIdx)))
      (Class|BPSeqRigSC|Pulse :self (G Rig) :bRight (Class|BPSeqRigSC|GetRightHanded (G Rig)))
      (S ActIdx (G HoverIdx))
      (CallFunction|PanelDo))))

;;@ PanelDo
(fn PanelDo ()
  (Development|PrintString (Utilities|String|Append "ALMALAB: boton " (Utilities|String|ToString(Integer) (G ActIdx))) :bPrintToScreen false)
  (if (== (G ActIdx) 0)
    (Class|BPAlmaLabSC|Speak (G Alma)))
  (if (== (G ActIdx) 1)
    (Class|BPAlmaLabSC|StopVoice (G Alma)))
  (if (== (G ActIdx) 2)
    (Class|BPAlmaLabSC|Appear (G Alma)))
  (if (== (G ActIdx) 3)
    (Class|BPAlmaLabSC|Disappear (G Alma)))
  (if (== (G ActIdx) 4)
    (Class|BPAlmaLabSC|MoveNext (G Alma))))

;;@ PanelDemo
(fn PanelDemo ()
  (if (< (G DemoStep) (Utilities|Array|Length (G DemoTimes)))
    (if (>= (G DemoT) (AR DemoTimes (G DemoStep)))
      (S ActIdx (AR DemoActs (G DemoStep)))
      (S DemoStep (+ (G DemoStep) 1))
      (CallFunction|PanelDo))))

;;@ PanelShots
;; Solo prueba (bDemo): una foto de la vista del jugador en cada DemoShots (gotcha 745: HighResShot desde un BP en PIE ->
;; Saved/Screenshots/WindowsEditor/, se correlaciona por fecha y por el log "ALMALAB: foto").
(fn PanelShots ()
  (if (< (G ShotStep) (Utilities|Array|Length (G DemoShots)))
    (if (>= (G DemoT) (AR DemoShots (G ShotStep)))
      (Development|PrintString (Utilities|String|Append "ALMALAB: foto " (Utilities|String|ToString(Integer) (G ShotStep))) :bPrintToScreen false)
      (S ShotStep (+ (G ShotStep) 1))
      (Development|ExecuteConsoleCommand :Command "HighResShot 1600x1200"))))
