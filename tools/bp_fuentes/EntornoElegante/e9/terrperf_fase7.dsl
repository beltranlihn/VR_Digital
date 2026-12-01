;; E9 - BP_ElegTerrPerf_SC: 7 fases (agrega todo_frente). Funciones NUEVAS (grafos vacios) + cirugia en ApplyPh
;; (cambiar las llamadas Face/TerrVis/PrintPh por Face2/TerrVis2/PrintPh2) y NPhases = 7 (CDO e instancia).
;; Fases: 0 nuevo_frente · 1 viejo_frente · 2 sin_terreno_frente · 3 nuevo_atras · 4 viejo_atras · 5 sin_terreno_atras · 6 todo_frente
(fn Face2 ()
  (bind _ph (Variables|Perf|GetPhase))
  (bind _tgt (select (and (>= _ph 3) (<= _ph 5)) 180.0 0.0))
  (bind _pawn (Game|GetPlayerPawn 0))
  (bind _cr (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0)))
  (bind _pr (Transformation|GetActorRotation _pawn))
  (Transformation|SetActorRotation _pawn (Math|Rotator|MakeRotator 0.0 0.0 (+ (.yaw _pr) (- _tgt (.yaw _cr)))) false))

(fn TerrVis2 ()
  (bind _ph (Variables|Perf|GetPhase))
  (bind _old (or (== _ph 1) (== _ph 4)))
  (bind _new (or (or (== _ph 0) (== _ph 3)) (== _ph 6)))
  (bind _todo (== _ph 6))
  (bind _ent (Actor|GetActorOfClass "/Game/SoulCharger/EntornoElegante/Blueprints/BP_EntornoElegante_SC.BP_EntornoElegante_SC_C"))
  (for _c (Actor|GetComponentsByClass _ent "/Script/Engine.PrimitiveComponent")
    (if (Utilities|String|StartsWith (Utilities|GetObjectName _c) "GroundS")
      (Rendering|SetVisibility _c _new true)
      (elif (Utilities|String|StartsWith (Utilities|GetObjectName _c) "Ground")
        (Rendering|SetVisibility _c _old true))
      (elif (Utilities|String|StartsWith (Utilities|GetObjectName _c) "Motes")
        (Rendering|SetVisibility _c _todo true)))))

(fn PrintPh2 ()
  (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Perf|GetPhase)
    (:0 (Development|PrintString "MBPERF fase=nuevo_frente" false))
    (:1 (Development|PrintString "MBPERF fase=viejo_frente" false))
    (:2 (Development|PrintString "MBPERF fase=sin_terreno_frente" false))
    (:3 (Development|PrintString "MBPERF fase=nuevo_atras" false))
    (:4 (Development|PrintString "MBPERF fase=viejo_atras" false))
    (:5 (Development|PrintString "MBPERF fase=sin_terreno_atras" false))
    (:6 (Development|PrintString "MBPERF fase=todo_frente" false))))
;; Metaball: antes de escribir, mirar en PIE como lo muestra su BP (BP_BreathBlobMesh_SC, del otro agente) y si se ve
;; solo en el nivel; en las fases de terreno se deja como este (constante, se cancela al restar sin_terreno).
