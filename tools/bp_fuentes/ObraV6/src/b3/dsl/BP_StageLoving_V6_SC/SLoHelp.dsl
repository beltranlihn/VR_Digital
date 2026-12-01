;; si se distrae Loving_DistraeA s (Focus bajo FocusLo): V6_35a y despues V6_35b; maximo 2, Loving_DistraeEntre entre una y otra
(fn SLoHelp ()
  (if (and (< (Variables|Z-Estado|GetHelpN) 2) (and (>= (Class|BPLovingFocusV6SC|GetFocusLowT (Variables|Z-Estado|GetLF)) (Variables|C-Partitura|GetLovingDistraeA)) (and (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetLastHelpT) (Variables|C-Partitura|GetLovingDistraeEntre))) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)))))
    (Variables|Z-Estado|SetLastHelpT (Variables|Z-Estado|GetT))
    (CallFunction|SLoSay :Clip (select (== (Variables|Z-Estado|GetHelpN) 0) (Variables|A-Autor|GetVo35a) (Variables|A-Autor|GetVo35b)))
    (Variables|Z-Estado|SetHelpN (+ (Variables|Z-Estado|GetHelpN) 1))))
