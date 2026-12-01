(fn V6VeilTick ()
  ;; EL UNICO ESCRITOR DEL VELO. Pegado a la camara. Amount por fase (§3.1 del guion): 0 negro · 1 abre del negro al Hall ·
  ;; 2 cierra al color de la etapa K (Trans_VeloCierra) · 3 pleno · 4 abre (Trans_VeloAbre) · 5-9 abierto · 10-12 y 18 son del
  ;; final (provisorio hasta T26/T27: negro en Final_NegroRampa, pleno en el viaje, abre al regreso, fundido final).
  ;; Color: VeilTop/VeilHor[K] en las transiciones; indice 5 (NEGRO) en el arranque, el Hall y el final.
  (bind _ph (Variables|Z-Estado|GetFase))
  (bind _pt (Variables|Z-Estado|GetPT))
  (bind _a (select (== _ph 0) 1.0 (select (== _ph 1) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt (Variables|C-Partitura|GetHallVeloAbreIni) (Variables|C-Partitura|GetHallVeloAbreFin) 0.0 1.0) 2.0)) (select (== _ph 2) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetTransVeloCierra) 0.0 1.0) 2.0) (select (== _ph 3) 1.0 (select (== _ph 4) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetTransVeloAbre) 0.0 1.0) 2.0)) (select (== _ph 10) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetFinalNegroRampa) 0.0 1.0) 2.0) (select (== _ph 11) 1.0 (select (== _ph 12) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetTransVeloAbre) 0.0 1.0) 2.0)) (select (== _ph 18) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetFundidoDur) 0.0 1.0) 2.0) 0.0))))))))))
  (bind _ci (select (or (<= _ph 1) (>= _ph 10)) 5 (Variables|Z-Estado|GetK)))
  (Transformation|SetWorldLocation (Variables|Default|GetVeil) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetVeil) "Amount" _a)
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetVeil) "Floor" (select (or (> _a 0.985) (== _ci 5)) 0.0 0.02))
  (Rendering|Material|SetColorParameterValueonMaterials (Variables|Default|GetVeil) "CTop" (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVeilTop) _ci))
  (Rendering|Material|SetColorParameterValueonMaterials (Variables|Default|GetVeil) "CHor" (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVeilHor) _ci))
  (Rendering|SetVisibility (Variables|Default|GetVeil) (> _a 0.001)))
