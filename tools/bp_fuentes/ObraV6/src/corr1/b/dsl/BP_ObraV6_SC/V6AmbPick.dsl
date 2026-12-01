;; Fases 0-1: el Hall (V6AmbHall). 2-9: la de la etapa K (2 Loving -> 6 Mind; 3 Attracting -> 8 Salida; 0, 1 y 4 -> 0: suena el
;; BP_DemoAmb_SC de la celda). 10 (carga final): sigue la que haya. 11-17: 9 Credits. 18: 0 (fundido final).
(fn V6AmbPick ()
  (CallFunction|V6AmbHall)
  (bind f (Variables|Z-Estado|GetFase))
  (bind k (Variables|Z-Estado|GetK))
  (bind stg (select (== k 2) 6 (select (== k 3) 8 0)))
  (bind late (select (>= f 18) 0 (select (>= f 11) 9 -1)))
  (bind want (select (<= f 1) (Variables|Z-Estado|GetAmbHallK) (select (<= f 9) stg late)))
  (if (and (>= want 0) (!= want (Variables|Z-Estado|GetAmbNow)))
    (Variables|Z-Estado|SetAmbNow want)
    (CallFunction|V6AmbTo :K (Variables|Z-Estado|GetAmbNow))))
