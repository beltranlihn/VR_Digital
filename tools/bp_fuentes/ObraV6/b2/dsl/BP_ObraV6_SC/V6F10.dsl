(fn V6F10 ()
  ;; 10 Carga final (GUION-V6 §10, F = 3,0 -> 15,4). Viene de la fase 7 de K = 4 (Alma al costado, V6_60).
  ;; Soul.FinalCharge(sc4_charge): sale del HUD, vuela (Carga_Aviso + Carga_Vuelo), llena la quinta (Carga_Dur[4]), gira
  ;; (Final_Giro), estalla, suelta el anillo (Final_AnilloSuelta) y queda libre (Final_Pausa). El director acompana:
  ;;  · a Aviso+Vuelo: el dibujo se des-dibuja hacia el anillo (TB.SketchVanish);
  ;;  · al llenarse la quinta: se apaga el HUD, se funde la musica del oceano y el velo va a negro en Final_NegroRampa
  ;;    (V6VeilTick); Alma se disuelve con el oscuro (al AlmaVeloFrac de la rampa);
  ;;  · al terminar el giro: V6_61 "Your soul is fully charged." SOBRE el estallido.
  ;; Sale cuando el alma esta libre (Soul.Mode = SoulFreeMode) o, de respaldo, fin de V6_61 + Final_AnilloSuelta + Final_Pausa.
  (bind _t0 (+ (Variables|C-Partitura|GetCargaAviso) (Variables|C-Partitura|GetCargaVuelo)))
  (bind _tf (+ (+ (Variables|C-Partitura|GetCargaAviso) (Variables|C-Partitura|GetCargaVuelo)) (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetCargaDur) 4)))
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (Variables|Z-Estado|SetPctIdx 6)
    (CallFunction|V6RenderPct)
    (CallFunction|V6FinalCharge)
    (CallFunction|V6SoulOverVeil)
    (Development|PrintString "V6: carga final" :bPrintToScreen false))
  (if (and (not (Variables|Z-Estado|GetFB)) (>= (Variables|Z-Estado|GetPT) _t0))
    (Variables|Z-Estado|SetFB true)
    (CallFunction|V6SketchVanish))
  (if (and (not (Variables|Z-Estado|GetFC)) (>= (Variables|Z-Estado|GetPT) _tf))
    (Variables|Z-Estado|SetFC true)
    (CallFunction|V6HudVanish)
    (CallFunction|V6CellFadeAudio))
  (if (and (not (Variables|Z-Estado|GetFD)) (>= (Variables|Z-Estado|GetPT) (+ _tf (* (Variables|C-Partitura|GetFinalNegroRampa) (Variables|A-Autor|GetAlmaVeloFrac)))))
    (Variables|Z-Estado|SetFD true)
    (CallFunction|V6AlmaOut))
  (if (and (not (Variables|Z-Estado|GetSaid)) (>= (Variables|Z-Estado|GetPT) (+ _tf (Variables|C-Partitura|GetFinalGiro))))
    (CallFunction|V6Say :Clip (Variables|A-Autor|GetVoFinal61)))
  (CallFunction|V6SoulFreeCalc)
  (if (and (Variables|Z-Estado|GetSaid) (or (Variables|Z-Estado|GetFree) (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetVoEndT) (+ (Variables|C-Partitura|GetFinalAnilloSuelta) (Variables|C-Partitura|GetFinalPausa))))))
    (Variables|Z-Estado|SetFaseNext 11)
    (CallFunction|V6GoFase)))
