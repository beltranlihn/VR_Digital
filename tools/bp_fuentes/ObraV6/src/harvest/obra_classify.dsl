(fn Classify ()
  (Utilities|Array|Clear (Variables|Interno|GetCellActors))
  (Utilities|Array|Clear (Variables|Interno|GetCellIdx))
  (Utilities|Array|Clear (Variables|Interno|GetInitColl))
  (bind _outactors (Actor|GetAllActorsOfClass "/Script/Engine.Actor"))
  (for _array_element _outactors
    (CallFunction|ClassifyOne _array_element)))
