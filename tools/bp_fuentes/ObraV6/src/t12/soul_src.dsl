;; soul_src.dsl (T12, 2026-11-21) - BP_SoulV6_SC: el alma de la V6 (PLAN-DESARROLLO-V6 §1.5). Lo expande gen_soul_dsl.py:
;; (G X) (S X v) variable propia · (AR X i) (WR X i v) arreglo · (C X) componente · (P Fila) (PA Fila i) Partitura V6 ·
;; @CAM / @CAMROT camara del jugador · @ORDER(n) = nueva orden (Mode n, OT 0, P0 = pose actual, bBusy, visible).
;; Ley de movimiento: ninguna orden asigna una pose; cada una guarda P0 y avanza un parametro (Ease) hacia un destino que se
;; vuelve a leer cada cuadro (HudXf sigue a la cabeza). Los tiempos salen TODOS de DA_Partitura_V6 (solo la voz FinalVoice
;; marca la espera entre el estallido y el desprendimiento del anillo, "fin de V6_61").
;; Literales a funciones PROPIAS no se pasan nunca (el DSL los pierde): solo valores cableados.

;;@ SoulBoot
;; arranque: cavidades en 0, estado, HUD por clase, parametros fijos de halo / destellos / esencia / estela, perillas de aspecto
(fn SoulBoot ()
  (Utilities|Array|Clear (G CavOn))
  (for i (range 5)
    (Utilities|Array|Add (G CavOn) 0.0))
  (S Mode 0)
  (S Busy false)
  (S PopT -1.0)
  (S BlinkT -1.0)
  (S RingS 1.0)
  (S HudLook false)
  (S Away false)
  (S CurB (G BodyBig))
  (S Hud (Actor|GetActorOfClass "/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD3D_SC.BP_SoulHUD3D_SC_C"))
  (Rendering|SetActorHiddenInGame self true)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "Inner" 0.4)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "Amount" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Radius" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Width" 0.45)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Fill" 0.6)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Flicker" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Amount" 0.0)
  (Rendering|Material|SetVectorParameterValueonMaterials (C PopCore) "Color" (Math|Vector|MakeVector 1.0 0.82 0.62))
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Radius" 0.9)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Width" 0.05)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Fill" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Flicker" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Amount" 0.0)
  (Rendering|Material|SetVectorParameterValueonMaterials (C PopWave) "Color" (Math|Vector|MakeVector 1.0 0.8 0.6))
  (if (> (G HaloSat) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "HaloSat" (G HaloSat)))
  (if (> (G HaloGlow) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "HaloGlow" (G HaloGlow)))
  (if (> (G HaloOpacity) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "HaloMaxOpacity" (G HaloOpacity)))
  (if (> (G LookFresnel) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyN) "FresnelPower" (G LookFresnel))
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyH) "FresnelPower" (G LookFresnel)))
  (if (> (G LookEdge) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyN) "EdgeIntensity" (G LookEdge))
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyH) "EdgeIntensity" (G LookEdge)))
  (if (> (G LookBright) 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyN) "Brightness" (G LookBright))
    (Rendering|Material|SetScalarParameterValueonMaterials (C BodyH) "Brightness" (G LookBright)))
  @EACH Essence Trail
  (Niagara|SetNiagaraVariable(Float) $c "Push" (G EssPush))
  (Niagara|SetNiagaraVariable(Float) $c "Pull" 0.0)
  (Niagara|SetNiagaraVariable(Float) $c "Radius" (G EssRadius))
  (Niagara|SetNiagaraVariable(Float) $c "Noise" (G EssNoise))
  (Niagara|SetNiagaraVariable(Float) $c "Life" (Math|Float|Max(Float) (G EssLife) 0.2))
  (Niagara|SetNiagaraVariable(Float) $c "Fade" 1.0)
  (Niagara|SetNiagaraVariable(Float) $c "SizeMin" (G EssSize))
  (Niagara|SetNiagaraVariable(Float) $c "SizeMax" (* 2.0 (G EssSize)))
  (Niagara|SetNiagaraVariable(Float) $c "SpawnRate" 0.0)
  @END
  (Development|PrintString "SOUL6 boot" :bPrintToScreen false))

