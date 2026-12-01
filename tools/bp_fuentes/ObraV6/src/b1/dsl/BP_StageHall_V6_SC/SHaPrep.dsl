(fn SHaPrep ()
  ;; el guion del Hall OBSERVA al BP_HallDirector_SC de la celda (no lo modifica). El director V6 maneja HallIntro/bHallDone.
  ;; Las voces V6 del Hall se cambian en la INSTANCIA del director del Hall (T20b), no aca.
  (Variables|Z-Estado|SetHandDone false)
  (Variables|Z-Estado|SetBornDone false)
  (Variables|Z-Estado|SetHudDone false)
  (Development|PrintString "V6 StageHall: observa el Hall" :bPrintToScreen false))
