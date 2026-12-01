(fn LatchRel (I Right)
  (if (and (and (!= I (- (Variables|Z-Estado|GetHeldR1) 1)) (!= I (- (Variables|Z-Estado|GetHeldL1) 1))) (!= I (- (select Right (Variables|Z-Estado|GetLatchL1) (Variables|Z-Estado|GetLatchR1)) 1)))
    (Audio|Parameter|ExecuteTriggerParameter (Variables|Default|GetSynth) (Utilities|String|StringToName (Utilities|String|Append "Rel_" (Utilities|String|ToString(Integer) I))))
    (Development|PrintString (Utilities|String|Append "HARP latch release " (Utilities|String|ToString(Integer) I)) false)))