;;@ SoulLook
;; el aspecto del alma elegida (los 4 colores de ApplySoulLook de la Obra) en los dos cuerpos y en la ameba del HUD
(fn SoulLook (Chosen)
  (Utilities|Casting|CastToBP_ProtoSoul_SC :Object Chosen
    (:then
      (S CoreC (Class|BPProtoSoulSC|GetCoreColor _asbp_proto_soul_sc))
      (S EdgeC (Class|BPProtoSoulSC|GetEdgeColor _asbp_proto_soul_sc))
      (S GradA (Class|BPProtoSoulSC|GetGradColorA _asbp_proto_soul_sc))
      (S GradB (Class|BPProtoSoulSC|GetGradColorB _asbp_proto_soul_sc))
      (S LookSet true)
      @EACH BodyN BodyH
      (Rendering|Material|SetVectorParameterValueonMaterials $c "CoreColor" (Math|Conversions|ToVector(LinearColor) (G CoreC)))
      (Rendering|Material|SetVectorParameterValueonMaterials $c "EdgeColor" (Math|Conversions|ToVector(LinearColor) (G EdgeC)))
      (Rendering|Material|SetVectorParameterValueonMaterials $c "GradColorA" (Math|Conversions|ToVector(LinearColor) (G GradA)))
      (Rendering|Material|SetVectorParameterValueonMaterials $c "GradColorB" (Math|Conversions|ToVector(LinearColor) (G GradB)))
      @END
      (Utilities|IsValid (G Hud)
        (:"Is Valid"
          (bind hm (Utilities|Casting|CastToMeshComponent (Actor|GetComponentbyClass (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetRingSoul (G Hud))) "/Script/Engine.MeshComponent")))
          (Rendering|Material|SetVectorParameterValueonMaterials hm "CoreColor" (Math|Conversions|ToVector(LinearColor) (G CoreC)))
          (Rendering|Material|SetVectorParameterValueonMaterials hm "EdgeColor" (Math|Conversions|ToVector(LinearColor) (G EdgeC)))
          (Rendering|Material|SetVectorParameterValueonMaterials hm "GradColorA" (Math|Conversions|ToVector(LinearColor) (G GradA)))
          (Rendering|Material|SetVectorParameterValueonMaterials hm "GradColorB" (Math|Conversions|ToVector(LinearColor) (G GradB))))))))

;;@ Born
;; Hall: aparece sobre el alma elegida, a su tamano (bounds), y la oculta en el mismo cuadro; el anillo se forma (Hall_AnilloForma)
(fn Born (Chosen)
  (CallFunction|SoulLook :Chosen Chosen)
  (S Tgt Chosen)
  (bind (o e) (Collision|GetActorBounds Chosen false))
  (bind d (* 2.0 (Math|Float|Max(Float) (.x e) (Math|Float|Max(Float) (.y e) (.z e)))))
  (CallFunction|Place :Loc o :Rot (Math|Rotator|FindLookatRotation o @CAM) :S (/ (/ d 100.0) (Math|Float|Max(Float) (G BodyBig) 0.01)) :Bd (G BodyBig))
  (S RingS 0.001)
  (S HudLook false)
  @ORDER(1)
  (Rendering|SetActorHiddenInGame Chosen true)
  (CallFunction|Snd :Sound (G SndBorn))
  (Development|PrintString "SOUL6 Born" :bPrintToScreen false))

;;@ Blink
;; parpadea la cavidad Cav (5 = todas) durante Hall_Parpadeo
(fn Blink (Cav)
  (S BlinkK Cav)
  (S BlinkT 0.0))

;;@ GoHud
;; vuela al lugar de la ameba del HUD achicandose (Hud_Vuelo); el HUD esconde los suyos mientras tanto; al llegar, rebote y relevo
(fn GoHud ()
  (CallFunction|HudOut)
  @ORDER(3)
  (CallFunction|Snd :Sound (G SndHud))
  (Development|PrintString "SOUL6 GoHud" :bPrintToScreen false))

;;@ Charge
;; relevo en el HUD (mismo cuadro, lugar, tamano y material) -> aviso -> vuelo al TP -> llenado -> asiento -> vuelta -> nido
(fn Charge (Stage Target Color)
  (S K Stage)
  (S TP Target)
  (S Col Color)
  (S Fill 0.0)
  (bind hp (CallFunction|HudXf))
  (CallFunction|HudOut)
  (CallFunction|Place :Loc (.location hp) :Rot (.rotation hp) :S (.x (.scale hp)) :Bd (G HudRatio))
  (S RingS 1.0)
  (S Spin 0.0)
  (S HudLook true)
  @ORDER(5)
  (Development|PrintString (Utilities|String|Append "SOUL6 Charge K=" (Utilities|String|ToString(Integer) Stage)) :bPrintToScreen false))

;;@ FinalCharge
;; la quinta carga: relevo -> vuelo -> llenado -> giro creciente -> estallido -> (la voz) -> el anillo se desprende -> libre
(fn FinalCharge (Target)
  (S K 4)
  (S TP Target)
  (S Col (AR TestCols 4))
  (S Fill 0.0)
  (bind hp (CallFunction|HudXf))
  (CallFunction|HudOut)
  (CallFunction|Place :Loc (.location hp) :Rot (.rotation hp) :S (.x (.scale hp)) :Bd (G HudRatio))
  (S RingS 1.0)
  (S Spin 0.0)
  (S SpinV 0.0)
  (S HudLook true)
  @ORDER(6)
  (Development|PrintString "SOUL6 FinalCharge" :bPrintToScreen false))

