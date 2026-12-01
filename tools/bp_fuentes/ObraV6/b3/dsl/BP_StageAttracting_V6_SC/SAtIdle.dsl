;; (T24b) GUION §8 A5-A6: V6_43 a Attr_AyudaInactivo sin tocar (HelpMax veces, una por intervalo); a Attr_FraseSola el
;; mundo toca su frase (bDebugNotes) hasta la proxima nota del usuario; V6_44 con PoemNotes notas despues de Attr_PoemaA (tope
;; Attr_PoemaTope).
(fn SAtIdle ()
  (bind idle (- (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetLastNoteT)))
  (if (and (< (Variables|Z-Estado|GetHelpN) (Variables|A-Autor|GetHelpMax)) (and (>= idle (* (Variables|C-Partitura|GetAttrAyudaInactivo) (Math|Conversions|ToFloat(Integer) (+ (Variables|Z-Estado|GetHelpN) 1)))) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT))))
    (Variables|Z-Estado|SetHelpN (+ (Variables|Z-Estado|GetHelpN) 1))
    (CallFunction|SAtSay :Clip (Variables|A-Autor|GetVo43)))
  (if (and (not (Variables|Z-Estado|GetWorldPlays)) (>= idle (Variables|C-Partitura|GetAttrFraseSola)))
    (Variables|Z-Estado|SetWorldPlays true)
    (CallFunction|SAtWorld)
    (Development|PrintString "V6 StageAttracting: el lugar toca solo" :bPrintToScreen false))
  (if (and (not (Variables|Z-Estado|GetSaid44)) (and (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)) (or (and (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetAttrPoemaA)) (>= (Variables|Z-Estado|GetNotesN) (Variables|A-Autor|GetPoemNotes))) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetAttrPoemaTope)))))
    (Variables|Z-Estado|SetSaid44 true)
    (CallFunction|SAtSay :Clip (Variables|A-Autor|GetVo44))))
