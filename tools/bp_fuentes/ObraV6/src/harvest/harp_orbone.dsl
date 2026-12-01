(fn OrbOne (Slot DT)
  (if (< (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrbAge) Slot) (Variables|4-Hang|GetOrbLife))
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetOrbAge) Slot (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrbAge) Slot) DT))
    (CallFunction|OrbPlace Slot)))
