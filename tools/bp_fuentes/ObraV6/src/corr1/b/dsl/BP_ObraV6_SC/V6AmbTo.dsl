;; = AmbTo de la Obra: la actual pasa a saliente (se funde en AmbFadeOut) y arranca la K (1..9); K 0 = solo fundir.
(fn V6AmbTo (K)
  (CallFunction|V6AmbHandOver)
  (Development|PrintString (Utilities|String|Append "V6: ambiente " (Utilities|String|ToString(Integer) K)) :bPrintToScreen false)
  (if (and (>= K 1) (<= K (Utilities|Array|Length (Variables|A-Autor|GetAmbClips))))
    (CallFunction|V6AmbStart :K K)))
