(fn V6F04 ()
  ;; 4 Abre y bienvenida: Alma al centro a Alma_EntraTrasVelo; VoWelcome[K] Alma_VozRetardo despues; sale Instr_SolapeVoz
  ;; antes del fin de la voz.
  (if (and (not (Variables|Z-Estado|GetFA)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetAlmaEntraTrasVelo)))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6AlmaIn))
  (if (and (not (Variables|Z-Estado|GetFB)) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetAlmaEntraTrasVelo) (Variables|C-Partitura|GetAlmaVozRetardo))))
    (Variables|Z-Estado|SetFB true)
    (CallFunction|V6Say :Clip (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVoWelcome) (Variables|Z-Estado|GetK))))
  (if (and (Variables|Z-Estado|GetFB) (>= (Variables|Z-Estado|GetT) (- (Variables|Z-Estado|GetVoEndT) (Variables|C-Partitura|GetInstrSolapeVoz))))
    (Variables|Z-Estado|SetFaseNext 5)
    (CallFunction|V6GoFase)))