;;@ Depart
;; anticipo (Final_Anticipo) y despues va pegada a la camara, adelante y arriba, meciendose, con estela
(fn Depart ()
  @ORDER(8)
  (S Busy false)
  (Development|PrintString "SOUL6 Depart" :bPrintToScreen false))

;;@ Follow
(fn Follow (Target)
  (S Tgt Target)
  @ORDER(9)
  (S Busy false)
  (Development|PrintString "SOUL6 Follow" :bPrintToScreen false))

;;@ RestAt
(fn RestAt (Target)
  (S TP Target)
  @ORDER(10)
  (Development|PrintString "SOUL6 RestAt" :bPrintToScreen false))

;;@ ToConst
(fn ToConst (Target)
  (S TP Target)
  @ORDER(11)
  (Development|PrintString "SOUL6 ToConst" :bPrintToScreen false))

;;@ KeepTo
(fn KeepTo (Camera)
  (S Tgt Camera)
  @ORDER(12)
  (Development|PrintString "SOUL6 KeepTo" :bPrintToScreen false))

;;@ HudXf
;; la pose de mundo del anillo del HUD EN REPOSO (su transform relativa guardada sobre el padre vivo: sigue a la cabeza aunque el
;; anillo del HUD este achicado). Sin HUD: 40 cm al frente y 15 abajo de la camara.
(fn HudXf ()
  (Utilities|IsValid (G Hud)
    (:"Is Valid"
      (bind ring (Class|BPSoulHUD3DSC|GetRing (G Hud)))
      (if (not (G Away))
        (S HudRest (Transformation|GetRelativeTransform ring))
        (S HudRatio (/ (.x (Transformation|GetWorldScale (Utilities|Casting|CastToSceneComponent (Actor|GetComponentbyClass (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetRingSoul (G Hud))) "/Script/Engine.StaticMeshComponent")))) (Math|Float|Max(Float) (.x (Transformation|GetWorldScale ring)) 0.00001))))
      (return (Math|Transform|ComposeTransforms (G HudRest) (Transformation|GetWorldTransform (Transformation|GetAttachParent ring)))))
    (:"Is Not Valid"
      (bind cl @CAM)
      (bind fw (Math|Vector|GetForwardVector @CAMROT))
      (bind pl (+ cl (+ (* fw 40.0) (Math|Vector|MakeVector 0.0 0.0 -15.0))))
      (return (Math|Transform|MakeTransform :Location pl :Rotation (Math|Rotator|FindLookatRotation pl cl) :Scale (Math|Vector|MakeVector 0.05 0.05 0.05))))))

;;@ BigXf
;; la pose grande: en el TP, mirando a la camara, a la escala del TP x BigScale. Sin TP: 2,5 m al frente.
(fn BigXf (Target)
  (Utilities|IsValid Target
    (:"Is Valid"
      (bind l (Transformation|GetActorLocation Target))
      (bind s (* (.x (Transformation|GetActorScale3D Target)) (G BigScale)))
      (return (Math|Transform|MakeTransform :Location l :Rotation (Math|Rotator|FindLookatRotation l @CAM) :Scale (Math|Vector|MakeVector s s s))))
    (:"Is Not Valid"
      (bind cl @CAM)
      (bind pl (+ cl (* (Math|Vector|GetForwardVector @CAMROT) 250.0)))
      (return (Math|Transform|MakeTransform :Location pl :Rotation (Math|Rotator|FindLookatRotation pl cl) :Scale (Math|Vector|MakeVector (G BigScale) (G BigScale) (G BigScale)))))))

;;@ HudOut
;; el HUD esconde su anillo y su ameba (a escala 0,001: su SyncEntrance reescribe la visibilidad, no la escala) y guarda el reposo
(fn HudOut ()
  (if (not (G Away))
    (CallFunction|HudXf)
    (S Away true)
    (Utilities|IsValid (G Hud)
      (:"Is Valid"
        (bind rs (Class|BPSoulHUD3DSC|GetRingSoul (G Hud)))
        (S HudSoulRest (.scale (Transformation|GetRelativeTransform rs)))
        (Transformation|SetRelativeScale3D (Class|BPSoulHUD3DSC|GetRing (G Hud)) (* (.scale (G HudRest)) 0.001))
        (Transformation|SetRelativeScale3D rs (* (G HudSoulRest) 0.001))))))

;;@ HudIn
(fn HudIn ()
  (if (G Away)
    (S Away false)
    (Utilities|IsValid (G Hud)
      (:"Is Valid"
        (Transformation|SetRelativeScale3D (Class|BPSoulHUD3DSC|GetRing (G Hud)) (.scale (G HudRest)))
        (Transformation|SetRelativeScale3D (Class|BPSoulHUD3DSC|GetRingSoul (G Hud)) (G HudSoulRest))))))

