(fn SRePrep ()
  ;; mano fija (SetAutoHand false + SetRightHand), latido dormido y esfera bajo el agua hasta la practica (HeartTick de la
  ;; demo, fase 0). bAuto: VERIFICAR los nombres bFakeBeat y bForceZone del manager (tracker: E-Prueba y respaldo).
  ;; Sin bAuto el latido de respaldo entra solo a los BackupAfter (30 s) sin mano en el pecho.
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|SetAutoHand :self (Variables|Z-Estado|GetHM) :bAutoHand false)
      (Class|BPHeartManagerSC|SetRightHand :self (Variables|Z-Estado|GetHM) :bRightHand (Variables|0-Contrato|GetRightUse))
      (Class|BPHeartManagerSC|TourSleep (Variables|Z-Estado|GetHM))
      (Class|BPHeartManagerSC|ScapeGo :self (Variables|Z-Estado|GetHM) :D 0.0)
      (if (Variables|0-Contrato|GetAutoSim)
        (Class|BPHeartManagerSC|SetFakeBeat :self (Variables|Z-Estado|GetHM) :bFakeBeat true)
        (Class|BPHeartManagerSC|SetForceZone :self (Variables|Z-Estado|GetHM) :bForceZone true)))))
