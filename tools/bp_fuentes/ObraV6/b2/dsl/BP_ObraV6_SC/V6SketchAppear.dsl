(fn V6SketchAppear ()
  ;; "and what you carry inside": el dibujo se dibuja en V6SketchTP (SketchAppear)
  (bind _tb (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
  (Utilities|IsValid _tb
    (:"Is Valid"
      (Class|BPTBDirectorNC|SketchAppear _tb)
      (Development|PrintString "V6: el dibujo vuelve en resultados" :bPrintToScreen false))))