;;@ Place
;; la UNICA que escribe la pose del actor (el cuerpo lo escala SoulPush con CurB)
(fn Place (Loc Rot S Bd)
  (Transformation|SetActorLocationAndRotation self Loc Rot false true)
  (Transformation|SetActorScale3D self (Math|Vector|MakeVector S S S))
  (S CurS S)
  (S CurB Bd))

;;@ Fly
;; de A a Bx con U en 0..1: posicion lineal con arco ArcCm hacia arriba, giro por el camino corto, escala exponencial, cuerpo lineal
(fn Fly (A Bx U BA BB)
  (bind la (.location A))
  (bind sa (Math|Float|Max(Float) (.x (.scale A)) 0.0001))
  (bind sb (Math|Float|Max(Float) (.x (.scale Bx)) 0.0001))
  (CallFunction|Place :Loc (+ (+ la (* (- (.location Bx) la) U)) (Math|Vector|MakeVector 0.0 0.0 (* (G ArcCm) (Math|Trig|Sin(Radians) (* U 3.14159))))) :Rot (Math|Rotator|Lerp(Rotator) (.rotation A) (.rotation Bx) U true) :S (* sa (Math|Float|Power (/ sb sa) U)) :Bd (+ BA (* (- BB BA) U))))

;;@ Crossed
(fn Crossed (At)
  (return (and (>= (G OT) At) (< (- (G OT) (G LastDt)) At))))

;;@ EaseT
(fn EaseT (A Dur)
  (return (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- (G OT) A) (Math|Float|Max(Float) Dur 0.001)) 0.0 1.0) 2.0)))

;;@ Snd
(fn Snd (Sound)
  (Utilities|IsValid Sound
    (:"Is Valid"
      (Audio|PlaySound2D Sound))))

;;@ RingStep
;; los dos anillos propios (normal / HUD, uno visible segun HudLook) y el del HUD: escala, giro y las 5 cavidades
(fn RingStep ()
  (bind hl (G HudLook))
  (bind rs (G RingS))
  (bind vis (> rs 0.002))
  (bind sv (Math|Vector|MakeVector rs rs rs))
  (bind rr (Math|Rotator|MakeRotator (G Spin) 0.0 0.0))
  (Rendering|SetVisibility (C RingN) (and vis (not hl)) false)
  (Rendering|SetVisibility (C RingH) (and vis hl) false)
  (Transformation|SetRelativeScale3D (C RingN) sv)
  (Transformation|SetRelativeScale3D (C RingH) sv)
  (Transformation|SetRelativeRotation (C RingN) rr false true)
  (Transformation|SetRelativeRotation (C RingH) rr false true)
  @CAVSET
  (Utilities|IsValid (G Hud)
    (:"Is Valid"
      (bind hr (Class|BPSoulHUD3DSC|GetRing (G Hud)))
      @CAVHUD)))

;;@ SoulPush
;; los dos cuerpos: visible el del material del momento, escala (con respiracion en reposo) y FloatScale con el tamano de mundo
(fn SoulPush ()
  (bind hl (G HudLook))
  (bind m (G Mode))
  (bind br (select (or (== m 2) (or (== m 7) (== m 10))) (+ 1.0 (* 0.03 (Math|Trig|Sin(Radians) (* (G Clock) 1.6)))) 1.0))
  (bind b (* (G CurB) br))
  (bind bv (Math|Vector|MakeVector b b b))
  (bind fs (Math|Float|MapRangeClamped (* (G CurB) (G CurS)) 0.0066 0.3 0.05 0.5))
  (Rendering|SetVisibility (C BodyN) (not hl) false)
  (Rendering|SetVisibility (C BodyH) hl false)
  (Transformation|SetRelativeScale3D (C BodyN) bv)
  (Transformation|SetRelativeScale3D (C BodyH) bv)
  (Rendering|Material|SetScalarParameterValueonMaterials (C BodyN) "FloatScale" fs)
  (Rendering|Material|SetScalarParameterValueonMaterials (C BodyH) "FloatScale" fs))

;;@ SoulStep
(fn SoulStep (Dt)
  (S LastDt Dt)
  (S OT (+ (G OT) Dt))
  (S Clock (+ (G Clock) Dt))
  (S CamXf (Math|Transform|MakeTransform :Location @CAM :Rotation @CAMROT))
  (S EssOn 0.0)
  (S TrailOn 0.0)
  (S Haptic 0.0)
  (S HaloAmt 0.0)
  (if (>= (G BlinkT) 0.0)
    (S BlinkT (+ (G BlinkT) Dt))
    (if (> (G BlinkT) (P HallParpadeo))
      (S BlinkT -1.0)))
  (if (or (== (G Mode) 5) (== (G Mode) 6))
    (CallFunction|ChargeStep))
  (if (and (!= (G Mode) 5) (!= (G Mode) 6))
    (CallFunction|MoveStep :Dt Dt)))

