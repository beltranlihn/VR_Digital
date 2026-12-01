(fn VoiceFor (I N)
  (bind _returnvalue (CallFunction|NoteMidi I))
  (CallFunction|BuildVoice4 I (/ 1.0 (* 440.0 (Math|Float|Power 2.0 (/ (- (Math|Conversions|ToFloat(Integer) _returnvalue) 69.0) 12.0)))) (Math|Float|Exp (/ -6.9078 (* (* 440.0 (Math|Float|Power 2.0 (/ (- (Math|Conversions|ToFloat(Integer) _returnvalue) 69.0) 12.0))) (Variables|1-Sonido|GetDecay)))) (* (Variables|1-Sonido|GetPanWidth) (- (* 2.0 (/ (Math|Conversions|ToFloat(Integer) I) (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) (- N 1)) 1.0))) 1.0)))
  (CallFunction|MixVoice I))
