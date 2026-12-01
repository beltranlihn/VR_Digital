;; CORRECCIONES-1 #4 · BP_SoulV6_SC · fuente final (agente B). Spec §4. Sale de corr1/hall/hall_ring.dsl.
;; PORTA HallRingStep 0 -> 1 de BP_Obra_SC (src/harvest/obra_hallringstep.dsl):
;;   posicion = GetActorLocation(elegida), que a esta altura ya llego a hall_soul_present (Born usaba el origen de los bounds);
;;   escala del anillo = HallRingFit x Size x escalaX / (BodyBig 0,15 x BigScale)   (= Size / 0,15 con las perillas en 1).
;;   El cuerpo queda del tamano de la elegida aunque se mueva HallRingFit: Bd = BodyBig x BigScale / HallRingFit -> S x Bd = Size x escalaX.
;; La cola es la de Born con @ORDER(1) expandido (t12/soul_dsl.json, el Born que compilo).
;; Variables nuevas: 2-Perillas HallRingFit (float, instancia, 1.0) · Z-Estado BornSz (float). Se escribe tambien en las instancias Soul_V6 y SoulV6_Test (jobs 24c).

;;@ BornObraSize
;; Size de la elegida (BP_ProtoSoul_SC) a BornSz, con el cast de SoulLook (un cast es multi-exec: va solo y al final).
;; Si el cast falla queda BodyBig (anillo a la escala del actor).
(fn BornObraSize (Chosen)
  (S BornSz (G BodyBig))
  (Utilities|Casting|CastToBP_ProtoSoul_SC :Object Chosen
    (:then
      (S BornSz (Class|BPProtoSoulSC|GetSize _asbp_proto_soul_sc)))))

;;@ BornObra
(fn BornObra (Chosen)
  (CallFunction|SoulLook :Chosen Chosen)
  (CallFunction|BornObraSize :Chosen Chosen)
  (S Tgt Chosen)
  (bind o (Transformation|GetActorLocation Chosen))
  (bind sz (* (Math|Float|Max(Float) (G BornSz) 0.01) (.x (Transformation|GetActorScale3D Chosen))))
  (bind fit (Math|Float|Max(Float) (G HallRingFit) 0.05))
  (bind bb (Math|Float|Max(Float) (* (G BodyBig) (G BigScale)) 0.01))
  (bind rs (/ (* fit sz) bb))
  (CallFunction|Place :Loc o :Rot (Math|Rotator|FindLookatRotation o (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) :S rs :Bd (/ bb fit))
  (S RingS 0.001)
  (S HudLook false)
  (S Mode 1)
  (S OT 0.0)
  (S P0 (Transformation|GetActorTransform self))
  (S B0 (G CurB))
  (S Busy true)
  (S P0Set false)
  (Rendering|SetActorHiddenInGame self false)
  (Rendering|SetActorHiddenInGame Chosen true)
  (CallFunction|Snd :Sound (G SndBorn))
  (Development|PrintString (Utilities|String|Append "SOUL6 BornObra S=" (Utilities|String|ToString(Float) rs)) :bPrintToScreen false))
