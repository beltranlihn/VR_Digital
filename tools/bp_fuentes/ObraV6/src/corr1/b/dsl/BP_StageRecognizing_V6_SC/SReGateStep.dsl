;; "on" = el manager esta despierto: instrucciones (Ph 1) o practica con la esfera arriba (Ph 2 y bRisen).
;; 1. Las instrucciones cierran cuando la zona (mano quieta en el pecho, cualquiera de las dos) se sostiene ZoneHold s, como el
;;    paso :3 original de BDW; los 3 pulsos de SReInstr siguen valiendo: gana lo que llegue primero.
;; 2. Respaldo del guion: HeartForceAt s despierto y sin zona -> bForceZone + bFakeBeat (cubre la mano vista sin quietud, donde
;;    BeatBackup del manager no se arma). Los true se cablean desde bYes (trampa de los literales a otro BP).
(fn SReGateStep (Dt)
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (bind z (Class|BPHeartManagerSC|GetHeartZone (Variables|Z-Estado|GetHM)))
      (bind on (or (== (Variables|Z-Estado|GetPh) 1) (and (== (Variables|Z-Estado|GetPh) 2) (Variables|Z-Estado|GetRisen))))
      (Variables|Z-Estado|SetZoneT (select z (+ (Variables|Z-Estado|GetZoneT) Dt) 0.0))
      (Variables|Z-Estado|SetNoZoneT (select (and on (not z)) (+ (Variables|Z-Estado|GetNoZoneT) Dt) 0.0))
      (if (and (== (Variables|Z-Estado|GetPh) 1) (and (not (Variables|0-Contrato|GetInstrReady)) (>= (Variables|Z-Estado|GetZoneT) (Variables|A-Autor|GetZoneHold))))
        (Variables|0-Contrato|SetInstrReady true)
        (CallFunction|SReStepOk)
        (Development|PrintString "V6 StageRecognizing: mano en el pecho (zona sostenida): bInstrReady" :bPrintToScreen false))
      (if (and on (and (not (Variables|Z-Estado|GetForced)) (>= (Variables|Z-Estado|GetNoZoneT) (Variables|A-Autor|GetHeartForceAt))))
        (Variables|Z-Estado|SetForced true)
        (Class|BPHeartManagerSC|SetForceZone :self (Variables|Z-Estado|GetHM) :bForceZone (Variables|A-Autor|GetYes))
        (Class|BPHeartManagerSC|SetFakeBeat :self (Variables|Z-Estado|GetHM) :bFakeBeat (Variables|A-Autor|GetYes))
        (Development|PrintString "V6 StageRecognizing: latido de respaldo del guion (despierto y sin zona)" :bPrintToScreen false)))))
