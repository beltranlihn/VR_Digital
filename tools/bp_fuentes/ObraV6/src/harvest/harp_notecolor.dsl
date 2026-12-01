(fn NoteColor (I)
  (bind _returnvalue (CallFunction|NoteMidi I))
  (return (Math|Color|HSVtoRGB (- (+ (+ (Variables|2-Luz|GetNoteHueStart) (* (Variables|2-Luz|GetNoteHueRange) (/ (Math|Conversions|ToFloat(Integer) (- _returnvalue (* 12 (/ _returnvalue 12)))) 12.0))) 720.0) (* 360.0 (Math|Conversions|ToFloat(Integer) (Math|Float|Floor (/ (+ (+ (Variables|2-Luz|GetNoteHueStart) (* (Variables|2-Luz|GetNoteHueRange) (/ (Math|Conversions|ToFloat(Integer) (- _returnvalue (* 12 (/ _returnvalue 12)))) 12.0))) 720.0) 360.0))))) (Variables|2-Luz|GetNoteSat) 1.0)))
