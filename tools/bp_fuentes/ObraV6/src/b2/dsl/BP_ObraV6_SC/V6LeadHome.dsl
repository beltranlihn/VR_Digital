(fn V6LeadHome ()
  ;; V6LeadTP vuelve a su lugar (la pose de Final_AlmaPez de la Obra = el lugar del alma en la constelacion), corregido por la
  ;; altura de la cabeza
  (bind _l (Actor|GetAllActorswithTag (Variables|A-Autor|GetLeadTag)))
  (if (> (Utilities|Array|Length _l) 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _l 0) (+ (Variables|Z-Estado|GetLeadHome) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetEyeRef))))) false true)))
