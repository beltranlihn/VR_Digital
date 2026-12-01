(fn HaloFlip (I Held Now)
  (if (Math|Boolean|NotEqual(Boolean) Held (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetHaloOn) I))
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetHaloOn) I Held)
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetHaloT1) I Now)))
