;; CORRECCIONES-1 #3 · BP_StageRecognizing_V6_SC · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §3.
;; Tres funciones NUEVAS (write_graph_dsl en grafo vacio). Ninguna existente se reescribe.
;; Llamada: UNA cirugia en SReMech: FunctionEntry.then -> (CallFunction|SReGate) -> el nodo que hoy es el primero.
;; Variables nuevas:
;;   Z-Estado  ZoneT (float) · NoZoneT (float) · bForced (bool) · GatePh (int, CDO -1)
;;   A-Autor   ZoneHold 1.5 · HeartForceAt 18.0 · bYes true   (instance-editable; bYes sirve para cablear un true a otro BP)
;; Que hace:
;;   1. Las instrucciones cierran por ZONA sostenida (mano quieta en el pecho ZoneHold s), como el paso :3 original de BDW
;;      (HM.bHeartZone 1,5 s). Los 3 pulsos de SReInstr siguen valiendo: gana lo que llegue primero.
;;   2. Respaldo del guion: HeartForceAt s con el manager despierto y sin zona -> bForceZone + bFakeBeat. Cubre el hueco de
;;      BeatBackup del manager: con la mano "vista" por geometria pero sin quietud, su respaldo no se arma nunca.
;;   3. Al cambiar de fase del guion se deshace lo forzado: la practica vuelve a pedir la mano real.
;; VERIFICAR con find_node_types antes de escribir: GetHeartZone / SetForceZone / SetFakeBeat (variables de BP_HeartManager_SC;
;; b1/dsl/.../SRePrep.dsl ya las usa con esta forma) y, despues de escribir, get_pin_value de los pines bForceZone / bFakeBeat.

;;@ SReGate
(fn SReGate ()
  (bind dt (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05))
  (if (!= (Variables|Z-Estado|GetPh) (Variables|Z-Estado|GetGatePh))
    (Variables|Z-Estado|SetGatePh (Variables|Z-Estado|GetPh))
    (Variables|Z-Estado|SetZoneT 0.0)
    (Variables|Z-Estado|SetNoZoneT 0.0)
    (CallFunction|SReUnforce))
  (CallFunction|SReGateStep :Dt dt))

;;@ SReGateStep
;; "on" = el manager esta despierto: instrucciones (Ph 1) o practica con la esfera arriba (Ph 2 y bRisen).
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

;;@ SReUnforce
;; Solo deshace lo que forzo SReGateStep (bForced). Lo de bAuto (SRePrep) y el respaldo propio del manager (BackupReset) no se tocan.
(fn SReUnforce ()
  (if (Variables|Z-Estado|GetForced)
    (Variables|Z-Estado|SetForced false)
    (Utilities|IsValid (Variables|Z-Estado|GetHM)
      (:"Is Valid"
        (Class|BPHeartManagerSC|SetForceZone :self (Variables|Z-Estado|GetHM) :bForceZone (not (Variables|A-Autor|GetYes)))
        (Class|BPHeartManagerSC|SetFakeBeat :self (Variables|Z-Estado|GetHM) :bFakeBeat (not (Variables|A-Autor|GetYes)))))))
