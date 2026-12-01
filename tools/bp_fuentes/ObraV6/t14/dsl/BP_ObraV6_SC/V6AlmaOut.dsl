(fn V6AlmaOut ()
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|Disappear (Variables|Z-Estado|GetAlma))
      (Development|PrintString "V6: Alma se retira" :bPrintToScreen false))))
