;; CORRECCIONES-1 #4 · BP_StageHall_V6_SC · fuente final (agente B). Spec §4. Sale de corr1/hall/hall_ring.dsl.
;; Mismo disparo que HallRingStep de la Obra: Mode 1, RingFrom (15) <= paso < RingUntil (24), elegida valida, y la elegida ya
;; llego a hall_soul_present o el paso llego a RingForce (17, cuando empiezan las baldosas y los parpadeos).
;; Cambio respecto del borrador: "ya llego" se mide por DISTANCIA al TargetPoint con tag hall_soul_present (<= RingNear cm), no
;; con BP_ProtoSoul_SC.bTraveling, cuyo getter choca de nombre en el catalogo (el read de la Obra lo muestra |GetbTraveling).
;; Variables nuevas: Z-Estado bRingDone, bRingNear (bool) · A-Autor RingFrom 15, RingForce 17, RingUntil 24 (int), RingNear 5 (float).
;; Cirugias (jobs/24b): SHaRing al final de SHaTick (despues de CallFunction|SHaMech); en SHaMech se puentea CallFunction|SHaBorn
;; (quedan SetBornDone true y SHaPanelOk: el panel 2 se sigue yendo al elegir).

;;@ SHaRing
(fn SHaRing ()
  (Utilities|IsValid (G HD)
    (:"Is Valid"
      (bind m (Class|BPHallDirectorSC|GetMode (G HD)))
      (bind st (Class|BPHallDirectorSC|GetStep (G HD)))
      (bind i (Class|BPHallDirectorSC|GetChosenSoul (G HD)))
      (bind ss (Class|BPHallDirectorSC|GetSouls (G HD)))
      (if (and (not (G RingDone)) (and (== m 1) (and (>= st (G RingFrom)) (and (< st (G RingUntil)) (and (>= i 0) (< i (Utilities|Array|Length ss)))))))
        (CallFunction|SHaRingNear)
        (CallFunction|SHaRingFire)))))

;;@ SHaRingNear
;; bRingNear = la elegida esta a <= RingNear cm del TP hall_soul_present (sin TP: false, y manda RingForce).
(fn SHaRingNear ()
  (bind ss (Class|BPHallDirectorSC|GetSouls (G HD)))
  (bind i (Class|BPHallDirectorSC|GetChosenSoul (G HD)))
  (bind tps (Actor|GetAllActorswithTag "hall_soul_present"))
  (S RingNear false)
  (if (> (Utilities|Array|Length tps) 0)
    (S RingNear (<= (Math|Vector|Distance(Vector) (Transformation|GetActorLocation (Utilities|Array|Get(acopy) ss i)) (Transformation|GetActorLocation (Utilities|Array|Get(acopy) tps 0))) (G RingNearCm)))))

;;@ SHaRingFire
(fn SHaRingFire ()
  (if (or (G RingNear) (>= (Class|BPHallDirectorSC|GetStep (G HD)) (G RingForce)))
    (S RingDone true)
    (CallFunction|SHaRingGo)))

;;@ SHaRingGo
;; = SHaBorn de b1, llamando a BornObra en vez de Born.
(fn SHaRingGo ()
  (bind ss (Class|BPHallDirectorSC|GetSouls (G HD)))
  (bind i (Class|BPHallDirectorSC|GetChosenSoul (G HD)))
  (Utilities|IsValid (G Soul)
    (:"Is Valid"
      (Class|BPSoulV6SC|BornObra :self (G Soul) :Chosen (Utilities|Array|Get(acopy) ss i))
      (Development|PrintString "V6 StageHall: nace el alma con su anillo (tamano y lugar de la Obra)" :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6 StageHall: ATENCION - sin BP_SoulV6_SC: el alma no nace" :bPrintToScreen false))))
