;; Size de la elegida (BP_ProtoSoul_SC) a BornSz, con el cast de SoulLook (un cast es multi-exec: va solo y al final).
;; Si el cast falla queda BodyBig (anillo a la escala del actor).
(fn BornObraSize (Chosen)
  (Variables|Z-Estado|SetBornSz (Variables|2-Perillas|GetBodyBig))
  (Utilities|Casting|CastToBP_ProtoSoul_SC :Object Chosen
    (:then
      (Variables|Z-Estado|SetBornSz (Class|BPProtoSoulSC|GetSize _asbp_proto_soul_sc)))))