;;@ ChargeStep
;; t1 fin del aviso · t2 llegada al TP · t3 cavidad llena · t4 fin del asiento · t5 de vuelta en el HUD · t6 fin del nido.
;; Final (Mode 6): t3 + Final_Giro = estallido (f4) · + la voz FinalVoice = se desprende el anillo (f5) · + Final_AnilloSuelta (f6) ·
;; + Final_Pausa = libre (f7).
(fn ChargeStep ()
  (bind fin (== (G Mode) 6))
  (bind t (G OT))
  (bind a (P CargaAviso))
  (bind t2 (+ a (P CargaVuelo)))
  (bind d (PA CargaDur (G K)))
  (bind t3 (+ t2 d))
  (bind t4 (+ t3 (P CargaAsienta)))
  (bind t5 (+ t4 (P CargaVuelta)))
  (bind t6 (+ t5 (P CargaNido)))
  (bind f4 (+ t3 (P FinalGiro)))
  (bind f5 (+ f4 (Class|SoundBase|GetDuration (G FinalVoice))))
  (bind f6 (+ f5 (P FinalAnilloSuelta)))
  (bind f7 (+ f6 (P FinalPausa)))
  (bind hp (CallFunction|HudXf))
  (bind bp (CallFunction|BigXf :Target (G TP)))
  (bind hb (G HudRatio))
  (bind bb (G BodyBig))
  (if (< t a)
    (bind tr (* (G TrembleCm) (Math|Float|MapRangeClamped t 0.0 a 0.3 1.0)))
    (CallFunction|Place :Loc (+ (.location hp) (Math|Vector|MakeVector 0.0 (* tr (Math|Trig|Sin(Radians) (* t 97.0))) (* tr (Math|Trig|Sin(Radians) (+ (* t 83.0) 1.7))))) :Rot (.rotation hp) :S (.x (.scale hp)) :Bd hb)
    (S Haptic (Math|Float|Lerp 0.1 0.7 (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) a 0.01)) 0.0 1.0)))
    (elif (< t t2)
      (if (not (G P0Set))
        (S P0 hp)
        (S P0Set true)
        (CallFunction|Snd :Sound (G SndOut)))
      (bind u (CallFunction|EaseT :A a :Dur (P CargaVuelo)))
      (S HudLook (< u 0.5))
      (CallFunction|Fly :A (G P0) :Bx bp :U u :BA hb :BB bb)
      (S Haptic (select (< (- t a) 0.09) 1.0 0.0))
      (elif (< t t3)
        (if (CallFunction|Crossed :At t2)
          (S PopT 0.0)
          (S PopK 1.0)
          (CallFunction|Snd :Sound (G SndFill)))
        (S P0Set false)
        (S HudLook false)
        (bind x (Math|Float|Clamp(Float) (/ (- t t2) (Math|Float|Max(Float) d 0.01)) 0.0 1.0))
        (S Fill (* x (* x (- 3.0 (* 2.0 x)))))
        (S EssOn 1.0)
        (S HaloAmt (* (Math|Float|MapRangeClamped x 0.0 0.15 0.0 1.0) (select fin 1.0 (Math|Float|MapRangeClamped x 0.85 1.0 1.0 0.0))))
        (S Haptic (+ 0.15 (* 0.25 x)))
        (CallFunction|Place :Loc (.location bp) :Rot (.rotation bp) :S (.x (.scale bp)) :Bd bb)
        (else
          (if (CallFunction|Crossed :At t3)
            (WR CavOn (G K) 1.0)
            (S Fill 0.0)
            (CallFunction|Snd :Sound (select fin (G SndFinal) (G SndSet)))
            (S PopT 0.0)
            (S PopK 0.6))
          (if fin
            (CallFunction|FinalStep :T t :T3 t3 :F4 f4 :F5 f5 :F6 f6 :F7 f7 :Bp bp)
            (else
              (CallFunction|BackStep :T t :T3 t3 :T4 t4 :T5 t5 :T6 t6 :Bp bp :Hp hp))))))))

