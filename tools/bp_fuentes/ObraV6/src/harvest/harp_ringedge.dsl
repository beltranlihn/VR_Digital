(fn RingEdge (I Held Now)
  (if (Math|Boolean|NotEqual(Boolean) Held (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetPadHeldPrev) I))
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetPadHeldPrev) I Held)
    (CallFunction|RingRel I Held Now)))
