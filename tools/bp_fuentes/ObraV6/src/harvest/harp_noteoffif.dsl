(fn NoteOffIf (I Right)
  (if (and (>= I 0) (!= I (- (select Right (Variables|Z-Estado|GetHeldL1) (Variables|Z-Estado|GetHeldR1)) 1)))
    (Audio|Parameter|ExecuteTriggerParameter (Variables|Default|GetSynth) (Utilities|String|StringToName (Utilities|String|Append "Rel_" (Utilities|String|ToString(Integer) I))))
    (Development|PrintString (Utilities|String|Append "HARP release " (Utilities|String|ToString(Integer) I)) false)))
