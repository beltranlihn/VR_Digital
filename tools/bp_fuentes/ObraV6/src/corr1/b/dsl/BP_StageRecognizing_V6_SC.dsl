;; CORRECCIONES-1 #3 · BP_StageRecognizing_V6_SC · fuente final (agente B, 2026-11-21). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §3.
;; Sale del borrador corr1/heart/heart_gate.dsl con la decision ya tomada: mecanismo de la Obra (bAutoHand true: ambidiestro),
;; respaldo propio del guion y tope corto (Instr_Tope[1] 20 s en DA_Partitura_V6). Nunca bloquea: el director corta en el tope.
;; Macros (gen2.py): (G X) = getter de la variable X de este BP con su categoria; (S X v) = setter.
;; Tres funciones NUEVAS. Cirugias (jobs/23b): SReMech -> SReGate como primer nodo; SRePrep -> pin bAutoHand de SetAutoHand = true.
;; Regla del parser respetada: ningun bind despues de un if en el mismo cuerpo; un solo IsValid y al final.

;;@ SReGate
;; Al cambiar de fase del guion (Ph) se deshace lo forzado: la practica vuelve a pedir la mano real.
(fn SReGate ()
  (CallFunction|SReGatePh)
  (CallFunction|SReGateStep :Dt (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05)))

;;@ SReGatePh
(fn SReGatePh ()
  (if (!= (G Ph) (G GatePh))
    (S GatePh (G Ph))
    (S ZoneT 0.0)
    (S NoZoneT 0.0)
    (CallFunction|SReUnforce)))

;;@ SReGateStep
;; "on" = el manager esta despierto: instrucciones (Ph 1) o practica con la esfera arriba (Ph 2 y bRisen).
;; 1. Las instrucciones cierran cuando la zona (mano quieta en el pecho, cualquiera de las dos) se sostiene ZoneHold s, como el
;;    paso :3 original de BDW; los 3 pulsos de SReInstr siguen valiendo: gana lo que llegue primero.
;; 2. Respaldo del guion: HeartForceAt s despierto y sin zona -> bForceZone + bFakeBeat (cubre la mano vista sin quietud, donde
;;    BeatBackup del manager no se arma). Los true se cablean desde bYes (trampa de los literales a otro BP).
(fn SReGateStep (Dt)
  (Utilities|IsValid (G HM)
    (:"Is Valid"
      (bind z (Class|BPHeartManagerSC|GetHeartZone (G HM)))
      (bind on (or (== (G Ph) 1) (and (== (G Ph) 2) (G Risen))))
      (S ZoneT (select z (+ (G ZoneT) Dt) 0.0))
      (S NoZoneT (select (and on (not z)) (+ (G NoZoneT) Dt) 0.0))
      (if (and (== (G Ph) 1) (and (not (G InstrReady)) (>= (G ZoneT) (G ZoneHold))))
        (S InstrReady true)
        (CallFunction|SReStepOk)
        (Development|PrintString "V6 StageRecognizing: mano en el pecho (zona sostenida): bInstrReady" :bPrintToScreen false))
      (if (and on (and (not (G Forced)) (>= (G NoZoneT) (G HeartForceAt))))
        (S Forced true)
        (Class|BPHeartManagerSC|SetForceZone :self (G HM) :bForceZone (G Yes))
        (Class|BPHeartManagerSC|SetFakeBeat :self (G HM) :bFakeBeat (G Yes))
        (Development|PrintString "V6 StageRecognizing: latido de respaldo del guion (despierto y sin zona)" :bPrintToScreen false)))))

;;@ SReUnforce
;; Solo deshace lo que forzo SReGateStep (bForced). Lo de bAuto (SRePrep) y el respaldo del manager (BeatBackup) no se tocan.
(fn SReUnforce ()
  (if (G Forced)
    (S Forced false)
    (CallFunction|SReUnforceHM)))

;;@ SReUnforceHM
(fn SReUnforceHM ()
  (Utilities|IsValid (G HM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|SetForceZone :self (G HM) :bForceZone (not (G Yes)))
      (Class|BPHeartManagerSC|SetFakeBeat :self (G HM) :bFakeBeat (not (G Yes))))))
