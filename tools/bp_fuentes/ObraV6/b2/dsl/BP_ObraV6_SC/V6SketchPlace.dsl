(fn V6SketchPlace ()
  ;; PlaceSketch(Xf, Size) en V6SketchTP (27 grados a la derecha, 1,5 m), oculto hasta la marca. Size = SketchSize (36 cm).
  ;; VERIFICAR: la unidad de Size (la Obra pasaba 55 x escala del TP) y como se fija el giro de 12 grados/s del dibujo.
  (bind _tb (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
  (bind _tps (Actor|GetAllActorswithTag (Variables|A-Autor|GetSketchTag)))
  (if (> (Utilities|Array|Length _tps) 0)
    (Utilities|IsValid _tb
      (:"Is Valid"
        (Class|BPTBDirectorNC|PlaceSketch :self _tb :Xf (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _tps 0)) :Rotation (Transformation|GetActorRotation (Utilities|Array|Get(acopy) _tps 0))) :Size (Variables|A-Autor|GetSketchSize))))))
