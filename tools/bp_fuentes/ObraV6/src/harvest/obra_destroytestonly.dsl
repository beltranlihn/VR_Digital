(fn DestroyTestOnly ()
  (CallFunction|ReadRunners)
  (bind _outactors (Actor|GetAllActorsWithTag "TestOnly"))
  (Development|PrintString (Utilities|String|Append "OBRA: TestOnly descartados = " (Utilities|String|ToString(Integer) (Utilities|Array|Length _outactors))) false)
  (for _array_element _outactors
    (Actor|DestroyActor _array_element))
  (CallFunction|DestroyOrphans))
