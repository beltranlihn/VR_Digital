(fn V6IntroTitle ()
  ;; SOUL CHARGER + bajada + logos (IntroTitle de la Obra, con las filas Titulo_* de la Partitura V6: sale a los 10 s, C01).
  ;; El actor es el de V6_Hall con tag hall_intro_title (TituloInicio). TitleSt 0 coloca y muestra · 1 anima · 2 oculto.
  ;; LogoStagger: el retraso entre logos (JHU 1x, IDEAS 2x), igual que los 0,3/0,6 de la Obra.
  (bind _ts (Actor|GetAllActorswithTag (Variables|A-Autor|GetIntroTag)))
  (if (and (> (Utilities|Array|Length _ts) 0) (< (Variables|Z-Estado|GetTitleSt) 2))
    (for _a _ts
      (if (== (Variables|Z-Estado|GetTitleSt) 0)
        (Transformation|SetActorLocation _a (+ (Transformation|GetActorLocation _a) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetEyeRef))))) false true)
        (Rendering|SetActorHiddenInGame _a false))
      (for _c (Actor|GetComponentsByClass _a "/Script/Engine.StaticMeshComponent")
        (bind _nm (Utilities|GetObjectName _c))
        (bind _lg (* (Variables|A-Autor|GetLogoStagger) (select (Utilities|String|Contains _nm "JHU") 1.0 (select (Utilities|String|Contains _nm "IDEAS") 2.0 0.0))))
        (Rendering|Material|SetScalarParameterValueonMaterials _c "LT" (Variables|Z-Estado|GetPT))
        (Rendering|Material|SetScalarParameterValueonMaterials _c "Reveal" (select (Utilities|String|Contains _nm "Logo") (Math|Float|MapRangeClamped (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetLogosRevelaIni) _lg) (+ (Variables|C-Partitura|GetLogosRevelaFin) _lg) 0.0 1.0) (select (Utilities|String|Contains _nm "SubP") (Math|Float|MapRangeClamped (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetBajadaRevelaIni) (Variables|C-Partitura|GetBajadaRevelaFin) 0.0 1.0) (Math|Float|MapRangeClamped (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTituloRevelaIni) (Variables|C-Partitura|GetTituloRevelaFin) 0.0 1.0))))
        (Rendering|Material|SetScalarParameterValueonMaterials _c "Out" (Math|Float|MapRangeClamped (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTituloSaleIni) (Variables|C-Partitura|GetTituloSaleFin) 0.0 1.0)))
      (if (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTituloFin))
        (Rendering|SetActorHiddenInGame _a true)))
    (Variables|Z-Estado|SetTitleSt (select (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTituloFin)) 2 1))))
