(fn SLoBeginMech ()
  ;; GUION §7.2 L3: el panel ya se fue (StageBegin comun); V6_33 "Rest your eyes on it..." (Alma se retira al terminar: fase 6
  ;; del director). La mecanica arranca con la primera mirada sostenida (SLoMech).
  (Variables|Z-Estado|SetBeginT (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetLastHelpT (Variables|Z-Estado|GetT))
  (CallFunction|SLoSay :Clip (Variables|A-Autor|GetVo33)))
