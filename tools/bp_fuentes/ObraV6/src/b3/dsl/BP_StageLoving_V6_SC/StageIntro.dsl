;; (T23b, reemplaza el comun de b1) panel SOLO NARRATIVO (GUION §7.2 L2): la voz no espera gesto. Las amebitas aparecen.
(fn StageIntro ()
  (Variables|Z-Estado|SetPh 1)
  (Variables|Z-Estado|SetPT 0.0)
  (Variables|Z-Estado|SetSaid false)
  (CallFunction|SLoPanelUp)
  (CallFunction|SLoIntroMech)
  (Development|PrintString "V6 StageLoving: StageIntro" :bPrintToScreen false))