;;@ BackStep
;; carga comun despues de llenar: asiento (pulso), vuelta al HUD (destino vivo), nido (rebote) y relevo al HUD
(fn BackStep (T T3 T4 T5 T6 Bp Hp)
  (bind hb (G HudRatio))
  (bind bb (G BodyBig))
  (if (< T T4)
    (bind x (Math|Float|Clamp(Float) (/ (- T T3) (Math|Float|Max(Float) (- T4 T3) 0.01)) 0.0 1.0))
    (CallFunction|Place :Loc (.location Bp) :Rot (.rotation Bp) :S (* (.x (.scale Bp)) (+ 1.0 (* 0.06 (Math|Trig|Sin(Radians) (* x 3.14159))))) :Bd bb)
    (S Haptic (select (< (- T T3) 0.1) 0.5 0.0))
    (S HaloAmt (- 1.0 x))
    (elif (< T T5)
      (if (not (G P0Set))
        (S P0 (Transformation|GetActorTransform self))
        (S P0Set true)
        (CallFunction|Snd :Sound (G SndBack)))
      (bind u (CallFunction|EaseT :A T4 :Dur (- T5 T4)))
      (S HudLook (> u 0.5))
      (CallFunction|Fly :A (G P0) :Bx Hp :U u :BA bb :BB hb)
      (elif (< T T6)
        (bind y (Math|Float|Clamp(Float) (/ (- T T5) (Math|Float|Max(Float) (- T6 T5) 0.01)) 0.0 1.0))
        (S HudLook true)
        (CallFunction|Place :Loc (.location Hp) :Rot (.rotation Hp) :S (* (.x (.scale Hp)) (+ 1.0 (* 0.12 (* (Math|Trig|Sin(Radians) (* y 3.14159)) (- 1.0 y))))) :Bd hb)
        (S Haptic (select (< (- T T5) 0.05) 0.5 0.0))
        (else
          (CallFunction|HudIn)
          (Rendering|SetActorHiddenInGame self true)
          (S Mode 4)
          (S Busy false)
          (S HudLook true)
          (Development|PrintString "SOUL6 nested" :bPrintToScreen false))))))

;;@ FinalStep
;; carga final despues de llenar la quinta: giro creciente con halo y vibracion -> estallido -> la voz -> el anillo se abre y se
;; deshace -> pausa -> libre (Mode 7)
(fn FinalStep (T T3 F4 F5 F6 F7 Bp)
  (CallFunction|Place :Loc (.location Bp) :Rot (.rotation Bp) :S (.x (.scale Bp)) :Bd (G BodyBig))
  (S HudLook false)
  (S Spin (+ (G Spin) (* (G SpinV) (G LastDt))))
  (if (< T F4)
    (bind x (Math|Float|Clamp(Float) (/ (- T T3) (Math|Float|Max(Float) (- F4 T3) 0.01)) 0.0 1.0))
    (S SpinV (* 900.0 (* x x)))
    (S HaloAmt (+ 0.5 (* 0.5 x)))
    (S Haptic (+ 0.2 (* 0.6 x)))
    (elif (< T F5)
      (if (CallFunction|Crossed :At F4)
        (S PopT 0.0)
        (S PopK 4.0)
        (CallFunction|Snd :Sound (G SndBurst)))
      (S SpinV (Math|Interpolation|FInterpTo (G SpinV) 120.0 (G LastDt) 1.5))
      (S HaloAmt (Math|Float|MapRangeClamped T F4 F5 1.0 0.3))
      (S Haptic (select (< (- T F4) 0.15) 1.0 0.0))
      (elif (< T F6)
        (if (CallFunction|Crossed :At F5)
          (S PopT 0.0)
          (S PopK 2.0)
          (CallFunction|Snd :Sound (G SndRelease)))
        (bind y (Math|Float|Clamp(Float) (/ (- T F5) (Math|Float|Max(Float) (- F6 F5) 0.01)) 0.0 1.0))
        (S RingS (Math|Float|Max(Float) (* (+ 1.0 (* 0.8 y)) (- 1.0 (* y y))) 0.001))
        (S HaloAmt (* 0.3 (- 1.0 y)))
        (elif (< T F7)
          (S RingS 0.001)
          (else
            (S RingS 0.001)
            (S Mode 7)
            (S OT 0.0)
            (S Busy false)
            (Development|PrintString "SOUL6 free" :bPrintToScreen false)))))))

