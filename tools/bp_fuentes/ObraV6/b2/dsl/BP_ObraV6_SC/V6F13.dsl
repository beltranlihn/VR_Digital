(fn V6F13 ()
  ;; 13 Resultados (GUION §11.2 X1-X2): los TP del alma y del dibujo a la altura de los ojos (una vez); el alma se posa
  ;; (RestAt V6SoulRestTP); el dibujo se ubica en V6SketchTP, oculto; el panel aparece a Res_PanelA (Show); Alma a la
  ;; izquierda a Res_AlmaA; V6_63 a Res_AlmaA + Alma_VozRetardo; con cada marca de Res_Voz63_Cues se enciende una ventana y
  ;; con la quinta ("what you carry inside") el dibujo se dibuja (V6ResCues). Sale al fin de V6_63.
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6TpEye)
    (CallFunction|V6SoulRest)
    (CallFunction|V6SketchPlace)
    (Variables|Z-Estado|SetLightN 0))
  (if (and (not (Variables|Z-Estado|GetFB)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResPanelA)))
    (Variables|Z-Estado|SetFB true)
    (CallFunction|V6ResShow))
  (if (and (not (Variables|Z-Estado|GetFC)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResAlmaA)))
    (Variables|Z-Estado|SetFC true)
    (CallFunction|V6AlmaRes))
  (if (and (not (Variables|Z-Estado|GetSaid)) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetResAlmaA) (Variables|C-Partitura|GetAlmaVozRetardo))))
    (CallFunction|V6Say :Clip (Variables|A-Autor|GetVoRes63)))
  (CallFunction|V6ResCues)
  (if (and (Variables|Z-Estado|GetSaid) (and (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)) (>= (Variables|Z-Estado|GetLightN) 5)))
    (Variables|Z-Estado|SetFaseNext 14)
    (CallFunction|V6GoFase)))
