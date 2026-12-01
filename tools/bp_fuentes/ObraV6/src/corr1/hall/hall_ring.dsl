;; CORRECCIONES-1 #4 · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §4.
;; Funciones NUEVAS (write_graph_dsl en grafo vacio). Born, SHaBorn y SHaMech no se reescriben.

;; =========================================================================== BP_SoulV6_SC
;;@ BornObra
;; PORTA HallRingStep 0 -> 1 de BP_Obra_SC (src/harvest/obra_hallringstep.dsl):
;;   posicion = GetActorLocation(elegida)   (Born usa el origen de los bounds)
;;   escala del anillo = HallRingFit x Size x escalaX / (0,15 x BigScale)   (Born usa 2 x la mayor extension de los bounds / 0,15)
;; Con Size 0,7 (TP_hall_soul_present de Test_Hall / V6_Hall) da 4,667: hueco de 41 cm por cada 30 cm de alma, como en la Obra.
;; El cuerpo queda del tamano de la elegida aunque se mueva HallRingFit: Bd = BodyBig x BigScale / HallRingFit -> S x Bd = Size.
;; Variable nueva: 2-Perillas HallRingFit (float, instance-editable, 1.0). Escribirla tambien en las instancias Soul_V6
;; (L_SoulCharger_V6) y SoulV6_Test (Test_SoulV6): un default nuevo del CDO no llego a las instancias (informe fase C).
;; La cola es la de Born, con @ORDER(1) expandido como en t12/gen_soul_dsl.py.
;; VERIFICAR: Class|BPProtoSoulSC|GetSize (la lectura de la Obra lo rotula SharedImage|GetSize: colision de nombres; despues de
;; escribir, get_node_infos tiene que decir self = BP Proto Soul SC) y Class|BPProtoSoulSC|GetTraveling.
(fn BornObra (Chosen)
  (CallFunction|SoulLook :Chosen Chosen)
  (Variables|Z-Estado|SetTgt Chosen)
  (bind o (Transformation|GetActorLocation Chosen))
  (bind sz (* (Class|BPProtoSoulSC|GetSize (Utilities|Casting|CastToBP_ProtoSoul_SC Chosen)) (.x (Transformation|GetActorScale3D Chosen))))
  (bind fit (Math|Float|Max(Float) (Variables|2-Perillas|GetHallRingFit) 0.05))
  (bind bb (Math|Float|Max(Float) (* (Variables|2-Perillas|GetBodyBig) (Variables|2-Perillas|GetBigScale)) 0.01))
  (CallFunction|Place :Loc o :Rot (Math|Rotator|FindLookatRotation o (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) :S (/ (* fit sz) bb) :Bd (/ bb fit))
  (Variables|Z-Estado|SetRingS 0.001)
  (Variables|Z-Estado|SetHudLook false)
  (Variables|Z-Estado|SetMode 1)
  (Variables|Z-Estado|SetOT 0.0)
  (Variables|Z-Estado|SetP0 (Transformation|GetActorTransform self))
  (Variables|Z-Estado|SetB0 (Variables|Z-Estado|GetCurB))
  (Variables|Z-Estado|SetBusy true)
  (Variables|Z-Estado|SetP0Set false)
  (Rendering|SetActorHiddenInGame self false)
  (Rendering|SetActorHiddenInGame Chosen true)
  (CallFunction|Snd :Sound (Variables|3-Sonido|GetSndBorn))
  (Development|PrintString (Utilities|String|Append "SOUL6 BornObra S=" (Utilities|String|ToString(Float) (/ (* fit sz) bb))) :bPrintToScreen false))

;; =========================================================================== BP_StageHall_V6_SC
;;@ SHaRing
;; Cada cuadro. Llamada: cirugia en SHaTick, al final de la cadena (despues de CallFunction|SHaMech).
;; En SHaMech se PUENTEA el nodo CallFunction|SHaBorn (quedan SetBornDone true y SHaPanelOk: el panel 2 se va al elegir, como hoy).
;; Mismo disparo que la Obra: Mode 1, RingFrom (15) <= paso < RingUntil (24), elegida valida, y la elegida ya dejo de viajar a
;; hall_soul_present (bTraveling false) o el paso llego a RingForce (17, cuando empiezan las baldosas y los parpadeos).
;; Variables nuevas: Z-Estado bRingDone (bool) · A-Autor RingFrom 15, RingForce 17, RingUntil 24 (int, instance-editable).
(fn SHaRing ()
  (Utilities|IsValid (Variables|Z-Estado|GetHD)
    (:"Is Valid"
      (bind m (Class|BPHallDirectorSC|GetMode (Variables|Z-Estado|GetHD)))
      (bind st (Class|BPHallDirectorSC|GetStep (Variables|Z-Estado|GetHD)))
      (bind i (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)))
      (bind ss (Class|BPHallDirectorSC|GetSouls (Variables|Z-Estado|GetHD)))
      (if (and (not (Variables|Z-Estado|GetRingDone)) (and (== m 1) (and (>= st (Variables|A-Autor|GetRingFrom)) (and (< st (Variables|A-Autor|GetRingUntil)) (and (>= i 0) (< i (Utilities|Array|Length ss)))))))
        (if (or (not (Class|BPProtoSoulSC|GetTraveling (Utilities|Casting|CastToBP_ProtoSoul_SC (Utilities|Array|Get(acopy) ss i)))) (>= st (Variables|A-Autor|GetRingForce)))
          (Variables|Z-Estado|SetRingDone true)
          (CallFunction|SHaRingGo))))))

;;@ SHaRingGo
;; = SHaBorn de b1, llamando a BornObra en vez de Born.
(fn SHaRingGo ()
  (bind _ss (Class|BPHallDirectorSC|GetSouls (Variables|Z-Estado|GetHD)))
  (bind _i (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)))
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|BornObra :self (Variables|Z-Estado|GetSoul) :Chosen (Utilities|Array|Get(acopy) _ss _i))
      (Development|PrintString "V6 StageHall: nace el alma con su anillo (tamano y lugar de la Obra)" :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6 StageHall: ATENCION - sin BP_SoulV6_SC: el alma no nace" :bPrintToScreen false))))
