;; GUION §5 E6: V6_14 a Entering_Explora - (duracion + VoLead); V6_15a al entrar la etapa en su cuenta (fase 12, como la demo);
;; V6_15b al arrancar el pacer; despues las voces de cada fase del pacer (SEnCue).
;; VERIFICAR: las voces internas de BP_BreathStage_SC en la instancia de V6_Entering (ClipInstr/Explore/Help/Ready,
;; CountSound, HoldSound/ExhaleSound, bCycleVO): tienen que estar en silencio (SND_Demo_Silence) o apagadas.
(fn SEnVoices ()
  (if (and (not (Variables|Z-Estado|GetSaid14)) (and (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)) (>= (Variables|Z-Estado|GetT) (- (+ (Variables|Z-Estado|GetBeginT) (Variables|C-Partitura|GetEnteringExplora)) (+ (Class|SoundBase|GetDuration (Variables|A-Autor|GetVo14)) (Variables|A-Autor|GetVoLead))))))
    (Variables|Z-Estado|SetSaid14 true)
    (CallFunction|SEnSay :Clip (Variables|A-Autor|GetVo14)))
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (if (and (not (Variables|Z-Estado|GetSaid15a)) (== (Class|BPBreathStageSC|GetPhase (Variables|Z-Estado|GetBS)) 12))
        (Variables|Z-Estado|SetSaid15a true)
        (CallFunction|SEnSay :Clip (Variables|A-Autor|GetVo15a)))
      (Utilities|IsValid (Variables|Z-Estado|GetPacer)
          (:"Is Valid"
            (if (and (not (Variables|Z-Estado|GetSaid15b)) (Class|BPPacerSC|GetRunning (Variables|Z-Estado|GetPacer)))
              (Variables|Z-Estado|SetSaid15b true)
              (CallFunction|SEnSay :Clip (Variables|A-Autor|GetVo15b)))
            (if (Variables|Z-Estado|GetSaid15b)
              (CallFunction|SEnCue)))))))
