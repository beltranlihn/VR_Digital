;; BP_AlmaV7_SC (ANI, V7-012 / V7-205) - la PIEL de Alma para la V7. Duplicado de BP_AlmaLab_SC.
;; Mismas macros que tools/alma_lab/unreal/almalab_src.dsl (las expande build_almav7.py con los ids reales del editor):
;;   (G x) lee · (S x v) escribe · (AR x i) elemento · (WR x i v) escribe elemento · (SS a b x) smoothstep
;;   (MLC r g b a) LinearColor · (SETC comp "Param" lc) parametro float4
;; Solo estan los grafos que CAMBIAN o son NUEVOS. Los que se conservan tal cual del laboratorio (LabAudio, LabClipEnd,
;; LabSpawn, LabMotion, LabPlace, LabPushStatic, LabRipples, LabRipA, LabPlaySfx) y el EventGraph (BeginPlay -> LabBoot,
;; Tick -> LabTick) NO se tocan.
;;
;; Idea: la piel NO tiene reloj propio de aparicion. Su fase es la del Driver (BP_Alma_SC): x = 1 - Driver.AppearT con las
;; curvas de salida del laboratorio (entrada "exhale_rev" = la salida al reves, aprobada por Beltran el 11-21). Asi la piel
;; aparece, viaja y se va exactamente cuando el director cree que Alma lo hace: no hay desfase posible.
;; La piel nunca lee la camara para ubicarse: su lugar es el del cuerpo del Driver (fijo en el mundo). La camara solo se lee
;; en LabPlace para el sombreado (cara que te mira) y la orientacion de las motas, igual que en el laboratorio aprobado.
;; Ningun tiempo de la obra vive aca: los marca el Driver (AppearTime / DisappearTime / TravelTime de su instancia).

;;@ ConstructionScript
(fn ConstructionScript ()
  (CallFunction|LabPushStatic)
  (Transformation|SetRelativeScale3D (G Body) (Math|Vector|MakeVector (G size) (G size) (G size)))
  (Transformation|SetRelativeScale3D (G Motes) (Math|Vector|MakeVector (G size) (G size) (G size)))
  (CallFunction|V7EdPlace))

;;@ V7EdPlace
;; En el editor la piel se dibuja donde esta el cuerpo de su Driver (solo para mirar; en juego manda V7Read).
(fn V7EdPlace ()
  (Utilities|IsValid (G Driver)
    (:"Is Valid"
      (bind w (Transformation|GetWorldLocation (Class|BPAlmaSC|GetBody (G Driver))))
      (Transformation|SetWorldLocation (G Body) w)
      (Transformation|SetWorldLocation (G Motes) w))
    (:"Is Not Valid")))

;;@ LabBoot
(fn LabBoot ()
  (CallFunction|LabCmdLine)
  (S VoIdx -1)
  (S SfxIdx -1)
  (S LastOnset -99.0)
  (S VoFade 1.0)
  (S VoFadeRate 0.0)
  (S Scale 0.0)
  (S Presence 0.0)
  (S PScale 1.0)
  (S DrvA 0.0)
  (S SDir (Math|Vector|MakeVector 0.0 0.0 1.0))
  (S LDir (Math|Vector|MakeVector 0.0 0.0 1.0))
  (CallFunction|LabPushStatic)
  (Utilities|Array|Clear (G RipAge))
  (Utilities|Array|Clear (G RipStr))
  (Utilities|Array|Clear (G RipOx))
  (Utilities|Array|Clear (G RipOy))
  (Utilities|Array|Clear (G RipAmp))
  (for i (range 8)
    (Utilities|Array|Add (G RipAge) 99.0)
    (Utilities|Array|Add (G RipStr) 0.0)
    (Utilities|Array|Add (G RipOx) 0.0)
    (Utilities|Array|Add (G RipOy) 0.0)
    (Utilities|Array|Add (G RipAmp) 0.0))
  (CallFunction|V7Boot))

