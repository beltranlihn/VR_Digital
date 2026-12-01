;; Solo deshace lo que forzo SReGateStep (bForced). Lo de bAuto (SRePrep) y el respaldo del manager (BeatBackup) no se tocan.
(fn SReUnforce ()
  (if (Variables|Z-Estado|GetForced)
    (Variables|Z-Estado|SetForced false)
    (CallFunction|SReUnforceHM)))
