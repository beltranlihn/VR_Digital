(fn V6AlmaPlace (Src Dst)
  ;; copia el TP de la celda (Src, p. ej. sc<K>_alma_in) al TP del persistente (Dst, ObraAlmaA/B) con la correccion de altura
  ;; de la cabeza (TPOverA de la Obra): Alma busca su punto por tag y solo ve lo cargado; el persistente siempre lo esta.
  (bind _s (Actor|GetAllActorswithTag Src))
  (bind _d (Actor|GetAllActorswithTag Dst))
  (if (and (> (Utilities|Array|Length _s) 0) (> (Utilities|Array|Length _d) 0))
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _d 0) (+ (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _s 0)) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Variables|Z-Estado|GetStartLoc)) (Variables|A-Autor|GetEyeRef))))) false true)
    (Variables|Z-Estado|SetAlmaScl (.x (Transformation|GetActorScale3D (Utilities|Array|Get(acopy) _s 0))))
    (else
      (Development|PrintString "V6: ATENCION - falta un TP de Alma (el de la celda o ObraAlmaA/B del persistente)" :bPrintToScreen false))))
