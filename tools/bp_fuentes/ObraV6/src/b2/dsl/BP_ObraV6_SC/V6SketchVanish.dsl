(fn V6SketchVanish ()
  ;; el dibujo se des-dibuja (SketchVanish de BP_TBDirector_NC, firma de out/t01.json)
  (bind _tb (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
  (Utilities|IsValid _tb
    (:"Is Valid"
      (Class|BPTBDirectorNC|SketchVanish _tb)
      (Development|PrintString "V6: el dibujo se entrega al alma" :bPrintToScreen false))))