;;@ V7Boot
;; La piel tickea DESPUES de su Driver (lee la pose y el AppearT de este mismo cuadro).
(fn V7Boot ()
  (Utilities|IsValid (G Driver)
    (:"Is Valid"
      (Actor|Tick|AddTickPrerequisiteActor :PrerequisiteActor (G Driver))
      (S Pos (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Transformation|GetWorldLocation (Class|BPAlmaSC|GetBody (G Driver)))))
      (S Prev (Math|Transform|TransformLocation (Transformation|GetActorTransform) (G Pos)))
      (Development|PrintString (Utilities|String|Append "ALMA V7: piel lista, sigue a " (Utilities|GetDisplayName (G Driver))) :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "ALMA V7: sin Driver, la piel queda oculta" :bPrintToScreen false))))

;;@ LabCmdLine
;; Solo queda la bandera de medicion -AlmaHidden (la escena sin Alma). Los bucles del laboratorio (speak / move) no aplican:
;; en la obra a Alma la mueve el director.
(fn LabCmdLine ()
  (if (Utilities|ParseParam (Utilities|GetCommandLine) "AlmaHidden")
    (S PerfHidden true))
  (if (G PerfHidden)
    (Rendering|SetActorHiddenInGame true))
  (Development|PrintString (Utilities|String|Append "ALMA PERF config: hidden=" (Utilities|String|ToString(Boolean) (G PerfHidden))) :bPrintToScreen false))

;;@ LabTick
;; Igual que el laboratorio, con dos cambios: V7Follow en lugar de LabAnchor (la piel sigue al Driver, no a la cabeza) y
;; V7Anim en lugar de LabAnim (la fase sale del Driver). Sin LabPerf.
(fn LabTick (Dt)
  (CallFunction|V7Follow)
  (CallFunction|LabAudio :Dt Dt)
  (CallFunction|V7Anim)
  (CallFunction|LabMotion :Dt Dt)
  (CallFunction|LabPlace)
  (CallFunction|LabPushStatic)
  (CallFunction|LabRipples :Dt Dt)
  (CallFunction|LabRipA))

;;@ V7Follow
(fn V7Follow ()
  (Utilities|IsValid (G Driver)
    (:"Is Valid"
      (CallFunction|V7HideOld)
      (CallFunction|V7Voice)
      (CallFunction|V7Read))
    (:"Is Not Valid"
      (S DrvA 0.0)
      (S VozSuena false)
      (S VoFadeRate 4.0))))

;;@ V7HideOld
;; Un solo escritor: la piel es la unica que toca el bHiddenInGame del cuerpo viejo y de lo que cuelga de el (el aura).
;; Se reafirma cada cuadro porque el aura nace en el BeginPlay del Driver, que puede correr despues que el de la piel.
;; BP_Alma_SC escribe la ESCALA de su Body, nunca su bHiddenInGame: no hay pelea.
(fn V7HideOld ()
  (Development|SetHiddeninGame (Class|BPAlmaSC|GetBody (G Driver)) true true)
  (for a (Actor|GetAttachedActors (G Driver))
    (Rendering|SetActorHiddenInGame :self a :bNewHidden true)))

;;@ V7Read
;; Lee el Driver: lugar (el de su cuerpo), escala (la del actor, que la lleva el director, por su Size) y fase (AppearT).
;; Ojo con el bind (memoria bind-del-dsl-no-es-asignacion): el salto se guarda en una VARIABLE antes de pisar Pos.
(fn V7Read ()
  (bind d (G Driver))
  (bind a (Class|BPAlmaSC|GetAppearT d))
  (bind lv (Class|BPAlmaSC|GetLeaving d))
  (bind tr (Class|BPAlmaSC|GetTraveling d))
  (S TmpV (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Transformation|GetWorldLocation (Class|BPAlmaSC|GetBody d))))
  (S Jump (or (< (G DrvA) 0.001) (> (Math|Vector|Distance(Vector) (G TmpV) (G Pos)) (G V7JumpCm))))
  (CallFunction|V7Sfx :A a :Leave lv :Travel tr)
  (CallFunction|V7Pop :A a)
  (S Pos (G TmpV))
  (S PScale (* (.x (Transformation|GetActorScale3D d)) (Class|BPAlmaSC|GetSize d)))
  (S DrvA a)
  (S DrvLeave lv)
  (S DrvTravel tr)
  (if (G Jump)
    (S Prev (Math|Transform|TransformLocation (Transformation|GetActorTransform) (G Pos)))))

