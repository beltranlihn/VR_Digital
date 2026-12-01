(fn NoteVibHz (I)
  (bind _returnvalue (CallFunction|NoteMidi I))
  (return (* (Variables|2-Luz|GetSparkVibHz) (Math|Float|Power 2.0 (* (/ (Math|Conversions|ToFloat(Integer) (- _returnvalue (Variables|1-Sonido|GetRootNote))) 12.0) (Variables|2-Luz|GetSparkVibOct))))))
