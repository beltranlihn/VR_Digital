;; (T24b) GUION §8 A7-A8: en la coda (AW.Phase 2) V6_45 a Attr_Voz45A; a EndHold - Attr_HangSeVa el hang se va: este guion
;; tickea DESPUES del hang (AddTickPrerequisiteActor), AwCodaHang una vez y AwDismantle(t) cada cuadro con reloj propio.
;; VERIFICAR: que en Mode 9 BP_AttractWorld_SC no desarme el hang por su cuenta (bDismantle de la instancia): si lo hace,
;; quitar las dos llamadas de aca para no hacerlo dos veces.
(fn SAtCoda (Dt)
  (if (== (Class|BPAttractWorldSC|GetPhase (Variables|Z-Estado|GetAW)) 2)
    (Variables|Z-Estado|SetCodaT (+ (Variables|Z-Estado|GetCodaT) Dt))
    (if (and (not (Variables|Z-Estado|GetSaid45)) (>= (Variables|Z-Estado|GetCodaT) (Variables|C-Partitura|GetAttrVoz45A)))
      (Variables|Z-Estado|SetSaid45 true)
      (CallFunction|SAtSay :Clip (Variables|A-Autor|GetVo45)))
    (if (and (not (Variables|Z-Estado|GetDisOn)) (>= (Variables|Z-Estado|GetCodaT) (- (Class|BPAttractWorldSC|GetEndHold (Variables|Z-Estado|GetAW)) (Variables|C-Partitura|GetAttrHangSeVa))))
      (Variables|Z-Estado|SetDisOn true)
      (Variables|Z-Estado|SetDisT 0.0)
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (Variables|Z-Estado|GetHang))
      (Class|BPAttractWorldSC|AwCodaHang (Variables|Z-Estado|GetAW))
      (Development|PrintString "V6 StageAttracting: el hang se va por sus rieles" :bPrintToScreen false))
    (if (Variables|Z-Estado|GetDisOn)
      (Variables|Z-Estado|SetDisT (+ (Variables|Z-Estado|GetDisT) Dt))
      (Class|BPAttractWorldSC|AwDismantle :self (Variables|Z-Estado|GetAW) :Tc (Variables|Z-Estado|GetDisT)))))