;;@ MoveStep
;; las ordenes que no son cargas: 1 nacer · 3 al HUD · 8 cometa · 9 seguir · 10 posarse · 11 constelacion · 12 al pecho
(fn MoveStep (Dt)
  (bind m (G Mode))
  (bind t (G OT))
  (bind cl @CAM)
  (if (== m 1)
    (bind x (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) (P HallAnilloForma) 0.01)) 0.0 1.0))
    (S RingS (Math|Float|Max(Float) (- 1.0 (* (- 1.0 x) (* (- 1.0 x) (- 1.0 x)))) 0.001))
    (if (>= x 1.0)
      (S Mode 2)
      (S Busy false)))
  (if (== m 3)
    (bind hp (CallFunction|HudXf))
    (bind u (CallFunction|EaseT :A 0.0 :Dur (P HudVuelo)))
    (bind hb (G HudRatio))
    (S HudLook (> u 0.5))
    (if (< t (P HudVuelo))
      (CallFunction|Fly :A (G P0) :Bx hp :U u :BA (G B0) :BB hb)
      (elif (< t (+ (P HudVuelo) (P CargaNido)))
        (bind y (Math|Float|Clamp(Float) (/ (- t (P HudVuelo)) (Math|Float|Max(Float) (P CargaNido) 0.01)) 0.0 1.0))
        (CallFunction|Place :Loc (.location hp) :Rot (.rotation hp) :S (* (.x (.scale hp)) (+ 1.0 (* 0.12 (* (Math|Trig|Sin(Radians) (* y 3.14159)) (- 1.0 y))))) :Bd hb)
        (else
          (CallFunction|HudIn)
          (Rendering|SetActorHiddenInGame self true)
          (S Mode 4)
          (S Busy false)
          (Development|PrintString "SOUL6 nested" :bPrintToScreen false)))))
  (if (or (== m 8) (== m 9))
    (S TrailOn 1.0)
    (bind fw (Math|Vector|GetForwardVector @CAMROT))
    (bind rt (Math|Vector|GetRightVector @CAMROT))
    (bind ck (+ (+ cl (+ (* fw (G CamFwd)) (Math|Vector|MakeVector 0.0 0.0 (G CamUp)))) (+ (* rt (* (G CamSway) (Math|Trig|Sin(Radians) (* (G Clock) 0.7)))) (Math|Vector|MakeVector 0.0 0.0 (* 0.3 (* (G CamSway) (Math|Trig|Sin(Radians) (* (G Clock) 1.1))))))))
    (if (== m 9)
      (S Vel (Transformation|GetActorLocation (G Tgt))))
    (bind tg (select (== m 8) ck (G Vel)))
    (bind lc (Transformation|GetActorLocation self))
    (bind dv (- tg lc))
    (bind ds (Math|Vector|VectorLength dv))
    (bind sp (Math|Float|Max(Float) (* (G FollowK) (Math|Float|Sqrt ds)) (G FollowMin)))
    (bind nl (+ lc (* (Math|Vector|Normalize dv) (Math|Float|Min(Float) (* sp Dt) ds))))
    (bind s0 (.x (.scale (G P0))))
    (bind ant (P FinalAnticipo))
    (bind q (select (and (== m 8) (< t (* 2.0 ant))) (- 1.0 (* 0.15 (Math|Trig|Sin(Radians) (* 1.5708 (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) ant 0.01)) 0.0 2.0))))) 1.0))
    (bind go (or (== m 9) (>= t ant)))
    (CallFunction|Place :Loc (select go nl lc) :Rot (Math|Rotator|FindLookatRotation lc cl) :S (* s0 q) :Bd (G CurB)))
  (if (or (== m 10) (== m 11))
    (bind dur (select (== m 10) (P ResAlmaPosa) (P ConstAlmaLlega)))
    (bind u (CallFunction|EaseT :A 0.0 :Dur dur))
    (bind tl (Transformation|GetActorLocation (G TP)))
    (bind ts (select (== m 10) (G RestS) (.x (.scale (G P0)))))
    (CallFunction|Fly :A (G P0) :Bx (Math|Transform|MakeTransform :Location tl :Rotation (Math|Rotator|FindLookatRotation tl cl) :Scale (Math|Vector|MakeVector ts ts ts)) :U u :BA (G B0) :BB (G BodyBig))
    (S TrailOn (select (< u 0.9) 1.0 0.0))
    (if (and (>= u 1.0) (G Busy))
      (S Busy false)))
  (if (== m 12)
    (bind u (CallFunction|EaseT :A 0.0 :Dur (P CompGuarda)))
    (bind fw (Math|Vector|GetForwardVector @CAMROT))
    (bind ch (+ cl (+ (* fw 20.0) (Math|Vector|MakeVector 0.0 0.0 -35.0))))
    (CallFunction|Fly :A (G P0) :Bx (Math|Transform|MakeTransform :Location ch :Rotation (Math|Rotator|FindLookatRotation ch cl) :Scale (Math|Vector|MakeVector 0.0005 0.0005 0.0005)) :U u :BA (G B0) :BB (G B0))
    (S Haptic (select (>= u 1.0) 0.8 0.0))
    (if (>= t (+ (P CompGuarda) 0.15))
      (Rendering|SetActorHiddenInGame self true)
      (S Mode 0)
      (S Busy false)
      (Development|PrintString "SOUL6 kept" :bPrintToScreen false))))