;;@ V7Pop
;; Instrumento (para QA y REV): si el director llama a AppearAt con Alma todavia visible, el AppearT del Driver salta a 0 y
;; la piel salta con el (como la Alma de hoy). Queda en el log para medir si pasa.
(fn V7Pop (A)
  (if (and (> (G DrvA) 0.05) (< A (- (G DrvA) 0.3)))
    (Development|PrintString (Utilities|String|Append "ALMA V7 AVISO: salto de aparicion desde " (Utilities|String|ToString(Float) (G DrvA))) :bPrintToScreen false)))

;;@ V7Sfx
;; Los sonidos del laboratorio por CAMBIO DE ESTADO del Driver. Unico dueno de esos sonidos.
;; NAR N15 (GUION-V7 8): solo suena la SALIDA (sfxOut); sfxInRev y sfxMove quedan en None en el CDO (mudos, como hoy; se
;; revierte asignando el clip en la instancia). Ninguno suena si en ese cuadro suena una voz en el Driver (VozSuena).
(fn V7Sfx (A Leave Travel)
  (if (and (not (G VozSuena)) (and (<= (G DrvA) 0.001) (and (> A 0.001) (not Leave))))
    (CallFunction|LabPlaySfx :Snd (G sfxInRev) :Vol (G sfxInRevVol)))
  (if (and (not (G VozSuena)) (and (not (G DrvLeave)) (and Leave (> A 0.001))))
    (CallFunction|LabPlaySfx :Snd (G sfxOut) :Vol (G sfxOutVol)))
  (if (and (not (G VozSuena)) (and (not (G DrvTravel)) (and Travel (> A 0.5))))
    (CallFunction|LabPlaySfx :Snd (G sfxMove) :Vol (G sfxMoveVol))))

;;@ V7Voice
;; La voz la reproduce el Driver (SayClip / PlayClip: CreateSound2D -> VOComp). La piel solo busca los rasgos de ESE clip.
(fn V7Voice ()
  (bind c (Class|BPAlmaSC|GetVOComp (G Driver)))
  (Utilities|IsValid c
    (:"Is Valid" (CallFunction|V7VoiceOn :C c))
    (:"Is Not Valid" (S VozSuena false) (S VoFadeRate 4.0))))

;;@ V7VoiceOn
(fn V7VoiceOn (C)
  (S VozSuena (Audio|Components|Audio|IsPlaying C))
  (if (G VozSuena)
    (if (!= C (G VoComp))
      (S VoComp C)
      (S VoIdx (Utilities|Array|FindItem (G featSounds) (Class|AudioComponent|GetSound C)))
      (S VoT 0.0)
      (S VoFade 1.0)
      (S VoFadeRate 0.0)
      (if (< (G VoIdx) 0)
        (Development|PrintString (Utilities|String|Append "ALMA V7 AVISO: voz sin rasgos " (Utilities|GetDisplayName (Class|AudioComponent|GetSound C))) :bPrintToScreen false)))
    (else
      (S VoFadeRate 4.0))))

;;@ V7Anim
;; Las curvas de SALIDA de LabAnim (Exhale), copiadas tal cual, con xe = 1 - AppearT del Driver.
;; Entrada: AppearT 0 -> 1 => xe 1 -> 0 (el Exhale al reves, como inStyle "exhale_rev"). Salida: AppearT 1 -> 0 => xe 0 -> 1.
(fn V7Anim ()
  (bind xe (- 1.0 (Math|Float|Clamp(Float) (G DrvA))))
  (bind xo (/ (- xe 0.24) 0.76))
  (bind scOut (select (< xe 0.24) (+ 1.0 (* 0.12 (Math|Trig|Sin(Radians) (* (/ xe 0.24) 1.5707963)))) (* 1.12 (- 1.0 (* xo (* xo xo))))))
  (S Scale (* (G PScale) scOut))
  (S Excite (* (G exciteAmt) (* 0.9 xe)))
  (S Lift (* 0.5 (* xe xe)))
  (S Presence (- 1.0 (SS 0.35 1.0 xe))))
