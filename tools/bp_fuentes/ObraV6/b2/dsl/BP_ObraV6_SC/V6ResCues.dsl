(fn V6ResCues ()
  ;; con V6_63 sonando: a VoStartT + Res_Voz63_Cues[n] -> n < 4: Results.Light(n) (breath, heartbeat, focus, melody);
  ;; n = 4 ("what you carry inside"): el dibujo se dibuja
  (if (and (Variables|Z-Estado|GetSaid) (and (< (Variables|Z-Estado|GetLightN) 5) (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetVoStartT) (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetResVoz63Cues) (Math|Integer|Min(Integer) (Variables|Z-Estado|GetLightN) 4))))))
    (if (< (Variables|Z-Estado|GetLightN) 4)
      (CallFunction|V6ResLight)
      (else
        (CallFunction|V6SketchAppear)))
    (Variables|Z-Estado|SetLightN (+ (Variables|Z-Estado|GetLightN) 1))))
