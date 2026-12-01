(fn V6F11 ()
  ;; 11 Viaje (F = 15,4 -> 24,7): Soul.Depart (anticipo y cometa pegado a la camara); polvo de viaje (V6DustTick);
  ;; se OCULTA lo de V6_Surrounding salvo el dibujo (V6HideCell: no se descarga, el dibujo vuelve en resultados) y su musica;
  ;; carga V6_Hall bajo el oscuro; se empujan los datos y se arma el panel de resultados de a un paso por cuadro (Build).
  ;; Sale con el Hall visible, PT >= Final_Viaje y el panel armado (si el Hall tarda, el viaje se alarga; tope + Trans_CargaTope).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6Depart)
    (CallFunction|V6HideCell)
    (Variables|Z-Estado|SetKeepLS (Variables|Z-Estado|GetCurLS))
    (Variables|Z-Estado|SetNextIdx 0)
    (CallFunction|V6CellLoad)
    (Variables|Z-Estado|SetBuildStep 0)
    (CallFunction|V6ResPush)
    (Variables|Z-Estado|SetDustTgt 1.0)
    (Development|PrintString "V6: viaje (el cometa adelante, el polvo hacia nosotros)" :bPrintToScreen false))
  (CallFunction|V6ResBuildTick)
  (if (or (and (Variables|Z-Estado|GetCellVis) (and (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetFinalViaje)) (Variables|Z-Estado|GetResBuilt))) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetFinalViaje) (Variables|C-Partitura|GetTransCargaTope))))
    (Variables|Z-Estado|SetFaseNext 12)
    (CallFunction|V6GoFase)))
