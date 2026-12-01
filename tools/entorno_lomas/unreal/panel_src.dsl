;; BP_LomasPanel_SC (2026-11-21) - los 6 botones del Entorno Lomas en el visor. Copia del patron de BP_AlmaLabPanel_SC
;; (tools/alma_lab/unreal/panel_src.dsl): BP_ShareButton_SC + el laser de BP_SeqRig_SC en modo resultados (ResultsBeam, ResPressN).
;; Btns[i]: 0-3 PALETTE 1-4 . 4 MORPH (velocidad 1 -> 2 -> quieto -> 1) . 5 ATMOS (DbgCut 0 / 5: con y sin bruma, para comparar).
;; Los botones se ubican UNA vez respecto del actor del panel (puesto en el ojo del asiento): no siguen a la cabeza.

;;@ EventGraph
(event EventTick (DeltaSeconds)
  (CallFunction|PanelTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))

;;@ PanelTick
(fn PanelTick (Dt)
  (if (and (not (G bStarted)) (> (Utilities|Time|GetGameTimeinSeconds) (G StartDelay)))
    (S bStarted true)
    (CallFunction|PanelStart))
  (if (G bStarted)
    (CallFunction|PanelHover)
    (CallFunction|PanelClick)))

;;@ PanelStart
(fn PanelStart ()
  (Class|BPSeqRigSC|ResultsBeam (G Rig) true)
  (S LastPressN (Class|BPSeqRigSC|GetResPressN (G Rig)))
  (for i (range (Utilities|Array|Length (G Btns)))
    (Transformation|SetActorLocation (AR Btns i) (+ (Transformation|GetActorLocation) (Math|Vector|MakeVector (G BtnFwd) (* (G BtnStep) (- (Math|Conversions|ToFloat(Integer) i) (* 0.5 (Math|Conversions|ToFloat(Integer) (- (Utilities|Array|Length (G Btns)) 1))))) (neg (G BtnDown)))))
    (Class|BPShareButtonSC|Appear (AR Btns i))))

;;@ PanelHover
(fn PanelHover ()
  (S HoverIdx -1)
  (for i (range (Utilities|Array|Length (G Btns)))
    (S bTmpHov (and (== (Class|BPSeqRigSC|GetBeamHitActor (G Rig)) (AR Btns i)) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz (AR Btns i))) 0.999)))
    (Class|BPShareButtonSC|SetHover (AR Btns i) (G bTmpHov))
    (if (G bTmpHov)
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
  (Development|PrintString (Utilities|String|Append "LOMAS PANEL: boton " (Utilities|String|ToString(Integer) (G ActIdx))) :bPrintToScreen false)
  (if (< (G ActIdx) 4)
    (Class|BPEntornoLomasSC|SetPalette :self (G Director) :Palette (G ActIdx)))
  (if (== (G ActIdx) 4)
    (S MorphMode (select (>= (G MorphMode) 2) 0 (+ (G MorphMode) 1)))
    (Class|BPEntornoLomasSC|SetMorph :self (G Director) :bMorph (!= (G MorphMode) 2))
    (Class|BPEntornoLomasSC|SetMorphSpeed :self (G Director) :MorphSpeed (select (== (G MorphMode) 1) 2.0 1.0)))
  (if (== (G ActIdx) 5)
    (Class|BPEntornoLomasSC|SetDbgCut :self (G Director) :DbgCut (select (== (Class|BPEntornoLomasSC|GetDbgCut (G Director)) 5) 0 5))
    (Class|BPEntornoLomasSC|SetAppliedCut :self (G Director) :AppliedCut -1)))
