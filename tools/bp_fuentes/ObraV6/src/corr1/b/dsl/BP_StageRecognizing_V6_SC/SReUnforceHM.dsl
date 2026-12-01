(fn SReUnforceHM ()
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|SetForceZone :self (Variables|Z-Estado|GetHM) :bForceZone (not (Variables|A-Autor|GetYes)))
      (Class|BPHeartManagerSC|SetFakeBeat :self (Variables|Z-Estado|GetHM) :bFakeBeat (not (Variables|A-Autor|GetYes))))))
