(fn Fail (What)
  (Variables|Z-Estado|SetBuildFails (+ (Variables|Z-Estado|GetBuildFails) 1))
  (Development|PrintString (Utilities|String|Append "HARP build fail: " (Utilities|String|ToString(Name) What))))