;;@ FxStep
;; destellos (PopT), halo (HaloAmt), esencia que fluye a la cavidad (EssOn), estela (TrailOn) y vibracion (Haptic)
(fn FxStep (Dt)
  (if (>= (G PopT) 0.0)
    (S PopT (+ (G PopT) Dt))
    (if (> (G PopT) 0.6)
      (S PopT -1.0)))
  (bind on (>= (G PopT) 0.0))
  (bind x (Math|Float|Clamp(Float) (/ (G PopT) 0.6) 0.0 1.0))
  (bind pk (G PopK))
  (bind cs (* pk (+ 0.3 (* 0.6 x))))
  (bind ws (* pk (+ 0.4 (* 1.6 x))))
  (Rendering|SetVisibility (C PopCore) on false)
  (Rendering|SetVisibility (C PopWave) on false)
  (Transformation|SetRelativeScale3D (C PopCore) (Math|Vector|MakeVector cs cs cs))
  (Transformation|SetRelativeScale3D (C PopWave) (Math|Vector|MakeVector ws ws ws))
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopCore) "Amount" (select on (* 1.2 (* (- 1.0 x) (- 1.0 x))) 0.0))
  (Rendering|Material|SetScalarParameterValueonMaterials (C PopWave) "Amount" (select on (* 0.8 (- 1.0 x)) 0.0))
  (bind ha (G HaloAmt))
  (Rendering|SetVisibility (C Halo) (> ha 0.001) false)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Halo) "Amount" ha)
  (Rendering|Material|SetVectorParameterValueonMaterials (C Halo) "Color" (Math|Conversions|ToVector(LinearColor) (G Col)))
  (bind lc (Transformation|GetActorLocation self))
  (bind w (Math|Float|Fraction (/ (G OT) (Math|Float|Max(Float) (G EssLoop) 0.1))))
  (bind src (+ lc (* (Math|Vector|Normalize (- lc @CAM)) (* (G EssFrom) (Math|Float|Max(Float) (G CurS) 0.3)))))
  (bind mid (+ (* (+ src lc) 0.5) (Math|Vector|MakeVector 0.0 0.0 40.0)))
  (bind ww (* w w))
  (bind eon (> (G EssOn) 0.5))
  (Transformation|SetWorldLocation (C Essence) (+ (+ (* src (* (- 1.0 ww) (- 1.0 ww))) (* mid (* 2.0 (* ww (- 1.0 ww))))) (* lc (* ww ww))) false true)
  (Niagara|SetNiagaraVariable(Position) (C Essence) "Target" lc)
  (Niagara|SetNiagaraVariable(Float) (C Essence) "SpawnRate" (select eon (G EssRate) 0.0))
  (Niagara|SetNiagaraVariable(LinearColor) (C Essence) "OrbColor" (Math|Color|NewOpacity(LinearColor) (G Col) (G EssAlpha)))
  (bind ton (> (G TrailOn) 0.5))
  (Niagara|SetNiagaraVariable(Float) (C Trail) "SpawnRate" (select ton (G EssRate) 0.0))
  (Niagara|SetNiagaraVariable(Position) (C Trail) "Target" lc)
  (Niagara|SetNiagaraVariable(LinearColor) (C Trail) "OrbColor" (Math|Color|NewOpacity(LinearColor) (select (G LookSet) (G CoreC) (G Col)) (G EssAlpha)))
  (if eon
    (Components|Activation|Activate (C Essence) false))
  (if ton
    (Components|Activation|Activate (C Trail) false))
  (bind hv (select (G MuteFeel) 0.0 (G Haptic)))
  (if (or (> hv 0.001) (> (G HapticLast) 0.001))
    (bind pc (Game|GetPlayerController 0))
    (Game|Feedback|SetHapticsbyValue pc 0.5 hv)
    (Game|Feedback|SetHapticsbyValue pc 0.5 hv "Right"))
  (S HapticLast hv))

;;@ TestTick
;; prueba automatica (AutoTest 1, Test_SoulV6): a TestStart Charge(0); cada TestGap despues de quedar libre: Charge(1),
;; FinalCharge, Depart. El indice de la etapa sale cableado de TestStep (los literales a funciones propias se pierden).
(fn TestTick (Dt)
  (if (== (G AutoTest) 1)
    (S TestT (+ (G TestT) Dt))
    (if (G Busy)
      (S TestT 0.0))
    (bind st (G TestStep))
    (bind ok (and (not (G Busy)) (>= (G TestT) (select (== st 0) (G TestStart) (G TestGap)))))
    (if (and ok (< st 2))
      (CallFunction|Charge :Stage st :Target (G TestTP) :Color (AR TestCols st))
      (S TestStep (+ st 1))
      (S TestT 0.0)
      (elif (and ok (== st 2))
        (CallFunction|FinalCharge :Target (G TestTP))
        (S TestStep 3)
        (S TestT 0.0)
        (elif (and ok (== st 3))
          (CallFunction|Depart)
          (S TestStep 4))))))

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|SoulBoot))

(event EventTick (DeltaSeconds)
  (bind dt (* (Math|Float|Min(Float) DeltaSeconds 0.05) (G Speed)))
  (CallFunction|TestTick :Dt dt)
  (CallFunction|SoulStep :Dt dt)
  (CallFunction|RingStep)
  (CallFunction|FxStep :Dt dt)
  (CallFunction|SoulPush))
